const SVGNS = "http://www.w3.org/2000/svg";
const schema = document.getElementById("schema");
const inspect = document.getElementById("inspect");
const runBtn = document.getElementById("run");
const statusEl = document.getElementById("status");
const pktEl = document.getElementById("pkt");
const upEl = document.getElementById("uptime");

const NET = { vcc: "#e5484d", gnd: "#6b7686", sig: "#4c8dff" };

let running = true;
let uptime = 0;
let packetsSent = 0;
let selected = null;
const state = {};
const wireAct = {};
const packets = [];

DEVICES.forEach((d) => {
  state[d.id] = {
    value: d.type === "env" ? { t: 22, h: 50 }
      : d.type === "motion" ? false
      : d.type === "analog" ? 512
      : d.type === "relay" ? false
      : d.type === "led" ? 0
      : 90,
    history: [],
    on: d.type === "relay" ? false : null,
    angle: d.type === "servo" ? 90 : null,
    colorIdx: d.type === "led" ? 0 : null,
  };
  wireAct["wire-" + d.id] = 0;
});

function el(tag, attrs, parent) {
  const e = document.createElementNS(SVGNS, tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]);
  if (parent) parent.appendChild(e);
  return e;
}

// ---------------- build schematic (EDA style) ----------------
function buildSchema() {
  const defs = el("defs", {}, schema);
  const pat = el("pattern", { id: "grid", width: 26, height: 26, patternUnits: "userSpaceOnUse" }, defs);
  el("circle", { cx: 1, cy: 1, r: 1, fill: "#1b212b" }, pat);
  el("rect", { x: 0, y: 0, width: 920, height: 620, fill: "url(#grid)" }, schema);

  el("text", { x: 20, y: 28, class: "sch-head" }, schema).textContent = "SCHEMATIC CAPTURE  —  iot-wire.sch";
  el("text", { x: 20, y: 46, class: "sch-sub" }, schema).textContent = "ESP32 (U1) wired to 6 peripherals — net-colored links";

  // MCU
  el("rect", { x: 80, y: 70, width: 150, height: 480, rx: 8, class: "sym-mcu" }, schema);
  el("text", { x: 155, y: 296, class: "sym-ref" }, schema).textContent = "U1";
  el("text", { x: 155, y: 316, class: "sym-name" }, schema).textContent = "ESP32";

  // signal bus
  const ys = DEVICES.map((d) => d.y);
  const busTop = Math.min(...ys) - 22, busBot = Math.max(...ys) + 22;
  el("line", { x1: 320, y1: busTop, x2: 320, y2: busBot, class: "bus" }, schema);

  DEVICES.forEach((d) => {
    const pins = [
      { off: -22, net: "vcc", mcu: "3V3", dev: "VCC" },
      { off: 0, net: "sig", mcu: d.pin, dev: d.sigName },
      { off: 22, net: "gnd", mcu: "GND", dev: "GND" },
    ];
    pins.forEach((p) => {
      const py = d.y + p.off;
      el("line", { x1: 230, y1: py, x2: 248, y2: py, class: "pin-stub" }, schema);
      const attrs = { d: `M230 ${py} H320 H650`, class: "wire", stroke: NET[p.net], fill: "none" };
      if (p.net === "sig") attrs.id = "wire-" + d.id;
      el("path", attrs, schema);
      el("circle", { cx: 320, cy: py, r: 3, class: "junc" }, schema);
      el("text", { x: 254, y: py - 4, class: "net-label", fill: NET[p.net] }, schema).textContent = p.mcu;
    });

    const g = el("g", { class: "device", "data-id": d.id, style: "cursor:pointer" }, schema);
    el("rect", { x: 650, y: d.y - 35, width: 150, height: 70, rx: 6, class: "sym-dev" }, g);
    el("text", { x: 662, y: d.y - 16, class: "sym-ref" }, g).textContent = d.ref;
    el("text", { x: 662, y: d.y + 4, class: "sym-name" }, g).textContent = d.name;
    pins.forEach((p) => {
      const dy = d.y + p.off;
      el("line", { x1: 650, y1: dy, x2: 632, y2: dy, class: "pin-stub" }, g);
      el("text", { x: 626, y: dy + 4, class: "pin-label", "text-anchor": "end" }, g).textContent = p.dev;
    });
    el("text", { x: 725, y: d.y + 60, class: "sym-val", id: "val-" + d.id }, g).textContent = valueLabel(d);
    g.addEventListener("click", () => selectDevice(d.id));
  });
}

function valueLabel(d) {
  const s = state[d.id];
  if (d.type === "env") return `${s.value.t.toFixed(1)}C  ${s.value.h.toFixed(0)}%`;
  if (d.type === "motion") return s.value ? "motion" : "clear";
  if (d.type === "analog") return `${Math.round(s.value)}`;
  if (d.type === "relay") return s.on ? "ON" : "OFF";
  if (d.type === "led") return LED_COLORS[s.colorIdx].name;
  if (d.type === "servo") return `${s.angle} deg`;
  return "";
}

// ---------------- simulation ----------------
function spawnPacket(d, dir) {
  const path = document.getElementById("wire-" + d.id);
  const len = path.getTotalLength();
  const color = d.kind === "sensor" ? NET.sig : NET.vcc;
  const c = el("circle", { r: 5, class: "packet", fill: color }, schema);
  const p = {
    circle: c, path, len,
    t: dir === "up" ? 1 : 0,
    dt: dir === "up" ? -0.018 : 0.018,
    wire: "wire-" + d.id,
    onArrive: dir === "up" ? null : () => applyCommand(d),
  };
  packets.push(p);
  wireAct[p.wire]++;
  packetsSent++;
  pktEl.textContent = "packets: " + packetsSent;
}

function tick() {
  if (!running) return;
  uptime += 1;
  upEl.textContent = "uptime: " + uptime + "s";

  DEVICES.forEach((d) => {
    const s = state[d.id];
    if (d.kind === "sensor") {
      if (d.type === "env") {
        s.value.t = clamp(s.value.t + rand(-0.4, 0.4), 18, 27);
        s.value.h = clamp(s.value.h + rand(-1, 1), 38, 62);
        pushHist(d, s.value.t);
      } else if (d.type === "motion") {
        s.value = Math.random() < 0.18;
        pushHist(d, s.value ? 1 : 0);
      } else if (d.type === "analog") {
        s.value = clamp(s.value + rand(-40, 40), 0, 1023);
        pushHist(d, s.value);
      }
      document.getElementById("val-" + d.id).textContent = valueLabel(d);
      spawnPacket(d, "up");
    }
  });
  if (selected) renderInspector(DEVICES.find((x) => x.id === selected));
}

function pushHist(d, v) {
  const s = state[d.id];
  s.history.push(v);
  if (s.history.length > 40) s.history.shift();
}

function applyCommand(d) {
  const s = state[d.id];
  if (d.type === "relay") s.on = !s.on;
  else if (d.type === "led") s.colorIdx = (s.colorIdx + 1) % LED_COLORS.length;
  else if (d.type === "servo") s.angle = clamp(s.angle + 30, 0, 180);
  document.getElementById("val-" + d.id).textContent = valueLabel(d);
  if (selected === d.id) renderInspector(d);
}

// ---------------- inspector ----------------
function selectDevice(id) {
  selected = id;
  document.querySelectorAll(".device .sym-dev").forEach((b) => b.classList.remove("sel"));
  const box = document.querySelector(`.device[data-id="${id}"] .sym-dev`);
  if (box) box.classList.add("sel");
  renderInspector(DEVICES.find((d) => d.id === id));
}

function renderInspector(d) {
  const s = state[d.id];
  let html = `<div class="insp-head"><div><b>${d.ref} — ${d.name}</b></div><div class="chip">${d.kind}</div></div>
    <div class="insp-row"><span>Pin</span><b>${d.pin}</b></div>
    <div class="insp-row"><span>Signal</span><b>${d.sigName}</b></div>`;

  if (d.kind === "sensor") {
    html += `<div class="insp-row"><span>Live value</span><b>${valueLabel(d)}</b></div>
      <div class="spark"><svg viewBox="0 0 240 60" preserveAspectRatio="none"><polyline id="spark-${d.id}" fill="none" stroke="${NET.sig}" stroke-width="2" points=""/></svg></div>
      <div class="insp-note">Sampled each cycle; packets travel device -&gt; MCU on the ${d.sigName} net.</div>`;
  } else {
    html += `<div class="insp-row"><span>State</span><b>${valueLabel(d)}</b></div>`;
    if (d.type === "relay") html += `<button class="btn btn-primary" id="ctl" style="margin-top:10px">Toggle relay</button>`;
    if (d.type === "led") html += `<button class="btn btn-primary" id="ctl" style="margin-top:10px">Cycle color</button>`;
    if (d.type === "servo") html += `<div style="margin-top:12px"><input type="range" id="ctl" min="0" max="180" value="${s.angle}" style="width:100%"><div class="insp-note">Drag to set angle (0–180 deg).</div></div>`;
    html += `<div class="insp-note">Commands travel MCU -&gt; device on the ${d.sigName} net.</div>`;
  }
  inspect.innerHTML = html;

  const ctl = document.getElementById("ctl");
  if (ctl) {
    if (d.type === "servo") {
      ctl.addEventListener("input", () => {
        s.angle = parseInt(ctl.value, 10);
        document.getElementById("val-" + d.id).textContent = valueLabel(d);
      });
    } else {
      ctl.addEventListener("click", () => { spawnPacket(d, "down"); });
    }
  }
  drawSpark(d);
}

function drawSpark(d) {
  const pl = document.getElementById("spark-" + d.id);
  if (!pl) return;
  const h = state[d.id].history;
  if (h.length < 2) return;
  const min = Math.min(...h), max = Math.max(...h);
  const span = max - min || 1;
  const pts = h.map((v, i) => `${(i / (h.length - 1)) * 240},${60 - ((v - min) / span) * 54 - 3}`).join(" ");
  pl.setAttribute("points", pts);
}

// ---------------- animation loop ----------------
function frame() {
  for (let i = packets.length - 1; i >= 0; i--) {
    const p = packets[i];
    p.t += p.dt;
    if (p.t <= 0 || p.t >= 1) {
      if (p.onArrive) p.onArrive();
      p.circle.remove();
      wireAct[p.wire]--;
      packets.splice(i, 1);
      continue;
    }
    const pt = p.path.getPointAtLength(p.t * p.len);
    p.circle.setAttribute("cx", pt.x);
    p.circle.setAttribute("cy", pt.y);
  }
  for (const id in wireAct) {
    const w = document.getElementById(id);
    if (w) w.setAttribute("class", wireAct[id] > 0 ? "wire live" : "wire");
  }
  requestAnimationFrame(frame);
}

// ---------------- utils ----------------
function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
function rand(a, b) { return a + Math.random() * (b - a); }

runBtn.addEventListener("click", () => {
  running = !running;
  runBtn.textContent = running ? "Pause" : "Run";
  statusEl.textContent = running ? "running" : "paused";
});

buildSchema();
setInterval(tick, 1200);
requestAnimationFrame(frame);
