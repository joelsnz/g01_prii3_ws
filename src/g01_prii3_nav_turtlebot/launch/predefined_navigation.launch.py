import os
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, SetEnvironmentVariable
from launch.substitutions import PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare
from launch.launch_description_sources import PythonLaunchDescriptionSource

def generate_launch_description():
    gazebo_dir = PathJoinSubstitution([FindPackageShare('f1l3_gazebo'), 'launch'])
    rviz_dir = PathJoinSubstitution([FindPackageShare('turtlebot3_navigation2'), 'launch'])
    
    return LaunchDescription([
        SetEnvironmentVariable(
            name='TURTLEBOT3_MODEL',
            value='waffle'
        ),

        IncludeLaunchDescription(
            PythonLaunchDescriptionSource([
                PathJoinSubstitution([rviz_dir, 'navigation2.launch.py'])
            ]),
            launch_arguments={
                'use_sim_time': 'true',
                'map': os.path.expanduser('~/f1l3_sim.yaml') 
            }.items()
        ),

        IncludeLaunchDescription(
            PythonLaunchDescriptionSource([
                PathJoinSubstitution([gazebo_dir, 'f1l3_world.launch.py'])
            ])
        )
    ])