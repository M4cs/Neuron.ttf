"""No renderer imports. Inputs are controls and, optionally, visible actor pixels."""
from pathlib import Path
import json
import numpy as np

HERE = Path(__file__).resolve().parent
PLAN = json.loads((HERE / "protocol.json").read_text(encoding="utf8"))
ROOT = HERE.parent / "out"
OUT = ROOT / "pose"
ACTIONS = PLAN["actions"]
ACTORS = PLAN["actors"]
GESTURES = PLAN["gestures"]
COMMON = PLAN["common"]
LABELS = [COMMON + pair for pair in PLAN["specific"]]
SCALE = PLAN["locationUnit"]
COUNT = len(LABELS[0])
W, H = 96, 64


def isolate(rows):
    # Deliberately copy a small public control tuple. Never pass a full row
    # (which includes targets, seeds and partition metadata) to a predictor.
    return [(r["actor"], r["action"], r["gesture"], r["facing"]) for r in rows]


def left_facing(points, right):
    """Apply once to move into canonical coordinates, twice to recover the frame."""
    out = np.asarray(points).copy()
    out[right, :, 0] = W - 1 - out[right, :, 0]
    return out


def labels(rows):
    y = np.zeros((len(rows), COUNT, 2), dtype=np.float32)
    valid = np.zeros((len(rows), COUNT), dtype=bool)
    for i, r in enumerate(rows):
        names = LABELS[ACTIONS.index(r["action"])]
        assert set(r["anchors"]) == set(names) - {None}
        for j, key in enumerate(names):
            if key:
                y[i, j] = r["anchors"][key]
                valid[i, j] = True
    return y, valid


def profile(actor, right):
    """Canonical outer envelope only, with ten row bands and ten column bands.

    All interior pixels are discarded. Props and other segmentation classes
    have already been mapped to zero. Occlusions can still alter the contour.
    """
    assert actor.dtype == np.bool_ and actor.shape[1:] == (H, W)
    k = PLAN["strips"]
    f = np.empty((len(actor), 2 + 4*k), dtype=np.int16)
    bounds = np.zeros((len(actor), 4), dtype=np.int16)
    for start in range(0, len(actor), 192):
        end = min(start + 192, len(actor))
        binary = actor[start:end].copy()
        turn = right[start:end]
        binary[turn] = binary[turn, :, ::-1]
        cols, rows = binary.any(axis=1), binary.any(axis=2)
        assert cols.any(axis=1).all() and rows.any(axis=1).all()
        left, top = cols.argmax(axis=1), rows.argmax(axis=1)
        far, bottom = W - 1 - cols[:, ::-1].argmax(axis=1), H - 1 - rows[:, ::-1].argmax(axis=1)
        bounds[start:end] = np.stack((left, top, far, bottom), axis=1)
        width, height = far - left + 1, bottom - top + 1
        f[start:end, 0] = 4 * (width - 40)
        f[start:end, 1] = 4 * (height - 40)
        def fill_extrema(plane, begin, span, center2, at):
            coords = np.arange(plane.shape[1])[None, :]
            n = plane.shape[2]
            exists = plane.any(axis=2)
            a = np.where(exists, plane.argmax(axis=2), n)
            b = np.where(exists, n - 1 - plane[:, :, ::-1].argmax(axis=2), -1)
            for j in range(k):
                lo = (begin + j*span//k)[:, None]
                hi = (begin + (j+1)*span//k)[:, None]
                selected = (coords >= lo) & (coords < hi)
                low = np.where(selected, a, n).min(axis=1)
                high = np.where(selected, b, -1).max(axis=1)
                f[start:end, at + j*2] = np.where(high >= 0, 2*(2*low - center2), 0)
                f[start:end, at + j*2 + 1] = np.where(high >= 0, 2*(2*high - center2), 0)
        fill_extrema(binary, top, height, left + far, 2)
        fill_extrema(binary.transpose(0, 2, 1), left, width, top + bottom, 2+2*k)
    return f.clip(-127, 127).astype("i1"), bounds


def features(controls, actor_mask=None):
    indices = np.array([(ACTORS.index(a), ACTIONS.index(b), GESTURES.index(g))
                        for a, b, g, _ in controls], dtype=np.int16)
    right = np.array([d == "right" for _, _, _, d in controls])
    parts = [64*np.eye(len(values), dtype="i1")[idx] for values, idx in zip(
             [ACTORS, ACTIONS, GESTURES], indices.T)]
    offset2 = np.tile(np.array([W-1, H-1], dtype=np.int16), (len(indices), 1))
    bounds = None
    if actor_mask is not None:
        f, bounds = profile(actor_mask, right)
        parts.append(f)
        offset2 = bounds[:, :2] + bounds[:, 2:]
    return np.concatenate(parts, axis=1), indices[:, 1], right, offset2, bounds
