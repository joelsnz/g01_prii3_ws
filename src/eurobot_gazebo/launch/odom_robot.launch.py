"""Ejecuta el nodo odom del paquete en un robot con Nav2 activo."""

from launch import LaunchDescription
from launch.actions import SetEnvironmentVariable
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        SetEnvironmentVariable('ROS_DOMAIN_ID', '228'),
        Node(
            package='eurobot_gazebo',
            executable='odom',
            output='screen',
        ),
    ])
