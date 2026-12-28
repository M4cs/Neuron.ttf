"""Offline, mount-independent riding labels. Arrays contain no portraits, mounts or props."""
from .pose import ACTIONS,DESIGNS,COLORS,GESTURES,TRAIN,HELD,PALETTE,controls
from .art import render
import numpy as np
TRANSPARENT=16
def examples(split='train'):
    if split not in ('train','test','all',None):raise ValueError(split)
    for d in DESIGNS:
        for g in GESTURES:
            r=controls(design=d,gesture=g)
            if split in ('all',None,r['split']):yield r
def load(split='train'):
    rows=list(examples(split))
    return rows,np.stack([np.stack(render(r)) for r in rows])
