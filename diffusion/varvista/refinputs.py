"""CPU-only preflight on all selected training pixels. Only metadata is read for test rows."""
from refdata import *
from types import SimpleNamespace
EXPECTED='b474142170c1218b15d676d2aaff6d37b8c2abaea040f62f03173b182493b75c'
HELD='627ec983945075cc0a2246ab5be6ffae0c5e0160c71afbbe6340c119655ad5bc'
def main():
    torch.set_num_threads(1)
    run=child('inputs-focused');run.mkdir(parents=True,exist_ok=True)
    a=SimpleNamespace(dataset='focused',manifest=None,steps=12000,batch=56,seed=626142)
    x,y,plan,classes,meta=prepare(run,a,device='cpu')
    assert meta['commons']['pixelHashFromSource']==EXPECTED
    assert meta['preservedTestRows']==HELD
    assert tuple(x.shape)==(8737,3,64,96) and tuple(y.shape)==(8737,)
    assert x.max()<=1020 and x.min()>=0
    assert all(r['n']==r['covered'] for r in meta['coverage'].values())
    assert tuple(plan.shape)==(12000,56)
    approval=dict(teacherInputs=meta['commons']['trainHash'],index=meta['commons']['index'],
       preparedPixelHash=EXPECTED,selectedRows=meta['selected'],oldRows=meta['allTrain']-meta['appended'],
       originalTrainingHash=meta['flowers']['trainHash'],originalTestOrder=HELD,
       cropChanges=meta['changedFromExpanded'],baseCropChanges=meta['baseTrainingCropsChanged'],
       coverageChanges={k:v['coverageReplacements'] for k,v in meta['coverage'].items() if v['coverageReplacements']},
       schedule=meta['planSHA256'],testImagesRead=0)
    if (run/'audit.json').exists():assert read(run/'audit.json')==approval
    else:dump(run/'audit.json',approval)
    print(approval)
if __name__=='__main__':main()
