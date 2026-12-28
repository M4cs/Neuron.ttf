"""Offline procedural labels for profile interaction. Pure headless and prop-free arrays."""
from .pose import ACTIONS,DESIGNS,COLORS,GESTURES,TRAIN,HELD,PALETTE,controls
from .art import render
import numpy as np
TRANSPARENT=16
def examples(split='train'):
    if split not in ('train','test','all',None):raise ValueError(split)
    for a in ACTIONS:
        for d in DESIGNS:
            for g in GESTURES:
                r=controls(design=d,gesture=g,action=a)
                if split in ('all',None,r['split']):yield r
def load(split='train'):
    rows=list(examples(split))
    return rows,np.stack([np.stack(render(r)) for r in rows])

