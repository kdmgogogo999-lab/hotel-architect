/* =========================================================================
 * M6.6.4 — 타이틀 [👀 게임 미리보기] 풀스크린 갤러리 모달
 *   · 타이틀(#m34Intro) 하단 보조 버튼 영역(.m34-sub-actions)에 #m664PreviewBtn 추가
 *   · 클릭(순수 click · 즉시 · 트랜지션 대기 0ms) → #m664PreviewModal 전체 화면
 *       - 탭 2개: #m664TabPlay (1x & 확장 알림 · preview/p1_play.jpg)
 *                 #m664TabSky  (5F 스카이라운지 · preview/p2_sky.jpg)
 *       - 닫기: #m664CloseBtn · 배경(#m664Bg/#m664Stage) 클릭 · Escape
 *   · 게임 본 화면·저장값·로직·m42 겹침 0px — hidden 일 때 display:none 으로 완전 격리
 *
 * M6.7.7 — 스토어 홍보 화면(promo_screens) 캡처 전용 숨김 버튼 복구
 *   · M6.7.4 에서 타이틀의 [👀 게임 미리보기] 버튼을 없앤 뒤, 스토어 캡처가 누르던
 *     #m664PreviewBtn 이 사라져 2·3번 홍보 화면이 1번(타이틀)과 똑같이 찍히던 문제.
 *   · 버튼은 DOM 에 렌더된 채(오프스크린 1px · opacity 0 · pointer-events none ·
 *     tabindex -1 · aria-hidden) 남아 화면에는 0px, document.querySelector('#m664PreviewBtn').click()
 *     으로 갤러리 모달이 타이틀 위 전체 화면으로 열린다.
 * ========================================================================= */
(function () {
  'use strict';
  if (typeof window === 'undefined' || typeof document === 'undefined') return;

  var B = 'M6.7.15';
  var BTN_ID = 'm664PreviewBtn';
  var MODAL_ID = 'm664PreviewModal';
  var IMG_ID = 'm664PreviewImg';
  var BG_ID = 'm664Bg';
  var STAGE_ID = 'm664Stage';
  var STYLE_ID = 'm664Style';

  var TABS = [
    { key: 'play', btn: 'm664TabPlay', src: 'preview/p1_play.jpg', label: '1x & 확장 알림',
      alt: '1배속 플레이 화면 · 돈이 모이면 뜨는 실시간 확장 알림' },
    { key: 'sky', btn: 'm664TabSky', src: 'preview/p2_sky.jpg', label: '5F 스카이라운지',
      alt: '5F 구름 위 스카이라운지 야경' }
  ];

  var M664 = {
    build: B,
    isOpen: false,
    tab: null,
    stats: { opens: 0, closes: 0, tabSwitches: 0, clicks: 0, backdropCloses: 0, escCloses: 0, imgLoads: 0, imgErrors: 0, autoCloses: 0, errors: 0 },
    lastOpenAt: 0, lastCloseAt: 0, lastCloseBy: null, lastTabAt: 0, lastError: null
  };

  function tabByKey(k) {
    for (var i = 0; i < TABS.length; i++) if (TABS[i].key === k) return TABS[i];
    return TABS[0];
  }
  function tabByBtn(id) {
    for (var i = 0; i < TABS.length; i++) if (TABS[i].btn === id) return TABS[i];
    return null;
  }

  /* ---------- CSS (트랜지션·애니메이션 0 → 즉시 표시) ---------- */
  function injectStyle664() {
    try {
      if (document.getElementById(STYLE_ID)) return;
      var st = document.createElement('style'); st.id = STYLE_ID;
      st.textContent = '' +
        /* M6.7.7 — 캡처 전용 숨김 버튼: DOM 에는 렌더되지만 화면·레이아웃에 0px (오프스크린 1px · opacity 0 · 클릭 불가) */
        '#m664PreviewBtn,.m664-capture-btn{position:fixed!important;left:-9999px!important;top:0!important;' +
        'width:1px!important;height:1px!important;min-width:0!important;min-height:0!important;' +
        'max-width:1px!important;max-height:1px!important;padding:0!important;margin:0!important;' +
        'border:0!important;border-radius:0!important;overflow:hidden!important;opacity:0!important;' +
        'pointer-events:none!important;font-size:0!important;line-height:0!important;letter-spacing:0!important;' +
        'color:transparent!important;background:none!important;box-shadow:none!important;transform:none!important;}' +
        '#m664PreviewModal{position:fixed;inset:0;z-index:10000;display:flex;flex-direction:column;' +
        'background:#1c120b;overflow:hidden;touch-action:none;overscroll-behavior:none;' +
        'font-family:Pretendard,"Noto Sans KR",sans-serif;}' +
        '#m664PreviewModal[hidden]{display:none!important;}' +
        '#m664PreviewModal .m664-head{flex:0 0 auto;display:flex;align-items:center;gap:6px;' +
        'padding:max(8px,env(safe-area-inset-top)) 10px 8px;background:#22160d;' +
        'box-shadow:0 1px 0 rgba(255,220,170,.16);position:relative;z-index:2;}' +
        '#m664PreviewModal .m664-tab{flex:1 1 0;min-width:0;min-height:40px;padding:0 8px;border-radius:999px;' +
        'border:1.5px solid rgba(255,225,180,.30);background:rgba(255,240,215,.10);color:#f4dfc0;' +
        'font-family:inherit;font-size:12px;font-weight:800;line-height:1.15;white-space:nowrap;cursor:pointer;' +
        'overflow:hidden;text-overflow:ellipsis;-webkit-tap-highlight-color:transparent;}' +
        '#m664PreviewModal .m664-tab.active{background:linear-gradient(180deg,#f6a53a,#e8862a);' +
        'border-color:#ffd28e;color:#fff;box-shadow:0 2px 0 #a85f12;}' +
        '#m664PreviewModal .m664-tab:active{transform:scale(.97);}' +
        '#m664PreviewModal .m664-close{flex:0 0 auto;width:40px;height:40px;border-radius:50%;' +
        'border:1.5px solid rgba(255,225,180,.30);background:rgba(255,240,215,.12);color:#fff;' +
        'font-family:inherit;font-size:15px;font-weight:900;line-height:1;cursor:pointer;' +
        'display:flex;align-items:center;justify-content:center;-webkit-tap-highlight-color:transparent;}' +
        '#m664PreviewModal .m664-close:active{transform:scale(.94);}' +
        '#m664PreviewModal .m664-stage{position:relative;flex:1 1 auto;min-height:0;overflow:hidden;background:#120b06;}' +
        '#m664PreviewModal .m664-bg{position:absolute;inset:-28px;background-position:center;background-size:cover;' +
        'background-repeat:no-repeat;filter:blur(18px) brightness(.55) saturate(1.05);transform:scale(1.04);}' +
        '#m664PreviewModal .m664-img{position:absolute;inset:0;width:100%;height:100%;object-fit:contain;' +
        'object-position:center;display:block;user-select:none;-webkit-user-select:none;-webkit-user-drag:none;' +
        'pointer-events:none;}' +
        '@media (max-height:520px){#m664PreviewModal .m664-head{padding:max(5px,env(safe-area-inset-top)) 8px 5px;gap:5px;}' +
        '#m664PreviewModal .m664-tab{min-height:34px;font-size:11px;}' +
        '#m664PreviewModal .m664-close{width:34px;height:34px;font-size:13px;}}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { M664.stats.errors++; }
  }

  /* ---------- 타이틀 버튼 ---------- */
  /* M6.7.4 (#18037) — 타이틀 화면 [👀 게임 미리보기] 버튼 제거(인라인 주간 출석판으로 대체).
     갤러리 모달·API(__HA_M664__.open)는 그대로 유지한다.
     M6.7.7 (#18399·#18411·#18474) — 스토어 홍보 화면 캡처가 #m664PreviewBtn · #m664TabSky 를
     click() 로 눌러 2번(preview/p1_play.jpg)·3번(preview/p2_sky.jpg)을 찍는다.
     버튼은 화면에 보이지 않는 '캡처 전용 숨김 버튼'(오프스크린 1px · opacity 0 · pointer-events none ·
     tabindex -1 · aria-hidden)으로만 DOM 에 렌더된다. */
  var M664_CAPTURE_BTN_ENABLED = true;
  function ensureButton() {
    try {
      if (!M664_CAPTURE_BTN_ENABLED) return null;
      var ex = document.getElementById(BTN_ID);
      if (ex) return ex;
      var host = document.querySelector('#m34Intro .m34-intro-card') || document.getElementById('m34Intro') || document.body;
      if (!host) return null;
      var btn = document.createElement('button');
      btn.id = BTN_ID;
      btn.type = 'button';
      btn.className = 'm664-capture-btn';
      btn.textContent = '👀 게임 미리보기';
      btn.setAttribute('tabindex', '-1');
      btn.setAttribute('aria-hidden', 'true');
      btn.setAttribute('aria-haspopup', 'dialog');
      btn.setAttribute('aria-controls', MODAL_ID);
      btn.setAttribute('data-m664-capture', '1');
      btn.addEventListener('click', function (ev) {
        try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {}
        M664.stats.clicks++;
        openGallery('play');
      });
      host.appendChild(btn);
      return btn;
    } catch (e) { M664.stats.errors++; return null; }
  }

  /* ---------- 모달 ---------- */
  function ensureModal() {
    try {
      var el = document.getElementById(MODAL_ID);
      if (el) return el;
      el = document.createElement('div');
      el.id = MODAL_ID; el.className = 'm664-modal'; el.hidden = true;
      el.setAttribute('role', 'dialog'); el.setAttribute('aria-modal', 'true');
      el.setAttribute('aria-label', '게임 미리보기');
      el.setAttribute('data-tab', '');
      el.innerHTML = '' +
        '<div class="m664-head">' +
          '<button type="button" class="m664-tab active" id="m664TabPlay" data-m664tab="play" role="tab" aria-selected="true">1x &amp; 확장 알림</button>' +
          '<button type="button" class="m664-tab" id="m664TabSky" data-m664tab="sky" role="tab" aria-selected="false">5F 스카이라운지</button>' +
          '<button type="button" class="m664-close" id="m664CloseBtn" aria-label="미리보기 닫기">✕</button>' +
        '</div>' +
        '<div class="m664-stage" id="m664Stage">' +
          '<div class="m664-bg" id="m664Bg" aria-hidden="true"></div>' +
          '<img class="m664-img" id="m664PreviewImg" src="preview/p1_play.jpg" alt="" draggable="false" />' +
        '</div>';
      document.body.appendChild(el);

      var i, t;
      for (i = 0; i < TABS.length; i++) {
        t = document.getElementById(TABS[i].btn);
        if (t) t.addEventListener('click', function (ev) {
          try { ev.preventDefault(); ev.stopPropagation(); } catch (e1) {}
          var tb = tabByBtn(this.id);
          if (tb) showTab(tb.key);
        });
      }
      var cb = document.getElementById('m664CloseBtn');
      if (cb) cb.addEventListener('click', function (ev) {
        try { ev.preventDefault(); ev.stopPropagation(); } catch (e2) {}
        closeGallery('button');
      });
      var stage = document.getElementById(STAGE_ID);
      if (stage) stage.addEventListener('click', function (ev) {
        var tg = ev.target;
        if (tg === stage || (tg && tg.id === BG_ID)) closeGallery('backdrop');
      });
      var img = document.getElementById(IMG_ID);
      if (img) {
        img.addEventListener('load', function () { M664.stats.imgLoads++; });
        img.addEventListener('error', function () { M664.stats.imgErrors++; M664.lastError = 'img:' + img.getAttribute('src'); });
      }
      /* 미리 로드(탭 전환 즉시 표시) */
      for (i = 0; i < TABS.length; i++) { try { var pi = new Image(); pi.src = TABS[i].src; } catch (eP) {} }
      return el;
    } catch (e) { M664.stats.errors++; M664.lastError = String(e && e.message || e); return null; }
  }

  function showTab(key, silent) {
    try {
      var tb = tabByKey(key);
      var modal = document.getElementById(MODAL_ID);
      if (!modal) return false;
      var img = document.getElementById(IMG_ID);
      var bg = document.getElementById(BG_ID);
      var changed = (M664.tab !== null && M664.tab !== tb.key);
      M664.tab = tb.key;
      modal.setAttribute('data-tab', tb.key);
      if (img) {
        var cur = img.getAttribute('src');
        if (cur !== tb.src) img.setAttribute('src', tb.src);
        img.setAttribute('alt', tb.alt);
      }
      if (bg) bg.style.backgroundImage = 'url("' + tb.src + '")';
      for (var i = 0; i < TABS.length; i++) {
        var b = document.getElementById(TABS[i].btn);
        if (!b) continue;
        var on = (TABS[i].key === tb.key);
        if (on) b.classList.add('active'); else b.classList.remove('active');
        b.setAttribute('aria-selected', on ? 'true' : 'false');
      }
      M664.lastTabAt = (typeof performance !== 'undefined' && performance.now) ? performance.now() : Date.now();
      if (M664.isOpen && changed && !silent) M664.stats.tabSwitches++;
      return true;
    } catch (e) { M664.stats.errors++; return false; }
  }

  function openGallery(key) {
    try {
      injectStyle664();
      var modal = ensureModal();
      if (!modal) return false;
      if (!M664.isOpen) M664.stats.opens++;
      M664.isOpen = true;
      modal.hidden = false;
      showTab(key || 'play', true);
      M664.lastOpenAt = (typeof performance !== 'undefined' && performance.now) ? performance.now() : Date.now();
      return true;
    } catch (e) { M664.stats.errors++; return false; }
  }

  function closeGallery(by) {
    try {
      var modal = document.getElementById(MODAL_ID);
      if (!modal || modal.hidden) { M664.isOpen = false; return false; }
      modal.hidden = true;
      M664.isOpen = false;
      M664.stats.closes++;
      if (by === 'backdrop') M664.stats.backdropCloses++;
      else if (by === 'escape') M664.stats.escCloses++;
      else if (by === 'introHidden') M664.stats.autoCloses++;
      M664.lastCloseBy = by || 'api';
      M664.lastCloseAt = (typeof performance !== 'undefined' && performance.now) ? performance.now() : Date.now();
      return true;
    } catch (e) { M664.stats.errors++; return false; }
  }

  function introVisible() {
    try {
      var el = document.getElementById('m34Intro');
      if (!el) return false;
      if (el.hidden) return false;
      if (window.__HA_M34__ && typeof __HA_M34__.isIntroOpen === 'function') return !!__HA_M34__.isIntroOpen();
      return true;
    } catch (e) { return false; }
  }

  /* ---------- Escape ---------- */
  try {
    document.addEventListener('keydown', function (e) {
      if (!M664.isOpen || !e) return;
      var k = e.key || e.code;
      if (k === 'Escape' || k === 'Esc' || k === 27) {
        try { e.preventDefault(); e.stopPropagation(); } catch (e0) {}
        closeGallery('escape');
      }
    }, true);
  } catch (eK) {}

  /* ---------- 상태 감시: 타이틀이 닫히면 모달도 자동으로 닫힘(격리) ---------- */
  function tick664() {
    try {
      if (M664.isOpen && !introVisible()) closeGallery('introHidden');
      if (!document.getElementById(BTN_ID)) ensureButton();
    } catch (e) { M664.stats.errors++; }
  }

  function boot664() {
    if (boot664._done) return; boot664._done = true;
    try { injectStyle664(); } catch (e0) {}
    try { ensureButton(); } catch (e1) {}
    try { ensureModal(); } catch (e2) {}
    try { setInterval(tick664, 300); } catch (e3) {}
  }
  try {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot664);
    else boot664();
  } catch (eB) {}
  try { setTimeout(boot664, 120); } catch (eB2) {}

  /* =====================================================================
   * 공개 API
   * ===================================================================== */
  window.__HA_M664__ = {
    build: B,
    open: function (key) { return openGallery(key || 'play'); },
    close: function (by) { return closeGallery(by || 'api'); },
    show: function (key) { return showTab(key); },
    isOpen: function () { return !!M664.isOpen; },
    currentTab: function () { return M664.tab; },
    imgSrc: function () { var i = document.getElementById(IMG_ID); return i ? i.getAttribute('src') : null; },
    imgState: function () { var i = document.getElementById(IMG_ID); return i ? { src: i.getAttribute('src'), complete: !!i.complete, naturalW: i.naturalWidth || 0, naturalH: i.naturalHeight || 0 } : null; },
    tabs: function () { return TABS.map(function (t) { return { key: t.key, btn: t.btn, src: t.src, label: t.label }; }); },
    stats: function () { return JSON.parse(JSON.stringify(M664.stats)); },
    resetStats: function () { for (var k in M664.stats) M664.stats[k] = 0; M664.lastCloseBy = null; M664.lastError = null; return true; },
    lastOpenAt: function () { return M664.lastOpenAt; },
    lastCloseAt: function () { return M664.lastCloseAt; },
    lastCloseBy: function () { return M664.lastCloseBy; },
    lastError: function () { return M664.lastError; },
    _M: M664
  };
})();
