import numpy as np
from scipy.signal import butter,sosfilt
def design(S,cues,sched):
    sr=48000
    N=round(S.T*sr)
    vo=np.zeros(N);music=vo.copy();fx=vo.copy()
    rng=np.random.default_rng(73)
    k=S.T/120   # the score was written for the 120 s first cut; its fixed times scale to the film's length
    def add(b,start,y):
     x=int(start*sr);end=min(N,x+len(y));b[x:end]+=y[:end-x]
    def tone(f,a,d,g,b=music,attack=.12):
     t=np.arange(int(sr*d))/sr
     env=np.minimum(1,t/attack)*np.clip(1-t/d,0,1)**1.6
     w=2*np.pi*t*f
     add(b,a,g*env*(np.sin(w)+.34*np.sin(w*2.003)+.12*np.sin(w*3.002)))
    # scored air, distant terminal, hull resonance
    for at in [0,10,20,30,40,50,60,70,80,90,100,110]:
     for j,note in enumerate([0,7,14,15 if at<80 else 16]):
      key=[38,34,38,31,34,33,38,41,34,36,38,38][at//10]
      if at not in [20,30,110]:tone(440*2**((key+note-69)/12),at*k+j*.28,11.4*k,.022,attack=1.8)
      if at in [0,10,40,50,60,70,80,90,100] and j<3:tone(440*2**((key+note+24-69)/12),(at+7.1)*k+j*.61,3.2,.023,attack=.025)
    for at in [cues['s09']-1.5,cues['s33']-1.4,cues['s36']+.12]:
     for k,f in enumerate([98,73.416]):
      tone(f,at+k*.86,2.3,.117,fx,.11);tone(f*1.004,at+k*.86,2.5,.05,fx,.16)
     for k in range(8):tone(1360+k%3*51,at+1.54+k*.062,.15,.021,fx,.004)
    for at in [cues['s12']+1.28,cues['s32']+.12,cues['s32']+.68,cues['s32']+1.21,cues['s32']+1.82,cues['s32']+2.6]:
     t=np.arange(15000)/sr
     add(fx,at,sosfilt(butter(2,[1700,5300],fs=sr,btype='bandpass',output='sos'),rng.normal(size=len(t)))*np.sin(np.pi*t/t[-1])*.04)
    for at in [x*k for x in [10.4,20.2,51,94,110]]:
     t=np.arange(sr*4)/sr
     add(fx,at,sosfilt(butter(2,260,fs=sr,output='sos'),rng.normal(size=len(t)))*np.sin(np.pi*t/4)**2*.25)
    for at in [x*k for x in [16.1,35.2,63.2,70,85.8]]:
     tone(110,at,.32,.09,fx,.003);tone(338,at,.15,.05,fx,.003)
    noise=sosfilt(butter(2,[750,7400],fs=sr,btype='bandpass',output='sos'),rng.normal(size=N))
    rain=noise*np.interp(np.arange(N)/sr,[x*k for x in [0,1,22,24,30,31,49,50,54,55,69,70,78,79,91,94,97,98,107,110,120]],[0,.018,.016,.003,.003,.019,.014,0,0,.015,.014,.002,.002,.013,.013,0,0,.014,.012,0,0])

    for name in ['s02','s19']:
     for k in range(8):S.thud(cues[name]+.22+k*.37,.065)
    for name in ['s05','s14','s20','s25','s28','s31']:S.click(cues[name]+.96,.022,617)
    for name in ['s04','s08','s16','s29','s34']:S.whoosh(cues[name]-.15,.8,.046)
    S.mus[:N]+=music*.78
    S.sfx[:N]+=(fx+rain)*.59
