# LeKiwi ROS 2 workspace (`fyp_base`)

3-wheel omni robot (LeKiwi / RÅSKOG trolley) with RPLidar C1, MPU6050 IMU, EKF (`wheel vx/vy + IMU gyro z`), `slam_toolbox`, and `Nav2`.

## Dependencies (on the Pi)
```bash
sudo apt install ros-$ROS_DISTRO-robot-localization ros-$ROS_DISTRO-slam-toolbox ros-$ROS_DISTRO-navigation2 ros-$ROS_DISTRO-nav2-bringup
pip install smbus2
```
Also needs `sllidar_ros2` and `sts_hardware_interface` / `omni_wheel_drive_controller` sourced in the environment.

## Build
```bash
cd ~/fyp_ws
colcon build --symlink-install
source install/setup.bash
```

## 1. SLAM Mapping Mode
```bash
ros2 launch fyp_base bringup.launch.py   # base + IMU + EKF + lidar + SLAM
```
Keep the robot still for ~2 s at startup (IMU gyro calibration).

Save a timestamped map:
```bash
mkdir -p ~/fyp_ws/maps
ros2 run nav2_map_server map_saver_cli -f ~/fyp_ws/maps/home_$(date +%Y%m%d_%H%M) --ros-args -p map_subscribe_transient_local:=true -p map_saver_timeout:=10.0
```

## 2. Autonomous Navigation Mode (Nav2 + AMCL)
```bash
ros2 launch fyp_base nav2.launch.py
# Or specify another map:
ros2 launch fyp_base nav2.launch.py map:=/home/eric148/fyp_ws/maps/my_map.yaml
```
On the remote VM / PC (with matching `ROS_DOMAIN_ID` and `chrony` synced):
```bash
rviz2 -d /opt/ros/jazzy/share/nav2_bringup/rviz/nav2_default_view.rviz
```

## Teleop
```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -p stamped:=true -r cmd_vel:=/base_controller/cmd_vel
```
Straight backward is `,` (`m` is backward + turn).
