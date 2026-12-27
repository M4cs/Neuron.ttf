// This function is serialized into the editor for portable proof exports.
// The page it returns contains no scripts, only text, CSS and a font.
export function proof(cfg, url, words, noise, mode = 'stepped', at = cfg.steps, pace = 'quick') {
  const { alphabet, w, h, steps, symbols, title, channels = 1 } = cfg
  if (noise.length !== w * h * channels || [...noise].some((mark) => !alphabet.includes(mark)))
    throw Error('Wrong noise alphabet or length')
  const esc = (s) =>
    String(s)
      .replaceAll('&', '&amp;')
      .replaceAll('<', '&lt;')
      .replaceAll('>', '&gt;')
      .replaceAll('"', '&quot;')
  const fast = cfg.quick
  const length = Math.max(1.2, (w * h) / 4900)
  const fullDuration = ((steps + 2) * length).toFixed(2)
  const fastDuration = ((fast.length + 1) * length).toFixed(2)
  const frames = fast
    .map(
      (n, i) => ((100 * i) / (fast.length + 1)).toFixed(4) + '%{font-variation-settings:"PLAY" ' + n + '}',
    )
    .join('')
  const ticks = Array.from({ length: steps + 1 }, (_, k) => k)
  const options = (group, pairs, current) =>
    pairs
      .map(
        ([key, name]) =>
          `<label><input type="radio" id="${key}" name="${group}"${key === current ? ' checked' : ''}><b>${name}</b></label>`,
      )
      .join('')
  const frameRules = ticks
    .map(
      (k) => `body:has(#step${k}:checked){--step:${k}}
body:has(#step${k}:checked) #jump${k}{display:contents}`,
    )
    .join('\n')
  const arrows = ticks
    .map(
      (k) =>
        `<span class="jump" id="jump${k}">${k === 0 ? '<span aria-disabled="true">←</span>' : `<label for="step${k - 1}" title="Previous step">←</label>`}<strong>${k === 0 ? 'Starting noise' : k === steps ? 'Final image' : 'Step ' + k + ' of ' + steps}</strong>${k === steps ? '<span aria-disabled="true">→</span>' : `<label for="step${k + 1}" title="Next step">→</label>`}</span>`,
    )
    .join('')
  return `<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; font-src 'self' data:; style-src 'unsafe-inline'; script-src 'none'; base-uri 'none'; form-action 'none'">
<title>${esc(title)} · Script-free player</title>
<style>
@font-face{font-family:Neuron;src:url("${esc(url)}") format("${url.endsWith('.woff2') ? 'woff2' : 'truetype'}");font-display:block}
:root{--paper:#f7f5ee;--ink:#191a1b;--warm:#ff5829;--blue:#14172b;--edge:#d6d4cb;--w:min(94vw,${((w / h) * 68).toFixed(4)}svh,${w * 12}px);--h:calc(var(--w)*${h}/${w})}
*{box-sizing:border-box}
body{width:var(--w);margin:clamp(12px,3svh,30px) auto;padding-bottom:24px;background:var(--paper);color:var(--ink);font:15px/1.48 system-ui,sans-serif}
header,nav,.row,.status,.modes,section{display:flex;gap:10px;align-items:center;justify-content:space-between}
header{margin-bottom:16px}h1{margin:0;font-size:clamp(27px,5vw,46px);letter-spacing:-.06em;line-height:1}em{color:#e1431b;font-style:normal}
.status{font:600 11px/1.35 monospace;letter-spacing:.09em;text-transform:uppercase}
.status:before{content:'';background:#ec4b1f;width:8px;height:8px}
main{container-type:inline-size;border-radius:12px;overflow:hidden;box-shadow:0 2px 0 #1a1a190f}
nav{flex-wrap:wrap;background:var(--blue);color:var(--paper);padding:9px 12px}
nav small{font:12px/1.2 monospace;color:#c5ccdc}
fieldset{padding:0;margin:0;border:none;min-inline-size:0}
label{display:flex;align-items:center;justify-content:center;cursor:pointer;position:relative;gap:6px;user-select:none}
input{appearance:none;position:absolute;inset:0;width:100%;height:100%;padding:0;margin:0;cursor:pointer;opacity:0}
label b{font:600 13px/1.2 system-ui;display:grid;align-items:center;justify-content:center;border-radius:6px;min-height:34px;padding:0 clamp(8px,1.5vw,13px)}
input:checked+b{background:var(--paper);color:var(--ink)}label:hover b{box-shadow:inset 0 0 0 1px #8a8a8b}
input:focus-visible+b,#words:focus-visible,#noise:focus-visible{outline:2px solid var(--warm);outline-offset:1px}
.row,.modes{gap:2px}
pre{width:var(--w);height:var(--h);margin:0;overflow:hidden;white-space:pre;font:var(--h)/1 Neuron;letter-spacing:0;font-kerning:normal;font-feature-settings:"rlig" 1,"kern" 1;font-variation-settings:"PLAY" var(--step,${steps});color:white;background:#10132b;user-select:none}
#stage{width:var(--w);height:var(--h);overflow:hidden;position:relative;background:var(--blue)}
body:has(#image:checked) pre{--cell:12px;width:calc(${w} * var(--cell));height:calc(${h} * var(--cell));font-size:calc(${h} * var(--cell));transform-origin:0 0;transform:scale(tan(atan2(var(--w),calc(${w} * var(--cell))))) var(--glyph-raster, );will-change:transform}
/* Rasterize the run before downscaling in Firefox to avoid seams. */
@supports (-moz-appearance:none){:root{--glyph-raster:perspective(100000px) rotateX(.01deg)}}
@supports (width:round(up,10px,4px)){body:has(#image:checked) pre{--cell:round(up,calc(var(--w) / ${w}),4px)}}
pre span{caret-color:transparent}
body:not(:has(#image:checked)) pre{padding:5%;display:flex;align-items:safe center;justify-content:center;font:17px/1.6 ui-monospace,monospace;color:#a4ffe0;overflow-wrap:anywhere;white-space:pre-wrap;overflow:auto;user-select:text}
body:not(:has(#image:checked)) pre span{display:none;caret-color:currentColor}
body:has(#edit:checked) #words,body:has(#raw:checked) #noise{display:block;width:100%;border:1px solid #757b99;border-radius:6px;min-height:2em;padding:12px}
body:has(#raw:checked) #noise{font:clamp(9px,1.5vw,14px)/1.13 monospace;letter-spacing:.07em;max-width:calc(${w}ch + ${w} * .07em + 18px);padding:8px;color:#ffdebd;word-break:break-all}
body:has(#text:checked) pre{display:block;overflow-wrap:anywhere;font:clamp(11px,1.52vw,15px)/1.44 monospace;word-break:break-all}
body:has(#text:checked) pre span{display:inline;padding:0;border:none;pointer-events:none;color:#ffdaa8}
body:has(#text:checked) pre #words{color:#b2f4db}
#transport{background:#202438;color:white;padding:12px 14px;flex-wrap:wrap;gap:10px}
#transport .modes{background:#11152b;padding:3px;border-radius:8px}
#transport .modes input:checked+b{background:#fffefa;color:#181828}
#steps{display:flex;flex:1;gap:3px;justify-content:space-between}
#steps label{flex:1}#steps b{flex:1;font-family:monospace;padding:0;min-width:22px}
#steps input:checked+b,#pause+b{background:var(--warm);color:#171312}
#pause+b{min-width:90px}
#slower+b{outline:1px solid #626579}
#slower:checked+b{background:#faf8ec;color:#14172b}
#pause:checked+b:after{content:'Resume'}#pause:not(:checked)+b:after{content:'Pause'}
#realtime-controls{gap:12px;font-size:13px;flex-wrap:wrap}
#realtime-controls .speed b{font-size:12px;padding:0 9px}
#jumps{padding:0 14px 12px;background:#202438;color:white;display:flex;align-items:center;gap:12px;justify-content:space-between}
.jump{display:none}.jump label,.jump span{width:42px;border:1px solid #53596d;border-radius:6px;text-align:center;font:21px/32px system-ui}
.jump label:hover{background:#31374b}.jump span{opacity:.45}.jump strong{font:500 12px/1 monospace}
${frameRules}
body:has(#realtime:checked) #steps,body:has(#realtime:checked) #jumps,body:has(#stepped:checked) #realtime-controls,body:not(:has(#image:checked)) #transport,body:not(:has(#image:checked)) #jumps{display:none}
body:has(#realtime:checked):has(#image:checked) pre{animation:sample ${fullDuration}s steps(${steps}) infinite}
body:has(#realtime:checked):has(#image:checked):has(#quick:checked) pre{animation:preview ${fastDuration}s steps(1,end) infinite}
body:has(#realtime:checked):has(#image:checked):has(#slower:checked):has(#quick:checked) pre{animation-duration:${fastDuration * 2}s}
body:has(#realtime:checked):has(#image:checked):has(#slower:checked):has(#full:checked) pre{animation-duration:${fullDuration * 2}s}
@keyframes preview{${frames}100%{font-variation-settings:"PLAY" ${steps}}}
@keyframes sample{from{font-variation-settings:"PLAY" 0}${((100 * steps) / (steps + 2)).toFixed(4)}%,to{font-variation-settings:"PLAY" ${steps}}}
body:has(#realtime:checked):has(#image:checked):has(#pause:checked) pre{animation-play-state:paused}
p{margin:16px 0 0}code{font:500 14px monospace;color:#a23d1b}
footer{margin-top:20px;border-top:1px solid var(--edge);padding-top:14px;color:#60605d;font:13px/1.55 system-ui}
footer p{margin-top:7px}
@media(max-width:680px),(max-height:540px){:root{--w:min(94vw,580px)}nav small,#realtime-controls small{display:none}nav fieldset,#steps{width:100%}nav label{flex:1 1 auto;white-space:nowrap}#transport,#jumps{padding-inline:9px}#steps{flex-basis:100%}.status{font-size:9px;letter-spacing:0}label b{font-size:12px}nav{padding:6px}.row b{width:100%;padding:0 5px}}
@supports (width:round(down,100%,3px)){:root{--w:round(down,min(94vw,102svh,${w * 12}px),3px)}}\n.many #steps{display:grid;grid-template-columns:repeat(${steps + 1},minmax(0,1fr));gap:2px}
.many #steps b{font-size:12px;min-width:0}
@container(max-width:840px){.many #steps{flex-basis:100%}}
@container(max-width:580px){.many #steps{grid-template-columns:repeat(${Math.ceil((steps + 1) / 2)},minmax(0,1fr))}}
@container(max-width:325px){.many #steps{grid-template-columns:repeat(${Math.ceil((steps + 1) / 3)},minmax(0,1fr))}}
@media(max-width:520px),(pointer:coarse){summary{min-height:36px;padding-top:7px;cursor:pointer}label b{min-height:36px}}
body:has(#image:checked) pre span{pointer-events:none;interactivity:inert}
</style>
<body class="${steps > 9 ? 'many' : ''}">
<header><h1>Neuron<em>.ttf</em> ${esc(title.replace(/^Neuron\s*/i, ''))}</h1><span class="status">Script-free</span></header>
${cfg.fixture ? '<p>Compatibility trial only. This file has no trained Max weights.</p>' : ''}
<main>
<nav><fieldset class="row" aria-label="Display">${options(
    'view',
    [
      ['image', 'Image'],
      ['edit', 'Edit prompt'],
      ['raw', 'Edit noise'],
      ['text', 'Text'],
    ],
    'image',
  )}</fieldset><small>${w} × ${h} &nbsp; / &nbsp; ${symbols} states</small></nav>
<div id="stage"><pre translate="no" spellcheck="false" autocapitalize="none" dir="ltr"><span id="words" contenteditable="plaintext-only" aria-label="Prompt">${esc(words)}</span><span>|</span><span id="noise" contenteditable="plaintext-only" aria-label="Initial noise">${esc(noise)}</span></pre></div>
<section id="transport" aria-label="Playback">
<fieldset class="modes" aria-label="Playback mode">${options(
    'mode',
    [
      ['realtime', 'Realtime'],
      ['stepped', 'Stepped'],
    ],
    mode,
  )}</fieldset>
<fieldset id="steps" aria-label="Denoising step">${options(
    'step',
    ticks.map((k) => ['step' + k, k]),
    'step' + at,
  )}</fieldset>
<section id="realtime-controls"><fieldset class="modes speed" aria-label="Replay length">${options(
    'pace',
    [
      ['quick', 'Quick · ' + fast.length + ' frames'],
      ['full', 'Full · ' + steps + ' steps'],
    ],
    pace,
  )}</fieldset><label><input type="checkbox" id="slower"><b>Slower</b></label><label><input type="checkbox" id="pause" aria-label="Pause playback"><b></b></label></section>
</section>
<div id="jumps">${arrows}</div>
</main>
<p>Choose <b>Edit prompt</b>, replace the line, then select <b>Image</b>. Try <code>${cfg.relations ? 'a blue toad driving a car' : cfg.duet ? 'a cat and a dog in a forest' : 'a fox in a forest'} 0436</code>, <code>moonlit mountains</code> or <code>${cfg.trio ? 'a blue toad wearing a gold crown driving a red car' : 'a robot'} 5218</code>. Use Latin letters, spaces and an optional four-digit seed.</p>
${cfg.multilingual ? '<details><summary>More prompt languages</summary><p>Start the line with a language tag to prioritize a limited vocabulary in that language. The font reads the tag and the words.</p><p lang="es"><code>langes un sapo azul conduciendo un coche rojo</code></p><p lang="fr"><code>langfr un crapaud bleu qui conduit une voiture rouge</code></p><p lang="it"><code>langit un rospo blu alla guida di una macchina rossa</code></p><p lang="pt"><code>langpt um sapo azul dirigindo um carro vermelho</code></p><p lang="de"><code>langde eine blaue Kröte fährt ein rotes Auto</code></p></details>' : ''}
<p><b>Realtime</b> loops the animation. <b>Quick</b> shows steps ${fast.join(', ')}. <b>Full</b> shows the noise and all ${steps} steps. Every frame runs the font again. For one render choose <b>Stepped</b> and select ${steps}. Choose <b>Slower</b> to give each pass more time. A busy browser can skip steps. In <b>Stepped</b> mode you can select a number, then press the arrow keys to move through every step. Step 0 shows your initial noise.</p>
<footer>One font and a line of text render the picture. CSS sets the font’s PLAY axis. The font samples ${w * h} pixels using ${cfg.quad ? 'up to four subjects, three actions' : cfg.trio ? 'up to three subjects, two actions' : cfg.relations ? 'up to two subjects, one action' : cfg.duet ? 'up to two subjects' : 'one subject'} and one setting from a limited vocabulary.${esc(cfg.groupGuide || '')}
${url.endsWith('.woff2') ? '<p>This web font contains the compiled model. The full TrueType download in the main lab also includes its training checkpoint.</p>' : ''}
<p><b>Text</b> reveals the entire line. Keep exactly ${noise.length} characters after the bar, each from <code>${esc(alphabet)}</code>. ${channels === 2 ? 'Each pair belongs to one pixel. Its first symbol sets the initial state and the second controls a random draw within it.' : 'Each symbol sets the initial state of one pixel.'} The default seed is 5218. ${cfg.cameras ? 'Changing the seed can also change framing. Add <code>fixed shot</code> to hold the camera still. ' : ''}Use a recent desktop Chrome or Edge browser.</p></footer>
</body></html>`
}
