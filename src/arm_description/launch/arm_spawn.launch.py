"""
arm_spawn.launch.py

Gazebo Classic 환경에서 arm_description 로봇을 spawn하고
ros2_control 컨트롤러를 로드하는 launch 파일.

대상 ROS2 배포판: Humble / Jazzy (Gazebo Classic 11 기준)
"""

import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    IncludeLaunchDescription,
    TimerAction,
)
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():

    # ── 패키지 경로 ────────────────────────────────────────────────
    pkg_arm = get_package_share_directory('arm_description')
    pkg_gazebo_ros = get_package_share_directory('gazebo_ros')

    xacro_file = os.path.join(pkg_arm, 'urdf', 'arm.urdf.xacro')

    # ── LaunchArgument 선언 ────────────────────────────────────────
    declare_use_sim_time = DeclareLaunchArgument(
        'use_sim_time',
        default_value='true',
        description='시뮬레이션 시각 사용 여부',
    )
    declare_x = DeclareLaunchArgument(
        'x', default_value='0.0', description='spawn X 좌표 [m]'
    )
    declare_y = DeclareLaunchArgument(
        'y', default_value='0.0', description='spawn Y 좌표 [m]'
    )
    declare_z = DeclareLaunchArgument(
        'z', default_value='0.5', description='spawn Z 좌표 [m]'
    )
    declare_robot_name = DeclareLaunchArgument(
        'robot_name', default_value='arm_robot', description='Gazebo 엔티티 이름'
    )
    declare_world = DeclareLaunchArgument(
        'world',
        default_value='empty.world',
        description='Gazebo 월드 파일 이름',
    )

    # ── LaunchConfiguration 바인딩 ─────────────────────────────────
    use_sim_time = LaunchConfiguration('use_sim_time')
    x = LaunchConfiguration('x')
    y = LaunchConfiguration('y')
    z = LaunchConfiguration('z')
    robot_name = LaunchConfiguration('robot_name')
    world = LaunchConfiguration('world')

    # ── robot_description: xacro → URDF 문자열 ─────────────────────
    robot_description_content = Command(['xacro ', xacro_file])

    # ── Gazebo Classic 실행 (gzserver + gzclient) ──────────────────
    # gazebo_ros 패키지의 gzserver.launch.py / gzclient.launch.py 를
    #       IncludeLaunchDescription 으로 호출.
    gazebo_server = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_gazebo_ros, 'launch', 'gzserver.launch.py')
        ),
        launch_arguments={'world': world, 'verbose': 'false'}.items(),
    )
    gazebo_client = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_gazebo_ros, 'launch', 'gzclient.launch.py')
        ),
    )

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

    # ── Gazebo entity spawn ────────────────────────────────────────
    # spawn_entity.py 는 gazebo_ros 패키지에 포함되어 있음.
    #       -topic /robot_description 으로 robot_state_publisher 에서
    #       URDF 문자열을 읽어 Gazebo에 모델을 생성함.
    spawn_entity_node = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        name='spawn_entity',
        output='screen',
        arguments=[
            '-topic', '/robot_description',
            '-entity', robot_name,
            '-x', x,
            '-y', y,
            '-z', z,
        ],
    )

    # ── joint_state_broadcaster spawner ───────────────────────────
    # ros2_control_node(controller_manager)는 gazebo_ros2_control
    #       플러그인이 Gazebo 내부에서 자동으로 생성하므로 별도 Node 불필요.
    #       spawner 는 controller_manager 가 준비된 후 실행되어야 하므로
    #       TimerAction 으로 3 초 지연.
    joint_state_broadcaster_spawner = TimerAction(
        period=3.0,
        actions=[
            Node(
                package='controller_manager',
                executable='spawner',
                name='joint_state_broadcaster_spawner',
                output='screen',
                arguments=[
                    'joint_state_broadcaster',
                    '--controller-manager', '/controller_manager',
                ],
            )
        ],
    )

    # ── arm_controller spawner ─────────────────────────────────────
    arm_controller_spawner = TimerAction(
        period=4.0,
        actions=[
            Node(
                package='controller_manager',
                executable='spawner',
                name='arm_controller_spawner',
                output='screen',
                arguments=[
                    'arm_controller',
                    '--controller-manager', '/controller_manager',
                ],
            )
        ],
    )

    # ── LaunchDescription 조립 ─────────────────────────────────────
    return LaunchDescription([
        declare_use_sim_time,
        declare_x,
        declare_y,
        declare_z,
        declare_robot_name,
        declare_world,
        gazebo_server,
        gazebo_client,
        robot_state_publisher_node,
        spawn_entity_node,
        joint_state_broadcaster_spawner,
        arm_controller_spawner,
    ])
