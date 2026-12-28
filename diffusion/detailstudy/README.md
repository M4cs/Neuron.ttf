# Paired 192 × 128 targets for the latent decoder

This directory contains supervision produced by re-running the original drawing programs in `../designstudy`. It does not contain neural model output. Each row matches the example ID, seed, split, subject, pose, action and scene at the same offset in the 96 × 64 corpus.

## Reproduction

Run from this directory with Node 22.22.0 or a compatible version with `node:zlib.crc32`. No packages, network, GPU or existing low-resolution rasters are required. Keep the source files, plan and frozen split of the sibling study in place.

```sh
node test.mjs
node pilot.mjs
node generate.mjs
node audit.mjs
```

When `out` already exists, skip creation and verify it in place instead. The verification path re-renders all 11,520 pairs, checks all eight file hashes, recomputes the audit independently and leaves the frozen outputs untouched.

```sh
node generate.mjs --check
node audit.mjs --check
```

The pilot consists of 12 matched rows in `pilot/ids.json`. The two pairs per row in [the proof sheet](pilot/compare.png) show the original next to the new rendering at the same display size. Their respective display magnifications are 4× and 2×.

## Representation

- `out/scenes.u8` and `out/masks.u8` each contain 283,115,520 bytes. Read contiguous uint8 in [11520, 128, 192] order. Element [id, y, x] is at byte (id × 128 + y) × 192 + x.
- `out/palette.json` contains the same 16 sRGB triples. Masks encode visible environment, actor, interactive prop and foreground as 0–3.
- `out/rows.jsonl` uses high-resolution coordinates. Integer world centers map to 2x + 0.5, and sun radius doubles. Visible actor bounds are recomputed from the new mask. A new sample is offset ±0.25 world units on both axes from its parent center.
- [The manifest](out/manifest.json) includes SHA-256 hashes for the frozen source and companion files. The scenes hash is `e6510f52d2015487b538fedc4992d5a5810ff60590aadff5c9de45999fb33283`.
- The metadata retains the original 8,640 training rows. The latent protocol separately withholds 439 purple flying foxes. Use its selection by ID to avoid accidentally fitting the color holdout.

The high-resolution renderer takes only the example descriptor. It evaluates analytic ellipses, polygon scanlines, square-nib strokes and inclusive point and rectangle brushes at the denser sample centers. The water reflection program asks for a shade in world coordinates. It takes the local mode of the four samples already drawn in the high-resolution sky. The native renderer runs afterward to check the original metadata, anchors and file hashes.

## What changes

| Region based on native mask | Multicolor 2 × 2 cells | Nearest color error | Best constant-cell error |
| --- | ---: | ---: | ---: |
| All | 13.43% | 5.24% | 4.96% |
| Actor | 30.77% | 11.53% | 11.10% |
| Interactive prop | 36.56% | 13.55% | 12.97% |
| Environment | 7.35% | 3.00% | 2.82% |
| Foreground | 15.44% | 6.11% | 5.69% |

The last column lets an oracle assign each 2 × 2 output block its most frequent target color. This lower bound applies only to decoders constrained to a single color per block. For 95.61% of nearest-neighbor errors, at least one of the original 3 × 3 neighbors contains the target color. The neighborhood statistic measures available colors and says nothing about whether a model can choose correctly. [The audit](audit.json) includes split and action breakdowns.

Across 11,520 scenes the visible masks passed all eye, grip, float, rod-tip and two-pixel border checks. All 20,160 hand or wing-root proximity checks passed the original thresholds in world units. Nearest mask IoU against high-resolution labels was 0.9652 on actors and 0.9225 on interactive props. These checks concern visible masks and proximity, with no claim of physical contact or depth recovery.

In the pilot, round helmets, fishing rods, diagonal wings and curved guitar bodies show finer edges. Axis-aligned details such as windows, water bands and square glints remain blocky. Geometry, drawing order and design diversity are inherited from the authored corpus. The new targets add contour information without additional subject designs or learned semantics.
