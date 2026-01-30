import rclpy
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult
from geometry_msgs.msg import PoseStamped
import tf_transformations
import time

def create_pose(navigator, x, y, yaw):
    pose = PoseStamped()
    pose.header.frame_id = 'map'
    pose.header.stamp = navigator.get_clock().now().to_msg()
    pose.pose.position.x = float(x)
    pose.pose.position.y = float(y)
    q = tf_transformations.quaternion_from_euler(0, 0, yaw)
    pose.pose.orientation.x = q[0]
    pose.pose.orientation.y = q[1]
    pose.pose.orientation.z = q[2]
    pose.pose.orientation.w = q[3]
    return pose

def main():
    rclpy.init()
    nav = BasicNavigator()

    # Wait for Nav2
    nav.waitUntilNav2Active()

    # Set Initial Position (Green Area)
    initial_pose = create_pose(nav, 0.0, 0.0, 0.0)
    nav.setInitialPose(initial_pose)

    # Mission Points
    green_zone = create_pose(nav, 0.0, 0.0, 0.0)
    red_zone_arrival = create_pose(nav, 10.0, -10.0, 0.0)
    red_zone_rotated = create_pose(nav, 10.0, -10.0, 3.14159) # 180 degrees

    while rclpy.ok():
        print("\n--- Robot at Green Zone. Load scrap and press ENTER to start ---")
        input()

        # 1. Navigate to Red
        print("Navigating to Red Area...")
        nav.goToPose(red_zone_arrival)
        while not nav.isTaskComplete():
            pass

        # 2. Rotate 180 at Red
        print("Arrived. Rotating 180 degrees...")
        nav.goToPose(red_zone_rotated)
        while not nav.isTaskComplete():
            pass

        # 3. Wait 5 Seconds
        print("Dumping scrap... (5 seconds)")
        time.sleep(5.0)

        # 4. Return to Green
        print("Returning to Green Area...")
        nav.goToPose(green_zone)
        while not nav.isTaskComplete():
            pass

    rclpy.shutdown()

if __name__ == '__main__':
    main()