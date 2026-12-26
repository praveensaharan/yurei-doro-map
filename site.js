// 幽霊道路マップ: scripts for the about pages (index.html, en/index.html), kept out of the HTML so the pages run under a strict CSP.

// Old shared links (?city=, ?q=, ?at=, ?route=, ?base=) pointed at the map, which now lives at map.html.
(function () {
  if (!document.documentElement.hasAttribute("data-root")) return;
  if (/[?&](city|q|at|route|base)=/.test(location.search)) {
    const prefix = document.documentElement.lang === "en" ? "../" : "";
    location.replace(prefix + "map.html" + location.search + location.hash);
  }
})();

document.addEventListener("DOMContentLoaded", () => {
  // The bar steps out of the way while reading down, and comes back on the way up.
  const bar = document.getElementById("bar");
  if (bar) {
    let last = scrollY;
    addEventListener("scroll", () => { const y = scrollY; bar.classList.toggle("is-hidden", y > last && y > 240); last = y; }, { passive: true });
    bar.addEventListener("focusin", () => bar.classList.remove("is-hidden"));
  }

  // The switcher: tabs move with the arrow keys; without script every city stays visible.
  document.querySelectorAll("[data-switch]").forEach(sw => {
    const list = sw.querySelector('[role="tablist"]'), tabs = [...list.querySelectorAll('[role="tab"]')];
    const show = t => tabs.forEach(x => {
      const on = x === t;
      x.setAttribute("aria-selected", String(on)); x.tabIndex = on ? 0 : -1;
      document.getElementById(x.getAttribute("aria-controls")).hidden = !on;
    });
    list.hidden = false; show(tabs[0]);
    tabs.forEach((t, i) => {
      t.addEventListener("click", () => show(t));
      t.addEventListener("keydown", e => {
        const k = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
        if (k) { const n = tabs[(i + k + tabs.length) % tabs.length]; show(n); n.focus(); }
      });
    });
  });

  // A screenshot that fails to load is removed, so its alt text and caption stand alone.
  document.querySelectorAll("[data-slot] img").forEach(i => {
    if (i.complete && !i.naturalWidth) i.remove(); else i.addEventListener("error", () => i.remove(), { once: true });
  });
});
