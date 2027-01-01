"""What happens after the phase wire touches the metal case of a machine: current, touch voltage, person, switching off.

The current is the exact solution of a circuit with one resistance and one inductance on a sine voltage.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from .breaker import RELEASE, Breaker
from .loop import Supply
from .wires import OMEGA, Cable

BODY = 1000.0            # ohm, hand to feet, a round value of handbooks
NOMINAL = 230.0
VOLTAGE = 0.9 * NOMINAL   # the lowest voltage that the fault loop has to work with
ALLOWED = 0.4             # s, longest time for a final circuit of 230 V, from memory of PN-HD 60364-4-41
# Curve c1 of IEC 60479-1 for the way from the left hand to the feet, s and mA, typed from memory:
# below it fibrillation of the heart is improbable
C1 = ((0.01, 500), (0.1, 400), (0.5, 100), (1.0, 50), (3.0, 40), (100.0, 40))


def c1_limit(time: float) -> float:
    """mA, straight lines between the points on logarithmic scales."""
    x, y = zip(*C1, strict=True)
    return float(np.exp(np.interp(math.log(time), np.log(x), np.log(y))))


@dataclass(frozen=True)
class Fault:
    """Fault to the case at the end of `path` (cables behind the distribution board)."""

    supply: Supply
    path: tuple[Cable, ...]
    breaker: Breaker
    rcd_time: float | None = None     # s, None: no residual current device
    temperature: float = 70.0
    voltage: float = VOLTAGE

    @property
    def pe_broken(self) -> bool:
        return any(c.broken_pe for c in self.path)

    @property
    def loop(self) -> complex:
        return self.supply.earth_loop(self.path, self.temperature)

    @property
    def current(self) -> float:
        """RMS value in the phase wire, A."""
        return self.voltage / (abs(self.loop) + (BODY if self.pe_broken else 0))

    @property
    def touch_voltage(self) -> float:
        """Between the case and metal bonded to the bar of the board: voltage along the protective wire behind it."""
        if self.pe_broken:
            return self.current * BODY
        return self.current * abs(sum(c.impedance(self.temperature) for c in self.path))

    @property
    def body_current(self) -> float:
        """mA. The person is parallel to the protective wire and does not change the voltage much."""
        return 1000 * self.touch_voltage / BODY

    def wave(self, t: np.ndarray, angle: float = 0.0) -> np.ndarray:
        """Current in A when the fault begins at the phase angle `angle` of the voltage and nothing switches off."""
        if self.pe_broken:
            return math.sqrt(2) * self.current * np.sin(OMEGA * t + angle)
        z = self.loop
        phi, tau = math.atan2(z.imag, z.real), z.imag / OMEGA / z.real
        i = math.sqrt(2) * self.current * (np.sin(OMEGA * t + angle - phi) - math.sin(angle - phi) * np.exp(-t / tau))
        return np.where(t >= 0, i, 0.0)

    def breaker_opens(self) -> float:
        """Seconds. At once: 5 ms and the next zero of the current. Otherwise the slowest allowed breaker."""
        if self.current < self.breaker.sure:
            return self.breaker.slowest(self.current)
        t = np.linspace(RELEASE, 0.05, 45001)
        i = self.wave(t)
        return float(t[np.nonzero(np.diff(np.sign(i)))[0][0]])

    def opens(self) -> tuple[float, str]:
        t = self.breaker_opens()
        if self.rcd_time is not None and self.rcd_time < t:
            return self.rcd_time, "RCD"
        return t, "breaker" if math.isfinite(t) else "nothing"

    def dangerous(self) -> bool:
        t = self.opens()[0]
        return self.body_current > c1_limit(min(t, 100.0))


def longest_circuit(supply: Supply, breaker: Breaker, section: float, before: tuple[Cable, ...] = ()) -> float:
    """Length in m up to which a fault at the end still opens the breaker at once, warm wires.

    `before`: cables between the board and this one, for example the circuit in front of an extension reel.
    """
    lo, hi = 0.0, 5000.0
    for _ in range(60):
        mid = (lo + hi) / 2
        i = VOLTAGE / abs(supply.earth_loop((*before, Cable("Cu", section, mid))))
        lo, hi = (mid, hi) if i >= breaker.sure else (lo, mid)
    return lo
