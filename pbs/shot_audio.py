"""Check final AAC rather than relying on premaster measurements."""
import re
import shutil
import subprocess as sp

def levels(path):
    result=sp.run(['ffmpeg','-hide_banner','-i',path,'-vn','-af','ebur128=peak=true',
                   '-f','null','-'],check=True,capture_output=True,text=True)
    report=result.stderr.split('Summary:')[-1]
    return tuple(map(float,re.findall(r'(?:I:|Peak:)\s+(-?[.\d]+)',report)))

def verify(path):
    loud,peak=levels(path)
    gain=0.
    keep=path.with_name(path.stem+'.within.mp4')
    within=None
    for _ in range(5):
        if loud==-14 and peak<=-1.5:
            keep.unlink(missing_ok=True)
            return {'LUFS':loud,'dBTP':peak}
        if within is None and abs(loud+14)<=.1 and peak<=-1.5:
            # Already inside tolerance. Keep this encode: a further +0.1 dB step can push the AAC true peak
            # over the ceiling on some encoders (FFmpeg 6.1 on Linux), and then the loop never recovers.
            shutil.copyfile(path,keep)
            within=(loud,peak)
        gain+=-14-loud
        audio=f'volume={gain}dB,alimiter=limit=0.70:level=false:latency=true'
        sp.run(['ffmpeg','-v','error','-y','-i',path.parent/'video.mp4',
                '-i',path.parent/'mix.wav','-c:v','copy','-af',audio,'-ar','48000',
                '-c:a','aac','-b:a','192k','-shortest',path],check=True)
        loud,peak=levels(path)
    if (abs(loud+14)>.1 or peak>-1.5) and within:
        shutil.move(keep,path)
        loud,peak=within
    keep.unlink(missing_ok=True)
    if abs(loud+14)>.1 or peak>-1.5:
        raise ValueError(f'AAC outside target: {loud} LUFS / {peak} dBTP')
    return {'LUFS':loud,'dBTP':peak}
