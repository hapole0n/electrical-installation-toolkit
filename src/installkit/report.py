"""The project of 2025 calculated again, as a Markdown page: docs/house_2025.md."""
from __future__ import annotations

from . import WARNING
from .house import House, peak_2025, report_loop
from .loop import short_circuit_current


def differences(house: House) -> list[tuple[str, str, str, str]]:
    """What the report printed, what comes out now, why."""
    s, sockets, cooker = house.supply, house.check(house.circuit(8)), house.circuit(1)
    three = short_circuit_current(s.three_phase((house.cable(cooker),)), c=0.9)
    peak = peak_2025()
    rows = [
        ("Fault current at the last general socket", f"{report_loop(False):.0f} A",
         f"{report_loop(True):.0f} A, with warm wires {sockets['fault_A']:.0f} A",
         "The factor 2 for the way back was written down and not multiplied. The reactance of the feeder was mixed up "
         "with its resistance"),
        ("Condition for the breaker B16", "321 A < 680 A", f"{sockets['fault_A']:.0f} A > {sockets['needed_A']:.0f} A",
         "The current has to be larger than five times 16 A. The 680 A have no source in the report"),
        ("Voltage drop, general sockets", f"{house.data['report_drop'][8]:.2f} %", f"{sockets['drop_percent']:.2f} %",
         "One wire was counted. In a one-phase circuit the current flows there and back"),
        ("Reactance of the overhead line", "0.0704 ohm", f"{s.cables[0].reactance:.4f} ohm",
         "The value for one kilometre was not multiplied by 0.35 km"),
        ("Resistance of the transformer", "0.040 ohm", f"{s.transformer.real:.4f} ohm", "2.05 % was rounded to 2.5 %"),
        ("Peak current at the end of the overhead line", "2.55 kA", f"{peak['right_kA']:.2f} kA",
         f"R/X is {peak['right_R_over_X']:.3f}, the decimal point was one place too far left "
         f"({peak['report_R_over_X']:.4f})"),
        ("Three-phase short circuit at the cooker", "203 A", f"{three:.0f} A",
         "Three phases need no way back, and the sum of the reactances was made of resistances"),
    ]
    for what, need in house.needed().items():
        rows.append((f"List of materials: {what}", f"{house.data['materials_2025'][what]}", f"{need}",
                     "Sum of the circuits in the table of the report"))
    return rows


def markdown(house: House) -> str:
    d, old, power = house.demand(), house.data["report_drop"], {c["nr"]: c for c in house.circuits}
    out = ["# The house of January 2025, calculated again", "",
           f"**{WARNING}** This page is written by `installkit report` from `design/house_2025.yaml`.", "",
           f"Installed {d['installed_W']} W, with the demand factor {house.data['demand_factor']} it is "
           f"{d['peak_W']:.0f} W, {d['current_A']:.1f} A in each phase. "
           f"Allowed {house.data['allowed_power']} W, main fuse {house.data['main_fuse']} A.", "", "## Circuits", "",
           "| Nr | Circuit | Cable | Breaker | Current | The cable carries | Voltage drop 2025 | now | "
           "Fault current at the end | needed | longest cable |", "|" + "---|" * 11]
    for c in house.checks():
        q = power[c["nr"]]
        out.append(f"| {c['nr']} | {c['name']} | {q['length']} m, {q['section']} mm2 | {c['breaker']} | "
                   f"{c['current_A']:.2f} A | {c['capacity_A']:.1f} A | {old[c['nr']]:.2f} % | "
                   f"{c['drop_percent']:.2f} % | {c['fault_A']:.0f} A | {c['needed_A']:.0f} A | "
                   f"{c['longest_m']:.0f} m |")
    out += ["", "Voltage drop: with the main feeder, wires at 20 degrees, limit 4 %. Fault current: wires at 70 "
            "degrees, 0.9 of 230 V. Longest cable: up to this length the fault current opens the breaker at once.", "",
            "## Cables and the energy of the fuses", "", "| Cable | needed | chosen |", "|---|---|---|"]
    out += [f"| {n} | {t['needed_mm2']:.2f} mm2 | {t['chosen_mm2']} mm2 |" for n, t in house.thermal().items()]
    out += ["", "## What was different in 2025", "", "| What | Report of 2025 | Now | Why |", "|---|---|---|---|"]
    out += [f"| {a} | {b} | {c} | {why} |" for a, b, c, why in differences(house)]
    out += ["", "Places where the report has two values for the same thing: service cable 35 and 25 mm2, cable of the "
            "cooker 4 and 2.5 mm2, length of the fridge circuit 26 and 22 m, power of the air conditioning 2270 and "
            "2770 W, its breaker B16 in the text and B10 on the drawing, current of the computer 4.85 and 4.58 A, "
            "main feeder NYY-J 5x10 in the text and NA2XY 4x3,5 on the drawing. "
            "The currents of the two light circuits are exchanged in the table.", ""]
    return "\n".join(out)
