Round 002’s third pass is ready for review.

Updated `characters.py` with continuous coat movement, independent hand controls, caller-controlled cloth trail, smoother collar and bag transitions, softer rear waves, and stronger fold shadows. Existing calls still work.

**Measured peak jumps**

| Part | Before | After |
|---|---:|---:|
| Coat skirts | 186.49 mm | 12.46 mm |
| Hand shape relative to wrist | 39.89 mm | 0.00 mm |
| Eli’s collar | 199.96 mm | 11.01 mm |
| Strap | 299.17 mm | 10.17 mm |
| Stranger’s collar | 42.02 mm | 9.03 mm |

The checks covered 230 stop intervals and 180 intervals per head turn.

**Remaining issue:** Drawing 68 still jumps because the supplied skeleton moves Eli’s left wrist 394.76 mm in one step. I preserved the joint positions. The rear waves also remain more regular than the concept.

All five sheets are rendered, including [stop.png](stop.png). Both film tests completed with 84 frames. RGB neutrality was verified.

The [self-review](compare-self.md) and [per-part measurements](smooth-results.md) document the remaining issues and reproduction steps.

No commits or changes outside this round. Nothing is approved yet.