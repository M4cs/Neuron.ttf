# Image-based rider QA

[Ten distinct poses](varstrong10/hands-wheels-10.png) · [All sixteen seeds](varstrong10/hands-wheels.png) · [Held pose on the twelve familiar training pairs](controls/source-pairs.png) · [Failure on a narrow gap](controls/gap.png)

## What the measurements establish

For *a robot riding a motorcycle through the mountains*, the first Varstrong10 font contains the requested four chassis and four robot classes. This experiment recognized the requested bike in 16 of 16 renders and the requested robot in 15 of 16. Six poses recur under the second background. Counting only the first occurrence of each of the ten foreground controls gives 10/10 bikes and 9/10 robots. Seed 6 is Foundry on Dart. The recognizer also called the original source drawing Relay on Dart, so that miss is evidence of classifier ambiguity.

The readout found both visible hand-and-grip patterns and both wheel rings on every frame. All 32 detected hand peaks landed within six pixels of source anchors. Their mean Euclidean center error was 0.97 pixels at 192 × 128. The detector mistakes a one-pixel separation for contact in 30/48 trials. **Treat these hits as evidence of recognizable grip patterns.** They cannot prove pixel adjacency, actual force, hand orientation, occlusion, physical support or anatomy.

## Frozen visual probe

1. [Source selection](fit/split.json) uses only the twelve allowed robot and motorcycle pairs. The first 24 rows per pair from pose IDs 0–159 fit the probe. The first five from IDs 160–199 calibrate thresholds. The image model never sees poses 200–215 during fit or calibration. These pose IDs describe combinations of existing motion values, so they test a withheld combination within the authored rig. The 16 target seeds use poses 200–209. The generator, font and QA model have independent roles.
2. The visual readout accepts only a 192 × 128 indexed raster with the fixed 16 inks. A CPU convolutional detector learns local masks and candidate grip peaks. A candidate requires an adjacent hand and grip in its predicted segmentation. A separate logistic classifier scores the exposed ends of the handlebars in a 28 × 14 neighborhood with the center ten columns removed. Nonmaximum suppression separates detections. Tire support comes from a radial vote on the learned tire mask in each lower half of the screen. The class readouts use brightness, edge and contrast features in fixed upper and lower screen windows with regularized linear heads. This assumes a left-facing profile, familiar camera, scale and palette. These four-way robot and bike classifications always return a familiar label. A predicted class alone cannot establish object presence.
3. [The first detector](fit/first-calibration.json) marked both grips present on 106/180 altered calibration drawings. After adding exposed-end evidence, [the sealed probe](fit/calibration.json) detected both grips in 60/60 valid cases and 0/180 altered cases. Balanced accuracy on calibration set the thresholds. We retained the earlier negative result. The additional one-pixel gap test is independent of those selection cases.
4. [Image-only output](varstrong10/image-only.json) is written before joining any predictions to the control plan. With the detector fixed, [source scoring](varstrong10/summary.json) reads each actual row from `varstrong10-source/plan.json`, regenerates the intended procedural source with its exact controls and compares visual outputs. The diagnostic drawing is composited over the numerical world-only counterpart for readability. The learned source-coordinate regression and rendered pixel fidelity are reported separately. No reference drawing, label, anchor, mask, random tape or requested design enters the visual predictor.
5. This is a diagnostic pipeline outside the deployed font. The model sees the native final frame from the matched study. Its SHA-256 is checked against the compiled font and archived raster bundle. The rendered source, control interventions and extra image classifiers never enter font inference or rendering.

## Held controls

For each of the 16 held poses, we generated every familiar training pair plus four withheld robot and bike pairings from known designs. Additional checks change one visible part at a time on 48 of the familiar-pair cases. Backgrounds come from unused rider rows. The intervention test uses the generator's visible labels only to make or verify the condition. The detector receives the resulting ink grid.

| Input | Cases | Both grip patterns | Both rings | Correct robot | Correct bike |
|---|---:|---:|---:|---:|---:|
| Familiar pair, held pose | 192 | 190 | 186 | 189 | 192 |
| Withheld pair, held pose | 64 | 64 | 59 | 45 | 64 |
| Locally corrupted pigments | 48 | 44 | 48 | 46 | 48 |
| Removed one hand | 48 | 0 | 46 | — | — |
| Removed one grip | 48 | 0 | 46 | — | — |
| Moved one hand up 14 pixels | 48 | 1 | 46 | — | — |
| Removed one tire and hub | 48 | 48 | 1 | — | — |
| Removed all foreground | 48 | 0 | 0 | — | — |
| Opened a one-pixel contact gap | 48 | 30 | 46 | — | — |

On withheld rider and chassis combinations the robot classifier missed 19/64 cases. Tire masks also have substantial errors. Ring detection is a coarse check for a circular pattern. These scores say little about other artists, novel robot classes, unseen camera angles or fonts with different visual vocabularies.

## Source-window diagnostics

Agreement compares pigment indices on visible source foreground pixels in fixed windows around physical reference points. This leaves the open background unscored. Edge F1 compares positions of adjacent pigment changes with one output pixel of tolerance. In dense art even a mismatched reference scores highly on tolerant edge F1. Both scores are accompanied by a deliberately mismatched robot and bike from the same run. The nearest later seed with both designs different supplies the mismatch, wrapping around at the end.

| Region | Exact pigment match | Wrong design | Edge F1 | Wrong design |
|---|---:|---:|---:|---:|
| Foreground | 92.85% | 25.01% | 99.29% | 89.20% |
| Handlebar window | 94.21% | 27.41% | 99.25% | 92.16% |
| Front wheel | 91.55% | 26.17% | 99.02% | 91.14% |
| Rear wheel | 94.58% | 28.34% | 99.29% | 91.36% |
| Face | 89.93% | 22.11% | 99.19% | 87.13% |

Image-predicted hand, grip and tire mask IoUs were 92.68%, 70.64% and 46.32%. The corresponding mismatched values were 32.56%, 12.54% and 23.00%. The separately regressed plan coordinates agreed exactly for the handlebar and near grip. The front axle had 0.19 output pixels mean Euclidean error and the face had 0.25. Those plan numbers measure geometry regression alone.

## Reproduce

Run from `diffusion/vareval/riders`. Tested with Python 3.13, NumPy 2.3.4, CPU PyTorch 2.9.1, SciPy 1.16.3, scikit-learn 1.7.2, Pillow and Node 22 or later. The source probe sets CPU thread limits and masks out GPUs. The scripts only write inside the riders directory when used as shown.

```powershell
$env:PYTHONPATH=(Resolve-Path -LiteralPath ../../../../packages).Path
$env:PYTHONDONTWRITEBYTECODE='1'
python model.py
python support.py
python visual.py
python test_controls.py
```

To score a completed 192 × 128 Varcast run using the saved weights, replace `varstrong10` in these four commands. The parent evaluation must already have generated its native archive via `sample.py --native` and the original corresponding plan must be present.

```powershell
python readout.py varstrong10
python score.py varstrong10
python sheets.py varstrong10
python verify.py varstrong10
```

The independent image readout uses only the archived font output. Post-hoc reference diagnostics expect the Varcast source API, `latent/detail/vardata/strong10`, and the original split and source drawing definitions. Rebuilding from scratch recreates the current final probe. The superseded first-calibration JSON is kept as a historical failure record.
