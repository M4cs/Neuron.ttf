"""Independent numerical check for the fit.mjs inverse maps."""

import numpy as np


def coordinates(fit, layout_index, branch, labels, W, H):
    """Evaluate camera-space donor coordinates before learned projection."""
    pos = np.arange(W * H)
    current = fit["fitting"][layout_index][branch]
    roles = fit["roles"]

    def project(frame):
        if "split" in frame:
            a, b = frame["split"]
            return np.where(pos % W < W // 2, project(a), project(b))
        box = frame["box"]
        if box is None:
            return np.zeros(W * H, dtype=int)
        if isinstance(box[0], list):
            return project({"split": [dict(box=k, ops=frame["ops"]) for k in box]})
        cx, cy, scale, flip = box
        controls = []
        for role, slot in frame["ops"]:
            descriptor = roles[role]
            index = descriptor["index"][labels[slot]]
            controls.append(descriptor["preset"][index])

        def axis(axis, n, i, center, orientation):
            z = orientation * ((i + 0.5) * 1000 - n * center) / scale
            if not controls:
                return np.floor(n / 2 + z).astype(int)
            q = 4 * n
            quant = lambda a: np.clip(np.floor((a + 1) * q + 0.5), 0, 3 * q) / q - 1
            u = quant(0.5 + z / n)
            for control in controls:
                u = quant(control[axis] + (u - control[2 + axis]) / control[4])
            return np.floor(u * n + 1e-7).astype(int)

        source=[pos % W,pos // W]
        if 'viewport' in frame:
            size=frame['viewport'][2]
            for j,n in enumerate((W,H)):
                p=(n*size+(source[j]*2+1)*1000-2*frame['viewport'][j]*n)//(2*size)
                source[j]=np.where((p>=0)&(p<n),p,-100*n)
        x = axis(0, W, source[0], cx, flip)
        y = axis(1, H, source[1], cy, 1)
        if 'viewport' in frame:
            x=np.where(source[0]<0,-1,x)
            y=np.where(source[1]<0,-1,y)
        angle = frame.get('angle', 0)
        if angle:
            rad = angle * np.pi / 180
            cs = int(np.floor(np.cos(rad)*10000+.5))
            sn = int(np.floor(np.sin(rad)*10000+.5))
            valid = (x>=0)&(x<W)&(y>=0)&(y<H)&((x+y)>0)
            dx = 2*x+1-W
            dy = 2*y+1-H
            x = np.where(valid,(cs*dx+sn*dy+W*10000)//20000,0)
            y = np.where(valid,(cs*dy-sn*dx+H*10000)//20000,0)
        name=current.get('motion')
        if name and labels[branch] in fit.get('walkers',[]):
            valid=(x>=0)&(y>=0)&(x<W)&(y<H)
            px,py=x*1000+500,y*1000+500
            u=px-(W*500+H*65)
            d=np.maximum(0,py-H*(530 if name=='nest' else 622))
            if name=='nest':
                py+=d*11//10
            else:
                a,b,la,lb={'step':(34,38,6,6),'stride':(93,108,35,35),'kick':(145,8,70,0),'leap':(156,144,75,68)}[name]
                dx=np.minimum(d*np.where(u<0,a,b)//100,np.abs(u)*87//100)
                px+=np.where(u<0,dx,-dx)
                py+=d*np.where(u<0,la,lb)//100
            x=np.where(valid,px//1000,0)
            y=np.where(valid,py//1000,0)
        return np.where((x >= 0) & (x < W) & (y >= 0) & (y < H), y * W + x, 0)

    return project(current)
