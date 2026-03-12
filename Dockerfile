FROM ros:humble

ENV DEBIAN_FRONTEND=noninteractive
SHELL ["/bin/bash", "-c"]

RUN apt-get update && apt-get install -y \
    python3-pip \
    python3-opencv \
    python3-colcon-common-extensions \
    ros-humble-sensor-msgs \
    ros-humble-rclpy \
    && rm -rf /var/lib/apt/lists/*

RUN pip3 install --no-cache-dir numpy mediapipe==0.10.21

WORKDIR /ws

CMD ["bash"]
