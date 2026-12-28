# Vista

Private offline training code for a small shared photographic diffusion teacher. It extends the 60,000-update Petals model with categories from the approved local Wikimedia Commons subset. It generates 96 × 64 RGB images from a category and seeded noise. It has no free-form text encoder or OpenType runtime. No reference images, filenames, cached crops or metadata are needed at generation time. A native font student would be a separate model requiring separate verification.

The source package contains no photos, labels from the private corpus, credentials, model weights, caches or released build artifacts. All research outputs live on the local E drive. Keep the experiment and visual comparisons private.

## Use as an offline teacher

Import this package with the parent diffusion directory on Python's module search path.

```python
import varvista as p

net = p.load()  # Trusted local EMA checkpoint, defaults to GPU
print(net.classes, net.null)
labels = list(net.classes)
seeds = [903] * len(labels)
samples = p.draw(net, labels, seeds, steps=40, cfg=1.7)
# uint8 NHWC, 64 rows and 96 columns
x = p.initial_noise(seeds, 'cuda')
v, clean, eps = p.estimate(net, x, 1., labels, cfg=1.7, clip=False)
```

Use the class names in the checkpoint or their zero-based indices. The unconditional index equals `len(net.classes)`. A conditional-to-unconditional interpolation factor of 1 gives the conditional prediction alone. Guidance higher than 1 strengthens the class direction and can exaggerate color or artifacts. Use `returned='rgb'` for an NCHW float tensor in the range −1 to 1. `initial=` can override the seeded starting state, and `callback(k, x, clean)` receives each current state and clipped clean estimate in descending step order. The initial random stream depends only on each seed. For batch comparisons use the same batch shapes, device and precision. The default generator uses autocast bfloat16 on CUDA and float32 on CPU. The trained model has category-only conditioning. Passing a view or setting to this model raises a clear error.

The sampler uses the cosine variance-preserving path. With `a = cos(pi t / 2)` and `s = sin(pi t / 2)`, the noisy state is `x = a * image + s * noise`, velocity is `v = a * noise - s * image`, and the estimates are `image = a * x - s * v` and `noise = s * x + a * v`. The U-Net folds every 2 × 2 RGB block into 12 channels by an invertible rearrangement. This teacher is an RGB-space diffusion baseline. It does not use a learned discrete latent bottleneck.

## Data and initialization

All paths below are relative to `E:/Glyphs/Neuron-Research`.

- `flowers` contains 3,125 train and 527 held photos split by owner in the original TensorFlow collection. The loader verifies the prior training split, index, license and digest. Rights and credits remain in the inherited `LICENSE.txt` and individual records.
- `petals/teacher.pt` is the original frozen teacher. Its SHA256 is `193a75f9f756da04ef0a3fa07737c8fa03e8f026d113d27400f22ce105f47952`. It stays read-only. The original class embeddings transfer by name, the null embedding moves to the end, and new rows start from a reproducible distribution based on the original rows.
- `pd12/ready` supplies the independently prepared photographic subset. Its PD12M records identify Wikimedia Commons as the source and mark the images CC0. Source details and caveats remain in `CREDITS.txt`, `rows.json`, `index.json` and `audit.json`. This split is known-author, session and similarity grouped. Some photographer IDs are missing, so the grouping cannot guarantee that all photographers are disjoint. Source selection used semantic screening. Labels can still be noisy. The label `panda`, when present, means red panda.
- `vista` contains all new logs, fixed-seed panels, generated samples, checkpoints, comparison sheets and local attribution records. The derived sheets use averages of 2 × 2 cells from the prepared 192 × 128 sources and integer enlargement. Every sheet with a real image has an adjacent credits record.

Each dataset must have unique training hashes, disjoint groups and disjoint train/test RGB hashes. No exact source pixel hash can appear across datasets. The loader validates only training pixels before the final checkpoint is frozen. The earlier category transfer check compared five original classes and the null label under both appended and reversed class orders. Three disposable training batches used flower training records exclusively.

## Training protocol

Each update uses 56 photographs. The default fit targets 56,000 optimizer updates with a 2,310-second cap, including interim sampling. Original flower photos occupy 25–35% of each batch, sampled uniformly by image. The conditional loss on those slots is a 60/40 mixture of the true velocity target and the previous teacher. The null branch can adapt to the broader data. Fourteen percent of labels are dropped. Noise times are stratified and shuffled across the two sources.

For each new category, a source group initially receives up to four image-equivalents of mass. We cap each photo at three times its within-category uniform probability and redistribute the excess proportionally. For a class with capped support `m`, the category weight relative to a well-supported category is `clip(sqrt(m / 128), .20, 1)`. This policy reduces oversampling of very small classes and singletons. It still allows one large source group to dominate when the class has few independent groups. The training manifest records group counts, mass before and after capping and scheduled exposures. Counts describe the complete schedule even if the time cap stops the fit early.

Optimization uses AdamW, cosine decay from 0.00014 after a short warm-up, a 3× learning-rate factor on label embeddings, gradient clipping and EMA. The trainer checks the original checkpoint digest at initialization and completion and refuses to overwrite a frozen model.

## Reproduce locally

The measured environment uses Python 3.11, NumPy 1.26, PyTorch 2.4 with CUDA 12.4 and Node.js with built-in zlib CRC support. Set the absolute path to the local GPU packages on `PYTHONPATH`. Create the private E-drive output and its `tmp` subdirectory on a fresh working drive. Point `TEMP`, `TMP`, `CUDA_CACHE_PATH`, `TORCH_HOME`, `TORCHINDUCTOR_CACHE_DIR`, `TRITON_CACHE_DIR` and `PYTHONPYCACHEPREFIX` inside that directory. Use one CPU thread for OpenBLAS, MKL and OpenMP. Run from the source directory with bytecode disabled. A separate fresh output location is required to reproduce a frozen fit. Never replace the verified archive.

```text
node verify.mjs
python -B checks.py
python -B train.py --smoke
python -B train.py --fit
```

Once the training manifest is written and a progress event is logged, run the following in a second terminal. The probe trains on CPU only using a fixed step budget. The protocol file locks the comparison methods before accessing held images.

```text
python -B audit.py --plan
python -B probe.py --train
```

Use `python -B train.py --resume` after an interruption with the same code, configuration and data. The resume checkpoint retains network weights, optimizer state, EMA and CUDA generator state. Timing and hardware can affect exact reproducibility. For the latest repeated-noise preview use `python -B proof.py` and `python -B report.py --draft`. Optionally run `python -B progress.py` to summarize fixed-seed differences and exploratory scores once the independent classifier has finished training. That script never reads held pixels. The viewer opens locally without any network activity. The review of interim panels is exploratory. The protocol evaluates only the last frozen checkpoint.

After both fits complete, run the following once.

```text
python -B proof.py all
python -B postfit.py
python -B probe.py --score
python -B gallery.py
python -B report.py
python -B audit.py
```

## Interpretation

The primary free-sampling comparison uses guidance 1.7 with controls at 1.0 and 2.5. It draws 32 common seeds per category at 40 steps, separate from the interim 32-step preview seeds. The original flower samples use the same labels, seeds and guidance values. Velocity errors compare all held photos with class-matched training peers under identical perturbations, swapped-label and null controls. Confidence intervals for held errors resample source groups and those for free-sample classifier agreement resample seeds. A difference on real denoising alone cannot establish free-generation quality.

The fixed nearest-neighbor probes measure resemblance in color and grayscale gradients. A separate, randomly initialized CPU classifier learns the training labels from 48 × 32 inputs. The normal, grayscale and tile-shuffled checks flag visual shortcuts. Calibration on held photos is essential. Neither probe establishes anatomical correctness, open vocabulary or compositional generation. A real-photo class can still contain irrelevant or misleading examples.

The comparison checks nearest training and held images at 24 × 16 and 96 × 64, including mirrored queries. The separate centered correlation search evaluates 12 source crop and reflection variants and reports natural held-to-train and positive controls. Close matches need individual inspection. An absence of exact matches does not rule out memorization.

The final private report is `E:/Glyphs/Neuron-Research/vista/report.html`. The artifact digest record is `evidence.json` in that folder. Keep the source-only allowlist separate from all data and artifacts.

## Follow-up

[Matched category follow-up](FOCUS.md) documents the two experimental continuations from the frozen Vista checkpoint, their sampling controls, and the limitations of the repeated holdout.

## Recorded run

Vista reached 56,000 updates in 2,178.69 seconds on the shared RTX 4090. The 7,324,876-parameter teacher checkpoint SHA256 is `208a5a7f989d38c2b807eb0eda194857809ed14533bd8a793ae8d636e9d552c3`. The main split contains 7,389 training photos and 1,212 held photos across the 19 labels. The training loader used 15 flower slots and 41 Commons slots in each batch. The local report verified 47 links. The evidence manifest verified 193 files, with SHA256 `52d374952fc8804990dc0c05d4b91d1a15a80806d93b8764493a0c7a5fbb473c`.

| Check | Observed |
| --- | --- |
| 685 held Commons photos, mean velocity error | Correct 0.081226, paired training peers 0.080974 |
| Held Commons wrong label minus correct | +0.001920, approximate 95% interval 0.001739 to 0.002129 |
| Held Commons unconditional minus correct | +0.000521, interval 0.000401 to 0.000661 |
| 527 held flower photos | Vista 0.108100, Petals 0.108843 |
| 19-label CPU probe on real held images | 56.33% RGB, 43.60% grayscale, 25.11% shuffled, class-balanced |
| Same probe on generated samples at guidance 1.7 | 83.88% RGB, 72.04% grayscale, 35.69% shuffled |
| Exact training RGB matches among 1,824 distinct generated images | Zero, minimum native RMSE 20.66 on a 0–255 scale |
| 12-view normalized crop and reflection search | 13 generated examples above the 0.95428 held 99th percentile, six mountains and seven sunsets |
| Search controls | Recovered 180 of 180 exact synthetic copies and 171 of 180 approximate copies |

The CPU probe overstates recognition for several classes. For example, its car agreement increases from 19 of 32 to 23 of 32 after tile shuffling. On the seven held pandas, correct conditioning raises mean velocity error by 0.001731 relative to the unconditional label. Those seven photos represent five held groups, while the 103 training photos form one connected group. The red panda results do not support a strong claim of transfer to new sources. Original flower skill and several landscape types are more convincing than dog, cat and bird anatomy on the unselected output sheets.
