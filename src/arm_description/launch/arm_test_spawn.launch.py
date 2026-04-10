"""
arm_test_spawn.launch.py

Gazebo Sim(gz-sim) 환경에서 arm_test.urdf.xacro 로봇을 spawn하고
gz_ros2_control 컨트롤러를 로드하는 launch 파일.

대상: ROS2 Jazzy + Gazebo Sim(Harmonic)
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

    pkg_arm = get_package_share_directory('arm_description')
    pkg_ros_gz_sim = get_package_share_directory('ros_gz_sim')

    xacro_file = os.path.join(pkg_arm, 'urdf', 'arm_test.urdf.xacro')

    declare_use_sim_time = DeclareLaunchArgument(
        'use_sim_time', default_value='true',
        description='시뮬레이션 시각 사용 여부',
    )
    declare_world = DeclareLaunchArgument(
        'world', default_value='empty.sdf',
        description='Gazebo Sim 월드 파일',
    )
    declare_x = DeclareLaunchArgument('x', default_value='0.0')
    declare_y = DeclareLaunchArgument('y', default_value='0.0')
    declare_z = DeclareLaunchArgument('z', default_value='0.1')

    use_sim_time = LaunchConfiguration('use_sim_time')
    world = LaunchConfiguration('world')
    x = LaunchConfiguration('x')
    y = LaunchConfiguration('y')
    z = LaunchConfiguration('z')

    robot_description_content = Command(['xacro ', xacro_file])

    # Gazebo Sim 실행
    gz_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_ros_gz_sim, 'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={
            'gz_args': ['-r ', world],
        }.items(),
    )

    # robot_state_publisher
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{
            'robot_description': robot_description_content,
            'use_sim_time': use_sim_time,
        }],
    )

    # Gazebo Sim에 로봇 스폰
    spawn_entity_node = Node(
        package='ros_gz_sim',
        executable='create',
        name='spawn_arm_test',
        output='screen',
        arguments=[
            '-topic', '/robot_description',
            '-name', 'arm_2dof',
            '-x', x,
            '-y', y,
            '-z', z,
        ],
    )

    # ROS <-> Gazebo 클럭 브릿지
    clock_bridge_node = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        name='clock_bridge',
        output='screen',
        arguments=['/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock'],
    )

    # joint_state_broadcaster 스포너 (controller_manager 준비 후)
    joint_state_broadcaster_spawner = TimerAction(
        period=3.0,
        actions=[Node(
            package='controller_manager',
            executable='spawner',
            name='joint_state_broadcaster_spawner',
            output='screen',
            arguments=[
                'joint_state_broadcaster',
                '--controller-manager', '/controller_manager',
            ],
        )],
    )

    # arm_controller 스포너
    arm_controller_spawner = TimerAction(
        period=4.0,
        actions=[Node(
            package='controller_manager',
            executable='spawner',
            name='arm_controller_spawner',
            output='screen',
            arguments=[
                'arm_controller',
                '--controller-manager', '/controller_manager',
            ],
        )],
    )

    return LaunchDescription([
        declare_use_sim_time,
        declare_world,
        declare_x,
        declare_y,
        declare_z,
        gz_sim,
        robot_state_publisher_node,
        spawn_entity_node,
        clock_bridge_node,
        joint_state_broadcaster_spawner,
        arm_controller_spawner,
    ])
