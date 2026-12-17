import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    GroupAction,
    IncludeLaunchDescription,
    SetEnvironmentVariable,
)
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import SetRemap


def generate_launch_description():
    jetbot_launch = os.path.join(
        get_package_share_directory('jetbot_pro_ros2'),
        'launch',
        'jetbot.py',
    )
    cmd_vel_topic = LaunchConfiguration('cmd_vel_topic')

    return LaunchDescription([
        SetEnvironmentVariable('ROS_DOMAIN_ID', '28'),
        DeclareLaunchArgument(
            'cmd_vel_topic',
            default_value='/robot1/cmd_vel',
            description='Tópico de velocidad que consume el driver'),
        GroupAction([
            SetRemap(src='/cmd_vel', dst=cmd_vel_topic),
            SetRemap(src='cmd_vel', dst=cmd_vel_topic),
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(jetbot_launch)),
        ]),
    ])
