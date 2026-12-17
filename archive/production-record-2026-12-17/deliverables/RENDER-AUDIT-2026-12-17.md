# Pixel Studio | Original render audit • 17 December 2026

**Test the comparison first.** At 00:55.000 Dune removes both parents from the film panel when only their son should be missing. At 00:14.333 Reacher swaps one colleague for another while the conclusion promises an extra ally. Both problems survive a sharper grade or a larger sprite.

[15 matched frames with timecodes](https://drive.google.com/file/d/1xU_nVwPQoeu9G9hVAJUFxvO6xR7p1wCg/view?usp=drivesdk) · [Archive and code at 589eb32](https://github.com/qwazi12/pixel-booktv-studio-/tree/589eb328176f5aa4f8326789281001a39d25a09c) · [Dune review copy](https://drive.google.com/file/d/1XudTq-sUpg9j0xqeMsXdE2saxgbI3OmL/view?usp=drivesdk)

## Coverage and sound

Nine original renders are documented. Seven originals and the separate Dune proxy were available. FFplay ran at normal speed with audio enabled at 25% player volume. All eight runs exited with code 0. Wall times including startup were 119.86 s for the proxy, 30.99 s for v1, 32.40 s for v2, 32.53 / 32.39 / 32.37 / 32.36 s for the four v3 files in table order and 24.20 s for Reacher. The editorial review used sampled frames, including all 36 Dune shots, plus full-stream decoding, cut detection, freeze and black checks, and audio measurements. I could not hear the output. Voice delivery, pronunciation, music masking and perceived sync still require listening. No new build or creative sign-off.

Timecodes are elapsed mm:ss.sss at 30 fps, rounded to milliseconds. LUFS and dBTP are integrated loudness and true peak from FFmpeg EBU R128. The last column locates the largest absolute sample after resampling to 192 kHz, rounded to 1 ms. It is a place to listen, not proof of distortion.

| File | Picture | Playback | LUFS | dBTP | Peak vicinity |
|---|---:|---|---:|---:|---|
| foundation_pixel_test.mp4 | 00:30.000 | Full, mono | −22.0 | −2.5 | 00:01.682 |
| foundation_pixel_v2.mp4 | 00:31.733 | Full, stereo | −14.0 | −1.4 | 00:25.090 |
| foundation_pixel_v3.mp4 | 00:31.733 | Full, stereo | −14.0 | −1.4 | 00:25.090 |
| foundation_pixel_v3_contrast_fix.mp4 | 00:31.733 | Full, stereo | −14.0 | −1.4 | 00:25.090 |
| foundation_pixel_v3_fixed.mp4 | 00:31.733 | Full, stereo | −14.0 | −1.4 | 00:25.090 |
| foundation_pixel_v3_standard.mp4 | 00:31.733 | Full, stereo | −14.0 | −1.4 | 00:25.090 |
| reacher_test.mp4 | 00:23.533 | Full, stereo | −14.1 | −1.4 | 00:00.662 |
| Dune test - book vs films (540p review copy).mp4 | 01:55.300 | Full, stereo proxy | −14.0 | −1.0 | 00:35.676 |
| dune_test.mp4 | ~01:55 per archive | Original unavailable, 288 MB | — | — | — |
| dune_test_cut2_draft.mp4 | Unknown | Unavailable, 282 MB | — | — | — |

The seven GitHub files are 1920×1080 under archive/videos. Both Dune originals are listed under videos/dune-test in the master index. The 960×540 proxy represents cut one only. The three external reference TikToks, stills and component GIFs are outside the episode inventory. No freeze ≥1.5 s on the seven originals or black stretch ≥0.5 s on any played file at the studio thresholds. Stream lengths differ by at most 15 ms. All four v3 soundtracks match after decoding and resampling. V1 sits 8 LU below target.

## Ranked changes

1. **Preserve the people who stay.** Give the shared versus shot a common cast, common marks and one explicit addition, removal or changed action. The viewer should be able to point to the difference with captions hidden. Start with Dune d17 and Reacher r6.
2. **Show a consequence sooner.** Open Dune on Chani turning away or the missing family member. Fold the title into that beat. In Reacher, make the diner arrest legible before the title by having the officer block the exit and Reacher stop.
3. **Frame faces and light the action.** Test the existing front rig before changing it. Keep eyes near the upper third, separate hands from torsos and reserve the highest local contrast for the face or prop. Dim the Dune hall columns and the Reacher station windows behind people.
4. **Time motion to the explanation.** Replace the four Dune holds below with a reveal, reaction or earlier cut. Use a foot plant before a turn. Check both lower and upper shot lengths. The current check only enforces the five-second maximum.
5. **Reconcile mix targets.** Rule 22 specifies −14 LUFS and −1.5 dBTP. pbs/stages/check.py accepts up to −1.0 dBTP. Check the final encoded file and leave AAC headroom. Confirm the Dune peak on the master before changing its mix. Listen at normal speed around the listed peaks and check the narration over each cue.

## Foundation | sampled visual evidence

| Render | Time | Observation and use |
|---|---|---|
| v1 | 00:04.467–00:11.700 | The tiny standing figure, planet, meter and typing compete. At 00:10.500 the body still reads as a single block. Give the forecast one clear visual action. |
| v1 | 00:18.833–00:26.800 | The split takes nearly eight seconds. One ruler versus three at 00:25.500 finally makes the premise visible. Keep that count change and shorten the setup. |
| v2 | 00:02.733, 00:13.100 | The cyan projector motivates the light. The walkers have distinct legs but their dark footwear nearly disappears into the soil. |
| v2 | 00:19.267, 00:28.333 | Purple costume and carpet touch. The later throne composition directs attention well, though the speaker’s arm hangs against his coat. |
| v3 | 00:13.100, 00:19.267, 00:28.333 | Night shading hides both carriers’ arms. Purple still meets purple. The blue speaker recedes into the hall. Keep the depth and change the local values. |
| v3 contrast fix | 00:13.100, 00:19.267, 00:28.333 | Blue and yellow separate the walkers and the red carpet separates the ruler. The long yellow outfit still obscures the stride and draws attention away from the throne. |
| v3 fixed | 00:13.100, 00:28.333 | Blue and green carriers read against the hillside. The extended hand now clears the coat. The long lower garment limits leg separation. |
| v3 standard | 00:13.100, 00:19.267, 00:25.400, 00:28.333 | Trouser gaps, a red runner, a large front portrait and a clear reaching arm make useful reference frames. Faces at night still skew pink. Preserve this file as the read-only comparator. |
| v2 and all v3 | 00:22.533–00:24.867 | The reveal moves from a lit Dawn to the group before the portrait. Reuse the ordered reveal for a changed roster. The matching cut times make this a useful timing comparison. |

## Dune | sampled first-cut proxy

| Time | Evidence | Change to test |
|---|---|---|
| 00:04.333, 00:10.000 | The diagonal worm reads against dusk. The walker’s head meets a dark horizontal ridge. | Keep the diagonal. Move the horizon off the head and preserve sky behind the profile. |
| 00:17.000–00:30.800 | Dune title, Paul split, question card and Kynes setup delay the first specific comparison. | Lead with a visible difference and carry the title over it. |
| 00:31.333, 00:33.867–00:35.400 | Kynes variants are small against the same bright sky. The detector flags a 1.533 s hold. | Match larger portraits at eye level. End on recognition. |
| 00:43.000, 00:43.500–00:45.333 | The same upright pose means two years and weeks. Near-still for 1.833 s. | Advance two seasonal cycles against a short sequence of days on the same axis. |
| 00:49.500, 00:52.667, 00:55.000 | The caption introduces a son, a dark landscape carries the loss, then an empty film panel removes the parents too. | Keep the couple in both panels and isolate the child’s marker on the book side. |
| 01:05.000, 01:07.167, 01:15.667 | Bright columns dominate both confrontations. Alia’s hand extends across empty space. The replacement by Paul depends on remembering the earlier staging. | Match the Baron’s position and cut on the two different actors’ gestures. Give the Baron a readable reaction. |
| 01:29.467–01:31.500 | The Hawat comparison holds for 2.033 s. | Remove his marker on the film side as the edit is explained. |
| 01:35.667, 01:36.833–01:38.433 | Upright Paul on both sides conveys neither collapse nor elapsed time. Near-still for 1.600 s. | Use one recovery pose and two clocks. |
| 01:45.333, 01:48.333, 01:51.000 | Chani’s red silhouette is distinct. Her profile gives little evidence of doubt. The final change in distance and facing conveys more. | Move the turn earlier, then hold the separation before the end card at 01:52.700. |

The four near-still intervals use FFmpeg freezedetect at n=0.001 and d=1.5. Compression can suppress small changes. Verify against the 1080p source.

## Reacher | sampled original

| Time | Evidence | Change to test |
|---|---|---|
| 00:02.000–00:03.133 | A legible stride lasts only 1.133 s after the empty road. | Begin the walk during the pan and land the final foot before cutting. |
| 00:03.867, 00:05.833 | The pointing arm separates, but the orange wall and floor stripes dominate. Two people facing off could be talking. | Dim the back wall, break the stripes behind the shoes and stage a stop or surrender. |
| 00:08.500, 00:17.667, 00:19.300 | Both portraits sit at the bottom edge. Neagley’s name sits over the window texture. | Check the current bust crop against standard 00:25.400. Put the name over a quiet field. |
| 00:11.833, 00:14.333, 00:16.267 | Three investigators become two per side. Finlay is replaced by Neagley. Her raised arm helps identify her, but the count stays equal. | Retain Reacher, Finlay and Roscoe. Add Neagley on TV only. |
| 00:19.633–00:23.533 | The final card states the payoff for 3.9 s after the comparison has gone. | Carry the payoff over the four-person group, then shorten the card. |

## Proposed proof | two eight-second excerpts

Use a separate test folder and the same shared templates for both packs. No Foundation changes. The archived pictures predate current improvements. pbs/templates.py already has FIG=2.0, front_char closeups and optional rims. Render those defaults first when preflight is ready. Only change what still fails.

| Proof time | Dune d15–d17 | Reacher r5–r6b |
|---|---|---|
| 00:00–00:02 | Establish both parents in the sietch. | Establish the three investigators in the station. |
| 00:02–00:06 | Match both panels. Reveal a small bundle only on the book side. Keep both parents in place. | Match the trio. Bring Neagley into the open position on the show side and let her plant a foot. |
| 00:06–00:08 | Hold the difference and show a parent’s reaction. | Hold the count, then cut to Neagley’s front portrait. |

Implement common positions and per-side changes as data in versus/_panel. Use a shared reveal time for pose, light and sound. Current autoscore reads top-level figures for gesture hits, while versus stores figures under left and right. Check each panel cue once and avoid doubling the hit. Keep Dune’s minor score and Reacher’s blues score. Use separate processes for the candidate and live palettes so one pack cannot affect the other. No palette decision is implied.

**Pass criteria.** At phone size with labels and sound off, a viewer should identify what changed and who stayed. Check silhouettes at anticipation, contact and settle. Target about 100 native pixels per standing adult on the 480×270 canvas, 15 L* between materials and 18 L* against the set. Check 12 drawings/s and 30 fps camera motion. Compare both proofs row by row with the archived standard via pbs review using a separate workspace. Verify shot lengths of 2–5 s, peak ≤−1.5 dBTP after encoding, −14 LUFS and a real listening pass. These are proposed tests. No proof was rendered.

## Environment and provenance

Read the Drive master README, mirrored decisions including the 20:49 update, repository README, docs/RULES.md, studio.json, both show packs, episode data and archive locations. The local /mnt/project-files/pixel-studio mount was absent. The later decision permits future improvement. This audit kept Foundation v3 read-only.

The Mac has Python 3.13 but no python command on PATH. A temporary python alias to the existing interpreter ran python -m pbs doctor in the checkout with PBS_MODELS pointed at the existing V2Manhwa/local_data/models/kokoro-v1 folder. Both kokoro-v1.0.onnx and voices-v1.0.bin were found. FFmpeg, FFprobe, NumPy, PIL, SciPy and SoundFile passed. GNU Unifont and kokoro_onnx were missing in that environment. No install, model download, paid call, publication or Git push.
