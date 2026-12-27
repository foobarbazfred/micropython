#
# driver module for 
# Sipeed MaixSense-A010 Development
# specifications:
#     https://wiki.sipeed.com/hardware/en/maixsense/maixsense-a010/at_command_en.html
# sample codes
#     https://wiki.sipeed.com/hardware/zh/maixsense/maixsense-a010/code.html
#

import time

A010_UART_SPEED = 115200
CMD_TYPES = ('ISP', 'BINN', 'DISP', 'BAUD', 'UNIT', 'FPS', 'ANTIMMI')

BAUD_TABLE={ 0 : 9600, 1 : 57600, 2 : 115200, 3 : 230400,
             4 : 460800, 5 : 921600, 6 : 1000000, 7 : 2000000,
             8 : 3000000, }

DISP_FLAG_LCD = 1<<0
DISP_FLAG_USB = 1<<1
DISP_FLAG_UART = 1<<2

MAX_IMG_TRY_COUNT=10

#
# class for A010 Sensor
#
class A010:

    def __init__(self, uart):
        self.uart = uart
        self.disp_mode = 1   #    (uart << 2) | (usb << 1) | (lcd << 0)  (default : LCD ON)
        self.debug = False
        self.image_row = None
        self.image_col = None
        self.image_seq_no = None
        self.a010_unit = None
        self.a010_fps = None

        _ = self.receive_response()  # dummy read for read any messages

    def set_debug_mode(self, true_or_false):
        self.debug = true_or_false

    def get_debug_mode(self):
        return self.debug

    # not decode and return with  bytes type
    def receive_response(self):
        if self.uart.any() == 0:
            return None
        received_list = []
        while self.uart.any() > 0:
            received_list.append(self.uart.read())
        if self.debug:
            print('received:', received_list)
        return b''.join(received_list)

    def restart_ISP(self):
        val = self.set_ISP('stop')
        val = self.set_ISP('launch')
        return val

    def get_ISP_status(self):
        (val, ok_ng) = self._send_get_command('ISP')
        if ok_ng != 'OK':
             print('Error; NG Response')
             return None
        if val == '0':
             return 'STOP ISP'
        elif val == '1':
             return 'LAUNCH ISP'

    def set_ISP(self, value):
        if value not in ('stop', 'launch'):
             print(f'Error, not supported value {value}')
             return None             

        if value == 'stop':
             param = 0
        elif value == 'launch':
             param = 1
        else:
             print(f'Error, not supported value {value}')
             return None             

        ok_ng = self._send_set_command('ISP', param)
        if ok_ng != 'OK':
             print('Error; NG Response')
             return None
        time.sleep(3)
        _ = self.receive_response()   # dummy read for boot message
        return self.get_ISP_status()

    def get_BINN_status(self):
        (val, ok_ng) = self._send_get_command('BINN')
        if ok_ng != 'OK':
             print('Error; NG Response')
             return None
        if val == '1':
             return '1x1 BINN'
        elif val == '2':
             return '2x2 BINN'
        elif val == '4':
             return '4x4 BINN'
        else: 
             print('Error illegal ret value')
             return None

    def set_BINN(self, value):

        # check parameter
        if value not in (1, 2, 4):
             print(f'Error, not supported value {value}')
             return None             

        ok_ng = self._send_set_command('BINN', value)
        if ok_ng != 'OK':
             print('Error; NG Response')
             return None
        _ = self.receive_response()   # dummy read for change BINN
        return self.get_BINN_status()


    def is_DISP_target(self, target):
        if target not in ('lcd','usb','uart',):
            print(f'Error, not supported target: {target}')
            return None             

        if target == 'lcd':
            flag = DISP_FLAG_LCD
        elif target == 'usb':
            flag = DISP_FLAG_USB
        elif target == 'uart':
            flag = DISP_FLAG_UART
        else:
            print(f'Error, not supported target: {target}')
            return None             

        if self.disp_mode & flag:
              return True
        else:
              return False

    def get_DISP_status(self):

       if self.disp_mode & DISP_FLAG_UART:  # if uart is under display(output)
            disp_mode = self.disp_mode
       else:
            (val_str, ok_ng) = self._send_get_command('DISP')
            if ok_ng != 'OK':
                 print('Error; NG Response')
                 return None
            disp_mode = int(val_str)

       targets = []
       if disp_mode & DISP_FLAG_LCD:
            targets.append('lcd')
       if disp_mode & DISP_FLAG_USB:
            targets.append('usb')
       if disp_mode & DISP_FLAG_UART:
            targets.append('uart')

       if targets == []:
            return 'display all off'
       else:
            return ', '.join(targets) + ' display on'

    # switch output measurement
    # target:  'lcd' | 'usb' | 'uart'  
    # on_off:  True or False
    #
    def set_DISP(self, target, on_off):

        # check parameter
        if target not in ('lcd','usb','uart',):
            print(f'Error, not supported target: {target}')
            return None             
        if not isinstance(on_off, bool):
            print(f'Error, argument of on_off is not bool type')
            return None             

        if target == 'lcd':
            flag = DISP_FLAG_LCD
            mask = ~DISP_FLAG_LCD
        elif target == 'usb':
            flag = DISP_FLAG_USB
            mask = ~DISP_FLAG_USB
        elif target == 'uart':
            flag = DISP_FLAG_UART
            mask = ~DISP_FLAG_UART
        else:
            print(f'Error, not supported target: {target}')
            return None             

        if on_off:  #  is True:
            self.disp_mode |= flag          
        else:
            self.disp_mode &= mask

        ok_ng = self._send_set_command('DISP', self.disp_mode)
        if ok_ng != 'OK':
             print('Error; NG Response')
             return None
        return self.get_DISP_status()

    def get_BAUD_status(self):
        (val_str, ok_ng) = self._send_get_command('BAUD')
        if ok_ng != 'OK':
             print('Error; NG Response')
             return None
        val = int(val_str)
        if val >= 0 and val <= 8:
            return BAUD_TABLE[val]
        else:
            print('Error in baud rate')
            return None

    def get_UNIT_value(self):
        (val_str, ok_ng) = self._send_get_command('UNIT')
        if ok_ng != 'OK':
             print('Error; NG Response')
             return None
        val = int(val_str)
        if val >= 0 and val <= 9:
            self.a010_unit = val
            if val == 0:
                return 'DEFAULT UNIT'
            else:
                return f'QUANTIZE UNIT {val}'
        else:
            print('Error in UNIT setting')
            return None

    def set_UNIT(self, value):

        # check parameter
        if value >= 0 and value <=9:  
             pass   # collect value range
        else:
             print(f'Error, not supported value {value}')
             return None             

        ok_ng = self._send_set_command('UNIT', value)
        if ok_ng != 'OK':
             print('Error; NG Response')
             return None

        self.a010_unit = value
        _ = self.receive_response()   # dummy read for UNIT setting
        return self.get_UNIT_value()

    def get_FPS_value(self):
        (val_str, ok_ng) = self._send_get_command('FPS')
        if ok_ng != 'OK':
             print('Error; NG Response')
             return None
        val = int(val_str)
        if val >= 1 and val <= 19:
            self.a010_fps = val
            return f'{val} frame per second (FPS)'
        else:
            print('Error in FPS, illegal value')
            return None

    def set_FPS(self, value):

        # check parameter
        if value >= 1 and value <=19:  
             pass   # collect value range
        else:
             print(f'Error, not supported value {value}')
             return None             

        ok_ng = self._send_set_command('FPS', value)
        if ok_ng != 'OK':
             print('Error; NG Response')
             return None
        self.a010_fps = value
        return self.get_FPS_value()

    def get_ANTIMMI_state(self):
        (val_str, ok_ng) = self._send_get_command('ANTIMMI')
        if ok_ng != 'OK':
             print('Error; NG Response')
             return None
        val = int(val_str)
        if val == -1:
            return f'disable anti-mmi ({val})'
        elif val == 0:
            return f'auto anti-mmi ({val})'
        elif val >= 1 and val <= 41:
            return f'manual anti-mmi usb display on ({val})'
        else:
            print('Error in ANTIMMI setting')
            return None

    #
    # get_image() supports only 25 x 25 size
    #
    def get_image(self, uart_DISP_set = False):
        if uart_DISP_set:
            self.set_DISP('uart', True)

        if not self.is_DISP_target('uart'):
            print('Error, uart is not DISP  ')
            print('set uart to DISP')
            return None
      
        for _ in range(MAX_IMG_TRY_COUNT):
            (header, length, attr, image, check, end) = self._get_image_try()
            if end == 0xdd:
                row , col, seq_no = self._parse_status_field(attr)
                if self.image_seq_no == seq_no:
                       continue
                else:
                       self.image_row = row
                       self.image_col = col
                       self.image_seq_no = seq_no
                       return (header, length, attr, image, check, end)
        return None

    #
    # get_depth_array() supports only 25 x 25 size
    # returns distance in array(25x25) distance is cm 
    #
    def get_depth_array(self, uart_DISP_set = False):
        (header, length, attr, image, check, end) = self.get_image(uart_DISP_set)
        depth_array = [[val * self.a010_unit / 10 for val in image[x : x + 25]] for x in range(0, 25 * 25, 25)]
        return depth_array


    #
    # private methods
    #

    #
    # _get_image_try() supports only 25 x 25 size
    #
    def _get_image_try(self):
        target_size = 2 + 2 + 16 + 25 * 25 + 1 + 1
        received = []
        data_size = 0
    
        # wait until sync header
        while True:
            if self.uart.any() > 0:
                data = self.uart.read()
                if data[0] == 0x00 and data[1] == 0xff:
                    data_size += len(data)
                    received.append(data)
                    break
                else:
                    continue
    
        # read rest data
        while data_size < target_size:
            if self.uart.any() > 0:
                data = self.uart.read()
                data_size += len(data)
                received.append(data)
    
        data = b''.join(received)
        header = data[0:2]
        length = (data[3] << 8) + data[2]
        attr = data[4:4+16]
        image = data[20:20+25*25]
        check = data[20+25*25]
        end = data[20+25*25+1]
        return (header, length, attr, image, check, end)

    def _send_get_command(self, cmd_type):
        if cmd_type not in CMD_TYPES:
            print('Internal Error, unknown command type')
            return None
        cmd_str = f'AT+{cmd_type}?\r'
        if self.debug:
            print('send:', cmd_str)
        self.uart.write(cmd_str)
        time.sleep(0.5)
        response = self.receive_response()
        if self.debug:
            print('response:', response)
        ret_val, ok_ng = self._parse_response(response,cmd_type)
        return ret_val, ok_ng

    def _send_set_command(self, cmd_type, value):
        if cmd_type not in CMD_TYPES:
            print('Internal Error, unknown command type')
            return None
        cmd_str = f'AT+{cmd_type}={value}\r'
        if self.debug:
            print('send:', cmd_str)
        self.uart.write(cmd_str)
        time.sleep(0.5)
        response = self.receive_response()
        if self.debug:
            print('response:', response)
        if b'\r\n' in response:
            (ok_ng, *_) = response.split(b'\r\n')  # ok?? may be buggy coding
            return ok_ng.decode()
        else:
            return None

    def _parse_response(self, response, cmd_type):
        if cmd_type in response:
           kwd_in_bytes = f'+{cmd_type}='.encode()
           if kwd_in_bytes in response:
               (*_ , ret_response ) = response.split(kwd_in_bytes)
               (ret_value, ok_ng, *_) = ret_response.split(b'\r\n')           
               return ret_value.decode(), ok_ng.decode() # convert bytes -> str
           else: 
               return None

    #
    # return image_row_size, image_col_size, seq_number
    #
    def _parse_status_field(self, status):
        return (status[10], status[11], int.from_bytes(status[12:14], 'little'))

#
# A010 test
#


def main():

    from machine import UART
    from machine import Pin

    print('start to A010 Sensor and a driver')
    uart0 = UART(0, baudrate=A010_UART_SPEED, bits=8, tx=Pin(16),rx=Pin(17))
    a010 = A010(uart0)

    print(a010.restart_ISP())
    print(a010.get_ISP_status())
    print(a010.get_BINN_status())
    print(a010.get_DISP_status())
    print(a010.get_BAUD_status())
    print(a010.get_UNIT_value())
    print(a010.get_FPS_value())
    print(a010.get_ANTIMMI_state())
    print(a010.set_BINN(4))
    print(a010.set_UNIT(9))
    print(a010.set_DISP('lcd', False))
    print(a010.get_DISP_status())
    print(a010.set_DISP('lcd', True))
    print(a010.get_DISP_status())
    print(a010.set_FPS(1))
    print(a010.get_FPS_value())

    # enable measure data to uart
    a010.set_DISP('uart', True)
    # show depth in array
    print(a010.get_depth_array())
    # disable measure data to uart
    a010.set_DISP('uart', False)

if __name__ == '__main__':
    main()


