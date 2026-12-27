"""Use a pinned, portable compiler and keep its state inside this directory."""
from pathlib import Path
import argparse, hashlib, os, platform, shutil, subprocess, sys, zipfile

BASE=Path(__file__).resolve().parent
ARCHIVE=BASE/'blood-0.0.25-windows-x86_64.zip'
RELEASE='https://github.com/anomalyco/blood/releases/download/v0.0.25/'+ARCHIVE.name
ZIP_SHA='5a1b0c39c73243f5371d05e60f9f9880255f1d8e3b5069a86c4c77f4bf81b914'
EXE_SHA='14ed48d623421642edd0cbd16265f00714286f0c1ad4c347a70a129a9a9b8973'
TOOLS=BASE/'tools'
EXE=TOOLS/'bin'/'blood.exe'

def verify_file(file,expected):
    with file.open('rb') as stream:
        digest=hashlib.file_digest(stream,'sha256').hexdigest()
    if digest!=expected:raise RuntimeError(f'Unexpected digest for {file.name}')

def compiler():
    if not ARCHIVE.is_file():raise SystemExit('Place the official release ZIP beside run.py\n'+RELEASE)
    verify_file(ARCHIVE,ZIP_SHA)
    with zipfile.ZipFile(ARCHIVE) as z:
        for entry in z.infolist():
            path=TOOLS/entry.filename
            if not path.resolve().is_relative_to(TOOLS.resolve()) or ':' in entry.filename or ((entry.external_attr>>16)&0o170000)==0o120000:
                raise ValueError('Unexpected entry in compiler archive')
            if not path.exists():z.extract(entry,TOOLS)
            if not entry.is_dir():
                with z.open(entry) as stream:
                    verify_file(path,hashlib.file_digest(stream,'sha256').hexdigest())
    verify_file(EXE,EXE_SHA)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build-only',action='store_true',help='Build and test the compiler kernel without running the benchmark')
    args=parser.parse_args()
    if platform.system()!='Windows' or platform.machine().lower() not in ('amd64','x86_64'):
        raise SystemExit('This toolchain targets Windows on x86-64')
    clang=shutil.which('clang.exe')
    if not clang or not shutil.which('lld-link.exe'):
        raise SystemExit('This trial needs Clang and lld-link in the current shell')
    compiler()
    for folder in ('cache','temp','home'):(BASE/folder).mkdir(exist_ok=True)
    env=dict(os.environ,BLOOD_STD_STORE=str(TOOLS/'share/blood/std-store'),
        BLOOD_CC=clang,BLOOD_CACHE_DIR=str(BASE/'cache'),BLOOD_HOME=str(BASE/'home'),
        TEMP=str(BASE/'temp'),TMP=str(BASE/'temp'),BLOOD_CPU='native',
        BLOOD_OBJ_CACHE='0',BLOOD_CACHE_MAX_GB='off')
    def execute(*cmd):
        subprocess.run(cmd,cwd=BASE/'bench',env=env,check=True)
    execute(EXE,'--version')
    execute(clang,'--version')
    execute(EXE,'check')
    execute(EXE,'test')
    execute(EXE,'lint')
    execute(EXE,'build','--release','--opt','3','-o',str(BASE/'lower.exe'))
    if not args.build_only:execute(sys.executable,'-I','-B',str(BASE/'verify.py'))
if __name__=='__main__':main()
