# Varsnacks

Original indexed training drawings for binding an object to a pose. Every tile contains only the item. [Food](objects.png), [drinks and objects](props.png), [bone, sword, microphone and staff](extras.png), [ramen](ramen.png). The four drawings of each item run left to right in the sheets, with the rightmost one held for testing. These previews show the training source before inference or font compilation. No project artwork or images were imported to make these labels.

## Rebuild

Run inside this directory with Node.js 22, Python 3.10+ and NumPy. The distribution list in `include.txt` omits local arrays. The default rebuild regenerates and checks each bank against any existing files, and refuses to replace changed labels. The optional `--previews` switch also regenerates PNGs and small local contact sheets.

```
node verify.mjs
node rebuild.mjs
python -B audit.py
```

The hashes in `files.json` cover every allowlisted file except the hash list itself. Each generated manifest binds the data to its source and predeclared design split. The audit checks the four payloads against the saved audit, including exact mask and pixel order. The original roster checks ran while freezing the selection against the approved, provenance and compiled noun registries. Their vocabulary matches are recorded as IDs and names. Regeneration works without those registries. Keep the recorded freezes.

## Load

From the parent package directory, after rebuilding, the full training split is available through

```python
import varsnacks as s
rows, labels, parts = s.load('train', extended=True, parts=True)
hold, reserved = s.load('test_design', extended=True)
berry = next(i for i, row in enumerate(rows) if row['noun'] == 'blackberry')
print(rows[berry]['anchors'], labels[berry].shape)
```

The individual `bank` choices are `food` (default, 43 nouns), `props` (30), `extras` (4) and `ramen` (1). `extended=True` joins all four banks in that order. Source group numbers and IDs stay stable when a subset is requested. `load(None, extended=True)` includes held drawings and is intended for QA. `ALL_GROUPS`, `ALL_OBJECT_IDS` and `ALL_ALIASES` include all 78 nouns. Alternate prompt spellings are suggestions for a parser. A working prompt requires routing in the actual model.

The 76 approved names inherit existing IDs. Bone 1091 and sword 1092 are new object-only identities. Their source IDs are null. A recorded prior source ID is a vocabulary cross-reference. It provides no visual training data here. Each noun has three training variants and one reserved variant, all drawn with shared procedures. Some changes are large, others are mainly proportions or finishing details. The split tests related designs, with no claims about independent artists or unfamiliar nouns.

All label fields are uint8 with shape `[N,48,48]`. The color IDs 0 through 15 use the project palette and 16 means transparent. Part 0 is clear. `PARTS` maps the remaining visible semantic labels. Bounds are half-open `[left, top, right, bottom]`. The geometric pivot is `[23.5,23.5]`. The four named contour anchors `gripLeft`, `gripRight`, `gripBottom` and `top` sample row or column 24 in absolute source pixels. Actual pose alignment should use the silhouette. The center pixel is empty in four doughnuts and two bananas.

## Resolution check

All 312 source drawings have unique silhouettes, a longest side of 33–40 pixels and a single eight-connected foreground. The [saved audit](audit.json) samples each output pixel at its center using nearest integer palette labels. It also queries every held drawing against all 234 training drawings with the same fixed framing. The score counts equal foreground colors divided by the foreground union. A second score ignores color. Cross-noun ties count as failures.

| Tile width | Distinct palettes and shapes | Distinct masks | Correct nearest noun with color | Correct from shape alone |
|---|---:|---:|---:|---:|
| 48 | 312 | 312 | 62/78 | 46/78 |
| 32 | 312 | 311 | 61/78 | 43/78 |
| 24 | 312 | 310 | 60/78 | 43/78 |
| 16 | 312 | 308 | 59/78 | 45/78 |
| 12 | 312 | 305 | 60/78 | 39/78 |

The held blackberry retrieved another blackberry in the color test at every size. At 12 pixels the bone matched a glass of milk and the blueberry cluster matched a microphone. This score is sensitive to exact alignment and color. The experiment measures source distinctions before the trained decoder, hand occlusion, background and browser shaping. Human recognition and final prompt fidelity require separate testing.
