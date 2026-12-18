"""Contact-relative pose tracks. Units are delivery frames and native pixels."""
from math import floor


def track(frame, *keys):
    """Ease between extremal poses. Repeat a value to author an exact hold."""
    if not keys or any(a[0] >= b[0] for a, b in zip(keys, keys[1:])):
        raise ValueError('expected strictly increasing pose times')
    if frame <= keys[0][0]:
        return keys[0][1]
    for (start, a), (end, b) in zip(keys, keys[1:]):
        if frame < end:
            u = (frame-start)/(end-start)
            return a + (b-a)*u*u*(3-2*u)
    return keys[-1][1]


def exposure(delta, hz, fps=30):
    """Start of the current drawing in delivery-frame units, anchored at zero."""
    if not 0 < hz <= fps:
        raise ValueError('invalid exposure rate')
    return floor(delta*hz/fps)*fps/hz


def blink(frame, *starts):
    """Fast close, full shut, softer recovery. Return proportion closed."""
    return max((track(frame-start, (0,0), (2,1), (4,1), (8,0))
                for start in starts), default=0)


def drawing_time(delta, plan):
    """Contact-relative exposure overrides, with a fixed start for each interval."""
    last=None
    result=exposure(delta,plan['drawing_hz'])
    for start,end,hz in plan.get('drawing_intervals',()):
        if not start<end or (last is not None and start<last) or not 0<hz<=30:
            raise ValueError('expected ordered, non-overlapping exposure intervals')
        if start<=delta<end:
            result=start+exposure(delta-start,hz)
        last=end
    return result
