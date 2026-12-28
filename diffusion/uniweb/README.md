# Neuron.ttf Unified

**Open Neuron-Unified.html locally.** The interactive editor starts with a purple rabbit riding a motorbike through the mountains at sunset. Choose **See all 8** to compare the held-out scenes using the same 3,073 noise characters. **Script-free proof** opens an editable text element, a CSS resolution switch and the nine positions of the font’s PLAY axis. Keep the three standalone HTML files together for navigation. Each file also opens by itself.

## What runs where

The caption, a vertical bar, one layout character, 3,072 random characters and a period form one shaping run. OpenType substitutions identify supported words, select a foreground and background, execute eight reverse steps on 48 × 32 hidden sites and decode the resulting codes. GPOS positions the blocks and COLR supplies their inks. The two TrueType files share one GSUB program. Their output blocks cover 2 × 2 or 4 × 4 pixels. The input and latent decisions stay unchanged when moving between 96 × 64 and 192 × 128.

JavaScript in the editor expands a seed into text, maintains controls, checks exact phrasing and changes PLAY. The site and offline proof and gallery include no scripts. The editor receives no actor or world routing matrices, pixel arrays, model weights or image files through JavaScript. Look for the original text using **Text**. The hosted edition also exposes the original TrueType downloads.

## Limits

Six characters and seven actions can be paired with one of 52 supported place, light and view combinations. Color choices depend on the character and action. Scenery uses an action as context without painting a foreground actor. Dawn is available in the pond, lake, harbor and canal settings. The other four places support three camera views. A change of camera may affect only the background. Some gestures repeat, particularly in raised or lowered views.

A held-out scene means that a combination of character, action and place was excluded from joint fitting. The label applies across colors, lighting and views, based on the frozen unibank/split.json. Earlier specialists can have seen examples. The split protects the joint experiment only. Cats, rabbits and owls on motorbikes borrow a fox body pose. Interaction and identity can be approximate. The grammar and layouts have authored constraints. No semantic or physical-contact score follows from matching native byte traces.

## Build baseline

Run these commands in diffusion/uniweb using Node 22.22, Python and the pinned dependencies. The rebuild archive includes the reviewed shared inputs with their project-relative layout, precompiled TTFs and the shared experiment suite. Training the model again is outside its scope. The output root is the unified subdirectory. The browser tests use installed Chrome and Firefox, local files and temporary browser profiles.

```
python check_files.py
node build.mjs
python check_files.py --out
python transport.py unified
node syntax-test.mjs
python validate.py unified
python routecheck.py unified
python smoke.py unified
python browsers.py unified chrome
python browsers.py unified firefox
python gallerycheck.py unified
python archive.py
```

Use **node build.mjs --prepared** only when the verified TTF and WOFF2 assets already exist. A compatible sibling can be built with **node build.mjs --pair=NAME --out=NAME**. Each pair must provide NAME and NAME96 in latent/detail. The baseline release archive checks pinned hashes. The optional fixture.py in the working folder was used before training completed. It is outside the reproducible release whitelist.

## Artifacts

- **Neuron-Unified.zip** contains the offline HTML files, TTFs, supporting licenses and results.
- **uniweb-site.zip** contains the server-ready HTML, WOFF2, TTF and license files. No deployment or DNS changes are part of this experiment.
- **uniweb-source.zip** includes the project-relative UI sources and manifests. **uniweb-rebuild.zip** includes additional shared inputs and precompiled model programs.
- **uniweb-evidence.zip** includes numerical and browser measurements plus representative screen captures.

Every archive carries its own SHA256SUMS. The three project manifests separately track UI source, shared dependencies and deterministic delivery files.
