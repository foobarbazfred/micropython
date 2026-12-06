# 音声合成LSI;　AquesTalk pico LSI (ATP3012)による発話

### 回路図

<img src="assets/schematics-voice-synth-atp3012.png" width=80%>

### ATP3012用ドライバ
ATP3012はシリアルで制御できます。制御用ドライバは以下
- file: [src/speechsynth.py](src/speechsynth.py)

### テストプログラム
```
#
# Test program for a speech synth IC ATP3012
#
import speechsynth

speech = speechsynth.ATP3012(25,26)  # UART TX:25, RX:26
speech.test()
speech.chime()
speech.speech("o'nseino,te'sutodesu.")
speech.speech("tada'ima,ji'soku <NUMK VAL=100>kirome'-torudesu.")
```

### 参考資料
- Data Sheet 音声合成LSI「AquesTalk pico LSI」ATP3012
  - https://www.a-quest.com/archive/manual/atp3012_datasheet.pdf
- 商品説明ページ
  - https://www.a-quest.com/products/aquestalkpicolsi.html


