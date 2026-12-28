# Macro · Learned 384 × 256 decoder for Lens

Experimental and local. All weights, fonts, records and images stay in `E:/Glyphs/Neuron-Research/macro`. The source allowlist is `include.txt`. The compiler and the Lens checkpoint live outside it. The adjacent TF-FLOWERS-CREDITS.txt lists photographers and links under CC BY 2.0. SHEET-CREDITS.txt records the individual held-out examples and changed crops. Keep both with any local review.

## How it works

Lens samples 6,144 tokens over 16 local steps. For each of 12,288 token IDs, Macro learns an expected 4 × 4 RGB patch from training photos. A global linear fit to the 2 × 2 Lens patch gives a prior. Eight pseudo-observations per code regularize the mean. A photographer-disjoint calibration inside TRAIN selected this strength among twelve options before refitting all 3,125 images. The fixed 255-color palette yields a 196,608-byte table and 64,508 COLR v0 layers including the mask. The final model required no pruning. The shared script only reads weights and compiler metadata. Runtime uses stock font shaping.

The 19.2 million training sites span every code. Each source JPEG and the EXIF-corrected 192 × 128 centered Lanczos fit had to match existing hashes before fitting directly at 384 × 256 from the original. 1,180 training and 182 held originals had sufficient dimensions without enlargement. The archive and Lens hashes are pinned in local.py. Training uses only the 3,125 verified token maps from camera/tokens.npy. The frozen projection SHA-256 is `28013bca310d69a78a8f2a3ddbd371e60fe922f17f26cc71bf3b65463e094b55`.

## What the tests show

Ten real caption-and-random-tape inputs each matched all 17 playback levels in HarfBuzz against the CPU predictor. This checks 1,044,480 token placements, 16,711,680 Macro pixels and the color outlines of every token. The two fonts have identical GSUB, GPOS, GDEF, CPAL, cmap and fvar tables. The new font adds 222,904 bytes. On the ten final images, 3.61% of pixels differ from replication. Inspect native.png, native-scenes.png and native-detail.png for this separate generation test. Shaping times exclude drawing.

Held reconstruction uses one fixed 96 × 64 token map per photograph across all decoders. Encode each 2 × 2 crop by exact nearest squared RGB distance, resolving ties by smallest code. 110,592 TRAIN sites independently matched the cached encoder. The target is the centered original fit at 384 × 256. This test measures decoding given photo tokens. It cannot measure prompt quality. No reference enters the text-only generation path.

| Method | Mean RGB PSNR | Luma SSIM | Border gradient MAE |
|---|---:|---:|---:|
| Doubled Lens | 25.031 | .8053 | 9.81 |
| Learned Macro | 25.579 | .8159 | 9.47 |
| Unquantized Macro estimates | 25.986 | .8326 | 9.21 |
| External bicubic then palette | 25.911 | .8220 | 8.05 |
| External bicubic | 26.498 | .8474 | 6.51 |

Across 527 images from 201 disjoint photographers, Macro improves on doubled Lens by 0.547 dB [0.495, 0.597] and trails bicubic by 0.919 dB [0.864, 0.978]. Paired 95% percentile intervals use 4,096 resamples of whole photographers. The 182 full-size references show +0.453 and −0.679 dB respectively. SSIM uses 7 × 7 uniform luma windows with cropped borders. Border error uses luma-gradient differences across 4 × 4 tile boundaries. See evaluation.json for the five categories, subgroups and uncertainty, held.jsonl for all records. Held sheets use the smallest source digest per category. A 384 × 256 raster is feasible. The single-token decoder does not demonstrate superior super-resolution.

For an additional diagnostic, ceiling.py gives a one-token decoder the answers on all 521 TRAIN calibration photos. The best possible continuous patch per token has pooled squared error 219.40 versus 204.22 for bicubic. With the palette, the oracle reaches 237.97 versus 225.08 for palette-constrained bicubic, even relaxing the COLR budget. No model is fit or exported from that diagnostic.

## Reproduce

Run from this directory with the existing local datasets, Lens checkpoint and shared sources. Choose a fresh output subdirectory. A missing NEURON_MACRO_RUN selects the sealed baseline for verification. The observed stack was Python 3.13.13, NumPy 2.3.4, SciPy 1.16.3, Pillow 13.0.0, fontTools 4.69.1, uharfbuzz 0.57.0, HarfBuzz 15, Node 22.22, sharp 0.35.6 and resvg-js 2.6.2. No GPU is used.

```powershell
$env:PYTHONPATH=(Resolve-Path -LiteralPath ../../../packages).Path
python -B seal.py
$env:NEURON_MACRO_RUN='replica1'
python -B learn.py
python -B projection.py
python -B compile_macro.py
python -B native.py
python -B evaluate.py
python -B ceiling.py
node boards.mjs
python -B seal.py
```

The final seal hashes this run separately, including time-varying reports. Compare projected table, native token hashes, evaluations and unchanged shaping tables between runs. No published edition was changed.
