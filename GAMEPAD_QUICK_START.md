# Gamepad Control Quick Start Guide

## 🚀 Quick Setup (5 minutes)

### Prerequisites
- Both systems on same network
- PS4 controller available
- ROS 2 Humble installed

### Step 1: Install Dependencies (Base Station)
```bash
sudo apt install python3-pyqt5 ros-humble-joy
pip3 install PyQt5
```

### Step 2: Build Package (Both Systems)
```bash
cd ~/Desktop/drive
colcon build --packages-select diff_drive_can
source install/setup.bash
```

### Step 3: Set Network ID (Both Systems)
```bash
export ROS_DOMAIN_ID=42
```

## 🎮 Running the System

### On the Rover:
```bash
ros2 launch diff_drive_can twist_to_can_only.launch.py
```

### On the Base Station:
```bash
# Terminal 1: Control
ros2 launch diff_drive_can base_station_control.launch.py

# Terminal 2: GUI (optional)
./src/UWR-2025-Drive/scripts/launch_gamepad_gui.sh
```

## 🕹️ Controls
- **Left Stick**: Move forward/backward and turn
- **L1**: Emergency stop (toggle)
- **R1**: Turbo mode (hold)

## ✅ Quick Test
1. Move left stick → GUI shows movement
2. Check velocity bars update
3. Press L1 → Everything stops

## 🆘 Troubleshooting
- No controller? → Check `ls /dev/input/js*`
- No data? → Verify `ros2 topic echo /cmd_vel`
- GUI not connecting? → Check `echo $ROS_DOMAIN_ID`

## 📊 GUI Status Colors
- 🟢 Green = Connected
- 🟡 Yellow = Partial
- 🔴 Red = Disconnected

That's it! You're ready to drive! 🚗