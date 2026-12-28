# Neuron.ttf Wide lab

Open `wide/Neuron-Wide.html` for the offline editor. Keep `Neuron-Wide-proof.html` alongside it. The proof works by itself with JavaScript disabled. In either page, switch resolution and choose a step. The same text stays in one element. In the proof, choose **Text**, edit the words before the vertical bar, then choose **Image**. Keep the bar, all 3,073 random characters and the closing period intact.

The browser shapes OpenType using required ligatures, kerning, the PLAY axis and color layers. JavaScript in the editor validates wording, expands a deterministic seed, drives playback and manages the controls. Neither page contains a canvas, image frames, a network API or a separate sampler. The 96 × 64 and 192 × 128 files share byte-identical GSUB. They paint different pixel blocks for the same 48 × 32 sequence of codes.

## Edition of 28 December 2026 UTC

This edition extends Cast from 3,392 to 12,288 learned conditioning classes. The 32 draw characters index 16 effective quantiles. The spatial boundary table uses 2,348 shared rows and a 12,288-entry route vector. The 12,288 output codes form an independent vocabulary. The 32-character alphabet, eight steps and opening seed match Cast. The dated `wide/build.json` manifest identifies the edition and all font table hashes. The baseline Cast editor remains independent.

## Reproduce

The source-only archive expects the matching project tree. The standalone rebuild archive includes the full input allowlist at its original relative paths, including the two compiled fonts, trace fonts and numerical reference tables. Extract `wideweb-rebuild.zip` to a clean directory and enter `diffusion/wideweb`. Keep the files byte-exact. A checkout that converts line endings will change hashes.

The recorded environment used Node 22.22.0 and Python 3.13.13. Use a fresh Python environment and install `requirements.txt`. Only FontTools and Brotli are needed to build the HTML. Python's Brotli CFFI binding produced the recorded compression. Use an installed Chrome and Firefox for browser checks. Set `FIREFOX_EXE` to the local Firefox executable on other platforms. Browser checks use temporary profiles and loopback HTTP only. The commands below reproduce the web lab from compiled models. Training and compiling the model are separate steps in the parent latent project.

```powershell
python -m pip install -r requirements.txt
python check_files.py
node syntax-test.mjs
node build.mjs --pair=wide --out=wide
python check_files.py --out
python validate.py wide
python smoke.py wide
python browsers.py wide chrome
python browsers.py wide firefox
python archive.py
```

The assembler reads the two `../latent/detail/<pair>` and `../latent/detail/<pair>96` folders, shared Cast grammar, fixed split, brand and shared lab components. To compare a later compatible matched-GSUB experiment, use `node build.mjs --pair=example --out=other` and substitute `other` for `wide` in the four test commands. Keep the known-good output separate. The packager and output checksums target the frozen Wide baseline only.

`pack.py` makes WOFF2 transports without glyph or metric transformations. It verifies every table byte-for-byte except the `head` checksum adjustment and normalization bit. Repeated builds validate cached transports. The standalone pages embed the fonts as data URLs. The `site` directory uses shared WOFF2 files and exposes the corresponding raw TrueType downloads. The optional `--home=` and `--lab=` arguments set site navigation links. No deployment is performed.

## Tests and artifacts

- `SOURCE.sha256` lists this editor's files. `INPUTS.sha256` lists its external inputs relative to the parent of `diffusion`. `DELIVERY.sha256` lists the 13 exact output files. Run the checks without Python's optimization flags.
- `syntax-test.mjs` exhausts the UI grammar and picker outputs. `validate.py` checks independent numerical sampling, native traces and the returned color outlines for 50 selected text lines. Those are separate tests.
- `browsers.py` compares screenshot colors with the native font at actual screen coordinates. The Chrome proof runs with JavaScript disabled. The Firefox proof has zero scripts and a script-blocking CSP. The browser driver reads geometry and operates controls outside the page.
- The proof uses CSS radio controls. Unlike the editor it does not validate edits, refresh the opening caption or create fresh seed digits. An unsupported spelling can make the image disappear. Reload to restore its starting line.
- `check/wide` holds results. `check/release` holds the portable demo, website files, source-only files, evidence and complete rebuild archives. The included notices cover the UI fonts. Browser profiles, training images and authored target rasters are excluded.
