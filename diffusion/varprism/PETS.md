# Pet portrait similarity screen

Local research code for a specific question. Do whole samples from an adapted cat and dog image model closely resemble one of the aligned TRAIN portraits used during adaptation? The test measures resemblance after mirroring, repositioning, changes of scale, small warps and color adjustments. It cannot establish originality, identify all forms of memorization or rule out copying regions, training captions or unrelated source collections. The generated frames here come from an offline teacher. These results cannot be generalized to a particular compiled font.

## Inputs and safety

The private root is `E:/Glyphs/Neuron-Research`. `portrait/study/raw.npy` holds 223 aligned 64 × 96 RGB crops in source order. Each source gets checked against the metadata-only `pd12/focused/rows.json` train split, group and per-image digest. The usable subset has 123 cats and 71 dogs, with 89 and 58 distinct source groups respectively. Two groups occur in both species. The screen separately reports matches among these 194 fit images, 29 excluded faces and the union. No held photographs are read. Grouping is the recorded collection grouping. A group is not guaranteed to identify one person or animal.

Only files in `include-pet.txt` are source artifacts. All diagnostic data, inputs, author identifiers, record IDs, source URLs, images, derived scores, credits and manifests stay on E in `layers/pet`. Retain the local CREDITS.txt and LICENSE-Metadata.txt, plus applicable COMMONS-CREDITS.txt and TF-FLOWERS-CREDITS.txt. The corpus metadata records Wikimedia Commons CC0 photos from PD12M. The offline parent also used TF Flowers CC BY 2.0. Each sheet is a private comparison with source crops. Its individual rows are listed in sheet-credits.jsonl. No image, weights or data downloads are needed.

## What is measured

1. Direct RGB distances use a batch of 64 queries and 48 source records at a time. Float64 matrix products compute full-image squared errors exactly for these 8-bit inputs. Both orientations of all sources participate. Exact equality is checked in this fixed crop and all reported raw winners are rechecked pixelwise. These results do not require registration.
2. Geometric retrieval uses a normalized low-frequency and band-pass luminance descriptor on a central 15 × 23 sample grid. Each query is probed with 135 combinations of isotropic scale, rotation and two translation coordinates. Descriptor comparisons cover both orientations. The best four candidates in each of the two source pools plus the direct RGB winner at identity get full affine refinement. This is a bounded search, so the reported best registered candidate is approximate.
3. Ten iterative updates estimate alignment by matching brightness-corrected luminance with robust residual weighting. Each candidate is also scored without refinement. At least 70% of the query and an estimated 45% of the source area must overlap. A bounded linear correction adjusts each color channel. The similarity weights full-resolution luminance correlation by 0.40, band-pass structure by 0.32, finer detail by 0.20 and smoothed luminance by 0.08. Missing overlap receives a small penalty. Intermediate matches between 0.59 and 0.985 also receive an optional 6 × 4 smooth displacement fit capped at 2.5 pixels per axis. Treat this as an empirical screening statistic. A probabilistic interpretation would need separate calibration.
4. A preliminary 174-source pilot motivated the elastic check. The final study assigns 12 tune and 12 evaluation source groups per species by deterministic hash order, with no group overlap between halves. The evaluation subset contains 24 portraits from 23 groups. Pilot and final study source pools overlap, so this is a detector diagnostic. The 0.82 flag threshold is the larger of 0.82 and the maximum tune negative plus 0.015. The 0.67 review threshold uses the larger of 0.67 and the same maximum plus 0.03. A flagged output requires inspection. Twenty-four equal mixtures of two training photos are tested separately. Six of those mixtures crossed the flag threshold.
5. Evaluation found 191 of 192 procedural copies at the flag threshold. The registered winner had the exact source ID for 189 and the right source group for 191. No flags appeared in the 24 controls with the whole source group excluded. The missed copy was a draw from an independent numerical implementation of the training augmentation distribution. Its correct geometry overlapped 69.84% of the query, just short of the overlap cutoff. This primary result is retained.
6. The supplementary reflected-border test was added after that miss. It mirrors coordinates outside a photograph as done by the augmentation pipeline and checks support over at least 55% of the query and 50% of the source. It tests the six top fit candidates and two excluded candidates from geometry retrieval. An independent set of 98 previously unused study groups contributed 98 new transformed draws plus 98 softened transformed draws. All 196 selected the correct source group above the unchanged threshold. Excluding each corresponding source group produced zero flags and one manual review in 98 negative controls. These supplementary controls differ from the primary test population.

## First comparison

The parent and three adaptation checkpoints share 64 seeds per species, 36 sample steps and guidance 2.5. All are unfiltered draws. Every checkpoint had zero exact matches and zero alerts at either primary threshold. The columns below summarize the contributing pool, except the last column which includes both pools.

| Checkpoint | Mean registered score | Median nearest RGB RMSE | Maximum registered score |
|---|---:|---:|---:|
| focus1-teacher | 0.3228 | 46.37 | 0.5454 |
| pupil1-ema-00700 | 0.3469 | 45.55 | 0.6356 |
| pupil1-ema-02100 | 0.3703 | 47.93 | 0.5600 |
| pupil1-ema-04200 | 0.3729 | 46.96 | 0.5520 |

The paired difference from the parent to step 4,200 is +0.0501 in mean closest-contributor score, with a 95% paired seed bootstrap interval of [0.0315, 0.0681]. More similarity is compatible with learning the common face framing and pose. The paired test does not isolate memorization. The secondary screen had no flags on any candidate it registered. Coverage was 127/128 for the parent and step 700, and 128/128 for both later checkpoints. The main screen produced comparisons for every query.

## Reproduce

Run in `work/press/diffusion/varprism` with the existing local dataset, NumPy, scipy, threadpoolctl and Node dependencies sharp and resvg-js. Each Python process uses one BLAS thread. The experiment creates new directories and guards the named outputs against replacement. Use a fresh identifier such as `repeat-pets` for a full rerun. The existing private benchmark identifier is `study-v1`.

```powershell
$env:PYTHONPATH=(Resolve-Path -LiteralPath ../../../packages).Path
$run='repeat-pets'
python -B petcal.py study $run
python -B petscore.py $run
python -B petplus.py $run
node petboards.mjs $run
$models=@('focus1-teacher','pupil1-ema-00700','pupil1-ema-02100','pupil1-ema-04200')
foreach ($m in $models) { python -B petscore.py $run "paired1/$m/frames.npy" $m }
python -B petplus.py $run @models
node petboards.mjs $run @models
python -B petseries.py $run paired1 @models
python -B petverify.py $run paired1 @models
```

To apply the frozen calibration to a fresh checkpoint supply a simple new output identifier and a local array, relative to portrait or absolute within the private root. The input contract is unsigned 8-bit [2,N,64,96,3], cats first. N ranges from 1 to 128. Optional input.json should contain labels and ids, optional score.json the pixel SHA. Paired seed comparison additionally requires matching labels, ids, steps and cfg metadata.

```powershell
python -B petscore.py study-v1 paired-new/new-model/frames.npy new-model
python -B petplus.py study-v1 new-model
node petboards.mjs study-v1 new-model
python -B petverify.py study-v1 new-audit new-model
```

The local summary.json and neighbors.jsonl include separate pools, affine parameters, score breakdowns, support, raw RGB and best registered candidates. The inspection image shows the top two, median and closest-RGB examples per species. The control image deliberately shows difficult cases. The rightmost column is an aligned and recolored source reconstruction. Its dark border is missing support. The original, optionally mirrored candidate appears alongside.
