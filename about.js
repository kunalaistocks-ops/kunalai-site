(function () {
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var $ = function (s) { return document.querySelector(s); };
  var $$ = function (s) { return [].slice.call(document.querySelectorAll(s)); };

  if (!reduce && "IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        entry.target.querySelectorAll(".draw").forEach(function (p) { p.classList.add("on"); });
      });
    }, { threshold: 0.35 });
    $$(".watch").forEach(function (el) { io.observe(el); });
  } else {
    $$(".draw").forEach(function (p) { p.classList.add("on"); });
  }

  var stages = [
    { tag: "20+ YEARS", co: "Indian media", yr: "Disney, UTV and Zoom TV", role: "Built brands and businesses", win: "20+ years in Indian media. Built brands and businesses at Disney, UTV and Zoom TV." },
    { tag: "JUN TO OCT 2024", co: "GIFT City", yr: "Jun to Oct 2024", role: "Head of Marketing", win: "Head of Marketing at GIFT City, Jun to Oct 2024." },
    { tag: "NOV 2024 TO NOV 2025", co: "Fashion Entrepreneur Fund", yr: "Nov 2024 to Nov 2025", role: "Head of Marketing", win: "Head of Marketing at Fashion Entrepreneur Fund. Worked on Pitch To Get Rich on JioHotstar." },
    { tag: "NOV 2024 TO PRESENT", co: "ImagiNXT", yr: "Nov 2024 to present", role: "Head of Business Strategy and Marketing", win: "Head of Business Strategy and Marketing at ImagiNXT." },
    { tag: "NOW", co: "kunalai.in", yr: "Now", role: "First product built with AI", win: "kunalai.in is the first product built with AI. 1,100 free real-world prompts." }
  ];

  var plot = $("#plot");
  if (plot) {
    var W = 1200, H = 180, base = 120;
    function yAt(x) {
      var u = x / W;
      var amp = 16 + u * 52;
      return base - amp * Math.sin(u * 5.2);
    }
    var d = "";
    for (var x = 0; x <= W; x += 6) d += (x ? "L" : "M") + x + "," + yAt(x).toFixed(1);
    $("#sig").setAttribute("d", d);
    var nodes = "";
    var chips = "";
    stages.forEach(function (s, i) {
      var y = yAt(s.x = [0.08, 0.32, 0.52, 0.74, 0.92][i] * W);
      nodes += '<button type="button" class="node" role="tab" aria-selected="false" aria-label="' + s.co + '" data-i="' + i + '" style="left:' + (s.x / W * 100) + '%;top:' + (y / H * 100) + '%"></button>';
      chips += '<button type="button" role="tab" aria-selected="false" data-i="' + i + '"><small>' + s.tag + '</small><b>' + s.co + '</b></button>';
    });
    $("#nodes").innerHTML = nodes;
    $("#stages").innerHTML = chips;
    var cur = 0, paused = false;
    function show(i, user) {
      if (user) paused = true;
      cur = (i + stages.length) % stages.length;
      var s = stages[cur];
      $("#r-co").textContent = s.co;
      $("#r-role").textContent = s.role + " · " + s.yr;
      $("#r-win").textContent = s.win;
      $$("#plot [data-i], #stages [data-i]").forEach(function (b) {
        b.setAttribute("aria-selected", String(+b.dataset.i === cur));
      });
    }
    function onClick(e) {
      var b = e.target.closest("[data-i]");
      if (b) show(+b.dataset.i, true);
    }
    plot.addEventListener("click", onClick);
    $("#stages").addEventListener("click", onClick);
    $("#prev").onclick = function () { show(cur - 1, true); };
    $("#next").onclick = function () { show(cur + 1, true); };
    show(0);
    if (!reduce) {
      var seen = false;
      if ("IntersectionObserver" in window) {
        new IntersectionObserver(function (es) { seen = es[0].isIntersecting; }).observe(plot);
      }
      setInterval(function () { if (seen && !paused) show(cur + 1); }, 5000);
    }
  }

  var lines = [
    "Plan a week of family dinners that fit a real budget.",
    "Help me choose gifts that feel personal, with a limit for each.",
    "Write a short toast that sounds like me, not a template."
  ];
  var typed = $("#typed");
  if (typed) {
    if (reduce) {
      typed.textContent = lines[0];
    } else {
      var li = 0, ci = 0;
      function tick() {
        var line = lines[li];
        ci += 1;
        typed.textContent = line.slice(0, ci);
        if (ci >= line.length) {
          li = (li + 1) % lines.length;
          ci = 0;
          setTimeout(tick, 1400);
        } else {
          setTimeout(tick, 28);
        }
      }
      tick();
    }
  }

  var num = $("#count");
  if (num && !reduce) {
    var started = false;
    function run() {
      if (started) return;
      started = true;
      var n = 1100, t0 = performance.now();
      function frame(now) {
        var p = Math.min(1, (now - t0) / 900);
        num.textContent = Math.round(n * p).toLocaleString("en-US");
        if (p < 1) requestAnimationFrame(frame);
      }
      requestAnimationFrame(frame);
    }
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (es) { if (es[0].isIntersecting) run(); }, { threshold: 0.5 }).observe(num);
    } else run();
  }
})();
