import os
from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, GroupAction, IncludeLaunchDescription
from launch.conditions import IfCondition, UnlessCondition
from launch.substitutions import LaunchConfiguration
from nav2_common.launch import HasNodeParams, RewrittenYaml
from launch_ros.descriptions import ParameterFile
from launch_ros.actions import Node, PushROSNamespace, SetParameter, SetRemap
from launch.launch_description_sources import PythonLaunchDescriptionSource

def get_lifecycle_nodes(context):
    return ('map_saver',)

def generate_launch_description() -> LaunchDescription:

    # Input parameters declaration
    namespace = LaunchConfiguration('namespace')
    params_file = LaunchConfiguration('params_file')
    #use_sim_time = LaunchConfigAsBool('use_sim_time')
    use_sim_time = LaunchConfiguration('use_sim_time')
    log_level = LaunchConfiguration('log_level')

    # Variables
    # Getting directories and launch files
    bringup_dir = get_package_share_directory('path_planning')
    slam_toolbox_dir = get_package_share_directory('slam_toolbox')
    slam_launch_file = os.path.join(slam_toolbox_dir, 'launch', 'online_sync_launch.py')

    # Create temporary yaml files that include substitutions
    configured_params = ParameterFile(
        RewrittenYaml(
            source_file=params_file,
            root_key=namespace,
            param_rewrites={},
            convert_types=True
        ),
        allow_substs=True
    )

    # Declare the launch arguments
    declare_namespace_cmd = DeclareLaunchArgument(
        'namespace', default_value='', description='Top-level namespace'
    )

    declare_params_file_cmd = DeclareLaunchArgument(
        'params_file',
        default_value=os.path.join(bringup_dir,'config','slam_launch.config.yaml')
    )

    declare_use_sim_time_cmd = DeclareLaunchArgument(
        'use_sim_time', default_value='True', description='Use simulation clock if true'
    )

    declare_log_level_cmd = DeclareLaunchArgument(
        'log_level', default_value='info', description='log level'
    )

    # Nodes launching commands (map_saver)
    start_map_server = GroupAction(
        actions=[
            PushROSNamespace(namespace),
            SetParameter('use_sim_time', use_sim_time),
            Node(
                package='nav2_map_server',
                executable='map_saver_server',
                name='map_saver',
                output='screen',
                arguments=['--ros-args', '--log-level', log_level],
                parameters=[configured_params]
            ),
            # Node(
            #     package='nav2_lifecycle_manager',
            #     executable='lifecycle_manager',
            #     name='lifecycle_manager_map_saver',
            #     output='screen',
            #     parameters=[{
            #         'use_sim_time':use_sim_time,
            #         'autostart': True,
            #         'node_names': ['map_saver']
            #     }]
            # )
        ]
    )

    # If the provided param file doesn't have slam_toolbox params, we must remove the 'params_file'
    # LaunchConfiguration, or it will be passed automatically to slam_toolbox and will not load
    # the default file
    has_slam_toolbox_params = HasNodeParams(
        source_file=params_file, node_name='slam_toolbox'
    )

    start_slam_toolbox_cmd = GroupAction(
        actions=[
            PushROSNamespace(namespace=namespace),
            # Remapping required to have a slam session subscribe & publish in optional namespaces
            SetRemap(src='/scan', dst='scan'),
            SetRemap(src='/tf', dst='tf'),
            SetRemap(src='/tf_static', dst='tf_static'),
            SetRemap(src='/map', dst='map'),

            # If params_file has no slam_toolbox params
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(slam_launch_file),
                launch_arguments={'use_sim_time': use_sim_time}.items(),
                condition=UnlessCondition(has_slam_toolbox_params),
            ),

            # If params_file has slam_toolbox params
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(slam_launch_file),
                launch_arguments={'use_sim_time': use_sim_time,
                                  'slam_params_file': params_file}.items(),
                condition=IfCondition(has_slam_toolbox_params),
            )
        ]
    )

    ld = LaunchDescription()

    # Declare the launch options
    ld.add_action(declare_namespace_cmd)
    ld.add_action(declare_params_file_cmd)
    ld.add_action(declare_use_sim_time_cmd)
    ld.add_action(declare_log_level_cmd)

    # Running Map Saver Server
    ld.add_action(start_map_server)

    # Running SLAM toolbox
    ld.add_action(start_slam_toolbox_cmd)

    rviz_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                bringup_dir, 'launch', 'rviz_launch.py'
            )
        ),
        launch_arguments={'use_sim_time':use_sim_time}.items(),
    )
    ld.add_action(rviz_launch)

    return ld