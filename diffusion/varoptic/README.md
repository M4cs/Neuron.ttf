# Optic • local photographic reconstruction control

A 192 × 128 color font can display recognizable photographic detail when given a complete image encoding. For the four held-out cyclists, the best tested dictionary reached 27.78 dB pooled RGB PSNR and 0.9301 mean luma SSIM. A prompt-based generator would still have to predict the codes for all 6,144 patches. This test does no generation.

[Open the local script-free proof](out/proof.html) · [Credited comparison](out/comparison.png) · [Matching detail crops](out/detail.png) · [Metrics](out/metrics.json) · [Chrome](out/Chrome.png) · [Firefox](out/Firefox.png)

**Local only.** The whole directory is ignored. Keep sources, encoded strings, fonts, model derivatives, sheets, screenshots and photographer notices together and outside repositories and public sites.

## Inputs and separation

- The frozen input bank in ../varphoto/cache has 3,125 train images from 1,333 photographer identifiers and 527 test images from 201 other identifiers. The loader checks the pixel archive hash, per-frame hashes and split disjointness on owner, image ID and resized pixels. The new books use only the training subset. Each new training set has 128 uniformly sampled aligned tiles per training frame, hence 400,000 patches per spatial scale. There is no sample overlap between image splits.
- Flower evaluation covers 25 preselected held photographs with five per category, sorted by source hash and taking distinct photographers. All selected rows and their credits are in [sources.json](out/sources.json). This is a subset of the 527 held images.
- Four independent photographs come from [the rider study](../photostudy/README.md). Each original JPEG is verified against the study's SHA-256 pins. The photos use its exact crop rectangles, then PIL Lanczos resizing to 192 × 128. Reference RGB values are computed directly from JPEGs, never from the prior fixed-palette abstractions. Selection of photographs, masks and detail crops has no role in the book fitting.
- The original VarFine book and metadata come from ../latent/detail/varfine. Its existing palette and training distribution differ from the flower setup. The extra per-pixel color tests isolate the maximum attainable score under each palette for RGB squared error.

## What the font receives

An external offline encoder selects the nearest stored patch in squared sRGB error, exhaustively across all dictionary entries. A three-character ASCII token carries each selected ID. A final pipe terminates the string. The 2 × 2 books take 18,433 ASCII bytes per image and the 4 × 4 book takes 4,609. These tokens convey the entire spatial choice, including composition, lighting and subject. They provide no evidence of semantic understanding.

The font contains the learned local patches shared across images. Ligatures decode token IDs, GSUB assigns spatial counters, GPOS places the patches, and COLR/CPAL supplies their colors. The 4 × 4 book uses a compact pigment expansion to avoid a 16-bit COLR layer limit. No photo-specific data enters compilation. All font sizes in this report are for diagnostic reconstruction binaries without a conditional sampler.

## Results

Numbers below use all four cyclists and the 25-image flower sample. PSNR pools RGB squared error across all pixels before taking the logarithm. SSIM averages per-image luma scores using 0.299/0.587/0.114 RGB weights, an 11 × 11 Gaussian, sigma 1.5, reflected boundaries and constants based on 1% and 3% of 255.

| Font | Bank | TTF bytes | Cyclists dB | Cyclists SSIM | Flowers dB | Flowers SSIM | Shape ms |
|---|---|---:|---:|---:|---:|---:|---:|
| Fine | 4,096 × 2², 16 colors | 299,736 | 19.88 | .7933 | 17.84 | .7044 | 3.90 |
| Photo2Small | 4,096 × 2², 255 colors | 296,816 | 26.91 | .9188 | 26.96 | .8985 | 3.66 |
| Photo2 | 12,288 × 2², 255 colors | 858,448 | 27.78 | .9301 | 27.64 | .9110 | 4.85 |
| Photo4 | 12,288 × 4², 255 colors | 806,788 | 22.71 | .8008 | 23.49 | .7808 | 3.37 |

Timing is median CPU HarfBuzz shaping over 29 strings, excluding encoding, glyph extraction and rasterization. A single run is indicative. The small TTF is close to the original size because it has the same number of slots and includes different license notices. A full generator has additional constraints.

| Decoder | RGB MAE | Luma gradient MAE | Rider RMSE | Bicycle and gear RMSE |
|---|---:|---:|---:|---:|
| Fine | 21.20 | 10.92 | 26.84 | 26.70 |
| Photo2Small | 7.94 | 7.16 | 15.42 | 15.64 |
| Photo2 | 7.29 | 6.39 | 13.73 | 13.80 |
| Photo4 | 12.50 | 11.45 | 26.08 | 26.90 |

Gradient error compares signed horizontal and vertical first differences. The cyclist masks are approximate pose-teacher masks. The bicycle regions combine a gear stencil and available Google wheel annotations. Masked RMSE is averaged over the four per-image RMSEs. These measurements indicate local color fidelity, with no claim about wheel topology or anatomical accuracy.

Direct per-pixel RGB quantization of the cyclists reached 19.97 dB with the original 16 colors, 22.30 dB with a flower-trained 16-color palette, and 30.60 dB with the shared 255-color palette. These are numerical controls only. See [controls.json](out/controls.json) for projected dictionary controls as well. Projection can collapse distinct codes, so only per-pixel bounds cleanly separate the color choices.

**Practical choice.** Use Photo2 for high-resolution reconstruction and Photo2Small when the number of code states limits the conditional model. Both preserve the bicycle and rider far more accurately than Photo4 despite the latter's larger code count. A 2 × 2 grid incurs four times the spatial decisions of 4 × 4. A good codec cannot guarantee that a generative model can select these codes coherently.

## Method and verified banks

Learn a shared 255-color palette on the 2 × 2 training samples using 5-bit bins with exact per-bin color means, weighted D² seeding and 30 weighted Lloyd iterations at most. Group training tiles by nearest palette color to the tile mean. Allocate code capacity by group size and RGB spread. Reserve one uniform tile per pigment. In each group fit local RGB centroids with D² seeding and up to nine Lloyd iterations, quantize to the shared palette, then deduplicate. Fill collapsed entries with distinct observed training tiles, ranked by frequency times estimated squared residual to the current book. Only that replacement ranking uses an approximate nearest-neighbor search. Evaluation searches every code.

The preferred bank is [Photo2/decoder.u8](out/Photo2/decoder.u8) with its [codec.json](out/Photo2/codec.json). The unsigned 8-bit row-major shape is [12288,4], one palette index per tile position, ordered top-left, top-right, bottom-left, bottom-right. The 255 opaque RGB entries occupy indices 0 through 254. Decoder SHA-256 is 9e94cd988e4400b14f946e73d50a137a62bb49cfff854e2555e1bfc36020f48c. The three flower dictionaries use exactly the same palette. The seed, ordered training hash, sample hash and restoration count are in each bank's metadata.

## Native checks and fractional sizing

The existing latent/check.py decoder verified 116 complete lines via HarfBuzz against the numerical references. The two browsers loaded exactly the same standalone proof file with scripts disabled. CSS uses embedded TTFs. The document contains no raster image, SVG, video or canvas elements. In each browser, all 393,216 native cells and all 1,572,864 display pixels at 2× were exact across 16 panels. Results and hashes are in [Chrome.json](out/Chrome.json) and [Firefox.json](out/Firefox.json).

An additional black/white background control on the first cyclist reproduced leakage at fractional CSS sizes. In Firefox 162.0.2 and Chrome 159.0.8154.113, directly setting the Photo2 font to 224px for a 336 × 224 frame changed 40.52% of display pixels by more than two RGB levels in at least one channel. The established project workaround draws the frame on an integral grid first. The following form was tested for 1.75×.

~~~css
.frame { width: 336px; height: 224px; overflow: hidden; }
.frame > .text {
  display: block;
  width: 384px;
  height: 256px;
  font: 256px/1 Optic;
  white-space: pre;
  font-feature-settings: "rlig" 1, "kern" 1;
  font-kerning: normal;
  transform-origin: 0 0;
  transform: scale(.875) perspective(100000px) rotateX(.01deg);
  will-change: transform;
}
~~~

Use the target CSS width divided by 384 as the scale and size the containing box to the intended result. With the compositor treatment at 1.5× and 1.75×, plus direct integral rendering at 2×, the background dependence fell to zero across both browsers and all tested banks. RGB MAE from the corresponding resized 2× control remained below 0.85 on a 0–255 scale. This was tested at device pixel ratio 1, with one subject and a tiny set of scales. Other device ratios, zoom levels and mobile browsers are untested. [Direct results](out/seams.json) · [Composited results](out/composited.json)

## Reproduce locally

Reuse the existing verified data paths. No network access is needed. The recorded stack is Python 3.13.13, NumPy 2.3.4, SciPy 1.16.3, Pillow 13.0.0, uharfbuzz 0.57.0, fontTools 4.69.1, Playwright 1.66.1 and Node 22.22.0. Run from this directory. The local browser commands require an installed Chrome and Firefox. Firefox uses a disposable E-drive profile. Override OPTIC_SCRATCH if needed.

~~~powershell
$env:PYTHONPATH = (Resolve-Path ../../../packages).Path
python -B fit.py
node build.mjs Fine Photo2Small Photo2 Photo4
python -B measure.py
python -B controls.py
python -B sheet.py
python -B proof.py
python -B firefox.py
python -B bleed.py
python -B resize.py
python -B validate.py
~~~

The validation script writes [LOCAL.sha256](out/LOCAL.sha256). Timing, platform rasterization and font binary metadata may differ across machines. Keep the artifact directory private.

## Attributions and changes

The cyclist JPEGs are from Flickr under [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/), checked in the [rider study](../photostudy/README.md). Changes include cropping, Lanczos resizing, quantization, reconstruction and enlarged detail crops.

- [Matej Jurco](https://www.flickr.com/photos/ludo29/708804504/) by Ludovic Péron
- [Tour de Fat, Durham, North Carolina, 2014](https://www.flickr.com/photos/twbuckner/14289042367/) by -ted
- [Wheelie](https://www.flickr.com/photos/jonnyhunter/3633972761/) by Jonny Hunter
- [IRONMAN Louisville cyclist](https://www.flickr.com/photos/fleur-design/9762590406/) by The Pug Father

Google LLC Open Images annotations are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). They were cropped and sampled in the upstream rider study. The local TF Flowers archive lists photographs under [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/). [Full per-image credits](out/TF-FLOWERS-CREDITS.txt) accompany all outputs. The training transforms include centered crops, resizing, palette fitting and patch quantization. The original VarFine license notices are preserved in its metadata, TTF and proof page. No endorsement is implied.

