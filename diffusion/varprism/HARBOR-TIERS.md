# Harbor native readouts and a one-character experiment

The original 192 × 128 Harbor font stays in camera/lumen/harbor. Both sizes in layers/harbor use the same sampled grid of 96 × 64 tokens. The 96 × 64 edition reads each token as one colored pixel. The 384 × 256 edition reads it as a 4 × 4 tile. The pre-existing Solis projections are reused byte for byte, with no additional training. Their calibration and the limits of interpreting enlargement as recovered detail are documented in README.md and SOLIS.md. Keep all three credit files alongside the fonts and evidence.

## Native verification

The current HarfBuzz check covers 19 unchanged picks plus dog 77 and cat 82. It tests every PLAY position, 0 through 16. All 1,071 calls give the expected glyph identifiers, positions, latent tokens and colors across the three fonts. The checks cover 2,193,408 common token positions and 46,061,568 color indices. The GSUB, GPOS, GDEF, cmap, fvar and CPAL tables match Harbor 192 byte for byte. The 19 existing editor checks agree on input, regional choices and final inks. A second comparison covers 13 exact caption and seed overlaps with the earlier native RGB benchmark.

The six regions include two outer choices conditional on a sampled center. Reading the same digits through the unconditional alternatives changes the right outer choice on dog 13, left on dog 77, both on cat 82 and neither on cat 18. This confirms that the test includes cases exercising the new branch.

## Single-character switch

In one-digit/pairs.json look up each case's base and edit objects. The individually named ASCII input files have no trailing newline. The .rgb files are top-down RGB8 with no headers, including a separate native 192 × 128 image for every run. File and trajectory digests accompany the data. The only changed character is tape offset 3, counting from zero after the delimiter. Its zero-based index in these exact lines is 9. The fourth character after the bar comes from the other seed while the rest of the line remains fixed.

| Base | Prefix before | Prefix after | Changed tokens of 6,144 | Coarse RMSE vs base | Coarse RMSE vs donor |
|---|---|---|---:|---:|---:|
| dog 13 | NCLFI3BK | NCL3I3BK | 6,122 | 53.55 | 1.85 |
| dog 77 | NN23Z66Z | NN2FZ66Z | 6,114 | 53.63 | 2.06 |
| cat 18 | SLKC6H4J | SLK46H4J | 6,136 | 43.68 | 1.88 |
| cat 82 | SE34PCD2 | SE3CPCD2 | 6,137 | 43.57 | 1.52 |

All 204 extra native calls match the numerical reference. Each edit leaves the global style fixed and switches all six regional values. For the two hand-selected pairs, coarse appearance tracks the donor even when the rest of the tape comes from the base. Each error is RGB root mean square error after averaging non-overlapping 8 × 8 blocks of the native 192 frame. This is a demonstration on two pairs. It does not measure general diversity, originality, or browser support.

## Local reproduction

Use the existing pristine Solis and Prism files, varphoto reference and the Harbor-capable latent compiler. The only new source files are listed in include-harbor-tiers.txt. From this directory, run just the last command to verify an existing build. The preceding build steps require fresh destination folders.

```powershell
$env:PYTHONPATH=(Resolve-Path -LiteralPath ../../../packages).Path
python -B harbortiers.py
python -B harbortierproof.py
python -B harborone.py
python -B harborpairs.py --write
python -B harbortierseal.py
```

The local evidence in E:/Glyphs/Neuron-Research/layers/harbor includes native-picks/report.json, one-digit/pairs.json, one-digit/report.json and harbor-proof.json. The seal checks the earlier Solis proof and covers the isolated native folders. Separate browser tests live outside this seal.
