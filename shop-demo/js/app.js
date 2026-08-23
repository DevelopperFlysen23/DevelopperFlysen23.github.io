/* shop-demo — application logic */
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = (s) => String(s ?? "").replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]));

let toastTimer;
function toast(m) { const t = $("#toast"); if (!t) return; t.innerHTML =  m; t.classList.add("show"); clearTimeout(toastTimer); toastTimer = setTimeout(() => t.classList.remove("show"), 2400); }

const LS = "shop_cart";
let cart = loadCart();
function loadCart() { try { return JSON.parse(localStorage.getItem(LS)) || {}; } catch { return {}; } }
function saveCart() { localStorage.setItem(LS, JSON.stringify(cart)); updateBadge(); }
function cartCount() { return Object.values(cart).reduce((a, b) => a + b, 0); }
function updateBadge() { const b = $("#cart-badge"); if (!b) return; b.textContent = cartCount(); b.parentElement.style.display = cartCount() ? "grid" : "none"; }

function render() {
  const app = $("#app");
  app.innerHTML = `
    <section class="hero">
      <div class="hero-bg" style="background:linear-gradient(120deg,var(--accent),var(--accent2))"></div>
      <div class="hero-content">
        <span class="tagline">Cart Shop//Demo</span>
        <h1>Tech that<br>just works.</h1>
        <div class="sub">A full storefront demo — browse, filter, add to cart and check out. No real payments; your cart lives in your browser.</div>
        <div class="actions"><button class="btn btn-primary" onclick="document.getElementById('grid').scrollIntoView({behavior:'smooth'})">Shop now</button></div>
      </div>
    </section>
    <section class="section">
      <div class="toolbar">
        <span class="label">Category</span>
        <div class="genre-chips" id="cats"></div>
        <span class="spacer"></span>
        <span class="label">Sort</span>
        <select id="sort">
          <option value="featured">Featured</option>
          <option value="price-asc">Price (low to high)</option>
          <option value="price-desc">Price (high to low)</option>
          <option value="rating">Top rated</option>
          <option value="name">Name A–Z</option>
        </select>
        <span class="count" id="count"></span>
      </div>
      <div class="grid" id="grid"></div>
    </section>`;
  const cats = $("#cats");
  ["All", ...SHOP_CATS].forEach((c) => { const b = document.createElement("button"); b.className = "gchip" + (c === "All" ? " active" : ""); b.textContent = c; b.onclick = () => { $$("#cats .gchip").forEach((x) => x.classList.remove("active")); b.classList.add("active"); draw(); }; cats.appendChild(b); });
  $("#sort").onchange = draw;
  draw();
}

let catFilter = "All";
function draw() {
  const q = ($("#search-input")?.value || "").trim().toLowerCase();
  const sort = $("#sort")?.value || "featured";
  let list = PRODUCTS.filter((p) => (catFilter === "All" || p.cat === catFilter) && (!q || p.name.toLowerCase().includes(q) || p.cat.toLowerCase().includes(q) || p.desc.toLowerCase().includes(q)));
  if (sort === "price-asc") list = [...list].sort((a, b) => a.price - b.price);
  else if (sort === "price-desc") list = [...list].sort((a, b) => b.price - a.price);
  else if (sort === "rating") list = [...list].sort((a, b) => b.rating - a.rating);
  else if (sort === "name") list = [...list].sort((a, b) => a.name.localeCompare(b.name));
  $("#count").textContent = list.length + " products";
  const grid = $("#grid");
  if (!list.length) { grid.innerHTML = `<div class="empty" style="grid-column:1/-1"><div class="big">Cart</div>No products match your filters.</div>`; return; }
  grid.innerHTML = "";
  list.forEach((p) => {
    const c = document.createElement("div"); c.className = "card";
    const sale = p.old && p.old > p.price;
    c.innerHTML = `
      ${p.badge ? `<span class="badge" style="color:${p.badge === "SALE" ? "var(--good)" : "var(--accent)"};border-color:${p.badge === "SALE" ? "var(--good)" : "var(--accent)"}">${p.badge}</span>` : ""}
      <img class="thumb" src="${p.img}" alt="${p.name}">
      <div class="info"><h3>${p.name}</h3>
        <div class="row"><span style="color:var(--text-dim)">${p.cat}</span><b>${p.rating.toFixed(1)} / 10</b></div>
        <div class="row"><span>${sale ? `<s style="color:var(--text-dim)">$${p.old}</s> <b style="color:var(--good)">$${p.price}</b>` : `<b>$${p.price}</b>`}</span></div>
      </div>`;
    c.onclick = () => openDetail(p.id);
    grid.appendChild(c);
  });
}

function openDetail(id) {
  const p = PRODUCTS.find((x) => x.id === id);
  const mb = $("#modal");
  const sale = p.old && p.old > p.price;
  mb.querySelector(".modal").innerHTML = `
    <div class="m-head"><h3>${p.name}</h3><button class="x" onclick="closeModal()">Close</button></div>
    <div class="m-body" style="display:grid;grid-template-columns:1fr 1fr;gap:18px">
      <img src="${p.img}" alt="" style="border-radius:12px;width:100%">
      <div>
        <div style="color:var(--text-dim);font-size:13px">${p.cat} · ${p.rating.toFixed(1)} / 10</div>
        <div style="font-size:24px;font-weight:800;margin:6px 0">${sale ? `<s style="color:var(--text-dim);font-size:18px">$${p.old}</s> ` : ""}$${p.price}</div>
        <p style="color:var(--text-dim);font-size:14px">${p.desc}</p>
        <div style="display:flex;align-items:center;gap:10px;margin:14px 0">
          <span style="font-size:13px;color:var(--text-dim)">Qty</span>
          <button class="btn btn-ghost" id="minus">−</button>
          <span id="qty" style="min-width:24px;text-align:center;font-weight:800">1</span>
          <button class="btn btn-ghost" id="plus">+</button>
        </div>
        <button class="btn btn-primary" id="add">Add to cart</button>
      </div>
    </div>`;
  let qty = 1;
  mb.querySelector("#minus").onclick = () => { qty = Math.max(1, qty - 1); mb.querySelector("#qty").textContent = qty; };
  mb.querySelector("#plus").onclick = () => { qty++; mb.querySelector("#qty").textContent = qty; };
  mb.querySelector("#add").onclick = () => { cart[p.id] = (cart[p.id] || 0) + qty; saveCart(); toast(p.name + " added"); closeModal(); openCart(); };
  mb.classList.add("show");
}
function closeModal() { $("#modal").classList.remove("show"); }

function openCart() {
  const mb = $("#cart-modal");
  const ids = Object.keys(cart);
  const items = ids.map((id) => ({ p: PRODUCTS.find((x) => x.id == id), q: cart[id] }));
  const subtotal = items.reduce((s, i) => s + i.p.price * i.q, 0);
  if (!items.length) {
    mb.querySelector(".modal").innerHTML = `<div class="m-head"><h3>Your Cart</h3><button class="x" onclick="closeCart()">Close</button></div><div class="m-body"><div class="empty"><div class="big">Cart</div>Your cart is empty. Add something you like!</div></div></div>`;
    mb.classList.add("show"); return;
  }
  mb.querySelector(".modal").innerHTML = `
    <div class="m-head"><h3>Your Cart (${cartCount()})</h3><button class="x" onclick="closeCart()">Close</button></div>
    <div class="m-body">
      ${items.map((i) => `<div class="cart-row"><img src="${i.p.img}" style="width:60px;border-radius:8px"><div style="flex:1"><b>${i.p.name}</b><div style="color:var(--text-dim);font-size:12px">$${i.p.price} each</div></div>
        <button class="btn btn-ghost" onclick="chg(${i.p.id},-1)">−</button><span style="min-width:20px;text-align:center">${i.q}</span><button class="btn btn-ghost" onclick="chg(${i.p.id},1)">+</button>
        <b>$${i.p.price * i.q}</b><button class="rb-x" onclick="rm(${i.p.id})">Close</button></div>`).join("")}
      <div style="display:flex;justify-content:space-between;margin-top:14px;font-size:18px"><b>Subtotal</b><b>$${subtotal}</b></div>
    </div>
    <div class="m-actions"><button class="btn btn-ghost" onclick="closeCart()">Keep shopping</button><button class="btn btn-primary" onclick="checkout()">Checkout</button></div>`;
  mb.classList.add("show");
}
function chg(id, d) { cart[id] = Math.max(1, (cart[id] || 0) + d); saveCart(); openCart(); }
function rm(id) { delete cart[id]; saveCart(); openCart(); }
function closeCart() { $("#cart-modal").classList.remove("show"); }

function checkout() {
  const mb = $("#cart-modal");
  const subtotal = Object.keys(cart).reduce((s, id) => s + PRODUCTS.find((x) => x.id == id).price * cart[id], 0);
  mb.querySelector(".modal").innerHTML = `
    <div class="m-head"><h3>Checkout</h3><button class="x" onclick="closeCart()">Close</button></div>
    <div class="m-body">
      <div style="display:grid;gap:10px;max-width:420px">
        <input id="cn" placeholder="Full name">
        <input id="ce" placeholder="Email">
        <input id="ca" placeholder="Shipping address">
      </div>
      <div style="display:flex;justify-content:space-between;margin-top:14px;font-size:17px"><b>Total</b><b>$${subtotal}</b></div>
      <p style="color:var(--text-dim);font-size:12px;margin-top:6px">Demo only — no real payment is processed.</p>
    </div>
    <div class="m-actions"><button class="btn btn-ghost" onclick="closeCart()">Cancel</button><button class="btn btn-primary" onclick="placeOrder()">Place order</button></div>`;
  mb.classList.add("show");
}
function placeOrder() {
  const name = $("#cn").value.trim();
  if (!name) { toast("Please enter your name"); return; }
  const order = { id: "ORD-" + Date.now().toString().slice(-6), items: { ...cart }, total: Object.keys(cart).reduce((s, id) => s + PRODUCTS.find((x) => x.id == id).price * cart[id], 0) };
  const orders = JSON.parse(localStorage.getItem("shop_orders") || "[]"); orders.push(order); localStorage.setItem("shop_orders", JSON.stringify(orders));
  cart = {}; saveCart();
  const mb = $("#cart-modal");
  mb.querySelector(".modal").innerHTML = `<div class="m-head"><h3>Order confirmed</h3><button class="x" onclick="closeCart()">Close</button></div><div class="m-body"><div class="empty"><div class="big"></div>Thanks ${esc(name)}! Your order <b>${order.id}</b> is confirmed.<br>Total paid: $${order.total}</div></div></div>`;
  toast("Order " + order.id + " placed");
}

function wireSearch() {
  const s = $("#search-input"); if (!s) return;
  s.addEventListener("input", () => { if ($("#grid")) draw(); });
}

document.addEventListener("DOMContentLoaded", () => { render(); wireSearch(); updateBadge(); });
window.openDetail = openDetail; window.closeModal = closeModal; window.openCart = openCart; window.closeCart = closeCart; window.chg = chg; window.rm = rm; window.checkout = checkout; window.placeOrder = placeOrder;
