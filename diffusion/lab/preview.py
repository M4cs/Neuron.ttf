import os
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
sys.path.insert(1, str(root.parents[1] / "qa"))
from browser import assertFit, browser, goto, local, resize

out = root / os.getenv("LAB_OUT", "out")
slug = os.getenv("LAB_SLUG", "Neuron-Max")
target = out / "site"
folder = {"Neuron-Max": "max", "Neuron-Ultra": "ultra"}.get(slug, "")
if (target / folder / "index.html").is_file():
    target /= folder
check_dir = root / os.getenv("LAB_CHECK", "check")


def check(kind="site", names=()):
    proof = kind in ("proof", "standalone")
    with (
        local(target) as url,
        browser({"java_script_enabled": not proof}) as (ctx, errors),
    ):
        p = ctx.new_page()
        p.set_default_timeout(180000)
        path = {
            "proof": url + "proof.html",
            "standalone": (out / (slug + "-noJS.html")).as_uri(),
            "site": url,
            "offline": (out / (slug + ".html")).as_uri(),
        }[kind]
        goto(p, path)
        if not proof:
            p.wait_for_selector("#loader", state="hidden")

        def shot(name):
            check_dir.mkdir(exist_ok=True, parents=True)
            assert assertFit(p)
            p.screenshot(
                path=str(check_dir / f"{os.getenv('LAB_SHOT', '')}{kind}-{name}.png"),
                full_page=False,
            )

        for name in names or ("1440x960", "1280x800", "390x844", "320x720"):
            w, h = map(int, name.split("x"))
            resize(p, w, h)
            shot(name)
        assert not errors


if __name__ == "__main__":
    check(sys.argv[1] if len(sys.argv) > 1 else "site", sys.argv[2:])
