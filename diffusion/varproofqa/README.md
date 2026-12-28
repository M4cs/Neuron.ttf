# How much of the picture does the tape decide?

**Recommended claim.** The font uses a learned, eight-stage masked sampler to turn strongly specified spatial conditions into a pixel image. The text and a selector choose the scene and pose. The remaining characters control when tiles appear and which local alternatives are sampled. The sampler changes details such as water reflections, building edges and cloud texture. The evidence here supports very limited sampling of overall layout.

![Selector and tape controls](selector-vs-tape.png)

## Results

The newer Varstudent model and its Varbeasts baseline share exactly the same foreground fields, backgrounds, mixed routing and 4×4 decoder. The SHA-256 checks in their manifests cover all these arrays. The two sets of transition tables produce different pixels on 3.07% of matched natural cases' pixel positions, or 2.91% with selector 0. Difference alone says nothing about quality.

Each entry below is an equally weighted mean across six prompts. Natural, fixed and selector-only variation average all 120 distinct pairs among the sixteen outputs for each prompt. Differences between methods use the same tape in each pair.

| Metric | Varbeasts | Varstudent |
|---|---:|---:|
| Changed pixels with normal seeds | 38.26% | 38.21% |
| Changed pixels varying only selector, tape 0 | 35.58% | 35.52% |
| Changed pixels varying only tape, selector 0 | 6.06% | 6.00% |
| Changed latent tiles varying only tape | 19.04% | 19.08% |
| Changed pixels varying only reveal order, selector 0 | 2.35% | 2.35% |
| Changed pixels varying only local draws, selector 0 | 5.72% | 5.67% |
| Full vs empirical prior mode, selector 0 | 4.65% | 4.61% |
| Full vs learned missing-neighbor mode, selector 0 | 4.66% | 4.62% |
| Full vs learned missing-neighbor sample, selector 0 | 1.96% | 2.01% |
| Full vs independent empirical sample, selector 0 | 2.09% | 2.16% |
| Coarse blocks with strong change, normal seeds | 29.20% | 29.17% |
| Coarse blocks with strong change, selector 0 | 0.96% | 0.92% |

The fixed-selector Varstudent outputs all have distinct final pixel hashes within each prompt. Most variation is local. Exact labels change on 3.16% of pixels inside fully opaque foreground tiles and 7.10% in world-only tiles, using the original condition categories. Those categories are a proxy for source position. They are not sampled segmentation labels.

| Varstudent case | Distinct control fields | Natural pixel change | Fixed pixel change | Full vs no neighbor | Selector share of coarse variation |
|---|---:|---:|---:|---:|---:|
| Pelican cycling | 12 | 43.28% | 2.95% | 1.09% | 99.23% |
| Robot riding | 16 | 46.63% | 6.71% | 1.84% | 97.62% |
| Fox fishing | 16 | 42.76% | 12.00% | 4.01% | 93.50% |
| Owl driving | 16 | 32.92% | 8.18% | 3.04% | 95.52% |
| Raccoon running | 12 | 42.91% | 2.35% | 0.82% | 99.11% |
| Spaceship approaching a planet | 2 | 20.73% | 3.84% | 1.29% | 94.61% |

The pelican example uses six actor controls and two world fields. The spaceship example keeps one actor field and has only two world fields. The fixed-selector fox draws change the most pixels, with many of them in water and building textures. The native pelican lacks some fine wheel spokes, and its head and eye shapes remain blocky. Repeated samples do not solve these issues.

## How much branching is possible?

For each visited combination of spatial condition and already revealed neighbors, we count unique outcomes over all eight quantized draws. On selector 0, **63.74% of observed Varstudent sites** produce just one output code at the current neighbor state. Varbeasts has 64.54%. The most likely tile receives an average 86.74% of the mass in Varstudent. The average entropy is 0.458 bits per visited site under a uniform local draw. These are local distributions. A different tape can still change neighbors or timing, and these entropies do not measure the number of independently addressable finished pictures.

Substituting the all-neighbors-missing transition changes the available draw table for 20.02% of Varstudent visits with selector 0. Applying the very same random draw changes 6.09% of tile IDs, which changes 2.01% of final pixel labels. The partial overlap of dictionary entries accounts for much of that reduction.

## Controls and interpretation

- For each prompt, seeds 0 through 15 determine the ordinary selector and tape. Replace only the first character after the separator with A to obtain the selector-0 trials. Each tape has 1,536 reveal-time and local-draw pairs. The font begins masked and reveals each site exactly once across eight stages. There is no repeated revision of visible tiles. The font uses a deterministic string. No external image generator runs during shaping.
- Test both native TTFs via HarfBuzz and the existing Sampler font interface. All nine PLAY positions from 0 to 8 match an independent NumPy implementation at every pixel in all 384 runs. This gives 3,456 matching frames including one repeated seed-0 run per prompt and model, or 3,348 unique input, font and PLAY combinations. The script checks glyph layout and uses the actual COLR layer geometry through the existing font checker. This is a shaping check, not a browser rasterization benchmark.
- All counterfactuals beyond the two native arms are numerical controls. Compare the most frequent tile in the stored training histogram with sampled results. Also evaluate the trained network with all four neighbors masked using the same quantile, its quantized mode, the learned context-aware greedy draw, and a draw from the independent empirical prior. The first support entry breaks modal ties. The all-masked condition removes visible-neighbor information while retaining the learned conditional residual. This differs from training a separate neighbor-free network.
- For a balanced sensitivity check, cross every selector with every tape numerically. This produces 256 combinations per prompt. Varying the tape over all selectors changes 6.53% of Varstudent pixels on average, compared with 6.00% at selector 0. Varying the selector over all tapes changes 35.54% on average. Controls such as varying only the quantile, varying only timing and varying only the selector are separate interventions whose effects need not add.
- Compute crossed variance separately on one-hot palette indices and on mean RGB in nonoverlapping 8×8 blocks. Subtract the per-position mean, measure the squared selector and tape marginal effects, and assign the remainder to their interaction. The selector accounts for 81.45% of Varstudent palette variation and 96.60% of its coarse RGB variation. The tape alone accounts for 8.51% and 1.58%, with another 10.04% and 1.82% in the interaction. Varbeasts selector shares are 81.18% and 96.54%. A strong block change is defined as a mean absolute RGB difference of at least 24 levels on 0–255 channels after averaging each 8×8 block. This threshold is a descriptive choice.
- With only the 24×16 block-mean colors of a sampled frame, nearest squared distance to the prompt's deterministic empirical modes identifies the correct control class for every crossed combination in both models. The reference set includes the corresponding class. This measures preservation of the selected appearance, including the background. It is neither held-out prompt evaluation nor a semantic pose detector.
- Six valid prompts and half of the 32 possible header values provide a limited sensitivity panel. Correlated samples use the same learned assets, finite vocabulary and authored control logic. Pixel differences and coarse color statistics do not prove novel anatomy, unseen-prompt generalization or improved quality. This test should not be presented as evidence of an unconstrained model inventing poses from noise.

## Reproduction

Use this directory beside latent/ in the existing diffusion workspace. The frozen model directories and their source plan files are inputs. Both TTFs, inference tables and training support histograms are local fixtures. No raw corpus export, browser, network access or GPU is needed. The scripts set one CPU thread for common BLAS backends. Tested with Python 3.13, NumPy 2.3.4, SciPy 1.16.3, Pillow 13.0.0, uharfbuzz 0.57.0 and fontTools 4.69.1. The first four commands regenerate results and the last validates them. Run the last command alone to verify an existing package against its input hashes.

```powershell
python -B native.py
python -B metrics.py
python -B branches.py
python -B sheet.py
python -B validate.py
```

The two font manifests store inputs and output digests for each run. stats.json holds the full numerical metrics, branching.json the actual visited-state diagnostics, paired.json the cross-font comparison, and comparison.csv a compact table. The local numbered NPZ files only cache scratch arrays. Include only the files listed in include.txt for the private research package.

