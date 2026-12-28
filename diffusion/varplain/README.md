# Neuron, plain text proof

The default case set is still Student. [Trail at two resolutions](trailproof/README.md) adds six selectable inputs with the same text at 192 × 128 and 96 × 64. Pass `--cases trail` to the builder, integrity test and verifier. The Trail outputs have separate defaults to keep the original Student evidence intact.

Open the generated `index.html` directly. Pick a prompt, choose an integer PLAY step and flip the text switch. CSS changes the font of one selectable line. The line contains the prompt, a separator, deterministic noise characters and a terminator. The font performs the image computation. Select the full line or use the per-prompt download for an exact copy. The proof needs no server, script or remote asset.

## Build a local folder

Run from this directory with Python 3.10 or later. The builder and smoke test only need the standard library. A model argument can be a directory containing a compatible `Latent.json` and `Latent.ttf` or a name inside `../latent/detail`. The variant must include the six prompts, the same input protocol and a PLAY axis.

```
python -B build.py --model varstudent --out out
python -B test.py --model varstudent --out out
python -B test.py --out out
```

Omitting the model in the last test checks the exact recorded varstudent build. Keep `out/index.html`, the unchanged `out/Neuron.ttf`, `out/inputs.txt` and all six `out/inputs/*.txt` files together. The six individual files have no trailing newline. The combined file uses LF after each line. The font package and its license notices are distributed separately. This source list excludes generated runtime assets.

## Numerical and browser checks

Run inside the research checkout with the original sampler and full numerical export available. The native test needs NumPy, uharfbuzz and fontTools. Browser checks add Pillow, Playwright for Chrome and websockets with a synchronous client for Firefox. Set `QA_BROWSER` to the installed Playwright channel and `FIREFOX_EXE` to the Firefox executable if the Windows defaults differ. Diagnostics use external automation with page scripts disabled. Use a fresh save directory to preserve the original evidence.

```
python -B verify.py --model varstudent --out out --save check/retest --browser both
```

Omit `--browser` for native comparisons only. Add `--quick` for a browser spot check. The retained receipts in `evidence/` record 54 HarfBuzz outputs checked against CPU inference, six input strings and nine steps each. Chrome and Firefox each matched all 108 direct-file captures across 768×512 and 384×256 rendered sizes at device pixel ratio 1. Each browser matched all 26,542,080 measured pixels. The text checks compare node identity, full selection and image restoration. They do not access the system clipboard. The evidence covers those Windows browser builds and tested sizes only.
