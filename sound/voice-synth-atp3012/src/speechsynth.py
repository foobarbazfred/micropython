#------------------------------------------------
# file:speechsynth.py
#------------------------------------------------
from machine import UART
import utime
import uselect

MINIMUM_POLL_TIMEOUT = 5000  # 5sec  (minimum setting)
CMD_VER = "#V\r"
CMD_CHIME_J = "#J\r"
CMD_CHIME_K = "#K\r"

class ATP3012():
    """
    a driver for ATP3012(AquesTalk pico LSI by AQUEST)
    Not for ATP3011
    """

    def __init__(self, tx, rx):
        self.uart = UART(1, 9600)
        self.uart.init(9600, bits=8, parity=None, stop=1, tx=tx, rx=rx)
        self.poll = uselect.poll()
        self.poll.register(self.uart, uselect.POLLIN)
	
    def test(self):
        # ATP3012 connection check
        stat = self.send_cmd(CMD_VER)
        if stat:
            if '>' in stat:
                if 'E' in stat:
                    print("System Error:[{:s}]".format(stat))
                else:
                    print("test ok, Version[{:s}]".format(stat))
            elif '*' in stat:
                    print("Device is busy[{:s}]".format(stat))
            else:
                print("System Error:[{:s}]".format(stat))
        else:
            print("System Error, it may be disconncted.")

    def speech(self, message, verb=False):
        if verb:
           print("speech:" + message)
        stat = self.send_cmd(message+"\r")
        if verb:
           print("status:" + stat)
        return stat

    def chime(self, type=1):
        if type == 1 or type == 'J':
            cmd = CMD_CHIME_J
        else:
            cmd = CMD_CHIME_K
        return self.send_cmd(cmd)

    def send_cmd(self, cmd):
        if cmd[-1] != '\r':
            cmd += '\r'
        self.uart.read()       # dummy read and clear UART buffer
        self.uart.write(cmd)
        ev = self.poll.poll(MINIMUM_POLL_TIMEOUT + len(cmd) * 1000)
        if len(ev) == 0:
            return None
        else:
            return self.uart.read().decode()

#-----------------------------------------


