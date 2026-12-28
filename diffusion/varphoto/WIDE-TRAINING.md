# Harbor 85, release and repeat run

[Live model](https://glyphs.maxbridgland.com/neuron/harbor/) · [No-script proof](https://glyphs.maxbridgland.com/neuron/harbor/proof.html) · [Original Harbor 19](https://glyphs.maxbridgland.com/neuron/harbor-19/) · [Website commit](https://github.com/M4cs/Glyphs/commit/559726046e60b9bc05e50d9b26c9ca07f7f2d096)

The offline teacher made examples. The compiler fits a compact spatial model to them, reuses the original photo sampler and patch decoder and writes an independent font. Each line contains one normalized prompt, a bar, 12,296 noise symbols and a period. A handwritten vocabulary selects one subject and one cue. The font chooses a spatial prior, refines 6,144 discrete sites in 16 masked sampling steps and paints 192 × 128 pixels. The editor prepares input and controls the PLAY axis. Its subject diagnostics do not change the line. There is no external inference call. The published TTF contains no FLUX weights.

## What went into this checkpoint

- 41 animals and 24 settings have 16 learned styles each. Another 20 subjects have four styles each. Two independently seeded centers per style make 2,240 starting fields. The fitted prior has 1,120 style slots. The 10,592 responses include local perturbations. They are correlated samples from one teacher, not 10,592 independent original designs.
- The teacher was Black Forest Labs FLUX.2 [klein] 4B at revision `e7b7dc27f91deacad38e78976d1f2b499d76a294`. Preserve `HARBOR-CREDITS.txt`, the full Commons and TF Flowers credits, metadata license and original teacher notice with each distribution. Photo-derived components and the synthetic subject examples have different provenance.
- Inputs on the private research volume are `broad/bank-harbor85-16/{classes.json,samples.npy,receipts.json}`, the bank's notices, the existing Harbor components and the detailer. The array is a padded layout. Count actual examples from receipts. Its SHA-256 is `9f2c2d670a2d0dcc4a8b2c37d6804bec302298f7e99d8d045873ab82e0794fa2`. The class manifest hash is `7195d2ea9918d6e34ec38f8153ec4d5012685793f646da2e1148c6cc0a7cf314`.
- `wide_roster.py`, `wide_animals.py`, `wide_scenes.txt` and `wide_distill.py` contain the authored subject, pose, light and cue plans and sampling procedure. `wide_frame.py` detects and removes framing artifacts in the training examples. `wide_fidelity.py` fits conditional fields. `wide_native.py` and `wide_compact.py` prepare and compile the native program with the corresponding Node modules. See [the compiler notes](WIDE-NATIVE.md) for the older additive and fixture paths. Use the retrained path below for the released edition.
- Private data and fitted weights remain on the research volume. A checkout without that store can test the downloaded TTF, web editor and static gallery through the public Glyphs repository. Repeating the fit requires the saved data.

## Repeat the fit and verify the release

Use the prepared photo environment in this directory. See [the environment notes](HARBOR.md) and [offline reproduction](REPLAY.md). Use Node with `module.registerHooks`, the existing CPU Python environment with NumPy, SciPy, threadpoolctl, Pillow, uharfbuzz, fontTools and PyTorch, plus Playwright and desktop Chrome for browser tests. Set `$web` to a checkout of M4cs/Glyphs at `5597260`. Outputs are separate from the saved build. Always choose new suffixes on a repeat.

~~~powershell
& ./PhotoStorage.ps1 -PlannedGiB 2
$env:NEURON_PHOTO_PROFILE = 'lumen'
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$web = Join-Path $HOME 'glyphs'
$bank = Join-Path $env:NEURON_STORE 'broad/bank-harbor85-16'
$tag = 'check-harbor-' + (Get-Date -Format 'yyyyMMdd-HHmmss')
python -B -X utf8 -u wide_native.py --bank "$bank" --out "$tag" --edition Harbor --threads 4 --pack 4 --fit calibrated --retrain --compact --deframe --test standard
python -B -X utf8 -u wide_release.py --web "$web" --build "$tag" --frames "$tag.npy"
$ref = Join-Path $env:NEURON_STORE "broad/demo-tests/$tag.npy"
python -B -X utf8 -u "$web/source/press/qa/harbor85.py" --kit --reference "$ref"
python -B -X utf8 -u wide_view_grid.py "$web" "$env:NEURON_STORE/broad/$tag-views"
~~~

To verify the original model with no fitting, replace the second command's build key with `harbor85-16` and skip the fit. The grid utility reads that original pinned font. Both check the TTF identity. Keeping the array local also permits browser regression tests after the teacher and source set have been disconnected.

## Measurements from 28 December 2026

A fresh CPU fit in `broad/native-test/rebuild-harbor85-6973c21` took 36.86 s from the prepared bank. Compilation took 1.71 s. The original fit took 48.48 s. These timings exclude teacher sampling. The repeat reproduced the stored center data, spatial fields, prior, TTF and trace font exactly. HarfBuzz verified 320 native frames including traces with a 69.818 ms median shaping time on the repeat. The original median was 87.399 ms. These are warm local measurements, excluding download, rasterization and browser layout.

| Artifact | Result |
| --- | --- |
| TTF | 42,646,864 bytes, 30,903 glyphs, 2,820 lookups, 190 passes |
| GSUB | 41,831,864 bytes |
| TrueType SHA-256 | `d8a266adb5b3a3e24e7b277065dd559819b1e033d2cd4b8a2775ede81485ae9e` |
| Web font | 12,513,840 bytes, `659e9d636119796a121ffe3a3bec08b3e08ebf41167b63e0e8bf636c62239a0f` |
| Gallery subset | 20 × 17 frames, all exact in Chrome on the public URL with scripts off |
| RGB bytes in example, step, y, x, channel order | `2aa0b9e3ebe699fb13f6523d9f4574df656bc5035b1b9a1044ae3ebce9328279` |
| Firefox | 51 script-disabled captures at desktop and phone widths. All sampled pixel centers matched. All pixels matched in 38 integer-scale captures. |

The web gallery uses 20 stills and 24 intermediate captures for the first six examples. The page needs no inference font for these. The proof shapes one mutually exclusive text run. The web and extracted ZIP editors passed live typing, manual mode, composition events, copy and restore, replay, text inspection and subject selection. Phone results use viewport emulation.

## Diversity and limits

For one subject, the first noise symbol selects a style and the upper bit of the fourth symbol selects a view. The first release's New view control visited only 16 of 32 allowed starting fields for the 65 larger classes. In `5597260`, the editor walks a prompt-independent seed sequence over bits 0–4 and 6. The first two seeds are 0 and 8. Pair indices progress in strides of 15 modulo 32. The fourth-symbol bit alternates. This covers the full 32 × 2 selector product, reaching all available fields in each of the 5,185 subject and cue rows. Most such rows repeat the default table or have very few choices. Coverage of control states is not evidence that all these cues produce visibly different results.

A bare subject reaches all 8 or 32 starting views. Across the first 32 outputs of “a castle”, none of the 496 pairs fell below a coarse pixel difference of 5. “A castle in snow” has two underlying views for eight seeds, even though the eight RGB hashes differ. Twelve of its 28 pairs fell below 5. This diagnostic is the root mean square difference between mean-centered 12 × 8 luminance grids. It can miss palette shifts and count camera changes. Inspect the pictures before drawing conclusions about diversity. The next useful experiment is to vary training geometry within a cue under the same slot budget and test held-out cue fidelity, framing and other skills separately.

## Private controls

- [Specialist retention protocol](wide_retention.md). Animals16 and Scenes16 share 1,040 slots with Harbor 85. For 159/159 pairs with matching interpretations the native pixels matched. Five of 165 comparable outputs changed when the smaller dictionaries lost a subject. Specialization alone did not improve these shared outputs.
- Animals16 has 41 classes, 5,984 responses and 1,312 centers. Scenes16 has 24 classes, 3,616 responses and 768 centers. Their 30,979,972 and 24,143,272 byte fonts passed 784 and 470 deep frames. The privately verified 70-subject reference has 560 centers. Keep these as controls.
- Animals + scenery pairs 632 foreground slots with 64 setting plates. The 49,286,784 byte private font passed 721 checks in its smoke panel. In the 30-case cross panel, 29 used separate fields and one used an existing joint view. These are structural checks. Independent asset selection does not measure contact, shadows or object recognition. The extra offline segmentation and backgrounds were excluded from the public release.
- The field guide lives at `outputs/Neuron-Photography/field-guide/index.html` in the local Glyphs tree. Its storage is on E. It is a private launcher. It does not replace any pinned historical editor or expand the set of public models.
