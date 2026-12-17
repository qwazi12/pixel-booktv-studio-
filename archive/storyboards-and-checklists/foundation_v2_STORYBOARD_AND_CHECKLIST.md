# Foundation: Book vs Show — pixel test v2 (31.8 s, 1920x1080, 30 fps)

## Story (one-sentence engine)
A mathematician must save knowledge or the galaxy falls into 30,000 years of darkness; the show adds an emperor who can never change.
Arc: hook (one man, one window) -> prediction (Trantor cracks) -> stakes (galaxy goes dark) -> plan (exile, Terminus, 1,000 years)
-> BOOK (a committee tries him) -> SHOW (one man, cloned) -> reveal (Dawn, Day, Dusk) -> ending line (an empire that refuses to age vs a man who did the math).

## Shot list (every element has a job)
| # | Time | Line | Shot | Motion | Why each element is there |
|---|------|------|------|--------|---------------------------|
| 1 | 0.0-2.2 | "One mathematician..." | Trantor skyline, 4 parallax layers | eased push-in to one window | traffic = a living capital; the one window lights up = "one mathematician" |
| 2 | 2.2-4.0 | "...did the math on the Galactic Empire." | Seldon in his study | anticipation -> arm sweep -> overshoot; push-in | his gesture starts the projection: cause then effect; books = knowledge |
| 3 | 4.0-7.2 | "Trantor falls within 300 years." | hologram of Trantor | slow push; 1-frame shake on impact | cracks grow on "falls"; counter types "300" as it is spoken |
| 4 | 7.2-10.0 | "30,000 years of darkness follow." | galaxy | pull-back reveal | stars die core-outward as the counter climbs to 30,000 |
| 5 | 10.0-12.3 | "Unless his Foundation, exiled..." | launch from a Trantor pad | ease-in lift, camera follows at 75% with lag | exhaust and pad dust sell weight; ship banks away = exile |
| 6 | 12.3-14.7 | "...to the galaxy's edge, cuts it to one thousand." | Terminus, galaxy only on one side | slow pan | settlers walk (8-frame cycle), slow, set crates down; beacon lights as counter rolls 30,000 -> 1,000 |
| 7 | 14.7-18.3 | "In Asimov's book, a committee puts Hari Seldon on trial." | THE BOOK: courtroom | low-angle push | three commissioners; centre one points (anticipation + overshoot) on "trial" |
| 8 | 18.3-20.6 | "Apple's series hands that power to one emperor..." | THE SHOW: throne room | crane down + push | emperor walks down the carpet (front walk cycle), cape lags behind (secondary motion) |
| 9 | 20.6-22.5 | "...cloned again and again." | row of clone tubes | truck right | same sleeping face shrinking into the distance; status lights ripple down the row |
| 10 | 22.5-24.9 | "Dawn. Day. Dusk." | three rulers in the dark | slow push | a spotlight per name, timed to each word |
| 11 | 24.9-27.0 | "The same face, ruling forever." | close-up of Day | slow push | blink and breath keep it alive; cool rim light from the window |
| 12 | 27.0-31.8 | "An empire that refuses to age, against a man who has done the math." | Seldon facing the throne | pull back + crane up | ends on the confrontation; title and BOOK vs SHOW badges |

## Production-ready checklist (from the research)
1. Script: hook in the first 2 sentences; each sentence is an event or consequence; ends on a concrete line; claims checked against sources.
2. Pacing: average shot 2-3 s (Room 42 measured 1.8-2.7 s, Fern 2.3-5.6 s); no shot over 5 s; every cut on a narration beat.
3. Storyboard before render, with a stated purpose for every element.
4. Characters: real limbs; 8-frame walk at 12 fps; idle breath and blinks; gestures with anticipation, easing and overshoot; secondary motion on cloth.
5. Smoothness: animation on twos (12 fps), sub-pixel camera at 30 fps, ease in/out on every move, no 1-px jitter.
6. Camera: motivated move in every shot; 3+ parallax layers in wide shots.
7. Pixel integrity: one native resolution (480x270 x4), square pixels, limited palette per scene, dithering instead of blur.
8. Light and grade: a key light per scene, bloom on emissive things, vignette, grain, light shafts where the story needs them.
9. Audio: natural narration about 170-180 wpm, music ducked under the voice, a sound effect for every on-screen action, -14 LUFS, true peak -1.5 dBTP.
10. QA: picture and sound the same length, no black or frozen frames, text only where it carries information.
