# Neuron.ttf

Type a prompt, add a string of noise and change the font. A standard OpenType text engine runs the sampling steps and draws the image. The editor prepares the input and controls playback. You can also inspect the same text with JavaScript disabled.

## Current models

| Model | What to try | Live demo | Source on main |
| --- | --- | --- | --- |
| **Harbor 85** · 192 × 128 · 16 steps | Photo-style images with one of 85 subjects and an optional cue. Try `a castle in snow`. | [Editor](https://glyphs.maxbridgland.com/neuron/harbor/) · [No JS](https://glyphs.maxbridgland.com/neuron/harbor/proof.html) · [Offline kit](https://glyphs.maxbridgland.com/neuron/harbor/Neuron-Harbor.zip) | [Training and measurements](diffusion/varphoto/WIDE-TRAINING.md) · [Compiler](diffusion/varphoto/wide_native.py) · [Release checks](diffusion/varphoto/wide_release.py) |
| **Trail** · 192 × 128 · 8 steps | Pixel art with subjects, actions, objects and settings. Try `a pelican riding a bicycle in a rainbow valley`. | [Editor](https://glyphs.maxbridgland.com/neuron/trail/) · [No JS](https://glyphs.maxbridgland.com/neuron/trail/proof.html) · [Offline kit](https://glyphs.maxbridgland.com/neuron/trail/Neuron-Trail.zip) | [Latent compiler](diffusion/latent/) · [Checkpoint](diffusion/latent/detail/vartrail/) · [Proof builder](diffusion/varplain/) |

Both fonts sample a 96 × 64 grid of learned codes and decode each site into a 2 × 2 block of color. Their vocabularies are finite. A new seed can repeat a composition. Trail also uses authored rules for pose and placement.

**Harbor 85** ships as a working font in the offline kit. Its training and compiler code is here. Repeating the fit requires a separate training store with the original data and fitted weights. [Harbor 19](https://glyphs.maxbridgland.com/neuron/harbor-19/) remains available.

**Trail** includes the frozen inputs to rebuild both 192 × 128 and 96 × 64 fonts without a training corpus. In a fresh working copy, install the [latent build dependencies](diffusion/latent/README.md#rebuild-from-verified-arrays) and run

```sh
cd diffusion/latent
python -B -X utf8 rebuild_hd.py vartrail vartrail96
```

The compiler checks each binary and its intermediate frames. See the [script-free Trail tests](diffusion/varplain/trailproof/README.md), [research goals and checkpoints](RESEARCH.md) and [Glyphs website and editor source](https://github.com/M4cs/Glyphs).

## Earlier editions · XL, Ultra and Max

With Node 22 or newer in the repository root, run

```sh
node build.mjs
```

Open [Neuron XL](diffusion/lab/editions/Neuron-XL.html), [Neuron Ultra](diffusion/lab/editions/Neuron-Ultra.html) or [Neuron Max](diffusion/lab/editions/Neuron-Max.html) in a current desktop Chrome or Edge. The files appear after the build. For a stronger test, disable page scripts and open [the editable Ultra proof](diffusion/lab/editions/Neuron-Ultra-noJS.html). The proof uses HTML and CSS. All example inputs, including their noise, remain editable.

Try these prompts with seed `5218`.

- `a cow jumping over the moon`
- `a bird dreaming of a blue toad driving a red car`
- `a fox painting a cow jumping over the moon`
- `a blue toad driving a red car`
- `a robot wearing sunglasses playing a guitar on a stage`
- `a red panda riding a dragon in the sky`
- `a blue toad in a bathtub`
- `two robots wearing crowns in a palace`
- `langfr un crapaud bleu qui conduit une voiture rouge`

Select **Text** to see the input. **Stepped** lets you move between noise at 0 and the result at 16. **Realtime** advances the font's `PLAY` axis. Quick displays five frames. Full displays all seventeen. On compatible Chromium browsers the editor asks the font for the entire strip in one pass using PLAY 17. The CSS proof and other browsers can shape each frame separately. Speed depends on the text shaper, and the CSS proof can skip frames on slow devices. See [lab controls and examples](diffusion/lab/README.md).

### Edition comparison

| | XL | Ultra | Max |
| --- | ---: | ---: | ---: |
| Grid | 72 × 48 | 96 × 64 | 144 × 96 |
| Noise characters | 6,912 | 12,288 | 27,648 |
| Channels per spatial block | 1,392 | 2,304 | 4,288 |
| Total parameters | 75,949,040 | 124,667,232 | 231,683,744 |
| Denoiser parameters | 1,983,584 | 1,983,584 | 1,983,584 |
| Conditional probability rows | 1,310,720 | 1,310,720 | 1,310,720 |

Most parameters are binary spatial entries. Parameter counts here have a different meaning from those of a floating-point text-to-image network. Each edition uses 16 pixel states and 16 reverse steps. The shared grammar includes 2,062 subject labels, 144 settings plus paper, and 41,756 recognized forms. Alternate poses, props and scene variations count toward the label total. The language packs cover subsets. Spelling corrections and synonyms add no visual concepts.

### What happens inside the font

1. The input is `words 5218|` followed by two noise symbols per site, all in **one text run**. Use the supplied `noise.txt` for the chosen edition, preserving case and the exact number of symbols. The digits are optional. A prompt without the tape cannot draw an image.
2. OpenType `rlig` lookups recognize the words and assign up to four subjects including props, three relationships, colors, a setting and a light. Relations can select an alternate learned pose. For example, driving a car selects an open car and places the driver in its cabin. Placement and depth ordering are hand-authored. The foreground framing can change with the seed. Type `fixed shot` to hold the view still while changing noise.
3. Training fits binary spatial features and a shared signed projection. The compiler precomputes **partial** dot products for disjoint feature groups. The font selects, adds, rounds and clips these contributions and resolves visibility and conditioning at each location.
4. A trained categorical diffusion model supplies the reverse probabilities. The compiler evaluates the network over its finite input space and quantizes those probabilities into cumulative tables. At each step the shaper reads the current state and a bit from each of four neighbors, selects a distribution, and samples it with a permuted per-site draw. The initial noise is supplied in the string. The same complete string and step always give the same result. A font has no independent randomness.
5. The grid becomes colored copies of **one square outline**, placed by `GPOS` and painted by `COLR` and `CPAL`. `PLAY` selects how many steps to execute. The output contains no frame atlas, PNG, SVG or scene-specific outline.
6. `DIFW` stores an optional compressed NumPy checkpoint. `DIFS` records the configuration and digests. Browsers execute the compiled `GSUB` program. They do not run PyTorch or load the archival tensors. The hosted WOFF2 omits the checkpoint. The download restores the exact full TTF, including the weights.

The interactive page builds the input, manages playback, displays its interpretation, and can translate familiar emoji to words. It never calculates pixel colors. The script-free proof is useful for separating those conveniences from the font itself.

### Limits worth testing

This is a specialized neural pixel-art model. It can retain a very close approximation of an individual training design. Many seeds converge to nearly identical interiors. It combines known designs, with hand-built arrangements and learned local denoising. A novel phrase may work through a synonym or a looser substitute. Very unfamiliar objects, complex poses, negation, relative sizes and actions outside the grammar can fail. Hands, wheels and overlapping faces are particularly demanding. Some language tags help resolve ambiguity. The font does not translate arbitrary sentences.

Use a desktop browser that preserves long text runs, enables required ligatures and kerning, and supports color variable fonts. Wrapping, letter spacing, run segmentation, font substitution or stripped tables may break the program. Installing the font system-wide is unnecessary.

### Build options

| Command | Result |
| --- | --- |
| `node build.mjs xl`, `hd` or `max` | One edition and its lab in `diffusion/lab/check-<key>/` |
| `node build.mjs --fonts-only` | Full TTFs, diagnostic parsers and metadata |
| `node build.mjs --lab-only` | Repackage previously built editions |
| `node build.mjs lite ink` | Two earlier research editions |
| `node build.mjs --compressed` | Standalone players and compact assets in `diffusion/lab/editions/site/` (requires Python with FontTools and Brotli) |
| `node build.mjs hd --fonts-only --scalar` | Slow reference implementation of the same compiler operation |

The compiler reads the frozen parameters in `diffusion/xl/out`, `diffusion/hd/out` and `diffusion/max/out`. It writes `Neuron.ttf` there. The separate `Parser.ttf` stops immediately after semantic parsing so vocabulary tests can run quickly. Training images and source artwork are unnecessary for compilation. The full-resolution web labs are large. Serve their hosted directories together, with Ultra under `ultra/` and Max under `max/`. The offline HTML files work directly from disk.

### Verification and experiments

Node alone is sufficient for compilation. For numerical and browser checks, use Python 3.13 with the packages in [requirements.txt](requirements.txt).

```sh
python -m pip install -r requirements.txt
python verify.py --level quick --release
python verify.py --posterior --language
python verify.py --level all
python verify.py --browser
```

The longest check shapes all subject and scene labels with the real font. The browser test uses a local Chrome installation with external requests blocked. See [training and reconstruction](TRAINING.md), [accuracy and timings](RESULTS.md) and [the optional Blood experiment](experiments/blood/README.md).

## Provenance

The indexed training sources include Microsoft Fluent Emoji Flat under the [MIT license](diffusion/atlas/data/Fluent-LICENSE.txt), original artwork and procedurally sampled settings. Vocabulary generation uses [Princeton WordNet 3.0](diffusion/atlas/data/WordNet-LICENSE.txt). Details and other sources are in [the vocabulary notes](diffusion/expand/SOURCES.md) and [lab typeface notices](diffusion/web/licenses.txt). Third-party rights remain with their respective holders. This research repository does not grant a new public license.
