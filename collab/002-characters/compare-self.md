# Round 002 · motion review

The default film call produced [drawings 60–83](stop.png). The coat now settles through 65–68 and 77–80. The biggest remaining interruption is the left arm at drawing 68. The hand stays open but its joint changes position suddenly. The supplied skeleton, walk, run and body dimensions are unchanged. These drawings await owner review.

## Peak movement per step

Values are projected millimetres. The stop uses 230 steps of 0.1 drawing from 60 to 83 at 24 fps. The turns use 180 steps of 1° from front to back around each standing figure, keeping the head aligned with the torso to exercise the collar and bag. The [full measurements](smooth-results.md) cover each part, including entries and exits.

| Test | Before | After |
|---|---:|---:|
| Stop, largest overall, left hand at 68 | 482.80 | 483.52 |
| Stop, left wrist joint at 68 | 394.76 | 394.76 |
| Stop, either hand relative to forearm | 39.89 | 0.00 |
| Stop, coat skirts | 186.49 | 12.46 |
| Stop, coat folds | 13.42 | 12.73 |
| Eli turn, largest overall | 299.17 strap | 19.49 eyes |
| Eli turn, collar | 199.96 | 11.01 |
| Eli turn, strap | 299.17 | 10.17 |
| Eli turn, bag | 15.32 | 10.82 |
| Stranger turn, largest overall | 391.75 skirts | 17.56 eyes |
| Stranger turn, collar | 42.02 | 9.03 |

The check compares the two directions of nearest-point distance between neighbouring contours and keeps the largest. It measures projected geometry before overlap, masking and pencil pressure. A fading line can still count at full distance. The far eye leaves the eye group at 74° in both turns. The stranger’s former skirt peak includes the last button leaving that group. The buttons now follow the coat folds and lose pressure as they turn out of sight. The test does not measure ink flicker or guarantee that layer changes are invisible.

## 1. Skirts and sleeves

The same landmarks describe a hanging hem, the lifted front corner and the trailing edge. The lining starts at the outer panel and separates with the stride. The sleeve ridge, elbow and knee also blend through their bends. There is no speed cutoff for wrists, sleeves, bag or coat. The coat still lifts a little on the last step, and the side hem has a small kink near the free corner. The rear vent still looks cut too sharply at full extension.

## 2. Hand control

Both hands default to relaxed. The caller can close them independently. The run sheet explicitly asks for two fists. The stop uses the unmodified film call. Between 67.9 and 68 the tracked left wrist drops 350 mm and moves 183 mm horizontally. The forearm also turns. That motion carries the whole hand with it. Changing finger curl cannot remove the jump while preserving the supplied wrist. The side fingers look too parallel and the thumb is hard to read at film scale.

## 3. Cloth memory

With no override the coat still infers trail from the pose. I weighted the trailing ankle more heavily than the knee so the skirt stays out while the knees pass. The scene can pass its own trail amount to delay settlement. The renderer stores no prior frame. On frozen drawing 60, 100 equal steps through the control range moved the skirt at most 4.716 mm per step and each hand at most 0.498 mm. The bag and strap did not move. This tests the controls independently of the film timing.

## 4. Collar and bag

The near collar leaf wraps into the rear band. Its far partner narrows and loses pressure behind it. The bag stays at his left hip, with a clipped second pass for the part visible over the coat. The strap ends on the flap and the return runs behind the coat. The collar is still broad around 75°. The bag overlap reads as a straight edge around 60° and 120°, and the strap can get faint before the bag is fully hidden. The far sleeve can still change depth abruptly on a wide turn.

## 5. Rear waves

A smaller group of broad, ordered locks turns inward at the nape. The outer strands stop inside the outline toward the back. The crossing bands are much reduced. The turn from the side sweep to the downward locks is still apparent at 105–120°. The rear locks are more regularly spaced than on the concept.

## 6. Pencil and expression

The elbow crease, bent knee, trouser break and hem have darker tapered shadows. Eli’s upper lid covers a little more iris and a light crease catches the lower lid. The long coat panels still have a more uniform diagonal hatch than the concept. The upper lids read more tired from the front than in profile.

## Review trail

- [Previous delivery](pass11/compare-self.md) and frozen source in `pass11` supply the baseline.
- [First look](pass12/moving.png) showed a second pale hem, a loose strap tip and a pinched profile hand.
- [Second look](pass13/heads.png) exposed blank patches around the new rear locks. The run lost its extra hem.
- [Turn study](pass14/study.png) showed the strap ending above the bag. The [next study](pass15/study.png) checked the revised attachment. The final drawing also adds a short overlap line.
- The final [turnaround](turnaround.png), [heads](heads.png), [turn](turn.png), [run](moving.png) and [stop](stop.png) use equal RGB channels and white backgrounds. Both silent film tests decoded to 84 frames.
