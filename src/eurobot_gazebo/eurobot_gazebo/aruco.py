import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data

from sensor_msgs.msg import Image
from std_msgs.msg import String
from cv_bridge import CvBridge

import cv2
import cv2.aruco as aruco
import json
import math
import numpy as np


class Aruco(Node):
    def __init__(self):
        super().__init__('aruco')

        self.bridge = CvBridge()
        
        self.aruco_publishers = {}

        self.table_ids = [20, 21, 22, 23]
        self.robot_ids = range(51, 60)
        # Posiciones conocidas de los ArUco fijos en el frame map (metros).
        self.table_positions = {
            20: (0.6, 1.4),
            21: (2.4, 1.4),
            22: (0.6, 0.6),
            23: (2.4, 0.6),
        }
        self.image_to_map = None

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
        frame = self.bridge.imgmsg_to_cv2(
            msg, desired_encoding='bgr8'
        )

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        corners, ids, _ = aruco.detectMarkers(
            gray,
            self.aruco_dict,
            parameters=self.params
        )

        if ids is not None:
            aruco.drawDetectedMarkers(frame, corners, ids)

            detections = {}
            for i, marker_id in enumerate(ids.flatten()):
                marker_id = int(marker_id)
                marker_corners = corners[i][0]
                center = marker_corners.mean(axis=0)
                if marker_id in self.table_ids or marker_id in self.robot_ids:
                    detections[marker_id] = (marker_corners, center)

                # El ejercicio define el frente como el sentido contrario al
                # eje x del marcador (esquina 0 -> esquina 1).
                front = marker_corners[0] - marker_corners[1]
                arrow_end = center + 0.5 * front
                cv2.arrowedLine(
                    frame,
                    tuple(center.astype(int)),
                    tuple(arrow_end.astype(int)),
                    (0, 0, 255),
                    2,
                    tipLength=0.25,
                )
                cv2.putText(
                    frame,
                    str(marker_id),
                    (int(center[0]) + 8, int(center[1]) - 8),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 255, 0),
                    2,
                )

            # Los cuatro puntos conocidos permiten calibrar una homografía
            # entre píxeles de la cámara (u,v) y coordenadas del tablero (x,y).
            if all(marker_id in detections for marker_id in self.table_ids):
                image_points = np.array(
                    [detections[mid][1] for mid in self.table_ids], dtype=np.float32
                )
                map_points = np.array(
                    [self.table_positions[mid] for mid in self.table_ids], dtype=np.float32
                )
                homography, _ = cv2.findHomography(image_points, map_points)
                if homography is not None:
                    self.image_to_map = homography

            if self.image_to_map is not None:
                for marker_id, (marker_corners, center) in detections.items():
                    u, v = float(center[0]), float(center[1])

                    if marker_id in self.table_positions:
                        x, y = self.table_positions[marker_id]
                    else:
                        mapped_center = self._map_point(center)
                        x, y = float(mapped_center[0]), float(mapped_center[1])

                    # Transformamos también un punto del eje frontal para
                    # expresar yaw en el frame map, no en coordenadas de imagen.
                    front = marker_corners[0] - marker_corners[1]
                    image_angle = math.atan2(float(front[1]), float(front[0]))
                    front_length = float(np.linalg.norm(front))
                    if front_length == 0.0:
                        continue
                    front_point = center + front * (20.0 / front_length)
                    mapped_front = self._map_point(front_point)
                    yaw = math.atan2(
                        float(mapped_front[1] - y),
                        float(mapped_front[0] - x),
                    )

                    if marker_id not in self.aruco_publishers:
                        self.create_marker_publisher(marker_id)

                    data = {
                        'id': marker_id,
                        'x': float(x),
                        'y': float(y),
                        'yaw': float(yaw),
                        'image_angle': image_angle,
                        'u': u,
                        'v': v,
                    }
                    msg_out = String()
                    msg_out.data = json.dumps(data)
                    self.aruco_publishers[marker_id].publish(msg_out)

        cv2.imshow('ArUcos detectados', frame)
        cv2.waitKey(1)

    def _map_point(self, point):
        pixel = np.array([[[float(point[0]), float(point[1])]]], dtype=np.float32)
        mapped = cv2.perspectiveTransform(pixel, self.image_to_map)[0, 0]
        return mapped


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
