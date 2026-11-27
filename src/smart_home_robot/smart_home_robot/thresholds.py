"""Pure threshold-checking logic for the smart-home monitor.

These functions have no ROS dependency, so they can be unit-tested
without a running ROS 2 system.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Thresholds:
    """Warning limits for the three home sensors."""

    temp_high: float = 28.0
    temp_low: float = 16.0
    humidity_high: float = 70.0
    light_low: float = 50.0


def check_temperature(value: float, thresholds: Thresholds = Thresholds()) -> list:
    """Return warning messages for an out-of-range temperature."""
    warnings = []
    if value > thresholds.temp_high:
        warnings.append(
            'Temperature too high: {:.1f}C (limit {:.1f}C)'.format(
                value, thresholds.temp_high))
    elif value < thresholds.temp_low:
        warnings.append(
            'Temperature too low: {:.1f}C (limit {:.1f}C)'.format(
                value, thresholds.temp_low))
    return warnings


def check_humidity(value: float, thresholds: Thresholds = Thresholds()) -> list:
    """Return warning messages for an out-of-range humidity."""
    warnings = []
    if value > thresholds.humidity_high:
        warnings.append(
            'Humidity too high: {:.1f}% (limit {:.1f}%)'.format(
                value, thresholds.humidity_high))
    return warnings


def check_light(value: float, thresholds: Thresholds = Thresholds()) -> list:
    """Return warning messages for a too-dark room."""
    warnings = []
    if value < thresholds.light_low:
        warnings.append(
            'Light too low: {:.1f} lux (limit {:.1f} lux)'.format(
                value, thresholds.light_low))
    return warnings


def check_all(temperature: float, humidity: float, light: float,
              thresholds: Thresholds = Thresholds()) -> list:
    """Check all three readings and return every active warning."""
    return (
        check_temperature(temperature, thresholds)
        + check_humidity(humidity, thresholds)
        + check_light(light, thresholds)
    )


def build_status_summary(temperature: float, humidity: float, light: float,
                         warnings: list) -> str:
    """Build the one-line status string served by /home/get_status."""
    status = 'OK' if not warnings else 'WARNING'
    summary = (
        'status={} | temperature={:.1f}C | humidity={:.1f}% | light={:.1f} lux'
        .format(status, temperature, humidity, light)
    )
    if warnings:
        summary += ' | warnings: ' + '; '.join(warnings)
    return summary
