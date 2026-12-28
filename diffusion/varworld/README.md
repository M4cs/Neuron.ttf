# Varworld environmental training data

The Python renderer produces original indexed background frames for Unified. No learning, checkpoint changes, font building, deployment or training-image export took place here. The scenes on these review sheets show authored data before neural compression.

[Mountains and lakes](mountain.png) · [Coast and harbor](coast.png) · [Urban views](urban.png) · [Blossoms](blossom.png) · [Actor clearance](clearance.png) · [Optional contrast treatment](contrast.png)

## Integration

Add the parent diffusion directory to Python's module path. NumPy and Pillow are the only dependencies of the renderer.

```python
from varworld import DESIGNS, PALETTE, render
from varworld.atmosphere import render as render_with_depth_tint

row = dict(setting="mountains", action="riding", light="sunset",
           view="profile", floor=60, horizon=33, cx=52,
           sunX=14, sunY=18, radius=5)
design = DESIGNS[row["setting"]]["train"][0]
plain = render(row, seed=26, design=design)
graded = render_with_depth_tint(row, seed=26, design=design, policy="distance")
```

Both return independent contiguous uint8 arrays of shape (128, 192). Indices 0 through 15 address exactly the frozen Unified palette in `../latent/detail/unibank/codec.json`. Coordinates, radius, horizon and support height follow the original 96 × 64 world control grid. The upright source convention faces left. Apply any reflection jointly with the actor. The explicit seed determines geometry, weather and texture. Pass the planner's style as the seed when using its static control records. Leaving the design unspecified cycles through the five training families for that setting. Select test families explicitly and keep them out of training. `batch(rows, seeds, designs)` stacks ordered outputs without retaining a corpus.

The surface depends on the action field as supplied. Unified can route a reading pose to a fishing dock and a musician to a driving surface. The painter does not infer an actor identity. Action, light, setting, atmosphere and supplied geometry are controls. At equal geometry the view label alone need not change the image. Seed variants share foreground support lines, while sky strata, slopes, water, weather, position of landmarks, architecture details and road construction vary.

## Provenance and holdouts

All final planes originate from fresh blank indexed buffers and original procedural geometry for this project. The Japanese cottages, lattice tower, pine branches and water patterns continue earlier sketches in the sibling Wonderworld study. No artwork, weights or third-party dataset is loaded by the renderer. Shared components such as rocks, pines and road surfaces recur across the families.

`split.json` was written before seed augmentation. Its SHA-256 digest is `abfcfe18dabccc3cca76eca6077378838db35972f25c79312fa7d95b9a4072e9`. There are **56 manually specified primary layouts**, five train and two test per setting, for a total of 40 train and 16 test. These represent compositions assembled from shared parts by one procedural author. A design holdout measures unseen arrangement within this drawing system. It cannot establish independent artist, open vocabulary or arbitrary subject generalization.

| Setting | Five training layouts | Two held layouts | Across designs | Within designs |
|---|---|---|---:|---:|
| Mountains | snow peaks, cone, mesas, cable cars, hanging falls | caldera, karst | 46.90% | 44.73% |
| Pine lake | fir island, lodge, ice shelf, reeds, timber bridge | fisher's hut, bent pines | 43.80% | 43.35% |
| Sea cliffs | beacon, sea arch, hillside village, cascade, viaduct | shipwreck, fort | 44.92% | 43.00% |
| Harbor | schooner, breakwater, wharf, red lighthouse, mast cluster | trawler, resort | 38.23% | 37.46% |
| City | tower and train, twin skywalk, clock quarter, suspension bridge, garden towers | observation deck, Ferris wheel | 53.37% | 48.49% |
| Canal | gables, tile roofs, arcade, locks, neon market | glass waterfront, swing bridge | 42.95% | 36.22% |
| Cherry grove | cottages, old tree, gate, arched bridge, pagoda | lantern strings, bamboo trail | 56.06% | 41.15% |
| Cherry pond | reed pool, teahouse, crossing, willow garden, bell pavilion | floating lanterns, mill | 38.43% | 37.55% |

The last two columns are median changed palette labels. The first pairs the five train designs within each matching Unified world record. The second varies eight seeds per train design at one fixed sunset driving viewpoint. Neither percentage isolates shape alone. Colors and brush placements can also differ.

## Validation

`audit.py` streamed every existing Unified world control through its seven layouts, retaining the frames only in memory for pairwise checks. These 612 controls yielded 3,060 train and 1,224 held frames. The screening pass found zero exact duplicates and zero pairs within 245 changed labels out of 24,576. All 9,174,186 pairs were ruled out by the lower bound of half the L1 difference between their palette histograms. Exact Hamming distance is checked on any surviving candidates. This definition is pixel-based and does not rule out similar silhouettes.

Python 3.11 with Pillow 12.2 and NumPy 1.26, and Python 3.13 with Pillow 13 and NumPy 2.3, both produced sequence digest `fa51aa31447c117b533f273c41881f8c325e54b1da7398434986bcaa1ce63bc8`. The sequence hash covers the concatenated 32-byte SHA-256 digests of the raw frames in planner then layout order. Road contact samples allow deliberate cherry petals over the grounded shadow. Dock and performance surfaces are checked against the expected edge color. Flying has no support requirement.

## Optional treatment for actor separation

`clearance.py` and `contrast.py` use only training-row Overland foreground and gear masks as an offline overlay diagnostic. These composites do not enter a training or inference path. All 1,728 original placements are held fixed across the comparisons. Foreground–background boundaries are horizontal and vertical neighbors crossing the union of those two masks. The first number is the mean per-frame fraction of unequally colored pairs. The second requires a 40-level change in a weighted RGB brightness proxy with coefficients 0.2126, 0.7152 and 0.0722. Neither is a preference score.

| Backdrop | Distinct colors | Brightness step ≥40 | Original Varworld edges merged |
|---|---:|---:|---:|
| Historical Overland reference | 88.48% | 69.75% | n/a |
| Varworld unchanged | 78.07% | 57.20% | 0.00% |
| Lift ink 0 to 1 | 99.01% | 57.10% | 11.93% |
| Distance | 90.46% | 69.59% | 4.79% |
| Layered | 92.87% | 74.94% | 5.75% |
| Full | 98.85% | 76.35% | 6.56% |

For the next training comparison, try **distance** beside the unchanged baseline. It grades planes above a deterministic support cutoff, mapping ink 0 to 1 and ink 1 to 4 at sunset or 9 otherwise. The near road or dock keeps its original colors. Full remapping separates more boundaries but washes out the pavement. The lighter treatment recovers outline separation even at moonlight, from 65.85% to 88.38%. Fishing remains below the original reference, at 86.97% versus 90.53%. A distant bridge or tower can still align with a figure. No masks or source pixels enter the remap beyond the background itself. This optional transform has no measured post-training or browser result yet.

## Reproduction

Run from this folder in the private research workspace. The base renderer has no file dependencies outside the included Python source. Validation also needs the existing Unified plan and palette. The overlays additionally need frozen training controls, training split, indexed source frames and segmentation labels. Only review sheets and compact audit summaries are saved.

```text
python -B audit.py
python -B review.py mountain mountains "pine lake"
python -B review.py coast "sea cliffs" harbor
python -B review.py urban city canal
python -B review.py blossom "cherry grove" "cherry pond"
python -B clearance.py
python -B contrast.py
python -B package.py
```

The strict private-source list is `include.txt`. `checksums.sha256` hashes canonical LF text and raw PNG bytes. The compact source subset for use inside the trainer is `renderer.txt`.
