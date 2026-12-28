# Original bird teaching pairs

[Portrait designs](portraits.png) · [Standalone birds](standalone.png) · [Cycling overlay check](riding.png) · [Pelican extremes](pelican.png)

These are supervised labels for offline fitting. Each of 12 bird names has three training designs and one held design. A pair contains a detached head and a complete free-standing figure. Each setting uses original outlines, hand-set eye and bill landmarks, feather paths and a shared 16-color palette. Body and wing construction reuse anatomical templates across species. Design holdouts test familiar species and related drawing primitives. They are not new artists.

The approved legacy spelling pelican occurs at noun ID 771 and Ultra source 1375, recorded as Studio. [Plan metadata](plan.json) links each bird to its legacy IDs for vocabulary compatibility only. The drawing code reads no old illustrations or fields. [Audit metadata](audit.json) checks names against the approved roster and the lexicon, with no raster input. The original spelling sources are recorded in the local legacyteacher folder and its notices. No new license is granted.

## Interface

```python
import varbirds as birds
rows, heads, whole_birds = birds.load("train")
assert heads.shape == whole_birds.shape == (36, 128, 192)
r = rows[0]
assert r["noun"] == "pelican"
```

* `load("test_design")` returns the 12 held designs. `load(None)` returns all pairs in source ID order for review. Optional `parts=True` appends the head and whole-bird semantic masks. `PARTS` lists indices. Mask zero includes both transparent space and the one-pixel exterior outline. Image transparency is 16.
* The 192 × 128 grid uses 96 × 64 action coordinates. `place(field,x,y,facing="left")` maps a supplied neural field or mode labels from (48, 24) to the action face anchor. The neck lands at y + 9. Right-facing output uses exact pixel reversal. Radius 11 is the nominal head radius. Long bills extend beyond it. The helper accepts H × W labels or H × W × 17 probabilities. It never fetches a head by ID.
* The cycling sheets test the earlier VarMotion costume layers on a neutral background. They measure placement only. They do not depict a learned font output, a natural bird body or a trained joint scene.

## Reproduction

Run from this directory with Python, NumPy and Pillow. The approved metadata and frozen VarMotion bank are needed for the audit and riding previews. The artwork builder is self-contained.

```
python -B build.py
python -B paint.py
python -B audit.py
python -B sheet.py
```

Every one of the 48 portraits has a distinct mask. The same holds for full figures. Median mask Jaccard distances within each species are 11.71% for heads and 23.29% for full birds. The smallest head difference is 3.85% for two ravens. All 51 action face locations avoid clipping. For cycling, 48 heads × 32 pose and costume combinations and their mirrors were tested. Six palettes share the same relevant hand and occupancy masks, covering 18,432 combinations. On the pelicans, all eye pixels and at least 90.79% of bill pixels remain visible. The minimum retained area of the already-visible far hand is 96.82%. The check precedes any model compression or font decoding.

[include.txt](include.txt) lists the portable sources and reports. Generated arrays in out2x are local only.
