"""Reactive power compensation: three-phase powers out of the measured table, theory of the capacitors."""
from __future__ import annotations

import csv
import math
from pathlib import Path

from .wires import OMEGA


def capacitor_current(microfarad: float, voltage: float) -> float:
    """Current in a supply wire, A.

    `microfarad` is the sum of three equal capacitors in delta. Three capacitors in star with this value each
    draw the same current, so the measurement does not say which of the two was behind the board.
    """
    return math.sqrt(3) * OMEGA * microfarad / 3 * 1e-6 * voltage


def capacitor_for(power: float, cos_before: float, cos_after: float, voltage: float = 400.0) -> float:
    """Sum of the three delta capacitors in microfarad that raises the power factor."""
    q = power * (math.tan(math.acos(cos_before)) - math.tan(math.acos(cos_after)))
    return q / (OMEGA * voltage**2) * 1e6


def read(path: str | Path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return [{k: (float(v) if v and k not in ("capacitors", "photo") else v or None) for k, v in r.items()}
                for r in csv.DictReader(f)]


def powers(row: dict) -> dict:
    """W1 measures one phase. W2 has the voltage of two other phases, so its reading times root of three is Q."""
    q = next((row[k] for k in ("Q2_var", "Q1_var", "Q_var") if row.get(k) is not None), 0.0)
    p, s = 3 * row["P1_W"], math.sqrt(3) * row["U_V"] * row["I1_A"]
    q *= math.sqrt(3)
    expected = math.hypot(p, q) / (math.sqrt(3) * row["U_V"])
    return {"P_W": p, "Q_var": q, "S_VA": s, "cos_meter": row["cos_meter"], "P_over_S": p / s,
            "I1_A": row["I1_A"], "I1_expected_A": expected}
