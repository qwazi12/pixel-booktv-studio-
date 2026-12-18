# Value contrast: the measurements behind rules 23-25 in docs/RULES.md.
import numpy as np

def lstar(rgb):
    """CIE L* (0 black .. 100 white) for an (..., 3) uint8 array or one colour."""
    v = np.asarray(rgb, np.float32) / 255.0
    v = np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)
    Y = v[..., 0] * 0.2126 + v[..., 1] * 0.7152 + v[..., 2] * 0.0722
    return np.where(Y > 0.008856, 116 * np.cbrt(Y) - 16, 903.3 * Y)

def ramp_mid(r):
    """The step a material shows most: its middle step."""
    return float(lstar(r[len(r) // 2]))

def hue_family(rgb):
    import colorsys
    h, s, v = colorsys.rgb_to_hsv(*(c / 255 for c in rgb))
    return 'neutral' if s < 0.25 else int(((h * 360 + 15) % 360) // 30)

MIN_PART_GAP = 15.0      # L* between a character's skin, clothes and hair (middle steps)
MIN_FIGURE_GAP = 18.0    # L* between a figure and what is behind it (median over the figure)

def figure_vs_background(with_chars, without_chars):
    """Two renders of one frame, with and without the characters. Returns (gap, figure pixel count)."""
    a = np.asarray(with_chars, np.int16); b = np.asarray(without_chars, np.int16)
    m = np.abs(a - b).sum(-1) > 24
    if m.sum() < 200: return None, int(m.sum())
    la, lb = lstar(a[m].astype(np.uint8)), lstar(b[m].astype(np.uint8))
    return float(abs(np.median(la) - np.median(lb))), int(m.sum())

def figure_coverage(with_chars, without_chars, gap=MIN_FIGURE_GAP):
    """Share of figure pixels that differ from the pixel behind them by at least `gap` L*."""
    a = np.asarray(with_chars, np.int16); b = np.asarray(without_chars, np.int16)
    m = np.abs(a - b).sum(-1) > 24
    if m.sum() < 200: return None
    la, lb = lstar(a[m].astype(np.uint8)), lstar(b[m].astype(np.uint8))
    return float((np.abs(la - lb) >= gap).mean())
