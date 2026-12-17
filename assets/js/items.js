import { loadJSON, esc, initChrome } from "./common.js";

const state = { sections: [], active: null, query: "" };

const tabs = document.querySelector("#item-tabs");
const tableHost = document.querySelector("#item-table");
const countEl = document.querySelector("#item-count");

function cellClass(header, value) {
  if (/damage|defence|defense|value|level|needs str|str/i.test(header)) return "num";
  if (/^\d+([–-]\d+)?$/.test(String(value).trim())) return "num";
  return "";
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
    `<td class="${cellClass(section.columns[i] || "", v)}">${esc(v)}</td>`).join("")}</tr>`).join("");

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
  const data = await loadJSON("data/items.json");
  state.sections = data.sections;
  state.active = data.sections[0]?.id;

  tabs.innerHTML = data.sections.map((s, i) => `
    <button class="chip" type="button" data-section="${s.id}" aria-pressed="${i === 0}">
      ${esc(s.title)} <span class="muted">${s.rows.length}</span>
    </button>`).join("");

  wire();
  render();
}

main();
