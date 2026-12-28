# Harbor transfer · two private CPU experiments

The retained 192 × 128 native programs in `E:/Glyphs/Neuron-Research/layers/harbor-transfer` are `projection/Latent.ttf` and `grove/Latent.ttf`. Only files in `receipt.json` are accepted evidence. All three programs including original Harbor are exactly 46,638,532 bytes. The variants retain the original internal family name. Test them separately or use distinct CSS font-family names. Neither variant has browser or publication approval. Preserve the adjacent notices.

## Practical result

Use **projection** as the strict fidelity control. **Grove** is the better candidate if independently adjustable regional variation matters. It gives up 0.21 average RGB RMSE against the strict control but retains changes to three local controls while preventing mixtures between incompatible identity groups. A stronger or more varied teacher is still needed. Blurry eyes and malformed anatomy can already be present in its responses.

Each random case uses the previously fixed seed plan with 32 slots, two random high-bit draws per slot and both labels. All 128 inputs are included. Ordered replication uses all 256 inputs from seeds 0–127. The two grids share teacher prototypes and this is a measurement of distillation fidelity on unscreened native seeds. The teacher bank was curated earlier. The comparison to those training responses cannot establish held-image generalization, photographic realism, independent recognition or originality. Grove was designed after looking at the first candidate.

| Random seeds | Mean RGB RMSE | Nearest of 16 | Central crop RMSE | Gradient correlation |
|---|---:|---:|---:|---:|
| Harbor | 7.555 | 8.855 | 7.439 | 0.8883 |
| Center agreement only | 5.998 | 7.521 | 6.673 | 0.9030 |
| Revised site selection only | 6.891 | 8.339 | 6.572 | 0.9159 |
| Projection, both changes | 5.293 | 6.974 | 5.762 | 0.9313 |
| Grove | 5.507 | 7.069 | 5.908 | 0.9309 |

The two single-change controls are numerical. The original and two final variants use native HarfBuzz across both complete panels, checked against numerical output. One additional seed per nonpet family stayed identical in the two variants. The corrected Grove build also matches all 17 stages on one cat and one dog. The final mean errors on the 256 ordered seeds were 7.483, 5.262 and 5.490. Projection improved all 384 individual comparisons and Grove improved 375. Luminance gradient energy rises from about 99% of the matched mean’s energy to 106% in both candidates. Sharper shading can amplify roughness. On the random panel, only eight Harbor images mixed inconsistent regional labels. These account for 65% of mean squared error to the matched teacher mean. Even the closest of all 16 teacher responses within their style averages 29.33 RMSE on these eight.

All metrics except within-tile energy reduce each native 2 × 2 block to a 96 × 64 RGB grid before comparison. The reference is the mean of eight training perturbations corresponding to the sampled central state. The central crop is columns 28–67 and rows 14–49. Gradients concatenate horizontal and vertical differences of luminance. The nearest score uses the closest of both branches' 16 individual draws. The mean itself is a fitting target. Each file's uncertainty estimates resample the 32 shared style slots with both labels and paired draws together. The comparison sheet selects the first mixed case, a median change and the weakest change among coherent examples for each species.

## What changed

The original smoothing allows a 1-in-32 contrary draw for each outer vertex, even in this strongly separated bank. Both variants tie vertices 0 and 4 to vertex 2. Projection ties the remaining vertices to those anchors. Its learned color choices use the expected emitted patch and its variance under the actual 4,096 × 81 × 32 posterior table. The estimate marginalizes 16 reveal times and assumes equally likely dark and bright visible neighbors. Per site compare the original candidate with 12 nearby expected RGB centroids. Minimize squared mean-color error plus 0.30 times squared within-tile contrast error plus 0.35 times expected mean-color variance. This modifies 31.05% of the two active pet address planes. No new lookup or runtime model is required.

Grove uses all four existing planes. The anchor state chooses the identity and each odd state chooses the sign of the first weighted principal component of its own branch’s eight centered perturbations. The local effect tapers to zero at neighboring even anchors. Peak individual weight is bounded by 1.90 / 8. Minimum measured effective support is 5.20 observations. The same address selector follows. The remaining 12,288 local tape digits and denoising tables stay untouched.

Among 28 random pairs sharing a center, 12 × 8 average coarse difference was 0.756 for Projection and 2.021 for Grove. Both preserve 36/36 large switches between centers. Harbor’s other two large switches were inconsistent regional mixes. On the ordered panel the fixed-center comparison is 0.748 versus 2.244 across 128 pairs. Flipping only the high bit of tape digits 3, 5 and 7 in Grove changes about 11% of the 96-grid cells each. This is a modest local effect. All 384 single-digit interventions were tested numerically and 24 more with real shaping. Both variants remain close to their training prototypes. Rerun source-proximity checks before considering a public demo.

The abandoned `regional/` attempt failed on the leftmost eight columns, where a zero blending weight skipped initialization. Grove writes all columns, starts with NaN and sentinel values, checks coverage, and enforces equality of the two sign choices at that boundary. Ignore that earlier candidate and unlisted intermediate receipts.

## Applying to another subject

Use the existing Harbor horizontal six-node ring and V=2. Preserve the 4,096-condition and 12,288-token Lumen dictionary. Build the ordinary baseline fields and align the two central identities before calling the function. The new training array is uint8 RGB of shape [S,2,8,64,96,3]. For each global style ID, axis one is the aligned state 0 or 1, then eight perturbations of its own training origin. If the learned label ordering is unknown, compare the mean of each group with the two diagonal color fields and choose the lower-error assignment, as in inputs(). Do not use a pair of unrelated draws that cannot support a coherent central identity. No held outputs enter this function.

```python
import numpy as np
from harbor_transfer import project_training, expectation
centers = np.load(lumen / 'centers.npy').reshape(4096,4,3)
grid = np.fromfile(source / 'clusters.u16', '<u2').reshape(-1,2,2,64,96)
direction = np.fromfile(source / 'direction.u16', '<u2').reshape(64,96)
prior2, grid2, audit = project_training(
    prior, grid, teacher, style_ids, direction, centers, 'grove', expectation(source))
```

Use a list of S global slot indices for style_ids. The function returns copies and performs no writes. Replace only prior.json and clusters.u16 in a new program directory and update its own fit metadata and hashes. All sampler, codebook, direction and compiler inputs remain the source model's. Recompile with the ordinary `--layers --pair` flags. The function is checked byte-for-byte against both local candidate priors and cluster arrays. Use kind `projection` for the strong no-local-variation control. Keep unrelated styles outside the list.

## Verification

Run in varprism with the original local store and Python/Node dependencies. The rebuild entry point is for a fresh output tree only. The measure entry point recalculates all panel metrics, and replay additionally regenerates the two projections in memory and checks the odd-digit examples.

```powershell
& ../varphoto/PhotoStorage.ps1 -PlannedGiB 0.4
$env:PYTHONPATH=(Resolve-Path -LiteralPath ../../../packages).Path
python -B harbor_transfer.py check
python -B harbor_transfer.py replay
```

Only this file and harbor_transfer.py are new sources. They reuse native.py, prism.py, harbortiers.py and the established varphoto and latent compiler modules. All generated artifacts remain on the private research drive.
