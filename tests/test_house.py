import pytest

from installkit.cli import ROOT, main
from installkit.house import House, peak_2025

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
    p = peak_2025()
    assert p["report_kA"] == pytest.approx(2.555, abs=0.002)
    assert p["right_kA"] == pytest.approx(1.596, abs=0.001)


@pytest.mark.parametrize("args", [["check"], ["compensation"], ["rcd"], ["fault", "--reel", "50", "--rcd"]])
def test_commands(args, capsys):
    assert main(args) == 0
    assert "does not replace" in capsys.readouterr().out
