"""Separate offline browser. The isolated profile is temporary and JavaScript disabled."""
from proof import *
import subprocess,tempfile
def snapshot(source,width,height):
    exe=Path(os.getenv('FIREFOX_EXE','C:/Program Files/Mozilla Firefox/firefox.exe'))
    scratch=Path(os.getenv('OPTIC_SCRATCH','E:/Glyphs/Neuron-Research/optic'))
    scratch.mkdir(exist_ok=True,parents=True)
    prefs={'javascript.enabled':False,'browser.shell.checkDefaultBrowser':False,'browser.startup.page':0,
           'browser.aboutwelcome.enabled':False,'browser.newtabpage.enabled':False,'browser.cache.disk.enable':False,
           'datareporting.healthreport.uploadEnabled':False,'toolkit.telemetry.enabled':False,'app.update.auto':False,
           'browser.startup.homepage_override.mstone':'ignore','layout.css.devPixelsPerPx':'1.0',
           'browser.offline':True,'network.manage-offline-status':False,'network.captive-portal-service.enabled':False,
           'network.connectivity-service.enabled':False,'network.dns.disablePrefetch':True,'network.prefetch-next':False}
    with tempfile.TemporaryDirectory(prefix='vqo-',dir=scratch,ignore_cleanup_errors=True) as temp:
        p=Path(temp)
        (p/'user.js').write_bytes('\n'.join('user_pref('+json.dumps(k)+', '+json.dumps(v)+');' for k,v in prefs.items()).encode())
        result=p/'capture.png'
        opts={'creationflags':getattr(subprocess,'CREATE_NO_WINDOW',0)}
        subprocess.run([str(exe),'-headless','-no-remote','-offline','-profile',temp,'--window-size',str(width)+','+str(height),
                        '--screenshot',str(result),source.as_uri()],timeout=60,check=True,**opts)
        release=(exe.parent/'application.ini').read_text(encoding='utf-8').split('\nVersion=',1)[1].splitlines()[0]
        return result.read_bytes(),release
def firefox():
    source=OUT/'proof.html'
    assert sha(source.read_bytes())==read(OUT/'Chrome.json')['html_sha256']
    data,release=snapshot(source,WIDTH,HEIGHT)
    check(data,'Firefox',release)
if __name__=='__main__': firefox()

