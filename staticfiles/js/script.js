/*
  script.js — Portfolio client-side behaviour (Django + HTMX)
  ───────────────────────────────────────────────────────────
  1. HTMX navigation — the .pill-nav links carry hx-get / hx-target /
     hx-swap / hx-push-url. htmx fetches the Django view fragment and
     swaps it into #main-content. After every swap we sync the hero card
     state (spacers / nav pill / entrance animation).
  2. Level sidebar   — clicking a level tab (Lv.1 / Lv.2) makes htmx swap
     that level's sidebar panel into its .level-panel container, then
     refreshes #main-content with the content of the newly active level
     for the currently selected section.
  3. Theme toggle    — light / dark, persisted in localStorage.
*/

const navLinks = document.querySelectorAll('.pill-nav a');
const heroCard = document.querySelector('.hero-card');
const levelTabs = document.querySelectorAll('.level-tab');

/*
  Anti-flicker flag: when handleLevelSwap fires its own htmx.ajax() call
  for #main-content we don't want the beforeRequest handler to trigger the
  fade-out animation a second time (it already ran for the sidebar swap).
*/
let _suppressNextFadeOut = false;

/* Content URLs per level + section (kept in sync with the Django URLconf). */
const LEVEL_CONTENT_URLS = {
  "1": { home: "/", about: "/about/", projects: "/projects/", contact: "/contact/" },
  "2": { home: "/level2/", about: "/level2/about/", projects: "/level2/projects/", contact: "/level2/contact/" },
};

let currentLevel = "1";
let currentSection = "home";

/* Map a URL path to the nav section it belongs to */
function sectionFromPath(pathname) {
  const path = (pathname || "/").replace(/\/+$/, "") || "/";
  const sections = {
    "/": "home",
    "/about": "about",
    "/projects": "projects",
    "/contact": "contact",
    "/documents": "documents",
    "/resume": "resume",
  };
  return sections[path] || "home";
}

/* Map a URL path to the active skill level ("1" / "2") */
function levelFromPath(pathname) {
  const path = (pathname || "/").replace(/\/+$/, "") || "/";
  let match = path.match(/^\/level\/(\d+)$/);
  if (match) return match[1];
  if (path === "/level2" || path.startsWith("/level2/")) return "2";
  const parts = path.split("/").filter(Boolean);
  if (parts[0] === "level") return parts[1] || "1";
  return "1";
}

function getActiveSection() {
  const link = document.querySelector('.pill-nav a.active');
  return link ? link.dataset.section : "home";
}

function contentUrlFor(level, section) {
  const urls = LEVEL_CONTENT_URLS[level];
  if (urls && urls[section]) return urls[section];
  return (urls && urls.home) || "/";
}

function syncPillNavUrls(level) {
  let changed = false;
  Object.keys(LEVEL_CONTENT_URLS[level] || {}).forEach(function (section) {
    const link = document.querySelector('.pill-nav a[data-section="' + section + '"]');
    if (!link) return;
    const url = LEVEL_CONTENT_URLS[level][section];
    if (link.getAttribute("href") !== url) {
      changed = true;
      link.setAttribute("href", url);
      link.setAttribute("hx-get", url);
    }
  });
  /* Re-process so htmx picks up the (possibly changed) hx-get attributes */
  if (changed) htmx.process(document.body);
}

function updatePillNav(section) {
  navLinks.forEach(function (link) {
    const active = link.dataset.section === section;
    link.classList.toggle("active", active);
    link.setAttribute("aria-current", active ? "page" : "false");
  });
}

/* Restart the entrance animation cleanly after each swap */
function restartEnter() {
  const el = document.getElementById("main-content");
  el.classList.remove("page-enter");
  void el.offsetWidth; /* force reflow so the animation restarts */
  el.classList.add("page-enter");
}

/* Fade #main-content out before a swap, fade it back in after. */
function fadeOutContent() {
  const el = document.getElementById("main-content");
  if (el) el.classList.add("fade-out");
}

function fadeInContent() {
  const el = document.getElementById("main-content");
  if (el) el.classList.remove("fade-out");
}

/* After every HTMX swap into #main-content, sync hero state */
document.body.addEventListener("htmx:beforeRequest", function (evt) {
  /* If handleLevelSwap suppressed this request's fade, skip it */
  if (_suppressNextFadeOut) {
    _suppressNextFadeOut = false;
    return;
  }

  /* Only fade out for content-area swaps, not sidebar panel swaps */
  const target = evt.detail && evt.detail.target;
  const isSidebarSwap = target && target.classList && target.classList.contains("level-panel");
  if (!isSidebarSwap) {
    fadeOutContent();
  }

  /* Track the section / level that the outgoing request belongs to */
  const elt = evt.detail && evt.detail.elt;
  if (elt) {
    const level = elt.getAttribute && elt.getAttribute("data-level");
    if (level) currentLevel = level;
    const section = elt.getAttribute && elt.getAttribute("data-section");
    if (section) currentSection = section;
  }
});

document.body.addEventListener("htmx:afterSwap", function (evt) {
  const target = evt.detail && evt.detail.target;

  /* Level panel swap (sidebar) → refresh the content area for the new level */
  if (target && target.classList && target.classList.contains && target.classList.contains("level-panel")) {
    handleLevelSwap(target.id);
    return;
  }

  /* Content swap (hero card) */
  const section = currentSection;
  if (section) {
    heroCard.classList.toggle("has-content", section !== "home");
    updatePillNav(section);
    document.body.setAttribute("data-active-section", section);
  }

  fadeInContent();
  restartEnter();
});

/* Swap in the sidebar panel of a level and refresh the content area */
function handleLevelSwap(panelId) {
  const level = panelId ? panelId.replace("level-panel-", "") : currentLevel;

  /* Update tab states (active class + aria-selected) */
  levelTabs.forEach(function (tab) {
    const active = tab.dataset.level === level;
    tab.classList.toggle("active", active);
    tab.setAttribute("aria-selected", active ? "true" : "false");
  });

  /* Toggle panel visibility — the wrapper keeps its initial `hidden`
     attribute across innerHTML swaps, so it must be cleared here too. */
  document.querySelectorAll(".level-panel").forEach(function (panel) {
    const active = panel.id === panelId;
    panel.classList.toggle("active", active);
    if (active) {
      panel.removeAttribute("hidden");
    } else {
      panel.setAttribute("hidden", "");
    }
  });

  /* Persist + reflect the newly selected level */
  currentLevel = level;
  syncPillNavUrls(level);

  /* Stamp the active level onto <body> so CSS can scope Level 2 colours */
  document.body.setAttribute("data-active-level", level);

  /* Keep the hero tagline in sync with the selected level */
  const levelSection = document.querySelector(".level-section");
  const taglineEl = document.querySelector(".hero-header .tagline");
  if (levelSection && taglineEl) {
    const tagline = levelSection.getAttribute("data-level-" + level + "-tagline");
    if (tagline) taglineEl.textContent = tagline;
  }

  /* Refresh #main-content with the content of the new level for the
     currently selected section (home / about / projects / contact).
     Suppress the beforeRequest fade-out — the content area is already
     fading via the sidebar swap's own animation; a second fade would
     cause a double-flash. */
  const section = getActiveSection() || currentSection;
  currentSection = section;
  const url = contentUrlFor(level, section);
  _suppressNextFadeOut = true;
  fadeOutContent();
  htmx.ajax("GET", url, {
    target: document.getElementById("main-content"),
    swap: "innerHTML",
  });
}

/* Entrance animation on first load */
restartEnter();

/* Initialise level + section state from the current URL */
currentLevel = levelFromPath(window.location.pathname) || "1";
currentSection = sectionFromPath(window.location.pathname) || "home";

/* If no level is specified in URL, check for current level indicator */
if (currentLevel === "1" && !window.location.pathname.includes("/level")) {
  // Check if there's a data attribute or element indicating current level
  const currentLevelEl = document.querySelector('[data-current-level]');
  if (currentLevelEl) {
    const siteCurrentLevel = currentLevelEl.dataset.currentLevel;
    // Only override if we're not already on a specific level page
    if (siteCurrentLevel && siteCurrentLevel !== "1") {
      currentLevel = siteCurrentLevel;
    }
  }
}

syncPillNavUrls(currentLevel);

/* Stamp active level on body for CSS colour scoping */
document.body.setAttribute("data-active-level", currentLevel);

/* Stamp active section on body for CSS scoping (e.g. documents page) */
document.body.setAttribute("data-active-section", currentSection);

/* Keep the pill nav in sync with the level derived from the URL */
updatePillNav(currentSection);

/* Load current level panel on page load if not already active */
document.addEventListener('DOMContentLoaded', function() {
  // Find current level from data attribute
  const currentLevelEl = document.querySelector('[data-current-level]');
  const siteCurrentLevel = currentLevelEl ? currentLevelEl.dataset.currentLevel : "1";
  
  // If we're on home page (no level specified in URL) and currentLevel is different from default
  if (window.location.pathname === "/" && siteCurrentLevel !== "1") {
    // Activate the current level tab
    const currentTab = document.querySelector(`.level-tab[data-level="${siteCurrentLevel}"]`);
    if (currentTab && !currentTab.classList.contains('active')) {
      // Trigger HTMX to load the current level
      htmx.trigger(currentTab, 'click');
    }
  }
});


/* ─────────────────────────────────────────────
   2. LEVEL SIDEBAR TABS
   Swaps the sidebar panel via the declarative hx-get on each
   .level-tab button; afterSwap refreshes the content area.
    ───────────────────────────────────────────── */

/* ─────────────────────────────────────────────
   3. THEME TOGGLE
   Toggles body.light class, saves preference
   to localStorage so it persists on reload.
   ───────────────────────────────────────────── */

(function () {
  const btn = document.getElementById("theme-toggle");
  const body = document.body;

  /* Default is DARK. Only apply light if the user explicitly chose it. */
  const saved = localStorage.getItem("theme");
  if (saved === "light") {
    body.classList.add("light");
  } else {
    /* Ensure dark is active and saved */
    body.classList.remove("light");
    localStorage.setItem("theme", "dark");
  }

  btn.addEventListener("click", () => {
    const isLight = body.classList.toggle("light");
    localStorage.setItem("theme", isLight ? "light" : "dark");
  });
})();


/* ─────────────────────────────────────────────
   4. LEVEL DETAIL MODAL
   Opens when the status block (bio + highlights) is clicked.
   Closes on the × button, backdrop click, or Escape key.
   Re-bound after every HTMX sidebar swap so new panels work too.
   ───────────────────────────────────────────── */

function bindLevelModals() {
  document.querySelectorAll(".level-status-modal-trigger").forEach(function (trigger) {
    /* Avoid double-binding */
    if (trigger._modalBound) return;
    trigger._modalBound = true;

    const panel = trigger.closest(".level-panel");
    if (!panel) return;
    const modal = panel.querySelector(".level-detail-modal");
    if (!modal) return;
    const closeBtn = modal.querySelector(".level-detail-modal-close");

    function openModal() {
      modal.removeAttribute("hidden");
      closeBtn && closeBtn.focus();
    }

    function closeModal() {
      modal.setAttribute("hidden", "");
      trigger.focus();
    }

    trigger.addEventListener("click", openModal);

    closeBtn && closeBtn.addEventListener("click", closeModal);

    /* Backdrop click */
    modal.addEventListener("click", function (e) {
      if (e.target === modal) closeModal();
    });

    /* Escape key */
    modal.addEventListener("keydown", function (e) {
      if (e.key === "Escape") closeModal();
    });
  });
}

/* Initial bind */
bindLevelModals();

/* Re-bind after any HTMX swap (sidebar panel refreshes) */
document.body.addEventListener("htmx:afterSwap", function () {
  bindLevelModals();
});


/* ─────────────────────────────────────────────
   5. PROFILE PHOTO LIGHTBOX
   Opens when the profile circle is clicked.
   Closes on the × button, backdrop click, or Escape.
   Re-bound after every HTMX content swap.
   ───────────────────────────────────────────── */

function bindPhotoLightbox() {
  document.querySelectorAll(".profile-circle--zoomable").forEach(function (circle) {
    if (circle._lightboxBound) return;
    circle._lightboxBound = true;

    /* Find the nearest lightbox in the same about-layout section */
    const layout = circle.closest(".about-layout");
    if (!layout) return;
    const lightbox = layout.querySelector(".photo-lightbox");
    if (!lightbox) return;

    const backdrop = lightbox.querySelector(".photo-lightbox-backdrop");
    const closeBtn = lightbox.querySelector(".photo-lightbox-close");

    function openLightbox() {
      lightbox.removeAttribute("hidden");
      closeBtn && closeBtn.focus();
    }

    function closeLightbox() {
      lightbox.setAttribute("hidden", "");
      circle.focus();
    }

    circle.addEventListener("click", openLightbox);
    circle.addEventListener("keydown", function (e) {
      if (e.key === "Enter" || e.key === " ") { e.preventDefault(); openLightbox(); }
    });

    backdrop && backdrop.addEventListener("click", closeLightbox);
    closeBtn && closeBtn.addEventListener("click", closeLightbox);

    lightbox.addEventListener("keydown", function (e) {
      if (e.key === "Escape") closeLightbox();
    });
  });
}

/* Initial bind + re-bind after every HTMX content swap */
bindPhotoLightbox();
document.body.addEventListener("htmx:afterSwap", bindPhotoLightbox);


/* ─────────────────────────────────────────────
   6. PDF / DOCUMENT VIEWER
   ───────────────────────────────────────────── */

function openDocViewer(viewUrl, title, downloadUrl) {
  const viewer   = document.getElementById("doc-viewer");
  const frame    = document.getElementById("doc-viewer-frame");
  const titleEl  = document.getElementById("doc-viewer-title");
  const dlBtn    = document.getElementById("doc-viewer-download");
  if (!viewer || !frame) return;

  titleEl.textContent = title || "Document";
  dlBtn.href = downloadUrl || viewUrl;

  /* Show the modal FIRST so the iframe is in the visible DOM,
     then set src — browsers won't render PDFs in hidden iframes */
  viewer.removeAttribute("hidden");
  document.body.style.overflow = "hidden";

  /* Small delay so the browser paints the visible iframe before loading */
  requestAnimationFrame(function () {
    frame.src = viewUrl;
  });
}

function closeDocViewer() {
  const viewer = document.getElementById("doc-viewer");
  const frame  = document.getElementById("doc-viewer-frame");
  if (!viewer) return;
  /* Clear src BEFORE hiding — prevents the browser treating the
     unload as a new download */
  if (frame) frame.src = "about:blank";
  viewer.setAttribute("hidden", "");
  document.body.style.overflow = "";
}

/* Close on Escape */
document.addEventListener("keydown", function (e) {
  if (e.key === "Escape") closeDocViewer();
});

/* Re-add LEVEL_CONTENT_URLS entry for documents so the Docs button
   is tracked as a section and the pill nav doesn't break */
LEVEL_CONTENT_URLS["1"]["documents"] = "/documents/";
LEVEL_CONTENT_URLS["2"]["documents"] = "/documents/";
LEVEL_CONTENT_URLS["1"]["resume"]    = "/resume/";
LEVEL_CONTENT_URLS["2"]["resume"]    = "/resume/";


/* ─────────────────────────────────────────────
   7. PROJECT IMAGE SLIDER
   Lightweight slider for .pcard-slider elements.
   Re-bound after every HTMX content swap.
   ───────────────────────────────────────────── */

function bindProjectSliders() {
  document.querySelectorAll(".pcard-slider[data-slider]").forEach(function (slider) {
    if (slider._sliderBound) return;
    slider._sliderBound = true;

    const track  = slider.querySelector(".pcard-slider-track");
    const slides = slider.querySelectorAll(".pcard-slide");
    const dots   = slider.querySelectorAll(".pcard-dot");
    const prev   = slider.querySelector(".pcard-slider-btn--prev");
    const next   = slider.querySelector(".pcard-slider-btn--next");
    if (!track || slides.length <= 1) return;

    let current = 0;

    function goTo(index) {
      current = (index + slides.length) % slides.length;
      track.style.transform = `translateX(-${current * 100}%)`;
      dots.forEach(function (d, i) { d.classList.toggle("active", i === current); });
    }

    prev && prev.addEventListener("click", function () { goTo(current - 1); });
    next && next.addEventListener("click", function () { goTo(current + 1); });
    dots.forEach(function (dot, i) {
      dot.addEventListener("click", function () { goTo(i); });
    });
  });
}

bindProjectSliders();
document.body.addEventListener("htmx:afterSwap", bindProjectSliders);
