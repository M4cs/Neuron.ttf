# What the reverse process adds at 96 × 64

The current eight-bin reverse model changes 6.47% of final pixels relative to independently drawing from the same learned local histograms. It reduces patch seams and makes a small improvement to conditional prediction. The spatial field already carries most of the recognizable layout. The 32-bin refit costs about twice as much shaping time in this run and does little for free-running quality.

[Blinded comparison](blind.png) · [Answer key](answer.json) · [Matched 8 and 32 bins](steps.png)

Both sheets' source models are actual OpenType fonts. The two PNGs show six distinct controls. Chrome 159 rendered raw strings with scripts disabled, offline. All 147,456 sampled cell centers matched the corresponding HarfBuzz colors. No human preference study has been run.

## Experiment

One locked Four Shores split has 8,201 training and 3,319 held-out scenes across 48 actor, action and setting groups. The latter contain 2,160 held-out designs, 576 unseen combinations of actor, action and place, 144 with both restrictions, and 439 additional purple flying foxes. No purple flying fox appears in training. The actor, action, color, setting and lighting labels are the only input to caption construction. Each of 847 distinct prompts gets a seeded entropy tape shared across all methods. No held-out pixels, design IDs, poses, masks, framing, corpus seeds or landmarks enter generation.

The latent grid has 48 × 32 categorical sites, 2,048 codes, and a learned 2 × 2 palette decoder. The strong field chooses among 3,200 distributions. The weak field re-clusters their 64-dimensional training Hellinger centers into 64 weighted groups, refits the top 32 candidates from training assignments, and retrains the reverse model. It preserves the positions and full spatial sampling rate. The test weakens distribution identity and can increase support for mismatched poses. It is not a test of removing geometry. Both fields pass through the same native prompt parser, selector, mixture tables and decoder.

- Mode gives the highest-count token at each site, with ties resolved by token ID.
- Independent draws from the per-expert multinomial maximum-likelihood estimate. Because the reveal hazard is label independent, this is the fitted, neighbor-free reverse solution on that support.
- Masked runs the trained neural residual with all neighbor slots absent. It tests whether learned bias alone explains the effect.
- Full runs the original conditional reverse decisions. Earlier neighbor states are visible through one brightness bit plus an absent symbol. Each site is drawn once.
- CPU8 and CPU32 use matched training seeds, 10,000 updates, 4,096 examples per update, identical architecture, different mask bin counts. The two crossed schedules isolate refitting from just varying when the same tape symbols become visible.

All trained controls and the original use the same 0.45 sampling temperature and 32 midpoint quantiles. All 12 models ran as native GSUB, GPOS and COLR. HarfBuzz matched 15,611,904 final token IDs over 847 captions each. Five featured prompts per model also matched all 780 intermediate and final frames including positions and colors. An additional 60 fixed-camera diversity texts per method passed final color checks. Median shape time per final string was 3.67 ms for independent (18.05 MB), 6.92 ms for full (34.64 MB), 6.04 ms for CPU8 (34.64 MB), and 12.46 ms for CPU32 (36.58 MB). Times exclude loading and drawing. Local load and order varied during the run.

## Conditional scores

Each held-out latent target is scored once after masking same-time and future neighbors. Earlier true neighboring codes are visible in this diagnostic only. The spatial field and tape still come from the caption. This measures a teacher-forced denoising step. It cannot establish what the free sampler learns about the appearance of an unseen design. [Full results](conditional.json)

| Field and sampler | Nats on retained targets at temperature 1 | Quantized target coverage | Quantized nats with floor |
|---|---:|---:|---:|
| Strong independent | 2.18533 | 30.11% | 8.71388 |
| Strong masked | 2.18865 | 30.07% | 8.71763 |
| Strong full | 2.12568 | 30.56% | 8.64728 |
| Weak independent | 2.22634 | 29.38% | 8.78407 |
| Weak masked | 2.22905 | 29.36% | 8.78441 |
| Weak full | 2.08945 | 30.97% | 8.60498 |
| CPU8 | 2.12227 | 30.60% | 8.64307 |
| CPU8 with 32 bins | 2.11631 | 30.65% | 8.63698 |
| CPU32 with 8 bins | 2.12150 | 30.60% | 8.64296 |
| CPU32 | 2.11537 | 30.65% | 8.63618 |

The strong top 32 contain 92.04% of training mass and 46.88% of the exact held-out targets paired with randomly selected prompt-only poses. Weak coverage is 81.75% and 47.85%. The retained subsets differ, so comparisons of retained loss only make sense within a field. An unsupported event has probability zero and unsmoothed loss over the whole set is infinite. The all-site diagnostic uses 99% model mass plus 1% uniform over 2,048 codes solely for scoring. Quantized loss improves in all 48 groups for full vs independent, a mean change of −0.06660 nats per site, with 95% cluster bootstrap interval [−0.06999, −0.06338]. Resampling uses 4,000 draws at the actor/action/setting level. These are descriptive uncertainties on a single frozen split and tape panel.

## Free generation

Every generated scene is compared with every held-out scene sharing its five caption attributes. The statistics below weight each reference once. This avoids choosing a favorable target and still penalizes different valid poses or framing. An offline image-only convolutional probe was fitted to the same training partition. Its joint top-1 rate on the original held-out art was 88.01%. Higher scores on generated examples may simply indicate closer resemblance to familiar training styles. The probe supplies no input to the font. [All metrics and paired intervals](quality.json)

| Variant | Joint five-label probe | Edge F1 | Luma SSIM, 8 × 8 windows | RGB MAE | Isolated pixels |
|---|---:|---:|---:|---:|---:|
| Mode | 95.36% | .3132 | .1195 | 52.72 | 9.53 |
| Independent | 96.66% | .3467 | .1141 | 53.53 | 13.83 |
| Masked | 96.50% | .3464 | .1142 | 53.51 | 13.62 |
| Full | 96.66% | .3449 | .1152 | 53.40 | 13.60 |
| Weak independent | 90.27% | .3346 | .1100 | 54.53 | 7.24 |
| Weak full | 79.90% | .3333 | .1125 | 54.18 | 6.98 |
| CPU8 | 97.59% | .3451 | .1150 | 53.41 | 13.74 |
| CPU32 | 96.72% | .3451 | .1150 | 53.38 | 14.11 |

Excess edge rate on 2 × 2 patch boundaries falls from 15.73 to 14.59 percentage points with the strong reverse process in all 48 groups, versus 0.20 points in the originals. This is measurable but leaves a substantial seam problem. The weak teacher score improves while its joint probe rate drops. A good fit to visible true neighbors does not guarantee stability when a model must consume its own guesses. Exactly isolated pixels can be intentional highlights, including 36.30 per image in the original artwork. Edge F1 compares adjacent unequal palette indices at the same positions. Block SSIM uses non-overlapping 8 × 8 luma windows with population variances. Silhouettes are estimated from the probe's 48 × 32 visible person and equipment mask.

## What changes with ten seeds

The twelve featured prompts each use ten roots with fixed camera and sky. Every percentage below averages all 45 unordered pairs per prompt. A selector change varies learned scene control combinations. For local changes, the first tape digit is held fixed. Mask differences measure one minus intersection over union of two probe silhouettes. They include probe errors. [Every prompt](diversity.json)

| Varied input | Full pixel disagreement | Full silhouette disagreement | Independent pixel disagreement |
|---|---:|---:|---:|
| Selector and local draws | 24.99% | 18.29% | 24.60% |
| Selector alone | 12.96% | 17.22% | 12.76% |
| All local noise | 13.84% | 5.70% | 13.36% |
| Reveal order alone | 7.33% | 3.62% | 0% |
| Quantile alone | 13.16% | 5.21% | 13.36% |

Changing only the reveal schedule affects the full model, a direct check for active neighbor dependence. Most silhouette diversity comes from changing the scene controls. The interventions overlap and their percentages do not sum. Ten distinct rasters need not represent ten distinct designs.

## Reproduce

Use the parent checkout including the frozen designstudy source, the latent fit metadata, compiler modules and checkpoints. A local run used Python with NumPy 2.3.4, PyTorch 2.9.1 CPU, uharfbuzz 15.0.0 as the HarfBuzz engine, fontTools, Pillow, Playwright and installed Chrome. Start from this directory. On a clean checkout only, generate omitted parent caches with their own scripts.

~~~sh
node ../designstudy/reproduce.mjs
python -B ../latent/reproduce.py
~~~

The following steps write generated binaries and machine-specific HTML below the ignored out directory. Measurements and PNGs are written in this directory. The matching 5,097,984 held-out labels can also be re-encoded from the frozen centroids if codes.u16 is omitted. The CPU fallback matched every cached label here.

~~~sh
python -B conditional.py
python -B native.py --build
python -B quality.py
python -B diversity.py
python -B sheet.py
~~~

For a fresh training run use a separate copy before those steps. It overwrites the corresponding local checkpoints.

~~~sh
python -B train.py weak cpu8 cpu32
python -B probe.py
~~~

See [the compact file list](include.txt) for this experiment's private source subset. Omit the out directory and intermediate diagnostics.
