# The denser Neuron sampler

[Native changes](controls.png) · [Which pixels are fixed](reachability.png) · [Sampling alternatives](sensitivity.png) · [Comparable metrics](matched.csv)

The first character after the prompt separator selects an authored control combination. The remaining 12,288 letters provide a reveal time and quantile for each of 6,144 learned sites. A site samples a 2×2 tile when revealed. The next stages see the brightness classes of already revealed neighbors. Across the nine prompts and all 32 header values, **at least 86.92% of positions on average are fixed by the layout**, regardless of which legal local tape follows. Every tested prompt/header pair locks at least 74.95% to the displayed precision. The bound is conservative and specific to the frozen Varpantry weights, selector and quantization.

## Findings

| Varpantry prompt | Full seed changes | Only selector | Only local tape | Local tape vs per-site prior mode | Selector share of coarse variance |
|---|---:|---:|---:|---:|---:|
| Wizard eating a blackberry | 42.39% | 41.79% | 1.62% | 1.14% | 99.70% |
| Cat throwing a ball | 43.68% | 43.44% | 0.84% | 0.52% | 99.85% |
| Red panda holding a guitar | 44.53% | 44.25% | 0.79% | 0.50% | 99.87% |
| Earlier six prompts | 35.45% | 35.05% | 0.90% | 0.60% | 99.73% |
| Varstudent on those six | 38.21% | 35.52% | 6.00% | 4.61% | 96.60% |

Each variation statistic averages the 120 unordered pairs of 16 tapes or selectors. One-sided interventions keep the other factor at zero. The mode column compares each sample at selector zero to the most frequent training tile at each site. Variance uses every selector and tape pair in the 16×16 cross, with equally weighted prompts. Strong changes need at least 24 levels of mean absolute RGB change after averaging each 8×8 pixel block. Paths in `frozen.json` and the retained font manifests identify the fixed conditions. The original six-prompt results come from the earlier project measurements. Several model changes separate Varstudent and Varfine, so resolution alone cannot explain the difference.

With an independent 5 foreground × 2 background × 16 tape cross on the three handling cases, the main effects account for 45.52%, 52.39% and 0.070% of coarse RGB variance, respectively. Remaining interactions account for 2.01%. Foreground includes appearance and pose. A and F select identical fields for these cases. A to B changes foreground, A to K changes world. In the nine-case panel 25.3% of pairwise tape-only changed pixels are singletons by eight-connected components, 1.33% lie in clusters of 16 or more, and 94.8% of visited sites have just one available draw at their realized context. The additional object region scores use source stencil occupancy as a proxy. These statistics measure color changes and control preservation. They do not measure human recognition.

## Bounds

A visible site has two possible brightness classes and a hidden site has class zero. For each site, each possible later neighbor and each of the eight stages, enumerate the reachable class sets of the other neighbors. The future recipient must still be hidden. On the next stage, take the Cartesian product of allowed sets and include the hidden class independently in each direction. Start all hidden and allow all eight quantiles. This recurrence can overestimate reachability because two neighbors may require incompatible histories. If all permitted outputs still agree at a pixel, induction certifies that its final label is fixed. This assumes the exported finite transition law and correctly executed shaping for well-formed tapes. The empirical native comparisons spot-check that assumption.

To bound a block's mean RGB difference, project each tile's summed colors onto the four unique signed RGB directions up to sign. Sum each direction's independent maximum-minus-minimum over all 16 sites in a block, then take the largest and divide by 192. Witnessed changes never exceeded those bounds. With header A the guaranteed locked fraction averages 87.85%. Ordinary tapes witness 3.37% ever changing. Adding 64 deliberately extreme strings raises that to 6.57%. These strings combine eight image-independent periodic schedules with each constant quantile. The pictured stress case per prompt explicitly maximizes departure from the prior mode among those 64.

## Learned sampling controls

The independent NumPy implementation reproduces all 5,971,968 stored transition entries exactly, including inverse-CDF rounding at 40 fractional bits. Test alternatives on the nine prompts with selector 0 and tapes 0 to 15. Numerical alternatives are isolated from the font. Only shared-draw and timing schedules can run with the unchanged binary.

| Method | Changed pixels | Strong blocks | Newly isolated colors per image | Palette edge F1 vs mode |
|---|---:|---:|---:|---:|
| Current T 0.48, 8 quantiles | 0.96% | 0.0075% | 0.95 | 97.87% |
| 32 quantiles | 1.11% | 0.0065% | 1.20 | 97.62% |
| T 0.70 | 2.31% | 0.0051% | 2.37 | 95.23% |
| T 1.00 | 11.57% | 0.136% | 52.30 | 81.87% |
| Double visible-neighbor residual | 2.83% | 0.259% | 2.60 | 95.01% |
| Native shared quantile per 8×8 sites | 0.92% | 0.076% | 0.82 | 98.05% |

An isolated color here means a center label different from eight identical neighbors, at a position without such a singleton in the empirical mode. This is a rough artifact proxy. Edge F1 compares horizontal and vertical palette boundaries with the same mode, which is no ground truth. The two metrics cannot determine which sampling method looks better.

In the follow-up on fresh tapes 16 to 31 and headers A and L, double only the learned change from missing-neighbor to visible-neighbor logits. The resulting pairwise change is 3.01%, with 0.256% strong blocks and 2.36 new isolated colors per image. A further numerical test sorts quantile outcomes by weighted 2×2 luminance without changing each context's histogram. Share draws across shifted 8×8-site patches. This gives 3.20%, 0.677% and 2.40 respectively, about 2.6 of 384 coarse blocks. A stronger texture signal still leaves little room for new layouts. The new tapes reuse the same prompts and do not test unfamiliar artwork.

## Reproduction

From this directory inside the research checkout, use Python 3.13, NumPy 2.3.4, SciPy 1.16.3, Pillow 13.0.0, uharfbuzz 0.57.0 and fontTools 4.69.1. Source dependencies are listed in `dependencies.txt`. Local inputs include `../../latent/detail/{varfine,varpantry}`, with all exact filenames and digests in the two native receipts. A model-free check needs only the standard library and the listed package files.

```
python -B validate.py
python -B collect.py
python -B attribution.py
python -B layout.py
python -B sensitivity.py
python -B probe.py
python -B bounds.py
python -B extremes.py
python -B charts.py
python -B support_chart.py
python -B validate.py --models
```

Use `include.txt` for the small source and evidence package. The local `cache/` files are disposable. No training, remote services or browser are involved. The verified 564 native font/input/step combinations comprise 54 Varfine checks, 396 ordinary Varpantry checks, 40 grouped tapes, 16 follow-up checks, 18 isolated layout swaps and 40 support probes. The shared six cases give exact native parity on all 54 overlapping checks. All tested outputs matched independent numerical labels after glyph positioning and COLR decoding. Varpantry final median timing was 66.18 ms in HarfBuzz, 74.11 ms including glyph verification, about 3.02 ms through the numerical reference, and about 0.595 ms per batched numerical trial. Timings vary by machine and load. Charts use locally available fonts.
