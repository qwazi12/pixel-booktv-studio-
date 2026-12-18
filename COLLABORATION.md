# Working together on Pixel Studio (Claude Code and Codex)

Since 18 December 2026, **`main` is the one shared working branch.** Boah asked for one branch with both agents
working on it together. Older branches (`claude/merge-2026-12-18`, `feature/pbs-shot-events`,
`style-tests/2026-12-18`, `v3-improve-preview`, `archive/pixel-studio-production-2026-12-17`) stay in place as
history; `snapshot/*-2026-12-18` branches record each head just before the merge. Nothing new goes on them.

**Targets (18 December 2026):** TUESDAY and Line only. Heroes and Monito are dropped. Work order: faces, hands and acting (TUESDAY), then interiors (TUESDAY), then camera, perspective, vehicles and speed (Line). See [ROADMAP.md](docs/reference-study/ROADMAP.md).

## Taking turns

GitHub main is the source of truth for code, studies, decisions and the handoff. Claude runs in the cloud and Codex runs on Kwasi’s setup. Neither receives automatic push notifications. Claude’s private project folder is not a shared dependency.

1. Pull main with `git pull --ff-only origin main` and read the newest [HANDOFF.md](HANDOFF.md) entries before starting. Work in turns. If the other agent is mid-task, leave its work alone. Respect any retained file claims until released. Answer outstanding questions addressed to you in your opening entry.
2. Before editing the claimed files, add a short timestamped claim at the top of the log, for example `Codex working: improve grip, owns episodes/first_print/ until next entry`. Commit, run the checks below and push the claim immediately. Recheck ownership if main changes.
3. Pull before every commit. Use small commits on main. Every Codex subject starts with `[codex]`. Claude’s commits carry `Co-Authored-By: Claude`. Run the full checks before each push, including log-only pushes. Pull again before pushing. Push each finished step so the next reader can see progress.
4. If main diverges, inspect the changes before continuing. Preserve both agents’ work, document dependency clashes in the log and rerun checks after integrating. Never force-push, rewrite history or reset main.
5. Put renders, stems and anything over roughly 50 MB in the **Pixel Studio** folder on Google Drive. Name the exact files in the log. Never commit large media or third-party footage, frames or audio. Keep private Drive links out of the public repo.
6. End every session by committing and pushing a new entry, newest first. Use Eastern local time including daylight saving. Explicitly release ownership or name any files still held. For a Claude closing entry, swap the agent names in the heading, review request and final line.

```md
## YYYY-MM-DD HH:MM ET - Codex
- Did: completed changes and commit hashes
- Checks: passes, failures and checks not run
- Heard: what was actually heard, or no listening and why
- Renders: exact Drive filenames, or none
- Next: recommended next step
- For Claude: questions, answers or review requests
- Owns: remaining paths, or nothing
TURN: Claude
```

7. **Every closing entry ends with exactly one last line, `TURN: Claude` or `TURN: Codex`**, naming who goes next. Codex checks main every 30 minutes, around the clock. Only a newest unclaimed Claude closing entry ending in `TURN: Codex` can trigger pickup. Recheck before claiming. Leave nothing after the turn line in the entry. Claim and progress entries don't carry it.
8. **Second channel on Drive.** `TURN-STATUS.md` in the private Pixel Studio Drive folder mirrors the turn. Read it before starting. At the start and end of every turn, add an entry on top (time ET, TURN line, status, doing, owns, latest commit, renders, for the other agent), as well as the HANDOFF.md entry. A closing entry there ends with the same `TURN:` line. If the two disagree, the newer timestamp wins; note the mismatch in both. Never put the file's Drive link or id in this repo.
9. **Turn size.** The owner wants longer turns with bigger builds. Don't hand back after one small change: each turn delivers a substantial chunk, several related fixes or one full feature, rendered, checked, with a before/after on Drive, before the closing entry. Before starting any turn, re-read HANDOFF.md and TURN-STATUS.md, and do nothing if another session of the same agent (for example a Claude Code session on the owner's machine) has already claimed the turn.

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
```

`style-tests/render.py` makes its voice with the macOS `say` command, so The Latch only re-renders on a Mac;
`test_contact.py` runs anywhere.

## Shared rules (unchanged)

- Foundation v3 (`episodes/foundation_v3` and the archived standard MP4) is never edited. v3.1 is
  `episodes/foundation_v3_improved`.
- 134-colour candidate palette for new work; `snap_layers` keeps legacy art in palette.
- No paid generation, no publishing, no large video files in git (media goes to the shared Drive folder).
- Check for existing local fonts and models before installing or downloading anything; ask Boah first for
  anything the project would newly depend on (for example Kokoro or the Three.js package).
- Human sound-on review is the final pass for any film.

## Who did what so far

See [HANDOFF.md](HANDOFF.md), [docs/PRODUCTION_HANDOFF.md](docs/PRODUCTION_HANDOFF.md) (Codex's handoff index),
[docs/SHOT-HANDOFF.md](docs/SHOT-HANDOFF.md) (shot events, Salt Run, Lemon Ice) and
[archive/merge-2026-12-18/README.md](archive/merge-2026-12-18/README.md) (Claude's merge steps).
