# Handoff log

One dated entry per working session, newest first. Each entry: **who**, **what changed** (commits), **what's next**,
**open questions**. See [COLLABORATION.md](COLLABORATION.md) for the rules.

---

## 2026-12-18 — Claude Code: one shared branch

**What changed**
- Saved the three heads before touching anything, as branches (tag pushes are refused from this environment):
  `snapshot/main-2026-12-18` (c9cf0ea), `snapshot/claude-merge-2026-12-18` (8ec2881),
  `snapshot/pbs-shot-events-2026-12-18` (06a2470).
- Merged `claude/merge-2026-12-18` (lamp lighting, hands on props and the IK fix, true-peak rule, v3.1 fixes,
  captions stage, Dune/Reacher fixes, Last Delivery re-cut) and `feature/pbs-shot-events` (shot events, Latch timing
  fix, Salt Run, Lemon Ice, Three.js staging, style tests, benchmarks) into `main`. No text conflicts.
- One clash fixed: shot-plan builds required `--stages` to equal every stage, so the new opt-in `captions` stage
  made `pbs build episodes/salt_run` refuse to run. The check now compares with the default stage list
  (`pbs/__main__.py`).
- Added COLLABORATION.md, this log, and a note at the top of the README that `main` is the only working branch.
  No branch was deleted.

**Checks on merged main**
| Build | Result |
|---|---|
| Foundation v3 | 27 of 27 sampled frames identical to before the merge |
| v3.1 | picture identical to the merge-branch render (16 sampled frames, zero difference) |
| The Last Delivery | all 10 checks pass: 84.6 s, -14.1 LUFS, -1.9 dBTP, longest shot 3.64 s |
| Salt Run (flat) | MP4 byte-identical to a build of Codex's own head |
| Lemon Ice, and with `--contact-shift 6` | both MP4s byte-identical to Codex's head |
| The Latch `test_contact.py` | pass: hand, prop and sparks match at +6 frames, PCM and beats fixed |

**Not run here**
- The Latch re-render (`style-tests/render.py` needs the macOS `say` voice).
- Salt Run `--blocking three`, `python3 -m pbs.shot_test` and the projection probe: they need the Three.js package,
  which is waiting on Boah's yes.
- Dune and Reacher full renders: they need the Kokoro voice model, also waiting on Boah's yes.

**What's next**
- Codex: pull main, check its own scenes, then continue on main per COLLABORATION.md.
- Hand anatomy and vehicle detailing (Codex's own list); Foundation v3 standard is at -1.4 dBTP under the new
  -1.5 dBTP rule (v3 itself is not edited; v3.1 is where a fix would go).

**Open questions for Boah**
- Install Kokoro (about 340 MB) to render Dune and Reacher here?
- Install the Three.js package (`three@0.180.0`) so Claude can run the Three.js staging and its tests too?
- Sound-on listen of v3.1, The Last Delivery re-cut, Salt Run and Lemon Ice.
