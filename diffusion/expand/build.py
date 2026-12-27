"""Extend the fixed Atlas training label order with the authored colored collection.

Useful for training smaller models too. Run python build.py --count 1700, for
example. The first 1,099 IDs never move. A word is only added if the target
exists in this specific export.
"""

from pathlib import Path
from collections import Counter
from argparse import ArgumentParser
import base64
import hashlib
import json
import re
import os

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "atlas" / "out"
OUT = HERE / "out"
ENGLISH = re.compile(r"[a-z0-9]+(?: [a-z0-9]+)*")


def read(path):
    return json.loads(path.read_bytes())


def write(path, v):
    b = json.dumps(v, separators=(",", ":"), sort_keys=True, ensure_ascii=True).encode("utf8")
    tmp = path.with_name(path.name + ".new")
    tmp.write_bytes(b)
    os.replace(tmp, path)


def normalize(w):
    return " ".join(re.sub("[^a-z0-9 ]", " ", w.lower()).split())


MASS_NOUNS = set(
    """
alcohol and archery art astrophysics aviation baking battle beef beer bread broccoli butter
candy caramel cattle celery charity cheese chemistry chess chicken chili chocolate circuitry
clothing code coffee computing cookware cream cutlery death denim denims dinnerware dishware
earth electricity energy equipment eyewear fabric fire firmware flying foam foliage food fruit
furniture gear glassware gold grass gravy hair hardware ice imagination in intelligence ivory
jewellery jewelry justice ketchup kitchenware leisure lettuce luck machinery magic makeup math
meat meditation memory milk money music mustard near of off on outerwear over pasta plaid pork
power rice rock royalty sci science sky smoke soda software soup space spaghetti spinach
stationery steak storage sugar sushi syrup tableware tea technology tennis them to toast traffic
transport treasure water white wisdom with wood writing
""".split()
)


def plural(term):
    last = term.rsplit(" ", 1)[-1]
    forms = {
        "man": "men",
        "woman": "women",
        "mouse": "mice",
        "ox": "oxen",
        "goose": "geese",
        "wolf": "wolves",
        "knife": "knives",
        "leaf": "leaves",
        "calf": "calves",
        "person": "people",
        "child": "children",
        "thief": "thieves",
        "elf": "elves",
        "loaf": "loaves",
        "tomato": "tomatoes",
        "potato": "potatoes",
        "hero": "heroes",
        "sheep": "sheep",
        "cactus": "cacti",
        "deer": "deer",
        "fox": "foxes",
    }
    if last in MASS_NOUNS:
        return
    if last in forms:
        return term[: -len(last)] + forms[last]
    if len(last) < 3 or last.endswith(("ing", "ed", "ly", "fish", "eses", "s", "en", "craft", "men")):
        return
    if last.endswith(("ch", "sh", "x", "z")):
        return term + "es"
    if last.endswith("y") and last[-2] not in "aeiou":
        return term[:-1] + "ies"
    return term + "s"


# Keep short style instructions from hijacking the first subject slot.
STOP = set(
    """
a above accent accents actually adorable aesthetic against almost amazing an ancient animal
animals animation anime animeish another apocalyptic around art artistic artwork awesome back
background bad beautiful behind below between big brilliant calm can centered cinematic classic
clean close colorful coloring comic concept cool create cute dancing dapper darkish depiction
design detail detailed digital does draw drawing dreamy during elegant end epic every fancy
fantasy features feel film fine floating fluffy foreground forested friendly front fun funky
funny futuristic giant goldenish good gorgeous grainy graphic great happy head here hi highly
holding how huge hyper iconic illustration illustrative image in industrial inside into is
jumping just landscape laughing lenses like line little logo lonely looking lying magic
magnified make many massive matte me medium middle minimal minimalist model modern mouthpiece
movie my natural nice nicely normal oil one only ordinary ornate our outside over pair pastel
pattern peeking perfect photo photograph photographic photorealistic picture pixel pixelated
pixellated playing please plush point portrait portraits posing pretty professional quality
realistic reference render rendered request retro riding running scene scenery scenes setting
shall shiny shot show showing side silhouette simple simplistic sitting sketch sleeping small
some someone something splashing standing start still strange style stylized surreal
surrealistic swimming tall that these this those three through tiny today transparent trendy
under unique very view views vignette vintage vivid walking wallpaper want watercolor wearing
wet whatever which while will with world would you your zoom
""".split()
)
HIDE = {
    "hogwarts",
    "sherlock",
    "tesla",
    "lamborghini",
    "ferrari",
    "porsche",
    "macbook",
    "iphone",
    "sherlocks",
    "sherlock holmes",
    "space invader",
    "hamburger hamburger",
    "tropical beach beach",
}
DIRECT = {
    "sun": "sun disc|sun icon|sun symbol",
    "full-moon": "moon icon|moon symbol",
    "crescent-moon": "crescent moon icon",
    "star": "single star|a star|star icon|star shape",
    "rainbow": "rainbow icon",
    "red-circle": "circle",
    "white-large-square": "square",
    "cat": "pet cat|fluffy cat|house cat|domestic cat|kitten|meow|kitty cat|kitten face",
    "dog": "family dog|fluffy dog|pet puppy|doggo|canine|pupper",
    "hamster": "hamster",
    "tangerine": "orange fruit|mandarin orange",
    "fish": "fish|pet fish",
    "crab": "crab",
    "astronaut": "astronaut|space explorer|astronaut in a spacesuit|spaceman|cosmonaut",
    "hot-beverage": "coffee mug|coffee cup|coffee|espresso",
    "video-game": "video game controller|gamepad|joystick controller|game pad|videogame",
    "floppy-disk": "floppy|floppy drive|floppy disc",
    "computer-disk": "minidisc",
    "computer-mouse": "computer mouse|mouse cursor device",
    "red-heart": "heart|love heart|heart shape",
    "automobile": "car|automobile|compact car",
    "grinning-face": "smiley|smiley face|grinning emoji",
    "robot": "bot|droid|robot buddy|robot head|robot face|a robot|cute robot|friendly robot",
    "wolf": "wolf|grey wolf",
    "spider": "tarantula",
    "octopus": "octopus",
    "dragon": "dragon|flying dragon|dragon flying|eastern dragon",
    "potted-plant": "house plant|plant|indoor plant",
    "sauropod": "dinosaur|dino",
    "wizard-hat": "sorcerer hat|witch s hat|wizard s hat",
    "person-mage": "wizard|male wizard|mage",
    "guard": "royal guard|guard",
    "white-flower": "white bloom",
    "fireworks": "firework display",
    "motorway": "motorway symbol",
    "factory": "factory building",
    "school": "school building",
    "houses": "row of houses",
    "camping": "camping tent",
    "astronaut-helmet": "space helmet",
    "mushroom": "mushroom|fungus|fungi|toadstool",
    "teacup-without-handle": "tea|hot tea|tea cup|cup of tea",
    "pig": "pig|piglet|piggy",
    "frog": "frog|froggy",
    "fox": "fox|foxy|fox face",
    "skull": "skull|human skull|skull head",
    "scorpion": "scorpion",
    "t-rex": "trex|tyrannosaurus|tyrannosaurus rex",
    "gear": "gear|cog|cogwheel",
    "dizzy": "dizzy stars",
    "plate-with-cutlery": "plate and cutlery",
    "horse": "horse|mare|stallion",
}
NEAR = {
    "panda": "red panda",
    "gorilla": "bigfoot",
    "flying-saucer": "spaceship saucer",
    "automobile": "coupe|electric car|jeep|sedan|hatchback|convertible",
    "airplane": "fighter jet|fighter plane|biplane|jet|fighter aircraft|jumbo jet",
    "truck": "dump truck",
    "pickup-truck": "monster truck",
    "racing-car": "sports car|racecar|racing coupe|supercar",
    "astronaut": "astronaut helmet|spacesuit|space helmet",
    "guard": "knight|warrior|soldier",
    "alien-monster": "monster|slime monster",
    "person-mage": "warlock|druid|wizard hat",
    "pirate-flag": "pirate",
    "rocket": "starship|space shuttle|spaceship|spacesuit",
    "ferry": "rowboat|fishing boat",
    "ship": "pirate ship|cruise ship|submarine",
    "dolphin": "porpoise",
    "dog": "husky|corgi|shiba|golden retriever|labrador|bulldog|chihuahua|dachshund|beagle|dalmatian",
    "lizard": "axolotl|chameleon|iguana|gecko",
    "leopard": "panther|cougar|jaguar|cheetah|snow leopard",
    "house": "bungalow|villa|mansion|cottage|houseboat",
    "cowboy-hat-face": "cowboy",
    "chipmunk": "squirrel",
    "shark": "hammerhead",
    "butterfly": "moth",
    "eagle": "falcon|hawk",
    "t-rex": "velociraptor|triceratops|raptor",
    "book": "textbook",
    "guitar": "bass guitar|acoustic guitar",
    "coin": "token|medallion",
    "frog": "toad",
}
# Color and place modifiers should compose with a word if the longer span
# would otherwise point at an unrelated WordNet sense.
SKIP = set(
    """
a above adorable amazing an artistic backdrop beautiful behind beneath brave brilliant clear
close colorful cool cute detail detailed drawing extra far first friendly giant glossy huge
illustration image large like little looking many me my natural nice night of oversized
photograph picture plain please realistic render showing simple small soft some style stylish
super the tiny ultra very with
""".split()
)
# The source includes a few noun senses that usually appear in prompts as
# actions, qualifiers or incidental filler. Avoid stealing the first object.
ACTIONS = set(
    """
carries carry carrying dance dances dancing drink drinking drinks drive drives driving eat
eating eats hold holding holds juggling kicking kicks pilotage play playing plays ride rides
riding touch touches touching wear wearing wears
""".split()
)
DROP = set(
    """
able abstracted action adventuring all alone alternate ambient angry animal animated appear arms
artful artistically asleep available barely beautiful believable bizarre bleed blueish bold
brave bright brilliant busy cheerful cinematic closeup cold colorful cope create creaturely cute
decorative diagonal double dramatic dreamy entire epic excited exciting fading fancy fast feel
feeling fighter fill flash fluffy flying focused fresh full fun fuzzy gameful gaze generate
gentle glossy grin happy hatless here hot huge illustrated incredible inside jump kind kindred
lazy leak legend legs lit living look looking looks lovely made masterpiece medium miss misty
mobile moody most motion mythical natural neat nighttime normal object open organic pace pale
partial pastel peaceful primary quality real realistic rides safe sang savage scene scenic seems
set shadows shining shock similar single sitting size sleeping slow smile smiling smooth soft
sour special speed spontaneous standing stationary still stories strange stranger stunning sweet
tall themes thought time times together upside vibrant view vintage vivid walks wanted wash
watercolor weight weird weld wide wild woof working world zoom zoomed
""".split()
)
HIDE.update("oreo|oreos|spam|rape|rapes|rapeseed".split("|"))

# Avoid treating requests ("paint me ...", "pick a ...") as objects, and
# skip distracting secondary dictionary senses such as "entire" = stallion.
HIDE.update(
    """paint paints pick entire generic technical upper lower shoot
 shoots cling dinky ephemeral broody bitter adamant argentine grubby hoar
 lactate launch chilly delicious cheat screen saver template spur blurry
 equatorial individual savory stale labeler presentational""".split()
)
HIDE.update(
    """funny farm|funny farms|funny house|funny houses|funny wagon|funny wagons|bloody shame|bloody shames|shotgun shell|shotgun shells|tampon|tampons|douche|douche bag|douche bags|bastard turtle|bastard turtles|slave ant|slave ants|slave maker|slave makers|slave making ant|slave making ants|pussy paw|pussy paws|slippery dick|slippery dicks|coon bear|coon bears|nude mouse|nude mice|nude mouses|spliff|spliffs""".split(
        "|"
    )
)
# Weak conversational senses get their own fallback, never a primary noun.
WEAK_ONLY = {"avatar", "avatars", "game", "games", "smile", "smiles"}
# Explicit compounds that also start with a scene or lighting modifier.
COMPOUNDS = {
    "alley cat",
    "arctic dog",
    "bar of chocolate",
    "cabin building",
    "cabin house",
    "camping van",
    "castle tower",
    "city bus",
    "city car",
    "city taxi",
    "coffee house",
    "college student",
    "dark lord",
    "dark mage",
    "dark sorcerer",
    "desert cactus",
    "desk lamp",
    "disco dancer",
    "dune buggy",
    "egyptian ruler",
    "electric bass",
    "electric bicycle",
    "electric bike",
    "electric bolt",
    "electric bulb",
    "electric cable",
    "electric piano",
    "electric scooter",
    "farm building",
    "farm machinery",
    "farm shed",
    "farm vehicle",
    "farm worker",
    "field mouse",
    "fire sword",
    "forest ranger",
    "garden house",
    "garden shears",
    "halloween pumpkin",
    "harbor seal",
    "haunted mansion",
    "horror house",
    "ice cream bowl",
    "ice cream scoop",
    "industrial worker",
    "interstellar ship",
    "japanese dog",
    "japanese gate",
    "japanese pagoda",
    "japanese spitz",
    "japanese torii",
    "japanese warrior",
    "kitchen worker",
    "lab flask",
    "lab goggles",
    "lab scientist",
    "lab tube",
    "lab worker",
    "laboratory assistant",
    "laboratory equipment",
    "laboratory microscope",
    "laboratory scientist",
    "lake monster",
    "large language model",
    "lunar astronaut",
    "lunar module",
    "lunar rocket",
    "lunar vehicle",
    "market stall",
    "moon buggy",
    "moon jelly",
    "moon rocket",
    "moon walker",
    "mountain bicycle",
    "mountain biker",
    "mountain climber",
    "mountain goat",
    "mountain gorilla",
    "mountain lynx",
    "nature spirit",
    "night owl",
    "ocean cruise ship",
    "ocean freighter",
    "ocean turtle",
    "office clerk",
    "office computer",
    "office employee",
    "office pc",
    "opera singer",
    "opera star",
    "palace guard",
    "pyramid of giza",
    "railroad train",
    "railway train",
    "reef fish",
    "reef shark",
    "restaurant cook",
    "river dolphin",
    "road bike",
    "road vehicle",
    "road worker",
    "safari truck",
    "sand fox",
    "sand star",
    "school boy",
    "school coach",
    "school girl",
    "school kid",
    "school minibus",
    "school teacher",
    "sea beast",
    "sea captain",
    "sea dog",
    "sea dragon",
    "sea jelly",
    "sea otter",
    "sea princess",
    "sea shell",
    "sea snake",
    "sea worm",
    "shop front",
    "snow beast",
    "snow monster",
    "snow sled",
    "space alien",
    "space base",
    "space battleship",
    "space being",
    "space cadet",
    "space cruiser",
    "space exploration vehicle",
    "space jet",
    "space monster",
    "space pilot",
    "space plane",
    "space platform",
    "space ranger",
    "space rocket",
    "space satellite",
    "space scientist",
    "space shuttle fighter",
    "space suit helmet",
    "space transport",
    "space traveler",
    "space traveller",
    "space vehicle",
    "space visor",
    "space walker",
    "sphinx cat",
    "spooky house",
    "street artist",
    "street bike",
    "street camera",
    "street car",
    "surf board",
    "surf rider",
    "thunder bolt",
    "town marshal",
    "town tram",
    "traffic cop",
    "underground train",
    "underwater vehicle",
    "university student",
    "water blaster",
    "water flower",
    "water glass",
    "water gun",
    "water lily",
    "water plane",
    "water puppy",
    "water serpent",
    "wood axe",
    "wood saw",
    "woodland ranger",
}


def family_aliases():
    """Keep direct aliases separate from approximate named variants."""
    source = HERE / "data" / "families.txt"
    for row in source.read_text(encoding="utf-8-sig").splitlines():
        if not row or row.startswith("#"):
            continue
        target, *terms = row.split("|")
        rank = 2 if target.startswith("~") else 1
        assert all(term == normalize(term) and term for term in terms), row
        yield target.lstrip("~"), terms, rank


def main(count=None, out=OUT, hd=False, extra_only=False):
    out.mkdir(exist_ok=True, parents=True)
    vocab = read(BASE / "vocab.json")
    shapes = (
        read(HERE.parent / "ultra" / "corpus" / "shapes.json")
        if hd and not extra_only
        else read(BASE / "shapes.json")
    )
    labels = vocab["objects"]
    assert len(labels) == 1099
    original = list(labels)
    names = {row[0]: i for i, row in enumerate(labels)}
    book = vocab["words"]
    controls = {word: val for word, val in book.items() if val[0][0] != "o" and word not in HIDE}
    # Remove inherited phrases that are simply treatment words.
    for term, (code, rank) in list(book.items()):
        if term in HIDE or (code.startswith("o") and (term in STOP or term.split()[0] in SKIP and rank > 0)):
            del book[term]

    def assign(key, obj, rank, force=False):
        if obj not in names:
            return
        key = normalize(key)
        if not key or len(key) > 56 or len(key.split()) > 10 or key in HIDE:
            return
        if key in STOP or key in ACTIONS:
            return
        if key not in book or force or rank < book[key][1]:
            book[key] = ["o" + str(names[obj]), rank]

    def aliases(target, terms, rank=1, force=False):
        for ws in terms:
            assign(ws, target, rank, force)
            pl = plural(ws)
            if pl:
                assign(pl, target, rank, force)

    for x, terms in NEAR.items():
        for term in terms.split("|"):
            if term in book and book[term][0][0] != "o":
                continue
            aliases(x, [term], 2, True)
    for x, terms in DIRECT.items():
        aliases(x, terms.split("|"), 1, True)
    pool = read(OUT / "drawings.json")
    if hd:
        high = read(OUT / "drawings84.json")
        assert [z["name"] for z in pool] == [z["name"] for z in high], "Rebake both sizes before exporting."
        pool = high
    # Stable tie-breaking by illustration order. Higher-priority examples
    # include hand-selected prompts in every represented domain.
    pool.sort(key=lambda row: row["tier"])
    available = set(names) | {item["name"] for item in pool}
    if count:
        if not 1099 <= count <= len(original) + len(pool):
            raise ValueError(f"Count must lie between 1099 and {1099 + len(pool)}.")
        pool = pool[: count - len(labels)]
    inventory = []
    for row in pool:
        name = row["name"]
        assert name not in names, name
        assert row["scene"] in vocab["scenes"], row
        names[name] = len(labels)
        labels.append([name, row["category"], row["scene"], row["altitude"]])
        shapes[name] = row["shape"]
        inventory.append({k: v for k, v in row.items() if k not in ("shape", "box")})
    for row in pool:
        aliases(row["name"], row["aliases"], 1, True)
    # Prefer curated visual fallbacks to general WordNet hypernyms. Let
    # existing exact entries and scene controls win either kind of tie.
    for target, terms, rank in family_aliases():
        assert target in available, target
        if target not in names:
            continue
        for term in terms:
            first = term.split()[0]
            if first in ACTIONS:
                continue
            # Keep colors and quantity controls free unless this is an
            # established compound represented in the primary dictionary.
            if first in controls and controls[first][0][0] in "czpq" and term != "large language model":
                continue
            if first in controls and term not in COMPOUNDS:
                continue
            for word in [term, plural(term)]:
                if not word or word in controls:
                    continue
                if word in book and book[word][1] < 2:
                    continue
                assign(word, target, rank, True)
    # Everyday uses with concrete visual referents take precedence over
    # rarer imported senses. Each correction names one existing design.
    for key, label in [
        ("disk", "optical-disk"),
        ("disks", "optical-disk"),
        ("helmet", "racing-helmet"),
        ("helmets", "racing-helmet"),
        ("monitor", "desktop-computer"),
        ("monitors", "desktop-computer"),
        ("driver", "person"),
        ("drivers", "person"),
        ("rider", "person"),
        ("riders", "person"),
        ("microprocessor", "microchip"),
        ("microprocessors", "microchip"),
    ]:
        assign(key, label, 2 if label == "person" else 1, True)
    # Preserve all scene, lighting and color controls by their own names.
    # Give precedence to direct object phrases over a part-of-speech match.
    forbidden = set(vocab["scenes"] + vocab["lights"] + vocab["colors"] + vocab["weathers"])
    for row in pool:
        term = normalize(row["name"])
        if term not in forbidden and term not in STOP:
            assign(term, row["name"], 0, True)
            p = plural(term)
            if p and p not in forbidden:
                assign(p, row["name"], 1, True)
    # Restoring non-object controls matters for plural collisions such
    # as hearts (weather) and singular illustrations such as heart.
    new_names = {normalize(obj["name"]) for obj in pool}
    for key, control in controls.items():
        if key not in new_names or key in forbidden:
            book[key] = control
    for term, (code, rank) in list(book.items()):
        if code.startswith("o") and rank > 0 and (term.split()[0] in ACTIONS or (rank > 1 and term in DROP)):
            del book[term]
    for word in WEAK_ONLY:
        book.pop(word, None)
    # Offer a plain, composable name for every object that shares its
    # wording with a backdrop or color. No prompt needs a magic ID.
    for name, id_ in names.items():
        code = "o" + str(id_)
        term = normalize(name)
        if book.get(term, [None])[0] == code:
            book[term][1] = 0
        else:
            assign("icon of " + term, name, 0, True)
    for term in HIDE:
        book.pop(term, None)
    exact = set(c for c, rk in book.values() if rk <= 1)
    for i, row in enumerate(labels):
        assert "o" + str(i) in exact, row
        n, palette, s = shapes[row[0]]
        assert (
            n == (84 if hd and (not extra_only or i >= len(original)) else 48) and 2 <= len(palette) <= 8
        ), row[0]
        values = base64.b64decode(s, validate=True)
        assert len(values) == n * n and 0 < max(values) <= len(palette), row[0]
    assert labels[: len(original)] == original
    assert len(labels) == len(shapes) == len(names)
    assert all(ENGLISH.fullmatch(w) for w in book)
    assert all("s" + str(i) in exact for i in range(len(vocab["scenes"])))
    assert all("c" + str(i) in exact for i in range(len(vocab["colors"])))
    assert all("l" + str(i) in exact for i in range(len(vocab["lights"])))
    pref = Counter()
    for k in book:
        words = k.split()
        prefix = words[0][:2] if len(words[0]) > 2 else "_" + words[0][0]
        size = sum(len(w) - (len(w) > 2) for w in words) + len(words) - 1
        if size >= 2:
            pref[prefix] += 6 + 2 * (size - 1)
    max_prefix, bytes_used = pref.most_common(1)[0]
    assert bytes_used < 64000, (max_prefix, bytes_used)
    if hd:
        assert labels == read(out / "vocab.json")["objects"], "Build standard first."
        new = {k: v for k, v in shapes.items() if names[k] >= len(original)}
        write(out / "extra84.json", new)
        if not extra_only:
            write(out / "shapes84.json", shapes)
        print(f"HD targets exported, {len(labels)} identities.")
        return
    write(out / "shapes.json", shapes)
    write(out / "vocab.json", vocab)
    write(out / "inventory.json", inventory)
    sources = Counter(x["source"] for x in pool)
    sources["fluent"] += len(original)
    summary = dict(
        subjects=len(labels),
        words=len(book),
        ranks=dict(Counter(r for c, r in book.values())),
        sources=dict(sources),
        prefix=[max_prefix, bytes_used],
        sha256={n: hashlib.sha256((out / n).read_bytes()).hexdigest() for n in ["shapes.json", "vocab.json"]},
    )
    write(out / "coverage.json", summary)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    p = ArgumentParser()
    p.add_argument("--count", type=int)
    p.add_argument("--out", type=Path, default=OUT)
    p.add_argument("--hd", action="store_true")
    p.add_argument("--extra-only", action="store_true")
    args = p.parse_args()
    main(args.count, args.out, args.hd, args.extra_only)
