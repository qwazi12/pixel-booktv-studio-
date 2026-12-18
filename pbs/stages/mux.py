# Stage 5: final file. Two-pass loudness to -14 LUFS / -1.5 dBTP (YouTube's playback level), then picture + sound.
import json, re, subprocess

def run(ep, out=None):
    raw, video = ep.build / 'mix_raw.wav', ep.build / 'video.mp4'
    out = out or ep.build / f'{ep.dir.name}.mp4'
    f = 'loudnorm=I=-14:TP=-2.0:LRA=11'
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(raw), '-af', f + ':print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True)
    m = json.loads(re.findall(r'\{[^{}]*\}', r.stderr)[-1])
    f2 = (f + f":measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
          f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    mix = ep.build / 'mix.wav'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(raw), '-af', f2, '-ar', '48000', str(mix)], check=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(video), '-i', str(mix), '-map', '0:v', '-map', '1:a',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', str(out)], check=True)
    print(f'  final file -> {out}')
    return out
