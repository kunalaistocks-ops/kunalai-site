(function () {
  "use strict";
  var header = document.querySelector(".site-header");
  var menuBtn = document.querySelector(".menu-button");
  if (header && menuBtn) {
    menuBtn.addEventListener("click", function () {
      var open = !header.classList.contains("is-open");
      header.classList.toggle("is-open", open);
      menuBtn.setAttribute("aria-expanded", open ? "true" : "false");
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && header.classList.contains("is-open")) {
        header.classList.remove("is-open");
        menuBtn.setAttribute("aria-expanded", "false");
        menuBtn.focus();
      }
    });
  }

  function bindFilters(root) {
    if (!root) return;
    var buttons = root.querySelectorAll("[data-filter]");
    var items = root.querySelectorAll("[data-beat], [data-lens]");
    buttons.forEach(function (btn) {
      btn.addEventListener("click", function () {
        buttons.forEach(function (b) { b.setAttribute("aria-pressed", String(b === btn)); });
        var key = btn.getAttribute("data-filter");
        var val = btn.getAttribute("data-value");
        items.forEach(function (item) {
          var show = val === "all" || item.getAttribute("data-" + key) === val;
          item.classList.toggle("hidden", !show);
        });
        if (window.kaiTrack) window.kaiTrack("filter", { item: val });
      });
    });
  }
  document.querySelectorAll("[data-filter-root]").forEach(bindFilters);

  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("a");
    if (!a || !window.kaiTrack) return;
    if (a.hasAttribute("data-lead")) window.kaiTrack("lead_story", { item: a.getAttribute("href") });
    if (a.hasAttribute("data-beat-link")) window.kaiTrack("beat_archive", { item: a.getAttribute("href") });
    if (a.hasAttribute("data-newsletter")) window.kaiTrack("newsletter_signup", { item: a.getAttribute("href") });
    if (a.hostname && a.hostname !== location.hostname) window.kaiTrack("source_click", { item: a.hostname });
  });
})();
