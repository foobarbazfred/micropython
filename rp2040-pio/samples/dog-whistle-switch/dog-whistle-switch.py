#
#   2024/9/21
#   Micon: RP2040
#   mic: SPH0641LU4H-1
#   kari fix
#   can:   turn on LED  w/dog whistle
#          distance: 50cm in room
#
#   spec:  whistle switch,  if you brow whistle then turn on LED
#          add moving sigma (64bit)  2times
#          fix mis make sum (size matigai)
#   try:  speed up moving sigma algorithm
#   prob:
#          (1) too late for User interface Spec
#          (2) miss switch with noise
#
#   finally  we must refine detect argorythm of  peak in 14KHz - 15KHz
#   read 1bit from MEMS MIC in PDM format
#   and multiply and sigma w/ sin,cos
#

import usys
import utime
from uos import uname
import rp2
from machine import Pin
from machine import freq
import math


#
# SM[0] .... generate 1MHz Clock and raise IRQ
# SM[1] .... wait IRQ and get signal from SPM0405,and push to FIFO  with auto
#            handles 32bit (max of Register)
#

MON_PIN = 13
CLK_PIN = 15
DAT_PIN = 14


DUMMY_READ = 32  # for dummy read last stacked data

#
#  Supply CLK to MEMS MIC is 2MHz Version
#

# GP13 [17] (for minitor)

led = Pin(MON_PIN, Pin.OUT)
led.off()

#
# check machine and Frequencty
#
if 'RP2040' in uname().machine:
   if freq() != 125000000:
      freq(125000000)
else:
   print("this sample source is only for RP2040")
   usys.exit()

#######################################

clk_pin = Pin(CLK_PIN, Pin.OUT)

@rp2.asm_pio(set_init=rp2.PIO.OUT_LOW)
def clk():
   set(pins,1)    # output clock (MEMS CLK) is 2MHz (8MHz /4 instructions)
   irq(4)
   set(pins,0)
   nop()

sm = rp2.StateMachine(0, clk, set_base = clk_pin, freq = 8_000_000)  # 8MHz (MEMS CLK 2MHz) on spec
sm.active(1)


#######################################

signal_pin = Pin(DAT_PIN, Pin.IN, Pin.PULL_DOWN)

@rp2.asm_pio(in_shiftdir=rp2.PIO.SHIFT_LEFT, autopush=True, push_thresh=1)
def pio_capture():
#START:
    wait(1, irq, 4)   # wait until IRQ_4 to 1      # WAIT OK
    in_(pins, 1)

# state machine for capture
sm2 = rp2.StateMachine(1, pio_capture, in_base=signal_pin)
sm2.active(1)


import gc
#while True:


pio_num = 0
sm_num = 1
RTX_RX = 0   #// RX
RTX_TX = 4   #// RX

DATA_REQUEST_INDEX = (pio_num << 3) + sm_num + RTX_TX

dma = rp2.DMA()
sound_buf = bytearray(2000+DUMMY_READ)     # read 2000bit  + dummy

# Transfer bytes, rather than words, don't increment the write address and pace the transfer.

# size: int Transfer size: 0=byte, 1=half word, 2=word (default: 2).
ctrl = dma.pack_ctrl(size=0, inc_read=False, inc_write=True, treq_sel=DATA_REQUEST_INDEX)


def transfer(buf):
   dma.config(read=sm2, write=buf, count=len(buf), ctrl=ctrl, trigger=True)
   while dma.active():
     pass


#  Foulier Serial Analysis
RETRY = 4
def FSA(signal, sampling):
    spectrum = {}
    for freq in range(10,21):
       cycle = int(sampling / freq)
       s = 0
       c = 0
       for x in range(cycle * RETRY):
          s += signal[x] * math.sin((math.pi * 2 * x) / cycle)
          c += signal[x] * math.cos((math.pi * 2 * x) / cycle)
       strength = (s*s + c*c) / RETRY
       spectrum[freq] = strength
    return spectrum


#  Foulier Serial Analysis
def FSAOne(signal, sampling, freq):
    cycle = int(sampling / freq)
    s = 0
    c = 0
    for x in range(cycle * RETRY):
       s += signal[x] * math.sin((math.pi * 2 * x) / cycle)
       c += signal[x] * math.cos((math.pi * 2 * x) / cycle)
    strength = (s*s + c*c) / RETRY
    return strength





#
#  moving sigma
#
def mov_sigma_signed(signal,skip_len,width):
    sigma_buf = [0] * (len(signal) - skip_len - width)  # no need -1 ??
    # load 64bit
    sigma = sum(signal[skip_len: skip_len + width])
    for i in range(len(signal)- skip_len - width):    # len(signal)):  # no need -1 ??
        index = i + skip_len
        sigma = sigma - signal[index-1] + signal[index+width-1]
        sigma_buf[i] = sigma
    return sigma_buf

#
#  moving sigma
#
def mov_sigma(signal,width):
    sigma_buf = [0] * (len(signal) - width)      # no need -1 ??
    sigma = sum(signal[0 : width ])
    sigma_buf[0] = sigma
    for i in range(1, len(signal) - width):  # no need -1 ??
        sigma = sigma - signal[i - 1] + signal[i + width - 1]
        sigma_buf[i] = sigma
    return sigma_buf


SAMPLING_FREQ=2000
THRESH = 500_000  # 717_625

filterd_buf =0
filterd_buf2 =0
max_level=0.0

@micropython.native
def led_sw():
    global filterd_buf
    global filterd_buf2
    global max_level
    while True:
        width = 64
        transfer(sound_buf)
        filterd_buf = mov_sigma_signed(sound_buf, DUMMY_READ, width)
        filterd_buf2 = mov_sigma(filterd_buf, width)

        max_power=0
        for freq in (15, 16, 17):
            strength = FSAOne(filterd_buf2, SAMPLING_FREQ,freq)
            print(f'{strength} ({freq} KHz)')
            if strength > max_power:
                  max_power = strength

        if max_power >= THRESH :
            print('<<<<<<<<<<<<<<<<<<<<<',end='')
            led.on()
        else:
            led.off()

        if max_power > max_level:
              max_level = max_power
        print('-------------')

led_sw()


#
# end of file
#
