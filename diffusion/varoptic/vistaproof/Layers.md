# One line, three resolutions

## Reproduce the paired Harbor specimen

This version reads Harbor's `picks.json` and the matching control receipts from the previously verified [private archive workflow](harbor.py). The 192 × 128 proof, archive, editor and training artifacts stay unchanged. Only `layers/harbor/tiers` receives new files. Keep all three original notices with the viewer and fonts.

```powershell
python -B layers.py harbor --cards 0 1 2 3 4 5 --paired --browser both --mode full
python -B layers.py harbor --audit --mode full
python -B alignment.py harbor
```

The initial dog and cat appear beside their second learned looks, followed by snowy mountain, waterfall, red panda and airplane. The dog seeds are 13 and 77. The cat seeds are 18 and 82. Each pair shares its starting composition, while the learned region choices and remaining noise differ. Changing resolution alone preserves the exact input and all 6,144 latent choices.

The full proof checks eight lines at 17 stages and three sizes. The browser runs include both desktop and narrow displays. The cross-check compares all eight 192 × 128 results to prior native measurements. Six examples also have full screenshot receipts from the 19-subject proof. The two alternate lines come from the archive controls.

## Vista

Use the same setup as [the main proof](README.md). Keep the three-size viewer separate from the 19-subject page. From `camera/lumen/vista/demo.html` the link text is **Compare three resolutions ↗** and its relative target is `../../../layers/vista/tiers/index.html`.

## Reproduce the six-scene Vista specimen

```powershell
python -B layers.py vista --cards 0 1 2 3 4 12 --browser both --mode full
python -B layers.py vista --audit --mode full
python -B alignment.py vista
```

These commands read the 192 × 128 base font, its sampler and its three source notices under `camera/lumen/vista`. The small and large variants live in `layers/vista/small` and `layers/vista/large`. Each must contain `Latent.ttf`, `Latent.json` and `decoder.u16`. The paths are relative to `NEURON_STORE`, by default `E:/Glyphs/Neuron-Research`. The output folder for this tool is `layers/vista/tiers`. Its adjacent `checks` directory stores evidence and temporary profiles. The browser pages don't require that directory. Keep the files, reports, generated training derivatives and temporary data on the research volume.

| Card | Prompt | Seed |
| --- | --- | ---: |
| 0 | a snowy mountain | 2 |
| 1 | a red panda in a forest | 3 |
| 2 | an airplane | 1 |
| 3 | a waterfall | 2 |
| 4 | a white daisy | 0 |
| 12 | an orange sunset | 1 |

Use `--cards` to select one to six unique zero-based rows of `cards.json`. Without the option, the CLI chooses the red panda, airplane and waterfall from the gallery. The three-subject mode permits explicit `--prompts` and `--seeds` in that order. For example, the pilot used `--prompts "a red panda in a forest" "an airplane" "a waterfall" --seeds 1 1 13`. The CLI can generate a diagnostic contact sheet with `--review 32` and optional `--review-width 96` or `--review-width 384` before packaging. Its sheets are diagnostic renders and are never included in the HTML.

## Validation

- The browser proof ships three unchanged, separate fonts. The 96 × 64 latent field and the input string remain fixed. Each decoder reads its own little-endian 16-bit dictionary of 12,288 entries. Each entry draws one, four or sixteen pixels. All dictionaries use the same 4,095 colors plus mask. A higher output resolution can draw finer local patterns while retaining the same global layout.
- Validate byte-identical GSUB, GPOS, GDEF, cmap, fvar and CPAL tables before rendering. Compare the base trace font with a numerical reconstruction of every step. Independently shape the exact same string through every final TTF. Read all 6,144 glyph IDs and positions and verify the terminal advance. Extract each palette index from actual COLR layers and glyph geometry. Compare with the base latent grid passed through the corresponding external decoder. Checking the IDs also catches mistakes where distinct latent codes happen to paint the same pixels.
- The viewer uses a single literal text node per scene. CSS controls change the family, the PLAY value and raw text visibility. No images, scripts, remote fonts, model files or external services are required. The HTML references three local fonts, raw input text files and three credit files by relative path.
- In browser modes the test opens a local file with page JavaScript disabled, an offline network context and a disposable browser profile. It clicks controls, verifies the same node identity, selects every raw byte, returns to the original picture and changes resolution twice during PLAY 8 for each scene and viewport. All displayed pixels must match the native reference at exact integer scaling. An initial mismatch gets one timed retry with the observation retained in the receipt. Additional widths cover layout only.
- A full run on six scenes exercises 306 native frames. Both browsers together cover 1,224 displayed frames, 300,810,240 pixels, 72 full text selections and 48 paused resolution switches. `--mode sample` covers all six scenes at steps 0, 8 and 16. `--mode quick` checks just the first scene at these three steps. A build without `--browser` only runs native checks and produces the page. The read-only audit needs both browser reports. It recreates the seeded grids and all expected screenshot hashes numerically without starting another browser.
- `checks/three-sizes.png` is the side-by-side native rendering. `checks/full/summary.json` binds the receipts to this page, input strings, font hashes and model check. Rerun browser verification after changing the specimen. The editor page is intentionally independent and is neither copied nor hashed by this proof.
- `alignment.py` optionally cross-checks the matched rows of the 19-class viewer, the three-tier gallery and the editor manifest. It compares exact strings, selections, latent states, decoded colors and screenshot hashes at the common 192 × 128 tier. Its additional count of pixels that differ from nearest-neighbor doubling measures local variation only. Use `--native-only` if browser receipts have yet to be generated.

