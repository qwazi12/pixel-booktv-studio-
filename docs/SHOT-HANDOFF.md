# Shot workflow • 2026-12-17

The former latch insert embedded the reach, grip, lift and spark times in scene.py. The sound and audit guards separately assumed frame 108. The contact now anchors integer exposures, a relative settle marker, spark age, Foley and verification. Earlier exports are unchanged.

Run `cd style-tests && python3 test_contact.py`. The test moves only contact from frame 108 to 114. Two decoded 450-frame lossless timelines must match outside the insert. With the camera locked, the hand, metal and effect regions must match at +6 for 23 consecutive frames. The PCM contact moves from sample 172800 to 182400. Music, air and moth stems stay identical. Normal-speed listening remains a separate human check.

## Spatial checkpoint

The PBS build command now accepts opt-in pbs.shot/1 episodes. See pbs/blocking/README.md. Both projections consume the same frame clock and procedural mesh. Both use identical audio samples and a shared indexed raster pass. The Three.js variant uses a perspective camera and an orbit. The front-view math is a simplified projection baseline. Existing episode paths retain their original behavior. Initial cold preview, cache hit, six-frame revision and both complete 300-frame outputs were exercised. A hash directory preserves each revision.
