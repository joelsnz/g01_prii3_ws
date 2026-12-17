from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from ament_index_python.packages import get_package_share_directory
import os


def generate_launch_description():
    # Paths to the launch files and the map installed with this package.
    pkg_eurobot = get_package_share_directory('eurobot_gazebo')
    jetbot_launch = os.path.join(
        get_package_share_directory('jetbot_pro_ros2'),
        'launch',
        'jetbot.py'
    )
    nav2_launch = os.path.join(
        get_package_share_directory('nav2_bringup'),
        'launch',
        'bringup_launch.py',
    )

    param_file = LaunchConfiguration(
        'params_file',
        default=os.path.join(
            get_package_share_directory('jetbot_pro_ros2'),
            'param',
            'nav.yaml'))       

    map_file = LaunchConfiguration('map')
    autostart = LaunchConfiguration('autostart')

    return LaunchDescription([
        DeclareLaunchArgument(
            'map',
            default_value=os.path.join(pkg_eurobot, 'maps', 'eurobot.yaml'),
            description='Mapa Eurobot instalado con eurobot_gazebo'),
        DeclareLaunchArgument(
            'autostart',
            default_value='true',
            description='Activar automáticamente los nodos lifecycle de Nav2'),
        IncludeLaunchDescription(PythonLaunchDescriptionSource(jetbot_launch)),
        IncludeLaunchDescription(PythonLaunchDescriptionSource(nav2_launch),
            launch_arguments={
                'map': map_file,
                'use_sim_time': 'False',
                'autostart': autostart,
                'params_file': param_file,
                # 'log_level': "debug"
                }.items()),
    ])
