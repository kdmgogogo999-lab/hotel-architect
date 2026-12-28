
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

    /* ---------------- 2) 손님 HUD: 실제 예약된 객실 ID 단위 입실/운영객실 + 대기 분리 (M5.9 P0) ----------------
     *  · 입실(inRoom) = 실제 침대 예약(reserved)에 잡힌 손님이 있는 객실 ID의 수 (중복 roomId 는 1개로)
     *  · 대기(waiting) = 식사·시설 이용 중/임시 컷신 손님/퇴장 손님 제외
     *  · 연출용 가상 인물(c53_/m53cut)은 객실 예약과 무관하므로 절대 세지 않는다 */
    function m58HudInfo() {
      var op = 0, inRoom = 0, wait = 0, leaving = 0, eat = 0;
      var roomIds = {}, roomList = [];
      try {
        var i;
        for (i = 0; i < G.zones.length; i++) { var z = G.zones[i]; if (z && z.type === 'room' && z.status === 'valid') op++; }
        for (i = 0; i < G.guests.length; i++) {
          var g = G.guests[i]; if (!g) continue;
          if (g.m53cut || String(g.id).indexOf('c53_') === 0) continue;   /* 임시 컷신 손님 제외 */
          var st = g.state;
          if (st === 'toExit' || st === 'resume') { leaving++; continue; }
          if (st === 'toRoom' || st === 'inRoom') {
            var okRes = false, rid = null;
            if (g.roomUid) {
              var inst = (typeof instByUid === 'function') ? instByUid(g.roomUid) : null;
              if (inst && inst.reserved && inst.reserved.indexOf(g.id) !== -1) { okRes = true; rid = String(inst.uid); }
            }
            if (okRes && !roomIds[rid]) { roomIds[rid] = 1; roomList.push(rid); }
            continue;   /* 예약 확인된 toRoom/inRoom 은 대기로 세지 않음 */
          }
          if (st === 'm51' || st === 'waitServe' || st === 'using' || st === 'toService') { eat++; continue; }   /* 식사·시설 이용 중 제외 */
          wait++;
        }
        inRoom = roomList.length;
        if (inRoom > op) inRoom = op;
      } catch (e) {}
      /* M5.8 — 384px 상단바 예산에 맞춘 컴팩트 표기: 입실/운영객실 + ⏳대기 (전체 문구는 title·data-m58) */
      var text = '🧳 ' + inRoom + '/' + op + (wait > 0 ? ' ⏳' + wait : '');
      return { op: op, inRoom: inRoom, wait: wait, leaving: leaving, eat: eat, roomIds: roomList, text: text };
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
    /* M5.9 — 콩이 리디자인 (뮤즈 #451 수용 기준):
     *  ① 귀 제외 몸통 0.85~0.95배(손님 1.0 기준) · 귀 끝 포함 ≤ 1.1배 — 아기 토끼 비율로 축소
     *  ② 항상 3/4 방향(얼굴·볼터치·민트 앞치마·트레이/돔 뚜껑이 읽힘) — 뒷모습 없음
     *  ③ 외곽선 1단계 + 몸통 아래쪽 그라데이션 음영 + 발밑 그림자 · 민트 앞치마 면적 확대
     *  ④ 귀 사이 막대 제거 (머리·귀·앞치마끈이 머리 위로 튀어나오지 않음) */
    function m58DrawKong(a) {
      try {
        var ctx = a.ctx, ppu = a.ppu || (a.cam && a.cam.ppu) || 48;
        var sx = a.sx, sy = a.sy, t = a.t || 0;
        var o = a.o || {};
        var s = null;
        try { s = (typeof staffById === 'function') ? staffById(o.id) : null; } catch (eS) { s = null; }
        var dir = o.dir | 0;
        var mirror = (dir >= 5 && dir <= 7) ? -1 : 1;      /* 좌우 3/4만 전환 — 뒤통수 없음 */
        var fx = m58KongFxOf(o.id);
        var carrying = !!(s && s.m58carry);
        var working = !!(s && s.state === 'working');
        var u = ppu;                                        /* 1.0u = 손님 키 1.0배 */
        var ph = (o.phase || 0) + (String(o.id || '').length % 7) * 0.9;
        var stepBob = o.moving ? Math.abs(Math.sin(t * 12 + ph)) * 0.028 * u : Math.abs(Math.sin(t * 2.2 + ph)) * 0.006 * u;
        var gy = sy - stepBob;
        var LINE = 'rgba(122,88,58,0.62)';
        var LW = Math.max(1.1, u * 0.013);

        /* 발밑 그림자 (지면 기준) */
        ctx.save();
        ctx.fillStyle = 'rgba(48,34,22,0.20)';
        ctx.beginPath(); ctx.ellipse(sx, sy + 0.015 * u, 0.245 * u, 0.068 * u, 0, 0, Math.PI * 2); ctx.fill();
        ctx.restore();

        ctx.save();
        ctx.translate(sx, gy);
        ctx.scale(mirror, 1);
        ctx.lineJoin = 'round'; ctx.lineCap = 'round';

        /* --- 발 (작은 앞발 두 개) --- */
        var fg = ctx.createLinearGradient(0, -0.07 * u, 0, 0.01 * u);
        fg.addColorStop(0, '#f7e3c4'); fg.addColorStop(1, '#e6cba4');
        ctx.fillStyle = fg; ctx.strokeStyle = LINE; ctx.lineWidth = LW;
        ctx.beginPath(); ctx.ellipse(-0.09 * u, -0.028 * u, 0.068 * u, 0.040 * u, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
        ctx.beginPath(); ctx.ellipse(0.09 * u, -0.028 * u, 0.068 * u, 0.040 * u, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();

        /* --- 꼬리 (3/4 옆 뒤) --- */
        ctx.fillStyle = '#fffaf0'; ctx.strokeStyle = LINE; ctx.lineWidth = LW;
        ctx.beginPath(); ctx.arc(-0.185 * u, -0.20 * u, 0.062 * u, 0, Math.PI * 2); ctx.fill(); ctx.stroke();

        /* --- 몸통 (짧고 둥글게 · 아래쪽 그라데이션 음영) --- */
        var bg = ctx.createLinearGradient(0, -0.58 * u, 0, -0.06 * u);
        bg.addColorStop(0, '#fffaf0'); bg.addColorStop(0.55, '#fbeedd'); bg.addColorStop(1, '#e6cba7');
        ctx.fillStyle = bg; ctx.strokeStyle = LINE; ctx.lineWidth = LW;
        ctx.beginPath(); ctx.ellipse(0, -0.33 * u, 0.200 * u, 0.255 * u, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();

        /* --- 민트 앞치마 (면적 확대: 가슴~배 전체 덮음) --- */
        var ag = ctx.createLinearGradient(0, -0.535 * u, 0, -0.105 * u);
        ag.addColorStop(0, '#c9f4e6'); ag.addColorStop(0.55, '#9fe3cf'); ag.addColorStop(1, '#7bd0b9');
        ctx.fillStyle = ag; ctx.strokeStyle = 'rgba(58,128,110,0.62)'; ctx.lineWidth = LW;
        ctx.beginPath();
        ctx.moveTo(-0.135 * u, -0.535 * u); ctx.lineTo(0.135 * u, -0.535 * u);
        ctx.quadraticCurveTo(0.185 * u, -0.34 * u, 0.160 * u, -0.115 * u);
        ctx.quadraticCurveTo(0, -0.075 * u, -0.160 * u, -0.115 * u);
        ctx.quadraticCurveTo(-0.185 * u, -0.34 * u, -0.135 * u, -0.535 * u);
        ctx.closePath(); ctx.fill(); ctx.stroke();
        /* 앞치마 흰 레이스 단 + 주머니 */
        ctx.strokeStyle = 'rgba(255,255,255,0.9)'; ctx.lineWidth = Math.max(1, u * 0.014);
        ctx.beginPath(); ctx.moveTo(-0.145 * u, -0.52 * u); ctx.quadraticCurveTo(0, -0.488 * u, 0.145 * u, -0.52 * u); ctx.stroke();
        ctx.fillStyle = 'rgba(255,255,255,0.55)'; ctx.strokeStyle = 'rgba(58,128,110,0.55)'; ctx.lineWidth = Math.max(1, u * 0.011);
        m58Rr(ctx, -0.072 * u, -0.315 * u, 0.144 * u, 0.085 * u, 0.032 * u); ctx.fill(); ctx.stroke();
        ctx.strokeStyle = 'rgba(255,255,255,0.85)'; ctx.lineWidth = Math.max(1, u * 0.012);
        ctx.beginPath(); ctx.moveTo(-0.12 * u, -0.34 * u); ctx.lineTo(0.12 * u, -0.34 * u); ctx.stroke();

        /* --- 피치 목수건 (목 둘레, 머리 위로 튀어나오지 않음) --- */
        var tg = ctx.createLinearGradient(-0.12 * u, -0.56 * u, 0.12 * u, -0.47 * u);
        tg.addColorStop(0, '#ffd8bd'); tg.addColorStop(1, '#ffab84');
        ctx.fillStyle = tg; ctx.strokeStyle = 'rgba(186,112,74,0.58)'; ctx.lineWidth = LW;
        m58Rr(ctx, -0.115 * u, -0.565 * u, 0.23 * u, 0.070 * u, 0.034 * u); ctx.fill(); ctx.stroke();
        ctx.fillStyle = 'rgba(255,255,255,0.42)'; m58Rr(ctx, -0.088 * u, -0.55 * u, 0.176 * u, 0.016 * u, 0.008 * u); ctx.fill();
        /* 허리 리본 (앞 옆) */
        ctx.fillStyle = '#ffe2c6'; ctx.strokeStyle = 'rgba(186,112,74,0.6)'; ctx.lineWidth = Math.max(1, u * 0.010);
        ctx.beginPath(); ctx.ellipse(-0.168 * u, -0.30 * u, 0.036 * u, 0.024 * u, -0.5, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
        ctx.beginPath(); ctx.ellipse(-0.19 * u, -0.268 * u, 0.036 * u, 0.022 * u, 0.5, 0, Math.PI * 2); ctx.fill(); ctx.stroke();

        /* --- 트레이 든 팔 (화면 오른쪽 3/4 — 항상 옆으로 실루엣 노출) --- */
        var tx = 0.315 * u, ty = -0.505 * u - Math.sin(t * 2.4 + ph) * 0.007 * u;
        ctx.strokeStyle = '#f2d9b8'; ctx.lineWidth = Math.max(2, u * 0.055);
        ctx.beginPath(); ctx.moveTo(0.145 * u, -0.365 * u); ctx.quadraticCurveTo(0.245 * u, -0.375 * u, tx - 0.03 * u, ty + 0.035 * u); ctx.stroke();
        ctx.strokeStyle = LINE; ctx.lineWidth = LW;
        ctx.beginPath(); ctx.moveTo(0.165 * u, -0.33 * u); ctx.quadraticCurveTo(0.245 * u, -0.34 * u, tx - 0.012 * u, ty + 0.062 * u); ctx.stroke();
        /* 은색 트레이 */
        var tgr = ctx.createLinearGradient(tx - 0.13 * u, ty, tx + 0.13 * u, ty);
        tgr.addColorStop(0, '#f9fbfd'); tgr.addColorStop(0.5, '#dfe7ee'); tgr.addColorStop(1, '#b3c0cd');
        ctx.fillStyle = tgr; ctx.strokeStyle = '#8493a3'; ctx.lineWidth = LW;
        ctx.beginPath(); ctx.ellipse(tx, ty, 0.132 * u, 0.048 * u, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
        /* 돔 뚜껑 (서빙 순간 열림) */
        var open = fx.domeOpen;
        var domeLift = open * 0.16 * u;
        if (open < 0.98) {
          ctx.save(); ctx.globalAlpha = Math.max(0, 1 - open * 0.85);
          ctx.translate(tx, ty - 0.01 * u - domeLift); ctx.rotate(-open * 0.5);
          var dg = ctx.createLinearGradient(-0.11 * u, -0.10 * u, 0.11 * u, 0.01 * u);
          dg.addColorStop(0, '#ffffff'); dg.addColorStop(0.5, '#e5edf4'); dg.addColorStop(1, '#aab7c6');
          ctx.fillStyle = dg; ctx.strokeStyle = '#8493a3'; ctx.lineWidth = LW;
          ctx.beginPath(); ctx.ellipse(0, 0, 0.108 * u, 0.085 * u, 0, Math.PI, Math.PI * 2); ctx.closePath(); ctx.fill(); ctx.stroke();
          ctx.fillStyle = '#f7fafc'; ctx.beginPath(); ctx.arc(0, -0.108 * u, 0.022 * u, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
          ctx.strokeStyle = 'rgba(255,255,255,0.9)'; ctx.lineWidth = Math.max(1, u * 0.013);
          ctx.beginPath(); ctx.ellipse(0, -0.006 * u, 0.072 * u, 0.058 * u, 0, Math.PI * 1.12, Math.PI * 1.62); ctx.stroke();
          ctx.restore();
        }
        /* 김 몽글 */
        var steam = Math.max(fx.steam, carrying ? 0.42 : 0);
        if (steam > 0.02) {
          for (var k = 0; k < 3; k++) {
            var sph = (t * 0.85 + k * 0.33) % 1;
            var px = tx + Math.sin((t + k) * 2.4) * 0.04 * u + (k - 1) * 0.04 * u;
            var py = ty - (0.10 + sph * 0.26) * u;
            ctx.globalAlpha = Math.max(0, (1 - sph)) * 0.72 * Math.min(1, steam * 1.3);
            ctx.fillStyle = '#ffffff';
            ctx.beginPath(); ctx.arc(px, py, (0.024 + 0.03 * sph) * u, 0, Math.PI * 2); ctx.fill();
          }
          ctx.globalAlpha = 1;
        }

        /* --- 머리 (몸통 위에 둥글게) --- */
        var hx = 0.008 * u, hy = -0.70 * u, hrx = 0.205 * u, hry = 0.195 * u;
        var hg = ctx.createRadialGradient(hx - 0.07 * u, hy - 0.09 * u, 0.02 * u, hx, hy, hrx * 1.2);
        hg.addColorStop(0, '#fffdf8'); hg.addColorStop(0.62, '#fdf2e0'); hg.addColorStop(1, '#ecd3b4');
        ctx.fillStyle = hg; ctx.strokeStyle = LINE; ctx.lineWidth = LW;
        ctx.beginPath(); ctx.ellipse(hx, hy, hrx, hry, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();

        /* --- 짧은 아기 토끼 귀 (한쪽 끝 살짝 접힘) — 귀 끝 포함 ≤ 1.1u --- */
        function drawEar(bx, by, ang, len, fold) {
          ctx.save(); ctx.translate(bx, by); ctx.rotate(ang);
          var ew = 0.070 * u;
          var eg = ctx.createLinearGradient(-ew, 0, ew, 0);
          eg.addColorStop(0, '#fbeedb'); eg.addColorStop(0.5, '#fffaf0'); eg.addColorStop(1, '#efd8b8');
          ctx.fillStyle = eg; ctx.strokeStyle = LINE; ctx.lineWidth = LW;
          ctx.beginPath();
          ctx.moveTo(-ew * 0.80, 0);
          ctx.quadraticCurveTo(-ew * 1.15, -len * 0.55, -ew * 0.40, -len);
          ctx.lineTo(ew * 0.40, -len);
          ctx.quadraticCurveTo(ew * 1.15, -len * 0.55, ew * 0.80, 0);
          ctx.closePath(); ctx.fill(); ctx.stroke();
          ctx.fillStyle = '#ffcdbd'; ctx.globalAlpha = 0.9;
          ctx.beginPath();
          ctx.moveTo(-ew * 0.38, -len * 0.12);
          ctx.quadraticCurveTo(-ew * 0.58, -len * 0.55, -ew * 0.16, -len * 0.82);
          ctx.lineTo(ew * 0.16, -len * 0.82);
          ctx.quadraticCurveTo(ew * 0.58, -len * 0.55, ew * 0.38, -len * 0.12);
          ctx.closePath(); ctx.fill(); ctx.globalAlpha = 1;
          if (fold) {
            ctx.fillStyle = '#fff7ea'; ctx.strokeStyle = LINE; ctx.lineWidth = LW;
            ctx.beginPath();
            ctx.moveTo(-ew * 0.40, -len);
            ctx.quadraticCurveTo(ew * 0.50, -len - 0.004 * u, ew * 0.78, -len * 0.72);
            ctx.quadraticCurveTo(ew * 0.18, -len * 0.86, -ew * 0.40, -len);
            ctx.closePath(); ctx.fill(); ctx.stroke();
          }
          ctx.restore();
        }
        drawEar(hx - 0.092 * u, hy - hry * 0.80, -0.16, 0.185 * u, false);
        drawEar(hx + 0.100 * u, hy - hry * 0.79, 0.22, 0.175 * u, true);

        /* --- 얼굴 (3/4 방향: 살짝 옆을 보는 눈·볼터치·코·입) --- */
        var lookX = mirror < 0 ? -0.012 * u : 0.012 * u;
        ctx.fillStyle = 'rgba(255,168,148,0.62)';
        ctx.beginPath(); ctx.ellipse(hx - 0.135 * u + lookX, hy + 0.052 * u, 0.046 * u, 0.030 * u, 0, 0, Math.PI * 2); ctx.fill();
        ctx.beginPath(); ctx.ellipse(hx + 0.138 * u + lookX, hy + 0.052 * u, 0.046 * u, 0.030 * u, 0, 0, Math.PI * 2); ctx.fill();
        var blink = (Math.sin(t * 1.3 + ph) > 0.985) ? 0.25 : 1;
        ctx.fillStyle = '#3a2a22';
        ctx.beginPath(); ctx.ellipse(hx - 0.072 * u + lookX, hy + 0.004 * u, 0.028 * u, 0.036 * u * blink, 0, 0, Math.PI * 2); ctx.fill();
        ctx.beginPath(); ctx.ellipse(hx + 0.082 * u + lookX, hy + 0.004 * u, 0.028 * u, 0.036 * u * blink, 0, 0, Math.PI * 2); ctx.fill();
        if (blink > 0.5) {
          ctx.fillStyle = 'rgba(255,255,255,0.95)';
          ctx.beginPath(); ctx.arc(hx - 0.080 * u + lookX, hy - 0.008 * u, 0.010 * u, 0, Math.PI * 2); ctx.fill();
          ctx.beginPath(); ctx.arc(hx + 0.074 * u + lookX, hy - 0.008 * u, 0.010 * u, 0, Math.PI * 2); ctx.fill();
        }
        ctx.fillStyle = '#e88b8b';
        ctx.beginPath(); ctx.ellipse(hx + 0.008 * u + lookX, hy + 0.046 * u, 0.015 * u, 0.011 * u, 0, 0, Math.PI * 2); ctx.fill();
        ctx.strokeStyle = '#b97a6a'; ctx.lineWidth = Math.max(1, u * 0.011);
        var smile = working ? 1.3 : 1;
        ctx.beginPath();
        ctx.moveTo(hx - 0.028 * u + lookX, hy + 0.070 * u);
        ctx.quadraticCurveTo(hx + 0.008 * u + lookX, hy + (0.070 + 0.032 * smile) * u, hx + 0.044 * u + lookX, hy + 0.070 * u);
        ctx.stroke();
        if (fx.domeOpen > 0.15) {
          ctx.fillStyle = 'rgba(255,244,170,' + (0.9 * fx.domeOpen).toFixed(3) + ')';
          ctx.font = Math.round(0.15 * u) + 'px sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
          ctx.fillText('✨', 0.20 * u, hy - 0.13 * u);
        }

        ctx.restore();
        m58Kong.drawn++;
        /* 마지막 드로잉 치수(px) 기록 — QA: 귀 포함 1.025u ≤ 손님 1.15배, 몸통 0.895u */
        m58Kong.last = { id: o.id || null, dir: dir, view: '3/4', mirror: mirror, carrying: carrying, domeOpen: Math.round(fx.domeOpen * 100) / 100,
          x: Math.round(sx), y: Math.round(gy), ppu: Math.round(ppu * 10) / 10,
          bodyV: 0.895, earsV: 1.045, bodyPx: Math.round(0.895 * ppu * 10) / 10, earsPx: Math.round(1.045 * ppu * 10) / 10, footShadow: true };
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
        build: 'M5.9',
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
