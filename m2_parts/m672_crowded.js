/* =========================================================================
 * M6.7.2 — 「나홀로 호텔 키우기」 투숙객 북적북적 스케일업 (1호점 전용)
 *   [동명님 #17353 "투숙객이 시설에 비해 적은거같아서 보이는재미가 떨어지는거같아"]
 *   [동명님 #17365 "근데 돈도 더벌리겠지만 그만큼나가는돈도 많아서 발란스맞추고"]
 *
 *   ① 진단(기존): 손님 상한 guestCap = 침대×2+2 (16침대=34명) 이지만 실제 동시 체류 ~15명.
 *      이유 = 스폰 간격 6초 고정(120초/일 ÷ 6초 = 20명/일) · freeRooms(빈 침대) 없으면 스폰 중단 ·
 *      체크인 2초×1카운터 · 시설 이용은 투숙객 1인당 최대 2곳(확률 0.22~0.75).
 *   ② 스케일업: 보유 객실 + 오픈 시설(식당·바·스파·헬스장·댄스홀·스카이라운지) + 평판에 비례해
 *      · 동시 체류 상한 guestCap ×2.0~2.5
 *      · 정규 손님 스폰 간격 ÷(1.0~1.55) (객실 많고 시설 많고 평판 높을수록 촘촘)
 *      · 체크인 처리 속도 ×0.55 (프런트 대기열 폭주 방지)
 *      · 분주 가속: 게스트 밀도가 높으면 주방·서빙·청소 작업 속도 ×1.0~2.0 (대기열·서빙 지연 방지)
 *      · '방문객(구경꾼)' 추가: 객실 예약 없이 로비·복도·시설을 산책하고 시설을 이용(이용료 결제) 후 퇴장.
 *        기존 손님 상태기계(toService/using/…·m51 식당 루프)를 그대로 재사용하고 말풍선·게이지는 숨긴다.
 *        (실제 시설 테이블·바·헬스장·댄스홀에 진짜 손님이 채워진다 · 리뷰·평판·체크인 통계는 건드리지 않음)
 *   ③ 수입·지출 균형: 투숙객이 늘어난 만큼 실제 운영 지출(소모품·운영비 + 시설 유지비)을 일일 정산에
 *      정직하게 반영 → 일일 순이익은 기존 대비 +15~25% 범위로 유지. 방이 비면 지출도 0에 가깝게 줄어든다.
 *        · 소모품·운영비 = 객실 어메니티·린넨 + 식음료 식재료 원가 + 시설 비품
 *        · 시설 유지비   = 전기·수도·냉난방 (이용량 비례)
 *   ④ 유지: CITY_PUBLIC_ENABLED=false · 타이틀 저장 안내 문구 그대로 · BUILD=M6.7.2
 * ========================================================================= */
(function () {
  'use strict';

  var B = 'M6.7.2';
  var FAC672 = ['restaurant', 'bar', 'spa', 'gym', 'dancehall', 'skylounge'];

  /* 밸런스 계수 (실측 캘리브레이션) */
  var CFG = {
    /* 동시 체류 상한 배수 = 1.5 + 0.5·평판 + 객실/시설 가점 (2.0~2.5배 목표) */
    capBase: 1.50, capRep: 0.50, capRoom: 0.015, capRoomMax: 0.25, capFac: 0.040, capFacMax: 0.25,
    /* 정규 손님 스폰 간격 나눗셈 배수 */
    spawnRep: 0.35, spawnRoom: 0.012, spawnRoomMax: 0.20, spawnFac: 0.033, spawnFacMax: 0.20, spawnMax: 1.55, spawnMinInterval: 1.4,
    /* 체크인 처리 시간 배율 (프런트 대기열 여유) */
    checkinSpeed: 0.55,
    /* 방문객(구경꾼) 목표 = (객실·방문계수 + 시설·방문계수) × (0.55 + 0.55·평판) */
    visRoom: 0.55, visFac: 1.20, visRepBase: 0.55, visRepGain: 0.55, visMax: 26,
    visInterval: 1.7, visRetry: 0.8,
    /* 분주 가속 (게스트/기존상한 밀도 > busyFloor 이면 작업 속도 ↑) */
    busyFloor: 0.45, busyGain: 1.6, busyMax: 2.0,
    /* 운영 지출: 손님이 쓴 매출(객실+식음료+시설)에 연동 — 빈 방이면 0에 가깝게 줄어든다.
       요율 = 기본 + 층·시설·객실 규모 (호텔이 커질수록 시설 유지·소모품 부담↑) */
    costRateNoFac: 0.10,  /* 시설 없이 객실만 운영(초반 1F) — 어메니티·린넨만 가볍게 */
    costRateBase: 0.32, costRateFac: 0.001, costRateRoom: 0.0005, costRateFloor: 0.001,
    costRateMax: 0.60, costConsShare: 0.55   /* 소모품·운영비 55% / 시설 유지비 45% */
  };

  var M672 = {
    build: B,
    stats: { spawned: 0, visits: 0, checkinBoost: 0, spawnBoost: 0, busyTicks: 0, dayCloses: 0, lastCost: null, lastClose: null, errors: 0 },
    visT: CFG.visInterval,
    closing: false,
    pendingToast: null,
    prevHook: null
  };

  function g672() { try { return (typeof G !== 'undefined') ? G : null; } catch (e) { return null; } }
  function win672() { try { return (typeof window !== 'undefined') ? window : null; } catch (e) { return null; } }
  function m61api() { try { var w = win672(); return (w && w.__HA_M61__) ? w.__HA_M61__ : null; } catch (e) { return null; } }
  function clamp672(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function round1(v) { return Math.round((Number(v) || 0) * 10) / 10; }
  function round2(v) { return Math.round((Number(v) || 0) * 100) / 100; }

  function m672Rep01() {
    try { return clamp672((repStars() - 1) / 4, 0, 1); } catch (e) { return 0.5; }
  }

  /* 호텔 구성 실측 — 보유 객실(유효) · 침대 수 · 오픈된 시설 구역 수(타입 수) */
  function m672HotelInfo() {
    var out = { rooms: 0, beds: 0, facZones: 0, facTypes: 0, unlocked: 1 };
    var G = g672(); if (!G) return out;
    var facSet = {};
    var m = m61api();
    var usedFloors = false;
    if (m && m.ready && m.ready() && typeof m.landingInfo === 'function') {
      usedFloors = true;
      for (var f = 0; f < 5; f++) {
        var li = null; try { li = m.landingInfo(f); } catch (eLi) { li = null; }
        if (!li) continue;
        var zs = li.zones || [];
        if (f > 0 && !zs.length) continue; /* 미해금·빈 상층 */
        if (f > 0) out.unlocked++;
        for (var i = 0; i < zs.length; i++) {
          var z = zs[i]; if (!z || z.status !== 'valid') continue;
          if (z.type === 'room') out.rooms++;
          else if (FAC672.indexOf(z.type) !== -1) { out.facZones++; facSet[z.type] = 1; }
        }
      }
    }
    if (!usedFloors) {
      var gz = G.zones || [];
      for (var j = 0; j < gz.length; j++) {
        var z2 = gz[j]; if (!z2 || z2.status !== 'valid') continue;
        if (z2.type === 'room') out.rooms++;
        else if (FAC672.indexOf(z2.type) !== -1) { out.facZones++; facSet[z2.type] = 1; }
      }
    }
    out.facTypes = Object.keys(facSet).length;
    var beds = 0;
    var list = (m && m.ready && m.ready() && typeof m.allInstances === 'function') ? m.allInstances() : (G.instances || []);
    for (var k = 0; k < list.length; k++) {
      var it = list[k]; if (!it) continue;
      var d = (typeof ITEM_BY_ID !== 'undefined') ? ITEM_BY_ID[it.itemId] : null;
      if (d && d.zoneTags && d.zoneTags.indexOf('bed') !== -1) beds++;
    }
    out.beds = beds;
    return out;
  }

  /* ── 1) 동시 체류 상한 상향 (기존 guestCap × 2.0~2.5) ───────────────── */
  var prevGuestCap672 = (typeof guestCap === 'function') ? guestCap : null;
  if (prevGuestCap672) {
    guestCap = function () {
      var base = prevGuestCap672.apply(this, arguments);
      try {
        var info = m672HotelInfo();
        var r = m672Rep01();
        var mult = CFG.capBase + CFG.capRep * r
          + Math.min(CFG.capRoomMax, info.rooms * CFG.capRoom)
          + Math.min(CFG.capFacMax, info.facZones * CFG.capFac);
        var out = Math.round(base * mult);
        if (out < base) out = base;
        return out;
      } catch (e) { return base; }
    };
  }

  /* ── 2) 정규 손님 스폰 속도 (객실·시설·평판 비례, 간격 ÷1.0~1.55) ─────── */
  function m672SpawnMult() {
    var info = m672HotelInfo();
    var r = m672Rep01();
    var m = 1 + CFG.spawnRep * r
      + Math.min(CFG.spawnRoomMax, info.rooms * CFG.spawnRoom)
      + Math.min(CFG.spawnFacMax, info.facZones * CFG.spawnFac);
    return clamp672(m, 1, CFG.spawnMax);
  }

  function m672VisitorTarget() {
    var info = m672HotelInfo();
    var r = m672Rep01();
    var t = (info.rooms * CFG.visRoom + info.facZones * CFG.visFac) * (CFG.visRepBase + CFG.visRepGain * r);
    return clamp672(Math.round(t), 0, CFG.visMax);
  }

  function m672IsHold() {
    try { var G = g672(); return !!(G && G.m62 && G.m62.counterStart && !G.m62.firstRoomDone); } catch (e) { return false; }
  }

  /* ── 3) 분주 가속: 게스트 밀도가 높으면 주방·서빙·청소 작업 가속 ─────── */
  function m672ActiveGuests() {
    var G = g672(); if (!G || !G.guests) return 0;
    var n = 0;
    for (var i = 0; i < G.guests.length; i++) {
      var g = G.guests[i]; if (!g) continue;
      if (g.state === 'toExit' || g.state === 'resume' || g.m53cut) continue;
      n++;
    }
    return n;
  }
  function m672BusyMult() {
    var info = m672HotelInfo();
    var legacy = Math.max(4, info.beds * 2 + 2);
    var load = m672ActiveGuests() / Math.max(1, legacy);
    if (load <= CFG.busyFloor) return 1;
    return Math.min(CFG.busyMax, 1 + (load - CFG.busyFloor) * CFG.busyGain);
  }

  /* ── 4) 방문객(구경꾼): 로비·복도·시설 산책 + 시설 이용 (조용히) ─────── */
  function m672StrollPath(g) {
    var G = g672(); if (!G) return null;
    var m = m61api();
    if (!m || !m.ready || !m.ready() || typeof m.findPathToInst !== 'function' || typeof m.landingInfo !== 'function' || typeof m.allInstances !== 'function') {
      return [];   /* 헤드리스/단층 폴백: 입구에서 잠시 구경 후 시설 선택 */
    }
    var floors = [];
    var liCache = {};
    for (var f = 0; f < 5; f++) {
      var li = null; try { li = m.landingInfo(f); } catch (eLi) { li = null; }
      if (!li) continue;
      var zs = li.zones || [];
      if (f > 0 && !zs.length) continue;
      var any = false;
      for (var zi = 0; zi < zs.length; zi++) {
        var z = zs[zi]; if (!z || z.status !== 'valid') continue;
        if (z.type === 'lobby' || z.type === 'corridor' || FAC672.indexOf(z.type) !== -1) { any = true; break; }
      }
      if (any) { floors.push(f); liCache[f] = li; }
    }
    if (!floors.length) return null;
    var allInst = null; try { allInst = m.allInstances() || []; } catch (eAI) { allInst = []; }
    var gf = (typeof g.floor === 'number') ? (g.floor | 0) : 0;
    var actor = { isGuest: true, zoneId: null, floor: gf };
    for (var attempt = 0; attempt < 4; attempt++) {
      var tf = floors[Math.floor(rng() * floors.length) % floors.length];
      var li2 = liCache[tf];
      var zs2 = (li2 && li2.zones) || [];
      /* 가중치: 시설 3 · 로비 1.5 · 복도 1 */
      var wsum = 0, zones = [];
      for (var i2 = 0; i2 < zs2.length; i2++) {
        var z2 = zs2[i2]; if (!z2 || z2.status !== 'valid') continue;
        var w = 0;
        if (FAC672.indexOf(z2.type) !== -1) w = 3;
        else if (z2.type === 'lobby') w = 1.5;
        else if (z2.type === 'corridor') w = 1;
        if (w > 0) { zones.push({ z: z2, w: w }); wsum += w; }
      }
      if (!zones.length) continue;
      var rr = rng() * wsum, pk = zones[0].z;
      for (var k2 = 0; k2 < zones.length; k2++) { rr -= zones[k2].w; if (rr <= 0) { pk = zones[k2].z; break; } }
      /* 그 구역 안의 가구 하나를 목표로 */
      var cands = [];
      for (var ii = 0; ii < allInst.length; ii++) {
        var it = allInst[ii]; if (!it) continue;
        if (((it.floorId | 0) || 0) !== tf) continue;
        if (it.x < pk.x1 || it.x > pk.x2 || it.y < pk.y1 || it.y > pk.y2) continue;
        if (it.state === 'pending_build' || it.state === 'building') continue;
        cands.push(it);
      }
      if (!cands.length) continue;
      var inst = cands[Math.floor(rng() * cands.length) % cands.length];
      var res = null;
      try { res = m.findPathToInst(gf, g.x, g.y, inst, actor); } catch (eP) { res = null; }
      if (res && res.path) return res.path;
    }
    return null;
  }

  function m672SpawnVisitor() {
    var G = g672(); if (!G) return null;
    if (typeof GUEST_ROSTER === 'undefined' || !GUEST_ROSTER.length) return null;
    var stars = 3; try { stars = repStars(); } catch (eR) {}
    var maxTier = stars >= 4.0 ? 3 : (stars >= 3.2 ? 2 : 1);
    var pool = [];
    for (var i = 0; i < GUEST_ROSTER.length; i++) {
      var k = GUEST_ROSTER[i];
      if (k && !k.isCritic && k.tier <= maxTier) pool.push(k);
    }
    if (!pool.length) return null;
    var kind = pool[Math.floor(rng() * pool.length) % pool.length];
    var g = {
      id: 'g_' + (++G.seq), kindId: kind.id, kind: kind, x: G.entry.x, y: G.entry.y, path: [], state: 'toService', timer: 0,
      waitSec: 0, patience: 10, satisfaction: 78, paid: 0, roomUid: null, zoneId: null, stayZoneId: null, roomTier: 1, comfort: 0,
      cleanAtCheckout: 100, serviceUid: null, serviceZoneId: null, serviceType: 'stroll', triedZones: [], servicesCount: 0,
      svcOk: [], svcLate: 0, hadRoom: false, svcPaid: false, bubble: '', bubbleT: 0, isGuest: true, floor: 0, m672Visitor: true
    };
    var path = m672StrollPath(g);
    if (!path) return null;
    g.path = path;
    G.guests.push(g);
    return g;
  }

  function m672VisitorTick(dt) {
    var G = g672(); if (!G || !G.guests) return;
    if (typeof M672.visT !== 'number' || !isFinite(M672.visT)) M672.visT = CFG.visInterval;
    M672.visT -= dt;
    if (M672.visT > 0) return;
    if (m672IsHold()) { M672.visT = 1.0; return; }
    var vc = 0;
    for (var i = 0; i < G.guests.length; i++) {
      var g = G.guests[i];
      if (g && g.m672Visitor && g.state !== 'toExit' && g.state !== 'resume') vc++;
    }
    var target = m672VisitorTarget();
    if (target <= 0 || vc >= target) { M672.visT = CFG.visRetry; return; }
    var cap = 999; try { cap = guestCap(); } catch (eC) {}
    if (G.guests.length >= cap) { M672.visT = 1.0; return; }
    var added = null;
    try { added = m672SpawnVisitor(); } catch (eS) { added = null; }
    if (added) {
      M672.stats.spawned++;
      M672.visT = CFG.visInterval * (0.8 + rng() * 0.6);
    } else {
      M672.visT = 1.2;
    }
  }

  /* ── 5) updateGuests 래핑: 스폰 간격 · 체크인 속도 · 방문객 스폰/조용히 ── */
  var prevUpdateGuests672 = (typeof updateGuests === 'function') ? updateGuests : null;
  if (prevUpdateGuests672) {
    updateGuests = function (dt) {
      var G = g672();
      var prevSpawnT = (G && typeof G.spawnT === 'number') ? G.spawnT : 0;
      prevUpdateGuests672.apply(this, arguments);
      try {
        if (!G) return;
        /* (a) 정규 손님 스폰 간격 단축 — 새 간격이 배정된 틱에서만 */
        if (G.spawnT > prevSpawnT && prevSpawnT <= 0.35 && !m672IsHold()) {
          var sm = m672SpawnMult();
          if (sm > 1.001 && G.spawnT > 0) {
            G.spawnT = clamp672(G.spawnT / sm, CFG.spawnMinInterval, 12);
            M672.stats.spawnBoost++;
          }
        }
        /* (b) 체크인 처리 속도 · 방문객 조용히(말풍선 제거) */
        for (var i = 0; i < G.guests.length; i++) {
          var g = G.guests[i]; if (!g) continue;
          if (g.m672Visitor) {
            if (g.bubble) { g.bubble = ''; g.bubbleT = 0; }
          }
          if (g.state === 'checkin') {
            if (!g.m672Ck) {
              g.m672Ck = 1;
              if (g.timer > 0.3) { g.timer *= CFG.checkinSpeed; if (g.timerMax > 0.3 && g.timerMax < 10) g.timerMax *= CFG.checkinSpeed; M672.stats.checkinBoost++; }
            }
          } else if (g.m672Ck) g.m672Ck = 0;
        }
        /* (c) 방문객 스폰 */
        m672VisitorTick(dt);
      } catch (e) { M672.stats.errors++; }
    };
  }

  /* ── 6) 작업 가속(주방·서빙·청소) — 밀도 높을 때만 ──────────────────── */
  function m672JobMult(kind) {
    var G = g672(); if (!G) return 1;
    var base = m672BusyMult();
    if (kind === 'clean') {
      /* 빈 방을 기다리는(waitClean) 손님이 있을 때만 청소 총력 — 평소에는 기본 가속만 */
      var wc = 0;
      for (var i = 0; i < G.guests.length; i++) { var g = G.guests[i]; if (g && g.state === 'waitClean') wc++; }
      var m = base;
      if (wc > 0) m = Math.max(m, 2.6 + Math.min(1.4, wc * 0.35));
      return Math.min(4.0, m);
    }
    if (kind === 'serve') {
      var urgent = 0;
      for (var k = 0; k < G.guests.length; k++) {
        var gg = G.guests[k]; if (!gg) continue;
        if (gg.state === 'waitServe' || (gg.m51 && gg.m51.waitT >= 8)) urgent++;
      }
      var m2 = base;
      if (urgent > 0) m2 = Math.max(m2, 1.6 + Math.min(1.0, urgent * 0.2));
      return Math.min(2.8, m2);
    }
    return base;
  }
  var prevUpdateJobs672 = (typeof updateJobsAndStaff === 'function') ? updateJobsAndStaff : null;
  if (prevUpdateJobs672) {
    updateJobsAndStaff = function (dt) {
      var r = prevUpdateJobs672.apply(this, arguments);
      try {
        var G = g672();
        if (!G || !(dt > 0) || !G.jobs) return r;
        var did = false;
        for (var i = 0; i < G.jobs.length; i++) {
          var j = G.jobs[i]; if (!j) continue;
          if (j.state !== 'working' || !j.assignedStaffId) continue;
          if (j.kind !== 'serve' && j.kind !== 'clean') continue;
          if (!(j.totalTicks > 0)) continue;
          var mult = m672JobMult(j.kind);
          if (mult <= 1.001) continue;
          j.progress = Math.min(j.totalTicks - 0.0001, (j.progress || 0) + dt * (mult - 1));
          did = true;
        }
        if (did) M672.stats.busyTicks++;
      } catch (e) { M672.stats.errors++; }
      return r;
    };
  }

  /* ── 6b) 청소 직원 분주 이동 (대기 손님이 있으면 청소하러 부랴부랴) ── */
  var prevMoveEntity672 = (typeof moveEntity === 'function') ? moveEntity : null;
  if (prevMoveEntity672) {
    moveEntity = function (e, dt, spd) {
      try {
        if (e && e.isGuest === undefined && e.role === 'cleaner' && e.jobId && (dt > 0)) {
          var j = null; try { j = jobById(e.jobId); } catch (ej) { j = null; }
          if (j && j.kind === 'clean') {
            var m = m672JobMult('clean');
            if (m > 1.001) {
              var sp = Math.min(2.0, m);
              return prevMoveEntity672.call(this, e, dt * sp, spd);
            }
          }
        }
      } catch (err) {}
      return prevMoveEntity672.apply(this, arguments);
    };
  }

  /* ── 6c) 방문객은 시설 자리가 여유 있을 때만 이용 (실제 투숙객 우선) ── */
  function m672SeatFreeRatio(zone) {
    try {
      var m = m61api(); if (!m || !m.allInstances) return 1;
      var list = m.allInstances() || [];
      var tag = null; try { tag = serviceSeatTag(zone.type); } catch (eT) { tag = null; }
      if (!tag) return 1;
      var tot = 0, free = 0, zf = (zone.floorId | 0);
      for (var i = 0; i < list.length; i++) {
        var it = list[i]; if (!it) continue;
        if (((it.floorId | 0) || 0) !== zf) continue;
        if (it.x < zone.x1 || it.x > zone.x2 || it.y < zone.y1 || it.y > zone.y2) continue;
        var d = ITEM_BY_ID[it.itemId]; if (!d) continue;
        if ((d.zoneTags || []).indexOf(tag) === -1) continue;
        if (it.state !== 'ready' && it.state !== 'in_use') continue;
        var cap = Math.max(1, d.capacity || 1);
        tot += cap; free += Math.max(0, cap - (it.reserved ? it.reserved.length : 0));
      }
      if (tot <= 0) return 0;
      return free / tot;
    } catch (e) { return 1; }
  }
  var prevServiceChance672 = (typeof serviceChance === 'function') ? serviceChance : null;
  if (prevServiceChance672) {
    serviceChance = function (g, zone) {
      var p = prevServiceChance672.apply(this, arguments);
      try {
        if (g && g.m672Visitor && zone) {
          var fr = m672SeatFreeRatio(zone);
          /* 자리 여유 20%~100% 구간에서 방문객 이용 확률 0.25~1.0 배 (투숙객 우선) */
          var f = Math.max(0, Math.min(1, (fr - 0.2) / 0.8));
          p = p * (0.25 + 0.75 * f);
        }
      } catch (e) {}
      return p;
    };
  }

  /* ── 7) 일일 정산: 운영 지출(소모품·운영비 + 시설 유지비) 반영 ────────── */
  function m672CostRate() {
    var info = m672HotelInfo();
    /* 시설이 하나도 없는 초반 1F 호텔은 객실 소모품만 — 가볍게. 시설이 열리면 식재료·비품·전기·수도 운영비 발생 */
    if (info.facZones <= 0) return CFG.costRateNoFac;
    var floors = Math.max(1, info.unlocked | 0);
    var rate = CFG.costRateBase + CFG.costRateFloor * (floors - 1) + CFG.costRateFac * info.facZones + CFG.costRateRoom * info.rooms;
    return clamp672(rate, 0, CFG.costRateMax);
  }
  function m672FullRev(rep) {
    var rev = (rep && rep.rev) || {};
    return (Number(rev.room) || 0) + (Number(rev.restaurant) || 0) + (Number(rev.bar) || 0) + (Number(rev.spa) || 0)
      + (Number(rev.gym) || 0) + (Number(rev.dancehall) || 0) + (Number(rev.skylounge) || 0) + (Number(rev.other) || 0);
  }
  function m672Costs(rep) {
    var rev = (rep && rep.rev) || {};
    var room = Number(rev.room) || 0;
    var fnb = (Number(rev.restaurant) || 0) + (Number(rev.bar) || 0);
    var fac = (Number(rev.spa) || 0) + (Number(rev.gym) || 0) + (Number(rev.dancehall) || 0) + (Number(rev.skylounge) || 0);
    var base = room + fnb + fac;   /* '기타'(팁 등) 제외 — 실제 서비스 매출에만 원가·유지비 발생 */
    var rate = m672CostRate();
    var total = base * rate;
    var consumables = total * CFG.costConsShare;
    var facilityOp = total - consumables;
    return { base: round1(base), rate: round2(rate), consumables: round1(consumables), facilityOp: round1(facilityOp), total: round1(total) };
  }

  function m672ApplyClose(rep) {
    var G = g672();
    if (!G || !rep) return;
    if (!rep.rev) rep.rev = {};
    if (rep.m62Free || (rep.revTotal || 0) <= 0) {
      rep.consumables = 0; rep.facilityOp = 0; rep.m672cost = 0; rep.m672 = 1;
      return;
    }
    /* 정직한 수입 합계 — 기존 rollDay 가 누락하던 댄스홀·스카이라운지 수입까지 포함 */
    var fullRev = round1(m672FullRev(rep));
    if (typeof rep.revTotal !== 'number' || Math.abs(fullRev - rep.revTotal) > 0.05) rep.revTotal = fullRev;
    var c = m672Costs(rep);
    var add = round1(c.consumables + c.facilityOp);
    if (add <= 0) { rep.consumables = 0; rep.facilityOp = 0; rep.m672cost = 0; rep.m672 = 1; rep.net = round1((rep.revTotal || 0) - (rep.expTotal || 0)); return; }
    G.cash = Math.round((G.cash - add) * 100) / 100;
    rep.consumables = c.consumables;
    rep.facilityOp = c.facilityOp;
    rep.m672cost = add;
    rep.m672rate = c.rate;
    rep.expTotal = round1((rep.expTotal || 0) + add);
    rep.net = round1((rep.revTotal || 0) - rep.expTotal);
    rep.cash = Math.round(G.cash);
    rep.m672 = 1;
    if (G.lastReport !== rep) G.lastReport = rep;
    if (G.history && G.history.length && G.history[G.history.length - 1] !== rep) G.history[G.history.length - 1] = rep;
    try { if (typeof saveState === 'function') saveState(true); } catch (eS) {}
    M672.stats.dayCloses++;
    M672.stats.lastCost = { day: rep.day, consumables: c.consumables, facilityOp: c.facilityOp, add: add, rate: c.rate, expTotal: rep.expTotal, net: rep.net, revTotal: rep.revTotal };
    M672.stats.lastClose = JSON.parse(JSON.stringify(M672.stats.lastCost));
    if (M672.pendingToast != null) {
      try { M672.pendingToast = '📊 ' + rep.day + '일차 정산: 순이익 ' + Math.round(rep.net).toLocaleString() + '원'; } catch (eT) {}
    }
  }

  var prevRollDay672 = (typeof rollDay === 'function') ? rollDay : null;
  if (prevRollDay672) {
    rollDay = function () {
      M672.closing = true; M672.pendingToast = null;
      var rep = null;
      try { rep = prevRollDay672.apply(this, arguments); }
      finally { M672.closing = false; }
      try { m672ApplyClose(rep); } catch (e) { M672.stats.errors++; }
      if (M672.pendingToast != null && typeof M672.prevHook === 'function') {
        try { M672.prevHook(M672.pendingToast); } catch (e2) {}
      }
      M672.pendingToast = null;
      return rep;
    };
  }
  /* 정산 토스트 숫자를 최종 순이익(운영 지출 반영 후)으로 맞춘다 */
  try {
    if (typeof hookToast !== 'undefined' && hookToast) {
      M672.prevHook = hookToast;
      hookToast = function (msg) {
        if (M672.closing && /일차 정산/.test(String(msg || ''))) {
          M672.pendingToast = String(msg);
          return;
        }
        return M672.prevHook.apply(this, arguments);
      };
    }
  } catch (eHT) {}

  /* ── 8) 일일 정산·계절 패널 표시: 소모품·운영비 / 시설 유지비 행 추가 ── */
  if (typeof openModal === 'function') {
    var prevOpenModal672 = openModal;
    openModal = function (title, html, bind) {
      try {
        var t = String(title || '');
        var G = g672();
        var r = G && G.lastReport;
        if (r && typeof html === 'string' && r.m672) {
          var c = Math.round(r.consumables || 0), f = Math.round(r.facilityOp || 0);
          var rows = '<div class="kv"><span>소모품·운영비 <small>(어메니티·식재료·비품)</small></span><b style="color:#a94438">-' + c.toLocaleString() + '원</b></div>' +
                     '<div class="kv"><span>시설 유지비 <small>(전기·수도·냉난방)</small></span><b style="color:#a94438">-' + f.toLocaleString() + '원</b></div>';
          if (t.indexOf('일일 정산') !== -1 && html.indexOf('지출 합계') !== -1 && html.indexOf('소모품·운영비') === -1) {
            /* 수입원별에 빠져 있던 댄스홀·스카이라운지 행 추가 (정직한 매출 합계) */
            var rev2 = r.rev || {};
            var extraRev = '';
            if ((Number(rev2.dancehall) || 0) > 0 && html.indexOf('댄스홀') === -1) extraRev += '<div class="kv"><span>댄스홀</span><b>' + Math.round(rev2.dancehall).toLocaleString() + '원</b></div>';
            if ((Number(rev2.skylounge) || 0) > 0 && html.indexOf('스카이라운지') === -1) extraRev += '<div class="kv"><span>스카이라운지</span><b>' + Math.round(rev2.skylounge).toLocaleString() + '원</b></div>';
            if (extraRev && html.indexOf('<div class="kv"><span>기타</span>') !== -1) html = html.replace('<div class="kv"><span>기타</span>', extraRev + '<div class="kv"><span>기타</span>');
            else if (extraRev && html.indexOf('<div class="kv"><span><b>수입 합계</b>') !== -1) html = html.replace('<div class="kv"><span><b>수입 합계</b>', extraRev + '<div class="kv"><span><b>수입 합계</b>');
            html = html.replace('<div class="kv"><span><b>지출 합계</b>', rows + '<div class="kv"><span><b>지출 합계</b>');
          } else if (t.indexOf('4계절 운영') !== -1 && html.indexOf('<div class="kv"><span><b>순이익</b>') !== -1 && html.indexOf('소모품·운영비') === -1) {
            var rev3 = r.rev || {};
            var extraRev2 = '';
            if ((Number(rev3.dancehall) || 0) > 0) extraRev2 += '<div class="kv"><span>수입 · 댄스홀</span><b>' + Math.round(rev3.dancehall).toLocaleString() + '원</b></div>';
            if ((Number(rev3.skylounge) || 0) > 0) extraRev2 += '<div class="kv"><span>수입 · 스카이라운지</span><b>' + Math.round(rev3.skylounge).toLocaleString() + '원</b></div>';
            if (extraRev2 && html.indexOf('<div class="kv"><span>수입 합계</span>') !== -1) html = html.replace('<div class="kv"><span>수입 합계</span>', extraRev2 + '<div class="kv"><span>수입 합계</span>');
            html = html.replace('<div class="kv"><span><b>순이익</b>', rows + '<div class="kv"><span><b>순이익</b>');
          }
        }
      } catch (e) {}
      return prevOpenModal672.call(this, title, html, bind);
    };
  }

  /* ── 9) 저장/복원: 방문객 표시 보존 (재접속 시 일반 투숙객으로 오인되지 않게) ── */
  if (typeof snapshot === 'function') {
    var prevSnapshot672 = snapshot;
    snapshot = function () {
      var s = prevSnapshot672.apply(this, arguments);
      try {
        var G = g672();
        if (s && s.guests && G && G.guests) {
          var map = {};
          for (var i = 0; i < G.guests.length; i++) { var g = G.guests[i]; if (g && g.m672Visitor) map[g.id] = 1; }
          for (var j = 0; j < s.guests.length; j++) { var sg = s.guests[j]; if (sg && map[sg.id]) sg.m672Visitor = true; }
        }
      } catch (e) {}
      return s;
    };
  }
  if (typeof restoreSnap === 'function') {
    var prevRestore672 = restoreSnap;
    restoreSnap = function () {
      var ok = prevRestore672.apply(this, arguments);
      try {
        var G = g672();
        if (ok && G && G.guests) {
          for (var i = 0; i < G.guests.length; i++) {
            var g = G.guests[i];
            if (g && g.m672Visitor) { g.m672Visitor = true; if (g.bubble) { g.bubble = ''; g.bubbleT = 0; } }
          }
        }
        M672.visT = CFG.visInterval;
      } catch (e) {}
      return ok;
    };
  }

  /* ── 10) 공개 API (QA · 진단) ─────────────────────────────────────────── */
  try {
    window.__HA_M672__ = {
      build: B,
      cfg: function () { return JSON.parse(JSON.stringify(CFG)); },
      stats: function () { return JSON.parse(JSON.stringify(M672.stats)); },
      resetStats: function () { M672.stats = { spawned: 0, visits: 0, checkinBoost: 0, spawnBoost: 0, busyTicks: 0, dayCloses: 0, lastCost: null, lastClose: null, errors: 0 }; return true; },
      hotelInfo: function () { return JSON.parse(JSON.stringify(m672HotelInfo())); },
      rep01: m672Rep01,
      spawnMult: m672SpawnMult,
      visitorTarget: m672VisitorTarget,
      busyMult: m672BusyMult,
      legacyCap: function () { try { return prevGuestCap672 ? prevGuestCap672() : guestCap(); } catch (e) { return 0; } },
      cap: function () { try { return guestCap(); } catch (e) { return 0; } },
      costs: function (rep) { return m672Costs(rep || (g672() && g672().lastReport)); },
      costRate: m672CostRate,
      jobMult: m672JobMult,
      fullRev: m672FullRev,
      crowd: function () {
        var G = g672(); if (!G) return null;
        var visitors = 0, staying = 0, active = 0, onFloor = 0, visOnFloor = 0;
        var fl = 0; try { fl = m61api() && m61api().activeFloor ? (m61api().activeFloor() | 0) : 0; } catch (e) {}
        var states = {}, svc = {};
        for (var i = 0; i < G.guests.length; i++) {
          var g = G.guests[i]; if (!g) continue;
          states[g.state] = (states[g.state] || 0) + 1;
          if (g.serviceType) svc[g.serviceType] = (svc[g.serviceType] || 0) + 1;
          if (g.state === 'toExit' || g.state === 'resume' || g.m53cut) continue;
          active++; if (g.m672Visitor) visitors++; else staying++;
          if ((g.floor | 0) === fl) { onFloor++; if (g.m672Visitor) visOnFloor++; }
        }
        var info = m672HotelInfo();
        return { day: G.day, active: active, visitors: visitors, staying: staying, total: G.guests.length,
          onActiveFloor: onFloor, visitorsOnActiveFloor: visOnFloor, activeFloor: fl, cap: guestCap(), legacyCap: prevGuestCap672 ? prevGuestCap672() : guestCap(),
          visitorTarget: m672VisitorTarget(), spawnMult: round2(m672SpawnMult()), busyMult: round2(m672BusyMult()),
          rooms: info.rooms, beds: info.beds, facZones: info.facZones, facTypes: info.facTypes, rep: round2(repStars()), states: states, services: svc };
      }
    };
  } catch (eAPI) {}
})();
