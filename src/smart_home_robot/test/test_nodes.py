"""Unit tests for the smart-home robot's pure logic.

These tests import only the ROS-free modules (thresholds, simulation),
so they run with plain pytest — no ROS 2 installation needed.
"""

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'smart_home_robot'))

from simulation import clamp, drift_value  # noqa: E402
from thresholds import (  # noqa: E402
    Thresholds,
    build_status_summary,
    check_all,
    check_humidity,
    check_light,
    check_temperature,
)


def test_temperature_normal_has_no_warning():
    assert check_temperature(22.0) == []


def test_temperature_high_warns():
    warnings = check_temperature(30.0)
    assert len(warnings) == 1
    assert '30.0' in warnings[0]


def test_temperature_low_warns():
    warnings = check_temperature(10.0)
    assert len(warnings) == 1
    assert '10.0' in warnings[0]


def test_temperature_boundaries_do_not_warn():
    # Warnings fire strictly outside the limits.
    assert check_temperature(28.0) == []
    assert check_temperature(16.0) == []


def test_humidity_high_warns():
    assert check_humidity(45.0) == []
    assert len(check_humidity(85.0)) == 1
    assert check_humidity(70.0) == []


def test_light_low_warns():
    assert check_light(300.0) == []
    assert len(check_light(20.0)) == 1
    assert check_light(50.0) == []


def test_check_all_combines_warnings():
    warnings = check_all(30.0, 80.0, 20.0)
    assert len(warnings) == 3


def test_check_all_clean_readings():
    assert check_all(22.0, 45.0, 300.0) == []


def test_custom_thresholds():
    custom = Thresholds(temp_high=25.0, temp_low=20.0,
                        humidity_high=60.0, light_low=100.0)
    assert check_temperature(26.0, custom)
    assert not check_temperature(26.0, Thresholds())
    assert check_light(90.0, custom)
    assert not check_light(90.0, Thresholds())


def test_status_summary_ok():
    summary = build_status_summary(22.0, 45.0, 300.0, [])
    assert summary.startswith('status=OK')
    assert '22.0C' in summary
    assert '45.0%' in summary
    assert '300.0 lux' in summary


def test_status_summary_warning_lists_warnings():
    warnings = check_all(30.0, 45.0, 300.0)
    summary = build_status_summary(30.0, 45.0, 300.0, warnings)
    assert summary.startswith('status=WARNING')
    assert 'Temperature too high' in summary


def test_drift_value_stays_near_base():
    rng = random.Random(42)
    for t in range(0, 1200, 60):
        value = drift_value(22.0, float(t), 1.5, 600.0, 0.2, rng)
        assert 18.0 < value < 26.0


def test_drift_value_changes_over_time():
    rng = random.Random(7)
    first = drift_value(22.0, 0.0, 1.5, 600.0, 0.0, rng)
    later = drift_value(22.0, 150.0, 1.5, 600.0, 0.0, rng)
    assert first != later


def test_clamp():
    assert clamp(5.0, 10.0, 40.0) == 10.0
    assert clamp(50.0, 10.0, 40.0) == 40.0
    assert clamp(22.0, 10.0, 40.0) == 22.0
