/* ==========================================================================
 * M6.3.2 — 상층 재접속 프런트 예약 영구 고착 P1 + P2 표기/라벨/층 정합
 *   GPT #525 P1: 상층(2F/5F) 보는 중 체크인 중 자동저장→재로드 시 1F 카운터
 *                예약(i_2.reserved)이 영구 고착되던 문제
 *     ① snapshot/restore 에 손님 frontUid(체크인 좌석 연결)를 완전 보존
 *     ② 로드 시 + 주기 점검 시 + 저장 직전에 전 층(0..4) 카운터·침대·시설의
 *        reserved[] 를 실제 살아 있는 해당 이용 손님과 대조해 유령 예약만 자동 정리
 *        (유효한 진행 중 예약은 절대 건드리지 않는다 · 되돌리기/결제 중복 0)
 *     ③ 구 세이브(frontUid 없음)는 같은 손님을 예약 중인 카운터를 찾아 연결(salvage)
 *     ④ 점검 패널: "프런트 예약 고착" 감지 + 원클릭 복구(reservefix) — m63 진단/복구가 호출
 *   뮤즈 #524 + GPT #525 P2:
 *     ⑤ 시설 목록 헤더 단계 표기(지금 N단계) ↔ 3F 헬스장 조기 해금 안내 (facilityStageNote)
 *     ⑥ 상층(2F+)을 볼 때 1F 전용 '방 4 만들기' 대신 그 층의 다음 할 일 (floorQuest)
 * ========================================================================== */
(function () {
  'use strict';

  var M632 = {
    build: 'M6.3.3',
    stats: { restores: 0, snapshots: 0, savesWithFrontUid: 0, janitorTicks: 0, janitorRuns: 0, ghostsRemoved: 0, statesFixed: 0, salvaged: 0, lastReconcile: null, lastSalvage: null, errors: 0, manualFixes: 0 },
    lastLoad: null, acc: 0, lastTickAt: 0, paused: false
  };

  function g632() { try { return (typeof G !== 'undefined') ? G : null; } catch (e) { return null; } }
  function now32() { try { var g = g632(); return (g && typeof g.gameTime === 'number') ? g.gameTime : 0; } catch (e) { return 0; } }

  /* 전 층(0..4) 인스턴스 목록 [{inst, floor}] — m61 층 데이터가 있으면 그쪽이 기준 */
  function m632FloorsInsts() {
    var out = [];
    try {
      var M = (window.__HA_M61__ && window.__HA_M61__.__M) ? window.__HA_M61__.__M : null;
      if (M && M.ready && M.floors && M.floors.length) {
        for (var f = 0; f < M.floors.length; f++) {
          var fl = M.floors[f]; if (!fl || !fl.instances) continue;
          for (var i = 0; i < fl.instances.length; i++) { var it = fl.instances[i]; if (it) out.push({ inst: it, floor: f }); }
        }
        return out;
      }
    } catch (e) {}
    var g = g632();
    if (g && g.instances) {
      for (var j = 0; j < g.instances.length; j++) {
        var it2 = g.instances[j]; if (!it2) continue;
        out.push({ inst: it2, floor: (typeof it2.floorId === 'number') ? (it2.floorId | 0) : 0 });
      }
    }
    return out;
  }
  function m632InstByUid(uid) {
    try {
      var M = (window.__HA_M61__ && window.__HA_M61__.__M) ? window.__HA_M61__.__M : null;
      if (M && M.instAll && M.instAll.get(uid)) return M.instAll.get(uid) || null;
    } catch (e) {}
    try { return (typeof instByUid === 'function') ? instByUid(uid) : null; } catch (e2) { return null; }
  }
  function m632GuestMap() {
    var g = g632(); var m = {};
    if (g && g.guests) for (var i = 0; i < g.guests.length; i++) { var gg = g.guests[i]; if (gg && gg.id !== undefined && gg.id !== null) m[String(gg.id)] = gg; }
    return m;
  }
  /* 가구 종류: front(프런트 카운터 LOB01/zoneTags front) · bed(침대) · service(식당 테이블·바·스파·헬스기구) */
  function m632InstKind(inst) {
    try {
      if (inst.itemId === 'LOB01') return 'front';
      var def = ITEM_BY_ID[inst.itemId];
      var tags = (def && def.zoneTags) || [];
      if (tags.indexOf('front') !== -1) return 'front';
      if (tags.indexOf('bed') !== -1) return 'bed';
    } catch (e) {}
    return 'service';
  }
  /* 이 예약(inst.reserved 의 guest id)을 실제로 '살아 있는 진행 중 이용'으로 볼 수 있는가 */
  function m632Keep(kind, inst, guest) {
    if (!guest) return false;
    if (kind === 'front') return (guest.state === 'checkin' && guest.frontUid === inst.uid);
    if (kind === 'bed') {
      /* M6.3.3 — 재접속 직후 이동 중이던 유료 손님(state 'resume', roomUid 유지)의 침대 예약은
       * 최외곽 m633 복구가 정상 재개(toRoom)하거나 안전 퇴장하기 전까지 유효한 예약으로 본다 */
      if (guest.roomUid === inst.uid && (guest.state === 'toRoom' || guest.state === 'inRoom' || guest.state === 'resume')) return true;
      /* 체크인 진행 중의 한 틱: guestCheckin 이 침대 예약(reserved.push)을 먼저 적고 roomUid·state(toRoom) 를 뒤에 쓰는데,
       * 그 사이에 addRevenue 훅(첫 매출 m46Save)이 saveState 를 불러 재진입할 수 있다 — 이 순간의 방금 잡은 예약은 살아 있다 */
      if (guest.state === 'checkin') return true;
      /* M6.0 2인 파티(M60): 예약~체크인 단계에서는 멤버가 아직 입장·프런트·이동 중(enter/toFront/waitFront/checkin)이라
       * roomUid 가 붙기 전이지만 침대 예약은 실제로 살아 있다 → 유령으로 지우지 않는다 */
      if (guest.m60 && guest.m60.partyId && (guest.state === 'enter' || guest.state === 'toFront' || guest.state === 'waitFront' || guest.state === 'checkin' || guest.state === 'toRoom' || guest.state === 'inRoom')) return true;
      try {
        if (guest.m60 && guest.m60.partyId && window.__HA_M60__ && typeof window.__HA_M60__.bookings === 'function') {
          var bks = window.__HA_M60__.bookings() || {};
          for (var bid in bks) {
            if (!Object.prototype.hasOwnProperty.call(bks, bid)) continue;
            var bk = bks[bid]; if (!bk || !bk.bedUids || !bk.memberIds) continue;
            if (bk.memberIds.indexOf(guest.id) === -1) continue;
            if (bk.bedUids.indexOf(inst.uid) === -1) continue;
            if (bk.state === 'RESERVING' || bk.state === 'RESERVED' || bk.state === 'CHECKIN' || bk.state === 'STAY') return true;
          }
        }
      } catch (e60) {}
      return false;
    }
    return (guest.serviceUid === inst.uid && (guest.state === 'toService' || guest.state === 'waitServe' || guest.state === 'using' || guest.state === 'm51' || guest.state === 'resume'));
  }
  function m632HasHolder(kind, inst, gm) {
    try {
      for (var k in gm) {
        if (!Object.prototype.hasOwnProperty.call(gm, k)) continue;
        if (m632Keep(kind, inst, gm[k])) return true;
      }
    } catch (e) {}
    return false;
  }

  /* 구 세이브(frontUid 누락) 복구: 체크인 중인데 frontUid 가 없으면 이 손님을 예약 중인 카운터를 찾아 연결 */
  function m632Salvage() {
    var res = { assigned: 0, adopted: 0 };
    try {
      var g = g632(); if (!g || !g.guests) return res;
      var list = m632FloorsInsts();
      var counterByGuest = {}, counters = [];
      for (var i = 0; i < list.length; i++) {
        var it = list[i].inst;
        if (m632InstKind(it) !== 'front') continue;
        counters.push(it);
        if (it.reserved && it.reserved.length) for (var j = 0; j < it.reserved.length; j++) counterByGuest[String(it.reserved[j])] = it;
      }
      var freeCounter = null;
      for (var c = 0; c < counters.length; c++) if (!counters[c].reserved || counters[c].reserved.length === 0) { freeCounter = counters[c]; break; }
      for (var k = 0; k < g.guests.length; k++) {
        var ge = g.guests[k]; if (!ge) continue;
        if (ge.state !== 'checkin') continue;
        var cu = ge.frontUid ? m632InstByUid(ge.frontUid) : null;
        if (cu && m632InstKind(cu) === 'front') {
          if (!cu.reserved) cu.reserved = [];
          if (cu.reserved.indexOf(ge.id) === -1 && cu.reserved.length === 0) { cu.reserved.push(ge.id); cu.state = 'in_use'; res.adopted++; }
          continue;
        }
        var owner = counterByGuest[String(ge.id)] || null;
        if (owner) { ge.frontUid = owner.uid; res.assigned++; continue; }
        if (freeCounter) {
          if (!freeCounter.reserved) freeCounter.reserved = [];
          freeCounter.reserved.push(ge.id); freeCounter.state = 'in_use';
          ge.frontUid = freeCounter.uid;
          res.adopted++; res.assigned++;
          freeCounter = null;
        }
      }
    } catch (e) {}
    return res;
  }

  /* 전 층 유령 예약 정리 — 로드 시 · 주기 · 저장 직전 · 원클릭 복구에서 호출.
     유효한 예약(위 m632Keep)은 절대 건드리지 않는다. */
  function m632Reconcile(opts) {
    opts = opts || {};
    var out = { total: 0, front: 0, bed: 0, service: 0, fixedStates: 0, floors: [], removed: [], at: 0, reason: opts.reason || (opts.periodic ? 'periodic' : opts.load ? 'load' : opts.save ? 'save' : 'manual') };
    try {
      var g = g632(); if (!g || !g.guests) return out;
      out.at = Math.round((now32()) * 100) / 100;
      var gm = m632GuestMap();
      var list = m632FloorsInsts();
      var flSet = {};
      for (var i = 0; i < list.length; i++) {
        var it = list[i].inst; if (!it) continue;
        var fl = list[i].floor | 0;
        var kind = m632InstKind(it);
        var rs = it.reserved;
        if (!rs || !rs.length) {
          if (it.state === 'in_use' && !m632HasHolder(kind, it, gm)) { it.state = 'ready'; out.fixedStates++; }
          continue;
        }
        var changed = false;
        for (var j = rs.length - 1; j >= 0; j--) {
          var rid = rs[j];
          var guest = gm[String(rid)] || null;
          if (m632Keep(kind, it, guest)) continue;
          rs.splice(j, 1); changed = true; out.total++;
          if (kind === 'front') out.front++; else if (kind === 'bed') out.bed++; else out.service++;
          flSet[fl] = 1;
          if (out.removed.length < 12) out.removed.push({ floor: fl, uid: it.uid, itemId: it.itemId, gid: rid, kind: kind, guestState: guest ? guest.state : null });
        }
        if (changed && rs.length === 0 && it.state === 'in_use') { it.state = 'ready'; out.fixedStates++; }
      }
      out.floors = Object.keys(flSet).map(function (x) { return (Number(x) + 1) + 'F'; });
      if (out.total || out.fixedStates) {
        M632.stats.janitorRuns++;
        M632.stats.ghostsRemoved += out.total;
        M632.stats.statesFixed += out.fixedStates;
        M632.stats.lastReconcile = { at: out.at, total: out.total, front: out.front, bed: out.bed, service: out.service, fixedStates: out.fixedStates, floors: out.floors.slice(), reason: out.reason, removed: out.removed.slice(0, 6) };
      }
    } catch (e) { M632.stats.errors++; }
    return out;
  }

  /* 읽기 전용 — 점검 패널 진단이 쓰는 현재 유령 예약 집계 */
  function m632GhostReport() {
    var out = { total: 0, front: 0, bed: 0, service: 0, floors: [], detail: [] };
    try {
      var g = g632(); if (!g || !g.guests) return out;
      var gm = m632GuestMap();
      var list = m632FloorsInsts();
      var flSet = {};
      for (var i = 0; i < list.length; i++) {
        var it = list[i].inst; if (!it || !it.reserved || !it.reserved.length) continue;
        var kind = m632InstKind(it);
        for (var j = 0; j < it.reserved.length; j++) {
          var rid = it.reserved[j];
          var guest = gm[String(rid)] || null;
          if (m632Keep(kind, it, guest)) continue;
          out.total++;
          if (kind === 'front') out.front++; else if (kind === 'bed') out.bed++; else out.service++;
          flSet[list[i].floor | 0] = 1;
          if (out.detail.length < 8) out.detail.push({ floor: list[i].floor | 0, uid: it.uid, itemId: it.itemId, gid: rid, kind: kind, guestState: guest ? guest.state : null });
        }
      }
      out.floors = Object.keys(flSet).map(function (x) { return (Number(x) + 1) + 'F'; });
    } catch (e) {}
    return out;
  }

  /* ---------------- P2: 층별 퀘스트 (상층을 볼 때 1F 전용 목표 대신 그 층의 다음 할 일) ---------------- */
  function m632ActiveFloor() {
    try { if (window.__HA_M61__ && window.__HA_M61__.active) return window.__HA_M61__.active() | 0; } catch (e) {}
    return 0;
  }
  function m632FloorQuest() {
    var f = m632ActiveFloor();
    if (f < 1) return '';
    var lbl = (f + 1) + 'F';
    var slots = [];
    try { if (window.__HA_M63__ && window.__HA_M63__.slots) slots = window.__HA_M63__.slots(false) || []; } catch (e) { slots = []; }
    var rooms = 0, facs = [];
    for (var i = 0; i < slots.length; i++) {
      var s = slots[i]; if (!s || s.planned || s.state !== 'ready') continue;
      if (s.kind === 'room') rooms++;
      else if (s.kind === 'corridor' || s.kind === 'corridor_ext') { /* 복도 슬롯은 상층 청사진에 없음 */ }
      else facs.push(s.label || s.kind);
    }
    var facTxt = facs.length ? (facs[0] + (facs.length > 1 ? (' 외 ' + (facs.length - 1)) : '')) : '';
    if (!rooms && !facTxt) return '🏢 ' + lbl + ' 방 더 짓기 — [+ 방] 400원~';
    if (facTxt && rooms) return '🏢 ' + lbl + ' ' + facTxt + '·방 ' + rooms + ' — [+ 방]·[시설]';
    if (facTxt) return '🏢 ' + lbl + ' ' + facTxt + ' — [시설]';
    return '🏢 ' + lbl + ' 방 ' + rooms + ' — [+ 방]';
  }
  /* ---------------- P2: 시설 목록 헤더 단계 표기 ↔ 3F 헬스장 조기 해금 안내 ---------------- */
  function m632FacilityStageNote() {
    var notes = [];
    try {
      try { if (window.__HA_M63__ && window.__HA_M63__.syncGymUnlock) window.__HA_M63__.syncGymUnlock(); } catch (e0) {}
      var stage = 1; try { if (typeof cityStage === 'function') stage = cityStage(); } catch (e1) {}
      var gymOpen = false; try { if (window.__HA_M63__ && window.__HA_M63__.gymOpen) gymOpen = !!window.__HA_M63__.gymOpen(); } catch (e2) {}
      if (gymOpen && stage < 4) notes.push('⛳ 3F 헬스장 열림');
      var f = m632ActiveFloor();
      if (f >= 1) notes.push('보는 중 ' + (f + 1) + 'F');
    } catch (e) {}
    return notes.length ? ('· ' + notes.join(' · ')) : '';
  }

  /* ---------------- snapshot: 손님 frontUid(체크인 좌석 연결) 등 링크 필드 완전 보존 ---------------- */
  var __m632PrevSnapshot = snapshot;
  snapshot = function () {
    var snap = __m632PrevSnapshot.apply(this, arguments);
    try {
      M632.stats.snapshots++;
      if (snap && Array.isArray(snap.guests) && Array.isArray(G.guests)) {
        var byId = {};
        for (var si = 0; si < snap.guests.length; si++) {
          var sg = snap.guests[si];
          if (sg && sg.id !== undefined && sg.id !== null) byId[String(sg.id)] = sg;
        }
        for (var i = 0; i < G.guests.length; i++) {
          var g = G.guests[i]; if (!g) continue;
          var t = (g.id !== undefined && g.id !== null) ? byId[String(g.id)] : null; if (!t) continue;
          if (g.frontUid) { t.frontUid = g.frontUid; M632.stats.savesWithFrontUid++; }
          if (typeof g.floor === 'number') t.floor = g.floor | 0;
          if (typeof g.timerMax === 'number' && g.timerMax > 0 && t.timerMax === undefined) t.timerMax = Math.round(g.timerMax * 100) / 100;
        }
      }
    } catch (e) { M632.stats.errors++; }
    return snap;
  };

  /* ---------------- restore: 최외곽 — 구 세이브 salvage + 전 층 유령 예약 정리 ---------------- */
  var __m632PrevRestoreSnap = restoreSnap;
  restoreSnap = function (snapArg) {
    var ok = __m632PrevRestoreSnap.apply(this, arguments);
    try {
      if (ok && typeof G !== 'undefined' && G) {
        M632.stats.restores++;
        var sv = m632Salvage();
        if (sv.assigned || sv.adopted) M632.stats.salvaged += (sv.assigned + sv.adopted);
        var rec = m632Reconcile({ load: true });
        M632.lastLoad = { salvage: sv, removed: rec.total, front: rec.front, bed: rec.bed, service: rec.service, fixedStates: rec.fixedStates, floors: rec.floors, at: now32() };
      }
    } catch (e) { M632.stats.errors++; }
    return ok;
  };

  /* ---------------- 주기 점검: 시뮬레이션 1게임초마다 전 층 예약 대조 ---------------- */
  var __m632PrevSimulate = simulate;
  simulate = function (dt) {
    var r = __m632PrevSimulate.apply(this, arguments);
    try {
      M632.acc += (typeof dt === 'number' && dt > 0) ? dt : 0;
      if (!M632.paused && M632.acc >= 1.0) {
        M632.acc = 0;
        M632.stats.janitorTicks++;
        m632Reconcile({ periodic: true });
      }
    } catch (e) { M632.stats.errors++; }
    return r;
  };

  /* ---------------- 저장 직전: 유령 예약이 저장본에 남지 않게 정리 ---------------- */
  var __m632PrevSaveState = saveState;
  saveState = function (force) {
    try {
      var g = g632();
      if (g && g.guests && !M632.paused) {
        m632Salvage();
        m632Reconcile({ save: true });
      }
    } catch (e) { M632.stats.errors++; }
    return __m632PrevSaveState.apply(this, arguments);
  };

  try {
    window.__HA_M632__ = {
      build: M632.build,
      stats: function () { return JSON.parse(JSON.stringify(M632.stats)); },
      lastLoad: function () { return M632.lastLoad ? JSON.parse(JSON.stringify(M632.lastLoad)) : null; },
      reconcile: m632Reconcile,
      salvage: m632Salvage,
      pause: function (on) { M632.paused = !!on; return M632.paused; },
      ghostReport: m632GhostReport,
      floorQuest: m632FloorQuest,
      facilityStageNote: m632FacilityStageNote,
      instKind: m632InstKind,
      keep: m632Keep,
      /* QA 도우미: 전 층 예약 현황(원본) */
      reservations: function () {
        var list = m632FloorsInsts(), out = [];
        for (var i = 0; i < list.length; i++) {
          var it = list[i].inst; if (!it || !it.reserved || !it.reserved.length) continue;
          out.push({ floor: list[i].floor | 0, uid: it.uid, itemId: it.itemId, kind: m632InstKind(it), state: it.state, reserved: it.reserved.slice() });
        }
        return out;
      },
      guestLinks: function () {
        var g = g632(), out = [];
        if (!g || !g.guests) return out;
        for (var i = 0; i < g.guests.length; i++) {
          var x = g.guests[i]; if (!x) continue;
          out.push({ id: x.id, state: x.state, floor: x.floor | 0, frontUid: x.frontUid || null, roomUid: x.roomUid || null, serviceUid: x.serviceUid || null, timer: Math.round((x.timer || 0) * 100) / 100, paid: x.paid || 0 });
        }
        return out;
      }
    };
  } catch (eAPI32) {}
})();
