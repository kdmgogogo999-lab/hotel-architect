
  /* ==================================================================
   * M4.2 — 전 화면 UI 겹침·잘림 전수 수정 (동명님 2026-12-26 18:45)
   *   "다음 목표 카드 오른쪽 건너뛰기 글자가 우측 플로팅 📋 아이콘에 가려지고,
   *    2/6 · 🛏 빛나는 자리에 고시원 방 칠... 이 말줄임 잘림"
   *   → 실측 기반 동적 레이아웃으로 플로팅 레이어가 서로 겹치지 않게 배치한다.
   *    ① 우측 플로팅 툴바(+ - ⌖ 🏠 🎬 📋): 뷰포트 높이에 안 들어가면 compact(24px)/tight(20px)로
   *       자동 축소해 아래쪽 아이콘이 잘리지 않는다 (터치 미스 0)
   *    ② 하단 카드 스택: 다음 목표 카드 → 컨텍스트 바 → 인부 고용 힌트 순으로
   *       실제 높이만큼 위로 쌓는다 (서로 겹침 0 · 짧은 화면 포함)
   *    ③ 우측 툴바와 수평 밴드가 겹치는 하단 카드는 오른쪽에 툴바 폭만큼 여유를 비우고
   *       가용 영역 중앙에 놓는다 (건너뛰기·버튼이 아이콘 아래로 파고들지 않음)
   *    ④ 토스트는 알림 스트립 아래로 내려가고, 길면 줄바꿈(말줄임 0)
   *    ⑤ 점검 패널은 우측 툴바 왼쪽 · 알림 스트립 아래 · 하단 스택 위에 머물고
   *       남는 높이는 내부 스크롤로 넘긴다
   *    ⑥ 짧은 화면(vp 높이 < 260px)에서 선택 컨텍스트 바가 뜨면 '다음 목표' 카드는
   *       잠시 자리를 비켜 좁은 캔버스를 가리지 않는다 (선택 해제 시 다시 표시)
   * ================================================================== */
  var M42_PAD_X = 8;
  var M42_GAP = 6;
  var m42LastSig = '';
  var m42InputKey = '';
  var m42LayoutScheduled = false;
  var m42Calls = 0, m42Runs = 0;

  function m42Num(v, fb) { var n = parseFloat(v); return isFinite(n) ? n : fb; }

  function m42Css(el, prop, val) {
    try { if (el && el.style && el.style[prop] !== val) el.style[prop] = val; } catch (e) {}
  }
  function m42Cls(el, cls, on) {
    try {
      if (!el || !el.classList) return;
      if (el.classList.contains(cls) !== !!on) el.classList.toggle(cls, !!on);
    } catch (e) {}
  }

  function m42IsOn(el, needClass) {
    if (!el) return false;
    if (el.hidden) return false;
    var cs = null;
    try { cs = getComputedStyle(el); } catch (e) { return false; }
    if (!cs || cs.display === 'none' || cs.visibility === 'hidden') return false;
    if (needClass && !(el.classList && el.classList.contains(needClass))) return false;
    var r = el.getBoundingClientRect();
    return r.width > 1 && r.height > 1;
  }

  function m42Layout() {
    m42Calls++;
    try {
      var vp = document.getElementById('viewport');
      if (!vp) return;
      var vr = vp.getBoundingClientRect();
      var vw = vr.width, vh = vr.height;
      if (vw < 60 || vh < 40) return;
      var pill = document.getElementById('guidePill');
      var ctx = document.getElementById('m34CtxBar');
      var hire = document.getElementById('hireHint');
      var toastEl = document.getElementById('toast');
      var alertEl = document.getElementById('alertStrip');
      var inspect = document.getElementById('inspectPanel');
      if (!pill) return;

      /* 입력 시그니처가 그대로면 아무것도 하지 않는다 (MutationObserver 자기-트리거 루프 방지) */
      var st0 = document.querySelector('.side-tools');
      var stBtnN = 0;
      if (st0 && st0.querySelectorAll) {
        var bs0 = st0.querySelectorAll('.icon-btn');
        for (var bi = 0; bi < bs0.length; bi++) {
          try { if (getComputedStyle(bs0[bi]).display !== 'none') stBtnN++; } catch (eb) {}
        }
      }
      /* M4.7 — 구역 탭 좌상단 '자유 구역 칠하기' 필(#m46ZoneToggle)도 레이아웃 입력으로 포함 */
      var zt0 = document.getElementById('m46ZoneToggle');
      var ztVis0 = !!(zt0 && !zt0.hidden && m42IsOn(zt0));
      var key = [
        Math.round(vw) + 'x' + Math.round(vh),
        ztVis0 ? ('Z' + Math.round(zt0.getBoundingClientRect().width)) : 'Z0',
        (pill.classList && pill.classList.contains('show')) ? ('P' + (pill.textContent || '').length) : 'P0',
        (ctx && !ctx.hidden) ? ('C' + (ctx.textContent || '').length) : 'C0',
        (hire && hire.classList && hire.classList.contains('show')) ? 'H1' : 'H0',
        (toastEl && toastEl.classList && toastEl.classList.contains('show')) ? ('T' + (toastEl.textContent || '').length + (toastEl.classList.contains('m44-has-undo') ? 'U' : '')) : 'T0',
        alertEl ? ('A' + (alertEl.children ? alertEl.children.length : 0) + ':' + (alertEl.textContent || '').length) : 'A0',
        (inspect && inspect.classList && inspect.classList.contains('show')) ? ('I' + (inspect.textContent || '').length) : 'I0',
        (document.body && document.body.classList && document.body.classList.contains('m40-easy')) ? 'E1' : 'E0',
        /* M5.4 — 가구 시트 열림 여부(토스트 회피 규칙 전환) */
        (function () { var sb = document.getElementById('itemSheetBg'); return (sb && !sb.hidden) ? 'K1' : 'K0'; })(),
        'S' + stBtnN
      ].join('|');
      if (key === m42InputKey) return;
      m42InputKey = key;
      m42Runs++;

      /* 0) 이전 인라인 보정값 초기화 (CSS 기본값으로 되돌려 측정) */
      m42Css(pill, 'left', ''); m42Css(pill, 'maxWidth', '');
      if (ctx) { m42Css(ctx, 'left', ''); m42Css(ctx, 'maxWidth', ''); m42Css(ctx, 'bottom', ''); }
      if (hire) { m42Css(hire, 'left', ''); m42Css(hire, 'maxWidth', ''); m42Css(hire, 'bottom', ''); }
      if (toastEl) { m42Css(toastEl, 'top', ''); m42Css(toastEl, 'bottom', ''); m42Css(toastEl, 'left', ''); m42Css(toastEl, 'maxWidth', ''); }
      if (inspect) { m42Css(inspect, 'right', ''); m42Css(inspect, 'top', ''); m42Css(inspect, 'maxHeight', ''); }
      if (alertEl) m42Css(alertEl, 'paddingLeft', '');

      /* 1) 우측 플로팅 툴바: 뷰포트 세로에 맞게 자동 축소 */
      var st = document.querySelector('.side-tools');
      var stVis = false, sideLeftVp = vw, sideTopVp = 0, sideBottomVp = 0;
      if (st) {
        m42Cls(st, 'm42-compact', false);
        m42Cls(st, 'm42-tight', false);
        var sr = st.getBoundingClientRect();
        if (sr.width > 2 && sr.height > 2 && sr.bottom > vr.top && sr.top < vr.bottom) {
          if (sr.bottom - vr.top > vh - 1) {
            m42Cls(st, 'm42-compact', true);
            sr = st.getBoundingClientRect();
          }
          if (sr.bottom - vr.top > vh - 1) {
            m42Cls(st, 'm42-tight', true);
            sr = st.getBoundingClientRect();
          }
          stVis = true;
          sideLeftVp = sr.left - vr.left;
          sideTopVp = sr.top - vr.top;
          sideBottomVp = sr.bottom - vr.top;
        }
      }

      /* 2) 하단 기준 오프셋 (CSS: 기본 42px, 짧은 화면 4px) */
      var base = (typeof window !== 'undefined' && window.innerHeight <= 520) ? 4 : 42;
      var cb = m42Num(getComputedStyle(pill).bottom, NaN);
      if (isFinite(cb) && cb >= 0 && cb < 200) base = cb;

      var ctxOn = m42IsOn(ctx);
      var pillWants = !!(pill.classList && pill.classList.contains('show')) && !pill.hidden;
      /* 짧은 화면(vp 높이 < 260px)에서는 선택 컨텍스트 바가 뜰 때 '다음 목표' 카드를 잠시 비켜 둔다 */
      var pillHold = (vh < 260 && pillWants && ctxOn);
      m42Cls(pill, 'm42-ctx-hold', pillHold);
      var pillOn = pillWants && !pillHold;
      var hireOn = m42IsOn(hire, 'show');
      var alertOn = !!(alertEl && m42IsOn(alertEl) && alertEl.children && alertEl.children.length > 0);
      var toastOn = m42IsOn(toastEl, 'show');
      var inspectOn = m42IsOn(inspect, 'show');
      /* M4.7 — 구역 탭 토글 필: 상단 안내 칩(alertStrip)·토스트와 겹치지 않게 좌측 여백 확보 */
      var ztEl = document.getElementById('m46ZoneToggle');
      var ztOn = !!(ztEl && !ztEl.hidden && m42IsOn(ztEl));
      var ztRightVp = 0, ztBottomVp = 0, ztH = 0;
      if (ztOn) {
        var zr = ztEl.getBoundingClientRect();
        ztRightVp = zr.right - vr.left; ztBottomVp = zr.bottom - vr.top; ztH = zr.height;
      }
      if (ztOn && alertEl) m42Css(alertEl, 'paddingLeft', Math.max(0, Math.round(ztRightVp - (alertEl.getBoundingClientRect().left - vr.left) + 6)) + 'px');

      /* 3) 하단 스택 배치: reserveRight = 오른쪽 경계(vp 좌표) */
      function applyBottom(reserveRight) {
        var confine = reserveRight < vw - 1;
        var left = M42_PAD_X;
        var right = Math.max(left + 80, reserveRight - M42_PAD_X);
        var avail = Math.round(right - left);
        var center = Math.round((left + right) / 2);
        if (confine) {
          if (pillOn) { m42Css(pill, 'left', center + 'px'); m42Css(pill, 'maxWidth', avail + 'px'); }
          if (ctxOn) { m42Css(ctx, 'left', center + 'px'); m42Css(ctx, 'maxWidth', avail + 'px'); }
          if (hireOn) { m42Css(hire, 'left', center + 'px'); m42Css(hire, 'maxWidth', avail + 'px'); }
        }
        var y = base;
        if (pillOn) { y += pill.getBoundingClientRect().height + M42_GAP; }
        if (ctxOn) {
          m42Css(ctx, 'bottom', Math.round(y) + 'px');
          y += ctx.getBoundingClientRect().height + M42_GAP;
        }
        if (hireOn) { m42Css(hire, 'bottom', Math.round(y) + 'px'); }
        var any = pillOn || ctxOn || hireOn;
        return any ? (vh - (y - M42_GAP)) : (vh - 4);
      }

      var stackTop = applyBottom(vw);
      if (stVis && stackTop < sideBottomVp + 2) {
        /* 우측 툴바와 수평 밴드가 겹치면 그 폭만큼 비우고 다시 배치 */
        stackTop = applyBottom(sideLeftVp);
      }

      /* 4) 토스트: 알림 스트립 아래로, 우측 툴바를 침범하면 그 왼쪽으로 */
      var alertBottom = 0;
      if (alertOn) {
        alertBottom = alertEl.getBoundingClientRect().bottom - vr.top;
      }
      var sheetOpen = false;
      try { var sheetBg0 = document.getElementById('itemSheetBg'); sheetOpen = !!(sheetBg0 && !sheetBg0.hidden); } catch (eSh) {}
      if (toastOn) {
        var undoHero = !!(toastEl.classList && toastEl.classList.contains('m44-has-undo'));
        if (undoHero) {
          /* M5.7 P1 — 5초 ❔ 되돌리기 토스트는 하단 스택(다음 목표 위)에 크게: 건물 모서리와 덜 겹치고 손 닿는 곳에 */
          var ub = Math.max(6, Math.round(vh - stackTop + M42_GAP));
          m42Css(toastEl, 'top', 'auto');
          m42Css(toastEl, 'bottom', ub + 'px');
          /* 관리인 안내 말풍선(m46, z84)과 겹치면 기존 상단 위치로 폴백 (겹침 0) */
          try {
            var mb = document.getElementById('m46Bubble');
            if (mb && !mb.hidden) {
              var mcs = getComputedStyle(mb);
              if (mcs.display !== 'none' && mcs.visibility !== 'hidden') {
                var mr = mb.getBoundingClientRect();
                if (mr.width > 1 && mr.height > 1) {
                  var tr0 = toastEl.getBoundingClientRect();
                  var ovM46 = !(tr0.right <= mr.left || tr0.left >= mr.right || tr0.bottom <= mr.top || tr0.top >= mr.bottom);
                  if (ovM46) {
                    m42Css(toastEl, 'bottom', '');
                    var tbF = -1;
                    if (alertOn) tbF = Math.max(0, alertBottom);
                    if (ztOn) tbF = Math.max(tbF, ztBottomVp);
                    m42Css(toastEl, 'top', tbF >= 0 ? Math.round(tbF + M42_GAP) + 'px' : '6px');
                  }
                }
              }
            }
          } catch (eM46ov) {}
        } else {
          m42Css(toastEl, 'bottom', '');
          /* M4.7 — 알림 칩(alert) 아래 + 구역 토글 필(zToggle) 아래 중 더 낮은 쪽 */
          var topBase = -1;
          if (alertOn) topBase = Math.max(0, alertBottom);
          if (ztOn) topBase = Math.max(topBase, ztBottomVp);
          if (topBase >= 0) m42Css(toastEl, 'top', Math.round(topBase + M42_GAP) + 'px');
        }
        var tr = toastEl.getBoundingClientRect();
        /* M5.4 — 가구 시트가 열려 있으면 점검 패널/우측 툴바 회피 규칙을 끄고 상단 전체 폭(시트 위)으로 */
        if (sheetOpen) {
          var swMax = Math.max(160, Math.round(vw - 24));
          m42Css(toastEl, 'left', Math.round(vw / 2) + 'px');
          m42Css(toastEl, 'maxWidth', swMax + 'px');
        }
        var tTop = tr.top - vr.top, tBot = tr.bottom - vr.top;
        /* M4.4 — 점검 패널이 열려 있으면 토스트도 패널 왼쪽 띠로 비켜 배치 (겹침 0) */
        var tLimit = sideLeftVp;
        if (inspectOn) {
          var irW = inspect.getBoundingClientRect().width || Math.min(236, vw - 110);
          var irRight = stVis ? Math.max(0, vw - sideLeftVp + M42_GAP) : 54;
          var iLeftEdge = vw - irRight - irW;
          if (iLeftEdge - M42_GAP < tLimit) tLimit = iLeftEdge - M42_GAP;
        }
        var hitSide = !sheetOpen && stVis && (tr.right - vr.left) > sideLeftVp - 2 && tBot > sideTopVp && tTop < sideBottomVp;
        if (!sheetOpen && (hitSide || (tLimit < vw - 1 && (tr.right - vr.left) > tLimit - 2))) {
          var tLeft = M42_PAD_X, tRight = Math.max(tLeft + 80, tLimit - M42_PAD_X);
          m42Css(toastEl, 'left', Math.round((tLeft + tRight) / 2) + 'px');
          m42Css(toastEl, 'maxWidth', Math.round(tRight - tLeft) + 'px');
        }
      }

      /* 5) 점검 패널: 우측 툴바 왼쪽 · 알림 스트립 아래 · 하단 스택 위 */
      if (inspectOn) {
        if (stVis) m42Css(inspect, 'right', Math.max(0, Math.round(vw - sideLeftVp + M42_GAP)) + 'px');
        var topCss = m42Num(getComputedStyle(inspect).top, NaN);
        var topOff = (isFinite(topCss) && topCss >= 0) ? topCss : 8;
        if (alertOn) topOff = Math.max(topOff, alertBottom + M42_GAP);
        m42Css(inspect, 'top', Math.round(topOff) + 'px');
        var ir = inspect.getBoundingClientRect();
        var iTop = ir.top - vr.top;
        var limit = (pillOn || ctxOn || hireOn) ? (stackTop - 4) : (vh - 4);
        var maxH = Math.floor(limit - iTop);
        if (maxH < 24) maxH = 24;
        m42Css(inspect, 'maxHeight', maxH + 'px');
      }

      /* 6) 레이아웃 시그니처 (변화 감지용) */
      var sig = [Math.round(vw), Math.round(vh), pillOn ? Math.round(pill.getBoundingClientRect().height) : 0,
        ctxOn ? 1 : 0, hireOn ? 1 : 0, toastOn ? 1 : 0, alertOn ? 1 : 0, inspectOn ? 1 : 0,
        pillHold ? 1 : 0, stVis ? Math.round(sideLeftVp) : 0, st ? st.className : '', ztOn ? Math.round(ztH) : 0].join('|');
      m42LastSig = sig;
    } catch (e) {}
  }

  function m42Schedule() {
    if (m42LayoutScheduled) return;
    m42LayoutScheduled = true;
    try {
      if (typeof requestAnimationFrame === 'function') {
        requestAnimationFrame(function () { m42LayoutScheduled = false; try { m42Layout(); } catch (e) {} });
      } else {
        setTimeout(function () { m42LayoutScheduled = false; try { m42Layout(); } catch (e) {} }, 16);
      }
    } catch (e) { m42LayoutScheduled = false; }
  }

  /* ---------------- 훅 연결 ---------------- */
  try {
    var __m42PrevHud = updateHud;
    updateHud = function () {
      __m42PrevHud();
      try { m42Layout(); } catch (e1) {}
    };
  } catch (eHud42) {}
  try {
    var __m42PrevToast = showToast;
    showToast = function (msg) {
      var r = __m42PrevToast(msg);
      try { m42Layout(); } catch (e1) {}
      return r;
    };
  } catch (eToast42) {}
  try {
    if (typeof window !== 'undefined' && window.addEventListener) {
      window.addEventListener('resize', function () { try { m42Layout(); } catch (e1) {} });
    }
  } catch (eResize42) {}
  try {
    if (typeof ResizeObserver === 'function') {
      var vpEl42 = document.getElementById('viewport');
      if (vpEl42) new ResizeObserver(function () { m42Schedule(); }).observe(vpEl42);
    }
  } catch (eRo42) {}
  /* 모달·시트·인트로가 열리거나 닫힐 때도 즉시 (우리 자신이 쓴 스타일 변화는 값이 같으면 다시 쓰지 않으므로 루프 없음) */
  try {
    if (typeof MutationObserver === 'function' && document.body) {
      var mo42 = new MutationObserver(function () { m42Schedule(); });
      ['m34CtxBar', 'guidePill', 'hireHint', 'inspectPanel', 'toast', 'alertStrip', 'm34Intro', 'm46ZoneToggle', 'toolStrip'].forEach(function (id) {
        var el = document.getElementById(id);
        if (el) mo42.observe(el, { attributes: true, attributeFilter: ['class', 'hidden', 'style'], childList: true, subtree: true });
      });
    }
  } catch (eMo42) {}
  /* 부트 직후 한 번 */
  try {
    var H42 = window.__HA_M34_H__;
    if (H42 && typeof H42.bootAfter === 'function') {
      var __m42PrevBoot = H42.bootAfter;
      H42.bootAfter = function () {
        try { __m42PrevBoot(); } catch (e) {}
        try { m42Layout(); } catch (e2) {}
        try { setTimeout(function () { m42Layout(); }, 120); } catch (e3) {}
      };
    }
  } catch (eB42) {}

  /* ---------------- 테스트 · 진단 API ---------------- */
  try {
    window.__HA_M42__ = {
      layout: function () { m42Layout(); return true; },
      sig: function () { return m42LastSig; },
      stats: function () { return { calls: m42Calls, runs: m42Runs }; },
      snap: function () {
        var out = {};
        ['guidePill', 'm34CtxBar', 'hireHint', 'toast', 'alertStrip', 'inspectPanel'].forEach(function (id) {
          var el = document.getElementById(id);
          if (!el || !m42IsOn(el)) return;
          var r = el.getBoundingClientRect();
          out[id] = { x0: Math.round(r.left), y0: Math.round(r.top), x1: Math.round(r.right), y1: Math.round(r.bottom) };
        });
        var st = document.querySelector('.side-tools');
        if (st) {
          var sr = st.getBoundingClientRect();
          out.sideTools = { x0: Math.round(sr.left), y0: Math.round(sr.top), x1: Math.round(sr.right), y1: Math.round(sr.bottom), cls: st.className };
        }
        return out;
      },
      padX: M42_PAD_X,
      gap: M42_GAP
    };
  } catch (eAPI42) {}
