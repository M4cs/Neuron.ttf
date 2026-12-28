# Matched category follow-up

This is a private, offline continuation of Vista. Its purpose is to separate the effect of revising the photo mix from the additional effect of explicit shape and feature matching. All weights and outputs remain under `E:/Glyphs/Neuron-Research/vista/refine`. The original Vista and Petals checkpoints remain read-only. No weights are exported into a font in this comparison.

## What motivated the two arms

A separate, frozen 15k camera panel contains 40 common seeds for all 19 classes. By 15k, the scheduled counts for cat, dog, car and sunset were 46,606, 46,539, 46,607 and 46,894. The expected conditional counts are 86% of those totals. The exact realized baseline label-drop counts were never logged. For cat versus dog, the raw class vector distance was 94% of the median among pairs of new classes. After the time-conditioned feature modulation the ratio was 82%. The generated median RGB distance was only 16.71 against 60.39 across new class pairs, and the corresponding 12 × 8 gradient distances were 8.03 against 20.35. These are paired output differences, not semantic correctness measurements.

The descriptive framing check took one training photograph per connected source group, up to 36 per target class in a deterministic random order. At 96 × 64 pixels, the manual rubric found both eyes and nose clearly visible at medium to large scale in 10 of 36 cat images and 8 of 36 dog images. Eight of 36 car photos showed a legible side or three-quarter view. Twelve of 36 bird photos showed a clear perched profile. This is a small single-reviewer audit. The letter codes and frozen ratings are in `framing.py` and `framing.json`. The credit-bearing reference sheets are private. The visible compositions motivated the additional framing screen.

## Data and audit

The original 1,212 held photos retain their array indices, split, identity, order and resized RGB digests. The Commons sources gained 1,514 training-only photos. The focused set changes 863 training crops relative to that expanded set. The 19-label order stays unchanged. Framing scores remove 125 car, 15 cat, 16 dog and 10 bird photos below 0.7. The retained 5,612 Commons records and 3,125 flower records are the only selected training inputs. The ranking model and crops were developed on training data. Missing creator metadata limits author-disjoint claims. This experiment reuses the original holdout for measurements. A new, independently sampled holdout would strengthen the comparison.

The target cohorts contain 547 cat, 421 dog, 304 car and 502 bird photos. Each 56-photo batch contains 28 target slots, 14 other new-class slots and 14 flower slots. A 0.5–1.5 framing weight is applied within group caps, then each image is bounded at three times its class-uniform share. Across 672,000 slots, 40 duplicate non-target draws were reassigned to otherwise-unseen members of the same class, preserving class counts. Both runs use the resulting byte-identical schedule. Scheduled draws count photo exposure. Conditioning labels are dropped independently in 14% of training examples and the realized counts are logged by class.

The ordered Commons test record and pixel digest is `627ec983945075cc0a2246ab5be6ffae0c5e0160c71afbbe6340c119655ad5bc`. The selected Commons training-pixel digest is `2ea00fafa5a80df62353a9ce6681aee3140d7ae260724ee9c66cb2ba28659548`. The matched schedule digest is `399bb425c6b507f159141c2e1e5fb19c4b23197555e810ba9da5627e98d8674a`.

For a separate unpaired experiment the CLI can read `--dataset ready`, `expanded` or `focused`. An optional `--manifest` JSON file can specify `include` and `exclude` arrays of training record identifiers. The loader rejects held IDs, unknown IDs and cohorts missing a class. The locked comparison uses the entire eligible focused cohort with no manifest.

## Objectives

Both arms begin at the final Vista EMA and run for 12,000 updates with the same optimizer, learning-rate schedule, seed, modest framing jitter and guidance dropout. They retain the earlier Vista predictions on labeled examples outside the four targets with a 40% velocity consistency term. The remaining part uses direct velocity supervision. The null branch is free to adapt. We compare the EMA from the final update in each arm.

**Control1** continues velocity training with the new data and the replay term.

**Focus1** applies the same objective and adds two terms on conditional target rows. The weight rises from zero at noise time 0.18 to one at 0.34, stays at one through 0.68 and falls to zero by 0.88. The first term compares centered luminance and its local differences at 24 × 16 and 12 × 8, weighted by 0.020. The second matches normalized spatial activations of the independently trained classifier at the same grid sizes, weighted by 0.018. The classifier is frozen. Its final classification layer contributes no loss. Clean photos provide training targets only. Generation uses a class and initial noise.

Because the classifier features enter one objective, scores from that classifier cannot be independent evidence of improvement for Focus1. The coarse shape error also directly reflects that objective. Additional camera screening and direct review of matched images are useful.

## Replication

Use the environment in the main README. Start from the exact source snapshots and previously prepared private data. A fresh output location is required for fitting. The scripts refuse to replace frozen states. No source files, checkpoints, credits or arrays are downloaded. All handoff paths are local.

```text
python -B diagnose.py
python -B framing.py
python -B framing.py --review
python -B refine.py --audit --dataset focused
python -B refchecks.py focused
python -B refinputs.py
python -B refeval.py --plan
python -B refine.py --pilot
python -B refine.py --fit --name focus1 --mode features
python -B refine.py --fit --name control1 --mode control
python -B refeval.py --preview focus1
python -B refeval.py --preview control1
python -B refeval.py --sample
python -B refeval.py --compare
python -B refreport.py
python -B refeval.py --audit
```

The read-only diagnostic needs the parent experiment's original camera samples at `camera/lumen/c15`. That diagnostic has no role in model training. The disposable paired pilot verifies both loss branches, the noise and dropout traces, finite gradients, and frozen teacher and probe weights. No pilot weights are retained.

In a GPU session use `m = varvista.load(varvista.OUT / "refine" / "focus1" / "teacher.pt")` or substitute `control1`. The usual `draw`, `estimate` and `initial_noise` calls work without changing the label order. The paired evidence under `refine/paired` uses the same preselected 32 seeds and three guidance settings as Vista. The confidence intervals describe paired resampling across source groups. They do not account for holdout reuse or variation across independent training runs.

## Recorded outcome

Both 12,000-update runs completed. Their 123 logged random-stream checkpoints matched, as did per-class dropout counts. Of the 672,000 draws, 94,093 labels were dropped. Across the target classes the realized rates were 13.84–13.97%.

| Metric | Base | Focus1 | Control1 |
| --- | ---: | ---: | ---: |
| Medium-noise velocity error on 191 held target photos | 0.05810242 | 0.05809612 | 0.05805084 |
| Medium-noise centered luminance and edge error | 0.1032665 | 0.1032528 | 0.1031509 |
| Velocity error across all 1,212 held photos and five noise levels | 0.09291135 | 0.09293736 | 0.09292023 |
| Median cat–dog RGB distance for matched seed and guidance | 16.03 | 14.27 | 13.71 |
| Maximum transformed training similarity for 384 target samples per arm | 0.89139 | 0.87293 | 0.87493 |

The predeclared target comparison was unfavorable to the extra losses. Focus minus Control velocity error was +0.00004528, with approximate 95% interval +0.00003309 to +0.00005951 across 129 held source groups. The absolute difference is very small. Coarse shape error also slightly favored Control. The median per-image RGB distance between the continuations was 2.24 on a 0–255 scale, versus 9.51 between Base and Control. No target sample exceeded the pooled held 99th percentile in the 12-view search against 9,377 unique source crops. This test examines near matches only.

The independent camera pipeline used a separate, predeclared set of 64 noise seeds per class, guidance 2.5 and 36 steps. Its 31-way recognition model belongs to the same family used in data screening and crop selection, so its scores remain approximate. The paired target changes from Base were +10.94 percentage points for both arms. The 95% seed-resampling interval for Focus minus Control was −2.34 to +2.34 percentage points.

| Recognition matches | Base | Focus1 | Control1 |
| --- | ---: | ---: | ---: |
| Cat out of 64 | 0 | 2 | 2 |
| Dog out of 64 | 0 | 0 | 0 |
| Car out of 64 | 12 | 36 | 37 |
| Bird out of 64 | 11 | 13 | 12 |
| Four targets out of 256 | 23 | 51 | 51 |
| Flowers out of 320 | 291 | 283 | 282 |
| Other categories out of 640 | 405 | 357 | 359 |
| Overall out of 1,216 | 719 | 691 | 692 |

The largest target gain was for cars. Cat and dog anatomy remains unresolved. The original teacher retains better aggregate recognition and slightly lower aggregate held error. Nothing in these results establishes a benefit from the added feature and edge losses. Reproduce the paired descriptive checks with `python -B matched.py`. The camera branch is read-only and uses the separate local records at `camera/lumen/held`. It verifies checkpoint and plan identities before reporting the camera summary.

### Private evidence

- The comparison report is at `E:/Glyphs/Neuron-Research/vista/refine/paired/report.html`.
- The paired digest manifest covers 79 files. Its SHA256 is `d3660d7bd5c597e18cea2ae58c18e3e0f01b372a8666bab24620eda1ce6bc656`.
- Focus1 finished in 812.92 seconds. Its checkpoint SHA256 is `1e1f963f0982d208ec1af55feafa6a2c247daea098f0183246a8d748b66ef70e`.
- Control1 finished in 554.62 seconds. Its checkpoint SHA256 is `efd6e9afe7b0d14d23501990e4211df2521e2bf6e27eeb26decf622467b4907f`.
- The GPU was shared. Timing differences do not measure the overhead of either objective.
