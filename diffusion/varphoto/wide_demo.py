"""Build and check two offline, self-contained Wide specimens. No website writes.

Use the CPU environment. Example command from the varphoto directory
    python -B -X utf8 -u wide_demo.py trial-47a --chrome
The positional key names a compiled program in broad/native-test. For another
directory under broad pass an absolute path. Optional --picks points to a JSON
array of [prompt, seed] pairs. Use --full to check every proof step in Chrome.
"""
import argparse
import base64
import hashlib
import html
import io
import json
import os
from pathlib import Path
import re
import tempfile
import time

from numerical import Iris, meaning, np, Image, read, sha, STORE

HERE = Path(__file__).resolve().parent
BROAD = STORE / 'broad'
OUTPUT = BROAD / 'demo-tests'
CREDITS = {'TF-FLOWERS-CREDITS.txt':'TF Flowers · CC BY 2.0',
           'COMMONS-CREDITS.txt':'Commons · CC0 via PD12M',
           'LICENSE-Metadata.txt':'Metadata license'}
esc = html.escape


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def save(path, b):
    check(path.resolve() == path and path.is_relative_to(OUTPUT), path)
    if not isinstance(b, bytes):
        b = (json.dumps(b, indent=1, ensure_ascii=False) + '\n').encode()
    if not path.exists():
        with path.open('xb') as f:
            f.write(b)
    check(digest(path) == sha(b), ('Output changed', path))


def checked_source(key):
    d = Path(key) if Path(key).is_absolute() else BROAD / 'native-test' / key
    check(d.resolve() == d and d.is_relative_to(BROAD) and not d.is_relative_to(OUTPUT), d)
    plan = read(d / 'wide-plan.json')
    built = read(d / 'wide-built.json')
    proofs = [d / f'verified-{depth}.json' for depth in ('deep', 'standard', 'smoke')]
    receipt = next((q for q in proofs if q.is_file()), None)
    check(receipt is not None, 'Verify the compiled program before building a demo')
    record = read(receipt)
    check(digest(d / 'Latent.ttf') == built['font'] == record['font'], 'Font mismatch')
    check(digest(d / 'prior.json') == plan['prior'] and digest(d / 'clusters.u16') == plan['spatial'], 'Input mismatch')
    for name, h in plan['sharedComponents'].items():
        check(Path(name).name == name and digest(d / name) == h, name)
    check(all(k in plan['sharedComponents'] for k in CREDITS), 'Incomplete credits')
    check(record['what'] == plan['provenance']['kind'], 'Mismatched source')
    fixture = 'fixture' in record['what'].lower()
    check(fixture or record['what'] == 'teacher responses', 'Unknown provenance')
    check((built['width'], built['height'], built['T']) == (192, 128, 16), 'Unsupported edition')
    m = Iris(d, False)
    check(m.n == 6144 and m.meta['prefix'] == 8 and len(m.alphabet) == 32, 'Unexpected tape')
    check(len(plan['classes']) == len(m.b['byScene']) == len(m.prior['prompts']), 'Label mismatch')
    return m, plan, built, fixture


def options(model):
    # Only expose a cue as active when it actually differs from the base table.
    names = model.b['atmospheres']
    return [[k for k,t in zip(names, table[1:], strict=True) if t != table[0]] for table in model.b['byScene']]


def support(m, plan, enabled):
    """Describe both native controls. Bit masks are diagnostics only."""
    n = 0 if plan.get('retrained') else 19
    check(len(plan['classes']) == n + len(plan['additions']), 'Unexpected parent edition')
    worlds = plan.get('worldCues', {})
    check(set(worlds) <= set(plan['classes']), 'Unknown subject in scenery controls')
    names = m.b['atmospheres']
    spellings = [[cue]+[w for w,j in m.b['sky'].items() if j==k and w!=cue]
                 for k,cue in enumerate(names)]
    summaries = []
    for i, table in enumerate(m.b['byScene']):
        base = table[0]
        check(len(base) == 32 and all(len(r) == 32 for r in table), 'Changed seed alphabet')
        chosen = set(base)
        scenery = set(worlds.get(plan['classes'][i], []))
        check(scenery <= set(names), 'Unknown scenery cue')
        # The style draw uses tape symbol 0. A separate field uses symbol 7
        # when the compiler identifies spatial sites for independent scenery.
        # A zero bit mask can therefore still describe an effective cue.
        masks = {name:sum(1 << k for k,(a,b) in enumerate(zip(base,row,strict=True)) if a != b)
                 for name,row in zip(names,table[1:],strict=True) if row != base or name in scenery}
        check(set(masks) == set(enabled[i]) | scenery, 'Inconsistent cue index')
        if i >= n:
            rec = plan['additions'][i-n]
            check(rec['name'] == plan['classes'][i] and set(rec['cues']) == set(masks), 'Inconsistent subject')
            check(chosen == set(range(rec['start'],rec['start']+rec['slots'])), 'Inconsistent style count')
        # Some specialist alphabets omit the noun form of a location. Show
        # a usable spelling even if the canonical tag is absent.
        forms = {}
        for j,name in enumerate(names):
            if '+' in name:continue
            if name not in masks:
                continue
            for token in spellings[j]:
                if meaning(m.b,m.prior['prompts'][i]+' '+token) == (i,j+1):
                    forms[name] = token
                    break
        summaries.append(dict(styles=len(chosen),changes=masks,forms=forms,
                              fallback=rec.get('fallbacks',{}) if i>=n else {},
                              scenery=[k for k in names if k in scenery]))
    check(sum(q['styles'] for q in summaries)+len(plan.get('worldFit',{}).get('links',[])) == plan['total'], 'Unreachable style')
    return summaries


def effect(stats, cue, seed):
    if cue in stats.get('fallback',{}):
        return 'closest available cue is '+stats['fallback'][cue]
    if cue not in stats['changes']:
        return 'ignored for this subject'
    style = stats['changes'][cue] & (1 << (seed & 31))
    if cue in stats['scenery']:
        return 'changes style and resamples scenery' if style else 'resamples scenery'
    return 'changes style' if style else 'same style for this seed'


def cue_text(stats):
    typed = [token if name==token else f'{token} ({name})' for name,token in stats['forms'].items() if name not in stats['fallback']]
    approximate=[name+' → '+stats['fallback'][name] for name in stats['forms'] if name in stats['fallback']]
    environment = [stats['forms'][c] for c in stats['scenery'] if c in stats['forms'] and c not in stats['fallback']]
    text = 'Supported cues · '+', '.join(typed) if typed else 'No supported cues'
    if environment:
        text += '\nScenery cues · '+', '.join(environment)
    if approximate:
        text += '\nApproximate cues · '+', '.join(approximate)
    return text


def examples(m, plan, fixture, picks, enabled):
    if picks is not None:
        rows = read(picks)
    else:
        labels = plan['classes']
        rows = []
        # Text examples, not pre-rendered assets. Never replace a missing noun
        # with an incidental cue or with a different class.
        candidates = [('fox','a fox',1), ('motorcycle','a motorcycle',3),
                      ('rainbow','a rainbow',2), ('mushroom','a mushroom',3),
                      ('lighthouse','a lighthouse',2), ('elephant','an elephant',1),
                      ('castle','a castle',1), ('bicycle','a bicycle',3),
                      ('tiger','a tiger',1), ('bridge','a bridge',0),
                      ('frog','a frog',2), ('house','a house',0)]
        preserved = [('dog','a dog',13), ('panda','a red panda in a forest',3),
                     ('train','a train at sunset',2), ('beach','a beach at sunset',0),
                     ('cat','a cat',18), ('sunflowers','a sunflower',1),
                     ('airplane','an airplane',1), ('waterfall','a waterfall',2)]
        known = [t for t in candidates if t[0] in labels]
        if plan.get('retrained'):
            deck = [(k,m.prior['prompts'][labels.index(k)],s) for k,_,s in known]
        else:
            if not known:
                known = [(labels[i],m.prior['prompts'][i],i-19) for i in range(19,len(labels))]
            deck = (preserved[:2] + known[:4] + preserved[2:]) if fixture else (known[:6] + preserved)
        deck += [(label,prompt,i) for i,(label,prompt) in enumerate(zip(labels,m.prior['prompts'],strict=True))]
        for label,prompt,seed in deck:
            if label not in labels or any(p == prompt for p,_ in rows):
                continue
            i,j = meaning(m.b,prompt)
            check(labels[i] == label, ('Wrong example',prompt))
            if j and m.b['atmospheres'][j-1] not in enabled[i]:
                continue
            rows.append([prompt,seed])
            if len(rows) == 8:
                break
        if len(rows) == 1:
            rows.append([rows[0][0], rows[0][1]+1])
    check(2 <= len(rows) <= 16 and len(set((p,s) for p,s in rows)) == len(rows), 'Bad example count')
    for p,s in rows:
        check(len(p) <= 132 and re.fullmatch('[a-z]+(?: [a-z]+)*',p) and type(s) is int and 0 <= s < 2**32, 'Bad example')
        meaning(m.b,p)
    return rows


def render(m, plan, built, fixture, pairs, summaries, lines, proof, out):
    flags = 'Synthetic fixture' if fixture else 'Private research'
    title = flags + (' · No-script proof' if proof else ' · Prompt editor')
    prompts = m.prior['prompts']
    display = [re.sub('^an? ', '', p) for p in prompts]
    added = len(plan['additions'])
    parent = len(prompts) - added
    if fixture:
        notice = ('<strong>Synthetic fixture.</strong> Added labels point to unrelated test images. '
                  + ('Only the 19 original Harbor subjects have meaningful examples.' if parent else
                     'Use these inputs to test font rendering only.'))
    elif plan.get('retrained'):
        notice = (f"<strong>{len(prompts)} subjects.</strong> FLUX.2 Klein 4B supplied all scene examples offline. "
                  "The font uses Harbor’s learned sampler and decoder with newly trained spatial fields. "
                  "It runs without FLUX.")
    else:
        notice = (f"<strong>{len(prompts)} subjects.</strong> Harbor’s photo model supplied the original 19. "
                  f"FLUX.2 Klein 4B produced training examples offline for {added} more. "
                  "Only the smaller Neuron model runs in this font.")
    badge = flags.upper() + (' · NO SCRIPTS' if proof else ' · OFFLINE')
    form = ('<h2>One line, seventeen stages.</h2><p>Choose a prompt and a step. '
            'Show text reveals the exact line that produced the picture. Every control works with scripts disabled.</p>')
    if not proof:
        lead='Try a pose and a setting together, such as a sleeping fox on the beach.' if m.b.get('combinations') else 'Enter one subject and an optional cue.'
        form = f'''<h2>Try a prompt</h2>
        <p>{lead} Change the seed to sample again.</p>
        <form id="editor" autocomplete="off"><div class="live-line"><label class="eyebrow" for="prompt">Prompt</label><label class="live-toggle"><input type="checkbox" id="livePreview" checked>Live preview</label></div>
        <input class="term" id="prompt" type="text" maxlength="132" required spellcheck="false" value="{esc(pairs[0][0])}">
        <div class="row"><label class="seed" for="seed"><small>Seed</small><input id="seed" type="text"
        inputmode="numeric" maxlength="10" value="{pairs[0][1]}"></label>
        <button id="prev" type="button" aria-label="Previous seed">−</button>
        <button id="next" type="button" aria-label="Next seed">+</button>
        <button class="primary" type="submit">Generate</button></div></form>
        <noscript>Scripts are off. Open the companion Proof.html for all steps and examples.</noscript>'''
    rules, steps, choices, articles, diagnostics = [], [], [], [], []
    for n in range(17):
        rules.append(f'.window:has(#s{n}:checked){{--play:{n}}}')
        steps.append(f'<label class="pick"><input name="step" id="s{n}" type="radio" value="{n}"'
                     + (' checked' if n == 16 else '') + f'>{n}</label>')
    for i,((p,s),text) in enumerate(zip(pairs,lines,strict=True)):
        cap = f'<span>{esc(p)}</span><span class="tag">#{s}</span>'
        if proof:
            choices.append(f'<label class="pick"><input id="q{i}" name="example" type="radio"'
                           + (' checked' if i == 0 else '') + '>' + cap + '</label>')
            rules.append(f'main:has(#q{i}:checked) .item{i}{{display:block}}')
            sub, cue = meaning(m.b, p)
            modifier = m.b['atmospheres'][cue-1] if cue else 'none'
            stats = summaries[sub]
            note = f' ({effect(stats,modifier,s)})' if cue else ''
            desc = f'Subject · {esc(display[sub])} &nbsp; / &nbsp; Cue · {esc(modifier)}{note}'
            desc += ' &nbsp; / &nbsp; Synthetic test label' if fixture and sub >= parent else ''
            desc += f'<p class="scope">{stats["styles"]} trained style' + ('s' if stats['styles'] != 1 else '')
            desc += ' · '+esc(cue_text(stats))+'</p>'
            diagnostics.append(f'<article class="item{i}">{desc}</article>')
        else:
            choices.append(f'<button class="pick" type="button" data-choice="{i}">{cap}</button>')
            if i:
                continue
        before = f'<article class="item{i}">' if proof else ''
        after = (f'<div class="meter proofmeter"><span>{len(text):,} characters</span>'
                 f'<a class="last" download="Wide-{i+1}.txt" href="data:text/plain;charset=utf-8;base64,'
                 + base64.b64encode(text.encode()).decode() + '">Save line</a></div></article>') if proof else ''
        articles.append(before + '<div class="bar"><b' + ('' if proof else ' id="current"') + '>' + esc(p) +
                        '</b><small' + ('' if proof else ' id="currentSeed"') + f'>Seed {s}</small></div>'
                        '<div class="viewport"><pre class="print" tabindex="0" translate="no" spellcheck="false" dir="ltr"'
                        + (f' id="line{i}"' if proof else ' id="ink"') + f'>{text}</pre></div>' + after)
    script = browse = meter = replay = ''
    if not proof:
        spec = {k:m.b[k] for k in ('words','sky','atmospheres','locations','names')}
        spec['phraseCues']=m.b.get('phraseCues',{})
        spec['actorFirst']=m.b.get('actorFirst',[])
        spec['combinations']=m.b.get('combinations',[])
        spec.update(summaries=summaries, display=display, prompts=prompts, alphabet=m.alphabet,
                    noise=2*m.n+m.meta['prefix'], examples=pairs, fixture=fixture, parent=parent)
        serialized = json.dumps(spec, separators=(',',':')).replace('<','\\u003c')
        script = ('<script type="application/json" id="metadata">' + serialized + '</script>\n<script>'
                  + (HERE/'wide_editor.js').read_text('utf8') + '</script>')
        replay = '<button id="replay" type="button">Replay</button>'
        meter = ('<div class="meter"><span id="step">16 / 16</span><span id="count"></span>'
                 '<button type="button" class="last" id="copy">Copy line</button>'
                 '<a download="Wide.txt" id="save">Save line</a></div>')
        subjects = ''.join(f'<button type="button" data-subject="{i}">{esc(t)}</button>'
                           for i,t in sorted(enumerate(display),key=lambda p:p[1].casefold()))
        browse = (f'<details id="vocabulary"><summary>Browse {len(prompts)} labels</summary>'
                  '<p class="fine">Selecting a label uses its plain prompt and keeps your seed.</p>'
                  '<div class="filter"><input type="search" id="filter" aria-label="Filter subjects and aliases" '
                  'placeholder="Search subjects or aliases" autocomplete="off" spellcheck="false" maxlength="90">'
                  f'<small id="matches" role="status">{len(prompts)} labels</small></div>'
                  f'<div class="choices">{subjects}</div></details>')
    credits = []
    for file,label in CREDITS.items():
        payload = (m.d / file).read_bytes()
        if file == 'COMMONS-CREDITS.txt' and b'FLUX.2-klein-4B' in payload:
            label = 'Commons · CC0 via PD12M + FLUX.2 notice and license'
        data = base64.b64encode(payload).decode()
        credits.append(f'<a download="{file}" href="data:text/plain;charset=utf-8;base64,{data}">{label}</a>')
    values = dict(TITLE=title, EDITION=esc(plan.get('edition') or 'Wide'), MODE='fixture' if fixture else 'trial',
                  POLICY="'none'" if proof else "'unsafe-inline'",
                  TTF=base64.b64encode((m.d/'Latent.ttf').read_bytes()).decode(), STYLES='\n'.join(rules),
                  BADGE=badge, SIZE=f"{built['bytes']/1e6:.1f}", NOTICE=notice, FORM=form,
                  LISTTITLE='Choose an input' if proof else 'Try an example', PICKS=''.join(choices),
                  BROWSE=browse, ART=''.join(articles), STEPS=''.join(steps), REPLAY=replay, METER=meter,
                  DIAGNOSIS=''.join(diagnostics) or '<span id="feedback"></span><p class="scope" id="scope"></p>',
                  HASH=built['font'][:14], CREDITS=''.join(credits), SCRIPT=script, STYLESLOTS=f"{plan['total']:,}",
                  SCENERY=('<p class="fine">For some subjects, a scenery cue samples a separate environment field '
                           'using the eighth noise character. The surroundings can change even when the subject '
                           'keeps its style. The sampled result can also repeat.</p>'
                           if any(s['scenery'] for s in summaries) else ''),
                  ROLE='CSS selects a complete line and stage.' if proof else
                  'The editor normalizes input and appends seeded noise. Its word summary is a diagnostic.')
    values['GRAMMAR']='The font reads one subject and a supported pose and setting pair, or a single cue. An unavailable pair can fall back to one cue.' if m.b.get('combinations') else 'The font reads one subject and the first recognized cue.'
    page = re.sub('@@([A-Z]+)@@', lambda m:values[m[1]], (HERE/'wide_workbench.html').read_text('utf8'))
    check('@@' not in page and ('<script' not in page) == proof, 'Template error')
    path = out / ('Proof.html' if proof else 'Wide.html')
    save(path, page.encode())
    return dict(bytes=path.stat().st_size, sha256=digest(path))


def build(key, picks):
    m, plan, built, fixture = checked_source(key)
    summaries = support(m, plan, options(m))
    pairs = examples(m, plan, fixture, picks, [list(r['changes']) for r in summaries])
    lines = [m.text(*q) for q in pairs]
    src = {k:digest(HERE/k) for k in ('wide_demo.py','wide_editor.js','wide_workbench.html')}
    notice = {f:digest(m.d/f) for f in CREDITS}
    signature = sha(json.dumps([built['font'],src,notice,pairs,fixture,plan['prior'],
                                plan.get('edition'),bool(plan.get('retrained')),summaries]).encode())[:10]
    out = OUTPUT / (('fixture-' if fixture else 'research-') + m.d.name + '-' + signature)
    check(out.resolve() == out and out.drive.upper() == 'E:', 'Expected physical study volume')
    out.mkdir(exist_ok=True, parents=True)
    checks, reference = [], []
    for (p,s),line in zip(pairs,lines,strict=True):
        frames = np.stack([ink for _,ink in m.sample(line)])
        check(np.array_equal(m.font.shape(line,16), frames[16]), ('Reference mismatch',p))
        reference.append(m.palette[frames])
        checks.append(dict(prompt=p,seed=s,line=sha(line.encode()),choice=m.choices,frames=sha(reference[-1])))
    meta = dict(kind=plan['provenance']['kind'], fixture=fixture, font=built['font'], scripts=src, credits=notice,
                dimensions=[192,128], examples=checks, labelCount=len(m.prior['prompts']), steps=16,
                edition=plan.get('edition') or 'Wide',retrained=bool(plan.get('retrained')),styles=plan['total'],
                perSubject={name:dict(styles=r['styles'],cues=list(r['changes']),scenery=r['scenery'],cueInputs=r['forms'])
                for name,r in zip(plan['classes'],summaries,strict=True)})
    for proof in (False,True):
        meta['proof' if proof else 'editor'] = render(m,plan,built,fixture,pairs,summaries,lines,proof,out)
    save(out/'manifest.json',meta)
    print(out, meta['kind'], len(pairs), 'paired inputs', flush=True)
    return out, m, pairs, lines, reference


def browser_probes(m, plan, summaries):
    """Extra control checks, including isolated editions without Harbor nouns."""
    if not plan.get('retrained') and not plan.get('worldCues'):
        return [('a dog near the lake',4294967295),('a flying train',31),('a red panda in a forest',107)]
    probes = {}
    prompts = m.prior['prompts']
    for i, subject in enumerate(prompts):
        stats = summaries[i]
        for j,cue in enumerate(m.b['atmospheres'],1):
            kind = ('world' if cue in stats['scenery'] else
                    'style' if cue in stats['changes'] else 'ignored')
            if kind in probes:
                continue
            words = [cue]+[k for k,v in m.b['sky'].items() if v == j-1 and k != cue]
            for word in words:
                prompt = subject+' '+word
                if meaning(m.b,prompt) == (i,j):
                    probes[kind] = prompt
                    break
        if len(probes) == 3:
            break
    rows = list(probes.values())
    rows.extend(prompts)
    return list(zip(rows*3,(4294967295,31,107)))


def chrome(out, m, pairs, lines, reference, full=False):
    """All comparison pixels come from Chrome screenshots of shaped text."""
    from playwright.sync_api import sync_playwright
    chrome = Path(os.environ.get("CHROME_EXE", "C:/Program Files/Google/Chrome/Application/chrome.exe"))
    check(chrome.is_file(), chrome)
    checks = out / ('chrome-' + str(time.time_ns()))
    checks.mkdir()
    tmp = checks / 'tmp'
    tmp.mkdir()
    for key in ('TMP','TEMP','TMPDIR'):
        os.environ[key] = str(tmp)
    tempfile.tempdir = str(tmp)
    requests, errors, hits, changes = [], [], [], []
    plan = read(m.d/'wide-plan.json')
    summaries = support(m,plan,options(m))
    probes = browser_probes(m,plan,summaries)

    def compare(page, width, expected, lab):
        view = page.locator('.viewport:visible')
        check(view.count() == 1 and page.locator('pre:visible').count() == 1, 'Multiple visible shapes')
        scale = 4 if width > 1000 else 2
        goal = expected.repeat(scale,axis=0).repeat(scale,axis=1)
        for delay in [0, .25, .8]:
            if delay:
                time.sleep(delay)
            shot = view.screenshot()
            rgb = np.asarray(Image.open(io.BytesIO(shot)).convert('RGB'))
            if np.array_equal(goal, rgb):
                hits.append(dict(case=lab, width=width, pixels=int(goal.shape[0]*goal.shape[1]),
                                 digest=sha(rgb), retried=delay > 0))
                return
        (checks/'mismatch.png').write_bytes(shot)
        page.screenshot(path=checks/'failure.png',full_page=True)
        diff = (rgb != goal).any(2).sum() if goal.shape == rgb.shape else 'size'
        raise ValueError(('Screenshot mismatch',lab,width,diff,rgb.shape,goal.shape))

    def verify_layout(page):
        check(page.locator('body').evaluate('b=>document.documentElement.scrollWidth<=innerWidth'), 'Body overflow')
        check(page.locator('canvas,img,svg,video,iframe').count() == 0, 'Unexpected visual asset')
        check(page.locator('pre:visible').evaluate('n=>getComputedStyle(n).fontFamily') == 'Wide', 'Font fallback')
        check(page.locator('.toggle').evaluate('n=>getComputedStyle(n).color !== getComputedStyle(n).backgroundColor'),
              'Invisible text switch')
        check(page.locator('.show-text').is_visible(), 'Missing text switch')

    def reveal(page, line):
        node = page.locator('pre:visible').element_handle()
        page.locator('#raw').check()
        check(page.locator('.show-picture').is_visible(), 'Missing picture switch')
        check(node.text_content() == line, 'Reveal changed line')
        check(node.evaluate('n=>getComputedStyle(n).fontFamily') != 'Wide', 'Reveal failed')
        page.locator('#raw').uncheck()
        check(node.text_content() == line and node.evaluate('n=>getComputedStyle(n).fontFamily') == 'Wide', 'Restore failed')
        changes.append(sha(line.encode()))

    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=str(chrome), headless=True, args=[
            '--disable-background-networking','--disable-component-update',
            '--disable-default-apps','--disable-sync','--no-first-run','--disable-extensions',
            '--host-resolver-rules=MAP * ~NOTFOUND','--proxy-server=127.0.0.1:9',
            '--force-color-profile=srgb'])
        try:
            for proof in (True, False):
                ctx = browser.new_context(offline=True, java_script_enabled=not proof,
                                          device_scale_factor=1, service_workers='block')
                pg = ctx.new_page()
                pg.on('request',lambda req: requests.append(req.url) if not req.url.startswith(('file:','data:')) else None)
                pg.on('pageerror',lambda err:errors.append(str(err)))
                pg.set_default_timeout(15000)
                pagekey = 'Proof' if proof else 'Wide'
                pg.goto((out/(pagekey+'.html')).as_uri(),timeout=60000)
                check((plan.get('edition') or 'Wide') in pg.locator('h1').inner_text(), 'Missing edition name')
                if proof:
                    check(pg.locator('script').count() == 0 and pg.evaluate("matchMedia('(scripting: none)').matches"),
                          'Page scripting must be disabled')
                else:
                    check(pg.locator('pre').count() == 1 and pg.locator('#count').inner_text(), 'Editor startup')
                for vw in (320,360,430,640,768,871,1024,1221):
                    pg.set_viewport_size(dict(width=vw,height=900))
                    verify_layout(pg)
                for width, height in ((1440,1080),(390,900)):
                    pg.set_viewport_size(dict(width=width,height=height))
                    if proof:
                        pg.locator('#q0').check()
                        pg.locator('#s16').check()
                    else:
                        pg.locator('[data-choice="0"]').click()
                    compare(pg,width,reference[0][16],pagekey+' ready')
                    verify_layout(pg)
                    pg.screenshot(path=checks/f'{pagekey}-{width}.png',full_page=True)
                    for j, line in enumerate(lines):
                        if proof:
                            pg.locator(f'#q{j}').check()
                        else:
                            pg.locator(f'[data-choice="{j}"]').click()
                        check(pg.locator('pre:visible').text_content() == line, ('Line mismatch',j))
                        sub, cue = meaning(m.b, pairs[j][0])
                        text = pg.locator('#diagnosis').inner_text()
                        title = re.sub('^an? ', '', m.prior['prompts'][sub])
                        hint = m.b['atmospheres'][cue-1] if cue else 'none'
                        check('Subject · '+title in text and 'Cue · '+hint in text, ('Wrong diagnostic', j, text))
                        support_text = cue_text(summaries[sub])
                        check(support_text in text and f"{len(set(m.b['byScene'][sub][0]))} trained style" in text,
                              ('Wrong subject controls',j,text))
                        if cue:
                            check(effect(summaries[sub],hint,pairs[j][1]) in text, 'Wrong cue effect')
                        stages = range(17) if proof and (full or j == 0) else ((0,8,16) if j == 0 else (16,))
                        for stage in stages:
                            pg.locator(f'#s{stage}').check()
                            compare(pg,width,reference[j][stage],f'{pagekey} {j}:{stage}')
                        reveal(pg,line)
                        if j == 0:
                            compare(pg,width,reference[j][16],pagekey+' restored')
                    if not proof:
                        for prompt,seed in probes:
                            pg.locator('#prompt').fill(prompt)
                            pg.locator('#seed').fill(str(seed))
                            pg.locator('.primary').click()
                            line = m.text(prompt,seed)
                            check(pg.locator('#ink').text_content() == line, 'Seed generator drift')
                            expect = list(m.sample(line))[-1][1]
                            compare(pg,width,m.palette[expect],f'custom {prompt}')
                            label,cue = meaning(m.b,prompt)
                            expected = 'Cue · none'
                            if cue:
                                key = m.b['atmospheres'][cue-1]
                                expected = f'Cue · {key} ({effect(summaries[label],key,seed)})'
                            check(expected in pg.locator('#feedback').inner_text(), 'Wrong cue diagnostic')
                        pg.locator('#prompt').fill('qzxv blorp')
                        pg.locator('.primary').click()
                        check(pg.locator('#ink').text_content() == line and pg.locator('#feedback.bad').count() == 1,
                              'Unknown subject must leave previous image alone')
                        pg.locator('#vocabulary summary').click()
                        pg.locator('#filter').fill('qzxv blorp')
                        check(pg.locator('[data-subject]:visible').count()==0 and pg.locator('#ink').text_content()==line,
                              'Search must not shape a line')
                        pick = len(summaries)-1
                        target = m.prior['prompts'][pick]
                        pg.locator('#filter').fill(re.sub('^an? ', '',target))
                        pg.locator(f'[data-subject="{pick}"]').click()
                        check(pg.locator('#ink').text_content() == m.text(target,probes[-1][1]), 'Browse drift')
                        pg.locator('#vocabulary summary').click()
                        pg.locator('#replay').click()
                        pg.locator('#s16:checked').wait_for()
                        check(pg.locator('#replay').inner_text() == 'Replay', 'Playback failed')
                    verify_layout(pg)
                    print('Chrome', pagekey, width, 'cumulative exact frames', len(hits), flush=True)
                ctx.close()
            version = browser.version
        finally:
            browser.close()
    check(not requests and not errors, (requests, errors))
    report = dict(browser=version, manifest=digest(out/'manifest.json'), full=full,
                  externalRequests=requests, errors=errors, exact=len(hits), comparisons=hits,
                  scriptDisabled=sum(q['case'].startswith('Proof') for q in hits), textToggleDigests=changes)
    save(checks/'passed.json',report)
    print(checks/'passed.json', 'exact',len(hits), 'script-disabled', report['scriptDisabled'], flush=True)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('model', help='compiled folder key under broad/native-test or absolute path within broad')
    cli.add_argument('--picks',type=Path)
    cli.add_argument('--chrome',action='store_true',help='compare both specimens in offline Chrome')
    cli.add_argument('--full',action='store_true',help='compare every CSS proof prompt and step in Chrome')
    a = cli.parse_args()
    result = build(a.model,a.picks)
    if a.chrome or a.full:
        chrome(*result,full=a.full)
