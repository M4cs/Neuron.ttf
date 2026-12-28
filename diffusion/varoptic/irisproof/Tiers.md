# Lens • one tape at three resolutions

Open `camera/tiers/index.html` directly from disk. Select a prompt and step, then switch font resolution. The same three text nodes power all 153 combinations. The visible node for each prompt survives resolution changes, PLAY changes and the plain-text switch. The font download link follows the selected resolution.

Keep `index.html`, the three relative `Lens-<width>.ttf` files, `inputs.txt`, `inputs/*.txt` and `TF-FLOWERS-CREDITS.txt` together. The generated proof totals 142,376,932 font bytes plus the HTML, tape and attribution files. The `checks` folder is optional for viewing.

## What changes

The three full fonts have byte-identical GSUB, GPOS, GDEF, cmap, fvar and CPAL tables. The Lens sampler makes 6,144 discrete choices in a 96 × 64 grid. The same choice index selects a different-size local patch in each decoder.

| Native pixels | Patch | Source export | Font bytes |
|---|---|---|---:|
| 96 × 64 | 1 × 1 | camera/lens96 | 47,320,612 |
| 192 × 128 | 2 × 2 | camera/lens | 47,416,708 |
| 384 × 256 | 4 × 4 | macro | 47,639,612 |

The test uses the original Lens picks 0, 3 and 6. The exact inputs are “a sunflower” at seed 21, “a dandelion” at seed 5 and “a rose” at seed 1. Each byte string is compared with the existing frozen Lens script-free package before generating the new proof. One set of three files covers all resolutions. Radio buttons and CSS select only a family and PLAY coordinate. A smaller native model learned from a GPU diffusion teacher trained with TF Flowers.

High-resolution patches may contain finer color variations, but a larger decoder cannot change the underlying scene choices. The optional final-frame difference report quantifies departures from direct nearest-neighbor enlargement. It has no external reference for photographic correctness.

| Final frame | Changed pixels from nearest 96 → 192 | Changed pixels from nearest 192 → 384 | Nonuniform 2 × 2 groups in the 384 output |
|---|---:|---:|---:|
| Sunflower | 17.88% | 4.54% | 8.97% |
| Dandelion | 20.67% | 3.64% | 8.54% |
| Rose | 13.17% | 1.62% | 3.69% |

The additional detail at 384 × 256 is modest for these examples. Each fraction counts a display cell as changed if any of its RGB channels differs from the corresponding replicated lower-resolution pixel. The last column checks for at least two distinct RGB values within each aligned group of four cells.

## Reproduce

Use the existing numerical and browser dependencies described in [the main instructions](README.md). Run from this source folder. All generated proof items, temporary profiles, screenshots and reports stay under the separate `camera/tiers` tree.

~~~powershell
$env:NEURON_STORE = 'E:/Glyphs/Neuron-Research'
$env:PYTHONPATH = (Resolve-Path ../../../../packages).Path
python -B tier_browser.py
python -B tier_audit.py
python -B tier_sheet.py
~~~

The first command runs the native comparison, builds the offline package and exercises both browsers in parallel. For a diagnostic subset use `--quick`. The read-only audit verifies complete runs only. The final command renders the nine held final images through HarfBuzz, verifies their RGB hashes and writes `checks/comparison.png` and `checks/difference.json`.

## Checks

The native test compares 313,344 token positions in the Lens trace against a CPU reference, then verifies each font's actual COLR patch table, layout and decoded output. The 153 native frame comparisons cover 6,580,224 cells. The desktop test uses a 768 × 512 frame, with integer scales of 8×, 4× and 2×. The narrow test uses a 384 × 256 frame, with integer scales of 4×, 2× and 1×. Firefox and Chrome run with page JavaScript disabled. External browser automation clicks the controls, checks visibility and compares every frame to the numerical result.

An additional step-8 test changes the resolution while paused and checks the output again. The selection test verifies the complete text, node identity and exact restoration of the image after reading it as text. The audit recomputes all tested display hashes directly from the CPU sampler and external decoder matrices. This checks exact implementation parity for three selected prompts, two sizes, and Windows desktop browsers at device pixel ratio 1.

The main receipts are `checks/native.json`, `checks/package.json` and `checks/full/summary.json`. Full capture hashes and representative screenshots are in the browser-specific `checks/full` subfolders. Keep the complete local proof together with its photographer credits.

Chrome 159.0.8154.113 and Firefox 162.0.2 matched 612 of 612 primary frames, covering 150,405,120 RGB pixels with zero mismatches. All 36 text selections and restorations passed, as did the separate 24 resolution switches paused at step 8. The observed full run took 131.496 seconds. The read-only audit independently matched the hashes from both browsers to the reference.
