# Neuron.ttf Sky

Open `variational/Neuron-Sky-V.html` for the newer landscape checkpoint or `baseline/Neuron-Sky.html` for the control. Each adjacent `-proof.html` has no script. All four pages embed their webfonts and work from disk. Each `site/` folder offers the original TTF and uses relative WOFF2 files.

## How to explore

1. Start with the cherry pond at sunset. Compare 8 and 16 to see the preview and the final fine tiles. The second pass can make small changes. Step 0 is entirely hidden.
2. Lock the layout and coarse seed, then shuffle. Every fine seed must leave the preview unchanged. Now unlock just the coarse seed or just the layout and repeat.
3. Try any of 96 exact captions in the guide. Framing describes an intended activity. The output contains only scenery.
4. Copy the text. Open the proof and press Text. Paste into its single editable text block, then choose Image. CSS radio controls set the font’s PLAY axis.

Manual edits always work. A locked field is excluded only from shuffling. The editor tracks settings in the URL fragment. The hash fields are `input`, `layout` (0–7), `coarse`, `fine` (0–999999999), `step` (0–16) and `keep`. The editor validates exact captions. Scene construction, routing, sampling, glyph placement and paint are entirely native font operations.

## Protocol

The string contains a caption followed by `|`, one layout character, 3,840 noise characters and a final period. Digits are drawn from A–Z and 2–7. The editor emits A–H for layout. Other digits in that alphabet are accepted by the font modulo eight. Every pair provides a reveal time and one of sixteen probability draws.

Each of 16 text groups has 24 sequences of one coarse pair and two fine pairs, followed by 48 fine pairs. The two seed streams advance at every position, including skipped ones. This preserves the reference text exactly for equal seeds 0–7 and matching layout. For larger equal seeds the layout character is normalized modulo eight, yielding equivalent routing. No coordinates or decoded symbols enter the editor.

## Reproduce

Use Node 22 and the pinned Python packages in `requirements.txt`. The full rebuild archive includes the required compiled TTFs, model tables, trace fonts and UI dependencies. Unpack it and run these commands from `diffusion/skyweb`. No network access is needed for the build when dependencies are installed.

```powershell
python check_files.py
node build.mjs
node build.mjs --model=sky-v
python check_files.py --out
python audit.py baseline variational
python browsers.py baseline chrome
python browsers.py baseline firefox
python browsers.py variational chrome
python browsers.py variational firefox
python archive.py
```

The browser checks use installed Chrome and Firefox, disposable profiles and local-only HTTP servers. Set `FIREFOX_EXE` when necessary. For another compatible model use `node build.mjs --model=sky-loop --out=test --name="Sky Test" --start="flying by the canal at dawn"`. Reuse existing lossless transport files with `--prepared`. Their hashes are checked on every build. The package script accepts only the two frozen baseline hashes.

`SOURCE.sha256` lists lab source files, `INPUTS.sha256` lists sibling dependencies and `DELIVERY.sha256` records twenty generated assets. `check/release/` contains the portable, site, source, evidence and full rebuild archives. No publication is performed.
