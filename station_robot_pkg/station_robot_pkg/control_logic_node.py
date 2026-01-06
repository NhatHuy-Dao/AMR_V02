import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from std_msgs.msg import Float32, String 
from rclpy.timer import Timer # Can thiet de su dung self.create_timer

# --- CÁC THAM SỐ CẤP CAO VÀ HỆ SỐ ĐIỀU KHIỂN ---
# CAC HE SO NAY CAN TINH CHINH BANG THUC NGHIEM SAU
KP_ANGULAR = 0.5  
MAX_LINEAR_SPEED = 0.3 
TURN_DURATION_S = 2.0  
TURN_ANGULAR_SPEED = 0.8 

# --- ĐỊNH NGHĨA TRẠNG THÁI (State Machine) ---
FOLLOW_LANE = 0 # Che do bam lan thong thuong
EXECUTE_TURN = 1 # Che do re co dinh
SEARCH_LANE = 2 # Che do tim duong sau khi mat lan

class ControlLogicNode(Node):
    def __init__(self):
        super().__init__('control_logic_node')
        
        # 1. PUBLISHER: Xuất lệnh lái (v, omega) len topic /cmd_vel
        self.cmd_vel_publisher = self.create_publisher(Twist, '/cmd_vel', 10)
        
        # 2. SUBSCRIBER: Nhận dữ liệu lan duong (Sai so ngang e_x)
        self.lane_sub = self.create_subscription(
            Float32, 
            '/vision/lane_metrics_error_x', 
            self.lane_callback, 
            10
        )
        self.get_logger().info('SUBSCRIBING to /vision/lane_metrics_error_x')
            
        # 3. SUBSCRIBER: Nhận dữ liệu bien bao (LEFT/RIGHT)
        self.sign_sub = self.create_subscription(
            String, 
            '/vision/sign_event', 
            self.sign_callback, 
            10
        )
        self.get_logger().info('SUBSCRIBING to /vision/sign_event')
        
        # 4. KHỞI TẠO BIẾN CỐT LÕI VÀ TRẠNG THÁI
        self.current_state = FOLLOW_LANE
        self.error_x_prev = 0.0 
        self.last_sign_type = 'NONE'  
        self.consecutive_frame_lost = 0 # Dem so frame mat lan duong
        self.turn_timer = None
        self.sign_count = 0 # Bien dem bien bao (Logic Sa hinh so 8)

    # --- HAM CALLBACK XU LY DU LIEU LAN DUONG ---
    def lane_callback(self, error_msg):
        error_x = error_msg.data
        
        # Logic chong mat lan
        if error_x == 999.0: 
            self.consecutive_frame_lost += 1
        else:
            self.consecutive_frame_lost = 0
        
        # Chi chay logic neu KHONG o trang thai re co dinh
        if self.current_state != EXECUTE_TURN:
            self.control_logic(error_x)

    # --- HAM CALLBACK XU LY SU KIEN BIEN BAO ---
    def sign_callback(self, sign_msg):
        if sign_msg.data != 'NONE' and self.current_state == FOLLOW_LANE:
            self.sign_count += 1
            self.last_sign_type = sign_msg.data
            
            self.get_logger().info(f'BIEN BAO PHAT HIEN LAN {self.sign_count}: {self.last_sign_type}')
            
            # Kich hoat che do re
            self.transition_to_turn() 
            
    # --- HAM CHUYEN TRANG THAI EXECUTE_TURN ---
    def transition_to_turn(self):
        self.current_state = EXECUTE_TURN
        
        # Tinh toan van toc goc co dinh
        angular_z_turn = self.TURN_ANGULAR_SPEED if self.last_sign_type == 'LEFT' else -self.TURN_ANGULAR_SPEED
            
        # Gui lenh re vao thoi diem chuyen trang thai
        self.publish_cmd_vel(0.1, angular_z_turn) # Toc do cham khi re
        
        # Khoi tao Timer cho thoi gian re co dinh
        self.turn_timer = self.create_timer(self.TURN_DURATION_S, self.end_turn_callback)

    # --- HAM KET THUC RE (GOI BOI TIMER) ---
    def end_turn_callback(self):
        if self.turn_timer:
            self.turn_timer.cancel()
        
        self.get_logger().info('Ket thuc re. Chuyen sang tim lan.')
        self.current_state = SEARCH_LANE 
        
        # Ngay lap tuc ra lenh di cham ve phia truoc de tim lan duong moi
        self.publish_cmd_vel(0.1, 0.0) 
        
    # --- LOGIC ĐIỀU KHIỂN CHÍNH (P-Control & State Logic) ---
    def control_logic(self, error_x):
        
        # 1. Logic Chống Mất Làn (Fail-safe)
        if self.consecutive_frame_lost > 5 and self.current_state != EXECUTE_TURN:
            self.current_state = SEARCH_LANE
            self.publish_cmd_vel(0.0, 0.3) # Quay cham tim duong
            return
        
        # --- LOGIC THEO LAN (FOLLOW_LANE va SEARCH_LANE) ---
        
        # P-Control: Su dung P-Control don gian
        angular_z = self.KP_ANGULAR * error_x 

        # Gioi han van toc goc
        angular_z = max(-0.8, min(0.8, angular_z)) 
        
        # Tinh toc do tuyen tinh (Giam toc khi o che do tim kiem)
        linear_x = self.MAX_LINEAR_SPEED
        if self.current_state == SEARCH_LANE:
            linear_x = 0.1 
        elif self.current_state == FOLLOW_LANE:
             linear_x = self.MAX_LINEAR_SPEED
            
        # Xuất lệnh
        self.publish_cmd_vel(linear_x, angular_z)


    # --- HAM PUBLISH LỆNH VẬN TỐC (/cmd_vel) ---
    def publish_cmd_vel(self, linear_x, angular_z):
        twist = Twist()
        twist.linear.x = linear_x
        twist.angular.z = angular_z
        self.cmd_vel_publisher.publish(twist)

def main(args=None):
    rclpy.init(args=args)
    control_node = ControlLogicNode()
    rclpy.spin(control_node)
    control_node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
