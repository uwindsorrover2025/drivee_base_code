#!/usr/bin/env python3
"""
Base Station Control Launch File

Launches PS4 controller input on base station to control rover remotely
"""

from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare

def generate_launch_description():
    # Get package share directory
    pkg_share = FindPackageShare('diff_drive_can')
    
    # Path to config file
    config_file = PathJoinSubstitution([
        pkg_share,
        'config',
        'diff_drive_params.yaml'
    ])
    
    # Launch arguments
    joy_dev_arg = DeclareLaunchArgument(
        'joy_dev',
        default_value='/dev/input/js0',
        description='Joystick device path'
    )
    
    rover_namespace_arg = DeclareLaunchArgument(
        'rover_namespace',
        default_value='',
        description='Namespace prefix for rover topics (if using namespaces)'
    )
    
    # Joy node
    joy_node = Node(
        package='joy',
        executable='joy_node',
        name='joy_node',
        parameters=[{
            'dev': LaunchConfiguration('joy_dev'),
            'deadzone': 0.1,
            'autorepeat_rate': 20.0,
        }],
        output='screen'
    )
    
    # Remote gamepad control node
    remote_gamepad_node = Node(
        package='diff_drive_can',
        executable='remote_gamepad_control',
        name='remote_gamepad_control',
        parameters=[config_file],
        output='screen',
        emulate_tty=True
    )
    
    return LaunchDescription([
        # Launch arguments
        joy_dev_arg,
        rover_namespace_arg,
        
        # Nodes
        joy_node,
        remote_gamepad_node
    ])