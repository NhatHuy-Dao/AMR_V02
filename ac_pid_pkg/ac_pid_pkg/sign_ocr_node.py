import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import Float32
from cv_bridge import CvBridge
import cv2
import numpy as np

class SignOCRNode(Node):
    def __init__(self):
        super().__init__('sign_ocr_node')
        self.bridge = CvBridge()
        self.create_subscription(Image, '/camera/image_raw', self.image_callback, 10)
        self.target_pub = self.create_publisher(Float32, '/robot/target_angle', 10)
        
        # Tham số bài cũ của Huy
        self.THRESHOLD = 150
        self.TARGET_DISTANCE_WIDTH = 120 # Giả lập: Chiều rộng biển báo ~120 pixel tương ứng khoảng cách 1m
        self.is_processing = False # Chống gửi trùng lệnh liên tục

    def identifyTrafficSign(self, image):
        SIGNS_LOOKUP = {
            (1, 0, 0, 1): 'Turn Right',
            (0, 0, 1, 1): 'Turn Left',
            (0, 1, 0, 1): 'Move Straight',
            (1, 0, 1, 1): 'Turn Back',
        }
        image = cv2.bitwise_not(image)
        height, width = image.shape
        subHeight, subWidth = int(height/10), int(width/10)

        # Cắt 4 khối theo logic của Huy
        leftBlock = image[4*subHeight:9*subHeight, subWidth:3*subWidth]
        centerBlock = image[4*subHeight:9*subHeight, 4*subWidth:6*subWidth]
        rightBlock = image[4*subHeight:9*subHeight, 7*subWidth:9*subWidth]
        topBlock = image[2*subHeight:4*subHeight, 3*subWidth:7*subWidth]

        def get_frac(block):
            return np.sum(block)/(block.shape[0]*block.shape[1]) if block.size > 0 else 0

        segments = (
            1 if get_frac(leftBlock) > self.THRESHOLD else 0,
            1 if get_frac(centerBlock) > self.THRESHOLD else 0,
            1 if get_frac(rightBlock) > self.THRESHOLD else 0,
            1 if get_frac(topBlock) > self.THRESHOLD else 0
        )
        return SIGNS_LOOKUP.get(segments, None)

    def image_callback(self, msg):
        frame = self.bridge.imgmsg_to_cv2(msg, "bgr8")
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Lọc tìm vật thể màu trắng (biển báo)
        _, thresh = cv2.threshold(gray, 180, 255, cv2.THRESH_BINARY)
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        found_sign = False
        for cnt in contours:
            x, y, w, h = cv2.boundingRect(cnt)
            area = cv2.contourArea(cnt)
            
            # LOGIC KHOẢNG CÁCH: Chỉ xử lý khi biển báo đạt kích thước mục tiêu (tương đương 1m)
            # Nếu w quá nhỏ (biển báo ở xa) hoặc quá to (biển báo quá gần) -> Bỏ qua
            if 100 < w < 150 and area > 2000: 
                roi = gray[y:y+h, x:x+w]
                roi_resized = cv2.resize(roi, (100, 100))
                
                result = self.identifyTrafficSign(roi_resized)
                
                if result and not self.is_processing:
                    self.get_logger().info(f"Đã đạt khoảng cách 1m. Nhận diện: {result}")
                    
                    target = Float32()
                    if result == 'Turn Right': target.data = 1.57
                    elif result == 'Turn Left': target.data = -1.57
                    elif result == 'Move Straight': target.data = 0.0
                    
                    self.target_pub.publish(target)
                    self.is_processing = True # Khóa lại để không gửi trùng
                    found_sign = True
                    break
        
        # Nếu không còn thấy biển báo nào đủ gần, mở khóa để chờ biển báo tiếp theo
        if not found_sign:
            self.is_processing = False

def main():
    rclpy.init()
    rclpy.spin(SignOCRNode())
    rclpy.shutdown()
