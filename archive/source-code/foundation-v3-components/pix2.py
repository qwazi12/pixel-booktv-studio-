# Pixel engine v3 methods, each taken from a studied source:
#  - hue-shifted colour ramps (Slynyrd Pixelblog 1: hue moves with brightness, saturation peaks mid-ramp)
#  - form shading from per-part volumes + one light (Brandon James Greer / Slynyrd: shade form, not edges; avoid pillow shading)
#  - selective outlines (Lospec "Pixel art outlines part 2": darker on the shadow side, lighter on the lit side, interior lines one step darker)
#  - cluster clean-up (no orphan pixels / noise) and dithering only on large surfaces (Pixel Parmesan: AA and dithering sparingly)
#  - RotSprite rotation (scale2x x3 -> rotate -> mode downsample) so authored parts keep clean pixels when they turn
import colorsys, math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

BAYER4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) / 16.0 + 1 / 32

def hexc(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def _hue_toward(h, target, amt):
    d = ((target - h + 0.5) % 1.0) - 0.5
    step = math.copysign(min(abs(d), amt), d)
    return (h + step) % 1.0

def ramp(base, n=6, hue_step=9, warm=55, cool=250, sat_mid_boost=0.08, v_lo=0.18, v_hi=0.97):
    """Hue-shifted ramp, darkest first. Shadows drift toward cool (blue-violet), highlights toward warm (yellow)."""
    r, g, b = [c / 255 for c in (hexc(base) if isinstance(base, str) else base)]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    mid = (n - 1) * (v - v_lo) / max(1e-6, (v_hi - v_lo)); mid = min(n - 1.5, max(0.5, mid))
    out = []
    for i in range(n):
        k = i - mid
        hh = _hue_toward(h, (warm if k > 0 else cool) / 360, abs(k) * hue_step / 360)
        # brightness: steps get smaller toward the top
        t = i / (n - 1)
        vv = v_lo + (v_hi - v_lo) * (1 - (1 - t) ** 1.35)
        ss = s * (1 + sat_mid_boost - 0.22 * (abs(k) / max(1, n / 2)) ** 1.4) * (1.08 if k < 0 else 0.92)
        ss = min(0.95, max(0.05, ss))
        rr, gg, bb = colorsys.hsv_to_rgb(hh, ss, vv)
        out.append((int(rr * 255), int(gg * 255), int(bb * 255)))
    return out

# ---------------------------------------------------------------- drawing with part ids
class Canvas:
    """Material map + part map. Every shape gets its own part id (own volume), unless one is given."""
    def __init__(self, w, h, ss=1):
        self.w, self.h, self.ss = w, h, ss
        self.mat = Image.new('L', (w * ss, h * ss), 0); self.part = Image.new('L', (w * ss, h * ss), 0)
        self.dm, self.dp = ImageDraw.Draw(self.mat), ImageDraw.Draw(self.part)
        self.shape = {}; self.next = 1; self.full = {}
    def _p(self, part, shape):
        if part is None: part = self.next; self.next += 1
        self.shape[part] = shape
        if part not in self.full: self.full[part] = Image.new('1', self.mat.size, 0)
        self._fd = ImageDraw.Draw(self.full[part]); return part
    def _s(self, pts): return [(x * self.ss, y * self.ss) for x, y in pts]
    def poly(self, pts, m, part=None, shape='dome'):
        p = self._p(part, shape); P = self._s(pts); self.dm.polygon(P, fill=m); self.dp.polygon(P, fill=p); self._fd.polygon(P, fill=1); return p
    def ell(self, cx, cy, rx, ry, m, part=None, shape='dome'):
        p = self._p(part, shape); b = (self.ss * (cx - rx), self.ss * (cy - ry), self.ss * (cx + rx), self.ss * (cy + ry))
        self.dm.ellipse(b, fill=m); self.dp.ellipse(b, fill=p); self._fd.ellipse(b, fill=1); return p
    def rect(self, x0, y0, x1, y1, m, part=None, shape='flat'):
        p = self._p(part, shape); b = (self.ss * x0, self.ss * y0, self.ss * x1 + self.ss - 1, self.ss * y1 + self.ss - 1)
        self.dm.rectangle(b, fill=m); self.dp.rectangle(b, fill=p); self._fd.rectangle(b, fill=1); return p
    def capsule(self, p0, p1, w, m, part=None, shape='cyl'):
        p = self._p(part, shape)
        x0, y0 = p0; x1, y1 = p1; dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L * w / 2, dx / L * w / 2
        P = self._s([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)])
        self.dm.polygon(P, fill=m); self.dp.polygon(P, fill=p); self._fd.polygon(P, fill=1)
        r = w / 2
        for (cx, cy) in ((x0, y0), (x1, y1)):
            b = (self.ss * (cx - r), self.ss * (cy - r), self.ss * (cx + r), self.ss * (cy + r))
            self.dm.ellipse(b, fill=m); self.dp.ellipse(b, fill=p); self._fd.ellipse(b, fill=1)
        return p
    def px(self, x, y, m, part=0):
        for yy in range(self.ss):
            for xx in range(self.ss):
                self.mat.putpixel((int(x * self.ss) + xx, int(y * self.ss) + yy), m)
                if part: self.part.putpixel((int(x * self.ss) + xx, int(y * self.ss) + yy), part)
    def maps(self):
        m, p = np.array(self.mat), np.array(self.part)
        if self.ss > 1:  # supersampled shapes -> pixel grid by majority vote (cleaner silhouettes than drawing at 1x)
            m = block_mode(m, self.ss); p = block_mode(p, self.ss)
        return m, p

    def full_masks(self):
        out = {}
        for k, im in self.full.items():
            a = np.array(im, np.uint8)
            if self.ss > 1:
                H, W = a.shape[0] // self.ss, a.shape[1] // self.ss
                a = a[:H * self.ss, :W * self.ss].reshape(H, self.ss, W, self.ss).mean((1, 3)) >= 0.5
            out[k] = a.astype(bool)
        return out

def block_mode(a, s):
    h, w = a.shape[0] // s, a.shape[1] // s
    b = a[:h * s, :w * s].reshape(h, s, w, s).transpose(0, 2, 1, 3).reshape(h, w, s * s)
    vals = np.unique(b)  # mode per block; ties go to filled pixels
    counts = np.stack([(b == v).sum(-1) - (0.5 if v == 0 else 0) for v in vals], -1)
    return vals[np.argmax(counts, -1)].astype(a.dtype)

# ---------------------------------------------------------------- form shading
def heights(part_map, shapes, full=None):
    h = np.zeros(part_map.shape, np.float32)
    for pid in np.unique(part_map):
        if pid == 0: continue
        m = part_map == pid
        src = full[int(pid)] if (full is not None and int(pid) in full) else m
        d = ndi.distance_transform_edt(np.pad(src, 1)).astype(np.float32)[1:-1, 1:-1]
        dm = d.max() or 1
        kind = shapes.get(int(pid), 'dome')
        if kind == 'flat': hh = np.minimum(d, 1.5) / 1.5 * 0.6
        elif kind == 'cyl': hh = np.sqrt(np.clip(1 - (1 - d / dm) ** 2, 0, 1)) * dm * 0.9
        else: hh = np.sqrt(np.clip(1 - (1 - d / dm) ** 2, 0, 1)) * dm * 1.15
        h[m] = hh[m]
    return h

def shade(mat, part, shapes, ramps, light=(-0.55, -0.65, 0.52), ambient=0.30, dither_min_area=140, spec=True,
          outline='selout', outline_dark=(22, 16, 30), interior_lines=True, point=None, full=None, wrap=0.45, small_part=60):
    """mat/part: uint8 maps. ramps: {mat_id: [darkest..lightest]} (len >= 3). Returns RGBA."""
    H, W = mat.shape
    h = heights(part, shapes, full)
    hs = ndi.gaussian_filter(h, 0.8)
    gy, gx = np.gradient(hs)
    nz = np.ones_like(hs) * 1.0
    nrm = np.sqrt(gx ** 2 + gy ** 2 + nz ** 2)
    nx, ny, nz = -gx / nrm, -gy / nrm, nz / nrm
    L = np.array(light, np.float32); L /= np.linalg.norm(L)
    if point is not None:  # point light in pixel coords (x, y, z)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        lx, ly, lz = point[0] - xx, point[1] - yy, point[2] - hs * 2
        ln = np.sqrt(lx ** 2 + ly ** 2 + lz ** 2) + 1e-6
        diff = np.clip(nx * lx / ln + ny * ly / ln + nz * lz / ln, 0, 1)
        att = np.clip(1 - ln / point[3], 0, 1) if len(point) > 3 else 1
        diff = diff * att
    else:
        dot = nx * L[0] + ny * L[1] + nz * L[2]
        diff = np.clip((dot + wrap) / (1 + wrap), 0, 1) ** 1.2
    inten = ambient + (1 - ambient) * diff
    th = np.tile(BAYER4, (H // 4 + 1, W // 4 + 1))[:H, :W]
    out = np.zeros((H, W, 4), np.uint8)
    lvl = np.zeros((H, W), np.int32)
    for pid in np.unique(part):
        if pid == 0: continue
        m = part == pid
        mid = np.bincount(mat[m].ravel()).argmax()
        rp = ramps[int(mid)]; n = len(rp) - (1 if spec else 0)
        x = inten[m] * (n - 0.001)
        if m.sum() < small_part:   # thin or small part: snap to 3 tones (shadow, base, light)
            x = 1 + np.clip(np.floor((inten[m] - 0.35) / 0.25), 0, 2) * (n - 2) / 2
        if m.sum() >= dither_min_area: x = x + (th[m] - 0.5) * 0.55     # soft dithered band edges on big forms only
        lv = np.clip(np.floor(x), 0, n - 1).astype(np.int32)
        lvl[m] = lv
    # orphan clean-up: a pixel unlike all 4 neighbours (same part) takes the neighbours' level
    for _ in range(2):
        pad = np.pad(lvl, 1, mode='edge'); pp = np.pad(part, 1)
        nb = [pad[:-2, 1:-1], pad[2:, 1:-1], pad[1:-1, :-2], pad[1:-1, 2:]]
        same = [pp[:-2, 1:-1] == part, pp[2:, 1:-1] == part, pp[1:-1, :-2] == part, pp[1:-1, 2:] == part]
        cnt = sum(((n_ == lvl) & s_) for n_, s_ in zip(nb, same))
        lonely = (part > 0) & (cnt == 0)
        if not lonely.any(): break
        stack = np.stack([np.where(s_, n_, -1) for n_, s_ in zip(nb, same)], -1)
        rep = np.array([np.bincount(r[r >= 0]).argmax() if (r >= 0).any() else 0 for r in stack[lonely]])
        lvl[lonely] = rep
    for pid in np.unique(part):
        if pid == 0: continue
        m = part == pid; mid = int(np.bincount(mat[m].ravel()).argmax()); rp = np.array(ramps[mid], np.uint8)
        out[m, :3] = rp[lvl[m]]; out[m, 3] = 255
        if spec and len(rp) > 3:
            sp = m & (inten > 0.93) & (hs > np.percentile(hs[m], 70))
            out[sp, :3] = rp[-1]
    solid = part > 0
    # interior lines: where a part sits on top of another, darken the pixel of the part underneath (one step darker)
    if interior_lines:
        for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            nb = np.roll(np.roll(part, dy, 0), dx, 1)
            edge = solid & (nb > 0) & (nb != part) & (nb > part)   # neighbour drawn later = in front
            for y, x in zip(*np.nonzero(edge)):
                mid = int(mat[y, x]); rp = ramps[mid]
                out[y, x, :3] = rp[max(0, min(lvl[y, x], len(rp) - 1) - 2)]
    if outline:
        pad = np.pad(solid, 1)
        ring = ~solid & (pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:])
        if outline == 'black':
            out[ring, :3] = outline_dark; out[ring, 3] = 255
        else:
            Ln = np.array(light[:2], np.float32)
            for y, x in zip(*np.nonzero(ring)):
                best = None
                for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < H and 0 <= xx < W and solid[yy, xx]: best = (yy, xx, -dx, -dy); break
                if best is None: continue
                yy, xx, ox, oy = best; mid = int(mat[yy, xx]); rp = ramps[mid]
                lit = (ox * Ln[0] + oy * Ln[1]) > 0.1
                c = rp[1] if lit else outline_dark
                out[y, x, :3] = c; out[y, x, 3] = 255
    return out

# ---------------------------------------------------------------- RotSprite
def scale2x(a):
    H, W = a.shape
    P = np.pad(a, 1, mode='edge')
    A, B, C, D = P[:-2, 1:-1], P[1:-1, 2:], P[1:-1, :-2], P[2:, 1:-1]   # up, right, left, down
    E = a
    out = np.zeros((H * 2, W * 2), a.dtype)
    e0 = np.where((C == A) & (C != D) & (A != B), A, E)
    e1 = np.where((A == B) & (A != C) & (B != D), B, E)
    e2 = np.where((D == C) & (D != B) & (C != A), C, E)
    e3 = np.where((B == D) & (B != A) & (D != C), D, E)
    out[0::2, 0::2], out[0::2, 1::2], out[1::2, 0::2], out[1::2, 1::2] = e0, e1, e2, e3
    return out

def rotsprite(idx, angle):
    """idx: uint8 index image (0 = transparent). Returns rotated index image at the same scale."""
    a = idx
    for _ in range(3): a = scale2x(a)
    im = Image.fromarray(a).rotate(angle, resample=Image.NEAREST, expand=True)
    b = np.array(im)
    H, W = b.shape[0] // 8 * 8, b.shape[1] // 8 * 8
    blk = b[:H, :W].reshape(H // 8, 8, W // 8, 8).transpose(0, 2, 1, 3).reshape(H // 8, W // 8, 64)
    centre = blk[..., 27]   # RotSprite samples near the block centre
    return centre

def naive_rot(idx, angle):
    return np.array(Image.fromarray(idx).rotate(angle, resample=Image.NEAREST, expand=True))


def cleanup(rgba, protect=None, passes=2):
    """Automated version of the 'zoom in and fix stray pixels' step from PixelLab's tutorials:
    a solid pixel whose colour matches none of its 4 neighbours takes the most common neighbour colour.
    protect: bool mask of deliberate single pixels (eyes, sparkles) that must stay."""
    a = np.asarray(rgba).copy()
    H, W = a.shape[:2]
    for _ in range(passes):
        solid = a[..., 3] > 0
        key = ((a[..., 0].astype(np.int64) << 16) | (a[..., 1].astype(np.int64) << 8) | a[..., 2])
        key = np.where(solid, key, -1)
        P = np.pad(key, 1, constant_values=-1)
        nbs = np.stack([P[:-2, 1:-1], P[2:, 1:-1], P[1:-1, :-2], P[1:-1, 2:]], -1)
        lone = solid & np.all(nbs != key[..., None], -1)
        if protect is not None: lone &= ~protect
        ys, xs = np.nonzero(lone)
        if not len(ys): break
        for y, x in zip(ys, xs):
            vals = [v for v in nbs[y, x] if v >= 0]
            if not vals: continue
            u, c = np.unique(vals, return_counts=True)
            if c.max() < 2: continue          # no clear majority: leave it
            v = int(u[np.argmax(c)]); a[y, x, :3] = ((v >> 16) & 255, (v >> 8) & 255, v & 255)
    return a
