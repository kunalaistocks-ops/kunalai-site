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

  var task = document.getElementById("task");
  var taskResult = document.getElementById("taskResult");
  if (task && taskResult) {
    var showTask = function () {
      var n = Number(task.value);
      var zone = n < 4 ? "Hand it off" : n < 7 ? "Team up" : "Hold it yourself";
      taskResult.textContent = n + "/10 · " + zone;
    };
    task.addEventListener("change", showTask);
    showTask();
  }

  var toolSearch = document.getElementById("toolSearch");
  var toolList = document.getElementById("toolList");
  if (toolSearch && toolList) {
    toolSearch.addEventListener("input", function () {
      var q = toolSearch.value.trim().toLowerCase();
      var shown = 0;
      toolList.querySelectorAll("[data-tool]").forEach(function (item) {
        var match = !q || item.getAttribute("data-tool").indexOf(q) !== -1;
        item.classList.toggle("hidden", !match);
        if (match) shown += 1;
      });
      var empty = toolList.querySelector(".tool-empty");
      if (!shown && !empty) {
        empty = document.createElement("p");
        empty.className = "tool-empty";
        empty.textContent = "No matching tool. Try a different search.";
        toolList.appendChild(empty);
      } else if (shown && empty) {
        empty.remove();
      }
    });
  }

  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("a");
    if (!a || !window.kaiTrack) return;
    if (a.hasAttribute("data-lead")) window.kaiTrack("lead_story", { item: a.getAttribute("href") });
    if (a.hasAttribute("data-beat-link")) window.kaiTrack("beat_archive", { item: a.getAttribute("href") });
    if (a.hasAttribute("data-newsletter")) window.kaiTrack("newsletter_signup", { item: a.getAttribute("href") });
    if (a.hostname && a.hostname !== location.hostname) window.kaiTrack("source_click", { item: a.hostname });
  });
})();
