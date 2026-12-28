"""Fixed, image-only scoring. No per-frame pose controls enter detection."""
from model import *
from support import Support
GRIP=Support()
def peaks(parts,heat):
    hand=parts==1;grip=parts==2
    adj=hand&ni.binary_dilation(grip)
    q=ni.uniform_filter(heat,size=3,mode='constant')
    yy,xx=np.where((q==ni.maximum_filter(q,7))&(q>.02))
    result=[]
    for i in np.argsort(-q[yy,xx]):
        x,y=int(xx[i]),int(yy[i])
        if any((v['x']-x)**2+(v['y']-y)**2<13**2 for v in result):continue
        sl=np.s_[max(y-7,0):y+8,max(x-9,0):x+10]
        cc=int(adj[sl].sum());hh=int(hand[sl].sum());gg=int(grip[sl].sum())
        if cc<1 or hh<12 or gg<5:continue
        result.append(dict(x=x,y=y,score=round(float(q[y,x]),6),adjacent=cc,hand=hh,grip=gg))
        if len(result)>=5:break
    return result

def rings(right):
    # Broad lower-left and lower-right search regions. Sampling both the inner
    # and outer arc reduces high votes on seats, coats and narrow straight lines.
    xbase=119 if right else 13
    xx,yy,rad=np.meshgrid(np.arange(xbase,xbase+57,2),np.arange(88,113,2),np.arange(12,26,2))
    z=np.linspace(0,2*np.pi,48,endpoint=False)
    x=xx.ravel()[:,None]+np.rint(rad.ravel()[:,None]*np.cos(z)).astype(int)
    y=yy.ravel()[:,None]+np.rint(rad.ravel()[:,None]*np.sin(z)).astype(int)
    valid=(x>=0)&(x<192)&(y<128)
    indices=np.where(valid,192*y+x,128*192).astype('i4')
    return indices,xx.ravel(),yy.ravel(),rad.ravel()
RINGS=[rings(False),rings(True)]
def wheel(tire,right):
    idx,x,y,rad=RINGS[right]
    votes=tire[idx].reshape(len(x),4,12).sum(2)
    score=(votes.sum(1)+votes.min(1)*2)/72.
    k=score.argmax()
    return dict(x=int(x[k]),y=int(y[k]),radius=int(rad[k]),score=round(float(score[k]),6))
def visual(output,index,frame,tires=True):
    parts=output['parts'][index]
    found=peaks(parts,output['heat'][index])
    for h in found:
        h['heat']=h['score']
        h['support']=GRIP.score(frame,h['x'],h['y'])
        h['score']=round(float(h['support']*h['heat']),6)
    found.sort(key=lambda v:-v['score'])
    result=dict(peaks=found)
    if tires:
        tire=np.append((parts==3).ravel(),False)
        result.update(wheels=[wheel(tire,side) for side in [0,1]])
    for k,names in [('robot',ROBOTS),('bike',BIKES)]:
        q=output[k][index]
        labels=np.argsort(-q)
        result[k]=names[labels[0]]
        result[k+'Margin']=round(float(q[labels[0]]-q[labels[1]]),5)
        result[k+'Scores']=np.round(q.astype(float),5).tolist()
    return result
def hit_score(row,point):
    x,y=center(point)
    return max([v['score'] for v in row['peaks'] if (v['x']-x)**2+(v['y']-y)**2<=6**2] or [0.])
def hits(row):
    return row['peaks'][1]['score'] if len(row['peaks'])>=2 else 0.
def decision(probe,settings):
    t=settings['grip']['threshold'];w=settings['wheel']['threshold']
    return dict(bothGrips=hits(probe)>=t,gripCount=sum(z['score']>=t for z in probe['peaks']),
        bothWheels=all(z['score']>=w for z in probe['wheels']),
        frontWheel=probe['wheels'][0]['score']>=w,rearWheel=probe['wheels'][1]['score']>=w)
def threshold(positives,negatives):
    p=np.asarray(positives);n=np.asarray(negatives)
    scores=[]
    for q in np.arange(.05,.951,.025):
        t=round(float(q),3)
        tp=int(np.sum(p>=t));fp=int(np.sum(n>=t))
        b=(tp/len(p)+1-fp/len(n))/2
        scores.append((b,-abs(t-.5),tp,-fp,t))
    b,_,tp,nfp,t=max(scores)
    return dict(threshold=t,correctPositive=tp,totalPositive=len(p),falsePositive=-nfp,
        totalNegative=len(n),balancedAccuracy=round(float(b),5),positiveMedian=float(np.median(p)),negativeMedian=float(np.median(n)))
def calibrate():
    rows,g=frozen();worlds=layer('world')
    model=Probe()
    images=[];tags=[]
    rng=np.random.default_rng(24673)
    for j,loc in enumerate(g['calibration']):
        r=rows[loc]
        ink,parts,anchors=render(r)
        side=['near','far'][j%2];wheel=['front','rear'][j%2]
        for kind in ['valid','hand','grip','move','tire']:
            x,p=cut(ink,parts,worlds[loc],kind,side,wheel)
            if j%2==1:x=roughen(x,rng,.12)
            images.append(x);tags.append((kind,side,wheel))
    vc.close()
    res={k:[] for k in ['gripPositive','gripNegative','wheelPositive','wheelNegative']}
    for s in range(0,len(images),16):
        out=model.infer(np.stack(images[s:s+16]))
        for i,(kind,side,w) in enumerate(tags[s:s+16]):
            pred=visual(out,i,images[s+i],kind in ['valid','tire'])
            if kind=='valid':
                res['gripPositive'].append(hits(pred))
                res['wheelPositive'].append(min(v['score'] for v in pred['wheels']))
            elif kind=='tire':res['wheelNegative'].append(min(v['score'] for v in pred['wheels']))
            else:res['gripNegative'].append(hits(pred))
    t={k:threshold(res[k+'Positive'],res[k+'Negative']) for k in ['grip','wheel']}
    t.update(weights=fingerprint(FIT/'weights.npz'),split=fingerprint(FIT/'split.json'),decisionSource=fingerprint(ROOT/'visual.py'),
         support=fingerprint(FIT/'support.npz'),supportSource=fingerprint(ROOT/'support.py'),
         negatives=['erase one hand','erase one grip','move one hand up 14 pixels','erase one tire and hub'],
         criterion='Maximize calibration balanced accuracy on a 0.05 to 0.95 grid by 0.025, ties toward 0.50.')
    print(t)
    save(FIT/'calibration.json',t)
def settings():
    t=get(FIT/'calibration.json')
    assert t['weights']==fingerprint(FIT/'weights.npz') and t['split']==fingerprint(FIT/'split.json')
    assert t['decisionSource']==fingerprint(ROOT/'visual.py')
    assert t['support']==fingerprint(FIT/'support.npz') and t['supportSource']==fingerprint(ROOT/'support.py')
    return t
if __name__=='__main__':calibrate()
