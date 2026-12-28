# Landmark fitting in 2,070 bytes

This research experiment predicts the placement of body joints and props. It uses an authored 96 × 64 scene corpus. The smallest regressor uses only actor, action, gesture and facing controls. The second regressor also needs the visible one-bit actor silhouette. Both are offline research models. No production font or website is changed.

## Reproduction

Run `node pose/reproduce.mjs` from the designstudy directory. It verifies or builds the complete dataset, trains four models under the recorded protocol, evaluates all specified splits, checks every quantized prediction with an independent JavaScript reader and produces the tables. The dependency beyond Node.js is Python with NumPy. Testing used Python 3.13.13 and NumPy 2.3.4. Set the PYTHON environment variable to use another interpreter.

The locked protocol and the training, feature, evaluation and baseline code are fingerprinted in `study-lock.json` using LF endings. They were fixed before scoring the held-out rows. No optimizer or architecture selection is performed on the held-out data. A different BLAS implementation can perturb the floating-point training trajectory. The parity test requires exact agreement between Python and JavaScript for each newly trained set of bytes.

Output lives under `../out/pose/` relative to this README. Start with `results.md` for the full part and split comparison. `parts.csv`, `summary.csv` and `results.json` include counts, high-percentile error, PCK, unseen feature-vector strata, paired group comparisons and the largest errors. Binary models have extension .bin. Each .i16 file contains the model's final 9 pairs of signed little-endian sixteenth-pixel coordinates per row. The unused reading slot is -32768.

## What was tested

- **Controls** supplies actor species, action, gesture and facing. The gesture and direction are explicit controls rather than inferred text semantics. Left-facing canonical coordinates use the image center as origin. No mask or position is supplied.
- **Profile** adds the visible actor silhouette. A 53-value input comprises 11 one-hot control channels, width, height, and four contour extrema across ten bands in each direction. The silhouette box center supplies the translation. The interior, RGB, outfit, full scene, IDs, family, seed, palette, prop mask and setting are excluded. Visible occlusion can still affect a contour. This is a conditional fitting test and requires a supplied actor mask.
- **Authored** uses the same controls and optionally the silhouette bounds. The fixed human pose sheet is deliberately independent of the renderer at run time. It contains no per-family data, learned offsets, target landmarks or per-example corrections. The author knows the artwork, so this is an engineering baseline.
- **Train means** predicts each landmark's training mean conditioned on actor, action and gesture relative to the same origin. A missing actor/action pair backs off to action and gesture alone.
- **Float and int8** share one training run. A single ReLU hidden layer predicts residuals about training-only action means. Weight calibration and activation ranges come from training data. The int8 model uses signed byte weights, integer sums and bias terms, per-channel shifts, clipped hidden activations and signed sixteenth-pixel outputs. The 790- and 2,070-byte sizes count the header, means and calibration fields. Host inference and profile extraction code are separate.

**Standard** fits only the 8,640 designated training rows. In this corpus, the background does not independently determine a pose. A withheld place triple can still use familiar species/action geometry. **Novel pair** goes further by removing every training instance of robots reading, foxes playing guitar and flying toads. It fits 6,912 rows and scores the same combination and joint holdouts. All configurations share the original character rig. There are only three disjoint test designs and three joint-holdout groups.

## Measured results

Mean Euclidean distance uses all valid landmarks in native 96 × 64 pixels. A successful pair requires both hand centers within two pixels, or both roots for flight. Accuracy is computed per scene before averaging.

| Fit and input | Held-out split | Scenes | Authored | Train means | Float | Int8 | Int8 contacts | Pairs within 2 px |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Standard controls | Designs | 2,160 | 4.382 | 4.204 | 4.203 | 4.203 | 4.097 | 16.4% |
| Standard profile | Designs | 2,160 | 1.789 | 1.367 | 1.060 | 1.096 | 0.638 | 98.8% |
| Standard profile | Triples | 576 | 1.473 | 0.892 | 0.482 | 0.502 | 0.423 | 100.0% |
| Standard profile | Both | 144 | 1.608 | 1.081 | 0.741 | 0.822 | 0.623 | 100.0% |
| Novel pair profile | Triples | 576 | 1.473 | 3.303 | 1.174 | 1.174 | 1.215 | 66.1% |
| Novel pair profile | Both | 144 | 1.608 | 3.074 | 1.338 | 1.324 | 1.164 | 73.6% |

The controls-only model largely matches the grouped mean. It cannot see random scene placement. The silhouette model reduces absolute error across 40 of 45 held-out design groups compared with the authored baseline. For unseen designs it achieves 0.902 px across the seven body landmarks. The eye is less reliable at 2.315 px, and the fishing rod tip and float exceed 4 px because their lengths and placements vary independently of the actor. Hip-aligned body error on unseen designs is 0.930 px against 0.894 for grouped means. Much of the gain comes from registration.

All 2,160 held-out design profiles were unseen as exact input vectors. Of 576 withheld triples, 376 had a new profile. Error on these new profiles was 0.513 px. With complete pairs withheld, all 576 were new and wing root error rose to 2.419 px. The generous visible-gear proximity measure saturates for the authored model and the profile MLP. Paired contact accuracy is more informative. A held-out prop's predicted attachment should still be checked before using it in a compositor.

## Reader

`infer.mjs` exports `poseModel(bytes)`. Call `model.predict({actor, action, gesture, facing}, binary)` with 6,144 visible actor bits as bytes in row-major order. Controls models omit the second argument. Returns a map of named x, y coordinates. The protocol file records the exact labels and slot order. The independent JavaScript path matched 403,200 valid landmark pairs, plus every unused slot, across all four Python exports.
