#!/usr/bin/env python3
"""
Subscribe to desired velocity (cmd_vel_in) and LaserScan.
If the closest valid ray is within stop_distance, publish zero Twist on cmd_vel.
Otherwise forward the last desired command.
"""
from __future__ import annotations

import math
from typing import Optional

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from sensor_msgs.msg import LaserScan


class ObstacleStopNode(Node):
    def __init__(self):
        super().__init__("obstacle_stop")

        self.declare_parameter("stop_distance", 0.45)
        self.declare_parameter("scan_topic", "scan")
        self.declare_parameter("cmd_in", "cmd_vel_in")
        self.declare_parameter("cmd_out", "cmd_vel")

        stop_d = self.get_parameter("stop_distance").get_parameter_value().double_value
        scan_topic = self.get_parameter("scan_topic").get_parameter_value().string_value
        cmd_in = self.get_parameter("cmd_in").get_parameter_value().string_value
        cmd_out = self.get_parameter("cmd_out").get_parameter_value().string_value

        self.stop_distance = float(stop_d)
        self.last_cmd = Twist()
        self.last_scan: Optional[LaserScan] = None

        self.sub_cmd = self.create_subscription(Twist, cmd_in, self._cmd_cb, 10)
        self.sub_scan = self.create_subscription(LaserScan, scan_topic, self._scan_cb, 10)
        self.pub = self.create_publisher(Twist, cmd_out, 10)

        self.timer = self.create_timer(0.05, self._tick)

        self.get_logger().info(
            f"obstacle_stop: scan={scan_topic} in={cmd_in} out={cmd_out} "
            f"stop_distance={self.stop_distance} m"
        )

    def _cmd_cb(self, msg: Twist):
        self.last_cmd = msg

    def _scan_cb(self, msg: LaserScan):
        self.last_scan = msg

    def _min_forward_range(self, scan: LaserScan) -> Optional[float]:
        """Minimum range among valid readings (narrow fan already from SDF)."""
        rmin = scan.range_min
        rmax = scan.range_max
        valid = []
        for r in scan.ranges:
            if not math.isfinite(r):
                continue
            if rmin < r < rmax:
                valid.append(r)
        if not valid:
            return None
        return min(valid)

    def _tick(self):
        cmd = self.last_cmd
        scan = self.last_scan

        if scan is None:
            self.pub.publish(cmd)
            return

        d = self._min_forward_range(scan)
        if d is None:
            self.pub.publish(cmd)
            return

        if d < self.stop_distance:
            self.pub.publish(Twist())
            if cmd.linear.x != 0.0 or cmd.angular.z != 0.0:
                self.get_logger().warn(
                    f"Obstacle at {d:.2f} m — stopping (threshold {self.stop_distance:.2f} m)",
                    throttle_duration_sec=1.0,
                )
        else:
            self.pub.publish(cmd)


def main(args=None):
    rclpy.init(args=args)
    node = ObstacleStopNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
