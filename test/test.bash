#!/bin/bash
# SPDX-FileCopyrightText: 2026 Your Name
# SPDX-License-Identifier: BSD-3-Clause

dir=~
[ "$1" != "" ] && dir="$1"

ng () {
    echo "NG at line $1"
    res=1
}

res=0

cd $dir/ros2_ws
colcon build
source /opt/ros/${ROS_DISTRO:-jazzy}/setup.bash
source install/setup.bash

### Normal run: work 2 s, break 1 s, 2 cycles ###
timeout 20 ros2 launch pomodoro_timer pomodoro.launch.py \
    work_sec:=2 break_sec:=1 cycles:=2 > /tmp/pomodoro_timer.log 2>&1

cat /tmp/pomodoro_timer.log
[ "$(grep -c 'phase: work' /tmp/pomodoro_timer.log)" = 2 ] || ng "$LINENO"
[ "$(grep -c 'phase: break' /tmp/pomodoro_timer.log)" = 2 ] || ng "$LINENO"
grep -q 'phase: finished' /tmp/pomodoro_timer.log || ng "$LINENO"
grep -q '\[work\] 00:02' /tmp/pomodoro_timer.log || ng "$LINENO"
grep -q '\[break\] 00:01' /tmp/pomodoro_timer.log || ng "$LINENO"

### Decimal values are accepted ###
timeout 20 ros2 launch pomodoro_timer pomodoro.launch.py \
    work_sec:=1.5 break_sec:=0.5 cycles:=1 > /tmp/pomodoro_timer.log 2>&1
grep -q 'phase: finished' /tmp/pomodoro_timer.log || ng "$LINENO"

### Invalid parameters make the node exit with an error ###
for p in 'work_sec:=0' 'work_sec:=-3' 'break_sec:=abc' 'cycles:=-1' 'cycles:=1.5'; do
    timeout 10 ros2 run pomodoro_timer pomodoro_timer --ros-args -p "$p"
    code=$?
    [ "$code" = 1 ] || ng "$LINENO ($p, exit code $code)"
done

### Pause and reset services ###
timeout 60 ros2 run pomodoro_timer pomodoro_timer --ros-args -p work_sec:=100 &
pid=$!
sleep 5
ros2 service call /pomodoro/pause std_srvs/srv/SetBool '{data: true}' | grep -q 'paused' || ng "$LINENO"
ros2 service call /pomodoro/pause std_srvs/srv/SetBool '{data: false}' | grep -q 'resumed' || ng "$LINENO"
ros2 service call /pomodoro/reset std_srvs/srv/Trigger | grep -q 'success=True' || ng "$LINENO"
kill -INT $pid
wait $pid

[ "$res" = 0 ] && echo OK
exit $res
