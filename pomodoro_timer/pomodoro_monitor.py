#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Your Name
# SPDX-License-Identifier: BSD-3-Clause

import rclpy
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile
from std_msgs.msg import Int32, String


class PomodoroMonitor(Node):
    """Show the state of pomodoro_timer as text."""

    def __init__(self):
        super().__init__('pomodoro_monitor')
        self.phase = 'unknown'
        latched = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.create_subscription(String, 'pomodoro/phase', self.cb_phase, latched)
        self.create_subscription(Int32, 'pomodoro/remaining', self.cb_remaining, 10)

    def cb_phase(self, msg):
        self.phase = msg.data
        self.get_logger().info(f'phase: {msg.data}')

    def cb_remaining(self, msg):
        minutes, seconds = divmod(max(0, msg.data), 60)
        self.get_logger().info(f'[{self.phase}] {minutes:02d}:{seconds:02d}')


def main():
    rclpy.init()
    node = PomodoroMonitor()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
