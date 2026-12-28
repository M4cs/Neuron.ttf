# Harbor and Solis

These are private photo experiments in Neuron.ttf. Both accept a single text run and do all sampling and color drawing in a native OpenType shaper. The offline trainer and the font have different capabilities. The teacher generates from Gaussian noise. The font samples from a much narrower approximation to its distribution.

## Start or resume

On Max’s machine, open `~/glyphs/outputs/Neuron-Photography/harbor.html`. The directory is a junction to the camera folder on E. For the offline single-file demonstration use `camera/downloads/Harbor-One-Character.html`. For all 19 subject families extract `camera/downloads/Neuron-Harbor-local.zip`. Keep the credits in both. The original Harbor 19 is now [archived publicly](https://glyphs.maxbridgland.com/neuron/harbor-19/). [Harbor 85](WIDE-TRAINING.md) is the current live model. Solis remains private.

From this directory in PowerShell 7, run `& ./PhotoStorage.ps1 -PlannedGiB 1` before local verification. Choose a realistic planned size for a new training or download job. This sets process-level cache and temporary paths on E. The script checks the physical store and available space and rejects the Windows volume. It makes no machine-level changes. The store defaults to `E:/Glyphs/Neuron-Research`. An existing pinned visual encoder in the user cache is read offline. An alternate copy can be specified with NEURON_VIS_ENCODER. No images, downloaded models, crop coordinates, per-photo records, font binaries, source notices or generated pages belong in Git.

With the prepared store, underlying source and CPU packages available, run the checks below. The first command revalidates the archived evidence, including exact array and font hashes, observations from two browsers, the standalone font payload, test-seed disjointness, and the fresh Gaussian panel replay. The second rebuilds into new directories under `camera/rebuilds`. Both 192-pixel programs reproduced their final font, trace font and model summary byte for byte, with 57 extra parity tests per program. The private study is reproducible from the saved tree. A fresh Git checkout by itself does not include the training inputs.

```powershell
python -B harbor_verify.py
python -B rebuild.py lumen/solis lumen/harbor
```

## What the font does

1. A GSUB word recognizer reads 83 subject forms and 122 cue forms. The grammar supports one subject from 19 classes and one optional cue drawn from 32 concepts. Some terms have a second role as a setting. Unknown words may be skipped. The editor can flag unsupported text and encodes the seed. There is no neural language model at runtime.
2. The first random character selects one of 32 coarse modes according to learned preferences. Six following characters sample overlapping regions. The eighth is reserved for the background. A fixed pair of authored cat and dog subject IDs identifies which distributions to refine during compilation. At runtime the same font and lookup sequence are used for all subjects.
3. The remaining 12,288 symbols assign a reveal time and a quantile to each of 6,144 masked sites. The font performs 16 masked reverse steps. A site is assigned once. Conditioning uses 4,096 possible spatial codes and 81 possible neighborhoods made from four ternary neighbors. A learned MaskScore model and calibrated energy are distilled into discrete decisions. The trainer counts 230,272 parameters including group assignments. Stem features, network weights and the 36-step offline Gaussian sampler do not run at inference.
4. The decoder maps each sampled token to a learned color patch, using 12,288 visible codes plus the mask and a palette of 4,095 colors plus the mask. GSUB, GPOS and COLR/CPAL produce the picture. The 96, 192 and 384 editions use 1, 4 and 16 pixels per token respectively. These sizes share the latent choices. More pixels of shading are possible without new scene structure. Earlier calibration often favored bicubic enlargement over the largest readout.

The full line has a lowercase phrase, a vertical bar, 12,296 noise characters and a period. Keep it unbroken and preserve spaces. The comparison pages contain actual lines in real fonts. The CSS-only controls select complete lines or font variation values. The portable file embeds a TTF and credit text. Its four pairs are deliberately chosen and finite. Its two images for a given portrait differ by one character of input.

## Source data and training

The underlying collections are [TF Flowers](https://www.tensorflow.org/datasets/catalog/tf_flowers) and a restricted subset of [PD12M](https://huggingface.co/datasets/Spawning/PD12M). The photo screening code and pinned metadata live in the varwild protocol. The local metadata scan covered 12,400,094 catalog rows across 125 shards. Only a screened subset entered training. Only qualifying Wikimedia Commons JPEGs marked CC0 in the pinned catalog were used from PD12M. Labels, photographer fields and grouping can be incomplete. Preserve TF Flowers CC BY 2.0 attributions, the Commons record list and metadata license. Public reuse requires a separate review.

| Stage | Training input | Outcome |
|---|---|---|
| Base Vista | 3,125 flower + 4,264 Commons photos | 56,000 offline steps, 2,179 s |
| Control and feature refinements | 3,125 flowers + 5,612 accepted Commons views per arm | Same 12,000-step schedule, 555 s and 813 s |
| Aligned portrait study | 123 cats + 71 dogs, derived from those sources | 89 and 58 source groups, two shared across the species |
| Fitted real-image local sampler | Original 7,389 photos | 15,500 steps, 58.5 s |
| Student fit | 19 × 32 × 16 offline responses | 9,728 observations per program, no held images or runtime teacher |

There are 8,851 distinct training source records across the main fits, 9,377 distinct 192 × 128 views and 194 additional aligned 96 × 64 portraits. A changed crop is another view. Frozen test photos total 1,212, and were used in earlier evaluations. They did not enter these fits. The original development panels and the new Gaussian prompts are different tests. A new Gaussian seed does not establish generalization to an unseen design.

The revised photo mix lifted classifier agreement for the four target classes from 23 to 51 of 256 unscreened draws. The feature arm also scored 51. Across all 19 classes the base scored 719 of 1,216, the control 692 and the feature arm 691. Additional training hurt some other classes. Solis therefore retains 14 base distributions, takes car, bird and butterfly responses from control1, and uses pupil3 for cats and dogs. Selection includes visual curation and does not imply that every replacement improves raw generation. For example butterfly fell from 34 to 31 of 64 before curation.

Geometry study pupil2 and pupil3 use the same parent, row stream, learning rate, augmentation settings, batch size 32 and step schedule. Pupil3 adds class-conditioned 8 × 12 positional fields in six blocks. The 4,000-step checkpoints were selected before replay on 64 new seeds shared across both labels. Wall times through 4,000 steps were 107 and 206 s respectively on a shared RTX 4090. Both continued to 12,000 steps. Later checkpoints produced more training-similarity reviews during development. Keep the early checkpoint.

| Unscreened 36-step teacher, CFG 2.5 | Cat / 64 | Dog / 64 | Total / 128 |
|---|---:|---:|---:|
| Control1 | 1 | 2 | 3 |
| Pupil1 at 4,200, different parent and schedule | 14 | 11 | 25 |
| Pupil2 at 4,000 | 20 | 25 | 45 |
| Pupil3 at 4,000 | 26 | 36 | 62 |

The matched change from pupil2 to pupil3 is 13.3 percentage points, with a 4.7–21.9 point percentile interval from 10,000 paired seed resamples. The seeds are the sampling units. This interval describes these two classes, fixed training runs and one classifier. The [SigLIP 2](https://huggingface.co/google/siglip2-base-patch16-224) screening model was also involved in filtering data and selecting neighborhoods. Its 31-way top prediction is an engineering diagnostic. An independent human assessment is still needed. The separate unscreened panels and the compact student examples must not be conflated.

## Which part of a seed matters?

Solis samples 16 nearby offline teacher responses around each selected noise center. Parallax divides those into two correlated groups. Duality pairs distinct but compatible samples from the screened training pool, with eight perturbations of each. Kin uses the same data and learns left and right outer region probabilities given the middle. Kinship removes arbitrary cluster label permutations before pooling the odd-region conditionals. Harbor corrects context at four segment boundaries. Only eight columns of spatial conditions can change in that repair. The shared endpoint supplies the adjacent feature pixel. This prevents a different branch from bleeding across the three-pixel averaging window.

| Pet program | Cat regional share | Dog regional share |
|---|---:|---:|
| Solis | 0.21% | 0.22% |
| Parallax | 1.76% | 1.94% |
| Duality | 9.73% | 10.48% |
| Kin | 23.81% | 27.59% |
| Kinship | 25.45% | 27.90% |
| Harbor | 25.68% | 28.15% |

This is nested variance at 12 × 8, with 32 modes × four regional draws × four fine tapes per pet, using ordinary seeds n + 32j. The 256 diagonal outputs per program are native TTF renders. The remaining cross-products use the numerical reference. The order is mode, region within mode, then fine tape within both. Fine tape accounts for under 0.02% of coarse variation in both named candidates. The 16 local steps largely choose shading and texture. The result does not prove that the patch denoiser itself invents composition. In Harbor the modal conditional outer state gets 31 of 32 quantiles. The visual improvement largely comes from two learned alternatives plus stronger dependence, with limited mixing.

For the seed test, a large change requires both RGB root mean square difference above 12 in 8-bit values and centered luminance cosine distance above 0.05 after reduction to 12 × 8. These cutoffs are descriptive and do not measure correctness. The two subjects share the seed pairs. The test has 32 independent seed blocks.

| Intervention, per 64 native pairs | Solis | Harbor |
|---|---:|---:|
| Independent high seed bits, same first choice | 0 | 38 |
| Add 32 to the seed | 0 | 6 |
| Add 64 to the seed | 0 | 64 |
| Swap only the fourth noise character with the one from seed +64 | 0 | 64 |
| Switch the first choice with ordinary consecutive seeds | 64 | 64 |

Changing a seed by 64 deliberately flips the central binary choice on this panel due to the seed encoding. It also perturbs the fine tape. In the single-symbol intervention the remaining 12,295 noise characters stay fixed. All six region indices flip in 56 of 64 trials. For the dog at seed 13 the fourth noise character changes from F to 3, changing 6,122 of 6,144 patch choices. For the cat at 18, C to 4 changes 6,136. The edited results remain very close to teacher prototypes.

## Native and source checks

Both 192 fonts have 48,208 glyphs, 3,019 lookups and 211 passes. Solis is 46,388,100 bytes and Harbor 46,638,532 bytes. Both passed 236 word and cue checks. In 608 matched final frames per model, all 544 non-pet comparisons were pixel-identical. Median HarfBuzz time was 96.46 vs 96.93 ms, p95 125.50 vs 127.78 ms on this PC. Editor playback has to shape multiple times. It does not inherit the final-frame time as a complete replay time.

Chrome and Firefox ran the script-free 19-subject Harbor proof at desktop and mobile viewport widths, 1,292 exact browser frames. The additional tier proof verified 1,632. The two-font page checked 368 displays per browser at native pixel centers, excluding rounded corners. The integrated and isolated single-file pages also passed both browsers at 1440 and 390. Those checks compared the scaled versions to the correct and alternate native references. There were no physical phone tests.

No exact training photograph was returned in the 608-frame Harbor comparison. Median nearest-source RGB error was 45.04 at 96 × 64, vs 8.86 to sampled teacher responses. That gap illustrates how closely the student follows the teacher. Of 64 native pets tested against 194 aligned training portraits, no exact 32 × 32 patch or high-threshold match was found. Solis dog 4 warranted review in the central test. Harbor dog 12 resembled a mirrored tan dog at a doorway and crossed two lower review thresholds at the same edge. Treat that as possible source influence. Small fragments, blending and warps can evade these tests. See [the calibration](../varprism/PATCHES.md) and [the Harbor follow-up](../varprism/HARBOR.md).

See [the reproduction commands](REPLAY.md), [the three sizes](../varprism/HARBOR-TIERS.md) and [the script-free proof](../varoptic/vistaproof/README.md). The next research target is shape transfer and compositional visual factors under the same byte budget. Require an independent source split, a held interaction task and testing on the older illustrated vocabulary before claiming unification.
