# Research summary: repos, references and benchmarks (Dec 15-17, 2026)

Full detail: task-notes/*.md here and ../chats/. Star counts as read on Dec 16, 2026.

## Room 42 (the format to learn from)
- Channel @Room42official, Canada, 11 videos, ~4K subs, ~1.09M total views (Dec 15). Book vs TV adaptation explainers, 25-40 min, near-daily lately.
- Views: Death's End 426K, Dark Forest 212K, Foundation Bk1 147K, Redemption of Time 112K, Neuromancer 64K, Mule 56K, Ball Lightning 51K, Foundation Bk3 25K, Marvel Doomsday 5.7K (off-niche flop).
- Script: cold-open character tease, scope + runtime, show-vs-book name mapping, season date hook, ~14 chapters of 2-3 min, analogies, subscribe joke tied to story, outro callback. ~150 wpm.
- Look: flat vector 2D, round-head characters, pastel geometric backgrounds, chapter title cards, lower-third fact cards, UI pop-ins. Shot every 1.8-2.7 s; ~58% of mid-video samples are static holds. Recurring viewer-on-couch device, "THE SHOW" badge.
- Likely code-drawn scenes + AI narration (inference, not confirmed).

## Fern (cinematic benchmark)
- "The CIA's Most Valuable Spy": avg shot 2.3 s (intro), 5.6 s (explainer), 2.5 s (late). Graded archival + CRT/scanline, 3D renders, maps, interviews, grain.

## Pixel animation benchmark (Boah's link, Pixel Overload)
- 12 fps animation ("on twos"), ~7.5-9.3 unique drawings/s. Plan motion with primitive shapes per limb; chain-of-dots follow for cloth; arcs; ease in/out; anticipation, smear, secondary motion, overshoot; sub-pixel idles; exaggerate.
- Slynyrd walk: 8 frames (contact, down, pass, swing x2), head bob as triangle wave. Idle 2-6 frames @4-8 fps, walk 6-8 @10-12 fps.
- HD-2D: sprites in 3D/parallax sets, point lights, shadows, tilt-shift, bloom, fog, particles.

## Repos from the Claude skills TikTok (nocode.joshua)
1. mankidev/antialgorithm (~1.5k, MIT): stops generic first ideas for names, hooks, thumbnails.
2. scrolltide/ai-studio-skill (~1.5k, licence not detected): scroll-animated websites.
3. Aaryan1524/Visualize (~2.1k, MIT): one line to a 3D cutaway explainer.
4. Claude Shorts: likely fahniazz/claude-shorts-skills (808, MIT) on mromidev/claude-animated-shorts (~7.1k, MIT). Unconfirmed.
5. danielwh2/sprite-stacking (~2.5k, MIT): fake-3D rotatable sprites. Used for the Foundation starship; renderer vendored in the repo with its licence.
- From a comment: lemomo-ai/lemo-opuscar (~30k, licence unclear): 99 code-made film styles; "pixel-rpg" (320x180, indexed palette, text boxes, portraits) and "hd-2d". Reference only.
- Also found: patch-gg/pixelfx (~13k, MIT, 244 pixel effects), Azure12355/weilanx-claude-videos (~314, MIT, Remotion explainers with pixel kit).
- TikTok's own style: 9:16 split screen (cream demo panel top, talking head bottom), mono all-caps keyword pill, sentence captions, terracotta numerals, owner/repo pill, ~73 s.

## Voice, palette, art routes
- Voice: Kokoro (Apache-2.0), voice bm_george; models from GitHub releases (Hugging Face blocked in the cloud). v1 used espeak-ng.
- Palette: Resurrect 64 (Kerrie Lake) + 4 Apollo deep darks (AdamCYounis) = 68 colours, 25 material ramps, moods as palette swaps. Candidate 134-colour palette used for Dune. Lospec pages carry a noai tag; Pixilart palettes page refuses automated reading.
- PixelLab: ~$12 / $29-35 / $50 per month, free trial 40 generations, backgrounds max 400x400 (Sep 2026 review). Docs notes in pixellab_docs_part1/2.md.
- Freelance pixel art: about $20-200+ per asset (RocketBrush, Aug 2025).
- Render cost estimate: ~9 min of render per video minute on 4 vCPU; ~$1 per 30-min episode on Railway (estimate).

## Patterns borrowed from Boah's own repos (read only)
- Scrapper studio: 180 wpm, beats, per-sentence TTS with 0.35 s gaps, a visual every ~4.2 s, -14 LUFS / -1.5 dBTP; stage runner, cost caps, Upload-Post client, publish queue and slots.
- Manhwa: hook rules, every sentence an event or consequence, end on a concrete line.

## Episode sources used
- Dune test: CinemaBlend "13 differences"; GamesRadar "Dune 2 vs book".
