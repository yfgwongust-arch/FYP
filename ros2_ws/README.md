# LeKiwi ROS 2 workspace

3-wheel omni robot (LeKiwi) with RPLidar C1, MPU6050 IMU, EKF (wheel odom + gyro) and slam_toolbox.

## Dependencies (on the Pi)
```
sudo apt install ros-$ROS_DISTRO-robot-localization ros-$ROS_DISTRO-slam-toolbox
pip install smbus2
```
Also needs `sllidar_ros2` and the `sts_hardware_interface` / `omni_wheel_drive_controller` packages in the workspace.

## Build & run
```
cd ~/lekiwi_minimal_ws
colcon build --symlink-install
source install/setup.bash
ros2 launch lekiwi_minimal bringup.launch.py   # base + IMU + EKF + lidar + SLAM
```
Keep the robot still for ~2 s at startup (IMU gyro calibration).

## Teleop
```
ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -p stamped:=true -r cmd_vel:=/base_controller/cmd_vel
```
Straight backward is `,` (`m` is backward + turn).
