# Living panels test: moves the existing panel art. No new character drawing.
import cv2,numpy as np,subprocess,sys
W,H,FPS=1920,1080,30
gx,gy=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
R=lambda s:np.random.default_rng(s)
sm=lambda x:float(np.clip(x,0,1)**2*(3-2*np.clip(x,0,1)))
def ease(t,a,b): return sm((t-a)/(b-a))
def samp(im,x,y,b=cv2.BORDER_REFLECT_101): return cv2.remap(im,np.asarray(x,np.float32),np.asarray(y,np.float32),cv2.INTER_CUBIC if im.dtype==np.uint8 and im.ndim==3 else cv2.INTER_LINEAR,borderMode=b)
def bl(m,s): return cv2.GaussianBlur(m,(0,0),s)
def noise(seed,h,w,sc):
    r=R(seed);o=np.zeros((h,w),np.float32);a=1
    for k in range(4):
        n=r.random((max(2,int(h/sc*2**k)),max(2,int(w/sc*2**k))),np.float32); o+=a*cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC);a*=.5
    return (o-o.min())/(o.max()-o.min())
def shake(t,t0,amp,d=.45):
    u=t-t0
    if u<0 or u>d: return 0,0
    k=amp*(1-u/d)**2; return k*np.sin(u*71+1),k*np.cos(u*59)
def flow(im,x,y,fx,fy,T,t):
    """keep still art streaming: two offset copies slide and cross-fade"""
    a=(t/T)%1;b=(a+.5)%1;wa=1-abs(2*a-1)
    A=samp(im,x-fx*(a-.5),y-fy*(a-.5)).astype(np.float32);B=samp(im,x-fx*(b-.5),y-fy*(b-.5)).astype(np.float32)
    return A*wa+B*(1-wa)
def bits(f,t,seed,n,dirn,spd,col,size,streak,alpha=.8,depth=(1,2.2)):
    r=R(seed);L=np.zeros((H,W,3),np.float32);A=np.zeros((H,W),np.float32);dx,dy=dirn
    for i in range(n):
        z=r.uniform(*depth);x0,y0=r.uniform(-200,W+200),r.uniform(-200,H+200);v=spd*z*r.uniform(.7,1.3);s=size*z*r.uniform(.4,1.2);j=r.uniform(-.12,.12);an=r.uniform(0,6.3);w=r.uniform(-7,7)
        x=(x0+(dx-dy*j)*v*t+200)%(W+400)-200;y=(y0+(dy+dx*j)*v*t+200)%(H+400)-200
        if streak: cv2.line(A,(int(x),int(y)),(int(x-dx*s*streak),int(y-dy*s*streak)),1.,max(1,int(s/5)),cv2.LINE_AA)
        else:
            k=5;q=[(x+s*rr*np.cos(an+w*t+2*np.pi*m/k),y+s*rr*.75*np.sin(an+w*t+2*np.pi*m/k)) for m,rr in enumerate(r.uniform(.5,1,k))]
            cv2.fillPoly(A,[np.array(q,np.int32)],1.,cv2.LINE_AA)
    A=(bl(A,1.1)*alpha)[...,None]; return f*(1-A)+np.array(col,np.float32)*A
def mist(f,N,t,vx,vy,col,k,thr=.5,mask=None):
    h,w=N.shape; n=cv2.remap(N,((gx*.6-vx*t)%w).astype(np.float32),((gy*.6-vy*t)%h).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    a=np.clip((n-thr)/(1-thr),0,1)*k
    if mask is not None:a=a*mask
    return f*(1-a[...,None])+np.array(col,np.float32)*a[...,None]
def tile(n):
    w=n.shape[1]; m=np.concatenate([n,n[:,::-1]],1); return np.concatenate([m,m[::-1]],0)
NZ=tile(noise(3,900,1300,420))
# ---------- shot 1: braced fighters
p1=cv2.imread('v1.png');m1=cv2.imread('m1.png',0).astype(np.float32)/255
h1,w1=m1.shape;Y1,X1=np.mgrid[0:h1,0:w1].astype(np.float32)
soft1=np.maximum(bl(cv2.dilate(m1,np.ones((15,15))),14),m1)
q1=cv2.dilate((m1>.3).astype(np.uint8),np.ones((27,27),np.uint8))
sm1=cv2.resize(p1,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA)
pl1=cv2.resize(cv2.inpaint(sm1,cv2.resize(q1,(sm1.shape[1],sm1.shape[0]),interpolation=cv2.INTER_NEAREST),4,cv2.INPAINT_TELEA),(w1,h1),interpolation=cv2.INTER_CUBIC).astype(np.float32)
qa=bl(q1.astype(np.float32),5)[...,None]; pl1=np.clip(p1*(1-qa)+pl1*qa,0,255).astype(np.uint8)
edge=830*1.1+(w1-X1)*1.44                   # ground line runs from right to lower left
gr=np.clip((Y1-edge)/60,0,1)
fx1=-26*(1-gr)-34*gr; fy1=78*(1-gr)+46*gr
hair1=np.zeros_like(m1)
for (cx,cy,rx,ry) in ((395,585,48,75),(200,870,45,45),(265,1235,45,45),(95,1440,42,42),(770,535,40,40),(655,665,30,45)):
    hair1=np.maximum(hair1,np.exp(-(((X1-cx)/rx)**2+((Y1-cy)/ry)**2)))
def s1(t,D):
    u=ease(t,0,D*.95); w=885-55*ease(t,0,D); h=w*H/W
    sx,sy=shake(t,.0,9,.6); s2=shake(t,3.4,6,.5)
    cx=w1/2-8*np.sin(u*3); cx=np.clip(cx,w/2+3,w1-w/2-3); cy=690+(1290-690)*u
    x=cx+(gx-W/2)*w/W+(sx+s2[0])*.5; y=cy+(gy-H/2)*w/W+sy+s2[1]
    S=samp(soft1,x,y);hh=samp(hair1,x,y)
    sk=(1-np.exp(-t*2.2)); px=26*(1-sk)-7*(u-.5); py=-34*(1-sk)+12*(u-.5)     # skid to a stop, then slow parallax
    x2=x-S*px; y2=y-S*py-S*1.6*np.sin(t*5.2+x*.006)
    x2=x2+hh*(7*np.sin(t*9+y*.05)+3*np.sin(t*15+y*.09)); y2=y2+hh*4*np.sin(t*8+x*.05)
    S=samp(soft1,x2,y2); f=flow(pl1,x,y,samp(fx1,x,y),samp(fy1,x,y),1.1,t)*(1-S[...,None])+samp(p1,x2,y2).astype(np.float32)*S[...,None]
    f=mist(f,NZ,t,-150,170,(196,176,214),.42,.52,1-.75*S)
    f=bits(f,t,1,34,(-.45,.89),620,(38,26,44),11,0,.85)
    g=bits(f,t,2,26,(-.40,.92),1500,(70,70,255),16,9,.55); f=f+(g-f)*(1-.85*S[...,None])
    return f
# ---------- shot 2: close-up
p2=cv2.imread('v2.png');m2=cv2.imread('m2.png',0).astype(np.float32)/255
OX=760; wide=np.zeros((1891,900+OX,3),np.uint8); wide[:,OX:]=p2
strip=p2[:,2:46].astype(np.float32); 
for yy in range(385,460): strip[yy]=strip[460+(460-yy)]             # replace the white corner
strip=np.concatenate([strip,strip[:,::-1]],1)
ext=cv2.resize(strip.astype(np.uint8),(OX+90,1891),interpolation=cv2.INTER_CUBIC).astype(np.float32)
mot=cv2.GaussianBlur(R(8).normal(0,1,(1891,OX+90)).astype(np.float32),(0,0),sigmaX=90,sigmaY=1.4); mot/=mot.std()
ext=np.clip(ext*(1+.10*mot[...,None]),0,255)
ramp=np.clip((np.arange(OX+90)-(OX+8))/60.,0,1)[None,:,None].astype(np.float32)
j=wide[:,:OX+90].astype(np.float32); corner=np.ones((1891,1,1),np.float32)
wide[:,:OX+90]=(ext*(1-ramp)+j*ramp).astype(np.uint8)
cv2.fillPoly(m2,[np.array([(56,690),(120,690),(215,900),(200,992),(172,962),(120,905),(72,800)],np.int32)],1.)
M2=np.zeros(wide.shape[:2],np.float32);M2[:,OX:]=m2
# leftover white corner inside the panel
wc=((wide.min(2)>225)&(np.mgrid[0:1891,0:900+OX][0]<470)&(np.mgrid[0:1891,0:900+OX][1]<OX+260)).astype(np.uint8)
wc=cv2.dilate(wc,np.ones((21,21),np.uint8))*(M2<.5); wide=cv2.inpaint(wide,wc.astype(np.uint8),5,cv2.INPAINT_TELEA)
Y2,X2=np.mgrid[0:1891,0:900+OX].astype(np.float32);PX=X2-OX
S2=np.clip(bl(cv2.dilate(M2,np.ones((5,5))),2.5),0,1)
# background with the head taken out: carry each row of speed lines across
q2=cv2.dilate((M2>.2).astype(np.uint8),np.ones((25,25),np.uint8))
q2[(Y2<475)&(X2>OX-40)&(X2<OX+520)]=1
pl2=wide.astype(np.float32); pink=p2[1235:1330,880:].reshape(-1,3).mean(0)
for yy in range(380,1300):
    c=np.where(q2[yy])[0]
    if not len(c): continue
    a0,b0=c[0],c[-1]+1; L=pl2[yy,max(0,a0-14):a0].mean(0); Rr=pl2[yy,b0:b0+14].mean(0) if b0<pl2.shape[1]-14 else pink*.75+L*.25
    u=np.linspace(0,1,b0-a0)[:,None]; u=u*u*(3-2*u); fill=L*(1-u)+Rr*u; cc=q2[yy,a0:b0]>0; pl2[yy,a0:b0][cc]=fill[cc]
m_=cv2.GaussianBlur(R(9).normal(0,1,pl2.shape[:2]).astype(np.float32),(0,0),sigmaX=70,sigmaY=1.3);m_/=m_.std()
pl2=np.clip(pl2*(1+.13*m_[...,None]*q2[...,None]),0,255).astype(np.uint8)
cn=((Y2<475)&(X2<OX+520)&(M2<.5)); wide[cn]=pl2[cn]
blow=np.clip((PX-560)/240,0,1)*np.clip((760-Y2)/160,0,1)           # hair already blurred by the wind
fx2=80*blow; fy2=3*blow
hairb=np.clip((PX-120)/420,0,1)*np.clip((800-Y2)/180,0,1)*M2; hairb=bl(hairb,14)
G=lambda cx,cy,rx,ry:np.exp(-(((PX-cx)/rx)**2+((Y2-cy)/ry)**2)).astype(np.float32)
bang=G(105,800,50,120); eye=G(232,893,62,30); jaw=G(390,1130,130,85); neck=G(720,1010,170,130)
def text(box): 
    x0,y0,x1,y1=box; return np.clip((170-p2[y0:y1,x0:x1].max(2).astype(np.float32))/110,0,1)
T1=text((125,185,385,252)); T2=text((235,1540,785,1712))
def bubble(f,t,t0,t1,T,cx,cy,rx,ry,ts,seed):
    if t<t0 or t>t1: return f
    u=(t-t0)/.2; k=1+.0*u if u>=1 else (.55+.6*sm(u*1.0) if u<.7 else 1.15-.15*sm((u-.7)/.3)); fade=min(1,(t-t0)/.07,(t1-t)/.12)
    A=np.zeros((H,W),np.float32);r=R(seed+int(t*12)%3)
    j=R(seed)
    n=150
    for i in range(n):
        a=2*np.pi*i/n; L=1.10+.10*r.random(); c,s=np.cos(a),np.sin(a)
        cv2.line(A,(int(cx+rx*k*.99*c),int(cy+ry*k*.99*s)),(int(cx+(rx*(L))*k*c),int(cy+(ry*(L+.05))*k*s)),1.,3,cv2.LINE_AA)
    f=f*(1-(A*fade)[...,None]*.92)
    E=np.zeros((H,W),np.float32);cv2.ellipse(E,(int(cx),int(cy)),(int(rx*k),int(ry*k)),0,0,360,1.,-1,cv2.LINE_AA)
    f=f*(1-(E*fade)[...,None])+255*(E*fade)[...,None]
    s=ts*k;th,tw=T.shape;Mx=np.float32([[s,0,cx-tw*s/2],[0,s,cy-th*s/2]])
    q=cv2.warpAffine(T,Mx,(W,H),flags=cv2.INTER_CUBIC);q=np.clip(q,0,1)*fade
    return f*(1-q[...,None])+np.array((12,10,12),np.float32)*q[...,None]
def s2(t,D):
    u=ease(t,0,D); h=868-70*u; w=h*W/H; sx,sy=shake(t,.0,10,.5); q=shake(t,3.75,7,.5)
    right=OX+888-10*u; cx=right-w/2; cy=392+868/2+18*u
    r1=1.3*np.sin(t*31)+.9*np.sin(t*47)
    x=cx+(gx-W/2)*w/W+(sx+q[0]+r1*.5); y=cy+(gy-H/2)*w/W+(sy+q[1])*.6+r1*.35
    x=np.minimum(x,OX+899)
    s_=lambda m:samp(m,x,y)
    S=s_(S2); edgek=np.clip((OX+895-x)/160,0,1)
    x2=x-S*edgek*(8*np.sin(t*1.5)-4); y2=y-S*(5*np.sin(t*2.1))
    hb=s_(hairb);bg=s_(bang);px=x-OX
    y2=y2-hb*(6*np.sin(px*.009-t*8.5)+1.5*np.sin(px*.022-t*13)); x2=x2-hb*edgek*5*np.sin(px*.01+y*.02-t*7)
    x2=x2-bg*(9*np.sin(t*7.5-y*.012)+3); y2=y2-bg*2*np.sin(t*9)
    sq=.34*np.clip(ease(t,.25,.5)-ease(t,1.7,2.1),0,1)+.30*(ease(t,4.0,4.2)-ease(t,6.8,7.2))   # eye narrows
    y2=y2+s_(eye)*(y-893)*sq/(1-sq*.4)
    cl=ease(t,.2,.4)*(1+.35*np.sin(t*38))*2.6; y2=y2+s_(jaw)*cl
    y2=y2+s_(neck)*3.2*np.sin(t*4.4)
    S=s_(S2)*0+samp(S2,x2,y2); hd=flow(wide,x2,y2,samp(fx2,x2,y2),samp(fy2,x2,y2),.6,t)
    f=flow(pl2,x,y,170.,6.,.5,t)*(1-S[...,None])+hd*S[...,None]
    bgm=1-S
    f0=f; f=bits(f,t,5,60,(1,.045),3300,(40,26,20),26,16,.62,(.8,1.6)); f=f0+(f-f0)*bgm[...,None]
    f=bits(f,t,6,16,(1,.045),3900,(250,240,255),24,18,.38,(1,2))
    g=bits(f,t,7,16,(.99,.10),1300,(48,34,30),8,0,.85); f=f+(g-f)*bgm[...,None]
    f=bubble(f,t,.35,3.6,T1,470,300,330,185,1.95,11)
    f=bubble(f,t,3.85,D+1,T2,425,360,385,235,1.13,12)
    return f
# ---------- shot 3: beam and impact
pl=cv2.imread('plate3.png');p3=cv2.imread('v3.png');h3,w3=pl.shape[:2]
Y3,X3=np.mgrid[0:h3,0:w3].astype(np.float32);IX,IY=735.,1398.
bp=np.zeros((h3,w3),np.uint8);cv2.fillPoly(bp,[(np.array([(-40,250),(690,1290),(660,1310),(-40,890)])*1.043).astype(np.int32)],255)
beam=bl(bp.astype(np.float32)/255,5)
dx,dy=X3-IX,Y3-IY;rr=np.sqrt(dx*dx+dy*dy)+1
k=np.clip(rr/160,0,1); fx3=dx/rr*95*k*(1-beam)+beam*95*.64; fy3=dy/rr*95*k*(1-beam)+beam*95*.77
def sprite(mf):
    a=bl(cv2.imread(mf,0).astype(np.float32)/255,.8);ys,xs=np.where(a>.02);b=(xs.min(),ys.min(),xs.max()+1,ys.max()+1)
    return p3[b[1]:b[3],b[0]:b[2]].astype(np.float32),a[b[1]:b[3],b[0]:b[2]],((b[0]+b[2])/2,(b[1]+b[3])/2)
SA,SB=sprite('sa.png'),sprite('sb.png')
def put(f,sp,cx,cy,s,rot,al):
    im,a,_=sp;h,w=a.shape;M=cv2.getRotationMatrix2D((w/2,h/2),rot,s);M[0,2]+=cx-w/2;M[1,2]+=cy-h/2
    A=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR)*al;I=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return f*(1-A[...,None])+I*A[...,None]
def slam(t,t0): 
    u=(t-t0)/.13; return (None if u<0 else 2.3-1.3*sm(u) if u<1 else 1+.05*np.exp(-(t-t0-.13)*9)*np.cos((t-t0)*40))
TF,TI=.42,1.75
def s3(t,D):
    p=ease(t,TI-.42,TI); w=890-70*(ease(t,0,TI-.4)-p)-0*p-80*ease(t,TI+.1,D)
    a=shake(t,TF,16,.6);b=shake(t,TI,30,.8);c=shake(t,TI+.45,16,.5)
    cx=w3/2+(8*np.sin(t)); cx=np.clip(cx,w/2+2,w3-w/2-2) ; cx=max(cx,min(w3-w/2-2,w3/2+40*ease(t,TI,D))); cy=768+(1432-768)*p
    x=cx+(gx-W/2)*w/W+(a[0]+b[0]+c[0])*.5; y=cy+(gy-H/2)*w/W+a[1]+b[1]+c[1]
    B=samp(beam,x,y)
    f=flow(pl,x,y,samp(fx3,x,y),samp(fy3,x,y),.7,t)
    if t<TF+.2:                                   # before the beam arrives
        g=ease(t,TF,TF+.10); along=(x*.64+y*.77)
        on=np.clip((g*1500-along+150)/60,0,1)*B; dark=f*np.array((.42,.30,.26),np.float32)
        lo=np.array((58,40,30),np.float32)*(.7+.6*samp(cv2.resize(NZ,(w3,h3)),x,y))[...,None]
        pre=dark*(1-B[...,None])+lo*B[...,None]; z=np.clip(on+g*(1-B),0,1)[...,None]; f=pre*(1-z)+f*z
    else:
        f=f+ (B*(26+16*np.sin(t*43)+10*np.sin(t*67)))[...,None]
    if p>0 and p<1:                               # whip down the beam
        n=int(1+110*p*(1-p)*4)|1; f=cv2.blur(f.astype(np.float32),(1,n))
    if t>TI:
        ex=(IX-cx)*W/w+W/2;ey=(IY-cy)*W/w+H/2;d=np.sqrt((gx-ex)**2+(gy-ey)**2)
        rad=(t-TI)*2600; ring=np.exp(-((d-rad)/60)**2)*170*np.exp(-(t-TI)*3); f=f+ring[...,None]
        q=R(21)
        for i in range(70):                       # stones thrown out from the hit
            an=q.uniform(0,6.283);v=q.uniform(250,1500);z=q.uniform(4,19);tt=(t-TI-q.uniform(0,.25)); per=q.uniform(1.1,2.4)
            if tt<0: continue
            tt%=per; e=.12+.88*(1-np.exp(-tt*2.4)); X=ex+np.cos(an)*v*e;Yy=ey+np.sin(an)*v*e*.8+260*tt*tt; ro=an+tt*q.uniform(-9,9)
            pts=[(X+z*m*np.cos(ro+o),Yy+z*m*.8*np.sin(ro+o)) for o,m in ((0,1),(1.3,.7),(2.6,1),(4.2,.75))]
            col=(62,44,34) if i%3 else (255,236,170); f=np.ascontiguousarray(f,np.float32); cv2.fillPoly(f,[np.array(pts,np.int32)],col,cv2.LINE_AA)
    if t>TI:
        gl=np.exp(-(d/(210+25*np.sin(t*29)+18*np.sin(t*51)))**2)*(150+40*np.sin(t*37)); f=f+gl[...,None]*np.array((1,.95,.8),np.float32)
    f=bits(f,t,9,30,(-.64,-.77) if t>TI else (.64,.77),1700,(255,235,160),16,9,.55)
    k=slam(t,TF+.03)
    if k and p<1:
        s=W/w; X=(SA[2][0]-cx)*s+W/2;Yy=(SA[2][1]-cy)*s+H/2; f=put(f,SA,X+a[0]*2,Yy,s*.80*k,0,1)
    k=slam(t,TI+.42)
    if k: f=put(f,SB,520+c[0]*2,600+c[1]*2,1.62*k*(1+.05*(t-TI)/4),0,1)
    fl=max(0,1-abs(t-TF-.05)/.09)*.75+max(0,1-(t-TI)/.22)*(t>=TI)*.95
    return f+(255-f)*min(fl,1)
SH=[(s1,207),(s2,249),(s3,175)]
def frame(n):
    for g,c in SH:
        if n<c: return np.clip(g(n/FPS,c/FPS),0,255).astype(np.uint8)
        n-=c
if __name__=='__main__':
    if sys.argv[1]=='look':
        o=[cv2.resize(frame(int(a)),(640,360),interpolation=cv2.INTER_AREA) for a in sys.argv[3].split(',')]
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(o[i:i+3]) for i in range(0,len(o),3)]))
    else:
        a,b=int(sys.argv[3]),int(sys.argv[4])
        P=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','16','-preset','fast','-pix_fmt','yuv420p',sys.argv[2]],stdin=subprocess.PIPE)
        for n in range(a,b): P.stdin.write(frame(n).tobytes())
        P.stdin.close();P.wait()
