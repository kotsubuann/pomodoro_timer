#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Your Name
# SPDX-License-Identifier: BSD-3-Clause

import math
import sys
import time

import rclpy
from rcl_interfaces.msg import ParameterDescriptor
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile
from std_msgs.msg import Int32, String
from std_srvs.srv import SetBool, Trigger


class PomodoroTimer(Node):
    """Repeat a work period (A) and a break period (B)."""

    def __init__(self):
        super().__init__('pomodoro_timer')

        any_type = ParameterDescriptor(dynamic_typing=True)
        self.declare_parameter('work_sec', 1500.0, any_type)
        self.declare_parameter('break_sec', 300.0, any_type)
        self.declare_parameter('cycles', 0, any_type)

        self.durations = {
            'work': self.read_duration('work_sec'),
            'break': self.read_duration('break_sec'),
        }
        self.max_cycles = self.read_cycles()

        latched = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.pub_phase = self.create_publisher(String, 'pomodoro/phase', latched)
        self.pub_remaining = self.create_publisher(Int32, 'pomodoro/remaining', 10)
        self.create_service(SetBool, 'pomodoro/pause', self.cb_pause)
        self.create_service(Trigger, 'pomodoro/reset', self.cb_reset)

        self.start()
        self.create_timer(0.1, self.cb_tick)

    def read_duration(self, name):
        value = self.get_parameter(name).value
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f'{name} must be a number: {value!r}')
        if not math.isfinite(value) or value <= 0:
            raise ValueError(f'{name} must be a positive number: {value!r}')
        return float(value)

    def read_cycles(self):
        value = self.get_parameter('cycles').value
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError(f'cycles must be an integer >= 0: {value!r}')
        return value

    def start(self):
        self.cycle = 1
        self.paused = False
        self.finished = False
        self.last_time = time.monotonic()
        self.enter_phase('work')

    def enter_phase(self, phase, carry=0.0):
        self.phase = phase
        self.remaining = self.durations[phase] + carry
        self.last_published = None
        self.pub_phase.publish(String(data=phase))
        self.get_logger().info(
            f'cycle {self.cycle}: {phase} ({self.durations[phase]:g} s)')
        self.publish_remaining()

    def publish_remaining(self):
        sec = max(0, math.ceil(self.remaining))
        if sec != self.last_published:
            self.pub_remaining.publish(Int32(data=sec))
            self.last_published = sec

    def cb_tick(self):
        now = time.monotonic()
        dt = now - self.last_time
        self.last_time = now
        if self.paused or self.finished:
            return

        self.remaining -= dt
        while self.remaining <= 0 and not self.finished:
            if self.phase == 'work':
                self.enter_phase('break', self.remaining)
            elif self.max_cycles > 0 and self.cycle >= self.max_cycles:
                self.finish()
            else:
                self.cycle += 1
                self.enter_phase('work', self.remaining)

        if not self.finished:
            self.publish_remaining()

    def finish(self):
        self.finished = True
        self.remaining = 0.0
        self.publish_remaining()
        self.pub_phase.publish(String(data='finished'))
        self.get_logger().info(f'finished {self.max_cycles} cycles')

    def cb_pause(self, request, response):
        self.paused = request.data
        response.success = True
        response.message = 'paused' if self.paused else 'resumed'
        self.get_logger().info(response.message)
        return response

    def cb_reset(self, request, response):
        self.start()
        response.success = True
        response.message = 'reset'
        return response


def main():
    rclpy.init()
    try:
        node = PomodoroTimer()
    except ValueError as e:
        print(f'pomodoro_timer: {e}', file=sys.stderr)
        rclpy.try_shutdown()
        sys.exit(1)

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
