"""Predict, lock, then measure independent images without updating the model."""

import argparse

import contact as c
import numpy as np


def check_freeze():
    for file, checksum in c.load("frozen.json").items():
        if c.digest(c.HERE / file) != checksum:
            raise RuntimeError("Changed after training freeze: " + file)
    return c.load("model.json")


def freeze_predictions():
    model = check_freeze()
    if (c.HERE / "predictions.lock").exists():
        raise RuntimeError("Predictions are already frozen")
    results = {}
    # The target pose is deliberately excluded from this read.
    test = c.rows("test", c.ROLES)
    for role, reg in model["predictions_from"].items():
        actors = {}
        for name, pair in sorted(test.items()):
            source = pair[role]
            feature = c.features(c.alpha(source))
            pred = c.predict(reg, feature)
            trans = c.transform(pred, reg["target"])
            index = c.nearest(trans, reg["presets"], reg["target"])
            actors[name] = {
                "prediction": pred,
                "transform": trans,
                "index": index,
                "quantized": reg["presets"][index],
            }
        results[role] = actors
    c.save("predictions.json", results)
    c.save(
        "predictions.lock",
        {name: c.digest(c.HERE / name) for name in ("frozen.json", "predictions.json")},
    )
    print("Locked", c.digest(c.HERE / "predictions.lock"))


def score(manual=False):
    model = check_freeze()
    for path, checksum in c.load("predictions.lock").items():
        assert c.digest(c.HERE / path) == checksum, path
    locked = c.load("predictions.json")
    if manual:
        marks = c.load("test-points.json")
        assert set(marks) == c.HOLDOUT
    else:
        marks = None
    test = c.rows("test", ("seated",))
    names = sorted(test)
    y = []
    for name in names:
        row = test[name]["seated"]
        automatic = c.probes(c.alpha(row))
        landmarks = c.labels(row, marks) if manual else np.zeros(6)
        y.append(np.r_[automatic, landmarks])
    y = np.array(y)
    report = {"split": names, "measured": y if manual else y[:, :3], "models": {}}
    for role, reg in model["predictions_from"].items():
        pred = [locked[role][name] for name in names]
        target = np.repeat([reg["target"]], len(pred), axis=0)
        branches = {
            "fixed": (y, target),
            "predicted": (y, np.array([p["prediction"] for p in pred])),
            "continuous": (
                np.array([c.applied(r, p["transform"]) for r, p in zip(y, pred)]),
                target,
            ),
            "eight_bins": (
                np.array([c.applied(r, p["quantized"]) for r, p in zip(y, pred)]),
                target,
            ),
        }
        results = {}
        print(role, "alpha RMSE and MAE" + (", hand+hip distance" if manual else ""))
        for label, (obs, guess) in branches.items():

            def metrics(a, b):
                data = c.measure(a, b)
                if manual:
                    palms = (a[:, 3:7] - b[:, 3:7]).reshape(-1, 2, 2)
                    data["palm_distance"] = np.linalg.norm(palms, axis=-1).mean()
                    data["hip_distance"] = np.linalg.norm(
                        a[:, 7:] - b[:, 7:], axis=-1
                    ).mean()
                else:
                    del data["palm_hip_distance"]
                return data

            detail = {
                name: metrics(o[None], g[None]) for name, o, g in zip(names, obs, guess)
            }
            summary = metrics(obs, guess)
            results[label] = {"summary": summary, "actors": detail}
            print(" ", label, " ".join(f"{v:.4f}" for v in summary.values()))
        for name in names:
            key = "palm_hip_distance" if manual else "alpha_rmse"
            print(
                "   ",
                name,
                " ".join(f"{v['actors'][name][key]:.3f}" for v in results.values()),
            )
        report["models"][role] = results
    c.save("held-out-human.json" if manual else "held-out-alpha.json", report)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("stage", choices=["predict", "probes", "manual"])
    stage = cli.parse_args().stage
    if stage == "predict":
        freeze_predictions()
    else:
        score(stage == "manual")
