#
# ws simple sample with depth array
#

import json
import asyncio

from microdot import Microdot
from microdot.websocket import with_websocket

from web_page import HOME_PAGE
from web_page import DEPTH_MATRIX_PAGE


from machine import UART
from machine import Pin
import a010

#
# setup for A010
#
print('start to A010 Sensor and a driver')
uart0 = UART(0, baudrate=a010.A010_UART_SPEED, bits=8, tx=Pin(16), rx=Pin(17))
sensor_a010 = a010.A010(uart0)
sensor_a010.set_BINN(4)      # support only binn:4 (25 * 25)
sensor_a010.set_UNIT(9)      # set unit to 9mm
sensor_a010.set_FPS(8)       # set 8 flames per second
sensor_a010.set_DISP('uart', True)  # start DISP uart

app = Microdot()

@app.get('/')
def get_index(request):
    print('req: / ')
    return HOME_PAGE, 200, {'Content-Type': 'text/html; charset=utf-8'}

@app.get('/test')
def get_index(request):
    print('req: /test for test websocket')
    return DEPTH_MATRIX_PAGE, 200, {'Content-Type': 'text/html; charset=utf-8'}

@app.route('/ws')
@with_websocket
async def ws_handler(request, ws):
    print('req: /ws ')
    running = [True]  # どちらかが終了したら False にする

    # create task for sender
    async def sender():
        try:
            while running[0]:
                print('sensing depth')
                depth_array = sensor_a010.get_depth_array() 
                print('send depth')
                await ws.send(json.dumps(depth_array))
                await asyncio.sleep(0.2)   # 4.5fps
        except Exception as e:
            print('sender Error:',e)
        running[0] = False
        print('exit sender')

    # create task for receiver
    async def receiver():
        try:
            while running[0]:
                data = await ws.receive()
                print('received:', repr(data))
                if data is None:  # 切断
                    break
        except Exception as e:
            print('receiver Error:',e)
        running[0] = False
        print('exit receiver')

    # sender/receiverをタスクとして起動
    send_task = asyncio.create_task(sender())
    recv_task = asyncio.create_task(receiver())

    # どちらかが running[0] = False にして抜けるまで待つ
    while running[0]:
        await asyncio.sleep(0.1)

    # 残りのタスクが抜けるのを少し待つ
    await asyncio.sleep(1.5)
    print('client disconnected')


print('start web server')
app.run(port=8085)



