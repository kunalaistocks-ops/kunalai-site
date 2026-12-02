/* "Was this useful?" feedback block (markup is stamped by scripts/kr_shell.py).
   - A rating click is counted as an event (feedback_yes / feedback_no) through kai-analytics.js.
   - A written note is emailed to Kunal through FormSubmit (free, no account, no password).
     The first note ever sent makes FormSubmit email kunalai.in@gmail.com one activation link; click it once.
     Until then, or if the send fails, the block shows a prefilled "email it instead" link.
   - No name, no email address and no tracking ID is collected. The page address and the tool name are sent with the note. */
(function () {
  "use strict";
  var TO = "kunalai.in@gmail.com";
  var ENDPOINT = "https://formsubmit.co/ajax/" + TO;   // after activation you can swap in the private alias FormSubmit emails you
  var MAX = 600;

  function init(root) {
    var item = root.getAttribute("data-kr-feedback") || "site";
    var title = root.getAttribute("data-title") || item;
    var msg = root.querySelector("[data-fb-msg]");
    var ta = root.querySelector("textarea");
    var form = root.querySelector("form");
    var send = root.querySelector("[data-fb-send]");
    var count = root.querySelector("[data-fb-count]");
    var status = root.querySelector("[data-fb-status]");
    var buttons = root.querySelectorAll("[data-fb]");
    var rating = "";
    var KEY = "kai_fb_" + item;

    function say(t) { if (status) { status.textContent = ""; setTimeout(function () { status.innerHTML = t; }, 30); } }
    function mailto(note) {
      var body = (note || "") + "\n\n(Tool: " + title + ", " + location.href + ")";
      return "mailto:" + TO + "?subject=" + encodeURIComponent("Feedback on " + title) + "&body=" + encodeURIComponent(body);
    }

    buttons.forEach(function (b) {
      b.addEventListener("click", function () {
        rating = b.getAttribute("data-fb");
        buttons.forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
        if (window.kaiTrack) window.kaiTrack("feedback_" + rating, { item: item });
        try { localStorage.setItem(KEY, rating); } catch (e) {}
        say(rating === "yes" ? "Glad it helped. Want to tell me what to build next?" : "Thanks for saying so. What would make it more useful?");
        if (ta) ta.focus({ preventScroll: true });
      });
    });

    if (ta && count) ta.addEventListener("input", function () { count.textContent = String(MAX - ta.value.length); });

    if (form) form.addEventListener("submit", function (e) {
      e.preventDefault();
      var note = (ta.value || "").trim().slice(0, MAX);
      if (form.elements._honey && form.elements._honey.value) return;
      if (!note) { say("Write a line first, or just tap Yes or Not yet above."); ta.focus(); return; }
      send.disabled = true; send.textContent = "Sending";
      if (window.kaiTrack) window.kaiTrack("feedback_note", { item: item });
      var payload = {
        _subject: "kunalai.in feedback: " + title,
        _template: "table", _captcha: "false",
        tool: title, rating: rating || "(none)", message: note, page: location.href
      };
      var done = false;
      var timer = setTimeout(function () { if (!done) fail(); }, 9000);
      function ok() { done = true; clearTimeout(timer); ta.value = ""; if (count) count.textContent = String(MAX); send.disabled = false; send.textContent = "Send"; say("Thank you. I read every note."); }
      function fail() { done = true; clearTimeout(timer); send.disabled = false; send.textContent = "Send"; say("That did not send. <a href=\"" + mailto(note) + "\">Email it to me instead</a>."); }
      fetch(ENDPOINT, { method: "POST", headers: { "Content-Type": "application/json", "Accept": "application/json" }, body: JSON.stringify(payload) })
        .then(function (r) { return r.json().catch(function () { return {}; }); })
        .then(function (j) { if (j && (j.success === true || j.success === "true")) ok(); else fail(); })
        .catch(fail);
    });
  }

  function boot() { document.querySelectorAll("[data-kr-feedback]").forEach(init); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot); else boot();
})();
