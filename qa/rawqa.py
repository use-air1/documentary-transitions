import sys,os,json,pathlib,hashlib,math
import numpy as np
from PIL import Image
sys.path.insert(0,'skills/documentary-transitions/engine')
from render import CAT,DIRECT_CUTS,MASK_REQUIRED,frames,transition,sound,SR
P=pathlib.Path('output')
results=[]; fail=[]; seen={}
# intentional black boundary treatments only
black_allowed={'film-shutter','dark-frame','film-gate','push-through','lateral-occlusion'}
# intended cuts include visual processing around direct source swap; blended/composite treatments must avoid large jumps
blended={'film-burn','light-leak','rack-focus','exclusion-bridge','difference-bridge','grain-exchange','haze-bridge','paper-snap','page-curl','document-overlay','photo-stack','contact-sheet','torn-paper','registered-overlay-cut','split-reference-cut','projection-strip','desk-slide','card-turn'}
for fixture,w,h in [('still',320,180),('moving',180,320)]:
 ext='png' if fixture=='still' else 'mp4'
 a=frames(P/'fixtures'/f'{fixture}-0.{ext}',w,h,24,24,True)
 b=frames(P/'fixtures'/f'{fixture}-1.{ext}',w,h,24,24,False)
 mask=np.asarray(Image.open(P/'fixtures'/f'{fixture}-mask.png').convert('L').resize((w,h)),dtype=float)/255
 for slug,c in CAT.items():
  n=max(3,round(c['duration']*24)); seq=[];dig=hashlib.sha256()
  for j in range(n):
   p=j/(n-1); aa=a[j];bb=b[j]
   if slug=='snapshot-freeze':
    if 0<j<n//2:aa=a[min(j,max(1,n//5))]
    if n//2<=j<n-1:bb=b[max(j,min(n-2,int(n*.78)))]
   im=transition(aa,bb,p,slug,1,mask if slug in MASK_REQUIRED else None,(.30,.43),(.68,.31))
   ar=np.asarray(im);seq.append(ar.astype(np.float32)/255);dig.update(ar.tobytes())
   if j==0 and not np.array_equal(ar,np.asarray(a[0])):fail.append((fixture,slug,'start'))
   if j==n-1 and not np.array_equal(ar,np.asarray(b[n-1])):fail.append((fixture,slug,'end'))
  seq=np.asarray(seq);delta=np.abs(np.diff(seq,axis=0)).mean(axis=(1,2,3))
  center=np.argmin(np.abs(np.arange(n-1)+.5-(n-1)/2)); remaining=np.delete(delta,[j for j in (center-1,center,center+1) if 0<=j<len(delta)]) if slug not in blended else delta
  max_other=float(max(remaining,default=0));max_all=float(max(delta))
  black=np.concatenate([seq[:,:,0,:],seq[:,:,-1,:],seq[:,0,:,:],seq[:,-1,:,:]],axis=1)
  black_fraction=float(np.mean(np.max(black,axis=-1)<.035))
  if slug not in black_allowed and black_fraction>.001:fail.append((fixture,slug,'black-edge',black_fraction))
  if max_other>.19:fail.append((fixture,slug,'unexpected jump',max_other,delta.tolist()))
  hash_=dig.hexdigest()
  if slug not in DIRECT_CUTS:
   if (fixture,hash_) in seen:fail.append((fixture,slug,'identical treatment',seen[(fixture,hash_)]))
   seen[(fixture,hash_)]=slug
  results.append(dict(fixture=fixture,slug=slug,frames=n,raw_sequence_hash=hash_,max_adjacent_mae=round(max_all,5),max_noncut_mae=round(max_other,5),near_black_edge_fraction=round(black_fraction,6),intentional_cut_window=slug not in blended))
print('raw',len(results),'failures',len(fail));print(json.dumps(fail,indent=2))
(P/'rawqa.json').write_text(json.dumps({'results':results,'failures':fail},indent=2))
