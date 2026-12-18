"""Run after rebuild.sh. Supply lead/slow folders for optional speech comparison."""
import csv, itertools, sys, subprocess, json, hashlib
from pathlib import Path
import soundfile as sf
import numpy as np
for path in map(Path, sys.argv[1:]):
    meta=json.loads((path/'cues.json').read_text())
    rows=list(csv.DictReader((path/'frames.tsv').open(),delimiter='\t'))
    mp4=next(path.glob('*.mp4'))
    holds=[len(list(group)) for key,group in itertools.groupby(rows,key=lambda x:x['pose12'])]
    identical=max(len(list(group)) for key,group in itertools.groupby(rows,key=lambda x:x['sha256_native']))
    assert holds==[3,2]*192 and identical<=3
    assert rows[419]['state']=='0' and rows[420]['state']=='1'
    print(path.name,hashlib.sha256(mp4.read_bytes()).hexdigest(),len(rows),'frames, longest identical run',identical)
    for stem in ['dialogue','music','foley','ambience']:
        x,sr=sf.read(path/(stem+'.wav'))
        assert abs(x).max()<.9999;assert x.shape==(sr*32,2)
        if stem=='foley':
            assert abs(x[14*sr:14*sr+480]).max()>.2
            print('foley contact peak in first 10 ms',round(abs(x[14*sr:14*sr+480]).max(),3))
        if stem=='dialogue' and 'line' in meta:
            y,_=sf.read('light.wav')
            n=round(sr*meta['reveal'])
            assert np.max(abs(x[n:n+len(y),0]-y*.29))<.00001
            print('verified second phrase in dialogue stem',n/sr,'s, frame',round(30*n/sr))
    result=subprocess.run(['ffmpeg','-hide_banner','-i',str(mp4),'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True,check=True)
    print(result.stderr.split('Summary:')[-1][:400])
