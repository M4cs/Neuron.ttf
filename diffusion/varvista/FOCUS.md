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
