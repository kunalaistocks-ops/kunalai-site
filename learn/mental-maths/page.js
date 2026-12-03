(function () {
  "use strict";
  var DATA = window.MM_DATA;
  if (!DATA || !DATA.rules) return;

  function $(sel, root) { return (root || document).querySelector(sel); }
  function $$(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }

  function matchesOp(rule, op) {
    return op === "all" || rule.op === op;
  }
  function matchesBand(rule, band) {
    if (band === "all") return true;
    var b = rule.band || "";
    if (band === "5to6") return b.indexOf("5 to 6") !== -1;
    if (band === "7to8") return b.indexOf("7 to 8") !== -1;
    if (band === "9to10") return b.indexOf("9 to 10") !== -1;
    if (band === "11plus") return b.indexOf("11+") !== -1;
    return true;
  }
  function isVedic(rule) {
    var blob = (rule.name || "") + " " + (rule.rule || "") + " " + (rule.band || "");
    return blob.toLowerCase().indexOf("vedic") !== -1;
  }
  function escapeHtml(s) {
    return String(s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }
  function stepsList(steps) {
    if (!steps || !steps.length) return "";
    return "<ol>" + steps.map(function (s) { return "<li>" + escapeHtml(s) + "</li>"; }).join("") + "</ol>";
  }
  function answerText(a) {
    return String(a);
  }
  function opLabel(op) {
    return { add: "Addition", sub: "Subtraction", mul: "Multiplication", div: "Division", more: "And more" }[op] || op;
  }

  var state = { op: "all", band: "all" };

  function renderRules() {
    var list = DATA.rules.filter(function (r) { return matchesOp(r, state.op) && matchesBand(r, state.band); });
    var root = $("#mm-rules");
    var count = $("#mm-count");
    if (!root) return;
    if (count) {
      count.textContent = list.length === 1 ? "1 rule" : list.length + " rules";
    }
    if (!list.length) {
      root.innerHTML = "<p class=\"mm-empty\">No rules in this combination. Try another age band or operation.</p>";
      return;
    }
    root.innerHTML = list.map(function (r) {
      var vedic = isVedic(r)
        ? "<span class=\"mm-tag is-vedic\"><a href=\"#vedic-note\" style=\"color:inherit;text-decoration:none\">Vedic-style</a></span>"
        : "";
      var practice = (r.practice || []).map(function (p, i) {
        var id = r.id + "-p" + (i + 1);
        return (
          "<div class=\"mm-sum\" data-sum>" +
            "<button class=\"mm-sum-q\" type=\"button\" aria-expanded=\"false\" aria-controls=\"" + id + "\">" +
              "<span>" + escapeHtml(p.question) + "</span><span class=\"chev\" aria-hidden=\"true\">Show</span>" +
            "</button>" +
            "<div class=\"mm-sum-a\" id=\"" + id + "\">" +
              stepsList(p.steps) +
              "<p class=\"ans\">Answer: " + escapeHtml(answerText(p.answer)) + "</p>" +
            "</div>" +
          "</div>"
        );
      }).join("");
      var ex = r.worked_example || {};
      return (
        "<article class=\"mm-card\" id=\"rule-" + escapeHtml(r.id) + "\" data-op=\"" + escapeHtml(r.op) + "\">" +
          "<div class=\"mm-card-top\">" +
            "<span class=\"mm-tag\">" + escapeHtml(opLabel(r.op)) + "</span>" +
            "<span class=\"mm-tag\">" + escapeHtml(r.band) + "</span>" +
            vedic +
          "</div>" +
          "<h3>" + escapeHtml(r.name) + "</h3>" +
          "<p class=\"mm-rule\">" + escapeHtml(r.rule) + "</p>" +
          "<div class=\"mm-ex\">" +
            "<span class=\"lbl\">Worked example</span>" +
            "<p class=\"q\">" + escapeHtml(ex.question || "") + "</p>" +
            stepsList(ex.steps) +
            (ex.answer !== undefined && ex.answer !== null ? "<p class=\"ans\">Answer: " + escapeHtml(answerText(ex.answer)) + "</p>" : "") +
          "</div>" +
          "<div class=\"mm-pr\">" +
            "<h4>Practise</h4>" +
            "<p class=\"hint\">Try it in your head, then tap to reveal the answer.</p>" +
            practice +
          "</div>" +
        "</article>"
      );
    }).join("");
  }

  document.addEventListener("click", function (e) {
    var chip = e.target.closest && e.target.closest("[data-filter]");
    if (chip) {
      var group = chip.getAttribute("data-filter");
      var val = chip.getAttribute("data-value");
      state[group] = val;
      $$( "[data-filter=\"" + group + "\"]" ).forEach(function (b) {
        b.setAttribute("aria-pressed", b === chip ? "true" : "false");
      });
      renderRules();
      return;
    }
    var btn = e.target.closest && e.target.closest(".mm-sum-q");
    if (btn) {
      var box = btn.closest(".mm-sum");
      var open = box.classList.toggle("is-open");
      btn.setAttribute("aria-expanded", open ? "true" : "false");
      var chev = btn.querySelector(".chev");
      if (chev) chev.textContent = open ? "Hide" : "Show";
    }
  });

  renderRules();

  /* ----- on-page carousel (5 slides) ----- */
  (function () {
    var frame = $("#mm-deck-frame");
    var track = $("#mm-deck-track");
    if (!frame || !track) return;
    var slides = Array.prototype.slice.call(track.children);
    var n = slides.length;
    var i = 0;
    var sx = 0, sy = 0, drag = false;
    var prevB = $("#mm-deck-prev");
    var nextB = $("#mm-deck-next");
    var cnt = $("#mm-deck-count");
    function place() {
      var w = frame.clientWidth || slides[0].offsetWidth;
      track.style.transform = "translateX(" + (-i * w) + "px)";
    }
    function go(k) {
      if (k < 0 || k >= n) return;
      i = k;
      place();
      slides.forEach(function (s, j) { s.setAttribute("aria-hidden", j === i ? "false" : "true"); });
      if (cnt) cnt.textContent = (i + 1) + " / " + n;
      if (prevB) prevB.disabled = i === 0;
      if (nextB) nextB.disabled = i === n - 1;
    }
    window.addEventListener("resize", place);
    if (prevB) prevB.addEventListener("click", function () { go(i - 1); });
    if (nextB) nextB.addEventListener("click", function () { go(i + 1); });
    frame.addEventListener("pointerdown", function (e) {
      if (e.pointerType === "mouse" && e.button !== 0) return;
      drag = true; sx = e.clientX; sy = e.clientY;
    });
    frame.addEventListener("pointerup", function (e) {
      if (!drag) return;
      drag = false;
      var dx = e.clientX - sx, dy = e.clientY - sy;
      if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy)) go(i + (dx < 0 ? 1 : -1));
    });
    frame.addEventListener("pointercancel", function () { drag = false; });
    frame.addEventListener("keydown", function (e) {
      if (e.key === "ArrowLeft") { e.preventDefault(); go(i - 1); }
      if (e.key === "ArrowRight") { e.preventDefault(); go(i + 1); }
    });
    go(0);
  })();

  /* ----- practice mode: 10 sums, tap to reveal, mark yourself ----- */
  (function () {
    var setup = $("#mm-mode-setup");
    var play = $("#mm-mode-play");
    var done = $("#mm-mode-done");
    if (!setup || !play || !done) return;
    var session = null;

    function pool(op, band) {
      var items = [];
      DATA.rules.forEach(function (r) {
        if (!matchesOp(r, op) || !matchesBand(r, band)) return;
        (r.practice || []).forEach(function (p) {
          items.push({
            id: r.id,
            name: r.name,
            question: p.question,
            steps: p.steps || [],
            answer: p.answer
          });
        });
      });
      return items;
    }
    function shuffle(arr) {
      var a = arr.slice();
      for (var i = a.length - 1; i > 0; i--) {
        var j = Math.floor(Math.random() * (i + 1));
        var t = a[i]; a[i] = a[j]; a[j] = t;
      }
      return a;
    }
    function show(panel) {
      setup.hidden = panel !== "setup";
      play.hidden = panel !== "play";
      done.hidden = panel !== "done";
    }
    function renderPlay() {
      var q = session.items[session.i];
      var revealed = session.revealed;
      $("#mm-play-progress").textContent = "Question " + (session.i + 1) + " of " + session.items.length;
      $("#mm-play-q").textContent = q.question;
      var ans = $("#mm-play-a");
      if (revealed) {
        ans.hidden = false;
        ans.innerHTML = stepsList(q.steps) + "<p class=\"ans\">Answer: " + escapeHtml(answerText(q.answer)) + "</p>" +
          "<p class=\"hint\" style=\"margin-top:10px;color:var(--kr-muted)\">From the rule: " + escapeHtml(q.name) + " (" + escapeHtml(q.id) + ")</p>";
      } else {
        ans.hidden = true;
        ans.innerHTML = "";
      }
      $("#mm-play-show").hidden = revealed;
      $("#mm-play-marks").hidden = !revealed;
    }
    $("#mm-mode-start").addEventListener("click", function () {
      var op = $("#mm-mode-op").value;
      var band = $("#mm-mode-band").value;
      var items = shuffle(pool(op, band)).slice(0, 10);
      if (!items.length) {
        $("#mm-mode-empty").hidden = false;
        return;
      }
      $("#mm-mode-empty").hidden = true;
      session = { items: items, i: 0, got: 0, miss: 0, revealed: false };
      show("play");
      renderPlay();
    });
    $("#mm-play-show").addEventListener("click", function () {
      if (!session) return;
      session.revealed = true;
      renderPlay();
    });
    function mark(ok) {
      if (!session || !session.revealed) return;
      if (ok) session.got += 1; else session.miss += 1;
      if (session.i + 1 >= session.items.length) {
        $("#mm-play-score").textContent = "You got " + session.got + " of " + session.items.length + ".";
        var line = "Nice work. Try another set, or copy the coach prompt and go through one rule with your child.";
        if (session.got <= 3) line = "A good start. Pick one rule from the list above, practise those five sums, then try a set again.";
        else if (session.got <= 7) line = "Solid. Practise the rules you missed, then come back for another ten.";
        $("#mm-play-note").textContent = line;
        show("done");
      } else {
        session.i += 1;
        session.revealed = false;
        renderPlay();
      }
    }
    $("#mm-play-got").addEventListener("click", function () { mark(true); });
    $("#mm-play-miss").addEventListener("click", function () { mark(false); });
    $("#mm-mode-again").addEventListener("click", function () { show("setup"); session = null; });
  })();

  /* ----- copy prompt ----- */
  $$("[data-copy]").forEach(function (b) {
    b.addEventListener("click", function () {
      var sel = b.getAttribute("data-copy");
      var el = sel ? $(sel) : null;
      var text = el ? (el.textContent || "") : "";
      var msg = $("#mm-copy-msg");
      function ok() {
        b.textContent = "Copied";
        if (msg) msg.textContent = "Prompt copied. Paste it into ChatGPT, Claude or Grok.";
        setTimeout(function () { b.textContent = "Copy prompt"; }, 2000);
      }
      function fail() {
        if (msg) msg.textContent = "Could not copy automatically. Select the prompt and copy it by hand.";
      }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(ok).catch(fail);
      } else {
        fail();
      }
    });
  });
})();
