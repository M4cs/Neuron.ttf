"""Post-freeze diagnostic of two independent fixed models.

Compare placement against a common contact frame and pose reconstruction
against each actor's own target. These questions use different references.
The registration is intended to optimize the first, at the cost of the second.
"""

import base64
import json

import contact as c
import numpy as np
from evaluate import check_freeze
from scipy.ndimage import map_coordinates

ATELIER = c.DATA.parent
WARP = "6ed577a63c999876e64dfe66ed2f849d86e3bb86cfb9064b33f82ed416fb8085"


def read_map():
    file = ATELIER / "motion.json"
    assert c.digest(file) == WARP
    params = json.loads(file.read_bytes())
    assert params["size"] == c.SIZE and params["units"] == 256
    return {
        k: np.frombuffer(base64.b64decode(v), "<i2").reshape(c.SIZE, c.SIZE, 2) / 256
        for k, v in params["fields"].items()
    }


def raw_alpha(row):
    return (
        np.frombuffer(base64.b64decode(row["rgba"]), np.uint8).reshape(
            c.SIZE, c.SIZE, 4
        )[..., 3]
        / 255.0
    )


def render(working, field, transform):
    """Reference alpha-only sampling, for evaluation. Never used by the font."""
    y, x = np.mgrid[: c.SIZE, : c.SIZE].astype(float) + 0.5
    grid = np.stack((x, y), axis=-1)
    shift = c.applied(np.zeros(9), transform)[:2]
    sample = (grid - shift) / transform[4]

    def interp(data, xy):
        return map_coordinates(
            data,
            (xy[..., 1] - 0.5, xy[..., 0] - 0.5),
            mode="grid-constant",
            order=1,
            cval=0,
        )

    deformation = np.stack(
        [interp(axis, sample) for axis in np.moveaxis(field, -1, 0)], axis=-1
    )
    return interp(working, sample + deformation) > 0.5


def metrics(measured, ref):
    d = measured - ref
    return {
        "rmse": np.sqrt(np.mean(d * d)),
        "outer_grip_distance": np.linalg.norm(d[:2]),
        "seat_height_mae": abs(d[2]),
    }


def main():
    model = check_freeze()
    for path, checksum in c.load("predictions.lock").items():
        assert c.digest(c.HERE / path) == checksum
    predicted = c.load("predictions.json")
    shift = read_map()
    x = c.rows("test", ("seated", "working"))
    target = np.asarray(model["predictions_from"]["working"]["target"])[:3]
    ref = json.loads((ATELIER / "evaluation.json").read_bytes())
    identity = [0.5, 0.5, 0.5, 0.5, 1.0]
    report = {}
    for name, record in sorted(x.items()):
        source = raw_alpha(record["working"])
        truth = c.alpha(record["seated"])
        truth_probe = c.probes(truth)
        plan = {
            "working": (np.zeros_like(shift["learned"]), identity),
            "affine": (shift["affine"], identity),
            "learned": (shift["learned"], identity),
        }
        for role in c.ROLES:
            for key in ("transform", "quantized"):
                plan[role + "-" + key] = (shift["learned"], predicted[role][name][key])
        for variant, (field, params) in plan.items():
            result = render(source, field, params)
            iou = (result & truth).sum() / (result | truth).sum()
            if variant in ref:
                assert abs(iou - ref[variant][name][0]) < 1e-6, (variant, name, iou)
            probes = c.probes(result)
            raw = c.probes(render(source, field, identity))
            exact = c.applied(np.r_[raw, np.zeros(6)], params)[:3]
            report.setdefault(variant, {})[name] = {
                "probes": probes,
                "target": truth_probe,
                "iou": iou,
                "fixed_mount": metrics(probes, target),
                "own_pose": metrics(probes, truth_probe),
                "mapped_contacts": metrics(exact, target),
            }

    def aggregate(items):
        means = {"iou": np.mean([item["iou"] for item in items])}
        for key in ("fixed_mount", "own_pose", "mapped_contacts"):
            means[key] = {}
            for k in items[0][key]:
                v = np.array([item[key][k] for item in items])
                means[key][k] = np.sqrt(np.mean(v * v)) if k == "rmse" else v.mean()
        return means

    summary = {k: aggregate(list(v.values())) for k, v in report.items()}
    print(
        "method                   IoU     mount RMSE  grip    seat   pose RMSE   ideal continuous"
    )
    for name, metric in summary.items():
        vals = [
            metric["iou"],
            *metric["fixed_mount"].values(),
            metric["own_pose"]["rmse"],
            metric["mapped_contacts"]["rmse"],
        ]
        print(f"{name:23}", "  ".join(f"{v:7.4f}" for v in vals))
    for name in x:
        print(
            name,
            *(
                round(float(actors[name]["fixed_mount"]["rmse"]), 3)
                for actors in report.values()
            ),
        )
    c.save(
        "warp-diagnostic.json",
        {"frozen_warp": WARP, "summary": summary, "measurements": report},
    )


if __name__ == "__main__":
    main()
