import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32, String
import numpy as np

class ACPIDController(Node):
    def __init__(self):
        super().__init__('ac_pid_node')
        self.kp, self.ki, self.kd = 1.2, 0.05, 0.01
        self.W_c = np.random.randn(4, 1) * 0.1
        self.lr_c, self.lr_a = 0.01, 0.001
        self.target_angle = 1.57 # 90 độ
        self.prev_error = 0.0
        self.integral_error = 0.0
        self.create_subscription(Float32, '/robot/current_angle', self.angle_callback, 10)
        self.motor_pub = self.create_publisher(String, '/motor/command', 10)

    def angle_callback(self, msg):
        error = self.target_angle - msg.data
        de = error - self.prev_error
        self.integral_error += error
        u = self.kp * error + self.ki * self.integral_error + self.kd * de
        u = np.clip(u, -150, 150)
        
        # Critic Update (TD-Learning)
        state = np.array([[error], [de], [self.integral_error], [1.0]])
        q_curr = np.dot(self.W_c.T, state)[0][0]
        td_error = (- (error**2)) - q_curr
        self.W_c += self.lr_c * td_error * state
        
        # Actor Update (Adaptive PID)
        self.kp += self.lr_a * td_error * error
        self.ki += self.lr_a * td_error * self.integral_error
        self.kd += self.lr_a * td_error * de
        
        self.send_cmd(u)
        self.prev_error = error

    def send_cmd(self, u):
        msg = String()
        msg.data = f"L:{-int(u)},R:{int(u)}"
        self.motor_pub.publish(msg)

def main():
    rclpy.init()
    rclpy.spin(ACPIDController())
    rclpy.shutdown()
