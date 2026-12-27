"""Test every ordered pair between XL, Ultra and Max. The links carry
editor state as a validated fragment and should make no prefetch requests."""

import os
import sys
from itertools import pairwise
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

HERE = Path(__file__).resolve().parent
sys.path.insert(1, str(HERE.parents[1] / "qa"))
from browser import assertFit, browser, local, resize

OUT = HERE / os.getenv("LAB_OUT", "editions")
QA = HERE / os.getenv("LAB_CHECK", "check")
QA.mkdir(parents=True, exist_ok=True)
NAMES = ["Neuron-XL", "Neuron-Ultra", "Neuron-Max"]
ROUTES = ["", "ultra/", "max/"]
SEQUENCE = [0, 1, 2, 0, 2, 1, 0]
PROMPTS = [
    ("de", "eine blaue Kröte fährt ein rotes Auto"),
    ("es", "un sapo azul conduciendo un coche rojo"),
    ("", "a blúe 🚗"),
    ("fr", "un crapaud bleu qui conduit une voiture rouge"),
    ("pt", "um sapo azul dirigindo um carro vermelho"),
    ("it", "un rospo blu alla guida di una macchina rossa"),
]
WAIT = 180000
if "--actions" in sys.argv:
    PROMPTS = [
        ("", text)
        for text in (
            "two kissing blue penguins",
            "a child feeding a duck",
            "a fox painting a green apple in the park",
            "a penguin wearing a top hat with sunglasses playing guitar at a concert",
            "a jumping cow over the moon",
            "two hugging robots",
        )
    ]


def check(url, offline=False):
    with browser() as (ctx, errors):
        p = ctx.new_page()
        p.set_default_timeout(WAIT)
        requests = []
        p.on("request", lambda req: requests.append(req.url.split("#", 1)[0]))

        def at(name):
            return p.locator("#" + name)

        def line():
            return at("art").text_content()

        def total():
            return at("ticks").locator("button").count() - 1

        def loaded(index):
            p.wait_for_selector("#loader[hidden],#loader a", state="attached")
            assert at("loader").is_hidden()
            assert (
                p.locator(".currentSize").get_attribute("data-edition") == NAMES[index]
            )
            assert p.locator(".sizes a[data-resolution]").count() == 2
            assert p.locator(".sizes small").count() == 3
            assert "MB TTF" in p.locator(".currentSize small").inner_text()
            if offline:
                assert urlsplit(p.url).path.endswith("/" + NAMES[index] + ".html")
            else:
                assert p.url.split("#", 1)[0] == url + ROUTES[index], p.url[:120]
            assert assertFit(p)
            assert p.locator(".sizes").evaluate("el=>el.scrollWidth<=el.clientWidth+1")
            assert not any(".gz." in r for r in requests)

        p.goto(
            url
            if offline
            else url + "#input=a+red+fox&seed=1907&mode=stepped&step=3&total=16"
        )
        loaded(0)
        assert not any(name in r for name in NAMES[1:] for r in requests)
        if not offline:
            assert at("prompt").input_value() == "a red fox"
            assert at("seed").input_value() == "1907"
        edits = {}
        visits = []
        for leg, (src, dst) in enumerate(pairwise(SEQUENCE)):
            if src not in edits:
                p.screenshot(
                    path=QA
                    / ("picker-" + NAMES[src] + (".file" if offline else "") + ".png")
                )
                at("stepped").click()
                p.keyboard.press("Home")
                assert at("count").inner_text() == f"0 / {total()}"
                words, noise = line().split("|")
                assert noise and noise != noise[::-1]
                edits[src] = noise[::-1]
                at("editLine").click()
                at("source").fill(words + "|" + edits[src])
                at("apply").click()
                assert line().split("|")[1] == edits[src]
            pace = "full" if leg in (1, 2, 5) else "quick"
            at("pace").select_option(value=pace)
            if leg in (1, 3, 5):
                at("realtime").click()
                at("play").click()
                mode = "realtime"
            else:
                at("stepped").click()
                p.keyboard.press(str((leg + 3) % 8))
                mode = "stepped"
            assert at(mode).get_attribute("aria-pressed") == "true"
            position = at("count").inner_text().split(" / ")
            key = str(7040 + leg)
            language, prompt = PROMPTS[leg]
            at("language").select_option(value=language)
            at("prompt").fill(prompt)
            at("seed").fill(key)
            target = p.locator('a[data-edition="' + NAMES[dst] + '"]')
            href = target.get_attribute("href")
            params = parse_qs(urlsplit(href).fragment)
            assert params["seed"] == [key]
            assert params["mode"] == [mode]
            assert params["pace"] == [pace]
            assert params["step"] == [position[0]]
            assert params["total"] == [position[1]]
            assert len([k for k in params if k.startswith("noise")]) == len(edits)
            assert "?" not in href.split("#")[0]
            start = len(requests)
            with p.expect_navigation():
                target.click()
            loaded(dst)
            assert at("prompt").input_value() == prompt, (
                at("prompt").input_value(),
                prompt,
            )
            assert at("language").input_value() == language
            assert at("seed").input_value() == key
            assert at("pace").input_value() == pace
            assert at(mode).get_attribute("aria-pressed") == "true"
            assert (
                at("count").inner_text()
                == f"{round(int(position[0]) * total() / int(position[1]))} / {total()}"
            )
            rendered, noise = line().split("|")
            if "--actions" in sys.argv and leg == 2:
                assert "easel" in p.locator('[data-slot="o2"]').inner_text().lower()
                assert "green" in p.locator('[data-slot="c3"]').inner_text().lower()
                assert "easel" not in rendered
            assert (
                rendered
                == (("lang" + language + " ") if language else "")
                + params["input"][0]
                + " "
                + key
            )
            if dst in edits:
                assert noise == edits[dst]
            else:
                assert all(len(noise) != len(t) for t in edits.values())
            if not offline:
                assert any(NAMES[dst] in r for r in requests[start:])
                assert not any(
                    NAMES[i] in r
                    for i in range(3)
                    if i != dst
                    for r in requests[start:]
                )
            assert not any(
                any(
                    word in r
                    for word in (
                        "input=",
                        "noise72",
                        "seed=",
                        "blaue",
                        "langde",
                        "sapo",
                        "rospo",
                        "penguin",
                        "painting",
                        "feeding",
                    )
                )
                for r in requests
            )
            visits.append((src, dst))
            print(
                "PASS",
                NAMES[src],
                "to",
                NAMES[dst],
                language or "auto",
                mode,
                position[0],
                "fragment",
                len(urlsplit(href).fragment),
                flush=True,
            )
            if leg == 2 and not offline:
                resize(p, 390, 844)
                p.screenshot(path=QA / "picker-mobile.png")
            if leg == 4 and not offline:
                resize(p, 320, 740)
        assert len(set(visits)) == 6
        if "--malformed" in sys.argv:
            base = url.split("#", 1)[0]
            for tail in [
                "input=%3Cscript%3E&seed=9321&mode=stepped&step=4",
                "input=a+fox&seed=9321&mode=stepped&step=4&typed=a+dog",
                "input=a+fox&seed=9321&mode=stepped&step=4&noise72=AA",
            ]:
                p.goto("about:blank")
                p.goto(base + "#" + tail)
                loaded(0)
                assert at("seed").input_value() != "9321"
                assert "script" not in at("prompt").input_value()
        assert not errors, errors
        print(
            "PASS all six switches, prompt, seed, mode, pace, steps, language, tape restoration and request privacy",
            "offline" if offline else "hosted",
            flush=True,
        )


if __name__ == "__main__":
    targets = [arg for arg in sys.argv[1:] if not arg.startswith("--")] or [
        "site",
        "offline",
    ]
    if "site" in targets:
        with local(OUT / "site") as url:
            check(url)
    if "offline" in targets:
        check((OUT / (NAMES[0] + ".html")).as_uri(), True)
