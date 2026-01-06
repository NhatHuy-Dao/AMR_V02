from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        # 1. Node Camera: Lay hinh anh tu phan cung
        Node(package='ac_pid_pkg', executable='camera_node', name='camera'),
        
        # 2. Node OCR: Nhan dien bien bao va ra lenh re
        Node(package='ac_pid_pkg', executable='sign_ocr', name='sign_recognition'),
        
        # 3. Node VO: Do goc quay thuc te (Chong truot banh)
        Node(package='ac_pid_pkg', executable='vo_node', name='visual_odometry'),
        
        # 4. Node AC-PID: Bo nao thich nghi tai trong (8 buoc)
        Node(package='ac_pid_pkg', executable='ac_pid_node', name='adaptive_controller'),
        
        # 5. Node Motor Bridge: Gui lenh xuong Arduino
        Node(package='ac_pid_pkg', executable='motor_bridge', name='motor_bridge'),
    ])
