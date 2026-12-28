# Harbor photographic fit study

Private offline research, 2026-12-28. The working recommendation is a shared global composition within each sample, posterior-aware color fitting and four training draws per independent design. Use the remaining compute to increase the number of independent designs. These are measurements on synthetic responses from FLUX.2 Klein 4B, which only ran during data preparation. Keep the adjacent source notices and the per-draw provenance from the bank. The font does not include the external model or fetch images.

## Integration

The code reads the existing Harbor transition, decoder, color table and directions. Use raw RGB in 0–255. An input with two independently sampled centers and four correlated training responses per center has shape (2, 4, 128, 192, 3). Taking a mean within each center is essential. Combining the two centers blurs unrelated views.

~~~python
from wide_fidelity import FidelityFitter
fit = FidelityFitter(threads=2, risk=1.35, contrast=1.35, luma=.75,
                     sharpen=1.12, locked=True)
two_fields = fit.project(raw.mean(axis=1, dtype='f'))
assert two_fields.shape == (2, 64, 96)
~~~

Reuse the same fitter object across all slots. Each uint16 field contains addresses of trained distributions. The original 16-step neighbor-aware sampler, 2 × 2 decoder and palette stay intact. With the original four-address compiler, the eight-response study uses fit.local_model(raw) followed by fit.spatial(projection). Its strict API checks for eight responses. For other sample counts use project directly or the study's prefix adapter. Preserve the original 19 classes and use this fit only on the added high-resolution banks.

## Why it helps

The earlier fit chose the nearest training centroid after spatial filtering. The actual native posterior samples different 2 × 2 patches. The new fitter first integrates each posterior over all 16 reveal times and 32 sample quantiles. It approximates the visible neighboring states as independent and equally likely. The real font still uses each actual neighborhood.

The offline search minimizes a weighted quadratic loss between the desired patch and the distribution emitted by each possible address. The feature transform weights luminance and within-patch contrast. An extra coordinate on each mean vector contains the square root of an estimated variance penalty. A nearest-neighbor search then gives the minimum estimated cost over all 4,096 addresses. There is no extra runtime pass.

The original fit's weak smoothing led to a 1-in-32 chance of a contrary choice on each flank of the image, even for unrelated designs. Under independent uniform digits the chance of at least one contrary flank is 6.15%. Seed 0 consistently exercised this failure in the first bank. Both improved fits propagate one center choice through the even nodes. The locked variant propagates it through all nodes. The regional variant uses the three odd nodes for opposite weighted mean deviations along each region's principal component, tapered at joins. Both retain the fine sampling noise inside the font.

## Measurements

Paths below are relative to the local photo store under broad/fidelity-study. The initial font was native-test/first-fit in the broad directory. The two candidates were coherent and detail. The uncompressed variants occupied 47,667,392 bytes each, 224 bytes above the initial trial. All three had 49,864 glyphs, 3,116 lookups and 214 passes. Each candidate passed 168 native and trace checks including the original 19 subjects. The comparison verified another 648 final native frames including interventions. This study used HarfBuzz, with no browser tests or deployment.

The following table covers the 96 random matched tapes, four per noun. Scores compare to the chosen independent center's average of eight training draws at 192 × 128. RGB RMSE and luma RMSE use 0–255 channels. Edge correlation uses concatenated horizontal and vertical forward luminance differences. SSIM uses a 7 × 7 uniform window, population moments and standard 8-bit stabilizers.

| Model | RGB RMSE | Luma RMSE | Edge correlation | SSIM |
|---|---:|---:|---:|---:|
| Early trial | 14.702 | 12.330 | 0.671 | 0.833 |
| Locked | 12.208 | 8.768 | 0.826 | 0.886 |
| Regional | 12.520 | 9.138 | 0.823 | 0.884 |

All 96 random and all 192 total comparisons favored the locked model on RGB RMSE. The full 192 include an explicit seed-0 failure panel, seeds 1 and 8, and previously fixed blinded seeds. Excluding originally mixed random cases, the remaining 93 improved from 14.050 to 12.322. For another 27 nouns and 216 random tapes, a numerical check improved RGB RMSE from 16.587 to 13.438. Eight of the initial 24 nouns contributed to selecting the fit parameters. The 27 additional nouns were separate from that choice. Every model still fits its own examples per design. These measurements establish fidelity to training neighborhoods. They cannot establish zero-shot recognition, open-ended composition or synthesis of new designs.

All eight combinations of odd digits yielded distinct raster outputs for each of the 24 intervention cases. Reversing all three odd signs at fixed site noise changed the 12 × 8 pooled RGB RMSE by 2.20 on average. Reversing the center digit changed it by 40.01. The amount of local variation does not justify spending twice the number of address fields when more independent compositions are available.

For examples see compare1/mixed1.png, compare1/clean1.png and compare1/variation1.png. The first two sheets start with a training mean. The other columns show native renders. Trial records and hashes are in compare1/paired.json. Summary statistics are in compare1/summary.json and extend1/transfer.json.

## How many related examples to fit

Each of 48 centers uses a fixed seed and nested prefixes of one, two, three, four or six draws. All five arms are tested against draws seven and eight separately, then averaged equally per center. All 288 images including the eight-draw reference were verified through native font shaping. The eight-draw reference includes the reserved images and is only used to measure drift. The first 24 nouns were part of the original calibration work, so a second numerical study uses 27 additional nouns, 54 centers and separate seeds. Held draws are correlated with training examples by design.

| Draws | Held RGB RMSE | Held SSIM | RGB RMSE to 8-draw TTF on same tape | Other 27 nouns, held RGB RMSE |
|---:|---:|---:|---:|---:|
| 1 | 16.845 | 0.8512 | 11.625 | 18.314 |
| 2 | 15.963 | 0.8574 | 9.021 | 17.575 |
| 3 | 15.738 | 0.8594 | 7.763 | 17.340 |
| 4 | 15.536 | 0.8612 | 6.774 | 17.307 |
| 6 | 15.479 | 0.8617 | 5.374 | 17.227 |

The estimated extra RMSE for four versus six was 0.057 on the first panel and 0.080 on the additional panel. Paired 95% bootstrap intervals over nouns were [−0.052, 0.161] and [−0.089, 0.239]. This evidence supports a practical choice of four at the tested training correlation. It does not prove equivalence. Four halves the number of responses relative to eight. Actual GPU timing depends on batching and encoder overhead. An adaptive rule based on the first pair's distance averaged 3.59 draws on the extra panel and slightly worsened the average score relative to four.

See counts1/panels/overview.png and panel-01.png through panel-06.png there for every subject. The other count artifacts are counts1/estimated.json, counts1/verified.json and extra1/extra-counts.json.

## Reproduce

Use PowerShell in this source directory with the existing research dependencies, the original private Harbor build and both training banks. These commands expect fresh output paths. Select new keys or use a separate study root for a rerun. The numerical checks require no GPU. The native checks additionally need the original Node-based compiler setup.

~~~powershell
$env:PYTHONPATH = (Resolve-Path -LiteralPath ../../../packages).Path
$env:NEURON_PHOTO_PROFILE = 'lumen'
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
& ./PhotoStorage.ps1 -PlannedGiB 2
python -B -X utf8 wide_fidelity_study.py tune
python -B -X utf8 wide_fidelity_study.py build coherent tied
python -B -X utf8 wide_fidelity_study.py build detail guard
python -B -X utf8 wide_fidelity_review.py compare1
python -B -X utf8 wide_fidelity_transfer.py extend1
python -B -X utf8 wide_fidelity_count.py estimate counts1
python -B -X utf8 wide_fidelity_count.py compile counts1
python -B -X utf8 wide_fidelity_panels.py counts1 panels
python -B -X utf8 wide_fidelity_confirm.py extra1
~~~

An exploratory frequency-weighting run in wide_fidelity_perceptual.py reduced low-frequency color error but added visible noise or sacrificed edge correlation. The recommended profile above is unchanged. The optional wide_fidelity_exact.py is an uncompiled sketch for reusing existing lookup patterns. Only the four numerical paths on the first row were checked. No exact byte saving is claimed for it.
