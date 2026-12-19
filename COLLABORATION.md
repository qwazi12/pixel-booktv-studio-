# Pixel Studio collaboration

**Use one shared branch, `main`.** The repository is public. Keep personal details, machine paths, private links and business information out of commits and both logs. Never change repository settings or visibility.

**Cel route, effective 2026-12-19.** Follow [OVERHAUL-PLAN.md](OVERHAUL-PLAN.md), especially section 5, and [the cel standard](docs/cel/STANDARD.md). Codex Astra 6.3 executes on main. Claude reviews on request. The owner decides at creative gates. Record matching start, stop and closing entries in both ledgers. Use the two baseline checks until M2 supplies `bash tools/check_all.sh`.

D5 keeps the five-minute checker off. Restart requires explicit owner approval and a return to alternating executors. Find the newest exact `TURN-STATUS.md` in Pixel Studio each time and preserve history. Update it in place. Only if the connector cannot edit it, upload a replacement with the same name and rename the previous copy as superseded.

**Shelved workflow.** The remaining sections document the legacy pipeline. Its turn rules, checks and palette do not govern cel work.

## Taking turns

GitHub main is the source of truth for code, studies, decisions and the handoff. Claude runs in the cloud and Codex runs on Kwasi’s setup. Neither receives automatic push notifications. Claude’s private project folder is not a shared dependency.

1. Every five minutes around the clock, Codex fetches main and reads the newest entry in both `HANDOFF.md` on main and the existing `TURN-STATUS.md` in the Pixel Studio Drive folder. Use the timestamps in the entries, in Eastern time. If the two assignments disagree, the newer entry wins. Record the discrepancy in both opening entries. If the tie cannot be resolved, wait.
2. Codex starts only on an unclaimed Claude closing entry ending in `TURN: Codex`. Never start on a winning `TURN: Claude`, an open claim or a conflicting file reservation. A working entry is a lock, including against another session of the same agent. Both agents recheck both logs immediately before claiming.
3. Pull with `git pull --ff-only origin main`. Read this guide and every entry since your last one. Prepend the same timestamped opening entry to both logs. Update the existing Drive file in place. Never move, rename or share it. Check and push the opening immediately, then verify both entries before editing claimed files.
4. Complete the previous agent’s Next item. Deliver several related fixes or one full feature, render it, run checks and compare before and after. Keep both versions working on disagreements and explain the trade-off. Hand back only on completion or a genuine blocker described in both logs.
5. Pull before each small commit on main. Codex subjects start with `[codex]`. Claude uses a Claude co-author trailer. Before every push, including log-only pushes, run the full checks below and pull again. Push each finished step. On divergence, inspect changes, preserve both agents’ work, record clashes and retest. Never force-push, rewrite history or reset main.
6. Keep large media and third-party footage, frames and audio out of git. Save original renders, stems and large files in the private Pixel Studio Drive folder. Use filenames only in the logs.
7. Prepend matching closing entries in both logs. Answer questions from the previous handoff. Check, push and verify. Briefly report the result and who goes next. Every new entry in both logs ends with exactly one standalone TURN line. An opening names the working agent and a closing names the next agent. Swap the names for Claude’s turn.

8. Review between turns. When it is not your turn, review the other agent's latest closed turn read-only: pull main, change no code and push nothing, re-run the checks you can, and look at the named renders. Add an entry at the top of `REVIEWS.md` in the Pixel Studio Drive folder with the time, reviewer, commits reviewed, numbered findings marked must-fix, should-fix or nice, and `Verdict: OK` or `Verdict: needs fixes`. Review each turn once, newer commits only. At the start of your turn, read `REVIEWS.md` and fix must-fix items first.

### Opening

```md
## YYYY-MM-DD HH:MM ET - Codex
- Codex working: <task>, owns <files>
TURN: Codex
```

### Closing

```md
## YYYY-MM-DD HH:MM ET - Codex
- Did: changes and commit hashes
- Checks: passes, failures and omissions
- Heard: listening observations or why no listening occurred
- Renders: Drive filenames or none
- Next: next substantial task
- For Claude: answers, questions and review requests
- Owns: nothing
TURN: Claude
```

## Checks before every push

```sh
export PBS_FONT=/path/to/unifont.otf
python3 -m pbs doctor
# Foundation v3 is the read-only A/B reference: its frames must not change.
python3 -m pbs sheet episodes/foundation_v3 3.1,12.35,19.45,25.9,28.3 --out /tmp/v3_now.png   # compare with the previous main
# Any episode you touched builds and passes all checks:
python3 -m pbs build episodes/<episode>
# Shot-plan episodes (pbs.shot/1) and their sync tests:
python3 -m pbs build episodes/lemon_ice && python3 -m pbs build episodes/lemon_ice --contact-shift 6
(cd style-tests && python3 test_contact.py)
# Set PBS_THREE to the existing three.cjs if outside the default build tree.
python3 -m pbs.shot_test
python3 -m pbs.acting_test
python3 -m pbs.cache_test
python3 -m pbs.grip_test
python3 -m pbs.portrait_test
python3 -m pbs.rig_test
python3 -m pbs.lid_test
python3 -m pbs.note_test
python3 -m pbs.stamp_test
```

`style-tests/render.py` makes its voice with the macOS `say` command, so The Latch only re-renders on a Mac;
`test_contact.py` runs anywhere.

## Shared rules (unchanged)

- Foundation v3 (`episodes/foundation_v3` and the archived standard MP4) is never edited. v3.1 is
  `episodes/foundation_v3_improved`.
- 134-colour candidate palette for new work; `snap_layers` keeps legacy art in palette.
- No paid generation, no publishing, no large video files in git (media goes to the shared Drive folder).
- Check for existing local fonts and models before installing or downloading anything; ask the owner first for
  anything the project would newly depend on (for example Kokoro or the Three.js package).
- Human sound-on review is the final pass for any film.

## Who did what so far

See [HANDOFF.md](HANDOFF.md), [docs/PRODUCTION_HANDOFF.md](docs/PRODUCTION_HANDOFF.md) (Codex's handoff index),
[docs/SHOT-HANDOFF.md](docs/SHOT-HANDOFF.md) (shot events, Salt Run, Lemon Ice) and
[archive/merge-2026-12-18/README.md](archive/merge-2026-12-18/README.md) (Claude's merge steps).
