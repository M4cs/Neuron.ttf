# Varskeleton

This module exposes bare equipment, effects and attachment geometry from the Varmotion and Varmotor source drawings. It has no character pixels and uses no trained fields. Keep these training and diagnostic helpers offline. The font is a separate learned model.

## Python

Run `node generate.mjs` in this folder once, then import from the parent folder with NumPy installed.

```python
import varskeleton as v
q = dict(action="cycling", gesture=0, design="ridge", color="blue")
s = v.layers(q)
assert s.anchors["face"] == [43, 17] and s.anchors["neck"] == [43, 26]
empty = v.composite(s.back, s.front)
# Far limbs can go under the frame, paws on top of the controls.
# bike = v.composite(s.background, tail, far_leg, s.frame, s.seat,
#                    near_leg, s.binding, body, head, wing, s.controls, paw)
```

Each array is uint8 [128,192]. Pixel values are 0..15 and 16 means transparent. The corresponding ownership array has a Parts suffix. Zero means transparent and v.PARTS maps semantic names to numeric IDs. A call returns fresh writable arrays. v.geometry(q) returns the landmarks alone. Coordinates refer to an integer centered 96 by 64 grid. A point x,y centers at sample 2x+0.5,2y+0.5 on the 192 by 128 grid. Car grip X and some wheel centers use half units.

| Property | Draw order |
| --- | --- |
| background | Motion marks, pillow, mat, surf, snow |
| frame | Board or vehicle frame, car chassis |
| seat | Pedals or motorcycle saddle lip |
| binding | Snowboard straps or bike peg |
| cover | Blanket |
| controls | Near bicycle handle, motorcycle grips, steering wheel or sleeping mask |
| door | Car shell, wheels, windscreen and door |

back combines the first four planes. front combines the last three. Missing planes are fully transparent. Use v.layers(q,mask=False) or art.mask=false to leave off the eye mask. Keep s.door above the driver, s.controls below hands and s.binding above the feet. On a motorcycle the far leg can go under s.frame. The bicycle far grip is part of the frame. s.background has local action effects only and excludes the external landscape.

## JavaScript

```js
import {draw, rig, layers, id} from './index.mjs'
const q = {action:'cycling',gesture:0,design:'ridge',color:'blue'}
const b = rig(q)
const painted = draw(q, {
  limb(s,b,side) {
    const g = s.part(side+'Arm')
    g.stroke(b.base,3,...b.a[side+'Shoulder'],...b.a[side+'Elbow'],...b.a[side+'Grip'])
  },
  hand(s,b,side) { s.part(side+'Hand').oval(b.lit,...b.a[side+'Grip'],2,2) }
})
```

Draw accepts art.tail(s,b), art.leg(s,b,side), art.shoe(s,b,side), art.limb(s,b,side), art.body(s,b), art.collar(s,b), art.hand(s,b,side). All optional callbacks default to nothing. Valid sides are 'far' and 'near'. Callbacks get the Varmotion drawing brush and logical left-facing paths. A right-facing request reflects the finished planes and exported anchors once. Tail, legs, shoes, body and far arm are below the head. The collar and near arm are above it. Hands cover grips. The far hand is behind the head except on cars and motorcycles. The driving door draws last.

draw returns flat row-major back, front, backParts, frontParts arrays plus anchors. layers(q) adds the seven named stages as objects containing idx and parts. rig(q) exposes b.a paths, b.anchors for the requested direction, b.fx/b.fy head center, b.h/b.v hip, b.m/b.n upper body center, and b.dark/b.base/b.lit/b.hi/b.accent costume shades.

## Coverage

The ten actions are snowboarding, skateboarding, surfing, dancing, running, jumping, sleeping, cycling, riding and driving. Cycling uses pedals, riding is a motorcycle, driving is a car. All designs support colors blue, red, golden, purple, green and silver. Designs ridge, relay and starling and gestures 0..5 are trainable. Keep orbit and gestures 6/7 reserved, including both together. Across all ten actions this gives 1,080 train rows, 360 test_pose, 360 test_design and 120 test_both. Forward body art and front/back layer assembly are authored geometry.
