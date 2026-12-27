# Neuron experiments

The [release digests](results/fonts.json) identify the full downloadable TTFs. These experiments separate four questions that can look alike in a demo.

## Does taking more steps remove speckles?

We held the grid, noise input, subjects and settings fixed. We compared the original 8-step denoiser with a 16-step version fine-tuned for 3,200 extra updates. The 16-step version has its own time grid and learned parameters. This measures the practical switch to the new model, including fine-tuning. It does not isolate step count alone.

The table reports isolated incorrect pixels per image, averaged over 96 base subjects on 48 recurring backgrounds and three seeds. Lower is better for this proxy.

| Spatial model and temperature | XL · 8 | XL · 16 | Ultra · 8 | Ultra · 16 |
| --- | ---: | ---: | ---: | ---: |
| Original, constant | 28.917 | 26.583 | 64.323 | 64.375 |
| Original, cooled | 16.844 | 16.691 | 49.372 | 50.007 |
| Refined, constant | 10.885 | 8.962 | 12.924 | 12.691 |
| Refined, cooled | 0.052 | 0.052 | 0.472 | 0.503 |

The biggest gains came from fitting residual spatial features and cooling the clean-state distribution to 0.27 as sampling finished. Sixteen steps helped XL a little under constant temperature. On Ultra the original 8-step and 16-step results were almost identical. We kept 16 steps for the more gradual reveal and the small improvement in measured boundary F1 on both refined models. A user who values fast playback could train or package the eight-step variant instead.

The metric uses the modal training-design label across 24 held-out perturbations per subject. A center and all four neighbors must have the same modal symbol and at least 21 votes apiece. The center must be wrong and at most one neighbor wrong. This excludes boundaries and many genuine defects. The subjects themselves are known to the model. The test is useful for detecting isolated off-color dots, with no claim about open-ended semantics, new subjects, awkward object contacts, or visual appeal. It predates the last 32 backdrops. It also measures low seed diversity. Under the selected cooling schedule, changing only the seed with the camera fixed altered about 0.08% of final XL states and 0.16% of Ultra states in the mixed set. The camera and fresh noise controls expose different effects.

The raw reports contain additional measurements for plain paper and scenery alone, all temperature schedules, exact seeds and label indices.

| Edition | Original 8 steps | Original 16 steps | Refined 8 steps | Refined 16 steps |
| --- | --- | --- | --- | --- |
| XL | [8](results/xl-8step-base.json) | [16](results/xl-16step-base.json) | [8](results/xl-8step-residual.json) | [16](results/xl-16step-residual.json) |
| Ultra | [8](results/hd-8step-base.json) | [16](results/hd-16step-base.json) | [8](results/hd-8step-residual.json) | [16](results/hd-16step-residual.json) |

## Does the prompt select the intended concept?

The [frozen test set](diffusion/expand/check/holdout-labels.json) contains 179 prompts. With the compiled XL parser, 103 of 154 concrete prompts selected the requested primary label. Another 20 selected an accepted close alternative. That makes 123 of 154 under that rule. Of the 175 positive prompts overall, 137 were accepted. The four blank controls stayed blank. This is a small authored test of **label selection**, with no measurement of whether a scene looks good. See [all decisions and misses](results/semantic.json).

The final dictionary contains 36,897 main entries and 124,405 fallback entries. Most of the latter are spelling variants. A final set of 3,951 additions links animal, food, geography, hobby, people and symbol terms to 511 existing labels. These additions left the 123/154 result unchanged. Direct tests of registered aliases and language tags check compilation consistency, and cannot estimate the probability of understanding any random sentence.

## Which compiler should build the font?

The optional [Blood microbenchmark](experiments/blood/README.md) measures a single projection operation. It uses 4,096 real, distinct Ultra feature rows. All four kernels produced 3,145,728 identical bytes. Median on this Windows machine was approximately 942 ms for the old JavaScript loop, 86 ms for the packed JavaScript version, 47 ms for a direct Blood port and 12 ms for the optimized native vector loop. Node and native timing scopes differ slightly, in particular around allocations. Results depend on CPU and machine load.

The new JavaScript path checks the maximum lane sum, packs four 12-bit accumulators into an exact 48-bit integer, and shares sums across small groups of binary inputs. A scalar fallback handles other tile sizes and larger coefficients. In a paired run, a full Ultra compiler invocation on a development revision took 11.6 seconds with the original path and 3.7 seconds with the improved path. Both emitted the same font bytes. That comparison excludes the separate diagnostic parser build and HTML bundling. We kept the compiler portable and the native experiment separate.

## Which instructions speed up playback?

The shaper spends much of its time traversing neighborhoods. We marked non-state glyphs with `GDEF` so vertical lookups can skip metadata. We folded the four-bit state into its context, selected cumulative probability rows with class-based lookups, and avoided unnecessary object alignment work. No native code runs in the font.

We alternated the old and new builds over nine prompts, comparing the emitted colors, locations, complete noise values, conditions and internal states. All paired results matched at steps 0, 8 and 16. The following medians time only a warmed `hb.shape` call in HarfBuzz 15.0.0 on this machine. They exclude font loading, browser layout and painting. The two builds precede the last dictionary addition. Their exact hashes and timings are in the linked reports.

| Edition | Noise | Step 8 | Step 16 |
| --- | ---: | ---: | ---: |
| [XL](results/speed-xl.json) | 131 → 115 ms | 353 → 163 ms | 596 → 216 ms |
| [Ultra](results/speed-hd.json) | 251 → 209 ms | 753 → 324 ms | 1,295 → 437 ms |

To time the version on your machine, run `python diffusion/engine/speed.py hd --timeline` after compilation. Add a second model directory of the same resolution to verify paired states. Use a new output path with `--output` to retain timed samples.
