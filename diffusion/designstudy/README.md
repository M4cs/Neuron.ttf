# Four shores

An original procedural training corpus for small indexed scene models. A character can fish, fly, read or play a guitar against four waterside settings. Every surface is drawn directly on a 96 by 64 integer grid. The images use one shared 16-color palette. The generation scripts, the labels and the masks are offline training material. The illustrated sheets show reference targets. A trained model's predictions need their own evaluation.

## Reproduce

From this directory run `node reproduce.mjs` with a current Node.js release. This was tested on Node 22.22.0. The generator uses only Node built-ins. A clean checkout requires the included plan, frozen split, and source modules. There are no remote assets, pre-rendered sprites or npm dependencies.

A fresh run writes the data and proof sheets below `out/`. Another run regenerates the data in memory, compares digests and the complete manifest, and refreshes the sheets. It refuses to overwrite mismatched training arrays. The job requires approximately 151 MB of disk space. Keep the generated directory out of version control.

`node split.mjs --freeze` checks the frozen partition. The partition was selected before art and scene variations were generated. The input digest preserves the original plan's final CRLF under cross-platform source checkouts. The low-level commands `node generate.mjs --write` and `node generate.mjs --check` provide generation and verification separately. `node proof.mjs` reads the approved arrays directly. `pilot.mjs` and `places.mjs` are optional exploratory sheets, independent of the dataset.

## Files

| File under out/ | Meaning |
|---|---|
| scenes.u8 | 11,520 unsigned byte images in C order [example, y, x], shape [11520, 64, 96]. No header, padding or alpha. Values 0 through 15 select colors. |
| masks.u8 | Parallel unsigned bytes with the same shape. Visible segmentation with environment 0, actor and clothing 1, gear including wings, line and float 2, foreground including deck and nearby foliage 3. Later drawing replaces earlier labels. |
| palette.json | Array of 16 sRGB triples of unsigned integers. |
| rows.jsonl | One UTF-8 JSON object per example. The zero-based id is also the byte-frame index. |
| manifest.json | SHA-256 digests of the four inputs above, split counts, color and framing ranges, and contact tests. |
| training.png and segmentation.png | Sixteen training examples and their corresponding four-color label views. See training.json for row IDs and captions. |
| robot-ten.png and fox-ten.png | Ten training examples of the exact same short prompt per sheet. Companion JSON files identify the source rows. Shapes are counted after matching hips and undoing mirroring. |

An image starts at byte `6144 * id` in either array. A minimal NumPy reader follows.

```python
import json
from pathlib import Path
import numpy as np
out = Path("out")
rows = [json.loads(s) for s in (out / "rows.jsonl").read_text(encoding="utf-8").splitlines()]
palette = np.asarray(json.loads((out / "palette.json").read_text()), dtype=np.uint8)
images, masks = (np.memmap(out / name, mode="r", dtype=np.uint8, shape=(len(rows), 64, 96))
                 for name in ["scenes.u8", "masks.u8"])
train_ids = [r["id"] for r in rows if r["split"] == "train"]
rgb = palette[images[train_ids[0]]]
```

## Labels

- `actor`, `design` and `family` identify the species, character design and the group used for the split. `action`, `pose`, `gesture`, `outfit`, `props`, `color`, `setting`, `light` and `facing` describe the sampled controls. The mood describes the intended action vignette. It is deterministic given the action.
- `prompt` is a brief request. In particular, the winged fox prompt intentionally omits the landscape. `caption` adds body color, garment, action, place and lighting. These are finite synthetic language templates.
- `seed` is a unique deterministic variation key for this corpus. `variant` is the ordinal within a group and light. Do not use IDs, keys or ordinals as model features in a held-out evaluation.
- Coordinates are pixel centers. Origin (0, 0) is the top left, x increases to the right and y downward. `actorBounds` gives inclusive left, top, right and bottom of visible actor pixels. `sun` gives the center and radius of the light source, also used for moonlight. `horizon` is a y coordinate.
- Every `anchors` entry is an [x, y] pair in the final facing. The eye, neck, hip, grips and feet are common to all characters. A grip is a drawn hand center, including an unoccupied hand in flight. Fishing adds rodTip and float. Flying adds wingRoot and farWingRoot. Reading adds bookSpine. Guitar playing adds peg and soundhole. Some construction points are naturally covered by other features. These marks are target annotations and can differ from visible segmentation.
- The source audit validates unique seeds and RGB-index frames, mask and palette limits, split boundaries, actor and gear framing, all visible hand and eye centers, fishing rod and float visibility, and grip proximity to visible gear. Distance to visible gear uses the nearest pixel in Chebyshev distance. A few pixels are expected because a hand covers its contact point.

## Fixed split

Every design and action pair appears in four settings. Every group has four lighting conditions and twelve variants per light. A family is assigned before any variation, with four training families and one held-out family per actor. The reserved designs are the astrolabe robot, arctic fox and horned toad. Three species, action and setting triples are withheld from every training family.

| Split | Rows | Interpretation |
|---|---:|---|
| train | 8,640 | Twelve familiar families in allowed contexts |
| test_design | 2,160 | Three unseen families in otherwise familiar contexts |
| test_combo | 576 | Familiar families reading as a robot at a pine lake, performing as a fox in a harbor or flying as a toad over a canal |
| test_both | 144 | The same three contexts with the unseen design families |

Do not random-split individual images. For model selection, use an internal subset of training families or contexts and keep the three test partitions out of fitting. The plan and the complete list of 240 groups are checked against `freeze.json`.

The shapes, articulation system, color palette and settings are authored. Families have distinct head profiles, proportions, features and accessories while sharing articulation code. This makes the corpus useful for controlled interaction experiments. It cannot establish open-vocabulary behavior, unseen action transfer or success on independent artists' images.


## Pose experiment

For the independent landmark fitting study see [pose/README.md](pose/README.md). Running `node pose/reproduce.mjs` includes corpus verification, training, per-part tables and a JavaScript parity check.
