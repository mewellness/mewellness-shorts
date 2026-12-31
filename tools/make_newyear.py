"""New Year 2027 greeting: 4:5 feed image + 9:16 silent sunrise video."""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
BADGE, OUT = sys.argv[1], sys.argv[2]
G="/usr/share/fonts/truetype/google-fonts/Poppins-"
def f(w,s): return ImageFont.truetype(G+"Bold.ttf" if w!="Medium" else "/usr/share/fonts/opentype/inter/Inter-Medium.otf",s)
GOLD=(246,205,110); WHITE=(255,255,255)
def lerp(a,b,t): return np.array(a,float)*(1-t)+np.array(b,float)*t
def scene(W,H,p,hy=.66):
    """p 0..1: night to sunrise. hy = horizon height."""
    y=np.linspace(0,1,H)[:,None]; x=np.arange(W)[None,:]; Y=np.arange(H)[:,None]
    stops=[0,.35,.55,hy,1]
    night=[(6,16,14),(10,32,27),(16,48,40),(28,74,61),(28,74,61)]
    dawn=[(12,42,36),(24,82,68),(92,128,92),(240,176,92),(240,176,92)]
    cols=[lerp(a,b,p) for a,b in zip(night,dawn)]
    im=np.stack([np.interp(y,stops,[c[i] for c in cols]) for i in range(3)],-1)*np.ones((1,W,1))
    sx=W/2; sy=H*hy+W*(.17-.27*p); r=W*.125
    d=np.sqrt((x-sx)**2+(Y-sy)**2)
    im+= (np.exp(-d/(W*.26))*(.25+.55*p))[...,None]*np.array([255,190,95])
    m=np.clip(r-d,0,1)[...,None]; im=im*(1-m)+m*np.array([255,232,170])
    xs=np.arange(W)/W
    for base,amp,ph,cn,cd in [(0,.018,.4,(24,66,55),(70,112,84)),(.045,.026,2.1,(16,48,40),(34,82,66)),(.105,.03,4.0,(10,32,27),(18,54,45)),(.18,.022,5.3,(6,18,15),(9,30,25))]:
        top=H*(hy+base)+H*amp*(np.sin(xs*5+ph)+.45*np.sin(xs*11+ph*2))
        m=np.clip(Y-top[None,:],0,1)[...,None]; im=im*(1-m)+m*lerp(cn,cd,p)
    n=np.random.default_rng(1).normal(0,1.3,(H,W,1))
    return Image.fromarray(np.clip(im+n,0,255).astype("uint8")).convert("RGBA")
def badge(im,w,cx,y,a=1):
    b=Image.open(BADGE).convert("RGBA"); s=4; h=int(w*b.height/b.width)
    b=b.resize((w,h),Image.LANCZOS)
    m=Image.new("L",(w*s,h*s),0); ImageDraw.Draw(m).rounded_rectangle((3,3,w*s-4,h*s-4),int(w*s*.075),fill=int(255*a))
    b.putalpha(m.resize((w,h),Image.LANCZOS)); im.alpha_composite(b,(int(cx-w/2),int(y)))
def text(im,items,a=1):
    L=Image.new("RGBA",im.size,(0,0,0,0)); d=ImageDraw.Draw(L)
    for t,ft,c,y in items:
        assert d.textlength(t,font=ft)<im.width-110,t
        d.text((im.width/2,y),t,font=ft,fill=c+(int(255*a),),anchor="ma")
    im.alpha_composite(L)
def feed():
    im=scene(1080,1350,1,.70)
    text(im,[("Happy New Year 2027",f("SemiBold",60),GOLD,84),
      ("You don't need",f("Bold",92),WHITE,196),("a new you.",f("Bold",92),WHITE,304),
      ("Just take good care",f("Medium",54),WHITE,452),("of the one you've got.",f("Medium",54),WHITE,524)])
    badge(im,210,540,1158); return im.convert("RGB")
BEATS=[
 [("Happy New Year",f("Bold",104),GOLD)],
 [("Your body carried you",f("SemiBold",72),WHITE),("through every single",f("SemiBold",72),WHITE),("day of 2026.",f("SemiBold",72),WHITE)],
 [("You don't need",f("Bold",96),WHITE),("a new you.",f("Bold",96),WHITE)],
 [("Just take good care",f("SemiBold",78),WHITE),("of the one you've got.",f("SemiBold",78),WHITE)],
 [("One deep breath.",f("SemiBold",78),WHITE),("One early night.",f("SemiBold",78),WHITE),("One walk with",f("SemiBold",78),WHITE),("someone you love.",f("SemiBold",78),WHITE)],
 [("Here's to a kinder,",f("Bold",88),WHITE),("healthier 2027.",f("Bold",88),GOLD),("From all of us at MeWellness",f("Medium",46),WHITE)]]
DUR=[2.4,3.4,2.8,3.2,4.2,4.0]
def video(path):
    W,H,F=1080,1920,30; T=sum(DUR); n=int(T*F)
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(F),"-i","-","-f","lavfi","-i","anullsrc=r=44100:cl=stereo","-shortest","-c:v","libx264","-crf","21","-preset","medium","-pix_fmt","yuv420p","-c:a","aac","-movflags","+faststart",path],stdin=subprocess.PIPE)
    for i in range(n):
        t=i/F; q=min(1,t/(T-3)); q=q*q*(3-2*q)
        im=scene(W,H,.12+.88*q)
        st=0
        for k,D in enumerate(DUR):
            if t<st+D or k==len(DUR)-1: break
            st+=D
        l=t-st; a=1 if k==0 else min(1,l/.45)
        if k<len(DUR)-1: a=min(a,max(0,(st+D-t)/.3))
        lines=BEATS[k]; hs=[ft.size*1.24 for _,ft,_ in lines]; y=640-sum(hs)/2+(1-a)*14
        it=[]
        for (s,ft,c),h in zip(lines,hs): it.append((s,ft,c,y+(26 if ft.size==46 else 0))); y+=h
        text(im,it,a)
        badge(im,250,540,1440)
        p.stdin.write(im.convert("RGB").tobytes())
    p.stdin.close(); assert p.wait()==0
os.makedirs(OUT,exist_ok=True)
feed().save(OUT+"/newyear-2027-feed.jpg",quality=93)
video(OUT+"/newyear-2027.mp4")
