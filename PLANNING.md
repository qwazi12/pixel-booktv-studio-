# How a scene is planned

Nothing is drawn until steps 1 to 10 are done. Each step leaves a sheet in this repository. If a later step shows a problem, go back and fix the plan, then run everything again.

| Step | Question it answers | Sheet |
|---|---|---|
| 1. Beat sheet | What must the audience understand from each shot? | `00-beat-sheet.md` |
| 2. Overhead plan | Where is everything, how big is it, where do people walk, where is the camera? | `01-overhead-plan.png` |
| 3. Side view | Are the heights right? | `02-side-view.png` |
| 4. Timeline | Who does what, when, and what overlaps? | `06-timeline.png` |
| 5. Acting plan | What does each person feel, and which pose shows it? | `07-acting-plan.png` |
| 6. Hands and props | Who holds what, and exactly when does it change hands? | `08-hands-and-props.png` |
| 7. Light and weather | What time is it, and how does the light change? | `09-light-and-weather.png` |
| 8. Shot sheet | How does each shot start, look halfway and end? | `03-shots-start-middle-end.png` |
| 9. Checks | Is anything impossible or inconsistent? | `continuity_report.md` |
| 10. Silent test | Can someone who does not know the story follow it without labels or sound? | `SILENT-TEST.md` |
| **Owner looks at the grey film** | **Go, or change it** | recorded in `PROGRESS.md` |
| 11. Character sheets | Who are they, from every side? | made by Codex and Dot |
| 11b. Place and prop sheets | Do the station, train, bench and umbrella agree from every side, at the planned sizes? | designed by Dot; checked on paper before anything moves |
| 12. Pose plan | Which drawings are the key poses, and which go between? | not built yet |
| 13. Layer plan | What is drawn separately, and what sits in front? | not built yet |
| 14. Short pencil test | Does the hardest few seconds work when drawn? | not built yet |

Steps 2 to 9 come out of one command, from three data files, so they cannot disagree with each other:

    cd pillar-08-space && python3 build.py scenes/last_train out/last_train

The sheets are saved in `pillar-08-space/plans/<scene>/`. The two videos, with and without labels, stay on the computer that made them because videos are not kept in this repository.

## The layout never shows
The grey layout decides where things are. It does not supply the finished picture: no outlines of its boxes, no tones, no depth edges. The station, train and props are drawn as their own layers, then placed with the layout's camera. `pillar-08-space/art_gate.py` rejects a drawing program that uses the layout's picture; `art_gate.py --test` shows it catching broken examples. Passing it does not make a drawing good. That is judged by eye, next to the design sheets.
