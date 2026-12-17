from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, GroupAction, SetEnvironmentVariable
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node, PushRosNamespace


def generate_launch_description():
    namespace = LaunchConfiguration('namespace')

    return LaunchDescription([
        SetEnvironmentVariable('ROS_DOMAIN_ID', '28'),
        DeclareLaunchArgument('namespace', default_value='robot1'),
        GroupAction([
            PushRosNamespace(namespace),
            Node(
                package='eurobot_gazebo',
                executable='vision',
                name='vision_servoing',
                output='screen',
                # ArUco topics remain shared/global; velocity is isolated per robot.
                remappings=[('/cmd_vel', 'cmd_vel')],
            ),
        ]),
    ])
