# Gamepad GUI Control System Setup Guide

This guide covers the setup and usage of the remote gamepad control system with PyQt5 GUI visualization.

## System Architecture

```
Base Station                    Network                    Rover
├── PS4 Controller     ─────────────────────────>    ├── twist_to_can_node
├── joy_node                    /cmd_vel             └── CAN Bus → Motors
├── remote_gamepad_control                          
└── gamepad_status_gui         
```

## Prerequisites

### Base Station Requirements
- Ubuntu 22.04 with ROS 2 Humble
- Python 3.10+
- PyQt5
- PS4 Controller (USB or Bluetooth)

### Rover Requirements
- ROS 2 Humble
- CAN interface configured
- diff_drive_can package installed

## Installation

### 1. Install Dependencies

```bash
# On Base Station
sudo apt update
sudo apt install python3-pyqt5 ros-humble-joy

# Install Python packages
pip3 install PyQt5
```

### 2. Build the Package

```bash
cd ~/Desktop/drive
colcon build --packages-select diff_drive_can
source install/setup.bash
```

## Configuration

### 1. Network Setup

Both systems must be on the same network with matching ROS_DOMAIN_ID:

```bash
# Add to ~/.bashrc on both systems
export ROS_DOMAIN_ID=42
```

### 2. Firewall Configuration

```bash
# Allow DDS communication
sudo ufw allow 7400:7500/udp
sudo ufw allow 7410:7420/udp
```

## Usage

### On the Rover

Launch only the CAN control node:

```bash
ros2 launch diff_drive_can twist_to_can_only.launch.py
```

### On the Base Station

1. **Connect PS4 Controller**
   ```bash
   # Check if controller is detected
   ls /dev/input/js*
   ```

2. **Launch Control System**
   ```bash
   # Terminal 1: Launch gamepad control
   ros2 launch diff_drive_can base_station_control.launch.py
   
   # Terminal 2: Launch GUI (optional)
   ./src/UWR-2025-Drive/scripts/launch_gamepad_gui.sh
   ```

## GUI Features

### Status Indicators
- **Green**: All systems connected
- **Yellow**: Partial connection
- **Red**: No data/Error

### Controls
- **Left Stick**: Movement (forward/backward, turning)
- **L1**: Emergency Stop Toggle
- **R1**: Turbo Mode
- **GUI**: Real-time visualization of all inputs

### Displayed Information
- Joystick positions with deadzone
- Current velocity commands
- Button states
- Connection status
- Update rates

## Troubleshooting

### No Controller Input
```bash
# Test joystick
jstest /dev/input/js0

# Check ROS topics
ros2 topic list
ros2 topic echo /joy
```

### Network Issues
```bash
# Check connectivity
ping <ROVER_IP>

# Verify ROS discovery
ros2 node list
ros2 topic list
```

### GUI Not Receiving Data
1. Check ROS_DOMAIN_ID matches on both systems
2. Verify topics are publishing: `ros2 topic hz /cmd_vel`
3. Check firewall settings

## Safety Features

1. **Emergency Stop (L1)**: Immediately stops all motion
2. **Timeout Protection**: Motors stop after 5 seconds without commands
3. **Heartbeat**: Continuous connection monitoring
4. **Ramping**: Smooth acceleration/deceleration

## Advanced Configuration

Edit parameters in `config/diff_drive_params.yaml`:
- `max_linear_speed`: Maximum forward/backward speed (m/s)
- `max_angular_speed`: Maximum turning speed (rad/s)
- `cmd_vel_timeout`: Safety timeout duration
- `deadzone`: Joystick deadzone threshold

## Testing

1. **Local Test** (on rover):
   ```bash
   ros2 launch diff_drive_can diff_drive_can.launch.py
   ```

2. **Remote Test**:
   ```bash
   # Monitor commands being sent
   ros2 topic echo /cmd_vel
   ```

3. **GUI Test**:
   - Move joysticks and verify visualization
   - Press buttons and check indicators
   - Monitor velocity bars

## Support

For issues or questions:
- Check system logs: `ros2 run diff_drive_can twist_to_can_node --ros-args --log-level debug`
- Monitor CAN bus: `candump can0`