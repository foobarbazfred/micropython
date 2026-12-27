HOME_PAGE = '''
<html>
<body>
<h1>Hello, world!</h1>
<ul>
<li><a href="/test">websocket test</a>
</ul>
</body>
</html>
'''


DEPTH_MATRIX_PAGE = '''
<html>
<head><meta charset="utf-8"><title>ws monitor</title></head>
<body>
<h1>Live status</h1>
<p>state of connection: <span id="state">disconnected</span></p>
<p>
  <button id="btn-connect">connect</button>
  <button id="btn-disconnect" disabled>disconnect</button>
</p>
<p>received messages: <strong id="msg">-</strong></p>
<p>n of received: <span id="count">0</span></p>
<canvas id="depth-canvas"></canvas>
<ul id="log"></ul>

<script>
  // ---- 表示設定 ----
  const N = 25;               // 格子サイズ
  const CELL = 33;            // 1セルの表示ピクセル数
  const UNIT = 9;             // AT+UNIT の値（0 は自動）
  const FAR_MM = 2295;        // 遠端 = 255 × 0.9cm
  const INVALID_RGB = [60, 60, 60];  // 0 以下は無効値として灰色

  // ---- 色の設定（近 → 遠 の順。t=0 が最も近い）----
  const STOPS = [
    { t: 0.00, rgb: [139, 0, 0] },    // 最も近い: 濃い赤
    { t: 0.30, rgb: [255, 0, 0] },    // 近い: 赤
    { t: 0.65, rgb: [0, 0, 220] },    // 遠め: 青
    { t: 1.00, rgb: [0, 0, 0] },      // 遠い: 黒
  ];

  // ---- DOM ----
  let n = 0;
  let ws = null;

  const state   = document.getElementById("state");
  const msg     = document.getElementById("msg");
  const count   = document.getElementById("count");
  const log     = document.getElementById("log");
  const btnConn = document.getElementById("btn-connect");
  const btnDisc = document.getElementById("btn-disconnect");
  const canvas  = document.getElementById("depth-canvas");
  canvas.width = canvas.height = N * CELL;
  const ctx = canvas.getContext("2d");

  // ---- 変換 ----
  function toMm(v) {
    if (UNIT === 0) return Math.pow(v / 5.1, 2);  // 自動量子化の逆変換
    return v * UNIT;
  }

  // t (0?1) から色を求める。区間ごとに線形補間する
  function gradient(t) {
    for (let i = 0; i < STOPS.length - 1; i++) {
      const a = STOPS[i], b = STOPS[i + 1];
      if (t <= b.t) {
        const k = (t - a.t) / (b.t - a.t);
        return a.rgb.map((c, j) => Math.round(c + (b.rgb[j] - c) * k));
      }
    }
    return STOPS[STOPS.length - 1].rgb;
  }

  function colorOf(v) {
    if (!(v > 0)) return INVALID_RGB;
    const t = Math.min(toMm(v) / FAR_MM, 1);  // 0 = 近い, 1 = 遠い
    return gradient(t);
  }

  // 25x25 のネスト配列、または 625 要素のフラット配列を grid[y][x] に揃える
  function toGrid(d) {
    if (!Array.isArray(d)) return null;
    if (d.length === N && Array.isArray(d[0])) return d;
    if (d.length === N * N) {
      return Array.from({ length: N }, (_, y) => d.slice(y * N, (y + 1) * N));
    }
    return null;
  }

  // ---- 描画 ----
  function draw(grid) {
    for (let y = 0; y < N; y++) {
      for (let x = 0; x < N; x++) {
        const [r, g, b] = colorOf(grid[y][x]);
        ctx.fillStyle = "rgb(" + r + "," + g + "," + b + ")";
        ctx.fillRect(x * CELL, y * CELL, CELL, CELL);
      }
    }
  }

  function addLog(text) {
    const li = document.createElement("li");
    li.textContent = text;
    log.prepend(li);
    if (log.children.length > 20) log.lastChild.remove();
  }

  function setButtons(connected) {
    btnConn.disabled = connected;
    btnDisc.disabled = !connected;
  }

  // ---- WebSocket ----
  function connect() {
    if (ws) return;  // avoid duplicated connection
    n = 0;
    count.textContent = 0;

    const url = "ws://" + location.host + "/ws";
    ws = new WebSocket(url);
    state.textContent = "connecting...";
    setButtons(true);

    ws.onopen = () => {
      state.textContent = "connected";
    };

    ws.onmessage = (e) => {
      n++;
      count.textContent = n;

      let obj;
      try {
        obj = JSON.parse(e.data);
      } catch (err) {
        addLog(n + ": (not JSON) " + e.data);
        return;
      }

      const rawDepth = Array.isArray(obj) ? obj : obj?.depth;
      const grid = toGrid(rawDepth);
      //const grid = toGrid(obj.depth);
      if (!grid) {
        addLog(n + ": depth の形式が不正です");
        return;
      }

      draw(grid);

      let min = Infinity, max = -Infinity;
      for (const row of grid) {
        for (const v of row) {
          if (v > 0) {
            min = Math.min(min, v);
            max = Math.max(max, v);
          }
        }
      }
      const summary = (min === Infinity)
        ? "no valid data"
        : "min " + toMm(min).toFixed(0) + " mm / max " + toMm(max).toFixed(0) + " mm";
      msg.textContent = summary;
      addLog(n + ": " + summary);
    };

    ws.onclose = (e) => {
      state.textContent = "disconnected (" + e.code + ")";
      ws = null;
      setButtons(false);
    };

    ws.onerror = () => {
      state.textContent = "error";
    };
  }

  function disconnect() {
    if (ws) {
      state.textContent = "disconnecting...";
      ws.close(1000, "user disconnect");  // end code
    }
  }

  btnConn.addEventListener("click", connect);
  btnDisc.addEventListener("click", disconnect);
</script>
</body>
</html>
'''

