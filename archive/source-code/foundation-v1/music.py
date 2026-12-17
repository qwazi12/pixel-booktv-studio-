# Original chiptune bed: square-wave arpeggio + triangle bass, Am-F-C-G at 100 bpm.
import sys, wave, numpy as np
SR=44100; DUR=30.0; BPM=100; beat=60/BPM
t_all=np.zeros(int(SR*DUR))
def note(f, start, length, kind, vol):
    n=int(SR*length); t=np.arange(n)/SR
    if kind=='sq': w=np.where((t*f)%1<0.25,1.0,-1.0)
    elif kind=='tri': w=2*np.abs(2*((t*f)%1)-1)-1
    else: w=np.sin(2*np.pi*f*t)
    env=np.minimum(1,t/0.005)*np.exp(-t*3.0)
    s=int(SR*start); e=min(len(t_all),s+n)
    if s<len(t_all): t_all[s:e]+= (w*env*vol)[:e-s]
mid=lambda m: 440*2**((m-69)/12)
chords=[(57,[69,72,76]),(53,[65,69,72]),(48,[67,72,76]),(55,[67,71,74])]  # Am F C G (roots, upper triad)
bar=4*beat; b=0; tm=0.0
while tm<DUR:
    root,tri=chords[b%4]
    for q in range(4): note(mid(root-12+(12 if q==2 else 0)), tm+q*beat, beat*0.9,'tri',0.5)
    seq=[0,1,2,1,0,1,2,1] if b%2==0 else [0,2,1,2,0,2,1,2]
    for i,k in enumerate(seq): note(mid(tri[k]+12*(1 if (b//4)%2 else 0)), tm+i*beat/2, beat/2*0.8,'sq',0.22)
    b+=1; tm+=bar
fade=np.ones_like(t_all); n=int(SR*1.2); fade[-n:]=np.linspace(1,0,n); t_all*=fade
t_all/=np.abs(t_all).max()
np.save(sys.argv[1], t_all.astype(np.float32)); print('ok')
