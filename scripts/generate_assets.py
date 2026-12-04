#!/usr/bin/env python3
"""Generate original local cosmic artwork and a gentle fallback ambience WAV."""
from pathlib import Path
import math, random, wave, struct
from PIL import Image, ImageDraw, ImageFilter
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'static'/'assets'; OUT.mkdir(parents=True,exist_ok=True); random.seed(42)

def galaxy(path, seed, size=(2600,1800)):
    random.seed(seed); w,h=size; im=Image.new('RGB',size); px=im.load()
    # Smooth midnight-purple nebula base with broad color fields.
    for y in range(h):
        for x in range(w):
            nx=(x-w*.52)/w; ny=(y-h*.48)/h
            neb=max(0,1-math.sqrt((nx*1.4)**2+(ny*1.9)**2))
            cloud=max(0,math.sin(x*.006+math.sin(y*.004))*math.cos(y*.009+x*.002))
            noise=random.randrange(0,9)
            px[x,y]=(int(5+19*neb+7*cloud+noise),int(5+7*neb+3*cloud+noise*.5),int(13+23*neb+12*cloud+noise))
    d=ImageDraw.Draw(im,'RGBA')
    for _ in range(2300):
        x=random.randrange(w); y=random.randrange(h); r=random.choices([1,2,3,4],[65,25,8,2])[0]; a=random.randrange(90,240)
        d.ellipse((x-r,y-r,x+r,y+r),fill=(255,220,244,a))
    # softly glowing rose nebula cloud
    glow=Image.new('RGBA',size,(0,0,0,0)); gd=ImageDraw.Draw(glow)
    for i in range(90,0,-1):
        rr=i*10; gd.ellipse((w*.28-rr,h*.46-rr*.45,w*.28+rr,h*.46+rr*.45),fill=(205,66,145,max(1,int(1.1*(90-i)))))
    glow=glow.filter(ImageFilter.GaussianBlur(75)); im=Image.alpha_composite(im.convert('RGBA'),glow).convert('RGB')
    im.save(path,'JPEG',quality=94,optimize=True,progressive=True)

galaxy(OUT/'cosmic-galaxy.jpg',11)
galaxy(OUT/'starlit-nebula.jpg',29,(2400,1800))
galaxy(OUT/'midnight-stars.jpg',51,(2200,1600))
# Large high-detail grain texture keeps the bundled visual pack substantial.
texture=Image.effect_noise((3200,2400),65).convert('RGB')
r,g,b=texture.split()
texture=Image.merge('RGB',(Image.eval(r,lambda v:min(255,int(v*1.25))),Image.eval(g,lambda v:min(255,int(v*1.05))),Image.eval(b,lambda v:min(255,int(v*1.18)))))
texture.save(OUT/'rose-cosmic-grain.jpg','JPEG',quality=96,optimize=True,progressive=True)
# A crisp decorative card background with a subtle grain texture.
w,h=2400,1600; card=Image.new('RGB',(w,h)); p=card.load()
for y in range(h):
    for x in range(w):
        t=x/w; v=random.randrange(-4,5); p[x,y]=(int(17+27*t+v),int(10+9*t+v),int(24+23*t+v))
d=ImageDraw.Draw(card,'RGBA')
for _ in range(1200):
    x=random.randrange(w);y=random.randrange(h);r=random.randrange(1,4);d.ellipse((x-r,y-r,x+r,y+r),fill=(255,160,205,random.randrange(30,120)))
card.save(OUT/'birthday-card-texture.jpg','JPEG',quality=95,optimize=True)
# Gentle synthesized non-musical ambient pad for offline fallback (8 seconds, stereo).
audio=OUT/'audio';audio.mkdir(exist_ok=True); rate=22050; seconds=8
with wave.open(str(audio/'ambient-fallback.wav'),'wb') as wf:
    wf.setnchannels(2);wf.setsampwidth(2);wf.setframerate(rate)
    frames=[]
    for i in range(rate*seconds):
        t=i/rate; fade=min(1,t/.8,(seconds-t)/.8); sample=int(1700*fade*(math.sin(2*math.pi*174.6*t)+.55*math.sin(2*math.pi*220*t)+.3*math.sin(2*math.pi*261.6*t))/1.85)
        frames.append(struct.pack('<hh',sample,sample))
    wf.writeframes(b''.join(frames))
print('Generated artwork and offline ambience in',OUT)

# Legacy decorative texture retained in the asset bundle; no Galaxy page is included.
