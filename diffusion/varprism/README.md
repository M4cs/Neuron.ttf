# Prism · Three native resolutions for Lumen

CPU experiment only. Original 192 × 128 Twilight and Vista weights, fonts and captions stay in `E:/Glyphs/Neuron-Research/camera/lumen`. The two additional readouts and verification data live under `E:/Glyphs/Neuron-Research/layers`. Only files in `include.txt` belong to this source set.

## Result

One caption and tape sample 6,144 tokens over 16 local steps. The 96 × 64, 192 × 128 and 384 × 256 displays map each token to 1, 4 or 16 palette indices. Each TTF contains its own color table. The 4,095 original colors and single mask color are unchanged. The large font learns shading within a tile. Its scene geometry comes from exactly the same latent field as the smaller fonts.

| Vista | TTF bytes | Glyphs | COLR v0 layers |
|---|---:|---:|---:|
| 96 × 64 | 46,319,104 | 48,194 | 12,289 |
| 192 × 128 | 46,388,100 | 48,208 | 29,396 |
| 384 × 256 | 46,610,012 | 49,809 | 62,841 |

Each tier has byte-identical GSUB, GPOS, GDEF, cmap, fvar and CPAL within its model family. Each `native/report.json` records real HarfBuzz glyph IDs, positions and decoded pixel hashes across all 19 canonical captions, 17 PLAY states and three resolutions. `vista/native-picks` adds all 17 playback states for six selected prompts and three stages for the other nine picks. Its `comparison.png` and `detail.png` use actual glyph geometry reconstructed from COLR and glyf. They are separate from browser validation. The terminal mask index 4095 is appended by the compiler, so each decoder.u16 file has exactly 12,288 little-endian rows.

## Paired data

The small table predicts the box mean of each training 2 × 2 patch. Its 45,398,016 observations span all 7,389 TRAIN frames. The large table uses 33,220,608 4 × 4 training patches from 5,407 verified pairs.

* TF Flowers contributes 1,180 training originals with EXIF-corrected widths at least 384 and heights at least 256. The `macro/context/train.npy` store from varmacro provides original centered Lanczos pairs. Each target and source hash is rechecked against `macro/train-rows.json`. The remaining 1,945 smaller source files are excluded.
* PD12M Commons contributes 4,227 training originals. The saved oriented 192 and 384 crops were made independently from the source JPEG. For 2,494 default crops the original token map applies. For 1,733 adjusted training crops the complete, uncropped pair is used and the smaller view encoded afresh through the frozen dictionary. These are alternate views of TRAIN identities. Because the saved dimension metadata precedes EXIF orientation, 37 pairs with a short side under 384 are excluded conservatively.
* The existing TF Flowers CC BY 2.0 and Commons CC0 acknowledgements are copied to each output. Retain TF-FLOWERS-CREDITS.txt, COMMONS-CREDITS.txt and LICENSE-Metadata.txt with any local use. No source photos, derivatives, weights, fonts or local manifests belong in the source allowlist.

## Calibration and limits

Grouping by TF photographer or Commons group reserves 1,042 small and 802 large examples **inside TRAIN**. A global ridge fit predicts RGB from the 12 values of a 2 × 2 token. Its linear prior regularizes per-token empirical RGB. Both sizes selected 32 pseudo-observations from six strengths using pooled calibration error after palette projection. The final tables refit all eligible TRAIN pairs with no color-layer pruning. No held RGB was used. The dictionary itself sees all training photos and the same calibration fold selected the strength, so treat the scores as calibration diagnostics. Generalization on an independent test set remains unmeasured.

Small calibration pooled PSNR was 33.909 dB against 33.861 for the nearest palette color to the dictionary mean. Large calibration obtained the following scores. Bicubic is an external evaluation control only.

| Decoder | Pooled RGB PSNR | Mean luma SSIM | Mean absolute boundary gradient error |
|---|---:|---:|---:|
| Repeat 192 pixels | 24.629 | 0.7982 | 10.405 |
| Native large | 25.221 | 0.8148 | 10.060 |
| Bicubic then nearest palette | 25.573 | 0.8208 | 8.278 |
| Bicubic | 25.665 | 0.8271 | 7.868 |

The large table beats pixel doubling on 801 of 802 images and beats bicubic on one. Its paired mean per-image difference versus bicubic is −0.567 dB with a 95% group bootstrap interval of [−0.598, −0.538]. Even assigning each code its exact calibration-answer mean would achieve only 25.318 dB before palette projection and 25.250 afterward. This bound applies only to deterministic one-token RGB tiles. A larger raster alone cannot recover cross-token structure. See readout/large/diagnostic.json and ceiling.json.

## Reproduce

Use the local project dependencies, Node with sharp and resvg-js, Python with NumPy, scipy, Pillow, fontTools and uharfbuzz. Run from this directory. Existing projection folders are preserved. Only an identifier matching a local Lumen model directory is accepted. The compiler checks the 12,288-token dictionary and original palette digests.

```powershell
$env:PYTHONPATH=(Resolve-Path -LiteralPath ../../../packages).Path
python -B project.py vista --edition vista-copy
python -B native.py vista --edition vista-copy
python -B native.py vista --edition vista-copy --picks
node boards.mjs vista-copy native-picks
```

For a complete refit in a fresh experiment directory, choose a new run identifier. The run variable redirects all local outputs to layers/runs/<identifier>. Use a fresh shell to return to the sealed default.

```powershell
$env:PYTHONPATH=(Resolve-Path -LiteralPath ../../../packages).Path
$env:NEURON_PRISM_RUN='repeat-01'
python -B collect.py small
python -B collect.py large
python -B fit.py small
python -B fit.py large
python -B calibration.py
python -B ceiling.py
python -B project.py twilight vista
python -B native.py twilight vista
python -B native.py vista --picks
node boards.mjs twilight native
node boards.mjs vista native
node boards.mjs vista native-picks
python -B seal.py
```

The seal command writes or verifies a SHA-256 inventory for exactly the baseline source and evidence. Its scope excludes all unrelated directories, browser proofs and subsequent context experiments. Runtime timings and diagnostic hashes can vary between independent runs. Collected training statistics, frozen decoder bytes and real shaped token equality are the primary reproducibility checks.
