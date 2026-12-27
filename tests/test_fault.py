import math

import numpy as np
import pytest

from installkit.breaker import Breaker
from installkit.cli import ROOT, scenarios
from installkit.fault import ALLOWED, VOLTAGE, Fault, c1_limit, longest_circuit
from installkit.house import House, report_loop
from installkit.wires import OMEGA, Cable

HOUSE = House(ROOT / "design/house_2025.yaml")
S = scenarios(HOUSE)


def test_breaker_bands():
    b = Breaker.parse("B16")
    assert (b.possible, b.sure) == (48, 80)
    assert Breaker.parse("C10").sure == 100


def test_breaker_times():
    b = Breaker.parse("B16")
    assert b.slowest(80) == 0.1
    assert b.slowest(2.55 * 16) == pytest.approx(60)
    assert b.slowest(1.45 * 16) == math.inf
    # at three times the rated current the standard allows 45 s, the model has to stay below
    assert 30 < b.slowest(48) < 45
    t = [b.slowest(i) for i in range(24, 80)]
    assert all(x > y for x, y in zip(t, t[1:], strict=False))


def test_current_at_the_socket_on_paper():
    # R: 0.0329 + 2 * (0.15152 + 0.03636) * 1.2015 + 2 * (0.03636 + 0.36364) * 1.1965 = 1.4416, X = 0.1305
    # Z = 1.4475, 207 / 1.4475 = 143.0 A
    f = S["socket"]
    assert f.loop.real == pytest.approx(1.4416, abs=1e-3)
    assert f.current == pytest.approx(143.0, abs=0.1)
    # voltage along the protective wire: 143.0 * 0.4351 = 62.2 V
    assert f.touch_voltage == pytest.approx(62.2, abs=0.1)


def test_reel_on_paper():
    # reel 50 m, 1.5 mm2: 0.60606 * 1.1965 = 0.72515 ohm per wire, loop 1.4416 + 1.4503 = 2.8919, 207 / 2.895 = 71.5 A
    f = S["reel"]
    assert f.current == pytest.approx(71.5, abs=0.05)
    assert f.touch_voltage == pytest.approx(71.5 * (0.43509 + 0.72515), abs=0.2)
    assert f.current < f.breaker.sure
    # until the slowest breaker opens: 71.5^2 * 17.09 = 87 370 A2s, almost three times what 1.5 mm2 of copper takes
    assert f.current**2 * f.opens()[0] == pytest.approx(87370, rel=1e-3)


def test_wave_solves_the_differential_equation():
    f = S["socket"]
    t = np.linspace(0, 0.04, 40001)
    i, z = f.wave(t), f.loop
    u = z.real * i + z.imag / OMEGA * np.gradient(i, t)
    assert i[0] == pytest.approx(0, abs=1e-9)
    assert np.allclose(u[2:-2], math.sqrt(2) * VOLTAGE * np.sin(OMEGA * t[2:-2]), atol=0.05)


def test_wave_settles_to_the_rms_value():
    t = np.linspace(0.2, 0.22, 20001)
    assert np.sqrt(np.mean(S["socket"].wave(t) ** 2)) == pytest.approx(S["socket"].current, rel=1e-3)


def test_three_stories():
    assert S["socket"].opens()[1] == "breaker" and S["socket"].opens()[0] < 0.02 and not S["socket"].dangerous()
    assert S["reel"].opens()[0] > 10 and S["reel"].dangerous()
    assert S["reel_rcd"].opens() == (0.022, "RCD") and not S["reel_rcd"].dangerous()


def test_broken_protective_wire():
    # 207 V over 1000 ohm: 0.2 A. For the breaker this is a small lamp
    f = S["cut_pe"]
    assert f.current == pytest.approx(0.2064, abs=1e-3)
    assert f.opens() == (math.inf, "nothing") and f.dangerous()
    assert not S["cut_pe_rcd"].dangerous()


def test_c1_goes_through_its_points():
    points = {0.01: 500, 0.1: 400, 0.5: 100, 1: 50, 3: 40, 30: 40}
    for t, i in points.items():
        assert c1_limit(t) == pytest.approx(i)
    # half way between 0.1 and 0.5 s on both logarithmic scales: sqrt(0.1 * 0.5) = 0.2236 s, sqrt(400 * 100) = 200 mA
    assert c1_limit(0.05**0.5) == pytest.approx(200)


def test_longest_circuit_is_the_border():
    b = Breaker.parse("B16")
    n = longest_circuit(HOUSE.supply, b, 2.5)
    assert Fault(HOUSE.supply, (Cable("Cu", 2.5, n - 0.1),), b).current > 80
    assert Fault(HOUSE.supply, (Cable("Cu", 2.5, n + 0.1),), b).current < 80


def test_the_sum_of_2025():
    # the report printed 321 A. Both wires counted: R = 1.1951, X = 0.2172, Z = 1.2147, 207 / 1.2147 = 170.4 A
    assert report_loop(False) == pytest.approx(321, abs=0.5)
    assert report_loop(True) == pytest.approx(170.4, abs=0.1)


def test_fastest_breaker():
    b = Breaker.parse("B16")
    # 1 s at 2.55 times the rated current, never at 1.13 times, at once from three times on
    assert b.fastest(2.55 * 16) == pytest.approx(1)
    assert b.fastest(1.13 * 16) == math.inf
    assert b.fastest(48) == 0.005
    assert all(b.fastest(i) < b.slowest(i) for i in range(24, 200))


def test_the_reel_lies_between_the_limits():
    # both answers are allowed at 71.5 A, only the fast one is in time
    f = S["reel"]
    assert f.breaker.possible < f.current < f.breaker.sure
    assert f.breaker.fastest(f.current) < ALLOWED < f.breaker.slowest(f.current)


def test_cold_wires_and_full_voltage():
    # R = 0.0329 + 2 * (0.15152 + 0.03636 + 0.03636 + 0.36364 + 0.60606) = 2.4208, Z = 2.4247, 230 / 2.4247 = 94.9 A
    f = S["reel_cold"]
    assert f.current == pytest.approx(94.9, abs=0.05)
    assert f.opens()[1] == "breaker" and f.opens()[0] < 0.02


def test_longest_reel():
    # loop allowed 207 / 80 = 2.5875 ohm, 2.584 of it resistance, minus 1.4416 for the socket: 1.1424 ohm
    # one metre of 1.5 mm2 there and back: 2 * 1.1965 / 82.5 = 0.029006 ohm, that is 39.4 m
    socket = HOUSE.cable(HOUSE.circuit(8))
    n = longest_circuit(HOUSE.supply, Breaker.parse("B16"), 1.5, (socket,))
    assert n == pytest.approx(39.4, abs=0.1)
    whole = longest_circuit(HOUSE.supply, Breaker.parse("B16"), 2.5)
    assert longest_circuit(HOUSE.supply, Breaker.parse("B16"), 2.5, (socket,)) == pytest.approx(whole - 50, abs=0.01)
