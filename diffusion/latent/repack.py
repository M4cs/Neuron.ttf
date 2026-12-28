"""Prepare a separate inference-equivalent copy to compare GSUB encodings."""
from detail import *
import shutil
def repack(source,name):
    src=OUT/source;dest=OUT/name
    dest.mkdir(exist_ok=True)
    assert not (dest/'freeze.json').exists()
    for item in ['actors.u16','worlds.u16','fusion.u16','route.u16','factors.npz','field-change.json','prior.json','decoder.u8','codec.json','fit.json','weights.npz','training.npz','sampler.json','transition.u16','independent.u16','export-check.json']:
        if not (src/item).is_file():continue
        if (dest/item).is_file():assert digest(src/item)==digest(dest/item),item
        else:shutil.copyfile(src/item,dest/item)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source');p.add_argument('name')
    a=p.parse_args()
    repack(a.source,a.name)
