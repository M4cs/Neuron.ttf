# Prism · One horizontal context decision

A local CPU follow-up to the three-resolution experiment. The original tiers and proofs remain sealed. Only `include-context.txt` supplements the main source list. Local outputs reside under `E:/Glyphs/Neuron-Research/layers/context`. Keep the adjacent TF Flowers CC BY 2.0, PD12M Commons CC0 and metadata credit files with each derivative.

## Question and result

Can a fixed latent token choose a different color tile when a neighbor suggests an edge? Yes. The unchanged compiler accepts this additional reverse lookup at 192 and 384. Measured improvements are small. Keep the original tiers as the default.

| Vista variant | 192 × 128 | 384 × 256 |
|---|---:|---:|
| Conditional branches after refit | 7,562 | 270 |
| Color layers including mask | 53,765 | 65,520 |
| Glyph count | 55,770 | 50,111 |
| GSUB bytes added | 145,726 | 21,014 |
| Extra lookups including wall removal | 2 | 2 |
| Extra TTF bytes over same-size tier | 545,752 | 44,340 |
| Total TTF bytes | 46,933,852 | 46,654,352 |
| Matched calibration PSNR in dB | 30.0067 | 25.2214 |
| Conditional calibration PSNR in dB | 30.0384 | 25.2296 |
| Changed pixels over six generated images | 3.053% | 0.362% |

One split tests whether the top pixel along a shared horizontal edge belongs to a particular color class. The original 2 × 2 dictionary stores each ink as a little-endian 16-bit integer. The upper byte gives 16 classes. These bins correlate with red intensity in this dictionary. They do not encode perceptually uniform brightness. The existing `spatial.mjs` accepts `observationStride=8` and byte offsets 1, 3, 5, 7. The left neighbor contributes its top-right pixel, the right neighbor its top-left. A 97-glyph vertical stride exceeds this compiler helper's 64-glyph constraint. Retained row walls prevent wraparound. The mask casts no vote and modified descendants inherit the original input class. Reverse scan order therefore leaves decisions invariant. The feature uses the original latent dictionary throughout. It never reads high-resolution output pixels.

For each center ID the fitting code considers both directions and 16 equality tests per direction with at least 32 fit examples on each side of a split. Both new output patches shrink toward the one-token fit by 32 pseudo-observations and quantize to the original 4,095-color palette. The best positive penalized squared-error improvement per center is retained. Greedy allocation on estimated gain per additional COLR layer caps the result at 65,520 layers. Testing a new class and altering the complementary fallback can change more pixels than class hits alone would suggest.

## How much signal remains?

Calibration uses TF owners and Commons groups inside TRAIN, with exactly the same 1,042 photos at 192 and 802 at 384 as the baseline split. The 192 matched control refits the same 2 × 2 outputs before adding context. The untouched original dictionary scores 29.9861 dB on that fold. The 384 control exactly matches Prism's calibration table. No held RGB enters these experiments. The dictionary and prior 32-observation setting have seen training calibration data. Treat the following as internal comparisons.

The table reports PSNR computed from pooled RGB error. Across individual photos, the 192 variant beats its matched refit in 1,024 of 1,042 cases. Its mean gain is 0.0346 dB with a paired 95% group bootstrap interval of [0.0325, 0.0370]. The 384 variant wins 653 of 802, ties five and gains 0.0087 dB [0.0075, 0.0099]. Horizontal gradient error across tile boundaries falls by 0.049 and 0.027 luma units respectively. The vertical change at 384 is only −0.0013. All per-image records, trigger rates and source groups are in `audit.jsonl` and `audit.json`.

Removing the layer cap at 384 would permit 11,395 branches on the fit fold and reach 25.2581 dB at 131,669 layers. That exceeds COLR v0 capacity. Even selecting the best single equality and both unrestricted RGB answers directly from the calibration targets reaches only 25.4187 dB. An optimistic alternative allowing all 16 classes plus boundary fallback on the better horizontal side per code reaches 25.7707 dB using those same answers. This last number ignores storage, overfitting, the palette and class sparsity. Flat bicubic enlargement of the 192 reconstruction scores 25.6649 dB. The tested one-equality approach cannot close this gap.

## Verification

Six identical caption-and-tape inputs across all 17 playback states produced 626,688 expected code positions per variant. HarfBuzz output was checked against the CPU reference, including every branch, the unchanged input token behind each branch, all PairPos coordinates and every reconstructed ink from the actual COLR and glyf tables. The 192 and 384 context fonts have distinct shaping tables from their baselines. Their underlying sampled tokens agree. Browser compatibility of these experimental variants remains unmeasured.

The images under `context/vista/{192,384}/comparison.png` show the same no-context refit, the context font and sixfold absolute differences. For 192, pixels are doubled for display. Each `build.json` records deltas from the 192 source font. `context-proof.json` computes same-size deltas for the two tiers.

## Reproduce

After completing the baseline steps including seal.py, run the following commands in a fresh experiment using the same NEURON_PRISM_RUN. Existing outputs are never replaced by the rebuild sequence.

```powershell
$env:PYTHONPATH=(Resolve-Path -LiteralPath ../../../packages).Path
python -B ctxcollect.py 192
python -B ctxcollect.py 384
python -B ctxfit.py 192
python -B ctxfit.py 384
python -B ctxaudit.py
python -B ctxbuild.py vista 192
python -B ctxbuild.py vista 384
python -B ctxnative.py vista 192
python -B ctxnative.py vista 384
node ctxboards.mjs vista 192
node ctxboards.mjs vista 384
python -B ctxseal.py
```

The source and evidence inventories cover the two context readouts and their actual Vista fonts. The command `python -B ctxseal.py` verifies the existing default proof if NEURON_PRISM_RUN is absent.
