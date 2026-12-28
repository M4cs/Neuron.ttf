# Object-only grip correction

The portable model uses **192 learned coefficients** to predict one translation per object silhouette. It requires no noun ID, pose, verb, face, grip target, or example of a completed scene. It can run once on predicted object fields before converting them into native condition codes. It does not need to run in the browser.

![Controlled before and after previews](registration.png)

These are diagnostic composites of each held gesture, the predicted object field and independent portraits. The selected cases include both improvements and misses. The visual comparison does not measure the final font.

## API

```python
from varhandling.correction import offsets, translate
delta = offsets(predicted)             # int32 [N,2], dx then dy
aligned = translate(predicted, delta)  # new uint8 [N,48,48]
```

Or use `aligned = translate(predicted)`. The default `release='hand'` is recommended when one object bank serves all actions. Each axis is −4, −2, 0, 2 or 4 native pixels. Positive shifts move right and down. Translation preserves every opaque index, fills vacated sites with 16 and forbids clipping. Apply it once to the object bank. Do not also move body anchors. The scoring function accepts integer mode labels, Boolean occupancy, or channels-last 17-way probabilities. Translation itself expects uint8 labels. The portable implementation uses only NumPy and the adjacent [coefficient file](correction.json), which is 2,399 bytes. The package initializer also imports Pillow for the separate body API.

## What was learned

Train on 96 object silhouettes from three designs each for 32 food nouns. Use gestures 0–4 of eleven body forms for the contact targets. Exclude the 11 following nouns before calibration and hyperparameter selection.

- Berries include blackberry, raspberry, strawberry and blueberries.
- Long vegetables include carrot, cucumber, hot pepper and ear of corn.
- Wedges include pizza, watermelon and cheese wedge.

For each feasible translation, compute an 8×8 grid of local foreground occupancy. Concatenate occupancy, squared occupancy and a saturation transform. A shared ridge scorer learns relative cost changes after centering candidates within each object. The handcrafted loss rewards sufficient visible contact near active fingertips, shorter gaps to eating and drinking landmarks, lower foreground occlusion, fewer incursions near the eye and clear release on throws. Candidate ranking adds a movement penalty. Four noun-grouped validation folds on the 32 training nouns choose ridge strength 100 and displacement penalty 0.005. The training-only constant baseline is an offset of (+2,0) with a fallback to zero when clipping would occur.

The model learned the score. The grid, allowed shifts, scoring targets and release constraints are authored. A 3px-clear fingertip guard and a non-increasing occupancy rule on the release-palm strip share the same geometry across all objects. Centered placement is always available. The stricter guard followed a diagnostic of release collisions, so the final figures are exploratory. A separate untouched confirmation panel is appropriate before a strong generalization claim.

## Results on gesture 5

The table reports the percentage of cases in which every active hand overlaps at least one object pixel within 10 native pixels of its intended contact. Each object design is crossed with eleven held body poses and seven gripping actions. Throwing has a separate release measure.

| Panel | Designs | Center | Constant shift | Learned, guarded |
|---|---:|---:|---:|---:|
| Excluded food families | 44 | 88.55% | 89.91% | 96.43% |
| Excluded families, including only predicted fields | 33 | 90.28% | 90.99% | 95.67% |
| Excluded families, including only unseen artwork | 11 | 83.35% | 86.66% | 98.70% |
| Additional 35 object nouns, no retraining | 140 | 85.50% | 88.97% | 94.65% |
| Additional nouns, new designs only | 35 | 87.72% | 88.68% | 94.66% |
| All predicted object fields | 1,177 | 95.27% | 94.61% | 97.52% |
| Predicted legacy objects alone | 1,048 | 95.17% | 94.41% | 97.46% |

The 44-design panel includes both the 33 predicted fields and 11 unseen illustrations. The 140-design panel is independently authored artwork. These panels test transfer of the placement rule. The upstream object teacher already saw the predicted objects, including the legacy eggplant, and recovers their modes very closely. The withheld noun split applies to the correction predictor. It does not establish generation of novel artwork from previously unknown vocabulary.

### Action checks and failure cases

- Across excluded food families, eating contact rose from 88.64% to 100% and the mean lip gap fell from 0.31 to 0.21px. The drinking gap worsened slightly, from 1.40 to 1.42px. Catching improved from 68.18% to 75% and remains the hardest held grip. All six other contact actions reached 100% on this panel. A single pixel of contact is a permissive proxy. The stricter metric requiring eight overlapping pixels per hand is also in the report.
- Shape matters most for narrow or asymmetric objects. Carrot rose from 69.16% to 85.71% and pizza from 49.68% to 92.86%. Blackberry remained at 100%. Eggplant already reached both hands but still had a 3.25px mean eating gap after correction, down from 7.22px. Magic wands remained weak at 55.5%. The new coffee mug maintained 100% drinking grip, with a shorter lip gap of 1.93px versus 4.12px. Across all seven actions it fell from 100% to 85.71% because the shifted item can miss the open catching hand.
- Across all 1,177 predicted fields, 900 received nonzero corrections. Mean overlap with the rear hand on release fell from 7.16 to 3.69px. Some edge contact remains on 46.26% of cases. The other 53.74% have zero rear contact. A looser fingertip-only guard attained 97.97% grip but increased the fraction with rear contact to 60.43%. The unguarded version produced direct release landmark collisions on 2.04%. The default had none. These outcomes favor the stricter guard for a shared bank.
- The measured masks and landmarks come from authored body layers. A separate check using the fitted landmark predictions on gestures 0–4 for the excluded predicted foods gave 89.85% centered and 95.47% corrected. Foreground quantization and final font assembly can still change the visibility of a contact.

[transfer.json](transfer.json) contains every panel. The recommended default corresponds to `wide`, the fingertip-only variant to `learned`, and unrestricted ranking to `unsafe`. These names reflect the order in which the release checks were introduced. [validation.json](validation.json) records the grouped tuning sweep. [verified.json](verified.json) records the exact application digests and checks.

## Replay

Use the existing CPU environment, frozen pantry object teacher, varcontact fit and VarSnacks expanded bank. The learned scorer has no dependencies on these assets after fitting. Run these commands here.

```powershell
python -B learn.py
python -B fit.py
python -B transfer.py
python -B test_correction.py
python -B alignment.py
```

The first command creates transient labels and cost arrays in this folder. The tests check all 1,177 predicted inputs for crop loss, alignment parity, palette invariance, even shifts, and consistent handling of masks or label probabilities. Only include the files named by [include.txt](include.txt) in the private research package.

