# Varmotion

[The projected examples](pilot/actions.png) pair 32 previously learned faces with original sports, dance and resting poses on a 192 × 128 indexed canvas. Only the two headless body layers are training data. These are source illustrations and placement checks. A browser or font never runs this drawing module.

Each row of the sheet uses one of snowboarding, skateboarding, surfing, dancing, running, jumping, sleeping and cycling, in order. Columns show the padded Ridge jacket, Relay sports kit, Starling split coat and reserved Orbit suit. All poses have six palette variations. A fitted costume has six training gestures and two reserved gestures. Orbit is held entirely. The resulting train, test_pose, test_design and test_both counts are 864, 288, 288 and 96.

## Usage

From the parent diffusion directory with local outputs built, use the following Python API.

```python
import varmotion as vm
d = vm.load(verify=True)
row = vm.controls(dict(action="cycling", design="ridge", gesture=0, color="blue"))
back, front, anchors = vm.render_train(row)
back, front, back_parts, front_parts, anchors = vm.render(row, parts=True)
assert anchors["face"] == [43, 17] and anchors["neck"] == [43, 26]
```

The memory maps d.back, d.front, d.backParts and d.frontParts all have shape (1536,128,192). Colors use indices 0–15, with 16 transparent. Visible part IDs start at 1, with 0 clear. Indexing vm.ROLES by parts gives 1 body, 2 equipment and 3 scene accents. Contacts use 96 × 64 coordinates. Project a head into the middle plane at row["face"], radius 11. The neck is always nine world units below the eye center. Composite the front over the placed head over the back. Mirroring through controls is an augmentation, separate from the stored left-facing poses.

## Verification

In this directory, run `node generate.mjs` once, or `node generate.mjs --check` for an existing build. Use `python -B audit.py --check` for label checks. For head integration use `node pilot.mjs`, `python -B pilot.py` and `python -B audit.py --heads --check`. The exact sibling files are listed in [dependencies.txt](dependencies.txt). Only head validation needs varbodies and the trained noun checkpoint under latent/detail/vardata/nouns. The optional head audit and examples use the local trained projection module and require its original [source record](../varbodies/SOURCES.md), including the bundled [Microsoft](notices/Fluent-LICENSE.txt) and [Princeton](notices/WordNet-LICENSE.txt) notices. Head images and model parameters are absent from the raw corpus.

The 1,536 rows comprise 256 unique ownership geometries with six colors. All 10,944 source checks passed. Removing the corresponding target defeated all 608 selected contact probes. All 32 portraits were tested on every geometry, for 8,192 placements. The upper layer covers the eye centers only in sleeping poses, where it draws a sleep mask. Up to 59.4% of head pixels can be obscured in these poses. A frontal portrait can be mirrored, but the expressions and camera are fixed. These checks concern visible labels and geometric placement. They do not establish model generalization.

[Source audit](audit.json) · [Head integration](projections.json) · [Portable files](include.txt)
