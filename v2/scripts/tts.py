import sys, json, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro(sys.argv[1], sys.argv[2]); voice = sys.argv[3]; speed = float(sys.argv[4])
L = json.load(open(sys.argv[5]))
tot = 0
for l in L:
    a, sr = k.create(l['text'], voice=voice, speed=speed, lang='en-us' if voice[0]=='a' else 'en-gb')
    sf.write(f"{l['id']}.wav", a, sr); d = len(a)/sr; tot += d
    print(l['id'], round(d,2))
print('total', round(tot,2), 'sr', sr)
