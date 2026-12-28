# Rider study

An offline CPU feasibility test for building pixel data. Nothing here runs inference in the website or trains the released font.

## Source scope

`SOURCE.sha256` lists the source allowlist. Keep `cache/`, `out/`, `geometry.mjs`, screenshots, source annotations, teacher outputs, downloaded files and reconstructed image bytes local. Never stage the directory recursively. `out/LOCAL.sha256` is a local reproduction record. The public-code subset deliberately excludes hand measurements. A checkout of the code subset can regenerate the two quantization methods, teacher predictions and source audit after fetching verified inputs. The pose and transfer stages also require the separate local `geometry.mjs`.

## Provenance

The [Open Images catalog](https://storage.googleapis.com/openimages/web/index.html) identifies candidates. We used its [validation relationship and segmentation downloads](https://storage.googleapis.com/openimages/web/download_v7.html) and checked the [license guidance](https://storage.googleapis.com/openimages/web/factsfigures_v7.html#licenses). Google LLC supplies annotations under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We selected four Man **on** Bicycle rows, extracted paired boxes, filtered wheel masks and sampled these on a 192 × 128 grid. This label alone does not distinguish a moving cyclist, a seated rider or a polo player.

Each photo was checked on its own Flickr page against the Open Images source ID, URL, attribution, title and [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) link on 2026-12-28 UTC. Cropping, reduction, fixed-palette abstraction, masking and pose illustration are study modifications. No endorsement is implied. Attribution links follow.

* [Matej Jurco](https://www.flickr.com/photos/ludo29/708804504/) by Ludovic Péron
* [Tour de Fat, Durham, North Carolina, 2014](https://www.flickr.com/photos/twbuckner/14289042367/) by -ted
* [Wheelie](https://www.flickr.com/photos/jonnyhunter/3633972761/) by Jonny Hunter
* [IRONMAN Louisville cyclist](https://www.flickr.com/photos/fleur-design/9762590406/) by The Pug Father

The CPU pose teacher uses [OpenCV Zoo’s MediaPipe model](https://raw.githubusercontent.com/opencv/opencv_zoo/main/models/pose_estimation_mediapipe/README.md) and its [Apache 2.0 license](https://raw.githubusercontent.com/opencv/opencv_zoo/main/models/pose_estimation_mediapipe/LICENSE). The model is an offline aid and is absent from the source package. The fixed-palette, five-pass algorithm borrows superpixel assignment and relaxation ideas from [Gerstner et al.](https://gfx.cs.princeton.edu/pubs/Gerstner_2012_PIA/) and [the paper](https://gfx.cs.princeton.edu/pubs/Gerstner_2012_PIA/Gerstner_2012_PIA_full.pdf). Our implementation uses a frozen palette and does not reproduce their adaptive palette construction.

## Reproduction

Run in this folder under Node 22.22.0. Use the existing project lockfile two levels up for sharp 0.35.6, fflate 0.8.4 and pngjs 7.0.0. The quantizer reads the shared Cast palette from `../latent/detail/cast/codec.json`. The proof uses the existing `../web` typefaces and brand mark.

```powershell
npm.cmd install --prefix ./cache --cache ./cache/npm-cache --ignore-scripts --no-audit --no-fund --save-exact onnxruntime-web@1.22.0
node sources.mjs --fetch
node teacher.mjs
node quantize.mjs
# From this point the local hand measurements are needed.
node compile.mjs
node metrics.mjs
node posecheck.mjs
node proof.mjs
node inventory.mjs --check
# Optional headless captures with Playwright and Chrome
$env:PYTHONPATH=(Resolve-Path -LiteralPath ../../../packages).Path
python check.py
```

The initial fetch uses public HTTPS URLs only. Omit `--fetch` to work entirely offline after caching. Pinned inputs fail closed on changed checksums. The script checks each cached photographer page for attribution and license evidence before requesting the public image. Refresh page evidence before future reuse. Commands generating the original `SOURCE.sha256` and `out/LOCAL.sha256` used `node inventory.mjs` once. Revalidate the local study with `--check` when that local checksum record is available.

## What the controls mean

Each folder contains a row-major uint8 array `scenes.u8` of shape [rows, 128, 192], `masks.u8` of that same shape, and `rows.jsonl`. Values index `out/palette.json`. Masks use 0 for background, 1 for the focal rider and 2 for bicycle or gear. The two color methods share the teacher’s approximate person mask plus a hand-built bike stencil and three matched wheel masks. The semantic and transfer masks come from the renderer’s own layer order. Do not treat these as independent ground truth. Keep the source ID intact when splitting the four groups. No images here are training examples.

* Simple box filtering averaged a 4 × 4 grid of sRGB samples at each site before nearest-color CIELAB lookup. Edge-aware assignment reduced four-neighbor singleton frequency from 4.12% to 3.13%. Color error rose from 22.45 to 22.65. Contrast along the teacher silhouette declined from 88.49% to 87.06%. No unqualified winner emerged.
* A hand-measured rig supplies visible and inferred joints, a hand-drawn wardrobe, two wheel ellipses, grips, pedals and layer order. Illumination, camera direction and depth order are qualitative. No calibrated geometry, intrinsic lighting labels or floor plane is available. Three of eight wheel masks were usable. We rejected an unrelated rear bicycle in the polo frame. The matched mean ellipse IoU was 0.860.
* The semantic image and three transferred bodies are illustrations. Rider/gear adjacency survived at 11/11 visible contacts after fixing the cover of a grip and a pedal in an earlier 9/11 pass. All three species use these anchors. This measures the renderer’s consistency, not inference.
* The ONNX teacher matched 23/36 unoccluded body joints within 10% of the larger person-box dimension, including just 1/4 hips and 2/8 polo points. Applying known grips, pedals and seated saddle anchors yielded 33/36. The teacher and anchored pose diagnostics keep the bicycle and silhouette widths fixed. Hand estimates were made after inspecting the teacher. These are in-sample diagnostics on four selected side views, not an independent validation.

Detailed notes live in the local `out/metrics.json`, `out/diagnostic/test.json` and `out/rights.json`. Open `out/Photo-Study.html` with scripts disabled for all comparisons and credits. Do not distribute the local comparison outputs.
