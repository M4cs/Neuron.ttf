"""Original 192x128 indexed landscape training data, designed for Unified anchors."""
from .plan import DESIGNS, PALETTE
def render(row,seed=0,design=None):
    """Draw a new frame using a 96x64 control record. Explicit design selects an authored family."""
    from .paint import Stage
    from .ground import foreground
    setting=row['setting']
    groups=DESIGNS[setting]
    if design is None:design=groups['train'][int(seed)%len(groups['train'])]
    idx=(groups['train']+groups['test']).index(design)
    g=Stage(row,int(seed),design,idx)
    if setting in ('mountains','pine lake'):
        from .alpine import paint
    elif setting in ('sea cliffs','harbor'):
        from .coast import paint
    elif setting in ('cherry grove','cherry pond'):
        from .blossom import paint
    elif setting in ('city','canal'):
        from .city import paint
    else:raise KeyError(setting)
    paint(g)
    foreground(g)
    return g.pixels()
def batch(rows,seeds=None,designs=None):
    import numpy as np
    n=len(rows)
    if seeds is None:seeds=range(n)
    if designs is None:designs=[None]*n
    return np.stack([render(row,seed,design) for row,seed,design in zip(rows,seeds,designs,strict=True)]) if n else np.empty((0,128,192),'u1')
