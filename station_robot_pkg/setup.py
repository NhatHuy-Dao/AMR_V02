from setuptools import setup
import os
from glob import glob

package_name = 'station_robot_pkg'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        # Thư mục chứa các file cấu hình và package.xml
        (os.path.join('share', package_name), glob('launch/*.launch.py')),
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='HuyCan',
    maintainer_email='daonhathuypy@gmail.com',
    description='ROS 2 package for Vision and Control logic.',
    license='TODO: License declaration',
    tests_require=['pytest'],
    
    # --- PHẦN KHAI BÁO NODE (ENTRY POINTS) ---
    entry_points={
        'console_scripts': [
            # 1. Node Điều khiển
            'control_node = station_robot_pkg.control_logic_node:main',
            # 2. Node Xử lý Làn đường
            'lane_node = station_robot_pkg.lane_vision_node:main',
            # 3. Node Phát hiện Biển báo
            'sign_node = station_robot_pkg.sign_detector_node:main',
        ],
    },
)