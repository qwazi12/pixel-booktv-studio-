# Pixel Studio production record

17 December 2026. Base checkout [589eb32](https://github.com/qwazi12/pixel-booktv-studio-/tree/589eb328176f5aa4f8326789281001a39d25a09c). The Foundation v3 standard is the visual reference. This branch records the work on separate episodes and the later scene proof.

## Inputs and decisions

| Input | How it informed the work |
|---|---|
| Boah’s brief | An adaptable, code-run production line that takes a topic and script through voice, sets, characters, lighting, music and an MP4. It follows the production model of the manhwa studio. Foundation, Dune and Reacher test whether the same pipeline can produce different shows. |
| Audit request | Read the master README and decisions, repo README, rules, studio settings and show packs. Inventory and play every reachable render with sound enabled. Record exact timecodes and distinguish missing sources and sampled reviews. Run doctor and locate existing font and Kokoro files first. Rank fixes, propose a Dune/Reacher shared-template proof and update the master index where reachable. |
| Creation request | Analyze v3’s strengths, weaknesses, resources and workflow. Make an approximately two-minute Foundation video using the 134-color candidate. Exercise original creative judgment. |
| Revision request | Redo against the rules and workflow v3 used. After Boah flagged the quality drop, revisit the actual v3 pictures and correct an illustrative scene. |
| Delivery constraints | Read-only Foundation v3. No paid calls, no video publication and no large video pushes. Later request authorized GitHub storage for the record. |
| Project material | The local master mount was absent during the audit. Read the Drive master README and mirrored decisions, then the repository README, docs/RULES.md, studio.json, archived sources, Foundation episode, Dune and Reacher packs. See the [archive index](../README.md), [decisions](../decisions-and-open-questions/DECISIONS_AND_OPEN_QUESTIONS.md) and [reference link register](../inputs-from-boah/LINKS.md) on this branch. |
| Source renders | Seven originals in [archive/videos](../videos), the Dune first-cut review proxy from the [provided Drive folder](https://drive.google.com/drive/folders/1JHivjj7xRJiXLQqKbdPtmsU0cN44Athp), and two unavailable Dune originals listed by name in the audit. |
| Reusable assets | 134-color candidate with the upstream material ramps, PBS library for sets, pose rigs, camera, compositing and mixing. New episode assets include the freight cast and environments, a brass pump, the blueprint and procedural music and effects. |
| Local dependencies | Python 3.13, FFmpeg, ffprobe, Pillow, NumPy, SciPy and SoundFile. The audit found existing Kokoro model and voice files. Its initial environment lacked the Python Kokoro binding and GNU Unifont. Later production used cached/local Kokoro audio, Menlo for the first explainer and GNU Unifont 16.0.04 for the PBS cut. Exact packages and build directions are in the source folders. Fonts and model weights are inventoried or named as dependencies. |

## Work and outputs

1. **Original render audit.** Ran PBS doctor and checked asset locations. FFplay exited successfully after normal-speed playback of Foundation v1, v2, four v3 versions, Reacher and the Dune first-cut proxy. Audio was enabled. Editorial notes come from sampled picture, complete decoding and signal measurements. The audio output could not be heard in this session. Ran scene, freeze, black, stream-length, loudness and peak checks, recorded exact timecodes and ranked fixes. Proposed two eight-second Dune/Reacher tests using common staging and one roster change. Those proofs remain proposals. The 1080p Dune first cut and second-cut draft remain unavailable. [Audit](deliverables/RENDER-AUDIT-2026-12-17.md) · [Playback and measurement evidence](audit-evidence/)
2. **Foundation 134 explainer.** Wrote a two-minute explanatory script, generated local voice lines, authored coded visuals on the 480 × 270 grid, scored and mixed them, scheduled twelve ten-second beats and encoded a 1080p MP4 with captions. Used authored analogies and distinguished the books from the show. The source references and build instructions are recorded with the episode. The fixed structure had limited character acting. [Source and notes](deliverables/Foundation%20134/)
3. **The Last Delivery first cut.** Wrote an original freight clerk story set on Trantor. The story follows missed grain deliveries and a visitor bound for Terminus, using recurring ship tones and a pump blueprint. Coded custom shots, voice, score and captions. The custom renderer used separate portraits and fixed narration blocks. [Draft source](deliverables/The%20Last%20Delivery/)
4. **The Last Delivery studio cut.** Put the same story through PBS using 36 shots with explicit line, mood and purpose, two cast entries, the shared side and front rigs and the approved candidate palette. Reused twelve local voice lines, timed them from the WAVs, authored a sound plan and used the PBS storyboard, composition, mix, mux, check and review stages. Reworked palette, contrast, silhouettes and titles in isolated rerenders before conforming at frame boundaries. Adjusted process initialization for macOS to restore the right palette and episode data. Left AAC headroom. Verified the two-minute duration and passed ten technical checks. The art review found v3 stronger in blocking, depth, silhouette and motivated light. The regular three-shot-per-line rhythm and the repeated central bay flattened the episode. More light and more measured edge detail did not give the scenes a stronger focus. [Build and scripts](studio-cut/) · [Timecoded comparison](deliverables/The%20Last%20Delivery%20-%20Studio%20Cut/Comparison.md)
5. **Lid reveal proof.** Compared the actual standard at 00:02.930, 00:13.100, 00:25.400 and 00:28.330 to the studio cut at 00:15.530, 00:05.400, 00:08.800 and 01:22.230. Rebuilt the two-shot near 01:20 with a deeper terminal, directional light, cast shadows and a hand following the lid as it exposes the plan. Previewed the action, corrected the elbow bend and moved the clerk clear of the lid. Rendered a 7.600-second proof with 228 frames and reused the corresponding studio mix. Palette check of the native animation used 47 entries from the 134-color candidate with zero out-of-palette source colors. Verified sampled frames and the audio stream. This is a separate clip, with the rest of the two-minute cut unchanged. [Proof source](studio-cut/reveal.py)

## Where to find the files

[Artifact register](ARTIFACTS.tsv) records files found in the desktop master copy, the isolated production work folder and the newly retrieved audit proxy. It includes sizes, SHA-256 when locally available and the path of each file copied into this record. A blank GitHub path identifies locally inventoried material or an intermediate. Python bytecode and desktop metadata were excluded. [Reference render register](ORIGINAL-RENDERS.tsv) covers the archived originals.

The workspace copy is **Desktop → AI Video Editing → Pixel Studio Audit**. The public GitHub branch carries the source and text evidence. Large videos, temporary renders, raw audio, font binaries, original third-party reference files and source ZIPs are held at their recorded locations. The exact saved audio and assets are in the local source ZIPs where packaged. A fresh render can differ from the saved MP4.

| Deliverable | Location under the workspace copy |
|---|---|
| Original audit and image | RENDER-AUDIT-2026-12-17.md and Pixel-Studio-Frame-Comparisons.jpg |
| Two-minute explainer and source package | Foundation 134/Foundation.mp4 and Foundation-134-source.zip |
| First freight story cut | The Last Delivery/temp.mp4 contains picture and audio. The Last Delivery/video.mp4 is the picture-only intermediate. Both are 120 seconds. |
| PBS master, source and captions | The Last Delivery - Studio Cut/The Last Delivery.mp4, Studio source.zip and The Last Delivery.srt |
| Scene proof and frame evidence | The Last Delivery - Studio Cut/Lid reveal/Reveal.mp4, checkreveal.png and Acting.jpg |

For a studio comparison from this checkout, make the reference episode available under the studio working directory using the same checkout’s `episodes/foundation_v3`. The work folder already includes the reference cue and schedule JSON. For narration use the cached WAVs from the local source ZIP or configure PBS_MODELS with the existing Kokoro model and voices. The lid proof uses the completed studio master for its soundtrack. The scene proof command is `PBS_FONT=unifont.otf python3 reveal.py render` from the isolated studio working directory with that master present.

[View the v3 comparison frames](previews/v3-comparison.jpg) and [the four lid-reveal frames](previews/lid-motion.jpg). These are reduced-size copies for GitHub.

The technical checks do not replace screening with sound. The largest production gaps this session exposed were consistent dramatic blocking, a reusable way to attach hands to props, a visual checkpoint against approved v3 shots and a real listening pass. The original episode audit gives the ranked scene-level fixes and acceptance criteria for the shared Dune/Reacher proof.


## Shared Drive and combined v3 candidate

[Full media and source handoff](https://drive.google.com/drive/folders/1hIFSw01vNeO1aSxQOcE7NYVXS_9135uB) · [Verified Drive file register](DRIVE-FILES.tsv) · [Unified repository instructions](../../docs/PRODUCTION_HANDOFF.md).

The five v3 preview improvements were integrated as a separate Foundation candidate episode with shared palette, lighting, framing and prop support. [Combined 1080p preview](https://drive.google.com/file/d/1SUm1MN2z7qV4BfQE5AXI0llpYMafLMwJ/view?usp=drivesdk) · [full comparison image](https://drive.google.com/file/d/1fs39Orqda_WbShyqKqloyC93FSP4MLtx/view?usp=drivesdk) · [repo-size comparison](previews/foundation-v3-five-improvements.jpg). The improved video has 952 frames and reuses the original approved soundtrack. The original v3 file was preserved. The previous two-minute cut has not been re-rendered with the five-preview integration.

Source artifact SHA-256 for the new MP4 is `0699abc17fe2504b059507b5de216f7974f1c5d6b9bcbb6e3d6d26ae94aa28c2`; the full comparison image is `c661dadea2c1de076d102c6d3121e6234df4260fe56a27973c2eb9c4268d0405`.