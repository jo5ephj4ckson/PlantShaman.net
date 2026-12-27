import { ASSET, loadJSON, esc, emblem, imgDims, initChrome, watchReveals, jumpToHash, trapTab, showLoadError } from "./common.js";

const state = { npcs: [], query: "", role: "all", opener: null };

const npcGrid = document.querySelector("#npc-grid");
const npcCount = document.querySelector("#npc-count");
const modal = document.querySelector("#npc-modal");
const modalBody = document.querySelector("#npc-modal-body");

function npcCard(n) {
  const face = n.art
    ? `<img src="${ASSET}${n.art}" alt=""${imgDims(n.artW, n.artH)} loading="lazy">`
    : `<span class="mono">${esc(n.name[0])}</span>`;
  const where = n.places.length
    ? esc(n.places.join(" · "))
    : `<span class="muted">Location unlisted</span>`;
  return `<button class="npc" type="button" data-npc="${esc(n.slug)}">
    <div class="face">${face}</div>
    <div>
      <h4>${esc(n.name)}</h4>
      <div class="role">${esc(n.role || "townsperson")}</div>
      <div class="where">${where}</div>
    </div>
  </button>`;
}

function shopTable(title, rows) {
  if (!rows.length) return "";
  return `<h4>${title}</h4><div class="table-wrap" style="max-height:none"><table><tbody>${rows
    .map(([item, price]) => `<tr><td>${esc(item)}</td><td class="num">${esc(price)}</td></tr>`)
    .join("")}</tbody></table></div>`;
}

function openNPC(n) {
  state.opener = document.activeElement;
  const art = n.art
    ? `<img src="${ASSET}${n.art}" alt="${esc(n.name)}"${imgDims(n.artW, n.artH)}>`
    : emblem(n.name);
  const places = n.places.length
    ? `<div class="tag-list">${n.places.map((p) => `<span class="tag">${esc(p)}</span>`).join("")}</div>`
    : `<p class="small muted">The records do not say where ${esc(n.name)} can be found.</p>`;
  const talk = n.talk ? `<blockquote class="quote">“${esc(n.talk)}”</blockquote>` : "";
  const quest = n.quest
    ? `<div class="callout green" style="margin:1.2rem 0 0"><span class="mark">✦</span><p><strong>Open request:</strong> ${esc(n.quest)}</p></div>`
    : "";

  modalBody.innerHTML = `
    <div class="modal-grid">
      <div class="modal-art">${art}</div>
      <div class="modal-main">
        <p class="kicker" style="margin-bottom:.4rem">${esc(n.role || "Townsperson")}</p>
        <h2>${esc(n.name)}</h2>
        <h4 style="margin-top:1.2rem">Found at</h4>
        ${places}
        ${talk}
        ${quest}
        ${shopTable("Sells", n.sells || [])}
        ${shopTable("Buys", n.buys || [])}
      </div>
    </div>`;
  modal.classList.add("open");
  document.body.style.overflow = "hidden";
  modal.querySelector(".modal-close").focus();
}

function closeNPC() {
  if (!modal.classList.contains("open")) return;
  modal.classList.remove("open");
  document.body.style.overflow = "";
  if (state.opener && typeof state.opener.focus === "function") state.opener.focus();
  state.opener = null;
}

function renderNPCs() {
  const q = state.query.trim().toLowerCase();
  const list = state.npcs.filter((n) => {
    if (state.role !== "all" && !(n.role || "").toLowerCase().includes(state.role)) return false;
    if (!q) return true;
    return [n.name, n.role, n.places.join(" ")].join(" ").toLowerCase().includes(q);
  });
  npcGrid.innerHTML = list.length
    ? list.map(npcCard).join("")
    : `<p class="empty">No one by that name.</p>`;
  npcCount.textContent = `${list.length} of ${state.npcs.length} characters`;
}

async function main() {
  initChrome();
  try {
    await loadWorld();
  } catch (err) {
    console.error(err);
    showLoadError(document.querySelector("#region-list"), "the world atlas");
    showLoadError(npcGrid, "the NPC directory");
  }
}

async function loadWorld() {
  const data = await loadJSON("data/world.json");

  const regions = document.querySelector("#region-list");
  regions.innerHTML = data.regions.map((r, i) => {
    const scene = r.scene
      ? `<div class="region-thumb scene"><img src="${ASSET}${r.scene}" alt="${esc(r.name)} in game"${imgDims(r.sceneW, r.sceneH)} loading="lazy"></div>`
      : "";
    const map = r.art
      ? `<div class="region-thumb map"><img src="${ASSET}${r.art}" alt="${esc(r.name)} survey map"${imgDims(r.artW, r.artH)} loading="lazy"></div>`
      : "";
    const art = scene || map
      ? `<div class="region-media">${scene}${map}</div>`
      : `<div class="region-thumb empty-thumb">${emblem(r.name)}</div>`;
    const plural = (n, one, many) => `${n} ${n === 1 ? one : many}`;
    const chips = [
      plural(r.screens, "screen", "screens"),
      r.monsters ? plural(r.monsters, "creature", "creatures") : null,
      r.npcs ? plural(r.npcs, "person", "people") : null,
    ].filter(Boolean).map((c) => `<span class="tag">${esc(c)}</span>`).join("");
    const landmarks = r.landmarks.length
      ? `<p class="small muted">Landmarks: ${r.landmarks.map(esc).join(" · ")}</p>`
      : "";
    return `<article class="region-row reveal">
      ${art}
      <div class="region-copy">
        <p class="kicker">${esc(r.title)}</p>
        <h3>${esc(r.name)}</h3>
        <p>${esc(r.copy)}</p>
        <div class="tag-list">${chips}</div>
        ${landmarks}
      </div>
      <div class="region-index">${String(i + 1).padStart(2, "0")}</div>
    </article>`;
  }).join("");
  watchReveals(regions);

  state.npcs = data.npcs;
  document.querySelector("#npc-search").addEventListener("input", (e) => {
    state.query = e.target.value;
    renderNPCs();
  });
  document.querySelectorAll("[data-role]").forEach((chip) => {
    chip.addEventListener("click", () => {
      state.role = chip.dataset.role;
      document.querySelectorAll("[data-role]").forEach((c) =>
        c.setAttribute("aria-pressed", String(c === chip)));
      renderNPCs();
    });
  });
  npcGrid.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-npc]");
    if (!btn) return;
    const npc = state.npcs.find((n) => n.slug === btn.dataset.npc);
    if (npc) openNPC(npc);
  });
  modal.addEventListener("click", (e) => {
    if (e.target === modal || e.target.closest(".modal-close")) closeNPC();
  });
  document.addEventListener("keydown", (e) => {
    if (!modal.classList.contains("open")) return;
    if (e.key === "Escape") closeNPC();
    else trapTab(modal, e);
  });

  renderNPCs();
  jumpToHash();
}

main();
