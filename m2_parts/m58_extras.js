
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
    /* M6.0 — Canvas 2D 도형 드로잉(구 토끼 벡터 드로잉·보조 함수) 완전 제거.
     *   콩이는 이제 다른 손님·직원과 같은 Three.js r160 3D 모델 파이프라인으로 구워진
     *   전용 아틀라스(m60_kong_atlas.webp · 프레임 kong:<dir> / kongs:<dir> · 8방향) 스프라이트다.
     *   드로잉 통계(kongStat)는 m3_view 가 3D 스프라이트를 그릴 때 이 훅으로 갱신한다. */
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
        build: 'M6.3.1',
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
        kongDrawStat: function (info) { try { m58Kong.drawn++; m58Kong.last = info; } catch (eKd) {} return m58Kong.drawn; },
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
