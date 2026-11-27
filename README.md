# ROS 2 Smart Home Robot

A simulated smart-home monitoring robot for **ROS 2 Jazzy** (Python, `rclpy`).
It runs entirely without hardware: one node simulates temperature, humidity
and light sensors, and a second node watches the readings and warns about
unsafe conditions.

Instructor: Moon

## What it does

- `sensor_simulator` — publishes simulated sensor readings at 1 Hz with
  realistic slow drift (sine wave) plus Gaussian noise:
  - `/home/temperature` (`std_msgs/Float32`, °C)
  - `/home/humidity` (`std_msgs/Float32`, %)
  - `/home/light` (`std_msgs/Float32`, lux)
- `monitor` — subscribes to all three topics and logs a warning when:
  - temperature > 28 °C or < 16 °C
  - humidity > 70 %
  - light < 50 lux
- `/home/get_status` (`std_srvs/Trigger`) — returns a one-line summary of
  the latest readings and any active warnings.

## Prerequisites

- Ubuntu 24.04
- ROS 2 Jazzy (`ros-jazzy-ros-base` or `ros-jazzy-desktop`)
- `colcon` (`python3-colcon-common-extensions`)
- Python 3.12+

Or skip the host install and use the provided `Dockerfile`.

## Build

```bash
# from the workspace root (this repo)
colcon build
source install/setup.bash
```

## Run

```bash
ros2 launch smart_home_robot smart_home.launch.py
```

In a second terminal:

```bash
# watch the readings
ros2 topic echo /home/temperature
ros2 topic echo /home/humidity
ros2 topic echo /home/light

# ask the monitor for a status summary
ros2 service call /home/get_status std_srvs/srv/Trigger
```

## Configuration

All thresholds and base values live in
`src/smart_home_robot/config/params.yaml` and can be overridden at
launch time:

```bash
ros2 launch smart_home_robot smart_home.launch.py \
  -p monitor:="{temp_high: 30.0, temp_low: 15.0}"
```

| Parameter | Default | Meaning |
| --- | --- | --- |
| `base_temperature` | 22.0 | Drift centre, °C |
| `base_humidity` | 45.0 | Drift centre, % |
| `base_light` | 300.0 | Drift centre, lux |
| `publish_rate` | 1.0 | Sensor publish rate, Hz |
| `temp_high` / `temp_low` | 28.0 / 16.0 | Temperature warning limits, °C |
| `humidity_high` | 70.0 | Humidity warning limit, % |
| `light_low` | 50.0 | Light warning limit, lux |

## Topics and services

| Name | Type | Direction | Description |
| --- | --- | --- | --- |
| `/home/temperature` | `std_msgs/Float32` | published | Simulated temperature, °C |
| `/home/humidity` | `std_msgs/Float32` | published | Simulated humidity, % |
| `/home/light` | `std_msgs/Float32` | published | Simulated light level, lux |
| `/home/get_status` | `std_srvs/Trigger` | service | One-line status summary |

## Tests

The threshold-checking and simulation math are pure functions with no ROS
dependency, so the tests run with plain pytest — no ROS 2 needed:

```bash
python3 -m pytest src/smart_home_robot/test/test_nodes.py -v
```

## Docker

```bash
docker build -t ros2-smart-home-robot .
docker run --rm -it ros2-smart-home-robot
```

## Layout

```
.
├── Dockerfile
├── README.md
└── src/
    └── smart_home_robot/
        ├── package.xml
        ├── setup.py
        ├── setup.cfg
        ├── config/params.yaml
        ├── launch/smart_home.launch.py
        ├── resource/smart_home_robot
        ├── smart_home_robot/
        │   ├── __init__.py
        │   ├── monitor.py
        │   ├── sensor_simulator.py
        │   ├── simulation.py
        │   └── thresholds.py
        └── test/test_nodes.py
```

## License

MIT — see `LICENSE`.
