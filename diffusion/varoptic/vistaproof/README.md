# Script-free photographic font proof

See [One line, three resolutions](Layers.md) for the separate 96, 192 and 384 comparison and cross-check.

The offline viewer opens from the model's `plain/index.html`. Keep the adjacent TTF, input files and the three attribution files with it. The page uses one relative OpenType font, CSS and radio controls. It contains no scripts or image resources. The gallery thumbnails are copies of the exact same input strings in the same font at PLAY 16. Every selected picture and its raw string use one unchanged, selectable text node. The model recognizes a limited set of words and draws from learned probabilities. Its larger training teacher runs separately.

## Reproduce

Run PowerShell from this directory with the existing `work/packages` dependency directory, current Windows Chrome and Firefox and the shared research tree. The existing helpers are in `../../varphoto`, `../../latent`, `../../varplain` and, for the interactive editor, `../irisproof`. The commands read an already fitted export. They leave the model files untouched and write only inside that export's `plain/` folder. All proofs and diagnostic artifacts should stay with their local licensed sources on E.

```powershell
$env:PYTHONPATH = (Resolve-Path '../../../../packages').Path
$env:NEURON_STORE = 'E:/Glyphs/Neuron-Research'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:CUDA_VISIBLE_DEVICES = ''
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
python -B vista.py carry look
python -B packageproof.py carry look
python -B verify.py carry
python -B audit.py carry
python -B verify.py look --mode sample
python -B audit.py look --mode sample
```

For the final 19-subject model, run these commands after its export and cards have settled.

```powershell
python -B vista.py vista
python -B packageproof.py vista
python -B verify.py vista
python -B audit.py vista
```

Use the optional editor check when `demo.html` and `demo.json` are available.

```powershell
python -B editor.py vista
python -B inspectqa.py vista
```

The same commands support `twilight`. For a preview, use `--mode sample` on the browser and receipt audit commands. When a model lacks `cards.json`, an existing `picks.json` takes precedence over the generic fallback. This keeps the editor's examples and the proof in sync independently of changes to the interactive HTML.

The model key denotes a direct subdirectory of `$env:NEURON_STORE/camera/lumen`. The scripts expect the 192 × 128, 6,144-site, 16-bit ink format with all 4,096 palette slots, including one mask. They expect both full and trace fonts. The default selection covers each class in `prior.json` at seed 0. Carry has five explicit demonstration seeds in `vista.py`. Optional `cards.json` entries take precedence. Supply a JSON array of objects with `prompt`, `seed` and optional `title`, `group`, or two-item prompt and seed arrays. The first occurrence of each recognized class wins. Missing classes fall back to the default. The first card opens in the large viewer. Control tiles are grouped by category.

## What the receipts establish

- `plain/checks/native.json` records the hashes of the inputs, full and trace fonts, model files, raw lines, individual latent states, little-endian 16-bit palette indices and RGB frames. The separate numerical sampler consumes the same prompt and seeded noise as the font. Verification compares every latent glyph in HarfBuzz against the sampler, then checks positions and layers against every source pixel, at each integer PLAY step from 0 through 16. The final images contain palette indices above 255. `review.png` is a diagnostic contact sheet of actual shaped results. The HTML never reads it.
- `plain/checks/page.json` binds the portable page, literal inputs, TTF and three attribution files. The individual raw input files do not end in a newline. The combined `inputs.txt` uses one LF per entry.
- `plain/checks/{full,sample,quick}/` stores external browser checks. A full run checks every subject at all 17 steps, a sample run checks every subject at 0, 8 and 16, and a quick run checks those three steps for the first subject. Both browsers run offline with page scripting disabled and use fresh profiles. External browser instrumentation reads the DOM and captures pixels. Actual pointer clicks select the labels, step, text view and complete line. At each size, the text node's browser identity and full selection are checked, followed by exact pixel restoration after switching back. A late paint gets one retry that is counted separately. The independent audit recomputes each expected screenshot hash from the native frame and checks that every requested case and text selection has a receipt.
- The exact comparisons cover 768 × 512 and 384 × 256 displayed images at device pixel ratio 1. Additional viewport widths test layout only. Different zoom, fractional scaling and other shapers can produce different results. Numerical agreement tests implementation fidelity. Recognizability and semantic variation need separate assessment.
- `plain/checks/interactive-firefox/` is a different test. It enables page scripts in an offline disposable Firefox profile to exercise the editor, examples, prompt entry, replay, slider, seed boundaries, text view, responsive layout, actual font download and credits. It compares selected image samples with HarfBuzz and changes the background to detect pixel gaps. It expects the shared exhibit control IDs. On the gallery version it also checks all subject buttons, the custom line control, three invalid inputs, seed comparison, loading and regeneration. The harness inserts the raw line directly into the textarea to leave the system clipboard alone. The optional `inspectqa.py` measures space for ten-digit seeds with the expanded comparison and subject panels. Its `details/geometry.json` records text width separately from control width, including room consumed by native number steppers.

No source licenses are replaced. The unchanged project attribution files are `TF-FLOWERS-CREDITS.txt`, `COMMONS-CREDITS.txt` and `LICENSE-Metadata.txt`. Keep the generated data, page, screenshots, fonts, receipts and local browser profiles out of the source allowlist.

