import json
import re

import pytest
import yaml

from installkit.cli import ROOT, main
from installkit.house import House, peak_2025
from installkit.loop import peak_current
from installkit.report import differences, markdown

HOUSE = House(ROOT / "design/house_2025.yaml")


def test_demand_like_in_the_report():
    d = HOUSE.demand()
    assert d["installed_W"] == 19305
    assert d["current_A"] == pytest.approx(23.47, abs=0.01)


def test_currents_like_in_the_report():
    # the table of 2025 has the currents of the two light circuits exchanged, circuit 3 has 4.85 in place of 4.58
    now = {c["nr"]: c["current_A"] for c in HOUSE.checks()}
    old = HOUSE.data["report_current"]
    assert {n for n in now if abs(now[n] - old[n]) > 0.02} == {3, 4, 5}
    assert now[4] == pytest.approx(old[5], abs=0.01) and now[5] == pytest.approx(old[4], abs=0.01)


def test_drop_of_2025_counted_one_wire():
    # report: general sockets 1.5 %, now 3.16 %, plus 0.36 % for the feeder: 16000 * 20 / (55 * 10 * 400^2)
    c = HOUSE.check(HOUSE.circuit(8))
    assert HOUSE.feeder_drop() == pytest.approx(0.3636, abs=1e-4)
    assert c["drop_percent"] == pytest.approx(3.526, abs=1e-3)


def test_all_circuits_pass():
    assert all(c["ok"] for c in HOUSE.checks())


def test_a_long_circuit_fails():
    assert not HOUSE.check(HOUSE.circuit(9) | {"length": 130})["ok"]
    assert not HOUSE.check(HOUSE.circuit(9) | {"section": 1.5})["ok"]     # B16 on 14.6 A


def test_list_of_materials_was_too_short():
    old = HOUSE.data["materials_2025"]
    assert all(v > old[k] for k, v in HOUSE.needed().items())


def test_peak_current_of_2025():
    # R/X = 0.191632 / 0.131408 = 1.4583, kappa = 1.02 + 0.98 * exp(-4.375) = 1.0323, * sqrt(2) * 1.0933 = 1.596 kA
    # with the 0.14583 of the report kappa = 1.02 + 0.98 * exp(-0.4375) = 1.6527, that is 2.555 kA
    p = peak_2025()
    assert p["report_kA"] == pytest.approx(2.555, abs=0.002)
    assert p["right_kA"] == pytest.approx(1.596, abs=0.001)
    assert p["right_R_over_X"] / p["report_R_over_X"] == pytest.approx(10, rel=1e-4)
    # R and X exchanged would give 1.77 kA, so this was not the mistake
    assert peak_current(complex(0.1314082, 0.191632)) / 1000 == pytest.approx(1.771, abs=0.001)


@pytest.mark.parametrize("args", [["check"], ["compensation"], ["rcd"], ["fault", "--reel", "50", "--rcd"]])
def test_commands(args, capsys):
    assert main(args) == 0
    assert "does not replace" in capsys.readouterr().out


def test_thermal_strength_like_in_the_report():
    # 4.36 mm2 for the aluminium cables behind 125 A, 0.55 mm2 for the feeder behind 32 A
    t = HOUSE.thermal()
    assert t["overhead line"]["needed_mm2"] == pytest.approx(4.36, abs=0.01)
    assert t["main feeder"]["needed_mm2"] == pytest.approx(0.55, abs=0.01)
    assert all(v["needed_mm2"] < v["chosen_mm2"] for v in t.values())


def test_longest_cable_for_the_voltage_drop():
    # (4 - 0.3636) / 3.162 * 50 m = 57.5 m
    c = HOUSE.circuit(8)
    n = HOUSE.longest_for_drop(c)
    assert n == pytest.approx(57.5, abs=0.05)
    assert HOUSE.check(c | {"length": n})["drop_percent"] == pytest.approx(4)


def test_another_house_needs_no_report(tmp_path, capsys):
    d = {k: HOUSE.data[k] for k in ("supply", "demand_factor", "power_factor", "allowed_power", "grouping_factor")}
    garage = {"nr": 1, "name": "garage", "power": 2000, "phases": 1, "length": 140, "section": 2.5, "breaker": "B16"}
    d["circuits"] = [garage]
    (tmp_path / "my.yaml").write_text(yaml.safe_dump(d))
    assert main(["--house", str(tmp_path / "my.yaml"), "check"]) == 0
    assert "garage" in (text := capsys.readouterr().out) and "NO" in text


def test_generated_page_is_current():
    assert (ROOT / "docs/house_2025.md").read_text(encoding="utf-8") == markdown(HOUSE)
    assert len(differences(HOUSE)) == 11


@pytest.mark.parametrize("name", ["README.md", "README.pl.md"])
def test_numbers_of_the_readme(name):
    """The main numbers on the page are the ones in results.json."""
    r = json.loads((ROOT / "results.json").read_text(encoding="utf-8"))
    text = (ROOT / name).read_text(encoding="utf-8").replace(",", ".")
    s, f, last = r["general_sockets"], r["faults"], r["compensation"][5]
    want = [f"{x:.0f} A" for x in (s["report_2025_A"], s["same_numbers_both_wires_A"], f["socket"]["current_A"],
                                   f["reel_cold"]["current_A"])]
    want += [f"{f['reel']['current_A']:.1f} A", f"{f['reel']['touch_voltage_V']:.0f} V",
             f"{f['reel']['body_mA']:.0f} mA", f"{f['reel']['off_after_s']:.0f} s",
             f"{1000 * f['reel_rcd']['off_after_s']:.0f} ms",
             f"{f['cut_pe']['body_mA']:.0f} mA"]
    want += [f"{int(s[k])} m" for k in ("longest_reel_1.5_m", "longest_reel_2.5_m", "longest_for_drop_m")]
    want += [f"{r['reel_heating'][k] / 1000:.0f} 000" for k in ("energy_A2s", "cable_allows_A2s")]
    peak = r["peak_at_line_end"]
    want += [f"{peak['right_R_over_X']:.3f}", f"{peak['report_R_over_X']:.4f}"]
    want += [f"{r['circuits'][7]['drop_percent']:.2f} %", f"{peak['right_kA']:.2f} kA",
             f"{last['P_over_S']:.2f}", f"{last['I1_expected_A']:.2f} A", f"{r['capacitor_for_0.95_uF']:.0f} µF"]
    missing = [w for w in want if not re.search(r"(?<![\d.])" + re.escape(w), text)]
    assert not missing
