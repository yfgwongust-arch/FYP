cmake_minimum_required(VERSION 3.8)
project(fyp_base)

find_package(ament_cmake REQUIRED)

install(
  DIRECTORY config launch urdf meshes
  DESTINATION share/${PROJECT_NAME}
)

install(
  PROGRAMS scripts/imu_node.py
  DESTINATION lib/${PROJECT_NAME}
)

ament_package()