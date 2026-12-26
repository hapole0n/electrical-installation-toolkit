"""Fault loop of a TN system: transformer, line there and back, currents of a short circuit."""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from .wires import Cable


@dataclass(frozen=True)
class Supply:
    voltage: float = 400.0
    short_circuit_power: float = 150e6
    transformer_power: float = 100e3
    load_loss: float = 2050.0
    uk_percent: float = 4.5
    cables: tuple[Cable, ...] = field(default_factory=tuple)

    @property
    def grid(self) -> complex:
        x = 1.1 * self.voltage**2 / self.short_circuit_power
        return complex(0.1 * x, x)

    @property
    def transformer(self) -> complex:
        base = self.voltage**2 / self.transformer_power
        r = self.load_loss / self.transformer_power * base
        z = self.uk_percent / 100 * base
        return complex(r, math.sqrt(z * z - r * r))

    def three_phase(self, extra: tuple[Cable, ...] = (), temperature: float = 20.0) -> complex:
        """Impedance of one phase."""
        return self.grid + self.transformer + sum(c.impedance(temperature) for c in (*self.cables, *extra))

    def earth_loop(self, extra: tuple[Cable, ...] = (), temperature: float = 70.0) -> complex:
        """Phase wire there, protective wire back: every cable counts twice."""
        return self.grid + self.transformer + 2 * sum(c.impedance(temperature) for c in (*self.cables, *extra))


def short_circuit_current(z: complex, voltage: float = 400.0, c: float = 1.0) -> float:
    return c * voltage / (math.sqrt(3) * abs(z))


def peak_current(z: complex, voltage: float = 400.0, c: float = 1.1) -> float:
    """Highest instant value, factor kappa of IEC 60909."""
    kappa = 1.02 + 0.98 * math.exp(-3 * z.real / z.imag)
    return kappa * math.sqrt(2) * short_circuit_current(z, voltage, c)
