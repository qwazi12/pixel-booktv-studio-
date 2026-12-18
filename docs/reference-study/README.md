# Reference study and Stage 1

**The production line should share clocks and tests. Each film needs its own staging.** Start with [First Print](STAGE-1.md), a 13-second acting proof. Then review the [40 gaps](GAP-ANALYSIS.md) and [five tests](ROADMAP.md).

|Study|Decoded pictures|Review windows|Most useful observation|
|---|---:|---:|---|
|[TUESDAY](TUESDAY.md)|2,189|24|The face waits longer than it moves. The hand changes shape with the object.|
|[Line](Line.md)|6,837|113|The driver, contact patch and distant course give three different measures of velocity.|
|[The Heroes Of This Story](Heroes.md)|10,345|75|Attention travels through the brightest gap in a dark shape.|
|[Monito](Monito.md)|3,086|18|Foreground columns, payload and sky each move on a different timescale.|

## Evidence and limits

- **SEEN** means visual sampling from local review copies. Samples include early, middle and late pictures per candidate window, pictures at signal maxima, extra checks on long passages and selected pose sequences. No uninterrupted real-time watch. No external pictures, sound or footage stored here.
- **HEARD** has zero entries. Native playback returned audio as omitted in this session. Nothing was reliably identified by ear. Music, voices, breaths, Foley and environmental sounds may overlap throughout. No named sound or exact audible landing is certified. Review all four with sound before treating this as a final shot log.
- **INFERRED** covers measurements, editorial judgements and recommendations. Every numerical column inherits its header. Empty or unreadable details, including small hands and distant faces, remain unresolved. Descriptions distinguish visible action from an interpretation of intent. A missing description of a gesture does not establish stillness.

## Reading the measurements

1. **INFERRED · Time.** Complete FFmpeg picture decode to 160 × 90 RGB, with the original frame count and no temporal resampling. Zero-based presentation order, elapsed time from the start of the review copy. Entries cover the picture timeline without gaps. Rounded milliseconds are seek aids. A half-open interval includes the first frame and excludes the last. Audio tails can be a few milliseconds longer. Differences in upload leaders or encoding can shift other copies.
2. **INFERRED · Cuts.** Candidate changes came from mean absolute RGB differences on an 80 × 45 grid. Compare with local motion, then inspect neighbouring pictures. Merged repeated foreground wipes and divided some long dissolves, credits and action beats. Some rapid cuts can remain grouped and some action is subdivided. The 230 windows are a working edit map, not a verified count of shots.
3. **INFERRED · Camera.** Wide, medium, close and insert describe apparent framing. Lens terms describe the impression only. Field motion follows outer features over six subintervals with a robust similarity fit, at least eight tracks and 65% agreement. At least four usable intervals required. Direction describes image travel. A pan can point the other way. A locked border can conceal movement deeper inside a scene.
4. **INFERRED · Cadence.** An update counts when luma moves by more than 12 levels over 0.3% of the sampled image or, separately, 1.2% of its central area. Include the first exposure. Holds are consecutive screen frames. Camera motion, subtitles, noise, particles and fades inflate these numbers. Small finger movements can disappear. These are not unique character drawings. The targeted notes use smaller regions, threshold 16 and 1.2% changed area, plus visual rechecks. Distinct source cels cannot generally be recovered from flattened video.
5. **INFERRED · Light and colour.** Brightest mean quadrant halfway through, or even if spread is ≤6 levels. Signed luma change from first to last picture. This locates bright masses, not a physical lamp. Quantize three RGB samples at 15%, 50%, 85% into at most 48 bins and count those covering more than 0.5% of the aggregate. Hex triplets are the largest bins. Values near 48 are saturated estimates, not original palette sizes.
6. **INFERRED · Sound.** Full mono 24 kHz signal scan in non-overlapping 20 ms blocks per window. The reported picture is nearest the start of the highest RMS block. The optional rise is the largest adjacent increase above 5 dB with previous level above −65 and current above −50 dBFS. Quiet is time below −55 dBFS. A silent row has no meaningful peak. This does not classify a source, separate stems or prove sync. Never move a cue solely to an RMS maximum.

## Open listening pass

**INFERRED · Workflow.** Watch each linked original once at normal speed uninterrupted. Log heard ambience and score entrances/exits on the second pass. For each transient, loop one second either side, note the first audible attack and corresponding picture frame, then record offset, uncertainty and masking. Keep ambiguous layers together. Separately track characters, pupil, mouth, thumb, supporting fingers and held cels at native size. Resolve the mixed and unresolved camera rows. Kwasi owns final sound-on review of each studio test.
