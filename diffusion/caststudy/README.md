# Shoreline Cast

The corpus provides paired 96 × 64 and 192 × 128 training targets for six families, 24 designs, six actions, four settings and four lighting conditions. It contains 27,648 matched pairs. [The paired proof](pilot/comparison.png) compares native artwork on the left with the same geometry re-evaluated at higher resolution on the right. These are authored references for evaluating a model. They do not show a model's generation quality.

## Reproduce

Run with Node 22 and no external dependencies. Keep the original sibling `designstudy` programs and `detailstudy/draw.mjs` in their relative locations. The frozen source plan, its design and action assignments and the SHA-256 digest of the example stream are in [plan.json](plan.json) and [freeze.json](freeze.json). The groups were assigned before the first render.

```sh
node split.mjs --freeze-cast
node pilot.mjs
node generate.mjs
node contact.mjs
```

If `out` and `out2x` already exist, replace the generation command with `node generate.mjs --check`. This replays all rows, verifies all hashes on disk, and verifies the numerical summaries. `node generate.mjs --audit` runs full geometry diagnostics in memory. The generated corpus occupies about 1.75 GB and takes roughly half a minute to render on this workstation.

### Array contract

Each directory contains headerless row-major uint8 `scenes.u8` and `masks.u8`, [ID, y, x]. The shapes are [27648, 64, 96] and [27648, 128, 192]. `palette.json` has the original 16 sRGB swatches. Mask labels 0–3 indicate environment, actor, interactive gear and foreground. The entire car, wheel, door, keys and keyboard stand use the gear label. Scenes and masks stay aligned at both scales. [The paired digest file](paired.json) records all eight hashes. All 27,648 images are distinct at either scale. In 14.37% of 2 × 2 blocks the high samples have different colors, and 5.61% of pixels differ from nearest-neighbor display of the native scene.

`rows.jsonl` uses the same ID and seed at both resolutions. The native coordinate (x, y) maps to (2x + 0.5, 2y + 0.5) at 2×. Sun radius doubles. Actor bounds are inclusive visible bounds. Use `hip`, `eye`, `neck`, `nearGrip`, `farGrip`, `nearFoot` and `farFoot` plus the action-specific `plan.endpoints`. The labels describe the geometry of the source drawing, including covered attachment points. A driver has both feet and the hip behind the door. Wing roots, the guitar soundhole and some book landmarks are intentionally behind actor parts. A hidden anchor does not by itself indicate a detached object. Keep coordinates, masks, original design IDs and output images out of font input.

Paint IDs are strings. The car has 0 red, 1 teal, 2 purple or 3 golden. The keyboard uses 0–2. Inactive paint fields say `none`. The source records hood style, signed steering displacement, key span, posture, bounce and tail lift, alongside eye, scarf and trim palette indices. The added annotations do not consume random values. The original sunset palette uses teal and cyan to represent the named blue color. Each actor has 1,152 blue examples, exactly a quarter of its rows.

### Split

| Partition | Rows | Meaning |
| --- | ---: | --- |
| train | 15,840 | Familiar designs and pairs, variants 0–10 |
| calibration | 1,440 | Variant 11 for familiar designs and pairs |
| test_action | 3,456 | Familiar design in a fully withheld subject–action pair |
| test_design | 5,760 | Withheld design in a familiar action |
| test_both | 1,152 | Withheld design and pair together |

Withheld pairs are toad driving, cat playing keys, robot reading, fox playing guitar, owl fishing and rabbit flying. The withheld designs are horned, sphinx, astrolabe, arctic, eagle and snowcap respectively. The original robot, fox and toad use existing drawings for four established actions. New rabbit, cat and owl designs have independent face contours, ears, feathers, tails and limbs. The new interactions share a convertible and an electric keyboard with action-specific postures across families. The same authored toolchain produced the artwork, so these holdouts say nothing about unseen artists.

## Contact evidence

[The layer proof](pilot/contact.png) shows blue toad 9216 and blue cat 18624, both withheld. From left to right the columns show the high-resolution reference, visible ownership and paint-order changes. In the middle, the actor is teal and interactive gear is orange. At right, teal marks gear subsequently covered by actor pixels. Orange marks driver pixels hidden by the final door. The drawing sequence is known because these are source controls.

For each of the 576 action-holdout toads and 576 action-holdout cats, [the audit](contact.json) checks a native 3 × 3 neighborhood or its 6 × 6 equivalent. Every steering grip covers at least 7 of 9 native samples previously occupied by gear, or 30 of 36 at high resolution. The keyboard contacts cover all 9 or 36. The driver’s hip and both feet are actor pixels before the door is drawn and gear afterward in every tested case. The same checks run on the full dataset before release. This is a source-side ordering guarantee. Generated contact must be evaluated separately.

More controls are available in [cars](pilot/cars.png), [keyboards](pilot/keys.png) and [six actions](pilot/cast.png).
