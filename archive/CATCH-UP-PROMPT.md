# Catch-up prompt (paste into another agent)

```
You're picking up Boah's pixel-art book-vs-TV-show video studio. Read before doing anything.

Goal: Room 42-style explainers (book vs its TV/film adaptation, 25-40 min, chaptered) made in pixel/sprite art, produced end to end in code by a reusable studio tool that works for any show. Quality bar: Netflix/Fern-level storytelling and pixel-game smoothness (12 fps animation, easing, anticipation, overshoot). It's part of his plan to own a production company.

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

State as of Dec 17, 2026: the fixed Foundation v3 (tunic over trousers) is the locked standard and the visual-review baseline. Reacher and Dune show packs exist; Dune must be redone to the v3 bar. Waiting on Boah: build v3 sets/lighting/effects as shared templates first (recommended) or script automation first; one palette (68-colour live vs 134-colour candidate); art route (PixelLab, artist, or code only); whether chats and his images may go into GitHub (repo is public).

Rules: original art, scripts and music only (no Room 42, show or book frames or text). Spend nothing (vidIQ credits, paid APIs, PixelLab) without his yes. Don't push large videos to git. Keep passwords, codes and account numbers out of files. Save every new render, note and chat summary into the master folder's matching subfolder and update 00-start-here/README.md.

First reply: in 5 lines, say where the studio stands and what you'd do next, then ask him the open question that blocks you.
```
