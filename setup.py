# SPDX-FileCopyrightText: 2026 kotsubu
# SPDX-License-Identifier: BSD-3-Clause

import os
from glob import glob

from setuptools import setup

package_name = 'pomodoro_timer'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='kotsubu',
    maintainer_email='harunayamagishi1@gmail.com',
    description='A pomodoro timer node that repeats a work period and a break period',
    license='BSD-3-Clause',
    entry_points={
        'console_scripts': [
            'pomodoro_timer = pomodoro_timer.pomodoro_timer:main',
            'pomodoro_monitor = pomodoro_timer.pomodoro_monitor:main',
        ],
    },
)
