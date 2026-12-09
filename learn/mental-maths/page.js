/* Mental Maths playground. Logic from Kunal's HTML, with hard-rule fixes only. */
(function () {
  "use strict";

  var $ = function (id) { return document.getElementById(id); };

  function rand(a, b) {
    return Math.floor(Math.random() * (b - a + 1)) + a;
  }


  function hintSplit(verb, tens, ones, answer) {
    var numbered = verb + " " + tens + " first, then " + ones + ".";
    var re = new RegExp("(^|\\D)" + answer + "(\\D|$)");
    if (re.test(numbered)) {
      return verb === "Add"
        ? "Split the number you are adding into tens and ones. Add the tens first, then the ones."
        : "Split the number you are taking away into tens and ones. Subtract the tens first, then the ones.";
    }
    return numbered;
  }

  function make(l) {
    var a, b, tens, ones;
    if (l === 1) {
      a = rand(3, 12);
      b = rand(2, 9);
      return {
        q: a + " × " + b,
        a: a * b,
        h: "Try adding " + a + " a total of " + b + " times, or split " + b + " into smaller numbers."
      };
    }
    a = rand(l === 2 ? 45 : 12, l === 2 ? 150 : 65);
    b = rand(2, l === 2 ? 89 : 29);
    if (Math.random() < 0.35) {
      if (b > a) { var t = a; a = b; b = t; }
      tens = Math.floor(b / 10) * 10;
      ones = b % 10;
      return {
        q: a + " - " + b,
        a: a - b,
        h: hintSplit("Subtract", tens, ones, a - b)
      };
    }
    tens = Math.floor(b / 10) * 10;
    ones = b % 10;
    return {
      q: a + " + " + b,
      a: a + b,
      h: hintSplit("Add", tens, ones, a + b)
    };
  }

  function parseQuestion(q) {
    var m = q.match(/^(\d+)\s*([+×x*-]|-)\s*(\d+)$/);
    if (!m) return null;
    var x = Number(m[1]), op = m[2], y = Number(m[3]);
    if (op === "+") return x + y;
    if (op === "×" || op === "x" || op === "*") return x * y;
    if (op === "-") return x - y;
    return null;
  }

  /* ----- Brain Arcade ----- */
  var n = 0, points = 0, current, done = false, miss = false;

  function render() {
    done = false;
    miss = false;
    current = make(+$("level").value);
    $("round").textContent = "Mission " + (n + 1) + "/10";
    $("score").textContent = "⭐ " + points + " points";
    $("progress").style.width = (n * 10) + "%";
    $("question").textContent = current.q;
    $("feedback").textContent = "";
    $("next").hidden = true;
    $("hint").hidden = false;

    var opts = new Set([current.a]);
    var guard = 0;
    while (opts.size < 4 && guard < 80) {
      opts.add(Math.max(0, current.a + rand(-12, 12)));
      guard++;
    }
    var extra = 1;
    while (opts.size < 4) {
      opts.add(current.a + extra);
      extra += 1;
    }

    $("choices").replaceChildren();
    Array.from(opts).sort(function () { return Math.random() - 0.5; }).forEach(function (v) {
      var b = document.createElement("button");
      b.type = "button";
      b.textContent = v;
      if (v === current.a) b.setAttribute("data-correct", "true");
      b.onclick = function () {
        if (done) return;
        if (v !== current.a) {
          miss = true;
          b.disabled = true;
          $("feedback").textContent = "Not quite! " + current.h;
          return;
        }
        done = true;
        points += miss ? 1 : 2;
        $("score").textContent = "⭐ " + points + " points";
        $("feedback").textContent = "🎉 Brain power unlocked!";
        $("next").hidden = false;
        $("hint").hidden = true;
        Array.from($("choices").children).forEach(function (x) { x.disabled = true; });
      };
      $("choices").append(b);
    });
  }

  function reset() {
    n = 0;
    points = 0;
    render();
  }

  $("restart").onclick = reset;
  $("level").onchange = reset;
  $("hint").onclick = function () {
    $("feedback").textContent = current.h;
  };
  $("next").onclick = function () {
    if (++n < 10) {
      render();
    } else {
      $("question").textContent = "🎉 Mission complete!";
      $("question").id = "question";
      $("choices").replaceChildren();
      $("feedback").textContent = "You earned " + points + " out of 20 points. Every try makes you stronger.";
      $("next").hidden = true;
      $("progress").style.width = "100%";
      $("round").textContent = "10/10 complete";
      $("hint").hidden = true;
    }
  };
  reset();

  $("lets-play").onclick = function () {
    $("play").scrollIntoView({ behavior: "smooth", block: "start" });
  };

  /* ----- Beat the Grown-ups ----- */
  var d = 0, ds = [0, 0], dq, questions = [];

  function duelNext() {
    if (d === 10) {
      $("duelform").hidden = true;
      $("duelq").textContent = ds[0] === ds[1] ? "🤝 A tie!" : ds[0] > ds[1] ? "🏆 Kid wins!" : "🏆 Grown-up wins!";
      $("duelstatus").textContent = "Kid " + ds[0] + " / 5 • Grown-up " + ds[1] + " / 5";
      $("duelstart").hidden = false;
      return;
    }
    dq = questions[Math.floor(d / 2)];
    $("duelstatus").textContent = (d % 2 ? "Grown-up" : "Kid") + " • Question " + (Math.floor(d / 2) + 1) + "/5";
    $("duelq").textContent = dq.q;
    $("duelanswer").value = "";
  }

  $("duelstart").onclick = function () {
    d = 0;
    ds = [0, 0];
    questions = Array.from({ length: 5 }, function () { return make(0); });
    $("duelstart").hidden = true;
    $("duelform").hidden = false;
    $("duelfeedback").textContent = "Take turns and keep answers secret.";
    duelNext();
  };

  $("duelform").onsubmit = function (e) {
    e.preventDefault();
    if (Number($("duelanswer").value) === dq.a) ds[d % 2]++;
    d++;
    $("duelfeedback").textContent = "Answer recorded. Pass the device.";
    duelNext();
  };

  /* ----- Build Your Coach ----- */
  function prompt() {
    $("prompt").value =
      "Act as a playful mental maths coach for a child aged " + $("age").value +
      ", with a parent present. Use " + $("theme").value.toLowerCase() +
      " as the theme. Practise " + $("skill").value.toLowerCase() +
      " at a " + $("difficulty").value.toLowerCase() +
      " difficulty. Teach one clever mental maths rule with a worked example, then ask one new question at a time. Wait for the child to try. Never reveal the answer before an attempt. If they struggle, offer a small hint and another try. Explain the reasoning after they answer. Keep it encouraging, adapt the difficulty, and finish after 10 minutes with a recap and one fun challenge. Do not ask for personal information.";
  }

  ["age", "theme", "skill", "difficulty"].forEach(function (id) {
    $(id).onchange = prompt;
  });
  prompt();

  $("copy").onclick = async function () {
    try {
      await navigator.clipboard.writeText($("prompt").value);
      $("copystatus").textContent = "Copied! Your coach is ready.";
    } catch (err) {
      $("prompt").select();
      $("copystatus").textContent = "Select and copy the prompt manually.";
    }
  };

  window.KG = {
    make: make,
    parseQuestion: parseQuestion,
    getArcade: function () {
      return { n: n, points: points, current: current, done: done, miss: miss };
    },
    getDuel: function () {
      return { d: d, scores: ds.slice(), question: dq, questions: questions.slice() };
    }
  };
})();
