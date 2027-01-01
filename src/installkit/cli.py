"""installkit check | fault | compensation | rcd | report | results"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from . import WARNING
from .breaker import Breaker
from .compensation import capacitor_current, capacitor_for, powers, read
from .fault import ALLOWED, NOMINAL, VOLTAGE, Fault, c1_limit, longest_circuit
from .house import House, peak_2025, report_loop
from .rcd import evaluate
from .report import markdown
from .wires import Cable, energy_limit

HERE = Path(__file__).resolve().parents[2]
ROOT = HERE if (HERE / "design").is_dir() else Path.cwd()      # a copy in site-packages looks into the present folder
RCD_TIME = 0.022      # s, device 1 at five times the rated residual current, mean of three measurements in class


def scenarios(house: House) -> dict[str, Fault]:
    """The cases of the README: the last socket of circuit 8, then a 50 m reel plugged into it."""
    socket = house.cable(house.circuit(8))
    reel, cut = Cable("Cu", 1.5, 50, name="reel"), Cable("Cu", 1.5, 50, name="reel", broken_pe=True)
    b = Breaker.parse("B16")
    return {"socket": Fault(house.supply, (socket,), b), "reel": Fault(house.supply, (socket, reel), b),
            "reel_rcd": Fault(house.supply, (socket, reel), b, RCD_TIME),
            "cut_pe": Fault(house.supply, (socket, cut), b),
            "cut_pe_rcd": Fault(house.supply, (socket, cut), b, RCD_TIME),
            "reel_cold": Fault(house.supply, (socket, reel), b, None, 20.0, NOMINAL)}


def describe(f: Fault) -> dict:
    t, who = f.opens()
    return {"current_A": f.current, "touch_voltage_V": f.touch_voltage, "body_mA": f.body_current,
            "off_after_s": t if math.isfinite(t) else None, "switched_off_by": who, "in_time": t <= ALLOWED,
            "c1_limit_mA": c1_limit(min(t, 100)), "above_c1": f.dangerous()}


def rounded(x):
    if isinstance(x, float):
        return float(f"{x:.4g}")
    if isinstance(x, dict):
        return {str(k): rounded(v) for k, v in x.items()}
    return [rounded(v) for v in x] if isinstance(x, list | tuple) else x


def results(house: House, data: Path) -> dict:
    constant = read(data / "compensation_constant_load.csv")
    checks, b16 = house.checks(), Breaker.parse("B16")
    socket = house.cable(house.circuit(8))
    rcd, cases = evaluate(data), scenarios(house)
    reel = cases["reel"]
    return rounded({
        "note": WARNING,
        "demand": house.demand(),
        "circuits": checks, "circuits_ok": sum(c["ok"] for c in checks),
        "general_sockets": {"report_2025_A": report_loop(False), "same_numbers_both_wires_A": report_loop(True),
                            "now_warm_wires_A": checks[7]["fault_A"], "needed_A": 80,
                            "longest_circuit_m": longest_circuit(house.supply, b16, 2.5),
                            "longest_reel_1.5_m": longest_circuit(house.supply, b16, 1.5, (socket,)),
                            "longest_reel_2.5_m": longest_circuit(house.supply, b16, 2.5, (socket,)),
                            "longest_for_drop_m": house.longest_for_drop(house.circuit(8))},
        "peak_at_line_end": peak_2025(),
        "materials": {k: {"needed": v, "list_2025": house.data["materials_2025"][k]}
                      for k, v in house.needed().items()},
        "thermal_strength": house.thermal(),
        "faults": {k: describe(f) for k, f in cases.items()},
        "reel_heating": {"energy_A2s": reel.current**2 * reel.opens()[0], "cable_allows_A2s": energy_limit(1.5)},
        "compensation": [powers(r) | {"I3_A": r["I3_A"], "I3_theory_A": capacitor_current(r["C_uF"], r["U_V"])}
                         for r in constant],
        "capacitor_for_0.95_uF": capacitor_for(600, 0.23, 0.95, 397.8),
        "rcd": rcd, "rcd_with_problems": [d["nr"] for d in rcd if d["problems"]],
    })


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="installkit", description=WARNING)
    p.add_argument("--house", type=Path, default=ROOT / "design/house_2025.yaml")
    p.add_argument("--data", type=Path, default=ROOT / "data")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("check", "compensation", "rcd", "report", "results"):
        sub.add_parser(name)
    f = sub.add_parser("fault", help="fault to the case at the end of a circuit")
    f.add_argument("--length", type=float, default=50, help="fixed cable 2.5 mm2, m")
    f.add_argument("--reel", type=float, default=0, help="extension reel, m")
    f.add_argument("--reel-section", type=float, default=1.5)
    f.add_argument("--breaker", default="B16")
    f.add_argument("--rcd", action="store_true", help="with a 30 mA device")
    f.add_argument("--cut-pe", action="store_true", help="protective wire of the last cable is broken")
    f.add_argument("--cold", action="store_true", help="wires at 20 degrees and the full 230 V, not the worst case")
    a = p.parse_args(argv)
    house = House(a.house)
    print(WARNING)
    if a.cmd == "check":
        print(f"{'nr':>2} {'circuit':<30}{'I, A':>6}{'Iz, A':>7}{'drop %':>8}{'2025':>6}"
              f"{'fault A':>9}{'needed':>8}{'max m':>7}")
        old = house.data.get("report_drop", {})
        for c in house.checks():
            before = f"{old[c['nr']]:6.2f}" if c["nr"] in old else f"{'-':>6}"
            print(f"{c['nr']:>2} {c['name']:<30}{c['current_A']:6.2f}{c['capacity_A']:7.1f}{c['drop_percent']:8.2f}"
                  f"{before}{c['fault_A']:9.0f}{c['needed_A']:8.0f}{c['longest_m']:7.0f}"
                  f"  {'ok' if c['ok'] else 'NO'}")
    elif a.cmd == "fault":
        path = [Cable("Cu", 2.5, a.length, broken_pe=a.cut_pe and not a.reel)]
        if a.reel:
            path.append(Cable("Cu", a.reel_section, a.reel, broken_pe=a.cut_pe))
        conditions = (20.0, NOMINAL) if a.cold else (70.0, VOLTAGE)
        rcd = RCD_TIME if a.rcd else None
        d = describe(Fault(house.supply, tuple(path), Breaker.parse(a.breaker), rcd, *conditions))
        off = "never" if d["off_after_s"] is None else f"after {d['off_after_s']:.3g} s"
        print(f"fault current {d['current_A']:.3g} A, voltage on the case {d['touch_voltage_V']:.0f} V, "
              f"person {d['body_mA']:.0f} mA")
        print(f"switched off {off} by {d['switched_off_by']}, {'in time' if d['in_time'] else 'TOO LATE'}, "
              f"{'ABOVE' if d['above_c1'] else 'below'} the curve c1 ({d['c1_limit_mA']:.0f} mA for this time)")
    elif a.cmd == "compensation":
        print(f"{'C, uF':>6}{'I3':>7}{'theory':>8}{'cos meter':>11}{'P/S':>6}{'I1':>6}{'expected':>10}")
        for r in read(a.data / "compensation_constant_load.csv"):
            q = powers(r)
            print(f"{r['C_uF']:6.1f}{r['I3_A']:7.2f}{capacitor_current(r['C_uF'], r['U_V']):8.2f}{q['cos_meter']:11.2f}"
                  f"{q['P_over_S']:6.2f}{q['I1_A']:6.2f}{q['I1_expected_A']:10.2f}")
    elif a.cmd == "rcd":
        for d in evaluate(a.data):
            t = ", ".join(f"{m} x: {v:.0f} ms" for m, v in d["times_ms"].items())
            print(f"{d['nr']}  {d['type']:<8}{d['rated_mA']:4.0f} mA  trips at {d['current_mA']:.1f} mA  {t}")
            for b in d["problems"]:
                print("     " + b)
    elif a.cmd == "report":
        (ROOT / "docs/house_2025.md").write_text(markdown(house), encoding="utf-8", newline="\n")
        print("docs/house_2025.md written")
    else:
        text = json.dumps(results(house, a.data), indent=1) + "\n"
        (ROOT / "results.json").write_text(text, encoding="utf-8", newline="\n")
        print("results.json written")
    return 0
