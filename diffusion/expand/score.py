"""Blind semantic-selection benchmark for an engine/parse.py output directory.

Examples:
  python score.py ../newxl/out --out check/newxl-score.json
  python score.py ../staged/out --fallback out/fallback.json --out check/staged-score.json

Only nonblank parser outputs can score. Prompt terms are consulted solely to
exclude automatic backdrops and identify the pre-layout name of a selected
interaction variant. Color, seed, weather proxies, layout and incidental props
never earn a main hit. This evaluates conditioning, not image quality.
"""

from argparse import ArgumentParser
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import json
import re
import sys
import unicodedata

HERE = Path(__file__).resolve().parent
ENGINE = HERE.parent / "engine"
sys.path.insert(0, str(ENGINE))
sys.dont_write_bytecode = True
from parse import Parser

DEFAULT_GOLD = HERE / "check" / "holdout-labels.json"
GOLD_SHA = "24d8f62b28a3faf3ae02bfb42bdb788698c18c5fc92b921f6e7ae2f0c3722db5"

# Pose variants with a more specific acquired class name. A racer is a car,
# but a car does not become a racer in the reverse direction.
VARIANTS = {
    "convertible": ("automobile",),
    "open-racer": ("racing-car", "sports-car", "automobile"),
    "open-truck": ("pickup-truck", "truck"),
    "open-motorboat": ("motor-boat", "boat"),
    "open-motorcycle": ("motorcycle",),
    "open-biplane": ("biplane", "airplane"),
    "open-spaceship": ("spaceship", "rocket"),
    "open-tractor": ("tractor",),
    "open-tank": ("tank",),
    "open-rowboat": ("rowboat",),
    "open-cart": ("shopping-cart",),
    "open-sled": ("sled",),
    "action-scooter": ("kick-scooter",),
    "action-drum-kit": ("drum-set", "drum"),
    "action-teacup": ("teacup-without-handle",),
    "action-keyboard": ("musical-keyboard",),
    "action-arcade-cabinet": ("arcade-machine",),
    "action-dinosaur": ("dinosaur",),
}


def read(path):
    return json.loads(path.read_bytes())


def options():
    p = ArgumentParser(description=__doc__)
    p.add_argument("directory", type=Path, help="Contains Parser.ttf, Parser.json and vocab.json.")
    p.add_argument("--gold", type=Path, default=DEFAULT_GOLD)
    p.add_argument("--fallback", type=Path, help="Optional raw fallback.json used by this parser.")
    p.add_argument(
        "--fallback-vocab",
        type=Path,
        default=HERE / "out" / "vocab.json",
        help="Label indices used by fallback.json.",
    )
    p.add_argument("--out", type=Path, help="Optional full report including per-prompt decisions.")
    p.add_argument("--misses", action="store_true", help="Show missed concrete examples.")
    return p.parse_args()


def tokens(text):
    plain = unicodedata.normalize("NFD", text.lower())
    normalized = "".join(ch for ch in plain if not unicodedata.combining(ch))
    return re.findall("[a-z0-9]+", normalized)


def code_to_name(code, bank):
    key = {"o": "objects", "s": "scenes", "l": "lights", "w": "weathers", "c": "colors"}.get(code[0])
    if not key or not code[1:].isdigit():
        return None
    i = int(code[1:])
    if i >= len(bank.get(key, [])):
        return None
    value = bank[key][i]
    if isinstance(value, list):
        value = value[0]
    return value if key == "objects" else code[0] + "." + value


class Evidence:
    """Follow longest matches so a noun like 'space station' cannot also
    imply a space setting. Fallback phrases can only use unmatched spans."""

    def __init__(self, vocab, language=None, extra=None, extra_vocab=None):
        self.layers = []
        self.aliases = defaultdict(set)
        for item in vocab.get("overrides", []):
            if item.get("variant"):
                self.aliases[item["variant"]].add(item["object"])
        origin = (language or {}).get("words", {})
        for mapping, table in [(vocab.get("words"), vocab), (extra, extra_vocab)]:
            if not mapping:
                continue
            row = {}
            for term, value in mapping.items():
                if not isinstance(value, list) or not isinstance(value[0], str):
                    continue
                label = code_to_name(value[0], table)
                inherited = origin.get(term)
                if inherited and str(inherited[0]).startswith("w") and label and label.startswith("s."):
                    # A scene used as a weather palette proxy is not a
                    # literal request for that setting.
                    cue = code_to_name(inherited[0], language)
                    if cue and cue[2:] != label[2:]:
                        label = cue
                row[term] = label
            self.layers.append((row, max(len(k.split()) for k in row)))

    def read(self, text):
        parts = tokens(text)
        seen = set()
        for table, width in self.layers:
            i = 0
            while i < len(parts):
                for j in range(min(len(parts), i + width), i, -1):
                    phrase = " ".join(parts[i:j])
                    if phrase in table:
                        if table[phrase]:
                            seen.add(table[phrase])
                        parts[i:j] = ["!"] * (j - i)
                        i = j
                        break
                else:
                    i += 1
        return seen

    def subjects(self, names, seen):
        equivalents = set(names)
        for name in names:
            if name.startswith("action-"):
                equivalents.add(name[7:])
            equivalents.update(VARIANTS.get(name, ()))
            equivalents.update(self.aliases[name] & seen)
        return equivalents


def infer(parser, evidence, prompt):
    # [seed-hi, seed-lo, hue-A, subject-A, hue-B, subject-B, hue-C,
    # subject-C, palette-bank, setting, layout]
    values = parser.parse(prompt)[:11]
    if len(values) != 11:
        raise ValueError("Unexpected parser header")
    v = parser.vocab
    names = [v["objects"][values[k] - 1] for k in (3, 5, 7) if values[k]]
    bank, setting, layout = values[-3:]
    scene = "s." + v["scenes"][setting - 1] if setting else None
    light = "l." + v["lights"][bank - len(v["scenes"]) - 1] if bank > len(v["scenes"]) else None
    evidence_labels = evidence.read(prompt)
    counted = evidence.subjects(names, evidence_labels)
    if scene in evidence_labels:
        counted.add(scene)
    if light:
        counted.add(light)
    return dict(
        subjects=names,
        setting=scene,
        explicitSetting=scene in evidence_labels,
        light=light,
        layout=v["layouts"][layout]["name"],
        counted=sorted(counted),
    )


def score_item(item, result):
    accepted = set(item["acceptable"])
    counted = set(result["counted"])
    optional = [set(group) for group in item.get("secondary", [])]
    # Optional diagnostics have no influence on the main score. A hint
    # cannot count twice as both the same subject and its own companion.
    secondary = [{t for t in group if not t.startswith(("w.", "c."))} for group in optional]
    secondary = [group for group in secondary if group]
    primary = bool(counted.intersection(item["primary"]))
    hits = sorted(counted.intersection(accepted))
    return {
        **item,
        **result,
        "negative": not accepted,
        "hit": bool(hits),
        "primaryHit": primary,
        "matched": hits,
        "secondaryHits": sum(bool(group & (counted - accepted)) for group in secondary),
        "secondaryCount": len(secondary),
    }


def summarize(rows):
    total = len(rows)
    main = sum(r["hit"] for r in rows)
    primary = sum(r["primaryHit"] for r in rows)
    return dict(
        accepted=main,
        primary=primary,
        closeOnly=main - primary,
        total=total,
        percent=round(100 * main / total, 1) if total else None,
        selectedAny=sum(bool(r["counted"]) for r in rows),
        secondaryHits=sum(r["secondaryHits"] for r in rows),
        secondaryCount=sum(r["secondaryCount"] for r in rows),
    )


def run(opts):
    gold = read(opts.gold)
    if sha256(opts.gold.read_bytes()).hexdigest() != GOLD_SHA and opts.gold == DEFAULT_GOLD:
        # Permit CRLF checkout changes without permitting changed labels.
        canonical = (json.dumps(gold, ensure_ascii=False, indent=2) + "\n").encode()
        if sha256(canonical).hexdigest() != GOLD_SHA:
            raise ValueError("Frozen benchmark labels have changed")
    root = opts.directory
    parser = Parser(root)
    lang = read(root / "language.json") if (root / "language.json").exists() else None
    evidence = Evidence(
        parser.vocab,
        lang,
        read(opts.fallback) if opts.fallback else parser.vocab.get("fallback"),
        read(opts.fallback_vocab) if opts.fallback else parser.vocab,
    )
    rows = [score_item(q, infer(parser, evidence, q["prompt"])) for q in gold]
    positive = [row for row in rows if not row["negative"]]
    control = [row for row in rows if row["negative"]]
    concrete = [row for row in positive if not (row["vague"] or row["abstract"] or row["nonEnglish"])]
    flagged = [row for row in positive if row not in concrete]
    groups = {q["group"] for q in positive}
    summary = dict(
        concrete=summarize(concrete),
        allPositive=summarize(positive),
        flaggedPositive=summarize(flagged),
        negative=dict(abstained=sum(not row["counted"] for row in control), total=len(control)),
        group={k: summarize([q for q in positive if q["group"] == k]) for k in sorted(groups)},
    )
    meta = dict(
        promptCount=len(gold),
        goldSha256=sha256(opts.gold.read_bytes()).hexdigest(),
        fontSha256=sha256((root / "Parser.ttf").read_bytes()).hexdigest(),
        vocabSha256=sha256((root / "vocab.json").read_bytes()).hexdigest(),
    )
    if opts.fallback:
        meta["fallbackSha256"] = sha256(opts.fallback.read_bytes()).hexdigest()
    print(json.dumps(dict(metadata=meta, summary=summary), indent=2))
    if opts.out:
        opts.out.parent.mkdir(parents=True, exist_ok=True)
        opts.out.write_bytes(
            (
                json.dumps(dict(metadata=meta, summary=summary, rows=rows), indent=2, ensure_ascii=False)
                + "\n"
            ).encode()
        )
    if opts.misses:
        for row in concrete:
            if not row["hit"]:
                print(row["id"], row["prompt"], "=>", ", ".join(row["counted"]) or "(blank)")
    return summary


if __name__ == "__main__":
    run(options())
