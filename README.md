
# Clone Repository
```bash
git clone git@github.com:harshtewari0/hand-tracking-ros2.git
cd hand-tracking-ros2
```

---

# Build Docker Image

Build the container with ROS2, MediaPipe and OpenCV.

```bash
docker build -t teleop_rgb:humble .
```

---

# Run Container

Run the container with webcam access and ROS networking.

```bash
docker run -it --rm \
--network host \
--device=/dev/video0:/dev/video0 \
-v $(pwd)/dextrous_ws:/ws \
teleop_rgb:humble
```

---

# Build ROS Workspace

Inside the container:

```bash
source /opt/ros/humble/setup.bash
cd /ws
colcon build --symlink-install
source install/setup.bash
```

---

# Run Hand Tracking Node

```bash
ros2 run teleop_rgb tracking_node
```
