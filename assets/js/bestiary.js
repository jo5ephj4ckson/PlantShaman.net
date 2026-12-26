import { ASSET, loadJSON, esc, el, emblem, imgDims, initChrome, tierLabel, trapTab, showLoadError } from "./common.js";

const state = { monsters: [], query: "", tier: "all", sort: "level", aggro: false, opener: null };

const grid = document.querySelector("#bestiary-grid");
const countEl = document.querySelector("#bestiary-count");
const modal = document.querySelector("#beast-modal");
const modalBody = document.querySelector("#beast-modal-body");

function odds(chance) {
  if (!chance) return "-";
  return chance === 1 ? "always" : `1 in ${chance}`;
}

function cleanRegion(m) {
  const r = (m.regions || []).find((x) => !/^admin/i.test(x));
  return r || "Not in the wild";
}

function card(m) {
  const art = m.art
    ? `<img src="${ASSET}${m.art}" alt="${esc(m.name)}"${imgDims(m.artW, m.artH)} loading="lazy">`
    : emblem(m.name);
  const badge = m.aggressive
    ? `<span class="badge agg">Aggressive</span>`
    : `<span class="badge">Passive</span>`;
  return `<button class="beast" type="button" data-slug="${m.slug}">
    ${badge}
    <div class="portrait">${art}</div>
    <div class="meta">
      <h3>${esc(m.name)}</h3>
      <div class="line">
        <span>Lv ${m.level ?? "-"}</span>
        <span>${m.hp} HP</span>
        <span>${m.exp} XP</span>
      </div>
      <div class="line"><span>${esc(cleanRegion(m))}</span></div>
    </div>
  </button>`;
}

function render() {
  const q = state.query.trim().toLowerCase();
  let list = state.monsters.filter((m) => {
    if (state.aggro && !m.aggressive) return false;
    if (state.tier !== "all" && String(m.tier ?? "none") !== state.tier) return false;
    if (!q) return true;
    return [m.name, ...(m.regions || []), ...(m.drops || []).map((d) => d.item)]
      .join(" ").toLowerCase().includes(q);
  });

  list.sort((a, b) => {
    if (state.sort === "name") return a.name.localeCompare(b.name);
    if (state.sort === "hp") return b.hp - a.hp;
    if (state.sort === "exp") return b.exp - a.exp;
    const la = a.level ?? 999, lb = b.level ?? 999;
    return la - lb || a.name.localeCompare(b.name);
  });

  grid.innerHTML = list.length ? list.map(card).join("") : `<p class="empty">No creature matches that.</p>`;
  countEl.textContent = `${list.length} of ${state.monsters.length} creatures`;
}

function openModal(slug) {
  const m = state.monsters.find((x) => x.slug === slug);
  if (!m) return;
  state.opener = document.activeElement;
  const art = m.art
    ? `<img src="${ASSET}${m.art}" alt="${esc(m.name)}"${imgDims(m.artW, m.artH)}>`
    : emblem(m.name);

  const drops = m.drops.length
    ? m.drops.map((d) => `<div class="drop-row"><span>${esc(d.item)}</span><span class="odds">${odds(d.chance)}</span></div>`).join("")
    : `<div class="drop-row"><span>Nothing</span><span class="odds">-</span></div>`;

  const damage = Object.keys(m.damage || {}).length
    ? `<h4>Damage taken at each armour value</h4>
       <div class="tag-list">${Object.entries(m.damage).map(([armour, range]) =>
         `<span class="tag">armour ${armour}: ${esc(range)}</span>`).join("")}</div>`
    : "";

  const shown = m.regions.filter((r) => !/^admin/i.test(r));
  const regions = shown.length
    ? `<h4>Found in</h4><div class="tag-list">${shown.map((r) => `<span class="tag">${esc(r)}</span>`).join("")}</div>`
    : `<p class="small muted">Not found in the wild: these creatures appear only through quests, faction changes or the game's staff.</p>`;

  modalBody.innerHTML = `
    <div class="modal-grid">
      <div class="modal-art">${art}</div>
      <div class="modal-main">
        <p class="kicker">${esc(tierLabel(m))}</p>
        <h2>${esc(m.name)}</h2>
        <p class="small muted">${m.aggressive ? "Aggressive: attacks travellers who come too close." : "Passive: keeps to itself unless attacked."}</p>
        <div class="stat-grid">
          <div><span>Level</span><b>${m.level ?? "-"}</b></div>
          <div><span>Hit points</span><b>${m.hp}</b></div>
          <div><span>Attack</span><b>${m.attack}</b></div>
          <div><span>Defence</span><b>${m.defense}</b></div>
          <div><span>Experience</span><b>${m.exp}</b></div>
        </div>
        ${m.chat && m.chat.length ? `<blockquote class="quote">“${esc(m.chat[0])}”</blockquote>` : ""}
        ${damage}
        ${regions}
        <h4 style="margin-top:1.4rem">Drops</h4>
        ${drops}
      </div>
    </div>`;

  modal.classList.add("open");
  document.body.style.overflow = "hidden";
  modal.querySelector(".modal-close").focus();
}

function closeModal() {
  if (!modal.classList.contains("open")) return;
  modal.classList.remove("open");
  document.body.style.overflow = "";
  if (state.opener && typeof state.opener.focus === "function") state.opener.focus();
  state.opener = null;
}

function wire() {
  document.querySelector("#beast-search").addEventListener("input", (e) => {
    state.query = e.target.value;
    render();
  });
  document.querySelector("#beast-sort").addEventListener("change", (e) => {
    state.sort = e.target.value;
    render();
  });
  document.querySelectorAll("[data-tier]").forEach((chip) => {
    chip.addEventListener("click", () => {
      state.tier = chip.dataset.tier;
      document.querySelectorAll("[data-tier]").forEach((c) =>
        c.setAttribute("aria-pressed", String(c === chip)));
      render();
    });
  });
  document.querySelector("#beast-aggro").addEventListener("change", (e) => {
    state.aggro = e.target.checked;
    render();
  });
  grid.addEventListener("click", (e) => {
    const btn = e.target.closest(".beast");
    if (btn) openModal(btn.dataset.slug);
  });
  modal.addEventListener("click", (e) => {
    if (e.target === modal || e.target.closest(".modal-close")) closeModal();
  });
  document.addEventListener("keydown", (e) => {
    if (!modal.classList.contains("open")) return;
    if (e.key === "Escape") closeModal();
    else trapTab(modal, e);
  });
}

async function main() {
  initChrome();
  try {
    const data = await loadJSON("data/bestiary.json");
    state.monsters = data.monsters;
    wire();
    render();
  } catch (err) {
    console.error(err);
    showLoadError(grid, "the bestiary");
  }
}

main();
