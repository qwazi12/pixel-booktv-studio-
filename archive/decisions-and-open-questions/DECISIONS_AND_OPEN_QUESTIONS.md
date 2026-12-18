# Pixel studio: decisions and open questions (as of Dec 17, 2026, 21:00 UTC)

## Goal
A general pixel-art video maker for any topic (explainers, stories, recaps, history, business, anything), produced end to end in code by one reusable studio tool. Book-vs-adaptation (Room 42 style) was only the first test format and stays one format among many; nothing in the tool should assume a book, a show or an adaptation. Quality bar: Netflix/Fern-level storytelling and pixel-game smoothness (12 fps animation, easing, anticipation, overshoot). Code-only, like the manhwa studio. Part of Boah's plan to own a production company.

## Decided (by Boah)
- Dec 16: v1 (30 s Foundation test) not production ready: no limbs or movement, weak story, not cinematic. Benchmark is Netflix / Fern level, and the Pixel Overload video for smoothness.
- Dec 17: the studio gets its own repo, not a branch of manhwa: qwazi12/pixel-booktv-studio- (Boah made it public).
- Dec 17: the tool itself must produce each version, all in code.
- Dec 17: the studio must be topic-agnostic (show packs; Foundation was only the test).
- Dec 17: skip the Railway deploy stage for now.
- Dec 17 21:05: it's a pixel video maker for any topic, not book vs adaptation ("Why does it have to be book vs adaptation? I just want a pixel video maker no matta the topic"). Book vs show is one format among many; the v3 improvements and every new template must not assume a book or an adaptation.
- Dec 17 03:40: fix v3 before it becomes the standard, then redo Dune.
- Dec 17 04:38: the fixed v3 style is approved and locked as the standard ("this style is good we should lock it in"); give characters pants. Done: tunic over trousers by default, robes only when a show asks. Baseline render: videos/foundation-v3/foundation_pixel_v3_standard.mp4.
- Dec 17: archive this folder on GitHub (repo archive/) and Google Drive too.
- Dec 17 20:26: archive everything pixel in this folder; new pixel material goes here from now on.

## Where the build stands
- Repo HEAD d28dc3e. `python -m pbs build episodes/foundation_v3` passes all 10 checks, ~3 min on 4 cores.
- Episodes in repo: foundation_v2, foundation_v3, reacher_killing_floor_test, dune_book_vs_films_test.
- Dune: first cut (dune_test.mp4) disliked by Boah; cut2 draft made before the v3 fixes. Redo Dune to the v3 bar is pending.

## Dec 17, 20:49 UTC: v3 unlocked
- Boah: "Unlock v3 we need to improve". v3 is no longer the locked standard; it stays the review baseline only until an improved v3 is approved.
- Previewed with before/after frames (contact-sheets-and-frames/v3-improvement-previews/), ranked: 1 candidate palette and recast, 2 closer framing, 3 scene light on characters, 4 throne-room props and texture, 5 bigger lit emperors. Each should be built into shared kits and templates, not Foundation-only code.
- Preview code: git branch v3-improve-preview (not merged).

## Open questions waiting on Boah
1. Which build first: (a) turn the v3 sets, lighting and effects into templates every show inherits, tested on Dune (recommended), or (b) script and shot-list automation first.
2. Which single palette to keep: the live 68-colour palette or the 134-colour candidate (their skin ramps run in opposite orders).
3. Art route for the library: PixelLab free trial, a hired artist, or code only.
4. Answered Dec 17: push everything to GitHub; Boah will make the repo private when he's free. Held out until then: his screenshots and the 3 reference TikToks (other people's content).
5. Whether the three reference TikToks (talking-head videos) were meant for the YouTube stages (titles, packaging).

## Known gaps (ranked plan from the Dec 17 tool audit)
1. v3 look is ~600 lines of hand-written Foundation code (103 hex colours); templates for new shows are plainer.
2. Two palettes.
3. Emperors on an older front rig, stiff and small; no mouth movement; settlers' faces pink at night; textures too faint on a phone; rope physics and planted feet built but not used in v3.
4. Scripts and shot lists written by hand.
5. No thumbnail, title or captions stage.
6. No review and scheduled publishing (dry run), no learning loop from views.
- Production plan (Dec 17): 30 days turn v3 into templates; 60 days shared engine and launch the pixel channel with 2 episodes; 90 days one episode a week.

## Later Dec 17 collaboration update

- Boah selected the 134-color candidate for the new production work and asked to bring the palette, renderer and mux changes into the main repository alongside the five previewed v3 improvements.
- The combined candidate is `episodes/foundation_v3_improved`. It enables candidate/recast, closer framing, scene light, throne props and stronger texture, and a larger lit emperor. The shared palette, lighting, camera and props are reusable across packs.
- Approved v3 stays as the visual comparator. The combined candidate has a rendered comparison copy and awaits Boah's visual approval. The Dune/Reacher shared-template proof remains outstanding. The Delivery episode's archived master predates the combined v3 improvement pass.
- Source and media are indexed together in [the common Codex/Claude handoff](../../docs/PRODUCTION_HANDOFF.md).
