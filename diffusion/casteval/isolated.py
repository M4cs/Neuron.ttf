"""Evaluate a compatible sibling without overwriting any existing run.
Usage: python isolated.py wide evaluate  (or review, snapshot).
"""
import os,re,sys,shutil,runpy
import data
def main():
    label,action=sys.argv[1:]
    assert re.fullmatch('(?:cast|wide)[-0-9a-z]*',label)
    assert action in ('evaluate','review','snapshot')
    os.environ['CAST_MODEL']=label
    source=data.ROOT
    folder=source/('.run-'+label)
    folder.mkdir(exist_ok=True)
    for pattern in ['protocol.json','probe-*-*.pt','run-*-*.json','world-?.npz','fault-*-*.pt','fault-*-*.json']:
        for path in source.glob(pattern):
            dest=folder/path.name
            if not dest.exists():shutil.copyfile(path,dest)
            assert data.digest(dest)==data.digest(path)
    data.ROOT=folder
    target=source/(action+'.py')
    sys.argv=[str(target)]
    runpy.run_path(str(target),run_name='__main__')
    if action=='review':
        sys.argv.append('-1')
        runpy.run_path(str(target),run_name='__main__')
if __name__=='__main__':main()
