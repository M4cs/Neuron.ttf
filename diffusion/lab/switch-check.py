"""Visit both resolutions as plain links and check that typed text never
appears in a request. The alternate font must be fetched only on navigation."""

import os
import sys
from pathlib import Path
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
sys.path.insert(1, str(HERE.parents[1] / "qa"))
from browser import assertFit, browser, local, resize

OUT = HERE / os.getenv("LAB_OUT", "out")
MAIN = os.getenv("LAB_SLUG", "Neuron-XL")
ALT = os.getenv("LAB_ALT", "Neuron-Ultra")


def check(url):
    with browser() as (ctx, errors):
        p = ctx.new_page()
        p.set_default_timeout(180000)
        requests = []
        p.on("request", lambda req: requests.append(req.url.split("#", 1)[0][:150]))

        def el(name):
            return p.locator("#" + name)

        def loaded():
            p.wait_for_selector("#loader", state="hidden")
            assert el("alternative").count() == 1
            assert assertFit(p)

        def switch():
            with p.expect_navigation():
                el("alternative").click()
            loaded()

        p.goto(url)
        loaded()
        assert not any(ALT in path for path in requests), requests
        el("stepped").click()
        el("prompt").fill("a red fox in the forest 9321")
        el("generate").click()
        total = el("ticks").locator("button").count() - 1
        el("ticks").locator("button").nth(total // 2).click()
        assert el("art").text_content().startswith("a red fox in the forest 9321|")
        original = el("art").text_content()
        assert (
            f"input=a+red+fox+in+the+forest&seed=9321&mode=stepped&step={total // 2}&total={total}"
            in el("alternative").get_attribute("href")
        )
        resize(p, 390, 844)
        switch()
        assert el("prompt").input_value() == "a red fox in the forest"
        assert el("seed").input_value() == "9321"
        other = el("ticks").locator("button").count() - 1
        assert el("count").text_content() == f"{other // 2} / {other}"
        assert el("stepped").get_attribute("aria-pressed") == "true"
        assert el("art").text_content().startswith("a red fox in the forest 9321|")
        assert len(el("art").text_content()) != len(original)
        assert "96×64" in p.locator(".currentModel").inner_text().replace(" ", "")
        assert urlsplit(p.url).fragment.startswith("input=")
        el("realtime").click()
        el("play").click()
        el("prompt").fill("a blúe 🚗")
        assert "input=a+blue+car&seed=9321&mode=realtime" in el(
            "alternative"
        ).get_attribute("href")
        switch()
        assert el("prompt").input_value() == "a blúe 🚗"
        assert el("realtime").get_attribute("aria-pressed") == "true"
        assert "72×48" in p.locator(".currentModel").inner_text().replace(" ", "")
        assert el("art").text_content() == "a blue car 9321|" + original.split("|")[1]
        if el("language").is_visible():
            el("stepped").click()
            el("language").select_option(value="de")
            german = "eine blaue Kröte fährt ein rotes Auto"
            el("prompt").fill(german)
            switch()
            assert el("language").input_value() == "de"
            assert el("prompt").input_value() == german
            assert el("art").text_content().startswith(f"langde {german} 9321|")
        assert not any(
            any(
                word in path
                for word in ["fox", "9321", "blue", "input=", "blaue", "langde"]
            )
            for path in requests
        ), requests
        if url.startswith("http:"):
            assert any(ALT in path for path in requests), requests
            assert not any(".gz." in path for path in requests), requests
        p.goto("about:blank")
        p.goto(url + "#input=%3Cscript%3E&seed=9321&mode=stepped&step=4")
        loaded()
        assert el("prompt").input_value() and "script" not in el("prompt").input_value()
        p.goto("about:blank")
        p.goto(url + "#input=a+fox&seed=9321&mode=stepped&step=4&typed=a+dog")
        loaded()
        assert el("prompt").input_value() != "a dog"
        assert not errors, errors
        print(
            "PASS mode, prompt, seed, step, no advance loads, malformed URL and fragment privacy",
            url,
            flush=True,
        )


if __name__ == "__main__":
    if len(sys.argv) == 1 or "site" in sys.argv:
        with local(OUT / "site") as url:
            check(url)
    if len(sys.argv) == 1 or "offline" in sys.argv:
        check((OUT / (MAIN + ".html")).as_uri())
