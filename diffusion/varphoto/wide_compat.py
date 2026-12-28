"""Enable Diffusers' own older-PyTorch path only for the isolated 0.37.1 wheel.
PyTorch 2.4 cannot parse the package's optional FlashAttention 3 annotations.
The ordinary SDPA implementation is used. No global package is edited.
"""
import os,hashlib,sys
from pathlib import Path
UNMODIFIED='3b1eff82f86071dee40714fdce50cae426ff8ef0a53cc6dba49a156e925d165a'
def configure():
    import torch
    if not torch.__version__.startswith('2.4.'):return
    lib=Path(os.environ['NEURON_STORE'])/'broad'/'libraries'
    assert lib.resolve()==lib and lib.drive.upper()!='C:'
    path=lib/'diffusers/models/attention_dispatch.py'
    assert path.resolve()==path
    data=path.read_bytes()
    old=b'if torch.__version__ >= "2.4.0":\n    _custom_op = torch.library.custom_op'
    new=old.replace(b'2.4.0',b'2.5.0')
    orig=b'            enable_gqa=enable_gqa,\n        )\n        out = out.permute(0, 2, 1, 3)'
    compat=orig.replace(b'enable_gqa=enable_gqa',b'**({"enable_gqa":True} if enable_gqa else {})')
    raw=data.replace(new,old).replace(compat,orig)
    assert hashlib.sha256(raw).hexdigest()==UNMODIFIED and raw.count(old)==1
    assert orig in raw
    replacement=raw.replace(old,new).replace(orig,compat)
    if data!=replacement:path.write_bytes(replacement)
    print('Diffusers 0.37.1 on torch 2.4 uses the SDPA fallback')
if __name__=='__main__':configure()
