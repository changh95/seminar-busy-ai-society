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

  var cur = 0;
  var hudTimer = 0;

  function isOverview() { return body.classList.contains("overview"); }

  function fit() {
    if (isOverview()) { layoutOverview(); return; }
    var vw = window.innerWidth, vh = window.innerHeight;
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

  function go(n) {
    cur = Math.max(0, Math.min(slides.length - 1, n));
    slides.forEach(function (s, i) {
      var on = i === cur;
      s.classList.toggle("on", on);
      if (on) s.removeAttribute("aria-hidden"); else s.setAttribute("aria-hidden", "true");
    });
    showHud();
    var h = "#" + (cur + 1);
    if (location.hash !== h) history.replaceState(null, "", h);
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
    if (isOverview()) return;

    if (k === "ArrowRight" || k === "ArrowDown" || k === "PageDown" || (k === " " && !e.shiftKey)) { go(cur + 1); e.preventDefault(); }
    else if (k === "ArrowLeft" || k === "ArrowUp" || k === "PageUp" || (k === " " && e.shiftKey)) { go(cur - 1); e.preventDefault(); }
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
      go(dx < 0 ? cur + 1 : cur - 1);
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
    if (e.target.closest("a, button, pre, input, textarea, select, video, audio, [data-no-nav]")) return;
    var sel = window.getSelection && String(window.getSelection());
    if (sel) return;
    go(e.clientX > window.innerWidth / 2 ? cur + 1 : cur - 1);
  });

  window.addEventListener("resize", fit);
  window.addEventListener("hashchange", fromHash);

  fit();
  fromHash();
})();
