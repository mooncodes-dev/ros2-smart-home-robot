"""Launch the smart-home robot: sensor simulator + monitor."""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    pkg_share = get_package_share_directory('smart_home_robot')
    params_file = os.path.join(pkg_share, 'config', 'params.yaml')

    sensor_simulator = Node(
        package='smart_home_robot',
        executable='sensor_simulator',
        name='sensor_simulator',
        parameters=[params_file],
        output='screen',
    )
    monitor = Node(
        package='smart_home_robot',
        executable='monitor',
        name='monitor',
        parameters=[params_file],
        output='screen',
    )

    return LaunchDescription([sensor_simulator, monitor])
