"""Launch one bounded CPU verification suite into a fresh local output folder."""
from origin import *
import subprocess
def main():
    parser=options(__doc__)
    parser.add_argument('--draws',type=int,choices=range(2,9),default=2)
    parser.add_argument('--baseline',type=slug,help='Previously completed output folder for an identical-seed comparison.')
    parser.add_argument('--strips',action='store_true',help='Add the exhaustive same-position regional search.')
    parser.add_argument('--routing',action='store_true',help='Enumerate conditional selector support, where tractable.')
    opts=parser.parse_args()
    target=HOME/'origin'/(opts.out or opts.model)
    if target.exists()and any(target.iterdir()):parser.error('Use a fresh --out directory to preserve existing results.')
    folder=Path(__file__).resolve().parent
    def task(name,*extra):
        command=[sys.executable,'-B',name+'.py','--model',opts.model,'--teacher',opts.teacher,'--out',target.name,*extra]
        subprocess.run(command,cwd=folder,check=True)
    task('pilot')
    task('factorial','--draws',str(opts.draws))
    task('nearest')
    task('evidence')
    if opts.routing:task('routing')
    if opts.strips:task('regional')
    if opts.baseline:task('paired','--baseline',opts.baseline)
    subprocess.run(['node','boards.mjs',target.name],cwd=folder,check=True)
    task('verify','--write')
if __name__=='__main__':main()
