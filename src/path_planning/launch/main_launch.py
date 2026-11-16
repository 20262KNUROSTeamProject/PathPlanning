import os
from launch import LaunchDescription
from launch.conditions import IfCondition
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction, RegisterEventHandler, EmitEvent
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.substitutions import FindPackageShare
from launch_ros.actions import Node
from launch.event_handlers import OnProcessExit
from launch.events import Shutdown

package_name = 'path_planning'

def launch_setup(context, *args, **kwargs):

    # Initialize Arguments
    nodes = []

    map_name = LaunchConfiguration("map")
    use_sim_time = LaunchConfiguration("use_sim_time")
    launch_rviz = LaunchConfiguration("launch_rviz")

    map_file_path = os.path.join(
        FindPackageShare(package_name), 'map', f'{map_name}.yaml'
    )

    if use_sim_time == 'true':
        nav2_params = os.path.join(
            FindPackageShare(package_name), 'config', 'nav2_params_sim.yaml'
        )
    else:
        nav2_params = None

    if launch_rviz == 'true':
        rviz_config_file = os.path.join(
            FindPackageShare(package_name), 'rviz', 'path_planning.rviz'
        )

        # Launch rviz
        start_rviz_cmd = Node(
            package='rviz2',
            executable='rviz2',
            arguments=['-d', rviz_config_file],
            output='screen',
            parameters=[{'use_sim_time':use_sim_time}],
            remappings=[
                ('/tf','tf'),
                ('/tf_static','tf_static')
            ],
        )

        exit_event_handler = RegisterEventHandler(
            event_handler=OnProcessExit(
                target_action=start_rviz_cmd,
                on_exit=EmitEvent(event=Shutdown(reason='rviz exited'))
            ),
        )

    slam_toolbox = Node(
        package='slam_toolbox',
        executable='localization_slam_toolbox_node',
        name='slam_toolbox',
        output='screen',
        parameters=[nav2_params]
    )

    

    return nodes

def generate_launch_description():
    declared_arguments = []

    declared_arguments.append(
        DeclareLaunchArgument(
            "map",
            default_value="example",
            description="Name of map file to load."
        )
    )

    declared_arguments.append(
        DeclareLaunchArgument(
            "use_sim_time",
            default_value='true',
            description="Use simulation clock if true."
        )
    )

    declared_arguments.append(
        DeclareLaunchArgument(
            "launch_rviz",
            default_value='true',
            description="Set this value to true to launch RViz."
        )
    )

    return LaunchDescription(declared_arguments + [OpaqueFunction(function=launch_setup)])