# Varplume

A paired-layer bird teacher for ten actions. The training examples are headless. An independent portrait fits between the two layers. The review sheets use frozen Varbirds labels on a uniform backdrop. No fitted model or font result appears in these sheets.

[Pelicans and pedals](pelican.png) · [All twelve cycling profiles](cycling.png) · [Ten actions](actions.png)

## Form and placement

The drawing paths in [art.py](art.py) use a continuous breast and throat, tapering feather groups, separate flight primaries, a fan tail, narrow shanks and either webbed feet or curled talons. An outstretched wing curves towards the gesture point. Vehicle poses fold its tip around the grip. The near wing sweeps behind the head for overhead gestures. The car door hides the lower body and the motorcycle frame hides the far foot. These are authored, stylized poses.

The source uses five editable body forms plus a reserved fork-tailed swift. Portrait designs and bodies are independent. The following links are suggested controls in [plan.json](plan.json). They are not a claim about natural taxonomy.

| Form | Default names | Traits |
|---|---|---|
| waterfowl | pelican, duck, seagull | broad keel, overlapping throat feathers and webbed toes |
| raptor | eagle, raven | deep breast, wide primaries and curved claws |
| songbird | parrot, toucan, cardinal, kingfisher | slimmer chest, long tail and small feet |
| penguin | puffin, penguin | upright mass, tapered flippers and compact tail |
| owl | owl | short, round body and marked breast |

`plumage(noun, layout)` provides a matching initial body color for the four portrait variants. The color control remains editable. There are ten authored feather ramps. Each maps to one of six equipment palettes. This source uses the ridge equipment design throughout.

## Loader

From the parent diffusion directory, inspect the labels with Python.

```python
import varplume as vp
import varbirds as birds

bank = vp.load(verify=True)
rows, heads, _ = birds.load("train")
name = rows[0]["noun"]
q = dict(action="cycling", design=vp.form(name), color=vp.plumage(name, 0), gesture=0)
back, front, anchors = vp.render_train(q)
head = birds.place(heads[0], *anchors["face"])
preview = vp.composite(back, head, front)
idx = vp.controls(q)["id"]
assert bank.rows[idx]["split"] == "train"
```

* The bank is read-only. `.back`, `.front`, `.backParts` and `.frontParts` have shape [4200,128,192] and dtype uint8. In the ink planes labels 0–15 are opaque and 16 is clear. Part ID zero means clear. `.roles` maps part IDs to 0 clear, 1 body, 2 equipment or 3 effect. The historical arm and hand anchor names refer to wing paths and feather tips here.
* Row order is action, body design, gesture, color. `render(q, parts=True)` returns both image planes, both part planes and the anchor dictionary. `controls(q)` contains the source ID, split and named pose. `render_train` rejects the withheld form and gesture. Only the train split belongs in fitting.
* Coordinates use the 96 × 64 stage. The canonical left-facing face centers fall on even x and y values. The neck is at (x, y + 9). Vehicle poses lift the eye line slightly where necessary for bill clearance. Compose the left-facing fields before reflecting for a right-facing font pass. The inspection API's exact reflection maps stage x to 95 − x, so the reflected inspection coordinates are odd. The stage is rendered directly at 192 × 128.
* Each source example contains empty foreground space for the head. Using `birds.place` with a supplied neural field requires no teacher lookup. A runtime font must implement its own trained fields, placement rules and layer composition. These source renderers run offline only.

## Splits and audit

The source plan assigns gesture 6 and the swift anatomy to evaluation. The independent Varbirds layout 3 remains a separate portrait holdout. The six training poses per action, five body forms and ten colors yield 3,000 training pairs. Pose holdout has 500, anatomy holdout has 600, and their intersection has 100. There are 420 action, design and gesture combinations before color. All 4,200 image pairs are distinct. Poses, drawing primitives and equipment are shared across forms, so the holdouts do not represent new species, artists or unconstrained motion.

[The audit](audit.json) verifies mask and anchor invariance across all ten color variants, then tests all 48 independent heads against all 420 distinct geometry groups. Over 20,160 combinations there was no head clipping. The smallest top margin was 6 pixels overall and 9 pixels for pelicans. All eye labels stayed visible. The lowest bill visibility was 89.74% while steering the car. Every bill pixel stayed visible for bicycling and motorcycling. No test applies denoising, latent quantization or font shaping.

For the 3,360 pairings matching the suggested anatomy, the test measures visible feather tips and feet around each grip, board or pedal anchor. It compares against the corresponding original equipment part within three native pixels of the anchor, using Chebyshev distance. On bicycles the visible extremities and corresponding handlebars and pedals overlap at every tested contact. All other expected contacts fall within one native pixel. The far motorcycle foot is fully hidden by design and is excluded. The test measures image overlap, not simulated physical forces. The open-eyed portrait set also means the sleeping sample reads as resting under a quilt. It does not teach eye closure.

## Provenance and replay

No downloaded art or third-party characters were used. The original bird paths and layer routines are local. Empty vehicle, prop and effect planes and joint coordinates come from `../varskeleton`. The common Python bank interface was adapted from `../varfur`. Shared controls use VarMotion pose labels, the Unified palette and Varbirds names. Only the audit and review sheets load the actual bird artwork. No scene or prompt-specific examples enter this body bank.

Run from this folder with the local varskeleton bank, Varbirds data, Python, NumPy and Pillow.

```
python -B plan.py
python -B build.py
python -B audit.py
python -B sheet.py
```

The plan, array contents and input hashes are checked against [freeze.json](freeze.json). The builder streams rows and verifies existing files without replacing them. [include.txt](include.txt) lists the private source and QA files. The regenerable 413 MB of raw arrays and the row index remain local in out2x. [sheets.json](sheets.json) lists the exact source and portrait IDs in each preview.
