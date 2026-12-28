"""v1.1 transition treatments. Original procedural, no stock assets."""
import math
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
def apply(slug,a,b,p,k,mask,anchor_a,anchor_b):
    # Imported at runtime to keep original API and shared helpers.
    from render import arr,image,mixture,blur,crop,fill,card,clamp,ease
    w,h=a.size;y,x=np.mgrid[0:h,0:w];x=x/w;y=y/h
    q=ease(p);m=math.sin(math.pi*p);cut=a if p<.5 else b
    # smooth, center-peaked pulse; no persistent degradation in holds
    pulse=m**2*k; v=arr(cut);lum=v.mean(axis=2)
    neutral=np.array([.60,.59,.56])
    # fallback design mask only on demo or explicit --design-only
    if mask is None:mask=ease(clamp((.38-np.sqrt(((x-.57)*.8)**2+(y-.46)**2))/.12))
    if slug=='focus-plane-cut':
        plane=.35+(1-q)*.3; focus=np.exp(-((y-plane)/.18)**2)
        return mixture(cut,blur(cut,8*w/640*pulse),(1-focus)*pulse)
    if slug=='aperture-breathe':
        distance=np.sqrt(((x-.5)*1.14)**2+(y-.5)**2);vig=ease(clamp((distance-.24)/.55))*pulse
        return image(v*(1-vig[...,None]*.38))
    if slug=='soft-exposure-dip':return image(v*(1-.38*pulse))
    if slug=='mono-bridge':
        grey=np.repeat(lum[...,None],3,axis=2);return image(v*(1-.86*pulse)+grey*.86*pulse)
    if slug=='white-balance-bridge':
        warmth=(-1 if p<.5 else 1)*pulse;return image(v+warmth*np.array([.07,.015,-.065]))
    if slug=='contrast-settle':return image(v*(1-.24*pulse)+.5*.24*pulse)
    if slug=='highlight-bloom':
        hi=image(np.repeat(ease(clamp((lum-.58)/.38))[...,None],3,axis=2))
        return image(v+arr(blur(hi,12*w/640))*pulse*.22)
    if slug=='halation-bridge':
        hi=ease(clamp((lum-.5)/.48)); halo=np.asarray(Image.fromarray((hi*255).astype('uint8')).filter(ImageFilter.GaussianBlur(5*w/640)),dtype=float)/255
        edge=clamp(halo-hi*.65);return image(v+edge[...,None]*pulse*np.array([.22,.09,.025]))
    if slug=='chromatic-lens-cut':
        dx=max(1,w*.003)*pulse; red=arr(crop(cut,1+.01*pulse,dx,0))[:,:,0]; blue=arr(crop(cut,1+.01*pulse,-dx,0))[:,:,2]
        return image(np.stack([red,v[:,:,1],blue],axis=2))
    if slug=='film-weave':
        return crop(cut,1+.018*pulse,math.sin(9*math.pi*p)*w*.008*pulse,math.sin(6*math.pi*p)*h*.003*pulse)
    if slug=='snapshot-freeze':
        edge=ease(clamp((pulse-.35)/.65));inset=.985-.045*edge
        if pulse<.05:return fill(cut,(223,215,193),.08*pulse)
        return mixture(cut,card(cut,cut,inset),edge)
    if slug=='radial-shutter-zoom':
        z=1+.12*pulse
        result=sum((arr(crop(cut,1+(z-1)*t)) for t in np.linspace(0,1,9)))/9
        return image(result)
    if slug=='roll-settle':
        return crop(cut,1+.022*pulse,0,0,(-1 if p<.5 else 1)*2.6*pulse)
    if slug=='lateral-glide-cut':
        return crop(cut,1+.09*pulse,(-1 if p<.5 else 1)*w*.055*pulse,0)
    if slug=='vertical-rise-cut':
        return crop(cut,1+.09*pulse,0,(-1 if p<.5 else 1)*h*.055*pulse)
    if slug=='parallax-crossover':
        d=(-1 if p<.5 else 1)*w*.045*pulse
        low=crop(cut,1+.022*pulse,-d*.35,0);high=crop(cut,1+.045*pulse,d,0)
        matte=Image.fromarray((mask*255).astype('uint8')).convert('RGB')
        mm=arr(crop(matte,1+.045*pulse,d,0))[:,:,0]
        return mixture(low,high,mm)
    if slug=='focal-anchor-match':
        anchor=anchor_a if p<.5 else anchor_b
        # Match normalized location to center only at midpoint; restore exact input after.
        return crop(cut,1+.07*pulse,(.5-anchor[0])*w*pulse,(.5-anchor[1])*h*pulse)
    if slug=='source-occlusion-cut':
        # Foreground matte from A is in front of actual current A/B. It fades
        # after the cut; caller supplies a true source matte. Demo synthetic.
        d=w*.04*ease(clamp((p-.5)*2))*k
        fg=crop(a,1+.01*pulse,d,0);matte=Image.fromarray((mask*255).astype('uint8')).convert('RGB')
        mm=arr(crop(matte,1+.01*pulse,d,0))[:,:,0]*m**4
        return mixture(cut,fg,mm)
    if slug=='reflection-bridge':
        ghost=arr(crop(b if p<.5 else a,1.045,(-1 if p<.5 else 1)*w*.025*pulse,0))
        band=ease(clamp(1-abs(x-(.3+.35*q))/.52))*pulse*.28
        return image(v*(1-band[...,None])+ghost*band[...,None])
    if slug=='shadow-focus-mask':
        return mixture(cut,blur(cut,8*w/640*pulse),(1-mask)*pulse)
    if slug=='tone-isolation':
        grey=np.repeat(lum[...,None],3,axis=2)
        return image(v+(grey-v)*(1-mask[...,None])*.75*pulse)
    if slug=='registered-overlay-cut':
        # Equal-weight comparison peaks exactly at the cut; use actual aligned sources only.
        return mixture(cut,b if p<.5 else a,.5*pulse)
    if slug=='split-reference-cut':
        # A and B shown at same scale in two equal portrait panels inside a dark matte.
        panels=Image.new('RGB',(w,h),(27,31,30)); margin=max(3,int(w*.025));pw=(w-3*margin)//2;ph=int(h*.81)
        for idx,im in enumerate([a,b]):
            # Fit without cropping source credits in this temporary comparison.
            thumb=im.copy();thumb.thumbnail((pw,ph),Image.Resampling.LANCZOS)
            xx=margin+idx*(pw+margin)+(pw-thumb.width)//2;yy=(h-thumb.height)//2
            panels.paste(thumb,(xx,yy))
        return mixture(cut,panels,ease(clamp(pulse/.72)))
    if slug=='edge-light-wrap':
        mm=Image.fromarray((mask*255).astype('uint8'))
        soft=np.asarray(mm.filter(ImageFilter.GaussianBlur(6*w/640)),dtype=float)/255
        edge=np.abs(soft-mask);return image(v+edge[...,None]*pulse*np.array([.45,.35,.17]))
    if slug=='paper-field-cut':
        field=Image.new('RGB',(w,h),(224,215,194))
        target=card(field,cut,.90-.06*pulse)
        return mixture(cut,target,ease(clamp(pulse/.85)))
    if slug=='projection-strip':
        field=Image.new('RGB',(w,h),(25,25,22)); d=ImageDraw.Draw(field)
        size=.80; dy=q*h*.90
        field=card(field,a,size,0,-dy)
        field=card(field,b,size,0,h*.90-dy)
        d=ImageDraw.Draw(field)
        for j in range(7):
            yy=(j*h/6-dy)%h
            for xx in (w*.02,w*.94):d.rounded_rectangle((xx,yy,xx+w*.035,yy+h*.035),radius=2,fill=(169,164,147))
        return mixture(cut,field,ease(clamp(pulse/.72)))
    if slug=='card-turn':
        field=Image.new('RGB',(w,h),(52,52,46));ratio=max(.035,abs(math.cos(math.pi*p)));cw=max(1,round(w*.90*ratio));ch=int(h*.9)
        # Horizontal foreshortening of physical face, not a generic wipe.
        paper=Image.new('RGB',(cw+4,ch+4),(220,211,190));paper.paste(cut.resize((cw,ch),Image.Resampling.BICUBIC),(2,2));field.paste(paper,((w-paper.width)//2,(h-paper.height)//2))
        return mixture(cut,field,ease(clamp(pulse/.45)))
    if slug=='desk-slide':
        field=Image.new('RGB',(w,h),(72,74,63))
        field=card(field,a,.88,0,-q*h*.94,angle=-.8*q)
        field=card(field,b,.88,0,(1-q)*h*.94,angle=.9*(1-q))
        return mixture(cut,field,ease(clamp(pulse/.65)))
    if slug=='archive-detail-bridge':
        # Centered detail inspection; never claim shared location without source alignment.
        anchor=anchor_a if p<.5 else anchor_b
        return crop(cut,1+.28*pulse,(.5-anchor[0])*w*pulse,(.5-anchor[1])*h*pulse)
    if slug=='annotation-closeout':
        # Original, explicitly illustrative tracing line; never added to archival claim.
        result=cut.copy();d=ImageDraw.Draw(result);length=w*.22*ease(clamp(pulse/.6));yy=h*.82
        d.line((w*.39,yy,w*.39+length,yy),fill=(191,174,128),width=max(1,w//500))
        return result
    if slug=='matte-window-match':
        field=Image.new('RGB',(w,h),(38,43,40));target=card(field,cut,.68+.22*(1-pulse))
        return mixture(cut,target,ease(clamp(pulse/.72)))
    if slug=='ink-paper-bridge':
        # Paper + ink interpretation, visibly graphic, not authentic source color.
        ink=ease(clamp((lum-.18)/.68));look=np.array([.16,.18,.16])[None,None,:]*(1-ink[...,None])+np.array([.92,.88,.77])[None,None,:]*ink[...,None]
        return image(v+(look-v)*pulse*.86)
    raise ValueError(slug)
