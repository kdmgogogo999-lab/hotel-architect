/* ==========================================================================
 * M6.3.3 — 재접속 이동 손님 idle 정지 P1 + 다층 방치수익 전 층 집계 P2 + 뮤즈 P2 마감
 *   P1 (GPT #528):
 *     ① snapshot: 손님 이동·유형·목표·결제·층 필드 누락분 전부 보존
 *        (floor/frontUid/timerMax + m34WaitZone/m61Wait/backPath/dest 등)
 *     ② restore(최외곽): base restore 가 이동 상태(toFront/toRoom/toService)를 'resume' 로
 *        바꿔 퇴장시키던 것을, 원래 상태(저장본)를 근거로 정상 재개한다 —
 *          toRoom  → 결제된 객실이 살아 있으면 침대 예약 재확보 + 경로 재계산 → toRoom → inRoom → 체크아웃
 *          toService → 시설이 살아 있으면 좌석 예약 재확보 + 경로 재계산 → toService (식당은 m51 편입)
 *          toFront → guestGoFront 로 재출발
 *        불가피하게 이어갈 수 없으면(객실/시설 삭제·경로 차단) 유령 예약 0 · 중복 결제 0 으로 안전 퇴장 + 정산 토스트
 *     ③ 구 세이브에 이미 저장된 `idle`/`stuck`/`resume`/미지 상태 손님도 로드 직후 자동 복구
 *        (base restore 가 유형(kindId)을 못 찾아 버린 손님도 기본 유형으로 재구성)
 *     ④ 시뮬 주기(0.5게임초) idle/이동정지 감시: 상태·좌표·경로·타이머가 N게임초 동안
 *        전혀 변하지 않으면 목표 재탐색 → 그래도 불가하면 안전 퇴장(예약 해제·수용량 반환).
 *        'idle'/'stuck'/'resume'/미지 상태는 0.8게임초, 이동 상태 정지는 3게임초,
 *        엘리베이터·계단 대기 중이면 20게임초, 그 밖의 정지도 최대 20게임초 안에 복구한다.
 *   P2 (뮤즈 #527):
 *     ⑤ pill() 우측 클램프: 우측 툴바(.side-tools)·층 레일(#m61FloorRail) 뒤로 라벨이
 *        가려지지 않도록 세로 구간이 겹치면 그 왼쪽 안전 여백까지 클램프 (pillRightLimit)
 * ========================================================================== */
(function () {
  'use strict';

  var M633 = {
    build: 'M6.5.6',
    stats: {
      snapshots: 0, restores: 0, restoredToRoom: 0, restoredToService: 0, restoredToFront: 0,
      legacyRecovered: 0, kindRestored: 0, safeExits: 0, timerFixes: 0,
      guardTicks: 0, recoveries: 0, maxStaleSeen: 0, toastCount: 0, errors: 0,
      forceExits: 0, exitRecoveries: 0, forceRemovedIds: [],
      lastLoad: null, lastRecovery: null
    },
    lastLoad: null, acc: 0, paused: false, track: {}, exitFails: {}
  };

  var M633_KNOWN = { enter: 1, toFront: 1, waitFront: 1, checkin: 1, toRoom: 1, inRoom: 1, toService: 1, waitServe: 1, using: 1, m51: 1, waitClean: 1, toExit: 1, resume: 1 };
  var M633_MOVING = { enter: 1, toFront: 1, toRoom: 1, toService: 1, toExit: 1 };
  var M633_TIMED = { checkin: 1, waitFront: 1, waitServe: 1, using: 1, inRoom: 1, waitClean: 1 };
  var M633_BAD = { idle: 1, stuck: 1, resume: 1 };

  function g633() { try { return (typeof G !== 'undefined') ? G : null; } catch (e) { return null; } }
  function now633() { try { var g = g633(); return (g && typeof g.gameTime === 'number') ? g.gameTime : 0; } catch (e) { return 0; } }
  function json633(v) { try { return JSON.parse(JSON.stringify(v)); } catch (e) { return null; } }
  function toast633(msg) {
    try { if (typeof showToast === 'function') { showToast(msg); M633.stats.toastCount++; return true; } } catch (e) {}
    try { if (typeof toast63 === 'function') { toast63(msg); M633.stats.toastCount++; return true; } } catch (e2) {}
    return false;
  }
  function inst633(uid) { try { if (!uid) return null; return (typeof instByUid === 'function') ? instByUid(uid) : null; } catch (e) { return null; } }
  function zone633(id) { try { if (!id) return null; return (typeof zoneById === 'function') ? zoneById(id) : null; } catch (e) { return null; } }
  function m61ready633() { try { return !!(window.__HA_M61__ && typeof window.__HA_M61__.ready === 'function' && window.__HA_M61__.ready() === true); } catch (e) { return false; } }

  /* 손님 유형(kind) 복구 — 구 세이브·주입 세이브에서 kind 가 비었으면 kindId→기본 로스터로 되살린다 */
  function m633GuestKind(g) {
    if (!g) return null;
    try {
      if (!g.kind) {
        var roster = null; try { roster = (typeof GUEST_ROSTER !== 'undefined') ? GUEST_ROSTER : null; } catch (e0) { roster = null; }
        var k = null, matched = false;
        if (roster && roster.length) {
          for (var i = 0; i < roster.length; i++) if (roster[i] && roster[i].id === g.kindId) { k = roster[i]; matched = true; break; }
          if (!k) k = roster[0];
        }
        if (k) { g.kind = k; if (g.kindId === undefined || g.kindId === null || !matched) g.kindId = k.id; M633.stats.kindRestored++; }
      }
      if (!g.kind && !g.kindId) g.kindId = 0;
      if (!g.kind && typeof GUEST_ROSTER !== 'undefined' && GUEST_ROSTER.length) { g.kind = GUEST_ROSTER[0]; g.kindId = g.kind.id; }
    } catch (e) {}
    return g.kind || null;
  }

  /* 결제된 목표 객실이 아직 살아 있는지 (침대 실존 · 사용 가능 · 구역 유효) */
  function m633RoomAlive(g) {
    try {
      if (!g || !g.roomUid) return null;
      var inst = inst633(g.roomUid);
      if (!inst) return null;
      var def = ITEM_BY_ID[inst.itemId];
      if (!def || (def.zoneTags || []).indexOf('bed') === -1) return null;
      if (inst.state !== 'ready' && inst.state !== 'in_use') return null;
      var zid = g.stayZoneId || g.zoneId || null;
      var z = zid ? zone633(zid) : null;
      if (!z || z.type !== 'room' || z.status !== 'valid') return null;
      return inst;
    } catch (e) { return null; }
  }

  /* 손님 현재 위치 → 대상 가구 접근칸 경로 (층간 이동 포함) */
  function m633PathToInst(g, inst, roomZoneId) {
    if (!g || !inst) return null;
    var gf = (typeof g.floor === 'number') ? (g.floor | 0) : 0;
    if (roomZoneId && !g.zoneId) g.zoneId = roomZoneId;
    try {
      if (m61ready633() && typeof window.__HA_M61__.findPathToInst === 'function') {
        var r = window.__HA_M61__.findPathToInst(gf, g.x, g.y, inst, g);
        if (r && r.path) return r.path;
      }
    } catch (e0) {}
    try {
      var st = walkableNear(Math.round(g.x), Math.round(g.y), g);
      if (!st) return null;
      var acc = instAccess(inst);
      for (var i = 0; i < acc.length; i++) {
        var c = acc[i];
        if (!canWalk(c[0], c[1], g)) continue;
        var p = bfsPath(st.x, st.y, c[0], c[1], g);
        if (p) return p;
      }
    } catch (e1) {}
    return null;
  }

  /* 결제된 객실로 정상 재개: 예약 재확보 + 경로 재계산 → toRoom */
  function m633ResumeToRoom(g) {
    try {
      if (!g || !g.kind) m633GuestKind(g);
      if (g.state === 'toExit') return false;   /* 이미 체크아웃한 퇴장 손님은 객실로 되돌리지 않는다 */
      var inst = m633RoomAlive(g);
      if (!inst) return false;
      var zid = g.stayZoneId || g.zoneId || null;
      var z = zid ? zone633(zid) : null;
      if (!z) return false;
      var savedZone = g.zoneId, savedPath = g.path;
      g.zoneId = z.id; g.stayZoneId = z.id; g.roomUid = inst.uid; g.hadRoom = true;
      var path = m633PathToInst(g, inst, z.id);
      if (!path) { g.zoneId = savedZone; g.path = savedPath; return false; }
      if (!inst.reserved) inst.reserved = [];
      if (inst.reserved.indexOf(g.id) === -1) inst.reserved.push(g.id);
      if (inst.state === 'ready') inst.state = 'in_use';
      if (!(g.timer > 0) || !isFinite(g.timer)) {
        var def = ITEM_BY_ID[inst.itemId] || {};
        g.timer = 18 + (def.tier || 1) * 2;
      }
      if (!(g.timerMax > 0) || !isFinite(g.timerMax)) g.timerMax = g.timer;
      g.path = path; g.state = 'toRoom';
      g.bubble = '💳 ' + z.name + ' ' + (g.roomTier || z.grade || 1) + '★'; g.bubbleT = 2;
      M633.stats.restoredToRoom++;
      return true;
    } catch (e) { M633.stats.errors++; return false; }
  }

  /* 서비스 시설로 재개: 좌석 예약 재확보 + 경로 재계산 → toService (식당은 m51 편입) */
  function m633ResumeService(g) {
    try {
      if (!g || !g.serviceUid) return false;
      var inst = inst633(g.serviceUid);
      if (!inst) return false;
      var z = g.serviceZoneId ? zone633(g.serviceZoneId) : null;
      if (!z) return false;
      if (inst.state !== 'ready' && inst.state !== 'in_use') return false;
      if (g.serviceType === 'restaurant') {
        if (!inst.reserved) inst.reserved = [];
        if (inst.reserved.indexOf(g.id) === -1) inst.reserved.push(g.id);
        if (inst.state === 'ready') inst.state = 'in_use';
        g.state = 'toService'; g.path = [];
        M633.stats.restoredToService++;
        return true;
      }
      var savedZone = g.zoneId, savedPath = g.path;
      var path = m633PathToInst(g, inst, null);
      if (!path) { g.zoneId = savedZone; g.path = savedPath; return false; }
      if (!inst.reserved) inst.reserved = [];
      if (inst.reserved.indexOf(g.id) === -1) inst.reserved.push(g.id);
      if (inst.state === 'ready') inst.state = 'in_use';
      g.path = path; g.state = 'toService';
      M633.stats.restoredToService++;
      return true;
    } catch (e) { M633.stats.errors++; return false; }
  }

  /* 손님이 잡고 있던 침대·시설 예약을 깨끗이 반납 (유령 예약 0) */
  function m633ReleaseHolds(g) {
    try {
      if (g.roomUid) {
        var r = inst633(g.roomUid);
        if (r) {
          if (typeof releaseSeat === 'function') releaseSeat(r, g.id);
          else if (r.reserved) {
            var ix = r.reserved.indexOf(g.id); if (ix !== -1) r.reserved.splice(ix, 1);
            if (r.reserved.length === 0 && r.state === 'in_use') r.state = 'ready';
          }
        }
      }
      if (g.serviceUid) {
        var s = inst633(g.serviceUid);
        if (s) {
          if (typeof releaseSeat === 'function') releaseSeat(s, g.id);
          else if (s.reserved) {
            var ix2 = s.reserved.indexOf(g.id); if (ix2 !== -1) s.reserved.splice(ix2, 1);
            if (s.reserved.length === 0 && s.state === 'in_use') s.state = 'ready';
          }
        }
      }
    } catch (e) {}
  }

  /* 안전 퇴장: 예약 반납 → 출구로 (경로 없으면 타이머 0.2로 깔끔하게 퇴장) — 중복 결제 0 */
  function m633SafeExit(g, why) {
    try {
      if (!g) return false;
      m633ReleaseHolds(g);
      g.serviceUid = null; g.serviceZoneId = null; g.serviceType = null;
      g.zoneId = null;
      if (typeof startExit === 'function') startExit(g);
      else { g.state = 'toExit'; g.path = []; g.timer = 0.2; }
      M633.stats.safeExits++;
      M633.stats.lastRecovery = { at: Math.round(now633() * 100) / 100, gid: g.id, why: why || 'safe-exit', state: g.state, day: (g633() || {}).day || 1 };
      return true;
    } catch (e) { M633.stats.errors++; return false; }
  }

  /* 한 명 복구: 결제된 객실 재개 → 서비스 재개 → 미결제 손님은 프런트 재출발 → 안전 퇴장 */
  function m633RecoverGuest(g, why) {
    try {
      if (!g) return 'none';
      M633.stats.recoveries++;
      M633.stats.lastRecovery = { at: Math.round(now633() * 100) / 100, gid: g.id, why: why || 'recover', from: g.state, day: (g633() || {}).day || 1 };
      m633GuestKind(g);
      /* 퇴장 중 정지 → 출구 경로 재계산(불가하면 타이머 0.2로 즉시 퇴장). 객실로 되돌리지 않는다 */
      if (g.state === 'toExit') {
        try {
          var ep = (typeof pathToEntry === 'function') ? pathToEntry(g) : null;
          if (ep && ep.length) { g.path = ep; g.timer = 0; }
          else { g.path = []; g.timer = 0.2; }
        } catch (eE) { g.path = []; g.timer = 0.2; }
        M633.stats.legacyRecovered++;
        return 'exit-path';
      }
      if (g.hadRoom && g.roomUid && m633ResumeToRoom(g)) return 'toRoom';
      if (g.serviceUid && m633ResumeService(g)) return 'toService';
      if (!g.hadRoom && !(g.paid > 0)) {
        g.state = 'enter'; g.path = [];
        try { guestGoFront(g); } catch (eG) {}
        if (g.state === 'toFront' || g.state === 'checkin' || g.state === 'waitFront') return 'reenter';
        if (g.state === 'toExit') { M633.stats.safeExits++; return 'exit'; }
      }
      m633SafeExit(g, 'unrecoverable:' + (why || ''));
      return 'exit';
    } catch (e) { M633.stats.errors++; return 'err'; }
  }

  /* restore 직후(최외곽) — 저장본 원래 상태를 근거로 이동 손님을 정상 재개 + 구 세이브 idle 복구 */
  function m633AfterRestore(snapArg) {
    var g = g633(); if (!g || !g.guests) return;
    var sgById = {};
    if (snapArg && Array.isArray(snapArg.guests)) {
      for (var si = 0; si < snapArg.guests.length; si++) {
        var sg0 = snapArg.guests[si];
        if (sg0 && sg0.id !== undefined && sg0.id !== null) sgById[String(sg0.id)] = sg0;
      }
    }
    var out = { toRoom: 0, toService: 0, toFront: 0, exit: 0, legacy: 0, inRoom: 0, resumeLeft: 0 };
    var exitN = 0;
    for (var i = 0; i < g.guests.length; i++) {
      var ge = g.guests[i]; if (!ge) continue;
      m633GuestKind(ge);
      ge.isGuest = true;   /* 구 세이브 포함: 복원된 손님은 항상 손님 유형 */
      if (typeof ge.floor !== 'number') ge.floor = 0;
      var sg = sgById[String(ge.id)] || null;
      var oState = sg ? sg.state : null;
      /* 기존 저장본에 이미 idle/stuck/resume/미지 상태로 망가진 손님 */
      if (ge.state === 'idle' || ge.state === 'stuck' || ge.state === 'resume' || !M633_KNOWN[ge.state]) {
        var target = oState || ge.state;
        if (target === 'toExit') { out.resumeLeft++; continue; }   /* base resume 분기가 정상 퇴장 처리 */
        var r = m633RecoverOnLoad(ge, target);
        if (r === 'toRoom') out.toRoom++;
        else if (r === 'toService') out.toService++;
        else if (r === 'toFront' || r === 'reenter') out.toFront++;
        else if (r === 'exit') { out.exit++; exitN++; }
        if (!M633_KNOWN[target] || M633_BAD[target]) out.legacy++;
        continue;
      }
      if (ge.state === 'm51') continue;   /* m51ResumeAfterLoad 가 처리 */
      if (ge.state === 'inRoom') {
        var ri2 = m633RoomAlive(ge);
        if (!ri2) { m633SafeExit(ge, 'load-inRoom-lost'); out.exit++; exitN++; continue; }
        if (!ri2.reserved) ri2.reserved = [];
        if (ri2.reserved.indexOf(ge.id) === -1) ri2.reserved.push(ge.id);
        if (ri2.state === 'ready') ri2.state = 'in_use';
        out.inRoom++;
        continue;
      }
      if (ge.state === 'toRoom') {
        if (!m633ResumeToRoom(ge)) { m633SafeExit(ge, 'load-toRoom-fail'); out.exit++; exitN++; }
        else out.toRoom++;
      }
    }
    if (exitN > 0) toast633('⚠️ 이어갈 수 없던 손님 ' + exitN + '명을 안전하게 정산하고 내보냈어요 (중복 결제 0)');
    M633.lastLoad = { at: Math.round(now633() * 100) / 100, day: g.day || 1, rooms: out.toRoom, service: out.toService, front: out.toFront, exits: out.exit, legacy: out.legacy, inRoom: out.inRoom, resumeLeft: out.resumeLeft, guests: g.guests.length };
    M633.stats.lastLoad = M633.lastLoad;
  }

  function m633RecoverOnLoad(ge, target) {
    try {
      if (target === 'toRoom') {
        if (ge.hadRoom && ge.roomUid && m633ResumeToRoom(ge)) return 'toRoom';
        m633SafeExit(ge, 'load-toRoom-unrecoverable'); return 'exit';
      }
      if (target === 'toService') {
        if (ge.serviceUid && m633ResumeService(ge)) return 'toService';
        try { if (typeof finishServiceUse === 'function') finishServiceUse(ge); } catch (e0) {}
        m633SafeExit(ge, 'load-toService-unrecoverable'); return 'exit';
      }
      if (target === 'toFront') {
        ge.state = 'enter'; ge.path = [];
        try { guestGoFront(ge); } catch (e1) { m633SafeExit(ge, 'load-toFront-err'); return 'exit'; }
        if (ge.state === 'toExit') return 'exit';
        return 'toFront';
      }
      if (target === 'toExit') return 'resume';
      /* idle / stuck / resume / 미지 상태 (구 세이브) */
      if (ge.hadRoom && ge.roomUid && m633ResumeToRoom(ge)) return 'toRoom';
      if (ge.serviceUid && m633ResumeService(ge)) return 'toService';
      if (!ge.hadRoom && !(ge.paid > 0)) {
        ge.state = 'enter'; ge.path = [];
        try { guestGoFront(ge); } catch (e2) {}
        if (ge.state === 'toFront' || ge.state === 'checkin' || ge.state === 'waitFront') return 'reenter';
        if (ge.state === 'toExit') return 'exit';
      }
      m633SafeExit(ge, 'load-legacy-' + target);
      return 'exit';
    } catch (e3) { M633.stats.errors++; return 'err'; }
  }

  /* ---------------- snapshot: 손님 필드 누락분 전부 보존 ---------------- */
  var __m633PrevSnapshot = snapshot;
  snapshot = function () {
    var snap = __m633PrevSnapshot.apply(this, arguments);
    try {
      M633.stats.snapshots++;
      if (snap && Array.isArray(snap.guests) && Array.isArray(G.guests)) {
        var byId = {};
        for (var si = 0; si < snap.guests.length; si++) {
          var sg = snap.guests[si];
          if (sg && sg.id !== undefined && sg.id !== null) byId[String(sg.id)] = sg;
        }
        for (var i = 0; i < G.guests.length; i++) {
          var g = G.guests[i]; if (!g) continue;
          var t = (g.id !== undefined && g.id !== null) ? byId[String(g.id)] : null; if (!t) continue;
          /* 이동·유형·목표·결제·층 필드 (base/m632 화이트리스트에 없던 것 포함)
           * M6.3.3 — isGuest(손님 유형 플래그)가 스냅샷에 없어 복원 후 손님이 직원 판정을 받던 문제 보완 */
          t.isGuest = true;
          if (typeof g.floor === 'number') t.floor = g.floor | 0;
          if (g.frontUid) t.frontUid = g.frontUid;
          if (typeof g.timerMax === 'number' && g.timerMax > 0) t.timerMax = Math.round(g.timerMax * 100) / 100;
          if (typeof g.m34WaitZone === 'string' && g.m34WaitZone) t.m34WaitZone = g.m34WaitZone;
          if (typeof g.m61Wait === 'number' && g.m61Wait > 0) t.m61Wait = Math.round(g.m61Wait * 100) / 100;
          if (g.backPath && g.backPath.length) { try { t.backPath = g.backPath.slice(0, 64); } catch (eB) {} }
          if (g.path && g.path.length) { try { var dn = g.path[g.path.length - 1]; t.dest = { x: dn.x, y: dn.y, f: (typeof dn.f === 'number' ? dn.f : (g.floor | 0)), link: dn.link || null }; } catch (eD) {} }
        }
      }
    } catch (e) { M633.stats.errors++; }
    return snap;
  };

  /* ---------------- restore: 최외곽 — 이동 손님 정상 재개 + idle 자동 복구 ---------------- */
  var __m633PrevRestoreSnap = restoreSnap;
  restoreSnap = function (snapArg) {
    var ok = __m633PrevRestoreSnap.apply(this, arguments);
    try {
      if (ok && typeof G !== 'undefined' && G) {
        M633.stats.restores++;
        M633.track = {};
        M633.exitFails = {};
        M633.acc = 0;
        m633AfterRestore(snapArg);
      }
    } catch (e) { M633.stats.errors++; }
    return ok;
  };

  /* ---------------- 시뮬 주기(0.5게임초): idle/이동정지 감시 + 복구 ---------------- */
  function m633WaitingVertical(g) {
    try {
      if (g.m61Elev) return true;
      var p = g.path && g.path[0];
      if (p && typeof p.f === 'number' && p.f !== (g.floor | 0)) return true;
    } catch (e) {}
    return false;
  }
  function m633Sig(g) {
    /* M6.4 [GPT #534 · 뮤즈 #535 P1] — 엘리베이터 대기 상태(state:target)를 sig 에 포함해 대기 중 오탐·누락을 구분 */
    return (g.state || '?') + '|' + (g.floor | 0) + '|' + Math.round((g.x || 0) * 10) + '|' + Math.round((g.y || 0) * 10) + '|' + (g.path ? g.path.length : 0) +
      '|' + (isFinite(g.timer) ? Math.round((g.timer || 0) * 10) : 'x') + '|' + (g.m51 && g.m51.phase ? g.m51.phase : '') +
      '|' + (g.m61Wait ? Math.round(g.m61Wait * 10) : '') +
      '|' + (g.m61Elev ? ('el:' + (g.m61Elev.state || '') + ':' + (g.m61Elev.target | 0)) : '');
  }
  /* M6.4 — toExit 복구가 연속 3회 실패한 손님을 실제로 손님 목록에서 안전 제거 (예약·대기열 전부 해제 · 중복 결제 0) */
  function m633ForceRemoveGuest(ge) {
    try {
      if (!ge) return false;
      var g = g633();
      m633ReleaseHolds(ge);
      ge.serviceUid = null; ge.serviceZoneId = null; ge.serviceType = null; ge.zoneId = null;
      try {
        for (var ji = g.jobs.length - 1; ji >= 0; ji--) {
          var j = g.jobs[ji];
          if (j && j.guestId === ge.id) {
            if (j.assignedStaffId) {
              for (var si = 0; si < g.staff.length; si++) {
                var stf = g.staff[si];
                if (stf && stf.jobId === j.id) { stf.jobId = null; stf.state = 'idle'; stf.path = []; stf.bubble = ''; stf.bubbleT = 0; }
              }
            }
            g.jobs.splice(ji, 1);
          }
        }
      } catch (eJ) {}
      try { if (ge.roomUid) { var ri = inst633(ge.roomUid); if (ri && typeof releaseSeat === 'function') releaseSeat(ri, ge.id); } } catch (eR) {}
      var idx = -1;
      for (var i = 0; i < g.guests.length; i++) if (g.guests[i] && g.guests[i].id === ge.id) { idx = i; break; }
      if (idx !== -1) g.guests.splice(idx, 1);
      M633.stats.forceExits++;
      if (M633.stats.forceRemovedIds.length < 20) M633.stats.forceRemovedIds.push(ge.id);
      M633.stats.lastForceExit = { at: Math.round(now633() * 100) / 100, gid: ge.id, x: Math.round((ge.x || 0) * 100) / 100, y: Math.round((ge.y || 0) * 100) / 100, day: (g && g.day) || 1 };
      toast633('⚠️ 이동이 막힌 손님 1명을 안전하게 정산하고 내보냈어요 (중복 결제 0)');
      M633.stats.safeExits++;
      return true;
    } catch (e) { M633.stats.errors++; return false; }
  }
  function m633GuardTick() {
    var g = g633(); if (!g || !g.guests) return;
    var now = now633();
    var seen = {};
    for (var i = 0; i < g.guests.length; i++) {
      var ge = g.guests[i]; if (!ge) continue;
      var key = String(ge.id);
      seen[key] = 1;
      m633GuestKind(ge);
      if (!ge.isGuest) ge.isGuest = true;
      if (typeof ge.floor !== 'number') ge.floor = 0;
      /* 타이머가 NaN 이면 영원히 안 줄어드는 고착 → 기본값으로 교정 */
      if (M633_TIMED[ge.state] && !isFinite(ge.timer)) {
        ge.timer = (ge.state === 'waitFront') ? 0.4 : (ge.state === 'checkin' ? 1.0 : 1.5);
        if (!(ge.timerMax > 0)) ge.timerMax = ge.timer;
        M633.stats.timerFixes++;
      }
      var sig = m633Sig(ge);
      var tr = M633.track[key];
      if (!tr || tr.sig !== sig) { M633.track[key] = { sig: sig, since: now, state: ge.state }; continue; }
      var stale = now - tr.since;
      if (stale > M633.stats.maxStaleSeen) M633.stats.maxStaleSeen = Math.round(stale * 100) / 100;
      var st = ge.state;
      if (st === 'm51' && ge.m51) continue;   /* m51 식당 루프는 자체 검증 */
      var bad = (st === 'idle' || st === 'stuck' || st === 'resume' || !M633_KNOWN[st]);
      var vertical = m633WaitingVertical(ge);
      var dueBad = bad && stale >= 0.8;
      var dueMove = (!bad && M633_MOVING[st] && !vertical && stale >= 3.0);
      var dueAny = (!vertical && stale >= 20.0) || (vertical && stale >= 45.0);
      if (!(dueBad || dueMove || dueAny)) continue;
      var why = dueBad ? ('bad-state:' + st) : (dueMove ? ('stalled:' + st) : ('max-stale:' + st));
      if (st === 'toExit') {
        /* M6.4 [GPT #534 · 뮤즈 #535 P1] — toExit 경로 재계산 복구가 연속 3회 실패하면 반복하지 않고 강제 안전 퇴장으로 에스컬레이션 */
        M633.exitFails[key] = (M633.exitFails[key] || 0) + 1;
        M633.stats.exitRecoveries++;
        if (M633.exitFails[key] >= 3) {
          m633ForceRemoveGuest(ge);
          delete M633.track[key]; delete M633.exitFails[key];
          continue;
        }
        m633RecoverGuest(ge, why);
        M633.track[key] = { sig: m633Sig(ge), since: now, state: ge.state };
        continue;
      }
      M633.exitFails[key] = 0;
      var res = m633RecoverGuest(ge, why);
      if (res === 'exit') {
        toast633('⚠️ 이동이 막힌 손님 1명을 안전하게 정산하고 내보냈어요 (중복 결제 0)');
      }
      /* 복구 직후 다시 타이머를 재기 시작 */
      M633.track[key] = { sig: m633Sig(ge), since: now, state: ge.state };
    }
    for (var k in M633.track) if (Object.prototype.hasOwnProperty.call(M633.track, k) && !seen[k]) { delete M633.track[k]; delete M633.exitFails[k]; }
  }

  var __m633PrevSimulate = simulate;
  simulate = function (dt) {
    var r = __m633PrevSimulate.apply(this, arguments);
    try {
      M633.acc += (typeof dt === 'number' && dt > 0) ? dt : 0;
      if (!M633.paused && M633.acc >= 0.5) {
        M633.acc = 0;
        M633.stats.guardTicks++;
        m633GuardTick();
      }
    } catch (e) { M633.stats.errors++; }
    return r;
  };

  /* ---------------- P2: 우측 툴바·층 레일 뒤로 라벨이 가려지지 않게 클램프 ---------------- */
  function m633PillRightLimit(y, hh, W) {
    try {
      if (typeof document === 'undefined' || typeof W !== 'number') return (typeof W === 'number') ? (W - 3) : 9999;
      var lim = W - 3;
      var vrEl = document.getElementById('viewport'); if (!vrEl) return lim;
      var vr = vrEl.getBoundingClientRect();
      var top = (typeof y === 'number') ? (y - (hh || 17) / 2) : 0, bot = (typeof y === 'number') ? (y + (hh || 17) / 2) : 0;
      var obs = [];
      var st = document.querySelector('.side-tools'); if (st) obs.push(st);
      var rail = document.getElementById('m61FloorRail'); if (rail) obs.push(rail);
      for (var i = 0; i < obs.length; i++) {
        var r = obs[i].getBoundingClientRect();
        if (r.width < 2 || r.height < 2) continue;
        if (r.left - vr.left < W * 0.5 || r.left - vr.left >= W) continue;
        var t0 = r.top - vr.top, t1 = r.bottom - vr.top;
        if (bot > t0 + 1 && top < t1 - 1) lim = Math.min(lim, (r.left - vr.left) - 3);
      }
      return Math.max(0, Math.round(lim * 10) / 10);
    } catch (e) { return (typeof W === 'number') ? (W - 3) : 9999; }
  }

  try {
    window.__HA_M633__ = {
      build: M633.build,
      stats: function () { return json633(M633.stats) || {}; },
      resetStats: function () { M633.stats = { snapshots: 0, restores: 0, restoredToRoom: 0, restoredToService: 0, restoredToFront: 0, legacyRecovered: 0, kindRestored: 0, safeExits: 0, timerFixes: 0, guardTicks: 0, recoveries: 0, maxStaleSeen: 0, toastCount: 0, errors: 0, forceExits: 0, exitRecoveries: 0, forceRemovedIds: [], lastLoad: null, lastRecovery: null }; M633.lastLoad = null; M633.exitFails = {}; return true; },
      lastLoad: function () { return M633.lastLoad ? json633(M633.lastLoad) : null; },
      pause: function (on) { M633.paused = !!on; return M633.paused; },
      guard: m633GuardTick,
      forceRemove: m633ForceRemoveGuest,
      exitFails: function () { return json633(M633.exitFails) || {}; },
      recoverGuest: m633RecoverGuest,
      resumeToRoom: m633ResumeToRoom,
      resumeService: m633ResumeService,
      safeExit: m633SafeExit,
      roomAlive: function (g) { return !!m633RoomAlive(g); },
      pillRightLimit: m633PillRightLimit,
      /* QA 진단: 현재 손님들의 idle/정지 상태(마지막 상태 변화 이후 경과 게임초) */
      idleReport: function () {
        var g = g633(); var out = [];
        var now = now633();
        if (!g || !g.guests) return out;
        for (var i = 0; i < g.guests.length; i++) {
          var ge = g.guests[i]; if (!ge) continue;
          var tr = M633.track[String(ge.id)];
          var sigNow = m633Sig(ge);
          var same = !!(tr && tr.sig === sigNow);
          out.push({ id: ge.id, state: ge.state, floor: ge.floor | 0, x: Math.round((ge.x || 0) * 100) / 100, y: Math.round((ge.y || 0) * 100) / 100,
            pathLen: ge.path ? ge.path.length : 0, paid: ge.paid || 0, roomUid: ge.roomUid || null, serviceUid: ge.serviceUid || null,
            stale: same ? Math.round((now - tr.since) * 100) / 100 : 0, bad: !!(ge.state === 'idle' || ge.state === 'stuck' || ge.state === 'resume' || !M633_KNOWN[ge.state]) });
        }
        return out;
      }
    };
  } catch (eAPI) {}
})();
