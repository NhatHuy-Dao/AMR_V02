import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import Float32
from cv_bridge import CvBridge
import cv2
import numpy as np

class VisualOdometry(Node):
    def __init__(self):
        super().__init__('vo_node')
        self.bridge = CvBridge()
        self.create_subscription(Image, '/camera/image_raw', self.process_image, 10)
        self.publisher = self.create_publisher(Float32, '/robot/current_angle', 10)
        self.orb = cv2.ORB_create(nfeatures=500)
        self.prev_des = None
        self.prev_kp = None
        self.current_angle = 0.0

    def process_image(self, msg):
        frame = self.bridge.imgmsg_to_cv2(msg, "bgr8")
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        kp, des = self.orb.detectAndCompute(gray, None)
        if self.prev_des is not None and des is not None:
            bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
            matches = bf.match(self.prev_des, des)
            if len(matches) > 10:
                pts1 = np.float32([self.prev_kp[m.queryIdx].pt for m in matches])
                pts2 = np.float32([kp[m.trainIdx].pt for m in matches])
                matrix, _ = cv2.findHomography(pts1, pts2, cv2.RANSAC, 5.0)
                if matrix is not None:
                    delta_theta = np.arctan2(matrix[1, 0], matrix[0, 0])
                    self.current_angle += delta_theta
                    msg_angle = Float32()
                    msg_angle.data = self.current_angle
                    self.publisher.publish(msg_angle)
        self.prev_kp, self.prev_des = kp, des

def main():
    rclpy.init()
    rclpy.spin(VisualOdometry())
    rclpy.shutdown()
