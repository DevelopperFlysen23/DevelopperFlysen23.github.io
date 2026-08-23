/* resume-builder — application logic */
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = (s) => String(s ?? "").replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]));

let toastTimer;
function toast(m) { const t = $("#toast"); if (!t) return; t.innerHTML =  m; t.classList.add("show"); clearTimeout(toastTimer); toastTimer = setTimeout(() => t.classList.remove("show"), 2400); }

const LS = "resume_builder_state";
let RS = load();
function load() { try { return JSON.parse(localStorage.getItem(LS)) || structuredClone(RS_SAMPLE); } catch { return structuredClone(RS_SAMPLE); } }
function save() { localStorage.setItem(LS, JSON.stringify(RS)); }
function uid() { return Math.random().toString(36).slice(2, 8); }

function render() {
  const app = $("#app");
  app.innerHTML = `
    <section class="section" style="margin-top:10px">
      <div class="section-head"><h2>Resume Builder</h2><span class="meta">live preview · autosaved locally</span></div>
      <div class="rb-grid">
        <div class="rb-editor" id="editor"></div>
        <div class="rb-preview-wrap">
          <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:10px" id="tpls"></div>
          <div class="rb-page" id="preview"></div>
          <div class="rb-actions">
            <button class="btn btn-primary" id="print">Export PDF</button>
            <button class="btn btn-ghost" id="html">Download HTML</button>
            <button class="btn btn-ghost" id="save">Save JSON</button>
            <button class="btn btn-ghost" id="load">Load JSON</button>
            <button class="btn btn-ghost" id="sample">Sample</button>
            <button class="btn btn-ghost" id="clear">Clear</button>
          </div>
        </div>
      </div>
    </section>`;

  // templates
  const tp = $("#tpls");
  RS_TEMPLATES.forEach((t) => {
    const b = document.createElement("button");
    b.className = "gchip" + (RS.template === t.id ? " active" : "");
    b.innerHTML = `<img src="${t.cover}" style="height:22px;width:auto;border-radius:3px;vertical-align:middle;margin-right:6px">${t.name}`;
    b.onclick = () => { RS.template = t.id; save(); render(); };
    tp.appendChild(b);
  });

  buildEditor($("#editor"));
  renderPreview();

  $("#print").onclick = () => { renderPreview(); setTimeout(() => window.print(), 200); toast("Opening print dialog…"); };
  $("#html").onclick = () => download("resume.html", previewHTML(), "text/html");
  $("#save").onclick = () => download("resume.json", JSON.stringify(RS, null, 2), "application/json");
  $("#load").onclick = () => { const i = document.createElement("input"); i.type = "file"; i.accept = "application/json"; i.onchange = () => { const f = i.files[0]; if (!f) return; const r = new FileReader(); r.onload = () => { try { RS = JSON.parse(r.result); save(); render(); toast("Resume loaded"); } catch { toast("Invalid file"); } }; r.readAsText(f); }; i.click(); };
  $("#sample").onclick = () => { RS = structuredClone(RS_SAMPLE); save(); render(); toast("Sample loaded"); };
  $("#clear").onclick = () => { if (confirm("Clear all content?")) { RS = { template: RS.template, name: "", title: "", email: "", phone: "", location: "", summary: "", experience: [], education: [], skills: [], projects: [] }; save(); render(); } };
}

function field(label, val, on) {
  return `<label class="rb-field"><span>${label}</span><input data-k="${on}" value="${esc(val)}" placeholder="${label}…"></label>`;
}

function buildEditor(root) {
  root.innerHTML = `
    <div class="rb-card">
      <h4>Personal</h4>
      ${field("Full name", RS.name, "name")}
      ${field("Headline", RS.title, "title")}
      ${field("Email", RS.email, "email")}
      ${field("Phone", RS.phone, "phone")}
      ${field("Location", RS.location, "location")}
      <label class="rb-field"><span>Summary</span><textarea data-k="summary" placeholder="Short bio…">${esc(RS.summary)}</textarea></label>
    </div>

    <div class="rb-card">
      <div class="rb-card-head"><h4>Experience</h4><button class="btn btn-ghost rb-add" data-add="experience">+ Add</button></div>
      <div id="exp-list"></div>
    </div>

    <div class="rb-card">
      <div class="rb-card-head"><h4>Education</h4><button class="btn btn-ghost rb-add" data-add="education">+ Add</button></div>
      <div id="edu-list"></div>
    </div>

    <div class="rb-card">
      <div class="rb-card-head"><h4>Skills</h4></div>
      <div id="skills" class="rb-tags"></div>
      <input id="skill-in" placeholder="Add skill + Enter" style="margin-top:8px;width:100%">
    </div>

    <div class="rb-card">
      <div class="rb-card-head"><h4>Projects</h4><button class="btn btn-ghost rb-add" data-add="projects">+ Add</button></div>
      <div id="proj-list"></div>
    </div>`;

  // text inputs
  $$("[data-k]").forEach((el) => el.addEventListener("input", (e) => { RS[e.target.dataset.k] = e.target.value; save(); renderPreview(); }));

  // add buttons
  $$("[data-add]").forEach((b) => b.addEventListener("click", () => {
    const k = b.dataset.add;
    const blank = k === "experience" ? { company: "", role: "", dates: "", bullets: [""] }
      : k === "education" ? { school: "", degree: "", dates: "" }
      : { name: "", desc: "" };
    RS[k].push(blank); save(); buildEditor(root); renderPreview();
  }));

  renderExp();
  renderEdu();
  renderSkills();
  renderProj();

  $("#skill-in").addEventListener("keydown", (e) => {
    if (e.key === "Enter" && e.target.value.trim()) { RS.skills.push(e.target.value.trim()); e.target.value = ""; save(); renderSkills(); renderPreview(); }
  });
}

function renderExp() {
  const box = $("#exp-list"); if (!box) return;
  box.innerHTML = "";
  RS.experience.forEach((x, i) => {
    const d = document.createElement("div"); d.className = "rb-item";
    d.innerHTML = `<div class="rb-item-head"><b>Experience #${i + 1}</b><button class="rb-x" data-i="${i}">Close</button></div>
      <input placeholder="Company" value="${esc(x.company)}" data-i="${i}" data-f="company">
      <input placeholder="Role" value="${esc(x.role)}" data-i="${i}" data-f="role">
      <input placeholder="Dates" value="${esc(x.dates)}" data-i="${i}" data-f="dates">
      <textarea placeholder="Bullets (one per line)" data-i="${i}" data-f="bullets">${esc((x.bullets || []).join("\n"))}</textarea>`;
    d.querySelectorAll("input,textarea").forEach((el) => el.addEventListener("input", (e) => {
      const idx = +e.target.dataset.i, f = e.target.dataset.f;
      RS.experience[idx][f] = f === "bullets" ? e.target.value.split("\n") : e.target.value;
      save(); renderPreview();
    }));
    d.querySelector(".rb-x").onclick = () => { RS.experience.splice(+d.querySelector(".rb-x").dataset.i, 1); save(); buildEditor($("#editor")); renderPreview(); };
    box.appendChild(d);
  });
}
function renderEdu() {
  const box = $("#edu-list"); if (!box) return; box.innerHTML = "";
  RS.education.forEach((x, i) => {
    const d = document.createElement("div"); d.className = "rb-item";
    d.innerHTML = `<div class="rb-item-head"><b>Education #${i + 1}</b><button class="rb-x" data-i="${i}">Close</button></div>
      <input placeholder="School" value="${esc(x.school)}" data-i="${i}" data-f="school">
      <input placeholder="Degree" value="${esc(x.degree)}" data-i="${i}" data-f="degree">
      <input placeholder="Dates" value="${esc(x.dates)}" data-i="${i}" data-f="dates">`;
    d.querySelectorAll("input").forEach((el) => el.addEventListener("input", (e) => { RS.education[+e.target.dataset.i][e.target.dataset.f] = e.target.value; save(); renderPreview(); }));
    d.querySelector(".rb-x").onclick = () => { RS.education.splice(i, 1); save(); buildEditor($("#editor")); renderPreview(); };
    box.appendChild(d);
  });
}
function renderSkills() {
  const box = $("#skills"); if (!box) return; box.innerHTML = "";
  RS.skills.forEach((s, i) => { const t = document.createElement("span"); t.className = "rb-tag"; t.innerHTML = `${esc(s)} <button data-i="${i}">Close</button>`; t.querySelector("button").onclick = () => { RS.skills.splice(i, 1); save(); renderSkills(); renderPreview(); }; box.appendChild(t); });
}
function renderProj() {
  const box = $("#proj-list"); if (!box) return; box.innerHTML = "";
  RS.projects.forEach((x, i) => {
    const d = document.createElement("div"); d.className = "rb-item";
    d.innerHTML = `<div class="rb-item-head"><b>Project #${i + 1}</b><button class="rb-x" data-i="${i}">Close</button></div>
      <input placeholder="Name" value="${esc(x.name)}" data-i="${i}" data-f="name">
      <input placeholder="Description" value="${esc(x.desc)}" data-i="${i}" data-f="desc">`;
    d.querySelectorAll("input").forEach((el) => el.addEventListener("input", (e) => { RS.projects[+e.target.dataset.i][e.target.dataset.f] = e.target.value; save(); renderPreview(); }));
    d.querySelector(".rb-x").onclick = () => { RS.projects.splice(i, 1); save(); buildEditor($("#editor")); renderPreview(); };
    box.appendChild(d);
  });
}

function previewHTML() {
  const t = RS.template;
  const sec = (title, items) => items && items.length ? `<section><h3>${title}</h3>${items}</section>` : "";
  const exp = RS.experience.filter((x) => x.company || x.role).map((x) => `<div class="rb-pe"><div class="rb-pe-h"><b>${esc(x.role || "Role")}</b><span>${esc(x.dates)}</span></div><div class="rb-pe-s">${esc(x.company)}</div><ul>${((x.bullets||[]).filter(Boolean)).map((b)=>`<li>${esc(b)}</li>`).join("")}</ul></div>`).join("");
  const edu = RS.education.filter((x) => x.school).map((x) => `<div class="rb-pe"><div class="rb-pe-h"><b>${esc(x.degree || "Degree")}</b><span>${esc(x.dates)}</span></div><div class="rb-pe-s">${esc(x.school)}</div></div>`).join("");
  const proj = RS.projects.filter((x) => x.name).map((x) => `<div class="rb-pe"><div class="rb-pe-h"><b>${esc(x.name)}</b></div><div class="rb-pe-s">${esc(x.desc)}</div></div>`).join("");
  const skills = RS.skills.length ? `<section><h3>Skills</h3><div class="rb-skills">${RS.skills.map((s)=>`<span>${esc(s)}</span>`).join("")}</div></section>` : "";
  const empty = !RS.name && !RS.summary && !exp && !edu && !proj && !RS.skills.length;
  return `<div class="rb-doc tpl-${t}">
    <header><h1>${esc(RS.name || "Your Name")}</h1><div class="rb-sub">${esc(RS.title)}</div>
      <div class="rb-contact">${[RS.email, RS.phone, RS.location].filter(Boolean).map(esc).join(" · ")}</div></header>
    ${empty ? '<p class="rb-empty">Start typing on the left — your resume updates live.</p>' : ""}
    ${RS.summary ? `<section><h3>Profile</h3><p>${esc(RS.summary)}</p></section>` : ""}
    ${sec("Experience", exp)}
    ${sec("Education", edu)}
    ${skills}
    ${sec("Projects", proj)}
  </div>`;
}
function renderPreview() { const p = $("#preview"); if (p) p.innerHTML = previewHTML(); }

function download(name, content, type) {
  const blob = new Blob([content], { type }); const a = document.createElement("a");
  a.href = URL.createObjectURL(blob); a.download = name; a.click(); URL.revokeObjectURL(a.href); toast("Downloaded " + name);
}

document.addEventListener("DOMContentLoaded", () => { render(); });
