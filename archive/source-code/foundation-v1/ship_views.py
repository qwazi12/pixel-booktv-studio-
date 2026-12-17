# Draw a 4-view sheet (TOP, SIDE, FRONT, BACK) of an original pixel starship.
import sys
import numpy as np
from PIL import Image
L, W, H = 48, 30, 14   # length, width (span), height
OUT = (20, 22, 34); HI=(214,222,232); MID=(150,162,180); SH=(84,94,118); BLUE=(90,200,255); GLOW=(200,245,255); RED=(230,80,70)
def blank(w,h): return np.full((h,w,3),255,np.uint8), np.zeros((h,w),bool)
def put(img,m,x,y,c):
    if 0<=x<img.shape[1] and 0<=y<img.shape[0]: img[y,x]=c; m[y,x]=True
def outline(img,m):
    h,w=m.shape; o=img.copy(); big=np.zeros((h+2,w+2,3),np.uint8)+255
    mm=np.pad(m,1); res=np.pad(img,((1,1),(1,1),(0,0)),constant_values=255)
    for y in range(h+2):
        for x in range(w+2):
            if not mm[y,x] and mm[max(0,y-1):y+2,max(0,x-1):x+2].any(): res[y,x]=OUT
    return res
# TOP: front pointing DOWN. y=0 is the back.
top,tm=blank(W,L)
for y in range(L):
    t=y/(L-1)  # 0 back ->1 nose
    hw = 5 if t<0.75 else max(1,int(5*(1-(t-0.75)/0.25)))
    for x in range(W//2-hw, W//2+hw):
        c = HI if x==W//2-hw else (SH if x==W//2+hw-1 else MID)
        put(top,tm,x,y,c)
    # wings: swept triangle from y=6..26
    if 6<=y<=26:
        span = int((W//2)*(1-(y-6)/20.0))
        for x in range(W//2-hw-span, W//2-hw): put(top,tm,x,y, MID if (x+y)%7 else SH)
        for x in range(W//2+hw, W//2+hw+span): put(top,tm,x,y, MID if (x+y)%7 else SH)
for x in range(W//2-4,W//2+4): put(top,tm,x,0,BLUE); put(top,tm,x,1,GLOW)
for y in range(20,30): put(top,tm,W//2,y,BLUE)   # cockpit stripe
put(top,tm,1,7,RED); put(top,tm,W-2,7,RED)
# SIDE: front pointing LEFT. x=0 nose. y=0 top.
side,sm=blank(L,H)
for x in range(L):
    t=1-x/(L-1)   # 1 nose ->0 back
    hh = 12 if t<0.5 else max(3,int(12*(1-(t-0.5)/0.5*0.75)))
    for y in range(H-hh, H-1):
        c = HI if y==H-hh else (SH if y>=H-3 else MID)
        put(side,sm,x,y,c)
for x in range(12,20): put(side,sm,x,H-hh if False else 6,BLUE)
for y in range(3,12): put(side,sm,L-1,y,GLOW)
for x in range(L): 
    if side[H-2,x].tolist()!=[255,255,255]: put(side,sm,x,H-2,SH)
# FRONT and BACK: width W, height H
def endview(back):
    v,vm=blank(W,H)
    for x in range(W):
        d=abs(x-(W//2-0.5))
        if d<5: top_y=H-12
        else: top_y=H-4
        for y in range(top_y,H-1): put(v,vm,x,y, HI if y==top_y else (SH if y>=H-3 else MID))
    if back:
        for x in range(W//2-4,W//2+4):
            for y in range(H-11,H-3): put(v,vm,x,y, GLOW if (y-(H-11))%3 else BLUE)
    else:
        for x in range(W//2-2,W//2+2): put(v,vm,x,H-9,BLUE)
    return v,vm
front,fm=endview(False); back,bm=endview(True)
views=[outline(top,tm),outline(side,sm),outline(front,fm),outline(back,bm)]
S=8; gap=48
ims=[Image.fromarray(v).resize((v.shape[1]*S,v.shape[0]*S),Image.NEAREST) for v in views]
Wt=sum(i.width for i in ims)+gap*5; Ht=max(i.height for i in ims)+gap*2
sheet=Image.new('RGB',(Wt,Ht),(255,255,255)); x=gap
for i in ims: sheet.paste(i,(x,gap)); x+=i.width+gap
sheet.save(sys.argv[1]); print(sheet.size)
