# Neighborhood decoder · CPU calibration

This follow-up is separate from the sealed Macro font. It asks how much detail neighboring tokens contain and what survives compact integer decoding. All experiments use the same 2,604 fit photos and 521 calibration photos **inside TRAIN**. Every photographer belongs to one side. No new model saw any of the 527 held photographs. All files live under `E:/Glyphs/Neuron-Research/macro/context`. See the adjacent parent directory for the TensorFlow Flowers CC BY 2.0 credits. Keep all derivatives local.

## Decision

The strongest unconstrained nonlinear predictor extracts a measurable advantage from raw neighboring RGB. Both compact integer routes miss the palette-constrained bicubic control. Keep the original Macro baseline intact and avoid claims of superior upscaling. A higher-capacity latent field or more expressive side information for the quarter tiles would be more useful to investigate next. No new font was compiled.

All figures are pooled squared RGB error, lower is better. Full calibration covers 3,201,024 token positions. The matched probe takes one of eight positions on a deterministic rotating offset across all 521 photographs, 400,128 sites. Comparing within a column controls input IDs and target positions.

| Decoder | Full calibration | Matched probe |
|---|---:|---:|
| Doubled Lens pixels | 275.10 | 275.30 |
| Single 4 × 4 learned tile, fit only | 240.98 | 241.32 |
| Full bicubic | 204.22 | 204.51 |
| Bicubic followed by palette projection | 225.08 | 225.48 |
| Linear on center and four neighbors, raw | 189.79 | |
| Linear on center and four neighbors, palette | 214.99 | |
| Linear on nine tokens, raw | 188.75 | |
| Linear on nine tokens, palette | 214.28 | |
| Four relative labels per side, raw | 218.57 | 218.97 |
| Four relative labels per side, palette | | 234.68 |
| Shared 4 × 4 dictionary with integer routing | 245.25 | |
| Nonlinear full-cross teacher, raw | 172.41 | 172.61 |
| Teacher, palette | | 203.80 |
| Teacher, shared 2 × 2 dictionary | | 214.05 |
| Teacher, original fit-only 4 × 4 dictionary | | 243.36 |
| Quarter-tile learner before quantization | 203.37 | |
| Quarter-tile integer lookup after quantization | 228.42 | 228.87 |

The nonlinear teacher uses 15,472 parameters, five full input tokens and a linear skip. It fits one eighth of positions across the 2,604 fit images and improves pooled PSNR by about 0.74 dB over bicubic. The palette and dictionary comparisons isolate quantization costs. This teacher requires floating-point math. Only the following two alternatives are discrete lookup candidates. Their size estimates cover raw tables and omit OpenType shaping overhead, intermediate glyphs, metadata and offsets. Browser feasibility remains untested.

## Integer lookup designs

- `routed.npz` maps four neighbor labels to a single 4 × 4 palette tile. The center and neighboring codes each map to 256 learned classes per direction. The class pair determines one of four residual labels. The four digits are ordered left, right, above, below, with the first digit most significant. Use `base` as a per-center fallback and `address` / `replace` as sparse overrides in a flattened [12288,256] table. This covers 23,316 overrides and 721,528 uncompressed bytes. The palette table uses all 65,535 available layers, including a mask. Conditional means used 32 pseudo-observations from the learned correction predictor. Five rounds of constrained codebook updates degraded the initial 241.37 MSE to 245.25. Routing searches 24 pooled-color proposals, with an exact distance bound certifying 99.57% of training addresses. The raw teacher-to-tile diagnostic uses the same search with 98.38% certified on its probe.
- `student.npz` emits four 2 × 2 labels per token. Number quadrants 0–3 in reading order. Each quadrant reads its nearest horizontal and vertical token using directions 1 left, 2 right, 3 up, 4 down. Repeat the center at the image boundary. For each side use `key=f"{quadrant}_{direction}"` and compute `pair[key][c[key][center], n[key][neighbor]]`. Array names concatenate each prefix and key directly. Each 512 × 512 pair table returns a digit in 0–3. Index `route` at `((quadrant*12288+center)*4+horizontal)*4+vertical`. The result selects a row of `table` containing four palette indices in reading order. The shared 12,288-row table uses 29,115 full-color layers including a mask, assuming reusable positioning. The complete payload occupies 4,112,384 raw bytes, including 786,432 routes. A 5,612-parameter network trained on canonical corner orientations populated all route entries offline. Its weights are unnecessary for integer replay.

The edge and quadrant predictors learn direction-specific RGB contributions from linear models. Projected pair labels are clustered on fit data only. The 2 × 2 dictionary starts from Lens and uses five centroid updates on predicted training patches before fixed-palette projection. Both routes replay independently against every calibration token in ctxaudit.py. Numerical validation alone cannot establish a practical shaping budget.

## Reproduce

Start beside this document after preparing the baseline. Use the same environment as README.md plus PyTorch 2.9.1 CPU. Leave NEURON_MACRO_RUN unset. The caching command is for fresh context directories only. Running the audit alone verifies existing artifacts.

```powershell
$env:PYTHONPATH=(Resolve-Path -LiteralPath ../../../packages).Path
python -B ctxbase.py
python -B ctxlinear.py --palette
python -B ctxcontrols.py
python -B ctxedges.py
python -B ctxquads.py
python -B ctxvq.py
python -B ctxroute.py 4
python -B ctxsignal.py
python -B ctxsignal_vq.py
python -B ctxstudent.py
python -B ctxaudit.py
```

The separate source manifest is `include-context.txt`. Context evidence lives in `context/manifest.json`. Cached pixels and teacher checkpoints stay outside the source tree. Source membership, JPEG hashes, oriented crops and fixed Lens tokens are checked before caching. The context scripts import existing training helpers, interpolation and scoring routines. Only TRAIN rows are selected in this branch.
