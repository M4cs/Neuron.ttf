# Wide photographic student

For the released, fully refitted Harbor 85, start with [the release and repeat run](WIDE-TRAINING.md). The protocol below also covers earlier additive and synthetic tests.

This experimental compiler keeps Harbor's existing 19 subjects and their 608 starting modes. It appends new subjects using neighborhoods sampled by an offline teacher. The resulting 192 × 128 TrueType font takes the same prompt and noise as Harbor. A single face runs the word recognizer, region choices, 16 local masked steps and learned decoder in OpenType. No website or public model is changed by these commands.

## Inputs and isolation

Use the saved private research volume. The default `NEURON_STORE` is `E:/Glyphs/Neuron-Research`. The public-facing source alone cannot produce this checkpoint. The fit needs `camera/lumen/harbor` including its original proof records, `camera/lumen/centers.npy` and the frozen training-time enhancer `camera/magnify/up.pt` with its receipt. The fixture also reads the original 96 × 64 teacher neighborhoods under `camera/lumen/ambient56`.

The Python environment needs NumPy, SciPy, threadpoolctl, Pillow, uharfbuzz, fontTools and PyTorch with CPU support. Run in `diffusion/varphoto` with the same project package paths as the Harbor reference. Node 22.22.0 was used for the compiler, including `node:module` synchronous loader hooks. The default run uses two CPU threads for the training-time enhancer and nearest-center queries.

A private teacher bank is one directory with these inputs.

* `samples.npy` is RGB uint8 in order [class, slot, appearance, perturbation, height, width, channel]. Two appearances per slot each have eight local perturbations. Spatial dimensions can be 64 × 96 or 128 × 192. Each appearance should have a coherent subject and composition across its eight observations. Differences between appearances should reflect actual independent designs or scenes. Avoid repeated copies of one sample. Use training responses only.
* `classes.json` is an ordered list of newly introduced class names or objects. It may also be an object containing that list under `classes`. The first 19 subjects are already in the parent. Optional `slots` selects how many leading slots to fit. Unused padded slots are ignored. Optional `aliases` supplies extra single-word forms. Slots are local to each label, so a visually difficult class can receive more modes.
* Optional `cues` maps a name in Harbor's 32 cue concepts to one finite score per slot. Higher means a better fit. Extra score entries for unused slots are ignored. Photometric scores are estimated from training means when omitted. Missing semantic scores keep the default selection. A cue can reweight modes that already exist. It cannot invent a camera angle or a pose.

A two-class example with a rectangular bank containing at least four slots per class follows.

```json
[
  {"name":"bear","slots":4,"aliases":["ursidae"],"cues":{"snow":[0.2,0.8,0.1,0.3]}},
  {"name":"bicycle","slots":3,"cues":{"city":[0.9,0.1,0.2]}}
]
```

Run a fresh fit, then the more expensive retention checks on the same directory.

```powershell
& ./PhotoStorage.ps1 -PlannedGiB 1
$env:NEURON_PHOTO_PROFILE = "lumen"
python -B -X utf8 -u wide_native.py --bank E:/Glyphs/Neuron-Research/broad/new-bank --out E:/Glyphs/Neuron-Research/broad/new-fit --test standard
python -B -X utf8 -u wide_native.py --verify-only --out E:/Glyphs/Neuron-Research/broad/new-fit --test deep
```

The absolute output directory must be new and below the `broad` directory. A relative output name goes under `broad/native-test`. Both the model build and named verification receipts refuse to overwrite a prior result. Source data, additional teacher manifests and source notices must be preserved independently. The bank can supply full `TF-FLOWERS-CREDITS.txt`, `COMMONS-CREDITS.txt` and `LICENSE-Metadata.txt` beside the sample file. Each supplied UTF-8 document must contain the original Harbor credits as a block. The compiler copies each complete file once, without concatenation. It records and checks its hash. Missing files fall back to the parent copy. Verify the attribution and license coverage of the actual additions before sharing a model. A `STRESS-ONLY.txt` marker identifies synthetic test banks in the receipt and model name.

## What was fitted

The original palette, 12,288 output patches, spatial prototypes, local score tables, six regions and 16 reverse steps are frozen. For each new mode, separate region memberships depend on the two sampled groups and their local color statistics. Soft memberships give six pairs of conditional means. A smoothed joint estimate connects each odd region to its two neighbors. The center region informs both outer regions. Aligned group identities keep the two looks consistent across bands. `wide-plan.json` records effective support, counts of distinct training samples in each branch, pair differences and source hashes. These are diagnostics. A large effective support does not establish independent subject designs.

The original CPU-compatible enhancer expands 96 × 64 means during fitting. Full-size means bypass it. The endpoint repair and local 3 × 3 smoothing project four neighboring state pairs onto the same learned dictionary of 4,096 spatial conditions. A CPU KD tree finds the nearest center using Euclidean distance. The entire fitting stage is offline. Old `clusters.u16` is an exact byte prefix of the larger table. All original by-scene distributions, bridges and region conditionals are checked for equality.

`wide_terms.py` supplies the authored vocabulary, known compounds and dual-role location logic. Some new subjects overlap an older cue. For example, lake can become a standalone subject, while "a bear near a lake" can use the water cue. `changedWords` records spelling changes. The first recognized subject and one cue define the supported grammar. Unsupported words may be ignored. The fixed parser positives and negatives measure recognized roles separately from visual quality.

## Why it fits

The previous compiler emitted four large groups of contextual subtables with one entry per possible node. The new compiler replaces them with exact grouped and factored lookups for this binary six-region architecture.

1. Left conditional distributions reuse an identical within-mode decision vector whenever possible. A second pass restores the current mode's node ID. The right conditional reads the central node with a direct table.
2. A temporary marker identifies just the first even node. The font duplicates it at the wraparound position with one dispatch and restores its ID.
3. A neighboring right state contributes one bit. That bit and the odd quantile select a column in the original 2 × 2 × 32 bridge table. The left node selects the row.

These changes add three ordered GSUB passes to packing mode 3. They operate only during this compiler run. No original compiler files or frozen outputs are rewritten. In this model the glyph count is 26,282 plus 34 per subject and 35 per starting mode in pack 3. Pack 4 reuses the field alphabet, reducing that last cost to 15, at the expense of 16 more passes. The current compiler's own 5,300 lookup guard becomes the main limit when pack 4 is used. The wrapper bounds the sum of all starting modes at 1,172. For 47 added classes, 8 paired slots per label leaves a margin. Use `--slots` to cap every added label or set individual counts in the manifest. A count of 8 gives up to 16 paired looks per new class. The number of visually distinct successful images may be lower. For the neutral prompt, slots are selected by reducing the 32 available selector values modulo the slot count. Four and eight divide 32 exactly. With twelve slots, the first eight each receive three values and the last four receive two each.

## Verification and negative controls

The fixture deliberately reuses old teacher response neighborhoods as placeholders under extra class names. It tests capacity and native execution only. Never display it as evidence that the new requested objects were learned.

```powershell
python -B -X utf8 -u wide_native.py --fixture 47 --slots 8 --out trial-47-repeat --test standard
python -B -X utf8 -u wide_native.py --verify-only --out trial-47-repeat --test deep
```

The original 19-subject 608-mode Harbor build measured 46,638,532 bytes. The isolated factorized compiler under the same original labels measured 46,321,604 bytes. A 66-label fixture with 984 modes and the expanded grammar measured 66,135,852 bytes, 62,966 glyphs, 4,524 lookups and 214 passes. The ordinary compiler rejected a 750-mode 50-class shape test with a header offset requirement of 20,848 bytes and only 18,997 available. This is a layout limit in the original compiler, separate from the formal glyph-count bound.

The standard 66-label fixture verification matched 240 final-font and trace stages against numerical inference. The selected 19 legacy proof frames also matched their saved RGB references. The test included 95 positive language probes and 24 negative parser-only controls. Median native final-font shaping time across the test was 77.64 ms on the test PC. The 96 × 64 two-addition smoke bank matched 95 stages. An additional 192 × 128 fixture with three classes, variable 3, 4 and 2 slots, supplied aliases and cue rankings matched 98 stages through pack 4.

The `trial-47a` deep verification matched 873 of 873 font and trace stages, including all 323 saved parent frames and every one of the 376 new starting slots. Median native shaping took 75.688 ms on the test PC and verification took 130.89 seconds. The receipt `broad/native-test/trial-47a/verified-deep.json` has SHA-256 `5c1bdf85568301a3398a60877f6edfa5f038c63be12dadda353eb9f2f7da1290`.

The upper capacity stress check `trial-47p4a` used 47 added labels with 12 paired slots each. Pack 4 handled 1,172 modes, 46,106 glyphs, 5,288 lookups and 230 passes in 74,875,540 bytes. All 240 standard stages matched. This leaves only twelve lookup positions within the writer guard. Median native shaping took 116.064 ms during concurrent CPU work. Timing across these runs is indicative only.

The `trial-70p3a` stress check used the exact class names and full notices from `broad/data-1`. The response data were still old placeholders. All 255 native and trace comparisons passed, including all 19 original final outputs and 102 positive phrases. The parser also rejected 24 unknown-subject controls. It recognizes 300 noun spellings, 160 cue spellings, 9 compounds and 9 dual-role locations. The 1,016 starting modes fit in 64,222 glyphs, 4,652 lookups and 214 passes. The fixture size was 67,821,928 bytes. Median final-font shaping took 90.378 ms on the test computer. Reproduce this parser and capacity check from `diffusion/varphoto` with the following Python code.

```python
import wide_native as w

index = w.ROOT / 'broad/data-1/index.json'
tags = w.read(index)['classes']
w.check(tags[:19] == w.labels() and len(tags) == 70, 'Unexpected proposed labels')
out = w.LAB / 'trial-70p3-repeat'
rows, batch, p = w.probe_bank(51, 8)
for row, name in zip(rows, tags[19:], strict=True):
    row['name'] = name
p.update(fixtureLabelSource=w.sha(index), notices={
    k: w.full_notice(k, (index.parent / k).read_bytes()) for k in w.NOTICES
})
with w.threadpool_limits(limits=1):
    w.build(out, rows, batch, p, threads=2, bank_dir=index.parent)
    w.validate(out, 'standard')
```

The full-size `bank-192b` synthetic fixture verified 98 of 98 stages after adding all three notices from `broad/data-1`. The three output notices matched those input files byte for byte. A truncated replacement failed validation. The final and trace fonts, model metadata, prior and spatial table were identical to `bank-192a` before the expanded notices. An older synthetic model without the optional notices also passed a 23-stage smoke check.

`--test deep` checks all 17 legacy frames for each of the 19 inputs. It also exercises every new starting slot, two full new trajectories, paired seeds and the installed parser tests. `LatentTrace.ttf` verifies each sampled patch ID directly. `Latent.ttf` verifies actual color drawing, positioning and decoded indices. `verified-deep.json` stores compact hashes. The paired seed check compares seeds 0 and 64, which deliberately change the middle quantile. That test does not estimate how often arbitrary seeds change the image. Browser, source-similarity, prompt fidelity and independent seed-diversity evaluation still belong to each real candidate.
