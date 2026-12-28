"""Train the footprint predictor. Only the paired training split is decoded."""

import argparse

import contact as c
import numpy as np

# Share silhouette descriptors across leading-edge and palm contacts.
# Chosen on 12 training actors only. The vertical hip prediction is the
# training mean because no fitted family improved its validation error.
HEADS = {
    "grip_x": [0, 3, 5],
    "hip_x": [7],
    "hand_height": [1, 4, 6],
    "seat_height": [2, 8],
}
RECIPE = {
    "grip_x": ("profile", 1.0),
    "hip_x": ("arm", 0.25),
    "hand_height": ("arm", 0.25),
    "seat_height": ("constant", 1.0),
}
ORDER = np.argsort([i for indices in HEADS.values() for i in indices]).tolist()


def regress(x, y, kind, penalty):
    """Ridge fit with centered targets. Fold preprocessing into raw weights."""
    mean = x.mean(0)
    std = np.maximum(x.std(0), 0.25)
    z = (x - mean) / std
    n, d = z.shape
    scale = max(1, d) * penalty
    weights = z.T @ np.linalg.solve(z @ z.T + np.eye(n) * scale, y - y.mean(0))
    coef = weights / std[:, None]
    return {
        "kind": kind,
        "penalty": penalty,
        "coef": coef,
        "bias": y.mean(0) - mean @ coef,
    }


def folds(group):
    for k in sorted(set(group)):
        test = np.array([g == k for g in group])
        yield ~test, test


def choose_head(x, y, name):
    kind, penalty = RECIPE[name]
    return regress(np.array([row[kind] for row in x]), y, kind, penalty)


def train(x, y):
    heads = [choose_head(x, y[:, indices], name) for name, indices in HEADS.items()]
    model = {"heads": heads, "order": ORDER, "target": y.mean(0)}
    target = model["target"]
    anchors = [c.transform(c.predict(model, feature), target) for feature in x]
    model["presets"] = c.cluster(anchors, target)
    return model


def cv(x, y, grouping):
    """Training diagnostics only. Each fold refits weights and quantization."""
    mean = np.empty_like(y)
    pred = np.empty_like(y)
    continuous = np.empty_like(y)
    quantized = np.empty_like(y)
    for train_rows, test_rows in folds(grouping):
        model = train([x[i] for i in np.flatnonzero(train_rows)], y[train_rows])
        centers, target = model["presets"], model["target"]
        mean[test_rows] = target
        for i in np.flatnonzero(test_rows):
            pred[i] = c.predict(model, x[i])
            params = c.transform(pred[i], target)
            index = c.nearest(params, centers, target)
            continuous[i] = c.applied(y[i], params)
            quantized[i] = c.applied(y[i], centers[index])
    return {
        "mean": c.measure(y, mean),
        "learned": c.measure(y, pred),
        "aligned": c.measure(continuous, mean),
        "eight_bins": c.measure(quantized, mean),
    }


def fit():
    train_records = c.rows("train", (*c.ROLES, "seated"))
    marks = c.load("train-points.json")
    assert set(marks) == set(train_records)
    names = sorted(train_records)
    records = [train_records[name] for name in names]
    targets = [r["seated"] for r in records]
    y = np.array([np.r_[c.probes(c.alpha(t)), c.labels(t, marks)] for t in targets])
    assert not c.HOLDOUT.intersection(names)
    result = {"training": names, "dataset": c.SOURCE_HASH, "predictions_from": {}}
    report = {}
    for role in c.ROLES:
        x = [c.features(c.alpha(r[role])) for r in records]
        model = train(x, y)
        result["predictions_from"][role] = model
        scores = {
            "actor": cv(x, y, names),
            "sheet": cv(x, y, [r["sheet"] for r in targets]),
        }
        report[role] = scores
        print(role, [(h["kind"], h["penalty"]) for h in model["heads"]])
        for split, methods in scores.items():
            print(
                f"  {split:<7} {'method':<13} {'α RMSE':<10} {'α MAE':<10} {'hand/seat':<10}"
            )
            for method, metrics in methods.items():
                print(
                    f"          {method:<13}",
                    " ".join(f"{v:10.4f}" for v in metrics.values()),
                )
        print("  Fit transforms", np.round(model["presets"], 4).tolist())
    return result, report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--freeze", action="store_true")
    args = parser.parse_args()
    result, report = fit()
    if args.freeze:
        if (c.HERE / "frozen.json").exists():
            raise RuntimeError("This directory already contains a frozen model")
        c.save("model.json", result)
        c.save("validation.json", report)
        files = [
            "contact.py",
            "fit.py",
            "evaluate.py",
            "study.md",
            "train-points.json",
            "model.json",
            "validation.json",
        ]
        c.save("frozen.json", {f: c.digest(c.HERE / f) for f in files})
        print("Frozen", c.digest(c.HERE / "frozen.json"))


if __name__ == "__main__":
    main()
