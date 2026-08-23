const SVGNS = "http://www.w3.org/2000/svg";
const map = document.getElementById("map");
const chat = document.getElementById("chat");
const runBtn = document.getElementById("run");
const statusEl = document.getElementById("status");
const uplinkEl = document.getElementById("uplink");
const vehtypeSel = document.getElementById("vehtype");
const msg = document.getElementById("msg");
const sendBtn = document.getElementById("send");
const toastEl = document.getElementById("toast");

const W = 900, H = 560, PAD = 70;
const latMin = Math.min(...ROUTE.map(p => p.lat)), latMax = Math.max(...ROUTE.map(p => p.lat));
const lonMin = Math.min(...ROUTE.map(p => p.lon)), lonMax = Math.max(...ROUTE.map(p => p.lon));

let running = true;
let seg = 0, f = 0, speed = 42;
let prevXy = null;
let heading = 0;
let reports = 0, dataBytes = 0;
let tickCount = 0;
let vehType = "car";

const dev = {
  gps: { lat: ROUTE[0].lat, lon: ROUTE[0].lon, sats: 9, fix: "fix" },
  gsm: { bars: 4 },
  bat: 100,
};
const last = { lat: ROUTE[0].lat, lon: ROUTE[0].lon, have: false };
const packets = [];

function el(tag, attrs, parent) {
  const e = document.createElementNS(SVGNS, tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]);
  if (parent) parent.appendChild(e);
  return e;
}
function latLonToXY(lat, lon) {
  const x = PAD + (lon - lonMin) / (lonMax - lonMin) * (W - 2 * PAD);
  const y = H - PAD - (lat - latMin) / (latMax - latMin) * (H - 2 * PAD);
  return { x, y };
}

// ---------------- build map ----------------
function buildMap() {
  const defs = el("defs", {}, map);
  const pat = el("pattern", { id: "mgrid", width: 30, height: 30, patternUnits: "userSpaceOnUse" }, defs);
  el("circle", { cx: 1, cy: 1, r: 1, fill: "#16202b" }, pat);
  el("rect", { x: 0, y: 0, width: W, height: H, fill: "#0e131a" }, map);
  el("rect", { x: 0, y: 0, width: W, height: H, fill: "url(#mgrid)" }, map);

  // roads + blocks (context)
  for (let i = 1; i < 6; i++) {
    el("line", { x1: 0, y1: (H / 6) * i, x2: W, y2: (H / 6) * i, class: "road" }, map);
    el("line", { x1: (W / 6) * i, y1: 0, x2: (W / 6) * i, y2: H, class: "road" }, map);
  }
  const blocks = [[120,90,150,110],[360,140,180,120],[600,80,160,140],[150,330,170,130],[430,360,200,140],[660,340,150,150]];
  blocks.forEach(b => el("rect", { x: b[0], y: b[1], width: b[2], height: b[3], rx: 6, class: "block" }, map));

  // route
  const pts = ROUTE.map(p => { const q = latLonToXY(p.lat, p.lon); return q.x + "," + q.y; }).join(" ");
  el("polyline", { points: pts + " " + pts.split(" ")[0], class: "route" }, map);
  ROUTE.forEach(p => { const q = latLonToXY(p.lat, p.lon); el("circle", { cx: q.x, cy: q.y, r: 3, class: "route-node" }, map); });

  // GSM / cloud node
  const g = el("g", { id: "gsm" }, map);
  el("rect", { x: 770, y: 36, width: 110, height: 48, rx: 8, class: "gsm-box" }, g);
  el("text", { x: 825, y: 58, class: "gsm-label" }, g).textContent = "GSM / cloud";
  el("text", { x: 825, y: 74, class: "gsm-sub" }, g).textContent = TELE.carrier;

  // last-known pin
  const pin = el("g", { id: "pin", style: "opacity:0" }, map);
  el("path", { d: "M0 0 C -10 -18 10 -18 0 0 Z", class: "pin-shape" }, pin);
  el("circle", { cx: 0, cy: -12, r: 4, class: "pin-dot" }, pin);
  el("text", { x: 8, y: -8, class: "pin-text", id: "pin-text" }, pin);

  // vehicle
  const v = el("g", { id: "veh" }, map);
  el("rect", { x: -15, y: -9, width: 30, height: 18, rx: 4, class: "veh-body", id: "veh-body" }, v);
  el("rect", { x: -3, y: -7, width: 11, height: 14, rx: 2, class: "veh-cab" }, v);
  el("path", { d: "M14 -6 L22 0 L14 6 Z", class: "veh-nose" }, v);
  el("circle", { cx: -7, cy: -9, r: 3, class: "veh-wheel" }, v);
  el("circle", { cx: 7, cy: -9, r: 3, class: "veh-wheel" }, v);
  el("circle", { cx: -7, cy: 9, r: 3, class: "veh-wheel" }, v);
  el("circle", { cx: 7, cy: 9, r: 3, class: "veh-wheel" }, v);

  positionVehicle();
}

function positionVehicle() {
  const q = latLonToXY(dev.gps.lat, dev.gps.lon);
  if (prevXy) {
    const dx = q.x - prevXy.x, dy = q.y - prevXy.y;
    if (Math.hypot(dx, dy) > 0.5) heading = Math.atan2(dy, dx) * 180 / Math.PI;
  }
  prevXy = q;
  const v = document.getElementById("veh");
  v.setAttribute("transform", `translate(${q.x} ${q.y}) rotate(${heading})`);
  const body = document.getElementById("veh-body");
  body.setAttribute("fill", VEHICLES[vehType].color);
}

// ---------------- movement + telemetry ----------------
function advance() {
  const a = ROUTE[seg], b = ROUTE[(seg + 1) % ROUTE.length];
  f += speed / 1000;
  if (f >= 1) { f -= 1; seg = (seg + 1) % ROUTE.length; }
  dev.gps.lat = a.lat + (b.lat - a.lat) * f;
  dev.gps.lon = a.lon + (b.lon - a.lon) * f;
  dev.gps.sats = 8 + Math.floor(Math.random() * 5);
  dev.gsm.bars = 2 + Math.floor(Math.random() * 3);
  dev.bat = Math.max(0, dev.bat - 0.04);
}

function tick() {
  tickCount++;
  if (running) {
    // occasional stop/go
    if (tickCount % 17 === 0) speed = 0;
    else if (speed === 0) speed = 30 + Math.random() * 25;
    advance();
    positionVehicle();
    if (tickCount % 6 === 0) report();
  }
  updateHud();
}

function updateHud() {
  document.getElementById("gpsFix").textContent = dev.gps.fix;
  document.getElementById("gpsSats").textContent = dev.gps.sats;
  document.getElementById("gsmBars").textContent = "|".repeat(dev.gsm.bars) + ".".repeat(4 - dev.gsm.bars);
  document.getElementById("bat").textContent = Math.round(dev.bat) + "%";
}

// ---------------- reporting / packets ----------------
function gsmXY() { const g = document.getElementById("gsm"); const m = g.getBBox(); return { x: m.x + 20, y: m.y + m.height / 2 }; }
function vehXY() { const v = document.getElementById("veh"); const m = v.getBBox(); return { x: m.x + m.width / 2, y: m.y + m.height / 2 }; }

function sendPacket(from, to, color, onDone) {
  const c = el("circle", { r: 5, class: "packet", fill: color }, map);
  packets.push({ c, x0: from.x, y0: from.y, x1: to.x, y1: to.y, t: 0, dt: 0.03, onDone });
}

function report() {
  reports++;
  dataBytes += 180;
  sendPacket(vehXY(), gsmXY(), "#4c8dff", onReport);
}
function onReport(coords) {
  last.lat = coords ? coords.lat : dev.gps.lat;
  last.lon = coords ? coords.lon : dev.gps.lon;
  last.have = true;
  const q = latLonToXY(last.lat, last.lon);
  const pin = document.getElementById("pin");
  pin.setAttribute("transform", `translate(${q.x} ${q.y})`);
  pin.setAttribute("style", "opacity:1");
  document.getElementById("pin-text").textContent = `${last.lat.toFixed(4)}, ${last.lon.toFixed(4)}`;
  botMsg(`Position received via GSM — lat ${last.lat.toFixed(4)}, lon ${last.lon.toFixed(4)}, ${Math.round(speed)} km/h`);
  showToast("Telegram: location delivered to TrackerBot");
}

// ---------------- telegram chat ----------------
function now() { return new Date().toLocaleTimeString(); }
function botMsg(text) {
  const d = document.createElement("div");
  d.className = "bubble bot";
  d.innerHTML = `<div class="b-text">${text}</div><div class="b-time">${now()}</div>`;
  chat.appendChild(d); chat.scrollTop = chat.scrollHeight;
}
function youMsg(text) {
  const d = document.createElement("div");
  d.className = "bubble you";
  d.innerHTML = `<div class="b-text">${text}</div><div class="b-time">${now()}</div>`;
  chat.appendChild(d); chat.scrollTop = chat.scrollHeight;
}

function typingBubble() {
  const d = document.createElement("div");
  d.className = "bubble bot typing";
  d.innerHTML = '<div class="dots"><span></span><span></span><span></span></div>';
  chat.appendChild(d); chat.scrollTop = chat.scrollHeight;
  return d;
}

function runCommand(cmd) {
  if (cmd === "locate") {
    botMsg("Locating unit… querying GPS module over GSM");
    sendPacket(gsmXY(), vehXY(), "#e5a13b", () => {
      sendPacket(vehXY(), gsmXY(), "#4c8dff", () => onReport({ lat: dev.gps.lat, lon: dev.gps.lon }));
    });
  } else if (cmd === "status") {
    const tb = typingBubble();
    setTimeout(() => {
      tb.remove();
      botMsg(`Device telemetry — fix: ${dev.gps.fix}, sats: ${dev.gps.sats}, GSM: ${"|".repeat(dev.gsm.bars)} (${TELE.carrier}), IMEI ${TELE.imei}, battery ${Math.round(dev.bat)}%, reports sent ${reports}, data ${dataBytes} B`);
    }, 650);
    sendPacket(gsmXY(), vehXY(), "#e5a13b", () => {});
  } else if (cmd === "lock") {
    const tb = typingBubble();
    setTimeout(() => { tb.remove(); botMsg("Command sent — vehicle locked, ignition disabled."); }, 650);
    sendPacket(gsmXY(), vehXY(), "#e5a13b", () => {});
  } else if (cmd === "unlock") {
    const tb = typingBubble();
    setTimeout(() => { tb.remove(); botMsg("Command sent — vehicle unlocked."); }, 650);
    sendPacket(gsmXY(), vehXY(), "#e5a13b", () => {});
  }
}

function sendInput() {
  const v = msg.value.trim(); if (!v) return;
  msg.value = "";
  youMsg(v);
  const cmd = v.replace(/^\//, "").toLowerCase();
  if (["locate", "status", "lock", "unlock"].includes(cmd)) {
    runCommand(cmd);
  } else {
    const tb = typingBubble();
    setTimeout(() => { tb.remove(); botMsg("Command not recognized. Try /locate, /status, /lock or /unlock."); }, 650);
  }
  chat.scrollTop = chat.scrollHeight;
}

// ---------------- animation loop ----------------
function frame() {
  for (let i = packets.length - 1; i >= 0; i--) {
    const p = packets[i];
    p.t += p.dt;
    if (p.t >= 1) {
      if (p.onDone) p.onDone();
      p.c.remove();
      packets.splice(i, 1);
      continue;
    }
    p.c.setAttribute("cx", p.x0 + (p.x1 - p.x0) * p.t);
    p.c.setAttribute("cy", p.y0 + (p.y1 - p.y0) * p.t);
  }
  requestAnimationFrame(frame);
}

// ---------------- ui ----------------
function showToast(text) {
  toastEl.textContent = text;
  toastEl.classList.add("show");
  clearTimeout(showToast._t);
  showToast._t = setTimeout(() => toastEl.classList.remove("show"), 2600);
}

runBtn.addEventListener("click", () => {
  running = !running;
  runBtn.textContent = running ? "Pause" : "Run";
  statusEl.textContent = running ? "running" : "paused";
  uplinkEl.textContent = running ? "GSM uplink active" : "paused";
});
vehtypeSel.addEventListener("change", () => { vehType = vehtypeSel.value; positionVehicle(); });
document.querySelectorAll(".quick-row .chip").forEach(b => b.addEventListener("click", () => { youMsg("/" + b.dataset.cmd); runCommand(b.dataset.cmd); }));
sendBtn.addEventListener("click", sendInput);
msg.addEventListener("keydown", (e) => { if (e.key === "Enter") sendInput(); });

buildMap();
botMsg("TrackerBot online. GPS + GSM gateway connected. Send /locate to query position, /status for telemetry.");
setInterval(tick, 1000);
requestAnimationFrame(frame);
