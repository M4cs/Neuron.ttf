"""Freeze class-only noise, labels, scores and comparisons before fitting
the refinement arms. No screening or rejection step in this experiment.
"""
from data import *
STORE=Path(os.environ.get('NEURON_STORE','E:/Glyphs/Neuron-Research'))
AUDIT=STORE/'camera/lumen/held'
def plan():
    prev=read(STORE/'camera/lumen/c15/selection.json')
    flavors=['cat','dog','bird','car']
    ids=[int(sha(f'new-photo-test-v1-{i}'.encode())[:7],16)+140000000 for i in range(64)]
    assert len(set(ids))==len(ids)
    return dict(version=1,count=len(ids),ids=ids,steps=36,cfg=2.5,classes=prev['classes'],targets=flavors,
      selector=prev['selector'],encoder=prev['screen'],excludedSeeds=False,
      checkpoint=['teacher.pt','refine/focus1/teacher.pt','refine/control1/teacher.pt'],
      metrics=['top1 over 31 groups','target-vs-best-other logit difference','coarse RGB change','cross-seed variability'],
      visuals='first 8 seeds in numeric test index order. No curation',
      caution='This is an approximate recognition score. This encoder family was also used for selecting and cropping raw training data. The experiment uses no input images or teacher-response filtering.')
def verify():
    AUDIT.mkdir(exist_ok=True)
    cfg=plan()
    f=AUDIT/'plan.json'
    if not f.exists():put(f,cfg)
    assert read(f)==cfg
    return cfg,sha(f.read_bytes())
if __name__=='__main__':print(verify()[1])
