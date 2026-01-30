import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from transforms3d.euler import quat2euler
import math

class MoveToGoal(Node):
    def __init__(self):
        super().__init__('move_to_goal')
        
        # Publisher to drive the robot
        self.cmd_vel_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        
        # Subscriber to know current position
        self.odom_sub = self.create_subscription(Odometry, '/odom', self.odom_callback, 10)
        
        self.current_x = 0.0
        self.current_y = 0.0
        self.current_yaw = 0.0
        self.timer = self.create_timer(0.1, self.control_loop)
        
        # THE GOAL (Will be updated by user input)
        self.goal_x = 0.0
        self.goal_y = 0.0
        self.goal_active = False

        self.get_logger().info("Move2Goal Node Started! Waiting for input...")

    def odom_callback(self, msg):
        # Update current position
        self.current_x = msg.pose.pose.position.x
        self.current_y = msg.pose.pose.position.y
        
        # Convert Quaternion to Euler (Yaw) to know facing direction
        q = msg.pose.pose.orientation
        ai, aj, ak = quat2euler([q.w, q.x, q.y, q.z])
        self.current_yaw = ak # Yaw is the rotation around Z axis

    def get_user_input(self):
        try:
            print("\n--- NEW GOAL ---")
            self.goal_x = float(input("Enter Goal X: "))
            self.goal_y = float(input("Enter Goal Y: "))
            self.goal_active = True
            self.get_logger().info(f"Navigating to: x={self.goal_x}, y={self.goal_y}")
        except ValueError:
            print("Invalid number. Try again.")

    def control_loop(self):
        if not self.goal_active:
            # If no goal, stop and ask for one
            twist = Twist()
            self.cmd_vel_pub.publish(twist)
            self.get_user_input()
            return

        # 1. Calculate Error (Distance and Angle)
        dx = self.goal_x - self.current_x
        dy = self.goal_y - self.current_y
        
        distance = math.sqrt(dx**2 + dy**2)
        desired_angle = math.atan2(dy, dx)
        angle_diff = desired_angle - self.current_yaw

        # Normalize angle (keep it between -pi and pi)
        if angle_diff > math.pi:
            angle_diff -= 2 * math.pi
        elif angle_diff < -math.pi:
            angle_diff += 2 * math.pi

        twist = Twist()

        # 2. Logic: Turn first, then Drive
        if distance > 0.1: # Tolerance of 10cm
            
            # If facing wrong way, turn in place
            if abs(angle_diff) > 0.1: 
                twist.linear.x = 0.0
                twist.angular.z = 0.5 * angle_diff # P-Controller for rotation
            else:
                # If facing correct way, drive forward
                twist.linear.x = 0.3 * distance # P-Controller for speed
                if twist.linear.x > 0.5: twist.linear.x = 0.5 # Max speed limit
                twist.angular.z = 0.0
        else:
            # Arrived!
            self.get_logger().info("GOAL REACHED!")
            twist.linear.x = 0.0
            twist.angular.z = 0.0
            self.goal_active = False # Stop and ask for new input

        self.cmd_vel_pub.publish(twist)

def main(args=None):
    rclpy.init(args=args)
    node = MoveToGoal()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
