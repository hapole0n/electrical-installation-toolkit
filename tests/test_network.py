"""Every formula against a calculation on paper. The numbers in the comments are the steps of that calculation."""
import math

import pytest

from installkit.loop import Supply, peak_current, short_circuit_current
from installkit.wires import OMEGA, Cable, energy_limit, smallest_section, voltage_drop


def test_resistance_of_a_wire():
    # 50 m of copper, 2.5 mm2: 50 / (55 * 2.5) = 0.3636 ohm, at 70 degrees 1 + 0.00393 * 50 = 1.1965 times more
    c = Cable("Cu", 2.5, 50)
    assert c.resistance() == pytest.approx(0.36364, abs=1e-5)
    assert c.resistance(70) == pytest.approx(0.43509, abs=1e-5)


def test_reactance_is_per_kilometre():
    # 0.224 mH/km * 0.35 km = 0.0784 mH, times 314.16 = 0.02463 ohm. The report has 0.0704, almost three times more
    assert Cable("Al", 70, 350, 0.224).reactance == pytest.approx(0.02463, abs=1e-5)


def test_transformer():
    # 100 kVA, 2050 W, 4.5 %: base 1.6 ohm, R = 0.0205 * 1.6 = 0.0328, Z = 0.072, X = sqrt(0.072^2 - 0.0328^2) = 0.0641
    z = Supply().transformer
    assert z.real == pytest.approx(0.0328)
    assert abs(z) == pytest.approx(0.072)
    assert z.imag == pytest.approx(0.0641, abs=1e-4)


def test_grid():
    # 1.1 * 400^2 / 150 MVA = 1.173 mohm
    assert Supply().grid.imag == pytest.approx(0.0011733, abs=1e-6)


def test_way_there_and_back():
    # without transformer and grid the fault loop is exactly twice the wire, a three-phase fault once
    s, c = Supply(), Cable("Cu", 2.5, 50, 0)
    empty = s.grid + s.transformer
    assert (s.earth_loop((c,), 20) - empty).real == pytest.approx(2 * 0.36364, abs=1e-4)
    assert (s.three_phase((c,)) - empty).real == pytest.approx(0.36364, abs=1e-4)


def test_short_circuit_at_transformer_terminals():
    # 100 kVA, 400 V: rated current 144.34 A, uk 4.5 % gives 144.34 / 0.045 = 3207 A
    assert short_circuit_current(Supply().transformer) == pytest.approx(3207.5, abs=0.5)


def test_peak_current_limits():
    # only resistance: no offset, 1.02 * sqrt(2). Only inductance: 2 * sqrt(2)
    rms = short_circuit_current(1 + 0j, c=1.1)
    assert peak_current(complex(1, 1e-6)) / rms == pytest.approx(1.02 * math.sqrt(2), rel=1e-6)
    assert peak_current(complex(1e-9, 1)) / rms == pytest.approx(2 * math.sqrt(2), rel=1e-6)


def test_voltage_drop():
    # 2300 W, 50 m, 2.5 mm2: 10 A * 2 * 0.36364 ohm = 7.27 V of 230 V = 3.16 %
    assert voltage_drop(2300, Cable("Cu", 2.5, 50), 1) == pytest.approx(3.162, abs=1e-3)
    # 7500 W on three phases, 20 m: 7500 * 20 * 100 / (55 * 2.5 * 160000) = 0.68 %
    assert voltage_drop(7500, Cable("Cu", 2.5, 20), 3) == pytest.approx(0.6818, abs=1e-4)


def test_thermal_strength():
    # as in the report: sqrt(110000) / 76 = 4.36 mm2 aluminium, sqrt(4030) / 115 = 0.55 mm2 copper
    assert smallest_section(110000, "Al") == pytest.approx(4.364, abs=1e-3)
    assert smallest_section(4030) == pytest.approx(0.552, abs=1e-3)
    # the other way round, 1.5 mm2 of copper: (115 * 1.5)^2 = 172.5^2 = 29756 A2s
    assert energy_limit(1.5) == pytest.approx(29756.25)
    assert smallest_section(energy_limit(25, "Al"), "Al") == pytest.approx(25)


def test_omega():
    assert pytest.approx(314.159, abs=1e-3) == OMEGA
