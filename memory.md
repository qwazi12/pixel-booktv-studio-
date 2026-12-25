# MEMORY — Pixel Studio
## Current State
Pillar 01 (figure, walk and run) drafted in pillar-01-figure/, walk approved by the owner 2026-12-23.

**Drawing style: standard pencil drawings (owner's decision, 2026-12-23). No pixel art unless the owner asks for it.**

| Foundation step | Topic | Where | Status |
|---|---|---|---|
| 0 | Proportions and walk | pillar-01-figure/REFERENCE-BREAKDOWN.md | Walk approved |
| 0.2 | Run and other motion | pillar-01-figure/MOTION-STUDY.md | Base loop, replaced by the step-by-step run in 0.7 |
| 0.3 | Camera, composition, storyboard | pillar-02-camera/CAMERA-AND-STORYBOARD-STUDY.md | Studied; examples built, awaiting owner's review |
| 0.4 | Hands, grips, talking mouths | pillar-03-hands-and-mouths/HANDS-AND-MOUTHS-STUDY.md | Built, awaiting owner's review |
| 0.5 | Skeleton, joints, limits | pillar-04-rig/RIG-STUDY.md | Built, awaiting owner's review |
| 0.6 | Head angles, expressions, shoulders, arms | pillar-05-face-and-shoulders/FACE-AND-SHOULDERS-STUDY.md | Built, awaiting owner's review |
| 0.7 | Whole body from any side, varied run | pillar-06-body/BODY-AND-RUN-STUDY.md | Built, awaiting owner's review |

 Nothing deployed.
## Pending / Next
- READ FIRST: this whole file, then every new or changed note in the private Drive folder "Pixel Studio - Pencil Art Direction - 2026-12-23" (Dot's art direction).
- The Last Train: owner to look at grey version 3. Codex is on the second pass of Eli and the stranger (collab/002-characters); after review they replace the grey figures, starting with a proof of shot 05 on twos and on ones.
- No scene is drawn until its plan passes pillar-08-space and has been looked at.
- Measure the jog against Dot's revised target (small brief dip, not a squat). Not done.
- Round 001 with Codex (collab/001-heads): compare both agents' heads with the references, then show the owner.
- Owner to review step 0.7: does the run still look robotic?
- Scarf and other cloth: make it flow; it is a stiff baton in the run.
- Run: starting from standing, stopping, turning, uneven ground.
- Body: bring back clothing and shoe details; make near and far arms easier to tell apart.
- Test the speech mouths on the new head; let the hand cup.
- Rig: bend the toes. Walk is still an eight-drawing loop (owner approved).
- Camera pillar: over-the-shoulder view, true low and high angle drawings, stops and turns.
- Every foundation step ships with drawn examples, not notes alone.
- Gaps are listed in pillar-01-figure/REFERENCE-BREAKDOWN.md, section 4.
## Log (append-only, newest first)
### 2026-12-24 19:00 ET — Vortex scene: AI art allowed
- Owner: AI may draw, guided by or trained on the original panels. Priorities: consistency, continuity, fidelity. This scene only; The Last Train keeps its rules.
- Dot told to hold the hand-drawn character sheets and to act as likeness checker.
- A hero reference sheet was made and is kept out of this repository. No AI image made yet.

### 2026-12-24 18:52 ET — Vortex scene: full colour
- Owner: finished scene in full colour, and the grey film must be refined. The pencil rule still covers The Last Train.
- Dot told that character sheets can start; animation drawings wait for an approved grey film.
- Pending: refine the grey film; owner's answer on the added story moments.

### 2026-12-24 18:39 ET — Vortex scene planned as acted animation
- Owner, after the panel motion test: wants it animated the way the train film was started. Panel motion set aside.
- New `pillar-10-vortex/`: 4 acting figures, 8 shots, 21 s, 24 fps grey layout, checks, key-pose sheet, beat sheet. Approved run reused unchanged.
- Verified: 504 frames; 30 checks pass, 1 fails (hand moves 78 cm in one drawing of a leap, limit 75). Looked at sample stills only, not judged at full speed.
- Assumed: the added story beats (run-up, lost grip, wrist catch, rising) until the owner says.
- Pending: owner's look at the grey film; then character sheets and drawn keys.

### 2026-12-24 18:29 - Train on hold, panel motion test
- Owner chose to put the train film on hold and test animating existing comic panels. Art director told first.
- `panel-motion/`: three panels, 631 frames. Checked: length, frame count, sample stills. Not checked: motion at full speed.

### 2026-12-24 10:22 ET — Fourth pass of the shot 05 still, sent for decision
- Tail lamps are small and dim in all five sampled moments. Hatching, roof edge, windows and reflections are quieter. Eli reads first at 480 px. Codex's design of Eli and his lighting is unchanged.
- Checked separately from Codex, nine frames between 216 and 287: sky, station, platform, lamps and bench have zero difference. Train, light, Eli's light and rain change. About 1.6 s to draw each frame's place.
- `art_gate.py` passes, neutral grey verified. Not watched as video.
- My reservations: the windows now look flat grey, so the train has lost some of its glow; the pale lamp patch on the wall has hard edges; reflection bands are a little regular; raised hand still hard to see at 10.5 s; small odd wedge shapes at the foot of the train corner.
- Gate still NOT YET PASSED until Dot decides.

### 2026-12-24 10:15 ET — Third pass of the shot 05 still, and Dot's review
- Tone is now pencil strokes over flat washes; `graphite()` is gone; the round corner, Eli's outline and the rain on his shoulders are fixed. `art_gate.py` passes, neutral grey verified.
- Dot (10:07 ET): the overall darkness is right; "white paper" is the medium, not a rule that every place is bright. The way Eli is lit in pass two is approved for intermediate production, not as final art. The still is NOT accepted yet.
- Must fix: the round lamp at the rear reads as a headlight, so the train seems to arrive. Also too much hatching, reflections and roof edge too bright, windows compete with Eli.
- My own finding: strokes at the foot of the wall and train look like grass.
- FEEDBACK-4.md sent. If it passes, Dot will direct the matching three-second shot. That proof must use these drawn layers, match this still at 9.3 s, and hold its hatching steady between frames.

### 2026-12-24 10:05 ET — Second pass of the shot 05 still
- New `eli-light` layer: grouped shadow, contour weight, wet hem, rain in front, reflection, shadow that follows foot contact. His design is unchanged. This part works.
- Filter texture mostly gone, but smooth gradients replaced it on the train and plaster, which looks airbrushed and 3D again. Seams show at the train's round corner. Eli's lit edge has stair-steps at 2:1.
- FEEDBACK-3.md sent: build tone from pencil strokes in three or four steps. Rule for later shots: neither all-over texture nor smooth gradients.
- Five sampled moments look consistent. Nothing played as video. Gate still NOT YET PASSED. Dot has not replied to pass 1 yet.

### 2026-12-24 09:55 ET — First drawn still of shot 05
- Codex drew station, platform, train, bench, lamps, light and two rain layers (nine files) at 9.3 s, placed with the film's camera. `art_gate.py` passes; the picture is pure neutral grey, 0 to 255. Train recedes correctly in three sampled moments. Nothing watched in motion.
- Not good enough yet: Eli is flat, thin-lined and dry, so he looks pasted on. Sky, wall and train share one even texture, mostly from `graphite()`, which scatters random light and dark strokes and looks like an embossing filter. The train's near corner is a sharp fold. Far windows are too regular. The spot under Eli's shoe is wrong because neither foot is planted at 9.3 s.
- FEEDBACK-2.md sent. `art_gate.py` cannot see texture routines; that was found by eye and by reading the code.
- The owner has put Dot in charge of art direction: creative questions go to Dot in Drive, not to the owner, unless scope or owner-only approval is involved.

### 2026-12-24 09:45 ET — Sixth character pass in; my mistake about Eli's coat corrected
- Codex's sixth pass: seated coats, bag on the bench, neck patch removed, resting hands, umbrella grips. I reran `seat_check.py --checks`: same results, 0 grip misses in 281, both coats clear the seat. Looked at stills only, nothing at full speed.
- Codex reports standing, running and all 72 shot 05 drawings unchanged. Not rerun by me.
- Still off: waiting hands are palms up; after the umbrella turns upright Eli holds it thumb down, so the plan needs a change of grip; finger stacking is too even; Eli's bag moves about 13 cm between two drawings around frame 342 while he turns.
- My error: the round 003 brief said Eli's coat is dark. The approved coat is pale. I paused the request, wrote FEEDBACK-1.md and continued it in the same conversation. No drawing was lost.
- First unfinished still already reads as a drawn place instead of boxes. Production art gate still NOT YET PASSED.

### 2026-12-24 09:40 ET — Finished art must be drawn, not outlined from the layout
- Owner: "Communicate with dot through the drive I approve what it says in there." Dot's written direction is now approved direction; final acceptance of art still belongs to the owner.
- Dot's correction: the shot 05 station and train were outlines of layout boxes, so the film looked 3D. True. That background is layout only from now on. Production art gate: NOT YET PASSED.
- Round 003 started with Codex: one finished pencil still of shot 05 at 9.3 s, in separate authored layers, plus station, train and prop sheets. `guide.py` writes the hidden measurements.
- `art_gate.py` added: 10 of 10 self-tests pass; it rejects the old shot 05 background and passes the character code. It reads code only; it does not judge quality.
- Approved for later: closed umbrella with rain easing, 17 s clock close-up, Eli's head following the train.
- Sixth character pass still running.

### 2026-12-24 09:21 ET - Sitting down corrected
- Both people stood about 20 cm too far from the bench, so they sat with their legs stretched out. Moved in; hips now go back before they go down and the body leans over the feet. Eli's bag rests beside him instead of jumping to his lap.
- New check: shins within 18 degrees of upright when seated, with a broken example. 218 and 41 checks pass; 32 of 32 checker tests.
- Sixth character pass sent (FEEDBACK-5.md): coat over the bench, a stray patch when Eli looks down, bag, resting hands, umbrella grip.

### 2026-12-24 09:12 ET - Fifth character pass in; shot 05 split into layers
- Coat hem: 25 cm worst movement between drawings before, 5 cm now, measured here at five points across the hem over all 72 poses. Codex measured 4.6 cm.
- shot_proof.py keeps four layers for every frame (place, rain behind, Eli, rain in front). On twos only Eli is held; place and rain run at 24 a second. Checked: no pixel outside Eli differs between the versions. Rain is now hidden by nearer objects.
- Dot carries the fourth-pass faces into the close-ups as working assets. Not owner approval.
- Viewed as stills only.

### 2026-12-24 08:59 ET - Fourth character pass in; coat hem sent back
- The shoe is attached in all 72 poses of shot 05 (Codex's measurement; confirmed by eye in drawings 0 to 47 of a fresh render). Hands, looking up and hair improved.
- Measured here: the coat hem moves up to 25 cm between drawings 8 and 9. It is continuous, not a switch, but too fast for heavy cloth. Fifth pass asks for that only (FEEDBACK-4.md).
- characters.py now also uses Shapely, which was already installed. Viewed as stills only.

### 2026-12-24 08:42 ET - Third character pass in; first drawn film shot
- Codex's third pass blends every switch. Rerun here: coat no longer snaps, hands steady. This commit holds the exact characters.py used for the shot 05 proof below.
- The arm leap at drawing 68 was our skeleton's fault (a hard switch below 1 m/s). Fixed, and a new check (ARM_SNAP) found two more, at the end of Eli's walk and of the shop door run; fixed. 216 and 41 checks pass; 31 of 31 checker tests.
- shot_proof.py: shot 05 through the film camera with true perspective on every joint, 72 frames at 24 a second, twos (36 drawings) and ones (72), exposure sheet per layer. Planted feet slide 0 cm. Coat trail has memory.
- Fails: shoe detached in drawing 6. Fourth pass sent (FEEDBACK-3.md). Viewed as stills only.
- Dot's answers: carry these characters into the proof; let the rain ease as the stranger arrives with the umbrella closed (reversible); show the clock with a closer insert, do not enlarge it. The owner has been asked about the umbrella and has not answered.

### 2026-12-24 08:10 ET - Characters: second pass in, first drawn motion test, third pass sent
- Codex's second pass: Eli's skin tone, curls, jaw, natural shoulders, warmer stranger, slimmer bag. Compared side by side with the approved sheets.
- New pillar-08-space/drawn_test.py puts the drawn Eli on the film's own skeleton: 84 drawings (ones) and 42 (twos), 7.5 to 11 s, side view on white. Limbs, bag and feet hold. Coat snaps shape at drawings 66, 68 and 78; hands flick between fist and open. Sent back (FEEDBACK-2.md).
- Not a film shot, not watched at full speed, nothing approved. The shot 05 proof waits for the third pass and Dot's review.

### 2026-12-24 08:08 ET - Owner approved the run; it now drives Eli in the grey film. Codex drew both characters once
- Owner said yes to using the pillar-09 run for Eli and yes to starting Codex on the characters. Owner also set the working roles: Claude integrates, codes and tests; Codex draws; Dot designs and reviews; the shared Drive folder is the main channel, with a dated handoff at each milestone.
- pillar-08-space/runner.py ties the run to distance covered and hands over to four braking steps. 214 checks pass; 30 of 30 gate tests; The Shop Door 40 pass. New checks: foot drag, foot sink, markers on their openings, train on its rails.
- Exit marker was 5 m from its door (Dot found it); fixed. Strap side fixed. Umbrella offered point down.
- Third silent viewing: train leaving now seen, hours still guessed. Faults in SILENT-TEST.md.
- Codex round 002 first pass: sizes, strap, five angles and neutral grey are right. Likeness is not: Eli's skin tone missing, tiled hair, doll shoulders, stern stranger. Second pass sent. NOT approved.
- Checked from stills, not watched at full speed.

### 2026-12-24 00:15 ET — Run rebuilt from the owner's references; more planning steps
- Owner sent two running references and asked for a rig like the walk. Built pillar-09-run: one cycle in depth, eight keys, eight directions, optional unevenness. Measured: foot slide 0, over-reach 0. Sampled frames viewed; not watched at speed. Not approved.
- Headband removed from the woman's old head (owner had dropped it).
- Owner likes the grey layout and the overhead plan, wants more planning steps and progress saved here. PLANNING.md and PROGRESS.md added; plan sheets are kept in pillar-08-space/plans.
- Silent test run twice with AI viewers: story understood; the train leaving and the hours passing still unclear.

### 2026-12-23 23:22 ET - Pixel Studio: character design goes to Codex and Dot
- Owner's decision: Codex and Dot handle character design and model sheets. Claude does not design characters; Claude integrates them.
- Request with sizes, poses, hands and parts written in collab/002-characters/REQUEST.md and posted for Dot. Codex has NOT been started on it.
- Dot's 22:10 review read: gate rerun independently, 24 of 24; layout may go to the next review stage. Dot asks for a label-free grey export, a clearer sign that hours pass at 17 s, a clearer hand-over in shot 10 and visible waiting in shot 08. Not done yet.

### 2026-12-23 21:57 ET - The Last Train started: layout gate built, heads third pass back
- Owner confirmed in this session: start The Last Train, Codex fixes the heads.
- New pillar-08-space: world, blocking and shots as data; checker, grey renderer, build and tests. The Last Train 178 checks pass; The Shop Door 36 pass; 24 of 24 gate tests ok (20 broken plans refused for the right reason). Rough sequence 720 frames, 24 fps, 30 s, local and in Drive only.
- A look at the frames found four faults the first pass of the checks missed (sun out of frame, umbrella across Eli on screen, train hidden, reaction too loose). Fixed; two new rules added. Not watched at full speed. Not independently reviewed yet.
- My choices, not the owner's: hours pass at 17 s; the stranger's entrance; camera positions.
- Codex third pass in collab/001-heads: strokes instead of fill, joined mouth and beard, shorter chin, continuous turn. Rerun identical. Still wrong: far eye vanishes fast at 55 to 60 degrees, regular tuft under the lip, her chin still pointed in side view, bun join, flat jaw when looking up. heads3.svg (18 MB) and turn3.mp4 stay local. NOT approved.

### 2026-12-23 21:07 ET - Round 001 second pass back; Dot's review and assignment read
- Codex's second pass is in collab/001-heads (heads2.py, heads2.png, turn2.png, before-after.png, LESSON-2.md). Rerun separately: heads2.png and turn2.png came out identical. heads2.svg (4 MB) stays local; the code writes it.
- Better: directional strokes in hair and beard, heavier brows, softer mouths, two computed in-between angles. Still wrong: hair is still mostly solid, the opening around the man's mouth looks stamped, the far eye is cramped at 65 degrees, the woman's chin is long and sharp in side view. Turning has not been seen in motion. NOT approved.
- Dot replied in the Drive folder with six findings on the first pass and a 30-second film assignment, stating the owner asked for it. Waiting for the owner to confirm here before starting. No scene work begun.

### 2026-12-23 20:54 ET - Round 001 second pass sent to Codex
- Message from the owner was unclear ("Do this talking to you"). Checked the Drive folder: no reply from Dot yet. Started the heads' second pass, which follows Dot's written direction (collab/001-heads/FEEDBACK-1.md): looser pencil hair, beard and brows, warmer faces, and two in-between angles.
- Codex searched the home folder for the Drive folder (read only). RULES.md now tells it to stay inside the project.
- Heads are still not approved.

### 2026-12-23 20:49 ET - Drive folder is the gateway; Dot's direction read
- Owner pointed out that a Drive folder already existed and asked whether memory.md had been reviewed. It had only been read in part; now read in full, with the archived collaboration rules.
- Dot is a separate agent who sets art direction and does not change this repository. collab/RULES.md now says so and puts the Drive folder first.
- New since the owner's chat messages: a mandatory layout, blocking and continuity gate before any scene drawing, a train-station test case, and a corrected jog target.
- Replied in the folder with an acknowledgement, four questions and the state of round 001. No drawing or code changed.

### 2026-12-23 20:37 ET - Round 001 back from Codex: heads. Better than Claude's, NOT approved
- Codex drew six heads from named strokes (collab/001-heads: heads.py, heads.svg, heads.png, passes.png, LESSON.md). Rerun gives an identical sheet; the code opens no image files. Lessons kept in collab/LESSONS.md.
- Claude's review by eye beside the references: hair, eyes, ears and side view clearly better than pillar-07-line/head.py. Still wrong: solid black hair and smooth ink look like a logo, not pencil; brows and expression weaker than the references; curls repeat; turning between views untested.
- Proposed: Codex's heads become the base, pencil-like hair and line next. Waiting for the owner.

### 2026-12-23 20:27 ET - Collaboration gateway between Claude and Codex
- Owner asked for a gateway because they think Codex draws better, so Claude can learn from it. Added collab/ (RULES.md, ask_codex.py). Claude calls Codex directly on the same machine; one numbered folder per subject.
- Codex leads the drawing, Claude leads joints and motion, the owner approves. Codex can write only in the round's folder and never commits. Image generation, web search, browser, screen control, apps and plugins are switched off for these calls.
- Round 001 (heads, faces, hair) sent; Codex confirmed working. Result not in yet. Style used for the round is provisional: dark hair and beard, plain line elsewhere.
- References and raw logs are kept out of git.

### 2026-12-23 18:40 ET - Step 0.8 in progress: new line drawing layer compared with the owner's references, NOT approved
- New folder pillar-07-line (ink.py, head.py, figure7.py): work in progress. Walk and run code unchanged.
- Owner's references: nine character sheets plus one 80s animation model sheet, the last named as the wanted drawing style. References are not in this repo.
- Measured front views (share of figure height). Man at shoulders: sheet .273, ours .256. Man at the arms: sheet .343, ours .281. Neck: equal. Ink in the head: man .401 vs .242, woman .350 vs .214.
- Gaps found by eye: hair and beard lost their dark mass; faces long and mask-like, eyes staring; side-view eye broken; jaw comes to a point; jacket armholes and collar wrong; folds do not follow the pull of the cloth; poses stiff; shoes shapeless.
- Correction: the headband IS in the owner's sheets. The owner asked to drop it, so it stays out.
- Pending: owner's answer on dark hair or outline only; then redo faces and hair, then jacket and folds, then poses.

### 2026-12-23 — Step 0.7: whole body from any side, and a run that never repeats
- Owner said the run looked robotic and copied, and asked for the head to be joined to the body and the landing fixed. Built body.py (one solid body per character, step 0.6 head) and gait.py (every footstep planned on its own; five kinds of run that can change mid-shot). Three sheets, three silent videos, including The Scarf redrawn.
- Verified by calculation: planted foot does not slide in the runs or the turning walk; largest run ankle bend 19.5 degrees (limit 20, was 38); no over-reach. Sheets and sampled frames viewed. Not verified: videos at full speed; the stop after the turn; timing against real runners.
- Earlier pillars unchanged.
### 2026-12-23 — Step 0.6: head angles, expressions, shoulders and arms
- Studied twelve owner references and rated how useful each is. Built one solid head per character that turns to any angle and holds any expression, plus moving shoulders (solid.py, face.py). Six sheets and a 9 s silent acting test.
- Verified: sheets and sampled frames viewed; head-to-chest turn inside the neck limit. Not verified: the video at speed; speech on the new head.
- Earlier pillars unchanged.

### 2026-12-23 — Steps 0.4 and 0.5: hands, mouths and skeleton
- Studied fourteen owner references. Built one jointed hand (hands.py), eleven talking mouths with a moving jaw, a talking test, and a skeleton with joint limits and balance (rig.py).
- The characters now use the jointed hand everywhere. "The Scarf" gained a pickup and a real handover (15 s, eight shots). A deep lean now turns the body's width with it.
- Verified by calculation: finger contact on round objects, limits, balance and foot slide for the pickup; walk, run and camera checks unchanged. Sheets and sampled frames viewed. Not verified: any video at speed, or lip-sync by ear.
- Found: run ankle over its limit; left unchanged.

### 2026-12-23 — Pixel art replaced by pencil drawing
- The owner never asked for pixel art in the new version; the agent carried it over from the old one. Everything is redrawn in pencil: pencil.py (lines, hatching, paper, hands, faces), sheets.py, camera.py, examples.py. Pixel drawing code and sheets removed (still in git history).
- Unchanged: proportions, walk, run, camera and the scene's six shots.
- Verified: foot slide 0 and over-reach 0 for walk and run; camera height recovered from every figure; sheets and sampled video frames viewed. Not verified: videos watched at speed.

### 2026-12-23 — Step 0.3 examples with our own characters
- Owner asked why this step had no examples. Added camera.py (pinhole camera, larger faces, layered street) and examples.py: four sheets and an 11.75 s silent scene, "The Scarf".
- Verified: camera height recovered from every figure matches (20, 89, 185); sheets and sampled video frames viewed. Fixed a skating walk in shot 1. Not verified: video watched at speed.

### 2026-12-23 — Step 0.3: camera, composition and storyboard study
- Studied eight sheets; kept shot sizes, angles, moves, screen direction, composition, storyboard labels and a shot card; resolved four conflicts between sheets.
- Owner decisions: the walk is good; the run should be adjusted to what each scene needs.
- Documentation only. Nothing built or tested.

### 2026-12-23 — Pillar 01: run cycle and motion study
- Studied seven motion charts and a front-view walk clip (MOTION-STUDY.md); built a run for both characters (run.py).
- Verified: foot slide, leg reach and airborne drawings by calculation; sheet and one cycle of video frames viewed. Not verified: video watched at speed.

### 2026-12-23 — Pillar 01: reference breakdown and first two characters
- Measured the owner's three walk clips and three proportion charts, then designed an original man and woman on one shared body system.
- Verified: foot slide 0 px and leg over-reach 0 px by calculation; sheets and sampled video frames viewed. Not verified: video watched at speed.
### 2026-12-23 — Clean start in the same repository
- Cleared main at the owner's direction. Nothing from the old version carries over: its plan, rules, milestones and turn system no longer apply.
- Old version: tag archive-2026-12-23. All old branches are kept.
- Agents: start nothing here until the owner sets the new direction.
