"""
view_robot.launch.py

Gazebo 없이 RViz2 + joint_state_publisher_gui 만으로 URDF를 확인하는 launch 파일.

실행 노드:
  1. robot_state_publisher  -- URDF → TF 브로드캐스터
  2. joint_state_publisher_gui -- 관절 슬라이더 GUI (elbow_joint 수동 조작)
  3. rviz2                  -- 3D 시각화

대상 ROS2 배포판: Humble / Jazzy
"""

import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node

import xacro


def generate_launch_description():

    pkg_arm = get_package_share_directory('arm_description')

    xacro_file = os.path.join(pkg_arm, 'urdf', 'arm_test.urdf.xacro')

    # ── LaunchArgument ─────────────────────────────────────────────
    declare_use_sim_time = DeclareLaunchArgument(
        'use_sim_time',
        default_value='false',
        description='RViz 전용 확인이므로 기본값 false',
    )

    use_sim_time = LaunchConfiguration('use_sim_time')

    # ── robot_description: xacro → URDF 문자열 ─────────────────────
    robot_description_content = Command(['xacro ', xacro_file])

    # ── robot_state_publisher ──────────────────────────────────────
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[
            {
                'robot_description': robot_description_content,
                'use_sim_time': use_sim_time,
            }
        ],
    )

    # ── joint_state_publisher_gui ──────────────────────────────────
    # 이 노드는 ros-<distro>-joint-state-publisher-gui 패키지가
    #       설치되어 있어야 함.
    #       `sudo apt install ros-$ROS_DISTRO-joint-state-publisher-gui`
    joint_state_publisher_gui_node = Node(
        package='joint_state_publisher_gui',
        executable='joint_state_publisher_gui',
        name='joint_state_publisher_gui',
        output='screen',
        parameters=[{'use_sim_time': use_sim_time}],
    )

    # ── rviz2 ──────────────────────────────────────────────────────
    rviz_config = os.path.join(pkg_arm, 'rviz', 'urdf_config.rviz')
    rviz2_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', rviz_config],
        parameters=[{'use_sim_time': use_sim_time}],
    )

    return LaunchDescription([
        declare_use_sim_time,
        robot_state_publisher_node,
        joint_state_publisher_gui_node,
        rviz2_node,
    ])
