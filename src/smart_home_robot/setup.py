from setuptools import find_packages, setup

package_name = 'smart_home_robot'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', ['launch/smart_home.launch.py']),
        ('share/' + package_name + '/config', ['config/params.yaml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Moon',
    maintainer_email='wjdghlans22@gmail.com',
    description='Simulated smart-home monitoring robot for ROS 2 Jazzy.',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'sensor_simulator = smart_home_robot.sensor_simulator:main',
            'monitor = smart_home_robot.monitor:main',
        ],
    },
)
