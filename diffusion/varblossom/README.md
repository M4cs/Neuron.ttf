# Blossom training controls

These CPU tools estimate the location and shape of an individual flower head and trace visible stems in the local TensorFlow Flowers training photographs. They prepare training inputs for the separate photographic font experiment. All photometric values come from the original RGB samples. The segmentation and ranking use learned color statistics, image processing and explicit geometric heuristics. Nothing here runs in the font or evaluates the trained generator.

## Local data

Keep the source, fitted statistics, arrays, examples and all derivatives on the research drive. The scripts expect the existing `E:/Glyphs/Neuron-Research/flowers/` corpus prepared by `../varphoto/data.py`, with `LICENSE.txt`, `rows.json` and `pixels.npy` in the same folder. There are no downloads. The only project files required here appear in `include.txt`.

Outputs live under `E:/Glyphs/Neuron-Research/blossom/`. Use `v2/` for the broader flower set. The root is the first frozen set and overlaps v2. Use one set at a time. The `stems/` controls are an independent selection from the same training split. Each of these three directories contains the full original license and a per-row list of credits preserving the source URLs. Keep the complete license with all work derived from the training data. This is a local research workflow. No photographs, derivative arrays, learned statistics, captions or previews belong in the source package.

Every source index is checked against metadata before fetching its RGB tile. Training and test photographer identities must be disjoint. The reserved rows are read only as metadata for this check. Training tiles are checked against original resized digests. The original hash, resized hash, mask hash, owner, source path and credit travel with each selected row.

## How to reproduce and check

Use Python with NumPy and SciPy. The reference run records the exact versions under `summary.json`. The preview script uses Node built-ins. Run from this folder in PowerShell. Omit the first line if the required Python packages are already installed.

```powershell
$env:PYTHONPATH = (Resolve-Path -LiteralPath ../../../packages).Path
python -B audit.py --report
python -B rebuild.py new-run --compare
```

The first command verifies the existing frozen sets and writes optional detector agreement diagnostics to the research drive. The second builds fresh numeric results in `blossom/rechecks/new-run/` and compares the SHA-256 digests of all selected metadata, credits, licenses and arrays to the original frozen sets. Choose a fresh lowercase run name each time. On a fresh drive omit `--compare`. The rebuild refuses to overwrite a prior run. CPU thread limits are set before importing NumPy. Do not disable Python assertions.

To review the original cohorts locally, use the following commands.

```powershell
node contact.mjs v2 pair
node contact.mjs v2 mask
node contact.mjs v2 aligned quant
node contact.mjs v2 aligned all
node contact.mjs stems pair all
node contact.mjs stems mask
```

The paired bloom sheet shows the original crop and the estimated cutout. Rows are sunflower, daisy, dandelion, rose and tulip. The stem sheet shows the source frame and the stem with its supporting bloom dimmed. All previews are nearest-neighbor diagnostics. Numeric training samples are unmodified source pixels and separate source-resolution mattes.

## Loading flowers

```python
from inputs import source, dst
from blend import load

train, pixels = source()
rows, alpha = load(dst / "v2")
for row in rows:
    assert row["index"] in train
    rgb = pixels[row["index"]]
    a = alpha[row["maskIndex"]].astype("f4") / 255
    center = (row["cx"], row["cy"])
    scale = row["cropScale"]
```

- `ranked.jsonl` is sorted by class and descending score. Ranks start at one within each class. Both `index` and `maskIndex` start at zero. `index` refers to the original RGB array and `maskIndex` to this set's alpha array.
- `alpha.npy` is unsigned 8-bit with shape N by 128 by 192. Zero is transparent. The narrow boundary combines a soft spatial estimate with local color evidence. Tiny petal tips and translucent seed heads are approximate.
- `cx` and `cy` are foreground centroid coordinates with origin at the upper left pixel center and y increasing downward. `radius` is the 95th percentile of hard foreground distances from that centroid, measured before feathering. The alignment formula is `out = (xy - center) * cropScale + [95.5, 63.5]`, with `cropScale = 46 / radius`. `theta` is the PCA major-axis angle in radians clockwise from positive x, modulo pi. Rotation is unreliable for nearly circular shapes.
- In v2, `tier` is `core` for scores at least 0.45 and `extra` for retained lower-confidence examples. `key` describes the color detector. Dandelion `puff` and `gold` separate seed heads from yellow blooms. Scores are ranking heuristics. They have no probability calibration.

The initial method finds the dominant colored component, fits per-class foreground and background histograms to weak training labels and checks radial appearance, solidity, visible contrast and focus. The expanded pass also uses competing distance-transform peaks and a multiscale central-disc detector tracing 120 radial boundaries. Selection criteria include contrast, visible framing, boundary separation, local texture, isolation, and text-like border strokes. Each original photo contributes at most once to a given set. No source IDs are hardcoded for acceptance or exclusion.

Without a labeled segmentation test, detector agreement is only a stability check. `agreement.jsonl` reports pairwise overlaps and one-source-pixel boundary tolerance versus other proposals for the same training image. The best available match is optimistic. All branches share color cues. Detectors can select different heads in a crowded frame. Expect occasional missed petal edges, nearby leaves, insects, overlapping flowers and small off-mask signatures. Use the supplied alpha and rely on the higher-ranked samples for shape. The filters favor clearly separated, well-lit flowers and underrepresent bouquets, pale roses, severe foreshortening and motion blur.

## Loading stems

`stems/ranked.jsonl` is sorted by confidence across all species. `alpha.npy` contains the estimated stalk and `bloom.npy` the supporting head, indexed by the same `maskIndex`. Use the dedicated bloom set for the strongest floral examples. The stem detector admits photos with weaker head masks if the stem is clear.

- `path` stores triples of x, y and measured width in original pixel units, one per row from `attachY` to y = 127. `colors` contains the exact sampled RGB at each rounded centerline coordinate. `rgb` is the per-track median. `slope` is the fitted horizontal drift per pixel down.
- `rootX` and `rootY` are the attachment offsets from the head centroid divided by the bloom radius. `normWidth` is median width divided by that radius. `backdrop` estimates the dominant background hue from upper-image RGB and has no manual labels.
- The detector searches for continuous narrow green or ochre ridges with contrasting flanks and plausible attachment. It refines the path and width row by row. Alpha is a feathered corridor around those measurements. Each retained path is checked against the RGB source for contiguous coordinates, adjacency to the head and visible extension to the frame bottom. This subset is small and dominated by dandelions. It supports a shared downward stem prior with limited evidence for species-specific shape.
