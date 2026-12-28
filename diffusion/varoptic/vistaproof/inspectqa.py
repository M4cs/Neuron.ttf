"""Offline Firefox layout stress-test for expanded gallery controls and large seeds."""
import time,sys
from editor import OfflineEditor,wait_for
from vista import save
import surface

def inspect(key):
    e=OfflineEditor(key);e.out=e.out/'details';e.out.mkdir(exist_ok=True)
    observations=[]
    with surface.firefox(e.out,True) as (d,_):
        e.d=d;d.view(1440,1150);d.page.load(e.file.as_uri());d.page.ready()
        wait_for(lambda:e.d.js("document.getElementById('status').textContent")=='Running offline')
        e.fill('a red panda in a forest',4294967294)
        e.click('#inspect > summary')
        wait_for(lambda:d.js("document.getElementById('alternate').value")=='4294967295')
        e.click('#browse')
        for w in (1440,1024,901,851,768,520,506,390,360,320):
            d.view(w,1120);time.sleep(.15)
            d.js("document.getElementById('inspect').scrollIntoView({block:'center',behavior:'instant'})")
            time.sleep(.10)
            layout=e.values("""(()=>{let boxes=['#alternate','#seed','#line','#reload','#apply','#words','#laboratory','.compare','.pair','#words button','#original'];
             const state={viewport:innerWidth,client:document.documentElement.clientWidth,scroll:document.documentElement.scrollWidth,
              values:[document.querySelector('#seed').value,document.querySelector('#alternate').value]};
             state.boxes=boxes.map(selector=>{
                const el=document.querySelector(selector), b=el.getBoundingClientRect(), style=getComputedStyle(el);
                let available=el.clientWidth-parseFloat(style.paddingLeft)-parseFloat(style.paddingRight), required=0;
                if(el.tagName==='INPUT'){
                  const range=document.createElement('span');range.style.cssText='position:fixed;visibility:hidden;white-space:nowrap;';
                  range.style.font=style.font;range.textContent=el.value;document.body.appendChild(range);
                  required=range.getBoundingClientRect().width;range.remove();
                }
                return {selector,left:b.left,right:b.right,w:b.width,h:b.height,required,available,overflow:el.scrollWidth-el.clientWidth};
             });return state})()""")
            assert layout['values']==['4294967294','4294967295']
            observations.append(layout)
            print(w,'horizontal overflow',layout['scroll']-layout['client'],'digit room',[(r['selector'],r['available'],round(r['required'])) for r in layout['boxes'][:2]],flush=True)
            if w in (1440,390,320):e.shot('compare-'+str(w))
        save(e.out/'geometry.json',dict(sha256=e.report['pageSHA256'],viewportChecks=observations))
if __name__=='__main__':inspect(sys.argv[1])

