# The Last Train: layout and continuity report

Mechanical result: **PASS** (218 passed, 0 warnings, 0 failed, 0 unknown). Data 592b5e509286add0, checker 3.

This says the plan is consistent. It does not say the scene reads well; that is a separate look by a person.

| Result | Rule | Where | What was measured | Needed |
|---|---|---|---|---|
| PASS | SCALE | eli | height 1.8 m | 1.45 to 2.05 m |
| PASS | SCALE | stranger | height 1.64 m | 1.45 to 2.05 m |
| PASS | SCALE | train.door_height | 2.0 m | 1.85 to 2.3 m |
| PASS | SCALE | train.door_width | 1.3 m | 0.8 to 1.9 m |
| PASS | SCALE | train.car_width | 3.0 m | 2.5 to 3.4 m |
| PASS | SCALE | train.door_a | drawn 2.00 m, stated 2.0 m | within 0.05 m |
| PASS | SCALE | bench.seat_height | 0.45 m | 0.38 to 0.52 m |
| PASS | SCALE | bench.width | 2.4 m | 1.0 to 3.0 m |
| PASS | PATH | eli | stays on walkable ground | whole body width on walkable ground |
| PASS | SOLID | eli | closest 0.01 m | no overlap |
| PASS | ARM_SNAP | eli | hands move smoothly | no single-frame leap |
| PASS | JUMP | eli | fastest 4.5 m/s | under 9 m/s |
| PASS | PATH | stranger | stays on walkable ground | whole body width on walkable ground |
| PASS | SOLID | stranger | closest 0.02 m | no overlap |
| PASS | ARM_SNAP | stranger | hands move smoothly | no single-frame leap |
| PASS | JUMP | stranger | fastest 1.2 m/s | under 9 m/s |
| PASS | FORCE | train 0-8.9s | 0.00 m/s2 | at most 1.5 |
| PASS | FORCE | train 8.9-17.5s | 1.40 m/s2 | at most 1.5 |
| PASS | TRAVEL | train | front 0 deg, travels 0 deg | within 5 deg |
| PASS | REACH_LEG | eli | longest miss 0.0 cm at 0.00s | under 2 cm |
| PASS | REACH_ARM | eli | longest miss 0.0 cm at 0.00s | under 2 cm |
| PASS | FOOT_SLIDE | eli | 0.0 mm between frames | under 2 mm while planted |
| PASS | FOOT_DRAG | eli | drawn foot moves 0.4 mm between frames at 7.08s | under 6 mm while down |
| PASS | FOOT_SINK | eli | drawn foot 0 mm under the ground at 0.00s | at most 12 mm |
| PASS | FOOT_FLOOR | eli | 0.0 cm off the ground, 0 frames off the walkable area | on the ground |
| PASS | FACING | eli | body and travel differ by 23 deg at 15.88s | under 60 deg while moving |
| PASS | FLOATING | eli | 0 frames with no foot down outside a run | none |
| PASS | PACE | eli run | top speed 4.5 m/s | 1.9 to 8.0 m/s |
| PASS | PACE | eli walk | top speed 1.4 m/s | 0.3 to 2.3 m/s |
| PASS | SEAT | eli | seat 0.45 m high for a 1.8 m person | 0.20 to 0.31 of height |
| PASS | SEAT | eli | sits facing 90 deg, seat faces 90 deg | within 25 deg |
| PASS | SEAT | eli | shins 2 deg from upright when seated | under 18 deg |
| PASS | SEAT | eli | stands 0.48 m from the seat before sitting | under 0.75 m |
| PASS | GAZE | eli 0s | train.door is 4 deg from straight ahead | under 100 deg |
| PASS | GAZE | eli 9s | train.rear is 56 deg from straight ahead | under 100 deg |
| PASS | GAZE | eli 14.6s | bench.centre is 2 deg from straight ahead | under 100 deg |
| PASS | GAZE | eli 16.3s | track.view is 0 deg from straight ahead | under 100 deg |
| PASS | GAZE | eli 20.2s | stranger is 81 deg from straight ahead | under 100 deg |
| PASS | GAZE | eli 22.6s | umbrella.grip is 58 deg from straight ahead | under 100 deg |
| PASS | GAZE | eli 24.5s | stranger is 94 deg from straight ahead | under 100 deg |
| PASS | GAZE | eli 25.3s | umbrella.grip is 67 deg from straight ahead | under 100 deg |
| PASS | GAZE | eli 25.8s | stranger is 91 deg from straight ahead | under 100 deg |
| PASS | GAZE | eli 26.5s | track.view is 0 deg from straight ahead | under 100 deg |
| PASS | REACH_LEG | stranger | longest miss 0.1 cm at 20.42s | under 2 cm |
| PASS | REACH_ARM | stranger | longest miss 0.0 cm at 0.00s | under 2 cm |
| PASS | FOOT_SLIDE | stranger | 0.0 mm between frames | under 2 mm while planted |
| PASS | FOOT_DRAG | stranger | drawn foot moves 0.0 mm between frames at 0.00s | under 6 mm while down |
| PASS | FOOT_SINK | stranger | drawn foot 0 mm under the ground at 0.00s | at most 12 mm |
| PASS | FOOT_FLOOR | stranger | 0.0 cm off the ground, 0 frames off the walkable area | on the ground |
| PASS | FACING | stranger | body and travel differ by 51 deg at 20.46s | under 60 deg while moving |
| PASS | FLOATING | stranger | 0 frames with no foot down outside a run | none |
| PASS | PACE | stranger walk | top speed 1.8 m/s | 0.3 to 2.3 m/s |
| PASS | SEAT | stranger | seat 0.45 m high for a 1.64 m person | 0.20 to 0.31 of height |
| PASS | SEAT | stranger | sits facing 90 deg, seat faces 90 deg | within 25 deg |
| PASS | SEAT | stranger | shins 6 deg from upright when seated | under 18 deg |
| PASS | SEAT | stranger | stands 0.48 m from the seat before sitting | under 0.75 m |
| PASS | GAZE | stranger 18.92s | bench.centre is 32 deg from straight ahead | under 100 deg |
| PASS | GAZE | stranger 20.9s | track.view is 0 deg from straight ahead | under 100 deg |
| PASS | GAZE | stranger 21.9s | eli is 85 deg from straight ahead | under 100 deg |
| PASS | GAZE | stranger 27.6s | track.view is 0 deg from straight ahead | under 100 deg |
| PASS | ACCESS | train | door opens onto walkable ground | standing room 0.6 m in front |
| PASS | OPENING | station.exit | 0.02 m outside the drawn door | inside it, within 0.10 m |
| PASS | OPENING | train.door | 0.04 m outside the drawn door | inside it, within 0.10 m |
| PASS | RAILS | train | 0 deg between train and rails | under 1 deg |
| PASS | RAILS | train | a wheel is 0 cm off its rail | within 2 cm |
| PASS | PROP_HELD | umbrella | always in a hand | at least one hand |
| PASS | PROP_JUMP | umbrella | fastest 1.8 m/s | under 4 m/s |
| PASS | PROP_CLEAR | umbrella | touches nobody | no overlap with a body |
| PASS | PROP_OWNER | umbrella | both hold it for 0.60s | at least 0.25s |
| PASS | PROP_USE | umbrella_open | changes 25.4 to 26.2s, eli holds it 23.7 to 30s | held before and throughout |
| PASS | STORY | chase at 5s | Eli runs the same way the train will leave: 0 deg apart | <= 30 |
| PASS | STORY | doors_first at 8.6s | The doors finish closing before Eli gets there: 7.9 m | > 5 |
| PASS | STORY | doors_shut at 8.9s | Doors are shut before the train moves: 0.00 | < 0.01 |
| PASS | STORY | stops_short at 11s | Eli stops before the point where the doors were: 2.00 m short | > 0.5 |
| PASS | STORY | stopped at 11.2s | Eli is standing still: 0.00 m/s | < 0.05 |
| PASS | STORY | gone at 14s | The train is well away when Eli turns round: 14.9 m | > 5 |
| PASS | STORY | bench_rails at 16s | The bench faces the rails: 0 deg off | < 10 |
| PASS | STORY | side_by_side at 22s | They sit next to each other, facing the same way: 0 deg apart | <= 10 |
| PASS | STORY | sheltered_eli at 26.5s | The open umbrella covers Eli: head 0.55 m from the centre, cover reaches 0.66 m, 0.50 m above | <=  |
| PASS | STORY | sheltered_stranger at 26.5s | The open umbrella covers the stranger: head 0.59 m from the centre, cover reaches 0.66 m, 0.56 m above | <=  |
| PASS | STORY | dawn at 29.5s | The sun is up by the end: 0.93 | > 0.6 |
| PASS | TIMELINE | 01 | 0 to 2s | no gap or overlap, on whole frames |
| PASS | TIMELINE | 02 | 2 to 4s | no gap or overlap, on whole frames |
| PASS | TIMELINE | 03 | 4 to 7s | no gap or overlap, on whole frames |
| PASS | TIMELINE | 04 | 7 to 9s | no gap or overlap, on whole frames |
| PASS | TIMELINE | 05 | 9 to 12s | no gap or overlap, on whole frames |
| PASS | TIMELINE | 06 | 12 to 14s | no gap or overlap, on whole frames |
| PASS | TIMELINE | 07 | 14 to 17s | no gap or overlap, on whole frames |
| PASS | TIMELINE | 08 | 17 to 19s | no gap or overlap, on whole frames |
| PASS | TIMELINE | 09 | 19 to 22s | no gap or overlap, on whole frames |
| PASS | TIMELINE | 10 | 22 to 25s | no gap or overlap, on whole frames |
| PASS | TIMELINE | 11 | 25 to 27s | no gap or overlap, on whole frames |
| PASS | TIMELINE | 12 | 27 to 30s | no gap or overlap, on whole frames |
| PASS | TIMELINE | end | 30s of 30s | shots fill the film |
| PASS | CAM_PLACE | shot 01 | camera at [1.7, 1.75, 4.42] | on walkable ground, clear of solids |
| PASS | CAM_LENS | shot 01 | 30 deg | 15 to 75 deg |
| PASS | FRAMING | shot 01 eli | 100% in frame at 0.00s | at least 95% |
| PASS | HIDDEN | shot 01 eli | 100% unobstructed at 0.00s | at least 60% |
| PASS | FRAMING | shot 01 train | 100% in frame at 0.00s | at least 95% |
| PASS | HIDDEN | shot 01 train | 96% unobstructed at 0.00s | at least 30% |
| PASS | ALIVE | shot 01 | subject changes by 45% between samples | over 5%, or a stated hold |
| PASS | CAM_PLACE | shot 02 | camera at [1.3, 0.42, 21.82] | on walkable ground, clear of solids |
| PASS | CAM_LENS | shot 02 | 42 deg | 15 to 75 deg |
| PASS | FRAMING | shot 02 eli.feet | 100% in frame at 2.00s | at least 95% |
| PASS | HIDDEN | shot 02 eli.feet | 98% unobstructed at 2.00s | at least 60% |
| PASS | ALIVE | shot 02 | subject changes by 209% between samples | over 5%, or a stated hold |
| PASS | CAM_PLACE | shot 03 | camera at [-1.0, 1.45, 30.72] | on walkable ground, clear of solids |
| PASS | CAM_LENS | shot 03 | 34 deg | 15 to 75 deg |
| PASS | FRAMING | shot 03 eli | 100% in frame at 4.00s | at least 95% |
| PASS | HIDDEN | shot 03 eli | 100% unobstructed at 4.00s | at least 60% |
| PASS | FRAMING | shot 03 train | 91% in frame at 4.00s | at least 60% |
| PASS | HIDDEN | shot 03 train | 93% unobstructed at 4.00s | at least 40% |
| PASS | ALIVE | shot 03 | subject changes by 85% between samples | over 5%, or a stated hold |
| PASS | CAM_PLACE | shot 04 | camera at [1.9, 1.5, 45.6] | on walkable ground, clear of solids |
| PASS | CAM_LENS | shot 04 | 40 deg | 15 to 75 deg |
| PASS | FRAMING | shot 04 train.doorway | 100% in frame at 7.00s | at least 95% |
| PASS | HIDDEN | shot 04 train.doorway | 100% unobstructed at 7.00s | at least 0% |
| PASS | FRAMING | shot 04 train.door_a | 100% in frame at 7.00s | at least 95% |
| PASS | HIDDEN | shot 04 train.door_a | 100% unobstructed at 7.00s | at least 60% |
| PASS | FRAMING | shot 04 train.door_b | 100% in frame at 7.00s | at least 95% |
| PASS | HIDDEN | shot 04 train.door_b | 100% unobstructed at 7.00s | at least 60% |
| PASS | ALIVE | shot 04 | subject changes by 4100% between samples | over 5%, or a stated hold |
| PASS | CAM_PLACE | shot 05 | camera at [1.9, 1.65, 39.4] | on walkable ground, clear of solids |
| PASS | CAM_LENS | shot 05 | 44 deg | 15 to 75 deg |
| PASS | FRAMING | shot 05 eli | 100% in frame at 9.00s | at least 95% |
| PASS | HIDDEN | shot 05 eli | 100% unobstructed at 9.00s | at least 60% |
| PASS | FRAMING | shot 05 train | 85% in frame at 9.00s | at least 30% |
| PASS | HIDDEN | shot 05 train | 92% unobstructed at 9.00s | at least 25% |
| PASS | ALIVE | shot 05 | subject changes by 142% between samples | over 5%, or a stated hold |
| PASS | CAM_PLACE | shot 06 | camera at [3.3, 1.6, 50.3] | on walkable ground, clear of solids |
| PASS | CAM_LENS | shot 06 | 18 deg | 15 to 75 deg |
| PASS | FRAMING | shot 06 eli.head | 100% in frame at 12.00s | at least 95% |
| PASS | HIDDEN | shot 06 eli.head | 100% unobstructed at 12.00s | at least 60% |
| PASS | ALIVE | shot 06 | subject changes by 28% between samples | over 5%, or a stated hold |
| PASS | CAM_PLACE | shot 07 | camera at [4.75, 1.55, 50.4] | on walkable ground, clear of solids |
| PASS | CAM_LENS | shot 07 | 46 deg | 15 to 75 deg |
| PASS | FRAMING | shot 07 eli | 100% in frame at 14.00s | at least 95% |
| PASS | HIDDEN | shot 07 eli | 100% unobstructed at 14.00s | at least 60% |
| PASS | FRAMING | shot 07 bench | 100% in frame at 14.00s | at least 95% |
| PASS | HIDDEN | shot 07 bench | 93% unobstructed at 14.00s | at least 50% |
| PASS | ALIVE | shot 07 | subject changes by 133% between samples | over 5%, or a stated hold |
| PASS | CAM_PLACE | shot 08 | camera at [3.45, 1.05, 47.05] | on walkable ground, clear of solids |
| PASS | CAM_LENS | shot 08 | 42 deg | 15 to 75 deg |
| PASS | FRAMING | shot 08 eli.hands | 100% in frame at 17.00s | at least 95% |
| PASS | HIDDEN | shot 08 eli.hands | 100% unobstructed at 17.00s | at least 40% |
| PASS | READABLE | shot 08 eli.hands | about 10% of the frame height at 18.00s | at least 6% |
| PASS | FRAMING | shot 08 eli.head | 100% in frame at 17.00s | at least 95% |
| PASS | HIDDEN | shot 08 eli.head | 100% unobstructed at 17.00s | at least 60% |
| PASS | FRAMING | shot 08 clock | 100% in frame at 17.00s | at least 95% |
| PASS | HIDDEN | shot 08 clock | 100% unobstructed at 17.00s | at least 70% |
| PASS | ALIVE | shot 08 | subject changes by 138% between samples | over 5%, or a stated hold |
| PASS | CAM_PLACE | shot 09 | camera at [4.9, 1.45, 45.3] | on walkable ground, clear of solids |
| PASS | CAM_LENS | shot 09 | 46 deg | 15 to 75 deg |
| PASS | FRAMING | shot 09 eli | 100% in frame at 19.00s | at least 95% |
| PASS | HIDDEN | shot 09 eli | 100% unobstructed at 19.00s | at least 50% |
| PASS | FRAMING | shot 09 stranger | 100% in frame at 19.00s | at least 95% |
| PASS | HIDDEN | shot 09 stranger | 100% unobstructed at 19.00s | at least 50% |
| PASS | ALIVE | shot 09 | subject changes by 204% between samples | over 5%, or a stated hold |
| PASS | CAM_PLACE | shot 10 | camera at [4.0, 1.25, 46.0] | on walkable ground, clear of solids |
| PASS | CAM_LENS | shot 10 | 25 deg | 15 to 75 deg |
| PASS | FRAMING | shot 10 umbrella | 52% in frame at 23.50s | at least 40% |
| PASS | HIDDEN | shot 10 umbrella | 87% unobstructed at 23.50s | at least 40% |
| PASS | FRAMING | shot 10 eli.hands | 100% in frame at 24.96s | at least 50% |
| PASS | HIDDEN | shot 10 eli.hands | 59% unobstructed at 24.96s | at least 30% |
| PASS | READABLE | shot 10 eli.hands | about 13% of the frame height at 23.50s | at least 10% |
| PASS | FRAMING | shot 10 stranger.hands | 100% in frame at 22.00s | at least 50% |
| PASS | HIDDEN | shot 10 stranger.hands | 100% unobstructed at 22.00s | at least 30% |
| PASS | READABLE | shot 10 stranger.hands | about 12% of the frame height at 23.50s | at least 10% |
| PASS | ALIVE | shot 10 | subject changes by 389% between samples | over 5%, or a stated hold |
| PASS | CAM_PLACE | shot 11 | camera at [3.75, 1.4, 47.5] | on walkable ground, clear of solids |
| PASS | CAM_LENS | shot 11 | 36 deg | 15 to 75 deg |
| PASS | FRAMING | shot 11 eli.head | 100% in frame at 25.00s | at least 95% |
| PASS | HIDDEN | shot 11 eli.head | 100% unobstructed at 25.00s | at least 60% |
| PASS | FRAMING | shot 11 umbrella | 100% in frame at 25.00s | at least 90% |
| PASS | HIDDEN | shot 11 umbrella | 84% unobstructed at 25.00s | at least 40% |
| PASS | ALIVE | shot 11 | subject changes by 333% between samples | over 5%, or a stated hold |
| PASS | CAM_PLACE | shot 12 | camera at [-2.0, 2.15, 46.2] | on walkable ground, clear of solids |
| PASS | CAM_LENS | shot 12 | 42 deg | 15 to 75 deg |
| PASS | FRAMING | shot 12 eli.head | 100% in frame at 27.00s | at least 95% |
| PASS | HIDDEN | shot 12 eli.head | 100% unobstructed at 27.00s | at least 60% |
| PASS | FRAMING | shot 12 stranger.head | 100% in frame at 27.00s | at least 95% |
| PASS | HIDDEN | shot 12 stranger.head | 100% unobstructed at 27.00s | at least 60% |
| PASS | FRAMING | shot 12 umbrella | 100% in frame at 27.00s | at least 95% |
| PASS | HIDDEN | shot 12 umbrella | 97% unobstructed at 27.00s | at least 60% |
| PASS | FRAMING | shot 12 track.rail_e | 33% in frame at 29.96s | at least 2% |
| PASS | HIDDEN | shot 12 track.rail_e | 64% unobstructed at 29.96s | at least 40% |
| PASS | ALIVE | shot 12 | subject changes by 28% between samples | over 5%, or a stated hold |
| PASS | SKY | shot 12 | sun at 74% across and 20% down | inside the frame at the end |
| PASS | LEVEL | shot 12 | line between track.far_a and track.far_b is tilted 0.0 deg | under 2 deg |
| PASS | AXIS | shot 01 | camera left of the line 'chase', action goes screen into depth | same side unless re-established |
| PASS | AXIS | shot 02 | camera left of the line 'chase', action goes screen left | same side unless re-established |
| PASS | AXIS | shot 03 | camera left of the line 'chase', action goes screen left | same side unless re-established |
| PASS | AXIS | shot 04 | camera left of the line 'chase', action goes screen left | same side unless re-established |
| PASS | AXIS | shot 05 | camera left of the line 'chase', action goes screen left | same side unless re-established |
| PASS | AXIS | shot 06 | camera on the line 'chase', action goes screen into depth | same side unless re-established |
| PASS | AXIS | shot 07 | camera right of the line 'to the bench', action goes screen right | same side unless re-established |
| PASS | AXIS | shot 08 | camera left of the line 'bench pair', action goes screen left | same side unless re-established |
| PASS | AXIS | shot 09 | camera left of the line 'bench pair', action goes screen left | same side unless re-established |
| PASS | AXIS | shot 10 | camera left of the line 'bench pair', action goes screen left | same side unless re-established |
| PASS | AXIS | shot 11 | camera left of the line 'bench pair', action goes screen left | same side unless re-established |
| PASS | AXIS | shot 12 | camera right of the line 'bench pair', action goes screen right; crossed on purpose: Reverse view from behind the bench, wide enough to show both people, bench and rails | same side unless re-established |
| PASS | CUT | 01 to 02 | view turns 89 deg, size changes 2.8 times | 25 deg or 1.35 times |
| PASS | CUT | 02 to 03 | view turns 47 deg, size changes 2.2 times | 25 deg or 1.35 times |
| PASS | CUT | 03 to 04 | view turns 79 deg, size changes 2.5 times | 25 deg or 1.35 times |
| PASS | CUT | 04 to 05 | view turns 63 deg, size changes 1.4 times | 25 deg or 1.35 times |
| PASS | CUT | 05 to 06 | view turns 168 deg, size changes 7.4 times | 25 deg or 1.35 times |
| PASS | CUT | 06 to 07 | view turns 28 deg, size changes 2.9 times | 25 deg or 1.35 times |
| PASS | CUT | 07 to 08 | view turns 40 deg, size changes 3.6 times | 25 deg or 1.35 times |
| PASS | CUT | 08 to 09 | view turns 41 deg, size changes 2.5 times | 25 deg or 1.35 times |
| PASS | CUT | 09 to 10 | view turns 9 deg, size changes 1.5 times | 25 deg or 1.35 times |
| PASS | CUT | 10 to 11 | view turns 49 deg, size changes 1.7 times | 25 deg or 1.35 times |
| PASS | CUT | 11 to 12 | view turns 161 deg, size changes 2.5 times | 25 deg or 1.35 times |
| PASS | TIME_JUMP | 17s | Hours pass on the bench: last train at night, then first light. Shown by the station clock, the lamps going out and the lighter sky. | on a cut, with a reason |
| PASS | TIME_SEEN | 17s | clock is 11% then 18% of the frame height and changes by 5.8 | at least 8% either side of the cut, change 3 |
| PASS | ENTRANCE | stranger | appears at 18.92s, 0 pixels visible in shot 08 | not seen popping in |
| PASS | LIGHT | sky 16.98s | 0.0 to 0.4 at once | only at a declared time jump |
| PASS | LIGHT | light 16.98s | 0.1 to 0.5 at once | only at a declared time jump |
| PASS | LIGHT | lamps 16.98s | 1 to 0 at once | only at a declared time jump |
