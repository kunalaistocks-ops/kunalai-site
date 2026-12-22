/* kunalai.in living layer. Motion 12.23.12 and Lenis 1.3.15 are self-hosted.
   Pages stay readable if this file never runs. */
(function () {
  "use strict";
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var fine = window.matchMedia("(pointer: fine)").matches;
  var paused = false;
  try { paused = sessionStorage.getItem("kai-motion") === "off"; } catch (e) {}

  function motionOff() { return reduce || paused; }

  function ready(fn) {
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", fn);
    else fn();
  }

  function addPause() {
    if (reduce) return;
    var bar = document.querySelector(".kn-bar");
    if (!bar || document.getElementById("kai-pause")) return;
    var b = document.createElement("button");
    b.type = "button";
    b.id = "kai-pause";
    b.className = "kai-pause";
    b.setAttribute("aria-pressed", paused ? "true" : "false");
    b.textContent = paused ? "Play motion" : "Pause motion";
    bar.appendChild(b);
    b.addEventListener("click", function () {
      paused = !paused;
      try { sessionStorage.setItem("kai-motion", paused ? "off" : "on"); } catch (e) {}
      document.documentElement.classList.toggle("kai-paused", paused);
      b.setAttribute("aria-pressed", paused ? "true" : "false");
      b.textContent = paused ? "Play motion" : "Pause motion";
      if (paused) stopField();
      else startField();
    });
    document.documentElement.classList.toggle("kai-paused", paused);
  }

  var field = { raf: 0, canvas: null, ctx: null, t: 0, mx: 0.72, my: 0.42 };

  function stopField() {
    if (field.raf) cancelAnimationFrame(field.raf);
    field.raf = 0;
  }

  function drawField() {
    var c = field.canvas, ctx = field.ctx;
    if (!c || !ctx || motionOff()) return;
    var w = c.width, h = c.height, dpr = Math.min(window.devicePixelRatio || 1, 1.5);
    var cssW = c.clientWidth, cssH = c.clientHeight;
    if (c.width !== Math.floor(cssW * dpr) || c.height !== Math.floor(cssH * dpr)) {
      c.width = Math.floor(cssW * dpr);
      c.height = Math.floor(cssH * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }
    ctx.clearRect(0, 0, cssW, cssH);
    field.t += 0.008;
    var lines = cssW < 700 ? 9 : 14;
    var i, x, y, k;
    for (i = 0; i < lines; i++) {
      ctx.beginPath();
      var hue = i === 4 ? "#E75262" : (i % 3 === 0 ? "#1C2420" : "#8A938C");
      ctx.strokeStyle = hue;
      ctx.globalAlpha = i === 4 ? 0.9 : 0.28;
      ctx.lineWidth = i === 4 ? 2.2 : 1;
      for (x = 0; x <= cssW; x += 8) {
        var nx = x / cssW;
        var pull = Math.exp(-Math.pow((nx - field.mx) * 3.2, 2)) * (field.my - 0.5) * 46;
        y = cssH * (0.18 + i * 0.05) + Math.sin(nx * 6.2 + field.t + i * 0.35) * (10 + i) + pull;
        if (x === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.stroke();
    }
    ctx.globalAlpha = 1;
    field.raf = requestAnimationFrame(drawField);
  }

  function startField() {
    field.canvas = document.getElementById("kh-line-canvas");
    if (!field.canvas || motionOff()) return;
    field.ctx = field.canvas.getContext("2d");
    stopField();
    field.raf = requestAnimationFrame(drawField);
  }

  function bindPointer() {
    var hero = document.querySelector(".kh-hero");
    if (!hero) return;
    hero.addEventListener("pointermove", function (e) {
      var r = hero.getBoundingClientRect();
      field.mx = (e.clientX - r.left) / r.width;
      field.my = (e.clientY - r.top) / r.height;
    }, { passive: true });
  }

  function splitHero() {
    var h1 = document.getElementById("kh-h1");
    if (!h1 || h1.dataset.split === "1") return;
    var lines = h1.querySelectorAll(".kh-linebit");
    if (!lines.length) return;
    h1.dataset.split = "1";
    if (motionOff() || !window.Motion) {
      lines.forEach(function (el) { el.style.opacity = "1"; el.style.transform = "none"; });
      return;
    }
    window.Motion.animate(lines, { opacity: [0, 1], y: [18, 0] }, { delay: window.Motion.stagger(0.08), duration: 0.55, ease: [0.22, 1, 0.36, 1] });
  }

  function reveals() {
    var nodes = document.querySelectorAll("[data-reveal]");
    if (!nodes.length) return;
    if (motionOff() || !window.Motion || !window.Motion.inView) {
      nodes.forEach(function (el) { el.classList.add("is-in"); });
      return;
    }
    nodes.forEach(function (el) {
      window.Motion.inView(el, function () {
        window.Motion.animate(el, { y: [16, 0] }, { duration: 0.5, ease: [0.22, 1, 0.36, 1] });
        el.classList.add("is-in");
      }, { amount: 0.2 });
    });
  }

  function hoverLift() {
    if (motionOff() || !window.Motion || !fine) return;
    document.querySelectorAll(".kh-btn, .kr-tool, .kr-b, .kh-chip, .kn-nav a").forEach(function (el) {
      el.addEventListener("pointerenter", function () {
        window.Motion.animate(el, { y: -2 }, { type: "spring", bounce: 0.2, visualDuration: 0.28 });
      });
      el.addEventListener("pointerleave", function () {
        window.Motion.animate(el, { y: 0 }, { type: "spring", bounce: 0.15, visualDuration: 0.28 });
      });
    });
  }

  function smoothScroll() {
    if (motionOff() || !fine || !window.Lenis) return;
    var lenis = new window.Lenis({ lerp: 0.12, smoothWheel: true });
    function raf(t) { lenis.raf(t); requestAnimationFrame(raf); }
    requestAnimationFrame(raf);
  }

  function progress() {
    var bar = document.getElementById("kai-progress");
    if (!bar) {
      bar = document.createElement("div");
      bar.id = "kai-progress";
      bar.setAttribute("aria-hidden", "true");
      document.body.appendChild(bar);
    }
    function tick() {
      var max = document.documentElement.scrollHeight - window.innerHeight;
      var p = max > 0 ? window.scrollY / max : 0;
      bar.style.transform = "scaleX(" + p + ")";
    }
    window.addEventListener("scroll", tick, { passive: true });
    tick();
  }

  ready(function () {
    addPause();
    progress();
    bindPointer();
    startField();
    splitHero();
    reveals();
    hoverLift();
    smoothScroll();
    document.addEventListener("visibilitychange", function () {
      if (document.hidden) stopField();
      else startField();
    });
  });
})();
