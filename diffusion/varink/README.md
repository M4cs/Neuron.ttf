# Lumen and Photo2 · Dictionary reconstruction

The test uses the same 1,212 held photographs at 192 × 128 for both existing 12,288-entry dictionaries. Every 2 × 2 tile is encoded by exact nearest RGB distance. These are measurements of reconstruction from the input photograph. Free-running text generation and font shaping require separate evaluation.

## Results

| Held source | Photos | Mean RGB PSNR, Photo2 → Lumen | Change, 95% interval | SSIM, Photo2 → Lumen | PSNR wins |
|---|---:|---:|---:|---:|---:|
| TF Flowers | 527 | 28.453 → 29.540 dB | +1.088 [0.907, 1.291] | .9200 → .9407 | 415 |
| PD12M Commons | 685 | 29.415 → 31.512 dB | +2.097 [1.963, 2.236] | .9238 → .9492 | 669 |
| Combined | 1,212 | 28.996 → 30.655 dB | +1.658 [1.550, 1.771] | .9222 → .9455 | 1,084 |

Lumen improves structural similarity on 1,057 photos and mean absolute RGB error from 7.12 to 5.39. It renders about 1,242 colors per photo versus 127. The gradient and texture results are mixed.

- Smooth patches with a luma range below 4 improve from 60.12 to 12.00 RGB mean squared error. Patches spanning at least 48 luma levels worsen from 221.60 to 256.74, a 15.9% increase over 893,501 patches.
- Mean strong-edge F1 rises from .7232 to .7418. Pooled precision rises from .730 to .763 while recall falls from .761 to .748. Mean gradient error between tiles improves from 5.84 to 5.51. Within-tile improvement is inconclusive. Solid-color assignments rise from 38.8% to 48.7%.
- High-pass RMSE improves for Commons from 5.21 to 4.99 and worsens for flowers from 5.86 to 6.08. Overall change is −0.027 with interval [−0.073, +0.013]. This supports a color and smooth-gradient gain. Fine texture remains a weakness.

See comparison.png and detail.png. The sunset gains 4.21 dB. The sunflower loses 0.36 dB. The example in each category was fixed by smallest source crop hash. The four topic sheets include all 19 classes and a color-remapping control. The adjacent categories.csv and results.json contain class, source and paired metrics.

## Palette controls

| Method | Mean RGB PSNR | Mean luma SSIM |
|---|---:|---:|
| Photo2, 255 inks | 28.996 | .9222 |
| Lumen, 4,095 inks | 30.655 | .9455 |
| Same Lumen IDs projected onto Photo2 inks | 27.852 | .8982 |
| Same Lumen IDs projected onto 255 of its own inks | 27.730 | .8972 |
| Re-encode after snapping Lumen to Photo2 inks | 28.615 | .9160 |
| Independent nearest Photo2 ink per pixel | 31.050 | .9405 |
| Independent nearest nested ink per pixel | 30.822 | .9378 |
| Independent nearest Lumen ink per pixel | 39.245 | .9857 |

The nested 255-color subset minimizes the total squared distance from Photo2 colors in a one-to-one matching. It is independent of every photograph. Holding the Lumen IDs fixed isolates the cost of changing just the color assignments. Permitting fresh tile search after remapping recovers 0.763 dB. Only 6,301 distinct tile patterns survive that remap, so it cannot represent the result of training a new 255-color dictionary. The independent-pixel comparisons remove tile constraints and require four color labels per site.

Photo2 learned from 3,125 flowers. Lumen learned from the same flowers and 4,264 Commons photos with a different algorithm. Lumen reserves 4,095 solid tiles and 8,193 patterned ones, versus 255 and 12,033 in Photo2. These changes prevent a causal estimate of the benefit of training with a larger palette alone. A separate mask entry was excluded from image encoding. Neither model was retrained or selected on held data.

## Checks and scope

- Each encoder processes 7,446,528 sites. Equal distances select the smallest original ID. An independent exhaustive search matched 20,736 sampled tile assignments and 14,580 sampled color assignments. Each of the 59,572,224 pixels in the two principal reconstructions was independently decoded by phase and rechecked against aggregate per-image RGB errors.
- PSNR averages individual photograph scores. SSIM uses luma weights .299, .587, .114, uniform 7 × 7 windows and a three-pixel crop. A separate 11 × 11 Gaussian check confirms .9170 → .9399. Neighboring luma differences with magnitude ≥24 form the edge mask. High-pass residuals use a Gaussian with sigma 1.2.
- Confidence intervals are paired percentiles over 4,096 group resamples, separately within each collection, preserving source weights. TF Flowers has 201 held photographers. Commons has 416 held groups. There are 602 held Commons photos without owner IDs. These groups cannot guarantee full creator separation. No exact crop duplicates were present among the combined 8,601 records.
- Keep TF-FLOWERS-CREDITS.txt, COMMONS-CREDITS.txt, LICENSE-Metadata.txt and SHEET-CREDITS.txt with the results. TF Flowers sources carry CC BY 2.0 notices. PD12M marks the Commons records as CC0. All data, derivatives and evidence stay private on the E drive.

## Reproduce

Run in varink on the same workstation with the fixed checkpoints and source caches. The source allowlist is include.txt. Existing results can be verified with `python -B seal.py`. For a fresh isolated CPU run choose an unused output subdirectory. Timings in each new manifest will vary.

```powershell
$env:PYTHONPATH=(Resolve-Path -LiteralPath ../../../packages).Path
$env:NEURON_INK_RUN='replica1'
python -B fixed.py
python -B encode.py
python -B pixel.py
python -B measure.py
python -B report.py
python -B validate.py
node boards.mjs
python -B seal.py
```

Observed dependencies were Python 3.13, NumPy 2.3.4, SciPy 1.16.3, Node 22.22, sharp 0.35.6, resvg-js 2.6.2 and Windows Arial. The default output root is `E:/Glyphs/Neuron-Research/profile/ink`. No browser, network or GPU is required.
