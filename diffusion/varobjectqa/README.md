# Can the font give a wizard a blackberry?

[Wizard proof](trial-varstudent/wizard.png) · [Other interactions](trial-varstudent/examples.png) · [Three seeds](trial-varstudent/variants.png) · [Count controls](trial-varstudent/counts.png) · [Color controls](trial-varstudent/tone.png)

Ultra draws a purple fruit with a green top near the wizard's mouth. It looks like a bunch of grapes. Replacing blackberry with apple changes 293 of 6,144 pixels at seed 0107. All changes fit a 19 × 19 region. Dropping the food gives a slice of pizza. Dropping the verb places the two objects side by side. These are flat layouts. They provide little evidence of gripping or chewing.

Varstudent reads the wizard, eating and blackberry tokens individually, then selects the specialist **wizard eating noodles**. Apple, blackberry, blank food and all other wizard food substitutions produce identical final pixels at each fixed seed. Holding a blackberry gives the wizard a glowing crystal. Both programs can draw the isolated fruit.

## What the frozen tests measure

[panel.json](panel.json) fixed six actors, four verbs and 18 verb/object pairings before model inspection. We used seeds 0107, 0000 and 0031 in each model. Each of the 108 combinations has an actor-only control, a verb deletion, a food or object deletion and a cyclic substitution. Additional controls isolate number, color, wording and location. Deduplication gives 318 unique texts × 3 seeds = 954 native renders per font. This is a targeted regression panel. The project team knew the new wizard example. The controlled prompts share actors and objects, so their counts are descriptive.

| Main prompt family | Cases | Ultra matching roles | Varstudent matching roles | Ultra changed after swap | Varstudent changed after swap |
|---|---:|---:|---:|---:|---:|
| Eating | 108 | 108 | 18 | 108 | 6 |
| Holding | 90 | 54 | 18 | 90 | 42 |
| Drinking | 72 | 18 | 0 | 54 | 0 |
| Riding | 54 | 54 | 36 | 54 | 36 |
| **All** | **324** | **234** | **72** | **306** | **84** |

A matching role means the selected actor, action and object all agree with the request. Both engines select the right actor for all 324. The same role counts per seed are 78/108 and 24/108. Fixed noodles count as a correct object for a noodle request, even if the font draws them for every food. Cycling and vehicle-specific sitting or driving count as riding. Generic beverages are distinct from the requested drink. Sheltering under an umbrella and reading a book are separate actions from holding. Relaxing these two holding cases and allowing generic drinks for sipping gives 288/324 and 84/324. “Drinking coffee” and “drinking tea” select the same hot-beverage brewing layout in Ultra. Varstudent drops the drinking interaction entirely. Its horse requests select a motorbike. Color or pose changes alone can change many pixels even while the selected object is wrong.

[All-pairs substitutions](trial-varstudent/pairs.json) compare every unordered pair of object choices within an actor, verb and seed. In the 270 food comparisons Ultra selects both intended foods, holds actor, pose, scene, camera and colors fixed and changes the output in 270 cases. Median changed area is 4.17%. Varstudent passes 0/270. 255 pairs are identical and the other 15 change the cat color with the same noodles. Across all verbs, 324/612 Ultra and 0/612 Varstudent pairs satisfy all three conditions. Some props require a different pose, so this is a strict diagnostic of independent object control. It cannot score every valid substitution.

The [quantity log](trial-varstudent/plural.csv) includes 72 seed-specific cases. Bare plurals retain one matching slot throughout Ultra. Explicit “two” emits two matching object slots with a changed picture in 72/72, often leaving the second object floating. Varstudent emits no two-object counts. The [object color log](trial-varstudent/object-color.csv) shows 15/15 independent requested object colors in Ultra and 0/15 in Varstudent. The [actor color and location log](trial-varstudent/colors.csv) shows exact actor color selection 18/18 vs 12/18. Both select and visibly change the location in 18/18. All main prompts gave three different RGB hashes across seeds in both models. This says nothing about whether the pose or design meaningfully changed.

## Evidence and limitations

Ultra uses the released Neuron.ttf at PLAY=16 with the official fixed noise string and decimal seed, read at 96 × 64. The independent Parser.ttf result and both font-internal control rewrites agree at every trial. Glyph placement and CPAL/COLR colors are read from the actual font. Candidate inputs are the raw phrase plus the official noise tape. Every candidate native 192 × 128 result agrees with the eight-step numerical sampler. The native companion Selector.ttf confirms the emitted actor and world rows, stamp IDs and available color fields. The selected object in a specialist comes from its frozen action description. An emitted secondary stamp supplies a separately routed object. Raw controls and token-level diagnostics are in [records.jsonl](trial-varstudent/records.jsonl). The lexical trace is a numerical diagnostic. These measurements assess routed choices and changed RGB cells. They do not count correct anatomy, object recognizability or physical contact.

Matrix CSV pixel values count cells with any changed channel within one font. Different native resolutions make cross-font cell counts incomparable. Bounds use half-open x0/y0/x1/y1. A missing render is recorded as −1 in comparisons. The proof generator rasterizes native arrays at integer scale. The two programs use different seed algorithms. Matching seed numbers provide reproducible within-model controls only.

## Reproduction

Run from this folder with Python 3.11, NumPy, uharfbuzz 0.57.0, fontTools and Node 22+. The local project must provide sibling latent scripts and compiled model folders in latent/detail. The default Ultra input path is ~/glyphs/Neuron.ttf/diffusion/hd/out. Set LEGACY_DIFFUSION to the project diffusion folder if it lives elsewhere. No training, GPU, web service or browser needed.

```text
node verify.mjs
python -B tests.py
python -B render.py --model varstudent --out replay-native
python -B score.py replay-native
python -B contrast.py replay-native
python -B proof.py replay-native
```

For a new model, replace varstudent, use a fresh output folder and pass `--reuse-ultra trial-varstudent` to render.py if desired. Reuse validates the panel, local Ultra files, shaping versions, trace log, every input digest and every RGB digest before reading the cached reference. The candidate still runs natively for every prompt. A fresh candidate replay with this cache reproduced all baseline candidate images and evidence byte for byte. The short `--focus` option supports render.py and score.py for just the eight wizard contrasts. For a full diagnostic, rerun the entire fixed panel.

Ultra Neuron.ttf SHA-256 is 694caef4bce2302db2f5ba7f345369701769e0cee9dbbd4455a2456893208ddb. Varstudent Latent.ttf SHA-256 is f0c564d560b83b2bdc754787a09db621ec8a136dafbd73cb15671c95c2158bb9. [checks.json](trial-varstudent/checks.json) contains all exact model identities. The included NPZ holds validated output colors for replay. The source fonts and training material stay in their original projects.
