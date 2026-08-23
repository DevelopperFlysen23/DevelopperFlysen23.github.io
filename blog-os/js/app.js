/* blog-os — application logic */
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = (s) => String(s ?? "").replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]));

let toastTimer;
function toast(m) { const t = $("#toast"); if (!t) return; t.innerHTML =  m; t.classList.add("show"); clearTimeout(toastTimer); toastTimer = setTimeout(() => t.classList.remove("show"), 2400); }

function md(src) {
  return esc(src)
    .replace(/^### (.*)$/gm, "<h3>$1</h3>")
    .replace(/^## (.*)$/gm, "<h2>$1</h2>")
    .replace(/^# (.*)$/gm, "<h1>$1</h1>")
    .replace(/```([\s\S]*?)```/g, "<pre><code>$1</code></pre>")
    .replace(/\*\*(.*?)\*\*/g, "<b>$1</b>")
    .replace(/\*(.*?)\*/g, "<i>$1</i>")
    .replace(/^&gt; (.*)$/gm, "<blockquote>$1</blockquote>")
    .replace(/\n/g, "<br>");
}
function readingTime(t) { return Math.max(1, Math.round(t.split(/\s+/).length / 180)); }

function parseHash() { const h = location.hash.replace(/^#\/?/, ""); return h.split("/").filter(Boolean); }
function go(p) { location.hash = "#" + p; }

function render() {
  const app = $("#app");
  const parts = parseHash();
  if (parts[0] === "post" && parts[1]) return renderPost(app, parts[1]);
  renderList(app);
}

function renderList(app) {
  const q = (location.hash.split("?")[1] || "").split("&").reduce((o, p) => { const [k, v] = p.split("="); o[k] = decodeURIComponent(v || ""); return o; }, {});
  const tag = q.tag || "";
  const cats = ["", ...ALL_TAGS];
  app.innerHTML = `
    <section class="hero">
      <div class="hero-bg" style="background:linear-gradient(120deg,var(--accent),var(--accent2))"></div>
      <div class="hero-content">
        <span class="tagline">Blog//OS</span>
        <h1>Notes from the<br>workshop floor.</h1>
        <div class="sub">Engineering write-ups on embedded systems, web, AI and industrial tech — written the way we actually learn it.</div>
      </div>
    </section>
    <section class="section">
      <div class="toolbar">
        <span class="label">Topic</span>
        <div class="genre-chips" id="cats"></div>
        <span class="spacer"></span>
        <span class="count" id="count"></span>
      </div>
      <div class="grid" id="grid"></div>
    </section>`;
  const cc = $("#cats");
  cats.forEach((c) => {
    const b = document.createElement("button");
    b.className = "gchip" + (tag === c ? " active" : "");
    b.textContent = c || "All";
    b.onclick = () => go(c ? "/?tag=" + encodeURIComponent(c) : "/");
    cc.appendChild(b);
  });
  let list = POSTS.filter((p) => !tag || p.tags.includes(tag));
  $("#count").textContent = list.length + " articles";
  const grid = $("#grid");
  if (!list.length) { grid.innerHTML = `<div class="empty" style="grid-column:1/-1"><div class="big"></div>No articles here yet.</div>`; return; }
  list.forEach((p) => {
    const c = document.createElement("div"); c.className = "card";
    c.innerHTML = `<img class="thumb" src="${p.cover}" alt="${p.title}"><div class="info"><h3>${p.title}</h3><div class="row"><span>${p.tags.join(" · ")}</span><b>${readingTime(p.content)} min</b></div><div class="row"><span style="color:var(--text-dim)">${p.author} · ${p.date}</span></div></div>`;
    c.onclick = () => go("/post/" + p.id); grid.appendChild(c);
  });
}

function renderPost(app, id) {
  const p = POSTS.find((x) => x.id === id);
  if (!p) { app.innerHTML = `<div class="empty"><div class="big">404</div>Article not found.</div>`; return; }
  const related = POSTS.filter((x) => x.id !== id && x.tags.some((t) => p.tags.includes(t))).slice(0, 3);
  app.innerHTML = `
    <section class="section" style="margin-top:10px">
      <button class="btn btn-ghost" id="back">All articles</button>
      <article class="blog-post" style="margin-top:16px">
        <img src="${p.cover}" alt="" style="width:100%;border-radius:14px;margin-bottom:18px">
        <div class="blog-meta">${p.tags.map((t)=>`<span class="chip">${t}</span>`).join("")} <span class="chip rate">${readingTime(p.content)} min read</span> <span style="color:var(--text-dim);font-size:13px">${p.author} · ${p.date}</span></div>
        <h1 style="font-size:34px;margin:12px 0">${p.title}</h1>
        <div class="blog-body">${md(p.content)}</div>
      </article>
      ${related.length ? `<div class="section"><div class="section-head"><h2>Related</h2></div><div class="grid" id="rel"></div></div>` : ""}
    </section>`;
  $("#back").onclick = () => go("/");
  const rel = $("#rel");
  if (rel) related.forEach((r) => { const c = document.createElement("div"); c.className = "card"; c.innerHTML = `<img class="thumb" src="${r.cover}" alt=""><div class="info"><h3>${r.title}</h3><div class="row"><span>${r.tags.join(" · ")}</span></div></div>`; c.onclick = () => go("/post/" + r.id); rel.appendChild(c); });
}

function wireSearch() {
  const s = $("#search-input"); if (!s) return;
  s.addEventListener("input", () => {
    const q = s.value.trim().toLowerCase();
    const grid = $("#grid"); if (!grid) return;
    if (parseHash()[0] === "post") { go("/"); }
    let list = POSTS.filter((p) => p.title.toLowerCase().includes(q) || p.excerpt.toLowerCase().includes(q) || p.tags.some((t)=>t.toLowerCase().includes(q)) || p.content.toLowerCase().includes(q));
    $("#count") && ($("#count").textContent = list.length + " articles");
    if (!list.length) { grid.innerHTML = `<div class="empty" style="grid-column:1/-1"><div class="big"></div>No posts match "<b>${esc(q)}</b>".</div>`; return; }
    grid.innerHTML = "";
    list.forEach((p) => { const c = document.createElement("div"); c.className = "card"; c.innerHTML = `<img class="thumb" src="${p.cover}" alt=""><div class="info"><h3>${p.title}</h3><div class="row"><span>${p.tags.join(" · ")}</span><b>${readingTime(p.content)} min</b></div></div>`; c.onclick = () => go("/post/" + p.id); grid.appendChild(c); });
  });
}

window.addEventListener("hashchange", render);
document.addEventListener("DOMContentLoaded", () => { if (!location.hash) location.hash = "#/"; wireSearch(); render(); });
