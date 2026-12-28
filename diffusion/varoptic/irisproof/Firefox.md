# Lens proof and interactive Firefox checks

Both tests run offline from disk. The editor and the script-free proof are separate pages.

## Script-free Lens proof

The Lens proof uses the actual Lens font, its adjacent TF Flowers attribution file, and the six prompt and seed pairs selected from `picks.json`. The order is fixed by zero-based indices 0, 2, 3, 4, 6 and 9.

| Prompt | Seed |
|---|---:|
| a sunflower | 21 |
| a daisy | 25 |
| a dandelion | 5 |
| a tulip | 16 |
| a rose | 1 |
| a tulip | 27 |

Open `camera/lens/plain/index.html` and keep `Lens.ttf`, `TF-FLOWERS-CREDITS.txt`, `inputs.txt` and the `inputs` folder beside it. The six examples are selectable. The same text node carries each input while CSS selects the font and the PLAY step. As in Studio, a smaller native model learned from offline GPU diffusion teacher outputs.

The 47,416,708-byte font loaded successfully in Chrome 159.0.8154.113 and Firefox 162.0.2 on Windows. The reference matched 102 native frames and 626,688 trace tokens. At the two integral viewing sizes, all 408 captures matched all 100,270,080 tested display pixels. The run took 95.583 seconds including a 21.396-second native check. The shaping call had a median of 60.783 ms. These are machine-specific observations.

## Interactive editor

Use `camera/<model>/demo.html` to exercise the separate interactive page. The editor embeds the font and uses JavaScript for input preparation, status, controls and playback. The independent Firefox driver enables page scripts and starts a disposable local profile in offline mode. It checks that the browser reports itself offline and that no HTTP resource appears in page timing. The automation channel is a local loopback Firefox BiDi connection. No public server or external navigation is involved.

The driver uses mouse and keyboard events for edits, buttons, seed wraparound, the slider, examples and the text toggle. A diagnostic observer records the step labels through pause and resume. It also compares the selected text node, regenerates the expected full input in Python and shapes it directly for pixel checks. The font link is clicked, the downloaded bytes are checked against the original and the temporary profile is discarded. The system clipboard is untouched.

The local test changes only the main image's background between black and white for the gap check, then restores it. Interior measurements exclude three display pixels around the outer edge. A difference greater than two levels in any RGB channel flags possible leakage. Non-integral resizing can also mix adjacent colors even without gaps. We therefore report center errors independently.

| Firefox result | Studio | Lens |
|---|---:|---:|
| Interaction states | 43 | 43 |
| Viewport widths | 15 | 15 |
| Main-image comparisons | 19 | 19 |
| Comparisons exact at all native cell centers | 18 | 18 |
| Interior pixels affected by background | 0 of 933,332 | 0 of 933,332 |
| Downloaded TTF bytes, exact hash | 26,884,684 | 47,416,708 |
| Session seconds | 56.884 | 59.272 |

The 320px viewport was the only sampled width with center differences. Its frame was about 259 physical pixels wide for 192 source cells. Mean absolute channel error was 2.443 for Studio and 2.173 for Lens on a 0–255 scale. The slider was cramped at this width. A second control row would give it more room. No overflow or clipping was measured at any of the 15 widths from 320px through 1440px. These checks cover desktop Firefox at device pixel ratio 1, with no physical mobile-device coverage.

## Reproduction

Use the environment described in [the parent instructions](README.md). The interactive page and complete numerical exports must already exist. All generated artifacts go below their own model folder. The reusable drivers live in this source directory.

~~~powershell
$env:NEURON_STORE = 'E:/Glyphs/Neuron-Research'
$env:PYTHONPATH = (Resolve-Path ../../../../packages).Path
python -B run.py lens
python -B review.py lens --selected
python -B audit.py "$env:NEURON_STORE/camera/lens/plain"
python -B interactive.py studio
python -B editor_audit.py studio
python -B interactive.py lens
python -B editor_audit.py lens
~~~

The script-free summary and timing are in `plain/checks/full/`. The selected frame sheet is in `plain/checks/selected.png`. Each interactive report and its PNG captures are in `interactive-firefox/`. Run the editor audit against the same page revision and matching export. Keep the local outputs, source photos, weights and photographer credits out of source control.
