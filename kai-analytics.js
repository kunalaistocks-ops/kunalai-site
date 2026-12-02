/* kunalai.in shared analytics bridge (loaded on every page by scripts/kr_shell.py).
   Privacy first: no cookies, no fingerprinting, no personal data, Do Not Track respected.
   Off until a counter is switched on: set GC below to your GoatCounter site code
   (the part before .goatcounter.com, for example "kunalai"). Leave it empty to stay off.
   What it does when on:
   1. GoatCounter counts page views (cookie-free).
   2. Every event the pages already raise with track(name, props) is forwarded as
      "event/<name>/<page>". Pages push those events to window.dataLayer; this file listens.
   3. Clicks on [data-kr-ev] elements (featured tools, newsletter block) and on any
      LinkedIn newsletter follow link are counted. "Copy prompt" clicks are counted on pages
      that have no track() of their own (the prompt library). */
(function () {
  "use strict";
  var GC = "kunalai";   // GoatCounter site code (kunalai.goatcounter.com). Empty = counter off.

  var host = location.hostname;
  var local = host === "localhost" || host === "127.0.0.1" || host === "";
  var dnt = navigator.doNotTrack === "1" || window.doNotTrack === "1" || navigator.msDoNotTrack === "1";
  var on = !!GC && !local && !dnt;
  var queue = [], ready = false;

  function slug(s) { return String(s || "").toLowerCase().replace(/[^a-z0-9_-]+/g, "-").replace(/^-+|-+$/g, "").slice(0, 60); }
  function pageSlug() { var p = location.pathname.replace(/index\.html$/, "").replace(/\.html$/, "").replace(/^\/+|\/+$/g, ""); return slug(p.replace(/\//g, "-")) || "home"; }

  function send(name, props) {
    if (!on) return;
    var item = props && (props.item || props.page) ? slug(props.item || props.page) : pageSlug();
    var rec = { path: "event/" + slug(name) + "/" + item, title: name, event: true };
    if (ready && window.goatcounter && window.goatcounter.count) window.goatcounter.count(rec); else queue.push(rec);
  }

  if (on) {
    window.goatcounter = window.goatcounter || {};
    var s = document.createElement("script");
    s.async = true;
    s.setAttribute("data-goatcounter", "https://" + GC + ".goatcounter.com/count");
    s.src = "https://gc.zgo.at/count.js";
    s.onload = function () { ready = true; while (queue.length) { try { window.goatcounter.count(queue.shift()); } catch (e) {} } };
    document.head.appendChild(s);
  }

  // Bridge: forward everything pushed to dataLayer (existing track() functions already do this).
  var dl = window.dataLayer = window.dataLayer || [];
  function fwd(o) { if (o && o.event) send(o.event, o); }
  for (var i = 0; i < dl.length; i++) fwd(dl[i]);
  var orig = dl.push;
  dl.push = function () { for (var j = 0; j < arguments.length; j++) fwd(arguments[j]); return orig.apply(dl, arguments); };

  // Public helper for shared components (feedback block, featured tools, newsletter block).
  window.kaiTrack = function (name, props) {
    var o = { event: name, page: pageSlug(), t: Date.now() };
    if (props) for (var k in props) o[k] = props[k];
    dl.push(o);
  };

  document.addEventListener("click", function (e) {
    var t = e.target;
    if (!t || !t.closest) return;
    var tag = t.closest("[data-kr-ev]");
    if (tag) { window.kaiTrack(tag.getAttribute("data-kr-ev"), { item: tag.getAttribute("data-item") || undefined, from: tag.getAttribute("data-from") || undefined }); return; }
    var a = t.closest("a[href*='newsletter-follow']");
    if (a) { window.kaiTrack("newsletter_click", { item: "follow-link" }); return; }
    if (!window.track) {
      var b = t.closest("button,a");
      if (b && /^\s*copy\b/i.test(b.textContent || "")) window.kaiTrack("prompt_copy", {});
    }
  }, true);
})();

/* Mobile header menu: one disclosure button (aria-expanded) opens the links under the logo. Esc closes it. */
(function () {
  "use strict";
  function close(h, back) {
    h.classList.remove("is-open");
    var b = h.querySelector(".kn-menu");
    if (b) { b.setAttribute("aria-expanded", "false"); if (back) b.focus(); }
  }
  document.addEventListener("click", function (e) {
    var b = e.target.closest ? e.target.closest(".kn-menu") : null;
    if (!b) return;
    var h = b.closest(".kn-header"); if (!h) return;
    var open = !h.classList.contains("is-open");
    h.classList.toggle("is-open", open);
    b.setAttribute("aria-expanded", open ? "true" : "false");
  });
  document.addEventListener("keydown", function (e) {
    if (e.key !== "Escape") return;
    var h = document.querySelector(".kn-header.is-open"); if (h) close(h, true);
  });
})();
