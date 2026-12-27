"""A house as a YAML file: checks of every circuit and comparison with the report of 2025."""
from __future__ import annotations

import math
from pathlib import Path

import yaml

from .breaker import Breaker
from .fault import VOLTAGE, longest_circuit
from .loop import Supply, peak_current, short_circuit_current
from .wires import CAPACITY_C, Cable, smallest_section, voltage_drop

DROP_LIMIT = 4.0      # percent, as in the report


class House:
    def __init__(self, path: str | Path):
        self.data = d = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
        s, t = d["supply"], d["supply"]["transformer"]
        keys = ("material", "section", "length", "inductance", "name")
        self.supply = Supply(s["voltage"], float(s["short_circuit_power"]), t["power"], t["load_loss"], t["uk_percent"],
                             tuple(Cable(**{k: c[k] for k in keys}) for c in s["cables"]))
        self.circuits = d["circuits"]

    def cable(self, c: dict) -> Cable:
        return Cable("Cu", c["section"], c["length"], name=c["name"])

    def circuit(self, nr: int) -> dict:
        return next(c for c in self.circuits if c["nr"] == nr)

    def demand(self) -> dict:
        installed = sum(c["power"] for c in self.circuits)
        peak = installed * self.data["demand_factor"]
        return {"installed_W": installed, "peak_W": peak,
                "current_A": peak / (math.sqrt(3) * 400 * self.data["power_factor"])}

    def feeder_drop(self) -> float:
        """Percent, main feeder with the whole allowed power."""
        return voltage_drop(self.data["allowed_power"], self.supply.cables[-1], 3)

    def longest_for_drop(self, c: dict) -> float:
        """Length in m at which the voltage drop reaches its limit."""
        return c["length"] * (DROP_LIMIT - self.feeder_drop()) / voltage_drop(c["power"], self.cable(c), c["phases"])

    def thermal(self) -> dict:
        """Section in mm2 that survives the energy of the fuse in front of the cable, next to the chosen one."""
        sizes = {c.name: c for c in self.supply.cables}
        return {n: {"needed_mm2": smallest_section(e, sizes[n].material), "chosen_mm2": sizes[n].section}
                for n, e in self.data["joule_integral"].items()}

    def check(self, c: dict) -> dict:
        """One circuit: design current, capacity, voltage drop, fault current at the end, longest length."""
        breaker, cable, three = Breaker.parse(c["breaker"]), self.cable(c), c["phases"] == 3
        pf = self.data["power_factor"]
        current = c["power"] / (math.sqrt(3) * 400 * pf if three else 230 * pf)
        capacity = self.data["grouping_factor"] * CAPACITY_C[c["section"]]
        drop = self.feeder_drop() + voltage_drop(c["power"], cable, c["phases"])
        fault = VOLTAGE / abs(self.supply.earth_loop((cable,)))
        return {"nr": c["nr"], "name": c["name"], "breaker": c["breaker"], "current_A": current,
                "capacity_A": capacity, "drop_percent": drop, "fault_A": fault, "needed_A": breaker.sure,
                "longest_m": longest_circuit(self.supply, breaker, c["section"]),
                "ok": current <= breaker.rated <= capacity and drop <= DROP_LIMIT and fault >= breaker.sure}

    def checks(self) -> list[dict]:
        return [self.check(c) for c in self.circuits]

    def needed(self) -> dict:
        """What the circuits need, to compare with the list of materials."""
        one = [c for c in self.circuits if c["phases"] == 1]
        return {"B16 one phase": sum(c["breaker"] == "B16" for c in one),
                "B10 one phase": sum(c["breaker"] == "B10" for c in one),
                "cable 1.5 mm2, m": sum(c["length"] for c in one if c["section"] == 1.5),
                "cable 2.5 mm2 for one phase, m": sum(c["length"] for c in one if c["section"] == 2.5)}


def report_loop(way_back_everywhere: bool) -> float:
    """Fault current of the general sockets with exactly the numbers printed in the report.

    False: the sum as it was added up in 2025. True: every resistance and reactance twice, and the reactance of the
    feeder in place of its resistance.
    """
    if way_back_everywhere:
        r = 0.000117 + 0.04 + 2 * (0.151515 + 0.025975 + 0.036364 + 0.363636)
        x = 0.00117 + 0.059866 + 2 * (0.0703717 + 0.00245 + 0.00169646 + 0.003565)
    else:
        r, x = 0.57749, 0.2854844
    return 0.9 * 230 / math.hypot(r, x)


def peak_2025() -> dict:
    """Peak of the short circuit at the end of the overhead line.

    The report has the right fraction, R/X = 0.191632 / 0.1314082, and prints 0.14583 as its value. It is 1.4583: the
    decimal point was one place too far left.
    """
    z, printed = complex(0.191632, 0.1314082), 0.14583
    kappa = 1.02 + 0.98 * math.exp(-3 * printed)
    rms = short_circuit_current(z, c=1.1)
    return {"report_R_over_X": printed, "right_R_over_X": z.real / z.imag,
            "report_kA": kappa * math.sqrt(2) * rms / 1000, "right_kA": peak_current(z) / 1000}
