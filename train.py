"""Retrain in an isolated directory, preserving the release checkpoints.

Run from the repository root. Use --from-base to reuse the initial
8-step model and repeat only expansion, refinement and the 16-step fit.
"""
from pathlib import Path
import argparse, os, shutil, subprocess, sys, json, hashlib
ROOT=Path(__file__).resolve().parent

def stage(root):
    # A fixed list avoids copying screenshots, local experiments, large
    # training arrays or another output run. The work tree must be new.
    root.mkdir(parents=True,exist_ok=False)
    for name in ('build.mjs','diffusion/type.mjs','diffusion/checkpoint.mjs'):
        dest=root/name;dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(ROOT/name,dest)
    for k in ('glyph','diffusion/atlas','diffusion/engine','diffusion/prism',
              'diffusion/ultra','diffusion/expand','diffusion/scenic','diffusion/vista'):
        shutil.copytree(ROOT/k,root/k,ignore=shutil.ignore_patterns(
            '*.ttf','*.woff*','*.npy','*.log','*.png','*.gz*','Parser.json','Neuron.json',
            'check','__pycache__','node_modules','tests','artifacts'))


def main():
    if not __debug__:raise RuntimeError('Use Python with assertions enabled.')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('model',choices=['xl','hd'])
    parser.add_argument('directory',type=Path,help='A new folder for the isolated run')
    parser.add_argument('--from-base',action='store_true')
    parser.add_argument('--prepare',action='store_true',help='Stage the inputs and print the commands')
    args=parser.parse_args()
    base,shapes,restarts,threads=('prism','shapes',5,3) if args.model=='xl' else ('ultra','extra84',4,4)
    root=args.directory.resolve()
    if root.exists():raise SystemExit('Choose a fresh destination, or run the individual steps in the existing work tree.')
    for source in ('glyph','atlas','engine','prism','ultra','expand','scenic','vista'):
        if root.is_relative_to(ROOT/'diffusion'/source) or root.is_relative_to(ROOT/'glyph'):
            raise SystemExit('Use a sibling folder or diffusion/runs/<new name>.')
    stage(root)
    def call(*arguments):
        cmd=list(map(str,arguments))
        print('>',subprocess.list2cmdline(cmd),flush=True)
        if not args.prepare:
            subprocess.run(cmd,cwd=root,check=True,env=dict(os.environ,PYTHONUTF8='1',MKL_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1'))
    def run(module,*params):call(sys.executable,'-u','diffusion/'+module+'.py',*params)
    def eng(key,*params):run('engine/'+key,*params)
    out='diffusion/'+args.model+'/out'
    run(base+'/data')
    if not args.from_base:
        run(base+'/project')
        run(base+'/learn')
    eng('grow','--source','diffusion/'+base+'/out','--corpus','diffusion/expand/out',
        '--destination','expanded','--shapes',shapes,'--restarts',restarts)
    eng('scenes','expanded')
    eng('poses','expanded','poses')
    eng('scenes','poses','--supplement')
    eng('prepare','poses')
    eng('tape','poses','2')
    eng('refine','poses','refined','--bits',3)
    eng('finetune',base,'fit','--threads',threads)
    eng('sweep',base,'fit','--fit','fit','--temps','anneal')
    eng('choose','refined','fit','anneal',out)
    call('node','build.mjs',args.model,'--fonts-only')
    eng('audit',args.model,'--posterior')
    if not args.prepare:
        digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
        files=['spec.json','learned.bin','bias.i16','matrix.i8','noise.txt','language.json','inks.json','reverse.u8','weights.npz']
        hashes={file:digest(root/out/file) for file in files}
        different=[f for f in files if hashes[f]!=digest(ROOT/out/f)]
        (root/'run.json').write_text(json.dumps(dict(sha256=hashes,changed=different),indent=2)+'\n',encoding='utf8')
        print('Differences versus stored checkpoint',different)
        print('Trained font',root/out/'Neuron.ttf')
if __name__=='__main__':main()
