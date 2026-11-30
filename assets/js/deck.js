/* =========================================================================
   바쁘다 바빠 AI 사회 — 웹 발표 덱 동작
   - 장마다 아래 띠(행사 이름 · SESSION · 쪽 번호)를 자동으로 붙임
   - 1920x1080 무대를 창 크기에 맞춰 축소
   - 넘기기: → ↓ Space PageDown / ← ↑ Shift+Space PageUp / Home End
             화면 오른쪽·왼쪽 클릭, 휴대폰은 좌우로 밀기
   - F 전체 화면 · O 전체 보기 · G 안전영역 가이드
   - 주소 끝 #3 처럼 쪽 번호로 바로 가기
   ========================================================================= */
(function () {
  "use strict";

  var W = 1920, H = 1080;
  var deck = document.getElementById("deck");
  var body = document.body;
  var ds = deck.dataset;
  var cfg = {
    session: ds.session || "SESSION 01",
    who: ds.who || "",
    date: ds.date || "2026.11.30",
    day: ds.day || "(월)",
    venue: ds.venue || "ICT 콤플렉스 커뮤니티 라운지",
    logo: ds.logo || "assets/img/ictcoc_logo_dark.svg"
  };

  var slides = [].slice.call(deck.children).filter(function (n) { return n.classList.contains("slide"); });

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }

  function logotype() {
    var d = el("div", "logotype");
    d.appendChild(el("span", "w", "바쁘다 바빠"));
    d.appendChild(el("span", "g", "AI 사회"));
    return d;
  }

  function pad2(n) { return (n < 10 ? "0" : "") + n; }

  /* 장 종류에 맞는 아래 띠 붙이기. <section data-band="none|foot|band"> 로 바꿀 수 있음 */
  function addBand(slide, index) {
    var kind = slide.dataset.band ||
      (slide.matches(".cover, .closing") ? "foot" : slide.matches(".photo") ? "none" : "band");
    if (kind === "none") return;

    var band = el("div", kind === "foot" ? "band foot" : "band");
    if (kind === "foot") {
      band.appendChild(el("div", "date", cfg.date));
      band.appendChild(el("div", "day", cfg.day));
      band.appendChild(el("div", "bar"));
      band.appendChild(el("div", "venue", cfg.venue));
      var logo = el("img", "logo");
      logo.src = cfg.logo;
      logo.alt = "ICT CoC";
      band.appendChild(logo);
    } else {
      band.appendChild(logotype());
      band.appendChild(el("div", "bar"));
      band.appendChild(el("div", "label", cfg.session));
      if (cfg.who) band.appendChild(el("div", "who", cfg.who));
      band.appendChild(el("div", "page", pad2(index + 1)));
    }
    slide.appendChild(el("div", "band-rule"));
    slide.appendChild(band);
  }

  slides.forEach(function (s, i) {
    addBand(s, i);
    [].forEach.call(s.querySelectorAll("[data-session]"), function (n) { n.textContent = cfg.session; });
    s.setAttribute("role", "group");
    s.setAttribute("aria-roledescription", "slide");
    s.setAttribute("aria-label", (i + 1) + " / " + slides.length);
  });

  /* 안전영역 가이드(G) */
  var guides = el("div");
  guides.id = "guides";
  guides.innerHTML =
    '<div class="g-side"></div>' +
    '<div class="g-title"><span>제목 영역 x96 · y96 · 1728×84</span></div>' +
    '<div class="g-body"><span>본문 영역 x96 · y260 · 1728×700 (글자 28px 이상)</span></div>' +
    '<div class="g-band"></div>';
  deck.appendChild(guides);

  var hud = el("div");
  hud.id = "hud";
  body.appendChild(hud);

  var cur = 0, step = 0;
  var hudTimer = 0;

  function isOverview() { return body.classList.contains("overview"); }

  /* ---------- 발표자 노트(대본) 보기: N 키 또는 오른쪽 아래 '노트' 버튼, 주소에 ?notes=1 ----------
     <aside class="notes"> 의 글을 단계([다음])별로 나눠 보여 주고, 지금 단계 문단을 라임으로 짚음 */
  var notesData = slides.map(function (s) {
    var a = s.querySelector(".notes");
    if (!a) return [];
    var paras = a.textContent.split(/\n\s*\n/).map(function (t) { return t.replace(/\s+/g, " ").trim(); }).filter(Boolean);
    var segs = [[]];
    paras.forEach(function (p) {
      p.split("[다음]").forEach(function (part, j) {
        if (j > 0) segs.push([]);
        part = part.trim();
        if (part) segs[segs.length - 1].push(part);
      });
    });
    return segs.filter(function (g, i) { return g.length || i > 0; });
  });
  var notesPanel = el("aside", "", "");
  notesPanel.id = "notes-panel";
  notesPanel.setAttribute("data-no-nav", "");
  notesPanel.setAttribute("aria-label", "발표자 노트");
  body.appendChild(notesPanel);
  var notesBtn = el("button", "", "노트");
  notesBtn.id = "notes-toggle";
  notesBtn.type = "button";
  notesBtn.title = "발표자 노트 보기 (N)";
  body.appendChild(notesBtn);
  function notesOn() { return body.classList.contains("notes-on"); }
  function renderNotes() {
    if (!notesOn()) return;
    var segs = notesData[cur] || [];
    notesPanel.textContent = "";
    var head = el("div", "np-head", (cur + 1) + " / " + slides.length + (maxStep(slides[cur]) ? "  ·  단계 " + step + " / " + maxStep(slides[cur]) : ""));
    notesPanel.appendChild(head);
    if (!segs.length) { notesPanel.appendChild(el("p", "np-empty", "(대본 없음)")); return; }
    var now = Math.min(step, segs.length - 1), nowEl = null;
    segs.forEach(function (g, i) {
      var box = el("div", "seg" + (i === now ? " now" : i < now ? " past" : ""), "");
      g.forEach(function (t, j) {
        var p = el("p", "", "");
        if (i > 0 && j === 0) p.appendChild(el("span", "np-next", "클릭 " + i));
        p.appendChild(document.createTextNode(t));
        box.appendChild(p);
      });
      if (!g.length && i > 0) { var p0 = el("p", "", ""); p0.appendChild(el("span", "np-next", "클릭 " + i)); box.appendChild(p0); }
      notesPanel.appendChild(box);
      if (i === now) nowEl = box;
    });
    if (nowEl && now > 0) nowEl.scrollIntoView({ block: "nearest" });
    else notesPanel.scrollTop = 0;
  }
  function setNotes(on) {
    body.classList.toggle("notes-on", on);
    try { localStorage.setItem("deck-notes", on ? "1" : "0"); } catch (err) {}
    fit(); renderNotes();
  }
  notesBtn.addEventListener("click", function () { setNotes(!notesOn()); });

  function fit() {
    if (isOverview()) { layoutOverview(); return; }
    var vw = window.innerWidth, vh = window.innerHeight;
    if (notesOn()) {
      if (vw >= vh) { var pw = Math.max(320, Math.round(vw * 0.32)); body.style.setProperty("--np-w", pw + "px"); vw -= pw; }
      else { var dh = Math.round(vw * H / W); body.style.setProperty("--np-top", dh + "px"); vh = dh; }
    }
    var k = Math.min(vw / W, vh / H);
    deck.style.transform = "translate(" + (vw - W * k) / 2 + "px," + (vh - H * k) / 2 + "px) scale(" + k + ")";
  }

  function layoutOverview() {
    var padX = 24, gap = 20, minW = 280;
    var w = body.clientWidth;
    var cols = Math.max(1, Math.min(5, Math.floor((w - padX * 2 + gap) / (minW + gap))));
    var k = (w - padX * 2 - gap * (cols - 1)) / cols / W;
    deck.style.setProperty("--cols", cols);
    deck.style.setProperty("--ovz", k.toFixed(5));
  }

  function showHud() {
    hud.textContent = (cur + 1) + " / " + slides.length;
    hud.style.opacity = 1;
    clearTimeout(hudTimer);
    hudTimer = setTimeout(function () { hud.style.opacity = 0; }, 1500);
  }

  /* ---------- 단계 (한 장 안에서 차례로 나타나기) ----------
     <section data-steps="2"> 안에서 data-at="1" 인 요소는 다음 키 한 번, data-at="2" 는 두 번 누르면 나타남.
     나타난 요소에는 .shown 이 붙고, 장에는 data-step="n" 이 붙음. 전체 보기와 인쇄에서는 마지막 단계로 보임 */
  function maxStep(s) { return parseInt(s.getAttribute("data-steps"), 10) || 0; }
  function applyStep(s, n) {
    s.setAttribute("data-step", n);
    [].forEach.call(s.querySelectorAll("[data-at]"), function (e) {
      var was = e.classList.contains("shown"), now = parseInt(e.getAttribute("data-at"), 10) <= n;
      e.classList.toggle("shown", now);
      /* 단계 안에 든 영상: 그 단계가 나타날 때 처음부터 재생, 사라지면 멈춤 */
      if (was === now || !s.classList.contains("on")) return;
      [].forEach.call(e.querySelectorAll("video[data-autoplay]"), function (v) {
        if (now) { try { v.currentTime = 0; } catch (err) {} var p = v.play(); if (p && p.catch) p.catch(function () {}); }
        else { v.pause(); try { v.currentTime = 0; } catch (err) {} }
      });
    });
  }
  function hiddenStep(v) {
    var a = v.closest("[data-at]");
    return a && !a.classList.contains("shown");
  }

  /* ---------- 영상: <video data-autoplay muted playsinline> 는 장에 들어올 때 처음부터 재생 ---------- */
  function syncMedia(entered, atEnd) {
    slides.forEach(function (s, i) {
      [].forEach.call(s.querySelectorAll("video"), function (v) {
        if (i !== cur) { v.pause(); return; }
        if (!entered || !v.hasAttribute("data-autoplay")) return;
        if (hiddenStep(v)) { v.pause(); return; }
        if (atEnd && v.duration) { v.pause(); v.currentTime = v.duration; return; }
        try { v.currentTime = 0; } catch (err) {}
        var p = v.play(); if (p && p.catch) p.catch(function () {});
      });
    });
  }

  function go(n, atEnd) {
    var prev = cur;
    cur = Math.max(0, Math.min(slides.length - 1, n));
    slides.forEach(function (s, i) {
      var on = i === cur;
      s.classList.toggle("on", on);
      if (on) s.removeAttribute("aria-hidden"); else s.setAttribute("aria-hidden", "true");
    });
    step = atEnd ? maxStep(slides[cur]) : 0;
    applyStep(slides[cur], step);
    syncMedia(true, atEnd);
    renderNotes();
    showHud();
    var h = "#" + (cur + 1);
    if (location.hash !== h) history.replaceState(null, "", h);
  }

  function next() {
    if (step < maxStep(slides[cur])) { step++; applyStep(slides[cur], step); renderNotes(); return; }
    if (cur < slides.length - 1) go(cur + 1);
  }
  function prev() {
    if (step > 0) { step--; applyStep(slides[cur], step); renderNotes(); return; }
    if (cur > 0) go(cur - 1, true);
  }

  function setOverview(on) {
    body.classList.toggle("overview", on);
    if (on) {
      layoutOverview();
      slides[cur].scrollIntoView({ block: "center" });
    } else {
      body.scrollTop = 0;
      fit();
    }
  }

  function fromHash() {
    var n = parseInt(location.hash.slice(1), 10);
    go(isNaN(n) ? 0 : n - 1);
  }

  function toggleFullscreen() {
    if (document.fullscreenElement) document.exitFullscreen();
    else if (document.documentElement.requestFullscreen) document.documentElement.requestFullscreen();
  }

  /* ---------- 키보드 ---------- */
  window.addEventListener("keydown", function (e) {
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    var t = e.target;
    if (t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName))) return;
    var k = e.key;

    if (k === "o" || k === "O") { setOverview(!isOverview()); return; }
    if (k === "Escape" && isOverview()) { setOverview(false); return; }
    if (k === "f" || k === "F") { toggleFullscreen(); return; }
    if (k === "g" || k === "G") { body.classList.toggle("guides"); return; }
    if (k === "n" || k === "N") { setNotes(!notesOn()); return; }
    if (isOverview()) return;

    if (k === "ArrowRight" || k === "ArrowDown" || k === "PageDown" || (k === " " && !e.shiftKey)) { next(); e.preventDefault(); }
    else if (k === "ArrowLeft" || k === "ArrowUp" || k === "PageUp" || (k === " " && e.shiftKey)) { prev(); e.preventDefault(); }
    else if (k === "r" || k === "R") { go(cur); }
    else if (k === "Home") { go(0); e.preventDefault(); }
    else if (k === "End") { go(slides.length - 1); e.preventDefault(); }
  });

  /* ---------- 휴대폰: 좌우로 밀어 넘기기 ---------- */
  /* pointer 이벤트는 브라우저가 가로 밀기를 제스처로 가져가면 pointercancel 로 끝나므로 touch 이벤트를 씀 */
  var touch = null, lastSwipe = 0;
  window.addEventListener("touchstart", function (e) {
    touch = (e.touches.length === 1 && !isOverview()) ? { x: e.touches[0].clientX, y: e.touches[0].clientY } : null;
  }, { passive: true });
  window.addEventListener("touchend", function (e) {
    if (!touch || !e.changedTouches.length) { touch = null; return; }
    var dx = e.changedTouches[0].clientX - touch.x, dy = e.changedTouches[0].clientY - touch.y;
    touch = null;
    if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) * 1.2) {
      lastSwipe = Date.now();
      if (dx < 0) next(); else prev();
    }
  }, { passive: true });

  /* ---------- 클릭: 오른쪽 = 다음, 왼쪽 = 이전 / 전체 보기에서는 그 장으로 ---------- */
  window.addEventListener("click", function (e) {
    if (Date.now() - lastSwipe < 500) return;
    if (isOverview()) {
      var s = e.target.closest(".slide");
      if (s) { go(slides.indexOf(s)); setOverview(false); }
      return;
    }
    if (e.target.closest("a, button, pre, input, textarea, select, audio, [data-no-nav]")) return;
    var sel = window.getSelection && String(window.getSelection());
    if (sel) return;
    if (e.clientX > window.innerWidth / 2) next(); else prev();
  });

  /* ---------- 글자가 하나씩 써지는 효과: <span class="typing" data-at="1">…</span>
     data-sep="|" 를 주면 글자 대신 | 로 나눈 덩어리(토큰)마다 나타남 ---------- */
  [].forEach.call(deck.querySelectorAll(".typing"), function (t) {
    var sep = t.getAttribute("data-sep");
    var chars = sep ? t.textContent.split(sep) : Array.from(t.textContent);
    t.setAttribute("aria-label", chars.join(""));
    t.textContent = "";
    chars.forEach(function (c, i) {
      var sp = document.createElement("span");
      sp.textContent = c;
      sp.style.setProperty("--i", i);
      sp.setAttribute("aria-hidden", "true");
      t.appendChild(sp);
    });
  });

  /* ---------- 단어 사이 연결선: <svg class="arcs"><path data-a="3" data-b="6"></svg>
     같은 장의 [data-tok="3"] 과 [data-tok="6"] 위쪽 가운데를 곡선으로 이음 (글꼴을 다 불러온 뒤 위치 계산) ---------- */
  function drawArcs(svg) {
    var host = svg.parentNode, slide = svg.closest(".slide");
    var hb = host.getBoundingClientRect();
    var k = hb.width / host.offsetWidth || 1;
    [].forEach.call(svg.querySelectorAll("path[data-a]"), function (p) {
      var a = slide.querySelector('[data-tok="' + p.getAttribute("data-a") + '"]');
      var b = slide.querySelector('[data-tok="' + p.getAttribute("data-b") + '"]');
      if (!a || !b) return;
      var ra = a.getBoundingClientRect(), rb = b.getBoundingClientRect();
      var ax = (ra.left + ra.width / 2 - hb.left) / k, bx = (rb.left + rb.width / 2 - hb.left) / k;
      var ay = (ra.top - hb.top) / k - 10, by = (rb.top - hb.top) / k - 10;
      var h = Math.min(260, 50 + Math.abs(bx - ax) * 0.42);
      p.setAttribute("d", "M" + ax.toFixed(1) + " " + ay.toFixed(1) + " C" + ax.toFixed(1) + " " + (ay - h).toFixed(1) + " " + bx.toFixed(1) + " " + (by - h).toFixed(1) + " " + bx.toFixed(1) + " " + by.toFixed(1));
      p.setAttribute("pathLength", "1");
    });
  }
  function drawArcsWhenVisible() {
    /* 숨은 장은 크기가 0 이라 잠깐 보이게 해서 잼 */
    [].forEach.call(deck.querySelectorAll("svg.arcs"), function (svg) {
      var s = svg.closest(".slide");
      var hidden = !s.classList.contains("on");
      if (hidden) { s.style.visibility = "hidden"; s.style.display = "block"; }
      drawArcs(svg);
      if (hidden) { s.style.visibility = ""; s.style.display = ""; }
    });
  }
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(drawArcsWhenVisible); else drawArcsWhenVisible();

  window.addEventListener("resize", fit);
  window.addEventListener("hashchange", fromHash);

  (function () {
    var on = /[?&]notes=1\b/.test(location.search);
    if (!on) { try { on = localStorage.getItem("deck-notes") === "1"; } catch (err) {} }
    if (on) body.classList.add("notes-on");
  })();
  fit();
  fromHash();
})();
