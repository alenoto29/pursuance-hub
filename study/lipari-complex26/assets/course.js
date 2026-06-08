/* Lipari Complex26 pre-course — engine: progress tracking, quiz, Feynman */
(function () {
  "use strict";
  const KEY = "lipari_complex26_v1";

  const CHAPTERS = [
    { id: 0, title: "Foundations: ML, Vectors & Embeddings", days: "Day 1–2" },
    { id: 1, title: "LLMs: Tokens, Training & Fine-tuning", days: "Day 3–4" },
    { id: 2, title: "RAG & GraphRAG", days: "Day 5" },
    { id: 3, title: "Vector Databases: ANN, HNSW, Compression", days: "Day 6–7" },
    { id: 4, title: "Agents: Tool Use & Multi-Agent", days: "Day 8" },
    { id: 5, title: "Auditing Agentic AI: Risk & Governance", days: "Day 9" },
  ];

  // ---------- storage ----------
  function load() {
    try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; }
  }
  function save(s) { localStorage.setItem(KEY, JSON.stringify(s)); }
  function chState(id) {
    const s = load();
    return s["ch" + id] || { read: false, quizPass: false, quizScore: 0, quizTotal: 0, feynDone: 0, feynTotal: 0 };
  }
  function setCh(id, patch) {
    const s = load();
    s["ch" + id] = Object.assign(chState(id), patch);
    save(s);
  }
  // chapter completion = read + quiz passed + all feynman done
  function chPct(id) {
    const c = chState(id);
    let parts = 0, got = 0;
    parts++; if (c.read) got++;
    parts++; if (c.quizPass) got++;
    parts++; if (c.feynTotal > 0 ? c.feynDone >= c.feynTotal : true) got++;
    return Math.round((got / parts) * 100);
  }
  function chDone(id) { return chPct(id) === 100; }
  // ---------- gating: a chapter unlocks when the PREVIOUS chapter's quiz is passed ----------
  function isUnlocked(id) { return id === 0 || chState(id - 1).quizPass; }
  function renderLock(id) {
    const main = document.querySelector("body > .wrap");
    if (!main) return;
    const prev = id - 1;
    main.innerHTML =
      '<div class="hero" style="text-align:center">' +
      '<div class="kicker">🔒 Chapter locked</div>' +
      "<h1>Pass Chapter " + prev + " first</h1>" +
      '<p class="sub">Each chapter builds on the previous one, so this one stays locked until you <strong>pass the quiz in Chapter ' + prev + '</strong> (70% or more). No skipping — that\'s the point.</p>' +
      '<div class="tools" style="justify-content:center">' +
      '<a class="btn" href="chapter-' + prev + '.html">Go to Chapter ' + prev + " →</a>" +
      '<a class="btn ghost" href="index.html">Course home</a>' +
      "</div></div>";
  }

  // ---------- collapsibles ----------
  function wireSections() {
    document.querySelectorAll("section.lesson > h2").forEach(function (h) {
      h.addEventListener("click", function () { h.parentElement.classList.toggle("collapsed"); });
    });
  }

  // ---------- quiz ----------
  // expects global QUIZ = [{q, options:[...], answer: idx, explain}]
  function renderQuiz(mount, chId) {
    if (typeof QUIZ === "undefined" || !QUIZ.length) return;
    const form = document.createElement("div");
    QUIZ.forEach(function (item, qi) {
      const q = document.createElement("div");
      q.className = "quiz-q";
      q.dataset.answer = item.answer;
      const txt = document.createElement("div");
      txt.className = "qtext";
      txt.textContent = (qi + 1) + ". " + item.q;
      q.appendChild(txt);
      item.options.forEach(function (opt, oi) {
        const lab = document.createElement("label");
        lab.innerHTML = '<input type="radio" name="q' + qi + '" value="' + oi + '">' + escapeHtml(opt);
        q.appendChild(lab);
      });
      const ex = document.createElement("div");
      ex.className = "explain";
      ex.innerHTML = "<strong>Why:</strong> " + escapeHtml(item.explain);
      q.appendChild(ex);
      form.appendChild(q);
    });
    const btn = document.createElement("button");
    btn.className = "btn";
    btn.textContent = "Check my answers";
    const result = document.createElement("div");
    result.className = "quiz-result";
    form.appendChild(btn);
    form.appendChild(result);
    mount.appendChild(form);

    btn.addEventListener("click", function () {
      let correct = 0;
      const qs = form.querySelectorAll(".quiz-q");
      qs.forEach(function (q) {
        const ans = parseInt(q.dataset.answer, 10);
        const picked = q.querySelector("input:checked");
        q.classList.add("answered");
        q.querySelectorAll("label").forEach(function (l) { l.classList.remove("correct", "wrong"); });
        const labels = q.querySelectorAll("label");
        labels[ans].classList.add("correct");
        if (picked) {
          const pv = parseInt(picked.value, 10);
          if (pv === ans) correct++;
          else labels[pv].classList.add("wrong");
        }
      });
      const total = qs.length;
      const pct = Math.round((correct / total) * 100);
      const pass = pct >= 70;
      result.textContent = correct + " / " + total + " correct (" + pct + "%) — " + (pass ? "PASSED ✓" : "need 70% to pass, review & retry");
      result.className = "quiz-result " + (pass ? "pass" : "fail");
      setCh(chId, { quizScore: correct, quizTotal: total, quizPass: chState(chId).quizPass || pass });
      refreshHeader(chId);
      renderChapNav(chId); // release the lock on the Next button the moment they pass
      if (pass) {
        const banner = result.parentElement.querySelector(".unlock-banner") || document.createElement("div");
        banner.className = "unlock-banner box key";
        banner.innerHTML = '<span class="label">Unlocked ✓</span>Next chapter is now open — see the button at the bottom of the page.';
        result.insertAdjacentElement("afterend", banner);
      }
    });
  }

  // ---------- feynman ----------
  // expects global FEYNMAN = [{prompt, hint, model}]
  function renderFeynman(mount, chId) {
    if (typeof FEYNMAN === "undefined" || !FEYNMAN.length) return;
    setCh(chId, { feynTotal: FEYNMAN.length });
    FEYNMAN.forEach(function (item, fi) {
      const wrap = document.createElement("div");
      wrap.className = "feynman";
      const p = document.createElement("div");
      p.className = "prompt";
      p.textContent = "✍️ " + item.prompt;
      wrap.appendChild(p);
      if (item.hint) {
        const h = document.createElement("div");
        h.className = "hint";
        h.textContent = "Hint: " + item.hint;
        wrap.appendChild(h);
      }
      const ta = document.createElement("textarea");
      ta.placeholder = "Explain it in your own words / Spiega con parole tue, come a un amico che non sa nulla…";
      const saved = (chState(chId).feynText || {})["f" + fi];
      if (saved) ta.value = saved;
      wrap.appendChild(ta);

      const row = document.createElement("div");
      row.className = "row";
      const reveal = document.createElement("button");
      reveal.className = "btn ghost";
      reveal.textContent = "Reveal model answer";
      const flag = document.createElement("span");
      flag.className = "done-flag";
      row.appendChild(reveal);
      row.appendChild(flag);
      wrap.appendChild(row);

      const model = document.createElement("div");
      model.className = "model-answer";
      model.innerHTML = '<div class="box key"><span class="label">Model answer — compare honestly</span>' + item.model + "</div>";
      wrap.appendChild(model);

      ta.addEventListener("input", function () {
        const st = chState(chId);
        const ft = st.feynText || {};
        ft["f" + fi] = ta.value;
        setCh(chId, { feynText: ft });
      });

      reveal.addEventListener("click", function () {
        model.classList.add("shown");
        const st = chState(chId);
        const flags = st.feynFlags || {};
        if (!flags["f" + fi]) {
          flags["f" + fi] = true;
          const doneCount = Object.keys(flags).filter(function (k) { return flags[k]; }).length;
          setCh(chId, { feynFlags: flags, feynDone: doneCount });
        }
        flag.textContent = "✓ done";
        refreshHeader(chId);
      });

      if ((chState(chId).feynFlags || {})["f" + fi]) {
        model.classList.add("shown");
        flag.textContent = "✓ done";
      }
      mount.appendChild(wrap);
    });
  }

  // ---------- mark read ----------
  function renderReadMark(mount, chId) {
    const box = document.createElement("div");
    box.className = "readmark";
    const cb = document.createElement("input");
    cb.type = "checkbox";
    cb.id = "readmark";
    cb.checked = chState(chId).read;
    const lab = document.createElement("label");
    lab.htmlFor = "readmark";
    lab.textContent = "I've read and understood the theory above";
    cb.addEventListener("change", function () { setCh(chId, { read: cb.checked }); refreshHeader(chId); });
    box.appendChild(cb);
    box.appendChild(lab);
    mount.appendChild(box);
  }

  // ---------- header pct ----------
  function refreshHeader(chId) {
    const el = document.querySelector(".topbar .pct");
    if (el && chId != null) el.textContent = "Chapter progress: " + chPct(chId) + "%";
  }

  function escapeHtml(s) {
    return String(s).replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
    });
  }

  // ---------- chapter nav ----------
  function renderChapNav(chId) {
    const mount = document.querySelector("[data-chapnav]");
    if (!mount) return;
    const prev = CHAPTERS[chId - 1], next = CHAPTERS[chId + 1];
    const passed = chState(chId).quizPass;
    let html = "";
    if (prev) html += '<a class="prev" href="chapter-' + prev.id + '.html"><div class="dir">← Previous</div><div class="ttl">Ch' + prev.id + ": " + prev.title + "</div></a>";
    else html += '<a class="prev" href="index.html"><div class="dir">←</div><div class="ttl">Course home</div></a>';
    if (next) {
      if (passed) html += '<a class="next" href="chapter-' + next.id + '.html"><div class="dir">Next →</div><div class="ttl">Ch' + next.id + ": " + next.title + "</div></a>";
      else html += '<a class="next disabled" href="#"><div class="dir">🔒 Locked</div><div class="ttl">Pass the quiz to unlock Ch' + next.id + "</div></a>";
    } else {
      html += '<a class="next" href="index.html"><div class="dir">→</div><div class="ttl">Back to home (you finished!)</div></a>';
    }
    mount.innerHTML = html;
  }

  // ---------- public init ----------
  window.Course = {
    CHAPTERS: CHAPTERS,
    chState: chState,
    chPct: chPct,
    chDone: chDone,
    isUnlocked: isUnlocked,
    initChapter: function (chId) {
      if (!isUnlocked(chId)) { renderLock(chId); return; }
      wireSections();
      const quizMount = document.querySelector("[data-quiz]");
      if (quizMount) renderQuiz(quizMount, chId);
      const feynMount = document.querySelector("[data-feynman]");
      if (feynMount) renderFeynman(feynMount, chId);
      const readMount = document.querySelector("[data-readmark]");
      if (readMount) renderReadMark(readMount, chId);
      renderChapNav(chId);
      refreshHeader(chId);
    },
    resetAll: function () {
      if (confirm("Reset ALL progress? This clears every chapter, quiz, and saved Feynman answer.")) {
        localStorage.removeItem(KEY);
        location.reload();
      }
    },
  };
})();
