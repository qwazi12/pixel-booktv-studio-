from pathlib import Path
import json,soundfile as sf,numpy as np,textwrap
def stamp(t):
 n=round(t*1000);return f'00:{n//60000:02}:{n//1000%60:02},{n%1000:03}'
base=Path("build/delivery")
srt=''
for i,row in enumerate(json.loads((base/'schedule.json').read_text())):
 a,r=sf.read(base/(row['id']+'.wav'));start=row['start'];tokens=row['text'].split()
 split=min(range(4,len(tokens)-3),key=lambda j:abs(len(tokens)/2-j)-(5 if tokens[j-1][-1] in '.?' else 0))
 if i==1:split=15
 if i==11:split=7
 ideal=int(len(a)/r*split/len(tokens)*100)
 e=np.abs(a[:len(a)//240*240]).reshape(-1,240).mean(1)
 k=min(range(max(80,ideal-70),min(len(e)-80,ideal+71)),key=lambda j:e[j-4:j+5].mean()+.00004*abs(j-ideal))/100
 for j,phrase in enumerate([' '.join(tokens[:split]),' '.join(tokens[split:])]):
  a1=start+(0 if not j else k);a2=start+(k if not j else len(a)/r+.48)
  srt+=f'{i*2+j+1}\n{stamp(a1)} --> {stamp(a2)}\n{textwrap.fill(phrase,max(30,min(42,len(phrase)//2+5)))}\n\n'
Path('The Last Delivery.srt').write_text(srt)
