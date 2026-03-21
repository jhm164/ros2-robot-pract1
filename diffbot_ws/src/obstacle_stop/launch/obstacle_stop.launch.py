"""Run obstacle_stop_node with common remaps (teleop -> cmd_vel_in, safe -> cmd_vel)."""
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription(
        [
            Node(
                package="obstacle_stop",
                executable="obstacle_stop_node",
                name="obstacle_stop",
                output="screen",
                parameters=[
                    {
                        "stop_distance": 0.45,
                        "scan_topic": "scan",
                        "cmd_in": "cmd_vel_in",
                        "cmd_out": "cmd_vel",
                    }
                ],
            ),
        ]
    )
