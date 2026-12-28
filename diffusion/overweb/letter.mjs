/* Native, script-free fixed-noise control. One changed character per line. */
export function contactSheet({title,editor,proof,opening,source,fonts,icon,brand,css,escape}){
 const alphabet='ABCDEFGHIJKU'
 const common=source.slice(source.indexOf('|')+2)
 const figures=Array.from(alphabet,(letter,i)=>{
   const text=opening+'|'+letter+common
   const name='Pose '+(i<10?i:0)+' · Backdrop '+(i<10?'A':i===10?'B':'C')
   return '<figure><div class="stage"><pre spellcheck="false" translate="no" dir="ltr" tabindex="0" aria-label="'+name+'">'+escape(text)+'</pre></div>'+
     '<figcaption><b>'+letter+'</b> '+name+'</figcaption></figure>'
 }).join('')
 const steps=Array.from({length:9},(_,n)=>'<label><input type="radio" name="step" aria-label="Step '+n+'" id="s'+n+'"'+(n===8?' checked':'')+'>'+n+'</label>').join('')
 const play=Array.from({length:9},(_,n)=>'body:has(#s'+n+':checked){--pass:'+n+'}').join('\n')
 return '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'+
 '<meta http-equiv="Content-Security-Policy" content="default-src &apos;none&apos;; font-src &apos;self&apos; data:; style-src &apos;unsafe-inline&apos;; img-src data:; script-src &apos;none&apos;; base-uri &apos;none&apos;">'+
 '<title>'+title+'</title><link rel="icon" href="'+icon+'"><style>'+fonts+'\n'+css+'\n'+play+'</style></head>'+
 '<body><header><div class="logo">'+brand+' Glyph Arcade</div><nav><a href="'+proof+'">Edit the text</a><a class="dark" href="'+editor+'">Open lab ↗</a></nav></header>'+
 '<main><div class="lead"><h1>One letter<em>.</em> Twelve scenes<em>.</em></h1><span>Neuron.ttf / Overland</span></div>'+
 '<p class="subtitle">The caption and all 3,072 random characters stay fixed. Only the letter after the bar changes.</p>'+
 '<div class="controls"><p>'+escape(opening)+'<b>|</b><strong>A</strong>'+common.slice(0,3)+'…</p>'+
 '<div class="settings"><div class="steps" role="radiogroup" aria-label="PLAY axis">'+steps+'</div><label id="switch"><input type="checkbox" id="raw"><span>Text</span><span>Image</span></label></div></div>'+
 '<section aria-label="Twelve live font runs">'+figures+'</section>'+
 '<footer><p><strong>A through J</strong> change the character and pose. <strong>A, K and U</strong> keep pose 0 and change the backdrop. Choose <strong>Text</strong> to read each line.</p>'+
 '<p>Every panel uses the same 192 × 128 color font. CSS changes its <code>PLAY</code> axis. This page contains no scripts or scene images.</p></footer>'+
 '</main></body></html>'
}
