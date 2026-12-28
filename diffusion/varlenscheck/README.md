# Photo-font similarity and variation audit

The local harness reads existing six-region Lumen-family checkpoints. It uses the CPU sampler to generate controlled text inputs, checks selected frames against the actual TTF in HarfBuzz, and screens for whole-frame similarity to training photographs. All outputs stay under `E:/Glyphs/Neuron-Research/origin/vista/<run>`. No training, uploads or network access.

## Run

Use PowerShell here. Set the existing package directory, then choose one invocation. Each new run requires an unused output name. The recorded four-mode pilot lives at `origin/vista/look`.

```powershell
$env:PYTHONPATH=(Resolve-Path -LiteralPath ../../../packages).Path
python -B screen.py --model lumen/look --run look --verify
python -B screen.py --model lumen/vista --run vista --photos ready --seeds 32
python -B screen.py --model lumen/vista --run vista-focused --photos focused --seeds 32
```

Use the reference pool corresponding to the experiment. The ready pool contains 3,125 TF Flowers and 4,264 Commons training photos. The focused pool adds 1,514 Commons training photos. The code reports whether that pool matches the dictionary training ledger. A later teacher may have a different reference pool from the dictionary. Use `--verify` with the original model, name and pool to check the saved evidence and replay every displayed record. A fresh pilot uses `python -B screen.py --model lumen/look --run look-check --seeds 4`.

Compatibility requires 19 categories, a 192 × 128 output, a 96 × 64 grid, 16 PLAY steps, and an 8-character prefix with six regional selectors. The exact mode count is discovered from the components file. The 4-mode look pilot is restricted to four ordinary seeds. Vista ordinarily uses 32. `--draws 2` is the default for independently crossing regional and fine tapes. Three draws per factor cost more time and disk space. Existing dependencies include Python, NumPy, Pillow, fontTools, uharfbuzz, the sibling varphoto and latent modules, Node, sharp, resvg-js and Windows Arial.

## Evidence

Read REPORT.md, variation.png, closest-rgb.png, closest-layout.png and categories.csv in each output folder. The four additional sheets show the first four ordinary seeds per category. Native frames on the sheets use real prompt text and a random tape and are compared against the numerical sampler at PLAY 16. Additional intermediate parity checks use PLAY 0, 1 and 8 in representative categories. Only recorded sampling checks and the shown examples are claimed to be shaped in HarfBuzz.

- Each mode crosses fixed regional and fine draws independently. The scene digit is held at zero. The first mode also tests the scene, reveal order and local draw interventions, plus each of the six region characters individually. Test prompts that trigger a scene modifier retain their actual wording on ordinary seeds. The balanced grid documents its substitute if needed. Every input can be recreated with Probe.text and its recorded row. Regional single-letter controls apply the documented half-alphabet shift.
- Layout compares area-averaged luma maps at 24 × 16, after mean removal and unit normalization. The edge map uses gradient magnitude of these luma maps. The variance split attributes between-mode means first, conditional regional means second and remaining tape variance last. Interactions occur in later factors. This is descriptive of these draws. For four modes the paired comparisons use all six pairs. Above four modes they compare cyclic neighbors to limit cost. Ordinary seeds compare all pairs within each caption.
- The search gathers training metadata, verifies split groups and validates only training RGB hashes before using pixels. Every source and its horizontal reflection participates in global SHA-256 equality, normalized 24 × 16 luma correlation, and a compact 12 × 8 RGB screen. A pixel-level match requires no alignment except optional reflection. At each block and color, mean difference squared plus standard-deviation difference squared is a lower bound on mean squared error by Cauchy–Schwarz. The coarse screen retains 24 candidates and refines using 4 × 4 blocks, then checks six finalists and the layout winner at full 192 × 128. The distance guard is 0.25 RGB units. neighbors.json records this bounded first pass.
- closest.json and closest.jsonl refine unresolved RGB matches in order of increasing lower bound. At most 512 coarse and 128 fine contenders per frame proceed, with 18,000 additional full-size checks total. A certified match excludes all remaining candidates via their lower bounds. Uncertified matches report an explicit interval. The safety checks include 19 known originals, 19 mirrors, 19 block-averaged mirrors and 76 training controls excluding all work of the same source group. Reference-group identity is imperfect for Commons. No held photos, teacher-response retrieval or arbitrary crops enter this search.
- Whole-frame agreement and broad layout similarity are different. A shared horizon can dominate normalized luma. This check alone cannot exclude learned patches, transformed sources or memorized teacher responses. Each extreme sheet retains only one example per category. Results should be interpreted separately for each edition.

Keep SHEET-CREDITS.txt with the original TF-FLOWERS-CREDITS.txt, COMMONS-CREDITS.txt and LICENSE-Metadata.txt. These are private diagnostics. The source-only allowlist is include.txt.
