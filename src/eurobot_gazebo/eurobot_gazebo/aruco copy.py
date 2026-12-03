import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data

from sensor_msgs.msg import Image
from std_msgs.msg import String
from cv_bridge import CvBridge

import cv2
import cv2.aruco as aruco
import json


class Aruco(Node):
    def __init__(self):
        super().__init__('aruco')

        # self.bridge = CvBridge()

        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            self.get_logger().error('No se ha podido abrir la cámara USB')
            raise RuntimeError('Cámara USB no disponible')
        
        self.aruco_publishers = {}

        self.table_ids = [20, 21, 22, 23]
        self.robot_ids = range(51, 60)

        self.aruco_dict = aruco.Dictionary_get(aruco.DICT_4X4_100)
        self.params = aruco.DetectorParameters_create()

        for marker_id in self.table_ids:
            self.create_marker_publisher(marker_id)

        self.create_subscription(
            Image,
            '/overhead_camera/image_raw',
            self.image_callback,
            qos_profile_sensor_data
        )

    def create_marker_publisher(self, marker_id):
        topic = f'/overhead_camera/aruco_{marker_id}'
        self.aruco_publishers[marker_id] = self.create_publisher(String, topic, 10)
        self.get_logger().info(f'Publisher created: {topic}')

    def image_callback(self, msg):
        # frame = self.bridge.imgmsg_to_cv2(
        #     msg, desired_encoding='bgr8'
        # )

        _, frame = self.cap.read()

        cv2.imshow('Camara USB', frame)
        cv2.waitKey(1)

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        corners, ids, _ = aruco.detectMarkers(
            gray,
            self.aruco_dict,
            parameters=self.params
        )

        if ids is not None:
            for i, marker_id in enumerate(ids.flatten()):
                marker_id = int(marker_id)

                if (marker_id not in self.table_ids and marker_id not in self.robot_ids):
                    continue

                if marker_id not in self.aruco_publishers:
                    self.create_marker_publisher(marker_id)
                    
                center = corners[i][0].mean(axis=0)

                x = float(center[0])
                y = float(center[1])

                data = {
                    'id': marker_id,
                    'x': x,
                    'y': y
                }

                msg_out = String()
                msg_out.data = json.dumps(data)
                self.aruco_publishers[marker_id].publish(msg_out)


def main(args=None):
    rclpy.init(args=args)
    node = Aruco()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        cv2.destroyAllWindows()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
