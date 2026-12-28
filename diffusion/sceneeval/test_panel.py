"""End-to-end contract check on six approved calibration renders and a failed parse."""
from panel import *
from tempfile import TemporaryDirectory

def exercise():
    with TemporaryDirectory(dir=ROOT) as td:
        paths=[]
        for s in (1,2):
            d=Path(td)/str(s);d.mkdir();paths.append(d)
            chosen=[0,1,2,3,4,5]
            pix=arrays(s,'calibration')[1][0][chosen]
            pix.tofile(d/'scenes.u8')
            rr=[records('calibration')[j] for j in chosen]
            with (d/'rows.jsonl').open('w',encoding='utf8') as f:
                for i,r in enumerate(rr):
                    source={k:r[k] for k in ['id','prompt',*FIELDS]}
                    f.write(json.dumps(dict(source,tape=i,parsed=i!=2))+'\n')
        # Exercise the same writer in an isolated temporary subdirectory.
        import panel as run
        root=run.ROOT
        class TestRoot:
            def __truediv__(self,key):
                return Path(td)/key if key=='panels' else root/key
            def glob(self,key):return root.glob(key)
        try:
            run.ROOT=TestRoot()
            report=run.evaluate(*paths,'fixture')
            assert report['n']==6 and report['valid']==5 and len(report['failed'])==1
            assert report['groups'][1]['all']['n']==5 and report['groups'][2]['all']['n']==5
            assert report['change']['all']['actor']['n']==5
            assert report['groups'][2]['all']['controlled_physical']==1
        finally:run.ROOT=root
    print('Contract check passed')
if __name__=='__main__':exercise()
