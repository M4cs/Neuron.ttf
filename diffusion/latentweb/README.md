# Neuron.ttf latent lab

The editor shapes one text run. A prompt, a vertical bar, 3,073 random characters and a final period are the entire input. The first random character chooses a layout. Each of the 1,536 remaining pairs supplies a reveal time and a categorical draw. The font combines the prompt parts, samples the latent grid, decodes it, positions the glyphs and paints the result. JavaScript controls the editor, validates spelling, expands a deterministic seed and sets the PLAY axis.

The proof contains no script. Its nine radio buttons change the PLAY axis through CSS. Select **Text**, edit the phrase before the bar, then select **Image**. Keep the random characters and final period intact.

## Build

Run these commands from this directory after compiling the models. Use Node and a Python environment with FontTools, Brotli, NumPy, uharfbuzz and Pillow. Browser checks also need Playwright for Python, websockets, local Chrome and local Firefox. The shared UI fonts and logo come from `../web`. Tests import the project shaper in `../latent` and local browser helpers in `../../qa`.

```powershell
node build.mjs --model=../latent/design/fit/split --out=lab96
node build.mjs --model=../latent/detail/modal --out=lab192
node build.mjs --model=../latent/detail/context --out=labContext
```

The first build uses 2 × 2 blocks on the shared 48 × 32 latent grid. The second uses learned 4 × 4 blocks. The third also reads neighboring latent codes during decoding, so detail can change as nearby tiles are revealed. All three accept the same phrases, seeds and PLAY values. Build each in its own output folder. Rebuilding in place reuses a verified WOFF2 when the raw font is unchanged.

Open `Neuron-Latent-lab.html` directly from a generated folder for the offline editor. Keep `Neuron-Latent-proof.html` alongside it for the script-free link. The proof also works on its own. Each file embeds the native model font. The `site` directory separately contains both HTML pages, a shared WOFF2 and the raw TTF. The packer compares each font table byte-for-byte, allowing the WOFF2 normalization bit and checksum adjustment in `head`.

## Check a build

Use the same `--model` and `--out` values as above. The paired gallery uses `lab96` as its baseline.

```powershell
node syntax-test.mjs ../latent/detail/context/Latent.json
python audit.py --model=../latent/detail/context --out=labContext
python verify.py --model=../latent/detail/context --out=labContext
python firefox.py --model=../latent/detail/context --out=labContext
python gallery.py --model=../latent/detail/context --out=labContext
foreach ($browser in 'chrome','firefox') {
    python variants.py --model=../latent/detail/context --out=labContext --browser=$browser
    python precision.py --model=../latent/detail/context --out=labContext --browser=$browser
    python timing.py --model=../latent/detail/context --out=labContext --browser=$browser
}
```

The syntax test exhausts accepted UI spellings and combinations. The separate audit shapes the listed alternatives and compares nine opening frames to HarfBuzz. For compositional 192 × 128 builds it independently checks sampled codes, compiled traces and decoded pixels. The 2,048-code models share frozen priors in `../latent/design/fit/split`. New 4 × 4 decoders can use `audit.py --prior=path/to/priors --bank=path/to/decoder` with their own source. These checks establish playback and rendering parity. They do not measure semantic quality on unseen prompts.

Screenshots and reports stay in `check/<output name>`. Open `gallery.html` there for a fully embedded, script-free comparison. Its two rows use the same input in each column. Chrome checks every cell at PLAY 0, 4 and 8.

## Raster checks

The main matrix covers 1440px and 390px viewports at 1× and 2×, 1280px at 1.25×, 390px at 1.5× and 3× and 320px at 1×. The narrow screen sweep includes 320, 345, 360, 375, 390, 412, 430 and 480 CSS pixels at 1×. These are desktop browser emulations.

Each screenshot uses the current CSS coordinates. Every output pixel center is compared with a native HarfBuzz run decoded from the font's own outlines, positioning and palette. Flat regions use only model pixels whose eight neighbors have exactly the same color. Every physical pixel in those regions is sampled. A channel error above four counts as a gap. The report also records the maximum channel error and every inexact center. Real color boundaries are excluded from the gap count because scaling can legitimately blend adjacent colors.

The control replaces the small perspective transform with `translateZ(0)`. That substitution can leave all centers correct while exposing grid lines in uniform areas. The 96px checks disable decorative corner clipping to measure every pixel. The 192px build preserves all four corners directly. On narrow 1× displays, an integer title line height prevents the image from beginning at a fractional vertical offset.

`timing.py` reports a cold local page load and 27 radio-button transitions. Two animation frame callbacks allow a paint between observations. These figures include scheduling, browser shaping and painting. Separate HarfBuzz times only measure the native shaping call. `raster.py` optionally profiles Firefox at alternative intermediate raster sizes and reports edge interpolation as well as flat-region errors.

## Source files

Run `python archive.py` after the context checks to create source, offline demo and evidence archives in `check/release`. The script includes only the files it lists, verifies every ZIP entry and writes SHA-256 checksums. The source archive is a project subdirectory and needs the shared model and QA dependencies above. The offline archive works independently.

Build inputs are `build.mjs`, `pack.py`, `icons.mjs`, `controls.mjs`, `syntax.mjs`, `tape.mjs`, `ui.js`, `frame.html`, `editor.html`, `extras.html`, `proof.html`, `style.css`, `compose.css`, `proof.css` and `detail.css`.

Verification and gallery sources are `syntax-test.mjs`, `audit.py`, `tape.py`, `verify.py`, `firefox.py`, `variants.py`, `precision.py`, `timing.py`, `raster.py`, `gallery.py` and `gallery.css`. Keep generated directories and temporary profiles out of the source tree when copying the experiment.
