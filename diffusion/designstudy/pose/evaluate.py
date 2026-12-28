"""Metrics only. No model code imports this module."""
import numpy as np
from features import LABELS, ACTIONS, COMMON, PLAN, H, W

NAMES = sorted({x for labels in LABELS for x in labels if x})
BOTH = np.array([[7, 8] if name == "flying" else [3, 4] for name in ACTIONS])


def scalar(x):
    return round(float(x), 5)


def summary(e):
    if e.size == 0:
        return None
    return dict(n=int(e.size), mean=scalar(e.mean()), median=scalar(np.median(e)),
                p95=scalar(np.percentile(e, 95)), pck2=scalar((e <= 2).mean()))


def near_gear(pred, actions, masks):
    # A hand often covers the exact object pixel, so this tests proximity,
    # while paired PCK below measures the target hand positions directly.
    valid = actions != ACTIONS.index("flying")
    x, y = np.floor(pred[:, 3:5] + .5).astype("i4").transpose(2, 0, 1)
    ok = np.zeros_like(x, dtype=bool)
    row = np.arange(len(pred))[:, None]
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            u, v = x+dx, y+dy
            inside = (u >= 0) & (u < W) & (v >= 0) & (v < H)
            hit = masks[row, v.clip(0,H-1), u.clip(0,W-1)] == 2
            ok |= inside & hit
    return ok.all(axis=1), valid


def evaluate(rows, target, valid, actions, take, guesses, masks, novel):
    use = np.where(take)[0]
    n = len(use)
    subsets = {name: np.array([[x == name for x in labels] for labels in LABELS])[actions]
               for name in NAMES}
    contact_index = BOTH[actions]
    groups = {}
    for idx in use:
        r = rows[idx]
        key = "/".join((r["family"],r["action"],r["setting"]))
        groups.setdefault(key,[]).append(idx)
    assert all(len(g) == 48 for g in groups.values())
    out = {"n":n,"groups":len(groups),"novelFeatures":int(novel[use].sum()),"methods":{}}
    by_method = {}
    totals = {}
    for name, pred in guesses.items():
        e = np.linalg.norm(target-pred, axis=-1)
        local = np.linalg.norm((target - target[:, :1]) - (pred - pred[:, :1]), axis=-1)
        ep = e[np.arange(len(e))[:,None],contact_index]
        close, holds = near_gear(pred[use], actions[use], masks[use])
        scores = dict(all=summary(e[use][valid[use]]),
                      body=summary(e[use,:len(COMMON)].flatten()),
                      gear=summary(e[use,len(COMMON):][valid[use,len(COMMON):]]),
                      relative_body=summary(local[use,1:len(COMMON)].flatten()),
                      contacts=summary(ep[use].flatten()),
                      both_pck2=scalar((ep[use] <= 2).all(axis=1).mean()),
                      both_near_gear=scalar(close[holds].mean()),
                      n_holding=int(holds.sum()),
                      unseen_profiles=summary(e[valid & (take & novel)[:,None]]),
                      parts={k:summary(e[sel & take[:,None]]) for k,sel in subsets.items()
                             if np.any(sel & take[:,None])},
                      action={action:summary(e[valid & (take & (actions==a))[:,None]])
                              for a,action in enumerate(ACTIONS) if np.any(take & (actions==a))})
        out["methods"][name]=scores
        by_method[name] = np.array([e[g][valid[g]].mean() for g in groups.values()])
        totals[name] = (e*valid).sum(axis=1)/valid.sum(axis=1)
    truth, holds = near_gear(target[use], actions[use], masks[use])
    out["both_near_gear_reference"] = scalar(truth[holds].mean())
    out["quantized_vs_baselines"] = {}
    for name in ["authored","train_mean","float"]:
        delta = by_method[name] - by_method["int8"]
        out["quantized_vs_baselines"][name] = {
            "lower_group_mean":int((delta>0).sum()),"higher_group_mean":int((delta<0).sum()),
            "min_gain_px":scalar(delta.min()),"max_gain_px":scalar(delta.max()),
            "mean_gain_px":scalar(delta.mean())}
    out["by_group"] = [{"group":k, **{m:scalar(v[j]) for m,v in by_method.items()}}
                       for j,k in enumerate(groups)]
    worst = use[np.argsort(-totals["int8"][use], kind="stable")[:4]]
    out["largest_errors"] = [{"row":int(i),"mean":scalar(totals["int8"][i])} for i in worst]
    return out
