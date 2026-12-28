# Studio and Lens audit

This CPU-only study measures how much the native font changes when individual sections of the input text change. It also searches for close neighbors in the real training photographs and in the synthetic responses used to distill the specific edition. This is a diagnostic of output diversity and similarity. It cannot establish that an output is wholly original or that no training detail was memorized.

## Running a screen

The scripts expect the existing local research drive at `E:/Glyphs/Neuron-Research/`. Each edition needs `camera/<model>/Latent.ttf`, its exact compiler outputs and the corresponding teacher `camera/<teacher>/result.json` and response arrays. The teacher metadata must match the model. Source photographs reside in `flowers/`, with the original owner split and `LICENSE.txt`. The scripts check source IDs against `camera/corpus.json` and fetch only TRAIN pixels. They use `../varphoto/numerical.py`, the shared HarfBuzz verifier, NumPy, SciPy, Pillow, fontTools, uharfbuzz and the existing Node packages `sharp` and `@resvg/resvg-js`. The sheet renderer uses Windows Arial. There is no GPU or network work.

From this folder in PowerShell, the following commands run both designs in new output directories. The first line sets the project Python dependency path. Change each output name for a new run.

```powershell
$env:PYTHONPATH = (Resolve-Path -LiteralPath ../../../packages).Path
python -B screen.py --model studio --teacher studio1 --out studio-recheck --draws 4 --routing --strips
python -B screen.py --model lens --teacher studio2 --out lens-recheck --draws 2 --baseline studio-recheck
```

Use these commands to verify the existing evidence, without rerunning inference.

```powershell
python -B verify.py --model studio --teacher studio1
python -B verify.py --model lens --teacher studio2
```

`screen.py` refuses nonempty output directories. The script works with compatible Studio-family models that use the same selector contract, response layout and corresponding teacher manifest. A baseline comparison requires a common initial list of teacher noise groups, identical regular input strings and the same captions. The optional strip search assumes equal-width regions dividing the teacher width. Keep Python assertions enabled.

All output, per-photo URLs, credits, hashes, comparisons, images and teacher data must remain on the research drive in `origin/<out>/`. Preserve `LICENSE.txt` and `SHEET-CREDITS.txt` alongside every visual sheet. The local `include.txt` lists only code and documentation for this audit. This workflow does not modify the shared models or website.

## Reading the evidence

- `variation.png` and `pilot.json` use a common reference and replace one text segment at a time. Each pilot frame was checked against HarfBuzz, including representative intermediate PLAY settings. An unchanged background digit is a control in these editions.
- `factorial.json` crosses every reachable base-caption mode with independently varied regional draws and local tapes, fixing the background draw. Within each caption, it decomposes the exact variance on that finite grid. The nested shares attribute between-mode variation first, variation among regional averages second, and within-mode-and-region variation last. Conditional effects include interactions and overlap. The number of sampled regional and local draws affects these estimates. Use the matched subgrid in `paired.json` to compare editions. Large-block averages emphasize low spatial frequencies. These summaries include lighting and color, so they only approximate shape variation.
- `grid.jsonl` and `natural.jsonl` record the text digest, controls, normalized seed and output hashes. Each crossed class and mode has an exact HarfBuzz check. The full regular seed range is 0 through 31. Every retrieved sample shown in a comparison sheet is independently reshaped and checked against the full 192 × 128 output. `verification.json` records their counts together with source and result hashes.
- `neighbors.json` and `neighbors.jsonl` use exhaustive RGB lookup after averaging non-overlapping 2 × 2 cells for each full-resolution source and output. That yields the teacher's native 96 × 64 resolution. RMSE uses 0–255 channel units. Per-bank nearest candidates are chosen by float32 matrix arithmetic and winner distances recomputed in float64. A separate 24 × 16 grayscale correlation search allows horizontal reflection. It is sensitive to composition and less sensitive to color. Coarse retrieval can confuse a similar color field with a semantic match. It does not test arbitrary transforms.
- `teacherControl` removes the query itself from teacher retrieval and from the same-mode mean. It evaluates four response IDs per teacher class and mode. `photoControl` uses the same count of class-balanced training photographs, excluding all work by the same owner from each photo search. This establishes the typical range of nearest distances under these controls. Test photographs are excluded even from the control comparison.
- `regular.png` uses seed zero. `nearest-photo.png` and `nearest-teacher.png` select the closest RGB match per caption across the measured outputs. `structure.png` selects the strongest grayscale layout match. A reflected display is labeled. The extreme sheets are deliberately selected to surface risks.
- `paired.png` shows both fonts shaping the same full text under representative fixed seeds. `paired.json` compares all 32 regular seeds, then matches both editions on the shared initial teacher noise groups and the first two regional and local tape choices. A descriptive flag counts within-caption pairs with pooled RGB RMS below 5 or 12. These cutoffs have no perceptual calibration. Multiple training parameters changed between editions, including teacher checkpoint, denoising steps, correlation and response count.
- Optional `strips.json` compares co-located vertical RGB strips, with the same exclusions as full-image retrieval. The closest strip does not identify a literal donor. The regional prior blends overlapping fields. Optional `routing.json` counts reachable regional assignments and their inverse-collision effective support under uniform prefix characters. This count describes the conditioning field and cannot tell how many visually distinct outputs exist.
