"""Compile an optional last-resort English dictionary, entirely offline.

The core dictionary is read-only. Each emitted fallback has one destination and
a confidence band. No substring matching, embedding service or model is used.
See SOURCES.md for data provenance, scope and trade-offs.
"""

from pathlib import Path
from argparse import ArgumentParser
from collections import Counter, defaultdict
from hashlib import sha256
from zipfile import ZipFile
from dataclasses import dataclass
from typing import NamedTuple
import re
import json
import unicodedata

from build import HERE, OUT, read, write, ACTIONS, STOP, HIDE, SKIP, DROP, MASS_NOUNS, plural

DATA = HERE / "data"
WORDNET = HERE.parent / "atlas" / "data" / "wordnet.zip"
CHECK = HERE / "check"
FINGERPRINT = "cbda5ea6eef7f36a97a43d4a75f85e07fccbb4f23657d27b4ccbc93e2646ab59"
TERM = re.compile(r"[a-z]+(?: [a-z]+){0,4}")
SOURCE_WORD = re.compile(r"[a-z]+(?:[-_][a-z]+){0,4}")
# Prefer a silent miss to hijacking ordinary conversation. Hand-authored
# expressive phrases are explicitly offered at the lowest confidence only.
STOPWORDS = (
    STOP
    | SKIP
    | DROP
    | ACTIONS
    | set(
        """
about abstract across active add adding aesthetically after again ahead ai air along alongside
also always am among and angle angled any anybody anyone anything anywhere aquatic as ask aspect
at atop away basic be beatific because been before beginner being beside best better beyond
black blue blur body both bottom briefly brightly brown but by camera cannot cant canvas cartoon
catlike character check climbing cloudy coffee color colored coloured comes comfy coming cooking
corner could couldn couple created creator crown cuddly cuteness d dark depicts did didnt
display do doesnt doglike doing done dont down drawn dream dude each effect either elevated else
emotion enormous enough entirely environment especially even event ever everybody everyone
everything exactly example examples except eyes face facing familiar famous fantastic few field
figure find fitted five flat floor focal focus font for four frame framed framing from further
game generated gently get give glorious glowing glowy go goal god goes going goofy got graphics
grey ground had hand has have hd he heading hello her hers herself hey high highres hills him
himself his horizontal i id ideas if imaginary imagine include includes individual inspired
involving isometric it itll its itself joke joy kinda know label last least left let letters
life lifelike lighting listening listens lmao lol long lot lots love lower magical majestic
makes making maybe mid miniature mood more morning moving much mug music musical myself
mysterious naturally near never newly next no nobody none nor not nothing now number objects off
often ok old on once onto or other out own painted painting part passing people per person
perspective pet pictured pink pixels place playful pop pose poster powerful previous print
product prompt purely purple put quite random raw rays reaction reading reads ready really red
reflected resolution result right round rushing sad same sample scary screen see send sentence
several shadow shape shaped she shoot shop should shows silly simply singing sky so softly
software sometimes somewhere sparkle spectacular stable stars stock story straight strict stuff
subject such suggesting sunset surrounded take taking tee tell text than thank thanks their them
theme then there they thing things think title to tomorrow tone too top toward travel tree true
truly try trying two types ultrarealistic underneath underwater universe until up upper us uses
using vehicle version video waiting wants was way we well were what when where white who whole
why wish without wonder wonderful word words wrapped yes yesterday yet young yours yourself
""".split()
    )
)
FILLER = set(
    """
aesthetic animate animation anything art artistic artistry artstyle artsy artwork artworks ask
aspect background based beauty call can canvas capture cartoon character characters cinematic
clipart color colors colour colours concept create created creates creating creative creativity
definition depict depicting depiction depicts describe description design designer designs
detail detailed details diagram digital digitally display displayed doodle doodling draw drawing
drawings else example face fancy file fill font for foreground fractal framed generate generated
generates generating give grainy graphic graphics handdrawn handpainted hd high highres icon
iconographic icons illustrate illustrated illustration illustrations image imagegen imagery
images imaginary imagine ink instruction just landscape like lineart linework logo
look magic make makes masterpiece me medieval my nice object objects of only paint painted
painterly painting paintings paints pastel pencilwork photo photoart photograph photographed
photographic photographics photography photorealistic photos photoshoot picture picturebook
pictureframe pictures pixel pixelart pixelated pixelation pixellated pixels please portrait
portraits poster presented presents print prints produce product prompt prompting prompts
proposal quality random ratio realistic render rendered rendering renders representation
representations request resolution sample scene scenery scenes see show silhouette sketch
sketchbook sketches sketching somebody someone sticker stuff style styled styles subpixel super
tell template test text that thing things this thumbnail turn type ultra video visual visualise
visualize wallpaper watercolor watercolour what who why with write yellow
""".split()
)
WEAK = set(
    """
adorable aesthetic ai alone amazing angry artistic artwork asleep awesome beautiful big
black blue bright brown calm candy cartoon character characters cheerful cheers cloudy coding
cold colorful confused cool costume cozy crazy creative crowd cute dancing dark delicate
detailed dim dramatic draw dream dreamy dressed english epic example excited fantastic fantasy
favorite flying forward friendly frost funny gentle gesturing giant gloomy glow glowing golden
good goofy gorgeous gray happy hello heroic hey hi hot huge hungry ideal imaginary
intense jumping kind laughing light like little logo lonely lovely luminous magical majestic
mood moody morning mysterious nerdy new nice night noun old pastel photo purple rainy rarely
reading red retro room rosy sad scared scary shine shiny shy silly simple singing sleeping slow
small smile smiling soft strange style styled stylish sunny surprised surreal sweet thrilled
through tiny total toy typing unusual upset very vibrant vintage voice warm waving weather weird
whimsical whispering white wild writing yellow young yummy
""".split()
)
# Reject the specific ambiguous or distracting entries observed when
# importing the pinned sources, including collisions with names.
BLOCKED = set(
    """
balls blood brothel cancer dealer dick narcotics stripper terrorist weed
""".split()
)
EXCLUDE = HIDE | set(
    """
amazon android apple jeep ninja santa turtle windows
""".split()
)
SAFE_ATTRIBUTES = set(
    """
adust aestival afire aflame aglitter aglow agrarian alabastrine alfresco arboraceous
archaeologic archeologic archeological astronomic baked bastioned blowy bosky bound braky
brambly bronzy brumal brushy cragged cryptic deserted drippy effervescing effulgent enchanting
enthralling entrancing estival fascinated festal fizzing foaming frightful frothing frothy
fulgid fulgurant fulgurous glinting glistering glittering grown gushing heavenward hibernal
hiemal homelike homey horrible hushed hypnotised hypnotized joyous jungly lackluster lacklustre
lambent lucent lusterless lustreless melted menacing mesmerised mesmerized milklike monochromic
monochromous moss mosstone mucky muddy opaline outdoorsy parched particolored particoloured
pearlescent pelagic piebald polychromic quaggy refulgent rushy rusted saponaceous scintillant
scrubby silvern sinister sloughy soggy soothing spacy spell spumy steaming subaqueous subdued
subterraneous sunbaked sunless threatening thundery uninhabited unlighted unreal warmed
waterless waterlogged
""".split()
)


# Review all multiword phrases against the *full* core, not just object names.
def normalize(raw):
    t = unicodedata.normalize("NFKD", raw.lower()).encode("ascii", "ignore").decode("ascii")
    return " ".join(re.findall("[a-z]+", t))


def forms(word):
    yield word
    last = word.rsplit(" ", 1)[-1]
    if (
        last.endswith(
            (
                "us",
                "is",
                "ace",
                "ous",
                "ese",
                "ia",
                "ii",
                "ae",
                "ics",
                "ism",
                "ery",
                "wear",
                "ing",
                "ness",
                "ology",
                "ium",
                "hood",
                "ment",
                "craft",
                "ity",
            )
        )
        or last in MASS_NOUNS
    ):
        return
    if last.endswith("man") and last not in ("human", "roman", "ottoman"):
        yield word[:-3] + "men"
        return
    plural_word = plural(word)
    if plural_word and plural_word != word:
        yield plural_word


def payload(term):
    words = term.split()
    first = words[0]
    group = first[:2] if len(first) > 2 else ("_" if len(first) == 2 else "@") + first[0]
    encoded = sum(len(w) - (len(w) > 2) for w in words) + len(words) - 1
    return group, 0 if encoded < 2 else 6 + 2 * (encoded - 1)


def sections(name):
    for raw in (DATA / name).read_text(encoding="utf-8-sig").splitlines():
        raw = raw.partition("#")[0].strip()
        if raw:
            yield raw.split("|")


GEO_ROOTS = {
    "s.city": "city national_capital state_capital capital provincial_capital metropolis city_district borough",
    "s.village": "town village suburb",
    "s.lake": "river lake canal inlet",
    "s.mountains": "mountain_peak range hill mountain",
    "s.islands": "archipelago island Aegean_island atoll",
    "s.ocean": "sea gulf bay strait channel ocean",
    "s.waterfall": "waterfall",
    "s.bridge": "suspension_bridge cantilever_bridge",
    "s.beach": "seashore peninsula cape",
    "s.park": "national_park",
    "s.volcano": "volcano",
    "s.desert": "desert",
    "s.space": "constellation binary_star star asteroid",
    "s.canyon": "valley canyon",
    "s.temple": "temple",
    "s.castle": "palace",
    "s.harbor": "port",
    "s.street": "street",
}


def gazetteer(z, nouns, proper):
    """Map named geographic instances to their generic scene families."""
    types = {key: label for label, classes in GEO_ROOTS.items() for key in classes.split()}
    names = {}
    instance = {}
    for row in z.read("wordnet/data.noun").decode().splitlines():
        if row[0].isspace():
            continue
        fields = row.partition("|")[0].split()
        i, kind, count = int(fields[0]), int(fields[1]), int(fields[3], 16)
        names[i] = fields[4]
        if kind not in (6, 15, 17, 19):
            continue
        pos = 4 + count * 2
        parent = next(
            (
                int(fields[k + 1])
                for k in range(pos + 1, pos + 1 + 4 * int(fields[pos]), 4)
                if fields[k] == "@i"
            ),
            None,
        )
        if parent is not None:
            instance[i] = parent
    for term, ident in nouns.items():
        if ident not in instance or (ident, term) not in proper:
            continue
        anchor = names.get(instance[ident])
        if anchor in types and len(term) > 4:
            yield term, types[anchor]


def load_part(z, part):
    first = {}
    proper = set()
    reads = lambda ext: z.read("wordnet/" + ext + "." + part).decode("utf-8").splitlines()
    for row in reads("index"):
        if row[0].isspace():
            continue
        bits = row.split()
        if SOURCE_WORD.fullmatch(bits[0]):
            first[normalize(bits[0])] = int(bits[-int(bits[2])])
    graph = {}
    for row in reads("data"):
        if row[0].isspace():
            continue
        bits = row.partition("|")[0].split()
        ident, kind, count = int(bits[0]), int(bits[1]), int(bits[3], 16)
        n = 4 + 2 * count
        names = [b.split("(")[0] for b in bits[4:n:2]]
        proper.update((ident, normalize(x)) for x in names if x and x[0].isupper())
        parents = []
        related = []
        for j in range(n + 1, n + 1 + int(bits[n]) * 4, 4):
            op, offset, pos = bits[j : j + 3]
            if op == "@" and pos == "n":
                parents.append(int(offset))
            if op == "&" and pos in ("a", "s"):
                related.append(int(offset))
        graph[ident] = Node(kind, parents, related)
    return first, graph, proper


class Node(NamedTuple):
    kind: int
    parents: list
    related: list


class Network:
    def __init__(self, filename):
        if sha256(filename.read_bytes()).hexdigest() != FINGERPRINT:
            raise ValueError("Expected WordNet 3.0, see SOURCES.md")
        with ZipFile(filename) as z:
            self.nouns, self.graph, self.proper = load_part(z, "noun")
            self.adjectives, self.adjs, self.proper_adj = load_part(z, "adj")
            self.locations = dict(gazetteer(z, self.nouns, self.proper))
            self.known = set(self.nouns) | set(self.adjectives)
            for pos in ("verb", "adv"):
                for row in z.read("wordnet/index." + pos).decode().splitlines():
                    if row and not row[0].isspace():
                        self.known.add(normalize(row.split()[0]))
            for pos in ("noun", "verb", "adv", "adj"):
                for row in z.read("wordnet/" + pos + ".exc").decode().splitlines():
                    if row:
                        self.known.add(normalize(row.split()[0]))


@dataclass(frozen=True, order=True)
class Entry:
    rank: int
    priority: int
    source: str
    code: str
    root: str


class Compiler:
    def __init__(self, vocab, data):
        self.core = vocab["words"]
        self.categories = {"o" + str(i): row[1] for i, row in enumerate(vocab["objects"])}
        self.labels = {"o" + str(i): row[0] for i, row in enumerate(vocab["objects"])}
        for prefix, title in [("s", "scenes"), ("l", "lights"), ("c", "colors"), ("w", "weathers")]:
            self.labels.update({prefix + str(i): prefix + "." + k for i, k in enumerate(vocab[title])})
        self.codes = {name: k for k, name in self.labels.items()}
        self.data = data
        self.best = {}
        self.ties = set()
        self.skipped = Counter()

    def overlaps(self, word):
        if word in self.core:
            return True
        if " " not in word:
            return False
        tokens = word.split()
        return any(
            " ".join(tokens[i:j]) in self.core
            for i in range(len(tokens))
            for j in range(i + 1, len(tokens) + 1)
        )

    def valid(self, word, authored=False):
        if (
            len(word) > 38
            or not TERM.fullmatch(word)
            or self.overlaps(word)
            or word in HIDE
            or word in ACTIONS
        ):
            return False
        parts = set(word.split())
        if parts & (BLOCKED | EXCLUDE):
            return False
        if word in {
            "torture chamber",
            "torture chambers",
            "genial",
            "sadly",
            "favorite",
            "forward",
            "forwards",
            "crosswise",
            "backwards",
            "surrounded",
            "idle",
            "spin",
            "pair",
            "crew",
            "delivery",
            "ass",
            "domestic ass",
            "jenny ass",
            "ganja",
            "marijuana",
            "manual",
            "batter",
            "supergiant",
            "pillager",
            "waiting",
            "bobby",
            "bit",
            "sol",
            "nup",
            "calmly",
            "nice",
            "suggest",
            "detail",
        }:
            return False
        if word in FILLER or word.removeprefix("a ").removeprefix("an ") in FILLER:
            return False
        if authored:
            return True
        if len(word) < 3 or parts & STOPWORDS:
            return False
        return True

    def add(self, word, code, rank, priority, source, root, authored=False):
        if not self.valid(word, authored):
            return
        candidate = Entry(rank, priority, source, code, root)
        old = self.best.get(word)
        if old is None or (old.rank, old.priority) > (rank, priority):
            self.best[word] = candidate
            self.ties.discard(word)
        elif (old.rank, old.priority) == (rank, priority) and old.code != code:
            self.ties.add(word)

    def seed(self):
        self.adj_anchors = {}
        for label, level, *terms in sections("casual.txt"):
            assert label in self.codes, label
            rank = int(level)
            code = self.codes[label]
            source = "common" if rank == 3 else "style" if code[0] != "o" else "conversation"
            for word in terms:
                assert word and normalize(word) == word, (label, word)
                value = 6 if word in WEAK or word in {"a i", "screen", "plush", "ai", "genai"} else rank
                self.add(
                    word,
                    code,
                    value,
                    0,
                    "conversation" if value == 6 and code.startswith("o") else source,
                    label,
                    True,
                )
                if code[0] in "clws" and word in self.data.adjectives and word not in STOPWORDS:
                    self.adj_anchors[self.data.adjectives[word]] = code

    def noun_roots(self):
        data = self.data
        votes = defaultdict(Counter)
        blocked = {
            "object",
            "animal",
            "building",
            "body",
            "plant",
            "home",
            "food",
            "game",
            "power",
            "wear",
            "work",
            "meal",
            "line",
            "hand",
            "instrument",
            "bar",
            "drink",
            "vehicle",
            "dish",
            "point",
            "board",
            "gift",
            "weapon",
            "cover",
            "writing",
            "club",
            "field",
            "screen",
            "music",
            "ship",
            "thought",
            "person",
            "time",
            "tool",
            "doggy",
            "computer screen",
            "thing",
            "place",
            "art",
            "icon",
            "shape",
            "piece",
            "world",
            "matter",
            "stuff",
            "property",
        }
        for w, (code, rank) in sorted(self.core.items()):
            if code[0] != "o" or rank > 0 or w not in data.nouns or w in blocked or len(w) < 3:
                continue
            if w != self.labels[code].replace("-", " "):
                continue
            start = data.nouns[w]
            allowed = {
                "Animals & Nature": (5, 20),
                "Food & Drink": (13, 20),
                "Travel & Places": (6, 15, 17, 19),
                "Objects": (6,),
                "Activities": (6,),
            }
            if data.graph[start].kind not in allowed.get(self.categories[code], ()):
                continue
            votes[start][code] += 3 - rank
        roots = {}
        for k, v in votes.items():
            top = v.most_common(2)
            if len(top) == 1 or top[0][1] > top[1][1]:
                roots[k] = (top[0][0], 4, False)
        for label, depth, *terms in sections("anchors.txt"):
            assert label in self.codes, label
            for w in terms:
                if w not in data.nouns:
                    self.skipped["missing anchor"] += 1
                    continue
                root = data.nouns[w]
                roots[root] = (self.codes[label], int(depth), True)
        return roots

    def taxonomy(self):
        data = self.data
        roots = self.noun_roots()
        # First meaning only. Never expand a person's name, location name
        # or capitalized scientific name from a dictionary's proper entries.
        for word, start in data.nouns.items():
            kind = data.graph[start].kind
            if kind not in (5, 6, 10, 13, 14, 15, 17, 18, 19, 20, 25):
                continue
            if (start, word) in data.proper or not self.valid(word):
                continue
            if word in data.adjectives and word not in {
                "bivalve",
                "crustacean",
                "marsupial",
                "equestrian",
                "sovereign",
                "soprano",
                "baritone",
                "contralto",
                "ciliate",
                "executive",
                "scientist",
                "branchiopod",
            }:
                continue
            if len(word) < 5 or word.endswith(
                ("aceae", "idae", "inae", "iidae", "ales", "iformes", "ina", "aceae", "inae", "isis")
            ):
                continue
            if word.startswith(("genus ", "species ", "family ", "class ", "group ", "order ", "subfamily ")):
                continue
            seen = set()
            frontier = {start}
            for depth in range(7):
                applicable = [roots[p] for p in frontier if p in roots and depth <= roots[p][1]]
                if applicable:
                    targets = {code for code, _, manual in applicable}
                    if len(targets) == 1:
                        code = next(iter(targets))
                        broad = any(manual for _, _, manual in applicable)
                        rank = (
                            3 if depth == 0 and not broad else 5 if (broad and depth >= 2 or depth > 2) else 4
                        )
                        via = "wordnet-synonym" if rank == 3 else "wordnet-hypernym"
                        for index, term in enumerate(forms(word)):
                            if index and term in data.known:
                                continue
                            self.add(term, code, rank, 10 * depth + index + 1, via, str(start))
                    break
                seen.update(frontier)
                frontier = {k for p in frontier for k in data.graph[p].parents if k in data.graph} - seen
                if not frontier:
                    break

    def landmarks(self):
        for term, label in self.data.locations.items():
            if term in self.data.adjectives or " " in term and term.split()[0] in ("st", "the"):
                continue
            self.add(term, self.codes[label], 5, 20, "wordnet-place", label)

    def styles(self):
        data = self.data
        for word, start in data.adjectives.items():
            if len(word) < 5 or (start, word) in data.proper_adj or not self.valid(word):
                continue
            if word in data.nouns or word not in SAFE_ATTRIBUTES:
                continue
            ids = [start] + data.adjs[start].related
            for i in ids:
                if i in self.adj_anchors:
                    code = self.adj_anchors[i]
                    self.add(word, code, 6, 5 if i == start else 10, "wordnet-adjective", str(i))
        # Color resemblance and appearance modifiers with unambiguous roots.
        for term, (code, rank) in self.core.items():
            if code[0] != "c" or " " in term or rank > 1 or len(term) < 3:
                continue
            for ending in ("ish", "tinted", "toned", "colored", "coloured"):
                extra = (term.rstrip("e") if ending == "ish" and term.endswith("e") else term) + ending
                if extra not in data.known:
                    self.add(extra, code, 6, 20, "color-modifier", term)

    def compound_forms(self):
        for term, (code, rank) in self.core.items():
            if code[0] not in "osclw" or " " not in term or rank > 1 or len(term) > 24:
                continue

            if (
                rank > 0
                and not term.endswith("s")
                and code[0] == "o"
                and self.labels[code].replace("-", " ") != term
            ):
                continue
            raw = term.split()
            if len(raw) > 3 or any(len(t) < 3 for t in raw) or term.startswith("icon of "):
                continue
            joined = "".join(raw)
            if joined in self.data.known:
                continue
            self.add(joined, code, 3, 2 + rank, "joined-compound", term)

    def generate(self, include_typos=True):
        self.seed()
        self.taxonomy()
        self.styles()
        self.landmarks()
        self.compound_forms()
        if include_typos:
            self.spelling()

    def write(self, out, limit=57800):
        prefixes = Counter()
        for term in self.core:
            key, cost = payload(term)
            prefixes[key] += cost
        output = {}
        bands = Counter()
        sources = Counter()
        audit = []
        # Prefer closer mappings if a two-letter prefix approaches the
        # 16-bit offset limit of the ligature subtable.
        for term, entry in sorted(self.best.items(), key=lambda item: (item[1], len(item[0]), item[0])):
            if term in self.ties:
                self.skipped["ambiguous"] += 1
                continue
            key, cost = payload(term)
            if prefixes[key] + cost > limit:
                self.skipped["prefix budget"] += 1
                continue
            prefixes[key] += cost
            output[term] = [entry.code, entry.rank]
            bands[entry.rank] += 1
            sources[entry.source] += 1
            audit.append([term, self.labels[entry.code], entry.source, entry.rank, entry.root])
        CHECK.mkdir(exist_ok=True, parents=True)
        out.mkdir(exist_ok=True, parents=True)
        write(out / "fallback.json", output)
        write(CHECK / "fallback-audit.json", audit)
        summary = dict(
            core=len(self.core),
            fallback=len(output),
            ranks=dict(bands),
            origins=dict(sources),
            skipped=dict(self.skipped),
            heaviest=prefixes.most_common(6),
            sha256=sha256((out / "fallback.json").read_bytes()).hexdigest(),
        )
        write(out / "fallback-summary.json", summary)
        print(json.dumps(summary, indent=2))

    def spelling(self):
        # Adjacent alphabetic keys on a QWERTY keyboard. Never substitute
        # one valid dictionary word for another or autocorrect a core term.
        keyboard = {
            k: (x + offset, y)
            for y, (offset, row) in enumerate([(0, "qwertyuiop"), (0.25, "asdfghjkl"), (0.75, "zxcvbnm")])
            for x, k in enumerate(row)
        }
        neighbours = {
            a: [b for b, (i, j) in keyboard.items() if b != a and (x - i) ** 2 + (y - j) ** 2 < 1.65]
            for a, (x, y) in keyboard.items()
        }
        known = (
            self.data.known
            | set(self.core)
            | STOPWORDS
            | ACTIONS
            | EXCLUDE
            | BLOCKED
            | {piece for key in self.core for piece in key.split()}
        )
        known.update(
            """hey hi yay yah nah yeh yo tho git gem kid ya ive wont man lady lady lets yall lol hey
         does doesnt wanna gonna gotcha yrs never yep nope didnt really okay dont just sorta pls please what
         fun anime ell nor wow dude im ive id ill uhmm hmm uhm help yea yes nah kinda nice so cool maybe type
         looking kinda gotta heya howdy omg top name yeah ready have follow question conversation""".split()
        )
        bases = {}
        for term, (code, rank) in self.core.items():
            if code[0] not in "osclw" or not re.fullmatch(r"[a-z]{3,15}", term):
                continue
            if term in BLOCKED or term in EXCLUDE or term in HIDE:
                continue
            if rank > 1:
                continue
            bases[term] = (code, rank)
        for term, (code, initial_rank) in sorted(bases.items()):
            n = len(term)

            def enroll(variant, noise, priority, source):
                if variant in known:
                    return
                if variant in FILLER or variant in WEAK:
                    return
                if len(variant) < 3:
                    return
                if len(variant) == 3 and not (
                    source == "letter-swap" and initial_rank == 0 or code[0] == "c"
                ):
                    return

                self.add(variant, code, noise, priority + initial_rank, source, term)

            # Frequent sound-alike confusions, never overriding an existing
            # term, a valid English word, or a closer edit.
            if initial_rank == 0 and not term.endswith("s"):
                alternatives = (
                    ("ph", "f"),
                    ("ie", "ei"),
                    ("ei", "ie"),
                    ("au", "o"),
                    ("oo", "u"),
                    ("ee", "ea"),
                    ("ea", "ee"),
                    ("ck", "k"),
                    ("qu", "kw"),
                    ("sh", "ch"),
                    ("ch", "sh"),
                    ("ght", "t"),
                    ("ou", "ow"),
                    ("ow", "ou"),
                    ("igh", "i"),
                    ("ough", "uff"),
                    ("ue", "oo"),
                    ("oa", "o"),
                    ("ea", "e"),
                    ("ur", "er"),
                    ("ia", "ya"),
                )
                for actual, variant in alternatives:
                    if actual in term:
                        enroll(term.replace(actual, variant, 1), 5, 65, "sound-alike")
                for actual, variant in [
                    ("y", "ie"),
                    ("ie", "y"),
                    ("ey", "y"),
                    ("er", "or"),
                    ("or", "er"),
                    ("er", "ar"),
                    ("ar", "er"),
                    ("et", "it"),
                    ("en", "in"),
                    ("in", "en"),
                    ("ion", "ian"),
                    ("ous", "us"),
                    ("le", "el"),
                    ("al", "el"),
                    ("ing", "in"),
                    ("cy", "sy"),
                ]:
                    if term.endswith(actual):
                        enroll(term[: -len(actual)] + variant, 5, 68, "sound-alike")
                if n >= 5:
                    for i, char in enumerate(term):
                        options = {"a": "eo", "e": "ai", "i": "ey", "o": "au", "u": "o"}
                        if not i or i == n - 1 or char not in options:
                            continue
                        if term[i - 1] in "aeiou" or term[i + 1] in "aeiou":
                            continue
                        for alt in options[char]:
                            enroll(term[:i] + alt + term[i + 1 :], 5, 74, "vowel-swap")
            for j, char in enumerate(term):
                before = term[:j]
                after = term[j + 1 :]
                if after and char != after[0]:
                    enroll(before + after[0] + char + after[1:], 4, 50, "letter-swap")
                if j == 0 or char != term[j - 1]:
                    if n > 4 or j > 0:
                        enroll(before + after, 4, 60 if j else 64, "missed-key")
                    if n < 14:
                        enroll(before + char + char + after, 4, 55, "doubled-key")
                    if j == n - 1 and n <= 6 and initial_rank == 0 and char not in "sx":
                        enroll(before + char * 3, 5, 78, "stretched-key")
                if n >= 4 and initial_rank == 0 and not term.endswith("s"):
                    for neighbour in neighbours[char]:
                        enroll(before + neighbour + after, 5, 80 if j else 83, "nearby-key")


def main():
    p = ArgumentParser()
    p.add_argument("--wordnet", type=Path, default=WORDNET)
    p.add_argument("--no-typos", action="store_true")
    p.add_argument("--limit", type=int, default=57800)
    p.add_argument("--out", type=Path, default=OUT)
    p.add_argument("--core", type=Path, default=OUT / "vocab.json")
    args = p.parse_args()
    lex = Compiler(read(args.core), Network(args.wordnet))
    lex.generate(include_typos=not args.no_typos)
    lex.write(args.out, args.limit)


if __name__ == "__main__":
    main()
