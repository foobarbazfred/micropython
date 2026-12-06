#
# Test program for a speech synth LSI; ATP3012
#
import speechsynth

speech = speechsynth.ATP3012(25,26)  # UART TX:25, RX:26
speech.test()
speech.chime()
speech.speech("o'nseino,te'sutodesu.")
speech.speech("tada'ima,ji'soku <NUMK VAL=100>kirome'-torudesu.")
