# Released Neuron coverage and teacher baseline

One frozen English panel goes through three unmodified released OpenType programs. The suite lives in `../../research/unification-v1.json`. Its 64 prompts, 10 integer seeds and SHA-256 are fixed in `common.py`. Captures use four decimal digits, a vertical bar and each tier’s original noise tape. The same vocabulary appears in `xl`, `hd` (Ultra) and `max`. The separate directory `ultra` is an older training source.

## Main observations

All 1,920 runs agreed on native parser controls across tiers, including the active subject substitutions and the camera. The 14,991,360 output cells agreed with the integer reference on all eight fields and positions. The reference uses the original learned release tensors. This proves implementation parity. It cannot judge whether an eagle looks right, a car contains its driver or a hand touches a key.

| Output | TTF bytes | Median 0 | 8 | 16 | 32 cycle |
|---|---:|---:|---:|---:|---:|
| XL 72×48 | 51,782,880 | 138 | 154 | 178 | 212 |
| Ultra 96×64 | 69,447,104 | 238 | 269 | 297 | 365 |
| Max 144×96 | 118,341,608 | 559 | 647 | 701 | 844 |

Times are milliseconds for one warm HarfBuzz shape, 24 captions per stage, in rotating stage order on a shared development machine. The original PLAY axis exposes 0–16 and an extra replay mode at 17. `cycle.py` builds an in-memory 32-pass cost control by executing the same schedule twice. No new 32-step model was trained. Checks include five trajectories for each stage and size. Loading, website work, browser paint and changing prompts have separate costs.

Chrome with page JavaScript disabled rendered the 64 prompts at seed 0000. Across all three sizes every one of 1,499,136 pixel centers matched the native glyph-color trace. See `out/*/chrome-0.png` in row-major suite order. These tests use three CSS pixels per logical cell. They do not cover arbitrary scale, Firefox or Safari. XL and Ultra were first checked with an intercepted local response. Max used loopback HTTP to avoid protocol size limits. The replay script uses a loopback-only server for every tier.

## Semantics

The vocabulary declares 2,062 subject labels, including 112 action targets, 144 scenes plus paper, 4,897 layouts, 12 colors, 14 lights and 29 camera settings. Counting entries as distinct concepts overstates coverage. The unmodified full TTF selected the target for one literal per subject or scene in all three catalogs. Compact Parser.ttf recognized 35,053 direct object spellings and 2,079 scene spellings, then 99,391 of 99,518 fallback object spellings and 19,125 of 19,162 fallback scene spellings. The sweeps check singleton label IDs only.

`routes.csv` joins declaration, matched lexical tokens, unconsumed tokens, terms whose deletion leaves controls unchanged, and final native routing. An inert token can be redundant. Unknown words can silently disappear. `rubric.psv` records a single post-hoc reading of the suite’s requested controls. Of 56 positives, 21 received the requested controls, six a plausible alternative, and 29 a partial route. Of eight negative controls, four avoided the specific prohibited route, three triggered an erroneous substitution, and one wound up on blank paper without an abstention code. Avoidance alone is weak evidence. `review.jsonl` anchors the illustrated route to seed 0000 and records every camera. Unique output hashes can reflect only a camera or single-pixel change.

## Reproduction

Use Python 3.11 with NumPy, uharfbuzz and psutil. Browser checks also require Pillow, Playwright and installed Chrome. Set LEGACY_DIFFUSION to a read-only release diffusion tree if it differs from ~/glyphs/Neuron.ttf/diffusion. Set LEGACY_SUITE only for a relocated copy with identical bytes. No live server is needed.

```
python -B capture.py
python -B catalog.py
python -B lexicon.py
python -B browser.py
python -B benchmark.py
python -B assess.py
python -B inventory.py
```

The longest stage launches six capture workers. The source package omits regenerable dense arrays and process logs. Each capture manifest records their sizes, hashes and seed ordering. `inventory.py` accepts the compact package alone when the original release is accessible. Timing, memory, browser version and random server port are run-specific. Check the frozen files before rerunning using `node verify.mjs`. Reproduce in a scratch copy so timing records remain intact.

For teacher extraction, feed these integer weights and inverse geometry only to an isolated offline process. The sibling legacyteacher experiment verifies a curated image subset against native shaping. No website, release, font or DNS change is made by these experiments. Respect the original project’s attribution and third-party notices, including those in ../legacyteacher/notices/.
