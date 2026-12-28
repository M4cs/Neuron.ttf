"""Private, fixed-data pet adaptation. Run --prepare on CPU before --until 4000.

The second invocation --until 12000 resumes the same native training stream.
Keep the entire input and output folders on the study volume. No runtime model
or website files are changed. Run from the varphoto directory with Python -B.
"""
import argparse
from collections import Counter
import io
import json
import os
from pathlib import Path
import shutil

from data import np, read, sha

STORE = Path(os.environ.get("NEURON_STORE", "E:/Glyphs/Neuron-Research"))
ZONE = STORE / "portrait"
SRC = STORE / "pd12/focused"
BASE = ZONE / "study"
INPUT = ZONE / "mix-input-v1"
TARGET = ZONE / "mix-pets-v1"
PET = ("cat", "dog")
MASS = {"aligned": .75, "context": .25}
CC0 = "https://creativecommons.org/publicdomain/zero/1.0/"
METHOD = ("Class-balanced pet adaptation from control1. Within each class draw 75% "
          "of probability from 194 accepted alignments and 25% from the remaining "
          "805 training records. Weight each image by group size ** -0.6 separately "
          "within each (class, stratum). The native trainer's fixed aligned-only "
          "description does not describe this mixed run. This protocol and the "
          "per-class stratum summaries in run.json identify the actual training mix.")
PINS = {
    "portrait/pupil3/run.json": "0b8612467b9363d48b510668d7187c3fa8029d2e8af551599a06735ff5f353b0",
    "pd12/ready/rows.json": "655c062551b40f758d94ed13d2a6c893e9571d29d651ba732a3c633b02c7d045",
    "pd12/focused/index.json": "8404eb39afa532cc7a432c246f2d11ba073f0be5dba439fce5d1de892e775d48",
    "pd12/focused/rows.json": "0e68e88851b6a8a97f6adad3072796f4df3ad5d4b42a7107e656c7e337306a0a",
    "pd12/focused/CREDITS.txt": "005fbc9b94b59091de91c6395062d0d69cb87540d6aa3b13a0a909ef5ad58baa",
    "pd12/focused/LICENSE-Metadata.txt": "4531a67d443284d93ffed0803df5b10634aff21c3d77e381f2d48af01d875868",
}


def require(ok, detail):
    if not ok:
        raise ValueError(f"mix-pets-v1 verification failed: {detail}")


def digest(path):
    return sha(path.read_bytes())


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=1) + "\n").encode()


def fixed(path, payload):
    """Create exclusively or verify the previous contents. Never repair in place."""
    require(path.resolve() == path, path)
    if not isinstance(payload, bytes):
        payload = encoded(payload)
    if not path.exists():
        with path.open("xb") as stream:
            stream.write(payload)
    require(digest(path) == sha(payload), path)


def inputs():
    """Audit the original split and full array. Only training rows are transformed."""
    for key, expected in PINS.items():
        require(digest(STORE / key) == expected, key)
    cfg = read(ZONE / "pupil3/run.json")
    require(digest(Path(__file__).with_name("portrait.py")) == cfg["program"], "trainer")
    parent = STORE / "vista/refine/control1"
    require(cfg["parent"] == read(parent / "frozen.json")["teacher"]
            == digest(parent / "teacher.pt"), "teacher")
    meta = read(SRC / "index.json")
    require(digest(SRC / "audit.json") == meta["audit"] and meta["license"] == CC0, "audit")
    allrows = read(SRC / "rows.json")
    original = read(STORE / "pd12/ready/rows.json")
    for row, old in zip(allrows, original):
        keys = ("index", "record", "category", "sha256", "split")
        require(all(row[k] == old[k] for k in keys), "original source identity")
        if old["split"] == "test":
            require(row["resized"] == old["resized"], "held crop")
    require(all(r["split"] == "train" for r in allrows[len(original):]), "added split")
    pixels = np.load(SRC / "pixels.npy", mmap_mode="r", allow_pickle=False)
    require(pixels.shape == (6463, 128, 192, 3) and pixels.dtype == np.uint8
            and sha(pixels) == meta["pixelHash"], "pixelHash")
    for i, r in enumerate(allrows):
        require(i == r["index"] and r["license"] == CC0 and r["source"] == "Wikimedia Commons"
                and sha(pixels[i]) == r["resized"], f"row {i}")
    for field in ("record", "sha256", "resized", "large"):
        require(len({r[field] for r in allrows}) == len(pixels), field)
    test = [r for r in allrows if r["split"] == "test"]
    train = [r for r in allrows if r["split"] == "train"]
    require(len(test) == 685 and len(train) == 5778, "full split")
    require({r["group"] for r in train}.isdisjoint(r["group"] for r in test), "held groups")
    held = Counter(r["category"] for r in test if r["category"] in PET)
    require(held == {"cat": 55, "dog": 43}, "98 held pets")
    pet = {r["record"]: r for r in train if r["category"] in PET}
    require(Counter(r["category"] for r in pet.values()) == {"cat": 562, "dog": 437}, "train labels")
    require(len({r["group"] for r in pet.values()}) == 647, "pet groups")
    require(digest(BASE / "inputs.json") == cfg["inputs"], "study roster")
    aligned = read(BASE / "inputs.json")
    require(digest(ZONE / "order.json") == aligned["order"], "eye annotation order")
    frames = np.load(BASE / "raw.npy", allow_pickle=False)
    require(sha(frames) == aligned["sha"] and frames.shape == (223, 64, 96, 3)
            and frames.dtype == np.uint8, "study pixels")
    used, records, images = set(), [], []

    def append(r, x, kind):
        key = r["record"]
        require(key in pet and key not in used and r["split"] == "train", "source reuse")
        used.add(key)
        records.append(dict(source=key, group=r["group"], category=r["category"],
                            index=r["index"], resized=r["resized"], stratum=kind,
                            hash=sha(x), usable=True))
        images.append(x)

    require(len(aligned["inputs"]) == len(frames), "study shape")
    for row, x in zip(aligned["inputs"], frames):
        if row["usable"]:
            r = pet[row["source"]]
            require(row["hash"] == sha(x) and r["category"] == row["category"]
                    and r["group"] == row["group"], "aligned record")
            append(r, x, "aligned")
    require(Counter(r["category"] for r in records) == {"cat": 123, "dog": 71}, "aligned labels")
    # The original accepted order comes first. All other train IDs retain focused order.
    for key, r in pet.items():
        if key not in used:
            x = pixels[r["index"]].reshape(64, 2, 96, 2, 3).sum((1, 3), dtype="uint16")
            append(r, np.rint(x / 4).astype("uint8"), "context")
    require(used == set(pet) and len({r["hash"] for r in records}) == 999, "unique pet images")
    weak = Counter(r["category"] for r in records if pet[r["source"]]["viewScore"] < .7)
    require(weak == {"cat": 15, "dog": 16}, "framing")
    x = np.stack(images)
    marks = dict(inputs=records, sha=sha(x), order=aligned["order"], source="pd12/focused",
                 split="train", alignedRoster=cfg["inputs"], pixelHash=meta["pixelHash"],
                 excludedPetTest=dict(held), trainGroups=647, belowPreviousFramingThreshold=dict(weak))
    return cfg, marks, x


def balance(records):
    """Preserve portrait.prepare's inverse group-count exponent within each stratum."""
    ids, weights, summary = {}, [], {}
    for label in PET:
        ids[label] = [i for i, r in enumerate(records) if r["category"] == label]
        items = [records[i] for i in ids[label]]
        w = np.zeros(len(items), dtype="<f8")
        parts = {}
        for kind, mass in MASS.items():
            mask = np.array([r["stratum"] == kind for r in items])
            groups = [r["group"] for r in items if r["stratum"] == kind]
            m = np.unique(groups, return_inverse=True)[1]
            counts = np.bincount(m)[m]
            raw = counts ** (-.6)
            w[mask] = mass * (raw / raw.sum())
            require(abs(w[mask].sum() - mass) < 1e-12, kind)
            parts[kind] = dict(n=len(m), groups=len(set(groups)), mass=mass)
        require(abs(w.sum() - 1.) < 1e-12 and np.all(w > 0), label)
        summary[label] = dict(n=len(items), groups=len({r["group"] for r in items}),
                              maxWeight=float(w.max()), strata=parts, weights=sha(w))
        weights.append(w)
    return ids, weights, summary


def prepare():
    require(__debug__, "do not use optimized Python, the base trainer uses assertions")
    require(STORE == Path("E:/Glyphs/Neuron-Research") and STORE.resolve() == STORE
            and INPUT.resolve() == INPUT and TARGET.resolve() == TARGET, "study path")
    cfg, marks, x = inputs()
    options = dict(cfg["args"], inputs=INPUT.name, target=TARGET.name)
    ids, weights, summary = balance(marks["inputs"])
    # Reproduce portrait.plan without importing Torch or initializing CUDA.
    rng = np.random.default_rng(options["seed"])
    shape = (options["steps"], options["batch"] // 2)
    stream = np.concatenate([rng.choice(ids[k], shape, replace=True, p=w)
                             for k, w in zip(PET, weights)], axis=1).astype("<i8")
    require(stream.shape == (12000, 32), "stream shape")
    exposure = {}
    for step in (4000, 12000):
        used = stream[:step]
        counts = np.bincount(used.ravel(), minlength=len(x))
        exposure[str(step)] = dict(unique=int((counts > 0).sum()), assignments=int(counts.sum()),
                                   aligned=int(counts[:194].sum()), context=int(counts[194:].sum()))
    probability = np.zeros(len(x), dtype="<f8")
    for label, w in zip(PET, weights):
        probability[ids[label]] = w
    protocol = dict(args=options, parent=cfg["parent"], program=cfg["program"], pins=PINS,
                    method=METHOD, summary=summary, inputs=sha(encoded(marks)),
                    weights=sha(probability), weightFormat="Conditional on label, little-endian float64 in input order",
                    stream=sha(stream), plannedDraws=exposure, nativeStops=[4000, 12000],
                    resize="For context only, mean of each 2x2 RGB block rounded to nearest even uint8.",
                    limits=("Holdouts never enter the stream. The parent already saw many source images. "
                            "This changes framing, source coverage and sampling mass together. "
                            "31 general frames were below the earlier viewScore threshold. "
                            "This is a private experiment, not an independent generalization test."))
    if not INPUT.exists():
        require(shutil.disk_usage(ZONE).free > 256 * 2**20, "input storage")
        INPUT.mkdir()
    for name in ("CREDITS.txt", "LICENSE-Metadata.txt"):
        require(digest(BASE / name) == digest(SRC / name), name)
        fixed(INPUT / name, (SRC / name).read_bytes())
    fixed(INPUT / "inputs.json", marks)
    raw = io.BytesIO()
    np.save(raw, x, allow_pickle=False)
    fixed(INPUT / "raw.npy", raw.getvalue())
    fixed(INPUT / "weights.f64", probability.tobytes())
    fixed(INPUT / "protocol.json", protocol)
    print("Checked 194 aligned + 805 contextual records. Held out 55 cats, 43 dogs.", flush=True)
    print("Inputs", protocol["inputs"], "weights", protocol["weights"], flush=True)
    print("Stream", protocol["stream"], exposure, flush=True)
    return protocol, ids, weights


def train(until):
    protocol, ids, weights = prepare()
    args = argparse.Namespace(**protocol["args"])
    os.environ.setdefault("NEURON_PHOTO_PROFILE", "lumen")
    require(os.environ["NEURON_PHOTO_PROFILE"] == "lumen" and until in (4000, 12000), "run settings")
    os.environ["HF_HUB_OFFLINE"] = os.environ["TRANSFORMERS_OFFLINE"] = "1"
    import portrait as engine
    require(engine.ZONE == ZONE and engine.PET == PET and digest(Path(engine.__file__)) == protocol["program"],
            "native trainer")
    require(sha(engine.plan(ids, weights, args)) == protocol["stream"], "native scheduled draws")
    require(shutil.disk_usage(ZONE).free > 2 * 2**30, "checkpoint storage")
    if not TARGET.exists():
        TARGET.mkdir()
    note = TARGET / "mix-protocol.json"
    require(note.exists() or not any(TARGET.iterdir()), "unexpected target contents")
    require(all(f.resolve() == f for f in TARGET.iterdir()), "redirected training output")
    fixed(note, protocol)
    checkpoint = TARGET / f"ema-{until:05}.pt"
    resume = TARGET / "resume.pt"
    frozen = TARGET / "frozen.json"
    run = TARGET / "run.json"
    keys = ("args", "parent", "program", "summary", "inputs", "stream")

    def verify_run(path):
        info = read(path)
        require(all(info[k] == protocol[k] for k in keys), path)

    if run.exists():
        verify_run(run)
    if frozen.exists():
        verify_run(frozen)
        require(read(frozen)["checkpoint"] == digest(TARGET / "ema-12000.pt"), "final checkpoint")
    previous = 0
    if resume.exists():
        verify_run(run)
        state = engine.torch.load(resume, map_location="cpu", weights_only=True)
        previous = int(state["step"])
        require(state["parent"] == protocol["parent"] and (TARGET / f"ema-{previous:05}.pt").is_file()
                and 0 < previous <= args.steps and {"net", "ema", "opt", "rng"} <= state.keys(), "native resume")
        del state
    elif frozen.exists() or any(TARGET.glob("ema-*.pt")):
        raise ValueError("Missing native resume checkpoint")
    require(not frozen.exists() or previous == args.steps, "incomplete frozen run")

    class SavedFourThousand(Exception):
        pass

    original_prepare, original_monitor = engine.prepare, engine.monitor

    def mix(name, folder):
        require(name == INPUT.name and folder == TARGET, "run scope")
        X, order, _, _, fingerprint = original_prepare(name, folder)
        require(order == ids and fingerprint == protocol["inputs"], "native input order")
        return X, order, weights, protocol["summary"], fingerprint

    def stop(model, folder, step):
        original_monitor(model, folder, step)
        if step == 4000 and until == 4000:
            raise SavedFourThousand

    # Never shorten the schedule. Both native state saves precede the monitoring hook.
    if previous < until or (until == args.steps and not frozen.exists()):
        engine.prepare, engine.monitor = mix, stop
        try:
            engine.train(args)
        except SavedFourThousand:
            pass
        finally:
            engine.prepare, engine.monitor = original_prepare, original_monitor
    verify_run(run)
    require(checkpoint.is_file() and resume.is_file(), "missing native save")
    if until == args.steps:
        verify_run(frozen)
        require(read(frozen)["checkpoint"] == digest(checkpoint), "frozen checkpoint")
    state = engine.torch.load(resume, map_location="cpu", weights_only=True)
    require(state["parent"] == protocol["parent"] and state["step"] == max(previous, until), "step")
    fixed(TARGET / f"mix-{until:05}.json",
          dict(step=until, checkpoint=digest(checkpoint), run=digest(run), protocol=digest(note)))
    print(TARGET.name, "verified", checkpoint.name, "resume at", state["step"], flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--prepare", action="store_true", help="CPU-only, validate and freeze the mixed inputs")
    mode.add_argument("--until", type=int, choices=(4000, 12000), help="run or resume the native trainer")
    opt = cli.parse_args()
    if opt.prepare:
        prepare()
    else:
        train(opt.until)
