# Motion core shared by every character and show: springs (overshoot and settle), two-bone IK (planted feet,
# reaching hands) and a rope (verlet chain) for capes, hair and cloth. All functions are pure functions of time,
# so frames can be rendered in any order by the worker pool.
import math

def spring(x, freq=1.3, damping=0.5):
    """Step response of a damped spring, 0 at x=0 rising to 1 with overshoot and settle. x in 'move lengths'."""
    if x <= 0: return 0.0
    w = 2 * math.pi * freq; z = damping; wd = w * math.sqrt(1 - z * z)
    return 1 - math.exp(-z * w * x) * (math.cos(wd * x) + z * w / wd * math.sin(wd * x))

def gesture_curve(k, wind=0.16, wind_part=0.18):
    """Gesture timing: a small wind-up the other way, then a spring into the pose (overshoot, settle).
    k: 0..1 over the gesture's nominal length; values past 1 keep settling."""
    if k <= 0: return 0.0
    if k < wind_part: return -wind * math.sin(k / wind_part * math.pi / 2)
    return -wind + (1 + wind) * spring((k - wind_part) / (1 - wind_part) * 0.9)

def ik2(root, target, l1, l2, bend=1):
    """Two-bone IK in the figure's own plane. root, target: (x, y) with y down. Returns (a1, a2) in degrees from
    straight down (positive = forward, toward +x) for the upper and lower bone, and whether the target was reached.
    bend: +1 bends the middle joint forward (knee), -1 backward (elbow on a forward reach)."""
    dx, dy = target[0] - root[0], target[1] - root[1]
    d = max(1e-6, math.hypot(dx, dy)); reach = d <= l1 + l2
    d = min(d, l1 + l2 - 1e-6); d = max(d, abs(l1 - l2) + 1e-6)
    base = math.atan2(dx, dy)                                   # angle from straight down
    c = (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d); c = max(-1.0, min(1.0, c))
    a1 = base + bend * math.acos(c)
    jx, jy = root[0] + math.sin(a1) * l1, root[1] + math.cos(a1) * l1
    a2 = math.atan2(target[0] - jx, target[1] - jy)
    return math.degrees(a1), math.degrees(a2), reach

def rope(anchor, t, n=6, seg=4.0, gravity=60.0, drag=0.9, dt=1 / 60, wind=None):
    """Verlet chain hanging from anchor(t) -> (x, y). Simulated from t=0 to t every call, so it is a pure function
    of t (deterministic for parallel rendering). Returns the n+1 points at time t."""
    x0, y0 = anchor(0.0)
    pts = [(x0, y0 + i * seg) for i in range(n + 1)]; prev = list(pts)
    steps = int(t / dt)
    for s in range(steps + 1):
        tt = s * dt; ax, ay = anchor(tt)
        new = [(ax, ay)]
        for i in range(1, n + 1):
            x, y = pts[i]; px, py = prev[i]
            wx = wind(tt, i) if wind else 0.0
            new.append((x + (x - px) * drag + wx * dt * dt, y + (y - py) * drag + gravity * dt * dt))
        for _ in range(3):                                       # keep segment lengths
            for i in range(1, n + 1):
                (x1, y1), (x2, y2) = new[i - 1], new[i]
                dx, dy = x2 - x1, y2 - y1; d = max(1e-6, math.hypot(dx, dy)); k = (d - seg) / d
                if i == 1: new[i] = (x2 - dx * k, y2 - dy * k)
                else:
                    new[i - 1] = (x1 + dx * k * 0.5, y1 + dy * k * 0.5); new[i] = (x2 - dx * k * 0.5, y2 - dy * k * 0.5)
            new[0] = (ax, ay)
        prev, pts = pts, new
    return pts
