import json
import math
import time

import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node
from std_msgs.msg import String


class VisionServoing(Node):
    robot_id = 51
    route = [20, 21, 22, 23, 'center']
    linear_gain = 0.002
    angular_gain = 1.5
    max_linear = 0.12
    max_angular = 0.6
    arrival_threshold = 45.0

    def __init__(self):
        super().__init__('vision_servoing')
        self.index = 0
        self.markers = {}
        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.marker_subscriptions = [
            self.create_subscription(
                String, f'/overhead_camera/aruco_{mid}',
                lambda msg, marker_id=mid: self.marker_callback(msg, marker_id), 10
            )
            for mid in (20, 21, 22, 23, self.robot_id)
        ]
        self.create_timer(0.1, self.control_loop)

    def marker_callback(self, msg, expected_id):
        try:
            data = json.loads(msg.data)
            if int(data['id']) != expected_id:
                return
            self.markers[expected_id] = {
                'u': float(data['u']), 'v': float(data['v']),
                'angle': float(data['image_angle']), 'time': time.monotonic(),
            }
        except (ValueError, TypeError, KeyError, json.JSONDecodeError):
            return

    def control_loop(self):
        cmd = Twist()
        if self.index >= len(self.route):
            self.cmd_pub.publish(cmd)
            return

        robot = self.markers.get(self.robot_id)
        target_id = self.route[self.index]
        if target_id == 'center':
            corners = [self.markers.get(mid) for mid in (20, 21, 22, 23)]
            target = None if any(marker is None for marker in corners) else {
                'u': sum(marker['u'] for marker in corners) / 4,
                'v': sum(marker['v'] for marker in corners) / 4,
                'time': min(marker['time'] for marker in corners),
            }
        else:
            target = self.markers.get(target_id)
        now = time.monotonic()
        if robot is None or target is None or now - robot['time'] > 0.5:
            self.cmd_pub.publish(cmd)
            return

        du, dv = target['u'] - robot['u'], target['v'] - robot['v']
        error_px = math.hypot(du, dv)
        if error_px <= self.arrival_threshold:
            self.get_logger().info(f'Objetivo {target_id} alcanzado')
            self.index += 1
        else:
            bearing = math.atan2(dv, du)
            heading_error = (bearing - robot['angle'] + math.pi) % (2 * math.pi) - math.pi
            cmd.angular.z = max(-self.max_angular, min(self.max_angular,
                               -self.angular_gain * heading_error))
            if abs(heading_error) < 0.2:
                cmd.linear.x = min(self.max_linear, self.linear_gain * error_px)
        self.cmd_pub.publish(cmd)


def main(args=None):
    rclpy.init(args=args)
    node = VisionServoing()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
