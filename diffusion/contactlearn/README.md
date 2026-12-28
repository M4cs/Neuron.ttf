# Contact registration for Neuron.ttf

Given one left-facing working or standing silhouette, estimate where the palms and hip will be in a seated pose. The four regression heads use 20 or fewer scalar inputs each. Only the 12 training actors supplied target landmarks. The four held-out seated images never enter the fit or the export. See [study.md](study.md) for the split and development history. This is a small within-style experiment.

## Reproduce the mounting controls

Python 3.10+ and NumPy are sufficient. Run these commands from the parent of `diffusion/`.

```powershell
python -B -X utf8 diffusion/contactlearn/export.py
python -B -X utf8 diffusion/contactlearn/fit.py
python -B -X utf8 diffusion/contactlearn/evaluate.py probes
python -B -X utf8 diffusion/contactlearn/evaluate.py manual
```

The first command reads only standing observations, the trained coefficients and the locked predictions. Keep the sibling `atelier/observations.json` and this contactlearn directory together. It writes [riders.json](riders.json), a dictionary mapping the plain names in `v.cast` to `[ax, ay, bx, by, scale]` in the same order used by `A()` in `family/fit.mjs`. SHA-256 is `96a068c3506b5809529c221a98f109ede6d55ca2e3971bf7c4bd29c5d18512c4`. The source digest and the four reserved predictions are checked every time.

At build time select the static table entry for each actor's working label. Actor registration aligns to a common vehicle or mount. For an output coordinate `u`, the seated sample coordinate is `a + (u - b) / scale`. Pass that coordinate through the learned inverse pose field before reading the working appearance. A solo pose can use the inverse field alone. Coordinates on the original 84-square grid have pixel centers at `i + 0.5`. Map them to the 3:2 field with `x = 0.5 + (x84 / 84 - 0.5) * 0.873 / 1.5` and `y = 0.5 + (y84 / 84 - 0.5) * 0.873`.

`fit.py` prints development diagnostics without overwriting any frozen outputs. For an independent fresh fit, use an empty copy of the source and the two point files, omitting outputs and lock files. Run `fit.py --freeze`, `evaluate.py predict`, then the commands above. The archive preserves both the initial [model lock](frozen.json) and the subsequent [prediction lock](predictions.lock). If copying files across systems, preserve LF bytes because the lock compares exact digests. Pure CPU floating-point results can differ slightly between platforms.

With SciPy and the frozen `atelier/motion.json` and `atelier/evaluation.json` files, run `python -B -X utf8 diffusion/contactlearn/warp_eval.py` to compare both models jointly. With the family compiler source, run `node diffusion/contactlearn/budget.mjs 2063` to measure synthetic actor-lookup table size for several precisions.

## Four held-out characters

Reported distances are in 84-grid units. Multiply by 0.873 × output height / 84 before the scene's own scale and raster rounding. Error is lower when the match is closer.

| Measurement | Fixed | Working input | Standing input |
|---|---:|---:|---:|
| Predicted alpha-probe coordinate RMSE | 2.554 | 2.531 | 2.141 |
| Predicted mean palm and hip distance | 5.084 | 3.324 | 3.487 |
| Continuous alignment probe RMSE | 2.554 | 2.174 | 1.976 |
| Continuous alignment palm and hip distance | 5.084 | 2.587 | 3.270 |
| Eight-bin alignment probe RMSE | 2.554 | 3.367 | 2.267 |

The primary raw working-to-seated prediction barely improved the alpha probes. The independently annotated second endpoint improved more. The eight-bin working control degraded the alpha result. Per-actor numbers are in [held-out-alpha.json](held-out-alpha.json) and [held-out-human.json](held-out-human.json). Test palm and hip locations were labeled after predictions were locked, before reading either score.

### Combining the frozen models

The separate post-freeze diagnostic first reproduces every actor's original warp overlap score to within one part per million. The fixed-mount error compares the grip edge and seat height against the training-cast mean. Pose overlap uses each actor's own target, so those two objectives can conflict.

| Method | Mount RMSE ↓ | Grip distance ↓ | Seat height MAE ↓ | Pose IoU ↑ |
|---|---:|---:|---:|---:|
| Pose warp | 2.560 | 3.670 | 1.750 | .8361 |
| Warp + working correction | 1.896 | 2.141 | 2.000 | .7177 |
| Warp + standing correction | 1.821 | 2.276 | 1.750 | .8029 |

Choosing the standing-input correction for mounts is a deployment choice informed by these four test actors. This choice needs replication on new art. Neither the estimator nor its controls were tuned after seeing test scores. The learned mapping can miss contacts and partially erase shape detail. Individual actors can get worse. See [warp-diagnostic.json](warp-diagnostic.json).

### Compiler budget

The synthetic test exercises the actual `fittedViews` and GSUB encoder on a bank of 2,063 actor labels. Sixteen unique x/y/scale entries for one actor branch added 51,294 bytes in XL and 97,374 bytes in Max over a static slot, one contextual pass and no glyphs. Existing role dispatch and child sharing can change the integrated totals. The probe measures the cost of registration separately from the shared inverse pose field.
