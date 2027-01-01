"""Cables: resistance, reactance, current capacity. Numbers from standards are typed from memory or from the report."""
from __future__ import annotations

import math
from dataclasses import dataclass

OMEGA = 2 * math.pi * 50
CONDUCTIVITY = {"Cu": 55.0, "Al": 33.0}          # m/(ohm mm2) at 20 degrees, as in the report
TEMPERATURE = {"Cu": 0.00393, "Al": 0.00403}     # 1/K
K_PVC = {"Cu": 115.0, "Al": 76.0}                # A s^0.5 / mm2, to be compared with PN-HD 60364-4-43
# two loaded wires, cable on a wall (method C), A. To be compared with PN-HD 60364-5-52
CAPACITY_C = {1.5: 19.5, 2.5: 27.0, 4.0: 36.0, 6.0: 46.0, 10.0: 63.0}


@dataclass(frozen=True)
class Cable:
    material: str
    section: float               # mm2
    length: float                # m
    inductance: float = 0.227    # mH/km
    name: str = ""
    broken_pe: bool = False

    def resistance(self, temperature: float = 20.0) -> float:
        """One wire, ohm."""
        warm = 1 + TEMPERATURE[self.material] * (temperature - 20)
        return self.length / (CONDUCTIVITY[self.material] * self.section) * warm

    @property
    def reactance(self) -> float:
        return OMEGA * self.inductance * 1e-6 * self.length

    def impedance(self, temperature: float = 20.0) -> complex:
        return complex(self.resistance(temperature), self.reactance)


def smallest_section(energy: float, material: str = "Cu") -> float:
    """Section in mm2 that survives the Joule integral `energy` (A2 s) of the protective device."""
    return math.sqrt(energy) / K_PVC[material]


def energy_limit(section: float, material: str = "Cu") -> float:
    """Joule integral in A2 s that a wire in PVC survives, the reverse of `smallest_section`.

    The formula counts no heat that leaves the wire. It is meant for times up to 5 s, above that it is a rough guide.
    """
    return (K_PVC[material] * section) ** 2


def voltage_drop(power: float, cable: Cable, phases: int, temperature: float = 20.0) -> float:
    """Percent of the voltage. One phase: the current flows there and back, so the length counts twice."""
    r = cable.resistance(temperature)
    return 100 * power * r / 400**2 if phases == 3 else 100 * 2 * power * r / 230**2
