# The Latch • reference measurements before production

Eight local compressed review streams. Dates and branch labels follow the supplied brief. No review pictures or audio are included. Source clocks below are distinct from the 30 fps deliverables. The inferred rates are working estimates for **active** drawings. Exact unique artist cels cannot be identified from a flattened, moving composite. An exposure is one presentation of a pose, even if the same drawing recurs later.

| Film and source | Source fps | Inferred active drawings/s → chosen subject rate | Source-frame holds Q1/median/Q3 | Approx seconds/shot | Typical effective colors Q1–Q3 and dominant hex swatches | Confidence in drawing rate |
|---|---:|---|---|---|---|---|
| [Line](https://youtu.be/xd3qCSHqJ4I) |25|12–25 → 15, flight 25|1/1/1|2.42|50–62 • 0c0c0e e8cca9 b64429|Low, fast perspective changes|
| [Heroes](https://youtu.be/0pwZ1XAqE-k) |29.97|5–10 → 10|2/3/6|4.73|32–57 • 0f1418 a4b09b 23433f|Medium, long pauses|
| [TUESDAY](https://youtu.be/Ulj3-G5yySk) |24|10–12 → 12|1/2/2|5.70|1–52 • 443633 df8a62 e3dcb5|Medium, includes blank titles|
| [Survival](https://youtu.be/nnneLbP8iQQ) |29.97|about 5 → 5|6/6/6|8.84|35–57 • 49383f f9cca6 94daa5|High for recurrent six-frame stepping|
| [Monito](https://youtu.be/NVNVJxZ6ks0) |24|10–12 → 12, effects 24|1/1/1|7.14|62–64 • efc386 1c7c83 26372f|Low, overlapping planes|
| [Orion](https://youtu.be/jY-gvzO75GA) |24|4–12 → 8, weather 24|1/1/1|5.83 by jumps, roughly 29 for the fixed tableau|61–63 • 171119 fcb965 90ba9e|Low, little separable acting|
| [Cosmos](https://youtu.be/EHCsINlvXHo) |24|4–12 → 8, atmosphere 24|1/1/1|13.90|60–63 • 010101 3b373b b5b38f|Low, drifting light and camera|
| [Noseworm](https://youtu.be/LfW1AOG-Fe8) |10|5–10 → 10|1/1/2|4.06|7–41 • 4b3035 735055 d0c3a8|Medium, output caps possible rate|

## Camera, marks, texture and sound

These are sampled picture judgments with medium confidence. Dither judgments are low confidence because compression can mimic stipple. Sound times are measured starts of strongest 100 ms mono RMS windows. The adjacent visuals suggest cue placement, not confirmed sound identities. No listening capability here.

* **Line** switches distance aggressively, alternating heavy graphic darks with fine mechanical edges. Sparse ordered texture, concentrated warm accents. At 143.60 the picture washes out and 143.70 carries maximum energy. Try an accelerated arc, one isolated flash and a short transient.
* **Heroes** uses quiet held spaces with soft color boundaries and little obvious checker texture. At 94.30–95.05 connectors lead outside. The loudest 64.70 window is elsewhere. Concentrate detail inside warm falloff and leave dark masses alone.
* **TUESDAY** cuts from careful interiors to thin contour inserts, warm material planes and restrained grain. A reaction gives way to the lid at 59.958 and the mix peaks at 60.50. Emphasize the finger closure and a delayed expression.
* **Survival** gives broad, often unoutlined silhouettes a very large environment. Scattered stipple on flat fields. The dark passage at 129–129.75 ends near the 130.00 peak. Use one planned dip and restrained motion.
* **Monito** alternates overhead and low views with luminous broken contours and dense mottled edges. The path at 91.55 crosses the cut around 92.05, alongside the 92.00 peak. Preserve a single arc and pan the rising sound.
* **Orion** holds the landscape, with dense sparkling leaves, stippled light, rain and warm-to-cool transitions. The 17.70 peak is near sunset at 17.50. Keep the horizon steady and shift multiple ramps in step.
* **Cosmos** frames broad, almost black occluders against finely textured gradients. Slow celestial drift and selective bright edges. The 28.40 maximum is near the nebula. Favor a spacious attack with a long tail.
* **Noseworm** uses flat outlined shapes with few visible dithers, graphic cuts and comic holds. The 40.20 maximum falls inside the extraction insert. Delay the reach and use a short dry punctuation.

## Measurement protocol

Run python3 measure_refs.py INPUT then python3 local_motion.py INPUT from this folder with ref-ID.mp4 filenames. Full-stream luma at 160×90, area reduction. A change requires over 0.3% of pixels to move by more than 12 levels. Hold quartiles measure gaps between those events. measured.json also gives sensitivity at 0.1% and 1%, with whole-second mean and 90th-percentile updates. Mean shot length divides duration by intervals separated by mean luma changes above 18, at least 0.4 s apart. Flashes can overcount and similar cuts can disappear. Low confidence for exact shot lengths. One nearest-sampled image per second quantized to 64 colors, counting clusters above 0.5% area, gives effective color counts only. Six clusters summarize the five largest colors per sampled image including borders. These are proxies, not original palette counts.

windows.txt records three-second central action probes with stricter 0.8% area and 15-level change. Columns are ID, start second, updates/s including initial picture, median and longest holds and decoded frame count. The 33 s TUESDAY probe gave 11/s, while a 246 s Survival crop appeared entirely held. Crop misses and camera contamination are why presets combine the whole-film hold mode, local windows and visual observations. Audio measurements and the broader visual log are in ../benchmarks/2026-12-17/STUDY.md. Hard six-beat timing overrides reference shot lengths in every test.
