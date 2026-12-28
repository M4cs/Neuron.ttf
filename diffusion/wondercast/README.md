# Wondercast

[Six sample drawings](pilot/studio.png) show the 192 × 128 training references. [The four actions](pilot/actions.png) use all seven characters. [The held designs](pilot/transfer.png) use the third design in each family. [The eight reserved combinations](pilot/held.png) are examples to evaluate after fitting. Every sheet uses procedural artwork drawn by this project. None of these examples has passed through a neural network or font.

## What is held out

Each character has two familiar designs and one design reserved before any pose, color or facing changes. A second restriction excludes particular character and action combinations across all of their designs. The frozen [plan](plan.json) and [group list](freeze.json) preserve 84 groups. All five splits use the same art direction, drawing routines and pose system.

| Character | Training designs | Held design | Excluded across all designs |
| --- | --- | --- | --- |
| Red panda | Bracken, Maple | Summit | Eating noodles |
| Robot | Harbor, Gauge | Beacon | Pouring coffee, painting at an easel |
| Fox | Russet, Brush | Fjord | Pouring coffee |
| Toad | Pond, Bark | Crest | Painting at an easel |
| Wizard | Midnight, Wayfarer | Astral | Holding a crystal |
| Cat | Tabby, Cloud | Sphinx | Eating noodles |
| Rabbit | Harespring, Lop | Snowcap | Holding a crystal |

| Split | Rows | Interpretation |
| --- | ---: | --- |
| train | 2,240 | Familiar designs and interactions in seven poses |
| calibration | 320 | Eighth pose of those same familiar combinations |
| test_action | 1,024 | Familiar designs with their reserved interactions |
| test_design | 1,280 | Reserved designs with familiar interactions |
| test_both | 512 | Reserved designs with their reserved interactions |

Four colors, eight poses and two orientations produce 64 variants per group. The 5,376 distinct image hashes include 2,688 exact horizontal reflections. There are 672 canonical actor-design-action-pose configurations. The three designs per character share source routines. Held designs therefore measure transfer within this artwork family. The prior Cast and Overland projects share some portrait code, so a model trained on another project might already know a face. These splits govern Wondercast only.

Each action uses one object. Holding, eating and pouring use a crystal, noodles and coffee respectively. Painting uses an easel with one of two pictures on it. This supports testing transfer of an interaction to another character. Unseen object drawing and open-ended language are separate questions.

## Reproduce

Use Node 22+, Python 3.10+ and NumPy on CPU. The original sibling sources required by the renderer are listed in [dependencies.txt](dependencies.txt). Keep their relative paths. From this folder run the following commands.

```sh
node inspect.mjs
node generate.mjs
node generate.mjs --check
python -B verify.py --check
node pilot.mjs
node portrait-sheet.mjs
```

On an existing build, skip the bare generate command. The check command redraws every example and compares the complete manifest and byte hashes. The audit-only alternative `node generate.mjs --audit` validates the renderer without reading a prior build or writing arrays. Local output folders are omitted from [the source list](whitelist.txt). Never refreeze the split during a fit.

## Python usage

From the parent diffusion directory, import the training module.

```python
import wondercast as w
d = w.load(verify=True)
training = [r for r in d.rows if r["split"] == "train"]
r = training[0]
idx = d.idx[r["id"]]
visible_roles = d.masks[r["id"]]
visible_parts = d.parts[r["id"]]
anchors = r["anchors"]

q = w.controls(dict(actor="robot", action="painting", canvas="wizard"), seed=0)
assert q["split"] == "test_action"
colors, parts, points = w.render(q)
assert w.geometry(q) == points
w.close()
```

The default `w.render()` draws a red panda eating noodles, a reserved action. Use `w.render_train(row)` to reject all nontraining rows. This API selects a supported source control. The id and split always derive from actor, design, action, color, gesture and facing. A UI seed indexes 16 variants. It is distinct from the frozen row seed, which records the common seed for a pose across actors and colors. Use `variant` for explicit selection. `w.render(row, direct=True)` bypasses stored output and asks the Node worker for a fresh drawing. Inference in a finished font must have no access to this module, images, layer masks, or target landmarks.

### Painting controls

[Matched canvases](pilot/canvases.png) show a red panda, fox and held robot with the wizard portrait, landscape and empty canvas respectively in each row. Every painting design × variant group has two examples with each picture across four colors. In the frozen set the parity of color index plus gesture selects the picture. That means the character alone is balanced, but a model could exploit the combination of color and pose. Use matched pairs when fitting an explicit canvas control.

```python
for (portrait, p), (landscape, q) in w.canvas_pairs("train"):
    assert portrait["id"] == landscape["id"]
    assert p[2] == q[2]
    # p and q each contain colors, part IDs and landmarks.
```

All 560 eligible painting controls have a counterpart available on demand. The pair preserves actor, design, action, color, gesture, facing, layer ownership and landmarks. Use the tuple of id and canvas as a unique key. Looking up the id in the stored array always returns the original frozen variant. The empty canvas is an optional intervention. The caption still describes painting at an easel in all three cases. The separate `canvas` field encodes the picture. The wizard and landscape are two authored compositions.

## Format and checks

The local output folder contains three headerless row-major unsigned byte arrays of shape (5376, 128, 192). The file idx.u8 stores colors 0–15 and transparent index 16. Parts.u8 stores visible ownership from the plan. Masks.u8 stores 0 transparent, 1 character, 2 prop and 3 effects. Filesystem names are lowercase. The JSONL file rows.jsonl maps id to controls and anchors. The manifest stores RGB colors, visibility statistics, checksums and the group ledger. Pixel indices in inclusive bounds use the full grid, while landmarks use 96 × 64 world coordinates. Point (x, y) maps to the center (2x + 0.5, 2y + 0.5) on the larger grid. Reversing orientation mirrors both masks and landmarks. The two paint corner names follow physical corners and therefore exchange horizontal screen order.

The generator checks the visibility and direct adjacency of both hands to the specific prop they should touch. A second check verifies that hands cover those props by comparing layers before and after the hand pass. All eye landmarks remain visible, no occupied sample hits the outer border, and the three easel support points land on their labeled tips. All 1,344 canvas swaps changed only pixels within the board. Every group has eight distinct wrist configurations after removing hip translation and mirroring.

The [independent audit](audit.json) checks all row identities and labels against the byte arrays. Its 168 direct redraws cover both orientations in every source group. For each of 168 canonical poses per action it tests four-neighbor connectivity along two stretches of noodle, the stream from spout to cup, the crystal and the brush. All 840 paths reached their target neighborhoods. Cutting the middle of each path made all 840 checks fail. These geometric checks apply to visible source labels. They do not measure recognition by people, perceptual plausibility or the quality of any trained font.
