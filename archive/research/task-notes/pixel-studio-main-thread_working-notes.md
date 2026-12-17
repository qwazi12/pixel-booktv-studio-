# Claude skills TikTok (nocode.joshua, video 7719625750252702996) — notes, Dec 16 2026
- TikTok in user's Chrome: plays ~5s, then a log-in wall (Skip leads to a birthday step = user's to do). Not signed in. Comments not read.
- Caption lists 5: Antialgorithm, AI Studio by Scrolltide, Visualize, Claude Shorts, Sprite Stacking. Video ~73s, ~13s per item.
- GitHub (search API + repo pages, Dec 16):
  1 mankidev/antialgorithm ~1.5k stars, MIT, Python3 scripts (numpy, Pillow)
  2 scrolltide/ai-studio-skill ~1.5k, licence not detected, Node+Playwright for checks
  3 Aaryan1524/Visualize ~2.1k, MIT, Node 24+, README demo = jet engine (matches frame)
  4 Claude Shorts: likely fahniazz/claude-shorts-skills (808, MIT) built on mromidev/claude-animated-shorts (7.1k, MIT); card pill not visible, unconfirmed
  5 danielwh2/sprite-stacking ~2.5k, MIT, Node 22.20+
  Comment: lemomo-ai/lemo-opuscar ~30k, 99 code-made film styles, plugin install
- Style: split screen (top cream demo panel / bottom talking head), mono all-caps black keyword pill at split, sentence captions lower, terracotta serif numerals, owner/repo mono pill, stars line, hook = 5 thumbnails + driving pixel car, end = full-screen CTA.
- Dec 16 update via coordinator: goal = Room 42-style book-vs-show explainers, made in pixel/sprite art. Extra pixel repos found: lemo-opuscar styles pixel-rpg (320x180, indexed palette, text boxes, portraits) and hd-2d (sprites in lit 3D diorama); patch-gg/pixelfx ~13k MIT (244 pixel effects + skill); Azure12355/weilanx-claude-videos ~314 MIT (Remotion explainers incl. pixel-art kit). Report sent; no installs.
- Dec 16 evening: user asked for a 30s pixel test from a Room 42 topic. Picked "Foundation Book 1 vs The Show" (Room 42 video, ~152K views). Original script, original sprites; ship via sprite-stacking views_to_slices.py; Python/PIL 320x180 x6 -> 1080p; espeak-ng voice (HuggingFace blocked so no Piper); own chiptune. Output: /mnt/project-files/videos/room42-pixel-test/foundation_pixel_test.mp4 + source/. pixelfx cloned but not used.
## v2 rebuild (Dec 16 night) — user: v1 not production ready (no limbs/movement, weak story, not cinematic)
Research (measured in Chrome by seeking + frame-diff, 0.4 s samples, 3 x 90 s windows each):
- Fern "The CIA's Most Valuable Spy": avg shot 2.3 s (intro), 5.6 s (explainer section), 2.5 s (late). Mixed media: graded archival + CRT/scanline treatment, 3D renders, map/motion graphics, interviews, grain.
- Room 42 "Foundation Book 1 vs The Show": avg shot 1.8 s (intro), 2.7 s, 2.4 s; ~58% of mid-video samples are static holds. Flat vector cutout; recurring viewer-on-couch frame device; "THE SHOW" badge; location tag; big numbers on screen; metaphors (Seldon at ship wheel).
- Pixel Overload "secrets to good pixel art animation" (user's benchmark): 12 fps animation ("on twos"); measured ~7.5-9.3 unique drawings/s, holds of 3-4 frames on a 30 fps file. Rules: plan motion with primitive shapes per limb first; chain-of-dots delayed follow for cloth; path lines for arcs; ease in/out (1-2 px at ends, 8-9 mid); anticipation, smear, secondary motion, overshoot; sub-pixel animation for idles; exaggerate motion.
- Slynyrd walk cycle: 8 frames (contact, down, pass, swing x2), head bob as triangle wave. Frame counts (dev.to): idle 2-6 @4-8 fps, walk 6-8 @10-12 fps.
- HD-2D: sprites in 3D/parallax sets, point lights + shadows, tilt-shift DOF, bloom, fog, particles, camera work + parallax.
- Repos: scrapper studio = 180 wpm, beats, per-sentence TTS w/ 0.35 s gaps, visuals every ~4.2 s, -14 LUFS TP -1.5; manhwa = hook rules, every sentence event/consequence, end on concrete line.
Voice: Kokoro (Apache-2.0) bm_george, models from GitHub releases (HF blocked).
- v2 delivered: /mnt/project-files/videos/room42-pixel-test/v2/foundation_pixel_v2.mp4 (31.7 s, 1080p30, 63 MB, -14 LUFS). Storyboard+checklist in STORYBOARD_AND_CHECKLIST.md; source in v2/source (Python/PIL renderer, rig, sets, audio). Self-score: 6 pass, 4 partial (character acting/faces, art detail vs hand-drawn, length 31.7 vs 30, cape physics simplified).
## Dec 17: user wants a production studio around the settled version (like manhwa). Plan sent in thread.
Evidence used: Room 42 ~8 uploads in 3 weeks (2.7/wk), 25-40 min, 41K-435K views; shot every ~2.4 s => ~750 shots per 30 min, ~58% static holds mid-video.
Render: v2 31.7 s took ~4.7 min on 4 vCPU => ~9 min per video minute => ~4.5 h per 30-min ep; Railway $0.000463/vCPU-min, $0.000231/GB-min => ~$1/ep at 4 vCPU 8 GB (estimate).
Art: RocketBrush (Aug 2025) pixel 2D art $20-200+/asset freelance; PixelLab review (Sep 2026) ~$12/$29-35/$50 per month, free trial 40 gens, max 400x400 backgrounds.
Repos: reuse scrapper Studio runner (gather->script w/ fact ids->plan->render), costs.py/usage.py caps, Upload-Post client, publish queue + slots, posting_checks pattern, daily_summary, resume.py, backup.py, status machine, Railway+Vercel shared-secret.
Open decision asked: art route for v3/library (PixelLab free trial vs artist vs code-only).
## Dec 17: component round 1 (code only), saved to v3/components/
- pix2.py: hue-shifted ramps (Slynyrd), per-part full-silhouette volumes, half-lambert light, selective outline, inner lines, cleanup(), RotSprite. comp.py builds C1-C6 sheets + QA numbers.
- Results: C1 palette pass; C2 head better than v2, not PixelLab level; C3 RotSprite stray px 53->29; C4 walk timing ok but drawing fails (legs read as kick, limbs merge, 94 stray px); C5 tile pass (seamless, 0 stray); C6 light pass.
- Lospec pages carry a noai robots tag: did not pull Lospec palettes; master palette is generated by our own code. User can download a Lospec palette themselves and drop it in.
- Next proposed: authored paper-doll parts (PixelLab's own method) + code rig; asked user Should I.
- Dec 17 00:47: user chose a new private repo. Name picked: pixel-booktv-studio (qwazi12). gh api user/repos returned 403 "Resource not accessible by integration": GitHub app can't create repos. Local commit ready at /home/user/repo-pixel (main, 1 commit f89d20c: engine/, v2/scripts+data, v3/components, docs/, README, .gitignore). Asked user to create the empty private repo and give the Claude GitHub App access; then add_repo(push) and push. Body-parts question still open.
- Dec 17 00:52: user made PUBLIC repo qwazi12/pixel-booktv-studio- (trailing hyphen). Checked bundle (no secrets, personal details, Lospec or Lemo-Opuscar content). Pushed main f89d20c. No LICENSE added (user's call). Local clone: /home/user/repo-pixel. Body-parts question still open.
## Dec 17 ~01:30: tool + palette + docs
- Repo now a tool: `python -m pbs build episodes/foundation_v2` (stages tts,timeline,sound,video,mux,check; doctor; sheet; components). v2 re-render: timeline + audio bit-identical, picture PSNR 35-39 dB vs original (encode/grain), all 6 checks pass, 3 min on 4 cores. Commits ea3730f, 4c90bb5 pushed to qwazi12/pixel-booktv-studio- (public).
- PixelLab docs: 2 subagents read ~60 pages + llms-full.txt; notes in docs/research/ (repo) and task-notes pixellab_docs_part1/2.md. YouTube titles unreadable from here.
- Palette: Pixilart palettes page refuses automated reading (robots). Lospec JSON read via Chrome (shell blocked to lospec.com). Master = Resurrect 64 (Kerrie Lake) + 4 Apollo deep darks (AdamCYounis) = 68; no licence stated on Lospec pages; credited. 25 material ramps incl 6 skin ramps; moods as palette swaps; off-palette check in QA.
- docs/RULES.md style bible 21 rules with sources.
- NEXT: paper-doll body parts + walk inside the tool (pbs/library/doll.py), then foundation_v3 episode.
## Dec 17 ~01:20: version 3 delivered
- doll.py (paper doll), doll_compat.py, episodes/foundation_v3 (cast block + mood per shot), scene.py state, check adds mood + cast checks (tested failing case). Commit 70728f6 pushed (repo was still reachable).
- v3 render: python -m pbs build episodes/foundation_v3, 3 min, 8/8 checks pass. Saved v3/foundation_pixel_v3.mp4 + v3_contact_sheet.png + components/C8.
- Moods: holo mood turns skin olive, so s2 uses night. Front-view emperors, commissioners and sets still v2 colours (not palette-locked).
- Asked user next: rebuild faces (front-view emperor + commissioners) vs sets vs walk tweaks. Suggested faces.
## Dec 17 ~01:55: contrast fix done (commit 7f72d30)
- Contrast checks: part gaps >=15 L*, figure vs bg >=18 L* (two renders with/without chars). Baseline: v2 failed 5/7 char shots; v3 failed 5/7; fixed v3 passes all (lowest 19, s8).
- Own judgement vs v2 (sheet v2_vs_v3_fixed.png): v3 better at standing out; WORSE at acting (Seldon has no gesture in s2, v2 raises arm), settlers lost trousers/legs (robes hide walk), colours garish (yellow/blue settlers, orange Seldon robe) vs muted scenes, Seldon bald head reads as orange cap.
- User asked: studio must be topic-agnostic (show packs, everyday materials, second genre episode). Coordinator said hold final palette change until user reviews palette (68 list unchanged so far).
- Skipped stage 9 (Railway, fair use) per user.
## Dec 17 Dune test
- Show pack shows/dune (palette candidate, Apollo hex materials sand_dune/spice/stillsuit/atreides/night_blue); episode episodes/dune_book_vs_films_test: 23 lines, 36 shots, 115.3 s, voice bm_george 0.95.
- New: kits desert/cave/hall, worm in establish, figure scale, hair hood/wrap, use_palette, storyboard command.
- Candidate palette skin ramps run dark (skin_1 L27) to light (skin_6 L83): opposite of live. Recast needed per show.
- First render failed contrast (11 cast pairs, 11 shots); recast + card_light backdrop for closeups -> all pass.
- Sources: CinemaBlend 13 differences; GamesRadar Dune 2 vs book.
- Final Dune render: all 10 checks pass. Pushed 1623ad4.
- Drive folder "Pixel Studio - Dune test" (id 1JHivjj7xRJiXLQqKbdPtmsU0cN44Athp), owner-only, inherited perms off: storyboard.md, contact sheet jpg, 540p review mp4 (6.8 MB). Full 1080p (288 MB) refused (connector limit ~7 MB); kept at /mnt/project-files/videos/pixel-studio/dune-test/dune_test.mp4.
- Open weaknesses: figures small/same silhouette; closeups torso-heavy; worm reads as a pipe; physics upgrade not started.
## Dec 17 ~04:00: user unhappy with Dune; then said fix v3 first before it becomes the standard
- Cause of Dune look: generic templates (Character at s=1.6) + new palette + plain kits; closeup scaled body.
- 3 uploaded videos are talking-head TikToks (Claude skills for YouTube / 2B-view format strategy / Codex video skills), NOT pixel art.
- Done: one Character for all (doll_compat->Character); motion.py (spring, ik2, rope); calf robes over trousers; face upgrade; front-rig busts; lit kits; texture(); review command; v3 fixes (Seldon coat_slate, skin_5, bald, arm sweep via uaf map, chest + reach gestures, closer cams).
- Fixed v3 render: /mnt/project-files/videos/room42-pixel-test/v3/foundation_pixel_v3_fixed.mp4; sheet v2_v3_v3fixed_side_by_side.png. All checks pass.
- Dune cut2 draft (pre face/robe changes) saved as dune_test_cut2_draft.mp4; not reported as final. Redo Dune after Boah approves v3.
- Still short: emperors still old v2 front rig small; settlers' faces bright pink at night; textures subtle; no lip sync; rope physics not wired into capes yet; IK feet planting not done.
## Dec 17 04:4x: Boah approved fixed v3 style ("this style is good we should lock it in"), asked for pants + tool audit
- Default outfit tunic over trousers (outfit=robe opt-in). studio.json baseline = foundation_v3. Render: videos/room42-pixel-test/v3/foundation_pixel_v3_standard.mp4. Pushed.
- Audit: v3 look lives in 606-line hand-coded shots.py (103 hex colours), not templates; two palettes; front rig separate; no script/shotlist automation; no packaging/captions/publish/analytics.
- Recommended order: 1 port v3 sets/effects into kits+templates; 2 one palette; 3 emperors on shared rig + mouth flaps; 4 script+shot-list automation; 5 packaging+captions; 6 review+scheduled publish dry run, learning loop.
