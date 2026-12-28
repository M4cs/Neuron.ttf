# Varhare · rabbit riders

The baseline Unified plan can use a fox body under a rabbit portrait. This training source gives rabbits their own articulated hind legs, hocks and boots, forepaws, shoulders, torso, tail, ears and muzzle. It uses the frozen Varcast engineering contact points and motorcycle paths. All artwork is authored here or in the project’s original sibling modules. The 16-color palette matches the joint visual codebook. No downloaded models, graphics, external fonts or branded designs are needed.

## Splits and transfer

`freeze.json` locks the rabbit × bike × setting ledger before rendering, using selection hash `8927506b679207eaf99fbbd6fc6d992af5121ae96c199201cc12e88277f92fea`. Four familiar source designs and two held-out source designs use the same body and control conventions.

| Rider | Anatomy and wardrobe | Split |
|---|---|---|
| Courier | Upright paired ears, ear cup, crossbody satchel and orange jacket | familiar |
| Willow | Drooping paired ears and rounded cheeks in a teal jacket | familiar |
| Angora | Woolly crown and chin tufts, thick paws and violet coat | familiar |
| Jack | Long swept black-tipped ears, narrow frame, long muzzle and red racing sleeves | familiar |
| Snowshoe | Round winter ears, white blaze and padded cuffs | design holdout |
| Patch | One folded ear, contrasting eye patch and green jacket | design holdout |

Four of sixteen familiar pairings are reserved for composition tests. They are courier with scrambler, willow with cruiser, angora with scooter and jack with dart. The eight unknown-rabbit, eight unknown-bike and four doubly unknown pairings remain separate. Every pairing on a mountain road is held out. The 12 otherwise eligible pairs become test_transfer there. The seven nonmountain settings provide 84 permissible design/world pairs. A setting can be present in metadata without appearing in the independent foreground drawing.

Use the same nonmountain trained foreground and an independently sampled mountain road for transfer. Never use an image sampled on the held mountain road in the joint fit. Keep the mountains excluded wherever the image is actually composited. If only foreground training is done, state that scope. A movement, light, color, view or background permutation is not a new source design. Earlier specialist teachers can still have seen related concepts.

## Training interface

Python 3.11 with NumPy and Node 22 or later can run this experiment on CPU from the parent diffusion folder. Keep the sibling varcast directory and its relative dependencies intact.

```python
import varhare as v
row = dict(actor='rabbit', color='purple', paint=1, light='sunset',
           view='profile', facing='left', cx=52, cy=38, floor=60,
           setting='city', **v.sample_controls(11))
rabbit, bike = v.TRAIN_PAIRS[0]
idx, parts, anchors = v.render_train(row, 11, rabbit, bike)
assert all(v.contact(parts, anchors).values())
assert v.split_for(rabbit, bike, 'mountains') == 'test_transfer'
v.close()
```

`render_train` rejects held pairings, held designs and reserved settings. Use `render` for unrestricted evaluation with explicit IDs. `RABBITS` and `ROBOTS` name the same design groups. The robot argument accepts a rabbit design for API compatibility. Both renderers use the same controls. The default is blue, and the Unified support also includes golden, silver, purple and rose. A legacy record with actor fox and identity rabbit is read as rabbit. The physical anchors supplied by a legacy fox body are recomputed.

The foreground and visible parts each have uint8 shape [128,192]. Ink 16 is transparent. Clear part 0, actor 1–14 and gear 15–34 use Varcast IDs. Ear overlays use 14 and tail or clothing details use 13. Coordinates use 96×64 units. `geometry` returns the engineering joints plus eye, ear tips, muzzle and tail landmarks. Only the profile view is supported.

## Checks and limitations

```
node verify.mjs
node pilot.mjs
node audit.mjs
python -B sanity.py
node reference.mjs
```

Use a scratch copy for regenerating the pilot folder. The reference script also reads the original scenestudy world module. `pilot/road-context.png` is an illustration of the authored targets. Its three columns show the same foreground on a familiar road, a reserved mountain road, and the visible part mask. Orange marks paws or near foot, cream marks grips, seat or peg, and lime marks eye. The proof never enters the trainer.

All 7,776 controlled source poses passed the same eleven geometric checks as Varcast. The 216 pose settings produced 216 different indexed images per pair and at least 174 binary silhouettes. The Python test covers 54 proofs and mirrored variants, 144 targeted contact-label knockouts, and all 288 world exclusions. Its image-plus-mask digest is `e01e5eb81ed0bddac56848db26d4865c9290e79db93d8e52d12dc1e9fc305d27`. The projected far foot is often hidden by the engine. A visible contact test on projected source labels cannot show that a learned transfer kept these details. Use the generated model's own evidence for that assessment.
