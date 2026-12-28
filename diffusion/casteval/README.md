# Shoreline Cast evaluation

[Six paired font outputs](wide/comparison.png) show 96 × 64 and 192 × 128 renderings of each held-out interaction. [Selected difficulties](wide/issues.png) use seeds chosen at the midpoint. [Matched controls at 192](diagnosis-2.png) and [at 96](diagnosis-1.png) show the independent authored artwork, its nearest-code reconstruction and the two earlier fonts. The left two columns of those diagnostic sheets are static controls. Every free generation in these captures uses unmodified text and the original OpenType font in Chrome with page scripts disabled. Exact RGB comparisons passed at every sampled cell center, 184,320 per six-pair sheet and 393,216 or 98,304 per control sheet. This test samples centers and cannot rule out seams at other zoom levels.

## Fixed comparisons

The first six [prompts](protocol.json) reserve one interaction per family. The remaining six use familiar pairs. Each receives 32 deterministic tapes, comprising 16 foreground slots and two backgrounds. Ten slots face left. Six face right. Each actor has three familiar source designs. This protocol forms 192 held and 192 familiar outputs at each scale per model. The two skies reuse a foreground plan. Counts are descriptive and should not be interpreted as independent statistical trials.

Each of the three snapshot folders has two resolution-specific fonts in the companion latent project. The 3,392 and 12,288 counts refer to the predictive field vocabulary. Both use the same frozen 12,288-symbol reconstruction codebook. Other aspects of the wider field also changed. This comparison measures a build change as a whole.

| Held metric | Midpoint 96 / 192 | Updated 96 / 192 | Wide 96 / 192 |
| --- | ---: | ---: | ---: |
| Subject out of 192 | 191 / 190 | 192 / 190 | 192 / 192 |
| Action out of 192 | 192 / 192 | 192 / 192 | 192 / 192 |
| Coarse pose out of 192 | 192 / 192 | 192 / 192 | 192 / 192 |
| Planned color out of 192 | 185 / 185 | 185 / 185 | 184 / 184 |
| Planned design out of 192 | 189 / 191 | 188 / 191 | 190 / 191 |
| Majority contact out of 192 | 173 / 163 | 176 / 173 | 181 / 182 |
| Unanimous contact out of 192 | 141 / 132 | 156 / 146 | 159 / 167 |
| Toad driving contact out of 32 | 32 / 23 | 31 / 26 | 32 / 32 |
| Cat keyboard contact out of 32 | 26 / 30 | 27 / 29 | 31 / 31 |
| Correct steering sign out of 32 | 32 / 32 | 32 / 32 | 32 / 32 |
| Key span within two units out of 32 | 29 / 31 | 28 / 28 | 31 / 32 |
| Median HarfBuzz shaping time, ms | 7.08 / 7.02 | 6.42 / 6.42 | 7.16 / 7.32 |

In the familiar group the corresponding majority contact totals were 189 / 185, 191 / 187 and 192 / 192. The wider font added 11 held successes and lost two over the updated 192 build. The remaining 10 misses involved nine lop rabbits and one tuxedo cat. Outer-only and full-frame readers identified all setting and light categories on the wider panel. Coarse recognition does not guarantee scene detail. The 192 wider build classified all 192 explicit color requests correctly across both groups, while eight planned bronze robots read as red and five planned red robots read as bronze. Their original four-swatch ramps differ only in the highlight. The named blue ramp uses teal and cyan.

HarfBuzz shaped all 384 inputs per font at the final play value. Both resolutions received identical text and produced identical numerical latent traces across all nine states. Final real font output equaled the numerical reference for every render. Timing is a local median over calls to the shaper. Font loading, layout and painting are outside that timer. Cross-resolution agreement improved from 0.922 / 0.862 to 0.931 / 0.882 actor / gear IoU between the updated and wider builds. This is consistency of predicted masks. No true masks exist for the free samples.

## Isolating the bottleneck

Each source scene has a fixed original and a nearest-code reconstruction from the high-resolution 48 × 32 latent grid. Both decoder projections were frozen using only the 15,840 training IDs. The encoder uses target pixels solely for this offline distortion test. None of those codes, masks or landmarks enter free inference.

Three independent readers per resolution were fit only on training IDs. The 192 readers retain the four samples in every 2 × 2 block by rearranging them into channels. Actor, color and design use an eye-centered crop predicted by a landmark model. Action and coarse pose use predicted actor and gear silhouettes. Gear paint uses only the predicted gear region. Means of the three softmax distributions decide categorical labels. Contact uses two votes out of three unless stated otherwise. A separate regularized linear reader predicts light and setting from palette counts on a 12 × 8 grid.

| Source group | Count | Actor accuracy 96 / 192 | Actor IoU 96 / 192 | Gear IoU 96 / 192 | Landmarks within two units 96 / 192 | Majority contact 96 / 192 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Familiar variant holdout | 1,440 | 100 / 100% | 99.18 / 98.70% | 99.28 / 98.61% | 100 / 100% | 100 / 100% |
| Withheld interaction | 3,456 | 100 / 100% | 98.19 / 97.92% | 98.61 / 98.14% | 98.97 / 99.02% | 98.15 / 98.21% |
| Withheld interaction through codec | 3,456 | 100 / 100% | 95.95 / 96.86% | 96.29 / 97.07% | 98.44 / 98.75% | 97.69 / 98.06% |
| Unseen source design | 5,760 | 86.93 / 82.10% | 95.38 / 95.13% | 98.85 / 98.22% | 99.53 / 99.16% | 99.58 / 98.99% |
| Unseen design and interaction | 1,152 | 86.46 / 73.00% | 94.31 / 94.31% | 98.38 / 97.97% | 97.60 / 97.09% | 100 / 100% |

[Oracle checks](oracle.json) pass on all 11,808 original nontraining rows at both scales. The landmark score uses a maximum coordinate deviation of two 96-grid units over nine landmarks. The source IoUs pool the pixels within each indicated group before averaging the three reader values. The lower design holdout scores, notably snowcap rabbits confused with cats, limit claims about unseen styles and recognition.

A second, independent [matched panel](replay-summary.json) reruns the original drawing programs after matching all published foreground and sky tags for each tape, including placement, span, steering and orientation. It uses deterministic new choices for details absent from the bank. It never looks at generated pixels when constructing the controls. Original contact passes using source masks and anchors on all 384 of these new controls. The independent readers give 188 / 188 on the 192 held originals and 188 / 187 on their reconstructions. Both toad and cat groups retain all 32 contacts, key spans, steering signs and planned colors through the codec. This narrows the likely source of the degradation to free prediction and reader behavior on generated images. It cannot identify a specific internal prediction stage by itself.

The [paired changes](contrast.json) and [wider comparison](wide-contrast.json) count every gain and loss. For the 192 held group, mixed-color 4 × 4 tiles along the margins occupy 46.59% of source, 46.38% after encoding, 21.06% in the updated font and 22.16% in the wider one. In eye windows the corresponding values are 84.12%, 83.83%, 68.62% and 70.70%. In grip windows they are 94.11%, 94.11%, 89.96% and 90.82%. Margins use the outer 16 native columns and top eight rows. Other windows use a 25-unit square at the authored eye and two nine-unit squares at the grips. All four versions share these windows and camera. A tile counts only when all its pixels fall inside the window. These measures describe variation and adjacent color changes, including artifacts. They do not rate image quality.

## Contact limitations

The geometry rule checks both predicted hands on actor pixels within five native units of gear. Flight uses an actor-side wing root within seven units. A driver also has two hands straddling the hub at radii three to seven, the hub and front axle on gear, and the hip and feet covered by gear. Keyboard hands lie between visible end keys within one unit of either horizontal endpoint and three of the row, spaced eight to 22 units apart. Mask tests require at least half of each native cell. These checks measure plausible attachment. They cannot prove physical contact or recover an actual draw order from a flat generated image.

[Negative controls](negatives.json) use 1,766 training IDs with separately drawn offsets or inverted paint order. A dedicated reader trained on 1,469 IDs and withheld 297 IDs with all three variants. Every run recognized these three synthetic classes correctly on the withheld subset. The independent geometry test accepted every clean example and rejected every wrong-front example. It falsely accepted 9 / 155 displaced wheels at native resolution and 1 / 155 at higher resolution. It rejected all 142 displaced keyboard examples at both scales. The geometry readers knew clean versions of these training IDs. The dedicated control classifier can miss unfamiliar defects in free samples.

## Reproduce

The compact bundle uses [include.txt](include.txt). Run from this folder. The hash check requires Python 3.11 or newer with NumPy. It verifies preserved checkpoint digests, paired array hashes, browser metadata and included source files. The optional expansion writes only missing array files.

```sh
python archive.py
python archive.py --expand
```

For a full run, build the sibling Cast dataset, frozen latent model, codebook, plan and both TTFs per build. The recorded run used Node 22, Python 3.11, PyTorch 2.4.0+cu124, NumPy 1.26, uharfbuzz 0.57, fontTools, Pillow and Playwright with installed Chrome. Keep the sibling latent modules on PYTHONPATH. The shared browser harness is ../../qa/browser.py. Reuse the included readers for comparable scores. Training a fresh replica can vary across GPU and software versions.

```sh
python protocol.py
node controls.mjs
python materialize.py
python calibrate.py
python oracle.py
python negatives.py
```

To train new readers instead, run the following after the controls and before calibration in a separate working copy. The training commands write fresh checkpoint files.

```sh
for s in 1 2; do
  for seed in 3191 4109 9521; do python train.py "$s" "$seed"; done
done
python fault.py
python world.py --train
```

Reproduce generated panels without changing calibration. Each run uses a separate scratch directory. Review opens local, headless Chrome with page scripts off. A frozen snapshot verifies existing data before reusing it. Run in a fresh copy with empty snapshot directories removed from the input selection when rebuilding on another platform because browser captures and timing logs can vary by environment.

```sh
for label in cast-first cast wide; do
  python isolated.py "$label" evaluate
  python isolated.py "$label" review
  python isolated.py "$label" snapshot
done
python compare.py
python compare.py wide
python diagnosis.py
```

The local HTML proofs embed large fonts and stay outside the compact bundle. Each snapshot manifest records all local output digests. The compressed arrays restore the exact final pixels for the comparison scripts. The supplied readers run entirely offline and are never used in web generation.
