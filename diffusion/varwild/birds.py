"""One supplemental bird stratum after excluding museum objects."""
from gather import *
def focus():
    prev={i for _,i,k in load(ROOT/'runs/batch1/progress.jsonl')}
    chosen=[]
    for r in plan('commons')['bird']:
        s=r['caption'].lower()
        if r['record'] in prev:continue
        if re.search(r'\b(pinned|brooch|charm|flock|ornament|specimen|attached|tag|label|dead|ruler|grid|graph paper|museum|surface|measurements|stuffed|board|table|display case|tray|identification|cardboard|sheet of paper|black background|background is white|wood carving|flag|painting|map|carpet|jewellery|wall|plate|postage|pendant|artistic|sculpted|illustration|badge|mural|coin|two birds|three birds)\b',s):continue
        if not re.search(r'\b(branch|perched on a tree|in a tree|perched on top of a tree|flying|flight|feeder|swimming on|natural habitat|clear blue sky|perched atop a tree|fence post|perched on a rock|perched on a log|lush|standing in the water)\b',s):continue
        chosen.append(r)
    print('Unfetched outdoor-bird inventory',len(chosen),flush=True)
    (ROOT/'outdoors.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in chosen),'utf8',newline='\n')
def join():
    out=ROOT/'runs/field';out.mkdir(exist_ok=True)
    files=[(ROOT/'runs'/k/'progress.jsonl').read_bytes() for k in ('batch1','outdoors')]
    (out/'progress.jsonl').write_bytes(b''.join(files))
if __name__=='__main__':(join if '--join' in sys.argv else focus)()
