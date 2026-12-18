# Foundation test: original score and sound design for this episode, written against pbs.library.sound.
# design() is called by the mix stage with the episode's cues; voice, ducking and loudness are handled there.

def design(S, cues, sched):
    T, SR, mus, sfx = S.T, S.SR, S.mus, S.sfx
    tt, add, noise, lp_fast, mid = S.tt, S.add, S.noise, S.lp_fast, S.mid
    pad, whoosh, boom, click, chime, thud, shimmer = S.pad, S.whoosh, S.boom, S.click, S.chime, S.thud, S.shimmer
    np = __import__('numpy')
    # ---------------- score ----------------
    book = [(50, [62, 65, 69]), (46, [62, 65, 70]), (43, [62, 67, 70]), (45, [61, 64, 69])]   # Dm Bb Gm A
    t0 = 0.0
    for k in range(4):
        root, tri = book[k]; pad([mid(n) for n in tri] + [mid(root)], t0 + k * 3.7, 4.4, 0.05)
    # pulse that drives the first half (8ths), quiet
    for i in range(int(14.6 / 0.25)):
        at = 0.2 + i * 0.25; root = book[min(3, int(at / 3.7))][0]
        n = int(0.18 * SR); t = tt(n); x = np.sin(2 * np.pi * mid(root - 12) * t) * np.exp(-t * 14)
        add(mus, x, at, 0.18 if i % 2 == 0 else 0.1)
    # warm book section, then a darker show section (phrygian Eb over D)
    pad([mid(n) for n in (62, 66, 69, 50)], 14.6, 3.9, 0.05)
    show = [(38, [62, 65, 69]), (39, [63, 67, 70]), (38, [62, 65, 69]), (39, [63, 67, 70])]
    for k in range(4):
        root, tri = show[k]; pad([mid(n) for n in tri] + [mid(root + 12)], 18.3 + k * 2.2, 2.8, 0.055)
    for i in range(int((T - 18.3) / 0.5)):
        at = 18.3 + i * 0.5; n = int(0.4 * SR); t = tt(n)
        add(mus, np.sin(2 * np.pi * mid(26) * t * (1 - t * 0.3)) * np.exp(-t * 6), at, 0.35)
    pad([mid(n) for n in (50, 57, 62, 65, 69)], T - 1.7, 2.4, 0.07)

    # ---------------- sound effects ----------------
    st = {l['id']: l['start'] for l in sched}
    for cut in (2.2, 4.0, 7.2, 12.3, 20.6): whoosh(cut - 0.25, 0.45, 0.12)
    click(0.75, 0.05); chime(0.85, 0.05, 880)                         # window lights
    shimmer(2.2 + 0.75)                                                # projection starts
    thud(4.0 + 1.2, 0.3); whoosh(4.0 + 1.15, 0.9, 0.2, up=False)      # Trantor cracks
    for i in range(14): click(4.0 + 1.85 + i * 0.045, 0.05, 1800)     # 300 counter
    for i in range(26): click(7.2 + 0.15 + (i / 26) ** 0.6 * 1.3, 0.05, 2000)   # 30,000 counter
    boom(7.2 + 0.3, 0.35, 40)                                          # darkness spreads
    # ship: rumble rising in pitch, lift-off thump
    n = int(2.4 * SR); t = tt(n); x = lp_fast(noise(n), 30) * (0.4 + 0.6 * np.clip(t / 0.6, 0, 1)) * np.clip((2.4 - t) / 0.8, 0, 1)
    add(sfx, x + 0.4 * np.sin(2 * np.pi * (50 + 40 * t) * t) * np.clip(t / 0.4, 0, 1) * np.clip((2.4 - t) / 0.8, 0, 1), 10.0, 0.4)
    thud(10.35, 0.35)
    for i in range(6): click(12.3 + 0.1 + i * 0.33, 0.04, 900)          # footsteps on dust
    thud(12.3 + 1.6, 0.3); thud(12.3 + 1.82, 0.28)                    # crates set down
    for i in range(14): click(12.3 + 1.45 + i * 0.05, 0.04, 2000)
    chime(12.3 + 1.75, 0.16, 1046)                                     # beacon
    whoosh(14.72 - 0.1, 0.35, 0.18)                                    # page turn
    thud(14.72 + 2.0, 0.18)                                            # verdict gesture
    boom(18.32, 0.55, 44); whoosh(18.2, 0.4, 0.18)                     # THE SHOW
    for c in cues['names']: thud(c, 0.3); click(c, 0.08, 400)          # spotlights
    chime(cues['face'] + 0.1, 0.06, 660)
    boom(T - 1.6, 0.6, 36); chime(T - 1.55, 0.12, 587)                 # title

