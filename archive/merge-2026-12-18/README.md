# Merge branch `claude/merge-2026-12-18` — what each step changed

18 December 2026. Branch of qwazi12/pixel-booktv-studio- from `main` at ce7d35f. `main` is unchanged. Foundation v3 (`episodes/foundation_v3` and the archived standard MP4) is untouched and still the A/B reference. Nothing was spent.

Codex's new work goes on its own branch; to switch, check out either branch. The two touch the same engine files only where noted below.

## Before I started

A commit from Boah's account landed on `main` at 7:07 PM ET Dec 17 (ce7d35f, "Integrate five Foundation v3 improvements, shared engine fixes, and production handoff"). It already contained:

- the Mac worker fix and −2.0 dBTP mix headroom (my step 1, parts C1 and C2),
- the 134-colour palette with recast and layer snapping (step 2),
- scene light on figures (`lit()`), template zoom, ceremonial props (part of step 3),
- `episodes/foundation_v3_improved` with all five v3 fixes (step 5),
- The Last Delivery as `episodes/delivery` (step 8's starting point).

So the branch builds on top of that and adds what was still missing.

## Commits

| Step | Commit | What changed | Evidence |
|---|---|---|---|
| 1 | a8ef4a2 | `check.py` now fails a true peak above −1.5 dBTP (rule 22); it allowed −1.0, which is how v3 shipped at −1.4. Verified the original v3 renders pixel-identical before and after main's engine changes. | — |
| 2 | (on main) | Rendered `foundation_v3_improved` on the 134 colours; it builds and looks right. | step5-v3.1/ |
| 3 | dfea06e | `kits.lamp()`: any set can take `"light_source": {x, y, mat, strength, dim}` — a visible fixture, a light cone in ordered-dither steps, a floor pool, and darker falloff away from it. Figures get the lamp on their near side and a dithered shadow thrown away from it. Opt-in: nothing changes until a set names a light source. | step3-lighting/lamp_before_after_reacher_dune.png |
| 5 | 32f77b2 | v3.1 review fixes: the study hologram light washed Seldon's face cyan (0.6 → 0.32); the trial framing cut him at the chin (zoom 1.4 → 1.25). | step5-v3.1/v3_vs_v3_1.png, foundation_v3_1_merge_branch.mp4 |
| 4 | a778cc8 | `templates.reach_to()` puts a hand on a point; new `handle` template: reach for a crate lid, lift and turn it to show the inside, let go, and the lid stays open. Fixed a rig bug: the reach IK built the forearm wrong, so a hand aimed 20 px ahead landed 11 px short (nothing used it before, so no old render changes). | step4-hands/handle_template_sequence.png |
| 6 | fbd4f0d | Optional `captions` stage: `EP.srt` plus a copy with a selectable subtitle track. Phrases split at sentence/clause breaks on the narrator's pause, never on "the" or "to". | step8-last-delivery/last_delivery_recut.srt |
| 7 | e80a1ad | Dune: a son in the cast, shown when the caption names him; the films panel keeps both parents and only the son is missing. Reacher: all three investigators on both sides, Neagley added on the show side only; Reacher raises his hands at the arrest. Lamps on the sietch, both halls and the station. | step7-dune-reacher/ |
| 8 | a328963 | The Last Delivery re-cut: shots change on the narrator's pauses, 0.6 s between lines instead of 3.6 s, so it runs 1:25 instead of 2:00. Codex's lid-reveal dock is now in the film (shot s26), and the next shot plays over the still-open crate. Bay two-shots drop from 9 to 7. Score timing scales to the length. All 10 checks pass (−14.1 LUFS, −1.9 dBTP). | step8-last-delivery/ |

## Not done, and why

- **Full Dune and Reacher renders (step 7).** Their narration WAVs were never saved, so the films can't be rebuilt without voicing them again with Kokoro (`kokoro-onnx` plus two model files, free, about 340 MB). That install waits on Boah's yes. The fixes are checked on single frames rendered through the engine.
- **Codex's "show the consequence sooner" fix** (reordering the Dune and Reacher openings) — not attempted; it changes the scripts, which is a creative call.
- **Listening.** No one has heard any of these mixes. Loudness, peaks and silences are measured only.
- **v3.1 soundtrack.** The v3.1 review copy uses the approved v3 soundtrack (same lines, same timing); a fresh build would re-voice it.

## Where the files are

- Project folder: `pixel-studio/merge-2026-12-18/` (this note, per-step frames, v3.1 and The Last Delivery re-cut MP4s, captions).
- GitHub: branch `claude/merge-2026-12-18`, notes and reduced frames in `archive/merge-2026-12-18/` (no large videos).
