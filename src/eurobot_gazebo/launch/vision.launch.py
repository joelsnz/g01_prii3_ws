"""Lanza ArUco y visual servoing tras eurobot_world y navigation."""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import GroupAction, IncludeLaunchDescription, SetEnvironmentVariable
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node, PushRosNamespace


def generate_launch_description():
    pkg_dir = get_package_share_directory('eurobot_gazebo')
    launch_dir = os.path.join(pkg_dir, 'launch')
    return LaunchDescription([
        SetEnvironmentVariable('ROS_DOMAIN_ID', '28'),
        GroupAction([
            PushRosNamespace('robot1'),
            Node(package='eurobot_gazebo', executable='aruco', output='screen'),
            Node(package='eurobot_gazebo', executable='vision', output='screen'),
        ]),
    ])
