"""CPU-only symbol query, with no evaluation data or source renderer."""
from parts import Model
m=Model()
q=dict(actor='robot',design='harbor',action='pouring',color='silver',gesture=0,canvas=None)
idx,confidence=m.predict(q)
assert idx.shape==confidence.shape==(128,192)
print(idx.shape,idx.dtype,'visible samples',int((idx!=16).sum()))
