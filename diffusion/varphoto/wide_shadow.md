# Three levels of scene lighting

The shadow variant of the compact photographic compiler lets a foreground silhouette darken parts of an independently sampled background. Every background coordinate can use its ordinary, soft-shadow or deep-shadow prior. The font chooses the scene and looks up the requested prior before the 16 reverse sampling rounds. No image is composed or darkened in client code.

## Integration

* Use a tied six-region graph. Every wing and every same-endpoint bridge must return its center state for all 32 noise values. Keep `ring.pack=4`.
* Store `world.u16` as little-endian unsigned 16-bit indices in C order with dimensions `[3, M, 64, 96]`. The foreground grammar still has M worlds, from 1 through 64. All index values in the world file must be below R.
* Store the foreground as the usual four pair rows per style in `clusters.u16`. Indices below R condition the foreground. R chooses ordinary background, R+1 chooses soft shadow, and R+2 chooses deep shadow at the same coordinate. Keep the same world identity and geometry in every plane.
* In the source receipt keep `worldFit.worlds=M`, record `worldFit.planes=3`, and hash the complete binary. Use `wide_shadow.compile_shadow(out)` instead of the ordinary compiler. The output directory must contain a complete source fit and no previous compiled font.
* Use `wide_shadow.ShadowIris(out)` for independent numerical comparison and trace shaping. Pass `trace=False` when only the main TTF is needed. The class independently resolves the six branches and indexes the 3D set of scene grids. The same sampler and decoder then run.

The compiler stores the first two address ranges in the unused output-symbol IDs. The third address range uses the original coordinate IDs. These aliases are safe because one tied foreground lookup visits a site only once, and world resolution completes before any latent outputs are emitted. A private world lookup has two SingleSubst subtables, one for the first two levels and one for the last. Only the number of entries grows. The independent signal is the sampled background, and the level selection comes from the fitted foreground. A contact mask produced by an offline silhouette heuristic is an authored conditioning decision. The experiment does not demonstrate learned geometry or a physical lighting model.

## Private checks

The diagnostic script uses the existing `broad/native-test/worlds1` model. It generates trial masks from the lower silhouette and projects the same scene priors to darker codebook neighbors. Run from `diffusion/varphoto` with the project's Python dependencies and private research drive configured. Each output key must be fresh.

```powershell
$env:NEURON_PHOTO_PROFILE = 'lumen'
$env:OPENBLAS_NUM_THREADS = 2
$env:OMP_NUM_THREADS = 2
& ./PhotoStorage.ps1 -PlannedGiB 1
python -B -X utf8 -u wide_shadow_check.py contact --gentle --browser
python -B -X utf8 -u wide_shadow_check.py capacity --stress
```

On the 170-style fit with 20 backgrounds the font grew from 19,036,664 to 19,528,704 bytes. It retained 26,985 glyphs, 2,645 lookups and 188 passes. The gentle trial matched 42 native stage and trace comparisons, plus 21 script-disabled Chrome screenshots. The output changed in average luma by approximately zero outside shadowed background cells, −26.7 in soft cells and −66.1 in deep cells for the 12 tested foreground draws. The numerical reference checks demonstrate execution correctness. The effect on appearance still depends on accurate silhouettes, unclipped feet and actual ground beneath each actor.

The 1,000-style, 60-background capacity fixture occupied 41,729,248 bytes, 29,556 glyphs, 2,685 lookups and 188 passes. All 42 native checks matched including the last style, last scene and edge addresses. This fixture repeats fields under unrelated labels and is suitable for testing capacity only.
