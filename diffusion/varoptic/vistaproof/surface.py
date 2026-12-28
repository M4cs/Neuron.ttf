"""External native browser controls. All transient browser state lives alongside receipts."""
from pathlib import Path
import os,time,json,contextlib,base64,io,socket,subprocess,tempfile
from PIL import Image
from websockets.sync.client import connect

@contextlib.contextmanager
def firefox(out,enable=False):
    local=out/'profiles'
    local.mkdir(parents=True,exist_ok=True)
    for env in ('VARPLAIN_PROFILES','TEMP','TMP','TMPDIR'):os.environ[env]=str(local)
    tempfile.tempdir=str(local)
    import engines
    from live import Firefox
    with tempfile.TemporaryDirectory(prefix='demo-',dir=local,ignore_cleanup_errors=True) as scratch:
        profile=Path(scratch)
        downloads=profile/'downloads';downloads.mkdir()
        # Only the WebDriver BiDi control connection is active on loopback.
        prefs={'javascript.enabled':enable,'browser.offline':True,'network.manage-offline-status':False,
            'network.proxy.type':1,'network.proxy.http':'127.0.0.1','network.proxy.http_port':9,
            'network.proxy.ssl':'127.0.0.1','network.proxy.ssl_port':9,'network.proxy.no_proxies_on':'localhost,127.0.0.1',
            'network.trr.mode':5,'network.captive-portal-service.enabled':False,'network.connectivity-service.enabled':False,
            'network.dns.disablePrefetch':True,'network.prefetch-next':False,'network.predictor.enabled':False,
            'network.http.speculative-parallel-limit':0,'network.http.http3.enable':False,
            'browser.shell.checkDefaultBrowser':False,'browser.startup.page':0,'browser.aboutwelcome.enabled':False,
            'browser.startup.homepage_override.mstone':'ignore','browser.newtabpage.enabled':False,
            'app.update.auto':False,'datareporting.healthreport.uploadEnabled':False,'toolkit.telemetry.enabled':False,
            'browser.tabs.warnOnClose':False,'layout.css.devPixelsPerPx':'1.0','browser.cache.disk.enable':False,
            'browser.download.folderList':2,'browser.download.dir':str(downloads),'browser.download.useDownloadDir':True,
            'browser.download.always_ask_before_handling_new_types':False,'browser.download.start_downloads_in_tmp_dir':False,
            'browser.helperApps.neverAsk.saveToDisk':'font/ttf,application/x-font-ttf,application/octet-stream,application/font-sfnt'}
        (profile/'user.js').write_bytes(''.join('user_pref('+json.dumps(k)+','+json.dumps(v)+');\n' for k,v in prefs.items()).encode())
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        with (out/'startup.log').open('wb') as log:
            process=subprocess.Popen([engines.firefox,'-headless','-no-remote','-offline','-profile',str(profile),
                '--remote-debugging-port',str(port),'about:blank'],stdout=log,stderr=subprocess.STDOUT,
                creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            try:
                for _ in range(100):
                    try:
                        conn=connect('ws://127.0.0.1:%d/session'%port,open_timeout=2,proxy=None,max_size=64000000)
                        break
                    except (OSError,TimeoutError):
                        assert process.poll() is None,process.returncode
                        time.sleep(.2)
                else:raise RuntimeError('Firefox startup failed')
                with conn:
                    page=engines.Page(conn)
                    try:yield Firefox(page),downloads
                    finally:
                        try:page.call('browser.close')
                        except Exception:pass
            finally:
                try:process.wait(7)
                except subprocess.TimeoutExpired:process.terminate();process.wait(10)
                # Firefox helpers may still have open SQLite mappings briefly on Windows.
                time.sleep(2)


