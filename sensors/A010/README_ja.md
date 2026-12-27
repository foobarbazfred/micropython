# A010 Sensor



### install A010 driver
```
import mip
mip.install('https://raw.githubusercontent.com/foobarbazfred/micropython/refs/heads/main/sensors/A010/src/a010.py')
```

### 使い方例
#### A010の初期化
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
```
image = sensor_a010.get_image(uart_DISP_set=True)    # DISP uart auto start
```
