# Sitting and hand contact · shots 07–12

Both actors at 24 fps, from 14 through 30 seconds inclusive. All 770 poses use the shot camera and perspective joint placement. Compare neighbours within a shot, skipping cuts. Each cell gives the maximum symmetric boundary distance in projected mm and the ending scene frame. Sample each named contour at most 1 mm apart as in smooth_check.py. Measure from the projected hip except for palm motion, where the hand joint is subtracted. The measurements include hidden contours and exclude pencil pressure.

Eli clears the seat by at least 3.53 mm. The bag bottom is within 0.23 mm of the seat. The stranger clears the seat by at least 3.53 mm.

The seat test samples 41 points in time per descent in profile. It measures the skirt contour over the full seat depth, excluding pencil thickness. The grip test checks each active contact against its own scene anchor within 1 mm. All four returning fingers must cross both edges of the 26 mm guide.

| Actor | Shot | Poses | Skirt | Bag | Joint | Palm | Cuff | Grip contacts | Misses |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| eli | 07 | 72 | 65.00 at 384 | 135.39 at 342 | 128.96 at 386 | 34.11 at 345 | 128.53 at 386 | 0 | 0 |
| eli | 08 | 48 | 0.51 at 413 | 0.00 at 409 | 21.98 at 446 | 11.29 at 413 | 13.99 at 445 | 0 | 0 |
| eli | 09 | 72 | 0.51 at 484 | 0.00 at 457 | 0.00 at 457 | 0.69 at 490 | 1.11 at 490 | 0 | 0 |
| eli | 10 | 72 | 0.70 at 561 | 0.60 at 547 | 104.71 at 566 | 24.89 at 563 | 115.92 at 565 | 31 | 0 |
| eli | 11 | 48 | 1.01 at 643 | 0.61 at 641 | 34.46 at 604 | 6.37 at 604 | 29.56 at 605 | 48 | 0 |
| eli | 12 | 73 | 0.45 at 650 | 0.49 at 689 | 0.09 at 649 | 0.54 at 653 | 0.83 at 653 | 73 | 0 |
| stranger | 07 | 72 | 0.00 at 337 | — | 0.00 at 406 | 0.50 at 407 | 0.00 at 406 | 0 | 0 |
| stranger | 08 | 48 | 32.08 at 426 | — | 52.98 at 428 | 27.87 at 449 | 51.20 at 428 | 1 | 0 |
| stranger | 09 | 72 | 25.27 at 479 | — | 103.77 at 489 | 14.12 at 486 | 103.02 at 489 | 72 | 0 |
| stranger | 10 | 72 | 0.47 at 554 | — | 115.61 at 587 | 33.58 at 589 | 121.77 at 588 | 56 | 0 |
| stranger | 11 | 48 | 0.51 at 638 | — | 0.63 at 643 | 0.50 at 632 | 0.63 at 643 | 0 | 0 |
| stranger | 12 | 73 | 0.49 at 663 | — | 0.08 at 649 | 0.50 at 720 | 0.10 at 649 | 0 | 0 |

## Smaller time steps

Maximum distances in mm at 2, 4 and 8 subdivisions of a drawing. The palm is relative to its hand joint. The sleeve and cuff include the reach. The stranger’s first grip occurs while walking, before her seated controls engage.

| Actor | Start in s | Side | Steps | Skirt | Palm | Cuff | Sleeve |
|---|---:|---|---:|---:|---:|---:|---:|
| eli | 16.2 | R | 2 | 18.77 | 6.15 | 16.74 | 20.07 |
| eli | 16.2 | R | 4 | 9.43 | 3.08 | 8.41 | 10.25 |
| eli | 16.2 | R | 8 | 4.72 | 1.56 | 4.22 | 5.19 |
| stranger | 20.7 | R | 2 | 5.99 | 3.71 | 7.98 | 7.78 |
| stranger | 20.7 | R | 4 | 3.03 | 1.86 | 3.99 | 3.90 |
| stranger | 20.7 | R | 8 | 1.54 | 0.98 | 2.00 | 1.95 |
| stranger | 18.6 | L | 2 | 7.05 | 14.07 | 25.08 | 19.79 |
| stranger | 18.6 | L | 4 | 5.86 | 8.76 | 12.92 | 10.07 |
| stranger | 18.6 | L | 8 | 5.61 | 4.39 | 6.50 | 5.08 |
| eli | 23.375 | R | 2 | 0.47 | 14.25 | 63.63 | 50.95 |
| eli | 23.375 | R | 4 | 0.48 | 7.32 | 32.50 | 25.73 |
| eli | 23.375 | R | 8 | 0.49 | 3.68 | 16.38 | 12.93 |
| stranger | 24.25 | L | 2 | 0.00 | 18.09 | 66.52 | 55.84 |
| stranger | 24.25 | L | 4 | 0.00 | 9.23 | 33.97 | 28.34 |
| stranger | 24.25 | L | 8 | 0.00 | 4.69 | 17.02 | 14.25 |

## All measured parts

Parts are compared by name only when present in both drawings. The near and far ear labels swap when the face turns through front. The bag overlap is a second clipped pass on the same bag. These can produce large distances even when the visible outlines stay close.

### Eli · 07

| Part | Peak mm | End frame |
|---|---:|---:|
| bag | 135.39 | 342 |
| bag overlap | 198.70 | 387 |
| brows | 45.56 | 401 |
| coat body | 76.30 | 386 |
| coat folds | 101.86 | 381 |
| coat skirt.L | 29.22 | 342 |
| coat skirt.R | 38.66 | 400 |
| coat skirt.lining | 44.13 | 386 |
| coat skirts | 65.00 | 384 |
| collar | 121.15 | 386 |
| cuff.L | 61.70 | 387 |
| cuff.R | 128.53 | 386 |
| ears | 41.14 | 402 |
| ears.far | 8.52 | 341 |
| eyes | 44.70 | 401 |
| face planes | 45.09 | 401 |
| hair | 78.94 | 386 |
| hand.L | 67.10 | 344 |
| hand.R | 128.57 | 386 |
| head | 112.84 | 386 |
| joint.L | 60.98 | 387 |
| joint.R | 128.96 | 386 |
| knee folds | 42.23 | 400 |
| lap folds | 13.69 | 400 |
| lap returns | 67.30 | 391 |
| mouth | 41.17 | 402 |
| neck | 100.47 | 386 |
| nose | 41.92 | 402 |
| palm.L | 30.31 | 386 |
| palm.R | 34.11 | 345 |
| rest.L | 37.87 | 393 |
| rest.R | 31.33 | 407 |
| shoes.L | 90.44 | 362 |
| shoes.R | 113.91 | 393 |
| skin tone.ears | 41.18 | 402 |
| skin tone.ears.far | 8.56 | 341 |
| skin tone.hand.L | 67.10 | 344 |
| skin tone.hand.R | 128.57 | 386 |
| skin tone.head | 110.75 | 386 |
| skin tone.neck | 100.47 | 386 |
| sleeve.L | 75.44 | 384 |
| sleeve.R | 128.43 | 386 |
| strap | 114.76 | 344 |
| strap return | 107.35 | 342 |
| sweater | 33.07 | 394 |
| sweater collar | 36.89 | 394 |
| tread.L | 90.15 | 362 |
| tread.R | 138.66 | 393 |
| trouser waist | 40.26 | 400 |
| trousers.L | 85.38 | 363 |
| trousers.R | 70.92 | 373 |

### Eli · 08

| Part | Peak mm | End frame |
|---|---:|---:|
| bag | 0.00 | 409 |
| bag overlap | 0.00 | 409 |
| brows | 2.80 | 442 |
| coat body | 4.59 | 442 |
| coat folds | 4.26 | 442 |
| coat skirt.L | 2.11 | 442 |
| coat skirt.R | 4.58 | 442 |
| coat skirts | 0.51 | 413 |
| collar | 4.82 | 442 |
| cuff.L | 13.99 | 445 |
| cuff.R | 8.82 | 427 |
| ears | 2.53 | 442 |
| ears.far | 2.81 | 442 |
| eyes | 2.78 | 442 |
| face planes | 2.69 | 442 |
| hair | 2.81 | 442 |
| hand.L | 14.42 | 445 |
| hand.R | 8.33 | 428 |
| head | 2.83 | 442 |
| joint.L | 21.98 | 446 |
| joint.R | 9.25 | 425 |
| knee folds | 0.00 | 428 |
| lap folds | 0.51 | 412 |
| lap returns | 0.00 | 409 |
| mouth | 2.67 | 442 |
| neck | 2.58 | 442 |
| nose | 2.72 | 442 |
| palm.L | 9.64 | 414 |
| palm.R | 11.29 | 413 |
| rest.L | 14.37 | 445 |
| rest.R | 7.95 | 428 |
| shoes.L | 0.00 | 409 |
| shoes.R | 0.00 | 409 |
| skin tone.ears | 2.55 | 442 |
| skin tone.ears.far | 2.82 | 442 |
| skin tone.hand.L | 14.42 | 445 |
| skin tone.hand.R | 8.33 | 428 |
| skin tone.head | 2.73 | 442 |
| skin tone.neck | 2.58 | 442 |
| sleeve.L | 12.95 | 445 |
| sleeve.R | 7.99 | 428 |
| strap | 4.95 | 442 |
| sweater | 4.39 | 442 |
| sweater collar | 4.58 | 442 |
| tread.L | 0.00 | 409 |
| tread.R | 0.00 | 409 |
| trouser waist | 0.83 | 442 |
| trousers.L | 0.00 | 409 |
| trousers.R | 0.00 | 409 |

### Eli · 09

| Part | Peak mm | End frame |
|---|---:|---:|
| bag | 0.00 | 457 |
| bag overlap | 0.00 | 457 |
| brows | 19.49 | 489 |
| coat body | 5.27 | 490 |
| coat folds | 5.82 | 490 |
| coat skirt.L | 2.82 | 490 |
| coat skirt.R | 5.27 | 490 |
| coat skirts | 0.51 | 484 |
| collar | 6.58 | 490 |
| cuff.L | 1.11 | 490 |
| cuff.R | 0.65 | 500 |
| ears | 138.42 | 490 |
| ears.far | 160.67 | 490 |
| eyes | 19.85 | 489 |
| face planes | 50.71 | 490 |
| hair | 24.57 | 489 |
| hand.L | 0.69 | 490 |
| hand.R | 0.52 | 499 |
| head | 55.19 | 490 |
| joint.L | 0.00 | 457 |
| joint.R | 0.00 | 457 |
| knee folds | 0.00 | 515 |
| lap folds | 0.52 | 495 |
| lap returns | 0.00 | 457 |
| mouth | 17.78 | 489 |
| neck | 17.94 | 488 |
| nose | 30.55 | 491 |
| palm.L | 0.69 | 490 |
| palm.R | 0.52 | 499 |
| rest.L | 0.00 | 457 |
| rest.R | 0.00 | 457 |
| shoes.L | 0.00 | 457 |
| shoes.R | 0.00 | 457 |
| skin tone.ears | 140.17 | 490 |
| skin tone.ears.far | 163.56 | 490 |
| skin tone.hand.L | 0.69 | 490 |
| skin tone.hand.R | 0.52 | 499 |
| skin tone.head | 17.59 | 490 |
| skin tone.neck | 17.94 | 488 |
| sleeve.L | 5.80 | 490 |
| sleeve.R | 5.14 | 490 |
| strap | 4.43 | 490 |
| strap return | 4.49 | 490 |
| sweater | 5.54 | 490 |
| sweater collar | 6.25 | 490 |
| tread.L | 0.00 | 457 |
| tread.R | 0.00 | 457 |
| trouser waist | 1.10 | 491 |
| trousers.L | 0.00 | 457 |
| trousers.R | 0.00 | 457 |

### Eli · 10

| Part | Peak mm | End frame |
|---|---:|---:|
| bag | 0.60 | 547 |
| bag overlap | 0.60 | 561 |
| brows | 6.45 | 595 |
| coat body | 2.70 | 538 |
| coat folds | 2.51 | 538 |
| coat skirt.L | 1.26 | 557 |
| coat skirt.R | 2.70 | 538 |
| coat skirts | 0.70 | 561 |
| collar | 2.84 | 538 |
| cuff.L | 5.48 | 563 |
| cuff.R | 115.92 | 565 |
| ears | 3.20 | 595 |
| eyes | 6.64 | 595 |
| face planes | 6.50 | 595 |
| grip.R | 104.77 | 566 |
| hair | 6.63 | 595 |
| hand.L | 5.21 | 563 |
| hand.R | 120.23 | 565 |
| head | 7.40 | 595 |
| joint.L | 0.99 | 561 |
| joint.R | 104.71 | 566 |
| knee folds | 0.68 | 561 |
| lap folds | 0.52 | 558 |
| lap returns | 1.19 | 561 |
| mouth | 7.35 | 595 |
| neck | 11.07 | 594 |
| nose | 7.41 | 595 |
| palm.L | 5.21 | 563 |
| palm.R | 24.89 | 563 |
| rest.L | 4.96 | 563 |
| rest.R | 109.29 | 565 |
| shoes.L | 1.12 | 541 |
| shoes.R | 1.17 | 541 |
| skin tone.ears | 3.86 | 595 |
| skin tone.hand.L | 5.21 | 563 |
| skin tone.hand.R | 120.23 | 565 |
| skin tone.head | 7.34 | 595 |
| skin tone.neck | 11.07 | 594 |
| sleeve.L | 4.37 | 563 |
| sleeve.R | 96.78 | 565 |
| strap | 3.27 | 538 |
| strap return | 3.32 | 538 |
| sweater | 2.58 | 538 |
| sweater collar | 2.69 | 538 |
| tread.L | 1.12 | 541 |
| tread.R | 1.14 | 541 |
| trouser waist | 0.99 | 559 |
| trousers.L | 1.86 | 557 |
| trousers.R | 1.68 | 548 |

### Eli · 11

| Part | Peak mm | End frame |
|---|---:|---:|
| bag | 0.61 | 641 |
| bag overlap | 0.41 | 643 |
| brows | 17.66 | 642 |
| coat body | 2.81 | 615 |
| coat folds | 2.61 | 615 |
| coat skirt.L | 1.30 | 615 |
| coat skirt.R | 2.81 | 615 |
| coat skirts | 1.01 | 643 |
| collar | 2.95 | 615 |
| cuff.L | 1.73 | 643 |
| cuff.R | 29.56 | 605 |
| ears | 9.21 | 642 |
| ears.far | 0.48 | 647 |
| eyes | 17.41 | 642 |
| face planes | 17.60 | 642 |
| grip.R | 38.57 | 604 |
| hair | 13.03 | 642 |
| hand.L | 1.72 | 643 |
| hand.R | 37.20 | 604 |
| head | 10.69 | 642 |
| joint.L | 1.59 | 643 |
| joint.R | 34.46 | 604 |
| knee folds | 1.02 | 643 |
| lap folds | 0.50 | 634 |
| lap returns | 2.01 | 643 |
| mouth | 12.15 | 642 |
| neck | 15.03 | 612 |
| nose | 27.89 | 642 |
| palm.L | 0.52 | 633 |
| palm.R | 6.37 | 604 |
| rest.L | 1.72 | 643 |
| rest.R | 30.13 | 605 |
| shoes.L | 2.89 | 643 |
| shoes.R | 2.16 | 643 |
| skin tone.ears | 9.28 | 642 |
| skin tone.ears.far | 0.70 | 647 |
| skin tone.hand.L | 1.72 | 643 |
| skin tone.hand.R | 37.20 | 604 |
| skin tone.head | 10.69 | 642 |
| skin tone.neck | 15.03 | 612 |
| sleeve.L | 3.41 | 615 |
| sleeve.R | 28.49 | 605 |
| strap | 2.99 | 615 |
| sweater | 2.66 | 615 |
| sweater collar | 2.80 | 615 |
| tread.L | 2.90 | 643 |
| tread.R | 2.15 | 643 |
| trouser waist | 1.51 | 643 |
| trousers.L | 2.20 | 643 |
| trousers.R | 1.58 | 643 |

### Eli · 12

| Part | Peak mm | End frame |
|---|---:|---:|
| bag | 0.49 | 689 |
| bag overlap | 0.01 | 649 |
| coat body | 1.79 | 653 |
| coat folds | 1.66 | 653 |
| coat skirts | 0.45 | 650 |
| collar | 1.89 | 653 |
| cuff.L | 0.83 | 653 |
| cuff.R | 0.68 | 673 |
| grip.R | 0.03 | 649 |
| hair | 0.77 | 653 |
| hand.L | 0.54 | 653 |
| hand.R | 0.46 | 663 |
| head | 0.78 | 653 |
| joint.L | 0.09 | 649 |
| joint.R | 0.03 | 649 |
| knee folds | 0.46 | 660 |
| lap folds | 0.50 | 690 |
| lap returns | 0.12 | 649 |
| neck | 0.76 | 653 |
| palm.L | 0.54 | 653 |
| palm.R | 0.47 | 653 |
| rest.L | 0.10 | 649 |
| rest.R | 0.27 | 663 |
| shoes.L | 0.54 | 706 |
| shoes.R | 0.54 | 711 |
| skin tone.hand.L | 0.54 | 653 |
| skin tone.hand.R | 0.46 | 663 |
| skin tone.head | 0.78 | 653 |
| skin tone.neck | 0.76 | 653 |
| sleeve.L | 2.30 | 653 |
| sleeve.R | 2.17 | 653 |
| strap | 2.15 | 653 |
| strap return | 2.18 | 653 |
| tread.L | 0.52 | 667 |
| tread.R | 0.52 | 698 |
| trousers.L | 0.51 | 709 |
| trousers.R | 0.49 | 662 |

### Stranger · 07

| Part | Peak mm | End frame |
|---|---:|---:|
| belt | 0.00 | 337 |
| brows | 0.00 | 337 |
| coat body | 0.00 | 337 |
| coat folds | 0.00 | 337 |
| coat skirts | 0.00 | 337 |
| collar | 0.00 | 337 |
| cuff.L | 0.00 | 405 |
| cuff.R | 0.00 | 406 |
| ears | 0.00 | 337 |
| eyes | 0.00 | 337 |
| hair | 0.00 | 337 |
| hand.L | 0.50 | 402 |
| hand.R | 0.50 | 404 |
| head | 0.00 | 337 |
| joint.L | 0.00 | 405 |
| joint.R | 0.00 | 406 |
| mouth | 0.00 | 337 |
| neck | 0.00 | 337 |
| nose | 0.00 | 337 |
| palm.L | 0.50 | 406 |
| palm.R | 0.50 | 407 |
| shoes.L | 0.00 | 337 |
| shoes.R | 0.00 | 337 |
| sleeve.L | 0.00 | 405 |
| sleeve.R | 0.00 | 406 |
| tread.L | 0.00 | 337 |
| tread.R | 0.00 | 337 |
| trousers.L | 0.00 | 337 |
| trousers.R | 0.00 | 337 |

### Stranger · 08

| Part | Peak mm | End frame |
|---|---:|---:|
| belt | 4.02 | 409 |
| brows | 10.62 | 409 |
| coat body | 8.07 | 409 |
| coat folds | 36.18 | 426 |
| coat skirts | 32.08 | 426 |
| collar | 18.21 | 449 |
| cuff.L | 51.20 | 428 |
| cuff.R | 45.95 | 418 |
| ears | 10.42 | 409 |
| ears.far | 4.56 | 454 |
| eyes | 10.62 | 409 |
| grip.L | 34.83 | 454 |
| hair | 18.39 | 455 |
| hand.L | 63.77 | 428 |
| hand.R | 56.08 | 418 |
| head | 10.43 | 409 |
| joint.L | 52.98 | 428 |
| joint.R | 47.58 | 418 |
| mouth | 10.60 | 409 |
| neck | 10.28 | 409 |
| nose | 16.42 | 455 |
| palm.L | 27.87 | 449 |
| palm.R | 14.01 | 417 |
| shoes.L | 126.23 | 419 |
| shoes.R | 142.19 | 429 |
| sleeve.L | 50.79 | 429 |
| sleeve.R | 46.08 | 418 |
| tread.L | 126.29 | 419 |
| tread.R | 142.15 | 429 |
| trousers.L | 100.69 | 419 |
| trousers.R | 136.90 | 426 |

### Stranger · 09

| Part | Peak mm | End frame |
|---|---:|---:|
| belt | 34.73 | 489 |
| brows | 31.82 | 496 |
| coat body | 64.84 | 489 |
| coat folds | 61.40 | 489 |
| coat skirts | 25.27 | 479 |
| collar | 71.92 | 489 |
| cuff.L | 27.78 | 492 |
| cuff.R | 103.02 | 489 |
| ears | 25.32 | 496 |
| ears.far | 9.88 | 514 |
| eyes | 27.03 | 496 |
| grip.L | 23.01 | 492 |
| hair | 78.26 | 489 |
| hand.L | 25.63 | 492 |
| hand.R | 107.87 | 489 |
| head | 79.18 | 489 |
| joint.L | 22.94 | 492 |
| joint.R | 103.77 | 489 |
| knee folds | 11.65 | 509 |
| lap folds | 5.02 | 509 |
| lap returns | 22.28 | 504 |
| mouth | 12.55 | 457 |
| neck | 72.87 | 489 |
| nose | 29.15 | 457 |
| palm.L | 10.45 | 496 |
| palm.R | 14.12 | 486 |
| rest.L | 30.20 | 521 |
| rest.R | 30.16 | 521 |
| shoes.L | 69.43 | 482 |
| shoes.R | 105.12 | 495 |
| sleeve.L | 40.43 | 489 |
| sleeve.R | 102.54 | 489 |
| tread.L | 76.56 | 501 |
| tread.R | 105.24 | 495 |
| trousers.L | 84.22 | 479 |
| trousers.R | 100.90 | 495 |

### Stranger · 10

| Part | Peak mm | End frame |
|---|---:|---:|
| belt | 0.50 | 546 |
| brows | 9.00 | 534 |
| coat body | 0.53 | 551 |
| coat folds | 0.51 | 557 |
| coat skirts | 0.47 | 554 |
| collar | 0.57 | 555 |
| cuff.L | 121.77 | 588 |
| cuff.R | 0.87 | 561 |
| ears | 5.38 | 534 |
| ears.far | 4.40 | 530 |
| eyes | 9.49 | 534 |
| grip.L | 115.55 | 587 |
| hair | 20.62 | 531 |
| hand.L | 128.77 | 588 |
| hand.R | 1.01 | 561 |
| head | 6.13 | 534 |
| joint.L | 115.61 | 587 |
| joint.R | 0.88 | 561 |
| knee folds | 0.50 | 544 |
| lap folds | 0.49 | 549 |
| lap returns | 0.98 | 561 |
| mouth | 7.76 | 533 |
| neck | 1.90 | 533 |
| nose | 20.86 | 530 |
| palm.L | 33.58 | 589 |
| palm.R | 0.50 | 541 |
| rest.L | 117.89 | 588 |
| rest.R | 0.98 | 561 |
| shoes.L | 0.98 | 541 |
| shoes.R | 1.20 | 542 |
| sleeve.L | 105.94 | 589 |
| sleeve.R | 0.89 | 561 |
| tread.L | 0.97 | 541 |
| tread.R | 1.15 | 542 |
| trousers.L | 0.66 | 541 |
| trousers.R | 0.82 | 544 |

### Stranger · 11

| Part | Peak mm | End frame |
|---|---:|---:|
| belt | 0.49 | 626 |
| brows | 0.44 | 638 |
| coat body | 0.10 | 643 |
| coat folds | 0.54 | 641 |
| coat skirts | 0.51 | 638 |
| collar | 0.49 | 643 |
| cuff.L | 0.63 | 643 |
| cuff.R | 0.57 | 643 |
| ears | 0.35 | 638 |
| ears.far | 0.12 | 632 |
| eyes | 0.12 | 643 |
| hair | 0.49 | 639 |
| hand.L | 0.64 | 643 |
| hand.R | 0.65 | 638 |
| head | 0.40 | 634 |
| joint.L | 0.63 | 643 |
| joint.R | 0.51 | 643 |
| knee folds | 0.50 | 641 |
| lap folds | 0.49 | 629 |
| lap returns | 0.88 | 643 |
| mouth | 0.47 | 626 |
| neck | 0.49 | 627 |
| nose | 0.41 | 637 |
| palm.L | 0.50 | 644 |
| palm.R | 0.50 | 632 |
| rest.L | 0.61 | 643 |
| rest.R | 0.50 | 643 |
| shoes.L | 1.61 | 643 |
| shoes.R | 1.35 | 643 |
| sleeve.L | 0.61 | 643 |
| sleeve.R | 0.55 | 643 |
| tread.L | 1.61 | 643 |
| tread.R | 1.35 | 643 |
| trousers.L | 1.18 | 643 |
| trousers.R | 0.98 | 643 |

### Stranger · 12

| Part | Peak mm | End frame |
|---|---:|---:|
| belt | 0.41 | 687 |
| brows | 0.73 | 664 |
| coat body | 0.49 | 650 |
| coat folds | 0.50 | 706 |
| coat skirts | 0.49 | 663 |
| collar | 0.46 | 684 |
| cuff.L | 0.10 | 649 |
| cuff.R | 0.10 | 649 |
| ears | 7.49 | 666 |
| eyes | 0.78 | 664 |
| hair | 13.63 | 667 |
| hand.L | 0.50 | 649 |
| hand.R | 0.50 | 720 |
| head | 19.41 | 669 |
| joint.L | 0.08 | 649 |
| joint.R | 0.08 | 649 |
| knee folds | 0.50 | 668 |
| lap folds | 0.49 | 676 |
| lap returns | 0.12 | 649 |
| neck | 2.15 | 667 |
| palm.L | 0.49 | 649 |
| palm.R | 0.50 | 720 |
| rest.L | 0.12 | 649 |
| rest.R | 0.10 | 649 |
| shoes.L | 0.54 | 677 |
| shoes.R | 0.52 | 698 |
| sleeve.L | 0.48 | 658 |
| sleeve.R | 0.09 | 649 |
| tread.L | 0.52 | 676 |
| tread.R | 0.51 | 653 |
| trousers.L | 0.48 | 701 |
| trousers.R | 0.46 | 663 |
