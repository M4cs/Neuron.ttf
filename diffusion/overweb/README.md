# Neuron.ttf Overland

Open the three files together from the `overland` folder. All work locally.

* **Neuron-Overland.html** edits a prompt, controls the seed and drives playback. Try the opening fox, then “a blue toad driving a car” and “a lonely robot fishing beneath a cherry blossom tree at sunset.”
* **Neuron-Overland-proof.html** uses CSS radio buttons to change the font and the PLAY axis without JavaScript. Choose Text, edit the words before the vertical bar, and choose Image. The editable text has no validation. Reload the page if the caption is invalid.
* **Neuron-Overland-letters.html** displays twelve live text runs with scripts disabled. Each run differs from the first by exactly one structural letter or is the first run itself. View A–J for poses. A, K and U compare scenery at a fixed pose. The complete 3,072-character noise suffix stays the same across all panels. Use Text to inspect every line.

## Study design

Each prompt has a character, action and color plus a setting, time and camera. Four allowed colors vary by character. The 36 subjects and 36 settings combine into 1,296 distinct choices. Alternate articles, action words and location phrases produce 3,675,600 accepted spellings. The UI passes the exact accepted wording to the font. A spelling can be valid yet awkward. For example, the grammar permits every article before every subject.

The [scene study](../scenestudy/README.md) gives the training split. The 1,728 source training rows exclude fox driving, toad fishing and robot riding. Actions share motion across characters. At compilation, learned pose regressions generate a finite bank of controls for all pairings. The held-out badge refers to the original source-art split. Each action has one prop type. The camera choices adjust a side view. Words such as “lonely” have no separate semantic variable. A seed may alter clothing and color along with the gesture. Body or wheel details can break apart.

## Text and controls

The text is a lowercase caption, a vertical bar, one structural letter, 3,072 noise characters and a closing period. The alphabet is A–Z and 2–7. Pose and backdrop buttons adjust the seed while keeping the caption fixed. The first value is `seed & 31`. The pose is that value modulo ten. The backdrop uses integer division by ten followed by modulo three. For wide seeds, the pickers preserve the high bits and choose one of values 0–29. Values 30 and 31 alias 0 and 1. Different full seeds generate different noise even if the structural value repeats.

The remaining 1,536 pairs determine reveal times and random draws. Each of the two TTFs has the identical GSUB program. The font parses the wording, chooses a foreground and backdrop, combines their spatial conditions and samples 1,536 latent codes on a 48 × 32 grid in eight steps. GPOS places the glyphs and COLR paints each block. The two fonts decode a code to 2 × 2 or 4 × 4 pixels. The editor manages only the controls, wording checks, seed expansion and playback. The proofs have no scripts or scene images.

## Rebuild and verify

Use the project tree or extract `overweb-rebuild.zip` and enter `diffusion/overweb`. This reproduces the lab from compiled TTFs, diagnostic fonts and sampling tables. Training and font compilation are separate operations. Node 22.22.0 and Python 3.13 were used here. The Python packages are pinned in `requirements.txt`. Only FontTools and Brotli are required to make the pages. Install the test dependencies to run the full checks. Chrome and Firefox use temporary local profiles. Set `FIREFOX_EXE` if necessary.

```powershell
python check_files.py
node syntax-test.mjs
node build.mjs --pair=overland --out=overland
python check_files.py --out
python validate.py overland
python routecheck.py overland
python smoke.py overland
python browsers.py overland chrome
python browsers.py overland firefox
python lettercheck.py overland
python archive.py
```

With prepacked verified transports, add `--prepared` to the Node build. For a compatible experimental pair, supply another `--pair=` and separate `--out=`. The packaging script checks the exact original baseline. Source files appear in `SOURCE.sha256`. The external input list is `INPUTS.sha256` relative to the parent of `diffusion`. Output hashes are in `DELIVERY.sha256`. Keep bytes and line endings intact.

The `site` version shares the model webfonts and has raw .ttf downloads. It contains no deployment configuration. The portable ZIP includes both TTFs, the local editor, both proofs and license notices. The evidence archive contains test outputs and original browser captures. The rebuild archive excludes training images, browser profiles and unpublished comparison data.
