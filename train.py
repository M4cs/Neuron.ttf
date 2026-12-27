"""Train an XL, Ultra or Max checkpoint in a new directory."""
from pathlib import Path
import sys, os, subprocess, argparse

ROOT = Path(__file__).resolve().parent
SIZES = {'xl': (12, 960), 'hd': (16, 1536), 'max': (24, 2560)}

def main():
    if not __debug__:
        raise RuntimeError('Keep Python assertions enabled.')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('model', choices=SIZES)
    p.add_argument('directory', type=Path, help='New training run directory')
    p.add_argument('--device', choices=['cpu', 'cuda'], help='Default is CUDA if available')
    p.add_argument('--prepare', action='store_true', help='Print the commands without running them')
    p.add_argument('--measure', action='store_true', help='Evaluate all sampler variants on the saved validation split')
    args = p.parse_args()
    run = args.directory.resolve()
    if run.exists():
        raise SystemExit('Choose an unused directory. To resume, run individual commands.')
    folder = run / 'out'
    block, width = SIZES[args.model]
    device = ['--device', args.device] if args.device else []
    env = dict(os.environ, PYTHONUTF8='1', PYTHONIOENCODING='utf-8', MKL_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1')
    env.pop('NEURON_MODEL', None)
    def call(*parts):
        cmd = list(map(str, parts))
        print('>', subprocess.list2cmdline(cmd), flush=True)
        if not args.prepare:
            subprocess.run(cmd, cwd=ROOT, check=True, env=env)
    def python(name, *args):
        call(sys.executable, '-u', 'diffusion/multiscale/' + name + '.py', *args)
    if not args.prepare:
        run.mkdir(parents=True, exist_ok=False)
    python('observations', 'all', '--dir', folder, '--block', block)
    python('fit', '--dir', folder, '--width', width, *device)
    python('score', 'train', '--dir', folder, *device)
    python('score', 'export', '--dir', folder, '--device', 'cpu', *(['--sweep'] if args.measure else []))
    for mode in ('--parser', '--replay'):
        call('node', '--max-old-space-size=5500', 'diffusion/engine/build.mjs', '--dir=' + folder.as_posix() + '/', mode)
    python('audit', folder, '--posterior')
    env['NEURON_MODEL'] = str(folder)
    call(sys.executable, '-u', 'diffusion/engine/checks.py', 'quick')
    if args.measure:
        python('measure', folder, run / 'sweep', 96)

if __name__ == '__main__':
    main()
