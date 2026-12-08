"""Genera un fondo original de pinceladas en remolino (estilo postimpresionista)
con la paleta del tema Retail. Salida: assets/fondo_vangogh.png (1920x1080)."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import math, sys

W, H = 1920, 1080
rng = np.random.default_rng(7)
PAL = [(11,42,74),(15,52,90),(21,70,115),(31,78,121),(38,100,150),(46,134,193),(23,165,137),(245,176,65)]
W_PAL = [0.30,0.26,0.20,0.12,0.07,0.035,0.01,0.005]
centers = [(0.22,0.28,260,1),(0.74,0.62,320,-1),(0.52,0.12,200,1),(0.9,0.2,180,-1),(0.1,0.85,220,-1)]

def angle(x, y):
    a = 0.35*math.sin(x/230)+0.35*math.cos(y/170)
    for cx,cy,r,s in centers:
        dx,dy = x-cx*W, y-cy*H
        d = math.hypot(dx,dy)+1e-6
        k = math.exp(-(d/(r*1.6))**2)
        a += k*(math.atan2(dy,dx)+s*math.pi/2 - a)*0.9
    return a

base = Image.new("RGB",(W,H),PAL[0])
dr = ImageDraw.Draw(base,"RGBA")
for layer,(n,wid,ln) in enumerate([(9000,16,70),(14000,10,50),(14000,6,34)]):
    for _ in range(n):
        x,y = rng.uniform(0,W), rng.uniform(0,H)
        i = rng.choice(len(PAL),p=np.array(W_PAL)/sum(W_PAL))
        # zona alta algo más clara, inferior más oscura (legibilidad)
        c = PAL[i]; shade = 0.85+0.3*(1-y/H)*rng.uniform(.5,1)
        c = tuple(min(255,int(v*shade)) for v in c)
        pts=[(x,y)]; px,py=x,y
        for _s in range(int(ln/6)):
            a = angle(px,py)+rng.normal(0,0.05)
            px += 6*math.cos(a); py += 6*math.sin(a); pts.append((px,py))
        dr.line(pts,fill=c+(215,),width=int(wid*rng.uniform(.7,1.2)),joint="curve")
# estrellas ámbar sutiles (halo)
glow = Image.new("RGBA",(W,H),(0,0,0,0)); g=ImageDraw.Draw(glow)
for sx,sy,r in [(1560,150,34),(1700,260,22),(1380,90,18),(250,170,20)]:
    for k in range(6,0,-1):
        g.ellipse((sx-r*k/2,sy-r*k/2,sx+r*k/2,sy+r*k/2),fill=(245,176,65,int(26/k*3)))
    g.ellipse((sx-r/3,sy-r/3,sx+r/3,sy+r/3),fill=(255,214,130,235))
base = Image.alpha_composite(base.convert("RGBA"),glow).convert("RGB")
base = base.filter(ImageFilter.GaussianBlur(0.8))
# velo azul noche para contraste con visuales y texto
veil = Image.new("RGB",(W,H),(11,42,74))
Image.blend(base,veil,0.35).save(sys.argv[1] if len(sys.argv)>1 else "assets/fondo_vangogh.png",optimize=True)
