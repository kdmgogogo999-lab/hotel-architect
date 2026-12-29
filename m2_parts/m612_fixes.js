
  /* ==================================================================
   * M6.1.2 — GPT #487 P0 2건 + P1③ · 뮤즈 #486 팁 합산/토스트 정리
   *   A. [P0①] m51 주문 상태(orderId/phase/paid/inventoryDeducted/tableUid/zoneId...) 완전 영속화
   *        · G.m51.paidOrderIds / deductedOrderIds 영속 멱등 가드 (재결제 0 · 재고 이중 차감 0)
   *        · 로드 후 이미 PAID/SERVED/paid 식사 중 손님은 잔여 식사 시간만 소비 → 정상 퇴실
   *        · 유령 m51 상태(테이블/층 불일치 · 주문 상태 없는 m51) 로드 시 정리(결제 0)
   *   B. [P0②] (m34_extras.js) 완공 판정 = 호텔 전체 floors[0..4] · 최초 완공 보상 1회 마커 G.m51.rewardedZones
   *   C. [P1③] (m611_fixes.js) 층간 바·식당 toService 경로 매 틱 재계산 억제(pathReused)
   *   D. [뮤즈 #486] 팁 플로팅 같은 구역/1.2초 합산 + 동시 최대 3개 · 토스트 최대 2줄 스택
   * ================================================================== */
  (function () {
    'use strict';
    if (typeof window === 'undefined' || typeof document === 'undefined') return;

    var M612 = {
      stats: {
        snapshots: 0, restores: 0, ghostLoadCleaned: 0, paidRestored: 0, ghostAdoptCleaned: 0,
        payments: 0, payGuarded: 0, stockDeducts: 0, stockGuarded: 0,
        tipCreated: 0, tipMerged: 0, tipCapped: 0, tipMaxSimultaneous: 0, tipTotalValue: 0,
        toastShown: 0, toastMerged: 0, toastDroppedOldest: 0, toastMaxLines: 0, toastLines: 0
      },
      lastResume: null, lastTip: null
    };
    function m612Bump(k, extra) {
      try { M612.stats[k] = (M612.stats[k] || 0) + 1; if (extra !== undefined) M612.stats['last_' + k] = extra; } catch (e) {}
    }
    function m612NowMs() { try { return (typeof performance !== 'undefined' && performance.now) ? performance.now() : Date.now(); } catch (e) { return Date.now(); } }
    function m612Json(v) { try { return JSON.parse(JSON.stringify(v)); } catch (e) { return null; } }

    /* ---------------- 1) [P0①] m51 주문 상태 영속화 ---------------- */
    var M612_ORDER_KEYS = ['tableUid', 'seat', 'cap', 'zoneId', 'phase', 'waitT', 'orders', 'imp20', 'down25', 'orderStartAt',
      'dishId', 'dishStar', 'substitute', 'quality', 'cookJobId', 'cookStationUid', 'cookTuned', 'chefId', 'cookSeconds', 'chefRole',
      'deliverJobId', 'deliverTuned', 'serverId', 'deliverSeconds', 'eatT', 'eatMax', 'servedAt', 'orderId', 'state',
      'paid', 'inventoryDeducted', 'paidAt', 'paidOrderId', 'hold', 'carriedBy', 'orderJobId', 'pickupJobId', 'claim'];
    function m612CloneOrder(o) {
      if (!o || typeof o !== 'object') return null;
      var out = {};
      for (var i = 0; i < M612_ORDER_KEYS.length; i++) {
        var k = M612_ORDER_KEYS[i];
        if (o[k] === undefined) continue;
        out[k] = (o[k] && typeof o[k] === 'object') ? m612Json(o[k]) : o[k];
      }
      return out;
    }

    var __m612PrevSnapshot = snapshot;
    snapshot = function () {
      var snap = __m612PrevSnapshot.apply(this, arguments);
      try {
        if (snap && typeof G !== 'undefined' && G) {
          /* M6.1.3 [뮤즈 #489 P1 ①] — 배열 인덱스 매칭 폐기, guest.id / job.id Map 매칭 + 깊은 복사(참조 공유 0) */
          if (Array.isArray(snap.guests) && Array.isArray(G.guests)) {
            var sgById = {};
            for (var si = 0; si < snap.guests.length; si++) {
              var sgx = snap.guests[si];
              if (sgx && sgx.id !== undefined && sgx.id !== null) sgById[String(sgx.id)] = sgx;
            }
            for (var i = 0; i < G.guests.length; i++) {
              var g = G.guests[i]; if (!g || !g.m51) continue;
              var sg = (g.id !== undefined && g.id !== null) ? sgById[String(g.id)] : null;
              if (sg) sg.m51 = m612Json(g.m51) || m612CloneOrder(g.m51);
            }
          }
          if (Array.isArray(snap.jobs) && Array.isArray(G.jobs)) {
            var sjById = {};
            for (var sji = 0; sji < snap.jobs.length; sji++) {
              var sjx = snap.jobs[sji];
              if (sjx && sjx.id !== undefined && sjx.id !== null) sjById[String(sjx.id)] = sjx;
            }
            for (var j = 0; j < G.jobs.length; j++) {
              var jj = G.jobs[j]; if (!jj || jj.m51 === undefined || jj.m51 === null) continue;
              var sj = (jj.id !== undefined && jj.id !== null) ? sjById[String(jj.id)] : null;
              if (sj) sj.m51 = (typeof jj.m51 === 'object') ? m612Json(jj.m51) : jj.m51;
            }
          }
          if (G.m51 && typeof G.m51 === 'object') snap.m51 = m612Json(G.m51);
          M612.stats.snapshots++;
        }
      } catch (e) {}
      return snap;
    };

    var __m612PrevRestoreSnap = restoreSnap;
    restoreSnap = function (snap) {
      var ok = __m612PrevRestoreSnap.apply(this, arguments);
      try {
        if (ok && typeof G !== 'undefined' && G) {
          /* 1) G.m51 영속 저장소 복원 (없으면 빈 저장소) */
          if (snap && snap.m51 && typeof snap.m51 === 'object') G.m51 = m612Json(snap.m51) || {};
          if (!G.m51 || typeof G.m51 !== 'object') G.m51 = {};
          if (!G.m51.paidOrderIds || typeof G.m51.paidOrderIds !== 'object') G.m51.paidOrderIds = {};
          if (!G.m51.deductedOrderIds || typeof G.m51.deductedOrderIds !== 'object') G.m51.deductedOrderIds = {};
          if (!G.m51.rewardedZones || typeof G.m51.rewardedZones !== 'object') G.m51.rewardedZones = {};
          if (!G.m51.stockBuyDay || typeof G.m51.stockBuyDay !== 'object') G.m51.stockBuyDay = {};
          /* 2) m51 작업 모드(cook/pickup/deliver/take) 복원 — M6.1.3 job.id Map 매칭 + 깊은 복사(참조 공유 0) */
          if (snap && Array.isArray(snap.jobs) && Array.isArray(G.jobs)) {
            var sjR = {};
            for (var sri = 0; sri < snap.jobs.length; sri++) {
              var sjr = snap.jobs[sri];
              if (sjr && sjr.id !== undefined && sjr.id !== null) sjR[String(sjr.id)] = sjr;
            }
            for (var ji = 0; ji < G.jobs.length; ji++) {
              var jb = G.jobs[ji]; if (!jb) continue;
              var sj2 = (jb.id !== undefined && jb.id !== null) ? sjR[String(jb.id)] : null;
              if (sj2 && sj2.m51 !== undefined && sj2.m51 !== null) jb.m51 = (typeof sj2.m51 === 'object') ? m612Json(sj2.m51) : sj2.m51;
            }
          }
          /* 2-b) guest.m51 id 기준 재매칭 + 깊은 복사 (base restore 가 참조를 물려줘도 공유 0) */
          if (snap && Array.isArray(snap.guests) && Array.isArray(G.guests)) {
            var sgR = {};
            for (var sgi = 0; sgi < snap.guests.length; sgi++) {
              var sgr = snap.guests[sgi];
              if (sgr && sgr.id !== undefined && sgr.id !== null) sgR[String(sgr.id)] = sgr;
            }
            for (var gi2 = 0; gi2 < G.guests.length; gi2++) {
              var gg = G.guests[gi2]; if (!gg) continue;
              var sgr2 = (gg.id !== undefined && gg.id !== null) ? sgR[String(gg.id)] : null;
              if (sgr2 && sgr2.m51 && typeof sgr2.m51 === 'object') gg.m51 = m612Json(sgr2.m51);
              else if (!sgr2 && gg.m51) delete gg.m51;
            }
          }
          /* 3) m51 주문 이어하기 + 유령 상태 로드 정리 (floors·guest floor 복원 뒤인 outermost 래퍼에서 실행) */
          var res = null;
          try { if (window.__HA_M51__ && typeof window.__HA_M51__.resumeAfterLoad === 'function') res = window.__HA_M51__.resumeAfterLoad(); } catch (eR) {}
          M612.lastResume = res;
          M612.stats.restores++;
        }
      } catch (e0) {}
      return ok;
    };

    /* ---------------- 2) [뮤즈 #486] 팁 플로팅 합산 · 동시 표시 상한 3 ---------------- */
    var M612_TIP_WINDOW_MS = 1200;
    var M612_TIP_CAP = 3;
    var m612TipEntries = [];
    function m612ParseTip(text) {
      var m = /^팁\s*\+([0-9]+(?:\.[0-9]+)?)원$/.exec(String(text == null ? '' : text).trim());
      return m ? Number(m[1]) : null;
    }
    function m612FmtNum(n) { n = Math.round(Number(n) * 100) / 100; return (Math.abs(n - Math.round(n)) < 1e-9) ? String(Math.round(n)) : String(n); }
    function m612TipActive() {
      try {
        for (var i = m612TipEntries.length - 1; i >= 0; i--) {
          var e = m612TipEntries[i];
          if (!e || !e.ref || floats.indexOf(e.ref) === -1 || (e.ref.life || 0) <= 0) m612TipEntries.splice(i, 1);
        }
      } catch (e) {}
      return m612TipEntries;
    }
    function m612TipKey(wx, wy) {
      var fl = 0;
      try { if (window.__HA_M61__ && window.__HA_M61__.ready && window.__HA_M61__.ready()) fl = window.__HA_M61__.ctx() | 0; } catch (e) {}
      var bx = Math.floor(wx / (TILE * 2)), by = Math.floor(wy / (TILE * 2));
      return fl + ':' + bx + ':' + by;
    }
    var __m612PrevAddFloat = addFloat;
    addFloat = function (wx, wy, text, color) {
      try {
        var val = m612ParseTip(text);
        if (val === null) return __m612PrevAddFloat.apply(this, arguments);
        var now = m612NowMs();
        var entries = m612TipActive();
        var key = m612TipKey(wx, wy);
        /* 1) 같은 구역 + 1.2초 윈도우 → 합산 ("팁 +12원") */
        var pick = null;
        for (var i = entries.length - 1; i >= 0; i--) {
          var e = entries[i];
          if (e.key === key && (now - e.lastAt) <= M612_TIP_WINDOW_MS) { pick = e; break; }
        }
        if (pick) {
          pick.total += val; pick.count++; pick.lastAt = now;
          pick.ref.text = '팁 +' + m612FmtNum(pick.total) + '원';
          pick.ref.life = Math.max(pick.ref.life || 0, 1.5);
          M612.stats.tipMerged++; M612.stats.tipTotalValue += val;
          M612.lastTip = { key: key, text: pick.ref.text, total: pick.total, count: pick.count, merged: true, at: Math.round(now) };
          return;
        }
        /* 2) 화면 동시 표시 상한(최대 3개) — 넘으면 가장 가까운 기존 팁에 합산(금액 유실 0) */
        if (entries.length >= M612_TIP_CAP) {
          var near = null, best = Infinity;
          for (var k = 0; k < entries.length; k++) {
            var e2 = entries[k];
            var d = Math.abs(e2.wx - wx) + Math.abs(e2.wy - wy);
            if (d < best) { best = d; near = e2; }
          }
          if (near) {
            near.total += val; near.count++; near.lastAt = now;
            near.ref.text = '팁 +' + m612FmtNum(near.total) + '원';
            near.ref.life = Math.max(near.ref.life || 0, 1.5);
            M612.stats.tipMerged++; M612.stats.tipCapped++; M612.stats.tipTotalValue += val;
            M612.lastTip = { key: near.key, text: near.ref.text, total: near.total, count: near.count, merged: true, capped: true, at: Math.round(now) };
            return;
          }
        }
        /* 3) 새 팁 플로팅 */
        var beforeLen = floats.length;
        __m612PrevAddFloat.call(this, wx, wy, text, color);
        var ref = (floats.length > beforeLen) ? floats[floats.length - 1] : null;
        if (ref) {
          entries.push({ key: key, wx: wx, wy: wy, total: val, count: 1, firstAt: now, lastAt: now, color: color || '#2f9e7f', ref: ref });
          M612.stats.tipCreated++; M612.stats.tipTotalValue += val;
          var cur = m612TipActive().length;
          if (cur > M612.stats.tipMaxSimultaneous) M612.stats.tipMaxSimultaneous = cur;
          M612.lastTip = { key: key, text: ref.text, total: val, count: 1, merged: false, at: Math.round(now) };
        }
        return;
      } catch (e) { return __m612PrevAddFloat.apply(this, arguments); }
    };
    function m612TipState() {
      var entries = m612TipActive();
      var list = [];
      for (var i = 0; i < entries.length; i++) {
        var e = entries[i];
        list.push({ key: e.key, text: e.ref.text, total: e.total, count: e.count, wx: Math.round(e.wx), wy: Math.round(e.wy), life: Math.round((e.ref.life || 0) * 100) / 100 });
      }
      var tipFloats = 0;
      try { for (var k = 0; k < floats.length; k++) if (m612ParseTip(floats[k].text) !== null) tipFloats++; } catch (e) {}
      return { active: entries.length, tipFloats: tipFloats, cap: M612_TIP_CAP, windowMs: M612_TIP_WINDOW_MS, entries: list,
        maxSimultaneous: M612.stats.tipMaxSimultaneous, created: M612.stats.tipCreated, merged: M612.stats.tipMerged, totalValue: Math.round(M612.stats.tipTotalValue * 100) / 100,
        last: M612.lastTip ? m612Json(M612.lastTip) : null };
    }

    /* ---------------- 3) [뮤즈 #486] 토스트 최대 2줄 스택 (오래된 것 즉시 제거 · 중복 병합) ---------------- */
    var M612_TOAST_MAX = 2;
    var M612_TOAST_MS = 2000;
    var m612Toast = { lines: [], lastHtml: '', timer: null };
    function m612ToastEl() { try { return document.getElementById('toast'); } catch (e) { return null; } }
    function m612HtmlEsc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
    function m612ToastHtml() {
      var html = '';
      for (var i = 0; i < m612Toast.lines.length; i++) {
        html += '<div class="m612-toast-line' + (i === 0 && m612Toast.lines.length > 1 ? ' m612-toast-old' : '') + '">' + m612HtmlEsc(m612Toast.lines[i].text) + '</div>';
      }
      return html;
    }
    function m612ToastRender() {
      var el = m612ToastEl(); if (!el) return;
      try {
        if (el.classList && el.classList.contains('m44-has-undo')) { m612Toast.lastHtml = ''; return; }  /* 되돌리기 토스트는 m44 소유 */
        if (!m612Toast.lines.length) {
          if (m612Toast.lastHtml && el.innerHTML === m612Toast.lastHtml && el.classList) el.classList.remove('show');
          m612Toast.lastHtml = '';
          return;
        }
        var html = m612ToastHtml();
        if (el.innerHTML !== html) el.innerHTML = html;
        if (el.classList) { el.classList.add('m612-stack'); el.classList.add('show'); }
        /* 먼저 레이아웃(알림 아래·점검 패널 옆 폭 제한)을 적용한 뒤 높이를 잰다 */
        try { if (window.__HA_M611__ && window.__HA_M611__.fixTopOverlays) window.__HA_M611__.fixTopOverlays(); } catch (e1) {}
        try { if (window.__HA_M42__ && window.__HA_M42__.layout) window.__HA_M42__.layout(); } catch (e2) {}
        /* 좁은 화면(예: 점검 패널 옆 76px 띠)에서 2줄 스택이 넘게 높아지면 오래된 줄을 덜어내 최대 2줄·가림 최소 유지 */
        try {
          var guard = 0;
          while (m612Toast.lines.length > 1 && el.getBoundingClientRect().height > 56 && guard < 4) {
            var dropped = m612Toast.lines.shift();
            M612.stats.toastDroppedOldest++; M612.stats.lastToastDropped = dropped ? dropped.text : null;
            guard++;
            html = m612ToastHtml();
            if (el.innerHTML !== html) el.innerHTML = html;
          }
          if (guard > 0) {
            try { if (window.__HA_M42__ && window.__HA_M42__.layout) window.__HA_M42__.layout(); } catch (e3) {}
          }
        } catch (eNap) {}
        m612Toast.lastHtml = html;
        try {
          var ln = el.querySelectorAll('.m612-toast-line').length;
          M612.stats.toastLines = ln;
          if (ln > M612.stats.toastMaxLines) M612.stats.toastMaxLines = ln;
        } catch (e0) {}
      } catch (e) {}
    }
    function m612ToastSchedule() {
      try { if (m612Toast.timer) { clearTimeout(m612Toast.timer); m612Toast.timer = null; } } catch (e) {}
      if (!m612Toast.lines.length) return;
      var now = m612NowMs(), next = Infinity;
      for (var i = 0; i < m612Toast.lines.length; i++) { var t = m612Toast.lines[i].at + M612_TOAST_MS - now; if (t < next) next = t; }
      if (next < 0) next = 0;
      try { m612Toast.timer = setTimeout(function () { m612Toast.timer = null; m612ToastTick(); }, Math.min(2100, Math.max(30, Math.ceil(next) + 12))); } catch (e) {}
    }
    function m612ToastTick() {
      var now = m612NowMs(), before = m612Toast.lines.length;
      for (var i = m612Toast.lines.length - 1; i >= 0; i--) if ((now - m612Toast.lines[i].at) > M612_TOAST_MS) m612Toast.lines.splice(i, 1);
      if (m612Toast.lines.length !== before) m612ToastRender();
      if (m612Toast.lines.length) m612ToastSchedule();
    }
    var __m612PrevShowToast = showToast;
    showToast = function (msg) {
      try {
        var el = m612ToastEl();
        var now = m612NowMs();
        for (var i = m612Toast.lines.length - 1; i >= 0; i--) if ((now - m612Toast.lines[i].at) > M612_TOAST_MS) m612Toast.lines.splice(i, 1);
        if (el) {
          var shown = !!(el.classList && el.classList.contains('show'));
          var hasUndo = (el.classList && el.classList.contains('m44-has-undo')) || (el.getAttribute && el.getAttribute('data-m44-undo') === '1');
          var foreign = shown && m612Toast.lastHtml && el.innerHTML !== m612Toast.lastHtml;
          /* 토스트가 숨겨져 있거나 다른 주인(되돌리기·층 토스트 등)이 쓴 내용이면 새 스택으로 시작 */
          if (!shown || hasUndo || foreign) { m612Toast.lines.length = 0; m612Toast.lastHtml = ''; }
        }
        var text = String(msg == null ? '' : msg).replace(/\s+/g, ' ').trim();
        if (text) {
          var idx = -1;
          for (var k = 0; k < m612Toast.lines.length; k++) if (m612Toast.lines[k].text === text) { idx = k; break; }
          if (idx !== -1) {
            m612Toast.lines[idx].at = now;
            if (idx !== m612Toast.lines.length - 1) { var it = m612Toast.lines.splice(idx, 1)[0]; m612Toast.lines.push(it); }
            M612.stats.toastMerged++;
          } else {
            m612Toast.lines.push({ text: text, at: now });
            /* 동시 토스트 상한 2줄 — 3번째가 오면 오래된 것 즉시 제거 */
            while (m612Toast.lines.length > M612_TOAST_MAX) {
              var drop = m612Toast.lines.shift();
              M612.stats.toastDroppedOldest++;
              M612.stats.lastToastDropped = drop ? drop.text : null;
            }
            M612.stats.toastMaxLines = Math.max(M612.stats.toastMaxLines, m612Toast.lines.length);
          }
          M612.stats.toastShown++;
        }
        var ret = __m612PrevShowToast.apply(this, arguments);
        try { if (showToast._t) { clearTimeout(showToast._t); showToast._t = null; } } catch (eT) {}
        m612ToastRender();
        m612ToastSchedule();
        return ret;
      } catch (e) { return __m612PrevShowToast.apply(this, arguments); }
    };
    function m612ToastState() {
      var el = m612ToastEl();
      var out = { maxLines: M612_TOAST_MAX, lines: m612Toast.lines.map(function (l) { return { text: l.text, ageMs: Math.round(m612NowMs() - l.at) }; }),
        count: m612Toast.lines.length, domLines: 0, showing: false, height: 0, width: 0, undo: false, stack: false };
      try {
        if (el) {
          out.showing = !!(el.classList && el.classList.contains('show'));
          out.domLines = el.querySelectorAll('.m612-toast-line').length;
          out.text = (el.textContent || '').trim();
          var r = el.getBoundingClientRect(); out.height = Math.round(r.height); out.width = Math.round(r.width);
          out.undo = !!(el.classList && el.classList.contains('m44-has-undo'));
          out.stack = !!(el.classList && el.classList.contains('m612-stack'));
        }
      } catch (e) {}
      out.stats = { shown: M612.stats.toastShown, merged: M612.stats.toastMerged, droppedOldest: M612.stats.toastDroppedOldest, maxLines: M612.stats.toastMaxLines };
      return out;
    }

    /* ---------------- 4) 공개 API (M6.1.2) ---------------- */
    try {
      window.__HA_M612__ = {
        build: 'M6.5.3',
        bump: m612Bump,
        stats: function () { return m612Json(M612.stats) || {}; },
        resetStats: function () {
          M612.stats = { snapshots: 0, restores: 0, ghostLoadCleaned: 0, paidRestored: 0, ghostAdoptCleaned: 0, payments: 0, payGuarded: 0, stockDeducts: 0, stockGuarded: 0,
            tipCreated: 0, tipMerged: 0, tipCapped: 0, tipMaxSimultaneous: 0, tipTotalValue: 0, toastShown: 0, toastMerged: 0, toastDroppedOldest: 0, toastMaxLines: 0, toastLines: 0 };
          M612.lastTip = null; return true;
        },
        lastResume: function () { return M612.lastResume ? m612Json(M612.lastResume) : null; },
        /* 테스트·검증용: 실제 게임 경로와 같은 addFloat / showToast 래퍼를 통과시킨다 */
        addFloat: function (wx, wy, text, color) { try { return addFloat(wx, wy, text, color); } catch (e) { return undefined; } },
        showToast: function (msg) { try { return showToast(msg); } catch (e) { return undefined; } },
        floats: function () { try { return floats.map(function (f) { return { x: f.x, y: f.y, text: f.text, color: f.color, life: Math.round((f.life || 0) * 100) / 100 }; }); } catch (e) { return []; } },
        tipState: m612TipState,
        toastState: m612ToastState,
        forceToastPrune: function () { m612ToastTick(); return true; },
        tipCap: M612_TIP_CAP, tipWindowMs: M612_TIP_WINDOW_MS, toastMaxLines: M612_TOAST_MAX
      };
      try { if (window.__HA_M51__) window.__HA_M51__.build = 'M6.1.3'; } catch (eB) {}
      /* 내부 toast() 훅도 M6.1.2 토스트 스택(최대 2줄)을 통과하도록 재연결 */
      try { if (typeof hookToast !== 'undefined' && typeof showToast === 'function') hookToast = showToast; } catch (eHT) {}
    } catch (eAPI) {}
  })();
