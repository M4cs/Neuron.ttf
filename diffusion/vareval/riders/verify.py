"""Replay sealed image-only detections and validate calibration/test provenance."""
from score import *
def verify(key):
    t=settings()
    fit,groups=frozen()
    a,b=[set(groups[k]) for k in ('train','calibration')]
    assert not a&b and len(a)==288 and len(b)==60
    assert all(POSES[pose(fit[i])]<160 for i in a)
    assert all(160<=POSES[pose(fit[i])]<200 for i in b)
    tests=get(TEST/'predictions.json')
    assert len(tests)==592
    for r in tests:
        m=r['meta']
        assert 200<=m['pose']<216 and m['pair']==vc.split_for(m['robot'],m['bike'])
    root=ROOT/key
    src=get(root/'image-only.json')
    assert get(TEST/'summary.json')['assay']==src['probe']==fingerprint(FIT/'calibration.json')
    frames,info=load_frames(key)
    pred=Probe().infer(frames)
    detail=get(root/'details.json')
    summary=get(root/'summary.json')
    assert summary['identity']==info['sourceHashes']['ttf']
    assert summary['imageReadout']==fingerprint(root/'image-only.json')
    assert summary['visual']==summarize(detail)
    assert summary['reference']==aggregate([r['reference'] for r in detail])
    assert np.array_equal(pred['parts'],np.load(root/'segments.npz')['ids'])
    for i,(image,record) in enumerate(zip(frames,src['predictions'],strict=True)):
        found=visual(pred,i,image)
        assert record==dict(seed=i,**decision(found,t),**found)
        assert locate(found,detail[i]['sourceAnchors'],t)==detail[i]['locations']
    assert summary['mismatched']==aggregate([r['wrongReference'] for r in detail])
    print(key,'16 exact readouts, 592 controls, frozen split and checkpoints verified')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('name',type=ident)
    verify(parser.parse_args().name)
