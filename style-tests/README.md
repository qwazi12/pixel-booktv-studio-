# The Latch • eight ways to time one scene

**Flash warning.** Line has a full-frame light flash at 6.200 s (frame 186, one frame). Skip that version if sensitive. Survival has an intentional dark transition from frames 206 through 209, 6.867–7.000 s.

[Drive screening room](https://drive.google.com/drive/folders/1vfEuHi9X3tIl2IOYI4zgacct2UucFY2d) · [Reference measurements](REFERENCE-SPECS.md) · [Beat 5 comparison](sheets/BEAT-5.png) · [Encoded loudness](logs/decoded.tsv) · [Timing checks](logs/sync.tsv)

**Finding.** One shared renderer can keep the story and cues stable while changing texture, scale, movement cadence and sound. The two clearest wins are the contrasting flight rates in Line and Survival, and the sustained latch pause in Noseworm. It is still easy to recognize the same face, set and staging in every version. This test establishes repeatability. It does not establish visual parity with eight different artists. In the comparison, Foundation v3 still models directional light on the set more convincingly.

[24 alternate films and frame evidence](https://drive.google.com/file/d/1CE6EuF7GGsDvmvD6-EZKtNGV147IhBQ5/view) · [Stereo stems and voice inputs](https://drive.google.com/file/d/10eaH2AI_xmrlqX3p21R6Mkae-5fusoCd/view) · [Drive comparison](https://drive.google.com/file/d/1Y9yaJKKzBgLyJjBn8RDoRCkmqod17KtQ/view)

## Screening order

Play the first link in each row for the 15 s sound-design master without speech. The six stills on each sheet are frames 36, 108, 161, 223, 352 and 437. The two archives in Drive include silent video, narrated and retimed alternatives, stems, presets and logs. The screen comparison below uses frame 352 at 11.733 s and a separate approved Foundation v3 sample at 15 s.

| Style and film | Sheet | What reads | Remaining gap → engine change |
|---|---|---|---|
| [Line](https://drive.google.com/file/d/1jdBTeMmjaBf30uyxxEe9Ty5kMrns9O15/view) ⚠ | [6 frames](sheets/line.png) | Warm graphic contrast, accelerating flight and a stretched streak at 6.133–6.200 | Less perspective distortion and weight than the reference. Add lens-dependent foreshortening and distinct speed poses. |
| [Heroes](https://drive.google.com/file/d/16mMg_3bYsFCp1h0MsYR9aWgmtVNfqnlS/view) | [6 frames](sheets/heroes.png) | Quiet dark walls and discrete warm panes | The interior is shallow. Add depth masks for light leaking behind the door and objects that interrupt it. |
| [TUESDAY](https://drive.google.com/file/d/1eneCsnuUmHW18NF1hAgzk9G85VtyORCL/view) | [6 frames](sheets/tuesday.png) | Warm wood, a larger face, held reaction and readable grip | Fingers close as a group and the wrist lacks weight. Add independent knuckles, contact anchors and eye tracking. |
| [Survival](https://drive.google.com/file/d/1HvU8qgPAn9_GXViggLLFlA9ePRI2BKbZ/view) | [6 frames](sheets/survival.png) | Small silhouette, spare motion and intentional dip before reaction | The shed shrinks with the figure. Give them independent scale and introduce low-angle establishing layouts. |
| [Monito](https://drive.google.com/file/d/1WZoV5Kqo9bQ1-jq1WK8fiHeXCkPk6uPZ/view) | [6 frames](sheets/monito.png) | Cyan arc, longer trail and gold against teal | The lens change can break screen-space velocity. Solve both cameras against one projected tangent and depth-clip the trail. |
| [Orion](https://drive.google.com/file/d/10WzrFqwLVkcDiK_-ekAPCz0M1uXLzfZH/view) | [6 frames](sheets/orion.png) | Locked horizon, quick foliage cadence and changing sky | Sky bands and grass update too uniformly. Add correlated wind fields, cloud shadow and reflected light tracks. |
| [Cosmos](https://drive.google.com/file/d/1ed0K3d_y-SZWmyEhRzNDrU5o7I_jcOHN/view) | [6 frames](sheets/cosmos.png) | Dark field, clear edge highlights, star band and restrained pan | Limited atmospheric depth. Add several independently moving haze planes with light blocked by terrain. |
| [Noseworm](https://drive.google.com/file/d/1i0EckwLf_j_A9LiijvSDwjf8LYxnmuvE/view) | [6 frames](sheets/noseworm.png) | Heavy outline, dry punctuation and 21-frame initial insert hold | Face exaggeration is modest and there is no second comic take. Add asymmetrical expression poses and authored exposure overrides. |

## Drawing rate vs rendered movement

All exports are 450 frames at 30 fps. The source comparison is in [REFERENCE-SPECS](REFERENCE-SPECS.md). The pose clock counts scheduled samples across the 15 s film. The next columns count **distinct visible drawings per second** on isolated camera-neutral layers. The hand window includes deliberate holds and excludes contact sparks. Moth runs from frames 150 to 207 inclusive. A partial first or last exposure can push a short-window rate slightly over the target. The face column is the initial unchanged close-up drawing in frames. The last column counts the longest identical full composite run, including its first frame.

| Style | Target → pose ticks/s | Usual hold at 30 | Hand drawings/s | Moth target → drawings/s | Face hold | Longest identical run | Used colors |
|---|---|---|---|---|---|---|---|
| Line | 15 → 15 | 2 | 10.5 | 25 → 24.83 | 28 | 3 | 27 |
| Heroes | 10 → 10 | 3 | 7 | 12 → 11.90 | 27 | 5 | 31 |
| TUESDAY | 12 → 12 | 2–3 | 8 | 12 → 11.90 | 28 | 7 | 37 |
| Survival | 5 → 5 | 6 | 4 | 10 → 10.34 | 30 | 6 | 27 |
| Monito | 12 → 12 | 2–3 | 8 | 24 → 23.79 | 28 | 4 | 34 |
| Orion | 8 → 8.07 | 3–4 | 6.5 | 24 → 23.79 | 27 | 11 | 37 |
| Cosmos | 8 → 8.07 | 3–4 | 6.5 | 24 → 23.79 | 27 | 10 | 28 |
| Noseworm | 10 → 10 | 3 | 5.5 | 10 → 10.34 | 30 | 12 | 38 |

The 8 Hz clock has one extra update at the 3.6 s contact override. Hand and face hold sequences, wind and door probes, repeated frames and hashes are in [logs](logs). The Line smear flag covers 184–186, with the last frame covered by the flash. Other styles have no authored smear. The CSV pose and wind columns are evaluation times, not proof that each update changed a pixel. Isolated probes replay the indexed rigs before scene grain, spill, foreground occlusion and camera transforms.

## Timing and sound

- 0–2.5 s establishes the unlit lantern, grass and wind. The hand insert starts at 2.5. CONTACT is frame 108 or sample 172800 at 48 kHz. Grip and clack precede the upward latch travel.
- 4.5–7 s opens the shed and releases the moth. The second flight view starts at 5.8. A rising oscillator follows the crossing. Between 7 and 9.5 s the reaction resolves into a smile.
- At 9.5 s the camera locks. The moth approaches the lamp. REVEAL at frame 306 or 10.2 s switches the lamp on and starts the chord. The sky and illuminated materials progress separately. The lamp remains lit for the final 144 frames. The turn starts in beat 6 and footfalls occur at 13.600, 14.033 and 14.467 s.
- Optional local speech places “Every night, I checked the latch.” at 2.5 s and “Tonight, something checked back.” at 12.5 s. The first clip is extended from 87,424 samples to 104,909 samples by tempo adjustment and exact tail fitting. The second stem region is byte-equivalent in the decoded WAVs. The same Foley and picture are reused. No paid voice service was called.
- Original seeded noise, pitched impacts, stereo flight and chord synthesis. The style presets vary register, decay, wind filtering and impact color. This is one score arrangement with different treatments. The WAVs are pre-master stems. Film uses their sum. Speech alternatives use 0.77 × bed plus the corresponding dialogue. All 24 AAC mixes measured −14.0 LUFS after encoding. [Decoded results](logs/decoded.tsv) include peaks and loudness range. The eight silent variants have no audio stream.
- **Decoded sync check.** Normalized matched filters compared the encoded mix to each source stem within ±50 ms of the marker. All 24 contact tests and all 32 phrase tests gave zero measured lag. Music correlation can pick repeated chord cycles up to 48.75 ms later. That peak is ambiguous for a sustained attack. The source chord is scheduled at 10.200 s, but the precise perceived onset needs a listening check.
- **Human listening pending.** Full-stream decode and waveform checks cannot establish timbre or intelligibility. Boah should check the initial ambience, clack against speech at 3.6, flight tone through 7–9.5, warmth of the 10.2 swell and the final footfalls. No uninterrupted visual or sound-on viewing is claimed.

## Rebuild and provenance

Branch style-tests/2026-12-18 starts at c9cf0ea3be5b3f9c01e213dfb5f0066993ff4bfa. All new tracked files are under style-tests. The experiment imports the existing PBS candidate palette and spring, with one new shared scene renderer and shared sound module. It does not replace the production CLI or modify Foundation v3. All artwork is drawn in code. The palette credits are in [the candidate module](../pbs/engine/palette_candidate.py). No reference media is tracked here. The Foundation comparison is from the existing approved project render.

From style-tests run the following with Python 3, NumPy, Pillow, SciPy, SoundFile, FFmpeg and ffprobe. For speech, macOS say with Samantha is used unless the two supplied voice WAVs are in out/voice. PBS doctor found the core libraries, with no configured Kokoro or font in this checkout. Neither is needed to render these tests.

```sh
python3 render.py styles/*.json
python3 audit.py styles/*.json
python3 check_delivery.py
python3 sync.py
python3 compare.py
python3 package.py
python3 split_delivery.py
```

For a single test use `python3 render.py styles/tuesday.json`. Output goes to ignored out/NAME. Files in sheets and logs are regenerated. beats.json records common markers, and scene.py owns the shared choreography. The color slots in each preset map in order to ink and deep shadow (0–1), sky (2–6), dawn (7–11), field (12–15), wood (16–20), coat (21–24), skin (25–28), metal (29–31), lantern (32–35) and moth (36–38). Native indexed frames are enlarged 4× with nearest sampling before H.264 conversion. Lossy video decoding can introduce additional RGB values.

## Ranked shared improvements

1. Author contact poses and expression variants. Make the hand, attached prop and gaze share anchors. Test the turn in profile and three-quarter view.
2. Move from simple material remapping and fixed cast shapes to light sources with real occluders, shadow receivers and separate sky exposure. Start with the doorway.
3. Add per-shot layout and lens controls that preserve object-space trajectories. Give distant figures and buildings independent scale.
4. Separate style-specific mark making from geometry. Add outline taper, larger controlled texture clusters and hand-tuned glints in place of uniform grain.
5. Give the sound designer per-beat orchestration and room responses. Keep contact markers fixed and approve each mix by ear.

![Eight dawn frames and the v3 reference](sheets/BEAT-5.png)
