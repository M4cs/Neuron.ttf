# Harbor and specialist font retention

This audit tests whether splitting one verified photo model into subsets changes the picture when both fonts resolve the input to the same controls. It also checks how often the grammar changes what those controls mean. It cannot measure the quality of a different training corpus.

## Run

Use the local photo store, original Python dependencies, and fresh output directory. Each font must have a matching standard or deep verification record. No GPU or network is needed.

~~~powershell
$env:PYTHONPATH = (Resolve-Path -LiteralPath ../../../packages).Path
$env:NEURON_PHOTO_PROFILE = 'lumen'
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
& ./PhotoStorage.ps1 -PlannedGiB 0.1
python -B -X utf8 -u wide_retention.py --general harbor85-8 --animals animals8 --scenes scenes8b --out retention8
python -B -X utf8 -u wide_retention.py --general harbor85-16 --animals animals16 --scenes scenes16 --out retention16
~~~

Read summary.json under broad/retention8 or broad/retention16. The default run uses the eight-slot models. The sixteen-slot command is a repeat protocol. Each domain JSON holds detailed records and per-input measurements ordered as general then specialist. The script verifies font, trace, prior, conditioning field and shared component hashes before testing. It creates no images or new model builds.

## Interpretation

Per-class checks remove the subject's numeric offset from slot references. They compare every source record, all four 64 × 96 address planes in every slot, center and flank transitions, all 32 selector entries in every cue and default row, and activation of each cue relative to the default. The two unused off-diagonal planes are included. The compact font exposes only two learned compositions per slot. The global plane count and absolute glyph IDs vary with vocabulary. The audit checks both coordinate ranges within each model, compares the normalized geometry and verifies the actual offsets through HarfBuzz.

The grammar test maps every spelling to its subject or cue label. It separately records dropped names, changes in word roles, compound names and location rules. It tries every subject with every cue spelling or location word in both word orders. These synthetic tests are intended to expose ambiguities. They are not representative of natural-language usage. A cue is called active only if it changes the distribution over slots. This says nothing about whether a person would see that cue in every generated picture.

For each shared subject, render the plain noun and one unambiguous supported cue, if available. Choose a deterministic tape that demonstrates a change in the selector for that cue. Extra probes cover omissions, ambiguous phrases and multiple nouns. A phrase lacking a recognized subject in either model is listed separately and never counted as an equal result. Each model constructs its own full input string. Compare the complete input hash, normalized parse, selected slot, reference latent tokens and actual final RGB pixels. The existing native reference validates every shaped output, its coordinates and decoded colors.

Reported timings are warm HarfBuzz shape calls. Three warmups precede each domain and model. Each matched pair runs twice in alternating order. No time is charged for loading, input generation, Python decoding, browser presentation or network transfer. The exact results are hardware- and load-dependent.

## Eight-slot comparison

For Harbor85-8, Animals8 and Scenes8b, all 520 shared style slots, 3,965 cue or default rows and 249 subject spellings agreed. The models used identical transfer fields, regional rules, learned posterior, decoder and palette for each shared class. The specialist address spaces omitted 20 classes between them. All 159 matched parses had identical tokens and rendered pixels over 165 input pairs in total. Six cross-domain or ambiguous phrases changed interpretation. Four further probes were unavailable in one font. Each native pair was repeated twice, making 660 timed renders. These numbers do not include warmups.

| Domain | Font | Bytes | Warm median ms | Warm p95 ms |
|---|---|---:|---:|---:|
| Animals, 99 pairs | Harbor85-8 | 29,598,312 | 71.28 | 83.57 |
| Animals, 99 pairs | Animals8 | 22,751,632 | 82.73 | 94.63 |
| Scenes, 66 pairs | Harbor85-8 | 29,598,312 | 71.71 | 85.74 |
| Scenes, 66 pairs | Scenes8b | 19,328,256 | 81.70 | 92.21 |

The two specialists together reach 65 of 85 nouns at 42,079,888 bytes. Each is smaller individually, but warm shaping took longer here. File size alone does not predict shaping speed. This is a local HarfBuzz 15.0.0 result.

Examples of changes or silent fallback include the following.

* “a fox in snow” and “castle in snow” activated a dedicated selector in both relevant fonts.
* “night forest” parsed as a forest with the night cue. In this build it selected the ordinary forest distribution in both. The word “dark” did activate a distinct distribution.
* “forest fox” chose a forest in Harbor and a fox with a forest cue in Animals. “a wolf at sunrise” selected the sunset cue in Harbor. Animals recognized sunrise as its own cue but did not have an active sunrise selector for the wolf.
* The scene specialist omitted bus, bicycle and wolf. As a result, “a city bus”, “a mountain bike”, “a wolf in a forest” and “a bicycle on the beach” selected city, mountain, forest and beach respectively.
* “a pelican riding a bicycle in a rainbow valley” selected pelican, with an inactive mountain cue, in both models. Equal pixels here do not demonstrate that riding or bicycles were understood.
* Animals retained all 141 animal spellings. It treated 28 former location spellings as cue-only. Several other location aliases such as coast, creek and summit disappeared. On 14,309 synthetic subject-first probes, 286 selector rows changed. Scene-domain subject-first probes had no selector changes across 8,376 synthetic cases. The preceding cross-domain examples lie outside that last set.
