# Petals

A private offline teacher for the Neuron.ttf experiments. The PyTorch model generates RGB images at 96 × 64 from a flower category and fresh Gaussian noise. Its categories are daisy, dandelion, roses, sunflowers and tulips. It accepts five labels and an unconditional token. There is no natural-language encoder, photo retrieval step, font file, shaping code or browser inference in this package.

The source directory contains code and replication notes. All training inputs reside in `E:/Glyphs/Neuron-Research/flowers`. All checkpoints, samples, logs, metrics, comparison sheets and private attribution records reside in `E:/Glyphs/Neuron-Research/petals`. Keep both directories private.

## Query the teacher

From the parent `diffusion` directory, with the local CUDA-enabled Python environment described below, use this interface.

```python
import varpetals as p

net = p.load()
rgb = p.draw(net, p.CLASSES, [903] * 5, steps=40, cfg=1.7)
assert rgb.shape == (5, 64, 96, 3)  # uint8 RGB
raw = p.draw(net, ['daisy', 'roses'], [41, 903], returned='rgb')
assert raw.shape == (2, 3, 64, 96)  # float32 scaled to [-1, 1]
```

`load()` reads the newest EMA, which can change during fitting. Check the digest in `frozen.json` before collecting a permanent teacher set. A particular saved checkpoint can be read with `p.load(p.OUT / 'ema-021000.pt')`. Use small batches, such as 32, and separate seeds for genuinely different initial compositions. For deliberately paired comparisons reuse the seed across labels. Class IDs 0 through 4 follow `p.CLASSES` and 5 is unconditional.

For a single reverse prediction on an existing noisy RGB tensor, use this interface.

```python
import math

eps = p.initial_noise([41, 903], raw.device)
t = 0.5
a, s = math.cos(t * math.pi / 2), math.sin(t * math.pi / 2)
xt = a * raw + s * eps
v, clean, noise = p.estimate(net, xt, t, ['daisy', 'roses'], cfg=1.7, clip=False)
assert (xt - a * clean - s * noise).abs().max().item() < 1e-5
```

Here `t=1` means pure noise and `t=0` means clean data. Set `clip=False` for the algebraic inverse. The default clips the clean estimate to the data range, leaving the estimated noise unchanged. The sampler's optional callback receives `(remaining_step, noisy_tensor, clipped_clean_estimate)` at each DDIM step. It can provide intermediate supervision to a separate distiller. Do not label the resulting PyTorch samples as native OpenType output.

Use a dedicated process for these scripts. They redirect model, temporary and accelerator cache paths to the research drive. On this Windows PyTorch build, forcing a multi-threaded CPU forward pass produced inconsistent repeated output. `p.load(device='cpu')` uses one CPU thread. The CUDA fit also used one CPU thread. `check.py` compares the predicted clean tensor with every step of a guided five-step trace.

## Corpus and provenance

The source is the local TensorFlow flower_photos archive prepared by the sibling Varphoto loader. Its SHA-256 is `4c54ace7911aaffe13a365c34f650e71dd5bf1be0a58b464e5a7183e3e595d9c`. The original archive reports CC BY 2.0. A byte-identical copy of the full attribution document accompanies the weights as `LICENSE.txt`. Every board containing photographs has a companion `.credits.json` identifying the source images, license, credit lines and transformations. Preserve the full attribution and source records. No photos are included here.

The source preparation honors EXIF orientation, fits a 192 × 128 RGB crop, removes duplicates and assigns photographers to splits by a stable owner hash. The teacher consumes the official 3,125 training images from 1,333 accounts. The other 527 images from 201 accounts stay unavailable to evaluation until the final checkpoint is frozen. The fit checks disjoint metadata and selects only training indices from the memory-mapped pixel array. Its training-only pixel digest is `1661e42b62749862306aa64678881d8928a2f411ebad6cea36a5fea9ca20c03e`. Inspect `provenance.json` for selected global indices, record hashes, model code hashes and environment.

| Source class | Train | Held |
|---|---:|---:|
| Daisy | 574 | 57 |
| Dandelion | 775 | 118 |
| Roses | 528 | 110 |
| Sunflowers | 594 | 101 |
| Tulips | 654 | 141 |

## Training and sampling

- The 7,321,292-parameter U-Net rearranges each 2 × 2 RGB patch losslessly into 12 channels, then uses convolutions at 48 × 32, 24 × 16 and 12 × 8 with widths 64, 128 and 192. Two attention blocks connect the coarsest spatial sites. This is pixel-space diffusion. Pixel unshuffle is an invertible rearrangement, with no learned latent compression.
- The model predicts velocity `v = a * eps - s * x0` from `xt = a * x0 + s * eps`, with cosine/sine scheduling as above. It uses stratified uniform times, class/time modulation, and an unconditional label with probability 0.14. Inputs use 2 × 2 area averaging, optional horizontal reflection, crop, small rotation, intensity and contrast perturbations.
- AdamW runs with batch 56, a 400-update warmup to 0.00028, cosine decay to 20% of that peak, bfloat16 autocast, gradient norm clipping and an EMA with an adaptive initial rate. The stopping rule is the first of 60,000 updates and 2,490 elapsed seconds. Exact timings vary. A wall-time stop and parallel GPU scheduling prevent a bitwise retraining guarantee.
- Guidance uses `v_uncond + cfg * (v_cond - v_uncond)`. Guidance 1 uses the class-conditional prediction alone. Initial noise is drawn on CPU with a private generator per seed. `teacher.pt` holds EMA weights, `resume.pt` the optimizer, current network, EMA and shuffle cursor. Snapshot weights are preserved separately. Load only trusted local files with `weights_only=True`.

## Evaluation

The evaluation protocol was frozen in `protocol.json` during training at step 26,700 before any held pixels entered evaluation. The SHA-256 is `84b068c7d2c6872f78e31670f7126c8d7b85d148c85175d655f68414134aed2a`. The fixed training previews use seeds 41, 903, 5173 and 18910 with 32 DDIM steps and classifier-free guidance 1.0, 1.7 and 2.5. The selected model is the last EMA. The confirmatory sample uses 64 different seeds, 318100 through 318163, with the same five categories and three guidance settings, 40 DDIM steps and an additional 64 unconditional controls.

The initial sampler saved 960 guided and 64 unconditional arrays, then failed to hash a noncontiguous in-memory view before accessing held photographs. `postfit_compat.py` preserves the locked source and feeds contiguous row-major array bytes to SHA-256. The full repeat matched both original output digests exactly. `array-layout.json` records this compatibility correction.

1. `postfit.py` pairs every held image with a randomly selected same-class training photo without replacement. Both receive identical noise at five corruption times. It reports velocity error for the correct category, an incorrect category and the unconditional token. Confidence intervals resample held photographers together with their paired training observations. A held gap also reflects variation across photographers and scenes.
2. `metrics.py` measures class agreement with 13-neighbor, frequency-adjusted votes in fixed spatial hue histograms, luminance gradient histograms and the mean of their normalized similarities. The descriptor uses no downloaded weights. Real held images calibrate the proxy. Highly saturated colors or a stereotyped background can raise agreement without improving botanical detail. These numbers do not measure human recognition.
3. `review.py` checks native 96 × 64 and thumbnail 24 × 16 RGB RMSE against all original training and held candidates, with separate reflected searches. Raw nearest RGB often favors flat backgrounds. Four disjoint 527-image training banks reproduce the held class counts for an equal-size comparison. Confidence intervals on generated changes resample all categories sharing a seed.
4. `copies.py` searches centered, contrast-normalized RGB correlation over the original, center crop and four corner crops, with reflections. It reports similarities relative to the empirical 99th percentile of held-to-train matches and fixed thresholds. Exact and off-grid numerically perturbed train controls measure retrieval sensitivity. This finite search cannot rule out transformed memorization, patch reuse or copies outside its field of view.

## Replication

On Windows from this source directory, select the existing Python 3.11 installation with Torch 2.4.0+cu124 and NumPy 1.26.4. Node.js with `node:zlib` CRC32 is needed for the comparison sheets. No download or package installation is required.

```powershell
$py = Join-Path $HOME 'AppData/Local/Programs/Python/Python311/python.exe'
$env:PYTHONPATH = (Resolve-Path '../../../gpu-packages').Path
$env:PYTHONDONTWRITEBYTECODE = '1'
$root = 'E:/Glyphs/Neuron-Research/petals'
$env:TEMP = "$root/tmp"
$env:TMP = $env:TEMP
$env:CUDA_CACHE_PATH = "$root/cuda"
$env:TORCH_HOME = "$root/torch"
node verify.mjs
& $py -B tests.py
& $py -B check.py
& $py -B check.py --gpu
& $py -B audit.py
```

The final command validates the private research bundle, including the full archive, input pixels, EMA equality across three checkpoint containers, board credit references and artifact digests. `node verify.mjs` checks only the standalone source package.

For a new replication use an isolated research volume with the same paths, the prepared source files and a fresh empty petals directory containing `tmp`. Keep the frozen evidence intact. Run `train.py` once. From a second shell call `audit.py --plan` during training, before it finishes, to bind evaluation code and settings. After the fit freezes, run `proof.py --all`, `gallery.py --all`, `postfit_compat.py`, `review.py`, and `audit.py --seal` in that order with the same Python command. Then run `report.py` to assemble the local HTML from the verified artifacts. The report has no executable script or network dependencies. It is separate from the locked metrics code. The protocol digest includes the lock time and will differ between runs. The local fit command refuses to overwrite existing teacher weights.

## Private outputs

| File under the petals directory | Contents |
|---|---|
| `report.html` | Private final comparison with evidence links and photo credits |
| `training.html` | Earlier sample-only preview, rebuilt by `report.py --draft` |
| `evolution.png` | Same class, seed and guidance as training progresses |
| `four-*.png` and `panel-*.png` | Four exploration seeds or a two-seed guidance comparison |
| `trajectory.png` | Clean estimates within a single 40-step reverse trajectory |
| `free-0.png`, `free-1.png`, `free-2.png` | First six fresh seeds per class at guidance 1.0, 1.7 and 2.5 |
| `real-vs-synthetic.png` | Real photographs selected by hash and synthetic images from the first fresh seed |
| `nearest-samples.png`, `nearest-aligned.png`, `closest-rgb.png` | Reference and suspected similarity cases, with adjacent credit files |
| `postfit.json`, `review.json`, `search.json` | Per-test metrics and calibration |
| `sample-neighbors.json`, `held-neighbors.json` | Per-example nearest source row IDs |
| `evidence.json` | File digests and provenance checks |
