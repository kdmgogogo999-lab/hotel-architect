
  /* ==================================================================
   * M4.5 — 프런트 직원 데스크 자동 상주 + 레벨상한 확장(별도 m34) + 호텔 로비 BGM
   *   ① 프런트(reception) 직원 idle → LOB01 프런트데스크의 '직원석'(손님 반대편=데스크 뒤)으로
   *      길찾기 이동 후 데스크 손님 방향을 바라보며 상주. 뒤 칸이 벽/가구면 인접 보행 칸 fallback.
   *   ② 기존 저장값(활성 호텔 포함)도 첫 틱부터 자동으로 데스크로 걸어가 자리 잡음.
   *   ③ 호텔 로비 BGM (hotel_lobby_bgm_loop.mp3) — 첫 터치에 재생 · 음소거 버튼/백그라운드 연동.
   *   ④ 저장 형식·LS 키 무변경 (staff.facing/m45Desk 는 런타임 필드 — snapshot 비포함)
   * ================================================================== */
  try { if (typeof window !== 'undefined') window.__M45_ACTIVE__ = true; } catch (eA45) {}

  var M45_STAND_EPS = 0.06;
  var M45_WALK_SPEED = 2.7;
  var m45Dbg = { walks: 0, arrivals: 0, replans: 0, lastPlan: null };

  /* ---------------- 1) 데스크 방향·직원석 계산 ---------------- */
  // 3D 모델의 손님 쪽(+z)은 rot 마다 -90°씩 회전한다: 0=+y(남) 1=-x(서) 2=-y(북) 3=+x(동)
  function m45FrontVec(rot) {
    var r = ((rot || 0) % 4 + 4) % 4;
    return [[0, 1], [-1, 0], [0, -1], [1, 0]][r];
  }
  /* M5.4 — 직원은 절대 손님 쪽(앞)에 서지 않는다: 후보는 '뒤 칸'과 '양 끝 칸'만 (앞 칸 fallback 제거) */
  function m45DeskCandidates(fd) {
    try {
      var cells = instCells(fd);
      var f = m45FrontVec(fd.rot || 0);
      var b = [-f[0], -f[1]];
      var perp = [f[1], -f[0]];
      var cx = 0, cy = 0, i;
      for (i = 0; i < cells.length; i++) { cx += cells[i][0] + 0.5; cy += cells[i][1] + 0.5; }
      cx /= cells.length; cy /= cells.length;
      var inSet = {};
      for (i = 0; i < cells.length; i++) inSet[cells[i][0] + ',' + cells[i][1]] = true;
      var tiers = [[], [], []];
      var seen = {};
      function push(tier, x, y) {
        if (!inBounds(x, y)) return;
        var k = x + ',' + y;
        if (inSet[k] || seen[k]) return;
        seen[k] = 1;
        tiers[tier].push({ k: k, x: x, y: y, back: (tier === 0), d: Math.hypot((x + 0.5) - cx, (y + 0.5) - cy) });
      }
      for (i = 0; i < cells.length; i++) {
        var c = cells[i];
        push(0, c[0] + b[0], c[1] + b[1]);           // 1순위: 데스크 바로 뒤(직원 통로/직원석)
        push(2, c[0] + perp[0], c[1] + perp[1]);     // 2순위: 데스크 양 끝 칸 (뒤 통로가 있을 때만 보조)
        push(2, c[0] - perp[0], c[1] - perp[1]);
      }
      var out = [];
      for (var t = 0; t < 3; t++) {
        tiers[t].sort(function (a, b2) { return (a.d - b2.d) || (a.x - b2.x) || (a.y - b2.y); });
        out = out.concat(tiers[t]);
      }
      return out;
    } catch (e) { return []; }
  }
  /* 데스크 '안쪽 슬롯' — 벽과 상판 사이(데스크 중심에서 뒤로 0.42타일 · 손님 반대쪽).
     통로가 있든 벽에 밀착이든 이 좌표에서 상반신만 내밀고 손님을 맞는다. */
  function m45DeskSpanAcross(fd, front) {
    var sz = instSize(fd);
    var px = -front[1], pz = front[0];
    var span = Math.abs(px) * sz.w + Math.abs(pz) * sz.h;
    return { px: px, pz: pz, span: span, sz: sz };
  }
  function m45DeskSlot(fd, front, idx) {
    try {
      var a = m45DeskSpanAcross(fd, front);
      var cx = fd.x + a.sz.w / 2, cz = fd.y + a.sz.h / 2;
      /* M5.4.1 — 첫 자리는 카운터 시계 장식(모델 x −0.61..0.01)을 피해 오른쪽 빈 구간(모델 x +0.42)으로.
         시계 패널은 직원 얼굴을 덮으므로 시계·모니터가 없는 구간에만 세운다. */
      var offs = [-0.42, -0.20, -0.58, 0.25, 0.42, 0.0, 0.78, -0.78];
      var off = offs[idx % offs.length] || 0;
      var lim = Math.max(0, a.span / 2 - 0.42);
      if (off > lim) off = lim;
      if (off < -lim) off = -lim;
      var wx = cx - front[0] * 0.42 + a.px * off;
      var wz = cz - front[1] * 0.42 + a.pz * off;
      return { wx: wx, wz: wz, off: off };
    } catch (e) { return { wx: fd.x + 0.5, wz: fd.y + 0.5, off: 0 }; }
  }
  function m45DeskPlan() {
    try {
      if (typeof G === 'undefined' || !G || typeof findFrontDesk !== 'function') return null;
      var fd = findFrontDesk();
      if (!fd) return null;
      var front = m45FrontVec(fd.rot || 0);
      var cands = m45DeskCandidates(fd);
      var z = zoneAt(fd.x, fd.y);
      var spots = [], seenK = {};
      /* 먼저 '뒤 통로 칸'만 찾는다 — 뒤가 벽/가구로 막혔으면 양 끝 칸으로 도망치지 않고 안쪽 슬롯 상주 */
      for (var pass = 0; pass < 2 && spots.length < 6; pass++) {
        for (var i = 0; i < cands.length; i++) {
          var c = cands[i];
          if (!c.back) continue;
          if (seenK[c.k]) continue;
          if (!canWalk(c.x, c.y, null)) continue;
          var cz = zoneAt(c.x, c.y);
          var inLobby = !!(cz && cz.type === 'lobby' && (!z || cz.id === z.id));
          if (pass === 0 && !inLobby) continue;
          seenK[c.k] = 1;
          spots.push({ x: c.x, y: c.y, k: c.k, inLobby: inLobby, inside: false });
        }
      }
      /* 뒤 통로가 있는 호텔: 두 번째 직원까지는 통로 칸, 그 이상만 데스크 양 끝 칸 */
      if (spots.length) {
        for (var i2 = 0; i2 < cands.length && spots.length < 3; i2++) {
          var c2 = cands[i2];
          if (c2.back || seenK[c2.k]) continue;
          if (!canWalk(c2.x, c2.y, null)) continue;
          var cz2 = zoneAt(c2.x, c2.y);
          if (!(cz2 && cz2.type === 'lobby' && (!z || cz2.id === z.id))) continue;
          seenK[c2.k] = 1;
          spots.push({ x: c2.x, y: c2.y, k: c2.k, inLobby: true, inside: false });
        }
      }
      var inside = false;
      if (!spots.length) {
        /* 벽 밀착 데스크(통로 없음): 가상 안쪽 슬롯으로 상주 — 손님 쪽으로 보내지 않는다 */
        inside = true;
        spots = [];
        for (var sI = 0; sI < 4; sI++) {
          var sl = m45DeskSlot(fd, front, sI);
          spots.push({ k: 'in:' + sI, inside: true, x: Math.floor(fd.x + instSize(fd).w / 2), y: Math.floor(fd.y + instSize(fd).h / 2), wx: sl.wx, wz: sl.wz });
        }
      } else {
        /* 통로가 있는 데스크도 시각 정지는 안쪽 슬롯(상판 바로 뒤)에서 — BFS 목표는 통로 칸 */
        for (var sJ = 0; sJ < spots.length; sJ++) { var sl2 = m45DeskSlot(fd, front, sJ); spots[sJ].wx = sl2.wx; spots[sJ].wz = sl2.wz; }
      }
      return { uid: fd.uid, front: [front[0], front[1]], spots: spots, desk: { x: fd.x, y: fd.y, rot: fd.rot || 0 }, inside: inside };
    } catch (e) { return null; }
  }
  function m45ReceptionStaff() {
    var arr = [];
    try { for (var i = 0; i < G.staff.length; i++) if (G.staff[i].role === 'reception') arr.push(G.staff[i]); } catch (e) {}
    return arr;
  }
  function m45AtSpot(s, spot) {
    return !!(spot && Math.abs(s.x - spot.x) < M45_STAND_EPS && Math.abs(s.y - spot.y) < M45_STAND_EPS);
  }
  function m45UpdateReception(dt) {
    try {
      if (typeof G === 'undefined' || !G || !G.staff || !G.staff.length) return;
      var rec = m45ReceptionStaff();
      for (var q = 0; q < G.staff.length; q++) {
        var sq = G.staff[q];
        if (sq.role !== 'reception' && (sq.m45Desk || sq.facing)) { sq.m45Desk = null; sq.facing = null; sq.m45AtDesk = false; }
      }
      if (!rec.length) { m45Dbg.lastPlan = null; return; }
      var plan = m45DeskPlan();
      m45Dbg.lastPlan = plan ? { uid: plan.uid, front: plan.front, inside: plan.inside, spots: plan.spots.map(function (p) { return [p.x, p.y]; }) } : null;
      for (var i = 0; i < rec.length; i++) {
        var s = rec[i];
        if (s.jobId) continue; // 다른 업무가 배정되면 그 로직 우선
        var spot = (plan && plan.spots[i]) ? plan.spots[i] : null;
        if (!spot) { s.m45Desk = null; s.facing = null; s.m45AtDesk = false; continue; }
        s.m45Desk = { x: spot.x, y: spot.y, fx: plan.front[0], fy: plan.front[1],
          inside: true, vslot: !!spot.inside, wx: spot.wx, wz: spot.wz, slot: i };
        s.facing = { x: plan.front[0], y: plan.front[1] };
        if (spot.inside) {
          /* 벽 밀착 데스크: 걸어갈 칸이 없으므로 논리 위치는 그대로 두고 '안쪽 슬롯'에 상주 */
          if (s.path && s.path.length) s.path = [];
          if (!s.m45AtDesk) m45Dbg.arrivals++;
          s.m45AtDesk = true;
          continue;
        }
        if (m45AtSpot(s, spot)) {
          if (s.path && s.path.length) s.path = [];
          s.x = spot.x; s.y = spot.y;
          if (!s.m45AtDesk) m45Dbg.arrivals++;
          s.m45AtDesk = true;
          continue;
        }
        s.m45AtDesk = false;
        var need = !s.path || !s.path.length;
        if (!need) {
          var last = s.path[s.path.length - 1];
          if (Math.round(last.x) !== spot.x || Math.round(last.y) !== spot.y) need = true;
        }
        if (need) {
          m45Dbg.replans++;
          var st = walkableNear(Math.round(s.x), Math.round(s.y), null);
          var p = st ? bfsPath(st.x, st.y, spot.x, spot.y, null) : null;
          if (p && p.length) { s.path = p; m45Dbg.walks++; }
          else if (p && p.length === 0) { s.x = spot.x; s.y = spot.y; s.path = []; s.m45AtDesk = true; m45Dbg.arrivals++; continue; }
          else { s.path = []; continue; }
        }
        if (!s.path || !s.path.length) continue;
        var arrived = moveEntity(s, dt, M45_WALK_SPEED);
        if (arrived) {
          s.path = [];
          s.x = spot.x; s.y = spot.y;
          s.m45AtDesk = true;
          m45Dbg.arrivals++;
        }
      }
    } catch (e) {}
  }
  (function () {
    try {
      var orig = updateJobsAndStaff;
      updateJobsAndStaff = function (dt) {
        orig(dt);
        try { m45UpdateReception(dt); } catch (e1) {}
      };
    } catch (e) {}
  })();

  /* ---------------- 2) 손님 체크인 대기 칸이 직원석과 겹치지 않게 ---------------- */
  (function () {
    try {
      var orig = guestGoFront;
      guestGoFront = function (g) {
        try {
          var fd = findFrontDesk();
          if (!fd) return orig(g);
          var acc = instAccess(fd);
          var st = walkableNear(Math.round(g.x), Math.round(g.y), g);
          if (!st) return orig(g);
          var occ = {}, anyOcc = false;
          for (var i = 0; i < G.staff.length; i++) {
            var s = G.staff[i];
            if (s.m45Desk) { occ[Math.round(s.x) + ',' + Math.round(s.y)] = 1; anyOcc = true; }
          }
          if (anyOcc) {
            for (var j = 0; j < acc.length; j++) {
              var c = acc[j];
              if (!canWalk(c[0], c[1], g)) continue;
              if (occ[c[0] + ',' + c[1]]) continue;
              var p = bfsPath(st.x, st.y, c[0], c[1], g);
              if (p) { g.frontUid = fd.uid; g.path = p; g.state = 'toFront'; return; }
            }
          }
        } catch (e0) {}
        return orig(g);
      };
    } catch (e) {}
  })();

  /* ---------------- 3) 호텔 로비 BGM ---------------- */
  var m45Bgm = (function () {
    var VOL = 0.32;
    var started = false;
    var unlocked = false;
    var el = null;
    function getEl() { try { return (typeof document !== 'undefined' && document.getElementById) ? document.getElementById('haBgm') : null; } catch (e) { return null; } }
    function isMuted() { try { return (typeof AudioFX !== 'undefined' && AudioFX.isMuted) ? AudioFX.isMuted() : false; } catch (e) { return false; } }
    function ensure() {
      if (!el) el = getEl();
      if (el) { try { el.volume = VOL; el.loop = true; } catch (e) {} }
      return el;
    }
    function play() {
      try {
        if (isMuted()) return;
        var a = ensure();
        if (!a || typeof a.play !== 'function') return;
        if (a.paused === false) return;
        var pr = a.play();
        if (pr && typeof pr.catch === 'function') pr.catch(function () {});
      } catch (e) {}
    }
    function pause() {
      try { var a = ensure(); if (a && typeof a.pause === 'function' && a.paused === false) a.pause(); } catch (e) {}
    }
    function startOnce() {
      if (started) return;
      started = true; unlocked = true;
      play();
    }
    function syncMute() {
      if (isMuted()) pause();
      else if (unlocked) play();
    }
    function onVis() {
      try {
        if (typeof document === 'undefined') return;
        if (document.visibilityState === 'hidden') pause();
        else syncMute();
      } catch (e) {}
    }
    function init() {
      ensure();
      try { if (document && document.addEventListener) { document.addEventListener('pointerdown', startOnce, { once: true }); document.addEventListener('touchstart', startOnce, { once: true }); document.addEventListener('click', startOnce, { once: true }); document.addEventListener('visibilitychange', onVis); } } catch (e0) {}
      try {
        var mb = document.getElementById('muteBtn');
        if (mb && mb.addEventListener) mb.addEventListener('click', function () { try { setTimeout(syncMute, 0); } catch (e) {} });
      } catch (e1) {}
    }
    function info() {
      var a = ensure();
      if (!a) return { exists: false, started: started, unlocked: unlocked, muted: isMuted() };
      var loopAttr = false;
      try { loopAttr = (typeof a.getAttribute === 'function') ? (a.getAttribute('loop') !== null) : !!a.loop; } catch (eA) { loopAttr = !!a.loop; }
      var src = '';
      try { src = a.currentSrc || a.src || (typeof a.getAttribute === 'function' ? (a.getAttribute('src') || '') : ''); } catch (eS) {}
      return { exists: true, loop: !!(a.loop || loopAttr), paused: (a.paused !== false), volume: (typeof a.volume === 'number' ? a.volume : null), muted: isMuted(), started: started, unlocked: unlocked, src: String(src).slice(-40), readyState: (typeof a.readyState === 'number' ? a.readyState : null) };
    }
    try { init(); } catch (eI) {}
    return { play: play, pause: pause, start: startOnce, syncMute: syncMute, info: info, volume: VOL };
  })();

  /* ---------------- 4) QA/디버그 API ---------------- */
  try {
    window.__HA_M45__ = {
      frontVec: m45FrontVec,
      deskCandidates: function () { try { var fd = findFrontDesk(); return fd ? m45DeskCandidates(fd) : []; } catch (e) { return []; } },
      deskPlan: m45DeskPlan,
      reindex: function () { try { reindexInstances(); } catch (e) {} },
      reception: function () {
        return m45ReceptionStaff().map(function (s) {
          return { id: s.id, name: s.name, x: Math.round(s.x * 100) / 100, y: Math.round(s.y * 100) / 100,
            target: s.m45Desk ? [s.m45Desk.x, s.m45Desk.y] : null,
            facing: s.facing ? [s.facing.x, s.facing.y] : null,
            atDesk: !!s.m45AtDesk, pathLen: (s.path || []).length };
        });
      },
      tickInfo: function () { return m45Dbg; },
      bgm: function () { return m45Bgm.info(); },
      bgmMuteSync: function () { m45Bgm.syncMute(); return m45Bgm.info(); },
      bgmStart: function () { m45Bgm.start(); return m45Bgm.info(); }
    };
  } catch (e45) {}
