# Varsages

Four original human wizard portraits for the Neuron.ttf training experiments. The comparison in [exchange.png](out/exchange.png) keeps the same hands, robe and prop for each row. Its first column uses the earlier cached wizard crop. [Portraits](out/heads.png) and [body examples](out/poses.png) show all four new variants. These are authored native labels and offline composites. No font, model weights or generated samples are included.

The earlier crop combined one large bright eye, a long yellow nose and a dark pointed beard. The new three-quarter faces keep both eye positions, a separate rounded nose, cheek, ear, smiling mouth and white moustache. Northwind has wind-swept silver hair, Starwell winks under a folded hat, Ember glass has clustered curls and a split beard. Thistle crown is held out. They share facial primitives, palette and designer. This is a variant split only.

## Contract

Run from the parent diffusion directory with NumPy installed.

```python
import varsages
rows, x = varsages.load('train')   # (3, 72, 80) uint8
test_rows, y = varsages.load('test')  # (1, 72, 80)
```

- Layouts 0–2 are for fitting. Layout 3 is reserved. `load(None)` returns all four in global order. IDs remain global in the test split.
- Each head is left-facing with a native 80 × 72 crop. Palette IDs 0–15 match Varhandling and Varsnacks. ID 16 is clear. The nominal name is wizard, legacy noun `person-mage`, ID 442.
- The nominal face center is [40, 36]. The lower lip is [21, 49], or [−19, +13] relative to the face. Add that offset to the body face point to recover the registered mouth. Coordinates use x then y, zero based.
- `out/heads.u8` contains four contiguous row-major arrays. The combined SHA-256 is `971300c9821aa17f710be2dc2db91ea1b1cf6e9a1c4e4f3d354fe9b2102706ba`. See `out/rows.jsonl` for per-image hashes and anchors. All four contain a single 8-connected foreground, transparent borders and 13 visible inks. Each pair differs at 1,556–2,611 pixels, including 447–923 silhouette changes.

## Registration

The offline diagnostic composes the Varhandling back, portrait, Varsnacks object, and Varhandling front in that order. It tests 4 portraits × 14 action/prop pairs × 6 gestures on 192 × 128 native labels. Each prop uses its training layout given by gesture modulo 3. The 210 train checks cover layouts 0–2 with gestures 0–4. The remaining 126 include a held portrait and/or gesture 5. Source positions repeat across portraits. These counts measure geometry only.

- In 336/336 checks the head overlaps the back layer and both eye centers remain visible. A wink still counts as a visible center. At least 86.62% of head pixels remain visible.
- In 156/192 eating checks the nearest visible food pixel sits on the lip anchor. The maximum gap is 3.606 pixels. For drinking, 28/72 align exactly and the maximum gap is 7 pixels. A visible prop pixel can belong to a rim or handle.
- In 320/336 checks each grip has a pixel of prop overlap with the front layer within 10 pixels. Pizza and carrot miss one or more contacts at gestures 1 and 4 for all four portraits. This loose proxy does not certify plausible grasping, drinking or biting.
- `out/registration.json` includes every measurement. Its anchor booleans report whether the object and front leave the point clear. `distance` measures lip to nearest visible object pixel.

## Reproduce

From this directory use Node.js with built-in modules, Python 3.11 and NumPy. The registration script additionally needs sibling Varhandling and Varsnacks with their own dependencies and data. Rebuilding the comparison sheet uses the earlier sibling `varhandling/portrait-cache.npz`. No external assets are downloaded.

```text
node verify.mjs
node build.mjs --check
python -B audit.py
python -B register.py --check
```

To rebuild run `node build.mjs`, `python -B audit.py --write`, `python -B register.py`, then `node verify.mjs`. `node proof.mjs` can independently rebuild the portrait sheet. PNG compression can differ across Node versions. The contiguous label arrays, row files, and numeric registration checks are the key comparisons. `include.txt` is the portable file list.

All new source artwork is procedural. The curve helper adapts our original Varmounts drawing primitives. The earlier crop, body and prop labels appear only in diagnostics. No third-party artwork or runtime JavaScript renderer is needed by these labels.
