"""Trainable, label-dependent 8×12 positional fields at each feature scale.
No image input or per-source embedding. Offline adapter only.
"""
from varvista.model import *
class Place(Net):
    def __init__(self,width,classes,attributes=None,gain=1.):
        super().__init__(width,classes,attributes)
        self.gain=float(gain)
        self.cat=classes.index('cat');self.dog=classes.index('dog')
        self.blocks=('stem','d1','d2','a2','u1','u2')
        self.geometry=nn.ParameterDict()
        for name,d in zip(self.blocks,(width,width*2,width*3,width*3,width*2,width)):
            self.geometry[name]=nn.Parameter(torch.zeros(3,d,8,12))
            getattr(self,name).register_forward_hook(self.add_position)
    def add_position(self,layer,inputs,out):
        k=next(k for k in self.blocks if getattr(self,k) is layer)
        field=self.geometry[k]
        if field.shape[-2:]!=out.shape[-2:]:
            field=F.interpolate(field,size=out.shape[-2:],mode='bilinear',align_corners=False)
        return out+(field*self.gain).to(out.dtype)[self.which].contiguous(memory_format=torch.channels_last)
    def forward(self,x,t,labels,attrs=None):
        self.which=(labels==self.cat).long()+2*(labels==self.dog).long()
        try:return super().forward(x,t,labels,attrs)
        finally:del self.which
def extend(model):
    p=Place(model.width,model.classes,model.attributes).to(device='cuda',memory_format=torch.channels_last)
    diff=p.load_state_dict(model.state_dict(),strict=False)
    assert sorted(diff.missing_keys)==sorted('geometry.'+k for k in p.blocks) and not diff.unexpected_keys
    y=['cat','dog'];s=[21967,394]
    assert np.array_equal(draw(p,y,s,steps=4),draw(model,y,s,steps=4))
    return p
def read_net(path):
    record=torch.load(path,map_location='cpu',weights_only=True)
    cls=Place if 'geometry.stem' in record['ema'] else Net
    net=cls(record['width'],record['classes'],record.get('attributes'))
    net.load_state_dict(record['ema'])
    return net.to('cuda',memory_format=torch.channels_last).eval().requires_grad_(False)
