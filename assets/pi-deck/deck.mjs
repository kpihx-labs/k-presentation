/* pi-ui deck - Engine A runtime (zero build step)
   OS-first D1/L1, 4-corner pi-field emergence, shared shape:pi, Lavoisier
   680ms slide transitions, .k-reveal progressive disclosure, keyboard/touch. */

import { initPiField, setPiSpec, resumePiField } from "./vendor/pi-field.js";
import { initPiTransitions } from "./vendor/pi-transition.js";

const THEME_KEY = "pi-ui-theme";
const SHARED_PI = "shape:pi";
const TOTAL_MS = 680;
const VEIL_MS = 180;
const MORPH_MS = 380;

const html = document.documentElement;
const slides = Array.from(document.querySelectorAll(".deck-slide"));
let current = 0;
let busy = false;

/* --- OS-first theme policy (k-ui Law 7) --- */
function readSaved() {
  try {
    const v = window.localStorage.getItem(THEME_KEY);
    return v === "dark" || v === "light" ? v : null;
  } catch { return null; }
}
function osTheme() {
  return window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
}
function applyTheme(mode) {
  html.setAttribute("data-theme", mode);
  const btn = document.getElementById("deck-theme-toggle");
  if (btn) {
    btn.setAttribute("aria-label", mode === "dark" ? "Light theme" : "Dark theme");
    btn.dataset.mode = mode;
  }
}
applyTheme(readSaved() || osTheme());

const mq = window.matchMedia("(prefers-color-scheme: dark)");
const onOsChange = () => { if (!readSaved()) applyTheme(osTheme()); };
if (mq.addEventListener) mq.addEventListener("change", onOsChange);
else if (mq.addListener) mq.addListener(onOsChange);

const toggle = document.getElementById("deck-theme-toggle");
if (toggle) {
  toggle.addEventListener("click", () => {
    const next = html.getAttribute("data-theme") === "dark" ? "light" : "dark";
    try { window.localStorage.setItem(THEME_KEY, next); } catch {}
    applyTheme(next);
  });
}

/* --- Pi field: 4-corner emergence + shared shape:pi in every cycle --- */
const canvas = document.querySelector(".k-pi-canvas");
if (canvas) {
  initPiField({
    canvas,
    shapesBaseUrl: "vendor/shapes",
    logosBaseUrl: "vendor/logos",
    cellPx: 15,
    fontPx: 13.5,
    cycleMs: 8000,
  });
}

/* Lavoisier slide transition: foreground dissolves isotropically on place,
   the SAME pi particles morph into shape:pi, destination materializes. */
initPiTransitions({
  setSpec: (spec) => setPiSpec(spec),
  resumeSpec: () => resumePiField(),
  setCycle: () => {},
});

function reduced() {
  return window.matchMedia("(prefers-reduced-motion: reduce)").matches;
}

function renderNotes() {
  const pane = document.getElementById("deck-notes");
  if (!pane) return;
  const s = slides[current];
  const title = pane.querySelector("h3");
  const body = pane.querySelector(".deck-notes-body");
  if (title) title.textContent = s?.dataset.title || "";
  if (body) body.textContent = s?.dataset.notes || "No speaker notes.";
}

function updateChrome() {
  const n = document.getElementById("deck-index");
  if (n) n.textContent = `${current + 1} / ${slides.length}`;
  const title = document.getElementById("deck-title");
  if (title) title.textContent = slides[current]?.dataset.title || "";
  renderNotes();
  try {
    const hash = `#slide-${current + 1}`;
    if (window.location.hash !== hash) history.replaceState(null, "", hash);
  } catch {}
}

function showInstant(next) {
  slides.forEach((s, i) => s.setAttribute("data-active", String(i === next)));
  current = next;
  updateChrome();
}

function go(next, { force = false } = {}) {
  if (next < 0 || next >= slides.length || next === current) return;
  if (reduced() || force) {
    showInstant(next);
    return;
  }
  if (busy) return;
  busy = true;
  const stage = document.querySelector(".deck-stage");
  html.classList.remove("pi-transition-entering", "pi-transition-settled");
  html.classList.add("pi-transition-leaving");

  window.setTimeout(() => {
    setPiSpec(SHARED_PI);
    window.setTimeout(() => {
      showInstant(next);
      html.classList.add("pi-transition-entering");
      html.classList.remove("pi-transition-leaving");
      void stage?.offsetWidth;
      requestAnimationFrame(() => {
        html.classList.add("pi-transition-settled");
        html.classList.remove("pi-transition-entering");
        window.setTimeout(() => {
          html.classList.remove("pi-transition-settled");
          resumePiField();
          busy = false;
        }, TOTAL_MS - VEIL_MS - MORPH_MS);
      });
    }, MORPH_MS);
  }, VEIL_MS);
}

/* --- Scaling on screen --- */
function fitStage() {
  const stage = document.querySelector(".deck-stage");
  if (!stage) return;
  const scale = Math.min(window.innerWidth / 1600, window.innerHeight / 900);
  stage.style.transform = `scale(${scale})`;
}
window.addEventListener("resize", fitStage);
fitStage();

/* --- Keyboard, touch and button navigation --- */
document.addEventListener("keydown", (e) => {
  if (e.metaKey || e.ctrlKey || e.altKey) return;
  const k = e.key;
  if (k === "ArrowRight" || k === "PageDown" || k === " " || k === "Enter") {
    e.preventDefault(); go(current + 1);
  } else if (k === "ArrowLeft" || k === "PageUp" || k === "Backspace") {
    e.preventDefault(); go(current - 1);
  } else if (k === "Home") { e.preventDefault(); go(0, { force: true }); }
  else if (k === "End") { e.preventDefault(); go(slides.length - 1, { force: true }); }
  else if (k.toLowerCase() === "n") {
    const pane = document.getElementById("deck-notes");
    if (pane) pane.dataset.open = String(pane.dataset.open !== "true");
  } else if (k.toLowerCase() === "f") {
    if (document.fullscreenElement) document.exitFullscreen();
    else document.documentElement.requestFullscreen?.();
  } else if (k.toLowerCase() === "p") {
    window.print();
  } else if ("123456789".includes(k)) {
    const idx = Number(k) - 1;
    if (idx < slides.length) go(idx);
  }
});

document.querySelectorAll("[data-deck-nav]").forEach((btn) => {
  btn.addEventListener("click", () => {
    const dir = btn.dataset.deckNav;
    if (dir === "next") go(current + 1);
    else if (dir === "prev") go(current - 1);
  });
});

let touchX = null;
window.addEventListener("touchstart", (e) => {
  touchX = e.touches[0]?.clientX ?? null;
}, { passive: true });
window.addEventListener("touchend", (e) => {
  if (touchX === null) return;
  const dx = (e.changedTouches[0]?.clientX ?? touchX) - touchX;
  if (Math.abs(dx) > 48) go(current + (dx < 0 ? 1 : -1));
  touchX = null;
}, { passive: true });

/* Step-wise .k-reveal click: advances reveal on the active slide first. */
document.addEventListener("click", (e) => {
  const rev = e.target.closest(".k-reveal");
  if (rev) {
    rev.dataset.open = String(rev.dataset.open !== "true");
    return;
  }
  if (e.target.closest(".deck-controls, .deck-brand, .deck-notes")) return;
  const hidden = slides[current].querySelectorAll('.k-reveal[data-open="false"]');
  if (hidden.length) {
    hidden[0].dataset.open = "true";
  }
});

/* Hash deep link */
const m = /^#slide-(\d+)$/.exec(window.location.hash || "");
showInstant(m ? Math.min(slides.length - 1, Math.max(0, Number(m[1]) - 1)) : 0);
