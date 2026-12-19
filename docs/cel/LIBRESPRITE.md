# LibreSprite launch and export investigation

## M1 launch controls · 2026-12-19

The initial count at 16:29 ET was **five**. Two reports date from December 18 at 20:02 and three from December 19 at 02:42. All five contain `SIGABRT`, `_RegisterApplication` and `Cocoa_RegisterApp`. LibreSprite was running at the initial count.

Recount after each launch with the same command. Count only regular files in the top level of DiagnosticReports whose names begin with `libresprite-`.

```sh
find "$HOME/Library/Logs/DiagnosticReports" -maxdepth 1 -type f -name 'libresprite-*' | wc -l
```

The reports establish where startup aborted. They do not establish which launch method caused it. The working hypothesis is that launching the executable directly from a shell without an active window-server session can fail during registration. The Finder control must come first.

| Step | Observation | Report count |
|---|---|---|
| 1. Initial state | App running, five matching reports | 5 |
| 2. Owner quits and relaunches from Finder | Awaiting observation | Pending |
| 3. LaunchServices | Not run | Pending |
| 4. Direct executable | Not run | Pending |
| 5. Help and batch flags | Not run | Pending |
| 6. Batch export of a 4 × 4 sprite | Not run | Pending |
| 7. Indexed 16 × 16 sprite and loader check | Not run | Pending |

No launch or export method has passed the two-run verification yet.
