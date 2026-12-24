# Vortex scene: acted animation, grey plan

The owner asked for this passage to be animated the way The Last Train was started: people who move and act, planned in grey first. It replaces the panel motion test (`panel-motion/`) as the direction. The grey figures are construction only and will not appear in the finished picture.

| Shot | Time | What the audience must understand | Key poses to draw |
|---|---|---|---|
| 1 run | 0.0 to 3.0 | The vortex is catching up. They run, then leap | run, push off, turn in the air |
| 2 land | 3.0 to 6.9 | They land facing it, skid back, dig in | land, skid with one hand down, brace |
| 3 grit | 6.9 to 11.0 | The hero sees how bad it is, slips, holds | head down, looks up, slip, strain |
| 4 lost | 11.0 to 12.6 | Another fighter loses their grip | hands tear loose, lifted, reaching |
| 5 catch | 12.6 to 13.4 | The hero catches the wrist | reach, hand closes |
| 6 hold | 13.4 to 15.2 | He leans back and cannot hold for long | full stretch, lean |
| 7 beam | 15.2 to 16.9 | A beam from the sky hits the vortex | shield the eyes |
| 8 blast | 16.9 to 21.0 | The blast shoves them back. He lowers his arm and rises | shoved, arm down, rises |

**Invented by Claude, waiting for the owner:** the run-up (shot 1), the lost grip and the wrist catch (shots 4 to 6), and the hero rising at the end. They are not in the source.

## Run it
    python3 scene.py film out/v.mp4
    python3 checks.py

`checks.txt` holds the last result: 30 pass, 1 fails. The failure: one fighter's hand moves 78 cm between two drawings during the leap; the limit is 75 cm. The checks cover reach, planted feet, the wrist hold, sinking, jumps and distance from the vortex. They do not judge acting.

`key-poses.png` shows 15 moments. The run is the approved one from `pillar-09-run`, unchanged.
