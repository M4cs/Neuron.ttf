"""Freeze global scene assignments once for a matched comparison."""
from codec import read,write
import sys,numpy as np
from pathlib import Path
source,bank,dest=map(Path,sys.argv[1:])
dest.mkdir(exist_ok=True,parents=True)
data=dict(np.load(source/'training.npz'))
write(dest/'global.json',dict(g=data['groups'].tolist(),ids=data['rows'].tolist(),records=read(bank/'codec.json')['inputRows']))
