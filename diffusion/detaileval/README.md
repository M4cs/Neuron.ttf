# Three held subjectâ€“action pairs

[The browser comparison](comparison.png) shows a robot reading, a fox playing guitar and a toad flying. Each left panel uses the baseline and its right neighbor uses the transfer model. The numbers identify seeds. Color labels give each model's planned color. The HTML proof renders the actual text with the two original fonts and no page scripts. Chrome matched 147,456 sampled pixel centers in 24 panels.

## What survived the holdout

Each font received identical public prompt strings and tapes for 32 seeds per prompt. There are 16 structural choices per prompt, each used by two distinct tapes. The held comparison contains 96 outputs per font. All 768 frames across all 12 prompts agreed exactly with their numerical references under HarfBuzz.

| Readout on 96 frames | Baseline | Transfer |
| --- | ---: | ---: |
| Subject, action and coarse pose each | 96 | 96 |
| Planned color | 96 | 94 |
| Planned design | 92 | 91 |
| Contact rule passed by at least two readers | 95 | 95 |
| Contact rule passed by all three readers | 93 | 83 |
| Isolated palette cells near the eye | 3.69% | 5.13% |

Semantic values come from the argmax of the mean probabilities of three separately initialized probes. The reader sees pixels only. Matching the presumed category is a weak quality test. Robot 0 and 11 and toad 1 and 11 show substantial speckling and broken contours. The three face readers agree with one another about color for only 16 of 32 transfer reading robots. The isolated-color fraction averaged 6.17% there. This fraction counts pixels matching none of their eight neighbors, inside the predicted actor mask in a 15 Ã— 15 eye-centered patch. It also counts intentional single-pixel highlights.

The two planned color errors were bronze â†’ red on robot seeds 4 and 20. Both use the same structural slot. A reed toad read as a bull toad in four frames. The words, tapes, designs and poses are paired. The planned color changed between models in 28 of 96 pairs and all 32 guitar scenes also differed in sun height. The 68 same-color pairs scored 68/68 for planned color under both models. These comparisons address these compact model families and these specific prompts.

## Calibration and fault sensitivity

Training used 5,678 authored IDs from the transfer-training pool of 6,473. The other 795 IDs, selected by seed modulo eight, were kept for familiar-pair calibration. Every variation of a source ID stays on the same side. All 1,728 action-holdout and 576 combination-holdout examples were excluded from the probes. The baseline saw each of these action pairs in other settings. The transfer font saw none. All three generated prompts use the separately held setting. No reference artwork, pose, masks, plan labels or derived features are supplied as input to either font or to the evaluator at scoring time.

The segmentation and keypoint network estimates eye, hip, near grip, far grip and one item landmark. Its local face reader sees a 24 Ã— 24 patch at the estimated eye, and the action/pose reader sees only the estimated actor and prop silhouettes. The three poses are tightly linked to the four actions. They do not establish fine anatomy. A separate classifier reads all pixels for the control interventions.

| Authored control | N | Actor IoU | Prop IoU | Subject and action | Correct planned color |
| --- | ---: | ---: | ---: | ---: | ---: |
| Familiar calibration | 795 | 0.992 | 0.982 | 100% | 100% |
| Held action | 1,728 | 0.968 | 0.961 | 100% | 99.88% |
| Held setting and action | 576 | 0.971 | 0.961 | 100% | 100% |

A grip must sit on actor ink and have a prop within five pixels in Chebyshev distance. Flying uses the near wing root and a seven-pixel radius. The same rule is computed separately by each reader. On the 1,728 clean action-holdout controls, at least two readers passed 99.36%. That rule also passed 53.8% of deliberately displaced items and 32.1% of inverted layer orders. It misses important failures.

A separate classifier detected 99.36% of displaced items and 100% of inverted orders on those controlled action-holdout cases. The displacement controls redraw gear at a finite offset from the body. The ordering controls paint an item over the hands and face, or bring the far wing in front. The intervention changes visible pixels in every case. A model can learn these specific artifacts. On the 96 transfer images, the averaged probabilities flagged toad seed 9 as displaced and no image as layer-inverted. No image received two individual fault votes. Predictions differed across readers in 22 of the 96 frames. Physical contact and 3D depth remain unverified.

[Detailed results](results.json) retain all prompt groups, author and codec controls, individual probe outcomes, the color-matched subset and a sensitivity analysis resampling structural slots jointly across prompts. [The frame table](predictions.csv) identifies uncertain examples. The resampling intervals quantify variation across this finite bank of slots only.

## Reproduction

Use the same work tree, the original sibling `designstudy/out` and the two frozen `latent/design/{fit,transfer}` directories. Use Node 22 and Python 3.11 with NumPy 1.26.4, PyTorch 2.4.0+cu124, uharfbuzz 0.57.0 and fontTools 4.69.1. In this workspace the local Python 3.11 package path is `../../../gpu-packages;../../../packages`. For browser proof use Python 3.13 with `../../../packages` and local Chrome, Pillow and Playwright. The Windows Playwright dependencies here target Python 3.13.

```sh
node controls.mjs
python -B shape.py
python -B probe.py 7162
python -B probe.py 2937
python -B probe.py 4549
python -B predict.py 7162
python -B predict.py 2937
python -B predict.py 4549
python -B score.py
python -B review.py
```

The three training runs can be skipped when using the supplied checkpoint and run pairs. Training has a 4 GiB allocator ceiling and used under 1 GiB reserved in the measured runs. Seeded GPU training can differ across hardware or library versions. The original weights, exact data IDs, learning settings, source hashes and evaluation artifacts are recorded in `run-*.json`, `shape.json` and `results-manifest.json`. Raw raster pairs, evaluation arrays and the embedded HTML proof are reproducible local products. The evaluation is offline. Only the two existing fonts perform generation.
