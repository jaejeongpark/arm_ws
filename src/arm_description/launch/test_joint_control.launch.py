"""
test_joint_control.launch.py

launch_sim_empty.launch.xml 으로 시뮬레이션이 이미 실행 중인 상태에서
elbow_yaw_joint / elbow_hinge_joint 를 순차적으로 이동하는 테스트 launch 파일.

목표 각도 시퀀스 (각 5 초 간격):
  T+3s  :  yaw= 0.5 rad, hinge= 0.0 rad
  T+8s  :  yaw=-0.5 rad, hinge= 0.3 rad
  T+13s :  yaw= 1.0 rad, hinge=-0.3 rad
  T+18s :  yaw=-1.0 rad, hinge= 0.5 rad
  T+23s :  yaw= 0.0 rad, hinge= 0.0 rad

대상 ROS2 배포판: Jazzy + Gazebo Sim (Harmonic)
"""

from launch import LaunchDescription
from launch.actions import ExecuteProcess, TimerAction


CONTROLLER_TOPIC = '/arm_controller/commands'


def _pub_cmd(yaw_rad: float, hinge_rad: float) -> ExecuteProcess:
    """yaw/hinge 목표 각도를 arm_controller 에 1회 퍼블리시."""
    msg = f'{{data: [{yaw_rad}, {hinge_rad}]}}'
    return ExecuteProcess(
        cmd=[
            'ros2', 'topic', 'pub',
            '--once',
            CONTROLLER_TOPIC,
            'std_msgs/msg/Float64MultiArray',
            msg,
        ],
        output='screen',
        name=f'pub_yaw{yaw_rad}_hinge{hinge_rad}'.replace('-', 'm').replace('.', 'p'),
    )


def generate_launch_description():

    angle_sequence = [
        (3.0,   0.5,  0.0),
        (8.0,  -0.5,  0.3),
        (13.0,  1.0, -0.3),
        (18.0, -1.0,  0.5),
        (23.0,  0.0,  0.0),
    ]

    timed_pub_actions = [
        TimerAction(period=delay, actions=[_pub_cmd(yaw, hinge)])
        for delay, yaw, hinge in angle_sequence
    ]

    return LaunchDescription(timed_pub_actions)
