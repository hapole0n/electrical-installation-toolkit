"""Residual current devices: measured currents and times against the limits of EN 61008-1, quoted from memory."""
from __future__ import annotations

import csv
from pathlib import Path
from statistics import mean

# multiple of the rated residual current: shortest and longest time, ms
LIMITS = {"general": {1: (0, 300), 2: (0, 150), 5: (0, 40)}, "S": {1: (130, 500), 2: (60, 200), 5: (50, 150)}}


def _rows(path: Path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def evaluate(folder: str | Path) -> list[dict]:
    """One entry per device: the current has to lie between half and the whole rated value, every time inside LIMITS."""
    folder, out = Path(folder), []
    currents = {r["nr"]: [float(r[f"i{k}_mA"]) for k in (1, 2, 3)] for r in _rows(folder / "rcd_trip_current.csv")}
    times: dict = {}
    for r in _rows(folder / "rcd_trip_time.csv"):
        times.setdefault(r["nr"], {})[int(r["multiple"])] = [float(r[f"t{k}_ms"]) for k in (1, 2, 3)]
    for d in _rows(folder / "rcd_devices.csv"):
        rated, i, t = float(d["IdN_mA"]), currents[d["nr"]], times[d["nr"]]
        limits = LIMITS[d["delay"]]
        bad = [f"{x:g} mA is not between {rated / 2:g} and {rated:g} mA" for x in i if not rated / 2 <= x <= rated]
        bad += [f"{x:g} ms at {m} x, allowed {limits[m][0]} to {limits[m][1]} ms"
                for m, v in t.items() for x in v if not limits[m][0] <= x <= limits[m][1]]
        report = float(d["IdN_report_mA"])
        out.append({"nr": int(d["nr"]), "type": d["type_sheet"], "rated_mA": rated, "delay": d["delay"],
                    "current_mA": mean(i), "currents_mA": i, "times_ms": {m: mean(v) for m, v in t.items()},
                    "problems": bad, "fits_report_rating": all(report / 2 <= x <= report for x in i)})
    return out
