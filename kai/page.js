(function () {
  var data = JSON.parse(document.getElementById("kai-data").textContent);
  var fields = [].slice.call(document.querySelectorAll("[data-field]"));
  var box = document.getElementById("pbox");
  function text() {
    var t = data.prompt;
    fields.forEach(function (f) {
      var v = f.value.trim();
      if (v) t = t.split("[" + f.getAttribute("data-field") + "]").join(v);
    });
    return t;
  }
  function render() { box.textContent = text(); }
  fields.forEach(function (f) { f.addEventListener("input", render); });
  render();
  var copyBtn = document.getElementById("copy");
  copyBtn.addEventListener("click", function () {
    var value = text();
    var done = function () {
      copyBtn.textContent = "Copied";
      setTimeout(function () { copyBtn.textContent = "Copy prompt"; }, 1400);
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(value).then(done).catch(function () {
        var ta = document.createElement("textarea");
        ta.value = value;
        document.body.appendChild(ta);
        ta.select();
        document.execCommand("copy");
        ta.remove();
        done();
      });
    } else {
      var ta = document.createElement("textarea");
      ta.value = value;
      document.body.appendChild(ta);
      ta.select();
      document.execCommand("copy");
      ta.remove();
      done();
    }
  });
  function openAI(which) {
    var url = which === "gpt"
      ? "https://chatgpt.com/?q=" + encodeURIComponent(text())
      : "https://claude.ai/new?q=" + encodeURIComponent(text());
    window.open(url, "_blank", "noopener");
  }
  document.querySelector("[data-ai=gpt]").addEventListener("click", function (e) { e.preventDefault(); openAI("gpt"); });
  document.querySelector("[data-ai=claude]").addEventListener("click", function (e) { e.preventDefault(); openAI("claude"); });
})();
