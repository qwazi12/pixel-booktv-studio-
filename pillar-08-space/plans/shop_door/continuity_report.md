# The Shop Door: layout and continuity report

Mechanical result: **PASS** (41 passed, 0 warnings, 0 failed, 0 unknown). Data 1fee07bbb57a8683, checker 3.

This says the plan is consistent. It does not say the scene reads well; that is a separate look by a person.

| Result | Rule | Where | What was measured | Needed |
|---|---|---|---|---|
| PASS | SCALE | runner | height 1.7 m | 1.45 to 2.05 m |
| PASS | SCALE | shop_door.door_height | 2.08 m | 1.95 to 2.4 m |
| PASS | SCALE | shop_door.door_width | 0.88 m | 0.7 to 1.2 m |
| PASS | SCALE | shop_door.handle_height | 1.02 m | 0.85 to 1.2 m |
| PASS | SCALE | shop_door.leaf | drawn 2.08 m, stated 2.08 m | within 0.05 m |
| PASS | PATH | runner | stays on walkable ground | whole body width on walkable ground |
| PASS | SOLID | runner | closest 0.37 m | no overlap |
| PASS | ARM_SNAP | runner | hands move smoothly | no single-frame leap |
| PASS | JUMP | runner | fastest 4.6 m/s | under 9 m/s |
| PASS | REACH_LEG | runner | longest miss 0.9 cm at 1.83s | under 2 cm |
| PASS | REACH_ARM | runner | longest miss 0.0 cm at 0.00s | under 2 cm |
| PASS | FOOT_SLIDE | runner | 0.0 mm between frames | under 2 mm while planted |
| PASS | FOOT_DRAG | runner | drawn foot moves 0.2 mm between frames at 0.08s | under 6 mm while down |
| PASS | FOOT_SINK | runner | drawn foot 0 mm under the ground at 0.00s | at most 12 mm |
| PASS | FOOT_FLOOR | runner | 0.0 cm off the ground, 0 frames off the walkable area | on the ground |
| PASS | FACING | runner | body and travel differ by 11 deg at 3.75s | under 60 deg while moving |
| PASS | FLOATING | runner | 0 frames with no foot down outside a run | none |
| PASS | PACE | runner run | top speed 4.6 m/s | 1.9 to 8.0 m/s |
| PASS | GAZE | runner 0s | shop_door.handle is 14 deg from straight ahead | under 100 deg |
| PASS | ACCESS | shop_door | door opens onto walkable ground | standing room 0.6 m in front |
| PASS | PROP_USE | shop_door | changes 5.0 to 6.4s, runner holds it 4.6 to 7s | held before and throughout |
| PASS | STORY | reaches at 4.6s | The runner is at the door before pulling it: 0.5 m | < 1.2 |
| PASS | STORY | faces at 4.6s | The runner faces the door: 26 deg off | < 45 |
| PASS | TIMELINE | A | 0 to 3s | no gap or overlap, on whole frames |
| PASS | TIMELINE | B | 3 to 7s | no gap or overlap, on whole frames |
| PASS | TIMELINE | end | 7s of 7s | shots fill the film |
| PASS | CAM_PLACE | shot A | camera at [1.08, 1.5, -4.6] (Camera stands in the road, clear of the runner) | on walkable ground, clear of solids |
| PASS | CAM_LENS | shot A | 36 deg | 15 to 75 deg |
| PASS | FRAMING | shot A runner | 100% in frame at 0.00s | at least 95% |
| PASS | HIDDEN | shot A runner | 100% unobstructed at 0.00s | at least 60% |
| PASS | ALIVE | shot A | subject changes by 200% between samples | over 5%, or a stated hold |
| PASS | CAM_PLACE | shot B | camera at [-1.3, 1.5, 0.1] | on walkable ground, clear of solids |
| PASS | CAM_LENS | shot B | 48 deg | 15 to 75 deg |
| PASS | FRAMING | shot B runner | 100% in frame at 3.00s | at least 95% |
| PASS | HIDDEN | shot B runner | 100% unobstructed at 3.00s | at least 50% |
| PASS | FRAMING | shot B shop_door | 100% in frame at 3.00s | at least 95% |
| PASS | HIDDEN | shot B shop_door | 46% unobstructed at 3.00s | at least 20% |
| PASS | ALIVE | shot B | subject changes by 129% between samples | over 5%, or a stated hold |
| PASS | AXIS | shot A | camera right of the line 'pavement run', action goes screen right | same side unless re-established |
| PASS | AXIS | shot B | camera left of the line 'to the door', action goes screen left | same side unless re-established |
| PASS | CUT | A to B | view turns 43 deg, size changes 2.0 times | 25 deg or 1.35 times |
