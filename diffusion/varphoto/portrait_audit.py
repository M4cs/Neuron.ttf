"""Local CPU audit of paired unfiltered pet draws. No fitting, network or CUDA.

Run python -B portrait_audit.py. Each available arm must match the 64 held
Gaussian seeds. A different set of available comparisons gets its own folder.
"""
import os
for t in ("MKL", "OMP", "OPENBLAS"):
    os.environ[t + "_NUM_THREADS"] = "1"
import argparse
import io
import json
import re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter
from data import read, np, sha
from fresh_panel import IDS

STORE = Path(os.environ.get("NEURON_STORE", "E:/Glyphs/Neuron-Research"))
Z = STORE / "portrait"
LABELS = ["cat", "dog"]
SETS = {
    "size-fresh-v1": ("half-a", "half-b"),
    "harbor-duration-1": ("pupil3",),
    "mix-fresh-v1": ("mix-pets-v1",),
    "mix-long-fresh-v1": ("mix-pets-v1",),
    "mix-guidance-v1": ("pupil3", "mix-pets-v1"),
}
BASE = "Aligned 4k"


def digest(f):
    return sha(f.read_bytes())


def fixed(path, b):
    assert path.resolve() == path
    if not isinstance(b, bytes):
        b = (json.dumps(b, indent=1, sort_keys=True) + "\n").encode()
    if not path.exists():
        with path.open("xb") as f:
            f.write(b)
    assert digest(path) == sha(b), path


def sources():
    """All unique focused/ready pet crops plus every accepted alignment."""
    p = Z / "mix-input-v1"
    locked = read(p / "protocol.json")
    assert digest(p / "inputs.json") == locked["inputs"]
    marks = read(p / "inputs.json")
    raw = np.load(p / "raw.npy", allow_pickle=False)
    assert sha(raw) == marks["sha"]
    for path, h in locked["pins"].items():
        assert digest(STORE / path) == h
    focused = read(STORE / "pd12/focused/rows.json")
    pets = {r["record"]: r for r in focused if r["split"] == "train" and r["category"] in LABELS}
    assert len(pets) == 999 and {r["group"] for r in pets.values()}.isdisjoint(
        r["group"] for r in focused if r["split"] == "test")
    used, rows, frames = set(), [], []
    for row, x in zip(marks["inputs"], raw):
        if row["stratum"] == "aligned":
            r = pets[row["source"]]
            assert sha(x) == row["hash"] and row["category"] == r["category"] and r["group"] == row["group"]
            rows.append((r["record"], r["category"], r["group"], "aligned"))
            frames.append(x)
    assert len(rows) == 194
    for variant in ["focused", "ready"]:
        d = STORE / "pd12" / variant
        mm = np.load(d / "pixels.npy", mmap_mode="r", allow_pickle=False)
        for s in read(d / "rows.json"):
            if s["split"] != "train" or s["category"] not in LABELS or s["resized"] in used:
                continue
            r = pets[s["record"]]
            y = mm[s["index"]]
            assert s["category"] == r["category"] and s["sha256"] == r["sha256"]
            assert sha(y) == s["resized"] and s["license"] == "https://creativecommons.org/publicdomain/zero/1.0/"
            used.add(s["resized"])
            rows.append((r["record"], r["category"], r["group"], variant))
            frames.append(np.rint(y.reshape(64, 2, 96, 2, 3).mean((1, 3))).astype("u1"))
    assert len(rows) == 1519 and len(set(r[0] for r in rows)) == 999
    return np.stack(frames), rows


def gather(names):
    arms = {}
    for key in names:
        assert re.fullmatch("[a-z][a-z0-9-]{1,60}", key)
        folder = Z / key
        if not (folder / "scores.json").exists():
            continue
        scores = read(folder / "scores.json")
        assert scores["ids"] == list(IDS) and scores["steps"] == 36
        for entry in scores["models"]:
            model, fn = entry["model"].split("/")
            assert re.fullmatch(r"ema-[0-9]{5}\.pt", fn)
            if model not in SETS.get(key, ("pupil3", "mix-pets-v1")) or fn not in ("ema-04000.pt", "ema-12000.pt"):
                continue
            name = {"pupil3": "Aligned", "mix-pets-v1": "Mix", "half-a": "Half A", "half-b": "Half B"}[model]
            name += f" {int(fn[4:9]) // 1000}k"
            scale = scores["scale"]
            if scale != 2.5:
                name += f" g{scale:g}"
            sub = folder / (model + "-" + fn[:-3])
            x = np.load(sub / "frames.npy", allow_pickle=False)
            assert x.dtype == np.uint8 and x.shape == (2, 64, 64, 96, 3)
            inp = read(sub / "input.json")
            assert read(sub / "score.json") == entry and sha(x) == entry["pixel"]
            assert inp == dict(path="portrait/" + entry["model"], sha=digest(Z / model / fn),
                               labels=LABELS, ids=list(IDS), steps=36, cfg=scale)
            wins = np.array([entry["data"][c]["wins"] for c in LABELS])
            assert wins.shape == (2, 64)
            if name in arms:
                assert np.array_equal(arms[name][0], x) and np.array_equal(arms[name][1], wins)
                continue
            arms[name] = (x, wins, entry, inp, folder)
    assert BASE in arms
    return arms


def unit(x):
    v = x.reshape(len(x), -1)
    v = v - v.mean(1, keepdims=True)
    return v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-6)


def features(x):
    y = x.astype("f") @ np.array([.299, .587, .114], "f")
    lo = y.reshape(len(x), 16, 4, 24, 4).mean((2, 4))
    mid = y.reshape(len(x), 32, 2, 48, 2).mean((2, 4))
    return unit(lo), unit(mid - gaussian_filter(mid, (0., 1.35, 1.35)))


def nearest_rgb(x, ref):
    # All 96x64 pixels in each orientation. Recheck distances at float64 precision.
    a = x.astype("f").reshape(len(x), -1) - 128
    b = ref.astype("f").reshape(len(ref), -1) - 128
    idx = ((b*b).sum(1) - 2 * (a @ b.T)).argmin(1)
    diff = x.astype("d") - ref[idx]
    return np.sqrt(np.mean(diff**2, axis=(1, 2, 3)))


def interval(x):
    # Both labels share one noise draw. Bootstrap 64 seeds, not 128 labels.
    v = x.reshape(2, 64).mean(0)
    rng = np.random.default_rng(4451)
    dist = v[rng.integers(64, size=(10000, 64))].mean(1)
    return [round(q, 4) for q in (float(v.mean()), *np.percentile(dist, [2.5, 97.5]).tolist())]


def panels(dst, arms, ref, byarm):
    font = ImageFont.truetype("consolab.ttf", 16)
    def grid(name, cols, title, lines):
        canvas = Image.new("RGB", (176 + cols * 196, len(lines) * 134 + 74), "#112129")
        d = ImageDraw.Draw(canvas)
        d.text((8, 7), title, font=font, fill="#cef7ff")
        for i, (label, batch) in enumerate(lines):
            y = 36 + i * 134
            d.multiline_text((8, y + 37), label, font=font, fill="#eef5fa")
            for j, x in enumerate(batch):
                canvas.paste(Image.fromarray(x).resize((192, 128), Image.Resampling.NEAREST), (174 + 196*j, y))
        d.text((8, canvas.height - 29), "Private training audit    /    Commons CC0 + TF Flowers CC BY 2.0    /    Credits alongside", font=font, fill="#afdfd7")
        buf = io.BytesIO()
        canvas.save(buf, format="PNG")
        fixed(dst / name, buf.getvalue())
    rows = []
    for j, label in enumerate(LABELS):
        for k, (x, _, _, _, _) in arms.items():
            rows.append((k + "\n" + label, list(x[j, :8])))
    grid("first-eight.png", 8, "First eight shared seeds in order    /    36 offline steps    /    no filtering", rows)
    rows = []
    for k, (x, _, _, _, _) in arms.items():
        row = []
        for j in range(2):
            for pos in np.argsort(-byarm[k]["rank"][j])[:2]:
                row.extend([x[j, pos], ref[byarm[k]["index"][j, pos]]])
        rows.append((k, row))
    grid("review.png", 8, "Top two resemblances per species    /    output, nearest training crop    /    cats left, dogs right    /    selected review cases", rows)


def audit(extra):
    arms = gather([*SETS, *extra])
    bank, records = sources()
    groups = np.array([r[2] for r in records] * 2)
    labels = np.array([r[1] for r in records] * 2)
    ref = np.concatenate([bank, bank[:, :, ::-1]])
    n = len(bank)
    lo, hi = features(ref)
    # The source controls are aligned portraits compared against all other groups.
    # This calibrates a review queue, not a test of memorization or authorship.
    control = .70 * (lo[:194] @ lo.T) + .30 * (hi[:194] @ hi.T)
    control[(groups[:194, None] == groups) | (labels[:194, None] != labels)] = -np.inf
    cutoff = {c: float(np.percentile(control[labels[:194] == c].max(1), 95)) for c in LABELS}
    half_ids = {q: {r["source"] for r in read(Z / ("portion-" + q) / "inputs.json")["inputs"]} for q in "ab"}
    assert half_ids["a"].isdisjoint(half_ids["b"]) and half_ids["a"] | half_ids["b"] == {r[0] for r in records[:194]}
    assert all(len(ids) == 97 for ids in half_ids.values())
    half_groups = [{r[2] for r in records[:194] if r[0] in ids} for ids in half_ids.values()]
    assert half_groups[0].isdisjoint(half_groups[1])
    aligned_a = np.array([r[0] in half_ids["a"] and r[3] == "aligned" for r in records] * 2)
    aligned_b = np.array([r[0] in half_ids["b"] and r[3] == "aligned" for r in records] * 2)
    details, summary, byarm = {}, {}, {}
    query = np.concatenate([v[0].reshape(-1, 64, 96, 3) for v in arms.values()])
    nearest = nearest_rgb(query, ref).reshape(len(arms), 2, 64)
    reference_wins = arms[BASE][1]
    for i, (name, (frames, wins, score, inp, folder)) in enumerate(arms.items()):
        l, h = features(frames.reshape(-1, 64, 96, 3))
        broad, detail = l @ lo.T, h @ hi.T
        combined = .70 * broad + .30 * detail
        combined[np.repeat(LABELS, 64)[:, None] != labels] = -np.inf
        index = combined.argmax(1)
        rank = combined.max(1).reshape(2, 64)
        part_a = combined[:, aligned_a].max(1) > combined[:, aligned_b].max(1)
        byarm[name] = dict(rank=rank, index=index.reshape(2, 64), luma=l, halfA=part_a)
        data = {}
        for j, c in enumerate(LABELS):
            z = l[j*64:(j+1)*64]
            gram = z @ z.T
            tri = gram[np.triu_indices(64, 1)]
            # Effective rank from the centered covariance participation ratio.
            a = z - z.mean(0)
            gram = a @ a.T
            data[c] = dict(top=int(wins[j].sum()), twoWay=score["data"][c]["twoWay"],
                           sceneRMSE=score["data"][c]["median"],
                           duplicatePairs=int((tri >= .90).sum()), medianShapeDistance=float(np.median(1. - tri)),
                           effectiveRank=float(np.trace(gram)**2 / np.sum(gram**2)),
                           nearestRGB=float(np.median(nearest[i, j])), minRGB=float(np.min(nearest[i, j])),
                           review=int((rank[j] >= cutoff[c]).sum()), peak=float(rank[j].max()),
                           medianSimilarity=float(np.median(rank[j])))
        details[name] = [dict(label=LABELS[t // 64], seed=IDS[t % 64], slot=t % 64, top=int(wins.flat[t]),
                              closest=records[k % n][0], crop=records[k % n][3], flip=bool(k >= n),
                              luma=float(broad[t, k]), band=float(detail[t, k]), score=float(rank.flat[t]),
                              nearestRGB=float(nearest[i].flat[t]), review=bool(rank.flat[t] >= cutoff[LABELS[t // 64]]))
                         for t, k in enumerate(index)]
        summary[name] = dict(input=inp, frameDigest=score["pixel"], sourceSet=folder.name, classes=data,
                             topOutsideReview=sum(q["top"] for q in details[name] if not q["review"]),
                             gains=int((wins > reference_wins).sum()), losses=int((wins < reference_wins).sum()),
                             crossLabelRMS=score["cross"], exact=int((nearest[i] == 0).sum()),
                             nearestHalfA=int(part_a.sum()), top=int(wins.sum()), topVsAligned=interval(wins-reference_wins))
    for k, v in byarm.items():
        summary[k]["similarityVsAligned"] = interval(v["rank"] - byarm[BASE]["rank"])
        summary[k]["sameSeedLumaVsAligned"] = float(np.median((v["luma"] * byarm[BASE]["luma"]).sum(1)))
        item = summary[k]
        print(k, item["top"], "delta", item["topVsAligned"], "vs A", item["nearestHalfA"],
              "cats/dogs [review, RGB error, shape distance, rank]",
              [[r["review"], round(r["nearestRGB"], 2), round(r["medianShapeDistance"], 3), round(r["effectiveRank"], 1)]
               for r in item["classes"].values()], flush=True)
    half = {}
    if "Half A 4k" in byarm and "Half B 4k" in byarm:
        a, b = (byarm[name]["halfA"].astype(int) for name in ("Half A 4k", "Half B 4k"))
        half = dict(closerToOwn=int((a > b).sum()), closerToOpposite=int((a < b).sum()),
                    preferAUnderBoth=int((a * b).sum()), preferBUnderBoth=int(((1 - a) * (1 - b)).sum()),
                    nearestHalfADelta=interval(a-b), groups=[len(u) for u in half_groups])
        print("Half comparison for the same seeds and labels", half, flush=True)
    report = dict(arms=summary, thresholds=cutoff, sources=len(bank), records=999, pairedHalfPreference=half,
                  method=("64 shared Gaussian seeds for two labels. Top-1 uses the upstream screening classifier. "
                          "Intervals are mean deltas with 95% paired seed bootstrap limits. Shape uses centered "
                          "24x16 luma. Review rank equals 70% shape correlation and 30% 48x32 high-pass luma "
                          "correlation against same-label train crops and mirrors. The cutoff is the 95th percentile "
                          "of nearest other-group scores for accepted train portraits per class. RGB uses either class. "
                          "The bank includes photos outside some adaptation runs. A high score flags resemblance, "
                          "not copying. Small fragments, warp and blending may evade this screen. Scores are "
                          "diagnostic for these fixed fits and seeds, without independent human labels."))
    signature = sha((digest(Path(__file__)) + "".join(q["frameDigest"] for q in summary.values())).encode())[:12]
    out = Z / ("pet-review-" + signature)
    assert out.resolve() == out and out.drive.upper() == "E:"
    out.mkdir(exist_ok=True)
    for f in ("COMMONS-CREDITS.txt", "TF-FLOWERS-CREDITS.txt", "LICENSE-Metadata.txt"):
        src = arms[BASE][4] / f
        assert all(digest(item[4] / f) == digest(src) for item in arms.values())
        fixed(out / f, src.read_bytes())
    panels(out, arms, ref, byarm)
    fixed(out / "cases.json", details)
    fixed(out / "scores.json", report)
    print("Thresholds", cutoff, "Output", out, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extra", nargs="*", default=[])
    audit(parser.parse_args().extra)
