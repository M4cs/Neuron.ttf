"""Optional outdoor color grading for the next fit. Production render() stays unchanged."""
import numpy as np
from . import render as original
# Maps palette indices 0 and 1 to a pair of atmospheric shadow colors. All other inks stay the same.
TINT={'daylight':9,'sunset':4,'moonlight':9,'dawn':9}
POLICIES=('original','lift','distance','full','layered')
def grade(frame,row,policy='distance'):
    if policy not in POLICIES:raise ValueError(policy)
    if policy=='original':return frame.copy()
    lut=np.arange(16,dtype='uint8')
    lut[0]=1
    if policy!='lift':lut[1]=TINT[row.get('light','sunset')]
    y=int(round(2*row.get('floor',59)))
    action=row.get('action','riding')
    if action in ('driving','riding'):
        # Preserve near pavement under the wheels while grading the deeper planes.
        support=y-9
    elif action in ('fishing','reading'):
        support=y-2
    else:support=y-4 if action!='flying' else 128
    support=max(0,min(128,support))
    out=lut[frame]
    if policy=='distance':out[support:]=frame[support:]
    elif policy=='layered':
        # Change existing dark sites only. No gradients, masks, subject or target input.
        near=np.arange(16,dtype='uint8')
        near[0]=1;near[1]=9
        if action in ('driving','riding'):
            out[support:]=near[frame[support:]]
            out[y+1:]=frame[y+1:]
        else:out[support:]=frame[support:]
    return out
def render(row,seed=0,design=None,policy='distance'):
    return grade(original(row,seed,design),row,policy)
