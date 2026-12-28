"""Read license and notice text only for the two comparison sources."""
import requests,pathlib,hashlib,json
ROOT=pathlib.Path(__file__).resolve().parent
RAW=ROOT/'raw'
RAW.mkdir(exist_ok=True)
ITEMS={
'unstonio/pixelgpt-24x24-20k':['LICENSE.txt','CITATION.cff'],
'ihor-umanets/pixelsprite-dataset-v3':['NOTICE.txt','LICENSE_QWEN.txt','LICENSE.txt']}
REVS={'unstonio':'011632ac9e14b04cb667d4509fe81edfbda227c5','ihor-umanets':'55aa25a60bea56ae3248a54df517b42b9eb6c213'}
def main():
    session=requests.Session()
    session.trust_env=False
    report={}
    for slug,files in ITEMS.items():
        for name in files:
            url='https://huggingface.co/datasets/'+slug+'/raw/'+REVS[slug.split('/')[0]]+'/'+name
            with session.get(url,stream=True,timeout=20) as res:
                if res.status_code!=200:print(slug,name,res.status_code);continue
                body=res.raw.read(65537,decode_content=True)
                assert len(body)<=65536 and b'\0' not in body
                txt=body.decode('utf8')
                dest=RAW/(slug.split('/')[0]+'-'+name)
                dest.write_bytes(body)
                report[url]=dict(revision=res.headers.get('X-Repo-Commit'),sha256=hashlib.sha256(body).hexdigest(),n=len(body))
                print(slug,name,report[url],txt[:145].replace('\n',' '),flush=True)
    (ROOT/'terms.json').write_bytes((json.dumps(report,sort_keys=True,indent=2)+'\n').encode())
if __name__=='__main__':main()
