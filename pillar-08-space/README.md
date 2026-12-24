# Pillar 08: space comes first

Before any scene is drawn, the place, the movement and the cameras are written down as data and checked. Drawings come later and must match.

    python3 build.py scenes/last_train out/last_train     check, then every planning sheet and the rough sequence, with and without labels
    python3 checks.py scenes/last_train -v                the check alone, every rule with its measurement
    python3 test_gate.py                                  good plans must pass, broken ones must be refused

- `world.json`: ground people can stand on, objects, sizes, doors, seats. Metres; x east, y up, z north.
- `blocking.json`: who moves where and when, what each hand holds, what people look at, and the facts the story needs.
- `shots.json`: cameras, what each shot must show, and the action line.
- `space.py` samples the world at any time. `proxy.py` draws grey views with real depth. `checks.py` is the gate.

Any FAIL or UNKNOWN stops the build before shot sheets are made. The planning steps and what each sheet is for are in `../PLANNING.md`. Finished sheets are kept in `plans/`.

A pass means the plan is consistent, not that it reads well: someone still has to look at it. Neither checker nor renderer contains anything about a particular story. `shop_door` is a second, unrelated place through the same code.

Limits: figures are grey blocks, not the drawn characters. A person already running uses the approved run; the walk is still a stand-in. Faces are stand-ins. Rain, cloth, finger contact and balance are not checked. The people's own movement is simple and will be replaced by the studio rig.
