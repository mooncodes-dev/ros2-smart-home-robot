#!/usr/bin/env python3
"""Home monitor: watches temperature, humidity and light readings.

Subscribes to /home/temperature, /home/humidity and /home/light,
logs a warning whenever a reading crosses its threshold, and serves
the std_srvs/Trigger service /home/get_status with a one-line summary
of the latest readings.
"""

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32
from std_srvs.srv import Trigger

from smart_home_robot.thresholds import (
    Thresholds,
    build_status_summary,
    check_all,
)


class Monitor(Node):
    """Subscribes to the three home sensors and serves a status service."""

    def __init__(self) -> None:
        super().__init__('monitor')

        self.declare_parameter('temp_high', 28.0)
        self.declare_parameter('temp_low', 16.0)
        self.declare_parameter('humidity_high', 70.0)
        self.declare_parameter('light_low', 50.0)

        self._thresholds = Thresholds(
            temp_high=float(self.get_parameter('temp_high').value),
            temp_low=float(self.get_parameter('temp_low').value),
            humidity_high=float(self.get_parameter('humidity_high').value),
            light_low=float(self.get_parameter('light_low').value),
        )

        self._temperature = None
        self._humidity = None
        self._light = None

        self.create_subscription(
            Float32, '/home/temperature', self._on_temperature, 10)
        self.create_subscription(
            Float32, '/home/humidity', self._on_humidity, 10)
        self.create_subscription(
            Float32, '/home/light', self._on_light, 10)

        self.create_service(
            Trigger, '/home/get_status', self._on_get_status)
        self.get_logger().info(
            'Monitor started: temp %.1f-%.1fC, humidity < %.1f%%, '
            'light > %.1f lux' % (
                self._thresholds.temp_low, self._thresholds.temp_high,
                self._thresholds.humidity_high, self._thresholds.light_low))

    def _check_and_warn(self) -> None:
        if None in (self._temperature, self._humidity, self._light):
            return
        for warning in check_all(
                self._temperature, self._humidity, self._light,
                self._thresholds):
            self.get_logger().warn(warning)

    def _on_temperature(self, msg: Float32) -> None:
        self._temperature = msg.data
        self._check_and_warn()

    def _on_humidity(self, msg: Float32) -> None:
        self._humidity = msg.data
        self._check_and_warn()

    def _on_light(self, msg: Float32) -> None:
        self._light = msg.data
        self._check_and_warn()

    def _on_get_status(self, request, response):
        if None in (self._temperature, self._humidity, self._light):
            response.success = False
            response.message = 'No sensor data received yet.'
            return response
        warnings = check_all(
            self._temperature, self._humidity, self._light, self._thresholds)
        response.success = True
        response.message = build_status_summary(
            self._temperature, self._humidity, self._light, warnings)
        return response


def main(args=None) -> None:
    rclpy.init(args=args)
    node = Monitor()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
