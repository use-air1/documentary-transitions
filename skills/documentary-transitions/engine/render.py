#!/usr/bin/env python3
import argparse, json, math, subprocess as sp, pathlib as P, tempfile, wave, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.signal import butter, sosfilt
from catalog import CAT, DIRECT_CUTS, MASK_REQUIRED
SR=48000
def clamp(v): return np.clip(v,0,1)
def ease(v): return v*v*(3-2*v)
def arr(i): return np.asarray(i,dtype=np.float32)/255
def image(a): return Image.fromarray((clamp(a)*255+.5).astype(np.uint8),'RGB')
def mixture(a,b,x):
    if np.isscalar(x): return Image.blend(a,b,float(clamp(x)))
    return image(arr(a)*(1-x[...,None])+arr(b)*x[...,None])
def crop(im,z=1,dx=0,dy=0,angle=0):
    w,h=im.size
    # Inverse affine into edge-extended input; no black corners even for roll/shift.
    padx=max(4,round(abs(dx)+w*.08+h*abs(math.sin(math.radians(angle))))+6)
    pady=max(4,round(abs(dy)+h*.08+w*abs(math.sin(math.radians(angle))))+6)
    t=math.radians(angle);c=math.cos(t)/z;si=math.sin(t)/z
    cx=w/2+dx;cy=h/2+dy
    padded=Image.fromarray(np.pad(np.asarray(im),((pady,pady),(padx,padx),(0,0)),mode='edge'))
    return padded.transform((w,h),Image.Transform.AFFINE,(c,-si,padx+w/2-c*cx+si*cy,si,c,pady+h/2-si*cx-c*cy),Image.Resampling.BICUBIC)

def fill(im,c,amount): return Image.blend(im,Image.new('RGB',im.size,c),float(clamp(amount)))
def blur(im,r): return im.filter(ImageFilter.GaussianBlur(max(0,r)))
def shift(im,dx,dy=0,z=1.08): return crop(im,z,dx,dy)
def band(im,dx,dy,rad):
    out=np.zeros_like(arr(im))
    z=1+.04*rad
    for k in np.linspace(-1,1,13):out+=arr(crop(im,z,dx*k*rad,dy*k*rad))/13
    return image(out)
def mask_soft(x,threshold,soft): return ease(clamp((x-threshold)/soft+.5))
def card(base,new,s,dx=0,dy=0,angle=0):
    w,h=base.size; sw=max(1,int(w*s)); sh=max(1,int(h*s))
    paper=Image.new('RGBA',(sw+12,sh+12),(226,219,202,255)); paper.paste(new.resize((sw,sh),Image.Resampling.LANCZOS),(6,6))
    paper=paper.rotate(angle,Image.Resampling.BICUBIC,expand=True)
    x=int((w-paper.width)/2+dx); y=int((h-paper.height)/2+dy)
    result=base.copy(); result.paste(paper,(x,y),paper); return result
def transition(a,b,p,slug,intensity=1,mask=None,anchor_a=(.5,.5),anchor_b=(.5,.5)):
    if p<=0:return a.copy()
    if p>=1:return b.copy()
    w,h=a.size; y,x=np.mgrid[0:h,0:w]; x=x/w; y=y/h
    q=ease(p); m=math.sin(math.pi*p); k=intensity; cut=a if p<.5 else b; f=abs(p-.5)*2
    if slug=='film-shutter':
        edge=.5*m**5; v=((y<edge)|(y>1-edge)).astype(float)
        return image(arr(cut)*(1-v[...,None]*.98*k))
    if slug=='film-gate':
        out=crop(cut,1+.025*m*k,0,math.sin(12*math.pi*p)*m*h*.025*k)
        return fill(out,(15,16,15),.65*m**16*k)
    if slug=='film-burn':
        hot=np.exp(-((x-(p*1.6-.3))/.33)**2-((y-.46)/.9)**2)*m*k
        combo=mixture(a,b,q)
        return image(arr(combo)+hot[...,None]*np.array([.6,.35,.12]))
    if slug=='light-leak':
        flare=np.exp(-((x-(1.1-p*1.2))/.26)**2-((y-.18)/.58)**2)*m*k
        return image(arr(mixture(a,b,q))+flare[...,None]*np.array([.53,.26,.09]))
    if slug=='dark-frame': return fill(cut,(8,10,11),m**9*k)
    if slug=='exposure-ramp': return image(arr(cut)*(1+.42*m**3*k)+.09*m**3*k)
    if slug=='rack-focus':
        return mixture(blur(a,12*q*k*w/640),blur(b,12*(1-q)*k*w/640),q)
    if slug=='defocus-cut': return blur(crop(cut,1+.022*m*k),16*m**4*k*w/640)
    if slug=='whip-pan':
        return band(shift(cut,(-1 if p<.5 else 1)*w*.18*m*k),w*.20,0,m*k)
    if slug=='tilt-sweep':
        return band(shift(cut,0,(-1 if p<.5 else 1)*h*.18*m*k),0,h*.19,m*k)
    if slug=='zoom-in-cut':
        if p<.5:return blur(crop(a,1+.30*ease(p*2)*k),m*2*w/640*k)
        return blur(crop(b,1+.10*(1-ease((p-.5)*2))*k),m*2*w/640*k)
    if slug=='zoom-out-cut':
        if p<.5:return blur(crop(a,1+.05*ease(p*2)*k),m*1.5*w/640*k)
        return blur(crop(b,1+.35*(1-ease((p-.5)*2))*k),m*1.5*w/640*k)
    if slug=='push-through':
        out=crop(cut,1+.26*m*k,0,h*.04*m*k)
        matte=clamp((.25*m*k-x)/.12)*m
        return image(arr(out)*(1-matte[...,None]*.95))
    if slug=='lateral-occlusion':
        pos=q*1.24-.12; matte=np.exp(-((x-pos)/.085)**4)*m*k
        out=mixture(a,b,mask_soft(pos-x,0,.10))
        if mask is not None: matte=matte*mask
        return image(arr(out)*(1-matte[...,None]*.92))
    if slug=='motion-smear':
        return band(cut,w*.10,h*.025,m**2*k)
    if slug=='handheld-settle':
        return crop(cut,1+.032*m*k,math.sin(22*p)*w*.015*m*k,math.cos(19*p)*h*.009*m*k,math.sin(17*p)*m*k*.8)
    if slug=='exclusion-bridge':
        aa,bb=arr(a),arr(b); exc=aa+bb-2*aa*bb
        return image(arr(mixture(a,b,q))*(1-.72*m*k)+exc*.72*m*k)
    if slug=='difference-bridge':
        d=np.abs(arr(a)-arr(b)); return image(arr(mixture(a,b,q))*(1-.65*m*k)+d*.65*m*k)
    if slug in ('luma-shadow','luma-highlight'):
        l=arr(cut).mean(axis=2)
        l=ease(clamp((l-.12)/.65))
        if slug=='luma-shadow': return image(arr(cut)*(1-(1-l[...,None])*.58*m**3*k))
        return image(arr(cut)+l[...,None]*.31*m**3*k)
    if slug=='grain-exchange':
        rng=np.random.default_rng(191); grain=rng.random((h,w))
        return mixture(a,b,mask_soft(q+.45*(grain-.5),.5,.20))
    if slug=='haze-bridge':
        return fill(mixture(blur(a,3*q*k),blur(b,3*(1-q)*k),q),(182,192,187),.30*m*k)
    if slug=='paper-snap':
        if p<.5: return mixture(a,card(a,b,.81,dx=w*(1-ease(p*2)),angle=-3*(1-p*2)*k),ease(clamp(p*7)))
        return mixture(card(a,b,.81+.19*ease((p-.5)*2),angle=0),b,ease((p-.5)*2))
    if slug=='page-curl':
        pos=int((1-q)*w); curl=max(1,int(w*.12*m)); edge=max(0,pos-curl); out=b.copy()
        if edge:out.paste(a.crop((0,0,edge,h)),(0,0))
        # Fold the remaining page into an illuminated curved reverse-side strip.
        span=max(1,min(w-edge,2*curl)); strip=a.crop((edge,0,min(w,max(edge+1,pos+curl)),h)).resize((span,h),Image.Resampling.BICUBIC).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        gradient=np.sin(np.linspace(0,math.pi,span))[None,:,None]; paper=np.array([.86,.82,.72]); folded=arr(strip)*.22+paper*.78; folded*=.54+.46*gradient
        out.paste(image(folded),(edge,0))
        shadow=np.exp(-((x-(edge+span)/w)/.035)**2)*m*.34
        return image(arr(out)*(1-shadow[...,None]))
    if slug=='document-overlay':
        if p<.75: return mixture(a,card(a,b,.78,dx=w*.24*(1-q),dy=h*.25*(1-q),angle=3*(1-q)*k),ease(clamp(p*5)))
        return mixture(card(a,b,.78,angle=0),b,ease((p-.75)*4))
    if slug=='photo-stack':
        return mixture(a,card(a,b,.92,dx=w*.98*(1-q),dy=-h*.23*(1-q),angle=-5*(1-q)*k),ease(clamp(p*7))) if p<.85 else mixture(card(a,b,.92),b,ease((p-.85)/.15))
    if slug=='contact-sheet':
        bg=Image.new('RGB',(w,h),(17,18,18))
        bg=card(bg,a,.84,dx=-q*w,angle=0); bg=card(bg,b,.84,dx=(1-q)*w,angle=0)
        return mixture(a,bg,ease(p*10)) if p<.1 else (mixture(bg,b,ease((p-.9)*10)) if p>.9 else bg)
    if slug=='torn-paper':
        border=1-q+.016*np.sin(y*53)+.010*np.sin(y*157)
        alpha=mask_soft(x-border,0,.015)
        out=arr(mixture(a,b,alpha)); edge=np.exp(-((x-border)/.007)**2)*m
        return image(out*(1-edge[...,None])+np.array([.88,.84,.75])*edge[...,None])
    if slug in DIRECT_CUTS:return cut
    from extended import apply
    return apply(slug,a,b,p,k,mask,anchor_a,anchor_b)
# All cues are original noise-based foley. Gain normalized to a restrained peak, not LUFS.
def sound(slug,duration,cue,total,db=-22,offset=0,mute=False):
    n=round(total*SR); out=np.zeros(n,dtype=np.float64)
    if mute:return out
    rng=np.random.default_rng(sum(ord(c) for c in slug)*451)
    def evt(rel,length,lo,hi,amp,shape='decay'):
        ns=max(8,round(length*SR)); t=np.arange(ns)/SR; u=t/max(length,1e-6)
        noise=sosfilt(butter(2,[lo,hi],fs=SR,btype='bandpass',output='sos'),rng.standard_normal(ns))
        env={'decay':np.exp(-6*u)*np.minimum(1,u*80),'swell':np.sin(np.pi*u)**1.7,'rise':u**2*np.minimum(1,(1-u)*12)}[shape]
        s=noise*env*amp; start=round((cue+offset+rel)*SR); l=max(0,start); r=min(n,start+ns)
        if r>l:out[l:r]+=s[l-start:r-start]
    if slug=='shutter':
        evt(-.014,.09,320,4800,1); evt(.045,.08,280,2900,.65); evt(.016,.15,110,580,.4)
    elif slug in ('gate','film-slide'):
        evt(-.10,.24,220,2200,.58,'swell');evt(0,.04,600,4300,1);evt(.055,.06,320,2000,.45)
    elif slug in ('burn','flicker','grain'):
        evt(-.14,.32,900,6500,.65,'swell');evt(-.02,.025,1400,5800,.38);evt(.075,.05,650,3600,.45)
    elif slug.startswith('lens'):
        evt(-.18,.34,300,1900,.55,'swell');evt(0,.04,550,4300,.84 if slug=='lens' else .42)
    elif slug.startswith('paper') or slug in ('page-turn','photo-place'):
        length=.34 if slug in ('paper-rustle','page-turn','paper-tear') else .12
        evt(-length*.55,length,550,6500,.75,'swell');evt(0,.09,350,3800,.8)
        if slug=='paper-tear':evt(.022,.13,1300,7700,.6,'swell')
        if slug=='photo-place':evt(.04,.06,120,840,.65)
    elif slug in ('muted-tick','action-tap','color-tap','soft-tap'):
        evt(0,.07,180,1600,.8);evt(.005,.028,600,3200,.4)
    elif slug.startswith('reverse'):
        evt(-.23,.23,180,3200,.65,'rise');evt(0,.065,500,2400,.65)
    elif slug in ('lens-plane','aperture','snapshot','soft-mech','glass-click','anchor-tick','register-tick','compare-tick','detail-tick','mount-tick','eyeline-tick','gesture-tap','scale-tick','texture-tick','shape-tick','reaction-soft','return-tick','chapter-soft'):
        evt(-.05,.10,250,1750,.55,'swell');evt(0,.055,350,2800,.7);evt(.028,.07,140,900,.2)
    elif slug in ('weave','projector-gate'):
        evt(-.10,.25,190,2300,.5,'swell');evt(0,.055,420,4100,.85);evt(.04,.065,280,1800,.5)
    elif slug in ('paper-soft','card-fold','desk-rustle','pencil-lift','ink-brush','foreground-brush'):
        evt(-.17,.34,450,5900,.65,'swell');evt(0,.065,210,2800,.6)
    elif slug=='room-tail':
        evt(-.24,.46,130,900,.65,'swell')
    elif slug in ('cloth','cloth-sweep'):
        evt(-.15,.31,160,1400,.75,'swell');evt(0,.07,110,800,.45)
    else:
        length=.29 if slug in ('air-fast','whip') else .44
        low=120 if slug in ('zoom-in','zoom-out','push','low-air') else 350
        high=4200 if slug in ('bright-air','whip','air-fast','vertical-air') else 1800
        evt(-length*.53,length,low,high,.83,'swell')
        evt(-.04,.12,90,560,.22,'swell')
    peak=np.max(np.abs(out))
    # Exact peak per effect. Quiet cuts further attenuated.
    target=10**(db/20)
    if slug in ('muted-tick','action-tap','color-tap','room-tail','eyeline-tick','gesture-tap','direction-air','scale-tick','texture-tick','shape-tick','reaction-soft','return-tick','location-air','chapter-soft'): target*=.45
    if peak:out*=target/peak
    return out
def wav(path,s):
    with wave.open(str(path),'wb') as f:
        f.setnchannels(1);f.setsampwidth(2);f.setframerate(SR);f.writeframes((np.clip(s,-1,1)*32767).astype('<i2').tobytes())
def probe_duration(path):
    return float(sp.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(path)]))
def frames(path,w,h,fps,n,tail=False):
    path=P.Path(path)
    if path.suffix.lower() in ('.png','.jpg','.jpeg','.webp','.bmp','.tiff','.tif'):
        im=Image.open(path).convert('RGB'); scale=max(w/im.width,h/im.height); im=im.resize((round(im.width*scale),round(im.height*scale)),Image.Resampling.LANCZOS); im=im.crop(((im.width-w)//2,(im.height-h)//2,(im.width+w)//2,(im.height+h)//2)); return [im]*n
    duration=probe_duration(path); window=n/fps
    if duration+1/fps<window: raise ValueError(f'{path} needs {window:.3f}s of handles, has {duration:.3f}s')
    start=max(0,duration-window) if tail else 0
    cmd=['ffmpeg','-v','error','-threads','1','-ss',str(start),'-i',str(path),'-an','-vf',f'fps={fps},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1','-frames:v',str(n),'-threads','1','-f','rawvideo','-pix_fmt','rgb24','-']
    raw=sp.check_output(cmd); stride=w*h*3; result=[Image.frombytes('RGB',(w,h),raw[i:i+stride]) for i in range(0,len(raw),stride) if len(raw[i:i+stride])==stride]
    if len(result)<n-1 or not result: raise ValueError(f'Short decode: {len(result)} of {n} frames')
    return (result+[result[-1]])[:n]
def demo(w,h,t,shot):
    # Original stylized editorial landscapes. No real archival source or factual claim.
    base=Image.new('RGB',(w,h),(34,52,54) if shot==0 else (115,103,80)); d=ImageDraw.Draw(base)
    palette=[(115,145,139),(195,184,153)] if shot==0 else [(189,171,131),(82,95,87)]
    for i in range(h):
        v=i/h; d.line((0,i,w,i),fill=tuple(int(palette[0][j]*(1-v)+palette[1][j]*v) for j in range(3)))
    drift=math.sin(t*.7)*w*.013
    cx=w*.57+drift; cy=h*.43; r=h*.18
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(218,202,156) if shot==0 else (238,216,157))
    for i in range(7):
        yy=h*(.57+i*.064); col=tuple(max(0,c-i*7) for c in ((92,111,109) if shot==0 else (121,113,85)))
        points=[(0,h),(0,yy)]+[(j*w/8,yy+math.sin(i*1.7+j*1.33)*h*.045) for j in range(9)]+[(w,h)]
        d.polygon(points,fill=col)
    if shot==0:
        d.rectangle((w*.10,h*.43,w*.29,h*.68),fill=(47,62,62));d.rectangle((w*.16,h*.33,w*.20,h*.5),fill=(47,62,62))
        for j in range(4): d.rectangle((w*(.12+j*.039),h*.48,w*(.14+j*.039),h*.60),fill=(163,168,143))
    else:
        for j in range(5): 
            xx=w*(.10+j*.045);d.line((xx,h*.47,xx,h*.69),fill=(53,62,57),width=max(1,w//180))
        d.polygon([(w*.08,h*.49),(w*.32,h*.49),(w*.20,h*.39)],fill=(68,77,67))
    d.line((0,h*.76,w,h*.76),fill=(197,186,150),width=max(1,w//320))
    rng=np.random.default_rng(20+shot); return image(arr(base)+rng.normal(0,.008,(h,w,1)))
def run(args):
    w,h=args.width,args.height;fps=args.fps; mode=CAT[args.effect]; dur=args.duration or mode['duration']; nx=max(3,round(dur*fps)); hold=max(1,round(args.hold*fps)); total=(nx+hold*2)/fps; cue=(hold+(nx-1)/2)/fps
    if (args.a is None)!=(args.b is None):raise ValueError('Provide both A and B or neither for demo')
    a=frames(args.a,w,h,fps,nx+hold,True) if args.a else [demo(w,h,i/fps,0) for i in range(nx+hold)]
    b=frames(args.b,w,h,fps,nx+hold,False) if args.b else [demo(w,h,i/fps,1) for i in range(nx+hold)]
    mask=None;mask_b=None
    if args.a and args.effect in MASK_REQUIRED and not args.mask and not args.design_only: raise ValueError('This real-media recipe requires --mask or explicit --design-only synthetic matte; verify source object alignment')
    if args.mask:
        if args.effect not in MASK_REQUIRED:raise ValueError('--mask not supported for this recipe')
        mask=np.asarray(Image.open(args.mask).convert('L').resize((w,h)),dtype=float)/255
    if args.mask_b:
        if args.effect not in MASK_REQUIRED or args.effect=='source-occlusion-cut' or args.mask is None: raise ValueError('--mask-b requires --mask and a two-source mask recipe; source-occlusion-cut always uses A foreground')
        mask_b=np.asarray(Image.open(args.mask_b).convert('L').resize((w,h)),dtype=float)/255
    dest=P.Path(args.output);dest.parent.mkdir(parents=True,exist_ok=True)
    snd=sound(mode['sfx'],dur,cue,total,args.sfx_db,args.sfx_offset,args.mute)
    with tempfile.TemporaryDirectory() as td:
        audio=P.Path(td)/'sfx.wav'; wav(audio,snd)
        if args.stem: P.Path(args.stem).parent.mkdir(parents=True,exist_ok=True);wav(args.stem,snd)
        cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(fps),'-i','-','-i',str(audio),'-map','0:v','-map','1:a','-c:v','libx264','-preset','fast','-crf','17','-threads','2','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart',str(dest)]
        proc=sp.Popen(cmd,stdin=sp.PIPE)
        try:
            def emit(f):
                if args.label:
                    f=f.copy();d=ImageDraw.Draw(f); d.rectangle((0,0,w,h*.085),fill=(17,23,23)); font=ImageFont.load_default(size=max(12,w//44)); d.text((w*.025,h*.021),args.effect.replace('-',' ').upper()+'  /  '+mode['sfx'],fill=(235,225,197),font=font)
                proc.stdin.write(f.tobytes())
            for f in a[:hold]:emit(f)
            for j in range(nx):
                aa=a[hold+j];bb=b[j]
                if args.effect=='snapshot-freeze':
                    if 0<j<nx//2: aa=a[hold+min(j,max(1,nx//5))]
                    if nx//2<=j<nx-1: bb=b[max(j, min(nx-2, int(nx*.78)))]
                matte=mask_b if mask_b is not None and j/(nx-1)>=.5 else mask
                f=transition(aa,bb,j/(nx-1),args.effect,1,matte,args.anchor_a,args.anchor_b)
                if args.intensity<1: f=mixture(a[hold+j] if j/(nx-1)<.5 else b[j],f,args.intensity)
                emit(f)
            for f in b[nx:]:emit(f)
        finally:proc.stdin.close()
        if proc.wait():raise RuntimeError('ffmpeg render failed')
    result={'mode':args.effect,'frames':nx+hold*2,'transition_frames':nx,'fps':fps,'duration_s':total,'cue_s':cue,'sfx':mode['sfx'],'sfx_peak_dbfs':float(20*np.log10(max(np.max(np.abs(snd)),1e-12))),'sfx_offset_s':args.sfx_offset,'source_audio':'isolated; not copied or modified','output':str(dest)}
    print(json.dumps(result));return result
def main():
    p=argparse.ArgumentParser();sub=p.add_subparsers(dest='cmd',required=True);sub.add_parser('list');info=sub.add_parser('info');info.add_argument('effect',choices=CAT)
    r=sub.add_parser('render');r.add_argument('effect',choices=CAT);r.add_argument('--a');r.add_argument('--b');r.add_argument('--mask');r.add_argument('--mask-b');r.add_argument('--design-only',action='store_true');r.add_argument('--anchor-a',type=float,nargs=2,default=(.5,.5));r.add_argument('--anchor-b',type=float,nargs=2,default=(.5,.5));r.add_argument('--output',required=True);r.add_argument('--stem');r.add_argument('--duration',type=float);r.add_argument('--hold',type=float,default=.65);r.add_argument('--intensity',type=float,default=1);r.add_argument('--sfx-db',type=float,default=-22);r.add_argument('--sfx-offset',type=float,default=0);r.add_argument('--mute',action='store_true');r.add_argument('--width',type=int,default=960);r.add_argument('--height',type=int,default=540);r.add_argument('--fps',type=int,default=24);r.add_argument('--label',action='store_true')
    a=p.parse_args()
    if a.cmd=='list':print(json.dumps(list(CAT.values()),indent=2));return
    if a.cmd=='info':print(json.dumps(CAT[a.effect],indent=2));return
    if not all(0<=x<=1 for x in (*a.anchor_a,*a.anchor_b)):p.error('anchors normalized 0..1')
    if not 0<=a.intensity<=1 or not -80<=a.sfx_db<=-6 or not 12<=a.fps<=60 or a.width%2 or a.height%2 or min(a.width,a.height)<64 or max(a.width,a.height)>3840 or not .1<= (a.duration or CAT[a.effect]['duration'])<=4 or not .1<=a.hold<=4 or abs(a.sfx_offset)>4: p.error('Invalid settings (see README)')
    run(a)
if __name__=='__main__': main()
