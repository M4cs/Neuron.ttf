"""Reproducibility tests for the frozen expansion. Run python tests.py.

The optional --benchmark measures dictionary recovery under synthetic typing
errors. It does not inspect the separately held-out natural-language prompts.
"""

from collections import Counter
from hashlib import sha256
import base64
import json
import random
import re
import sys
import unittest

from build import BASE, OUT, HERE, read, normalize
from fallback import payload

FROZEN = {
    "languages.json": "d6ca07005aa7f53bda25383488a832259b287b3e2d40936b8e7feee5b22421eb",
    "domain-words.json": "9414cd4e52e49eff68ac22a5d58eeda029be128f2755bf273988e3cb0465a08d",
    "vocab.json": "ffaf5ddaee1b0d526e68965bda58639f59c84ca0a111f0bca79d141836dbcff1",
    "shapes.json": "18265d67072f8d4e1bd58ecdc136c7fdfa8c5b53f0c2fb3048e2be17964008a7",
    "extra84.json": "e1e69ae128ac9995166c43a00f5e14240318e4048ba6de185a827e3879a09267",
    "fallback.json": "8c5149fc8e0473eb41787a27072d4d6be67fef6da737a9304fbb5024f4d64c9d",
}


class Expansion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = read(OUT / "vocab.json")
        cls.labels = cls.v["objects"]
        cls.core = cls.v["words"]
        cls.extra = read(OUT / "fallback.json")
        cls.names = [obj[0] for obj in cls.labels]
        cls.base = read(BASE / "vocab.json")

    def test_frozen(self):
        for name, digest in FROZEN.items():
            self.assertEqual(sha256((OUT / name).read_bytes()).hexdigest(), digest, name)

    def test_compatible(self):
        self.assertEqual(len(self.labels), 1950)
        self.assertEqual(len(set(self.names)), 1950)
        self.assertEqual(self.labels[:1099], self.base["objects"])
        for group in ("colors", "scenes", "lights", "weathers"):
            self.assertEqual(self.v[group], self.base[group])
        self.assertEqual(self.names[1099:1101], ["convertible", "toad"])
        for i, name in enumerate(self.names):
            terms = [normalize(name), "icon of " + normalize(name)]
            self.assertTrue(any(self.core.get(k, [None])[0] == "o" + str(i) for k in terms), name)
        for term, target in [
            ("car", "automobile"),
            ("frog", "frog"),
            ("toad", "toad"),
            ("golden retriever", "golden-retriever"),
            ("coffee mug", "coffee-mug"),
        ]:
            self.assertEqual(self.core[term][0], "o" + str(self.names.index(target)))

    def verify_shapes(self, shapes, resolution):
        distinct = set()
        for name, (n, palette, payload_b64) in shapes.items():
            self.assertEqual(n, resolution, name)
            self.assertTrue(2 <= len(palette) <= 8, name)
            self.assertTrue(all(len(rgb) == 3 and all(0 <= ch <= 255 for ch in rgb) for rgb in palette), name)
            indices = base64.b64decode(payload_b64, validate=True)
            self.assertEqual(len(indices), n * n, name)
            self.assertLessEqual(max(indices), len(palette), name)
            self.assertLess(indices.count(0), 0.9 * n * n, name)
            identity = (payload_b64, tuple(map(tuple, palette)))
            self.assertNotIn(identity, distinct, name)
            distinct.add(identity)

    def test_drawings(self):
        full = read(OUT / "shapes.json")
        base = read(BASE / "shapes.json")
        self.assertEqual(set(self.names), set(full))
        for name, obj in base.items():
            self.assertEqual(full[name], obj, name)
        self.verify_shapes(full, 48)
        extra = read(OUT / "extra84.json")
        self.assertEqual(set(extra), set(self.names[1099:]))
        self.verify_shapes(extra, 84)
        hd = OUT / "shapes84.json"
        if hd.exists():
            corpus = read(hd)
            self.assertEqual(set(corpus), set(self.names))
            for name, obj in extra.items():
                self.assertEqual(corpus[name], obj, name)
            self.verify_shapes(corpus, 84)

    def test_sources(self):
        rows = read(OUT / "inventory.json")
        self.assertEqual([row["name"] for row in rows], self.names[1099:])
        self.assertEqual(Counter(row["source"] for row in rows), {"studio": 669, "fluent": 182})
        data = HERE / "data"
        self.assertEqual(
            set(row["key"] for row in rows if row["source"] == "fluent"),
            set(read(data / "fluent-extra.json")),
        )
        self.assertIn(b"Microsoft Corporation", (data / "Fluent-LICENSE.txt").read_bytes())
        self.assertIn(b"WordNet 3.0 Copyright 2006", (data / "WordNet-LICENSE.txt").read_bytes())

    def test_prefixes_and_references(self):
        self.assertEqual(len(self.core), 35333)
        self.assertEqual(len(self.extra), 120673)
        self.assertFalse(set(self.core) & set(self.extra))
        self.assertEqual(
            Counter(rank for _, rank in self.extra.values()), {3: 3455, 4: 69422, 5: 46646, 6: 1150}
        )
        symbols = {
            short: len(self.v[k])
            for short, k in [
                ("o", "objects"),
                ("c", "colors"),
                ("s", "scenes"),
                ("w", "weathers"),
                ("l", "lights"),
            ]
        }
        symbols.update(q=2, p=5, z=2)
        costs = Counter()
        for source in (self.core, self.extra):
            for term, (code, rank) in source.items():
                self.assertTrue(re.fullmatch(r"[a-z0-9]+(?: [a-z0-9]+)*", term), term)
                self.assertIn(rank, range(3) if source is self.core else range(3, 7))
                self.assertTrue(0 <= int(code[1:]) < symbols[code[0]], term)
                head, amount = payload(term)
                costs[head] += amount
                if source is self.extra:
                    words = term.split()
                    for i in range(len(words)):
                        for j in range(i + 1, len(words) + 1):
                            self.assertNotIn(" ".join(words[i:j]), self.core, term)
        self.assertLessEqual(max(costs.values()), 57800)

    def test_optional_lexicons(self):
        from locales import blocks
        from domains import TAXONOMIES, TZ_FILES, static_text

        for name, expected in TZ_FILES.items():
            self.assertIn("This file is in the public domain", static_text(HERE / "data" / name, expected))
        terms = read(OUT / "domain-words.json")
        packs = read(OUT / "domains.json")
        self.assertEqual(set(packs), set(TAXONOMIES))
        self.assertEqual(len(terms), 3951)
        self.assertEqual(sum(map(len, packs.values())), len(terms))
        self.assertEqual({k: v for group in packs.values() for k, v in group.items()}, terms)
        locales = read(OUT / "languages.json")
        self.assertEqual(set(locales["locales"]), {"es", "fr", "it", "pt", "de"})
        self.assertEqual(len(locales["shared"]), 4046)
        prior = set(self.core) | set(self.extra)
        for key, value in locales["shared"].items():
            self.assertFalse(any(term in prior for term in blocks(key)), key)
            matches = [group[key] for group in locales["locales"].values() if key in group]
            self.assertTrue(matches and all(t == value for t in matches), key)
        for group in locales["locales"].values():
            prior.update(term for key in group for term in blocks(key))
        for key, (code, rank) in terms.items():
            self.assertFalse(any(term in prior for term in blocks(key)), key)
            self.assertIn(rank, (4, 5, 6))
            limit = {"s": len(self.v["scenes"]), "o": len(self.labels)}[code[0]]
            self.assertIn(int(code[1:]), range(limit))
        costs = Counter()
        for key in set(self.extra) | set(terms):
            prefix, size = payload(key)
            costs[prefix] += size
        self.assertLess(max(costs.values()), 58000)

    def test_request_words(self):
        for term in "drawing drawings image images art artwork paint print pixel picture render rendering prompt please draw sketch create generate entire technical generic illustration photograph photo painted a an my with riding driving holding wearing playing".split():
            self.assertNotIn(term, self.core)
            self.assertNotIn(term, self.extra)


def benchmark():
    """Perturb one-word canonical labels. The examples are generated, not user data."""
    v = read(OUT / "vocab.json")
    core = v["words"]
    both = core | read(OUT / "fallback.json")
    rng = random.Random(173)
    chars = "abcdefghijklmnopqrstuvwxyz"
    keyboard = {
        letter: (col + offset, row)
        for row, (offset, line) in enumerate([(0, "qwertyuiop"), (0.25, "asdfghjkl"), (0.75, "zxcvbnm")])
        for col, letter in enumerate(line)
    }
    # Draw a neighbor from any of the eight grid positions around a key.
    adjacent = {
        a: [b for b, (x, y) in keyboard.items() if b != a and abs(x - i) <= 1.25 and abs(y - j) <= 1]
        for a, (i, j) in keyboard.items()
    }
    scores = {}

    def score(group, term, dest):
        bucket = scores.setdefault(group, Counter())
        bucket["samples"] += 1
        for name, mapping in [("core", core), ("combined", both)]:
            code = mapping.get(term, [None])[0]
            if code == dest:
                bucket[name + "Correct"] += 1
            elif code is not None:
                bucket[name + "Wrong"] += 1

    for i, (label, *_) in enumerate(v["objects"]):
        code = "o" + str(i)
        if not re.fullmatch("[a-z]{4,15}", label) or core.get(label, [None])[0] != code:
            continue
        j = rng.randrange(len(label))
        score("delete", label[:j] + label[j + 1 :], code)
        score("repeat", label[:j] + label[j] + label[j:], code)
        substitutions = [k for k in range(len(label) - 1) if label[k] != label[k + 1]]
        if substitutions:
            t = rng.choice(substitutions)
            score("transpose", label[:t] + label[t + 1] + label[t] + label[t + 2 :], code)
        k = rng.randrange(len(label))
        score("nearby", label[:k] + rng.choice(adjacent[label[k]]) + label[k + 1 :], code)
        j = rng.randrange(len(label) + 1)
        score("insert", label[:j] + rng.choice(chars) + label[j:], code)
    for length in (4, 6, 9):
        for _ in range(3000):
            term = "".join(rng.choices(chars, k=length))
            score("noise" + str(length), term, None)
    print(json.dumps(scores, indent=2, sort_keys=True))


if __name__ == "__main__":
    if "--benchmark" in sys.argv:
        benchmark()
    else:
        unittest.main()
