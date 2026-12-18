"""Shared integer event clock. Every dependent pose is sampled relative to its anchor."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Action:
    contact: int
    lead: int
    settle: int
    fps: int = 30

    def __post_init__(self):
        if any(type(v) is not int for v in vars(self).values()):
            raise ValueError("integer frame clock required")
        if min(self.lead, self.settle, self.fps) <= 0 or self.contact < self.lead:
            raise ValueError("invalid action window")

    def tick(self, frame, rate):
        if not 1 <= rate <= self.fps:
            raise ValueError("invalid drawing cadence")
        delta = frame - self.contact
        return (delta * rate // self.fps) / rate

    def sample(self, rate=48000):
        return round(self.contact * rate / self.fps)

    def state(self, frame):
        delta = frame - self.contact
        if delta < -self.lead: return "rest"
        if delta < 0: return "anticipate"
        if delta == 0: return "contact"
        if delta < self.settle: return "hold"
        return "settled"
