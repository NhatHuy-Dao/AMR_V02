from setuptools import setup
import os
from glob import glob

package_name = 'ac_pid_pkg'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name), glob('launch/*.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='haiphan',
    description='He thong AC-PID thich nghi cho xe AMR',
    license='Apache License 2.0',
    entry_points={
        'console_scripts': [
            'camera_node = ac_pid_pkg.camera_node:main',
            'vo_node = ac_pid_pkg.vo_node:main',
            'ac_pid_node = ac_pid_pkg.ac_pid_node:main',
            'sign_ocr = ac_pid_pkg.sign_ocr_node:main',
            'motor_bridge = ac_pid_pkg.motor_bridge_node:main',
        ],
    },
)
