# Studio • the offline flower model

Open `camera/studio/plain/index.html` directly from disk. Keep the relative `Studio.ttf`, `inputs.txt`, the individual `inputs/*.txt` and `TF-FLOWERS-CREDITS.txt` together. The text switch changes how the same text node is displayed. The stage selector controls the font's PLAY axis. No JavaScript, external asset or server is required.

## What runs in the font

A GPU diffusion teacher trained on TF Flowers produced training examples. Studio learned distributions over six overlapping spatial bands spanning the whole scene. The font uses a small discrete model to choose related appearance states across those bands, then refines a 96 × 64 grid of local codes over 16 steps. Each code projects to a 2 × 2 color patch. The full teacher network runs offline during training.

The supplied tape has 12,296 characters. Its first eight cover the scene style, six band choices and a background control reserved by the shared input protocol. The first Studio edition has a single neutral background slot. Its style and bands determine the background together with the subject. The other 12,288 characters determine local reveal times and categorical choices. A limited vocabulary maps words to flower categories and appearance preferences.

## Selected inputs

| Prompt | Seed | Why it is included |
|---|---:|---|
| a rose | 1 | Clear central curl and layered red and pink petals |
| a field of tulips | 0 | Dense, broad pink field with a distant treeline |
| a daisy | 7 | A white radial silhouette against green foliage |
| a sunflower against the sky | 1 | An off-center bloom with visible landscape and cloud cover |
| a dandelion | 7 | A pale, rounded seed head and a narrow stem |
| a sunflower closeup | 1 | A tighter view with a large disk and dense petals |

The review examined 120 final native frames from five noun families, twelve default seeds per family and twelve additional appearance prompts per family. The final set uses the same seed for the two sunflower views. Its sky caption was also verified independently at that seed. The page is intentionally curated for variety and legibility. Some tested colors and environments were ignored or produced weak matches. These examples are unsuitable for estimating general prompt accuracy.

## Run locally

Run from this source folder in the same environment as [Iris](README.md). The input model must have its complete numerical export and attribution file in its own directory. The first and third commands below are optional local visual reviews.

~~~powershell
$env:NEURON_STORE = 'E:/Glyphs/Neuron-Research'
$env:PYTHONPATH = (Resolve-Path ../../../../packages).Path
python -B review.py studio
python -B run.py studio
python -B review.py studio --selected
python -B audit.py "$env:NEURON_STORE/camera/studio/plain"
~~~

The review and selected sheets are under `plain/checks/review/` and `plain/checks/selected.png`. The complete HTML page and fonts are directly under `plain/`. Its `checks/full/` folder contains captures, per-frame receipts, `summary.json` and `timing.json`. Timings vary by machine and include browser automation costs. Median HarfBuzz timing covers the shaping call only.

## A future three-example edition

Use a distinct compatible model directory whose name starts with `studio` to preserve the original Studio and Iris proofs. The default three entries are rose, tulips and daisy.

~~~powershell
python -B run.py studio2 --three
python -B review.py studio2 --selected
python -B audit.py "$env:NEURON_STORE/camera/studio2/plain"
~~~

Alternatively pass `--examples path-to-file.json` to load three or six prompt and seed records. The file is a JSON array, with one object per line as shown here.

~~~json
[
  {"prompt":"a rose","seed":1},
  {"prompt":"a sunflower against the sky","seed":1},
  {"prompt":"a sunflower closeup","seed":1}
]
~~~

Browser automation uses isolated profiles and disables page scripting. It checks every stage at two integer display sizes, verifies exact input selection and restoration, and compares the complete visible RGB image with an independent decode of the font. The same checks support three or six prompts. Keep the generated materials local with the TF Flowers photographer credits.
