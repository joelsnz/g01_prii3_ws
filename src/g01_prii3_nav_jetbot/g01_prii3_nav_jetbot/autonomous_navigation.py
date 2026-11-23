#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image
from geometry_msgs.msg import PoseWithCovarianceStamped
from nav2_msgs.action import NavigateToPose
from action_msgs.msg import GoalStatus
from tf2_ros import Buffer, TransformListener
from cv_bridge import CvBridge
import cv2
import cv2.aruco as aruco

INTERMEDIATE = (3.3191, 1.6496, 0.7071, 0.7071)  # x, y, qz, qw

# id ArUco -> (x, y)
TARGETS = {
    5:  (3.2013, 6.8412),
    6:  (3.3173, 13.7972),
    17: (-2.6787, 13.7024),
}


class AutonomousNavigation(Node):
    def __init__(self):
        super().__init__('autonomous_navigation')
        self.bridge = CvBridge()
        self.state = 'INIT'
        self.detected_id = None

        # ArUco
        self.aruco_dict = aruco.Dictionary_get(aruco.DICT_5X5_100)
        self.aruco_params = aruco.DetectorParameters_create()

        self.create_subscription(Image, '/camera/image_raw',
                                 self.image_callback, qos_profile_sensor_data)
        self.init_pub = self.create_publisher(
            PoseWithCovarianceStamped, '/initialpose', 10)
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)
        self.nav_client = ActionClient(self, NavigateToPose, '/navigate_to_pose')

        self.create_timer(1.0, self.control_loop)

    # ---------- cámara ----------
    def image_callback(self, msg):
        # Solo detectamos cuando toca leer el ArUco
        if self.state != 'READ_ARUCO':
            return
        frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        _, ids, _ = aruco.detectMarkers(gray, self.aruco_dict,
                                        parameters=self.aruco_params)
        if ids is None:
            return
        for marker_id in ids.flatten():
            if int(marker_id) in TARGETS:
                self.detected_id = int(marker_id)
                self.get_logger().info(f'ArUco detectado -> ID: {self.detected_id}')
                break

    # ---------- navegación ----------
    def send_goal(self, x, y, qz=0.0, qw=1.0):
        goal = NavigateToPose.Goal()
        goal.pose.header.frame_id = 'map'
        goal.pose.header.stamp = self.get_clock().now().to_msg()
        goal.pose.pose.position.x = float(x)
        goal.pose.pose.position.y = float(y)
        goal.pose.pose.orientation.z = qz
        goal.pose.pose.orientation.w = qw
        future = self.nav_client.send_goal_async(goal)
        future.add_done_callback(self.goal_response_cb)

    def goal_response_cb(self, future):
        handle = future.result()
        if not handle.accepted:
            self.get_logger().warn('Meta rechazada, reintentando...')
            self.state = 'RETRY_' + self.state
            return
        handle.get_result_async().add_done_callback(self.goal_result_cb)

    def goal_result_cb(self, future):
        status = future.result().status
        if status != GoalStatus.STATUS_SUCCEEDED:
            self.get_logger().error(f'Navegación fallida, estado: {status}')
            self.state = 'DONE'
            return
        if self.state == 'GOING_INTERMEDIATE':
            self.get_logger().info('En pose intermedia. Leyendo ArUco...')
            self.state = 'READ_ARUCO'
        elif self.state == 'GOING_FINAL':
            self.get_logger().info('¡Destino final alcanzado!')
            self.state = 'DONE'

    # ---------- bucle principal ----------
    def control_loop(self):
        if self.state == 'INIT':
            # enviar pose inicial hasta que la acepte
            if self.tf_buffer.can_transform('map', 'odom', rclpy.time.Time()):
                self.state = 'INTERMEDIATE'
            else:
                self.publish_initial_pose()

        elif self.state in ('INTERMEDIATE', 'RETRY_GOING_INTERMEDIATE'):
            # ir a posicion de leer aruco
            if self.nav_client.server_is_ready():
                self.state = 'GOING_INTERMEDIATE'
                self.send_goal(*INTERMEDIATE[:2], INTERMEDIATE[2], INTERMEDIATE[3])

        elif self.state == 'READ_ARUCO' and self.detected_id is not None:
            # leer aruco e ir a posicion final
            x, y = TARGETS[self.detected_id]
            self.state = 'GOING_FINAL'
            self.send_goal(x, y)

        elif self.state == 'RETRY_GOING_FINAL':
            x, y = TARGETS[self.detected_id]
            self.state = 'GOING_FINAL'
            self.send_goal(x, y)

    def publish_initial_pose(self):
        msg = PoseWithCovarianceStamped()
        msg.header.frame_id = 'map'
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.pose.pose.position.x = -0.0151
        msg.pose.pose.position.y = -0.0123
        msg.pose.pose.orientation.w = 1.0
        msg.pose.covariance[0] = 0.25
        msg.pose.covariance[7] = 0.25
        msg.pose.covariance[35] = 0.0685
        self.init_pub.publish(msg)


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