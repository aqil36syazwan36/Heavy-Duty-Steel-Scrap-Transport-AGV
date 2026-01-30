import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node

def generate_launch_description():
    pkg_name = 'agv_bot'
    
    # 1. Include the Simulation (Gazebo + Robot)
    simulation_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([os.path.join(
            get_package_share_directory(pkg_name), 'launch', 'simulation.launch.py')])
    )

    # 2. SLAM Toolbox Node
    slam_params_file = os.path.join(get_package_share_directory(pkg_name), 'config', 'mapper_params_online_async.yaml')
    slam_toolbox_node = Node(
        package='slam_toolbox',
        executable='async_slam_toolbox_node',
        name='slam_toolbox',
        output='screen',
        parameters=[slam_params_file,
                    {'use_sim_time': True}]
    )

    # 3. RViz Node (AUTO-LOADS CONFIG)
    rviz_config_dir = os.path.join(get_package_share_directory(pkg_name), 'config', 'mapping.rviz')
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', rviz_config_dir],
        parameters=[{'use_sim_time': True}],
        output='screen'
    )

    return LaunchDescription([
        simulation_launch,
        slam_toolbox_node,
        rviz_node
    ])