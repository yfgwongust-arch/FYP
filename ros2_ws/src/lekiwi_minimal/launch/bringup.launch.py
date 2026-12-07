import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    pkg_path = get_package_share_directory('lekiwi_minimal')
    urdf_file = os.path.join(pkg_path, 'urdf', 'fyp_robot.urdf')
    robot_description = {'robot_description': ParameterValue(Command(['cat ', urdf_file]), value_type=str)}

    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[robot_description]
    )

    controller_manager = Node(
        package='controller_manager',
        executable='ros2_control_node',
        parameters=[robot_description, os.path.join(pkg_path, 'config', 'controllers.yaml')],
        output='screen',
    )

    joint_state_spawner = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['joint_state_broadcaster', '-c', '/controller_manager'],
        output='screen',
    )

    base_controller_spawner = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['base_controller', '-c', '/controller_manager'],
        output='screen',
    )

    # IMU (MPU6050 on I2C bus 1) -> /imu/data_raw
    imu_node = Node(
        package='lekiwi_minimal',
        executable='imu_node.py',
        name='imu_node',
        output='screen',
    )

    # EKF: wheel odom + IMU gyro -> odom->base_footprint TF
    ekf_node = Node(
        package='robot_localization',
        executable='ekf_node',
        name='ekf_filter_node',
        output='screen',
        parameters=[os.path.join(pkg_path, 'config', 'ekf.yaml')],
    )

    # RPLidar C1
    lidar = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(
            get_package_share_directory('sllidar_ros2'), 'launch', 'sllidar_c1_launch.py')),
        launch_arguments={
            'serial_port': '/dev/ttyUSB0',
            'serial_baudrate': '460800',
            'frame_id': 'laser',
        }.items(),
    )

    # SLAM Toolbox (delayed so lidar / IMU calibration / TF are up first)
    slam = TimerAction(period=6.0, actions=[
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(
                get_package_share_directory('slam_toolbox'), 'launch', 'online_async_launch.py')),
            launch_arguments={
                'slam_params_file': os.path.join(pkg_path, 'config', 'slam_params.yaml'),
                'use_sim_time': 'false',
            }.items(),
        )
    ])

    return LaunchDescription([
        robot_state_publisher,
        controller_manager,
        joint_state_spawner,
        base_controller_spawner,
        imu_node,
        ekf_node,
        lidar,
        slam,
    ])
