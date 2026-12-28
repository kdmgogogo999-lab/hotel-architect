
  /* ==================================================================
   * M5.8 — 1방 스타터 · 요리사 조리대 안쪽 · 서빙 전담 「콩이」 · GPT UI 수정 3건
   *   ① 타이틀/시작 화면이 열려 있는 동안 시뮬레이션 일시정지 (시작·이어하기로만 재개)
   *   ② 쉬운 모드 복도 확장 원터치 = 단일 트랜잭션 + 5초 ↩ 되돌리기 (잔액 오차 0)
   *   ③ 손님 HUD 입실/운영객실 + 대기 구분 표기 (3/2 초과 입실 오해 제거)
   *   ④ 새 호텔 1방 스타터 (신규 UUID 전용 · 기존 저장 슬롯 무변경) — build_m3.py newGoshiwonGame
   *   ⑤ 요리사(chef) 직군 + 빵 굽는 요리사 그대로, 서빙 전담 직원 「콩이」(server) 캐릭터 신설(Canvas 2D)
   *   ⑥ 서버/요리사 없음 안내 배지 + 1탭 고용 버튼
   * ================================================================== */
  (function () {
    'use strict';
    if (typeof window === 'undefined' || typeof document === 'undefined') return;
    if (typeof G === 'undefined' && typeof window.__HA === 'undefined') return;

    function m58Esc(v) { return (typeof esc === 'function') ? esc(v) : String(v === null || v === undefined ? '' : v); }
    function m58Num(n) { return Math.round(n).toLocaleString(); }
    function m58Now() { try { return (typeof performance !== 'undefined' && performance.now) ? performance.now() : Date.now(); } catch (e) { return Date.now(); } }

    /* ---------------- 0) 새 직군: 요리사(chef) + 콩이(server 외형/역할) ---------------- */
    try {
      if (typeof ROLE_INFO === 'object' && ROLE_INFO) {
        if (!ROLE_INFO.chef) ROLE_INFO.chef = { name: '요리사', emoji: '🧑‍🍳', hire: 190, wage: 26, desc: '조리대 안쪽에서 조리·플레이팅 전담 (서빙은 콩이가 해요)' };
        if (ROLE_INFO.server) {
          ROLE_INFO.server.name = '콩이(서빙)';
          ROLE_INFO.server.emoji = '🐰';
          ROLE_INFO.server.desc = '콩이가 주문 접수 · 픽업 · 서빙을 전담해요';
        }
      }
      if (typeof STAFF_ROLES !== 'undefined' && STAFF_ROLES && STAFF_ROLES.indexOf('chef') === -1) STAFF_ROLES.push('chef');
      if (typeof STAFF_TRAITS !== 'undefined' && STAFF_TRAITS) {
        if (!STAFF_TRAITS.chef) STAFF_TRAITS.chef = ['불 조절 달인', '정갈 플레이팅', '빠른 손'];
        STAFF_TRAITS.server = ['콩콩 걸음', '뜨끈 배달', '미소 서빙'];
      }
      if (typeof UNIFORM_INFO !== 'undefined' && UNIFORM_INFO) {
        UNIFORM_INFO.chef = '흰 조리복 · 조리모 · 주방 안쪽 상주';
        UNIFORM_INFO.server = '크림 토끼 콩이 · 민트 앞치마 · 피치 목수건 · 은색 트레이';
      }
      if (typeof M33_STAFF_SHORT !== 'undefined' && M33_STAFF_SHORT) {
        M33_STAFF_SHORT.chef = '요리사';
        M33_STAFF_SHORT.server = '콩이';
      }
    } catch (eRole) {}

    /* ---------------- 1) 타이틀/시작 화면 일시정지 ---------------- */
    function m58IntroOpen() {
      try {
        if (window.__HA_M34__ && typeof window.__HA_M34__.isIntroOpen === 'function' && window.__HA_M34__.isIntroOpen()) return true;
      } catch (e0) {}
      try {
        var el = document.getElementById('m34Intro');
        if (el && !el.hidden && el.classList && el.classList.contains('show')) return true;
        if (el && !el.hidden) {
          var cs = getComputedStyle(el);
          if (cs && cs.display !== 'none' && cs.visibility !== 'hidden') return true;
        }
      } catch (e1) {}
      return false;
    }
    var m58Stat = { pausedFrames: 0, resumeCount: 0, wasPaused: false, lastPausedAt: 0, lastResumedAt: 0, undoWrapCalls: 0, hireClicks: 0 };
    function m58SimPaused() {
      if (typeof G === 'undefined' || !G) return false;
      var p = false;
      try { p = m58IntroOpen(); } catch (e) { p = false; }
      if (p) { m58Stat.pausedFrames++; m58Stat.lastPausedAt = m58Now(); }
      else if (m58Stat.wasPaused) {
        m58Stat.resumeCount++; m58Stat.lastResumedAt = m58Now();
        if (m58Stat.pendingNote) {
          var pn = m58Stat.pendingNote; m58Stat.pendingNote = '';
          try { setTimeout(function () { try { showToast(pn); } catch (eN) {} }, 700); } catch (eN0) {}
        }
      }
      m58Stat.wasPaused = p;
      return p;
    }

    /* ---------------- 2) 손님 HUD: 입실/운영객실 + 대기 구분 ---------------- */
    function m58HudInfo() {
      var op = 0, inRoom = 0, wait = 0, leaving = 0;
      try {
        var i;
        for (i = 0; i < G.zones.length; i++) { var z = G.zones[i]; if (z && z.type === 'room' && z.status === 'valid') op++; }
        for (i = 0; i < G.guests.length; i++) {
          var g = G.guests[i]; if (!g) continue;
          var st = g.state;
          if (st === 'toRoom' || st === 'inRoom') inRoom++;
          else if (st === 'toExit' || st === 'resume') leaving++;
          else wait++;
        }
      } catch (e) {}
      /* M5.8 — 384px 상단바 예산에 맞춘 컴팩트 표기: 입실/운영객실 + ⏳대기 (전체 문구는 title·data-m58) */
      var text = '🧳 ' + inRoom + '/' + op + (wait > 0 ? ' ⏳' + wait : '');
      return { op: op, inRoom: inRoom, wait: wait, leaving: leaving, text: text };
    }
    function m58ApplyHud() {
      try {
        var el = document.getElementById('guestPill');
        if (!el) return;
        var h = m58HudInfo();
        if (el.textContent !== h.text) el.textContent = h.text;
        var tip = '입실 ' + h.inRoom + ' / 운영 객실 ' + h.op + (h.wait ? (' · 대기 ' + h.wait + '명') : '');
        if (el.title !== tip) el.title = tip;
        if (el.setAttribute) el.setAttribute('data-m58', h.inRoom + '/' + h.op + '/' + h.wait);
        el.classList.add('pill', 'guest');
      } catch (e) {}
    }

    /* ---------------- 3) 서버/요리사 없음 안내 + 1탭 고용 ---------------- */
    function m58ValidRestaurantCount() {
      var n = 0;
      try { for (var i = 0; i < G.zones.length; i++) if (G.zones[i] && G.zones[i].type === 'restaurant' && G.zones[i].status === 'valid') n++; } catch (e) {}
      return n;
    }
    function m58StaffCount(role) {
      var n = 0;
      try { for (var i = 0; i < G.staff.length; i++) if (G.staff[i] && G.staff[i].role === role) n++; } catch (e) {}
      return n;
    }
    function m58HireStaff(role) {
      try {
        if (!G || !ROLE_INFO[role]) return null;
        var cost = hireCost(role);
        if (G.cash < cost) { showToast('코인이 부족해요 (' + (role === 'server' ? '콩이' : '요리사') + ' ' + cost.toLocaleString() + '원)'); return null; }
        var s = hireStaff(role);
        if (s && role === 'server') {
          try { s.nick = '콩이'; s.name = '콩이'; } catch (e0) {}
        }
        if (s) {
          try { showToast((role === 'server' ? '🐰 콩이' : '🧑‍🍳 요리사 ' + s.name) + ' 합류! ' + cost.toLocaleString() + '원'); } catch (e1) {}
          try { saveState(true); } catch (e2) {}
          try { AudioFX.play('fanfare'); } catch (e3) {}
          try { updateHud(); } catch (e4) {}
        }
        return s;
      } catch (e) { return null; }
    }
    function m58AppendAlerts() {
      try {
        var strip = document.getElementById('alertStrip');
        if (!strip || !G) return;
        if (!m58ValidRestaurantCount()) return;
        var html = '';
        if (m58StaffCount('server') < 1) {
          var costS = 0; try { costS = hireCost('server'); } catch (e0) {}
          html += '<div class="alert-badge warn m58-hire" data-m58hire="server" role="button" tabindex="0" title="콩이가 없어 주문이 잠시 기다려요 · 탭하면 1초 고용">🐰 콩이 부르기' + (costS ? ' · ' + costS.toLocaleString() + '원' : '') + '</div>';
        }
        if (m58StaffCount('chef') < 1) {
          var costC = 0; try { costC = hireCost('chef'); } catch (e1) {}
          html += '<div class="alert-badge warn m58-hire" data-m58hire="chef" role="button" tabindex="0" title="요리사가 없어 주문이 잠시 기다려요 · 탭하면 1초 고용">🧑‍🍳 요리사 고용' + (costC ? ' · ' + costC.toLocaleString() + '원' : '') + '</div>';
        }
        if (html) strip.insertAdjacentHTML('beforeend', html);
      } catch (e) {}
    }

    /* ---------------- 4) 쉬운 모드 복도 확장/방 붙이기 → 단일 txn + 5초 되돌리기 ---------------- */
    try {
      if (typeof m40EasyExpandCorridor === 'function') {
        var __m58PrevExpandCorridor = m40EasyExpandCorridor;
        m40EasyExpandCorridor = function () {
          m58Stat.undoWrapCalls++;
          var out = null;
          try {
            if (window.__HA_M44__ && typeof window.__HA_M44__.batch === 'function') {
              window.__HA_M44__.batch({ kind: 'corridorExt' }, function () { out = __m58PrevExpandCorridor(); });
            } else { out = __m58PrevExpandCorridor(); }
          } catch (e0) {
            try { if (!out) out = __m58PrevExpandCorridor(); } catch (e1) {}
          }
          return out;
        };
      }
      if (typeof m40EasyAddRoom === 'function') {
        var __m58PrevAddRoom = m40EasyAddRoom;
        m40EasyAddRoom = function () {
          var out = null;
          try {
            if (window.__HA_M44__ && typeof window.__HA_M44__.batch === 'function') {
              window.__HA_M44__.batch({ kind: 'easyRoom' }, function () { out = __m58PrevAddRoom(); });
            } else { out = __m58PrevAddRoom(); }
          } catch (e2) {
            try { if (!out) out = __m58PrevAddRoom(); } catch (e3) {}
          }
          return out;
        };
      }
    } catch (eUndo58) {}

    /* ---------------- 5) hook: updateHud ---------------- */
    try {
      if (typeof updateHud === 'function') {
        var __m58PrevHud = updateHud;
        updateHud = function () {
          var r = __m58PrevHud.apply(this, arguments);
          try { m58ApplyHud(); } catch (e0) {}
          try { m58AppendAlerts(); } catch (e1) {}
          return r;
        };
      }
    } catch (eHud58) {}

    /* ---------------- 6) 1탭 고용 클릭 처리 ---------------- */
    try {
      document.addEventListener('click', function (e) {
        var tg = e && e.target;
        if (!tg || !tg.closest) return;
        try {
          var b = tg.closest('[data-m58hire]');
          if (b) {
            e.preventDefault(); e.stopPropagation();
            var role = b.getAttribute('data-m58hire') || b.dataset.m58hire || '';
            m58Stat.hireClicks++;
            m58HireStaff(role);
            return;
          }
        } catch (e1) {}
      }, true);
    } catch (eClick58) {}

    /* ================================================================
     * 7) 콩이(서빙 토끼) Canvas 2D 드로잉 — 사전 렌더 아틀라스에 없는 신규 캐릭터
     *    크림색 토끼 · 긴 귀(한쪽 끝 살짝 접힘) · 피치 귀 안쪽/볼터치 ·
     *    파스텔 민트 앞치마 + 피치 목수건 + 허리 리본 · 한 손 높이 든 은색 트레이 + 돔 뚜껑
     * ================================================================ */
    var m58Kong = { drawn: 0, last: null };
    var m58KongFx = {};   /* staffId -> { serveAt, pickupAt } */
    function m58KongEvent(staffId, kind) {
      try {
        var f = m58KongFx[staffId] || (m58KongFx[staffId] = {});
        f[kind + 'At'] = Date.now();
      } catch (e) {}
    }
    function m58KongFxOf(staffId) {
      var now = Date.now();
      var f = m58KongFx[staffId] || {};
      var serveAge = f.serveAt ? (now - f.serveAt) : 9999;
      var pickAge = f.pickupAt ? (now - f.pickupAt) : 9999;
      return {
        domeOpen: serveAge < 900 ? Math.max(0, 1 - serveAge / 900) : 0,
        steam: Math.max(pickAge < 1600 ? 1 - pickAge / 1600 : 0, serveAge < 900 ? 1 - serveAge / 900 : 0)
      };
    }
    function m58Rr(ctx, x, y, w, h, r) {
      var rr = Math.min(r, w / 2, h / 2);
      ctx.beginPath();
      if (ctx.roundRect) ctx.roundRect(x, y, w, h, rr);
      else {
        ctx.moveTo(x + rr, y); ctx.lineTo(x + w - rr, y); ctx.quadraticCurveTo(x + w, y, x + w, y + rr);
        ctx.lineTo(x + w, y + h - rr); ctx.quadraticCurveTo(x + w, y + h, x + w - rr, y + h);
        ctx.lineTo(x + rr, y + h); ctx.quadraticCurveTo(x, y + h, x, y + h - rr);
        ctx.lineTo(x, y + rr); ctx.quadraticCurveTo(x, y, x + rr, y); ctx.closePath();
      }
    }
    function m58DrawKong(a) {
      try {
        var ctx = a.ctx, ppu = a.ppu || (a.cam && a.cam.ppu) || 48;
        var sx = a.sx, sy = a.sy, t = a.t || 0;
        var o = a.o || {};
        var s = null;
        try { s = (typeof staffById === 'function') ? staffById(o.id) : null; } catch (eS) { s = null; }
        var dir = o.dir | 0;
        var back = (dir === 3 || dir === 4 || dir === 5);
        var mirror = (dir >= 5 && dir <= 7) ? -1 : 1;
        var fx = m58KongFxOf(o.id);
        var carrying = !!(s && s.m58carry);
        var working = !!(s && s.state === 'working');
        var u = ppu;
        var stepBob = o.moving ? Math.abs(Math.sin(t * 12 + (o.phase || 0))) * 0.035 * u : Math.abs(Math.sin(t * 2.2 + (o.phase || 0))) * 0.008 * u;
        var gy = sy - stepBob;

        ctx.save();
        ctx.translate(sx, gy);
        ctx.scale(mirror, 1);
        var lineCol = 'rgba(150,112,74,0.55)';

        /* --- 꼬리(뒤/옆) : 복슬 복슬 --- */
        if (back || dir === 5 || dir === 6) {
          ctx.fillStyle = '#fffaf0'; ctx.strokeStyle = lineCol; ctx.lineWidth = Math.max(1, u * 0.014);
          ctx.beginPath(); ctx.arc(-0.16 * u, -0.24 * u, 0.085 * u, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
        }

        /* --- 발 (작은 앞발 두 개) --- */
        ctx.fillStyle = '#f0d9b8'; ctx.strokeStyle = lineCol; ctx.lineWidth = Math.max(1, u * 0.012);
        ctx.beginPath(); ctx.ellipse(-0.095 * u, -0.028 * u, 0.075 * u, 0.042 * u, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
        ctx.beginPath(); ctx.ellipse(0.095 * u, -0.028 * u, 0.075 * u, 0.042 * u, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();

        /* --- 몸통 (크림) --- */
        var bg = ctx.createLinearGradient(-0.2 * u, -0.5 * u, 0.2 * u, -0.05 * u);
        bg.addColorStop(0, '#fffaf0'); bg.addColorStop(0.6, '#fdf1dd'); bg.addColorStop(1, '#f3ddbd');
        ctx.fillStyle = bg; ctx.strokeStyle = lineCol; ctx.lineWidth = Math.max(1, u * 0.016);
        ctx.beginPath(); ctx.ellipse(0, -0.26 * u, 0.195 * u, 0.235 * u, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();

        if (!back) {
          /* --- 민트 앞치마 --- */
          var ag = ctx.createLinearGradient(0, -0.42 * u, 0, -0.08 * u);
          ag.addColorStop(0, '#c7f2e4'); ag.addColorStop(1, '#93dcc6');
          ctx.fillStyle = ag; ctx.strokeStyle = 'rgba(74,150,130,0.55)'; ctx.lineWidth = Math.max(1, u * 0.013);
          ctx.beginPath();
          ctx.moveTo(-0.115 * u, -0.40 * u); ctx.lineTo(0.115 * u, -0.40 * u);
          ctx.quadraticCurveTo(0.155 * u, -0.24 * u, 0.135 * u, -0.095 * u);
          ctx.quadraticCurveTo(0, -0.065 * u, -0.135 * u, -0.095 * u);
          ctx.quadraticCurveTo(-0.155 * u, -0.24 * u, -0.115 * u, -0.40 * u);
          ctx.closePath(); ctx.fill(); ctx.stroke();
          /* 앞치마 주머니 + 흰 레이스 단 */
          ctx.strokeStyle = 'rgba(255,255,255,0.85)'; ctx.lineWidth = Math.max(1, u * 0.013);
          ctx.beginPath(); ctx.moveTo(-0.12 * u, -0.39 * u); ctx.quadraticCurveTo(0, -0.355 * u, 0.12 * u, -0.39 * u); ctx.stroke();
          ctx.fillStyle = 'rgba(255,255,255,0.5)'; ctx.strokeStyle = 'rgba(74,150,130,0.5)'; ctx.lineWidth = Math.max(1, u * 0.010);
          m58Rr(ctx, -0.062 * u, -0.235 * u, 0.124 * u, 0.078 * u, 0.03 * u); ctx.fill(); ctx.stroke();
          /* 앞치마 끈 (어깨) */
          ctx.strokeStyle = '#8fd6c0'; ctx.lineWidth = Math.max(1.4, u * 0.022); ctx.lineCap = 'round';
          ctx.beginPath(); ctx.moveTo(-0.085 * u, -0.405 * u); ctx.lineTo(-0.075 * u, -0.47 * u); ctx.stroke();
          ctx.beginPath(); ctx.moveTo(0.085 * u, -0.405 * u); ctx.lineTo(0.075 * u, -0.47 * u); ctx.stroke();
          /* --- 피치 목수건 --- */
          var tg = ctx.createLinearGradient(-0.12 * u, -0.50 * u, 0.12 * u, -0.42 * u);
          tg.addColorStop(0, '#ffd4b8'); tg.addColorStop(1, '#ffb490');
          ctx.fillStyle = tg; ctx.strokeStyle = 'rgba(190,120,84,0.5)'; ctx.lineWidth = Math.max(1, u * 0.012);
          m58Rr(ctx, -0.115 * u, -0.50 * u, 0.23 * u, 0.065 * u, 0.03 * u); ctx.fill(); ctx.stroke();
          ctx.fillStyle = 'rgba(255,255,255,0.45)'; m58Rr(ctx, -0.09 * u, -0.488 * u, 0.18 * u, 0.016 * u, 0.008 * u); ctx.fill();
          /* --- 허리 리본 (앞 옆 작은 매듭) --- */
          ctx.fillStyle = '#ffe0c2'; ctx.strokeStyle = 'rgba(190,120,84,0.55)'; ctx.lineWidth = Math.max(1, u * 0.011);
          ctx.beginPath(); ctx.ellipse(-0.15 * u, -0.235 * u, 0.04 * u, 0.026 * u, -0.5, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
          ctx.beginPath(); ctx.ellipse(-0.172 * u, -0.205 * u, 0.04 * u, 0.024 * u, 0.5, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
        } else {
          /* --- 뒤모습: 앞치마 허리끈 + 리본 활 --- */
          ctx.strokeStyle = '#8fd6c0'; ctx.lineWidth = Math.max(1.4, u * 0.022); ctx.lineCap = 'round';
          ctx.beginPath(); ctx.moveTo(-0.19 * u, -0.28 * u); ctx.quadraticCurveTo(0, -0.25 * u, 0.19 * u, -0.28 * u); ctx.stroke();
          ctx.fillStyle = '#a8e6d2'; ctx.strokeStyle = 'rgba(74,150,130,0.55)'; ctx.lineWidth = Math.max(1, u * 0.011);
          ctx.beginPath(); ctx.ellipse(-0.05 * u, -0.245 * u, 0.05 * u, 0.032 * u, -0.35, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
          ctx.beginPath(); ctx.ellipse(0.05 * u, -0.245 * u, 0.05 * u, 0.032 * u, 0.35, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
          ctx.beginPath(); ctx.arc(0, -0.245 * u, 0.022 * u, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
        }

        /* --- 한 손 높이 든 트레이 + 돔 뚜껑 (왼손/오른손: 화면 오른쪽) --- */
        function drawTray(raise) {
          var tx = 0.29 * u, ty = -0.52 * u - raise * u;
          /* 팔 */
          ctx.strokeStyle = '#f3ddbd'; ctx.lineWidth = Math.max(2, u * 0.070); ctx.lineCap = 'round';
          ctx.beginPath(); ctx.moveTo(0.15 * u, -0.37 * u); ctx.quadraticCurveTo(0.27 * u, -0.40 * u, tx - 0.02 * u, ty + 0.03 * u); ctx.stroke();
          ctx.strokeStyle = lineCol; ctx.lineWidth = Math.max(1, u * 0.012);
          ctx.beginPath(); ctx.moveTo(0.17 * u, -0.33 * u); ctx.quadraticCurveTo(0.26 * u, -0.36 * u, tx - 0.01 * u, ty + 0.075 * u); ctx.stroke();
          /* 트레이(은색 접시) */
          var tg2 = ctx.createLinearGradient(tx - 0.16 * u, ty, tx + 0.16 * u, ty);
          tg2.addColorStop(0, '#f7fafc'); tg2.addColorStop(0.5, '#dfe7ee'); tg2.addColorStop(1, '#b6c2cf');
          ctx.fillStyle = tg2; ctx.strokeStyle = '#8d9aa8'; ctx.lineWidth = Math.max(1, u * 0.014);
          ctx.beginPath(); ctx.ellipse(tx, ty, 0.165 * u, 0.062 * u, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
          ctx.strokeStyle = 'rgba(255,255,255,0.85)'; ctx.lineWidth = Math.max(1, u * 0.011);
          ctx.beginPath(); ctx.ellipse(tx, ty - 0.010 * u, 0.115 * u, 0.036 * u, 0, Math.PI * 1.05, Math.PI * 1.95); ctx.stroke();
          /* 돔 뚜껑 (서빙 순간 열림: 위로 들림 + 살짝 기울임) */
          var open = fx.domeOpen;
          var domeLift = open * 0.20 * u;
          if (open < 0.98) {
            ctx.save();
            ctx.globalAlpha = Math.max(0, 1 - open * 0.85);
            ctx.translate(tx, ty - 0.012 * u - domeLift);
            ctx.rotate(-open * 0.55);
            var dg = ctx.createLinearGradient(-0.14 * u, -0.12 * u, 0.14 * u, 0.02 * u);
            dg.addColorStop(0, '#ffffff'); dg.addColorStop(0.45, '#e6edf4'); dg.addColorStop(1, '#aebbc9');
            ctx.fillStyle = dg; ctx.strokeStyle = '#8794a3'; ctx.lineWidth = Math.max(1, u * 0.014);
            ctx.beginPath(); ctx.ellipse(0, 0, 0.135 * u, 0.032 * u, 0, Math.PI, Math.PI * 2); ctx.closePath(); ctx.fill(); ctx.stroke();
            ctx.beginPath(); ctx.ellipse(0, 0, 0.135 * u, 0.030 * u, 0, 0, Math.PI); ctx.fillStyle = 'rgba(190,202,214,0.9)'; ctx.fill();
            /* 손잡이 knob */
            ctx.fillStyle = '#f7fafc'; ctx.strokeStyle = '#8794a3';
            ctx.beginPath(); ctx.arc(0, -0.142 * u, 0.026 * u, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
            /* 하이라이트 */
            ctx.strokeStyle = 'rgba(255,255,255,0.9)'; ctx.lineWidth = Math.max(1, u * 0.016);
            ctx.beginPath(); ctx.ellipse(0, -0.008 * u, 0.09 * u, 0.075 * u, 0, Math.PI * 1.12, Math.PI * 1.62); ctx.stroke();
            ctx.restore();
          }
          /* 김 몽글 (픽업 직후 · 서빙 순간) */
          var steam = Math.max(fx.steam, carrying ? 0.42 : 0);
          if (steam > 0.02) {
            for (var k = 0; k < 3; k++) {
              var ph = (t * 0.85 + k * 0.33) % 1;
              var px = tx + Math.sin((t + k) * 2.4) * 0.05 * u + (k - 1) * 0.05 * u;
              var py = ty - (0.10 + ph * 0.34) * u;
              ctx.globalAlpha = Math.max(0, (1 - ph)) * 0.75 * Math.min(1, steam * 1.3);
              ctx.fillStyle = '#ffffff';
              ctx.beginPath(); ctx.arc(px, py, (0.035 + 0.045 * ph) * u, 0, Math.PI * 2); ctx.fill();
            }
            ctx.globalAlpha = 1;
          }
        }
        if (back) drawTray(-0.06); else drawTray(0);

        /* --- 머리 --- */
        var hx = 0, hy = -0.655 * u, hr = 0.225 * u;
        var hg = ctx.createRadialGradient(hx - 0.08 * u, hy - 0.10 * u, 0.03 * u, hx, hy, hr * 1.15);
        hg.addColorStop(0, '#fffdf8'); hg.addColorStop(0.7, '#fdf3e2'); hg.addColorStop(1, '#f2dfc2');
        ctx.fillStyle = hg; ctx.strokeStyle = lineCol; ctx.lineWidth = Math.max(1, u * 0.016);
        ctx.beginPath(); ctx.ellipse(hx, hy, hr, hr * 0.98, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();

        /* --- 긴 귀 (한쪽 귀 끝 살짝 접힘) --- */
        function drawEar(bx, by, ang, len, fold) {
          ctx.save();
          ctx.translate(bx, by); ctx.rotate(ang);
          var ew = 0.085 * u;
          var eg = ctx.createLinearGradient(-ew, 0, ew, 0);
          eg.addColorStop(0, '#fdf3e2'); eg.addColorStop(0.5, '#fffaf0'); eg.addColorStop(1, '#f4dfc0');
          ctx.fillStyle = eg; ctx.strokeStyle = lineCol; ctx.lineWidth = Math.max(1, u * 0.015);
          ctx.beginPath();
          ctx.moveTo(-ew * 0.72, 0);
          ctx.quadraticCurveTo(-ew * 1.05, -len * 0.55, -ew * 0.30, -len);
          ctx.lineTo(ew * 0.30, -len);
          ctx.quadraticCurveTo(ew * 1.05, -len * 0.55, ew * 0.72, 0);
          ctx.closePath(); ctx.fill(); ctx.stroke();
          if (!back) {
            ctx.fillStyle = '#ffcdbd'; ctx.globalAlpha = 0.92;
            ctx.beginPath();
            ctx.moveTo(-ew * 0.36, -len * 0.10);
            ctx.quadraticCurveTo(-ew * 0.55, -len * 0.55, -ew * 0.14, -len * 0.84);
            ctx.lineTo(ew * 0.14, -len * 0.84);
            ctx.quadraticCurveTo(ew * 0.55, -len * 0.55, ew * 0.36, -len * 0.10);
            ctx.closePath(); ctx.fill(); ctx.globalAlpha = 1;
          }
          if (fold) {
            /* 살짝 접힌 귀 끝 */
            ctx.fillStyle = back ? '#f6e3c6' : '#fff7ea'; ctx.strokeStyle = lineCol; ctx.lineWidth = Math.max(1, u * 0.014);
            ctx.beginPath();
            ctx.moveTo(-ew * 0.30, -len);
            ctx.quadraticCurveTo(ew * 0.55, -len - 0.008 * u, ew * 0.72, -len * 0.72);
            ctx.quadraticCurveTo(ew * 0.16, -len * 0.86, -ew * 0.30, -len);
            ctx.closePath(); ctx.fill(); ctx.stroke();
          }
          ctx.restore();
        }
        drawEar(-0.10 * u, hy - hr * 0.82, -0.14, 0.36 * u, false);
        drawEar(0.115 * u, hy - hr * 0.80, 0.20, 0.35 * u, true);

        if (!back) {
          /* --- 얼굴 --- */
          var lookX = mirror < 0 ? -0.012 * u : 0.012 * u;
          /* 볼터치 */
          ctx.fillStyle = 'rgba(255,170,150,0.62)';
          ctx.beginPath(); ctx.ellipse(-0.155 * u + lookX, hy + 0.055 * u, 0.052 * u, 0.034 * u, 0, 0, Math.PI * 2); ctx.fill();
          ctx.beginPath(); ctx.ellipse(0.155 * u + lookX, hy + 0.055 * u, 0.052 * u, 0.034 * u, 0, 0, Math.PI * 2); ctx.fill();
          /* 눈 (반짝) */
          var blink = (Math.sin(t * 1.3 + (o.phase || 0)) > 0.985) ? 0.25 : 1;
          ctx.fillStyle = '#3a2a22';
          ctx.beginPath(); ctx.ellipse(-0.085 * u + lookX, hy + 0.005 * u, 0.032 * u, 0.040 * u * blink, 0, 0, Math.PI * 2); ctx.fill();
          ctx.beginPath(); ctx.ellipse(0.085 * u + lookX, hy + 0.005 * u, 0.032 * u, 0.040 * u * blink, 0, 0, Math.PI * 2); ctx.fill();
          if (blink > 0.5) {
            ctx.fillStyle = 'rgba(255,255,255,0.95)';
            ctx.beginPath(); ctx.arc(-0.095 * u + lookX, hy - 0.008 * u, 0.011 * u, 0, Math.PI * 2); ctx.fill();
            ctx.beginPath(); ctx.arc(0.075 * u + lookX, hy - 0.008 * u, 0.011 * u, 0, Math.PI * 2); ctx.fill();
          }
          /* 코 + 입 */
          ctx.fillStyle = '#e88b8b';
          ctx.beginPath(); ctx.ellipse(0 + lookX, hy + 0.05 * u, 0.016 * u, 0.012 * u, 0, 0, Math.PI * 2); ctx.fill();
          ctx.strokeStyle = '#b97a6a'; ctx.lineWidth = Math.max(1, u * 0.012); ctx.lineCap = 'round';
          var smile = working ? 1.3 : 1;
          ctx.beginPath();
          ctx.moveTo(-0.032 * u + lookX, hy + 0.075 * u);
          ctx.quadraticCurveTo(lookX, hy + (0.075 + 0.035 * smile) * u, 0.032 * u + lookX, hy + 0.075 * u);
          ctx.stroke();
          /* 서빙 순간: 눈 반짝 ✨ */
          if (fx.domeOpen > 0.15) {
            ctx.fillStyle = 'rgba(255,244,170,' + (0.9 * fx.domeOpen).toFixed(3) + ')';
            ctx.font = Math.round(0.17 * u) + 'px sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
            ctx.fillText('✨', 0.20 * u, hy - 0.16 * u);
          }
        } else {
          /* 뒤통수: 솜털 두 가닥 */
          ctx.strokeStyle = 'rgba(214,182,146,0.8)'; ctx.lineWidth = Math.max(1, u * 0.015); ctx.lineCap = 'round';
          ctx.beginPath(); ctx.moveTo(-0.03 * u, hy - 0.01 * u); ctx.quadraticCurveTo(-0.05 * u, hy + 0.05 * u, -0.02 * u, hy + 0.09 * u); ctx.stroke();
          ctx.beginPath(); ctx.moveTo(0.04 * u, hy); ctx.quadraticCurveTo(0.07 * u, hy + 0.05 * u, 0.03 * u, hy + 0.10 * u); ctx.stroke();
        }

        ctx.restore();
        m58Kong.drawn++;
        m58Kong.last = { id: o.id || null, dir: dir, back: back, mirror: mirror, carrying: carrying, domeOpen: Math.round(fx.domeOpen * 100) / 100, x: Math.round(sx), y: Math.round(gy), ppu: Math.round(ppu * 10) / 10 };
      } catch (e) { try { m58Kong.err = String(e && e.stack || e); } catch (e2) {} }
    }
    try {
      window.__HA_M58_DRAW__ = window.__HA_M58_DRAW__ || {};
      window.__HA_M58_DRAW__.staff = m58DrawKong;
    } catch (eDraw) {}

    /* ---------------- 7-b) 구형 저장 호환: 기존 요리사(server) → chef 승계 + 레스토랑 호텔에 콩이 1명 합류 ----------------
     *  · M5.8 이전 저장(슬롯 state.m58mig 없음)에만 1회 적용 · 새 호텔(newGoshiwonGame/newEmptyGame)은 m58mig=1 로 생성
     *  · 저장값 규칙: 기존 직원의 role 문자열만 chef 로 승계(이름·스탯·경력 유지), 레스토랑이 있는데 server 가 없으면
     *    무상으로 콩이 1명을 새로 합류시킨다. 이후 저장 시 m58mig=1 이 함께 저장돼 재실행되지 않는다. */
    var m58Stat2 = { migrated: 0, note: '' };
    function m58CompatMigrate() {
      try {
        if (!G || !G.staff) return false;
        if (G.m58mig) return false;
        var legacy = 0, hasRest = false, i;
        for (i = 0; i < G.zones.length; i++) if (G.zones[i] && G.zones[i].type === 'restaurant' && G.zones[i].status === 'valid') { hasRest = true; break; }
        for (i = 0; i < G.staff.length; i++) if (G.staff[i] && G.staff[i].role === 'server') legacy++;
        G.m58mig = 1;
        if (!legacy && !hasRest) { try { saveState(true); } catch (eS0) {} return false; }
        var promoted = 0;
        for (i = 0; i < G.staff.length; i++) {
          var sq = G.staff[i];
          if (!sq || sq.role !== 'server') continue;
          sq.role = 'chef';
          promoted++;
          try { if (typeof m34EnsureStaff === 'function') m34EnsureStaff(sq); } catch (e1) {}
        }
        var gifted = false;
        if (hasRest && m58StaffCount('server') < 1) {
          try {
            var ns = (typeof createStaff === 'function') ? createStaff('server', { skill: 3, silent: true }) : null;
            if (ns) {
              ns.nick = '콩이'; ns.name = '콩이';
              try { var st0 = walkableNear(G.entry.x, G.entry.y, null) || { x: G.entry.x, y: G.entry.y }; ns.x = st0.x; ns.y = st0.y; } catch (e2) {}
              if (G.hireCounts) G.hireCounts['server'] = (G.hireCounts['server'] || 0) + 1;
              gifted = true;
            }
          } catch (e3) {}
        }
        m58Stat2.migrated++;
        m58Stat2.note = '🆕 M5.8 업데이트: 기존 요리사 ' + promoted + '명은 조리 전담(조리대 안쪽)으로' + (gifted ? ', 서빙 담당 「콩이」가 합류했어요!' : ' 바뀌었어요!');
        m58Stat.pendingNote = m58Stat2.note;
        try { saveState(true); } catch (eS1) {}
        return true;
      } catch (eM) { return false; }
    }
    try {
      var __m58NewG = newGoshiwonGame;
      newGoshiwonGame = function () {
        var g = __m58NewG.apply(this, arguments);
        try { if (g) g.m58mig = 1; } catch (e0) {}
        return g;
      };
    } catch (eNG58) {}
    try {
      if (typeof newEmptyGame === 'function') {
        var __m58NewE = newEmptyGame;
        newEmptyGame = function () {
          var g = __m58NewE.apply(this, arguments);
          try { if (g) g.m58mig = 1; } catch (e1) {}
          return g;
        };
      }
    } catch (eNE58) {}
    try {
      if (typeof snapshot === 'function') {
        var __m58Snap = snapshot;
        snapshot = function () {
          var sn = __m58Snap.apply(this, arguments);
          try { if (G && sn) sn.m58mig = G.m58mig ? 1 : 0; } catch (e2) {}
          return sn;
        };
        var __m58RestoreSnap = restoreSnap;
        restoreSnap = function (snap) {
          var ok = __m58RestoreSnap.apply(this, arguments);
          try { if (ok) G.m58mig = (snap && snap.m58mig) ? 1 : 0; } catch (e3) {}
          return ok;
        };
      }
    } catch (eSN58) {}
    try {
      if (window.__HA_M34_H__ && typeof window.__HA_M34_H__.bootAfter === 'function') {
        var __m58BootAfter = window.__HA_M34_H__.bootAfter;
        window.__HA_M34_H__.bootAfter = function () {
          try { m58CompatMigrate(); } catch (e4) {}
          return __m58BootAfter.apply(this, arguments);
        };
      }
    } catch (eBH58) {}

    /* ---------------- 8) 공개 API ---------------- */
    try {
      window.__HA_M58__ = {
        build: 'M5.8',
        simPaused: m58SimPaused,
        introOpen: m58IntroOpen,
        hud: m58HudInfo,
        validRestaurants: m58ValidRestaurantCount,
        hire: m58HireStaff,
        /* 선택 해제(구역 이름표·컨텍스트 바 정리) — 화면 정리·스크린샷용 */
        deselect: function () {
          try {
            selected = null;
            if (typeof inspectorOpen !== 'undefined' && inspectorOpen) { inspectorOpen = false; if (typeof inspectPanel !== 'undefined' && inspectPanel) inspectPanel.classList.remove('show'); }
            if (typeof updateInspector === 'function') updateInspector();
            if (typeof updateHud === 'function') updateHud();
          } catch (e0) {}
          return true;
        },
        migrate: m58CompatMigrate,
        migStat: function () { return Object.assign({}, m58Stat2); },
        kongEvent: m58KongEvent,
        kongStat: function () { return JSON.parse(JSON.stringify(m58Kong)); },
        stats: function () { return Object.assign({}, m58Stat, { kong: m58Kong.drawn, kongErr: m58Kong.err || null }); },
        starterInfo: function () {
          var validRooms = 0, lobby = 0, corridor = 0;
          try {
            for (var i = 0; i < G.zones.length; i++) {
              var z = G.zones[i];
              if (z.type === 'room' && z.status === 'valid') validRooms++;
              if (z.type === 'lobby' && z.status === 'valid') lobby++;
              if (z.type === 'corridor' && z.status === 'valid') corridor++;
            }
          } catch (e) {}
          var roles = {};
          try { for (var j = 0; j < G.staff.length; j++) roles[G.staff[j].role] = (roles[G.staff[j].role] || 0) + 1; } catch (e2) {}
          return { validRooms: validRooms, lobby: lobby, corridor: corridor, staff: G ? G.staff.length : 0, roles: roles, cash: G ? G.cash : 0 };
        }
      };
    } catch (eAPI58) {}
  })();
