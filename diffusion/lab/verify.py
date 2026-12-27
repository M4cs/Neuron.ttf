"""Compare visible browser output with a numerical reference or direct
HarfBuzz shaping. Proof controls and editing run without page scripts."""

import hashlib
import io
import json
import os
import struct
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
MODEL = sys.argv[1] if len(sys.argv) > 1 else "max"
QA = HERE / os.getenv("LAB_CHECK", "check")
QA.mkdir(parents=True, exist_ok=True)
OUT = HERE / os.getenv("LAB_OUT", "out")
TF = (
    HERE / os.environ["LAB_MODEL_OUT"]
    if "LAB_MODEL_OUT" in os.environ
    else HERE.parent / MODEL / "out"
)
sys.path.insert(1, str(HERE.parents[1] / "qa"))
sys.path.insert(1, str(TF.parent))
from browser import assertFit, browser, local, resize

V = json.loads((TF / "vocab.json").read_bytes())
META = json.loads((TF / "Neuron.json").read_bytes())
if (TF.parent / "reference.py").is_file():
    from reference import H, T, W, m, sample, tape
else:
    m = META
    W, H, T = m["w"], m["h"], m["steps"]
    tape = (TF / "noise.txt").read_text().strip()
    sample = None
SEPARATE = "ramps" in META
SMOKE = [0, T // 2, T]
LANGUAGES = {
    "es": "un sapo azul conduciendo un coche rojo",
    "fr": "un crapaud bleu qui conduit une voiture rouge",
    "de": "eine blaue Kröte fährt ein rotes Auto",
    "it": "un rospo blu alla guida di una macchina rossa",
    "pt": "um sapo azul dirigindo um carro vermelho",
}
WAIT = 180000
MODEL_NAME = os.getenv("LAB_SLUG", META.get("model", "Neuron Max").replace(" ", "-"))
if (
    MODEL_NAME not in ("Neuron-XL", "Neuron-Ultra", "Neuron-Max")
    and "LAB_SLUG" not in os.environ
):
    MODEL_NAME = "Neuron-Max"
SITE = OUT / "site"
sub = {"Neuron-Ultra": "ultra", "Neuron-Max": "max"}.get(MODEL_NAME)
if sub and (SITE / sub / "index.html").exists():
    SITE = SITE / sub


@lru_cache(maxsize=1)
def hb_font():
    import uharfbuzz as hb

    return hb.Font(hb.Face((TF / "Neuron.ttf").read_bytes()))


@lru_cache(maxsize=24)
def shaped(text, t):
    # Directly shape the same input with desktop HarfBuzz. This checks both
    # layout and browser color rendering when the lab uses a newer layout
    # than the numerical reference, e.g. two subjects overlapping.
    import uharfbuzz as hb

    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    font = hb_font()
    font.set_variations({"PLAY": t})
    hb.shape(font, buf)
    glyphs = [g.codepoint for g in buf.glyph_infos]
    assert len(glyphs) == W * H * 8 + 2 and glyphs[0] == META["head"]
    colors = {
        glyph: list(bytes.fromhex(key[1:])) for key, glyph in META["colors"].items()
    }
    ids = glyphs[3:-1:8]
    assert all(g in colors for g in ids), "Non-painting glyph at a color slot"
    return np.array([colors[g] for g in ids]).reshape(H, W, 3)


def check_stage(
    page,
    o="none",
    s="paper",
    color=None,
    light=None,
    seed=5218,
    t=T,
    noise=tape,
    o2=None,
    color2=None,
):
    if (
        sample is None
        or (o2 and META.get("relations"))
        or (META.get("channels", 1) > 1 and len(tape) != W * H)
    ):
        text = page.locator("#stage pre").text_content()
        return check_pixels(
            page, shaped(text, t), ("HarfBuzz", text.split("|", 1)[0], t)
        )
    oi = m["subjects"].index(o)
    si = m["scenes"].index(s)
    if SEPARATE:
        f = len(m["subjects"]) + V["colors"].index(color) if color else oi
        b = len(m["scenes"]) + V["lights"].index(light) if light else si
        tones = META["banks"][b].split() + META["ramps"][f].split()
    else:
        tones = META["palettes"][
            color or light or list(META["palettes"])[META["defaults"][si]]
        ].split()
    ink = np.array([list(bytes.fromhex(c)) for c in tones])
    if o2:
        oi2 = m["subjects"].index(o2)
        f2 = len(m["subjects"]) + V["colors"].index(color2) if color2 else oi2
        tones2 = META["banks"][b].split() + META["ramps"][f2].split()
        ink2 = np.array([list(bytes.fromhex(c)) for c in tones2])
        values = list(sample((oi, oi2), si, seed, noise=noise))[t].reshape(H, W)
        target = np.where(
            (np.arange(W)[None, :, None] < W // 2), ink[values], ink2[values]
        )
    else:
        target = ink[list(sample(oi, si, seed, noise=noise))[t]].reshape(H, W, 3)
    check_pixels(page, target, ("numerical", o, o2, s, seed, t))


def center_samples(page, im, width=W, height=H):
    # Element screenshots use the enclosing integer-pixel rectangle.
    # At 144 columns a phone can show just two device pixels per cell.
    # Sample the actual center of the CSS stage rather than the center
    # of a rectangle padded by up to one screenshot pixel on either side.
    rect = page.locator("#stage").bounding_box()
    scale = page.evaluate("devicePixelRatio")

    def axis(pos, length, count, limit):
        start = rect[pos] * scale
        span = rect[length] * scale
        px = np.floor(start + (np.arange(count) + 0.5) * span / count) - np.floor(start)
        assert px.min() >= 0 and px.max() < limit
        return px.astype(int)

    ys = axis("y", "height", height, im.shape[0])
    xs = axis("x", "width", width, im.shape[1])
    return im[ys[:, None], xs]


def check_seams(im, target):
    # Centers alone miss dark lines where adjacent COLR squares touch.
    # Test the entire interior of each uniform 3x3 neighborhood. Exclude
    # real color transitions, whose precise antialiasing varies by browser.
    h, w = target.shape[:2]
    mask = np.ones((h, w), dtype=bool)
    for y in (-1, 0, 1):
        for x in (-1, 0, 1):
            mask &= (target == np.roll(target, (y, x), axis=(0, 1))).all(-1)
    mask[[0, -1], :] = False
    mask[:, [0, -1]] = False
    if not mask.any():
        return
    rows = ((np.arange(im.shape[0]) + 0.5) * h // im.shape[0]).astype(int)
    cols = ((np.arange(im.shape[1]) + 0.5) * w // im.shape[1]).astype(int)
    flat = mask[rows[:, None], cols]
    expected = target[rows[:, None], cols][flat].astype(np.int16)
    error = np.abs(im[flat].astype(np.int16) - expected).max(-1)
    if (error > 4).any():
        raise AssertionError(
            f"Seams on {(error > 4).sum()}/{len(error)} flat pixels, max RGB error {error.max()}"
        )


def check_pixels(page, target, description):
    im = np.array(
        Image.open(io.BytesIO(page.locator("#stage").screenshot())).convert("RGB")
    )
    cells = center_samples(page, im)
    miss = (target != cells).any(-1)
    print("PIXELS", *description, "different", miss.sum(), flush=True)
    if miss.any():
        ix = np.argwhere(miss)[0]
        print(
            "first",
            ix,
            "expect",
            target[tuple(ix)],
            "actual",
            cells[tuple(ix)],
            "failed",
            np.argwhere(miss)[:8].tolist(),
            flush=True,
        )
        page.screenshot(path=QA / "failure.png")
        raise AssertionError("Rendered cell mismatch")
    check_seams(im, target)


def check_proof(path, extended):
    with browser({"java_script_enabled": False}) as (ctx, errors):
        p = ctx.new_page()
        p.set_default_timeout(WAIT)
        p.goto(path)
        assert not p.locator("script,canvas,img").count()

        def tick(selector):
            p.locator("#" + selector).check()

        def edit(words, selector="edit", box="words"):
            tick(selector)
            el = p.locator("#" + box)
            el.click()
            p.keyboard.press("Control+a")
            p.keyboard.insert_text(words)
            assert el.inner_text() == words
            tick("image")

        def snap():
            return np.array(
                Image.open(io.BytesIO(p.locator("#stage").screenshot())).convert("RGB")
            )

        tick("stepped")
        edit("a red fox in the forest 1066")
        for step in range(T + 1) if extended else SMOKE:
            tick("step" + str(step))
            check_stage(p, "fox", "forest", "red", seed=1066, t=step)
        p.locator("#jump" + str(T) + " label").click()
        check_stage(p, "fox", "forest", "red", seed=1066, t=T - 1)
        p.locator("#step" + str(T - 1)).focus()
        p.keyboard.press("ArrowRight")
        assert p.locator("#step" + str(T)).is_checked()
        if extended:
            tick("realtime")
            a = snap()
            p.wait_for_timeout(3340)
            b = snap()
            assert np.mean(a != b) > 0.04
            tick("pause")
            p.wait_for_timeout(550)
            paused = snap()
            p.wait_for_timeout(2300)
            # Browser compositing may dither scaled square edges by one RGB unit.
            # The actual font-cell centers must all be stationary.
            assert np.array_equal(center_samples(p, paused), center_samples(p, snap()))
            tick("stepped")
            edit("a robot 8791")
            check_stage(p, "robot", seed=8791)
            tick("text")
            assert p.locator("pre").text_content() == "a robot 8791|" + tape
            p.screenshot(path=QA / "proof-text.png")
            edit(tape[::-1], "raw", "noise")
            check_stage(p, "robot", seed=8791, noise=tape[::-1])
            resize(p, 390, 844)
            assert assertFit(p)
            edit("a castle at sunset")
            check_stage(p, s="castle", light="sunset", noise=tape[::-1])
        if META.get("duet"):
            resize(p, 1440, 960)
            edit("a fox and a blue robot in the forest 2222")
            for i in SMOKE:
                tick("step" + str(i))
                check_stage(
                    p,
                    "fox",
                    "forest",
                    o2="robot",
                    color2="blue",
                    seed=2222,
                    t=i,
                    noise=tape[::-1] if extended else tape,
                )
        if META.get("relations"):
            edit("a blue toad driving a car 5218")
            for i in range(T + 1) if extended and "--quick" not in sys.argv else SMOKE:
                tick("step" + str(i))
                check_stage(p, "toad", o2="convertible", t=i)
        if META.get("trio"):
            edit("a blue toad wearing a gold crown driving a red car 8277")
            for i in SMOKE:
                tick("step" + str(i))
                check_stage(p, "toad", o2="crown", t=i)
        if extended and "dargon" in V.get("fallback", {}):
            edit("a dargon in the forest 7872")
            check_stage(p, "dragon", "forest", seed=7872)
        if extended and V.get("cameras"):
            edit("fixed shot, a blue toad driving a car 5218")
            check_stage(p, "toad", o2="convertible")
        if extended and V.get("languages"):
            target = shaped("a blue toad driving a red car 1457|" + tape[::-1], T)
            for lang, words in LANGUAGES.items():
                edit(f"lang{lang} {words} 1457")
                check_pixels(p, target, ("language proof", lang, T))
        assert not errors, errors
        print("PASS proof", path, flush=True)


def sha(file):
    with Path(file).open("rb") as f:
        return hashlib.file_digest(f, "sha256").digest()


def font_table(tag):
    """Read one original sfnt table without requiring the training directory."""
    with (TF / "Neuron.ttf").open("rb") as stream:
        count = struct.unpack_from(">H", stream.read(12), 4)[0]
        for _ in range(count):
            name, _, offset, size = struct.unpack(">4sIII", stream.read(16))
            if name == tag:
                stream.seek(offset)
                return stream.read(size)
    raise ValueError(f"Missing font table {tag!r}")


def check_app(path, extended, downloads):
    with browser() as (ctx, errors):
        p = ctx.new_page()
        p.set_default_timeout(WAIT)
        p.goto(path)
        p.wait_for_selector("#loader", state="hidden")

        def el(k):
            return p.locator("#" + k)

        def click(k):
            el(k).click()

        def txt(k):
            return el(k).text_content()

        def download(k):
            with p.expect_download(timeout=70000) as d:
                click(k)
            tmp = QA / d.value.suggested_filename
            d.value.save_as(tmp)
            return tmp

        def prompt(words):
            el("prompt").fill(words)
            click("generate")

        click("stepped")
        prompt("a red car 4124")
        assert txt("art") == "a red car 4124|" + tape
        for i in range(T + 1) if extended and "--quick" not in sys.argv else SMOKE:
            el("ticks").locator("button").nth(i).click()
            check_stage(p, "automobile", color="red", seed=4124, t=i)
        if META.get("duet"):
            prompt("a fox and a blue robot in the forest 2222")
            for i in SMOKE:
                el("ticks").locator("button").nth(i).click()
                check_stage(
                    p, "fox", "forest", o2="robot", color2="blue", seed=2222, t=i
                )
            assert "Robot" in p.locator("[data-slot=o2]").text_content()
            assert "Blue" in p.locator("[data-slot=c2]").text_content()
            p.locator("[data-slot=c2]").click()
            el("query").fill("purple")
            el("query").press("Enter")
            check_stage(p, "fox", "forest", o2="robot", color2="purple", seed=2222)
            p.locator("[data-slot=o2]").click()
            el("query").fill("owl")
            el("query").press("Enter")
            check_stage(p, "fox", "forest", o2="owl", color2="purple", seed=2222)
            prompt("a pair of red cats 3884")
            check_stage(p, "cat", color="red", o2="cat", color2="red", seed=3884)
            prompt("sunset 1234")
            check_stage(p, s="mountains", light="sunset", seed=1234)
            prompt("a red car 4124")
        if META.get("relations"):
            prompt("a blue toad driving a car 5218")
            assert txt("art") == "a blue toad driving a car 5218|" + tape
            assert "Convertible" in p.locator("[data-slot=o2]").text_content()
            assert "Driving" in p.locator("[data-slot=r]").text_content()
            click("wordToggle")
            assert el("wordPanel").is_visible()
            assert "convertible" in txt("meanings") and "driving" in txt("meanings")
            el("prompt").fill("a bright blue fox carrying a qzxqxzq")
            assert (
                el("wordLine")
                .locator("[data-link=skip]")
                .filter(has_text="qzxqxzq")
                .count()
            )
            assert "Fox" in p.locator("[data-slot=o]").text_content()
            el("prompt").press("Escape")
            assert "Toad" in p.locator("[data-slot=o]").text_content()
            click("wordToggle")
            for i in SMOKE:
                el("ticks").locator("button").nth(i).click()
                check_stage(p, "toad", o2="convertible", t=i)
            prompt("A blue toad in a car in a forest! 1234")
            assert txt("art") == "A blue toad in a car in a forest! 1234|" + tape
            assert "Forest" in p.locator("[data-slot=s]").text_content()
            assert "Driving" in p.locator("[data-slot=r]").text_content()
            check_stage(p, "toad", o2="convertible")
            p.locator("[data-slot=r]").click()
            el("query").fill("holding")
            el("query").press("Enter")
            assert txt("art") == "A blue toad holding a car in a forest! 1234|" + tape
            assert "Holding" in p.locator("[data-slot=r]").text_content()
            check_stage(p, "toad", o2="automobile")
            p.locator("[data-slot=r]").click()
            el("results").locator("button").first.click()
            assert "Side by side" in p.locator("[data-slot=r]").text_content()
            prompt("a blue 🐸 driving a 🚗 5218")
            assert el("prompt").input_value() == "a blue 🐸 driving a 🚗"
            assert txt("art") == "a blue frog driving a car 5218|" + tape
            assert "Input adjusted" in txt("readout") and "frog" in txt("readout")
            check_stage(p, "frog", o2="convertible")
            prompt("a blúe tóad driving a cár! 0147")
            assert txt("art") == "a blue toad driving a car! 0147|" + tape
            assert "Accents" in txt("readout")
            played = txt("art")
            prompt("a dargon")
            if "dargon" in V.get("fallback", {}):
                assert txt("art") == "a dargon 0147|" + tape
                assert "Approximate" in txt("readout")
                click("wordToggle")
                assert (
                    el("wordLine")
                    .locator("[data-link=guess]")
                    .filter(has_text="dargon")
                    .count()
                )
                click("wordToggle")
                if V["fallback"].get("beautiful", [0, 0])[1] == 6:
                    prompt("a beautiful dargon in the forest")
                    assert "Approximate" in txt("readout")
                    assert "Skipped loose matches" in txt("readout")
                    assert not p.locator(".choices.three").count()
                    check_stage(p, "dragon", "forest")
            else:
                assert txt("art") == played and "previous picture" in txt("readout")
                el("readout").locator("button").click()
                assert txt("art") == "a dragon 0147|" + tape
            prompt("a 🐱 wearing 🕶️ on a beach")
            assert "cat wearing sunglasses" in txt("art")
            assert "Glasses" in p.locator("[data-slot=r]").text_content()
            check_stage(p, "cat", o2="sunglasses")
            prompt("a red car 4124")
        if META.get("trio"):
            prompt("a blue toad wearing a gold crown driving a red car 8277")
            assert "Convertible" in p.locator("[data-slot=o3]").text_content()
            assert "Driving" in p.locator("[data-slot=r2]").text_content()
            assert "Red" in p.locator("[data-slot=c3]").text_content()
            check_stage(p, "toad", o2="crown")
            for key, term in [("c3", "purple"), ("o3", "truck"), ("r2", "behind")]:
                p.locator(f"[data-slot={key}]").click()
                el("query").fill(term)
                el("query").press("Enter")
                assert term in txt("art").split("|")[0]
            check_stage(p, "toad", o2="crown")
            prompt("three pink bunnies 5511")
            assert "Pink" in p.locator("[data-slot=c3]").text_content()
            check_stage(p, "rabbit", o2="rabbit")
            p.locator("[data-slot=o3]").click()
            el("results").locator("button").first.click()
            assert not p.locator("[data-slot=o3]").count()
            p.locator(".addThird").click()
            el("query").fill("fox")
            el("query").press("Enter")
            assert "Fox" in p.locator("[data-slot=o3]").text_content()
            prompt("a red car 4124")
        if V.get("cameras"):
            base = "A blue toad wearing a gold crown driving a red car!"
            prompt(base + " 8277")
            assert "By seed" in p.locator("[data-slot=f]").text_content()
            p.locator("[data-slot=f]").click()
            el("query").fill("fixed shot")
            el("query").press("Enter")
            assert txt("art") == "fixed shot, " + base + " 8277|" + tape
            assert "Fixed shot" in p.locator("[data-slot=f]").text_content()
            check_stage(p, "toad", o2="crown")
            click("wordToggle")
            assert "fixed shot" in txt("meanings")
            click("wordToggle")
            click("roll")
            assert txt("art").startswith("fixed shot, " + base)
            p.locator("[data-slot=f]").click()
            el("results").locator("button").first.click()
            assert el("prompt").input_value() == base
            assert "By seed" in p.locator("[data-slot=f]").text_content()
            prompt("a red car 4124")
        if V.get("languages"):
            prompt("I'd like to see a 3D cat in 4K 1877")
            assert txt("art") == "I'd like to see a 3D cat in 4K 1877|" + tape
            assert "3d" in txt("readout").lower() and "4k" in txt("readout").lower()
            prompt("A cat that isn't blue")
            assert "Negation is ignored" in txt("readout")
            target = shaped("a blue toad driving a red car 1457|" + tape, T)
            for lang, words in LANGUAGES.items():
                el("language").select_option(value=lang)
                prompt(words + " 1457")
                assert txt("art") == f"lang{lang} {words} 1457|" + tape
                assert "Blue" in p.locator("[data-slot=c]").text_content()
                assert "Red" in p.locator("[data-slot=c2]").text_content()
                check_pixels(p, target, ("language app", lang, T))
            el("language").select_option(value="es")
            el("readout").locator("button").click()
            p.locator("[data-slot=c2]").click()
            el("query").fill("verde")
            el("query").press("Enter")
            assert "Green" in p.locator("[data-slot=c2]").text_content()
            assert txt("art").startswith("langes ") and "verde" in txt("art")
            el("language").select_option(value="")
            prompt("a red car 4124")
        old = txt("art")
        click("back")
        assert txt("count") == str(T - 1) + " / " + str(T)
        p.keyboard.press("ArrowRight")
        assert txt("count") == str(T) + " / " + str(T)
        if T > 9:
            p.keyboard.press("Shift+Digit0")
            assert txt("count") == f"10 / {T}"
            p.keyboard.press("Shift+Digit" + str(T - 10))
            assert txt("count") == f"{T} / {T}"
        click("viewText")
        assert txt("art") == old
        p.screenshot(path=QA / "app-text.png")
        click("viewText")
        if extended:
            click("realtime")
            p.wait_for_function(
                "() => document.getElementById('play').dataset.mode === 'pause'"
            )
            p.wait_for_timeout(180)
            click("play")
            held = txt("count")
            p.wait_for_timeout(1600)
            assert txt("count") == held
            click("play")
            el("count").filter(has_text=f"{T} / {T}").wait_for(state="visible")
            assert txt("art") == old
            click("stepped")
            prompt("a zxqvvqzzqz qzxxzqz")
            assert txt("art") == old
            assert el("prompt").get_attribute("aria-invalid") == "true"
            prompt("can you draw a golden retriever near a beach 3485")
            print(ascii(txt("readout")), flush=True)
            check_stage(p, "dog", "beach", seed=3485)
            click("browse")
            el("query").fill("astronaut")
            p.screenshot(path=QA / "dictionary.png")
            el("query").press("Enter")
            check_stage(p, "astronaut", "beach", seed=3485)
            p.locator("[data-slot=s]").click()
            el("query").fill("space")
            el("query").press("Enter")
            check_stage(p, "astronaut", "space", seed=3485)
            p.locator("[data-slot=l]").click()
            el("query").fill("night")
            el("query").press("Enter")
            print(txt("art")[:58], flush=True)
            check_stage(p, "astronaut", "space", light="night", seed=3485)
            click("renew")
            assert txt("art").split("|")[1] != tape
            click("editLine")
            el("source").fill("a rocket 8675|" + tape[1:])
            assert el("apply").is_disabled()
            el("source").fill("a rocket 8675|" + tape[::-1])
            p.screenshot(path=QA / "editor.png")
            click("apply")
            check_stage(p, "rocket", seed=8675, noise=tape[::-1])
            click("roll")
            assert txt("art").split("|")[1] == tape[::-1]
            assert el("seed").input_value() != "8675"
            click("surprise")
            assert txt("art").split("|")[1] == tape[::-1]
            click("shuffle")
            p.locator(".card").first.click()
            assert txt("art").split("|")[1] == tape
            click("expand")
            assert p.evaluate("!!document.fullscreenElement")
            click("expand")
            assert not p.evaluate("!!document.fullscreenElement")
            resize(p, 390, 844)
            assert assertFit(p)
            prompt("a red car 4124")
            check_stage(p, "automobile", color="red", seed=4124)
            if T > 9:
                assert el("seek").is_visible() and not el("ticks").is_visible()
                el("seek").press("Home")
                assert txt("count") == f"0 / {T}"
                check_stage(p, "automobile", color="red", seed=4124, t=0)
                el("seek").fill("12")
                assert txt("count") == f"12 / {T}"
                check_stage(p, "automobile", color="red", seed=4124, t=12)
                el("seek").press("End")
                assert txt("count") == f"{T} / {T}"
                check_stage(p, "automobile", color="red", seed=4124)
            else:
                assert el("ticks").is_visible() and not el("seek").is_visible()
            resize(p, 1440, 960)
        if downloads:
            verified = download("download")
            assert sha(verified) == sha(TF / "Neuron.ttf")
            el("inspect").locator("summary").click()
            el("modelFiles").wait_for(state="visible")
            print("INSPECT", txt("verification"), txt("stats"), flush=True)
            weights = download("weights")
            assert sha(weights) == hashlib.sha256(font_table(b"DIFW")).digest()
            if (TF / "weights.npz").is_file():
                assert sha(weights) == sha(TF / "weights.npz")
            manifest = download("manifest")
            assert json.loads(manifest.read_bytes()) == json.loads(font_table(b"DIFS"))
            assert json.loads(manifest.read_bytes())["spec"]["w"] == W
            click("arrayToggle")
            p.locator("#arrayData span").first.wait_for(state="visible")
            assert el("distRows").locator("div").count() == len(
                META["stats"].get("codebook", [])
            )
            with np.load(weights) as checkpoint:
                assert el("arrayPick").locator("option").count() == len(
                    checkpoint.files
                )
                for array in (
                    checkpoint.files
                    if extended
                    else [checkpoint.files[1], checkpoint.files[-2]]
                ):
                    el("arrayPick").select_option(label=array)
                    cells = p.locator("#arrayData span")
                    cells.first.wait_for(state="visible")
                    values = np.asarray(
                        cells.evaluate_all("els=>els.map(el=>Number(el.title))")
                    )
                    assert np.array_equal(
                        values, np.ravel(checkpoint[array], order="K")[:16]
                    )
            p.screenshot(path=QA / "inspect.png")
            click("editLine")
            textfile = download("textFile")
            assert textfile.read_text() == txt("art")
            el("editor").locator("[data-close]").click()
            prompt("a red car 4124")
            el("ticks").locator("button").nth(T // 2).click()
            export = download("export")
            print("EXPORTED", export.name, export.stat().st_size, flush=True)
        assert not errors, errors
        print("PASS app", path, flush=True)
    if downloads:
        with browser({"java_script_enabled": False}) as (ctx, errors):
            p = ctx.new_page()
            p.set_default_timeout(WAIT)
            p.goto(export.as_uri())
            assert (
                p.locator("#stepped").is_checked()
                and p.locator("#step" + str(T // 2)).is_checked()
            )
            check_stage(p, "automobile", color="red", seed=4124, t=T // 2)
            assert not p.locator("script,canvas,img").count()
            assert not errors, errors
            print("PASS export", flush=True)


if __name__ == "__main__":
    targets = [k for k in sys.argv[2:] if not k.startswith("-")] or [
        "site",
        "proof",
        "offline",
        "standalone",
    ]
    with local(SITE) as url:
        for kind in targets:
            path = {
                "proof": url + "proof.html",
                "standalone": (OUT / (MODEL_NAME + "-noJS.html")).as_uri(),
                "site": url,
                "offline": (OUT / (MODEL_NAME + ".html")).as_uri(),
            }[kind]
            if kind in ("proof", "standalone"):
                check_proof(path, "--full" in sys.argv)
            else:
                check_app(path, "--full" in sys.argv, "--downloads" in sys.argv)
