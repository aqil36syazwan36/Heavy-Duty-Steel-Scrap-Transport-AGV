import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction, ExecuteProcess, RegisterEventHandler
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node

def generate_launch_description():
    pkg_name = 'agv_bot'
    pkg_share = get_package_share_directory(pkg_name)

    # 1. Launch Simulation (Gazebo + Robot)
    simulation_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_share, 'launch', 'simulation.launch.py')
        )
    )

    # 2. Launch Navigation (Nav2 + RViz)
    # We delay this by 5 seconds to ensure Gazebo is ready
    navigation_launch = TimerAction(
        period=5.0,
        actions=[
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(
                    os.path.join(pkg_share, 'launch', 'navigation.launch.py')
                ),
                launch_arguments={'use_sim_time': 'true'}.items()
            )
        ]
    )

    # 3. Launch the Mission Controller Script
    # We run this in a separate terminal window (xterm) so you can press Enter easily
    # If you don't have xterm, you can remove "prefix=['xterm -e']" but output might get messy.
    mission_node = Node(
        package='agv_bot',
        executable='mission_controller',
        name='mission_controller',
        output='screen',
        prefix=['xterm -e'] # Opens a pop-up terminal for user input
    )

    # Delay mission start to allow Nav2 to initialize
    delayed_mission = TimerAction(
        period=15.0,
        actions=[mission_node]
    )

    return LaunchDescription([
        simulation_launch,
        navigation_launch,
        delayed_mission
    ])