
  /* =========================================================================
   * M6.7.11 — 「나홀로 호텔 키우기」 🚦 입구·서빙 병목 수리 (직원 병렬 응대)
   *   [동명님 #20057 "처음입장시 한곳에서만 있어서 손님이 밀려 직원을 많이고용해도 병목현상일어나 확인해"]
   *
   *   ① 체크인 다중 응대 — 프런트데스크가 '동시 1팀' 단일 슬롯(reserved<1)이라
   *      리셉션 직원을 9명 고용해도 한 번에 1팀만 체크인 → 리셉션 수만큼 동시 체크인 슬롯
   *      (최대 4 + 키오스크 1 = 5) · 손님마다 프런트 앞 응대 칸을 나눠 서서 줄이 쑥 줄어든다.
   *   ② 서빙 병렬 처리 — 바 서빙 작업은 바텐더 역할에만 잠겨(바텐더 고용 시) 서빙 직원이 놀아도
   *      처리되지 않았다 → 노는 서빙(콩이) 직원이 바 주문도 함께 집는다(바텐더 우선 · 서버 보조).
   *   ③ 동선 고립 직원 자동 구출 — 땅 확장 등으로 건물 동선과 끊긴 잔디에 남은 직원이
   *      모든 같은 역할 작업을 blocked 로 찍어 다른 직원까지 막던 문제 → 같은 층 복도로 구출.
   *   ④ 배정 안전화 — 한 직원의 경로 실패로 작업을 blocked 로 만들지 않고,
   *      같은 역할의 유휴 직원 전원이 실패할 때만 blocked (1.5초 재시도 유지).
   *   ⑤ 평판 알림 정확화(m66) — 직원이 충분한데 고용을 부추기지 않고 실제 원인(동선 막힘·
   *      처리 중·직원 부족)을 안내(별도 m66 패치와 함께 동작).
   *   · 저장 키 신규 0 · 기존 세이브 무손실 · city_v2 무접촉
   * ========================================================================= */
  (function () {
    'use strict';
    if (typeof window === 'undefined') return;
    var B = 'M6.7.13';
    var M = window.__HA_M6711__ = window.__HA_M6711__ || {};
    M.build = B;
    M.stats = M.stats || {
      promoted: 0, maxConcurrent: 0, assist: 0, rescued: 0, blockedMarks: 0,
      spread: 0, lastRescue: null, errors: 0
    };
    var ST = M.stats;
    function nowM() { try { return (typeof G !== 'undefined' && G && typeof G.gameTime === 'number') ? G.gameTime : 0; } catch (e) { return 0; } }
    function m61api() { try { return window.__HA_M61__ || null; } catch (e) { return null; } }

    /* ======================================================================
     * 1) 체크인 동시 응대 슬롯 (리셉션 수 비례 · 키오스크 +1)
     * ==================================================================== */
    function m6711RecCount() { try { return (typeof staffCount === 'function') ? (staffCount('reception') | 0) : 0; } catch (e) { return 0; } }
    function m6711HasKiosk() { try { return (typeof hasKiosk === 'function') ? !!hasKiosk() : false; } catch (e) { return false; } }
    /* M6.7.12 — 4성급 호텔(지점 이적 업그레이드)은 2배 프런트 데스크 시너지로 체크인 동시 수용 +1 */
    function m6711Star4DeskBonus() {
      try { return (typeof window !== 'undefined' && window.__HA_M6712__ && typeof window.__HA_M6712__.star4On === 'function' && window.__HA_M6712__.star4On()) ? 1 : 0; } catch (e0) { return 0; }
    }
    function m6711CheckinCap() {
      var rec = m6711RecCount();
      var cap = Math.min(4, Math.max(1, rec));
      if (m6711HasKiosk()) cap += 1;
      var s4 = m6711Star4DeskBonus();
      cap += s4;
      return Math.min(5 + s4, cap);
    }
    function m6711CheckinTime() {
      var rec = m6711RecCount();
      return 2.0 / (1 + Math.max(0, rec - 1) * 0.45) * (m6711HasKiosk() ? 0.7 : 1);
    }
    /* 대기 중(waitFront · 도착한 toFront) 손님을 빈 응대 슬롯만큼 체크인으로 승격 */
    function m6711CheckinTick() {
      if (typeof G === 'undefined' || !G || !G.guests || !G.guests.length) return;
      var cap = m6711CheckinCap();
      var rec = m6711RecCount();
      for (var i = 0; i < G.guests.length; i++) {
        var g = G.guests[i]; if (!g) continue;
        var st = g.state;
        var arriving = (st === 'waitFront') || (st === 'toFront' && (!g.path || g.path.length === 0));
        if (!arriving) {
          if (g.m6711Stand && st !== 'checkin' && st !== 'toFront' && st !== 'waitFront') g.m6711Stand = null;
          continue;
        }
        var fd = g.frontUid ? instByUid(g.frontUid) : null;
        if (!fd) { try { fd = findFrontDesk(); } catch (e0) { fd = null; } }
        if (!fd || !instUsable(fd)) continue;
        var gf = (typeof g.floor === 'number') ? (g.floor | 0) : 0;
        var fdf = (typeof fd.floorId === 'number') ? (fd.floorId | 0) : 0;
        if (gf !== fdf) continue;
        if (fd.reserved.indexOf(g.id) !== -1) continue;
        if (fd.reserved.length >= cap) continue;
        fd.reserved.push(g.id); fd.state = 'in_use';
        g.frontUid = fd.uid;
        g.state = 'checkin';
        var t = m6711CheckinTime();
        g.timer = t; g.timerMax = t;
        ST.promoted++;
        if (fd.reserved.length > ST.maxConcurrent) ST.maxConcurrent = fd.reserved.length;
      }
    }
    var __m6711PrevUpdateGuests = (typeof updateGuests === 'function') ? updateGuests : null;
    if (__m6711PrevUpdateGuests) {
      updateGuests = function (dt) {
        var r = __m6711PrevUpdateGuests.apply(this, arguments);
        try { m6711CheckinTick(dt); } catch (e) { ST.errors++; }
        return r;
      };
    }

    /* ======================================================================
     * 2) 프런트 앞 응대 칸 분산 — 대기 손님이 한 칸에 겹치지 않고 여러 칸에 나란히
     * ==================================================================== */
    var __m6711PrevGoFront = (typeof guestGoFront === 'function') ? guestGoFront : null;
    if (__m6711PrevGoFront) {
      guestGoFront = function (g) {
        var ret = __m6711PrevGoFront.apply(this, arguments);
        try {
          if (!g || g.state !== 'toFront') return ret;
          var fd = g.frontUid ? instByUid(g.frontUid) : null;
          if (!fd) return ret;
          var gf = (typeof g.floor === 'number') ? (g.floor | 0) : 0;
          var fdf = (typeof fd.floorId === 'number') ? (fd.floorId | 0) : 0;
          if (gf !== fdf) return ret;
          var A = m61api();
          if (A && typeof A.ctx === 'function' && A.ready && A.ready() && (A.ctx() | 0) !== gf) return ret;
          var acc = instAccess(fd);
          if (!acc || acc.length < 2) return ret;
          var st = walkableNear(Math.round(g.x), Math.round(g.y), g);
          if (!st) return ret;
          var occ = {}, k, key;
          for (k = 0; k < G.staff.length; k++) {
            var ss = G.staff[k]; if (ss && ss.m45Desk) occ[Math.round(ss.x) + ',' + Math.round(ss.y)] = 2;
          }
          for (k = 0; k < G.guests.length; k++) {
            var og = G.guests[k]; if (!og || og === g || !og.m6711Stand) continue;
            if (og.state !== 'toFront' && og.state !== 'waitFront' && og.state !== 'checkin') continue;
            occ[og.m6711Stand] = (occ[og.m6711Stand] || 0) + 1;
          }
          var best = null, bestKey = null, bestScore = 1e9;
          for (k = 0; k < acc.length; k++) {
            var c = acc[k];
            if (!canWalk(c[0], c[1], g)) continue;
            key = c[0] + ',' + c[1];
            if ((occ[key] || 0) >= 2) continue;   /* 리셉션 직원석 칸은 피한다 */
            var p = bfsPath(st.x, st.y, c[0], c[1], g);
            if (!p) continue;
            var score = (occ[key] || 0) * 100 + p.length * 0.01;
            if (score < bestScore) { bestScore = score; best = p; bestKey = key; }
          }
          if (best && bestKey) {
            if (!g.m6711Stand || g.m6711Stand !== bestKey) ST.spread++;
            g.path = best; g.m6711Stand = bestKey; g.state = 'toFront';
          }
        } catch (e) { ST.errors++; }
        return ret;
      };
    }

    /* ======================================================================
     * 3) 직원 배정 안전화 + 서빙(콩이)의 바 서빙 병렬 보조
     * ==================================================================== */
    function m6711IdleCount(role) {
      var n = 0;
      for (var i = 0; i < G.staff.length; i++) { var s = G.staff[i]; if (s && s.role === role && !s.jobId) n++; }
      return n;
    }
    function m6711AssignStaff() {
      if (typeof G === 'undefined' || !G || !G.jobs || !G.staff) return;
      var i, k;
      var idleByRole = {};
      for (i = 0; i < G.staff.length; i++) {
        var st0 = G.staff[i]; if (!st0 || st0.jobId) continue;
        if (!idleByRole[st0.role]) idleByRole[st0.role] = [];
        idleByRole[st0.role].push(st0);
      }
      var tested = {};
      /* pass 1 — 원래 하던 대로 자기 역할 작업부터 */
      for (i = 0; i < G.staff.length; i++) {
        var s = G.staff[i]; if (!s || s.jobId) continue;
        var cands = [];
        for (k = 0; k < G.jobs.length; k++) {
          var j = G.jobs[k];
          if (j && j.state === 'queued' && !j.assignedStaffId && j.requiredRole === s.role) cands.push(j);
        }
        if (!cands.length) continue;
        var sfl = (typeof s.floor === 'number') ? (s.floor | 0) : 0;
        cands.sort(function (a, b) {
          var af = ((typeof a.floorId === 'number' ? a.floorId | 0 : 0) === sfl) ? 0 : 1;
          var bf = ((typeof b.floorId === 'number' ? b.floorId | 0 : 0) === sfl) ? 0 : 1;
          if (af !== bf) return af - bf;                      /* 같은 층 작업을 먼저 → 이동 시간↓ */
          return (b.priority - a.priority) || (a.createdTick - b.createdTick);
        });
        var picked = null, pickedPath = null;
        for (k = 0; k < cands.length; k++) {
          var jj = cands[k];
          if (jj.assignedStaffId) continue;
          var res = null;
          try { res = jobApproach(jj, s); } catch (e) { res = null; }
          if (res) { picked = jj; pickedPath = res.path; break; }
          if (!tested[jj.id]) tested[jj.id] = {};
          tested[jj.id][s.id] = 1;
        }
        if (picked) {
          picked.state = 'assigned'; picked.assignedStaffId = s.id;
          s.jobId = picked.id; s.state = 'moving'; s.path = pickedPath;
          s.m6711Fail = 0;
        } else {
          s.m6711Fail = (s.m6711Fail || 0) + 1;
        }
      }
      /* pass 2 — 바 서빙(requiredRole='bartender')은 노는 서빙(콩이) 직원도 함께 집는다 */
      if (idleByRole['server'] && idleByRole['server'].length) {
        var barJobs = [];
        for (k = 0; k < G.jobs.length; k++) {
          var aj = G.jobs[k];
          if (!aj || aj.assignedStaffId) continue;
          if (aj.kind !== 'serve' || aj.m51) continue;
          if (aj.requiredRole !== 'bartender') continue;
          if (aj.state !== 'queued' && aj.state !== 'blocked') continue;
          barJobs.push(aj);
        }
        if (barJobs.length) {
          barJobs.sort(function (a, b) { return (b.priority - a.priority) || (a.createdTick - b.createdTick); });
          for (i = 0; i < G.staff.length; i++) {
            var sv = G.staff[i];
            if (!sv || sv.jobId || sv.role !== 'server') continue;
            var svf = (typeof sv.floor === 'number') ? (sv.floor | 0) : 0;
            barJobs.sort(function (a, b) {
              var af = ((typeof a.floorId === 'number' ? a.floorId | 0 : 0) === svf) ? 0 : 1;
              var bf = ((typeof b.floorId === 'number' ? b.floorId | 0 : 0) === svf) ? 0 : 1;
              if (af !== bf) return af - bf;
              return (b.priority - a.priority) || (a.createdTick - b.createdTick);
            });
            for (k = 0; k < barJobs.length; k++) {
              var bj = barJobs[k];
              if (bj.assignedStaffId) continue;
              var ares = null;
              try { ares = jobApproach(bj, sv); } catch (e2) { ares = null; }
              if (!ares) continue;
              bj.state = 'assigned'; bj.assignedStaffId = sv.id; bj.reason = ''; bj.blockedAt = 0;
              sv.jobId = bj.id; sv.state = 'moving'; sv.path = ares.path; sv.m6711Fail = 0;
              ST.assist++;
              break;
            }
          }
        }
      }
      /* pass 3 — 같은 역할의 유휴 직원 '전원'이 실패한 작업만 blocked */
      for (k = 0; k < G.jobs.length; k++) {
        var jb = G.jobs[k];
        if (!jb || jb.state !== 'queued' || jb.assignedStaffId) continue;
        var ws = idleByRole[jb.requiredRole];
        if (!ws || !ws.length) continue;
        var tr = tested[jb.id] || {};
        var anyTried = false, allFail = true;
        for (i = 0; i < ws.length; i++) {
          var w = ws[i];
          if (w.jobId) continue;                 /* 다른 작업을 받음 */
          if (tr[w.id]) { anyTried = true; continue; }
          allFail = false; break;                /* 아직 시도 안 한 유휴 직원이 있음 */
        }
        if (!anyTried || !allFail) continue;
        if (jb.kind === 'serve' && !jb.m51 && jb.requiredRole === 'bartender' && m6711IdleCount('server') > 0) continue;
        jb.state = 'blocked'; jb.reason = 'no_path'; jb.blockedAt = G.gameTime;
        ST.blockedMarks++;
      }
    }
    try { assignStaff = function () { m6711AssignStaff(); }; } catch (eAS) {}

    /* retryBlockedJobs — 같은 역할 + (바 작업은 서버 보조) 경로 가능한 유휴 직원이 있으면 재큐잉 */
    try {
      retryBlockedJobs = function () {
        if (typeof G === 'undefined' || !G || !G.jobs) return 0;
        var requeued = 0;
        var A = m61api();
        var cur = (A && typeof A.ctx === 'function') ? (A.ctx() | 0) : 0;
        for (var i = 0; i < G.jobs.length; i++) {
          var j = G.jobs[i]; if (!j || j.state !== 'blocked') continue;
          var inst = instByUid(j.targetUid);
          if (!inst) { j.state = 'done'; continue; }
          var roles = [j.requiredRole];
          if (j.kind === 'serve' && !j.m51 && j.requiredRole === 'bartender') roles.push('server');
          var ok = false;
          for (var ri = 0; ri < roles.length && !ok; ri++) {
            var rt = roles[ri];
            for (var si = 0; si < G.staff.length && !ok; si++) {
              var s = G.staff[si];
              if (!s || s.role !== rt || s.jobId) continue;
              var res = null;
              try { res = jobApproach(j, s); } catch (e0) { res = null; }
              if (res) ok = true;
            }
          }
          if (!ok) {
            /* 유휴 직원이 없어도, 그 작업에 갈 수 있는 직원이 있으면 재시도 대기 */
            var jf = (typeof j.floorId === 'number') ? (j.floorId | 0) : 0;
            for (var r2 = 0; r2 < roles.length && !ok; r2++) {
              for (var s2 = 0; s2 < G.staff.length && !ok; s2++) {
                var st2 = G.staff[s2];
                if (!st2 || st2.role !== roles[r2]) continue;
                var probe = { x: st2.x, y: st2.y, floor: (typeof st2.floor === 'number' ? st2.floor | 0 : 0), isStaff: true };
                var r3 = null;
                try { r3 = jobApproach(j, probe); } catch (e1) { r3 = null; }
                if (r3) ok = true;
              }
            }
          }
          if (ok) { j.state = 'queued'; j.reason = ''; j.blockedAt = 0; requeued++; }
        }
        if (A && typeof A.useFloor === 'function' && A.ready && A.ready() && (A.ctx() | 0) !== cur) { try { A.useFloor(cur); } catch (e4) {} }
        return requeued;
      };
    } catch (eRB) {}

    /* ======================================================================
     * 4) 동선이 끊긴 직원 자동 구출 — 경로 실패가 반복되는 유휴 직원은 1F 입구로
     *    (신규 고용 직원과 같은 자리 · 거기서부터 정상 동선으로 걸어 들어간다)
     * ==================================================================== */
    function m6711RescueTick(dt) {
      if (typeof G === 'undefined' || !G || !G.staff) return;
      var dts = (typeof dt === 'number' && dt > 0) ? dt : 0.05;
      for (var i = 0; i < G.staff.length; i++) {
        var s = G.staff[i];
        if (!s || s.jobId) { if (s) { s.m6711IdleT = 0; } continue; }
        s.m6711IdleT = (s.m6711IdleT || 0) + dts;
        if ((s.m6711Fail || 0) < 2 || s.m6711IdleT < 1.0) continue;
        var from = { x: Math.round(s.x * 10) / 10, y: Math.round(s.y * 10) / 10, floor: (typeof s.floor === 'number' ? s.floor | 0 : 0) };
        if (from.floor === 0 && Math.abs(s.x - G.entry.x) < 1 && Math.abs(s.y - G.entry.y) < 1) { s.m6711Fail = 0; continue; }
        s.floor = 0; s.x = G.entry.x; s.y = G.entry.y; s.path = []; s.state = 'idle';
        s.m6711Fail = 0; s.m6711IdleT = 0;
        ST.rescued++;
        ST.lastRescue = { id: s.id, role: s.role, at: Math.round(nowM() * 100) / 100, from: from, to: { x: G.entry.x, y: G.entry.y }, floor: 0 };
      }
    }
    var __m6711PrevUpdateJobs = (typeof updateJobsAndStaff === 'function') ? updateJobsAndStaff : null;
    if (__m6711PrevUpdateJobs) {
      updateJobsAndStaff = function (dt) {
        var r = __m6711PrevUpdateJobs.apply(this, arguments);
        try { m6711RescueTick(dt); } catch (e) { ST.errors++; }
        return r;
      };
    }

    /* 공개 API (QA/진단) */
    M.checkinCap = m6711CheckinCap;
    M.checkinTime = m6711CheckinTime;
    M.statsNow = function () {
      var o = { promoted: ST.promoted, maxConcurrent: ST.maxConcurrent, assist: ST.assist, rescued: ST.rescued, blockedMarks: ST.blockedMarks, spread: ST.spread, lastRescue: ST.lastRescue, errors: ST.errors };
      return JSON.parse(JSON.stringify(o));
    };
    M.checkinNow = function () {
      var ck = 0, wf = 0, tf = 0, r = null;
      try {
        for (var i = 0; i < G.guests.length; i++) { var g = G.guests[i]; if (!g) continue; if (g.state === 'checkin') ck++; else if (g.state === 'waitFront') wf++; else if (g.state === 'toFront') tf++; }
        var fd = findFrontDesk();
        r = fd ? { uid: fd.uid, reserved: (fd.reserved || []).length } : null;
      } catch (e) {}
      return { checkin: ck, waitFront: wf, toFront: tf, cap: m6711CheckinCap(), reception: m6711RecCount(), desk: r };
    };
  })();
