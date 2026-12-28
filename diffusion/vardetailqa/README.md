# Decoding Varplumes

The biggest opportunity for the next native model is a higher-resolution foreground code, including transparency. The near-perfect learned teacher reconstruction is an in-distribution control. This experiment does not establish transfer to unseen designs. No model or font was edited.

## Paired comparison

Every number is a percentage of visible reference pixels that match the exact palette index. Spoke and gap scores are measured separately. The reference includes 6,030 eye pixels from 48 cases and 9,732 spoke pixels from the 40 cycling cases. Accuracy is pooled over pixels. Comparing methods within a column controls for area.

| Readout | All | Eyes | Spokes | Gaps | Mixed tiles |
|---|---:|---:|---:|---:|---:|
| CPU teacher modes | 100.00* | 100.00 | 100.00 | 100.00 | 100.00* |
| Closest 4×4 code to source | 86.60 | 79.83 | 22.44 | 83.54 | 79.75 |
| Closest posterior mean to source, marginal mode | 84.22 | 76.14 | 23.16 | 80.19 | 77.14 |
| Closest posterior mean to source, sampled | 81.41 | 73.48 | 21.43 | 74.32 | 73.60 |
| Full teacher with Prism, sampled | 84.30 | 76.29 | 19.63 | 81.86 | 77.48 |
| Native TTF | 82.53 | 76.29 | 14.44 | 69.45 | 67.95 |
| Preserve existing mixed codes as alpha | 84.82 | 76.55 | 35.44 | 81.91 | 80.80 |
| 2×2 masked foreground over world | 89.94 | 98.08 | 95.61 | 84.82 | 91.32 |

*Overall teacher mode accuracy is 99.9978%, mixed 99.9971%. Only the native row was shaped from the font. Other rows are diagnostics. Cases, hashes and timing are in trials.json. See crops.png, summary.csv and measurements.json for controls, additional masks, 32 pelican seeds, 16 other cases, and a sensitivity panel with only one tape per distinct actor, character and world combination (34 cases). Pelican cycling has 18 such combinations. These are repeated observations with shared artwork.

## Implications and limits

- Bring the predicted foreground to 2×2, expanding one tile into four symbols only where warranted. The masked control uses 2,338 distinct quadrants extracted from the same 12,288-code book for opaque patches. For transparent patches, encode a 4-bit occupancy pattern and one modal ink color, at most 241 additional symbols including clear. This counterfactual assumes access to the teacher's predicted foreground during encoding. At test time the future font would need to infer these finer controls. The test does not show an existing 4×4 code can recover them. The idealized overlay preserves 95.57% of spokes with just the mixed tiles refined (17.82% of sites). Extend detail to all foreground sites (41.60%) to recover the eyes. Four subcodes per refined tile increase state and shaping costs.
- For an economical first experiment, retain the 1,650 mixed control IDs while replacing the fusion table with an aligned foreground layer. Their hard-alpha centroids produce 1,262 unique 4×4 patterns. Keep opaque conditions, substitute world conditions at mixed positions, and sample once. Overlay the saved mask using aligned COLR glyphs and GPOS. Thin marks remain fragmented in this variant. The current raw 999×1,650×2-byte fusion file costs 3,296,700 bytes. Actual compiled size and lookup limits require native validation.
- More elaborate fusion shows diminishing returns. With the same tape, using all 12,480 world centers and the existing mixed centers increases mixed accuracy to 72.11%. Reprojecting through Prism brings it to 73.03%. Supplying both uncompressed teacher layers at mixed positions reaches 77.48%. The difference includes lost actor compositing at partially transparent head boundaries, imperfect centroids and world pooling.
- The nearest 4×4 control maximizes the unweighted number of correct pixels across each tile. This is a ceiling for whole-image exact accuracy on the fixed dictionary. It is not an upper bound for a specific feature. A weighted objective could prioritize spokes by trading off other pixels. Label ties use lowest dictionary index. Nearest posterior uses squared Euclidean distance to the one-hot reference. expectedSample instead maximizes expected correct labels. Marginal posterior mode can yield combinations outside the dictionary. These oracle controls use the reference only for diagnosing limits. The native sampler, soft teacher projections, alpha and 2×2 predicted controls use no reference colors for selection.
- Posterior means integrate the same 81 neighbor states and eight sample quantiles as Prism under its balanced-brightness approximation. This is a marginal estimate. The sample controls reuse the original reveal schedule and draws with exact neighboring context. post64/128/256 use a post-sample residual diagnostic that assumes teacher availability. Eye pixels include all visible labels tagged eye. Spokes require the wheel part, a radius of 6 to 19 high-resolution pixels from the axle and color 1 or 12, excluding hub, tire and occlusion. Gaps are visible background in those annuli. Exact palette accuracy does not measure line continuity or perceived likeness.

## Reproduce

Run in this directory with the existing diffusion Python environment and frozen Varplumes plan, teacher, source and codebook fixtures. The scripts force CPU and one BLAS thread. The first command shapes all prompts through the TTF before reading source targets. It checks all 48 numerical replays pixel-for-pixel. The subsequent commands generate local intermediate arrays and reports. Keep only the files in include.txt.

```powershell
python -B bench.py
python -B stages.py
python -B teacher.py
python -B detail.py
python -B report.py
```

