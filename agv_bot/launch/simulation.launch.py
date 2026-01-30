import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
import xacro

def generate_launch_description():
    pkg_name = 'agv_bot'
    
    # 1. Process the URDF file
    xacro_file = os.path.join(get_package_share_directory(pkg_name), 'urdf', 'my_agv.urdf.xacro')
    doc = xacro.process_file(xacro_file)
    robot_desc = doc.toxml()

    # 2. Gazebo World
    world_file = os.path.join(get_package_share_directory(pkg_name), 'worlds', 'factory.world')
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([os.path.join(
            get_package_share_directory('gazebo_ros'), 'launch', 'gazebo.launch.py')]),
        launch_arguments={'world': world_file}.items()
    )

    # 3. Robot State Publisher (Publishes TF)
    node_robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[{'robot_description': robot_desc,
                     'use_sim_time': True}]
    )

    # 4. Spawn the robot in Gazebo
    spawn_entity = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=['-topic', 'robot_description',
                   '-entity', 'my_agv',
                   '-z', '0.1'],
        output='screen'
    )

    # NOTE: I removed RViz from here so it doesn't open twice!

    return LaunchDescription([
        gazebo,
        node_robot_state_publisher,
        spawn_entity
    ])