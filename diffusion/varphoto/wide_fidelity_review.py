"""Real TTF comparisons and a controlled intervention on the three odd-state input symbols."""
from wide_fidelity_study import *
from numerical import typography

MODELS={'initial':BASE,'tied':STUDY/'coherent','residual':STUDY/'detail'}
def native_frame(m,line):
    _,idx=list(m.sample(line))[-1]
    actual=m.font.shape(line,m.steps)
    assert np.array_equal(actual,idx)
    return m.palette[actual]
def intervene(line,m,flip):
    phrase,noise=line.split('|')
    chars=list(noise)
    for i in flip:chars[i]=m.alphabet[m.alphabet.index(chars[i])^16]
    return phrase+'|'+''.join(chars)

def variation(a,b):
    d=a.astype('f')-b.astype('f')
    l=d@LUMA
    pool=lambda n:d.reshape(128//n,n,192//n,n,3).mean((1,3))
    return dict(rgb=rms(d),coarse=rms(pool(16)),tile=rms(pool(4)),luma=rms(l),
                changed=float((abs(l)>16).mean()),exact=float(np.any(d!=0,-1).mean()))

def board(path,panels,title,lead,columns,subtitle):
    w=288;h=192;pad=9;start=125
    im=Image.new('RGB',(start+(w+pad)*len(columns),162+(h+pad)*len(panels)),'#101920')
    p=ImageDraw.Draw(im)
    p.text((18,11),title,font=typography(25,True),fill='#e7f2f0')
    p.text((19,49),lead,font=typography(17),fill='#99dfc5')
    for j,title in enumerate(columns):p.text((start+j*(w+pad),83),title,font=typography(16,True),fill='#e7f2f0')
    for i,(name,seed,images) in enumerate(panels):
        y=109+i*(h+pad)
        p.text((14,y+72),name,font=typography(16,True),fill='#e7f2f0')
        p.text((14,y+98),'seed '+str(seed),font=typography(14),fill='#99dfc5')
        for j,pix in enumerate(images):
            im.paste(Image.fromarray(pix).resize((w,h),Image.Resampling.NEAREST),(start+j*(w+pad),y))
    p.text((17,im.height-40),subtitle,font=typography(15),fill='#b8c5c6')
    p.text((17,im.height-20),'Private trial    /    Unedited TTF output at 192 × 128    /    Training sources and credits adjacent',font=typography(13),fill='#a9b7c2')
    assert not path.exists()
    im.save(path)
def evaluate(tag):
    out=STUDY/tag
    assert tag.isalnum() and not out.exists() and out.parent==STUDY
    out.mkdir()
    for k in NOTICES:shutil.copyfile(BASE/k,out/k)
    data=np.load(DATA/'samples.npy',mmap_mode='r')
    models={k:Iris(d,trace=False) for k,d in MODELS.items()}
    first=models['initial']
    tied=models['tied']
    detail=models['residual']
    patches=4*608
    for m in models.values():
        assert np.array_equal(m.r[:patches],first.r[:patches])
        assert np.array_equal(m.draw,first.draw)
        assert np.array_equal(m.decoder,first.decoder)
        assert np.array_equal(m.palette,first.palette)
        for col in ['even','wings','bridge']:
            end=608 if col=='even' else 1216
            assert m.b[col][:end]==first.b[col][:end]
    catalog=read(DATA/'classes.json')
    blinds={r['name']:r['seed']for r in read(B/'blind-early/key.json')}
    rng=np.random.default_rng(84832213)
    z=rng.integers(1,2**31,size=(len(data),4))
    records=[];variation_rows=[];boards=[];demo=[];coherent=[]
    timer=time.monotonic()
    for i,x in enumerate(data):
        means=x[0].mean(1,dtype='f')
        prompt=first.prior['prompts'][i+19]
        name=catalog[i]['name']
        for panel,seed in [('mixed',0),('seed1',1),('seed8',8),('blind',blinds[name])]+[('random',int(t)) for t in z[i]]:
            line=first.text(prompt,seed)
            record=dict(name=name,category='tune' if i in DEV else 'validation',prompt=prompt,seed=seed,panel=panel,tape=sha(line.encode()),scores={})
            frames={}
            anchor=None
            for key,m in models.items():
                assert m.text(prompt,seed)==line
                pix=native_frame(m,line)
                bits=[k%2 for k in m.choices['states']]
                if anchor is None:anchor=bits[2]
                assert bits[2]==anchor and m.choices['style']==i+608
                if key=='initial':record['mixed']=bool(len(set(bits))>1)
                if key=='tied':assert len(set(bits))==1
                if key=='residual':assert len(set(bits[::2]))==1
                frames[key]=pix
                record['scores'][key]=dict(states=bits,pixels=sha(pix),metrics=measures(pix,means[anchor]))
            records.append(record)
            if i in [0,1,2,3,4,6,11,12,14,15,16,17,18,22]:
                images=[np.rint(means[anchor]).astype('u1'),*frames.values()]
                if panel=='mixed':boards.append((name,seed,images))
                if panel=='seed1':coherent.append((name,seed,images))
            if panel=='blind':
                # Counterfactuals hold all 12,288 site random symbols fixed.
                base=frames['residual']
                alt=intervene(line,detail,[2,4,6])
                other=intervene(line,detail,[3])
                assert alt.split('|')[1][8:]==line.split('|')[1][8:]
                local=native_frame(detail,alt)
                assert detail.choices['states'][2]%2==anchor
                opposite=native_frame(detail,other)
                assert detail.choices['states'][2]%2!=anchor
                assert np.array_equal(native_frame(tied,alt),frames['tied'])
                variants=[]
                for pat in range(8):
                    q=intervene(line,detail,[2*j+2 for j in range(3) if (pat>>j)&1])
                    _,idx=list(detail.sample(q))[-1]
                    variants.append(detail.palette[idx])
                assert np.array_equal(variants[0],base) and np.array_equal(variants[-1],local)
                variation_rows.append(dict(name=name,prompt=prompt,seed=seed,local=variation(base,local),center=variation(base,opposite),
                    localVsTied=variation(base,frames['tied']),
                    within=[variation(base,v) for v in variants[1:]],
                    distinct=len({sha(im)for im in variants}),nativeInterventions=[sha(local),sha(opposite)]))
                demo.append((name,seed,[frames['tied'],base,local,opposite]))
        if i%4==3:print(i+1,'subjects checked',round(time.monotonic()-timer,2),'s',flush=True)
    details=dict(fonts={k:read(p/'wide-built.json') for k,p in MODELS.items()},
                 test=sha(Path(__file__)),tapes=len(records),nativeFrames=3*len(records)+3*len(data),
                 note='Pixel metrics compare TTF to the chosen design mean from the training set. No unseen-design generalization test.',
                 rows=records,variations=variation_rows)
    write(out/'paired.json',details)
    selection={'all':records,'mixedChallenge':[r for r in records if r['panel']=='mixed'],
               'unmixed':[r for r in records if not r['mixed']],
               'validation':[r for r in records if r['category']=='validation' and r['panel']!='mixed'],
               'random':[r for r in records if r['panel']=='random'],
               'unmixedRandom':[r for r in records if r['panel']=='random' and not r['mixed']]}
    summary={}
    for group,rows in selection.items():
        h={k:[r['scores'][k]['metrics'] for r in rows]for k in MODELS}
        values={k:stats(items) for k,items in h.items()}
        wins={k:{s:sum(1 for a,b in zip(h[k],h['initial']) if (a[s]<b[s])==(s in ['rgb','luma'])) for s in ('rgb','luma','ssim','edgeCos')}for k in ['tied','residual']}
        summary[group]=dict(n=len(rows),metrics=values,betterThanInitial=wins)
        print(group,len(rows),[tuple(v[s]for s in ['rgb','ssim','edgeCos'])for v in values.values()],flush=True)
    summary['intervention']={k:stats([r[k] for r in variation_rows])for k in ('local','center','localVsTied')}
    summary['intervention']['within']=stats([q for r in variation_rows for q in r['within']])
    summary['intervention']['allEightDistinct']=sum(r['distinct']==8 for r in variation_rows)
    print('intervention',summary['intervention'],flush=True)
    write(out/'summary.json',summary)
    for label,pages in [('mixed',boards),('clean',coherent)]:
        for k in range(0,len(pages),7):
            board(out/(label+str(k//7+1)+'.png'),pages[k:k+7],
                  'Harbor    /    Same words, same noise, different training',
                  'Seed 0 mixes designs in the first trial.' if label=='mixed' else 'Seed 1 already kept both sides of the same design in the initial trial.',
                  ['Teacher mean','First TTF','TTF, locked design','TTF, regional detail'],
                  'The first column averages eight training responses. The next three are rendered by native OpenType.')
    for k in range(0,len(demo),8):
        board(out/('variation'+str(k//8+1)+'.png'),demo[k:k+8],
              'Harbor    /    Which random choices change the image?',
              'Same local diffusion tape. In the final two columns only the specified global symbols change from the second column.',
              ['TTF, locked design','TTF, regional detail','Reverse local signs','Change center bit'],
              'All four columns show the native TTF. Reversing the three local signs changes details within the same main design.')

if __name__=='__main__':
    with threadpool_limits(limits=1):evaluate(sys.argv[1])
