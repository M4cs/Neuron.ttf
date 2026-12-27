"""Verify the already-built local TrueType editions. No network access."""
from pathlib import Path
import os, sys, subprocess, argparse, hashlib, json
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
def run(*parts):
    print('>',*map(str,parts),flush=True)
    subprocess.run(parts,check=True,env=dict(os.environ,PYTHONUTF8='1',PYTHONIOENCODING='utf-8',
        MKL_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1'))
def python(*args):run(sys.executable,'-u',*args)
def main():
    if not __debug__:raise RuntimeError('Run verification with assertions enabled.')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--model',choices=['xl','hd','max'])
    p.add_argument('--level',choices=['quick','standard','all'],default='standard')
    p.add_argument('--posterior',action='store_true',help='Recover and run all learned distributions directly from the embedded weights')
    p.add_argument('--language',action='store_true',help='Check every alias and editor readout against the compiled grammar')
    p.add_argument('--browser',action='store_true',help='Use a local Chrome installation with network access blocked')
    p.add_argument('--release',action='store_true',help='Also compare with the stored SHA-256 digests')
    a=p.parse_args()
    run('node','diffusion/engine/kernels.mjs')
    os.environ["LAB_OUT"]="editions"
    if not a.model:python("diffusion/engine/parity.py")
    for name in ([a.model] if a.model else ['xl','hd','max']):
        folder=Path('diffusion')/name/'out'
        if a.release:
            expected=json.loads(Path('results/fonts.json').read_bytes())[name]
            assert hashlib.sha256((folder/'Neuron.ttf').read_bytes()).hexdigest()==expected['sha256']
        os.environ['NEURON_MODEL']=str(folder.resolve())
        python('diffusion/multiscale/audit.py',name,*(['--posterior'] if a.posterior else []))
        python('diffusion/engine/checks.py',a.level)
        python('diffusion/engine/stripcheck.py','a bird dreaming of a blue toad driving a red car')
        if a.language:
            python('diffusion/lab/parser-check.py',name,'--all')
            python('diffusion/lab/parser-check.py',name,'--actions')
        if a.browser:
            python('diffusion/lab/verify.py',name,'--full','--downloads')
    if a.browser and not a.model:
        kinds=['offline']
        if (Path('diffusion/lab/editions/site/ultra/index.html')).is_file():kinds.append('site')
        python('diffusion/lab/switch-check.py',*kinds)
if __name__=='__main__':main()
