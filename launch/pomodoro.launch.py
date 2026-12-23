# SPDX-FileCopyrightText: 2026 Your Name
# SPDX-License-Identifier: BSD-3-Clause

import launch
import launch_ros.actions
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    args = [
        DeclareLaunchArgument('work_sec', default_value='1500'),
        DeclareLaunchArgument('break_sec', default_value='300'),
        DeclareLaunchArgument('cycles', default_value='0'),
    ]

    timer = launch_ros.actions.Node(
        package='pomodoro_timer',
        executable='pomodoro_timer',
        output='screen',
        parameters=[{
            'work_sec': LaunchConfiguration('work_sec'),
            'break_sec': LaunchConfiguration('break_sec'),
            'cycles': LaunchConfiguration('cycles'),
        }],
    )
    monitor = launch_ros.actions.Node(
        package='pomodoro_timer',
        executable='pomodoro_monitor',
        output='screen',
    )

    return launch.LaunchDescription(args + [timer, monitor])
