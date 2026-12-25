# Progress

The current state of the work, updated with every save. History is in the commit log and `memory.md`.

## Vortex scene, acted (current)
Grey plan with moving, acting figures: 21 seconds, 8 shots (`pillar-10-vortex/`). 30 checks pass, 1 fails (one hand is too fast in the leap). Draft, to be refined; not approved. **Owner's decision 2026-12-24: the finished scene is in full colour.** Open: do the added story moments (wrist catch and others) stay? Next: refine the grey film; one AI test picture guided by the original panels, checked for likeness; then key poses. AI images are allowed by the owner for this scene only (2026-12-24); priorities are consistency, continuity and fidelity to the source characters.

## Panel motion test: SET ASIDE
Moving the existing panels (`panel-motion/`). The owner wants acted animation instead.

## The Last Train: ON HOLD
Put on hold by the owner on 2026-12-24. Nothing deleted.

| Step | State |
|---|---|
| 1. Beat sheet | Done, written by Claude, not yet read by the owner |
| 2. Overhead plan | Done. Owner likes it |
| 3. Side view | Done |
| 4. Timeline | Done, new |
| 5. Acting plan | Done in grey, new |
| 6. Hands and props | Done, new |
| 7. Light and weather | Done, new |
| 8. Shot sheet | Version 2 done. Owner said version 1 of the grey layout is good |
| 9. Checks | 218 pass, none fail. 32 of 32 tests of the checker pass |
| 10. Silent test | Three rounds. The train leaving is now clear. How many hours pass is still guessed. See `SILENT-TEST.md` |
| Owner's go on version 3 | Waiting |
| 11. Character sheets | Third pass done: likeness close, coat and hands steady in motion (`collab/002-characters/`). Fourth pass done: shoe attached in every drawing of shot 05, better hands, hair and looking up. Fifth pass done: the coat swings one panel at a time. Sixth pass done: coats fold over the bench, bag rests beside Eli, stray patch gone, hands grip the umbrella. Still off: Eli's waiting hands sit palms up, and his hand is thumb-down once the umbrella is open. Not approved |
| 11b. Place and prop sheets | Owner approved Dot's written direction on 2026-12-24. Dot's sheets are the design direction; Codex is now drawing the real ones in code (`collab/003-shot05-still/`) |
| **Production art gate** | **NOT YET PASSED.** The first proof is one finished pencil still of shot 05 at 9.3 s. No more animated shots until it passes. Fourth pass: tail lamps are dim, large quiet areas, Eli reads first. Fixed layers do not change between frames. With the art director for a decision |
| 12 to 14 | Not started |

Sheets: `pillar-08-space/plans/last_train/`

### Changed in version 3
- Eli uses the run the owner approved on 2026-12-24. It follows his path, then brakes in four shortening steps. Planted feet do not slide.
- The train is in view during the side run, and the camera holds still while it leaves.
- The umbrella is offered handle first with its point down.
- The bag strap crosses his body from the right shoulder to the left hip.
- The station exit marker sits on its door, and the train sits on its rails. Both are now checked.

### Changed in version 2
- A station clock, the lamps and the light show that he waits all night. Before, the jump at 17 s was easy to miss.
- Rain, easing off at the end. It was missing, so the umbrella had no reason.
- He reaches for the train as it leaves; his head follows it, then drops.
- He slumps and rubs his hands while waiting, instead of sitting still.
- The camera moves in on the hand-over so both hands can be seen.
- People turn their heads towards what they look at. Stand-in faces can smile.
- A copy without labels, for the silent test.

### Known limits
- Block figures. Eli's run is the approved one; the stranger's walk is a simple stand-in. No finger grips, cloth or real faces.
- Version 3 has been checked from stills only, not watched at full speed.

## Foundation
| Part | State |
|---|---|
| Walk | Approved by the owner |
| Run | Approved by the owner on 2026-12-24 (`pillar-09-run/`) |
| Camera, hands and mouths, joints, face and shoulders, body | Built, not approved |
| Heads by Codex, third pass | Not approved. Faults listed in `collab/002-characters/REQUEST.md` |
| Second place through the same planner (The Shop Door) | 38 checks pass |

## To do, passed on by Dot on 2026-12-24
- Paper must be neutral white with black pencil. Our pencil sheets and the run videos still use a warm cream paper.
- Done: train and rails check, and the exit marker, each with a broken example that is refused.
- Shot 05 proof (9 to 12 s), drawn Eli in the film's camera, on twos (36 drawings) and ones (72), with an exposure sheet: built with `shot_proof.py`. Shoe and coat fixed; only Eli's drawing rate differs between the two versions. Waiting for a full-speed review and the owner's verdict. Station and train are still layout lines.
- Grey layout faults listed in `pillar-08-space/plans/last_train/SILENT-TEST.md`.
