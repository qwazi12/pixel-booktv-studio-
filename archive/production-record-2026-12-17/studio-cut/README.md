# The Last Delivery • Pixel Studio cut

An original 120-second freight-terminal story in the setting of Foundation. The clerk, the visitor and the incident are fictional. This project uses the 134-color candidate selected by Boah. It leaves the Foundation v3 episode and original render alone.

## Rebuild

Use Python 3.10 or later, the dependencies in requirements.txt and FFmpeg with ffprobe. Run the following from the extracted folder. Put GNU Unifont 16.0.04 at the root as unifont.otf. The font used here is available [from Unifoundry](https://unifoundry.com/pub/unifont/unifont-16.0.04/font-builds/unifont-16.0.04.otf). The WAV files and their PBS cache are included. For new lines, set PBS_MODELS to a directory containing kokoro-v1.0.onnx and voices-v1.0.bin.

```sh
export PBS_FONT="$PWD/unifont.otf"
python3 -m pbs build episodes/delivery --workers 4
python3 -m pbs storyboard episodes/delivery
python3 captions.py
```

The build outputs build/delivery/delivery.mp4. To mux the optional captions, run the following.

```sh
ffmpeg -i build/delivery/delivery.mp4 -i "The Last Delivery.srt" -map 0:v -map 0:a -map 1:s -c copy -c:s mov_text -metadata:s:s:0 language=eng -disposition:s:0 0 -movflags +faststart "The Last Delivery.mp4"
```

For the baseline comparison use `python3 -m pbs review episodes/delivery --against episodes/foundation_v3`. The package includes a separate copy of the reference episode for measurement. The baseline cues come from the archived Foundation schedule in archive/source-code/foundation-v2, which matches the v3 cut timings. No Foundation build is needed. The separate comparison image uses the archived standard MP4 itself.

## How the episode works

- episodes/delivery/episode.json lists 36 shots, each tied to a voice line, purpose and mood. prepare.py sets the gaps and cue offsets from the supplied audio. After changing narration, regenerate the audio and run prepare.py again to recalculate a two-minute schedule for the same 12 lines.
- shows/freight/show.json holds the two cast entries and candidate palette. shots.py uses the shared Character and front_char rigs, plus custom drawings, camera moves and atmospheric lighting. The palette is enforced for source art. Lighting, anti-aliasing, grain and H.264 create additional composite colors.
- sound.py supplies the horn, rain, radio cues, ship engines and score to the regular studio mix stage. The 12 lines use the local Kokoro af_heart voice. The subtitle file estimates phrase boundaries from pauses.
- The isolated PBS engine copy comes from qwazi12/pixel-booktv-studio- at 589eb32. The worker pool initializes the episode and restores the requested palette for each macOS process. The mix reserves 0.5 dB of extra peak headroom. The original repository is unchanged.
- The delivered cut includes revised shots rendered with PBS and conformed at their native frame boundaries before the studio mux and check stages. A fresh build renders those revisions directly, so encoded bytes may differ.
