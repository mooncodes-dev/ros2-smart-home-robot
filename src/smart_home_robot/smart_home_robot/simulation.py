"""Pure sensor-simulation math for the smart-home robot.

These functions have no ROS dependency, so they can be unit-tested
without a running ROS 2 system.
"""

import math
import random


def drift_value(base: float, elapsed: float, amplitude: float,
                period: float, noise_std: float,
                rng: random.Random) -> float:
    """Compute one simulated sensor reading.

    A slow sine-wave drift around ``base`` plus Gaussian noise, which
    looks like a real room sensor: mostly stable, slowly wandering.
    """
    drift = amplitude * math.sin(2.0 * math.pi * elapsed / period)
    noise = rng.gauss(0.0, noise_std)
    return base + drift + noise


def clamp(value: float, low: float, high: float) -> float:
    """Clamp a reading into its physically plausible range."""
    return max(low, min(high, value))
