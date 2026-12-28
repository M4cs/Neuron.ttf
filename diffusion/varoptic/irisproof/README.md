# Iris, Studio and Lens • local flower proofs

[Studio runs a smaller model trained on the outputs of a GPU diffusion teacher](Studio.md). Its page, credits, cases and evidence are separate from Iris. This section documents the original Iris proof.

[Firefox and Lens verification](Firefox.md) covers the interactive editor in an offline profile, the separate Lens script-free proof, package sizes, measured browser behavior and limitations.

[One tape at three resolutions](Tiers.md) compares the same Lens latents through independent 96 × 64, 192 × 128 and 384 × 256 output fonts. The CSS-only page keeps the selected text node and PLAY step fixed while switching resolution.

Open the local model's `plain/index.html` directly in Chrome or Firefox. Select a prompt, move through steps 0 to 16, then switch the same line to plain text. Click the input to select every character. The displayed image comes from the font's reading of the caption and supplied tape. The interface uses HTML and CSS. The generated folder contains no application scripts.

Keep these files together. The `checks` folder contains separate test diagnostics and is unnecessary for viewing.

* `index.html` and the unchanged TTF under the relative name `Iris.ttf`
* `TF-FLOWERS-CREDITS.txt`, with the model's photographer credits, attribution links and CC BY 2.0 notice
* `inputs.txt` and the six individual `inputs/*.txt` files

The input tape for the original Iris model contains 12,296 characters. Its eight-character prefix controls the style, six angular regions and background. The other 12,288 characters assign update times and categorical choices across a 96 × 64 latent grid. The supported prompt classes and context words are finite. The compatibility checks establish fidelity to the model's numerical output.

| Prompt | Seed |
|---|---:|
| a sunflower in the garden | 1 |
| a daisy | 2 |
| a dandelion in the forest | 0 |
| a rose | 1 |
| a tulip in the dark | 2 |
| a sunflower against the sky | 7 |

## Reproduce

Use the existing research checkout, including `varphoto/numerical.py`, the shared latent verifier, and the `varplain` HTML template and external browser diagnostics. Use the Python environment with NumPy, Pillow, uharfbuzz, fontTools, Playwright, websockets and the local Chrome and Firefox installations. Run from this directory.

~~~powershell
$env:NEURON_STORE = 'E:/Glyphs/Neuron-Research'
$env:PYTHONPATH = (Resolve-Path ../../../../packages).Path
python -B run.py iris
python -B audit.py "$env:NEURON_STORE/camera/iris/plain"
~~~

Use `iris2` in both commands for a compatible future export. The model name selects a folder beneath `NEURON_STORE/camera`. The workflow reads the model's own input prefix, sampler data, palette, TTF and credits. It expects a 192 × 128, 16-step Iris export with the same input convention. It writes the page, diagnostic files and disposable profile directories under that model's `plain` folder. The default runs the two browsers concurrently. Use `--serial` if preferred, `--browser none` for native and page checks only, or `--quick` for one example at three browser stages. Only a complete two-browser run generates the full summary. Running `native.py iris` by itself checks the numerical reference before building a page.

## Evidence

* `checks/native.json` records all inputs, sampled choices, step digests and numerical parity. The trace token check runs when a matching `LatentTrace.ttf` is present.
* `checks/package.json` adds the page digest. The static checker verifies the exact input downloads, unchanged relative font and license file, control counts, restrictive script policy and absence of active or image tags.
* `checks/full/` contains the rendered screenshots, per-frame receipts and `summary.json`. The read-only `audit.py` checks the artifacts against those records.

The original Iris export matched 102 native frames, 2,506,752 image cells and 626,688 trace tokens. In Chrome 159.0.8154.113 and Firefox 162.0.2, all 408 direct-file captures matched the expected nearest-neighbor replication of the native pixels at 768 × 512 and 384 × 256. Both engines returned identical panel hashes. All 24 plain-text selections matched the entire tape, kept the same text node and restored the exact picture. The browsers had page scripting disabled. External test automation supplied clicks and inspected styles, DOM text, selected content and captured pixels. These checks used Windows desktop browsers at device pixel ratio 1 with desktop and narrow viewports. Other zoom levels and real mobile devices are untested.

Keep all generated pages, font binaries, tapes, screenshots and diagnostic records local with their attributions. This directory holds only the test sources and notes.
