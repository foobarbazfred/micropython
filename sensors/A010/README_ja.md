# A010 Sensor



### install A010 driver
```
import mip
mip.install('https://raw.githubusercontent.com/foobarbazfred/micropython/refs/heads/main/sensors/A010/src/a010.py')
```

### 使い方例
```
from machine import UART
from machine import Pin
import a010

print('start to A010 Sensor and a driver')
uart0 = UART(0, baudrate=a010.A010_UART_SPEED, bits=8, tx=Pin(16), rx=Pin(17))
sensor_a010 = a010.A010(uart0)
sensor_a010.set_BINN(4)      # support only 4 (25 * 25)
sensor_a010.set_UNIT(9)

```
