/* kunalai.in Discovery v5.4 production script. Search, save and filters stay on this device. */
(function () {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const IX = window.IX || [];
  let D = { role: null, int: "all", saved: [], read: [], last: null };
  try { D = Object.assign(D, JSON.parse(localStorage.getItem("kunalai") || "{}")); } catch (e) {}
  const keep = () => { try { localStorage.setItem("kunalai", JSON.stringify(D)); } catch (e) {} };
  const by = (u) => IX.find((i) => i.u === u);
  const el = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; };
  let tt;
  const toast = (t) => {
    const e = $("#toast");
    if (!e) return;
    e.textContent = t;
    e.classList.add("on");
    clearTimeout(tt);
    tt = setTimeout(() => e.classList.remove("on"), 2200);
  };

  const ROLES = [
    ["Marketing", "Reinvented", 4, "First drafts, ad variations, research summaries, social calendars and performance reports", "Brand judgement, taste, consumer insight, and the relationships with partners and creators", "Running AI-assisted campaign workflows and testing ideas at ten times the speed"],
    ["Finance", "Reinvented", 4, "Reconciliations, variance commentary, first-pass models and routine reporting", "Judgement, controls, the trust of the board, and capital allocation decisions", "Using AI over your spreadsheets, and knowing how to check its numbers"],
    ["Sales", "Amplified", 3, "Prospect research, follow-up emails, call notes and CRM hygiene", "Trust, negotiation, reading the room and closing", "AI-led account research so every meeting starts better prepared"],
    ["Operations", "Reinvented", 3, "SOP writing, scheduling, reporting and ticket triage", "Handling exceptions, vendor relationships and on-ground execution", "Mapping processes and spotting which steps AI agents can take over"],
    ["HR", "Reinvented", 3, "Job descriptions, first-round screening, policy questions and onboarding content", "Culture, conflict, coaching and fair judgement calls about people", "Designing AI-era roles and reskilling paths for your whole company"],
    ["Customer support", "Squeezed", 5, "Routine queries and first responses, in every language, around the clock", "Escalations, empathy and the complicated cases that build loyalty", "Training, supervising and improving AI support agents"],
    ["Software", "Squeezed at entry level", 5, "Boilerplate code, tests, documentation and first-pass reviews", "System design, product sense and owning the outcome", "Directing coding agents and reviewing their work with a senior eye"],
    ["Content and creative", "Split", 4, "Stock visuals, first drafts, edits, transcription and dubbing", "An original voice, taste, IP and live experiences", "Directing AI tools while building a point of view nobody can copy"],
    ["Legal and compliance", "Reinvented", 4, "Document review, research and first drafts of contracts", "Advice, accountability and representing clients", "AI-assisted research with rigorous, line-by-line verification"],
    ["Founders and leaders", "Amplified", 3, "Research, analysis, decks and first drafts of almost everything", "Vision, capital, hiring and the final call", "Redesigning your organisation around AI-native workflows"]
  ];

  const rolePick = () => {
    const s = $("#role");
    if (!s || s.options.length) return;
    ROLES.forEach((r, i) => s.add(new Option(r[0], i)));
    if (D.role !== null && s.options[D.role]) s.value = D.role;
    const go = () => {
      const r = ROLES[+s.value];
      ["verdict", "absorb", "stays", "skill"].forEach((id, j) => {
        const e = $("#" + id);
        if (e) e.textContent = r[[1, 3, 4, 5][j]] + (j ? "." : "");
      });
      if ($("#verdict") && $("#absorb")) $("#verdict").textContent = "Assessment: " + r[1].toLowerCase() + ". AI exposure " + r[2] + " of 5.";
    };
    s.addEventListener("change", () => { D.role = +s.value; keep(); go(); });
    go();
  };

  const marks = () => {
    $$("[data-save]").forEach((b) => {
      const y = D.saved.includes(b.dataset.save);
      b.setAttribute("aria-pressed", y);
      const s = $("span", b);
      if (s && !b.closest("#sl")) s.textContent = y ? "Saved" : "Save";
    });
    $$("[data-n]").forEach((n) => { n.hidden = !D.saved.length; n.textContent = D.saved.length; });
    $$(".nc[data-id],.nb,.discovery-card[data-id]").forEach((a) => a.classList.toggle("rd", D.read.includes(a.dataset.id)));
  };

  const readIt = (u) => { D.read = [u, ...D.read.filter((x) => x !== u)].slice(0, 60); keep(); };

  const row = (i, sv) => {
    const r = el("div", "si2"), a = el("a");
    a.href = i.u;
    if (/^http/.test(i.u)) { a.target = "_blank"; a.rel = "noopener"; }
    a.append(el("span", "k", i.k), el("b", "", i.t), el("span", "m", i.d));
    r.append(a);
    if (sv) {
      const b = el("button", "sv");
      b.dataset.save = i.u;
      b.setAttribute("aria-label", "Remove from saved: " + i.t);
      b.append(el("span", "", "Remove"));
      r.append(b);
    }
    return r;
  };

  const lists = () => {
    const l = $("#sl");
    if (!l) return;
    l.textContent = "";
    D.saved.map(by).filter(Boolean).forEach((i) => l.append(row(i, 1)));
    const se = $("#se");
    if (se) se.hidden = !!l.children.length;
    const h = $("#hl2"), v = D.read.map(by).filter(Boolean).slice(0, 8);
    if (h) {
      h.textContent = "";
      v.forEach((i) => h.append(row(i)));
    }
    const hr = $("#hr");
    if (hr) hr.hidden = !v.length;
  };

  const sortBy = () => {
    const k = D.int;
    const hit = (a) => k === "all" || (a.dataset.t || "").split(" ").includes(k);
    $$("[data-int]").forEach((b) => b.setAttribute("aria-pressed", b.dataset.int === k));
    ["#ss", "#bs"].forEach((q) => {
      const w = $(q);
      if (!w) return;
      const a = [...w.children].sort((x, y) => ((x.dataset.o == 99) - (y.dataset.o == 99)) || (hit(y) - hit(x)) || ((+x.dataset.o || 0) - (+y.dataset.o || 0)));
      a.forEach((x) => w.append(x));
      if (w.closest(".discovery-page")) {
        const hits = a.filter(hit);
        a.forEach((x) => { x.hidden = !hit(x); });
        if (q === "#ss") {
          a.forEach((x) => x.classList.toggle("ld", x === hits[0]));
          const cap = $("#discovery-count");
          if (cap) cap.textContent = hits.length + (hits.length === 1 ? " story" : " stories");
        }
        if (q === "#bs") {
          const cap = $("#discovery-brief-count");
          if (cap) cap.textContent = hits.length + (hits.length === 1 ? " brief" : " briefs");
        }
      }
    });
    const y = $("#ys");
    if (y) {
      [...y.children].forEach((x) => { x.hidden = !hit(x); });
      const yh = $("#yh");
      if (yh) yh.textContent = k === "all" ? "How today affects you" : "How today affects your " + ({ careers: "career", business: "business", money: "money", family: "family" }[k] || "work");
    }
    $$("[data-do]").forEach((x) => { x.hidden = x.dataset.do !== (k === "all" ? "careers" : k); });
  };

  const TRY = ["Hiring", "India", "Work", "ChatGPT", "Fraud", "Family"];
  const find = (q) => {
    const o = $("#qr");
    if (!o) return;
    const w = q.toLowerCase().replace(/'/g, "’").split(/\s+/).filter(Boolean);
    o.textContent = "";
    if (!w.length) {
      o.append(el("p", "m", "Try one of these"));
      const g = el("div", "sug");
      TRY.forEach((t) => { const b = el("button", "", t); b.dataset.q = t; g.append(b); });
      o.append(g);
      return;
    }
    const R = IX.map((i) => {
      const t = (i.t || "").toLowerCase(), d = (i.d || "").toLowerCase(), s = (i.s || "").toLowerCase();
      let sc = 0;
      for (const x of w) {
        const h = t.includes(x) ? 5 : d.includes(x) ? 3 : s.includes(x) ? 1 : 0;
        if (!h) return null;
        sc += h;
      }
      return { i, s: sc + (i.k === "Story" ? 0.5 : 0) };
    }).filter(Boolean).sort((a, b) => b.s - a.s);
    o.append(el("p", "m", R.length ? R.length + (R.length === 1 ? " result" : " results") + (R.length > 20 ? ", first 20 shown" : "") : "Nothing matches “" + q + "”. Try a shorter or simpler word."));
    R.slice(0, 20).forEach(({ i }) => {
      const a = el("a", "qh");
      a.href = i.u;
      if (/^http/.test(i.u)) { a.target = "_blank"; a.rel = "noopener"; }
      a.append(el("span", "k", i.k), el("b", "", i.t), el("span", "m", i.d));
      o.append(a);
    });
  };

  const open = (id, q) => {
    const d = $("#" + id);
    if (!d) return;
    if (!d.open) d.showModal ? d.showModal() : d.setAttribute("open", "");
    if (id === "find") {
      const i = $("#q");
      if (q != null) i.value = q;
      find(i.value);
      i.focus();
    }
  };
  const shut = () => $$("dialog").forEach((d) => { if (d.open) d.close ? d.close() : d.removeAttribute("open"); });

  $$("[data-copy]").forEach((b) => b.addEventListener("click", async () => {
    const t = $(b.dataset.copy);
    if (!t) return;
    const k = b.textContent;
    try {
      await navigator.clipboard.writeText(t.textContent + (b.dataset.by || ""));
      b.textContent = "Copied";
    } catch (e) {
      const r = document.createRange();
      r.selectNodeContents(t);
      const s = getSelection();
      s.removeAllRanges();
      s.addRange(r);
      b.textContent = "Selected. Now copy it";
    }
    setTimeout(() => { b.textContent = k; }, 2200);
  }));

  const ts = $("#tool-search");
  if (ts) {
    const rows = $$("[data-tool]"), groups = $$("[data-tool-group]"), filters = $$("[data-tool-filter]");
    let cat = "all";
    const clean = (x) => x.toLowerCase().replace(/[^a-z0-9]+/g, " ").trim();
    const update = () => {
      const q = clean(ts.value), words = q.split(" ").filter(Boolean);
      let count = 0;
      rows.forEach((r) => {
        const group = r.closest("[data-tool-group]");
        const hay = clean((r.dataset.search || "") + " " + (group ? group.querySelector("h3").textContent : ""));
        const hit = (cat === "all" || r.dataset.cat === cat) && words.every((w) => hay.includes(w));
        r.hidden = !hit;
        if (hit) count++;
      });
      groups.forEach((g) => {
        const n = [...g.querySelectorAll("[data-tool]")].filter((r) => !r.hidden).length;
        g.hidden = !n;
        const gc = g.querySelector(".group-count");
        if (gc) gc.textContent = n + (n === 1 ? " resource" : " resources");
      });
      filters.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.toolFilter === cat)));
      const featured = $("#tool-featured"), extras = $("#tool-extras"), none = $("#tool-no-results"), clear = $("#tool-clear"), countEl = $("#tool-count"), title = $("#tool-results-title");
      if (featured) featured.hidden = !!q || cat !== "all";
      if (extras) extras.hidden = !!q || cat !== "all";
      if (none) none.hidden = count > 0;
      if (clear) clear.hidden = !ts.value;
      if (countEl) countEl.textContent = count + (count === 1 ? " resource" : " resources");
      if (title) title.textContent = q ? "Search results" : cat === "all" ? "Explore all resources" : (filters.find((b) => b.dataset.toolFilter === cat) || {}).textContent.trim();
    };
    filters.forEach((b) => b.addEventListener("click", () => { cat = b.dataset.toolFilter; update(); }));
    ts.addEventListener("input", update);
    const clear = $("#tool-clear");
    if (clear) clear.addEventListener("click", () => { ts.value = ""; update(); ts.focus(); });
    const reset = $("#tool-reset");
    if (reset) reset.addEventListener("click", () => { cat = "all"; ts.value = ""; update(); ts.focus(); });
    update();
  }

  const q = $("#q");
  if (q) q.addEventListener("input", (e) => find(e.target.value));

  document.addEventListener("click", (e) => {
    const t = e.target.closest("[data-open],[data-close],[data-q],[data-save],[data-int],dialog a");
    if (e.target.tagName === "DIALOG") return shut();
    if (!t) return;
    if (t.dataset.open) open(t.dataset.open);
    else if ("close" in t.dataset) shut();
    else if (t.dataset.q) open("find", t.dataset.q);
    else if (t.dataset.int) { D.int = t.dataset.int; keep(); sortBy(); }
    else if (t.dataset.save) {
      const u = t.dataset.save, y = D.saved.includes(u);
      D.saved = y ? D.saved.filter((x) => x !== u) : [u, ...D.saved];
      keep(); marks(); lists(); toast(y ? "Removed from saved" : "Saved on this device");
    } else shut();
  });

  $$(".nb").forEach((b) => b.addEventListener("toggle", () => {
    if (b.open && b.dataset.id && !D.read.includes(b.dataset.id)) { readIt(b.dataset.id); marks(); }
  }));
  const mb = $("#mb");
  if (mb) mb.addEventListener("click", () => { const bs = $("#bs"); if (bs) bs.classList.add("all"); mb.hidden = true; });
  $$("[data-nextdo]").forEach((b) => b.addEventListener("click", () => {
    const a = $$(".dob [data-do]");
    const i = a.findIndex((x) => !x.hidden);
    const t = a[(i + 1) % a.length].dataset.do;
    $$("[data-do]").forEach((x) => { x.hidden = x.dataset.do !== t; });
  }));
  const cl = $("#clr");
  if (cl) cl.addEventListener("click", () => { D.read = []; D.last = null; keep(); lists(); marks(); });

  const page = document.body.dataset.page || "";
  if (/^story-/.test(page) && document.body.dataset.save) readIt(document.body.dataset.save);

  rolePick();
  marks();
  lists();
  sortBy();

  const c = $("#cont");
  if (c && D.last && by(D.last.u) && D.last.p > 0.08 && D.last.p < 0.85) {
    c.hidden = false;
    c.href = D.last.u;
    c.append("Pick up where you left off", el("b", "", by(D.last.u).t));
  }
})();
