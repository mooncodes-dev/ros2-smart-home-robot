# ROS 2 Jazzy image with the smart-home robot workspace built.
FROM ros:jazzy-ros-base

SHELL ["/bin/bash", "-c"]

# colcon and test tooling
RUN apt-get update && apt-get install -y --no-install-recommends \
        python3-colcon-common-extensions \
        python3-pytest \
    && rm -rf /var/lib/apt/lists/*

# Copy the workspace (repo root is the colcon workspace root)
WORKDIR /opt/ros2_smart_home
COPY src/ ./src/

# Build and make the workspace available in every shell
RUN source /opt/ros/jazzy/setup.bash \
    && colcon build --symlink-install \
    && echo "source /opt/ros2_smart_home/install/setup.bash" >> /root/.bashrc

# Run both nodes via the launch file
CMD ["bash", "-c", "source /opt/ros/jazzy/setup.bash && source /opt/ros2_smart_home/install/setup.bash && ros2 launch smart_home_robot smart_home.launch.py"]
