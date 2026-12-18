# The Last Delivery

An original freight-clerk story in Foundation's world, on the 134-colour candidate. The 36-shot episode, cast and
score run through the shared PBS engine.

**Merge-branch re-cut (Dec 18, claude/merge-2026-12-18):** 1:25 instead of 2:00. Shots now change on the narrator's
own sentence and clause pauses (`prepare.py`), lines follow each other after a 0.6 s breath instead of 3.6 s of
music, the score's fixed times scale to the film's length, and Codex's lid-reveal dock is folded in: shot s26 is
the reveal (the traveller's hand stays on the lid as it opens) and s28 plays the mission over the still-open crate.

```sh
python -m pbs doctor
python -m pbs build episodes/delivery --stages tts      # voice (or copy the cached WAVs from the Studio source ZIP)
python episodes/delivery/prepare.py                     # cuts on the voice
python -m pbs build episodes/delivery --workers 4
python -m pbs build episodes/delivery --stages captions # optional subtitles
```

The cached WAVs and the first two-minute cut are in the [Studio source ZIP](https://drive.google.com/file/d/1o_I1i_0wWrDwHwfOeyUr2YKk6SmfqOkc/view?usp=drivesdk) and the [two-minute MP4](https://drive.google.com/file/d/1Q-GVsEHozjjSHIjEEqGBWZzdxxSXNKyt/view?usp=drivesdk).
