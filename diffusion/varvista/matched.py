"""Read-only matched-run digest, including the parent camera screen when available."""
from metrics import BASE,read,sha,np
def main():
    pair=BASE/'refine'/'paired'
    state=read(pair/'evidence.json')
    assert sha((BASE/'evidence.json').read_bytes())=='52d374952fc8804990dc0c05d4b91d1a15a80806d93b8764493a0c7a5fbb473c'
    assert sha((pair/'evidence.json').read_bytes())=='d3660d7bd5c597e18cea2ae58c18e3e0f01b372a8666bab24620eda1ce6bc656'
    with np.load(pair/'samples.npz') as z:
        assert tuple(z['arms'])==('base','focus1','control1')
        names=z['classes'].tolist()
        target=np.isin(z['labels'],[names.index(k) for k in ('cat','dog','car','bird')])
        y=z['labels'][target];x=z['pix'][:,target].astype('f')
    def median(a,b):return round(float(np.median(np.sqrt(np.mean((a-b)**2,(1,2,3))))),4)
    print('Target RGB RMSE medians',[(i,j,median(x[i],x[j])) for i,j in ((0,1),(0,2),(1,2))])
    print('Cat vs dog medians',[median(z[y==names.index('cat')],z[y==names.index('dog')]) for z in x])
    data=BASE.parent/'camera'/'lumen'/'held'
    if not (data/'results.json').exists():return
    report=read(data/'results.json')
    assert sha((data/'results.json').read_bytes())=='cef9328b05998b3ba766f90d720c1a6eb32dc0aa5ddeb9b158c045a697c17e51'
    for key in ('base','focus1','control1'):
        r=read(data/key/'summary.json')
        assert r['hash']==state['teachers'][key] and r['plan']==report['plan']
        total=report['summary'][key]
        print(key,[total[k]['top'] for k in ('target','flowers','other','all')],
              {k:r['byClass'][k]['nTop'] for k in ('cat','dog','car','bird')})
    print('Paired recognition changes',report['paired'])
if __name__=='__main__':main()
