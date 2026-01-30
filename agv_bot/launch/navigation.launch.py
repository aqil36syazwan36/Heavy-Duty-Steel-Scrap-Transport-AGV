import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():
    pkg_name = 'agv_bot'
    pkg_share = get_package_share_directory(pkg_name)
    nav2_share = get_package_share_directory('nav2_bringup')

    # Paths
    default_map_path = os.path.join(pkg_share, 'maps', 'map.yaml')
    default_params_path = os.path.join(pkg_share, 'config', 'nav2_params.yaml')
    default_rviz_path = os.path.join(pkg_share, 'config', 'nav2.rviz')
    nav2_launch_file = os.path.join(nav2_share, 'launch', 'bringup_launch.py')

    # Arguments
    map_arg = DeclareLaunchArgument(
        'map',
        default_value=default_map_path,
        description='Full path to map yaml file to load'
    )

    params_arg = DeclareLaunchArgument(
        'params_file',
        default_value=default_params_path,
        description='Full path to the ROS2 parameters file to use'
    )

    rviz_arg = DeclareLaunchArgument(
        'rviz_config',
        default_value=default_rviz_path,
        description='Full path to the Rviz config file to use'
    )

    sim_time_arg = DeclareLaunchArgument(
        'use_sim_time',
        default_value='true',
        description='Use simulation (Gazebo) clock if true'
    )

    # Include Nav2 Launch
    nav2_bringup = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(nav2_launch_file),
        launch_arguments={
            'map': LaunchConfiguration('map'),
            'params_file': LaunchConfiguration('params_file'),
            'use_sim_time': LaunchConfiguration('use_sim_time'),
            'autostart': 'true'
        }.items()
    )

    # Launch Rviz with Nav2 Configuration and Sim Time
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', LaunchConfiguration('rviz_config')],
        parameters=[{'use_sim_time': LaunchConfiguration('use_sim_time')}], # <--- IMPORTANT FIX
        output='screen'
    )

    return LaunchDescription([
        map_arg,
        params_arg,
        rviz_arg,
        sim_time_arg,
        nav2_bringup,
        rviz_node
    ])