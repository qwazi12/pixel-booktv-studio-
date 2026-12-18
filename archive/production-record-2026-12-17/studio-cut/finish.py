import subprocess as sp,os
from pathlib import Path
os.environ['PBS_FONT']='unifont.otf'
os.environ['OPENBLAS_NUM_THREADS']='1'
def call(*a):sp.run(a,check=True)
call('python3','conform.py')
call('python3','-m','pbs','build','episodes/delivery','--stages','mux')
call('ffmpeg','-v','error','-y','-i','build/delivery/delivery.mp4','-i','The Last Delivery.srt','-map','0:v','-map','0:a','-map','1:s','-c','copy','-c:s','mov_text','-metadata:s:s:0','language=eng','-disposition:s:0','0','-movflags','+faststart','The Last Delivery.mp4')
call('python3','compare.py')
call('python3','-m','pbs','build','episodes/delivery','--stages','check')
