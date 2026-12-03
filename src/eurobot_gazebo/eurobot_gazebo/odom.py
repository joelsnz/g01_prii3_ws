
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient

from nav2_msgs.action import NavigateToPose

TARGETS = [
    (0.6, 0.8),
    (2.4, 0.8),
    (2.4, 1.4),
    (0.6, 1.4),
    (1.5, 1.0)
]


class AutonomousNavigation(Node):
    def __init__(self):
        super().__init__('autonomous_navigation')

        self.nav_client = ActionClient(
            self, NavigateToPose, '/navigate_to_pose'
        )

        self.idx = 0

        self.get_logger().info('Waiting for Nav2...')
        self.nav_client.wait_for_server()

        self.send_goal(*TARGETS[self.idx])

    def send_goal(self, x, y, qz=0.0, qw=1.0):
        goal = NavigateToPose.Goal()

        goal.pose.header.frame_id = 'map'
        goal.pose.header.stamp = self.get_clock().now().to_msg()

        goal.pose.pose.position.x = float(x)
        goal.pose.pose.position.y = float(y)

        goal.pose.pose.orientation.z = qz
        goal.pose.pose.orientation.w = qw

        self.get_logger().info(
            f'Sending goal {self.idx + 1}: ({x}, {y})'
        )

        future = self.nav_client.send_goal_async(goal)
        future.add_done_callback(self.goal_response_cb)

    def goal_response_cb(self, future):
        handle = future.result()

        if not handle.accepted:
            self.get_logger().error('Goal rejected')
            return

        self.get_logger().info('Goal accepted')

        future = handle.get_result_async()
        future.add_done_callback(self.goal_result_cb)

    def goal_result_cb(self, future):
        result = future.result()

        if result.status == 4:  # SUCCEEDED
            self.get_logger().info(
                f'Goal {self.idx + 1} reached'
            )

            self.idx += 1

            if self.idx < len(TARGETS):
                self.send_goal(*TARGETS[self.idx])
            else:
                self.get_logger().info(
                    'All goals completed!'
                )
        else:
            self.get_logger().error(
                f'Navigation failed. Status: {result.status}'
            )


def main(args=None):
    rclpy.init(args=args)

    node = AutonomousNavigation()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
