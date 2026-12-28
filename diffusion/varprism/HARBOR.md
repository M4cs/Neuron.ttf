# Harbor · pet patch audit

This local CPU check applies the unchanged Solis calibration in PATCHES.md to the second native model in camera/comparisons/harbor-solis. It verifies the font and frame digests, the exact input strings for each paired seed, and the original source and evidence manifests before scoring. Each 192 × 128 frame is averaged to 96 × 64 in 2 × 2 blocks with nearest-even rounding. Only cat and dog seeds 0–31 are scored against the same 194 aligned training portraits and their reflections. All results and credits stay private on E under layers/patches/harbor.

## What stood out

Dog seed 12 resembles a mirrored photo of a tan dog framed by a dark opening. The matched area covers the lower right edge of the opening, where the background changes from dark to bright. The full compositions have a striking resemblance too. This is evidence of possible source influence. The two review hits overlap and count as one image. They do not establish that the area was copied. Integer similarity here exceeds the strongest of the previous 113 group-excluded negatives. The fitted-scale similarity stays below the strongest such negative. Both results fall below the corresponding high thresholds. See nearby.png rows one and three, with sheet-credits.jsonl and the accompanying source notices.

| Probe | Median | Highest | Review | High flag | Reviews | Flags |
|---|---:|---:|---:|---:|---:|---:|
| Integer | 0.619 | 0.886 | 0.847 | 0.898 | 1 | 0 |
| Fitted scale | 0.657 | 0.880 | 0.872 | 0.909 | 1 | 0 |
| Central detail | 0.531 | 0.671 | 0.720 | 0.820 | 0 | 0 |

None of the 64 frames shared an exact 16-square indexed source anchor, ruling out exact 32-square copies at integer offsets on this comparison grid. Scaled matching and texture checks are approximate. The fixed Solis controls recovered all 144 planted raw copies in exact search and 72 of 80 fitted-scale positives under the high threshold. Only 11 of 48 partially blended inserts reached the integer high threshold. The screen can miss blends, warps, partial details, smaller copies and content obscured by downsampling. It covers only the 194 fit portraits. A low score cannot establish originality.

## Reproduction

Keep the frozen files from include-patches.txt with prism.py and petmatch.py. Use the same Python and Node dependencies as the parent check. Run in varprism. The first verification command checks the existing bundle and can replay all retrievals. To reproduce separately, choose a fresh output label for a new subdirectory and run the remaining lines.

```powershell
$env:PYTHONPATH=(Resolve-Path -LiteralPath ../../../packages).Path
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
$env:MKL_NUM_THREADS='1'
python -B harborseal.py --deep
$env:NEURON_HARBOR_CHECK='repeat-01'
python -B harbor.py
python -B harborpanels.py
node harborboards.mjs
python -B harborseal.py --deep
```

The board renderer verifies all 12 displayed crop grids pixel by pixel. The seal covers the local source list, records, manifest reference, sheet, training credits and source notices. Wall time varies on rerun.
