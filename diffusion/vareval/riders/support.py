"""Learn visual support for a grip beyond the hand silhouette."""
from source import *
from scipy.sparse import csr_matrix
from sklearn.linear_model import LogisticRegression

def get_patch(frame,x,y):
    return np.pad(frame,((7,7),(14,14)),'edge')[y:y+14,x:x+28]

def fit():
    worlds=layer('world');rows,g=frozen()
    rng=np.random.default_rng(39723)
    images=[];truth=[]
    for idx in g['train']:
        ink,parts,anchors=render(rows[idx])
        for side in ['near','far']:
            u,v=center(anchors[side+'Grip'])
            for m,kind in enumerate(['valid','grip','valid','hand','valid','move','valid','grip']):
                x,p=cut(ink,parts,worlds[idx],kind,side)
                jx,jy=rng.choice([-1,-1,0,0,-2,1],size=2)
                sample=get_patch(x,u+jx,v+jy-14*int(kind=='move'))
                if m>=4:sample=roughen(sample,rng,rng.uniform(.05,.23))
                images.append(sample)
                truth.append(kind=='valid')
    vc.close()
    # The detector already scores the hand. Deliberately remove the center
    # so a bright glove alone cannot pass this second independent test.
    x=np.stack(images).astype('i4')
    x[:,:,9:19]=0
    x=x.reshape(len(x),-1)
    n,m=x.shape
    col=(x+np.arange(m)*16).ravel()
    data=csr_matrix((np.ones(n*m),col,np.arange(0,(n+1)*m,m)),shape=(n,m*16))
    fit=LogisticRegression(C=.2,max_iter=480,tol=1e-5,random_state=39723).fit(data,truth)
    assert int(fit.n_iter_[0])<480
    np.savez_compressed(FIT/'support.npz',weights=fit.coef_.reshape(14,28,16),bias=fit.intercept_)
    print('Support classifier',n,'patches',int(fit.n_iter_[0]),'iterations',flush=True)
class Support:
    def __init__(self):
        with np.load(FIT/'support.npz') as d:
            self.bias=float(d['bias'][0]);self.weights=d['weights']
        self.y,self.x=np.indices((14,28))
    def score(self,image,cx,cy):
        patch=get_patch(image,cx,cy).copy();patch[:,9:19]=0
        logit=self.bias+self.weights[self.y,self.x,patch].sum()
        return round(float(1/(1+np.exp(-logit))),6)
if __name__=='__main__':fit()
