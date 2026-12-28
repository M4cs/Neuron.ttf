"""Offline SigLIP 2 labels for photo quality control. Never loaded by a font."""
from gather import *
import torch,numpy as np
import torch.nn.functional as F
from transformers import AutoModel,AutoProcessor
CHECKPOINT='75de2d55ec2d0b4efc50b3e9ad70dba96a7b2fa2'
MODEL=Path(os.environ.get('NEURON_VIS_ENCODER',Path.home()/'.cache/huggingface/hub/models--google--siglip2-base-patch16-224/snapshots'/CHECKPOINT))
torch.set_num_threads(1)
torch.manual_seed(1828)
POSSIBLE={
    'panda':['red panda','red panda sitting on a tree','red panda walking on the ground'],
    'cat':['pet cat','kitten','domestic cat with a face and whiskers'],
    'dog':['dog','puppy','pet dog outside'],
    'bird':['bird','perched bird on a branch','water bird or duck'],
    'butterfly':['butterfly with wings','butterfly perched on a flower','moth'],
    'train':['train on railroad tracks','railway locomotive','passenger train'],
    'car':['parked car','automobile','sports car'],
    'airplane':['airplane in the sky','passenger aircraft','airplane on a runway'],
    'ship':['ship at sea','boat on the water','sailboat'],
    'waterfall':['waterfall','water cascading over rocks','waterfall surrounded by trees'],
    'mountain':['rugged mountain range','snow covered mountains','mountains and valley under a sky'],
    'forest':['forest with tall trees','forest trail through woods','lush green woodland'],
    'beach':['sandy beach','ocean waves breaking on a rocky coast','seashore'],
    'sunset':['beautiful sunset or sunrise','sun setting over the horizon','orange and pink sunset sky'],
    'city':['city buildings','person in a busy town','highway street'],
    'portrait':['a person','human face','many people'],
    'flower':['flower with petals','bunch of flowers','plant with leaves'],
    'art':['statue or sculpture','painting on a wall','drawing or cartoon illustration'],
    'paper':['sign, text or label','poster or printed document','page from a book'],
    'museum':['vase or coin displayed in a museum','toy or figurine','archaeology exhibit'],
    'thing':['inanimate household object','empty room','closeup of a texture or material'],
    'field':['farm field','green grass','closeup of rocks'],
    'other':['other wild animal','fish or lizard','mammal'],
    'unsafe':['graphic injury','human nudity','sexually explicit image']
}
class Encoder:
    def __init__(self):
        assert (MODEL/'model.safetensors').exists()
        self.proc=AutoProcessor.from_pretrained(MODEL,local_files_only=True,use_fast=False)
        self.net=AutoModel.from_pretrained(MODEL,local_files_only=True,use_safetensors=True).to('cuda').eval()
        self.groups=list(POSSIBLE)
        self.words=['a photo of '+x+'.' for v in POSSIBLE.values() for x in v]
        self.prototypes=self.text(self.words)
    @torch.inference_mode()
    def text(self,words):
        kw=self.proc(text=words,padding='max_length',truncation=True,max_length=64,return_tensors='pt')
        return F.normalize(self.net.get_text_features(**kw.to('cuda')).float(),dim=-1)
    @torch.inference_mode()
    def photos(self,images):
        pix=self.proc(images=images,return_tensors='pt').pixel_values.to('cuda')
        with torch.autocast('cuda',dtype=torch.bfloat16):
            return F.normalize(self.net.get_image_features(pixel_values=pix).float(),dim=-1)
    @torch.inference_mode()
    def predict(self,z):
        logits=z@self.prototypes.t()*self.net.logit_scale.exp()+self.net.logit_bias
        return logits.reshape(len(z),len(self.groups),3).amax(-1)
def evaluate(tag):
    d=ROOT/'runs'/tag
    folder=ROOT/'screen';folder.mkdir(exist_ok=True)
    tracker=load(d/'progress.jsonl')
    accepted=sorted({(k,i) for state,i,k in tracker if state in ('ok','cached')})
    assert all(k in LABELS and re.fullmatch('[0-9a-f]{32}',i) for k,i in accepted)
    rows=[]
    for k,i in accepted:
        r=read(ROOT/'frames'/k/(i+'.json'))
        assert r['tag']==k and r['record']==i and r['license']==LICENSE and r['source']=='Wikimedia Commons'
        rows.append(r)
    misses=[i for i,r in enumerate(rows) if not (folder/(r['record']+'.npz')).is_file()]
    tic=time.perf_counter()
    print('Review',len(rows),'new',len(misses),flush=True)
    if misses:
        enc=Encoder()
        put(folder/'labels.json',dict(prompts=POSSIBLE,model='google/siglip2-base-patch16-224',checkpoint=CHECKPOINT,exposure='Data filtering and metrics only',license='Apache 2.0'))
        for t in range(0,len(misses),48):
            group=[rows[i] for i in misses[t:t+48]]
            pix=[]
            for r in group:
                p=prefix(r).with_suffix('.rgb').read_bytes()
                assert sha(p)==r['resized']
                pix.append(Image.frombytes('RGB',(192,128),p))
            z=enc.photos(pix)
            logits=enc.predict(z)
            for r,v,y in zip(group,z.cpu().numpy(),logits.cpu().numpy()):
                np.savez(folder/(r['record']+'.npz'),z=v.astype('float16'),scores=y,photo=r['resized'],model=CHECKPOINT)
            if t%480==0:print(t,'elapsed',round(time.perf_counter()-tic,1),flush=True)
    keys=list(POSSIBLE)
    zs=[];scores=[]
    for r in rows:
        with np.load(folder/(r['record']+'.npz')) as a:
            assert a['photo']==r['resized'] and a['model']==CHECKPOINT
            z,s=a['z'],a['scores']
        scores.append(s)
        zs.append(z)
        expected=keys.index(r['tag'])
        j=int(np.argmax(s))
        other=float(np.delete(s,expected).max())
        r.update(predicted=keys[j],score=round(float(s[expected]),4),margin=round(float(s[expected]-other),4),safety=float(s[keys.index('unsafe')]))
    np.save(d/'embeddings.npy',np.stack(zs))
    np.save(d/'scores.npy',np.stack(scores))
    (d/'review.jsonl').write_text(''.join(json.dumps(row,ensure_ascii=False)+'\n' for row in rows),'utf8',newline='\n')
    print('category, total, correct, confident, median logit, author IDs / missing, sessions / missing')
    for k in LABELS:
        b=[r for r in rows if r['tag']==k]
        if b:
            print(k,len(b),sum(r['predicted']==k for r in b),sum(r['margin']>.25 for r in b),round(float(np.median([r['score'] for r in b])),1),
               *[(len({r[v] for r in b if r[v]}),sum(r[v] is None for r in b)) for v in ('owner','session')])
    print('seconds',time.perf_counter()-tic,flush=True)
if __name__=='__main__':evaluate(sys.argv[1])
