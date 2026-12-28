# Overland visual evaluation

This directory holds offline readers, controlled rerenders, a matched study of eight image panels and compact per-image scores. The generators receive no predictions from this directory. All recognition, segmentation and physical checks run after generation.

[Matched source, codebook, sampler and depth panels](pilot/comparison-2.png) · [Robot grips](pilot/handlebars-2.png) · [Weighting ablations](pilot/focus-2.png) · [Ten digit samples](pilot/styles.png) · [Summary CSV](results.csv) · [Paired changes](changes.csv)

## Main finding

Giving the learned spatial field more weight around small moving parts improves contact on these probes. Weighting the visual codebook alone has little effect on this measure. Combining both gives the largest overall gains on this panel. Exact scores also depend on the visual reader, particularly around robot hands and toad feet.

The table covers 432 novel action pairs within a matched set of 1,296 outputs at each scale. Fox driving, robot riding and toad fishing each account for 144. The other 864 are familiar actor/action pairs. These are generated descriptions, with no held-out reference render fed into the model or the readers.

| Stage | Contact 96 | Contact 192 | Occlusion 96 | Occlusion 192 | Both local palm peaks at planned sites 192 | Hand patch mismatch to teacher 192 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Teacher distribution | 70.8% | 98.1% | 88.0% | 100% | 100% | 0% |
| Teacher through nearest visual codes | 79.6% | 84.0% | 98.8% | 98.4% | 93.1% | 8.8% |
| Original sampler | 62.7% | 63.7% | 97.7% | 97.5% | 65.3% | 14.3% |
| Weighted visual codes | 62.7% | 63.9% | 98.6% | 95.6% | 61.6% | 14.3% |
| Weighted spatial field | 71.8% | 72.0% | 98.1% | 96.8% | 81.9% | 12.0% |
| Both weighted | 76.4% | 76.4% | 96.5% | 94.4% | 86.1% | 10.1% |
| Force actor in front of all equipment | 35.4% | 39.1% | 39.1% | 33.3% | 100% | 1.1% |

The teacher is the learned generator before field compression. The 192 row uses its highest-probability color at each site. The 96 row averages probabilities over each 2 × 2 block before selecting the color. This low-resolution projection can remove tiny details that the native brush represents differently. The nearest-code diagnostic changes the teacher through the learned palette tile book, bypassing diffusion. The sampled rows use the corresponding generator and tapes. Differences between the nearest-code and sampled rows mix formation of the field, codebook assignment and stochastic generation. This comparison does not isolate a causal benefit from diffusion by itself.

The contact column is the majority physical check from the reader trained with intervention masks. For the jointly weighted version, 74 paired high-resolution cases change from fail to pass, and 19 change the other way. At low resolution those counts are 88 and 29. The three held groups and repeated descriptions limit generalization. The counts describe the tested panel. The paired CSV uses gain and loss to count numerical increases and decreases, even for error metrics where lower is better.

## Failure analysis

- **Robot handlebars.** At 192, both hand landmarks collapse onto a single point for 5/144 teacher, 33/144 nearest-code and 50/144 original generated riders under the first ordered reader. The independent local peaks still locate both planned hands within two native pixels on 144, 144 and 127 of those images. Both peaks have strong local evidence on 144, 123 and 87. A separate pigment check finds the two orange finger markers at the exact nominal centers on 144, 144 and 110. In the jointly weighted sampler this rises to 126/144. The planned orange marker and the contact estimate measure different things. At 96 the probability-pooled teacher gives only 12/144 high-confidence local pairs despite 95% ordered localization. This sensitivity prevents treating local confidence as a probability of human-perceived success.
- **Angler depth.** The jointly weighted 192 reader flags 22/144 toads. In those 22, the actual center pixels at both feet and the dock crossing all match the teacher. Substituting the intended coordinates after scoring restores 10 passes. All 22 pass the intended dock and thigh ownership tests, but some feet remain poorly segmented. Surrounding patches can differ. The higher failure count cannot establish a matching increase in visible depth reversals. [Flagged examples](pilot/angler-2.png) alternate persistent and restored cases.
- **View and action.** On the original 1,296-image 192 panel the ensemble agrees with all intended actors, colors, coarse poses, silhouette actions, equipment, settings and world lights. Fine gesture agreement is 93.4%, view agreement is 78.7%. The camera head only scores 82.9% on clean calibration. Camera changes are modest side-view variations. Each action has one equipment type. Silhouette and gear use separate readers, but their input masks share a segmentation network and their classes are correlated.
- **Lighting.** The original 192 panel has 99.8% actor and 100% gear lighting agreement plus 100% world light agreement. This tests three stylized color treatments. It does not demonstrate physically based lighting.
- **Digit diversity.** Twelve featured prompts have 30 outputs each. The first ten digits choose actor controls. Adding 10 or 20 changes world style and sampler tape while retaining the actor controls. On 360 matched actor pairs with different worlds at 192, mean actor mask distance is 0.022 and hip-relative wrist displacement is 0.31 native pixels. On 432 digit pairs sharing world, design and facing, the respective values are 0.206 and 2.63. Clothing, prop paint and other controls can still vary. This is evidence of structural changes across digits, with no separation of controlled pose from noise-driven diversity. Reader view labels agree on just 29.7% of the changed-world pairs.

## What was fitted

The split is fixed by ../scenestudy/freeze.json. The only reference rows indexed by the readers are the 1,728 training and 216 calibration examples in familiar design/action groups. Reference test masks, labels, points and images are excluded. All learned readers train only on training rows. Calibration consists of different vector draws of familiar designs. Three seeds per scale and five models per seed yield 30 checkpoints. Physical checks use the expected action after inference to select the scoring rule. Input batches for the networks contain pixels, or predicted masks and coordinates derived from those pixels. No caption, true geometry, source label or generator sidecar enters a learned test-time reader.

1. `network.py` fits an eight-class mask and 11 landmarks. A separate face crop predicts actor, design and color. Actor silhouette predicts action, coarse pose, direction and gesture. Masked gear pixels predict equipment and paint. Peripheral pixels predict setting, lighting and view. Training uses annotated locations and masks, with eye jitter for face crops. Inference uses the predicted locations and masks. On clean calibration, majority 192 IoUs are 0.987 actor, 0.986 gear, 0.991 hands and 0.926 controls. The median of three estimates locates each grip within two native pixels in all calibration examples at both scales.
2. `fault.py` classifies global clean, displaced, covered or depth-reversed drawings. This catches 864/864 standard control states at 192 and 863/864 at 96, but misses most small novel mistakes. Use the controlled geometry checks for the main comparison.
3. `shine.py` reads actor and equipment highlights separately from masked pixels. [Lighting interventions](pilot/lighting.png) change only the two highlight parameters of the actor and equipment brushes. The sky, outlines and all part labels stay identical. Across 432 mismatches per scale, all ensemble foreground labels followed the new highlight while the peripheral light reader kept the sky label. The clean calibration rates are 215/216 actor and 216/216 gear.
4. `stress.py` fits an extra segmentation and localization model on the clean training rows plus their three physically altered versions. The primary contact rule requires visible palms at both estimated centers, a control within four native pixels of each and appropriate hand spacing relative to a detected wheel, bar or fishing rod. The separate depth check covers hidden hip and feet behind a door, one visible and one hidden motorcycle foot, or two exposed feet and a visible thigh over a dock. `challenge.py` retains the earlier unaugmented probe and compares the effect of each change. Thresholds and formulas are in `score.py` and `challenge.py`.
5. `local.py` fits a 9 × 9 native receptive field detector for unordered visible palm peaks, hub or endpoint evidence and part labels. The first ordered reader often conflated two robot hands, motivating this diagnostic. `palm.py` uses two separated maxima with a minimum 0.50 peak, visible hand masks and controls in range for paired touch. The stricter local contact also checks span and looks for a hub within two pixels of the midpoint on vehicles. Hub evidence is especially sensitive to high-frequency color changes. No localization score certifies finger anatomy.

The [standard controls](pilot/interventions.png) are clean, both arms and hands displaced, controls over the palms and reversed lower-body depth. [Novel challenges](pilot/challenge.png) are clean, missing one palm, moving a single palm and reversing only one boot or deck stripe. All use vector rerenders, with the original replay verified byte for byte. See `sensitivity-2.json` and `sensitivity-1.json` for all results. The augmented geometry reader accepts 216/216 clean cases at each scale. It rejects every covered palm, missing palm, singly moved palm and full depth reversal. Both scales accept 28/216 translated pairs, all on fishing rods, where both hands can still be near the shaft. The depth rule misses 65/216 partial reversals at 192 and 102/216 at 96. The novel cases expose this limitation even though the global classifier performs well on the standard protocol.

The first ordered and controlled readers were run before the local reader was added. `frozen.json` pins all scoring rules and reader weights before inspecting the plan sidecar and testing the weighting variants. `compare.py` then measures location agreement and indexed pixel changes in 5 × 5 native patches around the generator's planned contacts. Plans refer to the sampled teacher layout. They are not visible-output annotations. `variation.py` and `depth.py` are post hoc diagnostics only. Their outputs never alter the original scores.

## Files and reproduction

The data contract is two folders, 96 and 192, each with `scenes.u8` in row-major palette byte order and `rows.jsonl` in the same row and tape order. Each row specifies id, prompt, tape, actor, action, object, color, setting, light and view. Optional intended design, pose, gesture, facing, bodyPaint and parsed status support finer tests. Failed parses are counted separately and excluded from visual percentages. The supplied panels parsed every row. `sources.json` stores the hashes and parse totals.

The matched baseline folders are ../latent/detail/overland/panel-{balanced,style,teacher,quantized,additive}. Each has checks.json. Teacher additionally has plan.jsonl. The three new ablation folders are ../latent/detail/{focus,focus-field,focus-vq}/panel-balanced. The weighting comparison uses exactly the same cases, controls and tapes. [Focus examples](pilot/focus-2.png) show original, visual weighting, field weighting and both from left to right. [Baseline examples](pilot/comparison-2.png) show teacher, nearest visual code, sampled and intentionally wrong depth. All low-resolution comparisons have suffix -1 and high have suffix -2. `pilot/selection.json` and `pilot/focus.json` identify the displayed rows.

Use Node 22 with built-in zlib.crc32 plus Python 3.11, NumPy and PyTorch. Training used PyTorch 2.4 with CUDA and bfloat16. The inference scripts can run on CPU. Start from this directory with ../scenestudy generated and the above experiment panels available for full replay. Readers never run in the browser. The compact bundle includes 82 detailed tables in `readings.zip`, the models, source, manifests, summary tables and proof images. It omits generated control rasters, duplicate raw tables and caches. These first commands verify the selection and optionally restore the tables without external data or a GPU.

```
node verify.mjs
python archive.py
python archive.py --expand
```

For a full rerun, work in a separate copy with the original sibling paths. Check the frozen readers before running inference. Recomputing GPU results on different hardware can change floating-point values. The original archive preserves the measured run.

```
python record.py
node controls.mjs
node relight.mjs
node challenge.mjs
python lock.py
python test_panel.py
python calibrate.py
python challenge.py
python suite.py
python palm.py
python compare.py
python variation.py
python variants.py
python depth.py
python summary.py
node proof.mjs
node focus.mjs
```

To evaluate a new matched pair independently, use `python panel.py PATH_TO_96 PATH_TO_192 --name new-pair`. To refit the readers in an independent experiment, use only the source files, protocol and generated controls in a fresh directory, without the previous frozen hashes. Run `python network.py`, `python fault.py`, `python shine.py`, `python stress.py` and `python local.py`, then bind the new weights with `python lock.py`. Do not mix a new training run with the archived predictions.
