import math

import pytest

from installkit.cli import ROOT
from installkit.compensation import capacitor_current, capacitor_for, powers, read
from installkit.rcd import evaluate

DATA = ROOT / "data"
ROWS = read(DATA / "compensation_constant_load.csv")


def test_capacitor_current_on_paper():
    # 16 uF in three branches: 5.333 uF * 314.16 * 397.4 V = 0.6659 A in a branch, times 1.732 = 1.153 A
    assert capacitor_current(16, 397.4) == pytest.approx(1.1533, abs=1e-4)


def test_theory_and_measurement():
    for r in ROWS[1:]:
        assert capacitor_current(r["C_uF"], r["U_V"]) == pytest.approx(r["I3_A"], rel=0.02)


def test_capacitor_for():
    # 600 W, cos 0.5 to 1: Q = 600 * 1.7321 = 1039.2 var, / (314.16 * 160000) = 20.67 uF
    assert capacitor_for(600, 0.5, 1.0) == pytest.approx(20.67, abs=0.01)


def test_powers_of_the_first_row():
    # sqrt(3) * 397.8 * 3.63 = 2501 VA, 3 * 200 = 600 W, sqrt(3) * 1510 = 2615 var
    p = powers(ROWS[0])
    assert (round(p["S_VA"]), p["P_W"], round(p["Q_var"])) == (2501, 600, 2615)


def test_the_meter_and_the_ammeter_disagree():
    p = powers(ROWS[5])
    assert p["cos_meter"] == 0.99
    assert p["P_over_S"] == pytest.approx(600 / (math.sqrt(3) * 397.3 * 2.48), rel=1e-9)
    assert p["P_over_S"] < 0.36


def test_variable_load_reads():
    rows = read(DATA / "compensation_variable_load.csv")
    assert len(rows) == 16 and {r["capacitors"] for r in rows} == {"on", "off"}


def test_residual_current_devices():
    d = {x["nr"]: x for x in evaluate(DATA)}
    assert d[1]["times_ms"][5] == pytest.approx(22)
    assert [n for n, x in d.items() if x["problems"]] == [3, 4]
    assert d[5]["fits_report_rating"] is False           # the report calls it 30 mA, it trips at 224 mA
    assert sum(not x["fits_report_rating"] for x in d.values()) == 2       # device 4 was twice under 50 mA


def test_a_slow_device_is_found(tmp_path):
    for f in DATA.glob("rcd_*.csv"):
        (tmp_path / f.name).write_text(f.read_text().replace("1,5,23,23,20", "1,5,23,23,45"))
    assert evaluate(tmp_path)[0]["problems"] == ["45 ms at 5 x, allowed 0 to 40 ms"]
