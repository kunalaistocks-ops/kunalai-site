(function () {
  "use strict";
  var menuBtn = document.getElementById("menuBtn");
  var menu = document.getElementById("menu");
  if (menuBtn && menu) {
    menuBtn.addEventListener("click", function () {
      var open = menu.classList.toggle("open");
      menuBtn.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }

  document.addEventListener("click", function (e) {
    var btn = e.target.closest && e.target.closest("[data-filter]");
    if (!btn) return;
    var row = btn.parentElement;
    row.querySelectorAll("[data-filter]").forEach(function (item) {
      item.classList.toggle("active", item === btn);
    });
    var value = btn.getAttribute("data-filter");
    var list = document.getElementById("storyList");
    if (!list) return;
    list.querySelectorAll("[data-lens]").forEach(function (card) {
      var show = value === "all" || card.getAttribute("data-lens") === value;
      card.classList.toggle("hidden", !show);
    });
  });

  var task = document.getElementById("task");
  var result = document.getElementById("taskResult");
  if (task && result) {
    var show = function () {
      var n = Number(task.value);
      result.textContent = n + "/10 · " + (n < 4 ? "Hand off" : n < 7 ? "Team up with AI" : "Hold it yourself");
    };
    task.addEventListener("change", show);
    show();
  }

  var toolSearch = document.getElementById("toolSearch");
  var toolList = document.getElementById("toolList");
  if (toolSearch && toolList) {
    toolSearch.addEventListener("input", function () {
      var q = toolSearch.value.trim().toLowerCase();
      var shown = 0;
      toolList.querySelectorAll(".tool").forEach(function (tool) {
        var match = !q || tool.textContent.toLowerCase().indexOf(q) !== -1;
        tool.classList.toggle("hidden", !match);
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

  var searchInput = document.getElementById("searchInput");
  var searchResults = document.getElementById("searchResults");
  var indexNode = document.getElementById("searchIndex");
  if (searchInput && searchResults && indexNode) {
    var index = JSON.parse(indexNode.textContent || "[]");
    var run = function () {
      var q = searchInput.value.trim().toLowerCase();
      var hits = index.filter(function (item) {
        return !q || (item.title + " " + item.desc + " " + item.kind).toLowerCase().indexOf(q) !== -1;
      });
      searchResults.innerHTML = hits.length ? hits.map(function (item) { return item.html; }).join("") : "<p>No matching content.</p>";
    };
    searchInput.addEventListener("input", run);
    run();
  }
})();
