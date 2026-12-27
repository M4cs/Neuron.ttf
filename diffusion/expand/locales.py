"""Compile opt-in multilingual dictionaries without touching the English core."""

from pathlib import Path
from argparse import ArgumentParser
from collections import defaultdict, Counter
from zipfile import ZipFile
from hashlib import sha256
import re
import json
import unicodedata

from build import HERE, OUT, read, write
from fallback import CHECK, WORDNET, FINGERPRINT, STOPWORDS, FILLER, WEAK, payload

LOCALES = ("es", "fr", "it", "pt", "de")
GRAMMAR = HERE.parent / "engine" / "relations.mjs"

# Determiners and common requests are suppressed only under an explicit
# language marker. Otherwise English typo recovery can turn "eine" into wine.
SKIP = {
    "es": """el la los las lo un una unos unas a al del de para por es son se que mi mis su sus le les hay está están muy sin elige quiero como más dibujo dibuja dibújame haz hazme por favor un bonito bonita lindo linda feliz nuevo nueva grande pequeño con su al lado viendo este esta estos estas cual puedes mostrar muestra imagen foto arte pintura retrato""",
    "fr": """un une le la les l de des d du au aux en à sur y avec est sont qui que par dans mes mon ma ton ta ce cet cette ces très petit petite jolie joli mignon mignonne imagine dessine dessinez dessin photo art image affiche portrait montre fais moi plaît s il vous merci je veux voudrais tu peux""",
    "it": """un uno una il lo la gli le l i da di del della delle dei degli d a al alla con in nel nella che è sono si per sul molto bello bella carino carina mio mia questo questa simpatico simpatica disegna disegnami crea mostra voglio vorrei per favore immagine ritratto arte foto""",
    "pt": """um uma uns umas o a os as de do da dos das d à no na em para por que é são está estão seu sua seus suas meu minha muito lindo linda fofo fofa bonito bonita desenhe desenha quero por favor mostre faça imagem foto desenho arte esse essa este esta""",
    "de": """der den die das dem des ein eine einen einer einem eines ich mir mein meine man und oder mit auf im am zum zur dort sehr von zu vor es ist sind bitte gerne will möchte mach mache zeichne erstelle zeig zeige ein Bild von Foto Bild Darstellung Szene als bei an aus durch für um kleiner kleines kleinen groß großem schönes schöner schöne niedlich süß lustig gerade sitzt steht geht läuft liegt und sie er aber noch hat""",
}


def fold(raw):
    raw = raw.casefold().replace("œ", "oe").replace("æ", "ae")
    letters = unicodedata.normalize("NFD", raw)
    simple = "".join(k for k in letters if not unicodedata.combining(k))
    return " ".join(re.findall("[a-z]+", simple))


def forms(raw, lang):
    for piece in raw.split(","):
        if not piece.strip():
            continue
        if piece.startswith("^"):
            assert lang == "de"
            for end in ("", "e", "em", "en", "er", "es"):
                yield fold(piece[1:] + end)
        else:
            yield fold(piece)


def sources():
    for number, line in enumerate(
        (HERE / "data" / "locales.txt").read_text(encoding="utf-8-sig").splitlines(), 1
    ):
        if not line or line.startswith("#"):
            continue
        cells = line.split("|")
        if len(cells) != 6:
            raise ValueError(f"Line {number}: expected a label followed by five columns")
        name, *translations = cells
        for language, raw in zip(LOCALES, translations):
            for term in forms(raw, language):
                if term:
                    yield language, term, name


def reference(english, grammar):
    labels = {item[0]: f"o{i}" for i, item in enumerate(english["objects"])}
    for key, prefix in [("scenes", "s"), ("lights", "l"), ("colors", "c")]:
        labels.update({prefix + "." + term: prefix + str(i) for i, term in enumerate(english[key])})
    relations = re.findall(r"""layout\s*\(\s*['"]([^'"]+)['"]""", grammar)
    assert relations[:3] == ["solo", "beside", "driving"], relations
    assert len(set(relations)) == len(relations)
    labels.update({"r." + term.replace(" ", "-"): "r" + str(i) for i, term in enumerate(relations)})
    labels.update({"q.two": "q0", "q.three": "q1", "z.small": "z0", "z.large": "z1"})
    return labels, relations


def english_words(archive):
    if sha256(archive.read_bytes()).hexdigest() != FINGERPRINT:
        raise ValueError("Expected WordNet 3.0.")
    words = set(STOPWORDS) | FILLER | WEAK
    with ZipFile(archive) as z:
        for pos in ("noun", "verb", "adj", "adv"):
            for header in ["index." + pos, pos + ".exc"]:
                for line in z.read("wordnet/" + header).decode("utf-8").splitlines():
                    if line and not line.startswith(" "):
                        words.add(fold(line.split()[0]))
    words.update(
        """la un une au les der die des ein eine and sex mit von auf als im we the who how than an
        want i not do why hello french german italian spanish portuguese for want blue alba which no many me
        plus ten six guess free next each make own his sort love cat its little can our cute son everything
        top best old flag above next beach sail pixel all every huge small food lol online air joy led ok
        she food man god gin lost great son top things very far all two three four go can yet yes with
        god cat arm half de el et da den del il er en la los las in die das air ne or dna see for
        most familiar hey line rpg like yup lol to and zoo yet solo us men tap him kid looks all come
        big maybe got eat im never animals black want made nova hue super full golden your you love cool""".split()
    )
    for word in sorted(words):
        if word.endswith("s") or len(word) < 3 or " " in word:
            continue
        words.add(word + "s")
        if word.endswith("y"):
            words.add(word[:-1] + "ies")
        if word.endswith(("sh", "ch", "x")):
            words.add(word + "es")
    return words


def protected(core, tail, grammar):
    # Only static source names are needed. Do not load a built parser.
    prior = set(core["words"]) | set(tail) | {"india", "tropical"}
    for literal in re.findall(r"""['"]([a-zA-Z0-9 |'-]+)['"]""", grammar):
        for part in literal.split("|"):
            term = fold(part)
            if term:
                prior.add(term)
    for row in core["objects"]:
        prior.add("icon of " + fold(row[0]))
    for area in core["scenes"]:
        prior.add("scene of " + fold(area))
    return prior


def blocks(phrase):
    parts = phrase.split()
    return (" ".join(parts[i:j]) for i in range(len(parts)) for j in range(i + 1, len(parts) + 1))


def compile_terms(archive=WORDNET, grammar_source=GRAMMAR, out=OUT):
    english = read(OUT / "vocab.json")
    tail = read(OUT / "fallback.json")
    grammar = grammar_source.read_text(encoding="utf-8-sig")
    labels, relations = reference(english, grammar)
    english_known = english_words(archive)
    prior = protected(english, tail, grammar)
    locale = {lang: {} for lang in LOCALES}
    collisions = defaultdict(set)
    per_locale = defaultdict(set)
    names = defaultdict(set)
    for lang, term, name in sources():
        if name not in labels:
            raise KeyError((lang, term, name))
        if len(term) > 56 or len(term.split()) > 10:
            raise ValueError((lang, term))
        code = labels[name]
        per_locale[lang, term].add(code)
        collisions[term].add(code)
        names[lang, term].add(name)
    internal = [
        (lang, term, sorted(names[lang, term]))
        for (lang, term), codes in per_locale.items()
        if len(codes) > 1
    ]
    if internal:
        raise ValueError(internal)
    shared = {}
    skipped = defaultdict(list)
    for (lang, term), codes in sorted(per_locale.items()):
        code = next(iter(codes))
        locale[lang][term] = [code, 1]
    for term, codes in sorted(collisions.items()):
        if len(codes) > 1:
            skipped["different meanings"].append(term)
        elif len(term) < 3:
            skipped["short"].append(term)
        elif any(key in prior for key in blocks(term)):
            skipped["English engine"].append(term)
        elif term in english_known or all(t in english_known for t in term.split()):
            skipped["English phrase"].append(term)
        else:
            shared[term] = [next(iter(codes)), 1]
    costs = Counter()
    for term in shared:
        head, n = payload(term)
        costs[head] += n
    assert max(costs.values()) < 58000
    ignore = {lang: sorted(set(fold(words).split()) - set(locale[lang])) for lang, words in SKIP.items()}
    bundle = dict(
        shared=shared,
        locales=locale,
        ignore=ignore,
        postpositive=["es", "fr", "it", "pt"],
        markers={"lang" + lang: lang for lang in LOCALES},
        relations=relations,
    )
    out.mkdir(exist_ok=True, parents=True)
    CHECK.mkdir(exist_ok=True, parents=True)
    write(out / "languages.json", bundle)
    write(CHECK / "locale-audit.json", skipped)
    summary = dict(
        terms={lang: len(terms) for lang, terms in locale.items()},
        distinctForms=len(collisions),
        shared=len(shared),
        sharedKinds=dict(Counter(code[0] for code, _ in shared.values())),
        labels=len({code for rows in locale.values() for code, _ in rows.values()}),
        heldBack={reason: len(words) for reason, words in skipped.items()},
        heaviest=costs.most_common(3),
        sha256=sha256((out / "languages.json").read_bytes()).hexdigest(),
    )
    write(out / "languages-summary.json", summary)
    print(json.dumps(summary, indent=2))
    return bundle


if __name__ == "__main__":
    p = ArgumentParser()
    p.add_argument("--wordnet", type=Path, default=WORDNET)
    p.add_argument("--grammar", type=Path, default=GRAMMAR)
    p.add_argument("--out", type=Path, default=OUT)
    opts = p.parse_args()
    compile_terms(opts.wordnet, opts.grammar, opts.out)
