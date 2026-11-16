import os
from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.substitutions import LaunchConfiguration, PythonExpression
from nav2_common.launch import RewrittenYaml
from launch_ros.descriptions import ComposableNode, ParameterFile
from launch.actions import DeclareLaunchArgument, GroupAction, SetEnvironmentVariable, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch_ros.actions import LoadComposableNodes, Node, PushROSNamespace, SetParameter
from launch.launch_description_sources import PythonLaunchDescriptionSource

def get_lifecycle_nodes(context):
    return (
        'controller_server',
        'planner_server',
        'behavior_server',
        'bt_navigator'
    )

def generate_launch_description() -> LaunchDescription:
    
    # Get the launch directory.
    bringup_dir = get_package_share_directory('path_planning')

    # Reference Arguments.
    namespace = LaunchConfiguration('namespace')
    #use_sim_time = LaunchConfigAsBool('use_sim_time')
    #autostart = LaunchConfigAsBool('autostart')
    use_sim_time = LaunchConfiguration('use_sim_time')
    autostart = LaunchConfiguration('autostart')
    params_file = LaunchConfiguration('params_file')
    #use_keepout_zones = LaunchConfigAsBool('use_keepout_zones')
    #use_speed_zones = LaunchConfigAsBool('use_speed_zones')
    #use_composition = LaunchConfigAsBool('use_composition')
    use_keepout_zones = LaunchConfiguration('use_keepout_zones')
    use_speed_zones = LaunchConfiguration('use_speed_zones')
    use_composition = LaunchConfiguration('use_composition')
    container_name = LaunchConfiguration('container_name')
    container_name_full = (namespace, '/', container_name)
    log_level = LaunchConfiguration('log_level')

    # Map fully qualified names to relative ones so the node's namespace can be prepended.
    remappings = [('/tf','tf'),('/tf_static','tf_static')]

    # Create temporary YAML files that include substitutions.
    param_substitutions = {
        'autostart':autostart,
        'default_nav_to_pose_bt_xml':os.path.join(bringup_dir, 'config', 'navigate_to_pose_w_replanning_and_recovery.xml'),
        'default_nav_through_poses_bt_xml':os.path.join(bringup_dir, 'config', 'navigate_through_poses_w_replanning_and_recovery.xml')
    }

    # This params are for global_costmap.
    yaml_substitutions = {
        'KEEPOUT_ZONE_ENABLED':use_keepout_zones,
        'SPEED_ZONE_ENABLED':use_speed_zones,
    }

    # RewrittenYaml: Adds namespace to the parameters file as a root key
    # Note: Make sure that all frames are correctly namespaced in the parameters file
    # Do not add namespace to topics in the parameters file, as they will be remapped
    # by the root key only if they are not prefixed with a forward slash.
    # e.g. 'map' will be remapped to '/<namespace>/map', but '/map' will not be remapped.
    # IMPORTANT: to make your yaml file dynamic you can refer to humble branch under
    # nav2_bringup/launch/bringup_launch.py to see how the parameters file is configured
    # using ReplaceString <robot_namespace>

    configured_params = ParameterFile(
        RewrittenYaml(
            source_file=params_file,
            root_key=namespace,
            param_rewrites=param_substitutions,
            convert_types=True,
        ),
        allow_substs=True
    )

    # Set logger to line buffering mode.
    stdout_linebuf_envvar = SetEnvironmentVariable(
        'RCUTILS_LOGGING_BUFFERED_STREAM', '1'
    )

    # Declare Arguments.
    declare_namespace_cmd = DeclareLaunchArgument(
        'namespace', default_value='', description='Top-level namespace'
    )

    declare_use_sim_time_cmd = DeclareLaunchArgument(
        'use_sim_time', default_value='True', description='Use simulation clock if true'
    )

    declare_params_file_cmd = DeclareLaunchArgument(
        'params_file',
        default_value=os.path.join(bringup_dir, 'config', 'navigation_launch.config.yaml'),
        description='Full path to the ROS2 parameters file in use for all launched nodes'
    )

    declare_autostart_cmd = DeclareLaunchArgument(
        'autostart', default_value='True', description='Automatically startup the nav2 stack'
    )

    declare_use_keepout_zones_cmd = DeclareLaunchArgument(
        'use_keepout_zones', default_value='False',
        description='Whether to enable keepout zones or not in global_costmap'
    )

    declare_use_speed_zones_cmd = DeclareLaunchArgument(
        'use_speed_zones', default_value='False',
        description='Whether to enable speed zones or not in global_costmap'
    )

    declare_use_composition_cmd = DeclareLaunchArgument(
        'use_composition', default_value='False',
        description='Use composed bringup if True'
    )

    declare_container_name_cmd = DeclareLaunchArgument(
        'container_name', default_value='nav2_container',
        description='Name of container that nodes will load in if use composition'
    )

    declare_log_level_cmd = DeclareLaunchArgument(
        'log_level', default_value='info', description='log level'
    )

    # If not using composition, spin these
    load_nodes = GroupAction(
        condition=IfCondition(PythonExpression(['not ', use_composition])),
        actions=[
            SetParameter('use_sim_time', use_sim_time),
            PushROSNamespace(namespace=namespace),
            Node(
                package='nav2_controller',
                executable='controller_server',
                name='controller_server',
                output='screen',
                parameters=[configured_params],
                arguments=['--ros-args', '--log-level', log_level],
                remappings=remappings
            ),
            Node(
                package='nav2_planner',
                executable='planner_server',
                name='planner_server',
                output='screen',
                parameters=[configured_params],
                arguments=['--ros-args', '--log-level', log_level],
                remappings=remappings
            ),
            Node(
                package='nav2_behaviors',
                executable='behavior_server',
                name='behavior_server',
                output='screen',
                parameters=[configured_params],
                arguments=['--ros-args', '--log-level', log_level],
                remappings=remappings
            ),
            Node(
                package='nav2_bt_navigator',
                executable='bt_navigator',
                name='bt_navigator',
                output='screen',
                parameters=[configured_params],
                arguments=['--ros-args', '--log-level', log_level],
                remappings=remappings
            ),
            Node(
                package='nav2_lifecycle_manager',
                executable='lifecycle_manager',
                name='lifecycle_manager_nav2',
                output='screen',
                parameters=[{
                    'use_sim_time':use_sim_time,
                    'autostart': True,
                    'node_names':[
                        'controller_server', 
                        'planner_server', 
                        'behavior_server', 
                        'bt_navigator',
                    ]
                }]
            )
        ]
    )
    
    # If using composition, spin these
    # load_composable_nodes = GroupAction(
    #     condition=IfCondition(use_composition),
    #     actions=[
    #         SetParameter('use_sim_time', use_sim_time),
    #         PushROSNamespace(namespace=namespace),
    #         LoadComposableNodes(
    #             target_container=container_name_full,
    #             composable_node_descriptions=[
    #                 ComposableNode(
    #                     package='nav2_controller',
    #                     plugin='nav2_controller/ControllerServer',
    #                     name='controller_server',
    #                     parameters=[configured_params],
    #                     remappings=remappings
    #                 ),
    #                 ComposableNode(
    #                     package='nav2_planner',
    #                     plugin='nav2_planner/PlannerServer',
    #                     name='planner_server',
    #                     parameters=[configured_params],
    #                     remappings=remappings
    #                 ),
    #                 ComposableNode(
    #                     package='nav2_behaviors',
    #                     plugin='behavior_server/BehaviorServer',
    #                     name='behavior_server',
    #                     parameters=[configured_params],
    #                     remappings=remappings
    #                 ),
    #                 ComposableNode(
    #                     package='nav2_bt_navigator',
    #                     plugin='nav2_bt_navigator/BtNavigator',
    #                     name='bt_navigator',
    #                     parameters=[configured_params],
    #                     remappings=remappings
    #                 )
    #             ]
    #         )
    #     ]
    # )

    # Create the launch description and populate.
    # This works as a collection of all Node, DeclareLaunchArgument, IncludeLaunchDescription, LogInfo. etc.
    ld = LaunchDescription()

    # Set environment variables
    ld.add_action(stdout_linebuf_envvar)

    # Declare the launch options
    ld.add_action(declare_namespace_cmd)
    ld.add_action(declare_use_sim_time_cmd)
    ld.add_action(declare_params_file_cmd)
    ld.add_action(declare_autostart_cmd)
    ld.add_action(declare_use_composition_cmd)
    ld.add_action(declare_container_name_cmd)
    ld.add_action(declare_use_keepout_zones_cmd)
    ld.add_action(declare_use_speed_zones_cmd)
    ld.add_action(declare_log_level_cmd)

    # Add the actions to launch all of the navigation nodes
    ld.add_action(load_nodes)

    # Launch localization launch file.
    localization_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                bringup_dir, 'launch', 'localization_launch.py'
            )
        ),
        launch_arguments={
            'use_sim_time':use_sim_time,
            'params_file':os.path.join(bringup_dir, 'config', 'localization_launch.config.yaml'),
        }.items()
    )
    ld.add_action(localization_launch)

    return ld