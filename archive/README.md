# Pixel Video Studio: archive

## Mission statement (approved by Boah, Dec 17, 2026)

The pixel studio is a code-run video maker that turns any topic into a polished pixel-art video.

- **Purpose:** to let you make pixel-art videos on any subject without drawing or animating by hand, as one production line in your production company.
- **Mission:** you give it a topic and a script, and it builds the whole video in code: voice, sets, characters, lighting, music and the final MP4, with one command.
- **Goal:** game-quality pixel animation, smooth and cinematic, held to the same standard every time, so episodes on any topic can come out on a steady schedule.
- **How it stays topic-free:** sets, characters, palettes and moods are reusable building blocks, and each new subject adds its own pack. Foundation, Reacher and Dune were only tests.
- **What it's modeled on:** your manhwa studio, so it can run as a pipeline from script to posting.

This `archive/` folder in the repo mirrors Boah's master project folder `/mnt/project-files/pixel-studio/` (paths below are relative to it). Held out of this public copy: the two Dune videos (over 100 MB, see VIDEO_LOCATIONS.md), the repo snapshot and bundle (this repo already holds them), and the screenshots and reference videos Boah sent (other people's content; listed in inputs-from-boah/LINKS.md).


Everything about Boah's pixel-art video studio: a pixel video maker for any topic (book vs show was only the first test format). Collected Dec 17, 2026. New pixel studio material goes in this folder from now on.

- Folder: `/mnt/project-files/pixel-studio/`
- Code repo (public): https://github.com/qwazi12/pixel-booktv-studio- (clone: `git clone https://github.com/qwazi12/pixel-booktv-studio-.git`)
- Build a video: `python -m pbs build episodes/foundation_v3` (setup steps in the repo README; needs ffmpeg, GNU Unifont and the Kokoro voice model)
- Google Drive folder "Pixel Studio - Dune test": https://drive.google.com/drive/folders/1JHivjj7xRJiXLQqKbdPtmsU0cN44Athp

## Read in this order
1. `00-start-here/CATCH-UP-PROMPT.md`: paste into another agent.
2. `decisions-and-open-questions/DECISIONS_AND_OPEN_QUESTIONS.md`: what's decided, where the build stands, what waits on Boah.
3. `research/REPOS_AND_REFERENCES.md`: research summary.
4. `chats/02-thread-pixel-studio-main.md`: the main build thread, word for word.
5. `videos/foundation-v3/foundation_pixel_v3_standard.mp4`: the approved standard look.

## What's where
| Folder | Contents |
|---|---|
| `00-start-here/` | This index, the catch-up prompt, the audit of every source searched (`AUDIT.md`). |
| `videos/foundation-v1/` | `foundation_pixel_test.mp4`: first 30 s test (Dec 16). Rejected: no limbs, weak story. |
| `videos/foundation-v2/` | `foundation_pixel_v2.mp4`: rebuild with limbs, walk cycles, camera, Kokoro voice (31.7 s). |
| `videos/foundation-v3/` | `foundation_pixel_v3.mp4` (paper-doll characters, locked palette), `_contrast_fix`, `_fixed` (faces, gestures, legs), `_standard` (tunic over trousers; approved Dec 17, then **unlocked for improvement** the same evening). |
| `videos/reacher-test/` | `reacher_test.mp4`: second-genre test, show pack + templates. |
| `videos/dune-test/` | `dune_test.mp4` (first Dune cut, 1080p, 115 s; Boah disliked it), `dune_test_cut2_draft.mp4` (draft before v3 fixes; not final). |
| `contact-sheets-and-frames/` | Frame sheets for v2, v3, v2 vs v3 fixed, v2/v3/v3-fixed side by side, Reacher, Dune, palette review. `v3-improvement-previews/`: before/after frames for the five proposed v3 improvements (Dec 17, after Boah unlocked v3). |
| `components/` | Art engine tests C1-C8: palette, materials, head, hand, walk, tile, light, moods, paper-doll walk. |
| `source-code/` | `foundation-v1/` and `foundation-v2/` scripts as first made; `foundation-v3-components/`; `repo-snapshot/` (repo at commit d28dc3e); `pixel-booktv-studio-_full-history.bundle` (full git history: `git clone <bundle> pbs`). |
| `storyboards-and-checklists/` | Foundation v2 storyboard and production-ready checklist; Dune storyboard with sources. |
| `research/` | Research summary, style bible (21 rules), PixelLab docs notes (2 parts), session working notes for the build thread and Room 42 breakdown. |
| `chats/` | 00 main-channel pixel messages; 01 Room 42 breakdown thread; 02 main build thread; 03 past-session search excerpts; 04 pixel parts of the production-company plan. |
| `inputs-from-boah/` | `LINKS.md` (every link Boah gave and why), `images/` (TikTok screenshots, palette screenshots), `videos/` (three reference TikToks he sent). |
| `decisions-and-open-questions/` | Decisions, status, open questions, known gaps. |

## Notes
- A copy is on GitHub in `archive/` of qwazi12/pixel-booktv-studio- (commits 549b8f9, fbb44de), with business and personal lines redacted. Not in git: the two Dune videos (over 100 MB) and the screenshots and reference TikToks Boah sent (other people's content) until the repo is private.
- The original copies stay at `/mnt/project-files/videos/pixel-studio/` and `/mnt/project-files/videos/room42-pixel-test/` so earlier chat attachments keep opening. This shared folder doesn't support shortcuts (symlinks), so these are copies.
- Uploads also remain in `/mnt/project-files/uploads/hearth/` under their file ids.
- Videos over 100 MB can't go into a normal GitHub push; they live only here.

## Production record and shared media

- [Complete Dec 17 production record](production-record-2026-12-17/README.md) includes inputs, source snapshots, timecoded audits, comparison previews, verification logs and the 352-file register.
- [Codex and Claude Code handoff](../docs/PRODUCTION_HANDOFF.md) links the Drive master, all available full-resolution references, two-minute cuts, source packages, revised lid reveal and combined five-improvement candidate.
