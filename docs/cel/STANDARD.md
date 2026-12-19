# Cel production standard

Effective 2026-12-19 under [the overhaul plan](../../OVERHAUL-PLAN.md), section 3. These rules replace the legacy roadmap gates. The owner judges creative quality against TUESDAY and Line. A successful build or check does not establish acceptance.

## Owner decisions on 2026-12-19

| ID | Decision |
|---|---|
| D1 | A. Apply C1–C17 below. Retire the earlier roadmap gates. |
| D2 | A. Merge the harbor cel branch into main now. Keep the legacy engine frozen at `legacy-pbs-freeze`. |
| D3 | Pending. Ask the owner before M6 whether to allow one close insert of the harbor scene. C2 and C9 specify the requirements if approved. |
| D4 | A. The owner reported good sound on `stamp_face_12b0b98.mp4` with no timestamped objection. This closes the legacy sound item only. |
| D5 | A. Keep the five-minute turn checker off. Run the milestone checks before each push. |
| D6 | Agents draw original pixel cels stroke by stroke using the M4D guide and onion skin procedure. No image generation, tracing or copied pixels. |

## Acceptance rules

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

## Review record

The harbor v4 still is a baseline for refinement. Claude recommended against accepting it. No owner score is recorded. The existing model sheet is a construction study. The owner reviews the drawn model sheet at M5, the rebuilt still and any approved insert at M6, the pencil test and painted shot separately at M7, and the sound-on cut at M8.
