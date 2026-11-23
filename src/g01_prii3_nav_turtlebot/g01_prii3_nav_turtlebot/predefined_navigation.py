import time
import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from geometry_msgs.msg import PoseWithCovarianceStamped
from nav2_msgs.action import NavigateToPose


class PredefinedNavigation(Node):
    def __init__(self):
        super().__init__('predefined_navigation')
        self.init_pub = self.create_publisher(PoseWithCovarianceStamped, '/initialpose', 10)
        self.nav_client = ActionClient(self, NavigateToPose, '/navigate_to_pose')
        self.nav_client.wait_for_server()

        # 1. Estimar pose inicial
        init_msg = PoseWithCovarianceStamped()
        init_msg.header.frame_id = 'map'
        init_msg.header.stamp = self.get_clock().now().to_msg()
        init_msg.pose.pose.position.x = -0.01511438935995102
        init_msg.pose.pose.position.y = -0.012332956306636333
        init_msg.pose.pose.orientation.w = 1.0
        init_msg.pose.covariance[0] = 0.25
        init_msg.pose.covariance[7] = 0.25
        init_msg.pose.covariance[35] = 0.0685
        self.init_pub.publish(init_msg)

        time.sleep(5.0)

        goal_msg = NavigateToPose.Goal()
        goal_msg.pose.header.frame_id = 'map'
        goal_msg.pose.header.stamp = self.get_clock().now().to_msg()
        goal_msg.pose.pose.position.x = -2.6764469146728516
        goal_msg.pose.pose.position.y = 13.730950355529785
        goal_msg.pose.pose.orientation.w = 1.0
        self.nav_client.send_goal_async(goal_msg)


def main(args=None):
    rclpy.init(args=args)
    node = PredefinedNavigation()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()