"""Verify a selected Neuron edition in bounded batches. No remote requests."""

import hashlib
import io
import sys
import time

import numpy as np
from PIL import Image
from verify import (
    META,
    MODEL_NAME,
    OUT,
    QA,
    SITE,
    TF,
    WAIT,
    H,
    T,
    V,
    W,
    assertFit,
    browser,
    center_samples,
    check_stage,
    font_table,
    local,
    resize,
    sha,
    shaped,
    tape,
)


def memory(ctx):
    # Inspect only the fresh, isolated test browser's own renderer processes.
    # Font allocations are separate from the JavaScript heap.
    try:
        import psutil
    except ImportError:
        return
    cdp = ctx.browser.new_browser_cdp_session()
    renderers = [
        p["id"]
        for p in cdp.send("SystemInfo.getProcessInfo")["processInfo"]
        if p["type"] == "renderer"
    ]
    cdp.detach()
    samples = []
    for pid in renderers:
        try:
            info = psutil.Process(pid).memory_info()
            samples.append(
                (round(info.rss / 2**20), round(getattr(info, "peak_wset", 0) / 2**20))
            )
        except psutil.Error:
            pass
    print("Renderer working sets (MiB, peak MiB)", samples, flush=True)


def centers(p, width=W, height=H):
    im = np.asarray(
        Image.open(io.BytesIO(p.locator("#stage").screenshot())).convert("RGB")
    )
    return center_samples(p, im, width, height)


def match(p, step):
    art = p.locator("#stage pre")
    value = art.evaluate("el=>getComputedStyle(el).fontVariationSettings")
    assert value == f'"PLAY" {step}', value
    check_stage(p, t=step)


def step(p, at, proof):
    if proof:
        p.locator("#step" + str(at)).check()
    else:
        p.locator("#ticks button").nth(at).click()
        p.wait_for_selector("#stage[aria-busy=false]")
        assert p.locator("#count").inner_text() == f"{at} / {T}"
    match(p, at)


def controls(p, proof):
    if proof:
        p.locator("#edit").check()
        p.locator("#words").click()
        p.keyboard.press("Control+a")
        p.keyboard.insert_text(
            "a blue toad wearing a gold crown driving a red car 8277"
        )
        p.locator("#image").check()
        step(p, 5, True)
        step(p, 16, True)
    else:
        a = p.locator("#art")
        assert p.locator("pre").count() == 1
        assert p.locator("#stepped").get_attribute("aria-pressed") == "true"
        p.locator("#zoom").click()
        assert p.locator("#zoom").get_attribute("aria-pressed") == "true"
        target = shaped(a.text_content(), T)
        actual = centers(p, W // 2, H // 2)
        miss = (actual != target[H // 4 : 3 * H // 4, W // 4 : 3 * W // 4]).any(-1)
        print("Zoom center differences", miss.sum(), flush=True)
        p.screenshot(path=QA / "magnified.png")
        assert not miss.any()
        first = a.bounding_box()
        p.locator("#stage").press("ArrowRight")
        moved = a.bounding_box()
        assert moved["x"] < first["x"]
        p.mouse.move(320, 340)
        p.mouse.down()
        p.mouse.move(405, 430)
        p.mouse.up()
        assert a.bounding_box()["x"] > moved["x"]
        p.keyboard.press("z")
        assert p.locator("#zoom").get_attribute("aria-pressed") == "false"
        step(p, 5, False)
        p.locator("#prompt").fill("a blue toad wearing a gold crown driving a red car")
        p.locator("#seed").fill("8277")
        p.locator("#generate").click()
        assert (
            a.text_content()
            == "a blue toad wearing a gold crown driving a red car 8277|" + tape
        )
        match(p, 5)
        p.locator("#finish").click()
        match(p, T)
        p.locator("#viewText").click()
        assert p.locator("#zoom").is_disabled()
        p.locator("#viewText").click()
        assert p.locator("#zoom").is_enabled()
        match(p, T)
    p.screenshot(path=QA / ("proof-changed.png" if proof else "app-changed.png"))


def match_panel(p, k):
    assert (
        p.locator("#art").evaluate("el=>getComputedStyle(el).fontVariationSettings")
        == f'"PLAY" {T + 1}'
    )
    panel = META["replay"].index(k)
    assert p.locator("#projection").get_attribute("data-panel") == str(panel)
    assert (
        p.locator("#projection").evaluate("el=>el.getAnimations()[0].currentTime")
        == 1000 * panel
    )
    check_stage(p, t=k)


def panels(p):
    if not META.get("replay"):
        assert not p.locator("#singlePass").is_checked()
        return
    assert p.locator("#singlePass").is_checked()
    assert p.locator("#projection").get_attribute("data-panel") is None
    steps = META["replay"]
    mode = "full" if len(steps) == T + 1 else "quick"
    p.locator("#pace").select_option(value=mode)
    p.evaluate("""()=>{
        const proj=document.getElementById('projection')
        const play=document.getElementById('play')
        window.pauseAtPanel=null
        window.panelCheck=new MutationObserver(()=>{
            if(Number(proj.dataset.panel)===window.pauseAtPanel&&play.dataset.mode==='pause')play.click()
        })
        window.panelCheck.observe(proj,{attributes:true,attributeFilter:['data-panel']})
    }""")
    for i, k in enumerate(steps):
        p.evaluate("n=>window.pauseAtPanel=n", i)
        p.locator("#play").click()
        p.locator('#projection[data-panel="' + str(i) + '"]').wait_for(state="attached")
        p.locator("#stage[aria-busy=false]").wait_for(state="attached")
        assert p.locator("#count").inner_text() == f"{k} / {T}"
        match_panel(p, k)
    p.evaluate("window.panelCheck.disconnect()")
    p.locator("#zoom").click()
    actual = centers(p, W // 2, H // 2)
    target = shaped(p.locator("#art").text_content(), T)
    assert np.array_equal(actual, target[H // 4 : 3 * H // 4, W // 4 : 3 * W // 4])
    p.locator("#zoom").click()
    for w in [390, 320]:
        resize(p, w, 844)
        match_panel(p, T)
    resize(p, 1440, 960)
    p.locator("#viewText").click()
    assert p.locator("#projection").get_attribute("data-panel") is None
    p.locator("#viewText").click()
    match(p, T)
    p.locator("#play").click()
    p.locator("#stepped").click()
    k = int(p.locator("#count").inner_text().split(" / ")[0])
    match(p, k)
    p.wait_for_timeout(650)
    assert p.locator("#count").inner_text() == f"{k} / {T}"
    p.locator("#help summary").click()
    p.locator("#singlePass").uncheck()
    p.locator("#help summary").click()
    p.locator("#pace").select_option(value="quick")
    step(p, T, False)
    p.locator("#play").click()
    p.locator("#play").click()
    k = int(p.locator("#count").inner_text().split(" / ")[0])
    assert p.locator("#projection").get_attribute("data-panel") is None
    match(p, k)
    step(p, T, False)
    p.locator("#help summary").click()
    p.locator("#singlePass").check()
    p.locator("#help summary").click()
    print(
        "PASS all strip panels, zoom, narrow screens, literal text, interrupt and ordinary fallback",
        flush=True,
    )


def playback(p, proof):
    if proof:
        p.locator("#realtime").check()
        first = centers(p)
        p.wait_for_timeout(3500)
        assert not np.array_equal(first, centers(p))
        p.locator("#pause").check()
        p.wait_for_timeout(1000)
        a = centers(p)
        p.wait_for_timeout(3200)
        b = centers(p)
        assert np.array_equal(a, b)
        assert p.locator("#quick").is_checked()
        p.locator("#full").check()
        p.locator("#pause").uncheck()
        p.locator("#slower").check()
        assert (
            p.locator("#stage pre").evaluate("el=>getComputedStyle(el).animationName")
            == "sample"
        )
        p.locator("#stepped").check()
        step(p, 8, True)
    else:
        art = p.locator("#art")
        original = art.text_content()
        p.locator("#realtime").click()
        p.locator("#play").click()
        held = p.locator("#count").text_content()
        p.wait_for_timeout(1700)
        assert held == p.locator("#count").text_content()
        p.locator("#play").click()
        p.locator("#finish").click()
        match(p, T)
        assert art.text_content() == original
        assert p.locator("#stepped").get_attribute("aria-pressed") == "true"
        if "--sequence" in sys.argv:
            p.evaluate("""()=>{
               window.recorded=[]
               const el=document.getElementById('count')
               new MutationObserver(()=>{
                 const v=Number(el.textContent.split(' ')[0])
                 if(window.recorded.at(-1)!==v) window.recorded.push(v)
               }).observe(el,{childList:true,subtree:true})
            }""")
            quick = list(
                map(
                    int,
                    p.locator("#pace option[value=quick]")
                    .get_attribute("data-steps")
                    .split(","),
                )
            )
            for mode in ["quick"] if "--short" in sys.argv else ["quick", "full"]:
                p.locator("#pace").select_option(value=mode)
                p.evaluate("window.recorded=[]")
                start = time.monotonic()
                p.locator("#play").click()
                p.locator("#count").filter(has_text=f"{T} / {T}").wait_for()
                p.wait_for_selector("#stage[aria-busy=false]")
                recorded = p.evaluate("window.recorded")
                print(
                    mode,
                    "sequence",
                    recorded,
                    "in",
                    round(time.monotonic() - start, 1),
                    "seconds",
                    flush=True,
                )
                assert recorded == (quick if mode == "quick" else list(range(T + 1)))
                assert art.text_content() == original
                if p.locator("#singlePass").is_checked() and all(
                    n in META.get("replay", []) for n in recorded
                ):
                    match_panel(p, T)
                else:
                    match(p, T)
    print("PASS playback", flush=True)


def actions(p, proof):
    def compose(text):
        if proof:
            p.locator("#stepped").check()
            p.locator("#step" + str(T)).check()
            p.locator("#edit").check()
            p.locator("#words").click()
            p.keyboard.press("Control+a")
            p.keyboard.insert_text(text + " 5218")
            p.locator("#image").check()
        else:
            p.locator("#prompt").fill(text + " 5218")
            p.locator("#generate").click()
        match(p, T)

    def slot(key):
        return p.locator('[data-slot="' + key + '"]')

    def query(word):
        p.locator("#query").fill(word)
        p.locator("#query").press("Enter")
        p.locator("#dictionary").wait_for(state="hidden")

    scenes = []
    if "hugging" in V.get("mutual", []):
        scenes.append(
            (
                "shared",
                "a fox and a blue dog hugging in the park",
                {"r": "hugging", "o2": "dog", "c2": "blue"},
            )
        )
    if "painting" in V.get("innerLeading", []):
        scenes.append(
            (
                "painting-leading",
                "a fox painting a jumping cow over the moon",
                {"o2": "easel", "o3": "cow", "o4": "moon", "r3": "jumping over"},
            )
        )
    if V.get("withPartner"):
        scenes.append(
            (
                "duet",
                "a fox playing guitar with a dog playing drums",
                {"o2": "guitar", "o3": "dog", "o4": "drum", "r2": "beside"},
            )
        )
        scenes.append(
            (
                "jumpers",
                "two dogs jumping in the park",
                {"f": "group of 2", "s": "park"},
            )
        )
    if V.get("insertAfter"):
        scenes.append(
            (
                "feeding",
                "a girl wearing a green top hat feeding a blue rabbit",
                {"o3": "inferred", "c2": "green", "c4": "blue"},
            )
        )
    if V.get("insertBefore"):
        scenes.append(
            (
                "photo",
                "a fox photographing a red rabbit with a blue hat",
                {"o2": "camera", "c3": "red", "c4": "blue"},
            )
        )
    nested = {row["role"]: row.get("nested", []) for row in V.get("insertions", [])}
    if "driving" in nested.get("dreaming of", []):
        scenes.append(
            (
                "dream",
                "a bird dreaming of a blue toad driving a red car",
                {"o2": "thought", "r3": "driving", "c3": "blue", "c4": "red"},
            )
        )
    if "jumping over" in nested.get("painting", []):
        scenes.append(
            (
                "painting",
                "a fox painting a cow jumping over the moon",
                {"o2": "easel", "o3": "cow", "o4": "moon", "r3": "jumping over"},
            )
        )
    for key, words, expected in scenes:
        compose(words)
        suffix = "-proof" if proof else ""
        p.locator("#stage").screenshot(path=QA / (key + suffix + ".png"))
        if not proof:
            for ident, term in expected.items():
                assert term in slot(ident).inner_text().lower(), (
                    key,
                    ident,
                    slot(ident).inner_text(),
                )
            assert words in p.locator("#art").text_content()
            if key == "dream":
                slot("c4").click()
                query("yellow")
                assert (
                    words.replace("red", "yellow") in p.locator("#art").text_content()
                )
                assert "blue" in slot("c3").inner_text().lower()
                match(p, T)
    if scenes:
        print("PASS composed scenes", len(scenes), flush=True)
    if "--actions" not in sys.argv:
        return
    if V.get("targets"):
        compose("a cow jumping over the moon")
        p.screenshot(path=QA / ("moon-proof.png" if proof else "moon.png"))
        if not proof:
            assert "moon" in slot("o2").inner_text().lower()
            assert "jumping over" in slot("r").inner_text().lower()
            target = next(row for row in V["targets"] if row["scene"] == "moon")
            label = (
                next(
                    (
                        row.get("setting")
                        for row in V["overrides"]
                        if row["when"] == "jumping over"
                        and row["object"] == target["object"]
                    ),
                    None,
                )
                or target["setting"]
            )
            assert label in slot("s").inner_text().lower().replace(" ", "")
            p.locator("#wordToggle").click()
            assert not p.locator("#wordLine [data-link=skip]").count()
            p.locator("#wordToggle").click()
    if V.get("leading"):
        compose("a jumping cow over the moon")
        if not proof:
            assert "jumping over" in slot("r").inner_text().lower()
            assert "moon" in slot("o2").inner_text().lower()
        compose("a drawing of a jumping blue rabbit")
        if not proof:
            assert "jumping" in slot("r").inner_text().lower()
            assert "blue" in slot("c").inner_text().lower()
    if "kissing" in V.get("paired", []):
        compose("two kissing blue penguins")
        if not proof:
            for key in ("o", "o2"):
                assert "penguin" in slot(key).inner_text().lower()
            for key in ("c", "c2"):
                assert "blue" in slot(key).inner_text().lower()
            assert "kissing" in slot("r").inner_text().lower()
    if any(row["role"] == "painting" for row in V.get("insertions", [])):
        compose("a fox painting a green apple in the park")
        if not proof:
            assert "easel" in slot("o2").inner_text().lower()
            assert "inferred" in slot("o2").inner_text().lower()
            assert "on canvas" in slot("r2").inner_text().lower()
            assert "green" in slot("c3").inner_text().lower()
            slot("c3").click()
            query("red")
            assert "painting a red apple" in p.locator("#prompt").input_value()
            assert "easel" not in p.locator("#prompt").input_value()
            match(p, T)
            slot("o2").click()
            p.locator("#results button").first.click()
            assert not slot("o3").count()
            assert "apple" in slot("o2").inner_text().lower()
            assert "red" in slot("c2").inner_text().lower()
            match(p, T)
    if V.get("accessoryLinks"):
        compose("a fox wearing a crown and sunglasses driving a red car")
        if not proof:
            assert "glasses" in slot("r2").inner_text().lower()
            assert "driving" in slot("r3").inner_text().lower()
            p.screenshot(path=QA / "accessories.png")
    if V.get("intransitive"):
        compose("a pig flying")
        if not proof:
            assert "inferred" in slot("o2").inner_text().lower()
            compose("a dog in the forest")
            slot("r").click()
            query("jumping")
            assert "inferred" in slot("o2").inner_text().lower()
            assert "forest" in slot("s").inner_text().lower()
            p.screenshot(path=QA / "inferred.png")
            slot("o2").click()
            p.locator("#results button").first.click()
            assert "jumping" not in p.locator("#art").text_content().split("|")[0]
    if any(
        len(c.get("tiles") or []) == 2 and not c.get("phrases")
        for c in V.get("cameras", [])
    ):
        for text, count in [("two flying pigs", 2), ("three blue dogs jumping", 3)]:
            compose(text)
            if not proof:
                assert "group of " + str(count) in slot("f").inner_text().lower()
                slot("s").click()
                query("beach")
                assert "group of " + str(count) in slot("f").inner_text().lower()
                assert "beach" in slot("s").inner_text().lower()
        compose("two frogs hugging")
        if not proof:
            assert "frog" in slot("o2").inner_text().lower()
            assert "hugging" in slot("r").inner_text().lower()
    for camera in [
        r
        for r in V.get("cameras", [])
        if r["name"].lower().startswith("group of ") and r.get("phrases")
    ][::8]:
        compose(camera["phrases"][0] + " cats")
        if not proof:
            assert "group of " in slot("f").inner_text().lower()
    if META.get("quad"):
        compose("a blue toad wearing a gold crown holding a sword driving a red car")
        p.screenshot(path=QA / ("quad-proof.png" if proof else "quad.png"))
        if not proof:
            assert all(slot(k).is_visible() for k in ["r3", "o4", "c4"])
            assert "red" in slot("c4").inner_text().lower()
            assert "driving" in slot("r3").inner_text().lower()
            for key, word in [("c4", "purple"), ("o4", "truck"), ("r3", "behind")]:
                slot(key).click()
                query(word)
                assert word in p.locator("#art").text_content().split("|")[0]
            match(p, T)
            slot("o4").click()
            p.locator("#results button").first.click()
            assert not slot("o4").count()
            p.locator(".addFourth").click()
            query("tiger")
            assert "tiger" in slot("o4").inner_text().lower()
            match(p, T)
    print("PASS grammar controls", flush=True)


def suggestions(p):
    if not V.get("intransitive"):
        return

    def apply(text):
        p.locator("#prompt").fill(text)
        assert p.locator("#verbHints").is_hidden()
        p.locator("#generate").click()

    variants = ["swimmng", "swimminng", "swimmming", "swimimng"]
    typo = next(
        (v for v in variants if v not in V["words"] and v not in V.get("fallback", {})),
        None,
    )
    if not typo:
        return
    prompt = "A blue dog " + typo + " in a lake"
    apply(prompt + " 1234")
    line = p.locator("#art").text_content()
    assert line.startswith(prompt + " 1234|")
    assert typo in p.locator("#readout").inner_text()
    hints = p.locator("#verbHints button")
    assert 1 <= hints.count() <= 3
    assert hints.first.inner_text() == "swimming"
    resize(p, 320, 760)
    assert assertFit(p)
    p.locator("#studio").screenshot(path=QA / "action-hints.png")
    hints.first.click()
    assert p.locator("#art").text_content() == line.replace(typo, "swimming", 1)
    assert p.locator("#verbHints").is_hidden()
    match(p, T)
    for words in [
        "a cat 3D 4K",
        "a fox qzxpv",
        "a dog swimming",
        "a cat with no " + typo,
    ]:
        apply(words)
        assert p.locator("#verbHints").is_hidden()
    resize(p, 1440, 960)
    print(
        "PASS unsupported verb suggestions, no silent changes, seed and noise preserved",
        flush=True,
    )


def shuffled_examples(p):
    def cards():
        return p.locator(".cardCaption span").all_text_contents()

    def shuffle(seed):
        p.locator("#seed").fill(seed)
        p.locator("#generate").click()
        p.locator("#shuffle").click()
        value = cards()
        assert len(value) == len(set(value)) == 4
        return value

    original = cards()
    assert original
    if META.get("quad") and V.get("intransitive"):
        p.locator(".card").nth(1).click()
        assert p.locator("[data-slot=o3]").count()
        assert not p.locator("[data-slot=o4]").count()
        match(p, T)
        p.screenshot(path=QA / "actor-props.png")
        p.locator(".card").nth(2).click()
        assert p.locator("[data-slot=o4]").count()
        match(p, T)
        p.screenshot(path=QA / "guitar.png")
    step(p, 0, False)
    first = shuffle("4356")
    p.locator("#shuffle").click()
    assert len(set(first + cards())) == 8
    assert shuffle("4272") != first
    assert shuffle("4356") == first
    p.locator(".card").first.click()
    text, noise = p.locator("#art").text_content().split("|")
    assert text.lower() == first[0].lower() + " 4356"
    assert noise == tape
    p.locator("#roll").click()
    assert p.locator("#seed").input_value() != "4356"
    assert p.locator("#art").text_content().split("|")[1] == tape
    p.locator("#renew").click()
    noise = p.locator("#art").text_content().split("|")[1]
    assert noise != tape
    p.locator("#surprise").click()
    assert p.locator("#art").text_content().split("|")[1] == noise
    p.locator(".card").first.click()
    assert p.locator("#art").text_content().split("|")[1] == tape
    step(p, T, False)
    print("PASS seeded shuffle and example controls", flush=True)


def mobile(p, kind, proof):
    for w, h in [(390, 844), (320, 740), (1024, 768), (1280, 800)]:
        resize(p, w, h)
        assert assertFit(p)
        p.screenshot(path=QA / (kind + "-" + str(w) + ".png"))
        if not proof:
            visible = p.locator(".transportHead").evaluate(
                "e=>e.scrollWidth<=e.clientWidth+1"
            )
            assert visible, w
            if w < 500:
                seek = p.locator("#seek")
                assert seek.is_visible()
                seek.fill("12")
                match(p, 12)
                seek.fill("16")
                match(p, 16)
        else:
            assert p.locator("#steps").is_visible()
            if w < 500:
                step(p, T, True)
    resize(p, 1440, 960)
    print("PASS responsive", flush=True)


def exports(p):
    def download(name):
        with p.expect_download(timeout=WAIT) as d:
            p.locator("#" + name).click()
        out = QA / d.value.suggested_filename
        d.value.save_as(out)
        return out

    full = download("download")
    assert sha(full) == sha(TF / "Neuron.ttf")
    p.locator("#inspect summary").click()
    p.locator("#modelFiles").wait_for()
    status = p.locator("#verification").inner_text()
    print("Inspect", status, flush=True)
    assert "match" in status
    weights = download("weights")
    assert sha(weights) == hashlib.sha256(font_table(b"DIFW")).digest()
    p.locator("#arrayToggle").click()
    pick = p.locator("#arrayPick")
    with np.load(weights) as archive:
        for item in archive.files:
            pick.select_option(label=item)
            cells = p.locator("#arrayData span")
            cells.first.wait_for()
            values = np.asarray(
                cells.evaluate_all("list=>list.map(el=>Number(el.title))")
            )
            assert np.array_equal(values, np.ravel(archive[item], order="K")[:16]), item
        print("Verified", len(archive.files), "checkpoint array prefixes", flush=True)
    p.locator("#prompt").fill(
        "a blue toad wearing a gold crown holding a sword driving a red car 0777"
        if META.get("quad")
        else "a blue toad driving a car 0777"
    )
    p.locator("#generate").click()
    step(p, 6, False)
    record = p.locator("#art").text_content()
    p.locator("#pace").select_option(value="full")
    out = download("export")
    print("Export", out.name, out.stat().st_size, flush=True)
    return out, record


def profile(address):
    """Time the same opening prompt in fresh pages and count real text-run paints."""
    with browser() as (ctx, errors):
        for pace in ["quick"] if "--short" in sys.argv else ["quick", "full"]:
            for single in (True, False):
                p = ctx.new_page()
                p.set_default_timeout(WAIT)
                p.goto(address)
                p.wait_for_selector("#loader", state="hidden")
                p.locator("#pace").select_option(value=pace)
                frames = (
                    list(
                        map(
                            int,
                            p.locator("#pace option[value=quick]")
                            .get_attribute("data-steps")
                            .split(","),
                        )
                    )
                    if pace == "quick"
                    else list(range(T + 1))
                )
                if single and (
                    not p.locator("#singlePass").is_checked()
                    or not set(frames).issubset(META.get("replay") or [])
                ):
                    p.close()
                    continue
                if not single and p.locator("#singlePass").is_checked():
                    p.locator("#singlePass").evaluate("el=>el.click()")
                cdp = ctx.new_cdp_session(p)
                paints = []
                complete = []

                def collect(bucket, paints=paints):
                    for item in bucket["value"]:
                        name = item.get("args", {}).get("data", {}).get("nodeName", "")
                        if item["name"] == "Paint" and "id='art'" in name:
                            paints.append(name)

                cdp.on("Tracing.dataCollected", collect)
                cdp.on(
                    "Tracing.tracingComplete",
                    lambda _, complete=complete: complete.append(True),
                )
                cdp.send(
                    "Tracing.start",
                    {"categories": "devtools.timeline", "transferMode": "ReportEvents"},
                )
                report = p.evaluate("""async ()=>{
                    const count=document.getElementById('count'),play=document.getElementById('play')
                    const art=document.getElementById('art'),frames=[],axes=[]
                    const changes=new MutationObserver(()=>{
                      const step=Number(count.textContent.split(' ')[0])
                      if (frames.at(-1)!==step)frames.push(step)
                    })
                    const axisChanges=new MutationObserver(()=>{
                      if (axes.at(-1)!==art.style.fontVariationSettings)axes.push(art.style.fontVariationSettings)
                    })
                    axisChanges.observe(art,{attributes:true,attributeFilter:['style']})
                    changes.observe(count,{childList:true})
                    const start=performance.now()
                    const paint=()=>new Promise(done=>requestAnimationFrame(done))
                    play.click()
                    while(play.dataset.mode==='pause' && performance.now()-start<150000)await paint()
                    await paint();await paint()
                    changes.disconnect();axisChanges.disconnect()
                    return {elapsed:Math.round(performance.now()-start),frames,axes}
                }""")
                cdp.send("Tracing.end")
                for _ in range(100):
                    if complete:
                        break
                    p.wait_for_timeout(50)
                cdp.detach()
                print(
                    "PROFILE",
                    pace,
                    "single pass" if single else "individual",
                    report["elapsed"],
                    "ms, text paints",
                    len(paints) if paints else "unavailable",
                    flush=True,
                )
                assert report["frames"] == frames, report
                assert report["axes"] == [
                    f'"PLAY" {n}' for n in ([T + 1] if single else frames)
                ], report
                if single and paints:
                    assert len(paints) == 1, paints
                check_stage(p, t=T)
                p.close()
        assert not errors, errors


def check(kind, url):
    proof = kind in ("proof", "standalone")
    address = {
        "proof": url + "proof.html",
        "site": url,
        "offline": (OUT / (MODEL_NAME + ".html")).as_uri(),
        "standalone": (OUT / (MODEL_NAME + "-noJS.html")).as_uri(),
    }[kind]
    if "--profile" in sys.argv and not proof:
        profile(address)
        if not any(
            token.startswith("--") and token not in ("--profile", "--short")
            for token in sys.argv
        ):
            return
    print("OPEN", kind, flush=True)
    exported = None
    with browser({"java_script_enabled": not proof}) as (ctx, errors):
        p = ctx.new_page()
        p.set_default_timeout(WAIT)
        p.on(
            "console",
            lambda e: (
                print("Browser warning", e.text[:240], flush=True)
                if e.type == "warning"
                else None
            ),
        )
        start = time.monotonic()
        p.goto(address)
        if proof:
            assert not p.locator("script,canvas,img").count()
        else:
            p.wait_for_selector("#loader[hidden],#loader a", state="attached")
            assert p.locator("#loader").is_hidden(), p.locator("#loader").inner_text()
        assert assertFit(p)
        p.screenshot(path=QA / (kind + "-open.png"))
        print(
            "Rendered", kind, round(time.monotonic() - start, 2), "seconds", flush=True
        )
        memory(ctx)
        match(p, T)
        if "--controls" in sys.argv:
            controls(p, proof)
        if "--actions" in sys.argv or "--stories" in sys.argv:
            actions(p, proof)
        if "--suggestions" in sys.argv and not proof:
            suggestions(p)
        if "--examples" in sys.argv and not proof:
            shuffled_examples(p)
        if "--steps" in sys.argv:
            for k in range(T):
                step(p, k, proof)
            step(p, T, proof)
        if "--panels" in sys.argv and not proof:
            panels(p)
        if "--playback" in sys.argv:
            playback(p, proof)
        if "--mobile" in sys.argv:
            mobile(p, kind, proof)
        if "--downloads" in sys.argv and not proof:
            exported = exports(p)
        memory(ctx)
        assert not errors, errors
        print("PASS", kind, flush=True)
    if exported:
        with browser({"java_script_enabled": False}) as (ctx, errors):
            p = ctx.new_page()
            p.set_default_timeout(WAIT)
            p.goto(exported[0].as_uri())
            assert not p.locator("script,canvas,img").count()
            assert p.locator("#stage pre").text_content() == exported[1]
            assert p.locator("#step6").is_checked()
            assert p.locator("#full").is_checked()
            match(p, 6)
            memory(ctx)
            assert not errors, errors
            print("PASS exported script-free HTML", flush=True)


if __name__ == "__main__":
    with local(SITE) as url:
        for target in [s for s in sys.argv[2:] if not s.startswith("--")] or ["site"]:
            check(target, url)
