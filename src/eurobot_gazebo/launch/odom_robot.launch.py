"""Ejecuta el nodo odom del paquete en un robot con Nav2 activo."""

from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(
            package='eurobot_gazebo',
            executable='odom',
            output='screen',
        ),
    ])
