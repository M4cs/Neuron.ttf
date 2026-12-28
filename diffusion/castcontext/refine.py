"""Exploratory extra synchronous conditional-mode pass. Pixels and probes are never available to this step."""
from inputs import np,ROOT,OUT,HIGH,LOW,K,R,T,params,load,save,sha,load_npz,check,readout
from bayes import prior,factored,smooth
from emit import Context,panel,store_images
import sys
BASIS='posterior-edge9'
def estimate():
    config=load(ROOT/(BASIS+'.json'))
    check(ROOT/(BASIS+'.npz'),config['histogram'])
    h=load_npz(ROOT/(BASIS+'.npz'))['counts']/32768
    check(HIGH/'head.npz',load(HIGH/'freeze.json')['histogram'])
    d=load_npz(HIGH/'head.npz')
    assert np.array_equal(h.sum((1,2)),d['counts'])
    a=factored(h,prior(h,d),config['alpha'])
    p=smooth(h,a,config['beta']).reshape(R,81,32)
    y=p.argmax(-1)
    mode=d['support'][np.arange(R)[:,None],y]
    return mode,p.max(-1)
def revise(context,r,z,rule):
    b=np.pad(z,[(0,0),(1,1),(1,1)],constant_values=K)
    g=context.tags
    code=context.code(g[0,b[:,1:-1,:-2]],g[1,b[:,1:-1,2:]],g[2,b[:,:-2,1:-1]],g[3,b[:,2:,1:-1]])
    vote=rule[r,code]
    return np.where(vote==K,z,vote)
def run(thresholds):
    from measure import texture
    mode,confidence=estimate()
    c=Context(BASIS)
    _,_,r,s,q=panel()
    z=list(c.run(r,s,q))[-1]
    out=load(ROOT/'exports.json')
    for threshold in thresholds:
        name='review'+str(threshold)+'-edge9'
        rule=np.where(confidence>=threshold/100,mode,K).astype('<u2')
        final=revise(c,r,z,rule)
        row=store_images(name,final)
        path=OUT/name
        path.mkdir(exist_ok=True)
        rule.tofile(path/'review.u16')
        row.update(beforeReview=BASIS,threshold=threshold/100,review=sha(path/'review.u16'),bytes=rule.nbytes,
                   transition=out[BASIS]['transition'],change=float((final!=z).mean()))
        out[name]=row
        for scale,bank in ((1,LOW),(2,HIGH)):
            frame=readout(bank)[final].transpose(0,1,3,2,4).reshape(-1,64*scale,96*scale)
            t=texture(frame,scale*2)
            print(name,scale,'seam, same ink, diagonal, strict, single, change',*[round(float(t[k].mean()),5) for k in
                  ('gridExcess','sameInkContinuity','diagonalContinuity','strict','singleton8')],round(row['change'],5),flush=True)
    save(ROOT/'exports.json',out)
if __name__=='__main__':run([int(x) for x in sys.argv[1:]] or [0,25,50,75])
