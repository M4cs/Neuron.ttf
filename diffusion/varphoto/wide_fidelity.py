"""Fit coherent 192 x 128 regional fields against the existing Harbor posterior.

This offline estimator reads only the training bank and the exported tables.
No target, probability calculation or auxiliary image goes into a prompt.
The font samples the same ring and the same 16-step discrete noise process.
"""
import json
from pathlib import Path
import os
import numpy as np
from scipy.spatial import cKDTree

SOURCE = Path(os.environ.get('NEURON_STORE','E:/Glyphs/Neuron-Research'))/'camera/lumen/harbor'
LUMA = np.array([.299, .587, .114], 'f')


def blocks(x):
    """[...,128,192,3] -> [...,64,96,4,3], native output order."""
    return x.reshape(*x.shape[:-3],64,2,96,2,3).swapaxes(-4,-3).reshape(*x.shape[:-3],64,96,4,3)


def responses(src=SOURCE, p_dark=.5):
    """Integrate the export over a uniform reveal step and iid neighbor classes.

    Each context digit is 0 when still masked, 1 or 2 for a revealed neighbor.
    A tie in time is still masked. The iid neighbor prior approximates the real
    process. It is only used to train the field, never to flatten the sampler.
    """
    draw=np.fromfile(src/'transition.u16','<u2').reshape(4096,81,32)
    book=np.fromfile(src/'decoder.u16','<u2').reshape(12288,4)
    palette=np.array(json.loads((src/'codec.json').read_bytes())['palette'],'f')
    assert draw.max()<len(book) and book.max()<len(palette)
    ctx=(np.arange(81)[:,None]//np.array([1,3,9,27]))%3
    mass=sum(np.array([1-t/16,p_dark*t/16,(1-p_dark)*t/16])[ctx].prod(1)
             for t in range(16))/16
    assert abs(mass.sum()-1)<1e-9
    # Compress duplicates from the finite quantile grid. Each posterior has
    # only a small subset of the 12,288 possible patch outcomes.
    flat=draw.reshape(len(draw),-1)
    weights=np.repeat(mass/32,32)
    rows=[];ids=[];values=[]
    for j,x in enumerate(flat):
        p=np.bincount(x,weights)
        live=np.flatnonzero(p)
        rows.extend([j]*len(live));ids.extend(live);values.extend(p[live])
    from scipy.sparse import csr_matrix
    probs=csr_matrix((np.asarray(values,'f'),(rows,ids)),shape=(len(draw),len(book)))
    assert np.allclose(probs.sum(1),1)
    return probs,palette[book]


def field_targets(raw,direction,detail=.86):
    """Separate one global center choice from three within-center variations.

    The two independently seeded groups describe different compositions.
    The top within-group mode in each region is fit to eight related images.
    Endpoints are weighted means. Support weights stay nonnegative. Residuals
    fade at joins. At no point can two different global views be spliced.
    """
    assert raw.shape==(2,8,128,192,3) and raw.dtype==np.uint8 and 0<=detail<=.99
    axis=direction[0]
    assert direction.shape==(64,96) and np.all(axis==direction)
    assert np.array_equal(axis,np.floor(np.clip((np.arange(96)+.5)/16-.5,0,4.999)))
    pred=np.empty((2,2,128,192,3),'f')
    min_support=8.
    for j in (1,3,5):
        # The bridge controls the union of the two intervals it touches.
        # No right-hand interval beyond the final visible node.
        left,right=np.flatnonzero((axis==j-1)|(axis==j))[[0,-1]]
        left=2*left;right=2*right+2
        x=raw[:,:,:,left:right].astype('f')
        n=x.shape[1]
        mean=x.mean(1,keepdims=True)
        e=x-mean
        cols=np.arange(right-left)
        fade=np.ones(len(cols),'f')
        if left>0:fade=np.minimum(fade,(cols+.5)/16)
        if right<192:fade=np.minimum(fade,(len(cols)-cols-.5)/16)
        e*=np.sin(.5*np.pi*fade)[None,None,None,:,None]**2
        # Thin PCA, with a deterministic sign anchored to the strongest sample.
        u=e.reshape(2,n,-1).astype('d')
        v=np.linalg.eigh(u @ u.swapaxes(1,2))[1][:,:,-1]
        v-=v.mean(1,keepdims=True)
        m=v[np.arange(2),np.argmax(abs(v),1)]
        v*=np.divide(detail,m,where=abs(m)>1e-8,out=np.zeros_like(m))[:,None]
        # Limit outliers and use both sides of the distribution.
        w=(1+np.array([-1,1])[:,None,None]*v[None])/n
        assert w.min()>0 and w.max()<.25
        min_support=min(min_support,1/(w*w).sum(-1).max())
        delta=(v[:,None]@u).reshape(mean.shape).astype('f')/n
        values=(mean+np.array([-1.,1.],'f')[None,:,None,None,None]*delta)
        assert values.min()>-.001 and values.max()<255.001
        mid=left+2*int(np.count_nonzero(axis==j-1))
        # The existing ring addresses pairs of adjacent nodes, in either order.
        pred[:,:,:,left:mid]=values[:,:,:,:mid-left]
        pred[:,:,:,mid:right]=values.swapaxes(0,1)[:,:,:,mid-left:]
    return pred.reshape(4,128,192,3),float(min_support)


def controls(locked=False):
    """Balanced empirical training groups, with deterministic identity propagation."""
    split=np.arange(32)//16
    even=np.broadcast_to(split,(3,32)).copy()
    bridge=np.broadcast_to(split,(2,2,32)).copy()
    wings=np.broadcast_to(np.arange(2)[:,None,None],(2,2,32)).copy()
    if locked:bridge=wings.copy()
    return even,bridge,wings


class FidelityFitter:
    """Compatible with wide_native.Fitter for high-resolution synthetic groups."""
    def __init__(self,threads=2,detail=.86,contrast=.9,risk=1.,luma=.35,sharpen=1.,cache=None,locked=False):
        self.locked=locked
        self.threads=int(threads)
        self.direction=np.fromfile(SOURCE/'direction.u16','<u2').reshape(64,96)
        self.detail=detail
        self.contrast=contrast
        self.risk=risk
        self.luma=luma
        self.sharpen=sharpen
        assert self.risk>=0 and self.contrast>0 and self.luma>=0 and self.sharpen>0
        probs,points=responses() if cache is None else cache
        p=self.embed(points)
        mean=probs@p
        variance=(probs@(p*p).sum(1)-(mean*mean).sum(1)).clip(0)
        self.variance=variance
        self.tree=cKDTree(np.c_[mean,np.sqrt(self.risk*variance)])
        self.means=probs@points.reshape(-1,12)

    def embed(self,pixels):
        x=pixels.reshape(-1,4,3)
        if self.luma:
            x=x+(np.sqrt(1+3*self.luma*(LUMA@LUMA))-1)*(x@LUMA)[...,None]*LUMA/(LUMA@LUMA)
        if self.contrast!=1:
            x=x+(np.sqrt(self.contrast)-1)*(x-x.mean(1,keepdims=True))
        return x.reshape(len(x),12)

    def local_model(self,raw):
        if self.locked:
            assert raw.shape==(2,8,128,192,3) and raw.dtype==np.uint8
            return raw.mean(1,dtype='f'),*controls(locked=True),8.
        pred,support=field_targets(raw,self.direction,self.detail)
        return pred,*controls(),support

    def project(self,proj):
        """Exact minimum expected quadratic loss under the estimated posterior.

        E[||X-t||²] = ||E[X]-t||² + variance. Append sqrt(variance) to the
        search tree so a single nearest neighbor query solves the risk term.
        """
        target=blocks(proj)
        if self.sharpen!=1:
            target=target+(self.sharpen-1)*(target-target.mean(-2,keepdims=True))
        f=self.embed(target)
        ids=self.tree.query(np.c_[f,np.zeros(len(f))],workers=self.threads)[1]
        return ids.reshape(len(proj),64,96).astype('<u2')

    def spatial(self,proj):
        grid=self.project(proj)
        # The original compiler still expects four pairs. Only diagonal
        # entries 00 and 11 can be reached when both endpoint IDs are tied.
        return grid[[0,0,1,1]] if self.locked else grid
