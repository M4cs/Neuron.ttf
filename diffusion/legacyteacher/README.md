# Retaining broad noun coverage in a joint latent program

This is a supervised compression experiment with one supplied illustration per canonical noun. The goal is to find out what one font can retain from the legacy teacher alongside learned action and landscape controls. Noun identity and placement are finite authored controls. Each noun has an aligned grid of local latent conditions. The student has a shared denoiser and visual decoder. This setup provides no basis for zero-shot claims about unfamiliar English or independently invented silhouettes.

## Intake and rights

The inventory includes 550 Microsoft Fluent UI Emoji Flat illustrations and 541 project-authored Studio illustrations. The latter include the toad and the red panda. `provenance.jsonl` links every label to its source ID, source family and indexed training illustration digest. `audit.json` records the source digests. The first 1,099 labels are verified against the local, pinned Iconify Fluent Emoji Flat 1.2.6 archive and the project Atlas vocabulary. The other approved IDs are verified as Studio in the expansion inventory. The local WordNet 3.0 archive contributed to the original vocabulary. No geographic database is copied. Terms from the fallback dictionaries are excluded from this intake.

Preserve the full Microsoft MIT and Princeton WordNet notices in `notices/` with distributions of the derived work. The original private project supplies no new public license. The upstream project describes its sources in diffusion/expand/SOURCES.md. Only selected generic imagery is included here. Selection combined explicit category and spelling lists, parser checks, and a visual review of generated sheets. Additional conservative exclusions in omissions.txt cover symbols, device shapes and low-specificity illustrations. This is an engineering intake audit. It does not purport to clear rights.

## Data

| File under out/ | Shape | Meaning |
|---|---|---|
| rows.jsonl | 1,091 | Zero-based ID, one-based Ultra ID, natural prompt, strict standalone spellings, category, placement, family and support |
| foreground.u8 | 1091 × 64 × 96 | Isolated per-cell mode from ten aligned Ultra samples |
| foreground2x.u8 | 1091 × 128 × 192 | Exact nearest-neighbor 2× repeat of the target above |
| codes.u16 | 1091 × 32 × 48 | Little-endian motif IDs, with zero denoting transparent |
| centers.u8 | 1024 × 4 × 4 | Most probable symbol for each site in each motif |
| probabilities.f32 | 1024 × 4 × 4 × 17 | Little-endian posterior frequencies, conditioned on the motif |

Palette indices 0–15 use the joint codebook. Index 16 is transparent. The larger target contains no additional detail. `anchor` is median occupied x among the lowest 3% of ink positions, paired with the bottom of the occupied box. `center` is the ink centroid. Coordinates are normalized. Box endpoints are exclusive at right and bottom. The default placement split is 459 ground, 490 table, 65 sky and 77 water.

The compact numerical teacher applies the released 16-step integer reverse kernel to the official tape with ten fresh development seeds. For each selected spelling, `native.py` runs the unmodified Ultra font once with a rotating seed, explicit fixed shot and no scene. All 1,166 full native runs agreed on subject, frame, all eight fields, placement and the accelerated teacher's symbols across 7,163,904 cells. `native.jsonl` records exact input and symbol hashes. This is a rotating spot check over seeds.

The mode uses the nearest unibank palette entry in OKLab. A lexical hash assigned each label family before sampling. Weighted farthest-first initialization and Lloyd fitting used only 923 training labels. The codebook received 7,423 distinct training patches. Another 734 patterns occurred only on the held side. Each assignment stores a training frequency posterior over the four native points and 17 colors, repeated exactly at 2×. All 1,024 codes are used, and 66.65% of the full grids is the clear code. Encoded grids occupy 3,351,552 bytes before compiler packing. The intended runtime route is noun control to learned local conditions, existing joint fusion, shared reverse steps, shared visual decoder and native glyph placement. The GSUB compiler is separate from this experiment.

## Isolation and semantic checks

Held-family ink matched 98.03% and the hard matte IoU was 1.0 on 168 labels. There are 1,091 distinct foregrounds, code grids and hard decoded images, but only 1,055 distinct mattes. Five duplicate-matte groups cross the lexical split. The 160 held labels without an exact training matte still match 98.026% of ink. This split concerns patch compression only. Each held label has its own supplied teacher control. The mean mask IoU between aligned ten-seed draws and their mode is 99.978%. This confirms stability and exposes negligible structural diversity.

Legacy Parser.ttf was tested on 18,656 combinations of the 1,166 spellings, eight scene phrases and two color modes. There were 16,275 strict control matches. Another 2,325 used the explicit moonwood scene alias for “a forest at night” instead of separate forest and night. The 56 remaining mismatches include alternate leads for person mage, star, crane bird, star fruit, blue bird, blue gem and blue gem stone. See parser-errors.jsonl for every route other than exact. Do not equate these routing failures with independent visual labels.

The new high and low compact Selector.ttf programs both selected the expected actor and world for 65,352 tests each. Every retained form, plus red apple, appears with four bare articles and all 52 canonical setting/view phrases. Style and article rotate across the explicit settings. Person mage, star, crane bird and star fruit now pick the expected IDs. The three generic blue modifiers have no valid standalone route in this grammar. The full model panel below uses canonical bare prompts.

## Paired native program results

`PROTOCOL.md` fixed the measurements before predictions. `pilot/expanded.png` alternates isolated target and hard reconstruction. `pilot/lextrial-contrast.png` alternates the target on a matched blank with its paired native font prediction. The third row includes difficult thin objects. The compiler generated all 1,091 canonical nouns and their exact blank controls with tape 0. Both sizes use the same latent sequence.

| Test | 192×128 | 96×64 |
|---|---:|---:|
| Exact foreground ink | 94.80% | 95.30% |
| Visible mask IoU | 97.44% | 97.58% |
| Boundary F1 | 98.37% | 98.63% |
| Squared OKLab error recovered against blank | 92.84% | 93.76% |
| Changed pixels among intended background | 0.69% | 0.67% |
| Paired teacher retrieval | 1,091/1,091 | 1,091/1,091 |
| Blank control retrieval | 1/1,091 | 1/1,091 |
| Mismatched noun passing weak presence | 18.52% | 18.24% |

The weak presence rule passed every matched case and many mismatched pairs. Thin details in sewing needle, paperclip, knot and ring were difficult. A scene can contain an oversized isolated portrait with perfect retrieval. This study checks fidelity at known framing against the literal supplied target and matched background. It does not measure semantic understanding, depth, contact or human recognition. Color retrieval can distinguish images with identical masks.

## Reproduction

Use a scratch copy, Python 3.11, NumPy, uharfbuzz and Node 22 or later. Set LEGACY_DIFFUSION and LEGACY_SUITE as described in ../legacycoverage. The original release tree, legacycoverage code, sibling joint codebook, caststudy sheet helper, and compiled lextrial panels are local dependencies. No network is involved. The full raw extraction remains outside the inclusion list.

```
python -B teacher.py --all
python -B curate.py --inspect
node intake.mjs
python -B curate.py
python -B distill.py --all
python -B native.py
python -B audit.py
node proof.mjs --all
python -B selector.py lextrial
python -B readout.py --check
python -B readout.py lextrial
node joint.mjs lextrial
```

Inspect sheets before changing the explicit intake lists. Check the preserved snapshot with `node verify.mjs`. Regenerating the dictionary on a different BLAS implementation may resolve near ties differently. The stored arrays and file digests fix the exact teacher used for this run.
