/* Shared helpers for the PSO guide pages. */

export const ASSET = "assets/img/";

export async function loadJSON(path) {
  const res = await fetch(path);
  if (!res.ok) throw new Error(`${path}: ${res.status}`);
  return res.json();
}

export function esc(value) {
  return String(value ?? "").replace(/[&<>"']/g, (c) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  }[c]));
}

export function imgDims(w, h) {
  return w && h ? ` width="${w}" height="${h}"` : "";
}

export function el(tag, className, html) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (html !== undefined) node.innerHTML = html;
  return node;
}

/* a monster with no portrait in the asset library gets an engraved plate */
export function emblem(name) {
  const initials = name.split(/\s+/).map((w) => w[0]).join("").slice(0, 2).toUpperCase();
  return `<div class="emblem" aria-hidden="true"><svg viewBox="0 0 64 64" aria-hidden="true">
      <path d="M32 6c6 9 14 13 14 24 0 10-6 17-14 22-8-5-14-12-14-22 0-11 8-15 14-24z"
            fill="none" stroke="currentColor" stroke-width="1.4"/>
      <path d="M32 14v32M32 24c-5-3-8-6-9-10M32 24c5-3 8-6 9-10M32 34c-5-3-8-6-9-10M32 34c5-3 8-6 9-10"
            fill="none" stroke="currentColor" stroke-width="1.1" opacity=".8"/>
    </svg><span>${esc(initials)}</span></div>`;
}

let revealObserver = null;

export function watchReveals(root = document) {
  if (!("IntersectionObserver" in window)) {
    root.querySelectorAll(".reveal").forEach((n) => n.classList.add("in"));
    return;
  }
  if (!revealObserver) {
    revealObserver = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("in");
          revealObserver.unobserve(entry.target);
        }
      });
    }, { rootMargin: "0px 0px -8% 0px" });
  }
  root.querySelectorAll(".reveal:not(.in)").forEach((n) => revealObserver.observe(n));
}

/* content injected after load breaks the browser's own anchor jump */
export function jumpToHash() {
  const id = decodeURIComponent(location.hash.slice(1));
  if (!id) return;
  const target = document.getElementById(id);
  if (target) requestAnimationFrame(() => target.scrollIntoView({ block: "start" }));
}

export function showLoadError(host, what) {
  if (!host) return;
  host.innerHTML = `<div class="empty" role="alert">We could not load ${esc(what)}. Check your connection and refresh the page.</div>`;
}

export function initChrome() {
  // Reveal animation only starts when the page script runs.
  document.documentElement.classList.add("reveal-ready");
  const toggle = document.querySelector(".nav-toggle");
  const links = document.querySelector(".nav-links");
  if (toggle && links) {
    toggle.addEventListener("click", () => {
      const open = links.classList.toggle("open");
      toggle.setAttribute("aria-expanded", String(open));
    });
  }

  document.querySelectorAll(".toc-mobile a").forEach((link) => {
    link.addEventListener("click", () => {
      const box = link.closest("details");
      if (box) box.open = false;
    });
  });

  watchReveals();
  // safety net: never leave content hidden if the observer misses it
  window.setTimeout(() => {
    document.querySelectorAll(".reveal:not(.in)").forEach((n) => {
      const box = n.getBoundingClientRect();
      if (box.top < window.innerHeight * 1.2) n.classList.add("in");
    });
  }, 1800);
}

export function focusableIn(root) {
  return [...root.querySelectorAll(
    'a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])'
  )].filter((node) => node.offsetParent !== null || node === document.activeElement);
}

/* Keep Tab and Shift+Tab inside an open dialog. */
export function trapTab(root, event) {
  if (event.key !== "Tab") return;
  const items = focusableIn(root);
  if (!items.length) {
    event.preventDefault();
    return;
  }
  const first = items[0];
  const last = items[items.length - 1];
  const active = document.activeElement;
  if (event.shiftKey) {
    if (active === first || !root.contains(active)) {
      event.preventDefault();
      last.focus();
    }
  } else if (active === last || !root.contains(active)) {
    event.preventDefault();
    first.focus();
  }
}

export function tierLabel(monster) {
  if (monster.name === "Emberfall Dragon") return "World boss";
  if (monster.spawns === 0) return "Not in the wild";
  return monster.tier ? `Tier ${monster.tier}` : "Monster";
}
