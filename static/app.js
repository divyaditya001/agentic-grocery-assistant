/* FreshLedger frontend. Talks to the same FastAPI endpoints the Streamlit app used. */
(function () {
"use strict";

const CURRENCY = "$";          // your database prices are in dollars
const LOW_STOCK = 10;
const CHAT_TIMEOUT_MS = 90000;

// ---------- storage ----------
const store = {
  get(key, fallback) {
    try { const v = localStorage.getItem(key); return v === null ? fallback : JSON.parse(v); }
    catch { return fallback; }
  },
  set(key, value) { try { localStorage.setItem(key, JSON.stringify(value)); } catch {} },
};
const uuid = () =>
  (crypto.randomUUID ? crypto.randomUUID() :
    "10000000-1000-4000-8000-100000000000".replace(/[018]/g, (c) =>
      (+c ^ (crypto.getRandomValues(new Uint8Array(1))[0] & (15 >> (+c / 4)))).toString(16)));

// ---------- users (stored in the database; the browser only remembers who is selected) ----------
let users = [];
let userId = store.get("fl_current_user", "default_user");

async function loadUsers() {
  users = (await api("/users")).users;
  if (!users.some((u) => u.id === userId)) userId = "default_user";
  store.set("fl_current_user", userId);
}

const key = (name) => `fl:${userId}:${name}`;   // everything below is scoped per user
// On a new browser, reopen this user's latest saved conversation.
async function restoreSession() {
  if (store.get(key("session"), null)) return;
  try {
    const [latest] = await getSessions();
    if (latest) store.set(key("session"), latest.id);
  } catch (e) { console.error(e); }
}
function sessionId() {
  let id = store.get(key("session"), null);
  if (!id) { id = uuid(); store.set(key("session"), id); }
  return id;
}

// ---------- helpers ----------
const $ = (id) => document.getElementById(id);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) =>
  ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const money = (v) => CURRENCY + (Number(v) || 0).toLocaleString("en-IN", { maximumFractionDigits: 2 });
const statusOf = (o) => String(o.status || "confirmed").toLowerCase().replace("canceled", "cancelled");
const cap = (s) => s.charAt(0).toUpperCase() + s.slice(1);
const badge = (status) => {
  const cls = { pending: "bg-amber-container text-on-amber-container",
    cancelled: "bg-light-error-container text-light-on-error-container",
    scheduled: "bg-light-secondary-container text-light-on-secondary-container",
  }[status] || "bg-success-container text-on-success-container";
  return `<span class="px-2 py-0.5 rounded-full text-label-sm ${cls}">${esc(cap(status))}</span>`;
};
// Timestamps without a zone are treated as UTC (the usual database default).
function parseDate(v) {
  if (!v) return null;
  let s = String(v).replace(" ", "T");
  if (/T/.test(s) && !/(Z|[+-]\d\d:?\d\d)$/.test(s)) s += "Z";
  const d = new Date(s);
  return isNaN(d) ? null : d;
}
const when = (v) => {
  const d = parseDate(v);
  return d ? d.toLocaleString("en-IN", { day: "numeric", month: "short", hour: "numeric", minute: "2-digit" }) : "—";
};
const empty = (text) => `<p class="text-body-sm text-light-on-surface-variant py-4">${esc(text)}</p>`;

function showError(message) {
  const box = $("page-alert");
  box.textContent = message;
  box.hidden = false;
}

// ---------- API ----------
async function api(path, options) {
  const res = await fetch(path, options);
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    const detail = Array.isArray(body.detail)
      ? body.detail.map((d) => `${(d.loc || []).join(".")}: ${d.msg}`).join("; ")
      : body.detail;
    throw new Error(detail || `${path} failed (${res.status})`);
  }
  return res.json();
}
const getProducts = async () => (await api("/products")).products || [];
const getSessions = async () => (await api(`/sessions/${encodeURIComponent(userId)}`)).sessions || [];
const getMessages = async (sid) =>
  (await api(`/sessions/${encodeURIComponent(sid)}/messages?user_id=${encodeURIComponent(userId)}`)).messages || [];

// Returns only this user's orders. If the backend does not send user_id on orders,
// they cannot be separated, so we say so instead of pretending.
async function getOrders() {
  const all = (await api(`/orders?user_id=${encodeURIComponent(userId)}`)).orders || [];
  const scoped = all.every((o) => o.user_id !== undefined && o.user_id !== null);
  $("shared-orders-note").hidden = scoped || all.length === 0;
  const mine = scoped ? all.filter((o) => String(o.user_id) === userId) : all;
  return mine.sort((a, b) =>
    (parseDate(b.created_at) - parseDate(a.created_at)) || (Number(b.id) - Number(a.id)));
}

// ---------- header: user switcher, search, quick filters ----------
function initHeader() {
  const select = $("user-select");
  select.innerHTML = users.map((u) => `<option value="${esc(u.id)}">${esc(u.name)}</option>`).join("");
  select.value = userId;
  select.addEventListener("change", () => { store.set("fl_current_user", select.value); location.reload(); });

  $("add-user").addEventListener("click", async () => {
    const name = (prompt("Name for the new user") || "").trim();
    if (!name) return;
    try {
      const user = await api("/users", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name }),
      });
      store.set("fl_current_user", user.id);
      location.reload();
    } catch (e) { alert(e.message); }
  });

  if (document.body.dataset.page !== "catalog") {
    $("global-search").addEventListener("keydown", (e) => {
      if (e.key === "Enter" && e.target.value.trim())
        location.href = `/catalog?q=${encodeURIComponent(e.target.value.trim())}`;
    });
    document.querySelectorAll("[data-quick]").forEach((b) =>
      b.addEventListener("click", () => { location.href = `/catalog?filter=${b.dataset.quick}`; }));
  }
}

// ---------- cart (per user, stored in the browser) ----------
const getCart = () => store.get(key("cart"), []);
function addToCart(product) {
  const cart = getCart();
  const line = cart.find((c) => c.name === product.name);
  if (line) line.qty = Math.min(line.qty + 1, Number(product.stock) || line.qty + 1);
  else cart.push({ id: product.id, name: product.name, price: Number(product.price) || 0, qty: 1 });
  store.set(key("cart"), cart);
}

// ---------- page: chat ----------
function initChat() {
  const feed = $("chat-thread"), form = $("chat-form"), input = $("chat-input");
  const select = $("user-select");
  let busy = false, loading = true;

  function setBusy(value) {
    busy = value;
    // block double sends (duplicate orders) and switching mid-request
    [form.querySelector("button"), $("new-chat"), $("session-select"), $("place-order-cta"), select, $("add-user")]
      .forEach((el) => { el.disabled = value; el.classList.toggle("opacity-50", value); });
  }

  function bubble(role, text) {
    $("chat-empty")?.remove();
    const div = document.createElement("div");
    if (role === "user") {
      div.className = "self-end max-w-[80%] rounded-lg bg-light-primary text-light-on-primary px-4 py-2 text-body-md whitespace-pre-wrap";
      div.textContent = text;
    } else {
      div.className = "md self-start max-w-[90%] rounded-lg bg-light-surface-container-low border border-light-outline-variant px-4 py-3 text-body-md overflow-x-auto";
      // Agent replies are Markdown; sanitise before inserting.
      if (window.marked && window.DOMPurify) div.innerHTML = DOMPurify.sanitize(marked.parse(String(text)));
      else { div.textContent = text; div.classList.add("whitespace-pre-wrap"); }
    }
    feed.appendChild(div);
    feed.scrollTop = feed.scrollHeight;
    return div;
  }

  const clearFeed = () => {
    feed.innerHTML = `<p id="chat-empty" class="m-auto text-body-md text-light-on-surface-variant text-center">Ask about products, prices or stock, or place an order.</p>`;
  };

  async function loadHistory() {
    loading = true;
    clearFeed();
    const sid = sessionId();
    try {
      const messages = await getMessages(sid);
      if (sid === sessionId() && messages.length) messages.forEach((m) => bubble(m.role, m.content));
    } catch { /* a brand-new session has no history yet */ }
    loading = false;
  }

  async function loadSessions() {
    const sel = $("session-select"), current = sessionId();
    let sessions = [];
    try { sessions = await getSessions(); } catch (e) { console.error(e); }
    if (!sessions.some((s) => s.id === current)) sessions.unshift({ id: current, title: "New chat" });
    sel.innerHTML = sessions.map((s) =>
      `<option value="${esc(s.id)}">${esc(s.title || String(s.id).slice(0, 8))}</option>`).join("");
    sel.value = current;
  }

  async function loadRecent() {
    try {
      const orders = (await getOrders()).slice(0, 5);
      $("recent-orders-list").innerHTML = orders.length ? orders.map((o) => `
        <li class="p-3 rounded-md bg-light-surface-container-low border border-light-outline-variant flex items-center justify-between gap-2">
          <div><div class="flex items-center gap-2"><span class="font-mono text-mono-sm">#ORD-${esc(o.id)}</span>${badge(statusOf(o))}</div>
            <p class="text-body-sm text-light-on-surface-variant">${esc(o.product_name || "Item")} × ${esc(o.quantity ?? 1)} · ${esc(when(o.created_at))}</p></div>
          <span class="text-title-md tabular-nums">${money(o.total_price)}</span>
        </li>`).join("") : `<li>${empty("No orders yet.")}</li>`;
    } catch (e) {
      $("recent-orders-list").innerHTML = `<li>${empty("Could not load orders: " + e.message)}</li>`;
    }
  }

  function renderCart() {
    const cart = getCart();
    $("cart-count-badge").textContent = `${cart.reduce((n, c) => n + c.qty, 0)} items`;
    $("live-order-total").textContent = money(cart.reduce((n, c) => n + c.qty * c.price, 0));
    $("live-order-items").innerHTML = cart.length ? cart.map((c, i) => `
      <li class="py-2 flex items-center justify-between gap-2">
        <div><p class="text-title-md">${esc(c.name)}</p>
          <p class="text-body-sm text-light-on-surface-variant tabular-nums">Qty: ${c.qty} · ${money(c.price)}</p></div>
        <button type="button" data-remove="${i}" class="text-label-md text-light-error">Remove</button>
      </li>`).join("") : `<li>${empty("Nothing added yet. Use Add to Order in the Catalog.")}</li>`;
    $("place-order-cta").hidden = !cart.length;
  }

  async function send(text) {
    const message = String(text || "").trim();
    if (!message || busy || loading) return false;
    setBusy(true);
    const sid = sessionId();
    bubble("user", message);
    input.value = "";
    const thinking = bubble("assistant", "Checking catalog and processing…");
    const abort = new AbortController();
    const timer = setTimeout(() => abort.abort(), CHAT_TIMEOUT_MS);
    let ok = false;
    try {
      const data = await api("/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ user_id: userId, session_id: sid, message }),
        signal: abort.signal,
      });
      thinking.remove();
      bubble("assistant", data.reply);
      ok = true;
    } catch (e) {
      thinking.remove();
      bubble("assistant", e.name === "AbortError"
        ? "The agent took too long. Check Orders before retrying, in case the order went through."
        : `Error: ${e.message}`);
    } finally {
      clearTimeout(timer);
      setBusy(false);
      loadRecent();
      loadSessions();
    }
    return ok;
  }

  form.addEventListener("submit", (e) => { e.preventDefault(); send(input.value); });
  document.querySelectorAll(".quick-prompt").forEach((b) =>
    b.addEventListener("click", () => send(b.textContent)));
  $("new-chat").addEventListener("click", () => {
    store.set(key("session"), uuid()); clearFeed(); loadSessions(); input.focus();
  });
  $("session-select").addEventListener("change", (e) => {
    store.set(key("session"), e.target.value); loadHistory();
  });
  $("live-order-items").addEventListener("click", (e) => {
    const i = e.target.dataset.remove;
    if (i === undefined) return;
    const cart = getCart(); cart.splice(Number(i), 1); store.set(key("cart"), cart); renderCart();
  });
  $("place-order-cta").addEventListener("click", async () => {
    const cart = getCart();
    if (!cart.length || busy || loading) return;
    let before;
    try { before = new Set((await getOrders()).map((o) => o.id)); }
    catch (e) { return showError("Could not check existing orders: " + e.message); }
    const ok = await send("Place these orders: " + cart.map((c) => `${c.qty} x ${c.name} (product ID ${c.id})`).join("; "));
    if (!ok) return;
    // Remove only the lines that really became orders; the agent may refuse or ask a question.
    try {
      const placed = (await getOrders()).filter((o) => !before.has(o.id))
        .map((o) => String(o.product_name).toLowerCase());
      store.set(key("cart"), getCart().filter((c) => !placed.includes(c.name.toLowerCase())));
      renderCart();
    } catch (e) { console.error(e); }
  });

  const pending = store.get(key("pending"), null);
  if (pending) { store.set(key("pending"), null); input.value = pending; input.focus(); }
  renderCart();
  loadHistory();
  loadSessions();
  loadRecent();
}

// ---------- page: catalog ----------
async function initCatalog() {
  const grid = $("catalog-grid"), search = $("global-search");
  const slider = $("price-slider"), rating = $("rating-filter");
  const inStock = $("stock-filter"), organic = $("organic-filter");
  let products = [], category = "All", low = false;

  const params = new URLSearchParams(location.search);
  search.value = params.get("q") || "";

  function render() {
    const q = search.value.trim().toLowerCase();
    const atMax = Number(slider.value) >= Number(slider.max);
    $("price-val").textContent = atMax ? "Any" : money(slider.value);
    const list = products.filter((p) =>
      (category === "All" || p.category === category) &&
      (atMax || Number(p.price) <= Number(slider.value)) &&
      (rating.value === "all" || Number(p.rating) >= Number(rating.value)) &&
      (!inStock.checked || Number(p.stock) > 0) &&
      (!organic.checked || !!p.is_organic) &&
      (!low || Number(p.stock) <= LOW_STOCK) &&
      (!q || `${p.name} ${p.category}`.toLowerCase().includes(q)));

    $("catalog-count").textContent = `Showing ${list.length} of ${products.length} products`;
    grid.innerHTML = list.length ? list.map((p) => {
      const stock = Number(p.stock) || 0;
      const tag = stock === 0 ? ["Out of Stock", "bg-light-error-container text-light-on-error-container"]
        : stock <= LOW_STOCK ? ["Low Stock", "bg-amber-container text-on-amber-container"]
        : ["In Stock", "bg-success-container text-on-success-container"];
      const off = stock === 0 ? "disabled" : "";
      return `
      <article class="rounded-md bg-light-surface-container-lowest border border-light-outline-variant p-4 flex flex-col gap-3 shadow-sm">
        <div class="flex justify-between"><span class="px-2 py-0.5 rounded-full text-label-sm ${tag[1]}">${tag[0]}</span>
          <span class="text-label-md text-warning tabular-nums">★ ${esc(p.rating ?? "—")}</span></div>
        <div><p class="text-label-sm text-light-on-surface-variant">${esc(p.category)}${p.is_organic ? " · Organic" : ""}</p>
          <h2 class="font-headline text-title-lg">${esc(p.name)}</h2></div>
        <div class="flex justify-between items-end mt-auto"><span class="font-headline text-headline-md tabular-nums">${money(p.price)}</span>
          <span class="text-body-sm text-light-on-surface-variant tabular-nums">${stock} units left</span></div>
        <div class="flex gap-2">
          <button type="button" data-add="${esc(p.id)}" ${off} class="flex-1 rounded bg-light-primary text-light-on-primary py-2 text-label-lg disabled:opacity-40">Add to Order</button>
          <button type="button" data-ask="${esc(p.id)}" ${off} class="rounded border border-light-outline-variant text-light-primary px-3 text-label-lg disabled:opacity-40">Ask AI to Order</button>
        </div>
      </article>`;
    }).join("") : `<div class="col-span-full text-center py-10">${empty("No products match these filters.")}</div>`;
  }

  grid.addEventListener("click", (e) => {
    const btn = e.target.closest("button");
    if (!btn) return;
    const p = products.find((x) => String(x.id) === (btn.dataset.add || btn.dataset.ask));
    if (!p) return;
    if (btn.dataset.add) { addToCart(p); btn.textContent = "Added"; setTimeout(render, 900); }
    else { store.set(key("pending"), `Place an order for 1 x ${p.name}`); location.href = "/"; }
  });
  $("category-chips").addEventListener("click", (e) => {
    const btn = e.target.closest("button");
    if (!btn) return;
    category = btn.dataset.cat;
    paintChips();
    render();
  });
  function paintChips() {
    document.querySelectorAll("#category-chips button").forEach((b) => {
      const on = b.dataset.cat === category;
      b.className = "px-2 py-1 rounded-full text-label-md " +
        (on ? "bg-light-primary text-light-on-primary" : "bg-light-surface-container-low text-light-on-surface-variant");
    });
  }
  function quick(name) {
    if (name === "all") { category = "All"; search.value = ""; slider.value = slider.max; rating.value = "all"; inStock.checked = organic.checked = low = false; }
    if (name === "organic") organic.checked = !organic.checked;
    if (name === "under5") slider.value = 5;
    if (name === "lowstock") low = !low;
    document.querySelector('[data-quick="lowstock"]').classList.toggle("ring-2", low);
    paintChips();
  }
  document.querySelectorAll("[data-quick]").forEach((b) =>
    b.addEventListener("click", () => { quick(b.dataset.quick); render(); }));
  [search, slider, rating, inStock, organic].forEach((el) => el.addEventListener("input", render));

  try {
    products = await getProducts();
  } catch (e) { return showError("Could not load the catalog: " + e.message); }
  // Categories and price range come from your data, not a hard-coded list.
  $("category-chips").innerHTML = ["All", ...[...new Set(products.map((p) => p.category))].sort()]
    .map((c) => `<button type="button" data-cat="${esc(c)}">${esc(c)}</button>`).join("");
  slider.max = Math.max(5, Math.ceil(Math.max(0, ...products.map((p) => Number(p.price) || 0))));
  slider.value = slider.max;
  if (params.get("filter")) quick(params.get("filter"));
  paintChips();
  render();
}

// ---------- page: orders ----------
async function initOrders() {
  let orders = [], active = "all";
  const tabs = [...document.querySelectorAll(".status-tab")];
  function render() {
    tabs.forEach((t) => {
      const s = t.dataset.status, on = s === active;
      const n = s === "all" ? orders.length : orders.filter((o) => statusOf(o) === s).length;
      t.textContent = `${s === "all" ? "All Orders" : cap(s)} (${n})`;
      t.setAttribute("aria-selected", on);
      t.className = "status-tab px-3 py-1 rounded-full text-label-md " +
        (on ? "bg-light-primary text-light-on-primary" : "bg-light-surface-container-low text-light-on-surface-variant");
    });
    const q = $("global-search-local").value.trim().toLowerCase();
    const list = orders.filter((o) => (active === "all" || statusOf(o) === active) &&
      (!q || `ord-${o.id} ${o.product_name}`.toLowerCase().includes(q)));
    $("orders-table-wrap").hidden = !list.length;
    $("orders-empty-state").hidden = !!list.length;
    $("orders-tbody").innerHTML = list.map((o) => `
      <tr class="border-t border-light-outline-variant">
        <td class="px-4 py-3 font-mono text-mono-sm">#ORD-${esc(o.id)}</td>
        <td class="px-4 py-3">${esc(o.product_name)}</td>
        <td class="px-4 py-3 tabular-nums">${esc(o.quantity)}</td>
        <td class="px-4 py-3 tabular-nums">${money(o.total_price)}</td>
        <td class="px-4 py-3">${badge(statusOf(o))}</td>
        <td class="px-4 py-3 text-body-sm text-light-on-surface-variant tabular-nums">${esc(when(o.created_at))}</td>
      </tr>`).join("");
  }
  tabs.forEach((t) => t.addEventListener("click", () => { active = t.dataset.status; render(); }));
  $("global-search-local").addEventListener("input", render);
  try { orders = await getOrders(); }
  catch (e) { return showError("Could not load orders: " + e.message); }
  render();
}

// ---------- page: overview ----------
async function initOverview() {
  let products, orders;
  try { [products, orders] = await Promise.all([getProducts(), getOrders()]); }
  catch (e) { return showError("Could not load the dashboard: " + e.message); }

  const live = orders.filter((o) => statusOf(o) !== "cancelled");
  const sum = (list, f) => list.reduce((n, x) => n + (Number(f(x)) || 0), 0);
  const kpis = {
    "kpi-total-products": products.length,
    "kpi-stock-units": sum(products, (p) => p.stock),
    "kpi-avg-rating": products.length ? (sum(products, (p) => p.rating) / products.length).toFixed(2) : "—",
    "kpi-organic": products.filter((p) => p.is_organic).length,
    "kpi-active-orders": live.filter((o) => statusOf(o) !== "delivered").length,
    "kpi-low-stock": products.filter((p) => Number(p.stock) <= LOW_STOCK).length,
    "kpi-units-ordered": sum(live, (o) => o.quantity),
    "kpi-total-value": money(sum(live, (o) => o.total_price)),
  };
  Object.entries(kpis).forEach(([id, v]) => { $(id).textContent = v; });

  const bars = (rows) => {
    const max = Math.max(1, ...rows.map((r) => r[1]));
    return rows.map(([label, value]) => `
      <div><div class="flex justify-between text-body-sm"><span>${esc(label)}</span><span class="tabular-nums">${value}</span></div>
      <div class="h-2 rounded-full bg-light-surface-container-low"><div class="h-2 rounded-full bg-emerald-brand" style="width:${(value / max) * 100}%"></div></div></div>`).join("") || empty("No data yet.");
  };
  const byCategory = {};
  products.forEach((p) => { byCategory[p.category] = (byCategory[p.category] || 0) + (Number(p.stock) || 0); });
  $("category-bars").innerHTML = bars(Object.entries(byCategory));

  const days = [...Array(7)].map((_, i) => { const d = new Date(); d.setDate(d.getDate() - (6 - i)); return d; });
  $("activity-bars").innerHTML = bars(days.map((d) => [
    d.toLocaleDateString("en-IN", { weekday: "short", day: "numeric", month: "short" }),
    live.filter((o) => parseDate(o.created_at)?.toDateString() === d.toDateString()).length,
  ]));
}

document.addEventListener("DOMContentLoaded", async () => {
  try { await loadUsers(); }
  catch (e) { return showError("Could not load users: " + e.message); }
  await restoreSession();
  initHeader();
  // Each page names itself on <body>, so routing no longer depends on the URL.
  ({ chat: initChat, catalog: initCatalog, orders: initOrders, overview: initOverview })[document.body.dataset.page]?.();
});
})();
