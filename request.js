/* Request form. Inserted only when KUNALAI.requestsEnabled is true, so the
   pages stay visually unchanged while the flag is off. */
(function () {
  var cfg = window.KUNALAI || {};
  if (!cfg.requestsEnabled) return;

  var style = document.createElement("style");
  style.textContent = ".request-block{max-width:720px;margin:28px auto 36px;padding:0 24px}.request-block form,.request-card{background:#f6f7f2;border-radius:20px;padding:22px}.request-block h2{font-size:clamp(26px,3vw,34px);letter-spacing:-.03em;line-height:1.15;margin:0 0 8px;color:#173b29}.request-block p{margin:0 0 14px;color:#3d5246}.request-block label{display:block;font-weight:700;font-size:14px;margin:12px 0 6px;color:#173b29}.request-block input,.request-block textarea{width:100%;box-sizing:border-box;border:1px solid #d9e0d6;border-radius:12px;padding:12px 14px;font:inherit}.request-block textarea{min-height:90px;resize:vertical}.request-block .check{display:flex;gap:10px;align-items:flex-start;font-weight:500;margin:14px 0}.request-block .check input{width:auto;margin-top:3px}.request-block button{background:#173b29;color:#fff;border:0;border-radius:12px;padding:14px 18px;font-weight:700;cursor:pointer}.request-block .hp{position:absolute;left:-9999px;height:0;overflow:hidden}.request-block .note{font-size:14px;margin-top:10px}.request-block .err{color:#8a3b2a}";
  document.head.appendChild(style);

  function formHtml(prefill) {
    var occ = (prefill || "").replace(/"/g, "");
    return '<section class="request-block"><h2>Can\'t find a prompt for your occasion? Tell us.</h2><p>We\'ll build it and email it to you within 24 hours.</p><form class="request-card" novalidate><label for="req-occasion">Occasion, or what you need</label><input id="req-occasion" name="occasion" required maxlength="200" value="' + occ + '"><label for="req-details">Details, if you want to add them</label><textarea id="req-details" name="details" maxlength="2000" placeholder="Who it is for, any limits, the tone you want"></textarea><label for="req-email">Email</label><input id="req-email" name="email" type="email" required maxlength="200" autocomplete="email"><label class="check"><input type="checkbox" name="consent" required><span>Email me this prompt. I agree to the <a href="/privacy.html">privacy note</a>.</span></label><div class="hp" aria-hidden="true"><label>Company<input name="company" tabindex="-1" autocomplete="off"></label></div><button type="submit">Send this to Kunal</button><p class="note" role="status"></p></form></section>';
  }

  function bind(root) {
    var form = root.querySelector("form");
    if (!form || form.dataset.bound) return;
    form.dataset.bound = "1";
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var note = form.querySelector(".note");
      var data = {
        occasion: form.occasion.value.trim(),
        details: form.details.value.trim(),
        email: form.email.value.trim(),
        consent: form.consent.checked,
        company: form.company.value
      };
      if (!data.occasion || !data.email || !data.consent) {
        note.textContent = "Add the occasion, your email, and the consent box.";
        note.className = "note err";
        return;
      }
      note.className = "note";
      note.textContent = "Sending…";
      var button = form.querySelector("button");
      button.disabled = true;
      fetch((cfg.apiBase || "").replace(/\/$/, "") + "/api/requests", {
        method: "POST",
        credentials: "include",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data)
      }).then(function (r) {
        return r.json().then(function (body) { return { ok: r.ok, status: r.status, body: body }; });
      }).then(function (res) {
        if (res.ok) {
          form.reset();
          note.textContent = (res.body && res.body.message) || "Got it. We'll email the prompt within 24 hours.";
        } else {
          note.textContent = (res.body && res.body.error) || "That did not send. Try again in a moment.";
          note.className = "note err";
        }
      }).catch(function () {
        note.textContent = "The request service is not reachable yet.";
        note.className = "note err";
      }).then(function () { button.disabled = false; });
    });
  }

  function mountHome() {
    if (document.querySelector(".request-block")) return;
    var closing = document.querySelector(".closing");
    if (!closing) return;
    var holder = document.createElement("div");
    holder.innerHTML = formHtml("");
    closing.parentNode.insertBefore(holder.firstChild, closing);
    bind(document);
  }

  function mountExploreBottom() {
    if (document.getElementById("request-bottom")) return;
    var footer = document.querySelector("footer");
    if (!footer) return;
    var holder = document.createElement("div");
    holder.id = "request-bottom";
    holder.innerHTML = formHtml("");
    footer.parentNode.insertBefore(holder.firstChild, footer);
    bind(document);
  }

  function mountEmpty() {
    var empty = document.getElementById("empty");
    if (!empty || !empty.textContent.trim() || empty.querySelector(".request-block")) return;
    var old = empty.querySelector(".reqrow");
    if (old) old.remove();
    var q = "";
    var input = document.getElementById("q");
    if (input) q = input.value.trim();
    empty.insertAdjacentHTML("beforeend", formHtml(q));
    bind(empty);
  }

  if (document.querySelector(".closing")) mountHome();
  if (document.body && document.body.dataset && document.body.dataset.page === "explore") {
    mountExploreBottom();
    mountEmpty();
    document.addEventListener("input", function () { setTimeout(mountEmpty, 30); });
    document.addEventListener("click", function () { setTimeout(mountEmpty, 30); });
  }
})();
