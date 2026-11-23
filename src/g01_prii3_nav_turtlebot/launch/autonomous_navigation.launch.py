import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    IncludeLaunchDescription,
    SetEnvironmentVariable,
    TimerAction,
)
from launch.substitutions import LaunchConfiguration
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node

# Asegurar variables de entorno requeridas a nivel de proceso
os.environ['TURTLEBOT3_MODEL'] = 'waffle_pi'
models_dir = os.path.expanduser('~/.gazebo/models')
current_gazebo_models = os.environ.get('GAZEBO_MODEL_PATH', '')
if models_dir not in current_gazebo_models:
    os.environ['GAZEBO_MODEL_PATH'] = f"{models_dir}:{current_gazebo_models}" if current_gazebo_models else models_dir


def generate_launch_description():
    default_map = os.path.expanduser('~/f1l3_sim.yaml')
    use_sim_time = LaunchConfiguration('use_sim_time')
    map_path = LaunchConfiguration('map')

    gazebo_pkg_dir = get_package_share_directory('f1l3_gazebo')
    nav2_pkg_dir = get_package_share_directory('turtlebot3_navigation2')
    params_file = os.path.join(nav2_pkg_dir, 'param', 'humble', 'waffle_pi.yaml')

    set_tb3_model = SetEnvironmentVariable(
        name='TURTLEBOT3_MODEL',
        value='waffle_pi'
    )
    set_gazebo_models = SetEnvironmentVariable(
        name='GAZEBO_MODEL_PATH',
        value=os.environ['GAZEBO_MODEL_PATH']
    )

    # 1. Gazebo world (arranque inmediato)
    gazebo_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(gazebo_pkg_dir, 'launch', 'f1l3_world.launch.py')
        ),
        launch_arguments={'use_sim_time': use_sim_time}.items()
    )

    # 2. Navigation 2 y RViz (arranque retrasado 5s para que Gazebo publique /clock y el robot esté listo)
    nav2_launch = TimerAction(
        period=5.0,
        actions=[
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(
                    os.path.join(nav2_pkg_dir, 'launch', 'navigation2.launch.py')
                ),
                launch_arguments={
                    'use_sim_time': use_sim_time,
                    'map': map_path,
                    'params_file': params_file,
                }.items()
            )
        ]
    )

    # 3. Nodo autonomous_navigation (arranque retrasado 7s para sincronizarse con AMCL y Nav2)
    autonomous_nav_node = TimerAction(
        period=7.0,
        actions=[
            Node(
                package='g01_prii3_nav_turtlebot',
                executable='autonomous_navigation',
                name='autonomous_navigation',
                output='screen',
                parameters=[{'use_sim_time': True}],
            )
        ]
    )

    return LaunchDescription([
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='true',
            description='Use simulation (Gazebo) clock if true'
        ),
        DeclareLaunchArgument(
            'map',
            default_value=default_map,
            description='Full path to map yaml file'
        ),
        set_tb3_model,
        set_gazebo_models,
        gazebo_launch,
        nav2_launch,
        autonomous_nav_node,
    ])
