import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    GroupAction,
    IncludeLaunchDescription,
    SetRemap,
    SetEnvironmentVariable,
)
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    pkg_eurobot = get_package_share_directory('eurobot_gazebo')
    pkg_jetbot = get_package_share_directory('jetbot_pro_ros2')
    pkg_nav2 = get_package_share_directory('nav2_bringup')

    jetbot_launch = os.path.join(pkg_jetbot, 'launch', 'jetbot.py')
    nav2_launch = os.path.join(pkg_nav2, 'launch', 'navigation_launch.py')
    default_map = os.path.join(pkg_eurobot, 'maps', 'eurobot.yaml')
    default_params = os.path.join(pkg_eurobot, 'config', 'nav2_odom_params.yaml')

    map_file = LaunchConfiguration('map')
    params_file = LaunchConfiguration('params_file')
    initial_x = LaunchConfiguration('initial_x')
    initial_y = LaunchConfiguration('initial_y')
    initial_yaw = LaunchConfiguration('initial_yaw')
    domain_id = LaunchConfiguration('domain_id')
    cmd_vel_topic = LaunchConfiguration('cmd_vel_topic')

    return LaunchDescription([
        DeclareLaunchArgument('domain_id', default_value='228'),
        DeclareLaunchArgument(
            'cmd_vel_topic', default_value='/cmd_vel',
            description='Tópico de velocidad que consume el driver del JetBot'),
        SetEnvironmentVariable('ROS_DOMAIN_ID', domain_id),
        DeclareLaunchArgument('map', default_value=default_map),
        DeclareLaunchArgument('params_file', default_value=default_params),
        DeclareLaunchArgument(
            'initial_x', default_value='1.5',
            description='Posición inicial del robot en map, en metros'),
        DeclareLaunchArgument(
            'initial_y', default_value='1.0',
            description='Posición inicial del robot en map, en metros'),
        DeclareLaunchArgument(
            'initial_yaw', default_value='0.0',
            description='Orientación inicial del robot en map, en radianes'),

        # Driver JetBot: publica odometría y recibe los comandos de velocidad.
        GroupAction([
            SetRemap(src='/cmd_vel', dst=cmd_vel_topic),
            SetRemap(src='cmd_vel', dst=cmd_vel_topic),
            IncludeLaunchDescription(PythonLaunchDescriptionSource(jetbot_launch)),
        ]),

        # Mapa estático del tablero.
        Node(
            package='nav2_map_server',
            executable='map_server',
            name='map_server',
            output='screen',
            parameters=[{
                'yaml_filename': map_file,
                'use_sim_time': False,
            }],
        ),
        Node(
            package='nav2_lifecycle_manager',
            executable='lifecycle_manager',
            name='lifecycle_manager_map',
            output='screen',
            parameters=[{
                'use_sim_time': False,
                'autostart': True,
                'node_names': ['map_server'],
            }],
        ),

        # Sin AMCL ni lidar: alinea el frame map con la odometría al iniciar.
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='map_to_odom',
            output='screen',
            arguments=[
                '--x', initial_x,
                '--y', initial_y,
                '--z', '0.0',
                '--roll', '0.0',
                '--pitch', '0.0',
                '--yaw', initial_yaw,
                '--frame-id', 'map',
                '--child-frame-id', 'odom',
            ],
        ),

        # Nav2 de navegación únicamente. La configuración no carga capas de scan.
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(nav2_launch),
            launch_arguments={
                'use_sim_time': 'false',
                'autostart': 'true',
                'params_file': params_file,
            }.items(),
        ),
    ])
