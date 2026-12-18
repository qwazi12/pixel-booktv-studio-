# Catch-up prompt (paste into another agent)

```
## Mission statement (approved by Boah, Dec 17, 2026)

The pixel studio is a code-run video maker that turns any topic into a polished pixel-art video.

- **Purpose:** to let you make pixel-art videos on any subject without drawing or animating by hand, as one production line in your production company.
- **Mission:** you give it a topic and a script, and it builds the whole video in code: voice, sets, characters, lighting, music and the final MP4, with one command.
- **Goal:** game-quality pixel animation, smooth and cinematic, held to the same standard every time, so episodes on any topic can come out on a steady schedule.
- **How it stays topic-free:** sets, characters, palettes and moods are reusable building blocks, and each new subject adds its own pack. Foundation, Reacher and Dune were only tests.
- **What it's modeled on:** your manhwa studio, so it can run as a pipeline from script to posting.

You're picking up Boah's pixel-art video studio, a pixel video maker for any topic. Read before doing anything.

Goal: A general pixel-art video maker for any topic (explainers, stories, recaps, history, business, anything), produced end to end in code by one reusable studio tool. Book-vs-adaptation (Room 42 style) was only the first test format and stays one format among many; nothing in the tool should assume a book, a show or an adaptation. Quality bar: Netflix/Fern-level storytelling and pixel-game smoothness (12 fps animation, easing, anticipation, overshoot). It's part of his plan to own a production company.

Sources, in this order:
1. Master folder (if you're in Boah's Claude project): /mnt/project-files/pixel-studio/
   - 00-start-here/README.md: index of every file
   - decisions-and-open-questions/DECISIONS_AND_OPEN_QUESTIONS.md: decisions, status, open questions, known gaps
   - research/REPOS_AND_REFERENCES.md, research/RULES_style-bible.md, research/pixellab_docs_part1.md and part2.md
   - chats/02-thread-pixel-studio-main.md: the full build thread (Dec 16-17); chats/00, 01, 03, 04 for the rest
   - inputs-from-boah/LINKS.md: every link and file he gave and why
   - videos/foundation-v3/foundation_pixel_v3_standard.mp4: the approved standard look; contact-sheets-and-frames/ to see it without playing video
2. Code: https://github.com/qwazi12/pixel-booktv-studio- (public). Read README.md, docs/RULES.md, studio.json, pbs/, episodes/, shows/. If you only have the repo, archive/ holds the index, catch-up notes, decisions and research summary.
   Build: python -m pbs build episodes/foundation_v3 (needs Python 3.10+, ffmpeg, GNU Unifont, Kokoro model files; run python -m pbs doctor first).

State as of Dec 17, 2026 (21:00 UTC): Boah UNLOCKED v3 ("Unlock v3 we need to improve"); it is no longer the locked standard, though studio.json still names it as the review baseline until an improved v3 is approved. Five improvements were previewed with before/after frames (contact-sheets-and-frames/v3-improvement-previews/): 1 switch to the 134-colour candidate palette (real skin tones), 2 closer framing for a phone, 3 scene light on characters, 4 throne-room props and texture, 5 bigger lit emperors; preview switches live on git branch v3-improve-preview (PBS_PALETTE=candidate, PBS_V3_TRY=light,framing,emperors,throne). Waiting on Boah: which improvements to start, and the palette pick. Reacher and Dune show packs exist; Dune is redone only after the improved v3 is approved. Art route (PixelLab, artist, code only) still open. The repo is public until he makes it private; his screenshots and reference TikToks stay out of git until then.

Rules: original art, scripts and music only (no frames or text taken from other people's videos, shows or books). Spend nothing (vidIQ credits, paid APIs, PixelLab) without his yes. Don't push large videos to git. Keep passwords, codes and account numbers out of files. Save every new render, note and chat summary into the master folder's matching subfolder and update 00-start-here/README.md.

First reply: in 5 lines, say where the studio stands and what you'd do next, then ask him the open question that blocks you.
```

**Later handoff update.** Boah selected the 134-color candidate for this work. The five proposed visual improvements are combined in `episodes/foundation_v3_improved`, backed by shared engine changes. The archived standard remains the review reference until the new candidate is approved. Read [the common handoff](../docs/PRODUCTION_HANDOFF.md) and [the production record](production-record-2026-12-17/README.md). Both agents use the same Drive handoff and GitHub repository. Verify what was actually played and what was sampled.
