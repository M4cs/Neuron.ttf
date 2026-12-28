"""Read-only local evidence verification. The strict seal also requires unchanged sibling dependencies."""
from local import *
here=Path(__file__).resolve().parent
assert not RUN
art=read(OUT/'seal.json')
exp=read(OUT/'context'/'manifest.json')
assert filehash(OUT/'seal.json')=='3fa350db7a3d2d3cc5c90b8d2b5a4278426c3f026e264dbc8bfe1791b0485ae1'
assert filehash(OUT/'context'/'manifest.json')=='74bcf5c99550f8035a64c7628f9c6eb0fcc4357d223db1a5f18098d9e7c680a7'
for section,folder in [('scripts',here),('artifacts',OUT),('lens',BASE),('camera',CAM),('photos',SRC)]:
    for name,digest in art[section].items():assert filehash(folder/name)==digest,(section,name)
    print('Verified',section,len(art[section]))
for section,folder in [('sources',here),('files',OUT/'context')]:
    for name,digest in exp[section].items():assert filehash(folder/name)==digest,(section,name)
    print('Verified context',section,len(exp[section]))
differences=[name for name,digest in art['related'].items()if not (here/name).is_file()or filehash(here/name)!=digest]
if differences:print('Shared dependencies changed since baseline capture',*differences,sep='\n')
else:print('Shared dependencies also unchanged')
