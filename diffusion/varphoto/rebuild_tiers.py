"""Rebuild the two Harbor projections without altering the archived inputs."""
from pathlib import Path
from hashlib import sha256
import json, os, shutil, subprocess, tempfile

HERE = Path(__file__).resolve().parent
STORE = Path(os.environ.get('NEURON_STORE','E:/Glyphs/Neuron-Research')).resolve()
SRC = STORE/'camera/lumen/harbor'
TIERS = STORE/'layers/harbor'
COMPILER = HERE.parent/'latent/build.mjs'
SEAL = 'd208bc75286848572d53156bed0a225123573eee3aac811947a102fded2a7f5f'
HELPERS = {
    'address.mjs':'521758f76158655a6d4ab56569f71f02dbc734b9f1c01f54902436bb37cd51a8',
    'columns.mjs':'de28a9b2c19f2ca5c853b65ee32c1cd0dc8942eff8738d34e9b5113f5553de15'
}
CREDITS = ['TF-FLOWERS-CREDITS.txt','COMMONS-CREDITS.txt','LICENSE-Metadata.txt']

def digest(path):
    with path.open('rb') as stream:
        h = sha256()
        for part in iter(lambda:stream.read(1 << 20),b''):
            h.update(part)
        return h.hexdigest()

def check(ok, label):
    if not ok:
        raise ValueError(f'Harbor verification failed for {label}')

def verify():
    pin = TIERS/'harbor-proof.json'
    check(digest(pin) == SEAL,pin)
    proof = json.loads(pin.read_bytes())
    for key,h in proof['files'].items():
        check(digest(STORE/key) == h,key)
    # This archive changes only the relative compiler import directory.
    # Check that reversing this spelling gives the original pinned text.
    folder = 'engine' if b'../engine/' in COMPILER.read_bytes() else 'family'
    for group in ['source','dependencies']:
        for key,h in proof[group].items():
            path = HERE.parent/'varprism'/key
            raw = path.read_bytes().replace(b'\r\n',b'\n')
            if key in ('../latent/build.mjs','../latent/photography.mjs') and folder == 'engine':
                check(b'../family/' not in raw,key)
                raw = raw.replace(b'../engine/',b'../family/')
            check(sha256(raw).hexdigest() == h,key)
    for name,h in HELPERS.items():
        helper = HERE.parent/folder/name
        check(sha256(helper.read_bytes().replace(b'\r\n',b'\n').strip()).hexdigest() == h,helper)
    print('Pinned files',len(proof['files']),'compiler imports',folder,flush=True)
    return proof

def rebuild():
    proof = verify()
    home = STORE/'camera/rebuilds'
    home.mkdir(exist_ok=True)
    work = Path(tempfile.mkdtemp(dir=home,prefix='harbor-outer-'))
    model = work/'model'
    model.mkdir()
    def copy(src,dst,name):
        shutil.copyfile(src/name,dst/name)
        check(digest(dst/name) == proof['files'][(src/name).relative_to(STORE).as_posix()],name)
    for name in ['codec.json','prior.json','direction.u16','world.u16','clusters.u16','decoder.u16',
                 'transition.u16','sampler.json',*CREDITS]:
        copy(SRC,model,name)
    receipt = {'seal':SEAL,'compiler':digest(COMPILER)}
    for tier in ['small','large']:
        dst = work/tier
        dst.mkdir()
        for name in ['codec.json','decoder.u16',*CREDITS]:
            copy(TIERS/tier,dst,name)
        args = ['node','--max-old-space-size=8192',str(COMPILER),str(model),str(model),
                '--projection='+str(dst),'--layers','--pair']
        with (dst/'compile.log').open('xb') as out:
            subprocess.run(args,cwd=HERE,stdout=out,stderr=subprocess.STDOUT,check=True)
        outputs = {}
        for name in ['Latent.ttf','Latent.json']:
            expected = proof['files'][f'layers/harbor/{tier}/{name}']
            outputs[name] = digest(dst/name)
            check(outputs[name] == expected,dst/name)
        receipt[tier] = outputs
        print(tier,'font and summary identical',outputs['Latent.ttf'],flush=True)
    (work/'identical.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf8')
    print(work/'identical.json')

if __name__ == '__main__':
    rebuild()
