# Varfur mammal artwork

[Compare the old and new fox](pilot/contrast.png) · [Preview 16 poses with separate heads](pilot/mammals.png) · [Inspect the headless training source](pilot/source.png)

This is original offline training art for the shared model. A native font still needs a trained field, selection controls and its decoder to reproduce a pose. The source proofs show the geometry available before fitting those components.

## What changes

The fox, raccoon, bear, cat, hare and dog use different chest, haunch, wrist, leg, paw, belly and tail geometry. A skunk design is reserved for evaluation. Tapered curves sweep through the underlying pose anchors. Fur patterns include a raccoon's ringed tail, a fox's white brush, a hare's puff and broad back feet, and a cat's curling tail. No costume or joint circles are added. Running and jumping use four legs with distinct spines, wrists and hocks. Sleeping animals curl in front of a pillow. Board sports and dance keep upright poses. The props share Varskeleton's contact points, equipment art and draw order.

Front paws have the historical Hand labels so the same probes work. Individual coat markings, tail, chest and belly have body masks. The car door covers the hips. The far arm and torso sit behind the independently supplied head, while the near forelimb and steering paws sit forward. Sleep uses a visible pillow and hides tucked feet. The generic preview portraits can still have open eyes while asleep. Expression depends on the supplied portrait.

## Split and data

The source split was fixed before expansion. There are 7 anatomy designs, 10 actions, 7 gestures and 10 color choices, giving 4,900 unique paired layer outputs. These are permutations of 490 geometry groups. A color can also choose an equipment paint. Each action and anatomy has seven distinct body silhouettes on the reference color.

| Split | Design | Gesture | Rows |
| --- | --- | --- | ---: |
| train | fox, raccoon, bear, cat, hare, dog | 0 to 5 | 3,600 |
| test_pose | same six | 6 | 600 |
| test_design | skunk | 0 to 5 | 600 |
| test_both | skunk | 6 | 100 |

These are authored source partitions. Geometry and contact checks include the reserved source poses to detect broken artwork. No training examples should be selected from them. They measure variants of a shared drawing system, with no independent artist or open vocabulary claim.

```python
import varfur
bank = varfur.load(verify=True)
row = dict(action='running', design='fox', gesture=0, color='red')
back, front, back_parts, front_parts, anchors = varfur.render_train(row, parts=True)
```

The four read-only memory maps in out2x are uint8 with shape [4900, 128, 192]. Ink 16 means transparent, 0 through 15 use the project palette. Mask 0 means empty. bank.roles maps part IDs to empty, animal, equipment or accent. Rows are ordered by action, design, gesture then color. The canonical left-facing face anchors have even coordinates in 96 by 64 space. Neck is nine units below face. A requested right reflection maps x to 95 minus x, including anchors, so mirrored x is odd. Controls and render are read-only offline helpers. The JS artwork stays outside the font.

## Verification

The complete source check found 4,900 different back/front ink pairs and 729 distinct back/front part-map pairs. Every nonempty mask agrees with ink opacity. No visible sample touches a border. [Measurements](audit.json) cover 31,850 mask checks across all 4,900 rows. The tests reuse Varmotion and Varmotor's local four-neighbor contact and presence probes, skipping costume collars, blankets and sleeping feet. Vehicle checks include both grips, visible seats, pedals or footpegs, and driver occlusion. These test source masks, not a learned image.

A second CPU pass placed the 32 existing Varbodies learned portrait fields at each of 490 geometry groups using the first coat color. All 15,680 projections had visible eye points, neck overlap and clear image borders. A projected pose also had to preserve the relevant grip, pedal, door or peg sample. Minimum visible head area was 64.98% for one dance pose. This is a geometric check. It allows partial occlusion and does not rate attractiveness or subject recognition.

## Replay and scope

Use the existing sibling source tree with Node 22, Python 3.11 and NumPy. The complete offline replay requires the local noun checkpoint listed in sources.json for face checks. Source generation alone requires Node and the original JS rigs. No GPU, browser, network or installation step is used.

```
node verify.mjs
node generate.mjs
python -B replay.py
python -B pilot.py
node contrast.mjs
```

Run generate.mjs once when out2x is absent. Use --check on an existing build. Replay regenerates or verifies every layer hash against expected.json, the split guards, face and contact tests, and reflected access. The four large arrays and row metadata are not part of the source whitelist. dependencies.txt and sources.json identify existing local dependencies. Numeric fields and pinned external notices are included only where needed for inspection and attribution. The headless art is newly authored with project-owned equipment shared from Varskeleton and its dependency rigs. The diagnostic heads come from Wondercast and an offline evaluation of the Varbodies fields. See [Varbodies source history](../varbodies/SOURCES.md), the [Microsoft notice](notices/Fluent-LICENSE.txt) and [WordNet notice](notices/WordNet-LICENSE.txt). No additional license is granted here.
