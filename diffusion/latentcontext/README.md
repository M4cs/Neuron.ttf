# Learned directional context in OpenType

Each adjacent token contributes one of four learned classes for its touching edge. The two horizontal observations are compressed to nine codes and the two vertical observations to nine more. This keeps the final table at 81 contexts. With strong spatial guidance that model reduces excess patch seams from 14.64 to 13.53 percentage points relative to a matched binary baseline. Every one of the 48 caption groups improved on this measure. A second fit with 256 contexts yielded 13.41 points at twice the file size.

[Strong field, native browser renders](strong.png) · [Weak field, native browser renders](weak.png) · [Paired statistics](report.json)

## Model and controls

The [parent experiment](../latentablations/README.md) supplies exactly the same 8,201 training records, 3,319 held-out references, 847 prompts, per-prompt random inputs, 2,048-code decoder, fixed framing policies and temperature. Only caption attributes and entropy enter free generation. The 64-expert weak field reuses the same spatial coordinates as the 3,200-expert strong field.

1. For each direction, start with 24 weighted clusters of the two touching subcell embeddings from the frozen VQ centroids. Merge them to four by minimizing training loss of information about the target token rank given its distribution ID. Learn the dictionary from training records once and share it across fields.
2. Treat masked neighbors and missing borders as category zero. For each axis, analytically average the joint observations over the eight-bin disclosure schedule. Agglomerate the 25 possible pairs to nine or sixteen codes with the same information objective. Preserve the all-missing code. These are finite supervised groupings. The spatial radius remains one token.
3. Fit the neighbor-conditioned residual network on each field with 10,000 updates at batch 4,096. The Binary 81 control uses the original brightness bit plus absence, passing all nine raw combinations on each axis through the same architecture as Edges 81. The two models have the same parameter count, optimizer, initial weights, training examples and masks. Edges 256 gets 16 codes per axis and a wider input. No held-out target contributes to model fitting or dictionary selection.
4. Compile actual GSUB reverse-chain substitutions for neighbor observations, two single-substitution pair reductions per bin and a field-dependent quantile lookup. All simultaneous sites observe the same previously visible sites. Reuse each weak table by redirecting dispatch to one of 64 children. The existing COLR and GPOS code draws the original 2 × 2 learned tokens. These experiments leave the original compiler and font unchanged.

## Results

Teacher and own-context columns are quantized negative log scores in nats after the same diagnostic 1% uniform floor. Teacher sees earlier true neighbors. Own context uses only earlier generated neighbors, fixed before scoring. The latter measures agreement with a single reference's exact patch in a different plausible sample, so it can penalize a coherent but different pose. Actual off-support probabilities are zero in the font. [Detailed scores](report.json)

| Field | Contexts | Teacher | Own context | Excess seam rate | Five-label probe | RGB MAE | Edge F1 |
|---|---|---:|---:|---:|---:|---:|---:|
| Strong | Binary 81 | 8.6432 | 8.7824 | 14.64% | 96.72% | 53.40 | .3454 |
| Strong | Edges 81 | 8.5419 | 8.8558 | 13.53% | 97.71% | 53.54 | .3434 |
| Strong | Edges 256 | 8.5301 | 8.8502 | 13.41% | 96.45% | 53.51 | .3431 |
| Weak | Binary 81 | 8.6054 | 8.8367 | 24.02% | 80.02% | 54.23 | .3331 |
| Weak | Edges 81 | 8.3760 | 8.9245 | 22.00% | 86.44% | 54.57 | .3314 |
| Weak | Edges 256 | 8.3460 | 8.9357 | 21.33% | 83.46% | 54.56 | .3310 |

The 81-context directional variant improves the joint probe rate most under weak conditioning. Its 95% paired group bootstrap interval for change is +1.69 to +10.81 points. The strong variant's interval spans zero. The probe is an offline classifier trained on the same synthetic corpus, with 88.01% joint accuracy on original held-out targets. These values are consistency diagnostics. No human preference test was conducted. Exact edge F1, block SSIM and reference color error all move slightly against the directional variants. Original art has only 0.20 points of seam excess. Generated images still show substantial block artifacts.

The ten-seed controlled panel gives 17.03% predicted silhouette disagreement for strong Edges 81 when the selector varies alone, compared with 5.97% with local noise alone and 4.90% with reveal order alone. The matching binary control is 17.13%, 5.68% and 3.68%. Greater local sensitivity did little for high-level compositional diversity. See each model's metrics JSON for split, diversity and native verification details.

## Runtime and verification

| Field | Contexts | Font size in decimal MB | Median shaping ms | p95 ms |
|---|---|---:|---:|---:|
| Strong | Binary 81 | 34.68 | 6.94 | 8.71 |
| Strong | Edges 81 | 34.90 | 9.14 | 10.92 |
| Strong | Edges 256 | 70.97 | 9.42 | 11.85 |
| Weak | Binary 81 | 18.41 | 6.76 | 8.35 |
| Weak | Edges 81 | 18.62 | 8.91 | 11.32 |
| Weak | Edges 256 | 19.57 | 9.12 | 11.67 |

[Interleaved timings](benchmark.json) used 200 shared strings per preloaded font after eight warm-ups. Model order was shuffled per string. Only HarfBuzz shaping is timed. The original full model ran at 6.65 ms and the original independent sampler at 3.93 ms in this benchmark. Individual training-time measurements can vary with host load.

[Independent NumPy enumeration](audit.json) matched 43,659,264 quantile decisions. HarfBuzz matched 7,805,952 final token IDs across all method-caption pairs, plus 270 trace frames with glyph positions and colors and 360 extra final diversity frames. [Offline Chrome](browser.json) rendered the six fonts with scripts disabled and all 147,456 sampled cell centers were exact.

## Reproduce

Run the [sibling ablation instructions](../latentablations/README.md) first, including the native build. From this directory use the following steps with the included checkpoints.

~~~sh
python -B run.py
python -B audit.py
python -B report.py
python -B benchmark.py
python -B browser.py
~~~

To refit in an isolated copy, run these commands before the measurements. They replace this study's own dictionary and network checkpoints.

~~~sh
python -B dictionary.py
python -B pairfit.py
~~~

The [private source subset](include.txt) excludes generated fonts and intermediate data in out.
