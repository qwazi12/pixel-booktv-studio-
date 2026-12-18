# First Print face review · 2026-12-18

**Decision for Claude’s ea20247 baseline:** use the face parts as the starting kit for new frontal close-ups at this scale. Keep adoption opt-in. Do not apply the same expression sequence to different stories, change existing episodes or make this the universal renderer. Fixed mouth coordinates, eye height and stroke widths need a second face scale and a turned view before broader adoption.

## Visual evidence

Sampled decoded frames from the local rebuild and the TUESDAY review copy. No listening or continuous playback. Frame indices start at zero.

|TUESDAY at 24 fps|First Print at 30 fps|Direction|
|---|---|---|
|SEEN 58.375–59.583 s, f1401–1430. Downcast lids hold, the eyes open and the mouth changes very little before the smile.|SEEN 0.900–2.767 s, f27–83. Gaze, knitted brow and pressed lip stay legible into the cut.|INFERRED Keep the sustained focus. A slight chin dip could connect the gaze to the tool without a second blink.|
|SEEN 59.375–59.583 s, f1425–1430. The change fits within five frame intervals after the long hold.|SEEN 9.400–10.000 s, f282–300. Wide eyes and a round mouth are present immediately on the return.|INFERRED The cut supplies the surprise. Try holding the focused face for two drawings after the cut, then widen the eyes before changing the lip.|
|SEEN 67.250–69.292 s, f1614–1663. The smile is already present before the eyes close.|SEEN 10.033–11.233 s, f301–337. Wide open mouth, shut eyes, reopened eyes, closed smile and then teeth.|INFERRED The broad open shape can read as a spoken syllable. Compare a smaller parted lip closing during the blink. Let shoulders and lids carry the release. Keep Claude’s version as the control.|

## Clock decision

Keep one exposure clock. The episode samples `exposure(s.dt, drawing_hz)` before calling `portrait`, which passes that time to `face.pick`. Snapping again in the face library would entangle it with one episode’s cadence. At 15 drawings/s, the contact frame is the phase origin. Odd delivery frames are correct when contact is odd.

I traced the shape passed to the mouth drawing function for all 390 frames of each plan. These are the first visible frames, including the camera cut.

|Contact|Flat|Press|Insert|Round|Sigh|Smile|Grin|
|---|---:|---:|---:|---:|---:|---:|---:|
|195|0|27|84|282|301|319|337|
|201|0|33|90|288|307|325|343|

The round shape is keyed at +80 behind the insert. It becomes visible at +87 when the cut returns. Its 19-frame visible hold is therefore expected. All subsequent swaps are on drawing boundaries, and all transitions shift six frames with the event. A new caller should pass exposure time once, never raw delivery time.

**Before another face-only revision**, include the face module in the cache dependencies for plans using it. At ea20247 the shot builder hashes the acting helpers but omits the imported face module. Test that editing only a mouth drawing invalidates the affected plan while unrelated plans keep their cache. No engine change made in this review.
