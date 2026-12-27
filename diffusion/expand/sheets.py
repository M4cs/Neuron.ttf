"""Read-only training-target checks with optional contact sheets."""

from pathlib import Path
import argparse
import base64
import json
import math
from PIL import Image, ImageDraw, ImageFont
import numpy as np

root = Path(__file__).parent


def run():
    p = argparse.ArgumentParser()
    p.add_argument("first", nargs="?", type=int, default=0)
    p.add_argument("last", nargs="?", type=int, default=48)
    p.add_argument("--name", default="sheet")
    p.add_argument("--width", type=int, default=7)
    p.add_argument("--step", type=int, default=2)
    p.add_argument("--src", default="out/drawings.json")
    args = p.parse_args()
    raw = json.loads((root / args.src).read_bytes())
    if isinstance(raw, dict):
        raw = [dict(name=k, shape=v) for k, v in raw.items()]
    batch = raw[args.first : args.last]
    step = args.step
    if not batch or step <= 0 or args.width <= 0:
        p.error("Select a nonempty slice and positive step and width")
    size = max(row["shape"][0] for row in batch)
    ww = step * (size + 7) + 22
    hh = step * (size + 5) + 32
    sheet = Image.new("RGB", (ww * args.width, hh * math.ceil(len(batch) / args.width)), (226, 220, 213))
    pen = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=11)
    for j, row in enumerate(batch):
        n, colors, bits = row["shape"]
        indices = np.frombuffer(base64.b64decode(bits), np.uint8).reshape(n, n)
        occupied = np.pad(indices > 0, 1)
        border = occupied[1:-1, :-2] | occupied[1:-1, 2:] | occupied[:-2, 1:-1] | occupied[2:, 1:-1]
        pixels = np.array([[245, 241, 230], *colors], np.uint8)[indices]
        pixels[(indices == 0) & border] = [22, 14, 39]
        tile = Image.fromarray(pixels).resize((step * n, step * n), Image.NEAREST)
        x = (j % args.width) * ww
        y = j // args.width * hh
        pen.rounded_rectangle((x + 2, y + 2, x + ww - 2, y + hh - 2), 8, fill=(245, 241, 230))
        sheet.paste(tile, (x + (ww - step * n) // 2, y + 9))
        pen.text(
            (x + ww // 2, y + hh - 17), row["name"][: ww // 6], anchor="mm", font=font, fill=(44, 40, 64)
        )
    (root / "check").mkdir(exist_ok=True)
    sheet.save(root / "check" / (args.name + ".png"))


if __name__ == "__main__":
    run()
