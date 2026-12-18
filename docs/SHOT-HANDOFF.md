# Shot workflow • 2026-12-17

The former latch insert embedded the reach, grip, lift and spark times in scene.py. The sound and audit guards separately assumed frame 108. The contact now anchors integer exposures, a relative settle marker, spark age, Foley and verification. Earlier exports are unchanged.

Run `cd style-tests && python3 test_contact.py`. The test moves only contact from frame 108 to 114. Two decoded 450-frame lossless timelines must match outside the insert. With the camera locked, the hand, metal and effect regions must match at +6 for 23 consecutive frames. The PCM contact moves from sample 172800 to 182400. Music, air and moth stems stay identical. Normal-speed listening remains a separate human check.

## Spatial checkpoint

The PBS build command now accepts opt-in pbs.shot/1 episodes. See pbs/blocking/README.md. Both projections consume the same frame clock and procedural mesh. Both use identical audio samples and a shared indexed raster pass. The Three.js variant uses a perspective camera and an orbit. The front-view math is a simplified projection baseline. Existing episode paths retain their original behavior. Initial cold preview, cache hit, six-frame revision and both complete 300-frame outputs were exercised. A hash directory preserves each revision.

## Control and projection checks

With PBS_FONT set to a local Unifont file, run `sh episodes/salt_control/build.sh` to process the flat shot through PBS's existing compose and mux stages. The normal native pass instead keeps the 480×270 indexed image through nearest-neighbor enlargement. The control retains the production grade and grain.

Optional `python3 -m pbs.blocking.probe` needs Clang and the Three.js dependency. On the same vehicle geometry, both projection calculations agreed within 2e-10 pixels over two original runs and one +6 revision. In this local test, compiling took 0.713 s. Three.js took 1.084/1.149/1.261 s and the C++ program took 4.262/4.291/4.172 s. Different serialization costs are included. These are projection checks only and cannot predict overall render speed.

## Independent action

Run `python3 -m pbs build episodes/lemon_ice` and repeat with `--contact-shift 6`. The new episode contains its own geometry, original art and sound behavior. The same adapter that built Salt Run handles the kitchen without a renderer change. The contact moves from 4.000 to 4.200 seconds. First native previews measured 1.331 s, cached 0.095 s and revised 1.677 s. Raw results are local single-machine observations. Two-pass mastering left the first AAC mix 0.3 LU above target, so verify encoded levels before delivery.

## Delivery gate

The shared adapter now measures AAC after mux and adjusts only the audio if needed. Run `python3 -m pbs.shot_test` at the root with Three.js available. It runs the public CLI for both cameras and the kitchen before/after, checks the independent stems, measures the impact against decoded sound and compares decoded hand movement after realignment. All four measured −14.0 LUFS with peaks at or below −1.5 dBTP. The two kitchen encodes matched to 0.008 mean gray levels after a six-frame shift versus 17.248 unshifted. The four decoded contact correlations peaked at zero sample lag. These are technical tests. Audio quality and narrative readability still require human playback.
