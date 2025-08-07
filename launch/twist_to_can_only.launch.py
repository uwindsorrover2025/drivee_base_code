#!/usr/bin/env python3
"""
Twist to CAN Only Launch File

Launches only the twist_to_can_node for rover-side operation
when controlling from base station
"""

from launch import LaunchDescription
from launch_ros.actions import Node
from launch.substitutions import PathJoinSubstitution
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
    
    # Twist to CAN node only
    twist_to_can_node = Node(
        package='diff_drive_can',
        executable='twist_to_can_node',
        name='twist_to_can_node',
        parameters=[config_file],
        output='screen',
        emulate_tty=True
    )
    
    return LaunchDescription([
        twist_to_can_node
    ])