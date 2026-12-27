"""Exercise localized aliases with the real text parser. No neural projection.
Usage: python check_languages.py path/to/parser-output [--english prior-output]
"""

from collections import Counter
from pathlib import Path
from argparse import ArgumentParser
import sys
from build import HERE, OUT, read

sys.path.insert(0, str(HERE.parent / "engine"))
sys.dont_write_bytecode = True
from parse import Parser

# English reference and Spanish, French, Italian, Portuguese, German.
CASES = [
    [
        "a blue toad driving a red car",
        "un sapo azul conduciendo un coche rojo",
        "un crapaud bleu qui conduit une voiture rouge",
        "un rospo blu alla guida di una macchina rossa",
        "um sapo azul dirigindo um carro vermelho",
        "eine blaue Kröte fährt ein rotes Auto",
    ],
    [
        "a white cat and a black dog",
        "un gato blanco y un perro negro",
        "un chat blanc et un chien noir",
        "un gatto bianco e un cane nero",
        "um gato branco e um cachorro preto",
        "eine weiße Katze und ein schwarzer Hund",
    ],
    [
        "a green frog in the forest at night",
        "una rana verde en el bosque de noche",
        "une grenouille verte dans la forêt la nuit",
        "una rana verde nel bosco di notte",
        "uma rã verde na floresta à noite",
        "ein grüner Frosch im Wald bei Nacht",
    ],
    [
        "a robot playing a guitar",
        "un robot tocando una guitarra",
        "un robot qui joue de la guitare",
        "un robot che suona la chitarra",
        "um robô tocando um violão",
        "ein Roboter spielt Gitarre",
    ],
    [
        "a red dragon over a castle",
        "un dragón rojo por encima de un castillo",
        "un dragon rouge au dessus du château",
        "un drago rosso al di sopra di un castello",
        "um dragão vermelho acima de um castelo",
        "ein roter Drache über einer Burg",
    ],
    # The bare English compound 'blue birds' names a species. Use an
    # explicit color on the generic bird, as the translations ask for.
    [
        "two blue little birds",
        "dos pájaros azules",
        "deux oiseaux bleus",
        "due uccelli blu",
        "dois pássaros azuis",
        "zwei blaue Vögel",
    ],
    [
        "a cat holding a cup of coffee",
        "un gato sosteniendo una taza de café",
        "un chat qui tient une tasse de café",
        "un gatto che tiene una tazza di caffè",
        "um gato segurando uma xícara de café",
        "eine Katze hält eine Kaffeetasse",
    ],
    [
        "an astronaut riding a horse",
        "un astronauta montando un caballo",
        "un astronaute qui chevauche un cheval",
        "un astronauta che cavalca un cavallo",
        "um astronauta montando um cavalo",
        "ein Astronaut reitet auf einem Pferd",
    ],
]


def inspect(alias, code, parser, lang):
    kind = code[0]
    index = int(code[1:])
    v = parser.vocab
    if kind == "z":
        return None
    phrase = (
        alias
        if kind not in ("r", "c")
        else ("robot " + alias + " tiger" if kind == "r" else "robot " + alias)
    )
    if kind == "q":
        phrase += " robot"
    if lang:
        phrase = "lang" + lang + " " + phrase
    result = parser.parse(phrase)[:11]
    if kind == "q":
        return [result[3], result[5], result[7]].count(v["objects"].index("robot") + 1) == index + 2
    if kind == "o":
        return result[3] == index + 1 and result[5] == 0 and result[7] == 0
    if kind == "r":
        return result[-1] == index
    if kind == "s":
        return result[-2] == index + 1
    if kind == "c":
        return result[2] == index + 1
    if kind == "l":
        return result[-3] == index + 1 + len(v["scenes"])
    return False


def evaluate(dir, prior=None, domains=False):
    parser = Parser(dir)
    v = parser.vocab
    bundle = v.get("languages") or read(OUT / "languages.json")
    summary = Counter()
    misses = []
    for lang, entries in [("", bundle["shared"]), *bundle["locales"].items()]:
        for term, (ref, _) in entries.items():
            code = ref
            if ref.startswith("r"):
                relation = bundle["relations"][int(ref[1:])]
                code = "r" + str(
                    next(i for i, entry in enumerate(v["relations"]) if entry["name"] == relation)
                )
            success = inspect(term, code, parser, lang)
            if success is None:
                continue
            name = lang or "shared"
            summary[name + "Checked"] += 1
            if success:
                summary[name + "Correct"] += 1
            else:
                misses.append((name, term, code))
    if domains:
        source = read(OUT / "vocab.json")
        for term, (code, rank) in read(OUT / "domain-words.json").items():
            index = int(code[1:])
            name, group = (
                (source["objects"][index][0], "objects")
                if code[0] == "o"
                else (source["scenes"][index], "scenes")
            )
            expected = code[0] + str(v[group].index(name))
            summary["domainsChecked"] += 1
            if inspect(term, expected, parser, ""):
                summary["domainsCorrect"] += 1
            else:
                misses.append(("domain", term, code))
            if rank == 6:
                summary["weakChecked"] += 1
                if parser.parse("robot " + term)[:11] == parser.parse("robot")[:11]:
                    summary["weakCorrect"] += 1
                else:
                    misses.append(("weak", term, code))
    print("Alias checks", dict(summary), "misses", len(misses), misses[:30])
    wrong = []
    for english, *localized in CASES:
        reference = parser.parse(english)
        for lang, prompt in zip(("es", "fr", "it", "pt", "de"), localized):
            raw = "lang" + lang + " " + prompt
            actual = parser.parse(raw)
            if actual != reference:
                wrong.append((english, raw, parser.explain(english), parser.explain(raw)))
    print(len(CASES) * 5, "composition comparisons,", len(wrong), "differences")
    for item in wrong[:12]:
        print(item)
    if prior:
        previous = Parser(prior)
        diffs = []
        n = 0
        for dictionary in [previous.vocab.get("words", {}), previous.vocab.get("fallback", {})]:
            for word in dictionary:
                original = previous.parse(word)[:11]
                now = parser.parse(word)[:11]
                n += 1
                if original != now:
                    diffs.append((word, original, now))
        print("English checks:", n, "differences:", len(diffs), diffs[:10])
        assert not diffs
    return misses, wrong


if __name__ == "__main__":
    p = ArgumentParser()
    p.add_argument("directory", type=Path)
    p.add_argument("--english", type=Path)
    p.add_argument(
        "--domains", action="store_true", help="Also verify optional domain terms and weak suppression."
    )
    args = p.parse_args()
    a, b = evaluate(args.directory, args.english, args.domains)
    assert not a and not b
