# Neuron.ttf lab

Open the XL, Ultra or Max lab. Type `a blue toad wearing a gold crown driving a red car` and press **Generate**. **Text** reveals the exact input. The prompt, language tag, seed, separator and noise make up one line. Switch back to **Image** and select **Stepped**. Step 0 shows the noise. Every subsequent step runs more of the font’s learned substitution program.

Try a recent desktop Chrome or Edge browser first. A single Max run can involve tens of thousands of characters. Some text engines split the line or disable required features. The interactive player and the editable script-free proof execute the same OpenType program. Both work locally.

## A first experiment

1. Start with **Stepped** and select the last step. Try `a blue toad driving a red car` with seed `5218`.
2. Open **What the font read** with the chevron below the prompt. Follow how `car` becomes a convertible and why a highway appears. Change the second color, the action or the scene. Each control edits the prompt.
3. Choose **Framing → Fixed shot** and change the seed. Compare **New noise**, which replaces the symbols after the bar. Leave the prompt and seed alone for this comparison.
4. Select **Source text → Edit**, change a single noise symbol, and apply the line. Select **Text** to check it. **Copy text** preserves the entire input. The seed alone cannot reproduce custom noise.
5. Choose **Save HTML**. Open the downloaded file with JavaScript disabled, edit the prompt and replay. The exported document contains your exact input, the full TrueType font and CSS.

## Resolution and playback

The output picker shows each edition’s dimensions and complete TrueType file size. XL has 72 × 48 cells, Ultra has 96 × 64 and Max has 144 × 96. A higher resolution can preserve small features and takes more memory to shape. Only the selected edition loads.

Switching editions preserves the prompt, language, seed, step, mode and replay speed. An edited noise string belongs to a particular grid size, channel count and alphabet. An unfamiliar resolution starts with its own default noise. Return to an already edited size to restore your changes. Each switch carries these fields in a validated URL fragment. Fragments stay out of web requests but can remain in browser history. They can grow to about 63 KB if you edit all three noise strings. To keep a reproducible input, save the actual text or an HTML proof. When schedules differ, the picker scales the step to the closest position on the new schedule.

The lab opens at the final step. Selecting step 16 asks for one render that runs all sixteen passes. Realtime offers **Quick** for a five-frame preview and **Full** to show every step. They end on the same image.

### Single-pass replay

Some builds let the font print the intermediate steps in a single vertical strip. With a sixteen-step model, `PLAY` 17 requests the strip. One line of ordinary text produces seventeen panels, each one em high. The font generates their contents during shaping. No embedded snapshots are needed. The editor keeps the shaped text still and seeks a paused animation on its parent, translating the strip by one panel at a time behind a clipped window. Pausing or replaying the same line can reuse that result. Changing the prompt, seed or noise requests a new render.

The editor uses this path in compatible Chromium browsers when the compiled font includes a matching `replay` schedule. To compare the methods, open **Playback and shortcuts** and turn off **Use single-pass replay**. Firefox, unsupported browsers, the script-free proof and models without a matching strip render each requested position separately. Those replays can take longer because each frame starts from the same original noise. **Stepped** always selects an individual `PLAY` value. The first frame of a strip can take several seconds, especially at Max resolution.

| Control | Behavior |
| --- | --- |
| **Stepped** | Hold one integer `PLAY` value. A prompt or seed change preserves the step. |
| **Realtime** | Advance after each repaint. Pause, resume or choose **Finish** to show the final result immediately. Slow text engines extend playback. |
| **Quick** | On the sixteen-step cosine schedule, show steps 0, 5, 10, 13 and 16. |
| **Full** | Show the initial noise and then every denoising step. |
| **Step strip** | Select a number or use previous and next. On a narrow player, drag the slider and release to render. |
| **2×** | Magnify the rendered text. Drag to move around or use the arrow keys while the image has focus. Press Z to return. |
| **Keyboard** | Outside input fields, use ← and → for one step, Home and End for the endpoints, or a digit for steps 0–9. Shift plus 0–6 selects 10–16 where available. Space plays or pauses when no other control has focus. |
| **More shortcuts** | T switches between text and image. F opens fullscreen. Ctrl or ⌘ plus K opens the dictionary. Enter in the prompt generates. Escape restores the last applied prompt. |

The separate **Script-free player** works with JavaScript disabled. **Realtime** loops a CSS animation. Quick and Full select discrete keyframes. Use **Slower** to allow extra time on slower devices, where a browser can skip visible frames. **Stepped** uses native radio buttons and CSS selectors. Focus a step before using the arrow keys. **Edit prompt** changes only the words and optional seed. **Edit noise** exposes the symbols following the bar. Preserve their length and alphabet because the script-free editor has no input validation. Saving HTML in the interactive lab embeds your full font, current line, playback mode, step and replay speed in a new editable proof.

## Reading a prompt

Put a color before each English noun and an action between nouns. Three-subject models can read `a robot wearing a top hat holding a red balloon` or `a robot wearing sunglasses playing a guitar on a stage`. Models with `quad` enabled accept four independent subjects and up to three links between them. Try `a penguin wearing a top hat with sunglasses playing guitar at a concert`. The fourth picker appears after adding the third subject. Colors, actions, scene, light and framing controls all edit the source prompt.

Some editions include actions that infer a prop. Type `a pig flying` to see the inferred subject. An action can also turn a scene into an object, as in `a cow jumping over the moon`. Editions with leading verbs can read `a jumping blue rabbit` or `a jumping cow over the moon`. When the font recognizes a second accessory, `a fox wearing a crown and sunglasses driving a red car` can attach both to the driver. The readout explains what the font understood. Some verbs map a vehicle to another design or suggest a default scene. Action combinations select learned subjects in preset arrangements. Unsupported combinations can share a fallback layout. Overlaps, stray pixels and small lost features are possible.

`two pink bunnies` and `three pink bunnies` repeat a subject. If the Framing picker offers named groups, a group phrase can repeat one design at that count. A group uses the camera control and does not add independent subject slots.

Editions with paired actions can interpret `two kissing penguins` as two actors sharing one action. On models with group framing for two and three, try `two frogs hugging`, `two flying pigs` or `three blue dogs jumping`. The first example is a pair. The last two use repeated poses. The framing control reports those automatic groups. Choose another framing option to replace the repetition.

Some actions add a prop between two named subjects. In `a fox painting a green apple`, the font can infer an easel and keep green on the apple. The editor marks the prop and its link as inferred. Changing the apple’s color edits just the original prompt. Choosing a color for the easel makes the prop explicit. Remove the inferred prop to keep the two named subjects without the painting action.

The dictionary covers a finite vocabulary. The readout distinguishes matched words, mapped aliases, approximate terms, filler and skipped words. Approximate terms stay out of the dictionary suggestions. Broad associations only apply when the prompt has no stronger match for a subject, color, scene or light. Unknown style tags such as `3D` and `4K` do not increase the resolution. Negation is unsupported, so a named object may still appear.

The interactive editor can simplify accented letters or turn familiar emoji into words. It reports these adjustments. The font receives the resulting words shown under **Source text**. The script-free proof sends exactly what you type.

After **Generate**, an unrecognized English verb may have up to three suggestions. For example, `a dog swimmng` can offer `swimming`, `diving` and `surfing`. Each suggestion is checked in your sentence against this edition’s vocabulary. The unsupported word stays marked as skipped until you choose an alternative. Choosing it updates the prompt and generates with the same seed and noise.

On editions with nested actions, try `a bird dreaming of a blue toad driving a red car` or `a fox painting a cow jumping over the moon`. The inset scene uses the same small grid as the rest of the picture. Details can be lost at that size.

### Framing, seed and noise

By default the font uses the last two seed digits to choose a framing preset. **What the font read** shows that choice. An explicit camera phrase overrides it. With **Fixed shot**, changing a seed keeps the camera still while changing the random draws. Try `close up`, `wide shot`, `on the left`, `mirrored` or `tilted right`. The first matching camera directive wins. Removing it from the Framing picker restores automatic framing.

**More examples** shuffles a deck of supported prompts using your current seed. Select a card to apply that prompt with the current seed and the model’s default noise. **Surprise me** selects a random prompt and seed while preserving your noise.

The raw line has the form `prompt 5218|noise`. A four-digit word is the seed. Without one, the font uses `5218`. The lab counts and validates noise symbols. For a two-channel model each pixel takes two symbols. The first sets the initial state and the second supplies a random draw within it. A one-channel model takes one symbol per pixel. Changing the seed or prompt leaves these symbols in place.

### Prompt languages

**Auto** checks the English vocabulary, its fallback terms and then shared aliases. To prioritize another supported vocabulary, select a language beside **Prompt**. The editor inserts a real tag into the raw font string. The tag affects subsequent words. The font still tries English entries for unmatched words. These small dictionaries understand selected phrases and common color orders. They do not translate arbitrary sentences.

In the script-free proof, paste one of these lines into **Edit prompt**. In the interactive editor, use the matching picker and omit the leading tag, or enter the entire example directly. All six examples request the same two subjects, colors and action.

| Prompt language | Prompt with optional seed |
| --- | --- |
| English | `a blue toad driving a red car 5218` |
| Español | `langes un sapo azul conduciendo un coche rojo 5218` |
| Français | `langfr un crapaud bleu qui conduit une voiture rouge 5218` |
| Deutsch | `langde eine blaue Kröte fährt ein rotes Auto 5218` |
| Italiano | `langit un rospo blu alla guida di una macchina rossa 5218` |
| Português | `langpt um sapo azul dirigindo um carro vermelho 5218` |

### Inspect the model

**Inspect the font file** reads the TrueType table directory. Where Web Crypto is available it checks the substitution program and checkpoint against the hashes in the embedded manifest. **Explore arrays** displays the first stored values of the selected checkpoint array and the compiler’s count of distinct probability distributions per step. The raw arrays and manifest are available as downloads.

The UI sets text and the font’s axis. It receives no generated pixel arrays. `proof.mjs` emits the independent CSS editor. `lexicon.mjs` mirrors word selection for explanations, `prompt.mjs` handles optional normalization and spelling suggestions, `player.mjs` manages controls and downloads, and `inspect.mjs` reads the array previews.

## Build

Run commands from the directory containing `diffusion/`. Examples assume this source folder is named `lab`. If it is staged as `maxlab`, substitute that folder name. The builder uses Node’s standard library. Supply a compiled font and matching `Neuron.json`, `vocab.json`, `training.json` and `noise.txt` alongside `Neuron.ttf` in each `diffusion/<model>/out/`. The interface uses `brand.mjs`, `grotesk.woff2`, `mono.woff2` and `licenses.txt` from `diffusion/web/`.

Build all three sizes in one command. Replace the three model directories with the actual folders in ascending order of resolution. Passing `--editions` alone uses `xl,hd,max`.

```sh
node diffusion/lab/build.mjs --editions=xl,hd,max
```

The builder writes a static website and six standalone files below `diffusion/lab/editions/`.

| File or folder | Purpose |
| --- | --- |
| `site/index.html` and `site/proof.html` | XL editor and script-free proof at `/neuron/` |
| `site/ultra/` | Ultra editor and proof at `/neuron/ultra/` |
| `site/max/` | Max editor and proof at `/neuron/max/` |
| `Neuron-XL.html`, `Neuron-Ultra.html`, `Neuron-Max.html` | Self-contained interactive editors. Each opens its complete embedded font with JavaScript, DecompressionStream and FontFace. |
| `Neuron-XL-noJS.html`, `Neuron-Ultra-noJS.html`, `Neuron-Max-noJS.html` | Self-contained HTML and CSS proofs. The default build embeds the full TTF. |

Keep the six offline pages side by side. For a hosted website, place the contents of `site/` under `/neuron/` and retain the nested directories. Each hosted directory contains the corresponding `Neuron-<edition>.ttf` unless using separate compressed assets.

For a single model, run `node diffusion/lab/build.mjs max`. The output directory defaults to `out/`. This mode also supports the legacy two-edition links and custom titles.

| Option | Effect |
| --- | --- |
| `--out=folder` | Set the output folder relative to the lab |
| `--title="Neuron XL"` | Set the edition in the page and exported proofs |
| `--slug=Neuron-XL` | Set the filename stem, inferred from the title by default |
| `--site-only` | Skip the two large standalone files |
| `--prompt="a blue toad driving a car"` | Choose an opening prompt |
| `--seed=5218` | Choose the opening four-digit seed |
| `--samples="a fox\|a cat\|a robot\|a rocket"` | Set the example prompts, separated by pipes |
| `--alt-title`, `--alt-online` | Show a link to another model at a relative URL |
| `--alt-offline=Neuron-Ultra.html`, `--alt-size=96x64` | Override the inferred filename or resolution |
| `--online-hub=../`, `--hub=Glyphs-Preview.html` | Set the links back to the gallery |
| `--compressed`, `--shards=3,3,5` | Use separately packaged web assets and specify one gzip part count per edition |
| `--compact-proof` | Embed the prebuilt webfont in the six-file bundle’s three script-free proofs |

### Compressed web and proof builds

Stage the following files in **each** web directory ahead of time. Use a clean output directory to avoid distributing superseded files. For example, put the XL assets in `editions/site/`, Ultra in `editions/site/ultra/` and Max in `editions/site/max/`.

* Supply `<slug>.woff2` for the interactive editor and hosted proof. This webfont contains the complete compiled model and can omit the redundant `DIFW` checkpoint table.
* Split one gzip stream of the full TTF into consecutive byte ranges named `<slug>.ttf.gz.1` through `<slug>.ttf.gz.N`. With one part use `<slug>.ttf.gz`. Serve these files as raw bytes without automatic HTTP decompression. The player requests them only when someone downloads the full font, saves a standalone proof, or opens the inspector.

```sh
node diffusion/lab/build.mjs --editions=xl,hd,max --compressed --shards=3,3,5 --compact-proof
```

`--shards` accepts one count for all sizes or one per model. Omit `--compact-proof` to retain the full TrueType data URL in the prebuilt offline proofs. The web player’s **Save HTML** command always includes the full TTF. Native font sizes above Chromium’s 128 MiB webfont limit cannot be embedded in an interactive offline build. Opening a large proof can also require several times its file size in available memory.

Preview the static directory at [localhost](http://127.0.0.1:8000/) with `python -m http.server 8000 --bind 127.0.0.1 --directory diffusion/lab/editions/site`. The Glyph Arcade links expect a parent gallery. Adjust them with the hub flags when building for a different layout.

## Verification

Run the checks from the repository root. `grammar-check.mjs` uses Node alone. The Python checks use NumPy, Pillow, uharfbuzz and Playwright. The browser helper `qa/browser.py` launches a temporary profile using locally installed Chrome, or Edge with `QA_BROWSER=msedge`. It serves local files over loopback and blocks remote page requests.

```sh
node diffusion/lab/grammar-check.mjs xl hd max
python -X utf8 diffusion/lab/parser-check.py xl --all
python -X utf8 diffusion/lab/parser-check.py xl --actions
python -X utf8 diffusion/lab/parser-check.py hd --languages
```

The optional parser test needs `diffusion/engine/parse.py` and a matching `Parser.ttf`, `Parser.json` and `vocab.json` from the compiler’s `--parser` build. If your parser lives in a sibling folder such as `diffusion/family/`, use `LAB_ENGINE=family`. The check compares the UI’s reading of subjects, colors, relations, scenes, lighting, framing and seeds with the real OpenType parser. `--languages` includes scoped and shared aliases. `--all` additionally covers the English dictionary and fallback entries. `--actions` selects a smaller set of composition and verb cases.

### Browser checks

The examples below use PowerShell. Set `LAB_OUT` to `editions` to test a combined build. The default for individual browser checks is `out`. The switch suite uses `editions` by default. Run one browser batch at a time when testing Max on a memory-constrained system.

```powershell
$env:LAB_OUT='editions'
python -X utf8 diffusion/lab/switch-check.py site offline --malformed
python -X utf8 diffusion/lab/switch-check.py site offline --actions
python -X utf8 diffusion/lab/smoke.py xl site proof --controls --actions --examples --panels --mobile --playback --sequence --downloads
python -X utf8 diffusion/lab/smoke.py hd offline standalone --playback --sequence --short
python -X utf8 diffusion/lab/smoke.py max site proof --actions --mobile --steps
python -X utf8 diffusion/lab/smoke.py xl site proof --stories --suggestions
python -X utf8 diffusion/lab/smoke.py xl site --profile
python -X utf8 diffusion/lab/verify.py xl site proof --full --downloads
python -X utf8 diffusion/lab/verify.py hd site proof --full --quick --downloads
python -X utf8 diffusion/lab/verify.py max offline standalone
```

The browser tests compare each cell center against a separate HarfBuzz run on the original TTF. They also check uniform areas for seams between adjacent squares. Script-free tests disable JavaScript. The switch suite traverses all six ordered pairs in each environment. It checks language, prompt, seed, edited noise, playback mode, replay speed, position, request privacy and optional malformed inputs.

Use `smoke.py` for focused tests. `--playback --sequence` verifies every requested Quick and Full axis value. Add `--short` to check only the Quick sequence. `--actions` covers inferred objects, dual-role settings, multi-subject controls and available group modes. `--examples` checks the default example prompts and seeded shuffle. `--controls` checks zoom, panning, text and stepped playback. `--steps` compares each step with HarfBuzz. For a font with replay metadata, `--panels` checks each displayed panel against its ordinary HarfBuzz step, tests 2× zoom and mobile cropping, and confirms cancellation and manual fallback. `--mobile` checks narrow layouts. Run `--profile` to compare Quick and Full replay on fresh Chromium pages using the same font and input. The report includes elapsed time and text paint counts where the browser provides them. It also compares the final pixels and the sequence of axis changes. The timing includes intentional frame holds and browser compositing. Browser memory measurements are optional and use psutil when installed.

Use `verify.py --full` for broad dictionary, editing, mobile, step and proof checks. Add `--quick` to reduce repeated checks. `--downloads` verifies the exported TTF, embedded checkpoint, manifest, text and standalone proof. It also checks array previews against NumPy.

Override the model file stem with `LAB_SLUG`, input path with `LAB_MODEL_OUT` and QA folder with `LAB_CHECK`. Directory overrides resolve relative to the lab source folder. For screenshots, set `LAB_SLUG` to `Neuron-XL`, `Neuron-Ultra` or `Neuron-Max` and run `python diffusion/lab/preview.py site 1440x960 390x844`.
