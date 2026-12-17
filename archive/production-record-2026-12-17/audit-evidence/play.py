from pathlib import Path
import subprocess as sp,time
def play(f):
 t=time.monotonic()
 with open("play.log","a") as log:
  print(f,"start",file=log,flush=True)
  a=sp.run(["ffplay","-autoexit","-nostats","-loglevel","warning","-x","640","-y","360","-volume","25",str(f)],stderr=log)
  print(f,a.returncode,round(time.monotonic()-t,2),file=log,flush=True)
play("dune.mp4")
for f in sorted(Path("repo/archive/videos").rglob("*.mp4")):play(f)
