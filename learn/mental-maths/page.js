/* Test your child: 3 levels, 5 questions each. No server storage. */
(function () {
  "use strict";

  var STORE_KEY = "mm-quiz-best";
  var TOTAL_Q = 15;

  var LEVELS = [
    {
      id: "warm-up",
      name: "Level 1",
      title: "Warm-up",
      questions: [
        q(8, "+", 7, 15, [15, 14, 16, 13],
          "Make a ten. Take 2 from the 7 so the 8 becomes 10. Then add whatever is left of the 7.",
          "8 plus 2 is 10, and 5 is left, so 10 plus 5 is 15."),
        q(6, "+", 7, 13, [13, 12, 14, 16],
          "This is a near double. Double the 6, then add the extra 1 from the 7.",
          "Double 6 is 12, then one more is 13."),
        q(15, "-", 8, 7, [7, 8, 6, 9],
          "Count up from 8 to 15. How many steps do you take?",
          "From 8 up to 15 is 7 steps, so 15 minus 8 is 7."),
        q(12, "×", 10, 120, [120, 102, 21, 112],
          "Times 10 means slide a zero onto the end of 12.",
          "12 with a zero on the end is 120."),
        q(8, "×", 5, 40, [40, 45, 35, 80],
          "Times 5 is times 10, then halve. First make 8 times 10, then take half of that.",
          "8 times 10 is 80, and half of 80 is 40.")
      ]
    },
    {
      id: "tricks",
      name: "Level 2",
      title: "Clever tricks",
      questions: [
        q(58, "+", 39, 97, [97, 98, 87, 99],
          "Round 39 up to 40, add that to 58, then take 1 back because you added 1 too many.",
          "58 plus 40 is 98, then take 1 back to get 97."),
        q(36, "+", 47, 83, [83, 73, 84, 93],
          "Add left to right. First the tens, then the ones, then put the two parts together.",
          "30 plus 40 is 70, and 6 plus 7 is 13. 70 plus 13 is 83."),
        q(74, "-", 29, 45, [45, 44, 55, 43],
          "Round 29 to 30, take 30 from 74, then put 1 back because you took away 1 too many.",
          "74 minus 30 is 44, then put 1 back to get 45."),
        q(23, "×", 9, 207, [207, 230, 217, 203],
          "Times 9 is times 10, then take away one lot of the same number. Think 23 times 10, minus 23.",
          "23 times 10 is 230, minus 23 is 207."),
        q(36, "×", 5, 180, [180, 360, 150, 186],
          "Times 5 is times 10, then halve. First make 36 times 10, then take half of that.",
          "36 times 10 is 360, and half of 360 is 180.")
      ]
    },
    {
      id: "challenge",
      name: "Level 3",
      title: "Challenge",
      questions: [
        q(47, "×", 6, 282, [282, 242, 246, 302],
          "Split 47 into 40 and 7. Multiply each part by 6, then add the two results.",
          "40 times 6 is 240, and 7 times 6 is 42. 240 plus 42 is 282."),
        q(16, "×", 25, 400, [400, 4000, 250, 160],
          "Times 25 is the same as times 100, then divide by 4. Or find a quarter of 16, then multiply by 100.",
          "A quarter of 16 is 4, and 4 times 100 is 400."),
        q(84, "÷", 4, 21, [21, 24, 20, 22],
          "Split 84 into 80 and 4. Divide each part by 4, then add.",
          "80 divided by 4 is 20, and 4 divided by 4 is 1. 20 plus 1 is 21."),
        q(72, "÷", 6, 12, [12, 16, 18, 8],
          "Divide by 6 in two steps: first divide by 2, then divide that result by 3.",
          "72 divided by 2 is 36, and 36 divided by 3 is 12."),
        q(32, "×", 11, 352, [352, 322, 362, 332],
          "For a two-digit number times 11, write the two digits, and put their sum in the middle.",
          "3 and 2 at the ends, and 3 plus 2 is 5 in the middle, so 352.")
      ]
    }
  ];

  function q(a, op, b, answer, choices, hint, why) {
    return { a: a, op: op, b: b, answer: answer, choices: choices, hint: hint, why: why };
  }

  function compute(a, op, b) {
    if (op === "+") return a + b;
    if (op === "-") return a - b;
    if (op === "×") return a * b;
    if (op === "÷") {
      if (!b || a % b !== 0) throw new Error("bad division " + a + "/" + b);
      return a / b;
    }
    throw new Error("bad op " + op);
  }

  function verifyAll() {
    var i, j, item, got, hintRe;
    for (i = 0; i < LEVELS.length; i++) {
      if (LEVELS[i].questions.length !== 5) throw new Error("level size " + LEVELS[i].id);
      for (j = 0; j < LEVELS[i].questions.length; j++) {
        item = LEVELS[i].questions[j];
        got = compute(item.a, item.op, item.b);
        if (got !== item.answer) throw new Error("math " + item.a + item.op + item.b);
        if (item.choices.indexOf(item.answer) === -1 || unique(item.choices).length !== 4) {
          throw new Error("choices " + item.a + item.op + item.b);
        }
        hintRe = new RegExp("(^|\\D)" + item.answer + "(\\D|$)");
        if (hintRe.test(item.hint)) throw new Error("hint leaks " + item.answer);
      }
    }
  }

  function unique(arr) {
    return arr.filter(function (v, i) { return arr.indexOf(v) === i; });
  }

  function shuffle(arr) {
    var a = arr.slice(), i, j, t;
    for (i = a.length - 1; i > 0; i--) {
      j = Math.floor(Math.random() * (i + 1));
      t = a[i]; a[i] = a[j]; a[j] = t;
    }
    return a;
  }

  function levelStars(correct) {
    if (correct >= 5) return 3;
    if (correct >= 3) return 2;
    if (correct >= 1) return 1;
    return 0;
  }

  function starSvg(on) {
    return '<svg class="mm-star' + (on ? " is-on" : "") + '" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.8l2.6 5.8 6.3.6-4.8 4.3 1.5 6.2L12 16.6 6.4 19.7l1.5-6.2-4.8-4.3 6.3-.6z"/></svg>';
  }

  function starsRow(n, max, cls) {
    var i, html = '<div class="mm-stars' + (cls ? " " + cls : "") + '" role="img" aria-label="' + n + " of " + max + ' stars">';
    for (i = 1; i <= max; i++) html += starSvg(i <= n);
    return html + "</div>";
  }

  function spokenOp(op) {
    return { "+": "plus", "-": "minus", "×": "times", "÷": "divided by" }[op] || op;
  }

  function readBest() {
    try {
      var raw = localStorage.getItem(STORE_KEY);
      if (!raw) return 0;
      var n = JSON.parse(raw);
      if (typeof n === "number") return Math.max(0, Math.min(TOTAL_Q, n));
      if (n && typeof n.best === "number") return Math.max(0, Math.min(TOTAL_Q, n.best));
      return 0;
    } catch (e) {
      return 0;
    }
  }

  function writeBest(n) {
    try { localStorage.setItem(STORE_KEY, JSON.stringify({ best: n })); } catch (e) {}
  }

  /* ---------- copy prompt ---------- */
  function bindCopy(root) {
    (root || document).querySelectorAll("[data-copy]").forEach(function (b) {
      if (b.getAttribute("data-bound") === "1") return;
      b.setAttribute("data-bound", "1");
      b.addEventListener("click", function () {
        var sel = b.getAttribute("data-copy");
        var src = document.querySelector(sel);
        if (!src) return;
        var text = (src.innerText || src.textContent || "").trim();
        var msg = document.getElementById("mm-copy-msg");
        var label = b.getAttribute("data-copied-label") || "Copied";
        function ok() {
          var prev = b.textContent;
          b.textContent = label;
          if (msg) msg.textContent = "Copied. Paste it into ChatGPT, Claude or Grok.";
          setTimeout(function () { b.textContent = prev; }, 2000);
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
  }

  /* ---------- quiz state ---------- */
  var state = null;
  var root = document.getElementById("mm-quiz-root");

  function freshState() {
    return {
      view: "start",
      level: 0,
      qIndex: 0,
      answered: false,
      correctThis: false,
      hintOpen: false,
      stars: 0,
      levelCorrect: [0, 0, 0],
      order: LEVELS.map(function (lv) {
        return lv.questions.map(function (item) { return shuffle(item.choices); });
      })
    };
  }

  function currentQ() {
    return LEVELS[state.level].questions[state.qIndex];
  }

  function render() {
    if (!root) return;
    if (state.view === "start") renderStart();
    else if (state.view === "question") renderQuestion();
    else if (state.view === "level") renderLevelEnd();
    else if (state.view === "end") renderEnd();
    bindCopy(root);
    var focus = root.querySelector("[data-focus]");
    if (focus) focus.focus();
  }

  function hud() {
    var lv = LEVELS[state.level];
    var qn = state.qIndex + 1;
    var pct = Math.round((state.stars / TOTAL_Q) * 100);
    return (
      '<div class="mm-hud">' +
        '<div class="mm-hud-row"><span>' + lv.name + ": " + lv.title + "</span>" +
        "<span>Question " + qn + " of 5</span></div>" +
        '<div class="mm-hud-row"><span>Stars <strong id="mm-star-count">' + state.stars + "</strong> / " + TOTAL_Q + "</span></div>" +
        '<div class="mm-bar" aria-hidden="true"><span id="mm-bar-fill" style="width:' + pct + '%"></span></div>' +
      "</div>"
    );
  }

  function renderStart() {
    var best = readBest();
    var bestLine = best ? "<p class=\"mm-quiz-lead\">Best so far: " + best + " of " + TOTAL_Q + " stars.</p>" : "";
    root.innerHTML =
      '<p class="mm-quiz-lead">Three short levels, five questions each. Tap an answer. A hint teaches a trick, but it never gives the answer first. Nothing is stored on a server.</p>' +
      bestLine +
      '<div class="mm-card">' +
        '<p class="mm-fine" style="margin-top:0">Level 1 Warm-up, Level 2 Clever tricks, Level 3 Challenge. Ages 7 to 11.</p>' +
        '<button class="btn" type="button" id="mm-start" data-focus>Start the warm-up</button>' +
      "</div>";
    document.getElementById("mm-start").addEventListener("click", function () {
      state = freshState();
      state.view = "question";
      render();
      document.getElementById("quiz").scrollIntoView({ behavior: "smooth", block: "start" });
    });
  }

  function renderQuestion() {
    var item = currentQ();
    var choices = state.order[state.level][state.qIndex];
    var i, html, fb = "", why = "", next = "";
    html = '<div class="mm-card" id="mm-q-card">' + hud();
    html += '<p class="mm-q" id="mm-q-text">What is ' + item.a + " " + item.op + " " + item.b + "?</p>";
    html += '<div class="mm-choices" role="group" aria-label="Answers">';
    for (i = 0; i < choices.length; i++) {
      var val = choices[i];
      var extra = "";
      if (state.answered) {
        if (val === item.answer) extra += " is-right";
        if (val === state.picked && val !== item.answer) extra += " is-wrong";
        if (val === state.picked) extra += " is-picked";
      }
      html += '<button class="mm-choice' + extra + '" type="button" data-answer="' + val + '"' +
        (val === item.answer ? ' data-correct="true"' : "") +
        (state.answered ? " disabled" : "") + ">" + val + "</button>";
    }
    html += "</div>";
    if (!state.answered) {
      html += '<button class="btn btn-ghost mm-hint-btn" type="button" id="mm-hint-btn" aria-expanded="' + (state.hintOpen ? "true" : "false") + '" aria-controls="mm-hint">Need a hint?</button>';
    }
    html += '<div class="mm-hint' + (state.hintOpen ? " is-open" : "") + '" id="mm-hint"><strong>A hint, not the answer</strong>' + escapeHtml(item.hint) + "</div>";
    if (state.answered) {
      if (state.correctThis) {
        fb = '<div class="mm-fb is-yes" id="mm-fb" role="status">Yes. A star for that.</div>';
      } else {
        fb = '<div class="mm-fb is-no" id="mm-fb" role="status">Not this time. The answer is ' + item.answer + ".</div>";
      }
      why = '<p class="mm-why">' + escapeHtml(item.why) + "</p>";
      next = '<div class="mm-actions"><button class="btn" type="button" id="mm-next" data-focus>' +
        (state.qIndex < 4 ? "Next question" : "See your level stars") + "</button></div>";
    }
    html += fb + why + next + "</div>";
    root.innerHTML = html;

    if (!state.answered) {
      root.querySelectorAll(".mm-choice").forEach(function (btn) {
        btn.addEventListener("click", function () { onPick(Number(btn.getAttribute("data-answer"))); });
      });
      var hintBtn = document.getElementById("mm-hint-btn");
      if (hintBtn) {
        hintBtn.addEventListener("click", function () {
          state.hintOpen = !state.hintOpen;
          var box = document.getElementById("mm-hint");
          box.classList.toggle("is-open", state.hintOpen);
          hintBtn.setAttribute("aria-expanded", state.hintOpen ? "true" : "false");
          hintBtn.textContent = state.hintOpen ? "Hide the hint" : "Need a hint?";
        });
      }
    } else {
      document.getElementById("mm-next").addEventListener("click", onNext);
    }
  }

  function onPick(val) {
    if (state.answered) return;
    var item = currentQ();
    state.answered = true;
    state.picked = val;
    state.correctThis = val === item.answer;
    if (state.correctThis) {
      state.stars += 1;
      state.levelCorrect[state.level] += 1;
    }
    render();
  }

  function onNext() {
    state.answered = false;
    state.correctThis = false;
    state.hintOpen = false;
    state.picked = null;
    if (state.qIndex < 4) {
      state.qIndex += 1;
      state.view = "question";
    } else {
      state.view = "level";
    }
    render();
  }

  function renderLevelEnd() {
    var lv = LEVELS[state.level];
    var correct = state.levelCorrect[state.level];
    var gained = levelStars(correct);
    var last = state.level === LEVELS.length - 1;
    var pct = Math.round((state.stars / TOTAL_Q) * 100);
    root.innerHTML =
      '<div class="mm-card" id="mm-level-card">' +
        '<div class="mm-hud-row"><span>' + lv.name + ": " + lv.title + "</span>" +
        "<span>Stars <strong>" + state.stars + "</strong> / " + TOTAL_Q + "</span></div>" +
        '<div class="mm-bar" aria-hidden="true"><span style="width:' + pct + '%"></span></div>' +
        '<p class="mm-end-total" data-focus tabindex="-1" style="margin-top:18px">Level complete</p>' +
        starsRow(gained, 3, "is-lg") +
        '<p class="mm-end-sub">You got ' + correct + " of 5 right. " + gained + " of 3 level stars.</p>" +
        '<div class="mm-actions" style="justify-content:center">' +
          (last
            ? '<button class="btn" type="button" id="mm-see-end">See your total stars</button>'
            : '<button class="btn" type="button" id="mm-next-level">Start ' + LEVELS[state.level + 1].name + ": " + LEVELS[state.level + 1].title + "</button>") +
        "</div>" +
      "</div>";
    var go = document.getElementById("mm-see-end") || document.getElementById("mm-next-level");
    go.addEventListener("click", function () {
      if (last) {
        var best = readBest();
        if (state.stars > best) writeBest(state.stars);
        state.view = "end";
      } else {
        state.level += 1;
        state.qIndex = 0;
        state.answered = false;
        state.hintOpen = false;
        state.view = "question";
      }
      render();
    });
  }

  function renderEnd() {
    var best = readBest();
    var i, rec = "";
    for (i = 0; i < LEVELS.length; i++) {
      rec += '<div class="mm-level-rec"><span>' + LEVELS[i].name + ": " + LEVELS[i].title +
        " (" + state.levelCorrect[i] + " of 5)</span>" +
        starsRow(levelStars(state.levelCorrect[i]), 3) + "</div>";
    }
    root.innerHTML =
      '<div class="mm-card" id="mm-end-card">' +
        '<p class="mm-end-total" data-focus tabindex="-1" id="mm-end-total">' + state.stars + " of " + TOTAL_Q + " stars</p>" +
        starsRow(state.stars, TOTAL_Q, "is-lg is-total") +
        '<p class="mm-end-sub" id="mm-end-best">Best on this device: ' + best + " of " + TOTAL_Q + ". Nothing was sent to a server.</p>" +
        rec +
        '<div class="mm-actions" style="justify-content:center;margin-bottom:16px">' +
          '<button class="btn" type="button" id="mm-again">Play again</button>' +
        "</div>" +
        '<p class="mm-fine">Try the prompt with ChatGPT, Claude or Grok.</p>' +
        '<div class="mm-copy-row">' +
          '<button class="btn btn-ghost" type="button" data-copy="#mm-prompt-text" data-copied-label="Copied">Copy the prompt</button>' +
        "</div>" +
      "</div>";
    document.getElementById("mm-again").addEventListener("click", function () {
      state = freshState();
      state.view = "question";
      render();
      document.getElementById("quiz").scrollIntoView({ behavior: "smooth", block: "start" });
    });
  }

  function escapeHtml(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  }

  /* Boot */
  try { verifyAll(); } catch (err) { console.error(err); }
  state = freshState();
  bindCopy(document);
  render();

  /* Expose a tiny test hook for headless checks, no personal data. */
  window.MM_QUIZ = {
    levels: LEVELS,
    compute: compute,
    levelStars: levelStars,
    getState: function () { return state; }
  };
})();
