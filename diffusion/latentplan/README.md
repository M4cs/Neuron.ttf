# Neuron.ttf · Pose lab

One character in a 3,100-character string changes a purple fox's head pose. All nine alternatives use the same design, main pose, color, orientation, foreground position, sky and local diffusion tape. The stock browser shaper samples the learned controller, constructs the latent field and runs the eight-bin reverse process. CSS switches among native strings and changes the PLAY axis. The standalone contains one embedded WOFF2 and no scripts, image files or canvas.

[Open the generated standalone](out/portable/Neuron-Pose-Lab.html) · [Screenshot](studio.png) · [Nine one-character interventions](eyes.png) · [Fox seeds](fox.png) · [Robot seeds](robot.png)

The self-contained HTML is 6,896,132 bytes. [WOFF2 verification](compression.json) shows 54,672,440 bytes of TrueType compressed to 5,121,016. Decompression preserves every SFNT table after accounting for the mandatory WOFF2 flag and the checksum. [Chrome 159](studio.json) verified all nine poses at every PLAY value, all 503,808 desktop and mobile pixel-center samples, and all nine automatic loop stages. [Firefox 162.0.2](firefox.json) matched all 6,144 cells in the standalone's initial pose with JavaScript disabled. The separate uncompressed TTF comparison sheets add 301,056 verified samples.

## What changes

The [frozen model](../latent/design/fit/split/validation.json) coupled the first 32-way input directly to 16 actor styles and two skies, with the sky direction tied to the figure. The new model uses six 32-way input quantiles. Each draw selects the next conditional distribution. No digit supplies a design ID, a pose coordinate or a pixel. The same prompt parser, style and environment field dictionaries, mixed-foreground fusion, learned latent decoder and local reverse table are reused. The studio's final control character alone chooses the eye offset.

| Mode | Camera and hip placement | Head and eye |
|---|---|---|
| F | Fixed orientation, canonical scene and hip | Original field |
| H | Same fixed framing as F | Learned conditional offset |
| A | Sampled direction, sky and horizontal position | Original field |
| M | Same framing choices as A | Learned conditional offset |

The text syntax is a supported caption, a vertical bar, one mode letter, six uppercase base32 quantiles, 3,072 local noise symbols and a final period. The local digits are the original reveal-time and probability pairs. The [reference and serializer](program.py) expose the same inputs as the compiled font. The caller supplies randomness. A repeated string gives a deterministic result.

## What was learned and what remains constrained

- The exact 8,201 training rows from the [sibling ablation study](../latentablations/README.md) fit a directed categorical model with counts smoothed toward coarser training distributions, using eight pseudo-observations per level. The held-out sets include all purple flying foxes and three distinct actor, action and place combinations. Test images, anchors and any evaluation probe are excluded from generation.
- First draw a known design conditioned on actor, action and any requested color. Then select a valid slot from the likelihoods of its gesture, outfit, direction and wing type. These attributes are still tied within each authored bank slot. The next draw selects a tint conditioned on design, action and gesture. Explicit colors are constraints. The 1,536 distinct actor fields cover twelve training design families, four actions and eight explicit colors with sixteen configurations. Only ten configurations per color remain nonmirrored.
- Horizontal position comes from training hip displacements, quantized into seven bins at two-pixel increments. GSUB remaps the foreground address before reading the bank. The background draw learns the distribution of four existing camera configurations from sky, horizon and sun coordinates conditioned on scene and position. Matching direction is no longer compulsory. The action still selects the compatible world bank.
- The sixth draw samples the eye's position relative to the neck from observed design, action and gesture distributions. The frozen figure network was reevaluated offline with only this eye input changed. The other eight landmarks, including both hands and gear contacts, were held fixed. Only a 24 × 24 token square can depend on this local eye embedding. GSUB can route addresses inside that region to a corresponding learned distribution field. The actual foreground remains composited and denoised against the chosen world at shape time.
- The unmodified eye branch reproduced all 884,736 original local codes. There are nine learned offset candidates per explicit-tint field, 13,824 total. Of these, 12,352 differ from the old local field. [Projection checks](heads.json) and [the independent audit](audit.json) verify 211,328 categorical quantile entries and every stored zero-displacement case. This experiment creates local variations of existing anatomy. It does not train new species or a free-form language model.

## How many alternatives are reachable

[Enumeration](reach.json) checks the support after quantization. The combined grammar in M reaches 4,527,688 distinct foreground and world field **pairs**. That count precedes fusion. For the three captions below the complete fused field was also hashed for every reachable choice. A distinct latent field can yield a similar or identical decoded scene.

| Caption | Original | Fixed F | Fixed H | Auto A | Auto M |
|---|---:|---:|---:|---:|---:|
| A purple winged fox | 32 | 10 | 85 | 333 | 2,871 |
| A blue robot fishing beneath a cherry blossom tree at sunset | 32 | 10 | 90 | 324 | 2,898 |
| A lonely robot fishing beneath a cherry blossom tree at sunset | 32 | 63 | 567 | 2,022 | 18,072 |

The original has ten distinct nonmirrored alternatives at the fixed sky. The uncolored robot benefits from independent tint selection. This is why the explicitly colored controls matter.

## Does the head actually move

A separate landmark observer was trained on original training images and checked on the 3,319 original holdouts before use. It localized eyes within one pixel in 99.82% of held-out cases and exactly in 76.86%. This is a proxy under domain shift, with no access to text, desired coordinates or sampling choices.

[Matched intervention measurements](measurements.json) cover 847 unique held-out captions. For F versus H, 764 controls requested a nonzero offset. Every one changed the image, affecting 4.13% of pixels on average. Estimated eye movement agreed in direction 93.85% of the time. Exact displacement matched in 70.55%, versus 7.07% after shuffling the requested offsets. Both hand estimates remained identical in 94.90%. All 83 zero-offset cases were pixel-identical. A versus M gave 93.77% directional agreement and 95.89% unchanged hand estimates. Predictions outside the immediate eye area can still move through the learned figure field or the reverse process.

[HarfBuzz verification](verification.json) matched 27,648 selectors across every supported caption class, 432 complete trace and color frames, and 5,203,968 final latent codes across four modes and 847 prompts. Final shaping medians in this run were 10–11.3 ms per preloaded string. This excludes font loading, network transfer and rasterization.

## Ten seeds under a fixed camera

The local noise tape and explicit tint remain identical across each ten-shot panel. The original first ten roots are deliberately stratified over ten nonmirrored actor slots. Independent new draws sometimes repeat. [The matched stratified test](stratified.json) permutes ten equally spaced quantiles independently in each dimension, using the same 64 predetermined panels for twelve prompts. Rendering and the mask probe use the first panel only. This sampler never inspects an output to choose the next seed.

| Mode | Exact expected distinct fields in ten independent draws | Mean distinct selectors, stratified | First panel distinct rasters | First panel silhouette disagreement |
|---|---:|---:|---:|---:|
| Original nonmirrored | 6.51 | 10.00 | 10.00 | 16.38% |
| F | 5.79 | 6.61 | 7.08 | 14.98% |
| H | 9.21 | 9.78 | 9.75 | 15.37% |
| A | 9.71 | 9.90 | 9.67 | 53.87% |
| M | 9.96 | 9.98 | 9.83 | 54.11% |

The fixed-camera head intervention gives more unique rasters than the new F sampler while silhouette variation remains close to the original stratified ten. Allowing orientation and placement to change dominates the much larger A and M silhouette differences. A larger count of fields alone does not establish broader semantic diversity.

## Reproduce

Use the parent checkout with the native latent compiler and frozen model, designstudy source and the [ablation package](../latentablations/include.txt). Generate their caches as described in the parent README before comparing against legacy. The included small checkpoints suffice for compilation. Python dependencies include NumPy, CPU PyTorch, uharfbuzz, fontTools with Brotli, Playwright and Pillow. Node runs the isolated compiler.

~~~sh
python -B compile.py
python -B verify.py
python -B compress.py
python -B studio.py
~~~

The portable artifact is the single file [out/portable/Neuron-Pose-Lab.html](out/portable/Neuron-Pose-Lab.html). It can be moved without the neighboring font. The optional checks below use installed Chrome and Firefox. The Firefox CLI check accepts FIREFOX_BIN for an alternative executable path. Its temporary profile disables page scripts.

~~~sh
python -B reach.py
python -B measure.py
python -B stratify.py
python -B browser.py
python -B studio_check.py
python -B firefox_check.py
python -B audit.py
~~~

To refit the controller and observer in a separate copy, run these before compilation. The head projection uses the original figure weights, joint regression, spatial centers and training metadata. The recorded projection used PyTorch 2.4.0 CUDA and reserved 872 MB. CPU-only runs are supported. Rebuilding from the included arrays preserves exact categorical decisions across numerical libraries.

~~~sh
python -B heads.py
python -B fitplan.py
python -B landmarks.py
~~~

The [private source list](include.txt) omits disposable fonts, per-caption outputs, browser profiles and generated HTML. The portable page is the separate handoff.
