# OVERHAUL-PLAN.md — Pixel Studio, cel route

Written 2026-12-19 by Claude (lead architect). Executor: Codex Astra 6.3.
Base state: `main` @ e24245e, branch `cel/harbor-office-still` @ 5dd57d9.
This document is planning only. It contains no application code.

---

## 0. One-page summary (for the owner)

**What this is.** A build plan that takes the cel pipeline from "one still and one model sheet" to "a finished, checked
tool that makes an animated, lit, scored shot", in ten milestones (M0 to M9). The earlier non-cel plan (the `pbs` engine
and the three-stage roadmap) is shelved and frozen; nothing here extends it.

**Change of method (owner, 2026-12-19).** The tool must draw, the way cel animators did, not construct pictures
from shapes. Characters are drawn cels: a rough over a construction guide, a clean closed outline, flat paint, a drawn
shadow shape. Each new pose is a new drawing made over the previous one (onion skin), and motion is checked as a
line-only pencil test before paint. The agents do the drawing, stroke by stroke, through a drawing desk (milestone
M4D). No AI image generation; the rig and the ratios become a guide to draw over and a check, not the picture.

**What exists today (measured, not assumed).**
- 1,852 lines on the cel branch: layers that store material and tone, a light pass, one still (v4), a ratio-driven
  figure (front and side), a 128-colour palette, a PNG sprite loader.
- 13 scene checks and 14 model-sheet checks pass. There are no unit tests, no animation, no video output, no sound.
- The figure in the still is not built from the figure spec, and the still does not use the locked 128 palette.

**What you must decide before Codex starts (M0).** Each has my recommendation; the call is yours.

| ID | Decision | Recommendation |
|---|---|---|
| D1 | Which standard governs acceptance | The cel numbers (section 3). The roadmap gates are retired. |
| D2 | Merge the cel branch into main | Yes, before the overhaul. The merge is clean and touches no legacy file. |
| D3 | Allow one close insert of the same harbor scene | Yes. A hand is 12 px wide in the wide shot; no drawing can fix that. |
| D4 | Sound-on review of `stamp_face_12b0b98.mp4` | Watch it once and record a verdict, or waive it in writing. It is legacy work. |
| D5 | Restart the 5-minute turn checker | No. One executor needs no poller. Replace it with a check suite run on every commit. |
| D6 | Who draws | Answered: the agents draw, pixel by pixel, with onion skin. No image generation. |

**Your gates.** Codex stops and waits for you six times: M0 (the decisions above), M5 (model sheet v2), M6 (still v5
and the insert), M7 (the pencil test, then the painted shot, silent), M8 (the same shot with sound, listened to).

**The four open items.**
1. Verdict on still v4 and the model sheet: scheduled at M5 and M6. My recommendation for v4 itself is "not accepted,
   base to refine" (my own marking: light 3 of 4, hands 2 of 4).
2. Sound-on review of the stamp render: D4, in M0.
3. Standard and merge: D1 and D2, in M0.
4. LibreSprite crash: M1. Evidence already points away from Finder: the last crash was a direct launch of the binary
   from an agent shell, and the app is running normally now.

**What I did not verify.** I did not re-run the legacy `pbs` tests, watch any render, or launch LibreSprite. The
LibreSprite diagnosis in M1 is a hypothesis from five crash reports and must be reproduced.

---

## 1. Audit — defect and incompleteness register

Scope: every file under `cel/`, `scenes/`, `palettes/`, `tools/` at 5dd57d9, plus the 14 reviews in the Drive file
"REVIEWS - Claude reviews of Codex 2026-12-18.md" (numbered R#1 = 06:16 ET, newest, to R#14 = 02:50 ET, oldest).

Severity: **S1** the cel route cannot ship without it; **S2** wrong or fragile, must be fixed during the overhaul;
**S3** minor. "Blocks" means blocks acceptance of a finished cel shot.

| ID | Sev | Item | Files | Evidence | Blocks |
|---|---|---|---|---|---|
| A01 | S1 | No animation. The renderer builds one still; there is no time, pose track or exposure sheet. | `cel/render.py` | `render.py:83-97` writes `still.png` only; `Scene.build` takes no frame (`render.py:35-38`) | Yes |
| A02 | S1 | No video output. | missing module | no encoder anywhere under `cel/` | Yes |
| A03 | S1 | The scene figure ignores the figure spec. The worker has its own bone list; the forearm is longer than the upper arm. | `scenes/harbor_office/layers/character.py`, `cel/figure.py` | `character.py:5-17` (near arm 21 then 25 px); `figure.py` is imported only by `model_sheet.py:14` | Yes |
| A04 | S1 | Two palettes. The still uses its own 64 colours from two films; the locked 128 is used only by the model sheet; the check hard-codes 64. | `scenes/harbor_office/palette.json`, `cel/check.py`, `palettes/tuesday128.json` | `check.py:26`; `scenes/harbor_office/NOTE.md:18-20` | Yes |
| A05 | S1 | Hands cannot pass at wide-shot scale (about 12 px wide); no insert canvas exists. | `cel/render.py`, scene | scene has one canvas (`scene.json`); R#5, R#7 on insert framing | Yes |
| A06 | S2 | No unit tests and no negative tests. Checks only run a whole scene. | missing `tests/` | `cel/check.py` is the only test entry; R#3, R#8, R#11 ask for tests that can fail | No |
| A07 | S2 | Scene-specific and vacuous checks in the generic checker. | `cel/check.py` | `check.py:33` `not hasattr(lt, "mat")` can never fail; `check.py:34-35` is a harbor-only rule; R#8 item 3 | No |
| A08 | S2 | Model sheet uses fixed pixel windows and a hard-coded canvas; only two views; no `scene.json`. | `cel/model_sheet.py`, `scenes/model_sheet/` | `model_sheet.py:17`, `:49`, `:66-67`; R#10, R#11 (no fixed patches) | No |
| A09 | S2 | Sprite loader resolves a colour shared by two materials silently by list order, reads one ramp only, and has never loaded a real LibreSprite export. | `cel/sprite_io.py` | `sprite_io.py:15-17`; only a synthetic round trip was run | No |
| A10 | S2 | Core primitives do not validate. Tone out of range, an unknown material, a bad palette index or a negative rectangle fail late or silently. | `cel/core.py` | `core.py:22-34` (no index or name checks), `:57-69` (no tone or bounds checks) | No |
| A11 | S2 | Fixed layer list and no scene schema. | `cel/render.py` | `render.py:13`, `:26-28` (bare key lookups), `:36` | No |
| A12 | S2 | Rig is forward kinematics only: no bone lengths from the spec, no joint limits, no way to land a hand on a point. | `cel/rig.py` | whole file is 12 lines | No |
| A13 | S2 | "Hand-placed versus computed" is a hand-typed note, not a measurement. | `scenes/harbor_office/NOTE.md`, `cel/core.py` | `NOTE.md:30-31`; `Layer` records no provenance | No |
| A14 | S2 | Governance documents describe the shelved plan and contradict practice. | `COLLABORATION.md`, `docs/reference-study/ROADMAP.md`, `STAGE-1.md`, `README.md` | `COLLABORATION.md:5`; HANDOFF 12:30 ET entry, "Open" (1) and (2) | No |
| A15 | S2 | LibreSprite 1.3 aborted at launch five times (12-18 20:02 twice, 12-19 02:42 three times). | local app | crash reports: SIGABRT in `_RegisterApplication` under `NSApplication init`, called from SDL3 `Cocoa_RegisterApp`; parent process `codex` (one), `zsh` (one), exited parent (three) | No |
| A16 | S3 | Light and effects ordering is undocumented: effects skip the tone shift but still take the light's ramp. | `cel/render.py` | `render.py:68-76` | No |
| A17 | S3 | The light debug view uses three colours outside any palette. | `cel/render.py` | `render.py:50-58` | No |
| A18 | S3 | Every capsule and ellipse allocates a full-frame grid. | `cel/core.py` | `core.py:47`, `:105`; R#12 item 4 (crop to bounds) | No |
| A19 | S3 | Dependencies are unpinned and list packages the cel code does not use. | `requirements.txt` | five bare names; cel imports only numpy and Pillow | No |
| A20 | S3 | No cel README, runbook or config reference. | missing docs | none under `docs/` | No |
| A21 | S3 | The 14 Claude reviews are outside REVIEWS.md (the connector cannot edit it). | Drive | R#14 item 1 | No |
| A22 | S1 | Characters are constructed from shapes, not drawn. Limbs are capsules, the torso is a polygon, the model-sheet figure is columns and ellipses. There is no drawing workflow: no guide to draw over, no onion skin, no line test, no outline or paint checks. | `scenes/harbor_office/layers/character.py`, `cel/figure.py`, `cel/core.py` | `character.py:82-111` (capsule and poly calls); `figure.py:53-57` `_column`; `core.py:101-117` `capsule`; owner's statement 2026-12-19 | Yes |

### 1.1 Requirements taken from the 14 reviews

Recurring recommendations, restated as rules for this build.

| Req | Rule | Source |
|---|---|---|
| Q1 | Motion is judged at speed from a video, never from stills alone. Every motion milestone ships an MP4 and an owner gate. | R#1, R#3, R#5, R#6, R#7, R#9 |
| Q2 | No test reads a fixed pixel window. Regions come from scene geometry or joints. | R#10, R#11 |
| Q3 | Thresholds are absolute numbers, not relative to a previous build. | R#9 |
| Q4 | Every check must be able to fail. Each ships with a negative case that proves it. | R#8, HANDOFF 12-18 06:12 |
| Q5 | One source of truth. A shape, a pose or a proportion is defined once and projected everywhere. | R#12, R#13, R#14 |
| Q6 | In an insert, every hand in shot is whole and at least 12 native px inside the frame. | R#5, R#7 |
| Q7 | Nothing is drawn thinner than one native pixel, and nothing is scaled; close shots are redrawn on their own grid. | R#1, R#2, R#11 |
| Q8 | Contact shows weight: a pad flattens (bounded), a contact shadow sits under it, and the contact point is within 1 px. | R#4, R#10 |
| Q9 | Eyes lead, lids follow, head last; blinks sit in holds, not in arcs. | R#3, R#6 |
| Q10 | Cuts land on a hold or on motion with at least three settled frames each side. | R#1, R#5, R#7 |
| Q11 | Every ledger entry states honestly what was heard. To date nothing has been listened to. | all 14 |

---

## 2. Architecture — the cel route when finished

### 2.1 Data flow

```
 authored sources                      build                               outputs
 ----------------                      -----                               -------
 palettes/tuesday128.json  ──────────► Palette (master, locked, hashed)
 scenes/<s>/palette.json   ──────────► ScenePalette (materials -> ramps of master indexes)
 figures/<name>.json       ──────────► Figure (ratios of one head unit) ─► model sheet PNGs
 scenes/<s>/sprites/*.png  ◄─ LibreSprite ─ sprites/src/*.ase
        │                               │
        └──────────► sprite_io ─────────┤
 scenes/<s>/poses.json     ──► rig ─────┤
 scenes/<s>/layers/*.py    ──► Layer (material, tone, provenance per pixel)
 scenes/<s>/shots/<id>.json ─► timeline (exposure sheet: which drawing on which frame)
                                        │
                                        ▼
                    compositor: stack layers ─► light pass picks ramp ─► effects
                                        │
                                        ▼
                    native frame (palette indexes) ─► x-integer nearest upscale
                                        │
                   ┌────────────────────┼─────────────────────┐
                   ▼                    ▼                     ▼
            frames/*.png        layer_*.png, palette    provenance.json
                   │
                   ▼
            encode (24 fps MP4)  ◄── audio/<shot>.wav (mix, -14 LUFS)
                   │
                   ▼
            checks: unit tests ─ scene checks ─ shot checks ─ legacy freeze ─ hygiene
```

Rules that hold everywhere:
- A layer never stores RGB. Colour appears once, at composite, from the palette lookup.
- Every output colour is one of the 128 master colours.
- The light pass carries no colour; it chooses a ramp and shifts tone.
- A drawing is rendered once and held; the exposure sheet decides how long.
- Renders go to the Drive Pixel Studio folder, never to git.
- Characters are drawn cels. Shape primitives (capsule, polygon, ellipse, column) never produce a character pixel that
  reaches a frame; they may draw the construction guide only.
- A drawing is authored as an ordered list of strokes and paint fills, stored as data, and rendered the same way
  every time. The stroke list is the drawing; the PNG is its print.

### 2.2 Components and status

| Component | Path | Role | Status |
|---|---|---|---|
| Master palette | `palettes/tuesday128.json`, `.gpl` | The 128 locked colours; also loaded into LibreSprite | DONE (locked) |
| Palette sampler | `tools/sample_palette.py` | How the palette was derived | DONE |
| Palette class | `cel/core.py` `Palette` | Loads a scene palette, builds the lookup | NEEDS FIX (A10, A04) |
| Scene palette | `scenes/<s>/palette.json` | Materials as ramps of master indexes | NEEDS FIX (harbor is off-master, A04) |
| Layer | `cel/core.py` `Layer` | Material and tone per pixel, drawing primitives | NEEDS FIX (A10, A13, A18) |
| Light | `cel/core.py` `Light`, `layers/light.py` | Ramp choice and tone shift | DONE; document order (A16) |
| Figure spec | `cel/figure.py` | Body as ratios of one head unit | INCOMPLETE (front and side only; not used by scenes, A03) |
| Model sheet | `cel/model_sheet.py`, `scenes/model_sheet/` | Proof that a figure matches its ratios | NEEDS FIX (A08) |
| Rig | `cel/rig.py` | Joints from bones and angles | INCOMPLETE (A12) |
| Sprite loader | `cel/sprite_io.py` | Brings LibreSprite PNGs in as material and tone | NEEDS FIX (A09) |
| Sprite sources | `scenes/<s>/sprites/` | Hand-drawn faces, hands, props | MISSING |
| Drawing desk | `cel/desk.py` | Strokes and paint fills on a cel; guide underlay; onion skin; outline and paint checks | MISSING (A22) |
| Cel library | `scenes/<s>/cels/<character>/<drawing>.json` | One file per drawing: its strokes and fills, the guide pose it was drawn over, the drawing it follows | MISSING (A22) |
| Pencil test | `cel/pencil.py` | Line-only playback of a shot at 24 fps, before paint | MISSING (A22) |
| Scene loader | `cel/render.py` `Scene` | Reads a scene folder, builds layers | NEEDS FIX (A11) |
| Compositor | `cel/render.py` `composite` | Stack, light, effects | DONE; NEEDS FIX for error detail (A11) |
| Shot and insert canvas | `scenes/<s>/shots/` | More than one framing of a scene | MISSING (A05) |
| Timeline | `cel/timeline.py` | Exposure sheet, holds, drawing reuse | MISSING (A01) |
| Encoder | `cel/encode.py` | Frames to 24 fps MP4 | MISSING (A02) |
| Sound | `cel/sound.py`, `scenes/<s>/audio/` | Timed effects, mix, mux | MISSING |
| Provenance | `cel/core.py`, `cel/report.py` | Counts hand-placed versus computed pixels | MISSING (A13) |
| Scene checks | `cel/check.py` | Generic invariants on a built scene | NEEDS FIX (A07) |
| Unit tests | `tests/cel/` | Per-module tests with negative cases | MISSING (A06) |
| Check suite | `tools/check_all.sh` | One command, all checks | MISSING |
| Turn checker | (session cron, stopped) | 5-minute poll of the ledgers | RETIRED, see D5 |
| Docs | `docs/cel/` | Standard, runbook, config, LibreSprite notes | MISSING (A20) |
| Legacy engine | `pbs/`, `episodes/`, `shows/`, `studio.json`, `docs/reference-study/` | The shelved plan | FROZEN; do not edit |

### 2.3 Role of the palette, the model sheet and the checker

- **128-colour palette.** The only source of colour. Scene palettes name materials and point at master indexes. A scene
  may use fewer colours but never one outside the 128. The file is locked: M3 pins its SHA-256 in a test.
- **Model sheet.** The acceptance proof for a figure. A scene may place a character only if that figure's model sheet
  passes. The sheet and the scene read the same figure file, so they cannot drift (Q5).
- **Checker.** Two different things have carried this name. (a) The 5-minute turn poller is stopped and stays stopped
  (D5). (b) The verification scripts become `tools/check_all.sh`, which is the definition of "checks pass" from M2 on.

---

## 3. The cel standard (the D1 recommendation, stated in full)

If the owner chooses D1 = A, these numbers govern and the gates in `docs/reference-study/ROADMAP.md` are retired.

| # | Rule | Pass mark |
|---|---|---|
| C1 | Wide canvas | 384 x 216 native, x5 nearest neighbour, 1920 x 1080 out |
| C2 | Insert canvas | 640 x 360 native, x3 nearest neighbour, 1920 x 1080 out |
| C3 | Frame rate | 24 fps |
| C4 | Drawing rate | Wides at most 12 new drawings a second; inserts may run on ones; holds allowed anywhere |
| C5 | Palette | Every output pixel is one of the 128 colours in `palettes/tuesday128.json` |
| C6 | Determinism | Two builds of the same commit give byte-identical frames |
| C7 | Proportion | Every figure in a scene passes its model sheet; bone lengths within 0.05 head of the spec |
| C8 | Contact | A hand's contact point is within 1 native px of its target on every contact frame |
| C9 | Hands in inserts | Whole and at least 12 native px inside the frame (Q6) |
| C10 | Line weight | No authored stroke under 1 native px; no scaled drawings (Q7) |
| C11 | Authorship | No AI image generation, no tracing, no copied pixels; a provenance report ships with every still |
| C12 | Picture quality | Owner scores file 09 rubric criteria 2 and 4 at 3 of 4 or better |
| C13 | Sound | Integrated loudness -14 LUFS within 0.5; true peak at or under -1.5 dBTP; owner approves with sound on |
| C14 | Legacy | No change under `pbs/`, `episodes/`, `shows/`, `studio.json` after tag `legacy-pbs-freeze` |
| C15 | Drawn characters | Every character pixel in a frame comes from a stroke or a paint fill inside a drawn outline (provenance classes 4 and 5); zero from shape primitives |
| C16 | Clean line | Outlines are 1 native px, closed, with no stray single pixels and no doubled corners; paint does not leak past a line |
| C17 | Pencil test first | No drawing in a moving shot is painted until the line-only test of that shot has been viewed at speed |

---

## 4. Overhaul plan

### 4.0 Conventions for every milestone

- **Working branch.** If D2 = A: `main`. If D2 = B: `cel/harbor-office-still`. Called `$BRANCH` below.
- **Rollback point.** Before the first commit of milestone N:
  `git tag cel-pre-mN && git push origin cel-pre-mN`. Rolling back means `git revert` of the milestone's commits back to
  that tag. Never reset or force-push.
- **Baseline suite** (until M2 lands), run from the repo root:
  - `python3 -m cel.check scenes/harbor_office` → exit 0, 13 lines starting `PASS`, none starting `FAIL`.
  - `python3 -m cel.model_sheet scenes/model_sheet` → exit 0, 14 `PASS`, no `FAIL`.
- **Full suite** (from M2 on): `bash tools/check_all.sh` → exit 0 and last line `ALL PASS`.
- **Environment.** Python 3.13, numpy, Pillow, ffmpeg and ffprobe are already present. Install nothing; if something is
  missing, stop and ask the owner.
- **Output folder.** `--out` always points outside the repo or into `out/` (git-ignored). Upload results to a new Drive
  folder named `Cel <milestone> - <what> (<short sha>)` inside the Pixel Studio folder.

---

### M0 — Acceptance standard, branch policy, shelving

**Objective.** One standard, one branch, legacy frozen, governance documents true.
**Closes.** Open item 3. Schedules items 1 and 2.
**Rollback point.** `cel-pre-m0` on `main` at its current head.

**[USER DECISION] — Codex does not start until the owner has answered D1 to D5 in HANDOFF.md or in chat.**

**Owner's answers, 2026-12-19:** D1 = A (cel numbers: 384x216 x5, 24 fps, 128 colours). D2 = A (merge now).
D4 = A: the owner reports the sounds are good; no timestamped objection. D5 = A (checker stays off).
D3 is not answered yet. It is needed only by M6, so M0 to M5 may proceed; Codex must have D3 before starting M6.
D6 (added 2026-12-19): drawings, made by the agents, as pixel art with onion skin; no AI image generation. This adds
milestone M4D and changes M5, M6 and M7 as written below. Owner gates are now M0, M5, M6, M7 (twice: the pencil
test, then the painted shot) and M8.

| ID | Options | Recommendation and reason |
|---|---|---|
| D1 | A: cel standard (section 3). B: roadmap gates (480x270 x4, 30 fps, 134 colours). | **A.** The owner directed the cel route; the cel numbers match what was measured in TUESDAY (24 fps, about 5 screen px per art px); every existing cel file is built to them. |
| D2 | A: merge `cel/harbor-office-still` into `main` now. B: keep the branch until M9, then merge. | **A.** `git merge-tree` reports a clean merge; the branch adds files only and touches nothing under `pbs/` or `episodes/`. It restores the main-only rule and gives one place to look. |
| D3 | A: allow one insert shot of the harbor scene in M6. B: wide only. | **A.** Without it criterion 4 cannot reach 3 (A05). It is the same scene, not a second one. |
| D4 | A: owner watches `stamp_face_12b0b98.mp4` with sound and records OK or the time of any objection. B: owner waives the review because the work is shelved. | **Either.** It no longer blocks anything. Record the answer so the item closes. |
| D5 | A: retire the 5-minute poller. B: restart it. | **A.** Restart only if a second agent starts taking turns again; criteria go in `COLLABORATION.md`. |

**Files to touch (after the decisions).**
1. `docs/cel/STANDARD.md` — new. Section 3 of this plan, with the owner's D1 to D5 answers and the date.
2. `docs/reference-study/ROADMAP.md`, `docs/reference-study/STAGE-1.md` — add one line at the top:
   "SHELVED 2026-12-19. Superseded by docs/cel/STANDARD.md and OVERHAUL-PLAN.md." Change nothing else.
3. `COLLABORATION.md` — replace the targets line (line 5) with a pointer to `OVERHAUL-PLAN.md`; state the roles
   (Codex Astra 6.3 executes, Claude reviews on request, the owner gates); record the D5 answer and restart criteria;
   record the connector exception from R#14 (TURN-STATUS.md is re-created and the old copy renamed "superseded").
4. `README.md` — add a "Cel route" paragraph pointing at `OVERHAUL-PLAN.md` and `docs/cel/`; mark `pbs` as legacy.
5. If D2 = A: `git checkout main && git merge --no-ff origin/cel/harbor-office-still`.
6. `git tag legacy-pbs-freeze` on the resulting commit and push the tag.

**Test.**
- Baseline suite passes on `$BRANCH`.
- `git diff --quiet cel-pre-m0 -- pbs episodes shows studio.json` → exit 0.
- `grep -c "SHELVED 2026-12-19" docs/reference-study/ROADMAP.md docs/reference-study/STAGE-1.md` → 1 each.

**Exit criteria.** D1 to D5 recorded in `docs/cel/STANDARD.md`; tags `cel-pre-m0` and `legacy-pbs-freeze` exist on
origin; tests above pass; HANDOFF.md and TURN-STATUS.md updated.

---

### M1 — LibreSprite launch crash

**Objective.** Reproduce the crash, name the cause, and leave a launch and export procedure that works every time.
**Closes.** Open item 4 (A15).
**Rollback point.** `cel-pre-m1`. This milestone changes documentation only.

**Known evidence.** Five crash reports for LibreSprite 1.3, all SIGABRT inside `_RegisterApplication`, reached from
`NSApplication init` via SDL3 `Cocoa_RegisterApp`. The last report's parent process is `codex`; one is `zsh`. The app
is in the per-user Applications folder and was running normally when this plan was written.
**Hypothesis.** The binary was executed directly from an agent or sandboxed shell that has no window-server session.
It is not a Finder fault. Treat this as unproven until step 3.

**Steps.**
1. Count existing crash reports whose name starts `libresprite-` in the user's DiagnosticReports folder. Record N.
2. Ask the owner to quit LibreSprite, then launch it from Finder. Record: opens or crashes; report count.
3. From the executor's own shell, launch it through LaunchServices (`open -a libresprite`). Record the same.
4. From the executor's shell, execute the binary inside the bundle directly. Record the same. A new report here with
   the same stack confirms the hypothesis.
5. Run the binary with `--help` and record the batch flags it prints. Do not assume flag names.
6. With those flags, try a batch export of a 4 x 4 test sprite to PNG from the executor's shell. Record the result.
7. In the app: load `palettes/tuesday128.gpl`, draw a 16 x 16 test sprite in indexed mode, export PNG, and load it with
   `cel.sprite_io.load_png` against `scenes/model_sheet/palette.json`. Record the result.

**Files to touch.** `docs/cel/LIBRESPRITE.md` — new: cause, the launch method that works, the method that crashes,
the export procedure (palette, colour mode, PNG settings), and the fallback (owner exports by hand) if batch mode
cannot run from the executor's shell.

**Do not** modify, re-sign, reinstall or upgrade the app. If a fix needs any of those, stop and ask the owner.

**Test.** The documented launch method is run twice in a row; the crash-report count does not rise; the step 7 PNG
loads without error.

**Exit criteria.** `docs/cel/LIBRESPRITE.md` committed with the recorded results of all seven steps; either the crash
is avoided by a documented method, or the remaining failure is described with its exact trigger and the manual fallback.

---

### PP — Pre-production (owner directive 2026-12-19; comes before any further code)   [OWNER GATES]

**Hold:** M0 and M1 are closed. M2 and every later milestone are on hold until gate PP-4 is passed. No application
code is written during PP.

**Rule D9 (owner):** pre-production sheets and boards may be pencilled, drawn, or generated by an AI image model.
They are reference only. The film's pixel art is still rebuilt by hand in code: no AI image generation, no tracing,
no copied pixels. A pre-production image is looked at beside the canvas; it is never loaded as an underlay, sampled
for colour, or scaled into a cel.

| Step | Deliverable | Contents | Gate |
|---|---|---|---|
| PP-0 | Study note | Walk template, two-figure walk, proportion sheets, design sheet layout. Done: "Walk cycle and design sheet study.md" in Drive. | none |
| PP-1 | Story breakdown | From the owner's story: list of characters, list of assets (props, vehicles, set pieces), list of scenes with one line each. | Owner |
| PP-2 | One character sheet per character | Ruled proportion sheet (head lines; front, side, back), turnaround in five views, key face, expressions, hands, costume exploration, detail callouts, pose studies, 8-pose walk strip (colour-coded dummy and dressed) with stride and bob in pixels, written design rules, palette named by job and mapped to the 128. | Owner, per character |
| PP-3 | One asset sheet per asset | Front, side and three-quarter views, size in 16 px tiles beside a character for scale, materials and their ramps, moving parts and states (open, shut, lit, unlit), where hands touch it. | Owner, batch |
| PP-4 | Scene sheets and boards | Per scene: layout drawing with layers named (background, midground, character, foreground, light, effects), light direction and colour key, camera. Then every shot boarded frame by frame at key-pose level: one panel per drawing, with frame numbers at 24 fps and holds. | Owner, per scene |

**Exit criteria:** every character, asset and scene named in PP-1 has an approved sheet; every shot has approved
boards; the owner's approvals are recorded in HANDOFF.md by name of sheet. Only then does M2 start, and M5, M6 and
M7 draw from these sheets.

**Files:** sheets and boards go to the Drive "Pixel Studio" folder under "Pre-production/<Characters|Assets|Scenes>/".
Nothing from PP is committed to git except this plan and the ledger.

**Walk rules fixed by PP-0:** 8 poses (contact, down, passing, up, twice); drawn on threes at 24 fps (1.0 s cycle);
head bob 2 px in wides; far limbs in the darker tone; shorter walks made by dropping poses; dummy first, costume after.

### M2 — Test harness and core hardening

**Objective.** A single check command, unit tests with negative cases, and primitives that fail loudly.
**Closes.** A06, A07, A10, A11, A16, A17, A18.
**Rollback point.** `cel-pre-m2`.

**Files and changes.**
- `tests/cel/__init__.py`, `tests/cel/test_core.py`, `test_render.py`, `test_sprite_io.py`, `test_figure.py` — new,
  standard-library `unittest` only. Each rule below gets one passing test and one negative test (Q4).
- `cel/core.py`
  - `Palette`: reject a colour list whose `index` fields are not 0..n-1 in order; reject a ramp index outside the
    list; reject an unknown ramp key; error messages name the material and key.
  - `Layer.fill`, `px`, `rect`, `line`, `poly`, `ellipse`, `sprite`, `capsule`: reject an unknown material and a tone
    outside `0..tones-1` with `ValueError`; `rect` clips all four edges.
  - `ellipse_mask`, `capsule`: compute only inside the shape's bounding box (A18). Output must stay identical.
- `cel/render.py`
  - Validate `scene.json` on load: required keys `name`, `canvas`, `scale`, `output`, `fps`, `layers`; `canvas` times
    `scale` must equal `output`; error names the missing key.
  - Read the layer order from `scene.json` `layers` (A11). `harbor_office/scene.json` gains that key with today's order.
  - Empty-pixel error reports the first empty coordinate.
  - Docstring on `composite` stating the order: stack, tone shift, ramp, then effects, and that effects take the
    light's ramp but not its shift (A16).
  - `light_view` is labelled as a diagnostic and excluded from palette checks (A17). No behaviour change.
- `cel/check.py`
  - Remove the hard-coded 64; read the cap from the palette file. Remove the vacuous `hasattr` clause (A07).
  - Move the "foreground stays out of the lamp" rule to `scenes/harbor_office/checks.py`, loaded if present (A07).
- `tools/check_all.sh` — new. Runs, in order: `python3 -m unittest discover -s tests -t .`; `python3 -m cel.check`
  for every folder under `scenes/` that has a `scene.json`; `python3 -m cel.model_sheet scenes/model_sheet`; the legacy
  freeze diff (C14); a hygiene grep that fails on a home-directory path or an e-mail address in tracked files under
  `cel/ scenes/ palettes/ tools/ tests/ docs/cel/`. Prints `ALL PASS` and exits 0 only if every step passed.

**Frame guard.** Before any change, record the SHA-256 of `still_native.png` and `model_sheet_native.png` built at
`cel-pre-m2`. After M2 both hashes must be unchanged. M2 changes no drawing.

**Test.** `bash tools/check_all.sh` → `ALL PASS`. At least 20 unit tests, at least 8 of them negative cases.
**Exit criteria.** Suite passes; both hashes unchanged; no check in `cel/check.py` names a scene.

---

### M3 — One palette

**Objective.** Every scene draws from the locked 128.
**Closes.** A04. Enforces C5.
**Rollback point.** `cel-pre-m3`.

**Files and changes.**
- `tests/cel/test_palette.py` — new. Pins the SHA-256 of `palettes/tuesday128.json`; fails if the file changes.
- `cel/core.py` `Palette` — a scene palette declares `"source": "palettes/tuesday128.json"` and lists materials only;
  the colour table is read from the source. A scene palette that carries its own `colours` list is rejected.
- `scenes/model_sheet/palette.json` — drop the copied colour list, keep `source` and `materials`.
- `scenes/harbor_office/palette.json` — rewrite every material as shadow, warm and cold ramps of master indexes.
  Method: for each of the current 64 colours take the nearest master colour by Lab distance as a first draft, then fix
  by hand any ramp that is not strictly ordered by lightness or that repeats a colour.
- `cel/check.py` — new generic checks: every ramp is strictly increasing in lightness; warm and cold ramps of one
  material differ in at least three of five tones.
- `scenes/harbor_office/NOTE.md` — replace the palette paragraph.

**Test.** Full suite. The still's used-colour set is a subset of the 128. The model sheet hash is unchanged.
**Exit criteria.** Suite passes; no file under `scenes/` contains a `colours` list; a side-by-side of still v4 and the
remapped still is uploaded to Drive. The remapped still is a working render, not a version for approval.

---

### M4 — Sprites through LibreSprite

**Objective.** Hand-drawn sprites come from LibreSprite, are checked on load, and are counted as hand-placed.
**Closes.** A09, A13. Depends on M1.
**Rollback point.** `cel-pre-m4`.

**Files and changes.**
- `cel/sprite_io.py`
  - `load_png` raises on a colour shared by two of the listed materials unless the call passes an explicit
    `prefer` mapping for that colour (A09). It accepts colours from any of the three ramps and returns the ramp found.
  - New `load_sheet(path, cell_w, cell_h)` for a grid of drawings in one PNG.
  - Sidecar file `<sprite>.json` beside each PNG: `materials`, `anchor` (x, y of the joint the sprite hangs on),
    optional `contact` points by name. The loader requires it.
- `cel/core.py` `Layer` — add a provenance plane: 0 empty, 1 computed fill, 2 placed pixel (`px`), 3 sprite pixel.
  Every primitive sets it.
- `cel/report.py` — new. `python3 -m cel.report scenes/<s> --out <dir>` writes `provenance.json`: pixels per layer by
  class, and the totals. This replaces the hand-typed counts in NOTE.md (A13, C11).
- Folder convention: `scenes/<s>/sprites/<name>.png` plus `<name>.json`; editor sources in
  `scenes/<s>/sprites/src/<name>.ase`. Sources are committed; they are authored data, not renders.
- `docs/cel/LIBRESPRITE.md` — add the sprite naming and export rules.

**Test.** Unit tests: ambiguous colour raises; off-palette colour raises; missing sidecar raises; anchor places the
sprite on its joint; a sheet splits into the right cells; provenance classes sum to the covered pixel count.
**Exit criteria.** Suite passes; one real sprite exported from LibreSprite (from M1 step 7 or newer) is loaded by a
test; `cel.report` runs on `scenes/harbor_office` and its totals equal the composite's pixel count.

---

### M4D — Drawing desk

**Objective.** A way for an agent to draw a cel the way an animator does: guide underneath, previous drawing visible,
rough, clean line, paint, shadow; and to see motion as a pencil test.
**Closes.** A22 (tooling half). Enables C15, C16, C17.
**Rollback point.** `cel-pre-m4d`.

**Files and changes.**
- `cel/desk.py` — new.
  - A cel is a small canvas with its own anchor. Operations, applied in order: `stroke` (a 1 px pixel-perfect line
    through a list of points, a material and a tone), `px` (single pixels), `erase`, `paint` (flood fill from a seed
    point, bounded by drawn pixels, with a material and a tone), `shade` (a closed stroke that lowers or raises tone
    inside it, for the drawn shadow shape). Nothing else puts pixels on a cel.
  - `guide(figure, pose, view)` renders the construction guide for a pose: head-unit levels, joint marks, bone lines,
    width ticks from the figure file. The guide is a separate plane that is never composited into a frame.
  - `onion(previous, next=None)` returns a diagnostic image: the drawing in progress over the guide, with the
    previous drawing (and the next key, if given) faint underneath. Diagnostic colours; excluded from palette checks.
  - Checks on a finished cel: outline closed (a flood from the cel border reaches no painted pixel); every line pixel
    has one or two line neighbours except at marked joins; no doubled corners; no isolated pixels; no unpainted hole
    inside the outline; every colour in the scene palette.
  - Provenance classes 4 (stroke) and 5 (paint or shade inside a drawn outline), added to those from M4.
- Cel file `scenes/<s>/cels/<character>/<drawing>.json`: `canvas`, `anchor`, `figure`, `pose`, `view`, `follows`
  (the drawing it was drawn over, or null), `stage` (`rough`, `clean` or `painted`), and the ordered operation list.
- `cel/pencil.py` — new. `python3 -m cel.pencil scenes/<s> --shot <id> --out <dir>` plays the shot with line pixels
  only, on plain paper tone, at 24 fps, optionally with guides. Accepts cels at stage `rough` or later.
- `cel/desk.py` command line: `python3 -m cel.desk show <cel.json> --out <png> [--onion] [--guide] [--scale 5]`.
- `cel/sprite_io.py` — `to_png(cel)` and `from_png(path)` so a cel can be opened in LibreSprite for viewing with its
  own onion skin, and a hand-corrected PNG can be read back as `px` operations.
- `tests/cel/test_desk.py` — each check with a passing and a failing drawing; fills stop at lines; a leak is caught;
  the same operation list renders to the same bytes.

**How an agent draws one cel (the procedure, used from M5 on).**
1. Render the guide for the pose and, if the drawing follows another, the onion image. Look at it.
2. Build up in stages, saving an image of each stage (the owner's reference, 2026-12-19, shows this order):
   (a) head blob; (b) whole-body silhouette in one flat tone; (c) limbs separated and the silhouette corrected against
   the guide; (d) hair mass; (e) face; (f) form shading in one darker tone; (g) costume over the body; (h) final
   shadow and highlight. Render at x5 and look after each stage. The body is drawn before the clothes.
3. Clean: one closed outline round the result. Run the cel checks until they pass.
4. Look again at 1:1 and x5 beside the previous drawing. Fix proportions against the guide, not by eye alone.
5. Paint, then add the shadow shape as a `shade` stroke. Set `stage` to `painted` only after the pencil test (C17).
6. At most four revision passes per drawing; if it still fails, stop and report with the image attached.
Never start from a generated image, a film frame or another artist's pixels.

**Test.** Full suite, with at least 12 desk tests, 6 of them negative.
**Exit criteria.** Suite passes; one throwaway test cel (a hand, 24 x 24) is drawn through all five steps, passes the
cel checks, round-trips through LibreSprite PNG, and plays in a two-drawing pencil test; its images are in Drive.

---

### M5 — Figure system and model sheet v2   [OWNER GATE]

**Objective.** One figure definition supplies the guide for every drawing; the model sheet is drawn over it, by hand,
in three views and two scales, and checked against it.
**Closes.** A03 (spec side), A08, A12. Open item 1, model-sheet half.
**Rollback point.** `cel-pre-m5`.

**Files and changes.**
- `figures/tuesday_base.json` — new. The ratios now in `cel/figure.py` `SPEC`, moved to data. `figures/dock_worker.json`
  — the harbor character as overrides on the base.
- `cel/figure.py`
  - `Figure.load(path)`; `SPEC` in code is removed (Q5).
  - `bones()` returns bone lengths in native px for a given head size, taken from the ratios.
  - `front`, `side` and a new `three_quarter` become guide builders for `cel/desk.py`: they return levels, joints and
    width ticks and draw nothing that reaches a frame. The shape-built figure is removed from the model sheet.
    Three-quarter shoulder and hip lines are foreshortened by one stated ratio in the figure file.
  - A head guide for the insert canvas, so the close-up head is drawn fresh at that grid, not scaled (Q7).
- `scenes/model_sheet/cels/<figure>/` — drawn cels, made with the M4D procedure. Together they form a character
  design sheet in nine panels (layout after the owner's reference, 2026-12-19; the character is our own):
  1. Turnaround: `front`, `three_quarter`, `side`, `three_quarter_back`, `back`, all the same height on one floor line.
  2. Key face: `head_closeup` on the insert canvas.
  3. Expression sheet: neutral, blink, glance left, glance right, smile, focus, surprise, tired (eight heads).
  4. Hand sheet: open, flat, pinch, fist, point.
  5. Detail callouts: each costume piece and prop drawn alone, larger.
  6. Pose studies: at least six full-body poses the story needs, as clean line.
  7. Build-up strip: the eight stages (a) to (h) of the front view, side by side.
  8. Design rules: a short written list (what never changes about this character).
  9. Palette: the materials this character uses, as ramps from the 128. Each is drawn over its guide; three-quarter follows front, side follows three-quarter.
- `cel/rig.py`
  - `solve` takes bone lengths from `Figure.bones()`; a pose supplies angles only.
  - Joint limits in the figure file (elbow and knee cannot hyperextend); a pose outside limits raises.
  - `reach(shoulder, target, upper, fore, bend)` — two-bone placement so a wrist lands on a point; raises if the
    target is beyond reach.
- `cel/model_sheet.py`
  - Canvas and scale come from `scenes/model_sheet/scene.json` (new file).
  - Three drawn views: front, three-quarter, side, each shown with and without its guide. Second sheet: the drawn
    head close-up, hands and faces.
  - All measurement windows are derived from the returned joints and the figure's widths (Q2).
  - Checks measure the drawings against the guide: at each named level the drawn silhouette's width is within 2 px
    of the spec; drawn height within 1 px in all three views; every cel passes the M4D cel checks; no character pixel
    has a shape-primitive provenance class (C15). Also: three-quarter shoulder width equals the front
    width times the stated ratio within 2 px; bone lengths from `rig.solve` in a neutral pose equal the spec within
    0.05 head; a pose that breaks a joint limit is rejected (negative test).

**Test.** Full suite. Model sheet: at least 24 checks, all passing, for both `tuesday_base` and `dock_worker`.
**Deliver to Drive.** For each figure: `design_sheet.png` (all nine panels, 1920 wide), `turnaround_annotated.png`
(with guides and head units), and each panel as its own image.
**Exit criteria.** Suite passes; deliverables uploaded; **stop for the owner's verdict on the model sheet.** Record it
in `docs/cel/STANDARD.md`. On "needs changes", fix within M5 and gate again.

---

### M6 — Harbor still v5 and the insert   [OWNER GATE]

**Objective.** The still, rebuilt on the figure, the 128 palette and LibreSprite sprites, plus one insert if D3 = A.
**Closes.** A03 (scene side), A05. Open item 1, still half.
**Rollback point.** `cel-pre-m6`.

**Files and changes.**
- `scenes/harbor_office/poses.json` — new. Pose `pin_slip`: joint angles for the `dock_worker` figure.
- `scenes/harbor_office/layers/character.py` — delete the local `ROOT`, `BONES` and every capsule, polygon and typed
  grid. The layer places drawn cels from `scenes/harbor_office/cels/dock_worker/`. The pose `pin_slip` and
  `rig.reach` (near wrist on the slip's contact point) produce the guide; the worker is then drawn over it as one
  figure with the M4D procedure, following the model sheet's three-quarter drawing.
- `scenes/harbor_office/layers/background.py`, `midground.py` — redrawn the same way: a line layout of the room and
  each prop as cels (perspective lines as the guide), then paint, then drawn wear and texture on the lower wall and
  floor. Large flat fills are allowed only inside a drawn outline. No noise, no random numbers.
- `scenes/harbor_office/shots/s01_wide.json` — new. Canvas C1, the layer list, pose `pin_slip`.
- If D3 = A: `scenes/harbor_office/shots/s02_insert.json` on canvas C2, with its own layer modules under
  `scenes/harbor_office/insert/`. The hand, slip, clip and desk edge are redrawn at the insert grid (Q7). The same
  world positions are used: the slip, clip and fingertip sit where the wide shot puts them (Q5).
- `scenes/harbor_office/checks.py` — contact within 1 px (C8); in the insert, the hand's bounding box is at least
  12 px inside the frame (C9); the brightest region is the slip.
- `cel/render.py` — accepts `--shot <id>`.

**Test.** Full suite; `python3 -m cel.render scenes/harbor_office --shot s01_wide --out <dir>` and the same for
`s02_insert` exit 0; `python3 -m cel.report` output attached.
**Deliver to Drive.** For each shot: still, native still, each layer, the palette swatch, `provenance.json`, and a
one-page note that states the provenance totals and where it falls short of the references.
**Exit criteria.** Suite passes; deliverables uploaded; **stop for the owner's scores on criteria 2 and 4.** Pass is 3
of 4 on each (C12). Below that, fix within M6 and gate again. No animation work starts before this gate passes.

---

### M7 — Timeline, frames and video   [OWNER GATE]

**Objective.** The approved still moves: one silent shot, drawn key by key, held and stepped the way the references are.
**Closes.** A01, A02.
**Rollback point.** `cel-pre-m7`.

**Files and changes.**
- Drawing order, per shot: (1) keys, each drawn over the previous key with the onion image; (2) breakdowns between
  keys; (3) in-betweens only where the exposure sheet calls for a new drawing. All at stage `clean`, unpainted.
  (4) `python3 -m cel.pencil` for the shot; upload the line test. **Stop for the owner to view it at speed (C17).**
  (5) After approval, paint and shade every drawing, then render the shot.
- `cel/timeline.py` — new. Reads the exposure sheet in a shot file: for each track, a list of
  `{frame, drawing, hold}`. Tracks: `pose`, `face`, `hand_near`, `hand_far`, `light`, `effects`. Resolves, for any
  frame, which drawing each track shows. Rejects overlapping or unordered entries and a wide shot that exceeds 12 new
  drawings in any 24-frame window (C4).
- `cel/render.py` — layer modules receive the resolved drawings for the frame; a layer whose inputs did not change is
  reused from cache; `--frames a-b` writes `frames/%05d.png`.
- `cel/encode.py` — new. Calls ffmpeg: 24 fps, 1920 x 1080, H.264, no scaling filter. Writes `<shot>_<sha>.mp4`.
- `scenes/harbor_office/shots/s01_wide.json`, `s02_insert.json` — exposure sheets. Target: about 4 s each. Wide: the
  worker settles, glances at the door, returns (eyes lead, lids, then head, Q9); at least 60% of frames are exact
  holds. Insert: the finger comes down on the slip on ones over about 1.5 s, flattens on contact (Q8), holds.
- `scenes/harbor_office/poses.json` — the extra poses the sheets name.
- `cel/check.py` — shot checks: frame count matches the sheet; determinism over the whole shot (C6); contact on every
  contact frame (C8); shifting the whole sheet by 5 frames gives the same drawings 5 frames later.
- `tests/cel/test_timeline.py` — resolution, holds, rejection cases.

**Test.** Full suite. `ffprobe` on each MP4: `r_frame_rate=24/1`, 1920 x 1080, frame count equals the sheet. Decoding
frame 0 of the MP4 and comparing with `frames/00000.png` gives a mean absolute error under 2 of 255 per channel.
**Deliver to Drive.** Both MP4s, a cut of wide then insert (cut placed on a hold, Q10), and a contact sheet.
**Exit criteria.** Suite passes; **stop for the owner's at-speed viewing (Q1).** Record the verdict and any timestamp.

---

### M8 — Sound and the sound-on review   [OWNER GATE]

**Objective.** The approved shot with sound, measured and then listened to.
**Closes.** The "nothing has been heard" gap (Q11); C13.
**Rollback point.** `cel-pre-m8`.

**Files and changes.**
- `scenes/harbor_office/audio/cues.json` — new. Each cue: `event` (a named frame in the exposure sheet, for example
  the fingertip contact), `source`, `gain`. Cues are tied to events, so retiming the picture retimes the sound.
- `cel/sound.py` — new. Builds a stereo WAV from the cues and measures integrated loudness and true peak with
  ffmpeg's `ebur128` filter. Sources are either synthesised in this module or recorded files supplied by the owner;
  no downloaded or generated-by-model audio. Does not import from `pbs`.
- `cel/encode.py` — muxes the WAV; AAC 48 kHz.
- `cel/check.py` — audio checks: each cue's onset is within 1 frame of its event; loudness and peak meet C13; the
  5-frame shift test moves every onset by exactly 5 frames.

**Test.** Full suite. `ffprobe` shows one video and one audio stream. Loudness -14 LUFS within 0.5; peak at or under
-1.5 dBTP.
**Deliver to Drive.** The MP4 with sound and the WAV.
**Exit criteria.** Suite passes; **stop for the owner to watch with sound on.** The ledger's "Heard" line records who
listened and the verdict. Only the owner's listening counts.

---

### M9 — Documentation, pins, close-out

**Objective.** The tool can be run and maintained from its documents alone.
**Closes.** A14 (remainder), A19, A20, A21.
**Rollback point.** `cel-pre-m9`.

**Files and changes.**
- `docs/cel/README.md` — what the tool is, the data flow in section 2.1, how to add a scene, a figure, a shot.
- `docs/cel/RUNBOOK.md` — build, render a shot, re-run, where logs and outputs go, what each failure message means.
- `docs/cel/CONFIG.md` — every key in `scene.json`, shot files, figure files, palette files, sprite sidecars, cues.
- `requirements.txt` — unchanged (legacy). `requirements-cel.txt` — new, numpy and Pillow pinned to the versions the
  suite passed on. State the Python version and that ffmpeg is required.
- `CHANGELOG.md` — new, one entry per milestone.
- Drive: add a line to the top of the Claude reviews file saying it is the continuation of REVIEWS.md (A21).
- If D2 = B: merge the branch into `main` now with `--no-ff`.

**Test.** Full suite on `main`. A fresh clone into an empty folder runs `bash tools/check_all.sh` to `ALL PASS`.
Every command in `RUNBOOK.md` is executed once and its output matches the document.
**Exit criteria.** Suite passes from a fresh clone; the three documents exist and match the code; closing entries in
HANDOFF.md and TURN-STATUS.md list every milestone, its closing commit and its Drive folder.

---

### 4.1 Milestone map

| M | Name | Depends on | Owner gate | Closes open item | Closes register |
|---|---|---|---|---|---|
| M0 | Standard and branch | owner decisions | yes | 3; schedules 1, 2 | A14 (part) |
| M1 | LibreSprite | M0 | no | 4 | A15 |
| M2 | Harness and core | M0 | no | — | A06, A07, A10, A11, A16, A17, A18 |
| M3 | One palette | M2 | no | — | A04 |
| M4 | Sprites | M1, M3 | no | — | A09, A13 |
| M4D | Drawing desk | M4 | no | — | A22 (tooling) |
| M5 | Figure and model sheet | M4D | yes | 1 (model sheet) | A03, A08, A12, A22 |
| M6 | Still v5 and insert | M5 | yes | 1 (still) | A03, A05 |
| M7 | Timeline and video | M6 approved | yes | — | A01, A02 |
| M8 | Sound | M7 approved | yes | sound-on gap | — |
| M9 | Docs and close-out | M8 | no | — | A14, A19, A20, A21 |

M1 and M2 touch different files and may run in either order. Nothing else runs out of order.

---

## 5. Execution protocol for Codex Astra 6.3

1. **Read first.** Before any command: this file, `HANDOFF.md` (newest entry), `docs/cel/STANDARD.md` once it exists,
   and the newest `TURN-STATUS.md` in the Drive Pixel Studio folder.
2. **One milestone at a time.** Work only on the current milestone's listed files. If a fix needs a file that is not
   listed, stop and report; do not widen scope. No refactors, renames or style changes outside the listed work.
3. **Never touch** `pbs/`, `episodes/`, `shows/`, `studio.json`, `archive/`, `benchmarks/`, `style-tests/`, or
   `docs/reference-study/` (except the two one-line banners in M0). Do not import from `pbs`.
4. **Tag before you start.** Cut and push `cel-pre-mN` before the first commit of milestone N.
5. **Small commits.** One logical change each. Run the suite before every push. Message format:
   `M<N>: <what changed>`. Never force-push, never rewrite history, never delete a tag.
6. **Ledgers at every handoff.** At the start and end of each milestone, and at every stop, add an entry at the top of
   `HANDOFF.md` and the same entry to `TURN-STATUS.md` in Drive, with the fields: Did, Checks (commands and counts),
   Heard, Renders (Drive folder name), Next, Owns. End with exactly one of: `TURN: Codex`, `TURN: Owner (gate M<N>)`,
   `TURN: Claude (review M<N>)`. If the Drive file cannot be edited in place, upload a new `TURN-STATUS.md` and rename
   the old one "superseded".
7. **Done means the full suite.** A milestone is done only when `bash tools/check_all.sh` prints `ALL PASS` on the
   pushed commit, every exit criterion is met, and the deliverables are in Drive. State any check that could not run.
8. **Owner gates are hard stops.** At M0, M5, M6, M7 and M8, stop after uploading and wait. Do not start the next
   milestone, and do not score the work on the owner's behalf. Your own marking may be stated, labelled as yours.
9. **Stop and report, change nothing further, when:**
   - any exit criterion or any check fails and the fix is outside the milestone's listed files;
   - a frame guard hash changes in a milestone that says it must not;
   - the legacy freeze diff is not empty;
   - an instruction here conflicts with the cel standard or with the owner's rules below;
   - a tool, library or app is missing, or an install, upgrade or download would be needed;
   - the palette file's hash test fails;
   - the same failure has been attempted twice without progress.
   The report names the milestone, the failing command, its output, and what you would do next.
10. **Owner's standing rules.** No AI image generation, no tracing, no copied pixels. Reference films are for
    principles only and are never committed or uploaded. Renders go to Drive, not git. Install nothing without asking.
    Publish nothing. No personal details, e-mail addresses or home-directory paths in any commit. No secrets in code.
11. **Honest reporting.** Say "built", "tested" or "accepted" and mean it: built = the file exists; tested = a named
    check passed; accepted = the owner said so. A passing render is not acceptance.
12. **Review.** Claude reviews a closed milestone when the owner asks or when an entry ends
    `TURN: Claude (review M<N>)`. Fix must-fix findings before the next milestone.
13. **Drawing.** From M5 on, every character and prop drawing is made with the M4D procedure and stored as a cel
    file. Look at every drawing you make, at 1:1 and x5, before committing it; a drawing that only passed the checks
    has not been reviewed. Do not generate drawings procedurally (no loops or formulas that emit a figure's outline),
    and do not use any image-generation model. Log, per drawing, how many revision passes it took.

---

## 6. Open-item ledger

| # | Open item | Where it is resolved | State after this plan |
|---|---|---|---|
| 1 | Verdict on cel v4 and the model sheet | v4: recommendation "not accepted, base to refine", recorded at M0. Model sheet: gate at M5. Still: gate at M6. | Scheduled |
| 2 | Sound-on review of `stamp_face_12b0b98.mp4` | D4 at M0 (review or waive) | Awaiting owner |
| 3 | Governing standard and merge | D1 and D2 at M0 | Awaiting owner |
| 4 | LibreSprite crash | M1 | Scheduled; hypothesis recorded |
| — | Checker restart criteria | D5 at M0 | Awaiting owner |
