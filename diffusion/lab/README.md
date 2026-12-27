# Neuron.ttf lab

Type `a blue toad wearing a gold crown driving a red car` and press **Generate**. Select **Text** to see exactly what the browser shaped. The prompt, seed, separator and noise are one line of text. Switch back to **Image** and choose **Stepped**. Step 0 shows the noise. Each subsequent step runs more of the font’s learned substitution program.

Try a recent desktop Chrome or Edge browser. Some other text engines split long strings or do not apply the required font features. The interactive player and the script-free proof use the same OpenType program.

## A first experiment

1. Start with **Stepped** and select the last step. Try `a blue toad driving a red car` with seed `5218`.
2. Open **What the font read** with the chevron below the prompt. Follow how `car` becomes a convertible and why a highway appears. Change the second color, the action or the scene. Each control edits the prompt.
3. Choose **Framing → Fixed shot** and change the seed. Compare **New noise**, which replaces the symbols after the bar. Leave the prompt and seed alone for this comparison.
4. Select **Source text → Edit**, change a single noise symbol, and apply the line. Select **Text** to check it. **Copy text** preserves the entire input. The seed alone cannot reproduce custom noise.
5. Choose **Save HTML**. Open the downloaded file with JavaScript disabled, edit the prompt and replay. The exported document contains your exact input, the full TrueType font and CSS.

## Playback

| Control | Behavior |
| --- | --- |
| **Realtime** | Advances the `PLAY` axis after each paint. A slow text engine extends playback. Pause and resume at any step. |
| **Stepped** | Holds one integer `PLAY` value. Changing the prompt preserves that step. Select the last step for a finished image. |
| **Step strip** | Select a number or use previous and next. On a narrow 16-step player, drag the discrete slider and release to render. |
| **Keyboard** | Outside input fields, use ← and → for one step, Home and End for the endpoints, or a digit for steps 0–9. Shift plus 0–6 selects 10–16 where available. |
| **More shortcuts** | T switches between text and image. F opens fullscreen. Ctrl or ⌘ plus K opens the dictionary. Enter in the prompt generates. Escape restores the last applied prompt. |

In the proof, **Realtime** is a looping CSS animation. On slow devices the browser may skip displayed steps. **Stepped** uses native radio buttons and CSS selectors. Focus a step before using the arrow keys. Choose **Edit prompt** to replace only the words and optional seed. **Edit noise** exposes the symbols after the bar. Keep their length and alphabet intact. The script-free editor has no input validation.

## Reading a prompt

The current models read up to three subjects in order. Put a color before each English noun and a relationship between nouns. Try `a robot wearing sunglasses playing a guitar on a stage` or `three pink bunnies on a beach`. A relationship places learned subject designs in a preset arrangement. Some actions choose a different version of the second subject. Some action pairs share a layout. The imagery can have awkward overlaps or stray pixels, and a subject’s silhouette often stays recognizable across seeds.

The dictionary covers a finite vocabulary. The readout distinguishes matched words, mapped aliases, approximate terms, filler and skipped words. Approximate terms stay out of the dictionary suggestions. Broad associations only apply when the prompt has no stronger match for a subject, color, scene or light. Unknown style tags such as `3D` and `4K` do not increase the resolution. Negation is unsupported, so a named object may still appear.

The interactive editor can simplify accented letters or turn familiar emoji into words. It reports these adjustments. The font receives the resulting words shown under **Source text**. The script-free proof sends exactly what you type.

### Framing, seed and noise

By default the font uses the last two seed digits to choose a framing preset. **What the font read** shows that choice. An explicit camera phrase overrides it. With **Fixed shot**, changing a seed keeps the camera still while changing the random draws. Try `close up`, `wide shot`, `on the left`, `mirrored` or `tilted right`. The first matching camera directive wins. Removing it from the Framing picker restores automatic framing.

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

Run commands from the directory containing `diffusion/`. The builder uses Node’s standard library. Supply an already compiled model in `diffusion/<model>/out/` with `Neuron.ttf`, `Neuron.json`, `vocab.json`, `training.json` and `noise.txt` from one build. Substitute the actual model directory names for `xl` and `hd` in these examples. The interface uses `brand.mjs`, `grotesk.woff2`, `mono.woff2` and `licenses.txt` from `diffusion/web/`.

```sh
node diffusion/lab/build.mjs xl --alt-title="Neuron Ultra" --alt-online=ultra/
node diffusion/lab/build.mjs hd --out=ultra --title="Neuron Ultra" --alt-title="Neuron XL" --alt-online=../
```

Each invocation writes into a directory under `diffusion/lab/`, by default `out/`. The first command writes the following files.

| File | Purpose |
| --- | --- |
| `site/index.html` | Interactive lab for a static web server |
| `site/proof.html` | Editable, script-free CSS player for the same web server |
| `site/Neuron-XL.ttf` | Adjacent font for uncompressed builds |
| `Neuron-XL.html` | Offline interactive lab with the complete font embedded |
| `Neuron-XL-noJS.html` | Offline, editable proof with the complete font embedded |

For a combined site, place the contents of `ultra/site/` in `out/site/ultra/`. Place offline editions side by side. XL and Ultra links load the other font only when selected. They pass the prompt, language, seed, playback mode and selected step through a validated URL fragment. Fragments stay out of HTTP requests, but can remain in local browser history. The receiving model uses its own default noise, since the two sizes require different input lengths. When schedules differ, the link scales the selected position to the closest step of the other model.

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
| `--compressed`, `--shards=3` | Use separately packaged web assets |

For a compressed build, supply `<slug>.woff2` and `<slug>.ttf.gz.1` through `<slug>.ttf.gz.N` beside both web pages. Split a single gzip stream into consecutive byte ranges. With `--shards=1`, supply one `<slug>.ttf.gz` file. The page renders with a compact WOFF2 that carries the complete compiled model and can omit the `DIFW` checkpoint table. The downloadable TTF retains that checkpoint. The player requests the original font only when the user downloads it, saves a standalone proof, or opens the font inspector. Use a clean output folder to avoid distributing superseded files.

The two commands above build separate folders. To assemble both sizes from a fresh build, the following cross-platform Node command copies the second edition into the first edition’s folder.

```sh
node --input-type=module -e "
import { cpSync } from 'node:fs'
const lab = 'diffusion/lab/'
cpSync(lab+'ultra/site', lab+'out/site/ultra', {recursive:true})
for (const file of ['Neuron-Ultra.html','Neuron-Ultra-noJS.html']) {
  cpSync(lab+'ultra/'+file, lab+'out/'+file)
}
"
```

Open `diffusion/lab/out/Neuron-XL.html` directly for the offline lab. To preview the hosted directory at [localhost](http://127.0.0.1:8000/), run `python -m http.server 8000 --bind 127.0.0.1 --directory diffusion/lab/out/site`. The Glyph Arcade links expect a parent gallery. They can be adjusted with the hub flags above.

## Verification

Run the checks from the repository root. `grammar-check.mjs` uses Node alone. The Python checks use NumPy, Pillow, uharfbuzz and Playwright. The browser helper `qa/browser.py` launches a temporary profile using locally installed Chrome, or Edge with `QA_BROWSER=msedge`. It serves local files over loopback and blocks remote page requests.

```sh
node diffusion/lab/grammar-check.mjs xl hd
python -X utf8 diffusion/lab/verify.py xl site proof --full --downloads
python -X utf8 diffusion/lab/verify.py hd site proof --full --quick --downloads
python -X utf8 diffusion/lab/verify.py xl offline standalone
python -X utf8 diffusion/lab/switch-check.py site offline
```

The browser tests compare each cell center against a separate HarfBuzz run on the original TTF. The script-free tests disable JavaScript. `--full` exercises playback, editing, mobile controls and all step positions. Add `--quick` to reduce repeated checks. `--downloads` verifies the exported TTF, embedded checkpoint, manifest, text and standalone document against the original data. It also checks the array previews against NumPy.

The optional parser test needs `diffusion/engine/parse.py` and a matching `Parser.ttf`, `Parser.json` and `vocab.json` from the compiler’s `--parser` build in the selected model’s output folder.

```sh
python -X utf8 diffusion/lab/parser-check.py xl --all
python -X utf8 diffusion/lab/parser-check.py hd --languages
```

It compares the UI’s reading of subjects, colors, relations, scenes, lighting, framing and seeds with the real OpenType parser. `--languages` includes scoped and shared aliases. `--all` additionally includes all English dictionary and fallback entries.

By default `verify.py xl` checks `diffusion/lab/out` and `verify.py hd` checks `diffusion/lab/ultra`. The switch test starts in `out` after assembling the two editions. It verifies both directions, localized prompts, malformed fragment handling and request privacy. Override directory and naming conventions with `LAB_OUT`, `LAB_SLUG`, `LAB_ALT`, `LAB_MODEL_OUT` or `LAB_CHECK`. Directory overrides resolve relative to `diffusion/lab/`. For screenshots, run `python diffusion/lab/preview.py site 1440x960 390x844`.
