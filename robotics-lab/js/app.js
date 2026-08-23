/* robotics-lab — IK arm simulation + UI */
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = (s) => String(s ?? "").replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]));

let toastTimer;
function toast(m) { const t = $("#toast"); if (!t) return; t.innerHTML =  m; t.classList.add("show"); clearTimeout(toastTimer); toastTimer = setTimeout(() => t.classList.remove("show"), 2400); }

const L = [130, 105, 80];          // link lengths
let angles = [0.4, 0.6, -0.5];     // relative joint angles (rad)
const BASE = { x: 400, y: 470 };
let target = { x: 560, y: 180 };
let mode = "ik";                   // 'ik' | 'manual'
let auto = false;
let t0 = performance.now();
let dragging = false;

function fk(a) {
  const pts = [{ x: BASE.x, y: BASE.y }];
  let ang = 0;
  for (let i = 0; i < L.length; i++) { ang += a[i]; pts.push({ x: pts[i].x + L[i] * Math.cos(ang), y: pts[i].y - L[i] * Math.sin(ang) }); }
  return pts;
}
function ccd(tx, ty) {
  for (let iter = 0; iter < 6; iter++) {
    let pts = fk(angles);
    for (let i = angles.length - 1; i >= 0; i--) {
      const pivot = pts[i], end = pts[pts.length - 1];
      const a1 = Math.atan2(end.y - pivot.y, end.x - pivot.x);
      const a2 = Math.atan2(ty - pivot.y, tx - pivot.x);
      let d = a2 - a1;
      while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI;
      angles[i] += d * 0.5;
      const lim = 2.6;
      angles[i] = Math.max(-lim, Math.min(lim, angles[i]));
      pts = fk(angles);
    }
  }
}

function draw() {
  const cv = $("#stage"); const ctx = cv.getContext("2d");
  const W = cv.width, H = cv.height;
  ctx.clearRect(0, 0, W, H);
  // grid floor
  ctx.strokeStyle = "rgba(255,138,0,0.10)"; ctx.lineWidth = 1;
  for (let x = 0; x < W; x += 40) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke(); }
  for (let y = 0; y < H; y += 40) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke(); }
  // ground
  ctx.strokeStyle = "rgba(255,138,0,0.4)"; ctx.beginPath(); ctx.moveTo(0, BASE.y); ctx.lineTo(W, BASE.y); ctx.stroke();

  const pts = fk(angles);
  if (mode === "ik" && !dragging) ccd(target.x, target.y);
  const p2 = fk(angles);

  // target
  ctx.fillStyle = "rgba(34,211,238,0.9)"; ctx.beginPath(); ctx.arc(target.x, target.y, 9, 0, 7); ctx.fill();
  ctx.strokeStyle = "rgba(34,211,238,0.5)"; ctx.beginPath(); ctx.arc(target.x, target.y, 18, 0, 7); ctx.stroke();

  // links
  for (let i = 0; i < p2.length - 1; i++) {
    ctx.strokeStyle = i === 0 ? "#ff8a00" : (i === 1 ? "#ffb703" : "#ffd200");
    ctx.lineWidth = 12 - i * 2; ctx.lineCap = "round";
    ctx.beginPath(); ctx.moveTo(p2[i].x, p2[i].y); ctx.lineTo(p2[i + 1].x, p2[i + 1].y); ctx.stroke();
    ctx.fillStyle = "#0e0c16"; ctx.beginPath(); ctx.arc(p2[i].x, p2[i].y, 7, 0, 7); ctx.fill();
    ctx.strokeStyle = "#ff8a00"; ctx.beginPath(); ctx.arc(p2[i].x, p2[i].y, 7, 0, 7); ctx.stroke();
  }
  // gripper at end
  ctx.fillStyle = "#fff"; ctx.beginPath(); ctx.arc(p2[3].x, p2[3].y, 6, 0, 7); ctx.fill();

  // telemetry
  $("#tel").innerHTML = `
    <div><span>Joint 1</span><b>${(angles[0]*180/Math.PI).toFixed(0)}°</b></div>
    <div><span>Joint 2</span><b>${(angles[1]*180/Math.PI).toFixed(0)}°</b></div>
    <div><span>Joint 3</span><b>${(angles[2]*180/Math.PI).toFixed(0)}°</b></div>
    <div><span>End X</span><b>${p2[3].x.toFixed(0)}</b></div>
    <div><span>End Y</span><b>${(H - p2[3].y).toFixed(0)}</b></div>
    <div><span>Reach</span><b>${Math.hypot(p2[3].x - BASE.x, p2[3].y - BASE.y).toFixed(0)}px</b></div>`;
}

function loop(now) {
  if (auto) { const t = (now - t0) / 1000; target.x = 400 + 180 * Math.sin(t * 0.9); target.y = 250 + 150 * Math.sin(t * 1.7); }
  if (mode === "manual") { angles[0] = +$("#j1").value; angles[1] = +$("#j2").value; angles[2] = +$("#j3").value; }
  draw();
  requestAnimationFrame(loop);
}

function render() {
  const app = $("#app");
  app.innerHTML = `
    <section class="section" style="margin-top:10px">
      <div class="section-head"><h2>Robotics Lab</h2><span class="meta">interactive simulations</span></div>
      <div class="rl-grid">
        <div class="rl-sim">
          <canvas id="stage" width="800" height="520" style="width:100%;border-radius:14px;border:1px solid var(--line);background:#0e0c16"></canvas>
          <div class="rl-controls">
            <div class="seg">
              <button class="btn btn-primary" id="m-ik" style="padding:8px 14px;font-size:13px">IK (drag)</button>
              <button class="btn btn-ghost" id="m-man" style="padding:8px 14px;font-size:13px">Manual</button>
            </div>
            <button class="btn btn-primary" id="auto" style="padding:8px 14px;font-size:13px">Auto-demo</button>
            <button class="btn btn-ghost" id="reset" style="padding:8px 14px;font-size:13px">Reset</button>
          </div>
          <div id="sliders" style="display:none;gap:14px;margin-top:12px">
            <label>J1 <input type="range" id="j1" min="-2.6" max="2.6" step="0.01" value="${angles[0]}"></label>
            <label>J2 <input type="range" id="j2" min="-2.6" max="2.6" step="0.01" value="${angles[1]}"></label>
            <label>J3 <input type="range" id="j3" min="-2.6" max="2.6" step="0.01" value="${angles[2]}"></label>
          </div>
        </div>
        <div class="rl-side">
          <div class="rl-tele" id="tel"></div>
          <p style="color:var(--text-dim);font-size:13px;margin-top:10px">Drag the cyan target on the canvas — the arm solves inverse kinematics (CCD) to reach it. Switch to Manual to drive each joint.</p>
        </div>
      </div>

      <div class="section" style="margin-top:34px">
        <div class="section-head"><h2>Robot Fleet</h2></div>
        <div class="grid" id="fleet"></div>
      </div>
    </section>`;

  // fleet cards
  const fleet = $("#fleet");
  ROBOTS.forEach((r) => {
    const c = document.createElement("div"); c.className = "card";
    c.innerHTML = `<img class="thumb" src="${r.icon}" alt="${r.name}"><div class="info"><h3>${r.name}</h3><div class="row"><span>${r.desc}</span></div>
      <div class="row" style="margin-top:8px">${r.specs.map((s) => `<span class="chip">${s}</span>`).join("")}</div></div>`;
    fleet.appendChild(c);
  });

  // canvas interaction
  const cv = $("#stage");
  const rectPos = (e) => { const r = cv.getBoundingClientRect(); return { x: (e.clientX - r.left) * (cv.width / r.width), y: (e.clientY - r.top) * (cv.height / r.height) }; };
  cv.addEventListener("mousedown", (e) => { dragging = true; const p = rectPos(e); target = p; });
  cv.addEventListener("mousemove", (e) => { if (dragging) target = rectPos(e); });
  window.addEventListener("mouseup", () => (dragging = false));
  cv.addEventListener("touchstart", (e) => { dragging = true; const p = rectPos(e.touches[0]); target = p; }, { passive: true });
  cv.addEventListener("touchmove", (e) => { if (dragging) { target = rectPos(e.touches[0]); e.preventDefault(); } }, { passive: false });
  window.addEventListener("touchend", () => (dragging = false));

  $("#m-ik").onclick = () => { mode = "ik"; $("#sliders").style.display = "none"; $("#m-ik").classList.add("btn-primary"); $("#m-man").classList.remove("btn-primary"); $("#m-man").classList.add("btn-ghost"); };
  $("#m-man").onclick = () => { mode = "manual"; $("#sliders").style.display = "grid"; $("#m-man").classList.add("btn-primary"); $("#m-ik").classList.remove("btn-primary"); $("#m-ik").classList.add("btn-ghost"); };
  $("#auto").onclick = () => { auto = !auto; t0 = performance.now(); $("#auto").textContent = auto ? "Stop demo" : "Auto-demo"; };
  $("#reset").onclick = () => { angles = [0.4, 0.6, -0.5]; target = { x: 560, y: 180 }; auto = false; $("#auto").textContent = "Auto-demo"; };

  requestAnimationFrame(loop);
}

document.addEventListener("DOMContentLoaded", () => { render(); });
