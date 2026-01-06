import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import serial # Đảm bảo đã cài pyserial: pip3 install pyserial

class MotorBridge(Node):
    def __init__(self):
        super().__init__('motor_bridge')
        # Thay '/dev/ttyUSB0' bằng cổng đúng của Arduino trên Jetson của bạn
        try:
            self.ser = serial.Serial('/dev/ttyUSB0', 115200, timeout=1)
        except:
            self.get_logger().error("KHÔNG TÌM THẤY ARDUINO! Kiểm tra dây cáp.")
            
        self.create_subscription(String, '/motor/command', self.cmd_callback, 10)

    def cmd_callback(self, msg):
        # Gửi chuỗi "L:pwm,R:pwm" xuống Arduino
        if hasattr(self, 'ser'):
            self.ser.write(f"{msg.data}\n".encode('utf-8'))

def main():
    rclpy.init()
    rclpy.spin(MotorBridge())
    rclpy.shutdown()
