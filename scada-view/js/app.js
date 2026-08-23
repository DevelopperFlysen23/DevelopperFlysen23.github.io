/* scada-view — live plant simulation + HMI */
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];

let toastTimer;
function toast(m) { const t = $("#toast"); if (!t) return; t.innerHTML =  m; t.classList.add("show"); clearTimeout(toastTimer); toastTimer = setTimeout(() => t.classList.remove("show"), 2400); }

const S = {
  running: true,
  t1: 62, t2: 41, temp: 54, press: 3.1, flow: 12, power: 86,
  pump: true, valve: true,
  hist: { t1: [], temp: [], flow: [] },
  alarms: [],
};
let alarmSeq = 1;

function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
function walk(v, step, a, b) { return clamp(v + (Math.random() - 0.5) * step, a, b); }

function tick() {
  if (!S.running) return;
  S.t1 = walk(S.t1, 5, 0, 100);
  S.t2 = walk(S.t2, 4, 0, 100);
  S.temp = walk(S.temp, 3, 20, 90);
  S.press = walk(S.press, 0.4, 0, 6);
  S.flow = S.valve && S.pump ? walk(S.flow, 2, 2, 20) : walk(S.flow, 3, 0, 3);
  S.power = walk(S.power, 3, 40, 100);
  pushHist();
  evalAlarms();
  paint();
}
function pushHist() {
  for (const k of ["t1", "temp", "flow"]) { S.hist[k].push(S[k]); if (S.hist[k].length > 48) S.hist[k].shift(); }
}
function evalAlarms() {
  const rules = [
    { test: S.temp > 78, text: "HIGH REACTOR TEMPERATURE" },
    { test: S.press > 5, text: "HIGH LINE PRESSURE" },
    { test: S.flow < 3, text: "LOW FLOW RATE" },
    { test: S.t1 > 95, text: "TANK 1 OVERFLOW" },
    { test: S.t2 < 8, text: "TANK 2 LOW LEVEL" },
  ];
  rules.forEach((r) => { if (r.test) addAlarm(r.text); });
}
function addAlarm(text) {
  if (S.alarms.some((a) => a.text === text && !a.ack)) return; // already active
  S.alarms.unshift({ id: alarmSeq++, text, time: new Date().toLocaleTimeString(), ack: false });
  if (S.alarms.length > 12) S.alarms.length = 12;
  toast("" + text);
}
function ackAll() { S.alarms.forEach((a) => (a.ack = true)); paintAlarms(); }

function paint() {
  // schematic fills
  setFill("t1", S.t1); setFill("t2", S.t2);
  $("#v-t1").textContent = S.t1.toFixed(0) + "%";
  $("#v-t2").textContent = S.t2.toFixed(0) + "%";
  // valve + pump state
  const valve = $("#valve");
  valve.setAttribute("fill", S.valve ? "#22e08a" : "#ff4d6d");
  $("#valve-label").textContent = S.valve ? "OPEN" : "CLOSED";
  const pump = $("#pump");
  pump.style.opacity = S.pump ? 1 : 0.4;
  $("#pump-label").textContent = S.pump ? "ON" : "OFF";
  // flow pipes
  $$(".pipe").forEach((p) => p.classList.toggle("on", S.flow > 1 && S.pump && S.valve));
  // gauges
  drawGauge($("#g-temp"), S.temp, 20, 90, "°C", "#ff8a00");
  drawGauge($("#g-press"), S.press, 0, 6, "bar", "#a855f7");
  drawGauge($("#g-flow"), S.flow, 0, 20, "L/s", "#3b82f6");
  // sparklines
  drawSpark($("#sp-t1"), S.hist.t1, 0, 100, "#22d3ee");
  drawSpark($("#sp-temp"), S.hist.temp, 20, 90, "#ff8a00");
  drawSpark($("#sp-flow"), S.hist.flow, 0, 20, "#3b82f6");
  // status
  $("#status-pill").textContent = S.running ? "RUNNING" : "PAUSED";
  $("#status-pill").style.background = S.running ? "rgba(34,224,138,0.15)" : "rgba(255,183,3,0.15)";
  $("#status-pill").style.color = S.running ? "#22e08a" : "#ffb703";
  paintAlarms();
}
function setFill(id, v) { const r = $("#fill-" + id); if (r) r.setAttribute("y", 150 - v * 1.1); r.setAttribute("height", v * 1.1); }

function paintAlarms() {
  const box = $("#alarms"); if (!box) return;
  const active = S.alarms.filter((a) => !a.ack).length;
  $("#alarm-count").textContent = active;
  if (!S.alarms.length) { box.innerHTML = `<div style="color:var(--text-dim);font-size:13px;padding:10px">No alarms. System nominal.</div>`; return; }
  box.innerHTML = S.alarms.map((a) => `<div class="alarm ${a.ack ? "ack" : ""}"><span class="dot"></span><div style="flex:1"><b>${a.text}</b><div style="font-size:11px;color:var(--text-dim)">${a.time}</div></div>${a.ack ? "<span style='font-size:11px;color:var(--good)'>ACK</span>" : `<button class="btn btn-ghost" style="padding:4px 10px;font-size:11px" onclick="ackOne(${a.id})">ACK</button>`}</div>`).join("");
}

/* canvas gauges */
function drawGauge(cv, v, min, max, unit, color) {
  const ctx = cv.getContext("2d"); const W = cv.width, H = cv.height;
  ctx.clearRect(0, 0, W, H);
  const cx = W / 2, cy = H - 14, r = 52;
  const start = Math.PI * 0.8, end = Math.PI * 2.2;
  ctx.lineWidth = 9; ctx.lineCap = "round";
  ctx.strokeStyle = "#2a2440"; ctx.beginPath(); ctx.arc(cx, cy, r, start, end); ctx.stroke();
  const frac = clamp((v - min) / (max - min), 0, 1);
  ctx.strokeStyle = color; ctx.beginPath(); ctx.arc(cx, cy, r, start, start + (end - start) * frac); ctx.stroke();
  ctx.fillStyle = "#ece9f5"; ctx.textAlign = "center"; ctx.font = "700 18px Segoe UI";
  ctx.fillText(v.toFixed(1), cx, cy - 6);
  ctx.fillStyle = "#9b93b8"; ctx.font = "11px Segoe UI"; ctx.fillText(unit, cx, cy + 8);
}
function drawSpark(cv, arr, min, max, color) {
  const ctx = cv.getContext("2d"); const W = cv.width, H = cv.height;
  ctx.clearRect(0, 0, W, H);
  if (arr.length < 2) return;
  ctx.strokeStyle = color; ctx.lineWidth = 2; ctx.beginPath();
  arr.forEach((v, i) => { const x = (i / (arr.length - 1)) * W; const y = H - ((v - min) / (max - min)) * (H - 6) - 3; i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); });
  ctx.stroke();
  // fill
  ctx.lineTo(W, H); ctx.lineTo(0, H); ctx.closePath(); ctx.fillStyle = color + "22"; ctx.fill();
}

function render() {
  const app = $("#app");
  app.innerHTML = `
    <section class="section" style="margin-top:10px">
      <div class="section-head"><h2>SCADA View</h2><span class="meta">live plant simulation</span>
        <span id="status-pill" style="margin-left:auto;padding:4px 12px;border-radius:999px;font-weight:800;font-size:12px">RUNNING</span></div>

      <div class="scada-grid">
        <div class="scada-schematic">
          <h4>Process &amp; Instrumentation</h4>
          <svg viewBox="0 0 460 300" width="100%" style="background:#0e0c16;border-radius:12px;border:1px solid var(--line)">
            <!-- TANK 1 -->
            <rect x="40" y="40" width="110" height="160" rx="8" fill="none" stroke="#3a3450" stroke-width="2"/>
            <clipPath id="ct1"><rect x="42" y="42" width="106" height="156" rx="6"/></clipPath>
            <rect id="fill-t1" x="42" y="90" width="106" height="110" fill="#22d3ee" clip-path="url(#ct1)" opacity="0.55"/>
            <text x="95" y="32" fill="#9b93b8" font-size="11" text-anchor="middle">TANK 1</text>
            <text id="v-t1" x="95" y="130" fill="#fff" font-size="16" font-weight="700" text-anchor="middle">62%</text>

            <!-- TANK 2 -->
            <rect x="310" y="40" width="110" height="160" rx="8" fill="none" stroke="#3a3450" stroke-width="2"/>
            <clipPath id="ct2"><rect x="312" y="42" width="106" height="156" rx="6"/></clipPath>
            <rect id="fill-t2" x="312" y="120" width="106" height="80" fill="#22e08a" clip-path="url(#ct2)" opacity="0.55"/>
            <text x="365" y="32" fill="#9b93b8" font-size="11" text-anchor="middle">TANK 2</text>
            <text id="v-t2" x="365" y="130" fill="#fff" font-size="16" font-weight="700" text-anchor="middle">41%</text>

            <!-- PUMP -->
            <circle id="pump" cx="150" cy="230" r="22" fill="#1d1830" stroke="#3b82f6" stroke-width="2"/>
            <text x="150" y="235" fill="#3b82f6" font-size="14" text-anchor="middle"></text>
            <text id="pump-label" x="150" y="270" fill="#9b93b8" font-size="11" text-anchor="middle">ON</text>

            <!-- VALVE -->
            <rect id="valve" x="250" y="220" width="24" height="24" rx="4" fill="#22e08a" transform="rotate(45 262 232)"/>
            <text id="valve-label" x="262" y="270" fill="#9b93b8" font-size="11" text-anchor="middle">OPEN</text>

            <!-- PIPES -->
            <line class="pipe" x1="95" y1="200" x2="150" y2="230" stroke="#3a3450" stroke-width="6" fill="none"/>
            <line class="pipe" x1="172" y1="230" x2="262" y2="232" stroke="#3a3450" stroke-width="6" fill="none"/>
            <line class="pipe" x1="284" y1="232" x2="365" y2="200" stroke="#3a3450" stroke-width="6" fill="none"/>
            <line class="pipe" x1="365" y1="40" x2="365" y2="20" stroke="#3a3450" stroke-width="6" fill="none"/>
          </svg>
          <div class="scada-controls">
            <button class="btn btn-primary" id="toggle">Pause</button>
            <button class="btn btn-ghost" id="fault">Inject fault</button>
            <button class="btn btn-ghost" id="ack">Ack all</button>
          </div>
        </div>

        <div class="scada-gauges">
          <h4>Live Gauges</h4>
          <div class="gauge-row">
            <canvas id="g-temp" width="140" height="120"></canvas>
            <canvas id="g-press" width="140" height="120"></canvas>
            <canvas id="g-flow" width="140" height="120"></canvas>
          </div>
          <h4 style="margin-top:14px">Trends</h4>
          <div class="spark-row">
            <div class="spark"><span>Tank 1</span><canvas id="sp-t1" width="220" height="58"></canvas></div>
            <div class="spark"><span>Temp</span><canvas id="sp-temp" width="220" height="58"></canvas></div>
            <div class="spark"><span>Flow</span><canvas id="sp-flow" width="220" height="58"></canvas></div>
          </div>
        </div>

        <div class="scada-alarms">
          <h4>Alarm Log <span class="chip rate" style="margin-left:6px">active: <b id="alarm-count">0</b></span></h4>
          <div id="alarms"></div>
        </div>
      </div>
    </section>`;

  $("#toggle").onclick = () => { S.running = !S.running; $("#toggle").textContent = S.running ? "Pause" : "Resume"; paint(); };
  $("#fault").onclick = () => { const f = Math.floor(Math.random() * 3); if (f === 0) S.temp = 84; else if (f === 1) S.flow = 1; else S.t1 = 98; toast("Fault injected"); };
  $("#ack").onclick = ackAll;
  paint();
}
window.ackOne = (id) => { const a = S.alarms.find((x) => x.id === id); if (a) { a.ack = true; paintAlarms(); } };

setInterval(tick, 1000);
document.addEventListener("DOMContentLoaded", () => { render(); });
