import { ASSET, loadJSON, esc, initChrome, showLoadError } from "./common.js";

const state = { sections: [], active: null, query: "", icons: {} };

const tabs = document.querySelector("#item-tabs");
const tableHost = document.querySelector("#item-table");
const countEl = document.querySelector("#item-count");

function cellClass(header, value) {
  if (/damage|defence|defense|value|level|needs str|str/i.test(header)) return "num";
  if (/^\d+([–-]\d+)?$/.test(String(value).trim())) return "num";
  return "";
}

function cell(value, index) {
  if (index !== 0) return esc(value);
  const icon = state.icons[String(value).toLowerCase()];
  if (!icon) return esc(value);
  return `<span class="item-cell"><img src="${esc(ASSET)}${esc(icon.file)}" alt="" loading="lazy" width="28" height="28"><span>${esc(value)}</span></span>`;
}

function render() {
  const section = state.sections.find((s) => s.id === state.active);
  if (!section) return;
  const q = state.query.trim().toLowerCase();
  const rows = q
    ? section.rows.filter((r) => r.join(" ").toLowerCase().includes(q))
    : section.rows;

  const head = section.columns
    .map((c) => `<th class="${/damage|defence|defense|value|level|needs str|str/i.test(c) ? "num" : ""}">${esc(c)}</th>`)
    .join("");

  const body = rows.map((r) => `<tr>${r.map((v, i) =>
    `<td class="${cellClass(section.columns[i] || "", v)}">${cell(v, i)}</td>`).join("")}</tr>`).join("");

  tableHost.innerHTML = rows.length
    ? `<div class="table-wrap"><table><thead><tr>${head}</tr></thead><tbody>${body}</tbody></table></div>`
    : `<p class="empty">Nothing in this section matches “${esc(state.query)}”.</p>`;

  countEl.textContent = `${rows.length} entries`;
}

function wire() {
  tabs.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-section]");
    if (!btn) return;
    state.active = btn.dataset.section;
    tabs.querySelectorAll("[data-section]").forEach((b) =>
      b.setAttribute("aria-pressed", String(b === btn)));
    render();
  });
  document.querySelector("#item-search").addEventListener("input", (e) => {
    state.query = e.target.value;
    render();
  });
}

async function main() {
  initChrome();
  try {
    const [data, iconData] = await Promise.all([
      loadJSON("data/items.json"),
      loadJSON(ASSET + "items/icons.json").catch(() => ({ icons: [] })),
    ]);
    for (const icon of iconData.icons || []) {
      for (const key of [icon.name, icon.displayName]) {
        if (key) state.icons[key.toLowerCase()] = icon;
      }
    }
    state.sections = data.sections;
    state.active = data.sections[0]?.id;

    tabs.innerHTML = data.sections.map((s, i) => `
      <button class="chip" type="button" data-section="${s.id}" aria-pressed="${i === 0}">
        ${esc(s.title)} <span class="muted">${s.rows.length}</span>
      </button>`).join("");

    wire();
    render();
  } catch (err) {
    console.error(err);
    showLoadError(tableHost, "the item tables");
  }
}

main();
