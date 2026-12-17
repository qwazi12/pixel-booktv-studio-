import os,subprocess,sys
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
for step in ['render.py','mix.py']:
 subprocess.run([sys.executable,step],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i','picture.mp4','-i','mix.wav','-af','volume=-0.55dB','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart','Foundation.mp4'],check=True)
