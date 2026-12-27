"""Run the isolated Blood benchmark and compare each byte with independent references."""
from pathlib import Path
from statistics import median
from random import Random
import hashlib,json,platform,re,struct,subprocess

BASE=Path(__file__).resolve().parent
EXE=BASE/'lower.exe'
ROWS,D,K,G=4096,1904,256,3
S=D//8
def sha(data):return hashlib.sha256(data).hexdigest()
def bench(folder):
    folder=folder.resolve()
    assert folder.is_relative_to(BASE)
    data=(folder/'input.bin').read_bytes()
    expected=(folder/'expected.bin').read_bytes()
    assert len(data)==ROWS*S+D*K+K*2
    assert len(expected)==G*ROWS*K
    run=subprocess.run([str(EXE)],cwd=folder,text=True,capture_output=True,check=True)
    timings=re.findall(r'^trial ([123]) plain_ns ([0-9]+) simd_ns ([0-9]+)$',run.stdout,re.M)
    assert len(timings)==3,run.stdout
    actual=(folder/'actual.bin').read_bytes()
    if actual!=expected:
        diff=next((i for i,(a,b) in enumerate(zip(actual,expected)) if a!=b),min(len(actual),len(expected)))
        raise AssertionError((folder,diff,actual[diff:diff+3],expected[diff:diff+3]))
    direct=[int(p) for _,p,_ in timings]
    simd=[int(v) for _,_,v in timings]
    print(folder.name,'exact bytes',len(actual),'SHA-256',sha(actual))
    print('Direct ms', [x/1e6 for x in direct], 'median',median(direct)/1e6)
    print('SIMD ms  ', [x/1e6 for x in simd], 'median',median(simd)/1e6,flush=True)
    return dict(input_sha256=sha(data),output_sha256=sha(actual),output_bytes=len(actual),
                direct_ns=direct,simd_ns=simd,direct_median_ns=median(direct),simd_median_ns=median(simd))

def synthetic(kind):
    # Full-size binaries using sixteen patterns make an independent pure-
    # Python reference inexpensive. The last-row load spans two kernel bytes.
    rng=Random(943139)
    patterns=[bytes([n])*S for n in [0,255,1,128,85,170]]
    for t in (0,1,2):
        patterns.append(sum(1<<d for d in range(t,D,3)).to_bytes(S,'little'))
    boundaries=[0,1,2,7,8,62,63,64,65,638,639,640,641,1278,1279,1280,1281,D-2,D-1]
    patterns.append(sum(1<<d for d in boundaries).to_bytes(S,'little'))
    patterns.append((1<<(D-1)).to_bytes(S,'little'))
    while len(patterns)<16:patterns.append(rng.randbytes(S))
    small=[-5,5,0,4,-4,-1,1]
    wide=[-128,127,-127,126,0,-5,5]
    taps=wide if kind=='wide' else small
    bias=[[-32768,32767,0,-17,17,-124,124,1][k%8] for k in range(K)]
    matrix=[[taps[(k if k<2 else rng.randrange(len(taps)))] for k in range(K)] for _ in range(D)]
    if kind=='outlier':matrix[-1][-1]=-128
    bits=b''.join(patterns)*(ROWS//len(patterns))
    packed=bytes(v&255 for row in matrix for v in row)
    data=bits+packed+struct.pack('<256h',*bias)
    expected=bytearray()
    for group in range(G):
        chunk=bytearray()
        for pattern in patterns:
            selected=[matrix[d] for d in range(group,D,G) if pattern[d//8] & (1 << (d%8))]
            total=[(b+17 if group==0 else 0) for b in bias]
            for weights in selected:
                total=[x+y for x,y in zip(total,weights)]
            chunk.extend(value%124 for value in total)
        expected.extend(chunk*(ROWS//len(patterns)))
    root=BASE/'check'/kind
    root.mkdir(parents=True,exist_ok=True)
    (root/'input.bin').write_bytes(data)
    (root/'expected.bin').write_bytes(expected)
    return root

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Please enable assertions')
    report=dict(system=platform.system(),architecture=platform.machine(),rows=ROWS,features=D,
                taps=K,groups=G,warmup=1,trials=3,clock='std.perf.now_ns',compiler='Blood 0.0.25',
                mode='release --opt 3, BLOOD_CPU=native',source_sha256=sha((BASE/'bench/main.blood').read_bytes()))
    report['dataset']=bench(BASE)
    for name in ('narrow','wide','outlier'):
        report[name]=bench(synthetic(name))
    (BASE/'report.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8',newline='\n')
