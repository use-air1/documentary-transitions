import concurrent.futures,subprocess as sp,json,pathlib,sys,os
sys.path.insert(0,'skills/documentary-transitions/engine')
from catalog import CAT,MASK_REQUIRED
p=pathlib.Path('output')
def job(t):
 slug,kind=t; folder=p/('gallery/clips' if kind=='still' else 'vertical');w,h=(640,360) if kind=='still' else (270,480)
 fmt='png' if kind=='still' else 'mp4'
 cmd=['python','skills/documentary-transitions/engine/render.py','render',slug,'--a',str(p/'fixtures'/f'{kind}-0.{fmt}'),'--b',str(p/'fixtures'/f'{kind}-1.{fmt}'),'--output',str(folder/(slug+'.mp4')),'--stem',str(folder/(slug+'.wav')),'--width',str(w),'--height',str(h),'--hold','.65','--fps','24','--anchor-a','.30','.43','--anchor-b','.68','.31']
 if kind=='still':cmd+=['--label','--anchor-a','.54','.36','--anchor-b','.54','.36']
 if slug in MASK_REQUIRED:cmd+=['--mask',str(p/'fixtures'/f'{kind}-mask.png')]
 r=json.loads(sp.check_output(cmd));r['fixture']=kind;return r
if __name__=='__main__':
 done=[]
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
  for r in ex.map(job,[(s,k) for k in ('still','moving') for s in CAT]):
   done.append(r)
   if len(done)%10==0:print(len(done),flush=True)
 (p/'renders.json').write_text(json.dumps(done,indent=2));print('completed',len(done),flush=True)
