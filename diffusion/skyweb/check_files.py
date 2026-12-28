"""Compare all checked-in inputs or fresh build outputs against frozen hashes."""
from pathlib import Path
from hashlib import sha256
import sys
root=Path(__file__).resolve().parent
def check(file,base):
    lines=(root/file).read_text('ascii').splitlines()
    for line in lines:
        digest,name=line.split('  ',1)
        p=(base/name).resolve()
        assert p.is_relative_to(base)
        assert sha256(p.read_bytes()).hexdigest()==digest,p
    print(file,len(lines),'exact matches')
if __name__=='__main__':
    check('SOURCE.sha256',root)
    check('INPUTS.sha256',root.parents[1])
    if '--out' in sys.argv:check('DELIVERY.sha256',root)
