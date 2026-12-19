SHELVED 2026-12-19. Superseded by docs/cel/STANDARD.md and OVERHAUL-PLAN.md.
# First Print · mechanical pass, creative review open

A nervous apprentice has one chance to print a small bird. The action changes a blank sheet and then changes the face. All art is authored in indexed pixel coordinates. Original synthetic audio, no dialogue. No reference media used in the render. The private Drive review set contains the main MP4, shifted control, original review sheet, plan, frame hashes, measurements and active stems.

## Reproduce from the repository root

```sh
python3 -m pbs build episodes/first_print
python3 -m pbs build episodes/first_print --contact-shift 6
python3 -m pbs.acting_test
```

The existing shot adapter hashes the acting module only for opted-in plans. [Pose helpers](../../pbs/acting.py) provide event-relative exposure, held intervals and blink timing. [Episode](../../episodes/first_print/shots.py) owns the portrait, four finger tracks, opposed thumb, wrist, constrained tool, ink mask and soundtrack. [Regression](../../pbs/acting_test.py) checks native and decoded results. Event shifts here move the whole performance, cuts and notes. Rain stays on the delivery clock.

## Compare by description

|Reference moment|First Print|Judgement|
|---|---|---|
|SEEN · TUESDAY 00:18.292–00:21.208, hands near the face before tool inserts|00:00.000–00:02.800, pupils lead a lean and blink above a workbench|The thought reads from eyes and brow. The reach itself is lost across the cut.|
|SEEN · TUESDAY 00:21.208–00:29.958, grips change with utensil width and load|00:02.800–00:04.600, staggered fingers close on one knob and lift it|One functioning grasp. The thumb remains largely fixed relative to the palm. No hand-to-hand transfer.|
|SEEN · Heroes 01:34.361–01:35.162, separation, near-contact, seated connector|00:06.067–00:07.633, hover, downstroke, pressure and settle|The static base lets pressure read. The long hold risks feeling mechanical.|
|SEEN · TUESDAY 00:59.958–01:07.250, occlusion delays discovery|00:07.833 first red pixels, 00:08.167 full bird|The physical block hides the result. The shadow is a simple ellipse and does not wrap across surfaces.|
|SEEN · TUESDAY 01:07.250–01:09.417, smile and closing eyes|00:09.400–00:13.000, gaze shifts, blink, shoulders and smile settle|Clear reversal at sampled frames. More asymmetry and a connected shoulder-to-wrist angle would strengthen it.|

## Sound evidence

**INFERRED from synthesis and signal inspection.** Native audio was omitted for both returned windows, 0–10 and 10–13 s. No HEARD observations. I cannot judge timbre, masking, emotional timing, rain realism or listening fatigue. No final approval.

|Time|Programmed sound and visual action|Listening question|
|---|---|---|
|0–13 s|Seeded stereo noise under window rain. Short resonant tones begin at 1.367 s.|Does the bed resemble rain or hiss?|
|3.633 / 3.967 s|Two short textured pulses near the grip and departure from the pad.|Are both needed, or does it sound like a double tap?|
|6.500 / 6.567 s|132 Hz noise-edged press at contact and quieter 91 Hz response during compression.|Does this feel like wood on paper? Is the second pulse distracting?|
|7.733 / 7.867 s|Two softer high pulses as pressure releases and ink appears.|Does the release read as tacky paper?|
|8.433 / 8.967 / 10.267 / 10.667 s|Four decaying notes bridge the return to the face.|Does the first note give away relief too soon?|

## Checks on 2026-12-18

- Full 390-frame decode, 1920 × 1080 at 30 fps, 13 seconds, stereo AAC. Native indexed scan used 43 of 134 available colours, at most 38 in one frame. The insert has 80 distinct composite images across 198 delivery frames. The background clock can update faster than the face.
- Contact f195, PCM sample 312000, decoded correlation lag 0 samples. Delayed contact f201, sample 321600, lag 0. Base and shifted insert mean absolute aligned luma difference 0.0000 across 194 decoded frames. Final measurements −14.0 LUFS / −2.3 dBTP and −14.0 / −2.1 respectively.
- A first draft let a shadow cover the mark. During correction a texture loop reused the tool position. The regression now inspects the bottom pixel and ink mask every integer pose from −86 to +86, including occlusion through the press. Only corrected renders are in the review set.
- Main MP4 SHA-256 `f3d3766552f7b758e41964b4076c40ba58ce7ead4ade80b966ccc354eadf87fd`. Shifted control `f358d674069e6d1a2206973474cac205f32d9cd4b1ffee5052fa22622dee316a`.
- Doctor passed with existing font, Python packages and model paths. The model files were cloud placeholders at inspection. Doctor checks existence. No new narration or dependency installation. Baseline timelines used cached cues.
- Foundation v3 five-time sheet byte-identical against eea46e4. Independent picture rebuilds match on all 952 decoded frames. SHA-256 of both FFmpeg framemd5 reports `67cc1e01b112299e8049d0424a7aaeb95b6f6caa85ca1ee788be278c0190535f`. No edits to Foundation v3 or its archive.
- Lemon Ice baseline / +6, Salt Run flat / Three, shot tests and Latch contact tests passed. Three/C++ projection probe maximum difference below 0.000001 px. Review sheet sampled from the decoded final MP4 including the reveal and reaction.
- **Pending** — Kwasi's uninterrupted sound-on review. Follow [the gates](ROADMAP.md). This proof does not establish reference parity or general script-to-acting automation.
