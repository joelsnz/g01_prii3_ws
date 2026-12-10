from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from ament_index_python.packages import get_package_share_directory
import os


def generate_launch_description():
    eurobot_share = get_package_share_directory('eurobot_gazebo')

    # Hardware bringup provided by the JetBot installation.
    jetbot_launch = os.path.join(
        get_package_share_directory('jetbot_pro_ros2'),
        'launch',
        'jetbot.py'
    )
    navigation_launch = os.path.join(eurobot_share, 'launch', 'navigation.launch.py')

    param_file = LaunchConfiguration('params_file')
    map_file = LaunchConfiguration('map')
    run_odom = LaunchConfiguration('run_odom')
    rviz = LaunchConfiguration('rviz')
    initial_x = LaunchConfiguration('initial_x')
    initial_y = LaunchConfiguration('initial_y')
    initial_yaw = LaunchConfiguration('initial_yaw')

    return LaunchDescription([
        DeclareLaunchArgument(
            'params_file',
            default_value=os.path.join(eurobot_share, 'config', 'nav2_params.yaml'),
            description='Parámetros Nav2 Eurobot sin AMCL ni sensores lidar'),
        DeclareLaunchArgument(
            'map',
            default_value=os.path.join(eurobot_share, 'maps', 'eurobot.yaml'),
            description='Mapa del tablero en coordenadas del frame map'),
        DeclareLaunchArgument(
            'run_odom', default_value='false',
            description='Lanzar el nodo que envía la secuencia de objetivos'),
        DeclareLaunchArgument(
            'rviz', default_value='false',
            description='Abrir RViz en el Jetson; desactivado para usar RViz remoto'),
        DeclareLaunchArgument(
            'initial_x', default_value='1.5',
            description='Coordenada x inicial del robot en map (m)'),
        DeclareLaunchArgument(
            'initial_y', default_value='1.0',
            description='Coordenada y inicial del robot en map (m)'),
        DeclareLaunchArgument(
            'initial_yaw', default_value='3.14159',
            description='Orientación inicial del robot en map (rad)'),

        IncludeLaunchDescription(PythonLaunchDescriptionSource(jetbot_launch)),
        IncludeLaunchDescription(PythonLaunchDescriptionSource(navigation_launch),
            launch_arguments={
                'map': map_file,
                'use_sim_time': 'false',
                'params_file': param_file,
                # Sin localizador externo, fijamos map->odom a la pose de inicio.
                'localization': 'true',
                'initial_x': initial_x,
                'initial_y': initial_y,
                'initial_yaw': initial_yaw,
                'rviz': rviz,
            }.items()),
        Node(
            package='eurobot_gazebo', executable='odom', name='autonomous_navigation',
            output='screen', condition=IfCondition(run_odom),
            parameters=[{'use_sim_time': False}],
        ),
    ])
