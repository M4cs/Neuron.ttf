# Original indexed subjects

The 32 subjects in `out/subjects84.json` are inputs to the projection learner. Each was authored directly on an integer pixel grid. The training set has no embedded fonts or external pictures.

The first three entries are an open roadster, a bicycle and a motorcycle. `out/vehicles84.json` contains those same three entries for an independent trial. Include them once. The next seven are geometric studies. The remaining 22 cover concrete nouns such as a glass fishbowl, pie, carrier, kettle-shaped pitcher, furniture, equipment, a robotic shark and a platypus.

## Reproduction

Run from this directory using Node 22 or newer.

```sh
node bake.mjs
node bake.mjs --check
node measure.mjs
```

The bake uses Node built-ins and the local files `pixels.mjs`, `mounts.mjs`, `vehicles.mjs`, `nouns.mjs`, `solids.mjs`, `goods.mjs`, `street.mjs`, `home.mjs` and `other.mjs`. Use `--vehicles` to emit just the first three and their placement values. Use `--check` for read-only comparison. The full set is deterministic, with SHA-256 `22f001e61c221f37f3b2e87b8b4ec09ae5e17b9ff6566a046794da2e65fe49f3`.

Each row follows the action-set format. Its `shape` is an array of three elements. The first is the side length 84. The second is seven RGB triplets. The last is a Base64 encoding of 7,056 unsigned bytes in row-major order. Zero means transparency. Values 1 through 7 select palette entries 0 through 6. Every mask is unique. The least frequent ink occurs 17 times. Each subject has a default scene in the common 144-setting catalog.

## Optional audits and proofs

```sh
node audit.mjs
node audit.mjs /path/to/diffusion/xl/out
node sheet.mjs
node proof.mjs
```

The audit reads the frozen X2 vocabulary by default or a supplied folder with `vocab.json`, plus actionset3 poses and venues and the atelier cast. All 32 IDs and 237 explicit aliases clear both the frozen vocabulary and the released XL vocabulary. The release currently sends nine additional terms to approximations such as a die for a cube. `out/alias-upgrades.json` records the proposed remaps separately. Review those before automatically adding IDs with spaces as aliases. Existing artwork and vocabulary are untouched.

The two proof scripts use `pngjs`. `sheet.mjs` renders the index planes into `out/contact.png` with a key in `out/contact.txt`. The files `out/subjects-1.png` through `out/subjects-4.png` show larger stills. `proof.mjs` reads the atelier observations for a registration sheet, selects only the seated training split, and checks that the four test actors are absent before drawing. The training bake has no dependency on that material. The previews illustrate source geometry. Learned outputs may differ.

## Vehicle placement

Each vehicle faces left. The actor is operand A and the vehicle is B. Each box contains the horizontal center, vertical center and scale in thousandths. Order runs front to back. The car covers the rider’s lower body, while the bike riders cover their frames.

| Subject | Actor A | Vehicle B | Order | Steering bounds in the vehicle grid |
| --- | --- | --- | --- | --- |
| vintage-roadster | 538, 515, 715 | 500, 646, 1430 | 1, 0 | x 29–41, y 28–39 |
| vintage-bicycle | 532, 399, 693 | 500, 636, 1004 | 0, 1 | x 24–40, y 15–22 |
| vintage-motorcycle | 526, 404, 791 | 500, 635, 1130 | 0, 1 | x 23–40, y 18–25 |

`out/mounts.json` gives both wheel or handlebar contacts and the hip center in continuous 84-cell coordinates, plus their display coordinates. Pixel centers lie at integers plus 0.5. The three reference points are shared means from twelve training riders. All riders use the same rigid box per vehicle. The largest difference introduced by rounding placement boxes is 0.0352 of one source cell. This quantifies coordinate conversion only. Individual anatomy and model error can move a hand outside its intended contact.

`out/vehicles.png` shows the original vehicles. The two registration sheets in `out/mounts-72.png` and `out/mounts-144.png` use the first four training actors in source order, a fox, robot, cat and rabbit.
