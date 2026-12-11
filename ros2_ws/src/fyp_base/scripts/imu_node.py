#!/usr/bin/env python3
"""MPU6050 IMU publisher -> sensor_msgs/Imu on /imu/data_raw.

Keep the robot STILL for ~2 s at startup: the gyro bias is calibrated then.
"""
import math
import struct
import time

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Imu
import smbus2

PWR_MGMT_1 = 0x6B
ACCEL_XOUT_H = 0x3B
G = 9.80665
ACC_LSB = 16384.0   # +-2g
GYRO_LSB = 131.0    # +-250 deg/s


class ImuNode(Node):
    def __init__(self):
        super().__init__('imu_node')
        self.declare_parameter('i2c_bus', 1)
        self.declare_parameter('address', 0x68)
        self.declare_parameter('rate', 50.0)
        self.declare_parameter('frame_id', 'imu_link')
        self.declare_parameter('calib_samples', 200)

        self.addr = self.get_parameter('address').value
        self.frame_id = self.get_parameter('frame_id').value
        self.bus = smbus2.SMBus(self.get_parameter('i2c_bus').value)
        self.bus.write_byte_data(self.addr, PWR_MGMT_1, 0)  # wake up
        time.sleep(0.1)

        self.gyro_bias = [0.0, 0.0, 0.0]
        self.calibrate(self.get_parameter('calib_samples').value)

        self.pub = self.create_publisher(Imu, 'imu/data_raw', 20)
        self.create_timer(1.0 / self.get_parameter('rate').value, self.tick)

    def read_raw(self):
        # One burst read: accel(6) temp(2) gyro(6), big-endian int16
        data = bytes(self.bus.read_i2c_block_data(self.addr, ACCEL_XOUT_H, 14))
        ax, ay, az, _, gx, gy, gz = struct.unpack('>7h', data)
        acc = [v / ACC_LSB * G for v in (ax, ay, az)]
        gyr = [math.radians(v / GYRO_LSB) for v in (gx, gy, gz)]
        return acc, gyr

    def calibrate(self, n):
        self.get_logger().info('Calibrating gyro bias - keep robot still...')
        s = [0.0, 0.0, 0.0]
        got = 0
        for _ in range(n):
            try:
                _, g = self.read_raw()
            except OSError:
                continue
            for i in range(3):
                s[i] += g[i]
            got += 1
            time.sleep(0.01)
        if got:
            self.gyro_bias = [v / got for v in s]
        self.get_logger().info(f'Gyro bias (rad/s): {self.gyro_bias}')

    def tick(self):
        try:
            acc, gyr = self.read_raw()
        except OSError as e:
            self.get_logger().warn(f'I2C read failed: {e}', throttle_duration_sec=2.0)
            return
        m = Imu()
        m.header.stamp = self.get_clock().now().to_msg()
        m.header.frame_id = self.frame_id
        m.orientation_covariance[0] = -1.0  # no orientation provided
        m.linear_acceleration.x, m.linear_acceleration.y, m.linear_acceleration.z = acc
        m.angular_velocity.x = gyr[0] - self.gyro_bias[0]
        m.angular_velocity.y = gyr[1] - self.gyro_bias[1]
        m.angular_velocity.z = gyr[2] - self.gyro_bias[2]
        m.angular_velocity_covariance = [
            4e-4, 0.0, 0.0, 0.0, 4e-4, 0.0, 0.0, 0.0, 4e-4]
        m.linear_acceleration_covariance = [
            0.04, 0.0, 0.0, 0.0, 0.04, 0.0, 0.0, 0.0, 0.04]
        self.pub.publish(m)


def main():
    rclpy.init()
    node = ImuNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    if rclpy.ok():  # the launch system's SIGINT may already have shut rclpy down
        rclpy.shutdown()


if __name__ == '__main__':
    main()
