"""Six optional domain dictionaries for the late English word pass.

Build solely from licensed dictionaries, the fixed label order, and a list of
visual analogues. Never ingest parser output, test prompts, or site analytics.
Every retained term gets a trace recording the source node and target.
"""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json
import re

from build import HERE, OUT, read, write, plural
from locales import GRAMMAR, blocks, fold, protected, reference
from fallback import (
    ACTIONS,
    BLOCKED,
    CHECK,
    DATA,
    EXCLUDE,
    FILLER,
    FINGERPRINT,
    STOPWORDS,
    WEAK,
    WORDNET,
    payload,
)

TAXONOMIES = ("animals", "symbols", "hobbies", "food", "people", "geography")
TZ_FILES = {
    "iso3166.tab": "a01a5d158f31d46ad8e6f8cc2a06c641810682a9397d460320f68d5421b65e71",
    "zone.tab": "586b4207e6c76722de82adcda6bf49d761f668517f45a673f64da83b333eecc4",
}
SKIP = (
    STOPWORDS
    | FILLER
    | WEAK
    | ACTIONS
    | BLOCKED
    | EXCLUDE
    | set(
        """
 ai album amazing artist autograph avatar basic brand celebrity class clear dark daylight
 corporate circle cool currently detail drawing epic exact everyone every famous fancy focus
 format forms free front generator god great group happy have illustration image initialize
 instructions intelligent interesting just king kind label language large logo looking lovely
 made make making mascot member modern more nature needs new off older order original outline
 paint painter photography pretty prince princess quality realistic rear reference remove
 request result rich role sample see self shape size small special species square story
 studio stylized stylish subject super system think turn type unique vague version want wide
 whole world young zoom gen ai painting painted render renderer everyone person digital view
bobby swither loblolly nurseryman transplanter plagiarist plagiarizer plagiariser slave
archilochus hippodamia vanessa lucilia sonora troglodytes anomala presbytes macaca turdus
lexicographer lexicologist gary enid lena mona tara casper cali xian camden constantina
pots plumes calm why taste player symbolized resembles like takes meanwhile various
earl gsds jelly fit fitting editing frame tale figures styles preexisting plays song feel
mustard like wraps running practice homework support works potential daily month loose
first former true looking starring starring voices phrase called search build collect compiled
gliding scooting sitting trip shot lens bright walking shot directing film crop movement

""".split()
    )
)


@dataclass(frozen=True, order=True)
class Candidate:
    rank: int
    priority: int
    code: str
    domain: str
    source: str
    node: int
    anchor: str


def static_text(path, expected):
    # Git autocrlf may have changed the working tree line endings.
    b = path.read_bytes().replace(b"\r\n", b"\n")
    if sha256(b).hexdigest() != expected:
        raise ValueError(f"Expected pinned file {path.name}, see SOURCES.md")
    return b.decode("utf-8-sig")


class Lexicon:
    def __init__(self, wordnet):
        if sha256(wordnet.read_bytes()).hexdigest() != FINGERPRINT:
            raise ValueError("Expected WordNet 3.0, see SOURCES.md")
        self.forms = defaultdict(dict)
        self.kind = {}
        self.names = {}
        self.important = {}
        self.parents = {}
        self.members = {}
        self.ambiguity = set()
        self.common = set()
        self.instance = set()
        self.ambiguous_pos = set()
        self.first = {}
        with ZipFile(wordnet) as z:

            def lines(part):
                return (
                    row.split("|")[0].split()
                    for row in z.read("wordnet/" + part).decode().splitlines()
                    if row and not row.startswith(" ")
                )

            raw = {}
            for parts in lines("index.noun"):
                original = parts[0]
                if not re.fullmatch("[a-z]+(?:[-_][a-z]+){0,4}", original):
                    continue
                word = original.replace("_", " ").replace("-", " ")
                n = int(parts[2])
                k = int(parts[-n])
                if n > 1 or word in raw and k != raw[word]:
                    self.ambiguity.add(word)
                raw[word] = k
            self.first = raw
            for parts in lines("data.noun"):
                i = int(parts[0])
                self.kind[i] = int(parts[1])
                n = 4 + 2 * int(parts[3], 16)
                names = parts[4:n:2]
                self.names[i] = names[0]
                for term in names:
                    w = term.replace("_", " ").replace("-", " ").lower()
                    if raw.get(w) != i:
                        continue
                    self.forms[i][w] = term[0].isupper()
                    if not term[0].isupper():
                        self.common.add(w)
                links = defaultdict(list)
                for ix in range(n + 1, n + 1 + int(parts[n]) * 4, 4):
                    operator, parent, pos = parts[ix : ix + 3]
                    if pos == "n" and operator in ("@", "@i", "%m", "#p"):
                        links[operator].append(int(parent))
                self.parents[i] = links["@"] + links["@i"]
                if links["@i"]:
                    self.instance.add(i)
                if links["%m"]:
                    self.members[i] = links["%m"]
                if links["#p"] and self.kind[i] in (15, 17):
                    self.important[i] = links["#p"]
            for pos in ("adj", "adv", "verb"):
                for bits in lines("index." + pos):
                    self.ambiguous_pos.add(bits[0].replace("_", " ").replace("-", " "))
                for bits in lines(pos + ".exc"):
                    self.ambiguous_pos.add(bits[0].replace("_", " ").replace("-", " "))

    def ascend(self, start, limit=4, links=None):
        """Breadth first walk, retaining depth for rank and conflict checks."""
        links = self.parents if links is None else links
        seen = set()
        frontier = {start}
        for depth in range(limit + 1):
            if not frontier:
                break
            yield depth, frontier
            seen.update(frontier)
            frontier = {p for i in frontier for p in links.get(i, ())} - seen


class Domains:
    def __init__(self, wordnet, grammar_source=GRAMMAR):
        self.lex = Lexicon(wordnet)
        english = read(OUT / "vocab.json")
        prior = read(OUT / "fallback.json")
        languages = read(OUT / "languages.json")
        grammar = grammar_source.read_text(encoding="utf-8-sig")
        self.labels, _ = reference(english, grammar)
        self.category = {label: group for label, group, *_ in english["objects"]}
        self.engine = protected(english, prior, grammar)
        camera = grammar_source.with_name("camera.mjs")
        if camera.is_file():
            for literal in re.findall(
                r"""['"]([a-zA-Z0-9 |'-]+)['"]""", camera.read_text(encoding="utf-8-sig")
            ):
                self.engine.update(fold(part) for part in literal.split("|"))
        for source in ("settings.json", "supplement.json"):
            scenic = read(HERE.parent / "scenic" / source)
            for row in scenic.values():
                self.engine.update(fold(word) for word in row["aliases"])
        self.language = set(languages["markers"]) | set(languages["shared"])
        for mapping in (*languages["locales"].values(), *languages["ignore"].values()):
            self.language.update(mapping)
        # Neither a locale word nor a piece of one of its phrases can be
        # consumed by an English extension before the final shared pass.
        self.language.update(w for term in list(self.language) if " " in term for w in blocks(term))
        self.forbidden = self.engine | self.language
        self.previous = prior
        self.proposals = defaultdict(set)
        self.filters = Counter()

    def add(self, word, target, domain, rank, priority, source, node, anchor):
        if target not in self.labels or self.labels[target][0] not in "os":
            raise ValueError(target)
        if not re.fullmatch("[a-z]+(?: [a-z]+){0,4}", word) or not 4 <= len(word) <= 40:
            self.filters["format"] += 1
            return
        if any(piece in self.forbidden for piece in blocks(word)):
            self.filters["prior"] += 1
            return
        if set(word.split()) & SKIP:
            self.filters["excluded"] += 1
            return
        if priority > 1 and word in self.lex.ambiguous_pos:
            self.filters["part of speech"] += 1
            return
        self.proposals[word].add(Candidate(rank, priority, self.labels[target], domain, source, node, anchor))

    def reviewed(self):
        # Curated terms, together with a small number of verified first noun
        # sense families. No automatic broad search from a root like "person".
        anchors = []
        for lineno, text in enumerate((DATA / "domains.txt").read_text(encoding="utf-8-sig").splitlines(), 1):
            line = text.partition("#")[0].strip()
            if not line:
                continue
            if line.startswith("["):
                domain = line.strip("[]")
                if domain not in TAXONOMIES:
                    raise ValueError((lineno, line))
                continue
            name, band, *terms = line.split("|")
            rank = int(band)
            if rank not in (4, 5, 6) or name not in self.labels:
                raise ValueError((lineno, line))
            for term in terms:
                if term.startswith("@"):
                    root = term[1:].strip()
                    if root not in self.lex.first:
                        raise KeyError((lineno, root))
                    anchors.append((self.lex.first[root], name, domain, rank, root))
                    continue
                base = term.rstrip("+")
                word = fold(base)
                if word != base or not word:
                    raise ValueError((lineno, base))
                syn = self.lex.first.get(word, 0)
                source = "reviewed WordNet noun" if syn else "authored"
                self.add(word, name, domain, rank, 0, source, syn, name)
                if term.endswith("+"):
                    extra = plural(word)
                    if extra and extra not in self.lex.first and extra not in self.lex.ambiguous_pos:
                        self.add(extra, name, domain, rank, 1, "plural of " + source, syn, word)
        families = defaultdict(list)
        for node, name, domain, rank, root in anchors:
            families[node].append((name, domain, rank, root))
        for node, forms in self.lex.forms.items():
            if node in self.lex.instance:
                continue
            for depth, frontier in self.lex.ascend(node, 3):
                hits = [
                    t
                    for parent in frontier
                    for t in families.get(parent, ())
                    if self.lex.kind[parent] == self.lex.kind[node]
                ]
                if not hits:
                    continue
                for word, proper in forms.items():
                    if proper or word in self.lex.ambiguity or len(word) < 5:
                        continue
                    for name, domain, rank, root in hits:
                        self.add(word, name, domain, rank, 2 + depth, "WordNet family", node, root)
                break

    def zoology(self):
        # Select a silhouette for a genus only when its known animal members
        # lead to one unambiguous design. This allows scientific names while
        # rejecting broad groups of animals with mutually dissimilar species.
        lex = self.lex
        roots = {}
        candidates = defaultdict(set)
        for target, group in self.category.items():
            if group != "Animals & Nature":
                continue
            word = target.replace("-", " ")
            i = lex.first.get(word)
            if lex.kind.get(i) == 5:
                candidates[i].add(target)
        for node, hits in candidates.items():
            if len(hits) == 1:
                roots[node] = next(iter(hits))
        inferred = {}
        for node in sorted(lex.forms):
            if lex.kind[node] != 5 or node in lex.instance:
                continue
            for depth, frontier in lex.ascend(node, 4):
                targets = {roots[n] for n in frontier if n in roots}
                if not targets:
                    continue
                if len(targets) == 1:
                    label = next(iter(targets))
                    inferred[node] = (label, depth)
                    for word, proper in lex.forms[node].items():
                        if word in lex.ambiguity or word.startswith(("genus ", "family ", "order ")):
                            continue
                        if proper and " " not in word:
                            continue
                        self.add(
                            word,
                            label,
                            "animals",
                            4 if depth <= 1 else 5,
                            3 + depth,
                            "WordNet species",
                            node,
                            label,
                        )
                break
        for node, members in lex.members.items():
            if lex.kind[node] != 5 or not any(lex.names[p].endswith("_genus") for p in lex.parents[node]):
                continue
            if not all(member in inferred for member in members):
                continue
            targets = {inferred[k][0] for k in members}
            if len(targets) != 1:
                continue
            target = next(iter(targets))
            for word, proper in lex.forms[node].items():
                if not proper or len(word) < 6 or word in lex.ambiguity or " " in word or word in lex.common:
                    continue
                self.add(word, target, "animals", 5, 9, "WordNet genus", node, target)

    def regions(self):
        # IANA's country and timezone tables are public domain. Translate a
        # country to a globe centered on its region, never a fabricated city
        # or a person. A weak cue disappears when another concrete cue exists.
        tz = {}
        for name, digest in TZ_FILES.items():
            rows = static_text(DATA / name, digest).splitlines()
            tz[name] = [line.split("\t") for line in rows if line and not line.startswith("#")]
        globe = {
            "America": "globe-showing-americas",
            "Asia": "globe-showing-asia-australia",
            "Australia": "globe-showing-asia-australia",
            "Africa": "globe-showing-europe-africa",
            "Europe": "globe-showing-europe-africa",
            "Antarctica": "s.snow",
            "Pacific": "s.islands",
            "Indian": "s.islands",
            "Atlantic": "s.islands",
            "Arctic": "s.snow",
        }
        country = defaultdict(Counter)
        for section, coords, zone, *rest in tz["zone.tab"]:
            region = zone.split("/")[0]
            if region in globe:
                country[section][globe[region]] += 1
        for alpha, raw in tz["iso3166.tab"]:
            if alpha not in country:
                continue
            word = fold(raw.replace("&", "and"))
            if word in self.lex.common or " (" in raw:
                continue
            name = max(country[alpha], key=country[alpha].get)
            if name == "s.islands" and alpha in ("GB", "ES", "PT", "US", "CL", "CA", "FR", "EC", "MX"):
                continue
            self.add(word, name, "geography", 6, 4, "IANA region", 0, alpha)
        # Names of states, countries and provinces follow the holonym path.
        regions = {
            "North_America": globe["America"],
            "South_America": globe["America"],
            "Central_America": globe["America"],
            "United_States": globe["America"],
            "Canada": globe["America"],
            "Asia": globe["Asia"],
            "Australia": globe["Australia"],
            "Europe": globe["Europe"],
            "Africa": globe["Africa"],
            "Oceania": globe["Australia"],
            "Antarctica": globe["Antarctica"],
        }
        scenes = {
            "town": "s.village",
            "city": "s.city",
            "national_capital": "s.city",
            "state_capital": "s.city",
            "capital": "s.city",
            "seaport": "s.harbor",
            "port": "s.harbor",
            "village": "s.village",
            "island": "s.islands",
            "mountain": "s.mountains",
            "peak": "s.mountains",
            "volcano": "s.volcano",
            "archipelago": "s.islands",
            "ocean": "s.ocean",
            "sea": "s.ocean",
            "river": "s.lake",
            "lake": "s.lake",
            "desert": "s.desert",
            "waterfall": "s.waterfall",
        }
        lex = self.lex
        for idx in lex.instance:
            if lex.kind[idx] not in (15, 17):
                continue
            names = [lex.names[n] for n in lex.parents[idx]]
            choices = {scenes[key] for key in names if key in scenes}
            rank = 5
            if not choices and any(
                name.endswith(("_country", "_region", "_state", "_province", "_canton"))
                or name in {"country", "state", "county", "province", "principality"}
                for name in names
            ):
                rank = 6
                for depth, parents in lex.ascend(idx, 4, lex.important):
                    choices = {regions[lex.names[p]] for p in parents if lex.names[p] in regions}
                    if choices:
                        break
            if len(choices) != 1:
                continue
            for word, proper in lex.forms[idx].items():
                if (
                    not proper
                    or word in lex.common
                    or word in lex.ambiguity
                    or word.startswith(("st ", "the "))
                ):
                    continue
                if len(word) < 5 and word not in {
                    "bern",
                    "bonn",
                    "brno",
                    "agra",
                    "gobi",
                    "lima",
                    "lyon",
                    "pisa",
                    "nile",
                    "elbe",
                    "ebro",
                    "maui",
                    "oahu",
                    "graz",
                    "waco",
                    "kiev",
                    "kyiv",
                    "guam",
                    "koln",
                }:
                    continue
                self.add(word, next(iter(choices)), "geography", rank, 5, "WordNet place", idx, names[0])

    def export(self, out, limit):
        out.mkdir(exist_ok=True, parents=True)
        CHECK.mkdir(exist_ok=True, parents=True)
        previous = Counter()
        for term in self.previous:
            head, size = payload(term)
            previous[head] += size
        budget = Counter(previous)
        trace = {}
        by_domain = {area: {} for area in TAXONOMIES}
        flat = {}
        for word, choices in sorted(self.proposals.items(), key=lambda pair: (min(pair[1]), pair[0])):
            matched = min(choices)
            tied = {c.code for c in choices if (c.rank, c.priority) == (matched.rank, matched.priority)}
            if len(tied) != 1:
                self.filters["ambiguous"] += 1
                continue
            head, size = payload(word)
            if budget[head] + size > limit:
                self.filters["prefix"] += 1
                continue
            budget[head] += size
            flat[word] = [matched.code, matched.rank]
            by_domain[matched.domain][word] = flat[word]
            trace[word] = matched.__dict__
        assert len(flat) == sum(map(len, by_domain.values()))
        assert not (set(flat) & self.forbidden)
        assert all(not any(piece in self.forbidden for piece in blocks(word)) for word in flat)
        write(out / "domain-words.json", flat)
        write(out / "domains.json", by_domain)
        write(CHECK / "domains-audit.json", trace)
        stats = dict(
            count=len(flat),
            labels=len({val[0] for val in flat.values()}),
            domains={key: len(items) for key, items in by_domain.items()},
            ranks=dict(Counter(rank for _, rank in flat.values())),
            sources=dict(Counter(r["source"] for r in trace.values())),
            fallbackPrefixBytes=previous.most_common(3),
            combinedPrefixBytes=budget.most_common(3),
            rejected=dict(self.filters),
            sha256=sha256((out / "domain-words.json").read_bytes()).hexdigest(),
        )
        write(out / "domains-summary.json", stats)
        print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--wordnet", type=Path, default=WORDNET)
    p.add_argument("--grammar", type=Path, default=GRAMMAR)
    p.add_argument("--out", type=Path, default=OUT)
    p.add_argument("--limit", type=int, default=58000)
    args = p.parse_args()
    table = Domains(args.wordnet, args.grammar)
    table.reviewed()
    table.zoology()
    table.regions()
    table.export(args.out, args.limit)
