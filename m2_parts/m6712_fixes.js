
  /* =========================================================================
   * M6.7.12 — 「나홀로 호텔 키우기」
   *   ① 지점 이적 모달 정리 + 4성급 호텔 업그레이드
   *      - 이적하면 대상 호텔이 ★★★★ 4성급 호텔 (1F 입구 회전문 · 프런트 데스크 2배 폭 · 2F~5F 스카이라운지 분위기)
   *      - 나머지(방·시설)는 유저가 직접 짓는다 — 기존 배치·동선·충돌 로직 무변경 (시각 + 체크인 슬롯 +1 시너지)
   *   ② "저장되지 않았어요" — 저장 쓰기 폭주(storm) 수리
   *      - m1 메인 루프의 lastSaveAt 과 v4 m34Save 의 스로틀이 어긋나, 스로틀 대기 중 매 프레임 saveState(false) 호출
   *      - m40 의 saveState 래퍼가 호출마다 ha_m40_off_<slot> 을 localStorage 에 써서 초당 ~46회 쓰기 폭주
   *      - → build_m3 루프 패치(lastSaveAt=ts) + 이 파일의 저장 스로틀/간격 보강 + m40 성공 시에만·5초 간격 쓰기
   *   ③ 1~6단계 미션 로드맵 — 상단 단계 배지(#goalChip) 탭 → 1~5단계(실제 조건·진행도) + 6단계 🏨 호텔 2호점 내기(50,000원)
   *   · 새 저장 키 0 · 기존 저장값 무손실 · city_v2 무접촉
   * ========================================================================= */
  (function () {
    'use strict';
    if (typeof window === 'undefined') return;
    var B = 'M6.7.15';
    var M = window.__HA_M6712__ = window.__HA_M6712__ || {};
    M.build = B;
    M.stats = M.stats || {
      saveCalls: 0, saveOk: 0, saveThrottled: 0, lastOkAt: 0,
      rotateFrames: 0, deskFrames: 0, deskExtended: 0, loungeFrames: 0, loungeWalls: 0,
      roadmapOpens: 0, errorCount: 0
    };
    var ST = M.stats;
    var M38_STAR4_COST = 50000;

    /* ======================================================================
     * 0) 4성급 호텔 판정 (현재 플레이 중인 호텔)
     * ==================================================================== */
    function m6712ActiveSlot() { try { return (window.__HA_M34__ && __HA_M34__.activeSlot) ? __HA_M34__.activeSlot() : null; } catch (e0) { return null; } }
    M.star4On = function () {
      try { if (typeof G !== 'undefined' && G && G.branch && G.branch.star4Upgraded) return true; } catch (e0) {}
      try { var sl = m6712ActiveSlot(); if (sl && sl.star4Upgraded) return true; } catch (e1) {}
      return false;
    };
    M.floorIdx = function () { try { return (window.__HA_M61__ && typeof __HA_M61__.active === 'function') ? (__HA_M61__.active() | 0) : 0; } catch (e0) { return 0; } };
    /* m661 내부 m661SkyOn() 이 이 훅을 본다 — 4성급 호텔의 2F~5F 는 스카이라운지 스카이 모드 */
    window.__HA_M6712_SKY_FLOOR__ = function () { try { return M.star4On() && M.floorIdx() >= 1; } catch (e0) { return false; } };

    /* ======================================================================
     * 1) 저장 쓰기 폭주 수리 (저장되지 않았어요)
     *    - 큰 세이브(슬롯 값 > 150KB)는 자동저장 간격을 6초로 늘려 호스트 부담을 낮춘다 (강제 저장은 즉시)
     *    - 저장 성공 시 마지막 슬롯 크기를 기록해 다음 간격 판단에 쓴다
     * ==================================================================== */
    (function m6712PatchSave() {
      try {
        if (typeof saveState !== 'function') return;
        var prevSave = saveState;
        saveState = function (force) {
          ST.saveCalls++;
          try {
            var now = Date.now();
            var lastAt = (typeof m34LastSaveAt === 'number') ? m34LastSaveAt : 0;
            var big = (M.lastBytes || 0) > 150000;
            if (!force && big && (now - lastAt) < 6000) {
              try { saveDirty = true; } catch (eD) {}
              ST.saveThrottled++;
              return false;
            }
            var r = prevSave(force);
            if (r === true) {
              ST.saveOk++; ST.lastOkAt = now;
              try {
                var sl = m6712ActiveSlot();
                if (sl && sl.buf) M.lastBytes = String(storageGet(m34SlotKey(sl.id, sl.buf)) || '').length;
              } catch (eB) {}
              try { M.lastSaveAt = now; } catch (eA) {}
            }
            return r;
          } catch (e) { ST.errorCount++; try { return prevSave(force); } catch (e2) { return false; } }
        };
      } catch (eP) {}
    })();
    M.saveStats = function () {
      return { calls: ST.saveCalls, ok: ST.saveOk, throttled: ST.saveThrottled, lastOkAt: ST.lastOkAt, lastBytes: M.lastBytes || 0 };
    };
    M.resetStats = function () { ST.saveCalls = 0; ST.saveOk = 0; ST.saveThrottled = 0; ST.rotateFrames = 0; ST.deskFrames = 0; ST.deskExtended = 0; ST.loungeFrames = 0; ST.loungeWalls = 0; ST.roadmapOpens = 0; ST.errorCount = 0; return true; };

    /* ======================================================================
     * 2) 4성급 호텔 — 2F~5F 스카이라운지 분위기 (m661 스카이 비주얼 확장)
     *    · 2F 이상 모든 구역 바닥에 따뜻한 골드 무드 글로우 + 골드 테두리
     *    · 방·로비를 뺀 구역(복도·식당·바·헬스장·댄스홀·스파)은 통유리 벽/난간
     *    · 기존 방·시설 배치, 벽/문/동선 로직은 손대지 않는다 (그리기만 바뀜)
     * ==================================================================== */
    var M661 = (typeof window !== 'undefined') ? window.__HA_M661__ : null;

    function m6712ZoneAt(x, y) {
      try { if (M661 && typeof M661.zoneAt === 'function') return M661.zoneAt(x, y); } catch (e0) {}
      try { if (window.__HA && typeof __HA.zoneAt === 'function') return __HA.zoneAt(x, y); } catch (e1) {}
      return null;
    }
    function m6712LoungeFloorDecor(a) {
      try {
        if (!a || !a.ctx || !a.project || !M661) return;
        var ctx = a.ctx, project = a.project, t = a.t || 0;
        var G0 = (window.__HA && __HA.G) || null; if (!G0 || !G0.zones) return;
        var hr = (typeof M661.hour === 'function') ? M661.hour() : 18;
        var pal = (typeof M661.paletteAt === 'function') ? M661.paletteAt(hr) : { star: 0.5 };
        var glowK = 0.34 + 0.56 * Math.max(0.25, pal.star || 0.25);
        var ppu = (a.cam && a.cam.ppu) ? a.cam.ppu : 60;
        var zs = G0.zones;
        for (var i = 0; i < zs.length; i++) {
          var z = zs[i]; if (!z || z.status !== 'valid') continue;
          if (z.type === 'skylounge') continue; /* 5F 스카이라운지 구역은 m661 기본 연출 사용 */
          var cxp = project((z.x1 + z.x2 + 1) / 2, 0.035, (z.y1 + z.y2 + 1) / 2);
          if (!cxp) continue;
          var rx = Math.max(30, (z.x2 - z.x1 + 1) * 0.62 * ppu), ry = rx * 0.5;
          var wg = ctx.createRadialGradient(cxp.x, cxp.y, 0, cxp.x, cxp.y, rx);
          var pulse = 0.9 + 0.1 * Math.sin(t * 1.7 + i * 1.3);
          wg.addColorStop(0, 'rgba(255,205,128,' + (0.20 * glowK * pulse).toFixed(3) + ')');
          wg.addColorStop(0.55, 'rgba(255,176,96,' + (0.09 * glowK * pulse).toFixed(3) + ')');
          wg.addColorStop(1, 'rgba(255,170,90,0)');
          ctx.save(); ctx.globalCompositeOperation = 'lighter';
          ctx.fillStyle = wg; ctx.beginPath(); ctx.ellipse(cxp.x, cxp.y, rx, ry, 0, 0, Math.PI * 2); ctx.fill();
          ctx.restore();
          /* 골드 트림 테두리 */
          try {
            ctx.save();
            ctx.strokeStyle = 'rgba(255,214,150,' + (0.40 + 0.16 * Math.sin(t * 2.0 + i)).toFixed(3) + ')';
            ctx.lineWidth = 1.3;
            var inset = 0.13;
            var cs = [[z.x1 + inset, z.y1 + inset], [z.x2 + 1 - inset, z.y1 + inset], [z.x2 + 1 - inset, z.y2 + 1 - inset], [z.x1 + inset, z.y2 + 1 - inset]];
            ctx.beginPath();
            for (var c = 0; c < 4; c++) { var cp = project(cs[c][0], 0.035, cs[c][1]); if (c === 0) ctx.moveTo(cp.x, cp.y); else ctx.lineTo(cp.x, cp.y); }
            ctx.closePath(); ctx.stroke();
            ctx.restore();
          } catch (eT) {}
        }
        /* 2F~4F(별도 스카이 구역이 없는 층)도 밤하늘 별 반짝임 한 줌 */
        ST.loungeFrames++;
      } catch (e) { ST.errorCount++; }
    }
    function m6712LoungeWall(a) {
      try {
        if (a.door) return false;
        var x = a.x, y = a.y; if (typeof x !== 'number' || typeof y !== 'number') return false;
        var ctx = a.ctx, pr = a.project;
        var nb = [[0, 1], [0, -1], [1, 0], [-1, 0]];
        var zone = null, zn = null;
        for (var i = 0; i < nb.length; i++) {
          var z = m6712ZoneAt(x + nb[i][0], y + nb[i][1]);
          if (!z) continue;
          if (!zone || z.type === 'skylounge') { zone = z; zn = nb[i]; }
        }
        if (!zone) return false;
        if (zone.type === 'room' || zone.type === 'lobby') return false; /* 방·로비 벽은 기존 유지 */
        var lounge = (zone.type === 'skylounge' || zone.type === 'restaurant' || zone.type === 'bar' || zone.type === 'dancehall' || zone.type === 'spa');
        var isFront = (zn[1] === -1);
        if (M661 && typeof M661.glassWall === 'function' && typeof M661.glassRail === 'function') {
          if (lounge) { if (isFront) M661.glassRail(ctx, pr, x, y, 0.42); else M661.glassWall(ctx, pr, x, y, 0.96); }
          else M661.glassRail(ctx, pr, x, y, 0.34);
        }
        ST.loungeWalls++;
        return true;
      } catch (e) { ST.errorCount++; return false; }
    }
    (function m6712WrapM661() {
      try {
        if (!M661) return;
        if (typeof M661.floorDecor === 'function') {
          var oFD = M661.floorDecor;
          M661.floorDecor = function (a) {
            var r; try { r = oFD(a); } catch (e0) {}
            try { if (window.__HA_M6712_SKY_FLOOR__()) m6712LoungeFloorDecor(a); } catch (e1) {}
            return r;
          };
        }
        if (typeof M661.drawWall === 'function') {
          var oDW = M661.drawWall;
          M661.drawWall = function (a) {
            try { if (window.__HA_M6712_SKY_FLOOR__()) return m6712LoungeWall(a); } catch (e0) {}
            try { return oDW(a); } catch (e1) { return false; }
          };
        }
      } catch (eW) {}
    })();

    /* 3) 4성급 1F 정문 회전문 (M6.7.14) — 로비와 바깥을 잇는 실제 정문 타일을 찾아 문 정중앙에(벽 방향 골드 문틀 · 깊이 정렬 · 확장 추종) */
    var M6714_DOOR_CACHE = { key: '', door: null };
    function m6714FindEntranceDoor() {
      try {
        if (!G || !G.tiles || !G.zones) return null;
        var cols = G.cols | 0, rows = G.rows | 0, NB = [[0, -1], [0, 1], [-1, 0], [1, 0]], i, k, x, y;
        var ex = (G.entry && typeof G.entry.x === 'number') ? G.entry.x : (cols >> 1);
        var ey = (G.entry && typeof G.entry.y === 'number') ? G.entry.y : (rows - 1);
        function outCell(x0, y0) {
          if (x0 < 0 || y0 < 0 || x0 >= cols || y0 >= rows) return false;
          var t = G.tiles[y0][x0]; if (!t || t.wall || t.door) return false;
          var zn = null; try { zn = (typeof zoneAt === 'function') ? zoneAt(x0, y0) : null; } catch (e0) {}
          return !zn;
        }
        function sc(x0, y0, ox, oy) { var vx = ex - x0, vy = ey - y0; return (Math.abs(vx) + Math.abs(vy)) + ((ox * vx + oy * vy) > 0 ? 0 : 1000); }
        var key = cols + 'x' + rows + '|e' + ex + ',' + ey, lobbies = [];
        for (i = 0; i < G.zones.length; i++) { var z0 = G.zones[i]; if (z0 && z0.type === 'lobby') { lobbies.push(z0); key += '|L' + z0.x1 + ',' + z0.y1 + ',' + z0.x2 + ',' + z0.y2; } }
        for (i = 0; i < lobbies.length; i++) { var lz = lobbies[i];
          for (y = lz.y1 - 1; y <= lz.y2 + 1; y++) for (x = lz.x1 - 1; x <= lz.x2 + 1; x++) {
            if (x >= 0 && y >= 0 && x < cols && y < rows && G.tiles[y][x] && G.tiles[y][x].door) key += 'D' + x + ',' + y;
          }
        }
        if (M6714_DOOR_CACHE.key === key) return M6714_DOOR_CACHE.door;
        var best = null, bestScore = 1e9;
        for (i = 0; i < lobbies.length; i++) {
          var lz2 = lobbies[i];
          for (y = lz2.y1 - 1; y <= lz2.y2 + 1; y++) for (x = lz2.x1 - 1; x <= lz2.x2 + 1; x++) {
            if (x < 0 || y < 0 || x >= cols || y >= rows) continue;
            var t = G.tiles[y][x]; if (!t || !t.door) continue;
            for (k = 0; k < 4; k++) {
              var ix = x + NB[k][0], iy = y + NB[k][1];
              if (ix < lz2.x1 || ix > lz2.x2 || iy < lz2.y1 || iy > lz2.y2) continue;
              var ox = -NB[k][0], oy = -NB[k][1];
              if (!outCell(x + ox, y + oy)) continue;
              var s = sc(x, y, ox, oy);
              if (s < bestScore) { bestScore = s; best = { x: x, y: y, horiz: (NB[k][1] !== 0), outX: x + ox, outY: y + oy, outDx: ox, outDy: oy, zoneId: lz2.id || null, source: 'lobby' }; }
            }
          }
        }
        if (!best) {
          for (y = 0; y < rows; y++) for (x = 0; x < cols; x++) {
            var t2 = G.tiles[y][x]; if (!t2 || !t2.door) continue;
            for (k = 0; k < 4; k++) {
              var ox2 = -NB[k][0], oy2 = -NB[k][1];
              if (!outCell(x + ox2, y + oy2)) continue;
              var s2 = sc(x, y, ox2, oy2) + 0.5;
              if (s2 < bestScore) { bestScore = s2; best = { x: x, y: y, horiz: (NB[k][1] !== 0), outX: x + ox2, outY: y + oy2, outDx: ox2, outDy: oy2, zoneId: null, source: 'fallback' }; }
            }
          }
        }
        M6714_DOOR_CACHE = { key: key, door: best };
        return best;
      } catch (e) { return null; }
    }
    M.entranceDoor = m6714FindEntranceDoor;
    function m6712DrawStar4Entrance(a) {
      var ctx = a.ctx, proj = a.project, T = 96 * (a.sc || 1), t = a.t || 0, sx = a.sx, sy = a.sy, horiz = !!a.horiz;
      var syScale = (typeof a.syScale === 'number' && a.syScale > 0) ? a.syScale : 1;
      var wx = a.x + 0.5, wz = a.y + 0.5, ux = horiz ? 1 : 0, uz = horiz ? 0 : 1, nx = horiz ? 0 : 1, nz = horiz ? 1 : 0;
      function WQ(du, dn, wy) { return proj(wx + du * ux + dn * nx, wy, wz + du * uz + dn * nz); }
      function path(pts) { ctx.beginPath(); ctx.moveTo(pts[0].x, pts[0].y); for (var i = 1; i < pts.length; i++) ctx.lineTo(pts[i].x, pts[i].y); ctx.closePath(); }
      function quad(pts, fill, stroke, lw) { path(pts); if (fill) { ctx.fillStyle = fill; ctx.fill(); } if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = lw; ctx.stroke(); } }
      function ln(x1, y1, x2, y2, col, lw) { ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke(); }
      function arcs(x1, y1, qx, qy, x2, y2, col, lw) { ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.beginPath(); ctx.moveTo(x1, y1); ctx.quadraticCurveTo(qx, qy, x2, y2); ctx.stroke(); }
      function ell(x, y, rx0, ry0, fill, col, lw) { ctx.beginPath(); ctx.ellipse(x, y, rx0, ry0, 0, 0, Math.PI * 2); if (fill) { ctx.fillStyle = fill; ctx.fill(); } if (col) { ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.stroke(); } }
      var cx = sx, base = sy + T * 0.03, rx = T * 0.275, ry = rx * 0.62, hh = T * 0.62, topY = base - hh;
      var hp = T * 0.79, pL = WQ(-0.44, 0, 0), pR = WQ(0.44, 0, 0), topM = ((pL.y + pR.y) / 2) - hp;
      ctx.save();
      try {
        if (syScale !== 1) { ctx.translate(cx, sy); ctx.scale(1, syScale); ctx.translate(-cx, -sy); }
        quad([WQ(-0.44, -0.21, 0.03), WQ(0.44, -0.21, 0.03), WQ(0.44, 0.21, 0.03), WQ(-0.44, 0.21, 0.03)], 'rgba(56,46,38,0.55)', 'rgba(228,184,98,0.92)', Math.max(1.2, 0.022 * T));
        quad([WQ(-0.34, -0.14, 0.03), WQ(0.34, -0.14, 0.03), WQ(0.34, 0.14, 0.03), WQ(-0.34, 0.14, 0.03)], null, 'rgba(255,234,172,0.55)', Math.max(0.8, 0.012 * T));
        ctx.lineCap = 'round';
        var posts = [pL, pR], lwPost = Math.max(2.4, 0.075 * T), lwHi = Math.max(1, 0.024 * T);
        for (var pi = 0; pi < 2; pi++) {
          var p = posts[pi];
          ln(p.x, p.y, p.x, p.y - hp, '#c9953a', lwPost);
          ell(p.x, p.y - hp - 0.035 * T, Math.max(1.6, 0.042 * T), Math.max(1.6, 0.042 * T), 'rgba(255,238,180,0.98)');
        }
        ln(pL.x, pL.y - hp, pR.x, pR.y - hp, '#d9a441', Math.max(2.6, 0.07 * T));
        ln(pL.x, pL.y - hp - 0.022 * T, pR.x, pR.y - hp - 0.022 * T, 'rgba(255,236,170,0.95)', lwHi);
        var apexY = topM - 0.17 * T;
        arcs(pL.x, pL.y - hp, cx, apexY, pR.x, pR.y - hp, '#d9a441', Math.max(2.2, 0.055 * T));
        arcs(pL.x, pL.y - hp - 0.02 * T, cx, apexY - 0.02 * T, pR.x, pR.y - hp - 0.02 * T, 'rgba(255,236,170,0.9)', Math.max(0.9, 0.02 * T));
        ell(cx, base, rx, ry, null, 'rgba(255,226,150,0.7)', Math.max(1, 0.03 * T));
        var g = ctx.createLinearGradient(cx, topY, cx, base);
        g.addColorStop(0, 'rgba(222,246,255,0.80)'); g.addColorStop(0.5, 'rgba(150,210,244,0.44)'); g.addColorStop(1, 'rgba(108,170,226,0.60)');
        ctx.beginPath(); ctx.moveTo(cx - rx, topY); ctx.lineTo(cx - rx, base);
        for (var k = 0; k <= 14; k++) { var pba = Math.PI - (k / 14) * Math.PI; ctx.lineTo(cx + Math.cos(pba) * rx, base + Math.sin(pba) * ry); }
        ctx.lineTo(cx + rx, topY); ctx.closePath();
        ctx.fillStyle = g; ctx.fill();
        ctx.strokeStyle = 'rgba(255,236,190,0.96)'; ctx.lineWidth = Math.max(1.2, 0.038 * T); ctx.stroke();
        ell(cx, topY, rx, ry, 'rgba(232,248,255,0.62)', 'rgba(255,240,205,0.95)', Math.max(1, 0.032 * T));
        var a0 = t * 1.9, wings = [];
        for (var w = 0; w < 4; w++) { var wa = a0 + w * Math.PI / 2; wings.push({ ex: cx + Math.cos(wa) * rx * 0.94, eyT: topY + Math.sin(wa) * ry * 0.94, eyB: base + Math.sin(wa) * ry * 0.94, s: Math.sin(wa) }); }
        wings.sort(function (u, v) { return u.s - v.s; });
        for (var wi = 0; wi < 4; wi++) {
          var wg = wings[wi], front = wg.s > 0;
          quad([{ x: cx, y: topY + ry * 0.06 }, { x: wg.ex, y: wg.eyT + ry * 0.06 }, { x: wg.ex, y: wg.eyB + ry * 0.06 }, { x: cx, y: base }],
            front ? 'rgba(214,244,255,0.52)' : 'rgba(170,220,250,0.28)', front ? 'rgba(255,250,232,0.95)' : 'rgba(255,246,220,0.55)', Math.max(1, 0.026 * T));
        }
        ln(cx, topY + ry * 0.06, cx, base, 'rgba(226,176,74,0.95)', Math.max(1.4, 0.046 * T));
        ln(cx - 0.008 * T, topY + ry * 0.06, cx - 0.008 * T, base, 'rgba(255,236,170,0.9)', Math.max(0.7, 0.018 * T));
        ell(cx, topY, Math.max(1.4, 0.05 * T), Math.max(0.9, 0.03 * T), 'rgba(255,232,160,0.96)');
        ST.rotateFrames++;
        M.lastRevolving = { doorX: a.x, doorY: a.y, horiz: horiz, cx: Math.round(cx * 100) / 100, cy: Math.round(base * 100) / 100,
          anchorY: Math.round(sy * 100) / 100, rx: Math.round(rx * 100) / 100, ry: Math.round(ry * 100) / 100, topY: Math.round(topY * 100) / 100,
          frames: ST.rotateFrames | 0, at: Date.now() };
      } catch (eD) { ST.errorCount++; }
      ctx.restore();
      return true;
    }
    window.__HA_M6712_DOOR_DRAW__ = function (a) {
      try {
        if (!a || !M.star4On() || M.floorIdx() !== 0) return false;
        var d = M.entranceDoor();
        if (!d || a.x !== d.x || a.y !== d.y) return false;
        a.horiz = d.horiz;
        return m6712DrawStar4Entrance(a);
      } catch (e) { ST.errorCount++; return false; }
    };
    M.revolvingState = function () {
      var d = null; try { d = M.entranceDoor(); } catch (e) {}
      return { frames: ST.rotateFrames | 0, last: M.lastRevolving || null, door: d ? JSON.parse(JSON.stringify(d)) : null };
    };

    /* 3b) 4성급 입장 환영 토스트 (M6.7.14 #20584) — 상시 라벨 0 · 들어올 때 한 번만 3.5초 */
    var M6714_WELCOME_MS = 3500, WEL = { inGame: false, welcomedSlot: null, show: false, until: 0, lastText: '' };
    ST.welcomes = ST.welcomes | 0; M.welcomeMs = M6714_WELCOME_MS;
    function m6714ShowStar4Welcome(name) {
      try {
        var nm = String(name || '').trim();
        var txt = '★★★★ 4성급 호텔' + (nm ? (' 「' + nm + '」') : '') + ' — 어서 오세요!';
        if (typeof showToast === 'function') {
          showToast(txt);
          /* m612 토스트 스택은 줄당 2초라 1.65초 뒤 같은 문구를 한 번 더 띄워 합쳐(=같은 줄 유지) 약 3.6초 보이게 */
          try { if (WEL.t2) clearTimeout(WEL.t2); WEL.t2 = setTimeout(function () { try { showToast(txt); } catch (e0) {} }, 1650); } catch (e1) {}
        }
        WEL.show = true; WEL.until = Date.now() + M6714_WELCOME_MS; WEL.lastText = txt; ST.welcomes++;
        M.lastWelcome = { at: Date.now(), slotId: WEL.welcomedSlot || null, text: txt, ms: M6714_WELCOME_MS };
        return true;
      } catch (e) { return false; }
    }
    function m6714WelcomeTick() {
      try {
        if (document.hidden) return;
        var intro = false;
        try { intro = (window.__HA_M34__ && typeof __HA_M34__.isIntroOpen === 'function') ? !!__HA_M34__.isIntroOpen() : false; } catch (eI) {}
        if (intro) { WEL.inGame = false; WEL.welcomedSlot = null; return; }
        var sid = null, nm = '';
        try { var sl = (window.__HA_M34__ && typeof __HA_M34__.activeSlot === 'function') ? __HA_M34__.activeSlot() : null; if (sl) { sid = sl.id || null; nm = sl.name || ''; } } catch (eS) {}
        var star4 = false; try { star4 = M.star4On(); } catch (eT) {}
        if (!star4) { WEL.inGame = true; WEL.welcomedSlot = sid; return; }
        if (!WEL.inGame) { WEL.inGame = true; WEL.welcomedSlot = null; }
        if (WEL.welcomedSlot === sid) return;
        WEL.welcomedSlot = sid; m6714ShowStar4Welcome(nm);
      } catch (e) {}
    }
    try { setInterval(m6714WelcomeTick, 320); } catch (eWT) {}
    try { setTimeout(m6714WelcomeTick, 620); } catch (eWT2) {}
    M.showWelcome = m6714ShowStar4Welcome;
    M.welcomeState = function () {
      var el = document.getElementById('toast'), vis = false, tx = '';
      try { tx = el ? (el.textContent || '') : ''; vis = !!(el && el.classList.contains('show') && tx.indexOf('4성급') !== -1); } catch (e) {}
      return { visible: vis, toastText: tx, welcomes: ST.welcomes | 0, last: M.lastWelcome || null, welcomedSlot: WEL.welcomedSlot || null, ms: M6714_WELCOME_MS };
    };

    /* ======================================================================
     * 4) 4성급 호텔 — 1F 프런트 데스크 2배 폭 (시각)
     *    · 원래 2×1 프런트데스크(Lob01) 옆 빈 바닥(벽·가구 없음)에 같은 상판을 한 벌 더 그려 2배 폭으로 보이게
     *    · 양옆이 막혀 있으면 확장 없이 ★★★★ 골드 사인만 — 충돌·경로·벽 변경 0
     * ==================================================================== */
    function m6712DeskCellFree(x, y, selfUid) {
      try {
        if (!G || x < 0 || y < 0 || x >= G.cols || y >= G.rows) return false;
        var t = G.tiles[y][x]; if (!t) return false;
        if (t.wall || t.door) return false;
        if (t.floor === 'grass' || t.floor === 'road') return false;
        var it = (typeof itemAt === 'function') ? itemAt(x, y) : null;
        if (it && it.uid !== selfUid) return false;
        return true;
      } catch (e) { return false; }
    }
    function m6712DrawWideFrontDesk(a) {
      try {
        if (!a || !a.ctx || !a.inst) return;
        var inst = a.inst, sx = a.sx, sy = a.sy, sc = a.sc, ctx = a.ctx, project = a.project;
        var V = window.__HA_VIEW3D__; if (!V || typeof V.frame !== 'function') return;
        var rot = (((inst.rot || 0) % 4) + 4) % 4;
        var sz = (typeof instSize === 'function') ? instSize(inst) : { w: 2, h: 1 };
        var w = sz.w || 2, h = sz.h || 1;
        var alongX = (rot % 2 === 0);
        var len = alongX ? w : h;             /* 긴 축 길이 (2) */
        var ax = inst.x + w / 2, az = inst.y + h / 2;
        var dirs = alongX ? [[1, 0], [-1, 0]] : [[0, 1], [0, -1]];
        var chosen = null;
        for (var d = 0; d < dirs.length; d++) {
          var dx = dirs[d][0], dz = dirs[d][1], ok = true;
          for (var k = 0; k < len; k++) {
            var cxp = alongX ? (dx > 0 ? inst.x + w + k : inst.x - 1 - k) : inst.x + k;
            var cyp = alongX ? inst.y : (dz > 0 ? inst.y + h + k : inst.y - 1 - k);
            if (!m6712DeskCellFree(cxp, cyp, inst.uid)) { ok = false; break; }
          }
          if (ok) { chosen = { dx: dx, dz: dz }; break; }
        }
        var T = 96 * sc;
        if (chosen) {
          var p0 = project(ax, 0, az), p1 = project(ax + chosen.dx * len, 0, az + chosen.dz * len);
          var ddx = p1.x - p0.x, ddy = p1.y - p0.y;
          var baseId = (typeof m34BaseId === 'function') ? m34BaseId(inst.itemId) : inst.itemId;
          var fr = V.frame('item:' + baseId + ':' + rot);
          if (fr) {
            try {
              var f = fr.f;
              ctx.drawImage(fr.im, f[1], f[2], f[3], f[4], sx + ddx - f[5] * sc, sy + ddy - f[6] * sc, f[3] * sc, f[4] * sc);
            } catch (eI) {}
          }
          ST.deskExtended++;
        }
        /* M6.7.14 [#20584] — 프런트 위 '★★★★ 4성급' 상시 텍스트 사인 제거 (2배 폭 상판 연출만 유지) */
        ST.deskFrames++;
      } catch (e) { ST.errorCount++; }
    }
    (function m6712WrapItemDraw() {
      try {
        var D51 = window.__HA_M51_DRAW__;
        if (!D51 || typeof D51.item !== 'function') return;
        var oItem = D51.item;
        D51.item = function (a) {
          var r; try { r = oItem(a); } catch (e0) {}
          try {
            if (a && a.inst && M.star4On() && M.floorIdx() === 0) {
              var bid = (typeof m34BaseId === 'function') ? m34BaseId(a.inst.itemId) : a.inst.itemId;
              if (bid === 'LOB01') m6712DrawWideFrontDesk(a);
            }
          } catch (e1) { ST.errorCount++; }
          return r;
        };
      } catch (eW) {}
    })();

    /* ======================================================================
     * 5) 1~6단계 미션 로드맵 — 상단 단계 배지(#goalChip) 탭으로 연다
     *    1~5단계: 실제 게임 조건(GOAL_COPY + goalProgress) 그대로
     *    6단계: 🏨 호텔 2호점 내기 — 50,000원을 모아 지점 이적으로 4성급 호텔 2호점 오픈
     * ==================================================================== */
    function m6712AnyStar4Hotel() {
      try {
        if (typeof G !== 'undefined' && G && G.branch && G.branch.star4Upgraded) return { ok: true, name: (m6712ActiveSlot() || {}).name || '내 호텔' };
      } catch (e0) {}
      try {
        var all = (typeof m34SlotsAlive === 'function') ? m34SlotsAlive() : [];
        for (var i = 0; i < all.length; i++) {
          var sl = all[i];
          if (sl && sl.star4Upgraded) return { ok: true, name: sl.name || '호텔' };
        }
      } catch (e1) {}
      return { ok: false, name: '' };
    }
    function m6712GoalStatus(i) {
      try {
        var done = (G && G.goals && G.goals.completed) || 0;
        if (done > i) return 'done';
        if (done === i) return 'now';
        return 'locked';
      } catch (e) { return 'locked'; }
    }
    function m6712ProgressLine(i) {
      try {
        var gp = (typeof goalProgress === 'function') ? goalProgress(i) : null;
        if (!gp || !gp.items) return '';
        var parts = [];
        for (var k = 0; k < gp.items.length; k++) {
          var it = gp.items[k]; if (!it) continue;
          var rawLab = String(it.label || '');
          var isX10 = rawLab.indexOf('×10') !== -1;
          var lab = rawLab.replace(' (×10)', '').replace(/^객실 3실 완성$/, '객실 3실').replace(/^로비 완성$/, '로비').replace(/^전 존 운영 \(7종\)$/, '전 시설 운영');
          /* M6.7.13 [뮤즈 #693 P2] — 평판(×10) 진행도는 '평판 44/40' 대신 '평판 4.4/4.0' 소수점 표기 */
          var curTxt = isX10 ? (Number(it.cur) / 10).toFixed(1) : String(it.cur);
          var needTxt = isX10 ? (Number(it.need) / 10).toFixed(1) : String(it.need);
          parts.push((it.ok ? '✅ ' : '▫️ ') + lab + ' ' + curTxt + '/' + needTxt);
        }
        return parts.join(' · ');
      } catch (e) { return ''; }
    }
    function m6712RoadmapHtml() {
      var html = '<div class="m6712-rm">';
      var stageNow = 1; try { stageNow = (typeof cityStage === 'function') ? cityStage() : 1; } catch (e0) {}
      html += '<p class="m6712-rm-lead">호텔을 키우는 6단계 여정 · 지금 <b>' + stageNow + '단계</b></p>';
      var gc = (typeof GOAL_COPY !== 'undefined') ? GOAL_COPY : [];
      for (var i = 0; i < 5; i++) {
        var c = gc[i] || { title: '', cond: '' };
        var stt = m6712GoalStatus(i);
        var badge = stt === 'done' ? '<span class="m6712-rm-badge done">✅ 완료</span>' : (stt === 'now' ? '<span class="m6712-rm-badge now">🔥 진행 중</span>' : '<span class="m6712-rm-badge">🔒 예정</span>');
        html += '<div class="m6712-rm-row ' + stt + '" data-m6712stage="' + (i + 1) + '">' +
          '<span class="m6712-rm-n">' + (i + 1) + '</span>' +
          '<div class="m6712-rm-main"><div class="m6712-rm-title">' + esc((i + 1) + '단계 ' + c.title) + '</div>' +
          '<div class="m6712-rm-cond">' + esc(c.cond || '') + '</div>' +
          (stt === 'now' ? '<div class="m6712-rm-prog">' + esc(m6712ProgressLine(i)) + '</div>' : '') +
          '</div>' + badge + '</div>';
      }
      /* 6단계 — 호텔 2호점 내기 */
      var s4 = m6712AnyStar4Hotel();
      var cash = Math.max(0, Math.floor(Number((typeof G !== 'undefined' && G) ? G.cash : 0) || 0));
      var short = Math.max(0, M38_STAR4_COST - cash);
      /* M6.7.13 [뮤즈 #693 P2] — 잔액 ≥ 50,000원이고 아직 미오픈이면 '✨ 준비 완료' 배지 (5단계 🔒 예정과 헷갈리지 않게) */
      var ready6 = !s4.ok && short <= 0;
      html += '<div class="m6712-rm-row ' + (s4.ok ? 'done' : (ready6 ? 'ready' : 'now')) + '" data-m6712stage="6">' +
        '<span class="m6712-rm-n">6</span>' +
        '<div class="m6712-rm-main"><div class="m6712-rm-title">6단계 🏨 호텔 2호점 내기</div>' +
        '<div class="m6712-rm-cond">50,000원을 모아 [지점 이적]으로 ★★★★ 4성급 호텔 2호점 오픈</div>' +
        (s4.ok ? '<div class="m6712-rm-star4">★★★★ 4성급 호텔 오픈 완료 — 「' + esc(s4.name) + '」</div>'
               : '<div class="m6712-rm-prog" id="m6712Rm6Prog">보유 ' + cash.toLocaleString() + '원 / 50,000원' + (short > 0 ? (' · ▫️ ' + short.toLocaleString() + '원 부족') : '') + '</div>') +
        '</div>' + (s4.ok ? '<span class="m6712-rm-badge done">✅ 완료</span>' : (ready6 ? '<span class="m6712-rm-badge ready">✨ 준비 완료</span>' : '<span class="m6712-rm-badge now">🔥 진행 중</span>')) + '</div>';
      html += '<button type="button" class="m6712-rm-btn" id="m6712RoadmapGo">✈️ 지점 이적 열기</button>';
      if (!s4.ok && short > 0) html += '<div class="m6712-rm-short" id="m6712Rm6Short">💰 4성급 호텔 2호점까지 ' + short.toLocaleString() + '원 더 모으면 돼요</div>';
      html += '</div>';
      return html;
    }
    function m6712BindRoadmap(body) {
      try {
        var btn = body ? body.querySelector('#m6712RoadmapGo') : null;
        if (!btn) return;
        btn.addEventListener('click', function (ev) {
          try { ev.preventDefault(); } catch (e0) {}
          try { closeModal(); } catch (e1) {}
          try { if (window.__HA_M38__ && typeof __HA_M38__.openBranch === 'function') window.__HA_M38__.openBranch(); else if (typeof openModal === 'function') openModal('지점 이적', '<p>지점 이적을 열 수 없어요</p>'); } catch (e2) {}
        });
      } catch (e) {}
    }
    function m6712OpenRoadmap() {
      try {
        ST.roadmapOpens++;
        var html = m6712RoadmapHtml();
        if (typeof openModal === 'function') openModal('🗺️ 1~6단계 미션 로드맵', html, m6712BindRoadmap);
        try { if (typeof AudioFX !== 'undefined' && AudioFX && AudioFX.play) AudioFX.play('tap'); } catch (eA) {}
        M.lastRoadmap = { at: Date.now(), stage: (typeof cityStage === 'function') ? cityStage() : 1 };
        return true;
      } catch (e) { ST.errorCount++; return false; }
    }
    M.openRoadmap = m6712OpenRoadmap;
    M.roadmapHtml = m6712RoadmapHtml;
    M.stageDone6 = function () { return m6712AnyStar4Hotel().ok; };

    (function m6712BindGoalClick() {
      try {
        document.addEventListener('click', function (ev) {
          try {
            var t = ev && ev.target;
            if (!t || !t.closest) return;
            var chip = t.closest('#goalChip');
            if (!chip) return;
            ev.preventDefault();
            m6712OpenRoadmap();
          } catch (e0) {}
        }, false);
        try {
          var gc0 = document.getElementById('goalChip');
          if (gc0) { gc0.setAttribute('role', 'button'); gc0.setAttribute('tabindex', '0'); gc0.setAttribute('aria-label', '1~6단계 미션 로드맵 보기'); gc0.classList.add('m6712-goal-chip-hit'); }
        } catch (e1) {}
      } catch (eB) {}
    })();
  })();
