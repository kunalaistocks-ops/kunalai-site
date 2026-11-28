/* Soft gate. The prompt text stays in the page for no-JS visitors and crawlers.
   This only interrupts a second copy or open, and only when KUNALAI.gateEnabled is true. */
(function () {
  var cfg = window.KUNALAI || {};
  if (!cfg.gateEnabled) return;

  var FREE_KEY = "kai_free_prompt";
  var signedIn = false;
  var knownFree = null;
  var ready = false;
  var checking = null;

  function promptIdFrom(node) {
    if (!node || !node.closest) return "";
    var hit = node.closest("#copy, #copyDemo, [data-copy], [data-ai]");
    if (!hit) return "";
    if (document.body && document.body.dataset && document.body.dataset.id) return document.body.dataset.id;
    var path = location.pathname || "";
    var kai = path.match(/\/(KAI-\d+)\.html$/i);
    if (kai) return kai[1].toUpperCase();
    var named = path.match(/\/prompt-([a-z0-9-]+)\.html$/i);
    if (named) return named[1];
    if (hit.id === "copyDemo") return "home-food";
    return "prompt";
  }

  function readLocal() {
    try { return localStorage.getItem(FREE_KEY) || ""; } catch (e) { return ""; }
  }

  function writeLocal(id) {
    try { localStorage.setItem(FREE_KEY, id); } catch (e) {}
  }

  function api(path, options) {
    if (!cfg.apiBase) return Promise.reject(new Error("no api"));
    options = options || {};
    options.credentials = "include";
    var timer;
    var timed = new Promise(function (resolve) { timer = setTimeout(function () { resolve(null); }, 1200); });
    return Promise.race([
      fetch(cfg.apiBase.replace(/\/$/, "") + path, options).then(function (res) { clearTimeout(timer); return res; }),
      timed
    ]).then(function (res) { if (!res) throw new Error("timeout"); return res; });
  }

  function refresh() {
    if (checking) return checking;
    checking = Promise.all([
      api("/auth/me").then(function (r) { return r.ok ? r.json() : {}; }).catch(function () { return {}; }),
      api("/api/use").then(function (r) { return r.ok ? r.json() : {}; }).catch(function () { return {}; })
    ]).then(function (pair) {
      signedIn = !!(pair[0] && pair[0].signedIn);
      knownFree = (pair[1] && pair[1].id) || readLocal() || "";
      if (knownFree) writeLocal(knownFree);
      ready = true;
      return true;
    });
    return checking;
  }

  function allowed(id) {
    if (signedIn) return true;
    var first = knownFree || readLocal();
    if (!first) return true;
    return first === id;
  }

  function remember(id) {
    var first = knownFree || readLocal();
    if (!first) {
      knownFree = id;
      writeLocal(id);
      api("/api/use", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ id: id })
      }).catch(function () {});
    }
  }

  function showGate() {
    if (document.getElementById("kai-gate")) return;
    var style = document.createElement("style");
    style.textContent = "#kai-gate{position:fixed;inset:0;z-index:80;background:rgba(23,59,41,.46);display:flex;align-items:center;justify-content:center;padding:24px}#kai-gate .card{width:min(460px,100%);background:#fff;border-radius:22px;padding:28px 26px;box-shadow:0 18px 50px rgba(0,0,0,.16);font-family:'Plus Jakarta Sans',Arial,sans-serif;color:#173b29}#kai-gate h2{font-size:28px;line-height:1.15;letter-spacing:-.03em;margin:0 0 10px}#kai-gate p{margin:0 0 16px;color:#3d5246;line-height:1.5}#kai-gate a.btn{display:inline-block;background:#173b29;color:#fff;text-decoration:none;font-weight:700;border-radius:12px;padding:14px 18px}#kai-gate .x{float:right;border:0;background:none;font-size:22px;cursor:pointer;color:#173b29}#kai-gate .fine{font-size:13px;color:#657268}";
    document.head.appendChild(style);
    var back = encodeURIComponent(location.href);
    var href = (cfg.apiBase || "").replace(/\/$/, "") + "/auth/linkedin?return=" + back;
    var wrap = document.createElement("div");
    wrap.id = "kai-gate";
    wrap.innerHTML = '<div class="card" role="dialog" aria-modal="true" aria-labelledby="kai-gate-title"><button class="x" type="button" aria-label="Close">x</button><h2 id="kai-gate-title">Sign in with LinkedIn to unlock all 1,100 prompts</h2><p>Your first prompt is free. Sign in to copy and open the rest.</p><a class="btn" href="' + href + '">Sign in with LinkedIn</a><p class="fine">We only ask LinkedIn for your name and email. <a href="/privacy.html">Privacy</a></p></div>';
    document.body.appendChild(wrap);
    wrap.querySelector(".x").addEventListener("click", function () { wrap.remove(); });
    wrap.addEventListener("click", function (e) { if (e.target === wrap) wrap.remove(); });
  }

  document.addEventListener("click", function (e) {
    if (e.target && e.target.closest && e.target.closest("#kai-gate")) return;
    var pass = e.target && e.target.closest && e.target.closest("#copy, #copyDemo, [data-copy], [data-ai]");
    if (pass && pass.dataset.gatepass === "1") return;
    var id = promptIdFrom(e.target);
    if (!id) return;
    if (ready && allowed(id)) {
      remember(id);
      return;
    }
    if (ready && !allowed(id)) {
      e.preventDefault();
      e.stopPropagation();
      showGate();
      return;
    }
    e.preventDefault();
    e.stopPropagation();
    refresh().then(function () {
      if (allowed(id)) {
        remember(id);
        var again = e.target.closest("#copy, #copyDemo, [data-copy], [data-ai]");
        if (again) {
          again.dataset.gatepass = "1";
          again.click();
          delete again.dataset.gatepass;
        }
      } else {
        showGate();
      }
    });
  }, true);

  document.addEventListener("click", function (e) {
    var node = e.target && e.target.closest && e.target.closest("#copy, #copyDemo, [data-copy], [data-ai]");
    if (node && node.dataset.gatepass === "1") return;
  }, false);

  refresh();
})();
