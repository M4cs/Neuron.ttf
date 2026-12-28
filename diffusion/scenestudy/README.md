# Overland

[Six paired scenes](pilot/paired.png) show original procedural reference artwork at 96 × 64 and 192 × 128. The source drawing programs re-evaluate geometry at both scales using the same sample order, coordinates and 16-color palette. The dataset is for offline training and measurement. The images here are authored examples. Free generation in a compiled font requires separate tests.

[The design sheet](pilot/designs.png) covers the twelve character designs. The last column holds out one design per family. [The motion sheet](pilot/motion.png) varies the camera framing and posture. [The relighting sheet](pilot/light.png) changes time of day with pose and camera fixed. [The contact sheet](pilot/contact.png) shows artwork, visible parts, visible owners and order of paint. In the final column, teal marks hands covering equipment and orange marks gear hiding body pixels.

## Reproduce

Node 22.22 with built-in modules is sufficient. Keep the sibling source packages for the native and detailed rasterizers and the indexed panel encoder. The required modules include designstudy/ink.mjs, designstudy/split.mjs, detailstudy/draw.mjs and caststudy/sheet.mjs with their own relative dependencies. This experiment defines its own environment, figures, poses and equipment in this directory.

```sh
node verify.mjs
node split.mjs --freeze-scene
node generate.mjs
node audit.mjs --check
node pilot.mjs
node proof.mjs
node verify.mjs
```

For existing output, replace the generation command with `node generate.mjs --check`. This replays all rows and verifies full SHA-256 digests and summary values. `node generate.mjs --audit` checks geometry in memory. The 12 large generated files including manifests remain local. The source list is [include.txt](include.txt).

## Contract

The [frozen plan](freeze.json) fixes 36 design and interaction groups before any augmentation. Each group has four places, three lighting conditions and nine variations. The data contains 3,888 distinct scene pairs. The held families are the fox driving a convertible, the robot riding a motorbike and the toad fishing with a rod. Each verb currently has one object. The holdout is a new actor pairing with an existing interaction, so it cannot isolate transfer to another object for a known verb. The same drawing toolchain produced all designs.

| Split | Rows | Purpose |
| --- | ---: | --- |
| train | 1,728 | Three familiar designs per family, seen pairs, variants 0–7 |
| calibration | 216 | Same groups, variant 8 |
| test_action | 972 | Withheld interactions on familiar designs |
| test_design | 648 | Fjord fox, crest toad or beacon robot in familiar interactions |
| test_both | 324 | Withheld designs and interactions together |

The `out` and `out2x` folders provide headerless row-major uint8 arrays with shape [3888, 64, 96] or [3888, 128, 192]. The files scenes.u8, masks.u8 and parts.u8 are aligned by [id, y, x]. Main masks use 0 environment, 1 actor, 2 gear and 3 foreground. The 29 visible part IDs in [plan.json](plan.json) cover sky, sun, land, foliage, structures, water, road, foreground, fur, eye, head, body, clothing, limbs, metal, scarf, wheels, chrome, paint, glass, door, seat, controls, rod, line and lamps. These are brush ownership labels including outlines. Some part classes share materials or are visible only for specific families. Slot 0 is the sky.

The UTF-8 rows.jsonl streams have matching id and seed. Native point coordinates (x, y) become (2x + 0.5, 2y + 0.5) at higher resolution. Bounds use inclusive pixel indices. Sun radius doubles. The role and part maps, masks, anchors, seeds, and image arrays are for supervision and audit. They must be withheld when measuring free inference.

The rows include actor, subject, design, source, action, verb, object, setting, place, light, lighting, view, facing, color, palette, prompt, caption and split. The palette field names the lighting treatment. The common sRGB palette stays fixed. Blue uses cyan and teal. Bronze and red differ in three of four swatches. The view field represents a raised, level or lowered side framing, with camera-relative horizon and joint changes. It is not a full 3D view. A separate facing field preserves reflection.

The anchors include hip, neck, eye, both elbows, grips, feet and the matching object endpoints. Driving uses wheelHub and frontAxle, riding uses handlebar and frontAxle, and fishing uses rodTip and float. Paint labels use 0 red, 1 teal, 2 purple, 3 golden or none. The hidden list identifies the feet and hip under the car door or the far foot concealed by the motorcycle. The plan metadata includes orientation, steer, posture, head pitch, eye color, clothing, trim and scarf labels.

## Validation

Across 7,776 grip placements at each scale, every hand covers gear in its 3 × 3 neighborhood or 6 × 6 equivalent. Driving covers at least 8 / 9 native samples or 33 / 36 high samples. Handlebar and fishing grips cover all samples. Each of 1,296 convertibles covers both feet and the hip with equipment after the body is painted. Every motorcycle hides the far foot. All eye and grip anchors remain visible and both designated equipment points land on gear. No actor or gear touches the outer image border. These results concern the drawing programs.

[The paired digest](paired.json) records the checksums. In 16.49% of native cells the detailed image uses more than one color. The higher-resolution sample differs from nearest display of the native version at 6.48% of pixels.

[The independent audit](audit.json) measures motion after removing reflection and hip translation. At fixed design, place, interaction and lighting the nine variants have on average 9.00, 8.99 and 8.97 distinct configurations for driving, riding and fishing. The eight compared points include the two wrists, feet, elbows, eye and neck. Restricting the comparison to the two hand coordinates gives 8.49, 7.72 and 7.72. Mean pairwise wrist travel is 2.91, 2.37 and 2.56 native units. Integer changes can be small. The collection contains stylized side views with limited anatomy.

A controlled change from sunset to daylight or moonlight on 432 fixed seeds preserves all actor and object anchors. Every frame changes some actor pigment. At both resolutions roughly 2.3% of matched actor pixels and 6.2–7.3% of gear pixels change, counting only positions with identical part labels. This includes authored rim light, reflected accents, environmental colors and vehicle highlights. The illumination is stylized and does not simulate light transport.
