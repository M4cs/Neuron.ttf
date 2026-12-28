"""Contact prediction on registered, left-facing 84-square RGBA subjects.

Only the alpha channel enters the regressor. The leading edge of the fist
and the underside of the thigh are measured on the withheld target solely
at evaluation. All coordinates below are continuous pixel-center units.
"""

import base64
import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "atelier" / "observations.json"
HOLDOUT = {"toad", "panda", "bear", "pig"}
SOURCE_HASH = "2c4d74903bdf1eefcfa4224a4a02ba1a1cd718dfdf8983bc9479461c146a3e36"
SIZE = 84
FIELD = 0.873
ROLES = ("working", "standing")
BINS = 8


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(path):
    return json.loads((HERE / path).read_text("utf8"))


def save(path, obj):
    def convert(value):
        if isinstance(value, np.ndarray):
            return value.tolist()
        if isinstance(value, np.generic):
            return value.item()
        raise TypeError(type(value))

    text = json.dumps(obj, indent=2, default=convert, allow_nan=False) + "\n"
    (HERE / path).write_bytes(text.encode())


def rows(split, poses):
    """Whitelist a split and pose before any image, bounds or labels are read."""
    assert digest(DATA) == SOURCE_HASH
    assert split in ("train", "test")
    records = {}
    for row in json.loads(DATA.read_bytes()):
        name = row["actor"]
        assert (name in HOLDOUT) == (row["split"] == "test")
        if row["split"] != split or row["pose"] not in poses:
            continue
        rec = records.setdefault(name, {})
        assert row["pose"] not in rec
        rec[row["pose"]] = row
    assert all(set(record) == set(poses) for record in records.values())
    assert len(records) == (12 if split == "train" else 4)
    return records


def alpha(row):
    assert row["size"] == SIZE
    data = base64.b64decode(row["rgba"], validate=True)
    return np.frombuffer(data, np.uint8).reshape(SIZE, SIZE, 4)[..., 3] >= 128


def labels(row, marks):
    raw = np.array(marks[row["actor"]], float)
    assert raw.shape == (3, 2)
    xy = raw * row["scale"] + [row["left"], row["top"]]
    assert np.all((xy > 0) & (xy < SIZE))
    return xy.ravel()


def leading(mask):
    """Profile contact at the leading edge of the forward fist."""
    y, x = np.nonzero(mask[26:53])
    assert x.size > 20
    reach = np.quantile(x + 0.5, 0.005)
    height = np.median(y[x + 0.5 <= reach + 3.0] + 26.5)
    return reach, height


def probes(mask):
    """The first lower boundary of the hip avoids a disconnected tail."""
    core = mask[56:, 45:52]
    valid = core[0]
    assert valid.sum() >= 3
    bottom = np.cumprod(core[:, valid], axis=0).sum(axis=0) + 55.5
    return np.array([*leading(mask), np.median(bottom)])


def features(mask):
    """A small set of silhouette statistics. No class IDs or palette labels."""
    x0, y0 = leading(mask)
    y, x = np.nonzero(mask)
    x = x + 0.5
    y = y + 0.5
    rows = {"arm": [x0, y0, np.ptp(x), len(y) / SIZE]}
    bands = []
    for lo, hi in ((6, 24), (24, 34), (34, 52), (52, 63), (63, 73), (73, 84)):
        section = x[(y >= lo) & (y < hi)]
        assert len(section)
        bands.extend(np.quantile(section, [0.04, 0.5, 0.96]))
    rows["profile"] = [x0, y0, *bands]
    rows["constant"] = []
    return rows


def field(points):
    return 0.5 + (np.asarray(points) / SIZE - 0.5) * (FIELD / np.array([1.5, 1.0]))


def transform(predicted, target):
    """A single isotropic scale and translation minimizing contact error.

    Returns A(ax, ay, bx, by, s) in existing fittedViews field coordinates.
    The compiler samples the input using a + (output - b) / s.
    """
    src = np.asarray(predicted[3:]).reshape(3, 2)
    dst = np.asarray(target[3:]).reshape(3, 2)
    a, b = src.mean(0), dst.mean(0)
    x, y = src - a, dst - b
    scale = np.clip((x * y).sum() / (x * x).sum(), 0.8, 1.2)
    return np.array([*field(a), *field(b), scale])


def applied(value, params):
    """Forward transform of measured 84-grid landmarks and automatic probes."""
    p = np.array(params)
    step = np.array([1.5, 1.0]) * SIZE / FIELD
    delta = ((p[2:4] - 0.5) - p[4] * (p[0:2] - 0.5)) * step + SIZE / 2 * (1 - p[4])
    return p[4] * np.asarray(value) + np.r_[delta, delta[1], delta, delta, delta]


def cluster(params, target, n=BINS):
    """Lloyd clustering in contact space, fitted on training predictions only."""
    params = np.asarray(params)

    def vectors(p):
        return np.array([applied(target, a)[3:] for a in p])

    points = vectors(params)

    def distances(centers):
        return np.linalg.norm(points[:, None] - vectors(centers), axis=-1)

    centers = params[[np.argmin(np.linalg.norm(points - target[3:], axis=1))]]
    while len(centers) < n:
        dist = distances(centers).min(1)
        if dist.max() < 1e-6:
            break
        centers = np.vstack((centers, params[dist.argmax()]))
    for _ in range(12):
        indices = distances(centers).argmin(1)
        for i in range(len(centers)):
            if np.any(indices == i):
                centers[i] = params[indices == i].mean(0)
    return centers.round(4)


def nearest(params, centers, target):
    vectors = np.array([applied(target, a)[3:] for a in centers])
    return int(np.argmin(np.linalg.norm(vectors - applied(target, params)[3:], axis=1)))


def predict(model, feature):
    output = []
    for reg in model["heads"]:
        output.extend(
            np.asarray(reg["bias"])
            + np.asarray(feature[reg["kind"]])
            @ np.asarray(reg["coef"]).reshape(-1, len(reg["bias"]))
        )
    return np.array(output)[model["order"]]


def measure(rows, predicted):
    """Contact error in 84-grid units, reported separately for edge and palms."""
    diff = np.asarray(rows) - predicted
    return {
        "alpha_rmse": float(np.sqrt(np.square(diff[:, :3]).mean())),
        "alpha_mae": float(np.abs(diff[:, :3]).mean()),
        "palm_hip_distance": float(
            np.linalg.norm(diff[:, 3:].reshape(-1, 3, 2), axis=-1).mean()
        ),
    }
