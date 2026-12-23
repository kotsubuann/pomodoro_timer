# pomodoro_timer

作業時間と休憩時間を交互に繰り返すポモドーロタイマーのROS 2パッケージです。
現在のフェーズと残り秒数を1秒おきに画面に表示します。

## ノード

### pomodoro_timer

作業時間（`work_sec`）と休憩時間（`break_sec`）を交互に計測します。

- パブリッシュするトピック
    - `/pomodoro/phase`（`std_msgs/msg/String`）: フェーズが変わったときに`work`、`break`、`finished`のどれかを送ります。後から起動したノードも最新の値を受け取れます（QoSのdurabilityは`transient_local`）。
    - `/pomodoro/remaining`（`std_msgs/msg/Int32`）: いまのフェーズの残り秒数（切り上げ）を、値が変わるたびに送ります。
- サービス
    - `/pomodoro/pause`（`std_srvs/srv/SetBool`）: `true`で一時停止、`false`で再開します。
    - `/pomodoro/reset`（`std_srvs/srv/Trigger`）: 1サイクル目の作業時間から計測し直します。
- パラメータ

| 名前 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `work_sec` | 正の数 | `1500` | 作業時間 [s] |
| `break_sec` | 正の数 | `300` | 休憩時間 [s] |
| `cycles` | 0以上の整数 | `0` | 「作業+休憩」を繰り返す回数（`0`は無限） |

不正な値（0以下、数値以外など）を与えると、エラーを出力して終了します（終了ステータス1）。

### pomodoro_monitor

`/pomodoro/phase`と`/pomodoro/remaining`をサブスクライブし、状態を`[work] 24:59`のような形式でログに出します。

## 使い方

ワークスペースの`src`にクローンしてビルドし、以下のコマンドを順に入力します(ROS2が動作環境内にあることを確認してください)。

```bash
$ cd ~/ros2_ws/src
$ git clone https://github.com/USER/pomodoro_timer.git
$ cd ~/ros2_ws
$ colcon build
$ source install/setup.bash
```

作業3秒、休憩2秒を2回繰り返す例です。

```bash
$ ros2 launch pomodoro_timer pomodoro.launch.py work_sec:=3 break_sec:=2 cycles:=2
[pomodoro_timer-1] [INFO] [...] [pomodoro_timer]: cycle 1: work (3 s)
[pomodoro_monitor-2] [INFO] [...] [pomodoro_monitor]: phase: work
[pomodoro_monitor-2] [INFO] [...] [pomodoro_monitor]: [work] 00:03
[pomodoro_monitor-2] [INFO] [...] [pomodoro_monitor]: [work] 00:02
...
```

ノードを単体で起動し、別の端末から操作することもできます。

```bash
$ ros2 run pomodoro_timer pomodoro_timer --ros-args -p work_sec:=1500 -p break_sec:=300
```

```bash
$ ros2 topic echo /pomodoro/remaining
$ ros2 service call /pomodoro/pause std_srvs/srv/SetBool "{data: true}"
$ ros2 service call /pomodoro/reset std_srvs/srv/Trigger
```

## 動作環境

- Ubuntu 24.04 LTS
- ROS 2 Jazzy

GitHub Actionsで、上記の環境（コンテナ`ryuichiueda/ubuntu24.04-ros2`）でテストしています。

## ライセンス

- このソフトウェアパッケージは、3条項BSDライセンスの下、再頒布および使用が許可されます。
- © 2026 kotsubu
