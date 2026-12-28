from PIL import Image,ImageDraw,ImageFont
import numpy as np, pathlib,subprocess as sp,math
out=pathlib.Path('output/fixtures');out.mkdir(parents=True,exist_ok=True);(out.parent/'gallery/clips').mkdir(parents=True,exist_ok=True);(out.parent/'vertical').mkdir(parents=True,exist_ok=True)
def frame(w,h,shot,t,aligned=False):
 y,x=np.mgrid[0:h,0:w];x=x/w;y=y/h
 A=np.array([55,85,90]) if shot==0 else np.array([130,106,79])
 B=np.array([175,190,168]) if shot==0 else np.array([194,178,139])
 grad=np.clip(y*.8+x*.2,0,1)
 img=Image.fromarray((A+(B-A)*grad[...,None]).astype('uint8'));d=ImageDraw.Draw(img)
 # Deliberately nonblack edges. Large asymmetric foreground + aligned circular motif.
 cx=w*(.54 if aligned else (.30 if shot==0 else .68))+t*w*.025
 cy=h*(.36 if aligned else (.43 if shot==0 else .31));r=min(w,h)*.17
 d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(220,204,155) if shot==0 else (230,209,158))
 for j in range(5):
  pts=[(0,h),(0,h*(.59+j*.06))]+[(w*i/12,h*(.59+j*.06+math.sin(i*.9+j*1.6+shot)*.035)) for i in range(13)]+[(w,h)]
  d.polygon(pts,fill=tuple(max(25,int(c-j*6)) for c in ([91,125,118] if shot==0 else [142,132,105])))
 xx=w*(.13 if aligned else (.11 if shot==0 else .62))+t*w*.018
 # Warehouse / pavilion, architectural motif
 d.rectangle((xx,h*.46,xx+w*.20,h*.72),fill=(54,67,61))
 d.polygon([(xx-w*.022,h*.46),(xx+w*.22,h*.46),(xx+w*.10,h*.39)],fill=(79,86,73))
 for j in range(4):d.rectangle((xx+w*(.02+j*.043),h*.51,xx+w*(.04+j*.043),h*.67),fill=(173,174,145))
 # texture, no protected assets
 rng=np.random.default_rng(shot+107); a=np.asarray(img).astype(float)+rng.normal(0,1.8,(h,w,1))
 return Image.fromarray(np.uint8(np.clip(a,25,255)))
for shot in (0,1):
 frame(720,405,shot,0,True).save(out/f'still-{shot}.png')
 proc=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','360x640','-r','24','-i','-','-f','lavfi','-i','anoisesrc=color=pink:sample_rate=48000:duration=3:amplitude=.02','-c:v','libx264','-crf','14','-threads','1','-pix_fmt','yuv420p','-c:a','aac','-shortest',str(out/f'moving-{shot}.mp4')],stdin=sp.PIPE)
 for i in range(72):proc.stdin.write(frame(360,640,shot,i/24).tobytes())
 proc.stdin.close();assert proc.wait()==0
for w,h,name in [(720,405,'still'),(360,640,'moving')]:
 y,x=np.mgrid[0:h,0:w];mask=np.clip((.33-np.sqrt(((x/w-.52)*.8)**2+(y/h-.42)**2))/.09,0,1);Image.fromarray(np.uint8(mask*255)).save(out/f'{name}-mask.png')
