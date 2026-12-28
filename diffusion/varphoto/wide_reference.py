"""Offline teacher control. Generate training data from noise only. Nothing from the pipeline executes in a font."""
from wide_inspect import *
from wide_weights import ID,REV,ROOT,WEIGHTS,verify
from wide_compat import configure
import sys,os,time,gc
TEXT={
 'fox':'a single red fox with a white muzzle, pointed ears and bright alert eyes in a green meadow',
 'bicycle':'one red road bicycle in full side profile, complete frame and two separate wheels fully visible against a pale wall',
 'frog':'a single bright green tree frog crouching on a broad dark leaf, its round eye and folded legs sharply defined',
 'castle':'a medieval stone castle with towers and conical roofs on a wooded hill, bright blue sky',
 'rainbow':'a vivid continuous arched rainbow over a sunlit green valley beneath dramatic dark clouds',
 'bus':'a single city bus in clean three quarter view on an empty street',
 'tiger':'a large orange Bengal tiger with black stripes and white cheeks looking into the camera in a lush forest',
 'lighthouse':'a tall white coastal lighthouse with a red roof on a rock over the turquoise sea',
 'apple':'one ripe red apple with a green leaf and stem on a dark wooden table',
 'mushroom':'a red mushroom cap with white spots on a white stalk emerging from moss',
 'house':'a cozy cottage with a pitched roof and windows in a meadow surrounded by trees',
 'windmill':'a traditional Dutch windmill with four sails by a canal',
 'motorcycle':'a single motorcycle in side profile parked beside a mountain road, entire vehicle in frame',
 'pizza':'a whole round pizza with sliced tomatoes, basil leaves and mozzarella viewed from above',
 'moon':'a bright full moon with dark craters against a midnight blue sky',
 'elephant':'a single African elephant with large ears and curved trunk walking through a dry savannah',
 'lake':'a tranquil alpine lake reflecting an evergreen forest and snow-covered mountains',
 'zebra':'a single black and white striped zebra standing on a wide golden plain',
 'giraffe':'a giraffe with a long patterned neck and small horns, against blue African skies',
 'church':'a white country church with a tall narrow steeple in a green valley',
 'dragonfly':'a single red dragonfly with transparent wings perched on a slender reed',
 'lizard':'a vivid emerald lizard on a sunlit rock with its scaly tail visible',
 'rabbit':'a fluffy brown rabbit with tall upright ears in a meadow',
 'snail':'a snail with a single brown spiral shell and extended eyestalks on a moist leaf',
}
def exact(name):return 'A clear, natural color photograph of '+TEXT.get(name,'a single '+DISPLAY.get(name,name))+'. Balanced composition, main subject fully visible and filling most of the frame. Natural daylight, crisp silhouette, realistic proportions. No lettering, no people.'
def credits(d):
    d.mkdir(exist_ok=True)
    shutil.copyfile(WEIGHTS/'LICENSE.md',d/'TEACHER-LICENSE.md')
    (d/'TEACHER-NOTICE.txt').write_text('Private synthetic training set from '+ID+', revision '+REV+'.\nModel card and terms at https://huggingface.co/'+ID+'\nImages generated locally with the original safetensors via Diffusers. No model weights in a native font.\n',encoding='utf8')
def check():
    manifest=g.read(ROOT/'metadata.json')
    assert manifest['revision']==REV and manifest['model']==ID
    for r in manifest['files']:
        p=WEIGHTS/r['rfilename']
        assert p.is_file() and p.stat().st_size==r['size'] and p.resolve()==p
        if p.suffix!='.safetensors':assert verify(p,r)
    assert not list(WEIGHTS.rglob('*.py'))
def load(prompts,batch=8,maxlen=128):
    check()
    configure()
    import torch,diffusers,transformers
    from diffusers import Flux2KleinPipeline
    torch.set_num_threads(2)
    torch.backends.cuda.matmul.allow_tf32=True
    torch.cuda.set_per_process_memory_fraction(.70)
    print('Packages',torch.__version__,diffusers.__version__,transformers.__version__,flush=True)
    tick=time.monotonic()
    model=Flux2KleinPipeline.from_pretrained(WEIGHTS,torch_dtype=torch.bfloat16,use_safetensors=True,local_files_only=True)
    model.set_progress_bar_config(disable=True)
    model.text_encoder.to('cuda').requires_grad_(False)
    embeds={}
    distinct=list(dict.fromkeys(prompts))
    print('Encode',len(distinct),round(time.monotonic()-tick,1),flush=True)
    with torch.no_grad():
        for j in range(0,len(distinct),batch):
            seq=distinct[j:j+batch]
            e,_=model.encode_prompt(prompt=seq,device=torch.device('cuda'),max_sequence_length=maxlen)
            embeds.update({p:arr.cpu() for p,arr in zip(seq,e)})
    model.text_encoder=None
    del e
    gc.collect();torch.cuda.empty_cache()
    model.transformer.to('cuda').requires_grad_(False);model.vae.to('cuda').requires_grad_(False)
    print('Teacher ready',round(time.monotonic()-tick,1),'s',round(torch.cuda.memory_allocated()/2**30,2),'GiB',model._execution_device,flush=True)
    return model,embeds
def run(model,embeds,jobs,width,steps=4):
    """Each job is text, anchor seed, independent local draw seed and correlation to the shared noise field."""
    import torch
    h=width*2//3
    assert width%48==0 and h%16==0
    shape=(model.transformer.config.in_channels,h//16,width//16)
    def rand(j):return torch.randn(shape,generator=torch.Generator(device='cpu').manual_seed(int(j)))
    batch=[]
    for prompt,seed,subseed,rho in jobs:
        field=rand(seed)
        if rho<1.:field=field*rho+math.sqrt(1-rho*rho)*rand(subseed)
        batch.append(field)
    noise=torch.stack(batch).to('cuda',torch.bfloat16)
    e=torch.stack([embeds[p] for p,*_ in jobs]).to('cuda')
    ps=model(prompt_embeds=e,latents=noise,num_inference_steps=steps,height=h,width=width,
              guidance_scale=1.,output_type='pt').images
    downs=torch.nn.functional.interpolate(ps.float(),size=(128,192),mode='bicubic',align_corners=False,antialias=True)
    result=(downs.clamp_(0,1)*255).round().byte().permute(0,2,3,1).contiguous().cpu().numpy()
    assert result.reshape(len(result),-1).std(1).min()>5
    return result
def trial(a):
    from wide_blind import TEST
    d=ROOT/verify_name(a.out)
    assert not (d/'pixels.npy').exists()
    credits(d)
    ids=TEST[:a.count]
    prompts=[exact(name)for name in ids]
    seeds=np.random.default_rng(2931201).choice(5000000,len(prompts),replace=False).tolist()
    cfg=dict(subjects=ids,teacher=ID,revision=REV,prompts=prompts,seeds=seeds,width=a.width,steps=4,batch=a.batch,rho=[1.,.998],code=g.sha(Path(__file__).read_bytes()))
    g.put(d/'plan.json',cfg)
    model,embeds=load(prompts)
    start=time.monotonic();raw=[]
    jobs=[(q,seed,seed+200000000,rho) for q,seed in zip(prompts,seeds)for rho in cfg['rho']]
    for j in range(0,len(jobs),a.batch):
        block=run(model,embeds,jobs[j:j+a.batch],a.width)
        raw.extend(block)
        print(len(raw),'frames',round(time.monotonic()-start,2),flush=True)
    x=np.asarray(raw).reshape(len(ids),2,128,192,3)
    np.save(d/'pixels.npy',x)
    for j in range(0,len(ids),12):
        sheet(d/f'sample-{j:02}.png',x[j:j+12],ids[j:j+12],'Offline teacher    /    FLUX.2','Two correlated training draws per prompt. Before font fitting.',scale=1,footer='Synthetic training examples    /    FLUX.2 Klein 4B    /    Apache 2.0')
    v=np.sqrt(((x[:,0].astype('f')-x[:,1])**2).mean((1,2,3)))
    print('median RMSE',float(np.median(v)),flush=True)
    g.put(d/'result.json',dict(seconds=time.monotonic()-start,n=len(raw),pixel=g.sha(x.tobytes()),distances=v.tolist()))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('out')
    p.add_argument('--count',type=int,default=24)
    p.add_argument('--width',type=int,default=576)
    p.add_argument('--batch',type=int,default=4)
    trial(p.parse_args())
