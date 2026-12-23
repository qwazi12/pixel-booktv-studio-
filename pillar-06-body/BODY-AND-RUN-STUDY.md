# Step 0.7: one body from any side, and a run that never repeats

## Why
The owner said the run looked robotic, "copy and paste". It was: eight fixed drawings on repeat, shared by both characters.
The new heads from step 0.6 were also not joined to a body, and the old run bent the ankle to 38 degrees against our limit of 20.

## What is built
- `body.py`: a solid body per character with the step 0.6 head. It can be drawn facing any direction. The approved walk's eight poses are reused and given depth.
- `gait.py`: a run worked out step by step. Each footstep gets its own length, timing, knee height, heel kick and arm swing. Gravity sets the height of each flight.
- Five kinds of run: jog, urgent, sprint, tired, panic. They can change inside one shot.
- Personal habits: the man takes longer, slower steps; the woman takes quicker, shorter ones with tighter elbows. Each has a slight left/right difference.
- Unevenness carries over a little from one step to the next, so it reads as a person and not as noise.

## Examples (`python3 examples.py out`)
1. Whole body from seven sides
2. The same moment in six strides, before and now
3. Five kinds of run
4. Video: both run and change on the way (9 s)
5. Video: she walks in, turns, stops and waves, in one shot
6. Video: The Scarf with the new bodies, heads and run (16 s)

## Measured on the finished poses
- Planted foot movement: 0 in every run, and 0 during her walk and turn. The stop after the turn was not measured.
- Largest ankle bend in the run: 19.5 degrees (limit 20; the old run reached 38).
- Knees 1 to 130 degrees, no leg over-reach, no foot below the ground.
- Step lengths in one jog (man): 0.60 to 0.68 body heights. The old run was identical every stride.

## Not checked
- The videos were checked as still frames, not watched at full speed.
- No one has compared the timing with footage of real runners. Speeds and step rates are my starting values.

## Falls short
- The scarf behaves like a stiff baton while he runs; it needs to flow.
- Shoes and clothes are simpler than the step 0.3 pencil design: no lapels, laces or pockets.
- In side view, near and far arms can be hard to tell apart, and the far hand is dark and unclear.
- In The Scarf, two hand close-ups still use the step 0.4 drawings.
- Runs go in a straight line: no starting from standing, stopping, turning, or uneven ground yet.
- The approved walk is still an eight-drawing loop, and the man's ankle in it is 2 degrees over the limit. Left alone because the owner approved it.

## Decisions that are mine
The five run types and their numbers, the habits, the wave, and the changes to The Scarf (she now turns around on screen).
