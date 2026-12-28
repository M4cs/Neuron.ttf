"""Generate a strict private inclusion list and canonical checksums."""
from pathlib import Path
import hashlib,json
HERE=Path(__file__).resolve().parent
RENDER='__init__.py plan.py paint.py ground.py alpine.py coast.py city.py blossom.py atmosphere.py split.json'.split()
ADDITIONAL='README.md .gitignore .gitattributes renderer.txt include.txt checksums.sha256 review.py audit.py clearance.py contrast.py package.py audit-11.json audit-13.json clearance.json contrast.json mountain.png coast.png blossom.png urban.png clearance.png contrast.png'.split()
def read(name):return json.loads((HERE/name).read_bytes())
def hashfile(name):
    item=(HERE/name).read_bytes()
    if not name.endswith('.png'):item=item.decode('utf-8-sig').replace('\r\n','\n').encode()
    return hashlib.sha256(item).hexdigest()
def plain(name,text):(HERE/name).write_bytes((text.rstrip()+'\n').encode())
def run():
    assert read('audit-11.json')['sequence']==read('audit-13.json')['sequence']
    assert hashfile('split.json')==read('audit-11.json')['split']
    assert hashfile('clearance.png')==read('clearance.json')['shots']
    assert read('contrast.json')['summary']['all']['original']['separation']==read('clearance.json')['contrast']['all']['new']
    files=sorted(RENDER+ADDITIONAL)
    plain('include.txt','\n'.join(files));plain('renderer.txt','\n'.join(RENDER))
    plain('checksums.sha256',''.join(f'{hashfile(p)}  {p}\n' for p in files if p!='checksums.sha256'))
    print(len(files),'files',sum((HERE/f).stat().st_size for f in files),'bytes')
if __name__=='__main__':run()
