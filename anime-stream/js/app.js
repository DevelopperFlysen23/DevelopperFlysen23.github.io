/* ===========================================================
   ANIME//STREAM  —  application logic (SPA, hash router)
   =========================================================== */

const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];

/* ---------- storage (My List + progress) ---------- */
const LS_LIST = "anime_stream_mylist";
const LS_PROG = "anime_stream_progress";
function loadJSON(k, d) {
  try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch { return d; }
}
function saveJSON(k, v) { localStorage.setItem(k, JSON.stringify(v)); }

let myList = new Set(loadJSON(LS_LIST, []));
let progress = loadJSON(LS_PROG, {}); // { id: { ep, pct } }

function toggleList(id) {
  if (myList.has(id)) { myList.delete(id); toast("Removed from <b>My List</b>"); }
  else { myList.add(id); toast("Added to <b>My List</b>"); }
  saveJSON(LS_LIST, [...myList]);
  updateListBadge();
  // refresh current view if needed
  render();
}
function updateListBadge() {
  const b = $("#list-badge");
  if (b) b.textContent = myList.size;
  const bb = $("#list-badge").parentElement;
  if (bb) bb.style.display = myList.size ? "grid" : "none";
}

/* ---------- helpers ---------- */
function statusBadge(s) {
  return `<span class="badge-status badge-${s}">${s}</span>`;
}
function card(a, rank) {
  const c = document.createElement("div");
  c.className = "card" + (myList.has(a.id) ? " fav" : "");
  c.innerHTML = `
    ${rank ? `<span class="rank">#${rank}</span>` : ""}
    ${statusBadge(a.status)}
    <img class="poster" src="${a.poster}" alt="${a.titleEn}" loading="lazy" />
    <div class="info">
      <h3>${a.titleEn}</h3>
      <div class="row"><span>${a.type} · ${a.year}</span><b>${a.rating ? a.rating.toFixed(1) : "—"} / 10</b></div>
    </div>
    <div class="heart ${myList.has(a.id) ? "on" : ""}" title="My List">${myList.has(a.id) ? "Saved" : "Save"}</div>
  `;
  c.querySelector(".heart").addEventListener("click", (e) => { e.stopPropagation(); toggleList(a.id); });
  c.addEventListener("click", () => go(`/anime/${a.id}`));
  return c;
}
function go(path) { location.hash = "#" + path; }

/* ---------- router ---------- */
function parseHash() {
  const h = location.hash.replace(/^#/, "") || "/home";
  const [path, query] = h.split("?");
  const parts = path.split("/").filter(Boolean);
  const q = {};
  if (query) query.split("&").forEach((p) => { const [k, v] = p.split("="); q[k] = decodeURIComponent(v || ""); });
  return { parts, q };
}

function render() {
  const { parts, q } = parseHash();
  const app = $("#app");
  setNav(parts[0] || "home");

  if (!parts.length || parts[0] === "home") return renderHome(app);
  if (parts[0] === "browse") return renderBrowse(app, q);
  if (parts[0] === "mylist") return renderMyList(app);
  if (parts[0] === "search") return renderSearch(app, q.q || "");
  if (parts[0] === "anime") return renderDetail(app, +parts[1]);
  if (parts[0] === "watch") return renderWatch(app, +parts[1], +parts[2] || 1);
  if (parts[0] === "random") { const a = ANIME[Math.floor(Math.random() * ANIME.length)]; return go(`/anime/${a.id}`); }
  app.innerHTML = `<div class="empty"><div class="big">404</div>Page not found.</div>`;
}

function setNav(name) {
  $$("#nav a").forEach((a) => a.classList.toggle("active", a.dataset.nav === name));
}

/* ---------- HOME ---------- */
function renderHome(app) {
  const feat = ANIME_BY_ID[FEATURED_ID];
  app.innerHTML = `
    <section class="hero">
      <div class="hero-bg" style="background-image:url('${feat.poster}')"></div>
      <div class="hero-content">
        <span class="tagline">Featured · ${feat.rating.toFixed(1)} · ${feat.studio}</span>
        <h1>${feat.titleEn}</h1>
        <div class="sub">${feat.synopsis}</div>
        <div class="chips">
          ${feat.genres.map((g) => `<span class="chip">${g}</span>`).join("")}
          <span class="chip rate">${feat.type} · ${feat.year}</span>
        </div>
        <div class="actions">
          <button class="btn btn-primary" id="watch-feat">Watch now</button>
          <button class="btn btn-ghost" id="info-feat">Details</button>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="section-head"><h2>Trending Now</h2><span class="meta">most buzzed this season</span></div>
      <div class="row-scroll" id="row-trending"></div>
    </section>

    <section class="section" id="cw-section" style="display:none">
      <div class="section-head"><h2>Continue Watching</h2><span class="meta">pick up where you left off</span></div>
      <div class="row-scroll" id="row-cw"></div>
    </section>

    <section class="section">
      <div class="section-head"><h2>Top Rated</h2><span class="meta">highest rated</span><a class="more" href="#/browse?sort=rating">view all  to </a></div>
      <div class="row-scroll" id="row-top"></div>
    </section>

    <section class="section">
      <div class="section-head"><h2>New &amp; Upcoming</h2><span class="meta">fresh drops</span></div>
      <div class="row-scroll" id="row-new"></div>
    </section>
  `;

  const trending = [...ANIME].sort((a, b) => b.rating - a.rating).slice(0, 10);
  $("#row-trending").append(...trending.map((a, i) => card(a, i + 1)));

  const top = [...ANIME].filter((a) => a.rating > 0).sort((a, b) => b.rating - a.rating).slice(0, 10);
  $("#row-top").append(...top.map((a, i) => card(a, i + 1)));

  const fresh = [...ANIME].sort((a, b) => b.year - a.year).slice(0, 10);
  $("#row-new").append(...fresh.map((a) => card(a)));

  // continue watching
  const cwIds = Object.keys(progress).map(Number).filter((id) => ANIME_BY_ID[id]);
  if (cwIds.length) {
    $("#cw-section").style.display = "";
    $("#row-cw").append(...cwIds.map((id) => card(ANIME_BY_ID[id])));
  }

  $("#watch-feat").addEventListener("click", () => go(`/watch/${feat.id}/1`));
  $("#info-feat").addEventListener("click", () => go(`/anime/${feat.id}`));
}

/* ---------- BROWSE ---------- */
function renderBrowse(app, q) {
  const activeGenre = q.genre || "";
  const sort = q.sort || "rating";
  app.innerHTML = `
    <section class="section" style="margin-top:10px">
      <div class="section-head"><h2>Browse Catalog</h2><span class="meta">${ANIME.length} titles</span></div>
      <div class="toolbar">
        <span class="label">Genre</span>
        <div class="genre-chips" id="genres"></div>
        <span class="spacer"></span>
        <span class="label">Sort</span>
        <select id="sort">
          <option value="rating">Top Rated</option>
          <option value="year">Newest</option>
          <option value="title">A–Z</option>
          <option value="episodes">Most Episodes</option>
        </select>
        <span class="count" id="count"></span>
      </div>
      <div class="grid" id="browse-grid"></div>
    </section>
  `;
  const gc = $("#genres");
  const all = document.createElement("button");
  all.className = "gchip" + (!activeGenre ? " active" : "");
  all.textContent = "All";
  all.addEventListener("click", () => go("/browse"));
  gc.appendChild(all);
  ALL_GENRES.forEach((g) => {
    const b = document.createElement("button");
    b.className = "gchip" + (activeGenre === g ? " active" : "");
    b.textContent = g;
    b.addEventListener("click", () => go(`/browse?genre=${encodeURIComponent(g)}`));
    gc.appendChild(b);
  });

  $("#sort").value = sort;
  $("#sort").addEventListener("change", (e) => {
    const base = activeGenre ? `/browse?genre=${encodeURIComponent(activeGenre)}&` : "/browse?";
    go(base + `sort=${e.target.value}`);
  });

  let list = [...ANIME];
  if (activeGenre) list = list.filter((a) => a.genres.includes(activeGenre));
  list = sortList(list, sort);
  $("#count").textContent = list.length + " results";
  $("#browse-grid").append(...list.map((a) => card(a)));
}

function sortList(list, sort) {
  const s = [...list];
  if (sort === "year") s.sort((a, b) => b.year - a.year);
  else if (sort === "title") s.sort((a, b) => a.titleEn.localeCompare(b.titleEn));
  else if (sort === "episodes") s.sort((a, b) => b.episodes - a.episodes);
  else s.sort((a, b) => (b.rating || 0) - (a.rating || 0));
  return s;
}

/* ---------- MY LIST ---------- */
function renderMyList(app) {
  const ids = [...myList].filter((id) => ANIME_BY_ID[id]);
  app.innerHTML = `
    <section class="section" style="margin-top:10px">
      <div class="section-head"><h2>My List</h2><span class="meta">${ids.length} saved ${ids.length === 1 ? "title" : "titles"}</span></div>
      ${ids.length ? `<div class="grid" id="grid"></div>` : `<div class="empty"><div class="big">Saved</div>Your list is empty. Tap the Save on any title to save it here.</div>`}
    </section>`;
  if (ids.length) $("#grid").append(...sortList(ids.map((id) => ANIME_BY_ID[id]), "rating").map((a) => card(a)));
}

/* ---------- SEARCH ---------- */
function renderSearch(app, q) {
  const term = q.trim().toLowerCase();
  let list = ANIME.filter((a) =>
    a.titleEn.toLowerCase().includes(term) ||
    a.titleJp.toLowerCase().includes(term) ||
    a.studio.toLowerCase().includes(term) ||
    a.genres.some((g) => g.toLowerCase().includes(term))
  );
  app.innerHTML = `
    <section class="section" style="margin-top:10px">
      <div class="section-head"><h2>Search results</h2><span class="meta">"${q}"</span></div>
      ${list.length ? `<div class="grid" id="grid"></div>` : `<div class="empty"><div class="big"></div>No titles match "<b>${q}</b>". Try another keyword.</div>`}
    </section>`;
  if (list.length) $("#grid").append(...sortList(list, "rating").map((a) => card(a)));
}

/* ---------- Detail ---------- */
function renderDetail(app, id) {
  const a = ANIME_BY_ID[id];
  if (!a) { app.innerHTML = `<div class="empty"><div class="big">404</div>Title not found.</div>`; return; }
  const eps = a.episodesList;
  const inList = myList.has(id);
  app.innerHTML = `
    <section class="section" style="margin-top:10px">
      <div class="detail-hero">
        <img class="poster" src="${a.poster}" alt="${a.titleEn}" />
        <div>
          <h1>${a.titleEn}</h1>
          <div class="jp">${a.titleJp} · ${a.studio}</div>
          <div class="chips">
            ${a.genres.map((g) => `<span class="chip">${g}</span>`).join("")}
            <span class="chip rate">${a.rating ? a.rating.toFixed(1) : "TBA"} / 10</span>
            <span class="chip">${statusBadge(a.status).replace('class="badge-status', 'class="badge-status" style="position:static"')}</span>
          </div>
          <p class="synopsis">${a.synopsis}</p>
          <div class="meta-grid">
            <div><span>Type:</span> ${a.type}</div>
            <div><span>Episodes:</span> ${a.episodes}</div>
            <div><span>Year:</span> ${a.year}</div>
            <div><span>Status:</span> ${a.status}</div>
            <div><span>Studio:</span> ${a.studio}</div>
          </div>
          <div class="actions">
            <button class="btn btn-primary" id="play">Watch Episode 1</button>
            <button class="btn btn-ghost" id="list">${inList ? "Saved In My List" : "Save Add to My List"}</button>
          </div>
        </div>
      </div>

      <div class="section" style="margin-top:34px">
        <div class="section-head"><h2>Episodes</h2><span class="meta">${eps.length} total</span></div>
        <div class="ep-list" id="ep-list"></div>
      </div>
    </section>`;

  const epList = $("#ep-list");
  eps.forEach((ep) => {
    const row = document.createElement("div");
    row.className = "ep";
    row.innerHTML = `
      <div class="num">${ep.num}</div>
      <div class="et"><h4>${ep.title}</h4><div class="d">Episode ${ep.num}</div></div>
      <div class="dur">${ep.duration} min</div>`;
    row.addEventListener("click", () => go(`/watch/${id}/${ep.num}`));
    epList.appendChild(row);
  });

  $("#play").addEventListener("click", () => go(`/watch/${id}/1`));
  $("#list").addEventListener("click", () => { toggleList(id); render(); });
}

/* ---------- WATCH ---------- */
function renderWatch(app, id, epNum) {
  const a = ANIME_BY_ID[id];
  if (!a) { app.innerHTML = `<div class="empty"><div class="big">404</div>Title not found.</div>`; return; }
  const ep = a.episodesList[Math.min(epNum, a.episodesList.length) - 1] || a.episodesList[0];
  const idx = a.episodesList.indexOf(ep);
  const prev = a.episodesList[idx - 1];
  const next = a.episodesList[idx + 1];

  app.innerHTML = `
    <section class="section" style="margin-top:10px">
      <div class="watch-wrap">
        <div>
          <div class="player">
            <img src="${a.poster}" alt="" />
            <button class="play" id="play-btn">Play</button>
            <div class="bar">
              <div class="track"><i id="pbar" style="width:${progress[id]?.pct || 0}%"></i></div>
              <div class="lab"><span id="cur">${a.titleEn} — EP ${ep.num}</span><span id="time">${progress[id]?.pct || 0}%</span></div>
            </div>
          </div>
          <div style="display:flex;gap:12px;flex-wrap:wrap;margin-top:16px;align-items:center">
            <button class="btn btn-ghost" id="prev">Prev</button>
            <button class="btn btn-primary" id="next">Next Episode </button>
            <button class="btn btn-ghost" id="list2">${myList.has(id) ? "Saved In My List" : "Save My List"}</button>
            <a class="btn btn-ghost" href="#/anime/${id}">Back to info</a>
          </div>
          <div style="margin-top:16px" class="chips">${a.genres.map((g) => `<span class="chip">${g}</span>`).join("")}</div>
          <p class="synopsis" style="color:var(--text-dim);margin-top:12px">${ep.title} — simulated streaming player. Progress is saved locally so you can resume later.</p>
        </div>
        <div class="watch-side">
          <h3>Episodes · ${a.episodesList.length}</h3>
          <div id="side-eps"></div>
        </div>
      </div>
    </section>`;

  const side = $("#side-eps");
  a.episodesList.forEach((e) => {
    const row = document.createElement("div");
    row.className = "ep";
    row.innerHTML = `<div class="num">${e.num}</div><div class="et"><h4>${e.title}</h4><div class="d">${e.duration} min</div></div>`;
    if (e.num === ep.num) row.style.borderColor = "var(--purple)";
    row.addEventListener("click", () => go(`/watch/${id}/${e.num}`));
    side.appendChild(row);
  });

  // simulated playback progress
  let pct = progress[id]?.pct || 0;
  const pbar = $("#pbar"), cur = $("#cur"), time = $("#time");
  let timer = null;
  const startPlay = () => {
    if (timer) return;
    $("#play-btn").textContent = "Pause";
    timer = setInterval(() => {
      pct = Math.min(100, pct + 2);
      pbar.style.width = pct + "%"; time.textContent = pct + "%";
      if (pct >= 100) { clearInterval(timer); timer = null; $("#play-btn").textContent = "Play"; markProgress(id, ep.num, 100); toast("Episode <b>" + ep.num + "</b> completed"); }
    }, 600);
  };
  $("#play-btn").addEventListener("click", () => {
    if (timer) { clearInterval(timer); timer = null; $("#play-btn").textContent = "Play"; markProgress(id, ep.num, pct); }
    else startPlay();
  });

  $("#next").addEventListener("click", () => { if (next) go(`/watch/${id}/${next.num}`); else toast("That's the last episode"); });
  $("#prev").addEventListener("click", () => { if (prev) go(`/watch/${id}/${prev.num}`); else toast("Already at first episode"); });
  $("#list2").addEventListener("click", () => { toggleList(id); render(); });
}
function markProgress(id, ep, pct) { progress[id] = { ep, pct }; saveJSON(LS_PROG, progress); }

/* ---------- toast ---------- */
let toastTimer;
function toast(msg) {
  const t = $("#toast");
  t.innerHTML =  msg;
  t.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => t.classList.remove("show"), 2600);
}

/* ---------- boot ---------- */
window.addEventListener("hashchange", render);
document.addEventListener("DOMContentLoaded", () => {
  updateListBadge();
  // topbar search
  const searchInput = $("#search-input");
  searchInput.addEventListener("input", (e) => {
    const v = e.target.value.trim();
    if (v) go("/search?q=" + encodeURIComponent(v));
    else if (parseHash().parts[0] === "search") go("/home");
  });
  $("#random-btn").addEventListener("click", () => go("/random"));
  if (!location.hash) location.hash = "#/home";
  render();
});
