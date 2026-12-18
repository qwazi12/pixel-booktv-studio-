"""Full-stream decode checks and post-codec level verification."""
import json,subprocess as sp,hashlib
from pathlib import Path
from render import levels
from concurrent.futures import ThreadPoolExecutor
def check(f):
 k=f.stem;name=f.parent.name
 expected=json.loads(Path('logs',name+'.json').read_text())
 assert hashlib.sha256(f.read_bytes()).hexdigest()==expected['sha256'][k]
 sp.run(['ffmpeg','-xerror','-v','error','-threads','2','-i',f,'-f','null','-'],check=True)
 stats=levels(f) if k!='silent' else []
 if stats:
  assert stats==expected[k] and stats[2]<=-1.5 and stats[0]==-14,(f,stats)
 return [name,k,*stats]
with ThreadPoolExecutor(2) as pool:
 rows=list(pool.map(check,sorted(Path('out').glob('*/*.mp4'))))
assert len(rows)==32
Path('logs/decoded.tsv').write_text('style\tversion\tLUFS\tLRA_LU\tdBTP\n'+''.join('\t'.join(map(str,r))+'\n' for r in rows))
