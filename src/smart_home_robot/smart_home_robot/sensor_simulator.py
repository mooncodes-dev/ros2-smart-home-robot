#!/usr/bin/env python3
"""Simulated home sensors: temperature, humidity and light level.

Publishes std_msgs/Float32 on /home/temperature, /home/humidity and
/home/light at 1 Hz. Readings slowly drift around their base values
with a sine wave plus Gaussian noise, like a real room sensor.
No hardware is needed.
"""

import random
import time

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32

from smart_home_robot.simulation import clamp, drift_value


class SensorSimulator(Node):
    """Publishes simulated temperature, humidity and light readings."""

    def __init__(self) -> None:
        super().__init__('sensor_simulator')

        self.declare_parameter('base_temperature', 22.0)
        self.declare_parameter('base_humidity', 45.0)
        self.declare_parameter('base_light', 300.0)
        self.declare_parameter('publish_rate', 1.0)

        self._base_temperature = self.get_parameter('base_temperature').value
        self._base_humidity = self.get_parameter('base_humidity').value
        self._base_light = self.get_parameter('base_light').value
        rate = float(self.get_parameter('publish_rate').value)

        self._temp_pub = self.create_publisher(Float32, '/home/temperature', 10)
        self._hum_pub = self.create_publisher(Float32, '/home/humidity', 10)
        self._light_pub = self.create_publisher(Float32, '/home/light', 10)

        self._rng = random.Random()
        self._start_time = time.monotonic()
        self._timer = self.create_timer(1.0 / rate, self._publish_readings)
        self.get_logger().info(
            'Sensor simulator started: base temp %.1fC, humidity %.1f%%, '
            'light %.1f lux at %.1f Hz' % (
                self._base_temperature, self._base_humidity,
                self._base_light, rate))

    def _publish_readings(self) -> None:
        elapsed = time.monotonic() - self._start_time

        temperature = clamp(
            drift_value(self._base_temperature, elapsed, 1.5, 600.0, 0.2,
                        self._rng),
            10.0, 40.0)
        humidity = clamp(
            drift_value(self._base_humidity, elapsed, 5.0, 900.0, 0.8,
                        self._rng),
            0.0, 100.0)
        light = clamp(
            drift_value(self._base_light, elapsed, 120.0, 1200.0, 8.0,
                        self._rng),
            0.0, 1000.0)

        self._temp_pub.publish(Float32(data=float(temperature)))
        self._hum_pub.publish(Float32(data=float(humidity)))
        self._light_pub.publish(Float32(data=float(light)))

        self.get_logger().debug(
            'temp=%.1fC humidity=%.1f%% light=%.1f lux' % (
                temperature, humidity, light))


def main(args=None) -> None:
    rclpy.init(args=args)
    node = SensorSimulator()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
