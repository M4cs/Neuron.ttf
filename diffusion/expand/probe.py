"""Exercise each registered spelling against the actual HarfBuzz parser."""

from pathlib import Path
from argparse import ArgumentParser
import json
import uharfbuzz as hb

HERE = Path(__file__).resolve().parent


def read(path):
    return json.loads((HERE / path).read_bytes())


def font_parser(mode="core"):
    groups = read("check/" + mode + "-groups.json")
    table = {glyph: kind + str(i) for kind, values in groups.items() for i, glyph in enumerate(values)}
    font = hb.Font(hb.Face((HERE / "check" / (mode + ".ttf")).read_bytes()))

    def shape(text):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(font, buf)
        return [table[item.codepoint] for item in buf.glyph_infos if item.codepoint in table]

    return shape


def run(mode):
    v = read("out/vocab.json")
    core = v["words"]
    words = {} if mode == "fallback" else dict(core)
    if mode != "core":
        words.update(read("out/fallback.json"))
    parse = font_parser(mode)
    failed = []
    for word, (expected, _) in words.items():
        actual = parse(word)
        if actual != [expected]:
            failed.append((word, expected, actual))
    print(mode, len(words), "terms;", len(failed), "mismatches")
    if failed:
        print(*failed[:18], sep="\n")
    if mode == "core":
        checks = {
            "a blue toad driving a car": ["c4", "toad", "automobile"],
            "A BLUE TOAD, driving a CAR!": ["c4", "toad", "automobile"],
            "á blüe tôád DrIvInG a CÁr": ["c4", "toad", "automobile"],
            "a blue toad driving a red car on a road": ["c4", "toad", "c0", "automobile", "s24"],
            "a small tabby cat playing an electric guitar": ["z0", "tabby-cat", "electric-guitar"],
            "an orange cat wearing sunglasses": ["c1", "cat", "sunglasses"],
            "a golden retriever wearing a chef hat": ["golden-retriever", "chef-hat"],
            "please draw a robot holding a mug in the kitchen": ["robot", "coffee-mug", "s36"],
            "a little puppy in a forest at sunset": ["z0", "dog", "s5", "l0"],
            "a blue whale in the ocean": ["c4", "whale", "s7"],
            "a red fox holding a sword": ["c0", "fox", "sword"],
            "a red panda holding a sword": ["red-panda", "sword"],
            "an ai generated image of a tiny blue axolotl": ["z0", "c4", "axolotl"],
            "a giant wizard riding a horse": ["z1", "person-mage", "horse"],
            "catttttt hyztoad zzzzzzzz": [],
            "my game controller": ["game-controller"],
            "paint me a cat": ["cat"],
            "a drawing of a giant blue toad": ["z1", "c4", "toad"],
            "pixel art cat": ["cat"],
            "please render an image of a bear": ["bear"],
            "a technical illustration of an entire train": ["train"],
            "paint a picture of a golden retriever wearing a party hat": ["golden-retriever", "party-hat"],
        }
        labels = {"o" + str(i): row[0] for i, row in enumerate(v["objects"])}
        for text, expected in checks.items():
            words = [labels.get(k, k) for k in parse(text)]
            if words != expected:
                print("Prompt differs:", text, words, "expected", expected)
                failed.append((text, expected, words))
    assert not failed, str(len(failed)) + " parser discrepancies"


if __name__ == "__main__":
    p = ArgumentParser()
    p.add_argument("--mode", choices=("core", "fallback", "combined"), default="core")
    run(p.parse_args().mode)
