# Sky · Neighboring priors in a two-level font

[Open the browser proof](comparison.png). Left to right, the three columns show Sky-v, the new conditional mode and the new sample. Each row contains one text string repeated unchanged. The experiment predicts backgrounds at 192 × 128. A caption such as “flying by the cherry pond at sunset” selects an environment, lighting and a camera family. No actor appears in this background study.

**For sharper joins and smaller files, use the edge mode.** It recovers more held detail and takes 14.22 MB. The edge sample gives additional texture and local variation at 23.05 MB. It sometimes adds visible stray marks, including a dark mark on the sun in the first row. Both trade slightly slower shaping for fewer passes and a smaller TTF. The source is still blocky, and the full image remains highly dependent on the coarse generator.

## Reproduce the native fonts

From this folder run the following with Node and Python 3.11+. The first command needs only the Python standard library and the shared compiler modules. The second also uses NumPy, uharfbuzz and fontTools.

    python -B rebuild.py
    python -B smoke.py

The first command decompresses the 1,294,708-byte learned program, checks each piece, and regenerates both visible fonts, their metadata and two diagnostic faces per model under **out/rebuild**. It verifies all eight digests. The second shapes 768 caption/tape combinations per font at the default axis and compares both complete output color streams with the numerical references. The build does not need the corpus, fit checkpoints, a GPU, or a browser.

The two directories are **lookMode** and **look**. Each contains **Sky.ttf**, **Sky.json**, **Parents.ttf** and **Children.ttf**. The diagnostic fonts expose intermediate IDs. The core dependencies outside this directory are listed in **compiler.txt**, relative to the shared press tree. Keep those modules in place. **include.txt** is the strict source list for this directory. It excludes generated fonts, profiles, working arrays and temporary pages.

## What executes in the shaper

There are 96 accepted prompts and eight fixed layout guides per prompt. The string contains the prompt, a bar, one layout digit, 1,920 pairs of entropy symbols and a period. The guide digit is taken modulo eight. Each pair selects one of eight release times and one of 16 midpoint quantiles. The text carries no coordinates, colors or predicted labels. The PLAY variation axis selects stages 0 through 16.

1. Keep the entire Sky-v coarse process, including its learned variational teacher distilled into the 768 guides and the native masked categorical sampler. It emits 384 parent codes at 24 × 16. The compressed 4,096-code parent alphabet and 12,288-code child alphabet stay fixed.
2. Every generated parent yields four child experts from the original learned expansion. Each of the 1,536 sites already has a distribution before any child is visible. Estimate the expected touching colors on each side from the training counts of up to 32 supported codes per expert. Cluster each side into 24 groups and merge them to four using conditional information about the neighboring target rank. Reserve a fifth value for the missing neighbor. For each axis learn nine groups for the 25 possible side pairs. This yields 81 joint contexts.
3. Fit smoothed conditional histograms on training data. The two axes back off through their product divided by the marginal. Choose pseudocounts on 1,584 internal rows and refit on all 15,840 training rows. The directional model chooses 64 for the axes and 256 for the joint. Dictionaries and candidate lists also see all training rows. Internal tuning values are diagnostic only.
4. At runtime the glyph order is one row wall followed by 48 expert and tape pairs. Reverse-chain GSUB lookups read adjoining experts at offsets −3, +1, −98 and +96. Horizontal and vertical pair reductions preserve the release bin and, in the stochastic version, the quantile. No intermediate image, external script or graphics API enters this computation.
5. The mode takes the highest-probability supported label. The sampled version uses the learned conditional distribution at temperature 0.42. Each child decision depends on the generated parent neighborhood and its own tape. The child stage reveals a **static conditional decoder** over eight bins. It does not iterate on previously sampled child labels. The first eight stages still run the original parent reverse process. A learned 4 × 4 palette decoder, GPOS and COLR render the result. All three displayed models use the same median preview through PLAY 8.

An early diagnostic incorrectly reused a dispatch lookup before its active glyphs existed. A later display lookup concealed the bug in screenshots. The diagnostic trace exposed it, and the final program uses one ordered dispatch per release. The hashes in **program.json** refer only to the corrected program.

## Measurements

Each TTF is under 32,000,000 bytes. The three measurements use the same 96 prompts, the same eight selectors and the same tape bytes. Timings are median / 95th percentile of 288 interleaved HarfBuzz 15.0.0 shapes per font at PLAY 16 on the study machine. They exclude tape construction, font loading, rasterization and checks. Wider reverse lookups take more work even though the pass count decreased.

| Measure | Sky-v | Edge mode | Edge sample |
|---|---:|---:|---:|
| TTF bytes | 23,550,460 | 14,219,868 | 23,051,312 |
| Checked WOFF2 bytes | 1,319,980 | 968,412 | 1,466,696 |
| Glyphs | 34,567 | 34,400 | 51,335 |
| Default passes | 144 | 119 | 119 |
| HarfBuzz ms | 10.25 / 13.64 | 12.96 / 16.73 | 13.43 / 17.81 |
| Pixels changed since stage 8 | 1.22% | 1.88% | 2.54% |
| Edge rate | 9.91% | 9.87% | 10.02% |
| Extra edge rate at 8 px vs intervening 4 px joins | 14.53 pp | 13.15 pp | 12.71 pp |
| Same two inks continuing across 8 px joins | 28.14% | 29.66% | 29.16% |
| Same two inks continuing across 4 px joins | 61.44% | 60.73% | 57.94% |
| Strict isolated speckles per image | 0.745 | 0.773 | 1.065 |

The gap metric subtracts the edge rate on odd multiples of four from that on multiples of eight. The original held artwork itself shows 12.83 and 11.85 pp of excess at these two phases relative to cell interiors, so the corresponding source gap is 0.98 pp. A lower gap can also reflect redistribution of edges or excessive smoothing. The inks and speckle measures expose these tradeoffs. Each strict speckle differs from four identical axial neighbors. The disk test in the reports is a color localization proxy at the known sun or moon anchor. It is not a semantic judge. No row above has a paired source image.

### Held reconstruction as a separate diagnostic

For the following experiment only, the 1,440 held rows first pass through the fixed 24 × 16 encoder. Every decoder receives the same encoded parent. This tests what the bottleneck preserves. It is not prompt-only generation. F1 here compares actual edge coordinates, averaged by frame. Cross-entropy uses nats and only supported target tokens, which cover 89.63% of fine sites. Where a model reads sampled child neighbors, the likelihood test uses earlier true neighbors. The reconstruction test always uses the model's own draws.

| Child control | Conditional loss | Correct pixels | Edge F1 |
|---|---:|---:|---:|
| Original masked preview | — | 88.71% | 66.07% |
| Independent empirical mode | 1.151 | 88.76% | 66.13% |
| Independent sampling | 1.151 | 88.50% | 65.58% |
| Native brightness sampling | 1.136 | 88.50% | 65.63% |
| Matched brightness histogram | 1.097 | 88.49% | 65.69% |
| Directional histogram with hidden neighbors masked | 1.028 | 88.35% | 65.54% |
| Neighboring prior brightness mode | 1.040 | 88.93% | 66.91% |
| Neighboring prior edge mode | 0.947 | 89.18% | 67.78% |
| Neighboring prior edge sampling | 0.947 | 88.80% | 67.00% |
| Hybrid mode with exposed neighbors replacing forecasts | 0.922 | 89.04% | 67.41% |
| True encoded fine labels | — | 98.60% | 94.00% |

The hybrid has the best teacher-forced score yet trails the static mode on reconstruction. More conditioning can look strong when true neighbors are available but weaken when the model must use its own samples. The true fine labels row shows the codebook reconstruction ceiling and is never used by the native models. Only Sky-v and the two neighboring prior edge variants shown in the first table were compiled for this experiment. Other variants are numerical controls.

### Negative results and diversity

- Conditional log loss with known geometry falls from 2.211 to 2.076 nats on the original Sky parent with directional evidence. On Sky-v matched to its public guide slots, 2.533 falls only to 2.506 and just 54.95% of held parent targets are supported. Nearest public slots are paired by caption and five geometry controls, with no held-image style encoder. A separate original Sky diagnostic uses additional held geometry and pose labels. None of these label-based diagnostics enters the free generation panel.
- The 768-row sweep compares unconditional mode, independent draws, an empty-neighbor neural control, conditional modes, the trained networks, matched brightness histograms and learned edges under the same reveal orders. Raising both edge temperatures to 0.8 increases the Sky-v strict speckle rate to 3.19. Doubling contextual evidence raises it to 2.27. A single 0.25 confidence-gated review improves coarse joins while losing some texture. The review is a synchronous decision on the completed latent grid, not another training step.
- The ten-draw study compares all 45 pairs for each of 16 flying skies. Selectors alone change 31.82% of Sky pixels and 40.08% on Sky-v. Only eight unique selectors exist, so two slots repeat. At a fixed selector, varying only parent noise changes 18.57% and 14.27%, respectively. Varying only child noise changes 1.09% and 1.56%, with largest connected changed regions averaging about 17 pixels. Directional histograms at both levels raise child-only variation to 1.95% and 2.64%. Such small local differences are not evidence of new subjects or gestures.
- All data is from the same authored scene family. Held transformations and seed diversity do not establish unseen-artist generalization. The improvements are modest and exploratory, and this study has no blinded perceptual test.

## Full experiment

The complete study requires the sibling Sky, Sky-v, sky8, Cast field, training and calibration artifacts specified by **core.py**, plus the sibling latent and latentcontext modules. Use a Python environment with NumPy, SciPy, PyTorch, fontTools, Brotli, uharfbuzz, Pillow and Playwright. The held geometry projection ran in a separate CUDA environment using 526 MB reserved. It can run on CPU. All other fitting and measurements here are CPU-only.

    python -B freeze.py
    python -B fit.py
    python -B tables.py
    python -B condition.py
    python -B calibration.py
    python -B panel.py
    python -B diversity.py
    python -B reconsider.py
    python -B reconstruct.py
    python -B prelook.py
    python -B anticipate.py
    python -B compile.py
    python -B native.py
    python -B bench.py
    python -B webfont.py
    python -B browser.py
    python -B rebuild.py --pack
    python -B smoke.py

The native validator checks all 768 finals per font, every intermediate frame on a rotating selector for each caption, plus 96 default-axis cases. It verifies 58,982,400 visible cells, 331,776 parent IDs and 2,359,296 child IDs per variant, including positions and the COLR palette. All matched. The webfont verifier compares each table byte-for-byte except the sfnt checksum and documented WOFF2 flag in the head table.

**out/comparison.html** embeds the three checked WOFF2 payloads and contains no scripts, canvas, external assets or pre-rendered frames. Chrome 159 and Firefox 162 both matched 294,912 center colors with scripts disabled. Neither showed errors above four RGB units on 1,723,617 uniform interior pixels at 3×. Chrome also matched 147,456 centers at PLAY 12 using direct TTF files. This does not certify other zoom factors or every browser implementation.

See **calibration.json**, **recovery.json**, **forecast-recovery.json**, the **panel**, **sweep**, **forecast** and **diversity** JSON pairs, **browser.json**, **bench.json** and the **native** reports for the measurements and hashes. The main paired intervals resample prompts after averaging their eight layout slots. Treat them as descriptive, given related prompts and exploratory sweeps.
