# A010 Sensor

### SiPEED A010 ToF Sensor
外観

<img src="assets/SiPEED-A010-Tof-Sensor.png" width=20%>

### install A010 driver
A010用MicroPythoon版ドライバは以下
- [drivers/a010.py](drivers/a010.py)
```
import mip
mip.install('https://raw.githubusercontent.com/foobarbazfred/micropython/refs/heads/main/sensors/A010/src/a010.py')
```

### 使い方例
#### A010の初期化（例）
```
from machine import UART
from machine import Pin
import a010

print('start to A010 Sensor and a driver')
uart0 = UART(0, baudrate=a010.A010_UART_SPEED, bits=8, tx=Pin(16), rx=Pin(17))
sensor_a010 = a010.A010(uart0)
sensor_a010.set_BINN(4)      # support only binn:4 (25 * 25)
sensor_a010.set_UNIT(9)      # set unit to 9mm
sensor_a010.set_FPS(5)       # set 5 flames per second

```
#### A010からイメージ取得
RAW形式の画像イメージ出力先としてUARTを有効化、get_image()関数でイメージ取得、出力先としてUART無効化
 
 サイズは(size: 25 x 25)の配列、値は0 - 0xff までの範囲で表現
```
sensor_a010.set_DISP('uart', True)
(_, length, state, image, _, _) = sensor_a010.get_image() 
(_, length, state, image, _, _) = sensor_a010.get_image() 
sensor_a010.set_DISP('uart', False)
```

get_image()関数実行時、uart_DISP_set=Trueを指定することで、出力先UARTを有効化、イメージ取得、出力先としてUART無効化

```
(_, length, state, image, _, _) = sensor_a010.get_image(uart_DISP_set=True)    # DISP uart auto start
(_, length, state, image, _, _) = sensor_a010.get_image() 
sensor_a010.set_DISP('uart', False)
```
#### A010から距離の配列取得
距離計算された配列を取得 (size: 25 x 25)
```
depth_array = sensor_a010.get_depth_array(uart_DISP_set=True)    # DISP uart auto start
sensor_a010.set_DISP('uart', False)
```

### サンプルプログラム
A010からイメージを取得してWebSocketでブラウザに送るサンプルコード
- [samples/web_server.py](samples/web_server.py)
- [samples/web_page.py](samples/web_page.py)

Raspberry Pi Pico 2W 上で動作する　WebServerにブラウザから接続して、A010により計測された距離をマトリクス表示した例

<img src='assets/web_page.png' width=50%>

### 参考資料
- ATコマンド仕様書
  - https://wiki.sipeed.com/hardware/en/maixsense/maixsense-a010/at_command_en.html
- サンプルコード
  - https://wiki.sipeed.com/hardware/zh/maixsense/maixsense-a010/code.html
