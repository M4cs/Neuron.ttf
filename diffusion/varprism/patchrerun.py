"""Rebuild a named fresh proof on E, leaving the sealed audit untouched."""
from pathlib import Path
import sys,os,subprocess
import patchbase
def main():
    name=patchbase.label(sys.argv[1])
    path=patchbase.PATCH/'runs'/name
    path.mkdir(parents=True,exist_ok=False)
    patchbase.PATCH=path
    import patchcal,patchscore,patchscale,patchdetail,patchpanels,patchfaces,patchverify
    patchbase.exact_run()
    patchcal.run()
    patchscore.run()
    patchscale.runzoom()
    patchdetail.detail()
    patchpanels.build()
    patchfaces.build()
    for extra in [[],['--faces']]:
        subprocess.run(['node',str(patchbase.HERE/'patchboards.mjs'),*extra],check=True,env=dict(os.environ,NEURON_PATCH_RUN=name))
    patchverify.main()
if __name__=='__main__':main()
