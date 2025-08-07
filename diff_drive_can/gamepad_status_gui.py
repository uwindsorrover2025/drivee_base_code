#!/usr/bin/env python3
"""
Gamepad Status GUI
Real-time visualization of PS4 controller input and rover control status
"""

import sys
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Joy
from geometry_msgs.msg import Twist
from PyQt5.QtWidgets import *
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QThread
from PyQt5.QtGui import QPainter, QColor, QBrush, QPen, QFont
import math

class ROSWorker(QThread):
    """Separate thread for ROS operations"""
    joy_received = pyqtSignal(list, list)  # axes, buttons
    twist_received = pyqtSignal(float, float)  # linear, angular
    connection_status = pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        self.node = None
        
    def run(self):
        """Run ROS node in separate thread"""
        rclpy.init()
        self.node = GamepadMonitorNode()
        
        # Connect signals
        self.node.joy_callback = self.handle_joy
        self.node.twist_callback = self.handle_twist
        
        try:
            rclpy.spin(self.node)
        except Exception as e:
            self.connection_status.emit(f"Error: {str(e)}")
        finally:
            if self.node:
                self.node.destroy_node()
            rclpy.shutdown()
    
    def handle_joy(self, axes, buttons):
        self.joy_received.emit(axes, buttons)
        
    def handle_twist(self, linear, angular):
        self.twist_received.emit(linear, angular)

class GamepadMonitorNode(Node):
    def __init__(self):
        super().__init__('gamepad_monitor_node')
        
        # Callbacks to be set by ROSWorker
        self.joy_callback = None
        self.twist_callback = None
        
        # Subscribers
        self.joy_sub = self.create_subscription(
            Joy, '/joy', self._joy_callback, 10
        )
        
        self.twist_sub = self.create_subscription(
            Twist, '/cmd_vel', self._twist_callback, 10
        )
        
    def _joy_callback(self, msg):
        if self.joy_callback:
            self.joy_callback(list(msg.axes), list(msg.buttons))
            
    def _twist_callback(self, msg):
        if self.twist_callback:
            self.twist_callback(msg.linear.x, msg.angular.z)

class JoystickWidget(QWidget):
    """Custom widget to display joystick position"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(200, 200)
        self.x_value = 0.0
        self.y_value = 0.0
        
    def set_values(self, x, y):
        self.x_value = max(-1.0, min(1.0, x))
        self.y_value = max(-1.0, min(1.0, y))
        self.update()
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Widget dimensions
        w = self.width()
        h = self.height()
        size = min(w, h) - 20
        center_x = w // 2
        center_y = h // 2
        
        # Draw outer circle
        painter.setPen(QPen(Qt.black, 2))
        painter.setBrush(QBrush(Qt.lightGray))
        painter.drawEllipse(center_x - size//2, center_y - size//2, size, size)
        
        # Draw crosshair
        painter.setPen(QPen(Qt.darkGray, 1))
        painter.drawLine(center_x - size//2, center_y, center_x + size//2, center_y)
        painter.drawLine(center_x, center_y - size//2, center_x, center_y + size//2)
        
        # Draw deadzone circle
        deadzone_size = size * 0.1  # 10% deadzone
        painter.setPen(QPen(Qt.gray, 1, Qt.DashLine))
        painter.setBrush(Qt.NoBrush)
        painter.drawEllipse(
            center_x - deadzone_size//2, 
            center_y - deadzone_size//2, 
            deadzone_size, 
            deadzone_size
        )
        
        # Draw joystick position
        stick_x = center_x + (self.x_value * size * 0.4)
        stick_y = center_y - (self.y_value * size * 0.4)  # Invert Y
        
        # Draw line from center to stick position
        painter.setPen(QPen(QColor(0, 100, 200), 2))
        painter.drawLine(center_x, center_y, stick_x, stick_y)
        
        # Draw stick
        painter.setPen(QPen(Qt.black, 2))
        painter.setBrush(QBrush(QColor(0, 150, 255)))
        painter.drawEllipse(stick_x - 10, stick_y - 10, 20, 20)

class VelocityWidget(QWidget):
    """Widget to display linear and angular velocity"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(300, 200)
        self.linear_vel = 0.0
        self.angular_vel = 0.0
        self.max_linear = 2.0
        self.max_angular = 1.64
        
    def set_velocities(self, linear, angular):
        self.linear_vel = linear
        self.angular_vel = angular
        self.update()
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        w = self.width()
        h = self.height()
        
        # Draw linear velocity bar
        painter.setPen(QPen(Qt.black, 2))
        painter.setFont(QFont("Arial", 10))
        painter.drawText(10, 20, "Linear Velocity (m/s)")
        
        # Background
        bar_y = 30
        bar_height = 40
        painter.setBrush(QBrush(Qt.lightGray))
        painter.drawRect(10, bar_y, w - 20, bar_height)
        
        # Velocity bar
        if self.linear_vel >= 0:
            painter.setBrush(QBrush(QColor(0, 200, 0)))
            bar_width = (self.linear_vel / self.max_linear) * (w - 20) / 2
            painter.drawRect(w//2, bar_y, bar_width, bar_height)
        else:
            painter.setBrush(QBrush(QColor(200, 0, 0)))
            bar_width = (-self.linear_vel / self.max_linear) * (w - 20) / 2
            painter.drawRect(w//2 - bar_width, bar_y, bar_width, bar_height)
            
        # Center line
        painter.setPen(QPen(Qt.black, 2))
        painter.drawLine(w//2, bar_y, w//2, bar_y + bar_height)
        
        # Value text
        painter.drawText(w//2 - 30, bar_y + bar_height + 20, f"{self.linear_vel:.2f}")
        
        # Draw angular velocity bar
        painter.drawText(10, 110, "Angular Velocity (rad/s)")
        
        # Background
        bar_y = 120
        painter.setBrush(QBrush(Qt.lightGray))
        painter.drawRect(10, bar_y, w - 20, bar_height)
        
        # Velocity bar
        if self.angular_vel >= 0:
            painter.setBrush(QBrush(QColor(0, 0, 200)))
            bar_width = (self.angular_vel / self.max_angular) * (w - 20) / 2
            painter.drawRect(w//2, bar_y, bar_width, bar_height)
        else:
            painter.setBrush(QBrush(QColor(200, 0, 200)))
            bar_width = (-self.angular_vel / self.max_angular) * (w - 20) / 2
            painter.drawRect(w//2 - bar_width, bar_y, bar_width, bar_height)
            
        # Center line
        painter.setPen(QPen(Qt.black, 2))
        painter.drawLine(w//2, bar_y, w//2, bar_y + bar_height)
        
        # Value text
        painter.drawText(w//2 - 30, bar_y + bar_height + 20, f"{self.angular_vel:.2f}")

class GamepadStatusGUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.initUI()
        
        # ROS worker thread
        self.ros_worker = ROSWorker()
        self.ros_worker.joy_received.connect(self.update_joy_display)
        self.ros_worker.twist_received.connect(self.update_twist_display)
        self.ros_worker.connection_status.connect(self.update_connection_status)
        self.ros_worker.start()
        
        # Status update timer
        self.status_timer = QTimer()
        self.status_timer.timeout.connect(self.update_status)
        self.status_timer.start(100)  # 10Hz update
        
        self.last_joy_time = 0
        self.last_twist_time = 0
        
    def initUI(self):
        self.setWindowTitle('Gamepad Status Monitor')
        self.setGeometry(100, 100, 800, 600)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)
        
        # Status bar
        self.status_label = QLabel("Status: Connecting...")
        self.status_label.setStyleSheet(
            "QLabel { background-color: yellow; padding: 10px; font-size: 14px; }"
        )
        main_layout.addWidget(self.status_label)
        
        # Joystick section
        joystick_group = QGroupBox("Joystick Input")
        joystick_layout = QHBoxLayout()
        joystick_group.setLayout(joystick_layout)
        
        # Left stick (movement)
        left_frame = QFrame()
        left_frame.setFrameStyle(QFrame.Box)
        left_layout = QVBoxLayout()
        left_frame.setLayout(left_layout)
        left_layout.addWidget(QLabel("Movement (Left Stick)"))
        self.left_stick = JoystickWidget()
        left_layout.addWidget(self.left_stick)
        joystick_layout.addWidget(left_frame)
        
        # Right stick (if needed for camera)
        right_frame = QFrame()
        right_frame.setFrameStyle(QFrame.Box)
        right_layout = QVBoxLayout()
        right_frame.setLayout(right_layout)
        right_layout.addWidget(QLabel("Camera (Right Stick)"))
        self.right_stick = JoystickWidget()
        right_layout.addWidget(self.right_stick)
        joystick_layout.addWidget(right_frame)
        
        main_layout.addWidget(joystick_group)
        
        # Velocity display
        velocity_group = QGroupBox("Commanded Velocities")
        velocity_layout = QVBoxLayout()
        velocity_group.setLayout(velocity_layout)
        self.velocity_widget = VelocityWidget()
        velocity_layout.addWidget(self.velocity_widget)
        main_layout.addWidget(velocity_group)
        
        # Button status
        button_group = QGroupBox("Button Status")
        button_layout = QGridLayout()
        button_group.setLayout(button_layout)
        
        # Create button indicators
        self.button_indicators = []
        button_names = [
            "X", "Circle", "Triangle", "Square",
            "L1", "R1", "L2", "R2",
            "Share", "Options", "PS", 
            "L3", "R3", "DPad Up", "DPad Down",
            "DPad Left", "DPad Right"
        ]
        
        for i, name in enumerate(button_names):
            label = QLabel(name)
            indicator = QLabel("○")
            indicator.setAlignment(Qt.AlignCenter)
            indicator.setStyleSheet(
                "QLabel { background-color: lightgray; "
                "border: 2px solid black; border-radius: 10px; "
                "min-width: 20px; min-height: 20px; }"
            )
            self.button_indicators.append(indicator)
            
            row = i // 6
            col = (i % 6) * 2
            button_layout.addWidget(label, row, col)
            button_layout.addWidget(indicator, row, col + 1)
            
        main_layout.addWidget(button_group)
        
        # Info panel
        info_group = QGroupBox("System Information")
        info_layout = QVBoxLayout()
        info_group.setLayout(info_layout)
        
        self.info_label = QLabel("Waiting for data...")
        self.info_label.setFont(QFont("Courier", 10))
        info_layout.addWidget(self.info_label)
        
        main_layout.addWidget(info_group)
        
    def update_joy_display(self, axes, buttons):
        """Update joystick display with new data"""
        import time
        self.last_joy_time = time.time()
        
        # Update left stick (movement)
        if len(axes) >= 2:
            self.left_stick.set_values(axes[0], axes[1])
            
        # Update right stick (if available)
        if len(axes) >= 4:
            self.right_stick.set_values(axes[2], axes[3])
            
        # Update button indicators
        for i, indicator in enumerate(self.button_indicators):
            if i < len(buttons):
                if buttons[i]:
                    indicator.setText("●")
                    indicator.setStyleSheet(
                        "QLabel { background-color: lime; "
                        "border: 2px solid black; border-radius: 10px; "
                        "min-width: 20px; min-height: 20px; }"
                    )
                else:
                    indicator.setText("○")
                    indicator.setStyleSheet(
                        "QLabel { background-color: lightgray; "
                        "border: 2px solid black; border-radius: 10px; "
                        "min-width: 20px; min-height: 20px; }"
                    )
                    
    def update_twist_display(self, linear, angular):
        """Update velocity display"""
        import time
        self.last_twist_time = time.time()
        self.velocity_widget.set_velocities(linear, angular)
        
    def update_connection_status(self, status):
        """Update connection status display"""
        self.status_label.setText(f"Status: {status}")
        if "Error" in status:
            self.status_label.setStyleSheet(
                "QLabel { background-color: red; color: white; "
                "padding: 10px; font-size: 14px; }"
            )
            
    def update_status(self):
        """Update overall system status"""
        import time
        current_time = time.time()
        
        joy_ok = (current_time - self.last_joy_time) < 0.5
        twist_ok = (current_time - self.last_twist_time) < 0.5
        
        if joy_ok and twist_ok:
            self.status_label.setText("Status: Connected - All Systems OK")
            self.status_label.setStyleSheet(
                "QLabel { background-color: lime; padding: 10px; font-size: 14px; }"
            )
        elif joy_ok:
            self.status_label.setText("Status: Gamepad OK - Waiting for cmd_vel")
            self.status_label.setStyleSheet(
                "QLabel { background-color: yellow; padding: 10px; font-size: 14px; }"
            )
        elif twist_ok:
            self.status_label.setText("Status: cmd_vel OK - No gamepad input")
            self.status_label.setStyleSheet(
                "QLabel { background-color: orange; padding: 10px; font-size: 14px; }"
            )
        else:
            self.status_label.setText("Status: No data received")
            self.status_label.setStyleSheet(
                "QLabel { background-color: red; color: white; "
                "padding: 10px; font-size: 14px; }"
            )
            
        # Update info panel
        info_text = f"""
Joy Topic: /joy
Cmd Vel Topic: /cmd_vel
Joy Rate: {'OK' if joy_ok else 'TIMEOUT'}
Twist Rate: {'OK' if twist_ok else 'TIMEOUT'}
        """
        self.info_label.setText(info_text.strip())
        
    def closeEvent(self, event):
        """Clean shutdown"""
        self.ros_worker.quit()
        self.ros_worker.wait()
        event.accept()

def main():
    app = QApplication(sys.argv)
    gui = GamepadStatusGUI()
    gui.show()
    sys.exit(app.exec_())

if __name__ == '__main__':
    main()