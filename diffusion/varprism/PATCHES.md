# Solis · Local portrait patch audit

A private, CPU-only diagnostic for large local similarities between the 64 native Solis pet images and the 194 aligned portraits used for adaptation. The audit does not cover every training collection. It cannot rule out small fragments, blends, major changes of perspective, heavy warping or changes hidden by reduction to 96 × 64.

## Findings

No exact 32 × 32 copy occurred in either orientation. The approximate screens produced no high-threshold flags. One image, dog seed 4, crossed the lower review threshold in a supplementary test focused on the center of the image. In faces.png row one the eye and nose layout of the two light-colored puppies looks similar. Luminance correlation is 0.849 and fine-detail correlation is 0.415. RGB error is 36.56 RMSE and 32.62 after bounded color adjustment. Two of 113 group-excluded controls also crossed this review threshold. This is insufficient evidence to call the region a copy.

| Probe | Native median | Native maximum | Negative maximum | Review cutoff | Flag cutoff | Native reviews | Negative reviews |
|---|---:|---:|---:|---:|---:|---:|---:|
| Integer translation | 0.643 | 0.842 | 0.849 | 0.847 | 0.898 | 0/64 | 1/113 |
| Fitted scale | 0.671 | 0.831 | 0.888 | 0.872 | 0.909 | 0/64 | 1/113 |
| Central detail | 0.535 | 0.745 | 0.787 | 0.720 | 0.820 | 1/64 | 2/113 |

The top two broad-search examples align simple edges between a light and a dark area. The strongest dog example, seed 12, matches the boundary near a cat in a different scene. See nearby.png for native crops and controls. Score values are empirical similarities. Their magnitudes cannot be read as probabilities.

## Provenance and split

Only the files in include-patches.txt are new source files. Use them with the already frozen prism.py and petmatch.py in this directory. The artifact root is `E:/Glyphs/Neuron-Research/layers/patches`. Keep all evidence, including author and source records, on this private drive. Retain COMMONS-CREDITS.txt, TF-FLOWERS-CREDITS.txt, LICENSE-Metadata.txt and both sheet credit listings with the local sheets. The photos are listed by PD12M as Wikimedia Commons CC0. TF Flowers CC BY 2.0 also contributed to upstream training.

Inputs come from camera/comparisons/solis-vista/native.npy, second model. The full array digest, original font hash, category order and all 64 native RGB digests are verified against result.json. These are the 32 seeds each of “a cat” and “a dog”. For comparison with 96 × 64 portraits each 2 × 2 group of the original 192 × 128 pixels is averaged per channel and rounded to nearest even. All 194 selected aligned crops come from portrait/study/raw.npy with usable true. Each is verified against the training manifest. No held photographs were used.

For controls each recorded group contributes one deterministic representative. Thirty-two groups calibrate thresholds and a distinct 113 groups measure false alarms. For each negative query its entire source group is excluded in both orientations. When planting a patch from a donor in a second photo, the recipient's entire group is excluded. The controls use this same search size, apart from the excluded group. Recorded groups need not be perfectly independent. Repeated treatments on the same donors are correlated. These controls measure sensitivity on a limited sample.

## Probe design

* Exact check. A 32-square must contain an aligned 16-square on a grid spaced 16 pixels apart in its source. An index of such anchors in each source and mirror is queried at every 16-square origin on the native image. Matching offsets receive a full pixel-equality check. This avoids a Cartesian search over all translated patch pairs. Zero native images shared even one of these anchors. All 144 raw, mirrored or 48-square planted controls were recovered. The exact statement applies only to the comparison grid and this fixed reduction.
* Approximate search. An 8-pixel query stride gives 45 views. At a four-pixel source stride the search bank contains 81,092 descriptors with both orientations. Normalized smoothed luminance and band-pass features retrieve four candidates per view. Local offsets are refined within two pixels. Up to 24 shortlisted pairs get a joint four-pixel shift search. Correlation combines full-patch luminance, mid and fine contrast and four quadrant contrast scores with weights 0.35, 0.30, 0.20, 0.15. Filtered channels exclude three border pixels. A candidate needs luminance standard deviation at least 10, band-pass energy at least 3, fine energy at least 1.2 and texture in at least three quadrants in both patches. All 16 deliberately blurred backgrounds were excluded by this gate. Ungated maxima are also recorded. The matching search is approximate. RMSE is computed on the selected structural match.
* The supplementary scale probe was motivated by poor performance on resized positives. On five coarse candidates per view, it optimizes translation and uniform scale between 0.78 and 1.22 using robust luminance gradients. It uses newly randomized resizes and 40 donor groups distinct from the initial 48 positive donor groups.
* The central probe was prompted by the prominent generic edges in nearby.png. Both query and candidate must lie in the central 64 × 48 area. At least 12% of smoothed gradient energy must remain on the weaker principal axis in each patch. This test still uses a small shortlist. It can miss faces close to the boundary.

For each detector, the flag cutoff is the maximum of 0.82 and the highest calibration negative plus 0.025. A lower review cutoff is the maximum of 0.72 and the 95th percentile of calibration negatives. Both apply to the highest eligible match per image. The two supplementary probes are exploratory and reuse the same negative groups. Inspect their results as diagnostics.

## Positive controls

The exact index is assessed independently. At the high threshold the approximate integer search recovered the correct inserted region in 46/48 raw, 43/48 mirrored, 45/48 recolored, 31/48 softened noisy palette-quantized, and 48/48 larger 48-square examples. At review the softened count was 42/48. The first search recovered 0/48 resized controls and 11/48 blends with a 65% donor contribution. In the follow-up fitted-scale test, 34/40 resized and 38/40 separately resized, softened and recolored patches were recovered. Their original sides were 27, 30, 34 or 37 pixels. The central probe recovered 24/32 mirror and 30/32 softened positives. Counts require correct source identity, orientation and spatial overlap in addition to reaching the threshold. The most important remaining blind spots include blends and non-translation deformations. controls.png illustrates median retrievals by treatment.

## Reproduce

Run from the varprism directory with the frozen local assets, existing Python dependencies and Node with sharp and resvg-js. Choose a fresh identifier for a full rerun under layers/patches/runs. The verification command alone checks the current proof.

```powershell
$env:PYTHONPATH=(Resolve-Path -LiteralPath ../../../packages).Path
python -B patchverify.py
python -B patchrerun.py repeat-01
```

For each query the detailed JSONL files store offset, source slot, orientation, structural score, contrast, uncorrected and corrected color errors and any fitted scale. The local verification manifest covers these records, crop sheets, credit files, input digests and the source allowlist.
