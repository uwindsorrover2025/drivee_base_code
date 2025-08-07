#!/usr/bin/env python3
"""
Remote Gamepad Control Node

Reads gamepad input and publishes to remote rover's cmd_vel topic
Includes network monitoring and safety features
"""

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy
from sensor_msgs.msg import Joy
from geometry_msgs.msg import Twist
from std_msgs.msg import Header
import time

class RemoteGamepadControl(Node):
    def __init__(self):
        super().__init__('remote_gamepad_control')
        
        # Declare parameters
        self.declare_parameter('linear_axis', 1)
        self.declare_parameter('angular_axis', 0)
        self.declare_parameter('max_linear_speed', 2.0)
        self.declare_parameter('max_angular_speed', 1.64)
        self.declare_parameter('deadzone', 0.1)
        self.declare_parameter('turbo_button', 5)
        self.declare_parameter('turbo_multiplier', 1.5)
        self.declare_parameter('emergency_stop_button', 4)
        self.declare_parameter('network_timeout', 0.5)
        self.declare_parameter('cmd_vel_topic', '/cmd_vel')
        
        # Get parameters
        self.linear_axis = self.get_parameter('linear_axis').value
        self.angular_axis = self.get_parameter('angular_axis').value
        self.max_linear_speed = self.get_parameter('max_linear_speed').value
        self.max_angular_speed = self.get_parameter('max_angular_speed').value
        self.deadzone = self.get_parameter('deadzone').value
        self.turbo_button = self.get_parameter('turbo_button').value
        self.turbo_multiplier = self.get_parameter('turbo_multiplier').value
        self.emergency_stop_button = self.get_parameter('emergency_stop_button').value
        self.network_timeout = self.get_parameter('network_timeout').value
        self.cmd_vel_topic = self.get_parameter('cmd_vel_topic').value
        
        # State
        self.emergency_stop_active = False
        self.last_emergency_button_state = 0
        self.last_publish_time = time.time()
        self.connection_status = "Unknown"
        
        # QoS profile for reliable communication
        qos_profile = QoSProfile(
            reliability=ReliabilityPolicy.RELIABLE,
            history=HistoryPolicy.KEEP_LAST,
            depth=10
        )
        
        # Publishers and subscribers
        self.twist_pub = self.create_publisher(
            Twist, 
            self.cmd_vel_topic, 
            qos_profile
        )
        
        self.joy_sub = self.create_subscription(
            Joy, 
            '/joy', 
            self.joy_callback, 
            10
        )
        
        # Status timer
        self.status_timer = self.create_timer(1.0, self.print_status)
        
        # Heartbeat timer for network monitoring
        self.heartbeat_timer = self.create_timer(0.1, self.send_heartbeat)
        
        self.get_logger().info(f'Remote Gamepad Control initialized')
        self.get_logger().info(f'Publishing to: {self.cmd_vel_topic}')
    
    def apply_deadzone(self, value):
        """Apply deadzone to joystick input"""
        if abs(value) < self.deadzone:
            return 0.0
        sign = 1.0 if value > 0 else -1.0
        return sign * (abs(value) - self.deadzone) / (1.0 - self.deadzone)
    
    def joy_callback(self, msg):
        """Process joystick input"""
        # Check array bounds
        if len(msg.axes) <= max(self.linear_axis, self.angular_axis):
            return
        if len(msg.buttons) <= max(self.turbo_button, self.emergency_stop_button):
            return
        
        # Handle emergency stop
        emergency_button = msg.buttons[self.emergency_stop_button]
        if emergency_button and not self.last_emergency_button_state:
            self.emergency_stop_active = not self.emergency_stop_active
            if self.emergency_stop_active:
                self.get_logger().warn('🛑 EMERGENCY STOP ACTIVATED!')
                # Send stop command immediately
                self.publish_twist(0.0, 0.0)
            else:
                self.get_logger().info('✅ Emergency stop deactivated')
        self.last_emergency_button_state = emergency_button
        
        # If emergency stop is active, ignore other inputs
        if self.emergency_stop_active:
            return
        
        # Get joystick values
        linear_raw = -msg.axes[self.linear_axis]
        angular_raw = msg.axes[self.angular_axis]
        
        # Apply deadzone
        linear = self.apply_deadzone(linear_raw)
        angular = self.apply_deadzone(angular_raw)
        
        # Check turbo mode
        turbo_active = bool(msg.buttons[self.turbo_button])
        speed_multiplier = self.turbo_multiplier if turbo_active else 1.0
        
        # Calculate speeds
        linear_speed = linear * self.max_linear_speed * speed_multiplier
        angular_speed = angular * self.max_angular_speed * speed_multiplier
        
        # Publish
        self.publish_twist(linear_speed, angular_speed)
        
        # Update status
        if abs(linear_speed) > 0.01 or abs(angular_speed) > 0.01:
            turbo_str = " (TURBO)" if turbo_active else ""
            self.get_logger().debug(
                f'Command: linear={linear_speed:.2f} m/s, '
                f'angular={angular_speed:.2f} rad/s{turbo_str}'
            )
    
    def publish_twist(self, linear, angular):
        """Publish twist message with timestamp"""
        twist = Twist()
        twist.linear.x = linear
        twist.angular.z = angular
        
        self.twist_pub.publish(twist)
        self.last_publish_time = time.time()
        self.connection_status = "Active"
    
    def send_heartbeat(self):
        """Send periodic heartbeat when idle"""
        time_since_last = time.time() - self.last_publish_time
        if time_since_last > 0.5 and not self.emergency_stop_active:
            # Send zero velocity as heartbeat
            self.publish_twist(0.0, 0.0)
    
    def print_status(self):
        """Print connection status"""
        time_since_last = time.time() - self.last_publish_time
        if time_since_last > self.network_timeout:
            self.connection_status = "Timeout"
        
        status_emoji = "🟢" if self.connection_status == "Active" else "🔴"
        self.get_logger().info(
            f'{status_emoji} Connection: {self.connection_status} | '
            f'Emergency Stop: {"ON" if self.emergency_stop_active else "OFF"}'
        )

def main(args=None):
    rclpy.init(args=args)
    
    try:
        node = RemoteGamepadControl()
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        # Send final stop command
        if 'node' in locals():
            node.publish_twist(0.0, 0.0)
            node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()