"""Miniature circuit breakers B, C, D. The limits of EN 60898-1 are quoted from memory, to be compared with it."""
from __future__ import annotations

import math
from dataclasses import dataclass

BAND = {"B": (3, 5), "C": (5, 10), "D": (10, 20)}


@dataclass(frozen=True)
class Breaker:
    curve: str
    rated: float

    @classmethod
    def parse(cls, name: str) -> Breaker:
        return cls(name[0].upper(), float(name[1:]))

    @property
    def sure(self) -> float:
        """From this current on every breaker of the type opens at once."""
        return BAND[self.curve][1] * self.rated

    @property
    def possible(self) -> float:
        """Below this current no breaker of the type opens at once."""
        return BAND[self.curve][0] * self.rated

    def slowest(self, current: float) -> float:
        """Longest time in seconds that the standard allows.

        Above `sure` 0.1 s. Below it only the bimetal works: a body with one time constant, adjusted
        so that 2.55 times the rated current takes 60 s, and that 1.45 times is the limit.
        """
        if current >= self.sure:
            return 0.1
        m = current / self.rated
        if m <= 1.45:
            return math.inf
        tau = 60 / math.log(2.55**2 / (2.55**2 - 1.45**2))
        return tau * math.log(m * m / (m * m - 1.45**2))
