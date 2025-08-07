#!/bin/bash
# Launch script for Gamepad Status GUI

# Source ROS 2
source /opt/ros/humble/setup.bash

# Source local workspace if it exists
if [ -f ~/Desktop/drive/install/setup.bash ]; then
    source ~/Desktop/drive/install/setup.bash
fi

# Set ROS domain ID (must match rover)
export ROS_DOMAIN_ID=${ROS_DOMAIN_ID:-42}

echo "Starting Gamepad Status GUI..."
echo "ROS_DOMAIN_ID: $ROS_DOMAIN_ID"

# Launch the GUI
ros2 run diff_drive_can gamepad_status_gui