/* Native, script-free fixed-noise control. Eight captions with exactly the same noise. */
export function contactSheet({title,editor,proof,prompts,source,seed,fonts,icon,brand,css,escape}){
 const common=source.slice(source.indexOf('|')+1)
 const figures=prompts.map((caption,i)=>{
   const text=caption+'|'+common
   return '<figure><div class="stage"><pre spellcheck="false" translate="no" dir="ltr" tabindex="0" aria-label="'+escape(caption)+'">'+escape(text)+'</pre></div>'+
     '<figcaption><b>0'+(i+1)+'</b> '+escape(caption)+'</figcaption></figure>'
 }).join('')
 const steps=Array.from({length:9},(_,n)=>'<label><input type="radio" name="step" aria-label="Step '+n+'" id="s'+n+'"'+(n===8?' checked':'')+'>'+n+'</label>').join('')
 const play=Array.from({length:9},(_,n)=>'body:has(#s'+n+':checked){--pass:'+n+'}').join('\n')
 return '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'+
 '<meta http-equiv="Content-Security-Policy" content="default-src &apos;none&apos;; font-src &apos;self&apos; data:; style-src &apos;unsafe-inline&apos;; img-src data:; script-src &apos;none&apos;; base-uri &apos;none&apos;">'+
 '<title>'+title+'</title><link rel="icon" href="'+icon+'"><style>'+fonts+'\n'+css+'\n'+play+'</style></head>'+
 '<body><header><div class="logo">'+brand+' Glyph Arcade</div><nav><a href="'+proof+'">Edit the text</a><a class="dark" href="'+editor+'">Open lab ↗</a></nav></header>'+
 '<main><div class="lead"><h1>Eight scenes<em>.</em> One seed<em>.</em></h1><span>Neuron.ttf / Unified</span></div>'+
 '<p class="subtitle">Only the caption changes. Each scene uses the same 3,073 characters after the bar.</p>'+
 '<div class="controls"><p>Seed '+seed+' · <b>|</b><strong>'+common.slice(0,1)+'</strong>'+common.slice(1,27)+'…</p>'+
 '<div class="settings"><div class="steps" role="radiogroup" aria-label="PLAY axis">'+steps+'</div><label id="switch"><input type="checkbox" id="raw"><span>Text</span><span>Image</span></label></div></div>'+
 '<section aria-label="Eight live font runs">'+figures+'</section>'+
 '<footer><p>Each <strong>character, action and place</strong> combination here was held out of joint training. Earlier specialist models may have seen some of them.</p>'+
 '<p>Every panel uses the same 192 × 128 color font. CSS changes its <code>PLAY</code> axis. Choose <strong>Text</strong> to read the original lines. This page contains no scripts or scene images.</p></footer>'+
 '</main></body></html>'
}
