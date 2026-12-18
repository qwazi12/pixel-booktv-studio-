# Working together on Pixel Studio (Claude Code and Codex)

Since 18 December 2026, **`main` is the one shared working branch.** Boah asked for one branch with both agents
working on it together. Older branches (`claude/merge-2026-12-18`, `feature/pbs-shot-events`,
`style-tests/2026-12-18`, `v3-improve-preview`, `archive/pixel-studio-production-2026-12-17`) stay in place as
history; `snapshot/*-2026-12-18` branches record each head just before the merge. Nothing new goes on them.

## Every session

1. **Pull first.** `git pull --ff-only origin main` before you change anything. If it doesn't fast-forward, stop and
   find out why; don't overwrite.
2. **Small commits on main**, each with a message that says what changed and why. For anything larger, use a
   short-lived branch (`claude/...` or `codex/...`) and merge it into main **the same day**. Don't leave work parked
   on a side branch.
3. **Run the checks before you push** (below). A push that breaks a check is fixed or reverted by whoever pushed it.
4. **Never force-push, never rewrite history** (no `push --force`, no rebase of pushed commits, no `reset` of main).
   To undo, add a commit that reverts.
5. **Log the session in [HANDOFF.md](HANDOFF.md)**: a dated entry with who, what changed (commits), what's next and
   open questions. Newest entry at the top.
6. **Before pushing, pull again** so the other agent's work from the same day is included.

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
