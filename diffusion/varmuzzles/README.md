# Varmuzzles

[All 56 designs](portraits.png) · [Awake and asleep pairs](expressions.png) · [28 action examples](actions.png)

Original indexed drawings supply the detached mammal portraits. The project’s approved vocabulary identifies the species. The drawing code uses no other portraits, reference images or learned fields. The [action sheet](actions.png) combines these labels with Varfur’s headless bodies. It shows the teacher artwork before fitting, quantization or font compilation.

## Source split

The set contains cow, tiger, dog, elephant, giraffe, horse, deer, ewe, pig, goat, mouse, monkey, zebra and rhinoceros. The approved sheep label is **ewe**, ID 97. Internal names and IDs follow the existing roster. Adding a user-facing alias is up to the prompt parser. This set excludes the other 32 Varbodies labels and the seven Wondercast heroes by exact noun string. A generic dog still overlaps conceptually with previously modeled dog breeds.

Each noun has three training designs and one reserved design. In [plan.json](plan.json) each record fixes the identity, recommended body family and natural color before label generation. Both eye states stay in the same split. This gives 42 training identities with 84 labels and 14 reserved identities with 28 labels. The holdout measures a related design using common brushes, features and style. The corpus supplies no unseen-artist test.

## Reading labels

From the parent directory with NumPy and the generated arrays installed, use

```python
import varmuzzles as z
import varfur as f

rows, awake = z.load('train')
sleep_rows, sleeping = z.load('train', sleeping=True)
assert awake.shape == sleeping.shape == (42, 128, 192)
assert [r['id'] for r in rows] == [r['id'] for r in sleep_rows]
for i, q in enumerate(rows):
    key = dict(action='sleeping', gesture=2, design=q['furDesign'], color=q['furColor'])
    back, front, anchors = f.render_train(key)
    head = z.place(sleeping[i], *anchors['face'])
    sample = f.composite(back, head, front)
```

The row ID is global. Use the split-local index i to address the returned array. Use layout 0 through 2 for training. Layout 3 is held. Select test_design explicitly for reserved artwork or pass None for all 56. Optional parts=True adds a third array of semantic masks. PARTS is a name-to-index dictionary. Semantic 0 is clear and 1 is the exterior contour. Image indices 0 through 15 use the project palette and 16 means clear.

The source is 192 by 128 with face center at (48,24) on the 96 by 64 stage. Each head has a y=24 eye line and y=33 neck anchor with ink through y=34. Radius 11 is nominal. Tusks, ears, antlers, horns and manes can extend farther. place accepts an already supplied categorical label map or normalized 17-channel field and supports horizontal reflection. Body templates and fur colors are explicit suggestions. Shared dog, cat and bear anatomies limit species-specific fidelity, particularly the giraffe’s neck and the horse’s tail.

## Rebuild and verification

Run these commands inside this directory on Node 20 or newer and Python 3.10 or newer with NumPy.

```text
node build.mjs
node gallery.mjs --release
python -B audit.py
node verify.mjs
```

The first command is self-contained. An existing out2x build is checked against the generator before use. The gallery needs Varfur sources. The audit needs the existing Varfur arrays, motion and motor contact probes, and local approved metadata named in [dependencies.txt](dependencies.txt). These files remain external to [this package](include.txt). The manifest pins the owned files and sibling input hashes. Vocabulary metadata retains the existing notices in the sibling legacyteacher folder.

[Audit results](audit.json) cover 7,840 source placements with both eye states and 70 poses for each of 56 designs. Every placement has visible eye labels, no border cropping and overlapping ink in the neck region. For action-appropriate eye states, all 5,096 selected contact checks pass across driving, riding and cycling. The checks measure pixel ownership and geometry. They do not assess anatomical realism, recognizability or generated results.

The eye bounds were adjusted after inspecting the full staging matrix, including reserved design and pose labels. Treat these checks as artwork validation, separate from a held-out test of any subsequently trained model. Each eye state has 56 unique masks. Across the 84 within-species awake design pairs the median silhouette Jaccard distance is 12.78%. Each visible awake eye has at least 20 cells with two or more labeled samples in its original 2 by 2 window at half scale. This counts available information before rendering in a browser.
