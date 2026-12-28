# Vardrive

The original training renderer draws six toad bodies and six open cars with a shared steering and visibility rig. Brook, Dune, Willow and Spade are the four training bodies. Roadster, Fin, Buggy and Tourer are the four training cars. Moss, Cinder, Racer and Landau are separate test designs. There are twelve original designs, eight exposed, four held. Their cross product gives 36 combinations. Recolors and poses reuse these designs. The renderer and proof sheets are offline supervision only.

## Exposure

The selection digest is `a7f9d41ba410e0f94bdba37b2db821f823c8137ae0f9924aed1a53cda6097672`. See plan.json and freeze.json for the design-level and pose selection fixed before the first render. Twelve pairings train. Brook/Fin, Dune/Buggy, Willow/Tourer and Spade/Roadster are the four new pairings of familiar designs. Eight combinations hold only the toad, eight only the vehicle, four both. The separate city holdout applies to this package only. Previously exposed artwork and settings in a larger project must be disclosed separately. Use seeds 0 through 199 in training and reserve 200 through 215. The full 12 × 200 selection has 2,400 design and pose tuples before paint, driver color and lighting.

## Python

From diffusion with Python, NumPy and Node 22, run the following.

```python
import vardrive as v
row = dict(color="blue", light="sunset", paint=0, setting="mountains")
params = v.controls(row, 0, "brook", "roadster")
ink, parts, anchors = v.render_train(row, 0, "brook", "roadster")
v.close()
```

`render` also allows test designs and the intermediate original profile controls. `render_train` enforces the pose and split guards when given the setting. Unspecified settings are world-independent. The 192 by 128 samples share the project's 16-color palette, with ink 16 clear, part 0 clear and 1 through 14 for the driver. Anchors use the 96 by 64 coordinate system and include face, near and far hands on the rim, both axles, screen, hip and hidden feet. Standard camera is left profile, cx 55, cy 41, floor 59. Right mirrors the whole design. A single CPU worker is reused. The controls are lean, steering, reach, pitch and bounce. Light includes dawn, daylight, sunset and moonlight. The blue ramp follows the teal and cyan project inks.

## Reproduction

Keep the sibling source packages designstudy, detailstudy, scenestudy and caststudy available for rasterization, world proofs and sheet encoding. The procedural artwork is original and uses no external images.

```sh
python -m vardrive.check
cd vardrive
node pilot.mjs
node audit.mjs
node verify.mjs
```

The 16 road-context samples combine the held poses with authored backdrops. Each row cycles through four training cars. The six fixed blue-on-red samples in pilot.png include held designs. These are supervision examples. No learned output is implied.

All 7,776 left-facing blue-on-red sunset cases passed the checks in pilot/audit.json. Each pairing produced 216 distinct indexed images and 215 or 216 distinct silhouettes. Each hand touches its own wheel arc by four-neighbor adjacency within ten output pixels of its anchor. Every hip center is covered by the door, both legs and feet are hidden, and the door covers at least 1,163 driver pixels measured before car painting. The initial layout obscured 270 far-hand centers. Moving four screens and steering hubs corrected these failures. Source masks show projected overlap, not inferred depth, normal force or generated fidelity. The smaller Python QA separately checks 16 mixed-color controls, mirroring and exposure guards.
