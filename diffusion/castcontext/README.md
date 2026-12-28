# Cast directional denoising

A research variant of the six-character Cast latent font. One extra learned conditional update improves local joins on both readouts. Several backgrounds still have broken silhouettes. At 192 × 128 the model sometimes loses precise contact with a steering wheel or keyboard. Keep the original Cast model for comparison.

[192 × 128 browser proof](comparison-2.png) · [96 × 64 browser proof](comparison-1.png)

The three columns show the original Cast, the learned directional posterior at step 8, and its confidence-gated update at step 9. Each column is real shaped text. The two right columns use the same font. Chrome ran offline with page scripts disabled. All 552,960 pixel centers agreed with the independently decoded expected colors. Seeds 0 through 5 appear once each, in the frozen held-action order. The broken sun beside the piano illustrates a remaining failure.

## Rebuild the two verified fonts

Run these commands from this directory, with the existing Glyphs compiler under `../../glyph`, `../family`, `../latent` and their imports. The first command uses only Python 3.11+ standard library and Node. The second also uses NumPy, fontTools and uharfbuzz.

```sh
python -B rebuild.py
python -B smoke.py
```

The expected sources in `../latent/detail/cast` and `../latent/detail/cast96` are `actors.u16`, `worlds.u16`, `fusion.u16`, `prior.json`, `codec.json` and `decoder.u8`. Use `--banks PATH` to point at a different parent of these two directories. The first three files are identical in both. The 1,481,888-byte `program.xz` contains edge dictionaries, learned transition quantiles and the review table. It contains no test captions, tapes or rasters. `program.json` pins both inputs and outputs. Rebuilding verified all four font digests, including the two intermediate trace fonts.

| Output under `out/rebuild` | Size | Glyphs | Default axis |
|---|---:|---:|---:|
| `review25-edge9/Latent.ttf` | 44,485,292 bytes | 60,844 | PLAY 9 |
| `review25-edge996/Latent.ttf` | 44,341,476 bytes | 58,682 | PLAY 9 |

Use the original Cast line format and entropy formatter. The public text contains a caption, separator, one style digit, 1,536 reveal and quantile pairs and a final period. The 32-way style selector and authored grammar stay unchanged. Only the shaper executes generation. PLAY 0 is masked, PLAY 1–8 disclose bins in order, PLAY 9 performs one synchronous conditional mode update. Both fonts use identical GSUB bytes and different learned COLR readouts. A default-axis smoke test shapes 768 lines in each rebuilt font, verifies the two expected image-stream hashes and checks 23,592,960 visible cells. It needs no source artwork, PyTorch, probe weights or display server.

## What changed

1. Keep the paired Cast fields, 48 × 32 latent grid, 12,288-token codebook, 3,392 experts, top-32 candidate sets, 32 midpoint quantiles, 0.45 sampling temperature and all input strings fixed. The model receives no target image, segmentation mask, landmark or high-resolution bypass.
2. Learn four values per exposed touching edge from both trained readouts. Cluster the weighted color and luma features into 24 groups. Merge them using training-only conditional information about the expert's target rank. Zero indicates an undisclosed or off-grid neighbor. Compress each axis's 25 raw pairs to 9 states using the same criterion, accounting for the eight-bin masks. The main reverse distribution still has 81 contexts. The wider 16 × 16 control costs over three times as many transition entries.
3. Fit matched 12,500-update neural controls with 4,096 examples per update. The brightness and directional models use exactly the same draw schedule. The training diagnostics in the fit logs do not estimate generalization.
4. Fit a second family by integrating all 16 possible visibility patterns for each training observation. Their exposure weights equal the average over eight release times of the probability of the exact mask. Simultaneous releases never observe each other. The histogram backs off from the joint horizontal and vertical state to a product of smoothed per-axis conditionals divided by the expert marginal. Add a half-count for each supported symbol when estimating this marginal. The directional fit uses axis pseudocount 8 and joint pseudocount 32. These were selected with 1,584 internal calibration rows drawn from the 15,840 training rows and all counts were then refit. The codebook, candidate support and tag grouping already use all training rows. Treat calibration scores as tuning diagnostics. Only 86.23% of training-site labels lie inside the fixed top-32 support.
5. The extra update uses the learned, untempered conditional mode after all neighbors have been disclosed. Replace a symbol if the top probability reaches 0.25, otherwise keep the original sampled symbol. The gate is a chosen threshold. Its posterior comes from the same estimated table. This deterministic update reads the final noisy sample and performs no additional sampling. It changes 14.55% of step-8 symbols on the first panel.

In `review.mjs`, the reverse-chain passes preserve the outgoing tags of already visited neighbors until both sides of the axis have been read. GDEF hides the retained original label and expert from vertical lookups. A final per-expert substitution chooses the update or restores the sample. The working alphabet fits the glyph budget and a single distance-one class dispatch handles all experts. The initial distance-two version crossed a class-table split and missed some first-column experts. The trace test caught it before the measured font was frozen.

## Confirmation panel

The first panel compared all methods, including gates at 0, 0.25, 0.50 and 0.75. We then froze the 0.25 candidate and a second panel in `transfer-panel.json` before generating the confirmation frames. It changes the requested color, setting, lighting and local tape draws for each of the 12 original actor/action pairs. Both 32-seed groups per pair retain the same style-selector coverage. These are 24 new prompts and 768 fresh strings. They cover the same six held-out actor/action families and six seen families. This does not test unseen subjects or unconstrained language.

| Measure over 768 matched strings | Cast 96 | Refined 96 | Cast 192 | Refined 192 |
|---|---:|---:|---:|---:|
| Excess edge rate at block joins, pp | 13.05 | 10.72 | 22.65 | 20.02 |
| Straight contour continuation | 58.81% | 59.92% | 53.53% | 54.27% |
| Same two inks across join | 33.14% | 36.60% | 30.85% | 34.42% |
| Straight or diagonal continuation | 79.75% | 81.09% | 65.41% | 67.53% |
| Total edge rate | 24.07% | 23.11% | 12.50% | 12.01% |
| Strict speckles per frame | 12.32 | 11.38 | 5.64 | 4.55 |
| Eight-neighbor singletons per frame | 47.94 | 49.97 | 19.68 | 19.24 |
| Actor, action and pose recognized | 768 | 767 | 761 | 759 |
| Explicit color recognized | 744 | 746 | 736 | 733 |
| Contact majority | 721 | 734 | 692 | 710 |
| Driving contact, of 128 | 116 | 119 | 99 | 99 |
| Keyboard contact, of 128 | 121 | 125 | 125 | 120 |
| Median native shaping time | 6.77 ms | 13.78 ms | 6.59 ms | 13.63 ms |

Each of the 768 high-resolution frames had less excess at block joins. At the lower resolution, 765 improved. A paired bootstrap resampling the 24 prompts 5,000 times gives descriptive 95% intervals for the change of −3.00 to −2.30 percentage points at 192 and −2.70 to −2.01 at 96. This is evidence of less alignment with the patch grid. Lower overall edge rates also suggest smoothing. It does not establish superior perceived quality.

The aggregate contact changes have intervals spanning zero. At 192, mean per-reader wheel straddling fell from 85.16% to 79.43%, keyboard positioning from 95.05% to 91.67%, and body-behind-door from 97.66% to 97.40%. The independent synthetic fault classifier marked all 256 driving and keyboard cases clean for both methods, showing limited sensitivity to these differences. At 96 the increase in eight-neighbor singletons was also consistent across prompts. Treat anatomy and identity scores as image-only diagnostic estimates from three frozen Cast readers, with no human judgments. The shared families and styles reduce effective sample independence.

## Exploratory controls

The first panel had all 12 Cast prompts × 32 exact original tapes. Each row uses the same actor and world priors. Only the reverse conditional and optional update change. The directional neural 81-state and posterior 81-state variants and the selected refinement were compiled. The other rows are numerical ablations with fully enumerated quantiles.

| 192 × 128 model | Grid excess, pp | Same inks | Strict speckles | Singletons | Contact of 384 |
|---|---:|---:|---:|---:|---:|
| Original Cast | 22.89 | 30.14% | 5.91 | 19.83 | 360 |
| Matched brightness network | 22.95 | 30.06% | 5.88 | 19.68 | 363 |
| Directional network, 81 | 22.03 | 31.26% | 5.66 | 19.61 | 358 |
| Directional network, 256 | 21.89 | 31.31% | 5.76 | 19.85 | 362 |
| Brightness posterior | 22.68 | 29.85% | 6.08 | 20.58 | 358 |
| Directional factors only | 21.30 | 31.73% | 5.63 | 20.78 | 358 |
| Directional posterior | 21.31 | 31.70% | 5.67 | 20.86 | 363 |
| Update every symbol | 19.98 | 33.47% | 5.01 | 19.51 | 365 |
| Update at 0.25 | 20.02 | 33.64% | 4.80 | 19.05 | 367 |
| Update at 0.50 | 20.48 | 33.04% | 5.05 | 19.72 | 367 |
| Update at 0.75 | 20.98 | 32.20% | 5.54 | 20.22 | 362 |

Grid excess is the mean probability of an ink change at a block boundary minus the corresponding probability inside a block, averaging horizontal and vertical directions. Continuation follows an existing edge across the next block boundary. The strict version tracks the same two ordered colors. A strict speckle differs from all four axial neighbors that agree with each other. An eight-neighbor singleton lacks any equal-colored neighbor. Neither rule can distinguish an intended sparkle from an artifact.

## Reproduce the full experiment

The full study also uses `../latent/detail/cast/training.npz`, the original fonts and lock files, the existing `../latentcontext` and `../latentablations` helpers and the frozen `../casteval` package including its probe checkpoints and `../caststudy/plan.json`. Use `../latent/cast` metadata and the original model compiler. The compact rebuild above needs only the six source files per bank and existing compiler code. The private source list in `include.txt` excludes temporary fonts, generated scene streams, raw joint-count caches and debug files.

Recorded environments used Python 3.13.13, NumPy 2.3.4, CPU PyTorch 2.9.1, fontTools 4.69.1, uharfbuzz 0.57.0 with HarfBuzz 15, Node 22.22.0, Playwright, Pillow and Chrome 159. GPU fitting and probe evaluation used Python 3.11, NumPy 1.26 and PyTorch 2.4.0 with CUDA 12.4. The included neural checkpoints preserve fitted weights. Omit the first two optional fitting commands to reuse those checkpoints. Fitting again on other devices can change the learned values.

```sh
python -B encode.py
python -B fit.py
```

The full reproduction sequence uses the existing checkpoints and requires the original training assignments. Each command writes only here. The direct neural controls and the separate empirical posterior are both evaluated.

```sh
python -B emit.py
python -B bayes.py edge9 bit9
python -B refine.py
python -B audit.py
python -B compile_fonts.py
python -B native.py
python -B probes.py
python -B measure.py
python -B transfer.py
python -B confirm.py
python -B analyze_transfer.py
python -B browser.py
```

After verified reconstruction, `python -B rebuild.py --pack` refreshes the compact program and verifies the rebuild. The paired records in `measures-1.npz` and `measures-2.npz` are keyed by method, two underscores and measure. Confirmation arrays store all 768 baseline rows followed by 768 candidate rows. See `results-*.json` and `confirm-*.json` for per-group estimates and paired changes.

Independent NumPy enumeration checked 81,638,656 decisions with zero mismatches. The trace and visible fonts matched every final exploratory string and every step on two fixed seeds per prompt. The confirmation pass checked both methods at both scales against all 47,185,920 final palette cells. Native timing measures HarfBuzz shaping after loading. It excludes download, font sanitization, text assembly, layout and paint.
