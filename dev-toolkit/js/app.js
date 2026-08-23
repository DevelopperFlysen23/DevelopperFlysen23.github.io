/* dev-toolkit — application logic */
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = (s) => String(s).replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]));

let toastTimer;
function toast(msg) {
  const t = $("#toast"); if (!t) return;
  t.innerHTML =  msg; t.classList.add("show");
  clearTimeout(toastTimer); toastTimer = setTimeout(() => t.classList.remove("show"), 2400);
}

/* ---------- router ---------- */
function parseHash() {
  const h = location.hash.replace(/^#\/?/, "");
  const parts = h.split("/").filter(Boolean);
  return parts;
}
function render() {
  const parts = parseHash();
  const app = $("#app");
  if (parts[0] === "tool" && parts[1] && TOOLS.find((t) => t.id === parts[1])) return renderTool(app, parts[1]);
  return renderOverview(app);
}

/* ---------- overview ---------- */
function renderOverview(app) {
  app.innerHTML = `
    <section class="hero">
      <div class="hero-bg" style="background:linear-gradient(120deg,var(--accent),var(--accent2))"></div>
      <div class="hero-content">
        <span class="tagline">Developer Toolkit</span>
        <h1>11 client-side tools.<br>No server. No tracking.</h1>
        <div class="sub">Format JSON, generate hashes, convert colors, test regex, build UUIDs and more — everything runs instantly in your browser.</div>
        <div class="actions"><button class="btn btn-primary" id="first">Open JSON Formatter</button></div>
      </div>
    </section>
    <section class="section">
      <div class="section-head"><h2>All Tools</h2><span class="meta">${TOOLS.length} utilities</span></div>
      <div class="grid" id="grid"></div>
    </section>`;
  $("#first").addEventListener("click", () => go("/tool/json"));
  const grid = $("#grid");
  TOOLS.forEach((t) => {
    const c = document.createElement("div");
    c.className = "card";
    c.innerHTML = `<img class="thumb" src="${t.cover}" alt="${t.name}"/><div class="info"><h3>${t.name}</h3><div class="row"><span>${t.desc}</span></div></div>`;
    c.addEventListener("click", () => go("/tool/" + t.id));
    grid.appendChild(c);
  });
}
function go(p) { location.hash = "#" + p; }

/* ---------- tool shell ---------- */
function renderTool(app, id) {
  const t = TOOLS.find((x) => x.id === id);
  app.innerHTML = `
    <section class="section" style="margin-top:10px">
      <button class="btn btn-ghost" id="back">All tools</button>
      <div class="section-head" style="margin-top:14px"><h2>${t.icon} ${t.name}</h2></div>
      <div class="panel tool-panel" id="tool-body" style="background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:18px"></div>
    </section>`;
  $("#back").addEventListener("click", () => go("/"));
  TOOLS.forEach((x) => x.id === id && (x.active = true));
  TOOL_RENDER[id]($("#tool-body"));
}

/* ---------- helpers ---------- */
function outArea() { return `<textarea class="out" readonly style="width:100%;min-height:150px;background:var(--panel-2);color:var(--text);border:1px solid var(--line);border-radius:10px;padding:12px;font-family:monospace;font-size:13px"></textarea>`; }
function copyBtn(getVal) {
  return `<button class="btn btn-ghost" data-copy>⧉ Copy</button>`;
}

/* =========================================================
   TOOL IMPLEMENTATIONS
   ========================================================= */
const TOOL_RENDER = {
  json(body) {
    body.innerHTML = `
      <div style="display:grid;gap:12px">
        <textarea id="in" placeholder="Paste JSON here…" style="width:100%;min-height:200px;background:var(--panel-2);color:var(--text);border:1px solid var(--line);border-radius:10px;padding:12px;font-family:monospace;font-size:13px"></textarea>
        <div style="display:flex;gap:10px;flex-wrap:wrap">
          <button class="btn btn-primary" id="fmt">Format</button>
          <button class="btn btn-ghost" id="min">Minify</button>
          <button class="btn btn-ghost" id="val">Validate</button>
          <button class="btn btn-ghost" id="samp">Sample</button>
          <button class="btn btn-ghost" id="clr">Clear</button>
          <span id="msg" style="align-self:center;font-size:13px;color:var(--text-dim)"></span>
        </div>
        <pre id="res" style="background:var(--panel-2);border:1px solid var(--line);border-radius:10px;padding:12px;min-height:80px;white-space:pre-wrap;font-family:monospace;font-size:13px;color:var(--good)"></pre>
      </div>`;
    const inn = $("#in"), res = $("#res"), msg = $("#msg");
    const show = (txt, ok) => { res.textContent = txt; res.style.color = ok ? "var(--good)" : "var(--bad)"; };
    $("#fmt").onclick = () => { try { const o = JSON.parse(inn.value); show(JSON.stringify(o, null, 2), true); msg.textContent = "Valid · formatted"; } catch (e) { show("Error: " + e.message, false); msg.textContent = "Invalid JSON"; } };
    $("#min").onclick = () => { try { const o = JSON.parse(inn.value); show(JSON.stringify(o), true); msg.textContent = "Valid · minified"; } catch (e) { show("Error: " + e.message, false); } };
    $("#val").onclick = () => { try { JSON.parse(inn.value); show(" Valid JSON", true); msg.textContent = "Valid"; } catch (e) { show(" " + e.message, false); msg.textContent = "Invalid"; } };
    $("#samp").onclick = () => { inn.value = JSON.stringify({ name: "dev-toolkit", tools: 11, ok: true, meta: { year: 2024 } }); msg.textContent = "Sample loaded"; };
    $("#clr").onclick = () => { inn.value = ""; res.textContent = ""; msg.textContent = ""; };
  },

  base64(body) {
    body.innerHTML = `
      <div style="display:grid;gap:12px">
        <textarea id="in" placeholder="Text…" style="width:100%;min-height:160px;background:var(--panel-2);color:var(--text);border:1px solid var(--line);border-radius:10px;padding:12px;font-family:monospace;font-size:13px"></textarea>
        <div style="display:flex;gap:10px;flex-wrap:wrap">
          <button class="btn btn-primary" id="enc">Encode  to </button>
          <button class="btn btn-ghost" id="dec"> Decode</button>
          <button class="btn btn-ghost" data-copy>⧉ Copy</button>
        </div>
        <pre id="res" style="background:var(--panel-2);border:1px solid var(--line);border-radius:10px;padding:12px;min-height:80px;white-space:pre-wrap;font-family:monospace;font-size:13px"></pre>
      </div>`;
    const inn = $("#in"), res = $("#res");
    $("#enc").onclick = () => { try { res.textContent = btoa(unescape(encodeURIComponent(inn.value))); } catch { res.textContent = "Could not encode (invalid characters)."; } };
    $("#dec").onclick = () => { try { res.textContent = decodeURIComponent(escape(atob(inn.value.trim()))); } catch { res.textContent = "Invalid Base64 input."; } };
    $('[data-copy]').onclick = () => { navigator.clipboard?.writeText(res.textContent); toast("Copied"); };
  },

  url(body) {
    body.innerHTML = `
      <div style="display:grid;gap:12px">
        <textarea id="in" placeholder="String…" style="width:100%;min-height:160px;background:var(--panel-2);color:var(--text);border:1px solid var(--line);border-radius:10px;padding:12px;font-family:monospace;font-size:13px"></textarea>
        <div style="display:flex;gap:10px;flex-wrap:wrap">
          <button class="btn btn-primary" id="enc">Encode</button>
          <button class="btn btn-ghost" id="dec">Decode</button>
          <button class="btn btn-ghost" data-copy>⧉ Copy</button>
        </div>
        <pre id="res" style="background:var(--panel-2);border:1px solid var(--line);border-radius:10px;padding:12px;min-height:80px;white-space:pre-wrap;font-family:monospace;font-size:13px"></pre>
      </div>`;
    const inn = $("#in"), res = $("#res");
    $("#enc").onclick = () => { try { res.textContent = encodeURIComponent(inn.value); } catch { res.textContent = "Encode failed."; } };
    $("#dec").onclick = () => { try { res.textContent = decodeURIComponent(inn.value.trim()); } catch { res.textContent = "Invalid percent-encoding."; } };
    $('[data-copy]').onclick = () => { navigator.clipboard?.writeText(res.textContent); toast("Copied"); };
  },

  hash(body) {
    body.innerHTML = `
      <div style="display:grid;gap:12px">
        <textarea id="in" placeholder="Input text…" style="width:100%;min-height:120px;background:var(--panel-2);color:var(--text);border:1px solid var(--line);border-radius:10px;padding:12px;font-family:monospace;font-size:13px"></textarea>
        <div style="display:flex;gap:10px;flex-wrap:wrap">
          <button class="btn btn-primary" data-h="SHA-1">SHA-1</button>
          <button class="btn btn-primary" data-h="SHA-256">SHA-256</button>
          <button class="btn btn-ghost" data-h="SHA-384">SHA-384</button>
          <button class="btn btn-ghost" data-h="SHA-512">SHA-512</button>
        </div>
        <pre id="res" style="background:var(--panel-2);border:1px solid var(--line);border-radius:10px;padding:12px;min-height:60px;white-space:pre-wrap;font-family:monospace;font-size:13px;color:var(--good)"></pre>
      </div>`;
    const inn = $("#in"), res = $("#res");
    $$("[data-h]").forEach((b) => (b.onclick = async () => {
      const algo = b.dataset.h;
      const buf = await crypto.subtle.digest(algo, new TextEncoder().encode(inn.value));
      res.textContent = [...new Uint8Array(buf)].map((x) => x.toString(16).padStart(2, "0")).join("");
      toast(algo + " generated");
    }));
  },

  color(body) {
    body.innerHTML = `
      <div style="display:flex;gap:20px;flex-wrap:wrap;align-items:flex-start">
        <div id="sw" style="width:140px;height:140px;border-radius:14px;border:1px solid var(--line);background:#22d3ee"></div>
        <div style="display:grid;gap:10px;flex:1;min-width:240px">
          <label>HEX <input id="hex" value="#22d3ee" style="width:100%"></label>
          <label>RGB <input id="rgb" style="width:100%"></label>
          <label>HSL <input id="hsl" style="width:100%"></label>
        </div>
      </div>`;
    const sw = $("#sw"), hex = $("#hex"), rgb = $("#rgb"), hsl = $("#hsl");
    const setFrom = (type, val) => {
      let h, s, l, r, g, b;
      if (type === "hex") {
        const m = /^#?([0-9a-f]{6})$/i.exec(val); if (!m) return;
        r = parseInt(m[1].slice(0,2),16); g = parseInt(m[1].slice(2,4),16); b = parseInt(m[1].slice(4,6),16);
      } else if (type === "rgb") {
        const m = /(\d+)[,\s]+(\d+)[,\s]+(\d+)/.exec(val); if (!m) return;
        [r,g,b] = m.slice(1,4).map(Number);
      } else { return; }
      [h,s,l] = rgbToHsl(r,g,b);
      sw.style.background = `rgb(${r},${g},${b})`;
      hex.value = "#" + [r,g,b].map((x)=>x.toString(16).padStart(2,"0")).join("");
      rgb.value = `rgb(${r}, ${g}, ${b})`;
      hsl.value = `hsl(${Math.round(h)}, ${Math.round(s)}%, ${Math.round(l)}%)`;
    };
    hex.oninput = () => setFrom("hex", hex.value);
    rgb.oninput = () => setFrom("rgb", rgb.value);
    setFrom("hex", "#22d3ee");
  },

  time(body) {
    body.innerHTML = `
      <div style="display:grid;gap:12px;max-width:520px">
        <label>Unix timestamp (seconds)<input id="unix" type="number" style="width:100%"></label>
        <label>Date / time<input id="dt" type="text" style="width:100%" placeholder="YYYY-MM-DD HH:MM:SS"></label>
        <div style="display:flex;gap:10px;flex-wrap:wrap">
          <button class="btn btn-primary" id="now">Use current</button>
          <button class="btn btn-ghost" id="u2d">Unix  to  Date</button>
          <button class="btn btn-ghost" id="d2u">Date  to  Unix</button>
        </div>
        <pre id="res" style="background:var(--panel-2);border:1px solid var(--line);border-radius:10px;padding:12px;min-height:50px;font-family:monospace;font-size:13px;color:var(--good)"></pre>
      </div>`;
    const unix = $("#unix"), dt = $("#dt"), res = $("#res");
    const pad = (n) => String(n).padStart(2, "0");
    const fmt = (d) => `${d.getFullYear()}-${pad(d.getMonth()+1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`;
    $("#now").onclick = () => { const d = new Date(); unix.value = Math.floor(d.getTime()/1000); dt.value = fmt(d); };
    $("#u2d").onclick = () => { const s = +unix.value; if (!s) return res.textContent = "Enter a timestamp."; res.textContent = fmt(new Date(s*1000)); };
    $("#d2u").onclick = () => { const d = new Date(dt.value.replace(" ","T")); if (isNaN(d)) return res.textContent = "Invalid date."; res.textContent = Math.floor(d.getTime()/1000); };
  },

  regex(body) {
    body.innerHTML = `
      <div style="display:grid;gap:12px">
        <div style="display:flex;gap:10px;flex-wrap:wrap">
          <input id="pat" placeholder="pattern  e.g. \\w+" style="flex:1;min-width:200px">
          <input id="flags" value="g" style="width:80px" placeholder="flags">
        </div>
        <textarea id="in" placeholder="Test string…" style="width:100%;min-height:140px;background:var(--panel-2);color:var(--text);border:1px solid var(--line);border-radius:10px;padding:12px;font-family:monospace;font-size:13px"></textarea>
        <div id="res" style="background:var(--panel-2);border:1px solid var(--line);border-radius:10px;padding:12px;min-height:60px;white-space:pre-wrap;font-family:monospace;font-size:13px"></div>
      </div>`;
    const pat = $("#pat"), flags = $("#flags"), inn = $("#in"), res = $("#res");
    const run = () => {
      if (!pat.value) { res.innerHTML = '<span style="color:var(--text-dim)">Type a pattern to test.</span>'; return; }
      let re; try { re = new RegExp(pat.value, flags.value); } catch (e) { res.innerHTML = `<span style="color:var(--bad)">${esc(e.message)}</span>`; return; }
      const txt = inn.value || "";
      let m, out = "", n = 0, last = 0;
      if (flags.value.includes("g")) {
        while ((m = re.exec(txt)) !== null) { out += esc(txt.slice(last, m.index)) + `<mark style="background:var(--accent);color:#000;padding:0 2px;border-radius:3px">${esc(m[0])}</mark>`; last = m.index + m[0].length; n++; if (m.index === re.lastIndex) re.lastIndex++; if (n > 500) break; }
        out += esc(txt.slice(last));
      } else { m = re.exec(txt); out = m ? esc(txt.slice(0,m.index)) + `<mark style="background:var(--accent);color:#000;padding:0 2px;border-radius:3px">${esc(m[0])}</mark>` + esc(txt.slice(m.index+m[0].length)) : esc(txt); n = m ? 1 : 0; }
      res.innerHTML = out || '<span style="color:var(--text-dim)">No matches.</span>';
      res.insertAdjacentHTML("beforeend", `<div style="margin-top:8px;color:var(--text-dim);font-size:12px">${n} match(es)</div>`);
    };
    pat.oninput = run; flags.oninput = run; inn.oninput = run; run();
  },

  uuid(body) {
    body.innerHTML = `
      <div style="display:grid;gap:12px;max-width:520px">
        <pre id="res" style="background:var(--panel-2);border:1px solid var(--line);border-radius:10px;padding:14px;font-family:monospace;font-size:15px;color:var(--good)"></pre>
        <div style="display:flex;gap:10px;flex-wrap:wrap">
          <button class="btn btn-primary" id="gen">Generate</button>
          <button class="btn btn-ghost" data-copy>⧉ Copy</button>
        </div>
      </div>`;
    const res = $("#res");
    const gen = () => (res.textContent = crypto.randomUUID());
    $("#gen").onclick = gen; $('[data-copy]').onclick = () => { navigator.clipboard?.writeText(res.textContent); toast("Copied"); };
    gen();
  },

  lorem(body) {
    body.innerHTML = `
      <div style="display:grid;gap:12px;max-width:620px">
        <div style="display:flex;gap:10px;align-items:center">
          <label>Paragraphs <input id="n" type="number" value="3" min="1" max="20" style="width:80px"></label>
          <button class="btn btn-primary" id="gen">Generate</button>
        </div>
        <div id="res" style="background:var(--panel-2);border:1px solid var(--line);border-radius:10px;padding:14px;line-height:1.7;font-size:14px"></div>
      </div>`;
    const words = "lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt ut labore et dolore magna aliqua enim ad minim veniam quis nostrud exercitation ullamco laboris nisi aliquip ex ea commodo".split(" ");
    const gen = () => {
      const n = Math.max(1, Math.min(20, +$("#n").value || 3));
      let out = "";
      for (let p = 0; p < n; p++) {
        let s = []; for (let i = 0; i < 40; i++) s.push(words[Math.floor(Math.random()*words.length)]);
        s[0] = s[0][0].toUpperCase() + s[0].slice(1); out += "<p>" + s.join(" ") + ".</p>";
      }
      $("#res").innerHTML = out;
    };
    $("#gen").onclick = gen; gen();
  },

  case(body) {
    body.innerHTML = `
      <div style="display:grid;gap:12px">
        <textarea id="in" placeholder="Text…" style="width:100%;min-height:120px;background:var(--panel-2);color:var(--text);border:1px solid var(--line);border-radius:10px;padding:12px;font-size:13px"></textarea>
        <div style="display:flex;gap:8px;flex-wrap:wrap">
          <button class="btn btn-ghost" data-c="camel">camelCase</button>
          <button class="btn btn-ghost" data-c="snake">snake_case</button>
          <button class="btn btn-ghost" data-c="kebab">kebab-case</button>
          <button class="btn btn-ghost" data-c="pascal">PascalCase</button>
          <button class="btn btn-ghost" data-c="upper">UPPER</button>
          <button class="btn btn-ghost" data-c="lower">lower</button>
          <button class="btn btn-ghost" data-c="title">Title Case</button>
        </div>
        <pre id="res" style="background:var(--panel-2);border:1px solid var(--line);border-radius:10px;padding:12px;min-height:50px;white-space:pre-wrap;font-family:monospace;font-size:13px;color:var(--good)"></pre>
      </div>`;
    const inn = $("#in"), res = $("#res");
    const words = (s) => (s.match(/[A-Za-z0-9]+/g) || []);
    const conv = {
      camel: (s) => words(s).map((w,i)=> i? w[0].toUpperCase()+w.slice(1).toLowerCase() : w.toLowerCase()).join(""),
      snake: (s) => words(s).map((w)=>w.toLowerCase()).join("_"),
      kebab: (s) => words(s).map((w)=>w.toLowerCase()).join("-"),
      pascal: (s) => words(s).map((w)=>w[0].toUpperCase()+w.slice(1).toLowerCase()).join(""),
      upper: (s) => s.toUpperCase(),
      lower: (s) => s.toLowerCase(),
      title: (s) => words(s).map((w)=>w[0].toUpperCase()+w.slice(1).toLowerCase()).join(" "),
    };
    $$("[data-c]").forEach((b)=> b.onclick = ()=> res.textContent = conv[b.dataset.c](inn.value));
  },

  md(body) {
    body.innerHTML = `
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:14px">
        <textarea id="in" placeholder="# Title&#10;**bold** and *italic*&#10;- list item" style="width:100%;min-height:300px;background:var(--panel-2);color:var(--text);border:1px solid var(--line);border-radius:10px;padding:12px;font-family:monospace;font-size:13px"></textarea>
        <div id="out" style="background:var(--panel-2);border:1px solid var(--line);border-radius:10px;padding:14px;overflow:auto;min-height:300px;line-height:1.6"></div>
      </div>`;
    const inn = $("#in"), out = $("#out");
    inn.value = "# Welcome\nA tiny **Markdown** preview.\n\n## Features\n- headings\n- *emphasis* and `code`\n- [links](https://example.com)\n\n> quotes too";
    const md = (src) => {
      return esc(src)
        .replace(/^### (.*)$/gm, "<h3>$1</h3>")
        .replace(/^## (.*)$/gm, "<h2>$1</h2>")
        .replace(/^# (.*)$/gm, "<h1>$1</h1>")
        .replace(/\*\*(.*?)\*\*/g, "<b>$1</b>")
        .replace(/\*(.*?)\*/g, "<i>$1</i>")
        .replace(/`(.*?)`/g, "<code>$1</code>")
        .replace(/^&gt; (.*)$/gm, "<blockquote>$1</blockquote>")
        .replace(/^- (.*)$/gm, "<li>$1</li>")
        .replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2" style="color:var(--accent)">$1</a>')
        .replace(/\n/g, "<br>");
    };
    const run = () => (out.innerHTML = md(inn.value));
    inn.oninput = run; run();
  },
};

/* color helpers */
function rgbToHsl(r, g, b) {
  r/=255; g/=255; b/=255;
  const max=Math.max(r,g,b), min=Math.min(r,g,b); let h,s,l=(max+min)/2;
  if(max===min){h=s=0;} else { const d=max-min; s=l>0.5?d/(2-max-min):d/(max+min);
    switch(max){case r:h=(g-b)/d+(g<b?6:0);break;case g:h=(b-r)/d+2;break;case b:h=(r-g)/d+4;break;} h/=6; }
  return [h*360, s*100, l*100];
}

/* ---------- topbar search (filter tools) ---------- */
function wireSearch() {
  const s = $("#search-input"); if (!s) return;
  s.addEventListener("input", () => {
    const q = s.value.trim().toLowerCase();
    // only relevant on overview; if in a tool, bounce to overview
    if (parseHash()[0] === "tool") { go("/"); }
    const grid = $("#grid"); if (!grid) return;
    grid.innerHTML = "";
    const list = TOOLS.filter((t) => t.name.toLowerCase().includes(q) || t.desc.toLowerCase().includes(q));
    if (!list.length) { grid.innerHTML = `<div class="empty" style="grid-column:1/-1"><div class="big"></div>No tools match "<b>${esc(q)}</b>".</div>`; return; }
    list.forEach((t) => {
      const c = document.createElement("div"); c.className = "card";
      c.innerHTML = `<img class="thumb" src="${t.cover}" alt="${t.name}"/><div class="info"><h3>${t.name}</h3><div class="row"><span>${t.desc}</span></div></div>`;
      c.addEventListener("click", () => go("/tool/" + t.id)); grid.appendChild(c);
    });
  });
}

window.addEventListener("hashchange", render);
document.addEventListener("DOMContentLoaded", () => {
  if (!location.hash) location.hash = "#/";
  wireSearch();
  render();
});
