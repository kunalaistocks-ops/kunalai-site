/* Tool page behaviour (Dec 2026): sticky jump chips, folded prompts, accordions that open from links,
   and small copy buttons. Uses window.track when the page has it, so GoatCounter sees the same events. */
(function () {
  "use strict";
  var d = document;
  d.documentElement.classList.add("kt-js");
  function ev(n, p) { try { if (window.track) window.track(n, p || {}); } catch (e) {} }

  function copyText(t, ok, fail) {
    function fb() {
      var a = d.createElement("textarea"); a.value = t; a.setAttribute("readonly", ""); a.setAttribute("aria-hidden", "true");
      a.style.cssText = "position:fixed;top:0;left:0;width:2em;height:2em;padding:0;border:0;outline:none;background:transparent;opacity:0.01";
      d.body.appendChild(a); a.focus(); a.select(); try { a.setSelectionRange(0, t.length); } catch (e) {}
      var done = false; try { done = d.execCommand("copy"); } catch (e) {} d.body.removeChild(a); if (done) ok(); else fail();
    }
    if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(t).then(ok, fb); else fb();
  }

  // Open any closed accordion that holds the target, then scroll to it.
  function reveal(id, smooth) {
    if (!id) return;
    var el; try { el = d.getElementById(decodeURIComponent(id)); } catch (e) { el = null; }
    if (!el) return;
    var opened = false, p = el;
    while (p && p !== d.body) {
      if (p.tagName === "DETAILS" && !p.open) { p.open = true; opened = true; }
      p = p.parentElement;
    }
    var f = el.closest ? el.closest(".kt-fold") : null;
    if (f && !f.classList.contains("is-open")) setFold(f, true);
    if (opened || smooth) setTimeout(function () { el.scrollIntoView({ behavior: smooth ? "smooth" : "auto", block: "start" }); }, 30);
  }
  d.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest('a[href^="#"]');
    if (!a) return;
    var id = a.getAttribute("href").slice(1);
    var el = id && d.getElementById(id);
    if (!el) return;
    var closed = false, p = el;
    while (p && p !== d.body) { if (p.tagName === "DETAILS" && !p.open) { closed = true; break; } p = p.parentElement; }
    if (closed) { e.preventDefault(); history.pushState(null, "", "#" + id); reveal(id, true); }
    if (a.closest(".kt-jump")) ev("jump_nav", { to: id });
  });
  window.addEventListener("hashchange", function () { reveal(location.hash.slice(1)); });
  if (location.hash) reveal(location.hash.slice(1));

  // Folded prompts
  function setFold(f, open) {
    f.classList.toggle("is-open", open);
    var b = f.querySelector(".kt-fold-btn");
    if (b) { b.setAttribute("aria-expanded", open ? "true" : "false"); b.firstChild.nodeValue = open ? (b.getAttribute("data-less") || "Show less") : (b.getAttribute("data-more") || "Show the full prompt"); }
  }
  [].forEach.call(d.querySelectorAll(".kt-fold"), function (f) {
    var b = f.querySelector(".kt-fold-btn");
    if (!b) return;
    b.addEventListener("click", function () {
      var open = !f.classList.contains("is-open");
      setFold(f, open);
      if (open) ev("prompt_expand", { prompt: f.getAttribute("data-prompt") || "" });
      else f.scrollIntoView({ block: "nearest" });
    });
  });

  // Accordion opens are counted once each
  [].forEach.call(d.querySelectorAll("details[data-kt]"), function (x) {
    var sent = false;
    x.addEventListener("toggle", function () { if (x.open && !sent) { sent = true; ev("section_open", { section: x.getAttribute("data-kt") }); } });
  });

  // Small copy buttons: data-kt-copy holds the id of the text to copy, data-prompt names it for tracking
  [].forEach.call(d.querySelectorAll("[data-kt-copy]"), function (b) {
    var label = b.textContent;
    b.addEventListener("click", function () {
      var src = d.getElementById(b.getAttribute("data-kt-copy"));
      if (!src) return;
      copyText(src.innerText.replace(/^[\u201c"]|[\u201d"]$/g, "").trim(), function () {
        b.textContent = "Copied"; ev("prompt_copy", { prompt: b.getAttribute("data-prompt") || "" });
        setTimeout(function () { b.textContent = label; }, 2200);
      }, function () { b.textContent = "Select and copy by hand"; });
    });
  });

  // Jump chips follow the reader
  var nav = d.querySelector(".kt-jump");
  if (nav && "IntersectionObserver" in window) {
    var links = [].slice.call(nav.querySelectorAll("a[href^='#']"));
    var map = {};
    links.forEach(function (a) { var s = d.getElementById(a.getAttribute("href").slice(1)); if (s) map[s.id] = a; });
    var vis = {};
    var io = new IntersectionObserver(function (ents) {
      ents.forEach(function (en) { vis[en.target.id] = en.isIntersecting ? en.boundingClientRect.top : null; });
      var best = null, bt = Infinity;
      Object.keys(vis).forEach(function (k) { if (vis[k] !== null && vis[k] < bt) { bt = vis[k]; best = k; } });
      links.forEach(function (a) { a.classList.remove("is-on"); a.removeAttribute("aria-current"); });
      if (best && map[best]) {
        map[best].classList.add("is-on"); map[best].setAttribute("aria-current", "true");
        var ol = nav.querySelector("ol"), a = map[best];
        if (ol && ol.scrollWidth > ol.clientWidth) { var l = a.offsetLeft - ol.offsetLeft, r = l + a.offsetWidth; if (l < ol.scrollLeft || r > ol.scrollLeft + ol.clientWidth) ol.scrollTo({ left: Math.max(0, l - 16), behavior: "smooth" }); }
      }
    }, { rootMargin: "-30% 0px -55% 0px" });
    Object.keys(map).forEach(function (k) { io.observe(d.getElementById(k)); });
  }
})();

/* Prompt builder: examples fill the input, inputs fill the prompt's placeholders, the preview updates live
   and one button copies the complete prompt. Nothing typed is sent anywhere or tracked; only "copied" and
   "example used" are counted, without the text. */
(function () {
  "use strict";
  var d = document;
  function ev(n, p) { try { if (window.track) window.track(n, p || {}); } catch (e) {} }
  function esc(s) { return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;"); }
  var toastEl = null, toastT = 0;
  function toast(t) {
    if (!toastEl) { toastEl = d.createElement("div"); toastEl.className = "kt-toast"; toastEl.setAttribute("aria-hidden", "true"); d.body.appendChild(toastEl); }
    toastEl.textContent = t; toastEl.classList.add("on"); clearTimeout(toastT);
    toastT = setTimeout(function () { toastEl.classList.remove("on"); }, 2600);
  }
  function copyText(t, ok, fail) {
    function fb() {
      var a = d.createElement("textarea"); a.value = t; a.setAttribute("readonly", ""); a.setAttribute("aria-hidden", "true");
      a.style.cssText = "position:fixed;top:0;left:0;width:2em;height:2em;padding:0;border:0;outline:none;background:transparent;opacity:0.01";
      d.body.appendChild(a); a.focus(); a.select(); try { a.setSelectionRange(0, t.length); } catch (e) {}
      var done = false; try { done = d.execCommand("copy"); } catch (e) {} d.body.removeChild(a); if (done) ok(); else fail();
    }
    if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(t).then(ok, fb); else fb();
  }
  [].forEach.call(d.querySelectorAll("[data-kt-builder]"), function (root) {
    var name = root.getAttribute("data-kt-builder");
    var pre = d.getElementById(root.getAttribute("data-src"));
    if (!pre) return;
    var tpl = pre.textContent;
    var slots = [].slice.call(root.querySelectorAll("[data-kt-slot]"));
    var btn = root.querySelector("[data-kt-build]");
    var msg = root.querySelector(".kt-msg");
    function build(html) {
      var out = html ? esc(tpl) : tpl;
      slots.forEach(function (s) {
        var v = (s.value || "").trim().replace(/\s+/g, " ");
        if (!v) return;
        var tok = s.getAttribute("data-kt-slot");
        var rep = (s.getAttribute("data-kt-prefix") || "") + v;
        if (html) { tok = esc(tok); rep = esc(s.getAttribute("data-kt-prefix") || "") + "<mark>" + esc(v) + "</mark>"; }
        out = out.split(tok).join(rep);
      });
      return out;
    }
    function update() { pre.innerHTML = build(true); var m = pre.querySelector("mark"); if (m) pre.scrollTop = Math.max(0, m.offsetTop - pre.offsetTop - 60); }
    slots.forEach(function (s) { s.addEventListener("input", function () {
      [].forEach.call(root.querySelectorAll('[data-kt-chip][data-for="' + s.id + '"]'), function (c) { c.setAttribute("aria-pressed", c.getAttribute("data-kt-chip") === s.value ? "true" : "false"); });
      update(); }); });
    [].forEach.call(root.querySelectorAll("[data-kt-chip]"), function (c) {
      c.setAttribute("aria-pressed", "false");
      c.addEventListener("click", function () {
        var inp = d.getElementById(c.getAttribute("data-for")); if (!inp) return;
        inp.value = c.getAttribute("data-kt-chip");
        inp.dispatchEvent(new Event("input"));
        ev("example_chip", { prompt: name, chip: c.getAttribute("data-name") || "" });
      });
    });
    if (btn) {
      var label = btn.textContent;
      btn.addEventListener("click", function () {
        var personal = slots.some(function (s) { return (s.value || "").trim(); });
        copyText(build(false), function () {
          btn.textContent = "Copied"; if (msg) { msg.classList.add("sr"); msg.textContent = "Prompt copied. Paste it into ChatGPT, Claude or any AI chat."; }
          toast("Prompt copied. Paste it into any AI chat.");
          ev("prompt_copy", { prompt: name, source: "builder", personalised: personal ? "yes" : "no" });
          setTimeout(function () { btn.textContent = label; }, 2500);
        }, function () {
          var f = pre.closest(".kt-fold"); if (f) { f.classList.add("is-open"); }
          try { var r = d.createRange(); r.selectNodeContents(pre); var sel = window.getSelection(); sel.removeAllRanges(); sel.addRange(r); } catch (e) {}
          if (msg) { msg.classList.remove("sr"); msg.textContent = "Clipboard blocked? The prompt is selected below. Copy it by hand."; }
        });
      });
    }
    update();
  });
})();
