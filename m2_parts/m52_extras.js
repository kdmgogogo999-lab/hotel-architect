
  /* ==================================================================
   * M5.2 — 착좌·와상 6종 액션 모션 & 살아 있는 디오라마
   *        + 넓어진 객실 세트(1★ 4×4 · 2★ 4×4 · 3★ 5×4) + 반투명 원탭 스탬프
   *        + 세트 구역 2갈래 바(구역 통째로 / 가구 하나씩) + 경제 리밸런싱
   *  (동명님 2026-12-27: "케릭터들 누워서 자는모션 앉아서 쉬는모션 테이블에 앉아서 밥먹는모션
   *   바에서는 앉아서 술마시는모션 PT장은 운동하는모션 이런거 다보여야돼" ·
   *   "모든것들이든 봇들이 즐기는걸 보여줘 보는맛있고 대리만족하게" ·
   *   "기본방이 너무작아서 티비못놓고 다양한거 못놔져" · 경제 리밸런싱 · 세트 2갈래 바)
   *  - 기존 사용자 저장값(이미 지어진 방·코인·세트)은 절대 건드리지 않는다.
   *    새 호텔(G.m52econ)에만 넓은 객실 세트 · 새 가격 곡선 · 액션 포즈 확장이 적용된다.
   * ================================================================== */
  try { if (typeof window !== 'undefined') window.__M52_ACTIVE__ = true; } catch (eM52A) {}

  /* ================================================================
   * 0) 공통 유틸
   * ================================================================ */
  function m52Esc(v) { return (typeof esc === 'function') ? esc(v) : String(v === null || v === undefined ? '' : v); }
  function m52Num(n) { return Math.round(n).toLocaleString(); }
  function m52NumId(g) { try { if (g && typeof g.id === 'number') return g.id; var s = String((g && g.id) || ''); var h = 0; for (var i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) % 100000; return h + (Number(g && g.kindId) || 0); } catch (e) { return 1; } }
  function m52Hash(n) { var x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
  function m52Clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function m52BaseId(itemId) { try { var d = ITEM_BY_ID[itemId]; return (d && d.baseItemId) ? d.baseItemId : itemId; } catch (e) { return itemId; } }
  function m52DefDims(def) {
    var w = 0, h = 0;
    if (def && def.footprint) for (var i = 0; i < def.footprint.length; i++) { var c = def.footprint[i]; if (c[0] + 1 > w) w = c[0] + 1; if (c[1] + 1 > h) h = c[1] + 1; }
    return { w: w || 1, h: h || 1 };
  }
  function m52Rot(inst) { return (((inst && inst.rot) || 0) % 4 + 4) % 4; }
  /* 로컬(0..w0, 0..h0) → 월드 좌표 (inst.x/y + 회전 변환) */
  function m52L2W(inst, lx, lz) {
    var def = ITEM_BY_ID[inst.itemId]; var d = m52DefDims(def); var w0 = d.w, h0 = d.h; var r = m52Rot(inst);
    if (r === 0) return { x: inst.x + lx, z: inst.y + lz };
    if (r === 1) return { x: inst.x + (h0 - lz), z: inst.y + lx };
    if (r === 2) return { x: inst.x + (w0 - lx), z: inst.y + (h0 - lz) };
    return { x: inst.x + lz, z: inst.y + (w0 - lx) };
  }
  function m52L2Wvec(inst, dx, dz) {
    var r = m52Rot(inst);
    if (r === 0) return { x: dx, z: dz };
    if (r === 1) return { x: -dz, z: dx };
    if (r === 2) return { x: -dx, z: -dz };
    return { x: dz, z: -dx };
  }
  function m52DirOf(vx, vz) {
    var a = Math.atan2(vx, vz); var d = Math.round(a / (Math.PI / 4));
    return ((d % 8) + 8) % 8;
  }
  function m52RoundRect(ctx, x, y, w, h, r) {
    r = Math.min(r || 0, w / 2, h / 2);
    if (ctx.roundRect) { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); return; }
    ctx.beginPath();
    ctx.moveTo(x + r, y); ctx.lineTo(x + w - r, y); ctx.quadraticCurveTo(x + w, y, x + w, y + r);
    ctx.lineTo(x + w, y + h - r); ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
    ctx.lineTo(x + r, y + h); ctx.quadraticCurveTo(x, y + h, x, y + h - r);
    ctx.lineTo(x, y + r); ctx.quadraticCurveTo(x, y, x + r, y); ctx.closePath();
  }
  function m52View() { try { return (typeof window !== 'undefined' && window.__HA_VIEW3D__) ? window.__HA_VIEW3D__ : null; } catch (e) { return null; } }
  function m52GuestFrame(g, dir) {
    var V = m52View(); if (!V) return null;
    var key = V.charKey ? V.charKey('guest:' + g.kindId, dir) : ('guest:' + g.kindId + ':' + dir);
    return V.frame ? V.frame(key) : null;
  }
  function m52Has(frame) { return !!(frame && frame.im && frame.f); }
  /* 프레임의 로컬픽셀(px) 기준 머리 위 지점 → 회전된 캔버스 로컬 좌표 */
  function m52RotPt(theta, x, y) { var c = Math.cos(theta), s = Math.sin(theta); return { x: x * c - y * s, y: x * s + y * c }; }

  /* ================================================================
   * 1) 포즈 스펙 (가구별 정확한 앉기/눕기 좌표 · 시선 방향 · 높이)
   * ================================================================ */
  var M52_QUOTES = {
    bed: ['아… 이불이 나를 놓아주질 않네'],
    sofa: ['여기가 내 자리다, 아무도 뺏지 마'],
    table: ['한 입만 더… 아니, 두 입만 더'],
    bar: ['오늘 하루, 이 한 잔으로 정리 완료'],
    gym: ['힘들지만… 몸이 가벼워지는 기분이야!'],
    spa: ['물 위에 둥둥… 세상 근심이 녹는다'],
    pool: ['물 위에 둥둥… 세상 근심이 녹는다'],
    dance: ['이 리듬, 멈출 수가 없어!']
  };
  var M52_PASTEL = [['#ffd9e3', '#ff8fae'], ['#d4efff', '#7fbde8'], ['#e6dcff', '#ab8fe6'], ['#d6f5e0', '#7fcea0'], ['#fff0c4', '#f0c35e']];
  function m52BlanketCols(kindId) { return M52_PASTEL[Math.floor(m52Hash(kindId + 3) * M52_PASTEL.length) % M52_PASTEL.length]; }

  /* 가구별 좌석 로컬 좌표표 (발자국 로컬 0..w0, 0..h0 기준) */
  function m52FurnGeo(base, inst) {
    var def = ITEM_BY_ID[inst.itemId]; var dims = m52DefDims(def); var w0 = dims.w, h0 = dims.h;
    var cx = w0 / 2, cz = h0 / 2;
    var fac = (def && def.m37Facility) ? def.m37Facility : '';
    if (def && def.zoneTags && def.zoneTags.indexOf('bed') !== -1) return null; /* 침대는 m52SpecBed */
    /* M6.7.16 — 4F 댄스홀 전용 가구(DH01 별빛 무대→BAR08 · DH02 네온 플로어→GYM04)는 댄스 포즈로 (DH02가 요가로 그려지던 것 수정) */
    if (def && def.m64fac === 'dancehall') {
      if (base === 'BAR08') return { kind: 'dance', variant: 'stage', wy: 0.0, seats: [{ lx: 1.0, lz: 1.0, fx: 0, fz: 1 }, { lx: 0.68, lz: 1.26, fx: 0, fz: 1 }, { lx: 1.32, lz: 1.26, fx: 0, fz: 1 }], stand: true };
      if (base === 'GYM04') return { kind: 'dance', variant: 'floor', wy: 0.0, seats: [{ lx: 0.5, lz: 1.02, fx: 0, fz: 1 }, { lx: 0.5, lz: 0.72, fx: 0, fz: 1 }], stand: true };
    }

    /* 소파/라운지 */
    if (base === 'LOB03') return { kind: 'sofa', variant: 'sofa', wy: 0.43, seats: [{ lx: cx - 0.42, lz: cz + 0.06, fx: 0, fz: 1 }, { lx: cx + 0.42, lz: cz + 0.06, fx: 0, fz: 1 }] };
    if (base === 'BAR07') return { kind: 'sofa', variant: 'booth', wy: 0.42, seats: [{ lx: 0.62, lz: 0.60, fx: 0, fz: 1 }, { lx: 1.38, lz: 0.60, fx: 0, fz: 1 }, { lx: 0.58, lz: 1.36, fx: 0, fz: -1 }, { lx: 1.42, lz: 1.36, fx: 0, fz: -1 }] };
    if (base === 'SPA07') return { kind: 'sofa', variant: 'chair', wy: 0.43, seats: [{ lx: cx, lz: cz + 0.04, fx: 0, fz: 1 }] };

    /* 바 스툴 */
    if (base === 'BAR02') return { kind: 'bar', variant: 'stool', wy: 0.70, seats: [{ lx: cx, lz: cz - 0.15, fx: 0, fz: 1 }] };

    /* 헬스장 */
    if (base === 'GYM01') return { kind: 'gym', variant: 'run', wy: 0.20, seats: [{ lx: cx, lz: 1.06, fx: 0, fz: -1 }] };
    if (base === 'GYM02') return { kind: 'gym', variant: 'cycle', wy: 0.66, seats: [{ lx: cx, lz: cz - 0.22, fx: 0, fz: -1 }] };
    if (base === 'GYM03') return { kind: 'gym', variant: 'lift', wy: 0.0, seats: [{ lx: w0 / 2, lz: h0 - 0.14, fx: 0, fz: -1 }], stand: true };
    if (base === 'GYM04') return { kind: 'gym', variant: 'yoga', wy: 0.12, seats: [{ lx: 0.5, lz: 1.02, fx: 0, fz: 1 }] };

    /* 스파·수영장 */
    if (base === 'SPA01') return { kind: 'spa', variant: 'massage', lying: true, wy: 0.54, H: { lx: 0.5, lz: 0.36 }, F: { lx: 0.5, lz: 1.80 } };
    if (base === 'SPA02') {
      var kind0 = (fac === 'pool') ? 'pool' : 'spa'; var var0 = (fac === 'pool') ? 'pool' : 'soak';
      var seats0 = [{ lx: 0.60, lz: 0.50, fx: 0, fz: 1, tub: true, rx: 0.40 }, { lx: 1.48, lz: 0.56, fx: 0, fz: 1, tub: true, rx: 0.30 }];
      return { kind: kind0, variant: var0, wy: 0.34, seats: seats0 };
    }
    if (base === 'SPA03') {
      if (fac === 'pool') return { kind: 'pool', variant: 'bigpool', wy: 0.40, seats: [{ lx: 1.0, lz: 1.0, fx: 0, fz: 1, tub: true, rx: 0.62 }, { lx: 0.66, lz: 0.74, fx: 0, fz: 1, tub: true, rx: 0.44 }] };
      return { kind: 'spa', variant: 'sauna', wy: 0.34, seats: [{ lx: 1.0, lz: 1.04, fx: 0, fz: 1, booth: true }] };
    }

    /* 댄스 스테이지 */
    if (fac === 'dance' || base === 'BAR08' || base === 'DAN01' || base === 'DAN02') {
      if (base === 'BAR08') return { kind: 'dance', variant: 'stage', wy: 0.0, seats: [{ lx: 1.0, lz: 1.0, fx: 0, fz: 1 }, { lx: 0.68, lz: 1.26, fx: 0, fz: 1 }, { lx: 1.32, lz: 1.26, fx: 0, fz: 1 }], stand: true };
      if (base === 'GYM04') return { kind: 'dance', variant: 'floor', wy: 0.0, seats: [{ lx: 0.5, lz: 1.02, fx: 0, fz: 1 }, { lx: 0.5, lz: 0.72, fx: 0, fz: 1 }], stand: true };
    }
    return null;
  }

  function m52SpecBed(g, inst) {
    var def = ITEM_BY_ID[inst.itemId]; var d = m52DefDims(def); var w0 = d.w, h0 = d.h;
    var idx = 0;
    if (inst.reserved && inst.reserved.indexOf(g.id) >= 0) idx = inst.reserved.indexOf(g.id);
    var lane = (w0 >= 2) ? ((idx % 2 === 0) ? -0.22 : 0.22) : 0;
    var pr, pf;
    if (h0 >= w0) { pr = { lx: w0 / 2 + lane, lz: 0.22 }; pf = { lx: w0 / 2 + lane, lz: h0 - 0.14 }; }
    else { pr = { lx: 0.22, lz: h0 / 2 + lane }; pf = { lx: w0 - 0.14, lz: h0 / 2 + lane }; }
    var H = m52L2W(inst, pr.lx, pr.lz), F = m52L2W(inst, pf.lx, pf.lz);
    var z = null; try { z = zoneAt(inst.x, inst.y); } catch (e0) {}
    return { kind: 'bed', variant: 'bed', inst: inst, key: 'bed:' + inst.uid + ':' + idx, wy: 0.47, H: H, F: F, seat: idx,
      grade: z ? z.grade : 1, anchor: { x: H.x, z: H.z, wy: 0.86 } };
  }

  function m52SpecTable(g, inst) {
    var base = m52BaseId(inst.itemId); var def = ITEM_BY_ID[inst.itemId]; var d = m52DefDims(def); var w0 = d.w, h0 = d.h;
    var cx = w0 / 2, cz = h0 / 2;
    var seats;
    if (base === 'RES02') seats = [{ lx: cx, lz: cz - 0.42 }, { lx: cx, lz: cz + 0.42 }, { lx: cx - 0.42, lz: cz }, { lx: cx + 0.42, lz: cz }];
    else seats = [{ lx: cx, lz: cz + 0.42 }, { lx: cx, lz: cz - 0.42 }];
    var o = g.m51 || {};
    var si = (typeof o.seat === 'number') ? o.seat : 0;
    var seat = seats[si % seats.length];
    var centerW = m52L2W(inst, cx, cz), seatW = m52L2W(inst, seat.lx, seat.lz);
    var vx = centerW.x - seatW.x, vz = centerW.z - seatW.z;
    var vl = Math.hypot(vx, vz) || 1;
    var z = null; try { z = zoneAt(inst.x, inst.y); } catch (e1) {}
    return { kind: 'table', variant: base, inst: inst, key: 'table:' + inst.uid + ':' + si, seat: si,
      wx: seatW.x, wz: seatW.z, wy: 0.43, dir: m52DirOf(vx / vl, vz / vl), fx: vx / vl, fz: vz / vl,
      cxw: centerW.x, czw: centerW.z, grade: z ? z.grade : 1,
      anchor: { x: seatW.x, z: seatW.z, wy: 0.98 } };
  }

  /* 서비스 이용(바·스파·헬스·수영장·댄스) 손님 포즈 스펙 */
  function m52SpecService(g, inst) {
    var base = m52BaseId(inst.itemId);
    var geo = m52FurnGeo(base, inst);
    if (!geo) return null;
    if (geo.lying) {
      var H = m52L2W(inst, geo.H.lx, geo.H.lz), F = m52L2W(inst, geo.F.lx, geo.F.lz);
      return { kind: geo.kind, variant: geo.variant, inst: inst, key: geo.kind + ':' + inst.uid, wy: geo.wy, H: H, F: F, seat: 0, grade: 1,
        anchor: { x: H.x, z: H.z, wy: geo.wy + 0.42 } };
    }
    var ri = (inst.reserved && inst.reserved.indexOf(g.id) >= 0) ? inst.reserved.indexOf(g.id) : 0;
    var seat = geo.seats[ri % geo.seats.length];
    var W = m52L2W(inst, seat.lx, seat.lz);
    var fx = seat.fx || 0, fz = seat.fz || 1;
    /* 바 스툴: 같은 구역의 바카운터(BAR01)를 바라보게 */
    if (geo.kind === 'bar') {
      var cnt = null;
      try {
        var z = zoneAt(inst.x, inst.y);
        if (z) for (var i = 0; i < G.instances.length; i++) {
          var it = G.instances[i]; if (it.uid === inst.uid) continue;
          if (it.x < z.x1 || it.x > z.x2 || it.y < z.y1 || it.y > z.y2) continue;
          if (m52BaseId(it.itemId) === 'BAR01') { cnt = it; break; }
        }
      } catch (e0) {}
      if (cnt) {
        var sz = instSize(cnt); var cw = { x: cnt.x + sz.w / 2, z: cnt.y + sz.h / 2 };
        var dvx = cw.x - W.x, dvz = cw.z - W.z; var dl = Math.hypot(dvx, dvz) || 1;
        fx = dvx / dl; fz = dvz / dl;
      } else { var lv = m52L2Wvec(inst, fx, fz); fx = lv.x; fz = lv.z; }
    } else {
      var lv2 = m52L2Wvec(inst, fx, fz); fx = lv2.x; fz = lv2.z;
    }
    var dir = m52DirOf(fx, fz);
    var z2 = null; try { z2 = zoneAt(inst.x, inst.y); } catch (e1) {}
    return { kind: geo.kind, variant: geo.variant, inst: inst, base: base, key: geo.kind + ':' + inst.uid + ':' + (ri % geo.seats.length), seat: ri,
      wx: W.x, wz: W.z, wy: geo.wy, dir: dir, fx: fx, fz: fz, stand: !!geo.stand,
      tub: !!seat.tub, rx: seat.rx || 0.36, booth: !!seat.booth, grade: z2 ? z2.grade : 1,
      anchor: { x: W.x, z: W.z, wy: geo.wy + 0.72 } };
  }

  function m52PoseSpec(g) {
    if (!g || !G) return null;
    try {
      if (g.m51 && g.m51.phase && g.m51.phase !== 'walk' && g.m51.tableUid) {
        var tbl = instByUid(g.m51.tableUid);
        if (tbl) return m52SpecTable(g, tbl);
      }
      if (g.state === 'inRoom' && g.roomUid) {
        var rb = instByUid(g.roomUid);
        if (rb) { var d = ITEM_BY_ID[rb.itemId]; if (d && d.zoneTags && d.zoneTags.indexOf('bed') !== -1) return m52SpecBed(g, rb); }
      }
      if ((g.state === 'waitServe' || g.state === 'using') && g.serviceUid) {
        var sv = instByUid(g.serviceUid);
        if (sv) return m52SpecService(g, sv);
      }
    } catch (e0) {}
    return null;
  }

  /* ================================================================
   * 2) 프레임별 포즈 캐시 + 반응 말풍선(착석 1회 + 20~30초 1회)
   * ================================================================ */
  var m52PoseStates = {};      /* gid → { key, t0, gtime, nextAt, kind, wx, wz, wy, dir, kindId, exited } */
  var m52ExitFx = [];          /* { kind, wx, wz, wy, at, kindId } */
  var m52Frame = { t: -1, byInst: {}, byGid: {}, list: [], lobbyAssign: null };
  var m52LoopSofaCount = {};

  function m52BuildFrame(t) {
    if (m52Frame.t === t) return m52Frame;
    var byInst = {}, byGid = {}, list = [];
    var seen = {};
    if (typeof G !== 'undefined' && G && G.guests) {
      /* 로비 대기 손님 → 로비 대기소파(LOB03) 힐링 착석(시각 연출, 이동 로직 무변경) */
      var sofas = null;
      for (var i = 0; i < G.guests.length; i++) {
        var g = G.guests[i];
        if (!g) continue;
        /* M6.6 [동명님 #14925] — 다른 층 손님의 포즈·💤 오버레이가 현재 층에 둥둥 뜨지 않게(층 불일치 0) */
        try { if (window.__HA_M61__ && typeof window.__HA_M61__.isOnActive === 'function' && !__HA_M61__.isOnActive(g)) continue; } catch (eFl52) {}
        var spec = m52PoseSpec(g);
        if (!spec && g.state === 'waitFront') {
          if (!sofas) {
            sofas = [];
            for (var z = 0; z < G.zones.length; z++) {
              var zn = G.zones[z]; if (zn.type !== 'lobby' || zn.status !== 'valid') continue;
              for (var k = 0; k < G.instances.length; k++) {
                var it = G.instances[k];
                if (it.x < zn.x1 || it.x > zn.x2 || it.y < zn.y1 || it.y > zn.y2) continue;
                if (m52BaseId(it.itemId) !== 'LOB03') continue;
                if (it.state !== 'ready' && it.state !== 'in_use') continue;
                var def = ITEM_BY_ID[it.itemId];
                sofas.push({ inst: it, cap: Math.max(1, (def && def.capacity) || 2), used: 0 });
              }
            }
          }
          for (var s = 0; s < sofas.length; s++) {
            if (sofas[s].used < sofas[s].cap) {
              var sf = sofas[s]; var base0 = 'LOB03';
              var geo0 = m52FurnGeo(base0, sf.inst);
              var seat0 = geo0.seats[sf.used % geo0.seats.length];
              sf.used++;
              var W0 = m52L2W(sf.inst, seat0.lx, seat0.lz);
              var lv0 = m52L2Wvec(sf.inst, seat0.fx || 0, seat0.fz || 1);
              spec = { kind: 'sofa', variant: 'lounge', inst: sf.inst, key: 'sofa:' + sf.inst.uid + ':' + ((sf.used - 1) % geo0.seats.length),
                seat: sf.used - 1, wx: W0.x, wz: W0.z, wy: geo0.wy, dir: m52DirOf(lv0.x, lv0.z), fx: lv0.x, fz: lv0.z, grade: 2,
                anchor: { x: W0.x, z: W0.z, wy: geo0.wy + 0.72 } };
              break;
            }
          }
        }
        if (!spec) continue;
        spec.g = g; spec.gid = g.id;
        byGid[g.id] = spec; list.push(spec);
        var arr = byInst[spec.inst.uid]; if (!arr) { arr = []; byInst[spec.inst.uid] = arr; }
        arr.push(spec);
        seen[g.id] = 1;

        /* 포즈 상태(진입 3단계 + 말풍선 쿨다운) */
        var ps = m52PoseStates[g.id];
        var gt = (typeof G.gameTime === 'number') ? G.gameTime : 0;
        if (!ps || ps.key !== spec.key || ps.instUid !== spec.inst.uid) {
          var h = m52Hash(m52NumId(g) * 3 + 1);
          ps = m52PoseStates[g.id] = { key: spec.key, instUid: spec.inst.uid, t0: t, kind: spec.kind, gtime: gt,
            nextAt: gt + 20 + h * 10, wx: spec.anchor.x, wz: spec.anchor.z, wy: spec.anchor.wy, dir: spec.dir || 0, kindId: g.kindId, saidAt: -1 };
          /* 착석 1회 반응 말풍선 */
          m52SayPose(g, spec, ps);
        } else {
          ps.wx = spec.anchor.x; ps.wz = spec.anchor.z; ps.wy = spec.anchor.wy; ps.dir = spec.dir || ps.dir;
          if (gt >= ps.nextAt && (!g.bubbleT || g.bubbleT < 0.15)) {
            m52SayPose(g, spec, ps);
            var h2 = m52Hash(m52NumId(g) * 7 + gt);
            ps.nextAt = gt + 20 + h2 * 10;
          }
        }
        spec.t0 = ps.t0; spec.phaseT = Math.max(0, t - ps.t0);
      }
      /* 끝난 포즈 → 일어나기/기상 효과 */
      for (var gid in m52PoseStates) {
        if (seen[gid]) continue;
        var old = m52PoseStates[gid];
        m52ExitFx.push({ kind: old.kind, wx: old.wx, wz: old.wz, wy: old.wy, dir: old.dir, kindId: old.kindId, at: t });
        delete m52PoseStates[gid];
      }
    }
    /* 0.8초 지난 기상 효과 제거 */
    for (var e = m52ExitFx.length - 1; e >= 0; e--) if (t - m52ExitFx[e].at > 0.9) m52ExitFx.splice(e, 1);
    if (m52ExitFx.length > 24) m52ExitFx.splice(0, m52ExitFx.length - 24);
    m52Frame = { t: t, byInst: byInst, byGid: byGid, list: list };
    return m52Frame;
  }

  function m52SayPose(g, spec, ps) {
    try {
      /* M6.0 — 2인 파티 침대 대사는 커플/친구 전용 대사로 대체 */
      if (typeof m60SayPose === 'function' && m60SayPose(g, spec, ps)) return;
      if (g.bubbleT && g.bubbleT > 1.4) return;   /* 방금 다른 말풍선(주문 등)이 떴으면 양보 */
      var arr = M52_QUOTES[spec.kind];
      if (!arr || !arr.length) return;
      var i = (ps.saidAt < 0) ? 0 : 1;
      g.bubble = arr[i % arr.length]; g.bubbleT = 2.8;
      ps.saidAt = i;
    } catch (e0) {}
  }

  /* m3_view 훅: 포즈 중인 손님은 서 있는 스프라이트를 숨긴다 */
  function m52CharSkip(o, t) {
    if (!o || o.kind !== 'guest') return false;
    try { var fr = m52BuildFrame(t); return !!fr.byGid[o.id]; } catch (e) { return false; }
  }
  /* m3_view 훅: 게이지/말풍선 앵커를 포즈 위치로 */
  function m52Anchor(g, t) {
    try {
      var fr = m52BuildFrame(t); var sp = fr.byGid[g.id]; if (!sp) return null;
      var V = m52View(); if (!V || !V.project) return null;
      var an = sp.anchor;
      return { head: V.project(an.x, an.wy, an.z), gauge: V.project(an.x, an.wy + 0.30, an.z) };
    } catch (e) { return null; }
  }

  /* ================================================================
   * 3) 그리기 — 착좌(클리핑 한 상반신) · 와상(회전 눕기+베개+이불) · 운동 · 물놀이
   * ================================================================ */
  function m52Sc(a) { return a.cam.ppu / 96; }

  /* 착석: 하체를 좌석선 아래로 클리핑한 상반신을 좌석에 앉힌다 */
  function m52DrawSeated(a, sp, opt) {
    opt = opt || {};
    var ctx = a.ctx, ppu = a.cam.ppu, sc = ppu / 96;
    var fr = m52GuestFrame(sp.g, sp.dir); if (!m52Has(fr)) return null;
    var im = fr.im, f = fr.f;
    var ek = m52Clamp(sp.phaseT / 0.34, 0, 1); ek = 1 - Math.pow(1 - ek, 2);
    var s = (opt.scale || 0.84) * (0.82 + 0.18 * ek);
    var sc2 = sc * s;
    var seatSrc = opt.seatSrc || 76;
    var bob = opt.bob || 0;
    var p = a.project(sp.wx, sp.wy + bob - (1 - ek) * 0.10, sp.wz);
    var dx = p.x - f[5] * sc2, dy = p.y - seatSrc * sc2;
    ctx.save();
    if (opt.cushion) {
      var cw = ppu * 0.27, ch = ppu * 0.10;
      ctx.fillStyle = opt.cushion; ctx.globalAlpha = 0.92;
      ctx.beginPath(); ctx.ellipse(p.x, p.y + ppu * 0.03, cw, ch, 0, 0, Math.PI * 2); ctx.fill();
      ctx.globalAlpha = 1;
    }
    if (opt.tilt) { ctx.translate(p.x, p.y); ctx.rotate(opt.tilt); ctx.translate(-p.x, -p.y); }
    ctx.drawImage(im, f[1], f[2], f[3], seatSrc, dx, dy, f[3] * sc2, seatSrc * sc2);
    ctx.restore();
    return { x: p.x, y: p.y, headX: p.x, headY: dy + 4 * sc };
  }

  /* 서기(운동·댄스): 전체 스프라이트를 발 위치에 */
  function m52DrawStanding(a, sp, opt) {
    opt = opt || {};
    var ctx = a.ctx, ppu = a.cam.ppu, sc = ppu / 96;
    var fr = m52GuestFrame(sp.g, sp.dir); if (!m52Has(fr)) return null;
    var im = fr.im, f = fr.f;
    var ek = m52Clamp(sp.phaseT / 0.34, 0, 1); ek = 1 - Math.pow(1 - ek, 2);
    var s = (opt.scale || 0.96) * (0.84 + 0.16 * ek);
    var sc2 = sc * s;
    var p = a.project(sp.wx, sp.wy + (opt.bob || 0), sp.wz);
    ctx.save();
    if (opt.tilt) { ctx.translate(p.x, p.y); ctx.rotate(opt.tilt); ctx.translate(-p.x, -p.y); }
    ctx.drawImage(im, f[1], f[2], f[3], f[4], p.x - f[5] * sc2, p.y - f[6] * sc2, f[3] * sc2, f[4] * sc2);
    ctx.restore();
    return { x: p.x, y: p.y, headX: p.x, headY: p.y - f[6] * sc2 + 6 * sc };
  }

  /* 와상: 침대 축(머리 H → 발 F)을 따라 회전 눕기 + 베개 + 이불 */
  function m52DrawLying(a, sp, opt) {
    opt = opt || {};
    var ctx = a.ctx, ppu = a.cam.ppu, sc = ppu / 96;
    var fr = m52GuestFrame(sp.g, opt.faceDir === undefined ? 2 : opt.faceDir); if (!m52Has(fr)) return null;
    var im = fr.im, f = fr.f;
    var ek = m52Clamp(sp.phaseT / 0.38, 0, 1); ek = 1 - Math.pow(1 - ek, 2);
    var k = (opt.scale || 1.20) * (0.88 + 0.12 * ek);
    var sc2 = sc * k;
    var dw = f[3] * sc2, dh = f[4] * sc2;
    var pH = a.project(sp.H.x, sp.wy, sp.H.z);
    var pF = a.project(sp.F.x, sp.wy, sp.F.z);
    var breath = opt.breath || 0;
    var mid = { x: (pH.x + pF.x) / 2, y: (pH.y + pF.y) / 2 };
    var theta = Math.atan2(pH.y - pF.y, pH.x - pF.x) + Math.PI / 2;
    var bobPx = breath * ppu * 0.9;
    ctx.save();
    ctx.translate(mid.x, mid.y + (1 - ek) * 3); ctx.rotate(theta);
    ctx.scale(1 + breath * 0.012, 1 + breath * 0.022);
    /* 베개 (머리 아래) */
    if (opt.pillow !== false) {
      var pw = dw * 0.84, ph = dh * 0.25;
      ctx.fillStyle = '#fff7ea';
      m52RoundRect(ctx, -pw / 2, -dh * 0.535, pw, ph, ph * 0.46); ctx.fill();
      ctx.strokeStyle = 'rgba(196,164,124,0.6)'; ctx.lineWidth = Math.max(1, ppu * 0.016); ctx.stroke();
    }
    /* 손님 (머리가 위 = -y) */
    ctx.drawImage(im, f[1], f[2], f[3], f[4], -dw / 2, -dh * 0.50 - bobPx * 0.2, dw, dh);
    /* 이불 (가슴 아래부터 발까지 덮음) */
    if (opt.blanket !== false) {
      var bc = opt.blanketCols || ['#ffd9e3', '#ff8fae'];
      var bw = dw * 1.04, bh = dh * 0.62;
      var by = -dh * 0.03;
      ctx.fillStyle = bc[0];
      m52RoundRect(ctx, -bw / 2, by, bw, bh, dh * 0.09); ctx.fill();
      /* 접힌 이불 윗단 */
      ctx.fillStyle = '#fff8ee'; ctx.globalAlpha = 0.92;
      m52RoundRect(ctx, -bw / 2, by, bw, dh * 0.12, dh * 0.06); ctx.fill();
      ctx.globalAlpha = 1;
      /* 무늬 점 */
      ctx.fillStyle = bc[1]; ctx.globalAlpha = 0.55;
      for (var q = 0; q < 5; q++) {
        var dxq = -bw * 0.34 + q * bw * 0.17, dyq = by + dh * (0.22 + (q % 2) * 0.14);
        ctx.beginPath(); ctx.arc(dxq, dyq, Math.max(1.2, ppu * 0.026), 0, Math.PI * 2); ctx.fill();
      }
      ctx.globalAlpha = 1;
      ctx.strokeStyle = bc[1]; ctx.globalAlpha = 0.75; ctx.lineWidth = Math.max(1, ppu * 0.018);
      m52RoundRect(ctx, -bw / 2, by, bw, bh, dh * 0.09); ctx.stroke();
      ctx.globalAlpha = 1;
    } else if (opt.towel) {
      /* 마사지 타월 */
      ctx.fillStyle = '#fffaf0'; ctx.globalAlpha = 0.95;
      m52RoundRect(ctx, -dw * 0.44, dh * 0.10, dw * 0.88, dh * 0.22, dh * 0.06); ctx.fill();
      ctx.globalAlpha = 1;
    }
    ctx.restore();
    /* 머리 위/화면 앵커 */
    var hoff = m52RotPt(theta, 0, -dh * 0.44);
    return { x: mid.x, y: mid.y, headX: mid.x + hoff.x, headY: mid.y + hoff.y, theta: theta, dw: dw, dh: dh };
  }

  /* 작은 스팀(모락모락) */
  function m52Steam(a, x, y, t, phase, n, h, alpha) {
    var ctx = a.ctx; n = n || 2; h = h || a.cam.ppu * 0.26; alpha = alpha === undefined ? 0.55 : alpha;
    ctx.save();
    ctx.strokeStyle = 'rgba(255,255,255,' + alpha + ')'; ctx.lineWidth = Math.max(1.2, a.cam.ppu * 0.032); ctx.lineCap = 'round';
    for (var i = 0; i < n; i++) {
      var ph = ((t * 0.55 + phase + i * 0.37) % 1);
      var a2 = Math.sin(ph * Math.PI) * alpha;
      if (a2 <= 0.02) continue;
      var sx = x + (i - (n - 1) / 2) * a.cam.ppu * 0.09 + Math.sin(t * 2 + i * 2 + phase * 5) * a.cam.ppu * 0.03;
      var sy = y - ph * h;
      ctx.globalAlpha = a2;
      ctx.beginPath(); ctx.moveTo(sx, sy);
      ctx.quadraticCurveTo(sx + Math.sin(t * 3 + i) * a.cam.ppu * 0.04, sy - h * 0.12, sx, sy - h * 0.24);
      ctx.stroke();
    }
    ctx.restore();
  }

  /* ================================================================
   * 4) 가구별 포즈 드로잉 (m3_view item 훅에서 호출됨)
   * ================================================================ */
  function m52DrawPose(a, sp) {
    var t = a.t, ppu = a.cam.ppu, ctx = a.ctx;
    var g = sp.g;
    if (sp.kind === 'bed') {
      var breathe = Math.sin(t * (Math.PI * 2 / 1.8) + m52NumId(g) * 0.37);
      /* M6.0 — 2인 파티(퀸 공유 이불/트윈 각자 이불·포즈) 전용 씬 우선 */
      if (typeof m60DrawBedScene === 'function' && m60DrawBedScene(a, sp, breathe)) return;
      /* M5.4 — 아이소메트릭 이불·베개 드로잉(아틀라스 재굽기 0) */
      if (typeof m54DrawBedScene === 'function') { m54DrawBedScene(a, sp, breathe); return; }
      var cols = m52BlanketCols(g.kindId);
      m52DrawLying(a, sp, { pillow: true, blanket: true, blanketCols: cols, breath: breathe, faceDir: 2 });
      return;
    }
    if (sp.kind === 'table') {
      var ph = m52Hash(m52NumId(g) * 5 + 2) * 6.28;
      var o = g.m51 || {};
      var eating = (o.phase === 'eat' || g.state === 'using');
      var nod = Math.sin(t * (eating ? 4.4 : 1.6) + ph) * (eating ? 0.055 : 0.03);
      var sw = eating ? Math.sin(t * 2.2 + ph) * 0.012 : 0;
      var r = m52DrawSeated(a, sp, { scale: 0.84, tilt: nod, bob: sw, cushion: 'rgba(255,246,225,0.9)' });
      if (r) {
        /* 숟가락 접시↔입 왕복 (먹는 중) */
        if (eating) {
          var bowl = a.project(sp.cxw, 0.60, sp.czw);
          var mouth = { x: r.x + sp.fx * ppu * 0.10, y: r.y - ppu * 0.42 };
          var k = (Math.sin(t * 3.6 + ph) + 1) / 2;
          var spx = bowl.x + (mouth.x - bowl.x) * k, spy = bowl.y + (mouth.y - bowl.y) * k - Math.sin(k * Math.PI) * ppu * 0.06;
          ctx.save();
          ctx.strokeStyle = '#b98954'; ctx.lineWidth = Math.max(1.4, ppu * 0.028); ctx.lineCap = 'round';
          ctx.beginPath(); ctx.moveTo(spx, spy); ctx.lineTo(spx + ppu * 0.07, spy + ppu * 0.05); ctx.stroke();
          ctx.fillStyle = '#fff3d6'; ctx.beginPath(); ctx.arc(spx, spy, Math.max(1.5, ppu * 0.030), 0, Math.PI * 2); ctx.fill();
          ctx.restore();
          /* 접시 위 김 모락모락 */
          m52Steam(a, bowl.x, bowl.y - ppu * 0.04, t, ph, 3, ppu * 0.28, 0.6);
        }
      }
      return;
    }
    if (sp.kind === 'bar') {
      var phb = m52Hash(m52NumId(g) * 7 + 1) * 6.28;
      var sway = Math.sin(t * 1.8 + phb) * 0.035;
      var r2 = m52DrawSeated(a, sp, { scale: 0.84, tilt: sway, cushion: 'rgba(255,236,228,0.9)' });
      if (r2) {
        /* 컵 들기/기울이기 */
        var lift = Math.abs(Math.sin(t * 2.1 + phb));
        var gp = a.project(sp.wx + sp.fx * 0.16, sp.wy + 0.30 + lift * 0.12, sp.wz + sp.fz * 0.16);
        ctx.save();
        ctx.translate(gp.x, gp.y); ctx.rotate(-0.25 * Math.cos(t * 2.1 + phb) - 0.15);
        var gg = ppu * 0.085;
        ctx.fillStyle = 'rgba(255,255,255,0.85)'; ctx.strokeStyle = '#8a5a6a'; ctx.lineWidth = Math.max(1, ppu * 0.018);
        ctx.beginPath(); ctx.moveTo(-gg, -gg * 0.9); ctx.lineTo(gg, -gg * 0.9); ctx.lineTo(0, gg * 0.35); ctx.closePath(); ctx.fill(); ctx.stroke();
        ctx.fillStyle = '#ff9db5'; ctx.beginPath(); ctx.moveTo(-gg * 0.72, -gg * 0.45); ctx.lineTo(gg * 0.72, -gg * 0.45); ctx.lineTo(0, gg * 0.28); ctx.closePath(); ctx.fill();
        ctx.beginPath(); ctx.moveTo(0, gg * 0.35); ctx.lineTo(0, gg * 1.0); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(-gg * 0.5, gg * 1.0); ctx.lineTo(gg * 0.5, gg * 1.0); ctx.stroke();
        ctx.restore();
        /* 발 까딱 */
        var ft = Math.sin(t * 5 + phb) * 0.5 + 0.5;
        ctx.save(); ctx.fillStyle = '#5a4636'; ctx.globalAlpha = 0.85;
        ctx.beginPath(); ctx.ellipse(r2.x - ppu * 0.16, r2.y + ppu * 0.06 + ft * ppu * 0.035, ppu * 0.055, ppu * 0.028, -0.2, 0, Math.PI * 2); ctx.fill();
        ctx.restore();
      }
      return;
    }
    if (sp.kind === 'sofa') {
      var phs = m52Hash(m52NumId(g) * 9 + 4) * 6.28;
      var sw2 = Math.sin(t * 1.35 + phs) * 0.04;
      var r3 = m52DrawSeated(a, sp, { scale: 0.84, tilt: sw2, cushion: 'rgba(255,244,210,0.95)' });
      if (r3) {
        /* 머그컵 + 따뜻한 김 */
        var mp = a.project(sp.wx + sp.fx * 0.15, sp.wy + 0.28, sp.wz + sp.fz * 0.15);
        ctx.save();
        var mw = ppu * 0.075, mh = ppu * 0.085;
        ctx.fillStyle = '#fff8ee'; ctx.strokeStyle = '#b98860'; ctx.lineWidth = Math.max(1, ppu * 0.016);
        m52RoundRect(ctx, mp.x - mw / 2, mp.y - mh, mw, mh, mw * 0.22); ctx.fill(); ctx.stroke();
        ctx.beginPath(); ctx.arc(mp.x + mw / 2 + mw * 0.15, mp.y - mh * 0.5, mw * 0.28, -1.2, 1.2); ctx.stroke();
        ctx.restore();
        m52Steam(a, mp.x, mp.y - mh - ppu * 0.02, t, phs, 2, ppu * 0.22, 0.55);
      }
      return;
    }
    if (sp.kind === 'gym') {
      var phg = m52Hash(m52NumId(g) * 11 + 3) * 6.28;
      if (sp.variant === 'run') {
        var bounce = Math.abs(Math.sin(t * 9 + phg)) * 0.075;
        var r4 = m52DrawStanding(a, sp, { scale: 0.95, bob: bounce, tilt: -0.07 + Math.sin(t * 9 + phg) * 0.03 });
        if (r4) {
          /* 벨트 흐름 + 속도선 */
          var bp = a.project(sp.wx, 0.22, sp.wz + 0.28);
          ctx.save(); ctx.strokeStyle = 'rgba(255,255,255,0.55)'; ctx.lineWidth = Math.max(1.2, ppu * 0.03); ctx.lineCap = 'round';
          for (var i2 = 0; i2 < 3; i2++) {
            var off = ((t * 1.6 + i2 * 0.33) % 1);
            ctx.globalAlpha = 0.55 * (1 - off);
            ctx.beginPath(); ctx.moveTo(bp.x + (i2 - 1) * ppu * 0.12, bp.y + ppu * 0.02 + off * ppu * 0.1);
            ctx.lineTo(bp.x + (i2 - 1) * ppu * 0.12, bp.y + ppu * 0.02 + off * ppu * 0.1 - ppu * 0.09); ctx.stroke();
          }
          ctx.restore();
        }
      } else if (sp.variant === 'cycle') {
        var b2 = Math.abs(Math.sin(t * 7.5 + phg)) * 0.035;
        m52DrawSeated(a, sp, { scale: 0.84, bob: b2, tilt: Math.sin(t * 3.6 + phg) * 0.05, cushion: 'rgba(240,225,230,0.9)' });
      } else if (sp.variant === 'lift') {
        var b3 = Math.abs(Math.sin(t * 3.0 + phg)) * 0.025;
        var r5 = m52DrawStanding(a, sp, { scale: 0.94, bob: b3, tilt: 0.02 });
        if (r5) {
          /* 덤벨 컬 (팔 들기 반복) */
          var up = Math.abs(Math.sin(t * 2.8 + phg));
          var hp = { x: r5.x + ppu * 0.16, y: r5.y - ppu * (0.42 + up * 0.18) };
          ctx.save(); ctx.translate(hp.x, hp.y); ctx.rotate(-0.25);
          ctx.fillStyle = '#4a4038';
          ctx.beginPath(); ctx.arc(-ppu * 0.055, 0, ppu * 0.045, 0, Math.PI * 2); ctx.fill();
          ctx.beginPath(); ctx.arc(ppu * 0.055, 0, ppu * 0.045, 0, Math.PI * 2); ctx.fill();
          ctx.fillRect(-ppu * 0.055, -ppu * 0.016, ppu * 0.11, ppu * 0.032);
          ctx.restore();
        }
      } else { /* yoga */
        var sw4 = Math.sin(t * 1.2 + phg) * 0.07;
        var stretch = 0.012 * Math.sin(t * 1.2 + phg + 1);
        m52DrawSeated(a, sp, { scale: 0.80, tilt: sw4, bob: stretch, cushion: 'rgba(210,244,225,0.9)', seatSrc: 70 });
      }
      return;
    }
    if (sp.kind === 'spa' || sp.kind === 'pool') {
      var phw = m52Hash(m52NumId(g) * 13 + 5) * 6.28;
      var isPool = (sp.kind === 'pool');
      if (sp.variant === 'massage') {
        var br = Math.sin(t * 1.5 + phw);
        m52DrawLying(a, sp, { pillow: true, blanket: false, towel: true, breath: br, faceDir: 2, scale: 1.12 });
        return;
      }
      /* 물놀이: 수면 아래 하체 클리핑 + 동심원 물결 + 둥실 바운스 */
      var bob = Math.sin(t * 1.7 + phw) * 0.028;
      var r6 = m52DrawSeated(a, sp, { scale: 0.82, bob: bob, tilt: Math.sin(t * 1.5 + phw) * 0.05, seatSrc: 66 });
      /* 동심원 물결 (수면) */
      var wp = a.project(sp.wx, sp.wy + 0.02, sp.wz);
      ctx.save();
      var rings = isPool ? 3 : 2, rmax = sp.rx || 0.36;
      for (var rk = 0; rk < rings; rk++) {
        var rr = ((t * 0.5 + rk / rings + phw * 0.13) % 1);
        var ra = (1 - rr) * (isPool ? 0.65 : 0.5);
        var rx = ppu * rmax * (0.42 + rr * 0.82), ry = rx * 0.5;
        ctx.globalAlpha = ra; ctx.strokeStyle = isPool ? 'rgba(210,245,255,1)' : 'rgba(255,255,255,1)'; ctx.lineWidth = Math.max(1.2, ppu * 0.03);
        ctx.beginPath(); ctx.ellipse(wp.x, wp.y, rx, ry, 0, 0, Math.PI * 2); ctx.stroke();
      }
      ctx.globalAlpha = 1;
      ctx.fillStyle = isPool ? 'rgba(140,214,240,0.78)' : 'rgba(150,222,234,0.72)';
      ctx.beginPath(); ctx.ellipse(wp.x, wp.y, ppu * rmax * 0.94, ppu * rmax * 0.47, 0, 0, Math.PI * 2); ctx.fill();
      /* 반짝이는 물방울 */
      for (var dq = 0; dq < 3; dq++) {
        var phd = ((t * 0.9 + dq / 3 + phw * 0.2) % 1);
        ctx.globalAlpha = Math.sin(phd * Math.PI) * 0.85;
        ctx.fillStyle = 'rgba(255,255,255,0.95)';
        ctx.beginPath(); ctx.arc(wp.x + Math.sin(dq * 2.1 + t) * ppu * rmax * 0.5, wp.y - phd * ppu * 0.26, Math.max(1.2, ppu * 0.022), 0, Math.PI * 2); ctx.fill();
      }
      ctx.restore();
      m52Steam(a, wp.x, wp.y - ppu * 0.06, t, phw, 2, ppu * 0.24, 0.45);
      return;
    }
    if (sp.kind === 'dance') {
      var phd2 = m52Hash(m52NumId(g) * 15 + 7) * 6.28;
      var beat = Math.abs(Math.sin(t * 8 + phd2));
      var r7 = m52DrawStanding(a, sp, { scale: 0.94, bob: beat * 0.085, tilt: Math.sin(t * 4 + phd2) * 0.09 });
      if (r7) {
        /* 스포트라이트 반짝임 */
        ctx.save(); ctx.globalAlpha = 0.3 + 0.25 * beat;
        ctx.fillStyle = '#ffe9a8';
        ctx.beginPath(); ctx.ellipse(r7.x, r7.y - ppu * 0.02, ppu * 0.24, ppu * 0.1, 0, 0, Math.PI * 2); ctx.fill();
        ctx.restore();
      }
      return;
    }
  }

  /* ================================================================
   * 5) 오버레이: 떠오르는 💤·이모지·음표·기상 효과·가구 편집 하이라이트
   * ================================================================ */
  function m52PopEmoji(a, x, y, txt, t, period, offset, opt) {
    opt = opt || {};
    var ph = (((t / period) + offset) % 1 + 1) % 1;
    if (ph > 0.55) return;
    var k = ph / 0.55;
    var ctx = a.ctx;
    try { if (window.__HA_M52_POP__) window.__HA_M52_POP__.push({ txt: txt, x: Math.round(x), y: Math.round(y), a: Math.round(Math.sin(k * Math.PI) * 100) / 100 }); } catch (eP) {}
    ctx.save();
    ctx.globalAlpha = Math.sin(k * Math.PI) * 0.95;
    ctx.font = Math.round((opt.size || 13) * (0.85 + 0.35 * k)) + 'px sans-serif';
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText(txt, x + (opt.dx || 0) * k, y - k * (opt.rise || 22));
    ctx.restore();
  }

  var m52OverlayCount = 0;
  function m52DrawOverlayExtras(a) {
    m52OverlayCount++;
    try { window.__HA_M52_POP__ = []; } catch (eP0) {}
    var t = a.t, ctx = a.ctx, ppu = a.cam.ppu, fr = m52BuildFrame(t);
    var i, k, sp;
    for (i = 0; i < fr.list.length; i++) {
      sp = fr.list[i]; var g = sp.g; var ph = m52Hash(m52NumId(g) * 3 + 1) * 6.28;
      if (sp.kind === 'bed') {
        /* M6.0 — 2인 파티 침대 오버레이(교대 💤·하트 1회·손 흔들기) */
        if (typeof m60BedOverlay === 'function' && m60BedOverlay(a, sp, t, ctx)) continue;
        /* 💤 2~3개 천천히 떠오름 */
        var hp = a.project(sp.anchor.x, sp.anchor.wy, sp.anchor.z);
        for (k = 0; k < 3; k++) {
          var phq = ((t / 2.9 + k / 3 + m52Hash(m52NumId(g))) % 1 + 1) % 1;
          ctx.save();
          ctx.globalAlpha = Math.sin(phq * Math.PI) * 0.9;
          try { if (window.__HA_M52_POP__) window.__HA_M52_POP__.push({ txt: '💤', x: Math.round(hp.x + 10 + phq * 16), y: Math.round(hp.y - 2 - phq * 30), a: Math.round(Math.sin(phq * Math.PI) * 90) / 100 }); } catch (ePB) {}
          ctx.font = Math.round((11 + phq * 7) * 1.05) + 'px sans-serif';
          ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
          ctx.fillText('💤', hp.x + 10 + phq * 16 + Math.sin(phq * 6 + k) * 5, hp.y - 2 - phq * 30);
          ctx.restore();
        }
        if (sp.grade >= 3) m52PopEmoji(a, hp.x - 14, hp.y, '♡', t, 3.2, m52NumId(g) * 0.37, { size: 12, rise: 18 });
        continue;
      }
      if (sp.kind === 'table') {
        var o = g.m51 || {};
        var eating = (o.phase === 'eat' || g.state === 'using');
        if (eating) {
          var q = o.quality || 'normal';
          var hpre = a.project(sp.anchor.x, sp.anchor.wy, sp.anchor.z);
          var set = q === 'super' ? [['✨', 1.0, 15], ['♡', 1.3, 14], ['😋', 1.7, 14]] : q === 'tasty' ? [['😋', 1.3, 13], ['✨', 1.8, 12]] : [['😋', 1.7, 12]];
          for (k = 0; k < set.length; k++) m52PopEmoji(a, hpre.x + (k - 1) * 10, hpre.y - 4, set[k][0], t, set[k][1] * (q === 'super' ? 1.15 : 1.4), m52NumId(g) * 0.31 + k * 0.21, { size: set[k][2], rise: q === 'super' ? 26 : 20 });
        }
        continue;
      }
      if (sp.kind === 'sofa') {
        var hps = a.project(sp.anchor.x, sp.anchor.wy, sp.anchor.z);
        m52PopEmoji(a, hps.x + 8, hps.y, '☕', t, 3.4, m52NumId(g) * 0.29, { size: 12, rise: 18 });
        if (sp.grade >= 3) m52PopEmoji(a, hps.x - 12, hps.y + 2, '✨', t, 4.2, m52NumId(g) * 0.41 + 0.3, { size: 11, rise: 16 });
        continue;
      }
      if (sp.kind === 'bar') {
        var hpb = a.project(sp.anchor.x, sp.anchor.wy, sp.anchor.z);
        m52PopEmoji(a, hpb.x - 8, hpb.y, '♪', t, 2.6, m52NumId(g) * 0.33, { size: 13, rise: 20 });
        m52PopEmoji(a, hpb.x + 10, hpb.y - 2, '🥂', t, 4.4, m52NumId(g) * 0.53 + 0.2, { size: 12, rise: 18 });
        continue;
      }
      if (sp.kind === 'gym') {
        var hpg = a.project(sp.anchor.x, sp.anchor.wy + 0.10, sp.anchor.z);
        /* 땀방울 톡톡 */
        for (k = 0; k < 2; k++) {
          var phs2 = ((t * 1.3 + k * 0.5 + m52Hash(m52NumId(g) + k)) % 1 + 1) % 1;
          ctx.save(); ctx.globalAlpha = (1 - phs2) * 0.85; ctx.fillStyle = '#bfe9ff';
          ctx.beginPath(); ctx.arc(hpg.x + (k ? 1 : -1) * (10 + phs2 * 16), hpg.y + 8 - phs2 * 16 + phs2 * phs2 * 14, Math.max(1.2, ppu * 0.022), 0, Math.PI * 2); ctx.fill();
          ctx.restore();
        }
        m52PopEmoji(a, hpg.x + 12, hpg.y - 2, sp.variant === 'run' ? '💦' : (sp.variant === 'yoga' ? '✨' : '💪'), t, 2.2, m52NumId(g) * 0.27, { size: 13, rise: 22 });
        if (sp.variant !== 'yoga') m52PopEmoji(a, hpg.x - 12, hpg.y + 4, '🔥', t, 3.6, m52NumId(g) * 0.47 + 0.3, { size: 12, rise: 18 });
        continue;
      }
      if (sp.kind === 'spa' || sp.kind === 'pool') {
        var hpw = a.project(sp.anchor.x, sp.anchor.wy, sp.anchor.z);
        /* 물방울 버블 */
        for (k = 0; k < 2; k++) {
          var phb2 = ((t * 0.7 + k * 0.5 + m52Hash(m52NumId(g) + 9)) % 1 + 1) % 1;
          ctx.save(); ctx.globalAlpha = Math.sin(phb2 * Math.PI) * 0.85; ctx.strokeStyle = 'rgba(255,255,255,0.95)'; ctx.lineWidth = Math.max(1, ppu * 0.018);
          ctx.beginPath(); ctx.arc(hpw.x + (k ? 13 : -12) + Math.sin(t * 2 + k) * 3, hpw.y + 6 - phb2 * 22, Math.max(1.5, ppu * (0.02 + phb2 * 0.018)), 0, Math.PI * 2); ctx.stroke();
          ctx.restore();
        }
        m52PopEmoji(a, hpw.x + 8, hpw.y - 2, sp.kind === 'pool' ? '🫧' : '😌', t, 3.3, m52NumId(g) * 0.35, { size: 12, rise: 18 });
        continue;
      }
      if (sp.kind === 'dance') {
        var hpd = a.project(sp.anchor.x, sp.anchor.wy, sp.anchor.z);
        m52PopEmoji(a, hpd.x + 10, hpd.y, '♪', t, 2.0, m52NumId(g) * 0.31, { size: 13, rise: 22 });
        m52PopEmoji(a, hpd.x - 10, hpd.y, '✨', t, 2.9, m52NumId(g) * 0.51 + 0.2, { size: 12, rise: 18 });
        continue;
      }
    }
    /* 기상·일어나기 효과: 작은 기지개/하트 😌 */
    for (i = 0; i < m52ExitFx.length; i++) {
      var e = m52ExitFx[i]; var age = t - e.at;
      if (age < 0 || age > 0.9) continue;
      var kk = age / 0.9;
      var ep = a.project(e.wx, e.wy, e.wz);
      ctx.save();
      ctx.globalAlpha = Math.sin(Math.min(1, kk * 1.2) * Math.PI) * 0.95;
      ctx.font = Math.round((13 + kk * 5)) + 'px sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      var em = e.kind === 'bed' ? '😌' : e.kind === 'gym' ? '💪' : e.kind === 'bar' ? '🥂' : e.kind === 'table' ? '😋' : '😌';
      ctx.fillText(em, ep.x + 6, ep.y - 4 - kk * 24);
      if (e.kind === 'bed') { ctx.fillStyle = '#ff8fae'; ctx.font = Math.round(10 + kk * 3) + 'px sans-serif'; ctx.fillText('♡', ep.x - 10, ep.y - 8 - kk * 20); }
      ctx.restore();
    }
    /* 소소한 구경거리: 포토월/화분 근처 손님이 있으면 찰칵 반짝 */
    try {
      for (i = 0; i < G.instances.length; i++) {
        var it = G.instances[i]; var bid = m52BaseId(it.itemId);
        if (bid !== 'LOB08' && bid !== 'LOB06') continue;
        var near = false;
        for (k = 0; k < G.guests.length; k++) { var gg = G.guests[k]; if (Math.abs(gg.x - (it.x + 0.5)) <= 2.6 && Math.abs(gg.y - (it.y + 0.5)) <= 2.6) { near = true; break; } }
        if (!near) continue;
        var hp2 = a.project(it.x + 0.5, 0.95, it.y + 0.5);
        var ph3 = ((t * 0.45 + (it.x * 0.31 + it.y * 0.17)) % 1 + 1) % 1;
        if (ph3 < 0.16) {
          var kf = ph3 / 0.16;
          ctx.save(); ctx.globalAlpha = (1 - kf) * 0.9;
          ctx.fillStyle = '#fff8d6'; ctx.beginPath();
          var ss = 2 + kf * 7;
          ctx.moveTo(hp2.x, hp2.y - ss); ctx.lineTo(hp2.x + ss * 0.3, hp2.y - ss * 0.3); ctx.lineTo(hp2.x + ss, hp2.y); ctx.lineTo(hp2.x + ss * 0.3, hp2.y + ss * 0.3);
          ctx.lineTo(hp2.x, hp2.y + ss); ctx.lineTo(hp2.x - ss * 0.3, hp2.y + ss * 0.3); ctx.lineTo(hp2.x - ss, hp2.y); ctx.lineTo(hp2.x - ss * 0.3, hp2.y - ss * 0.3); ctx.closePath(); ctx.fill();
          ctx.restore();
        }
      }
    } catch (eA) {}
    /* 세트 '가구 하나씩' 편집 모드: 구역 내 가구 금빛 펄스 링 */
    try {
      if (m52InstEdit && m52InstEdit.zoneId) {
        var z = zoneById(m52InstEdit.zoneId);
        if (z) {
          var pulse = 0.55 + 0.35 * Math.sin(t * 4.5);
          for (i = 0; i < G.instances.length; i++) {
            var ii = G.instances[i];
            if (ii.x < z.x1 || ii.x > z.x2 || ii.y < z.y1 || ii.y > z.y2) continue;
            if (ii.state === 'pending_build' || ii.state === 'building') continue;
            var sz = instSize(ii); var g0 = a.project(ii.x + sz.w / 2, 0.05, ii.y + sz.h / 2);
            var rxx = Math.max(16, (sz.w + sz.h) * 0.34 * a.cam.ppu);
            ctx.save(); ctx.strokeStyle = 'rgba(255,205,90,' + pulse.toFixed(2) + ')'; ctx.lineWidth = 2.4;
            ctx.beginPath(); ctx.ellipse(g0.x, g0.y, rxx, rxx * 0.52, 0, 0, Math.PI * 2); ctx.stroke(); ctx.restore();
          }
        }
      }
    } catch (eE) {}
    /* 가구 옮기기 미리보기: 목적지 유효 표시 (M4.3 고스트 사용) */
  }

  /* ================================================================
   * 6) m51 드로우 훅 래핑 (item → 포즈 합성, overlay → 이모지/효과)
   * ================================================================ */
  var __m52M51Draw = (typeof window !== 'undefined') ? window.__HA_M51_DRAW__ : null;
  if (__m52M51Draw) {
    window.__HA_M51_DRAW__ = {
      item: function (a) {
        try { if (__m52M51Draw.item) __m52M51Draw.item(a); } catch (e0) {}
        try {
          var fr = m52BuildFrame(a.t); var arr = fr.byInst[a.inst.uid];
          if (arr) for (var i = 0; i < arr.length; i++) m52DrawPose(a, arr[i]);
        } catch (e1) { try { window.__HA_M52_ERR__ = 'item:' + String(e1 && e1.stack || e1); } catch (e2) {} }
      },
      char: function (a) { try { if (__m52M51Draw.char) __m52M51Draw.char(a); } catch (e0) {} },
      overlay: function (a) {
        try { if (__m52M51Draw.overlay) __m52M51Draw.overlay(a); } catch (e0) {}
        try { m52DrawOverlayExtras(a); } catch (e1) { try { window.__HA_M52_ERR__ = 'overlay:' + String(e1 && e1.stack || e1); } catch (e2) {} }
      }
    };
  }

  /* ================================================================
   * 7) 수영장·댄스 스테이지도 손님이 즐긴다 (chooseService 확장)
   *    · 기존 4종(식당/바/스파/헬스) 선택 순서·rng 소비는 기존과 동일하게 유지
   * ================================================================ */
  function m52ServiceSeatTag(type) {
    if (type === 'restaurant') return 'table';
    if (type === 'bar') return 'seat';
    if (type === 'spa') return 'spa_core';
    if (type === 'gym') return 'gym_equip';
    if (type === 'pool') return 'pool_core';
    if (type === 'dance') return 'dance_core';
    return 'gym_equip';
  }
  function m52ServiceChance(g, zone) {
    var p = 0;
    try { p = serviceChance(g, zone); } catch (e0) { p = 0.22; }
    try {
      var ar = g.kind && g.kind.ar ? g.kind.ar.arch : '';
      if (zone.type === 'pool') {
        if (ar === 'swimmer' || ar === 'family' || ar === 'backpacker' || ar === 'sleepy' || ar === 'reader') p += 0.38;
        else if (ar === 'vip' || ar === 'photo') p += 0.22;
      } else if (zone.type === 'dance') {
        if (ar === 'music' || ar === 'vip' || ar === 'photo') p += 0.38;
      }
    } catch (e1) {}
    return p;
  }
  try {
    chooseService = function (g) {
      if (g.servicesCount >= 2) return null;
      var st = walkableNear(Math.round(g.x), Math.round(g.y), g);
      if (!st) return null;
      var zones = [];
      for (var zi = 0; zi < G.zones.length; zi++) {
        var z = G.zones[zi];
        if (z.status !== 'valid') continue;
        if (['restaurant', 'bar', 'spa', 'gym', 'pool', 'dance'].indexOf(z.type) === -1) continue;
        if (g.triedZones.indexOf(z.id) !== -1) continue;
        if (ZONE_TYPES[z.type].unlockStage > cityStage()) continue;
        zones.push(z);
      }
      zones.sort(function (a, b) { return m52ServiceChance(g, b) - m52ServiceChance(g, a); });
      for (var zj = 0; zj < zones.length; zj++) {
        var zz = zones[zj];
        if (rng() > m52ServiceChance(g, zz)) continue;
        var tag = m52ServiceSeatTag(zz.type);
        for (var ii = 0; ii < G.instances.length; ii++) {
          var inst = G.instances[ii];
          if (inst.x < zz.x1 || inst.x > zz.x2 || inst.y < zz.y1 || inst.y > zz.y2) continue;
          var d = ITEM_BY_ID[inst.itemId];
          if (d.zoneTags.indexOf(tag) === -1) continue;
          if (inst.state !== 'ready' && inst.state !== 'in_use') continue;
          if (inst.reserved.length >= Math.max(1, d.capacity)) continue;
          var acc = instAccess(inst);
          for (var ai = 0; ai < acc.length; ai++) {
            var c = acc[ai];
            if (!canWalk(c[0], c[1], g)) continue;
            var p = bfsPath(st.x, st.y, c[0], c[1], g);
            if (p) return { zone: zz, inst: inst, path: p };
          }
        }
      }
      return null;
    };
  } catch (eCS) {}

  /* updateGuests 래핑: 수영장/댄스 전용 말풍선 + 포즈 중인 손님의 기존 상태 문구 보정 */
  try {
    var __m52UpdGuests = updateGuests;
    updateGuests = function (dt) {
      __m52UpdGuests.apply(this, arguments);
      try {
        for (var i = 0; i < G.guests.length; i++) {
          var g = G.guests[i];
          if (g.serviceType === 'pool' && g.bubble === '🏋️ 운동 중') g.bubble = '🏊 물놀이 중';
          else if (g.serviceType === 'dance' && g.bubble === '🏋️ 운동 중') g.bubble = '🕺 신나게 한 곡!';
        }
      } catch (e0) {}
    };
  } catch (eUG52) {}

  /* ================================================================
   * 8) 경제 리밸런싱 — 새 호텔(m52econ) 전용 (GPT #378 기준)
   * ================================================================ */
  var M52_PRICES = { room1: 400, room2: 1200, room3: 3500, restaurant: 4500, bar: 8000, spa: 12000, gym: 15000, pool: 25000, dance: 35000 };
  var M52_ROOM_RATE = [150, 300, 650];
  var M52_BED_UP = { '1-2': 800, '2-3': 2300 };
  function m52IsEcon() { return !!(typeof G !== 'undefined' && G && G.m52econ); }

  /* 넓어진 객실 세트 (새 호텔 기준 · 1★ 4×4 · 2★ 4×4 · 3★ 5×4) */
  var M52_ROOM_SETS = {
    room1: { w: 4, h: 4, items: ['bed_001', 'room_009', 'room_011', 'room_005', 'room_002', 'room_004'] },
    room2: { w: 4, h: 4, items: ['bed_007', 'room_009', 'room_011', 'room_010', 'room_005', 'room_007', 'room_004'] },
    room3: { w: 5, h: 4, items: ['bed_014', 'room_009', 'room_011', 'room_015', 'room_014', 'room_007', 'room_013', 'room_004'] }
  };
  try {
    if (typeof M46_BY_KEY !== 'undefined' && M46_BY_KEY) {
      for (var rk in M52_ROOM_SETS) {
        var P = M46_BY_KEY[rk]; if (!P) continue;
        P.w = M52_ROOM_SETS[rk].w; P.h = M52_ROOM_SETS[rk].h; P.items = M52_ROOM_SETS[rk].items.slice();
      }
    }
  } catch (eRS52) {}

  /* 새 호텔 시작: 초기 자금 3,000코인 + m52econ */
  try {
    var __m52NewGoshiwon = newGoshiwonGame;
    newGoshiwonGame = function () {
      var r = __m52NewGoshiwon.apply(this, arguments);
      try {
        if (G) {
          G.m52econ = true;
          START_CASH = 3000;
          G.cash = 3000;
          if (!G.m52sets) G.m52sets = {};
        }
      } catch (e0) {}
      return r;
    };
    var __m52NewEmpty = newEmptyGame;
    newEmptyGame = function () {
      var r = __m52NewEmpty.apply(this, arguments);
      try {
        if (G) { G.m52econ = true; START_CASH = 3000; G.cash = 3000; if (!G.m52sets) G.m52sets = {}; }
      } catch (e1) {}
      return r;
    };
  } catch (eNG52) {}

  /* 숙박료: 새 호텔 1★ 150 / 2★ 300 / 3★ 650 */
  try {
    var __m52RoomRate = roomRate;
    roomRate = function (zone) {
      try {
        if (m52IsEcon() && zone && zone.type === 'room') {
          var g = m52Clamp(zone.grade || 1, 1, 5);
          if (g <= 3) return M52_ROOM_RATE[g - 1];
        }
      } catch (e0) {}
      return __m52RoomRate.apply(this, arguments);
    };
  } catch (eRR52) {}

  /* 객실 업그레이드: 차액만 (1★→2★ 800 · 2★→3★ 2,300) */
  try {
    var __m52UpInfo = m34UpgradeInfo;
    m34UpgradeInfo = function (inst) {
      var info = __m52UpInfo.apply(this, arguments);
      try {
        if (info && m52IsEcon() && info.fam === 'bed' && inst) {
          var cur = ITEM_BY_ID[inst.itemId], nxt = info.next;
          if (cur && nxt) {
            var kk = (cur.tier === 1 && nxt.tier === 2) ? '1-2' : ((cur.tier === 2 && nxt.tier === 3) ? '2-3' : '');
            if (kk && M52_BED_UP[kk] !== undefined) info.priceDiff = M52_BED_UP[kk];
          }
        }
      } catch (e0) {}
      return info;
    };
  } catch (eUI52) {}

  /* 세트 견적: 새 호텔은 세트 가격 곡선(고정가) 적용 */
  try {
    var __m52Quote = m43PresetQuote;
    m43PresetQuote = function (p, rect) {
      var q = __m52Quote.apply(this, arguments);
      try {
        if (q && q.ok && m52IsEcon() && p && M52_PRICES[p.key] !== undefined) {
          q.m52Fix = M52_PRICES[p.key];
          q.m52Nat = q.total;
          q.total = q.m52Fix;
        }
      } catch (e0) {}
      return q;
    };
  } catch (eQ52) {}

  /* 세트 설치 직후(undo 스냅샷 전에) 환급 분배 + 세트 기록 */
  function m52AfterApplyPreset(z, q, p, rect) {
    try {
      if (!m52IsEcon() || !z || !q || !p || M52_PRICES[p.key] === undefined) return;
      var T = M52_PRICES[p.key];
      /* M4.1 자동 문이 이 세트에 문을 달며 청구한 비용(보통 DOOR_COST) */
      var m41Add = 0;
      try {
        var m41L = window.__HA_M41_LAST__ || [];
        for (var mi = 0; mi < m41L.length; mi++) {
          if (m41L[mi] && m41L[mi].zoneId === z.id) {
            m41Add += (m41L[mi].cost || 0);
            var dd = G.tiles[m41L[mi].y] && G.tiles[m41L[mi].y][m41L[mi].x];
            if (dd && dd.door) { dd.pd = false; dd.pw = false; }
          }
        }
      } catch (eM41) {}
      /* 실제 차감을 세트 고정가 T에 맞게 정정 */
      var preCharged = (q.floorCost || 0) + (q.wallCost || 0) + (q.furnCost || 0) + m41Add;
      var fixDelta = preCharged - T;
      if (fixDelta !== 0) { G.cash += fixDelta; G.daily.capex = Math.max(0, (G.daily.capex || 0) - fixDelta); }
      var txId = G.paidTxIds && G.paidTxIds.length ? G.paidTxIds[G.paidTxIds.length - 1] : '';
      var insts = [];
      for (var i = 0; i < G.instances.length; i++) {
        var it = G.instances[i];
        if (it.paidTxId === txId) insts.push(it);
      }
      /* 타일 유료 표시는 세트 가격에 포함(가구 paidCost로 분배) → 타일 단독 환급 중복 0 */
      for (var fc = 0; fc < (q.floorCells || []).length; fc++) { var c = q.floorCells[fc]; var tt = G.tiles[c[1]][c[0]]; if (tt) tt.pf = false; }
      for (var wc = 0; wc < (q.newWalls || []).length; wc++) { var c2 = q.newWalls[wc]; var tw = G.tiles[c2[1]][c2[0]]; if (tw) { tw.pw = false; tw.pd = false; } }
      if (q.door) { var dt = G.tiles[q.door.y] && G.tiles[q.door.y][q.door.x]; if (dt && dt.door) { dt.pd = false; dt.pw = false; } }
      var wsum = 0;
      for (var j = 0; j < insts.length; j++) { var def = ITEM_BY_ID[insts[j].itemId]; wsum += (def && def.price) || 0; }
      var left = T, uids = [];
      for (var k = 0; k < insts.length; k++) {
        var def2 = ITEM_BY_ID[insts[k].itemId];
        var share = (k === insts.length - 1) ? Math.max(0, left) : Math.floor(T * ((def2 && def2.price) || 0) / Math.max(1, wsum));
        insts[k].paidCost = share;
        insts[k].m52set = p.key;
        left -= share; uids.push(insts[k].uid);
      }
      if (!G.m52sets) G.m52sets = {};
      G.m52sets[z.id] = { key: p.key, name: p.name || p.short || p.key, emoji: p.emoji || '✨', total: T, natural: q.m52Nat || null,
        itemUids: uids, rect: { x1: rect.x1, y1: rect.y1, x2: rect.x2, y2: rect.y2 },
        floorCells: (q.floorCells || []).map(function (c) { return [c[0], c[1]]; }),
        ringCells: (q.newWalls || []).map(function (c) { return [c[0], c[1]]; }),
        doorCell: q.door ? [q.door.x, q.door.y] : null, at: (G.day || 1) };
      /* 오래된 세트 기록 정리(최대 60개) */
      var ks = Object.keys(G.m52sets);
      if (ks.length > 60) { ks.sort(function (a, b) { return (G.m52sets[a].at || 0) - (G.m52sets[b].at || 0); }); for (var d = 0; d < ks.length - 60; d++) delete G.m52sets[ks[d]]; }
    } catch (e0) {}
  }

  /* 스냅샷에 m52econ / m52sets 저장 */
  try {
    var __m52Snap = snapshot;
    snapshot = function () {
      var s = __m52Snap.apply(this, arguments);
      try {
        if (G && s) { s.m52econ = !!G.m52econ; s.m52sets = G.m52sets ? JSON.parse(JSON.stringify(G.m52sets)) : null; }
      } catch (e0) {}
      return s;
    };
    var __m52Restore = restoreSnap;
    restoreSnap = function (snap) {
      var ok = __m52Restore.apply(this, arguments);
      try {
        if (ok) {
          G.m52econ = !!(snap && snap.m52econ);
          G.m52sets = (snap && snap.m52sets && typeof snap.m52sets === 'object') ? snap.m52sets : {};
        }
      } catch (e1) {}
      return ok;
    };
  } catch (eSN52) {}

  /* 튜토리얼 문구: 커진 객실(4×4) + 새 호텔 레스토랑 저축 안내 */
  try {
    var __m52StepText = m46StepText;
    m46StepText = function (info) {
      var s = __m52StepText.apply(this, arguments) || '';
      try {
        if (info && m52IsEcon()) {
          s = s.replace(/3×3/g, '4×4');
          if (info.key === 'restaurant' && G && G.cash < M52_PRICES.restaurant) {
            var need = Math.max(0, Math.ceil(M52_PRICES.restaurant - G.cash));
            return '4/5 · 레스토랑 ' + M52_NUM(M52_PRICES.restaurant) + '원까지 ' + M52_NUM(need) + '원! 손님을 맞이하며 모아요';
          }
        }
      } catch (e0) {}
      return s;
    };
  } catch (eST52) {}
  function M52_NUM(n) { return Math.round(n).toLocaleString(); }

  /* 튜토리얼 단계 되돌림 방지: 청소 중(missing_furniture)인 객실은 '존재하는 방'으로 쳐서
     단계가 잠깐 2/5 로 되돌아가지 않게 한다 (새 경제에서 모으기 시간이 길어져 노출↑) */
  try {
    var __m52StepInfo = m46StepInfo;
    m46StepInfo = function () {
      var o = __m52StepInfo.apply(this, arguments);
      try {
        if (o && m52IsEcon() && o.key === 'room') {
          var soft = 0;
          for (var i = 0; i < G.zones.length; i++) {
            var z = G.zones[i]; if (z.type !== 'room') continue;
            var rcs = z.reasonCodes || [];
            if (z.status === 'valid' || (rcs.length && rcs.every(function (rc) { return rc === 'missing_furniture'; }))) soft++;
          }
          if (soft >= 3) {
            if (typeof m46CorridorExtended === 'function' && !m46CorridorExtended()) return { n: 3, key: 'corridor' };
            var rest = 0; for (var j = 0; j < G.zones.length; j++) if (G.zones[j].type === 'restaurant' && G.zones[j].status === 'valid') rest++;
            if (rest < 1) return { n: 4, key: 'restaurant' };
            if (!m46State().upgraded) return { n: 5, key: 'upgrade' };
            return { n: 5, key: 'done' };
          }
        }
      } catch (e0) {}
      return o;
    };
  } catch (eSI52) {}

  /* ✅ 바로 설치: 레스토랑 자금이 모자라면 손님 맞이하며 모으기 모드 (M6.6.3 1x 고정) */
  try {
    var __m52GuideAuto = m46GuideAuto;
    m46GuideAuto = function () {
      try {
        if (m52IsEcon() && typeof G !== 'undefined' && G && G.startMode === 'goshiwon' && !G.tutDone && typeof m46StepInfo === 'function') {
          var info = m46StepInfo();
          if (info && info.key === 'restaurant' && G.cash < M52_PRICES.restaurant) {
            try { if (m43Preset) m43CancelPreset(true); } catch (e0) {}
            var need = Math.ceil(M52_PRICES.restaurant - G.cash);
            try { showToast('💰 레스토랑까지 ' + M52_NUM(need) + '원 남았어요 · 손님을 맞이하며 모아요!'); } catch (e2) {}
            try { m46Refresh(true); } catch (e3) {}
            return false;
          }
        }
      } catch (e) {}
      return __m52GuideAuto.apply(this, arguments);
    };
  } catch (eGA52) {}

  /* 세트 카드에 가격 표시 (새 호텔) */
  try {
    var __m52PresetCard = m46PresetCardHtml;
    m46PresetCardHtml = function (p) {
      try {
        if (m52IsEcon() && p && M52_PRICES[p.key] !== undefined) {
          var zt = ZONE_TYPES[p.zone];
          var locked = !!(zt && zt.unlockStage > cityStage());
          var sub = locked ? ('🔒 ' + zt.unlockStage + '단계') : (M52_NUM(M52_PRICES[p.key]) + '원');
          return '<button type="button" class="m43-pcard m46-pcard' + (locked ? ' locked' : '') + '" data-m43preset="' + m52Esc(p.key) + '">' +
            '<span class="tool-emoji">' + p.emoji + '</span>' +
            '<span class="tool-name">' + m52Esc(p.short || p.name) + '</span>' +
            '<span class="tool-cost">' + m52Esc(sub) + '</span></button>';
        }
      } catch (e0) {}
      return __m52PresetCard.apply(this, arguments);
    };
  } catch (ePC52) {}

  /* ================================================================
   * 9) 반투명 원탭 스탬프 — 미리보기 위를 한 번 탭하면 바로 설치
   * ================================================================ */
  function m52PresetBuildNow() {
    try {
      if (!m43Preset || !m43Preset.rect) return null;
      var p = m43Preset.preset, rect = m43Preset.rect;
      var res = m43ApplyPreset(p, rect);
      if (res) {
        try { m43Preset = null; m43SetGhost(null); m43UpdateBar(); renderStrip(); updateHud(); } catch (e0) {}
        try { if (m52Reloc && m52Reloc.oldZoneId) { delete G.m52sets[m52Reloc.oldZoneId]; } } catch (e1) {}
        if (m52Reloc) { m52Reloc = null; }
        try { saveState(true); } catch (e2) {}
      }
      return res;
    } catch (e) { try { window.__HA_M52_ERR__ = 'stampBuild:' + String(e && e.stack || e); } catch (e2) {} return null; }
  }
  try {
    var __m52PresetPick = m43PresetPick;
    m43PresetPick = function (tx, ty) {
      var was = m43Preset && m43Preset.rect;
      var inside = !!(was && tx >= was.x1 && tx <= was.x2 && ty >= was.y1 && ty <= was.y2);
      var ret = __m52PresetPick.apply(this, arguments);
      try {
        if (inside && m43Preset && m43Preset.quote && m43Preset.quote.ok && m43Preset.preset) {
          if (G.cash >= m43Preset.quote.total) {
            m52PresetBuildNow();
          } else {
            try { showToast('💰 코인이 부족해요 · ' + M52_NUM(m43Preset.quote.total) + '원 (지금 ' + M52_NUM(G.cash) + '원)'); } catch (e0) {}
          }
        }
      } catch (e1) {}
      return ret;
    };
  } catch (ePP52) {}

  /* ================================================================
   * 10) 세트 구역 2갈래 바 — 🏠 구역 통째로(이동/삭제) vs 🪑 가구 하나씩
   * ================================================================ */
  var m52SetMode = 'root';     /* root | whole | each */
  var m52InstEdit = null;      /* { zoneId } */
  var m52Reloc = null;         /* { oldZoneId, key, oldRect, prep } */
  var m52MoveItem = null;      /* { inst, zoneId, ox, oy, orot, rot } */
  var m52BarEl = null, m52BarSig = '';
  var m52Stat = { settap: 0, whole: 0, del: 0, move: 0, instedit: 0, itemMoves: 0, itemRots: 0, stampTap: 0, reloc: 0, relocCancel: 0 };
  var m52Last = { del: null, reloc: null, move: null, rot: null };

  function m52EnsureBar() {
    if (m52BarEl && m52BarEl.parentNode) return m52BarEl;
    try {
      var dock = document.querySelector('.dock'); if (!dock) return null;
      var d = document.createElement('div'); d.id = 'm52SetBar'; d.className = 'm52-setbar'; d.hidden = true;
      var ts = document.getElementById('toolStrip');
      if (ts && ts.parentNode === dock) dock.insertBefore(d, ts); else dock.appendChild(d);
      m52BarEl = d; return d;
    } catch (e) { return null; }
  }
  function m52SetRefund(rec) {
    var sum = 0;
    try {
      if (!rec) return 0;
      for (var i = 0; i < (rec.itemUids || []).length; i++) {
        var it = instByUid(rec.itemUids[i]); if (!it) continue;
        sum += (window.__HA_M44__ && window.__HA_M44__.refundOf) ? window.__HA_M44__.refundOf(it) : Math.floor((it.paidCost || 0) * DEMOLISH_REFUND);
      }
    } catch (e0) {}
    return sum;
  }
  function m52InstBelongs(inst, zoneId) {
    try { var z = zoneById(zoneId); if (!z || !inst) return false; return inst.x >= z.x1 && inst.x <= z.x2 && inst.y >= z.y1 && inst.y <= z.y2; } catch (e) { return false; }
  }
  function m52BarHtml() {
    var sel = null; try { sel = (typeof selected !== 'undefined') ? selected : null; } catch (e) {}
    var z = (sel && sel.kind === 'zone') ? zoneById(sel.id) : null;
    var rec = (z && G.m52sets) ? G.m52sets[z.id] : null;
    if (m52MoveItem) {
      return '<div class="m52-sb-title">🪑 ' + m52Esc(m52MoveItem.def ? m52MoveItem.def.name : '가구') + ' 옮기는 중</div>' +
        '<button type="button" class="m52-sb-btn m52-sb-warn" data-m52a="movecancel">✕ 취소</button>';
    }
    if (!z || !rec) {
      if (m52InstEdit) {
        var zi = zoneById(m52InstEdit.zoneId);
        if (!zi) { m52InstEdit = null; return ''; }
        var selI = (sel && sel.kind === 'inst') ? instByUid(sel.id) : null;
        var inZone = selI && m52InstBelongs(selI, m52InstEdit.zoneId);
        var h = '<div class="m52-sb-title">🪑 ' + m52Esc((G.m52sets[zi.id] && G.m52sets[zi.id].name) || zi.name) + ' · 가구 하나씩</div>';
        if (inZone) {
          var d = ITEM_BY_ID[selI.itemId];
          var rf = (window.__HA_M44__ && window.__HA_M44__.refundOf) ? window.__HA_M44__.refundOf(selI) : 0;
          h += '<button type="button" class="m52-sb-btn" data-m52a="imove">↔️ 옮기기</button>' +
            '<button type="button" class="m52-sb-btn" data-m52a="irot">↻ 회전</button>' +
            '<button type="button" class="m52-sb-btn m52-sb-warn" data-m52a="idel">🗑️ +' + m52Num(rf) + '원</button>';
        } else {
          h += '<span class="m52-sb-hint">가구를 탭해 고르세요</span>';
        }
        h += '<button type="button" class="m52-sb-btn m52-sb-ok" data-m52a="idone">✓ 완료</button>';
        return h;
      }
      return '';
    }
    if (m52SetMode === 'whole') {
      return '<div class="m52-sb-title">' + (rec.emoji || '🏠') + ' ' + m52Esc(rec.name) + '</div>' +
        '<button type="button" class="m52-sb-btn" data-m52a="reloc">↔️ 자리 옮기기</button>' +
        '<button type="button" class="m52-sb-btn m52-sb-warn" data-m52a="delall">🗑️ 전체 삭제 +' + m52Num(m52SetRefund(rec)) + '원</button>' +
        '<button type="button" class="m52-sb-btn" data-m52a="back">‹</button>';
    }
    if (m52SetMode === 'each') {
      return '<div class="m52-sb-title">🪑 ' + m52Esc(rec.name) + ' · 가구 하나씩</div>' +
        '<span class="m52-sb-hint">가구를 탭해 고르세요</span>' +
        '<button type="button" class="m52-sb-btn" data-m52a="back">‹</button>';
    }
    return '<div class="m52-sb-title">' + (rec.emoji || '🏠') + ' ' + m52Esc(rec.name) + '</div>' +
      '<button type="button" class="m52-sb-btn m52-sb-primary" data-m52a="whole">🏠 구역 통째로</button>' +
      '<button type="button" class="m52-sb-btn" data-m52a="each">🪑 가구 하나씩</button>';
  }
  function m52SyncBar() {
    try {
      var bar = m52EnsureBar(); if (!bar) return;
      if (typeof G === 'undefined' || !G || typeof m43Preset !== 'undefined' && m43Preset) { if (!bar.hidden) { bar.hidden = true; } m52BarSig = ''; return; }
      var sel = (typeof selected !== 'undefined') ? selected : null;
      var z = (sel && sel.kind === 'zone') ? zoneById(sel.id) : null;
      var rec = (z && G.m52sets) ? G.m52sets[z.id] : null;
      var show = !!(m52MoveItem) || !!m52InstEdit || !!(rec && (m52SetMode === 'root' || m52SetMode === 'whole' || m52SetMode === 'each'));
      if (m52MoveItem) show = true;
      if (!show) { if (!bar.hidden) bar.hidden = true; m52BarSig = ''; return; }
      var html = m52BarHtml();
      if (!html) { bar.hidden = true; m52BarSig = ''; return; }
      if (m52BarSig !== html) { bar.innerHTML = html; m52BarSig = html; }
      if (bar.hidden) bar.hidden = false;
      bar.setAttribute('data-mode', m52SetMode);
    } catch (e) {}
  }
  function m52ResetSetUi() {
    m52SetMode = 'root';
    if (m52InstEdit) { m52InstEdit = null; }
  }

  /* 세트 전체 삭제 (단일 트랜잭션 · 되돌리기 1스텝 · 중복 환급 0) */
  function m52DemolishSetNow(zoneId, rec, noErase) {
    var z = zoneById(zoneId); if (!z || !rec) return null;
    /* 손님이 쓰는 가구가 있으면 잠시 대기 안내 */
    for (var i = 0; i < G.instances.length; i++) {
      var it = G.instances[i];
      if (!m52InstBelongs(it, zoneId)) continue;
      if ((it.reserved && it.reserved.length > 0) || it.state === 'in_use') {
        try { showToast('👤 손님이 이용 중인 가구가 있어요 — 잠시 후 다시!'); } catch (e0) {}
        return null;
      }
    }
    var out = { beforeCash: G.cash, beforeRef: G.daily.refunds || 0, removed: 0, tiles: 0 };
    var doFn = function () {
      var ii, it2;
      for (ii = G.instances.length - 1; ii >= 0; ii--) {
        it2 = G.instances[ii];
        if (!m52InstBelongs(it2, zoneId)) continue;
        try { demolishInstance(it2); out.removed++; } catch (e1) {}
      }
      /* 세트가 깐 바닥 */
      var seen = {};
      var killCell = function (x, y) {
        var kk = x + ',' + y; if (seen[kk]) return; seen[kk] = 1;
        if (x < 0 || y < 0 || x >= G.cols || y >= G.rows) return;
        var t = G.tiles[y][x]; if (!t) return;
        if (t.wall || t.door || (t.floor !== 'grass' && t.floor !== 'road')) { try { if (demolishTile(x, y)) out.tiles++; } catch (e2) {} }
      };
      for (var fc = 0; fc < (rec.floorCells || []).length; fc++) killCell(rec.floorCells[fc][0], rec.floorCells[fc][1]);
      for (var rc = 0; rc < (rec.ringCells || []).length; rc++) {
        var c = rec.ringCells[rc];
        /* 다른 구역과 맞닿은 벽·문은 남긴다(이웃 구역 보호) */
        if (m52RingShared(zoneId, c[0], c[1])) continue;
        killCell(c[0], c[1]);
      }
      if (!noErase) { try { eraseZone(zoneId); } catch (e3) {} }
      try { refreshZones(); } catch (e4) {}
    };
    try {
      if (typeof m44Batch === 'function') m44Batch({ kind: 'delZone', name: (rec.name || '세트') + ' 전체' }, doFn);
      else doFn();
    } catch (e5) { return null; }
    out.cash = G.cash; out.refund = G.cash - out.beforeCash;
    try { saveState(true); } catch (e6) {}
    try { if (selected && selected.kind === 'zone' && selected.id === zoneId) { selected = null; updateInspector(); } } catch (e7) {}
    try { updateHud(); } catch (e8) {}
    try { AudioFX.play('place'); } catch (e9) {}
    return out;
  }
  function m52RingShared(zoneId, x, y) {
    var dirs = [[1, 0], [-1, 0], [0, 1], [0, -1]];
    for (var d = 0; d < 4; d++) {
      var nx = x + dirs[d][0], ny = y + dirs[d][1];
      if (nx < 0 || ny < 0 || nx >= G.cols || ny >= G.rows) continue;
      var zid = ZONE_AT.get(key2(nx, ny));
      if (zid && zid !== zoneId) return true;
    }
    return false;
  }
  function m52DeleteSetZone(zoneId) {
    var rec = G.m52sets ? G.m52sets[zoneId] : null; if (!rec) return null;
    var out = m52DemolishSetNow(zoneId, rec, false);
    if (!out) return null;
    /* 되돌리기(↩) 호환: 세트 기록은 남겨 둔다 (zone id는 재사용되지 않음) */
    m52Stat.del++; m52Last.del = { zoneId: zoneId, key: rec.key, refund: out.refund, removed: out.removed, tiles: out.tiles };
    try { m52ResetSetUi(); } catch (e1) {}
    return out;
  }

  /* 세트 통째로 이동: 원 세트를 환급 철거 → 같은 세트 스탬프 미리보기 → 새 자리 1탭 완성 */
  function m52RelocStart(zoneId) {
    var z = zoneById(zoneId); var rec = G.m52sets ? G.m52sets[zoneId] : null; if (!z || !rec) return null;
    var prep = { zoneId: zoneId, key: rec.key, rec: JSON.parse(JSON.stringify(rec)),
      zone: JSON.parse(JSON.stringify(z)),
      insts: [], tiles: [] };
    for (var i = 0; i < G.instances.length; i++) if (m52InstBelongs(G.instances[i], zoneId)) prep.insts.push(JSON.parse(JSON.stringify(G.instances[i])));
    var cells = {};
    var addCell = function (x, y) { var kk = x + ',' + y; if (cells[kk] || x < 0 || y < 0 || x >= G.cols || y >= G.rows) return; cells[kk] = 1; var t = G.tiles[y][x]; prep.tiles.push({ x: x, y: y, floor: t.floor, wall: !!t.wall, door: !!t.door, pf: !!t.pf, pw: !!t.pw, pd: !!t.pd }); };
    for (var fc = 0; fc < (rec.floorCells || []).length; fc++) addCell(rec.floorCells[fc][0], rec.floorCells[fc][1]);
    for (var rc = 0; rc < (rec.ringCells || []).length; rc++) addCell(rec.ringCells[rc][0], rec.ringCells[rc][1]);
    prep.cashBefore = G.cash; prep.refBefore = G.daily.refunds || 0;
    var out = m52DemolishSetNow(zoneId, rec, false);
    if (!out) return null;
    prep.refund = out.refund;
    try { delete G.m52sets[zoneId]; } catch (e0) {}
    m52Reloc = { oldZoneId: zoneId, key: rec.key, oldRect: rec.rect || { x1: z.x1, y1: z.y1, x2: z.x2, y2: z.y2 }, prep: prep };
    try { selected = null; updateInspector(); } catch (e1) {}
    try { m52ResetSetUi(); } catch (e2) {}
    /* 같은 세트 스탬프 미리보기 시작 → 자동 추천이 옛 자리면 다른 자리로 */
    try { m43StartPreset(rec.key); } catch (e3) {}
    try {
      if (m43Preset && m43Preset.rect) {
        var r = m43Preset.rect, or = m52Reloc.oldRect;
        if (!(r.x2 < or.x1 - 1 || r.x1 > or.x2 + 1 || r.y2 < or.y1 - 1 || r.y1 > or.y2 + 1)) {
          var alt = m52FindAltSpot(rec.key, or);
          if (alt) { m43PresetPick(alt.cx, alt.cy); }
        }
      }
    } catch (e4) {}
    try { showToast('↔️ ' + (rec.name || '세트') + ' 자리 옮기기 — 반투명 미리보기를 원하는 자리에 탭!'); } catch (e5) {}
    m52Stat.reloc++; m52Last.reloc = { zoneId: zoneId, key: rec.key, refund: out.refund };
    return out;
  }
  function m52FindAltSpot(key, oldRect) {
    try {
      var p = M43_PRESET_BY_KEY[key]; if (!p) return null;
      var w = p.w, h = p.h;
      var cands = [
        { x1: oldRect.x2 + 2, y1: oldRect.y1 }, { x1: oldRect.x1, y1: oldRect.y2 + 2 },
        { x1: oldRect.x1 - w - 1, y1: oldRect.y1 }, { x1: oldRect.x1, y1: oldRect.y1 - h - 1 },
        { x1: oldRect.x2 + 2, y1: oldRect.y2 + 2 }, { x1: oldRect.x1 - w - 1, y1: oldRect.y2 + 2 },
        { x1: oldRect.x2 + 2, y1: oldRect.y1 - h - 1 }, { x1: oldRect.x1 - w - 1, y1: oldRect.y1 - h - 1 }
      ];
      for (var i = 0; i < cands.length; i++) {
        var c = cands[i];
        var rect = { x1: c.x1, y1: c.y1, x2: c.x1 + w - 1, y2: c.y1 + h - 1 };
        var q = null; try { q = m43PresetQuote(p, rect); } catch (e0) { q = null; }
        if (q && q.ok) return { cx: Math.round((rect.x1 + rect.x2) / 2), cy: Math.round((rect.y1 + rect.y2) / 2), rect: rect };
      }
      /* 더 멀리 스캔 */
      for (var r = 2; r <= 6; r++) {
        for (var dy = -r; dy <= r; dy++) for (var dx = -r; dx <= r; dx++) {
          if (Math.max(Math.abs(dx), Math.abs(dy)) !== r) continue;
          var x1 = oldRect.x1 + dx * (w + 2), y1 = oldRect.y1 + dy * (h + 2);
          var rc = { x1: x1, y1: y1, x2: x1 + w - 1, y2: y1 + h - 1 };
          var qq = null; try { qq = m43PresetQuote(p, rc); } catch (e1) { qq = null; }
          if (qq && qq.ok) return { cx: Math.round((rc.x1 + rc.x2) / 2), cy: Math.round((rc.y1 + rc.y2) / 2), rect: rc };
        }
      }
    } catch (e) {}
    return null;
  }
  function m52RelocRestore() {
    var rel = m52Reloc; if (!rel) return false;
    m52Reloc = null;
    var prep = rel.prep;
    try {
      /* 타일 복원 */
      for (var i = 0; i < prep.tiles.length; i++) {
        var c = prep.tiles[i]; var t = G.tiles[c.y][c.x]; if (!t) continue;
        t.floor = c.floor; t.wall = c.wall; t.door = c.door; t.pf = c.pf; t.pw = c.pw; t.pd = c.pd;
      }
      /* 구역 복원 */
      if (!zoneById(prep.zone.id)) {
        var zc = JSON.parse(JSON.stringify(prep.zone));
        if (!zc.cells || !zc.cells.length) { zc.cells = []; for (var yy = zc.y1; yy <= zc.y2; yy++) for (var xx = zc.x1; xx <= zc.x2; xx++) zc.cells.push([xx, yy]); zc.area = zc.cells.length; }
        G.zones.push(zc);
      }
      /* 가구 복원(같은 uid·paidCost) */
      for (var j = 0; j < prep.insts.length; j++) {
        var ic = JSON.parse(JSON.stringify(prep.insts[j]));
        if (!instByUid(ic.uid)) G.instances.push(ic);
      }
      if (G.m52sets) G.m52sets[prep.zone.id] = prep.rec;
      /* 환급 되돌리기 */
      var back = (G.daily.refunds || 0) - prep.refBefore;
      if (back > 0) { G.cash -= back; G.daily.refunds = Math.max(0, (G.daily.refunds || 0) - back); }
      reindexZones(); reindexInstances(); bumpTopology(); refreshZones();
      saveState(true); updateHud();
    } catch (e0) {}
    m52Stat.relocCancel++;
    try { showToast('↩ 자리 옮기기를 취소했어요 — 원래 세트 그대로'); } catch (e1) {}
    return true;
  }
  try {
    var __m52CancelPreset = m43CancelPreset;
    m43CancelPreset = function (silent) {
      var hadReloc = !!m52Reloc;
      var ret = __m52CancelPreset.apply(this, arguments);
      try { if (hadReloc && !m43Preset && m52Reloc) m52RelocRestore(); } catch (e0) {}
      return ret;
    };
  } catch (eCP52) {}

  /* 가구 하나씩: 선택 가구 옮기기 / 회전 / 삭제 */
  function m52ItemMoveStart() {
    try {
      var sel = selected; if (!sel || sel.kind !== 'inst') return false;
      var inst = instByUid(sel.id); if (!inst) return false;
      if ((inst.reserved && inst.reserved.length > 0) || inst.state === 'in_use') { showToast('👤 손님이 이용 중인 가구는 옮길 수 없어요'); return false; }
      var zoneId = m52InstEdit ? m52InstEdit.zoneId : null;
      var def = ITEM_BY_ID[inst.itemId];
      /* 인덱스에서 잠시 빼기 */
      var idx = G.instances.indexOf(inst); if (idx >= 0) G.instances.splice(idx, 1);
      reindexInstances();
      m52MoveItem = { inst: inst, def: def, zoneId: zoneId, ox: inst.x, oy: inst.y, orot: inst.rot || 0, rot: inst.rot || 0 };
      try { selected = null; updateInspector(); } catch (e0) {}
      try { renderStrip(); updateHud(); } catch (e1) {}
      try { showToast('↔️ ' + def.emoji + ' ' + def.name + ' — 놓을 자리를 탭하세요'); } catch (e2) {}
      return true;
    } catch (e) { return false; }
  }
  function m52ItemMoveCancel() {
    if (!m52MoveItem) return;
    var mv = m52MoveItem; m52MoveItem = null;
    try {
      mv.inst.x = mv.ox; mv.inst.y = mv.oy; mv.inst.rot = mv.orot;
      G.instances.push(mv.inst); reindexInstances(); bumpTopology(); saveState(true); updateHud();
      selected = { kind: 'inst', id: mv.inst.uid }; updateInspector();
    } catch (e0) {}
    try { window.__M43_GHOST__ = null; } catch (e1) {}
  }
  function m52MoveValid(mv, tx, ty) {
    try {
      var def = mv.def; var fp = footprintWorld(def, mv.rot, tx, ty);
      for (var i = 0; i < fp.length; i++) {
        var c = fp[i];
        if (!inBounds(c[0], c[1])) return '부지 밖이에요';
        var t = G.tiles[c[1]][c[0]];
        if (t.wall || t.door) return '벽·문 위에는 못 놓아요';
        if (t.floor === 'road') return '도로 위에는 못 놓아요';
        if (INST_AT.has(key2(c[0], c[1]))) return '다른 가구가 있어요';
      }
      var z = zoneAt(tx, ty);
      if (def.allowedZones[0] !== '*' && (!z || def.allowedZones.indexOf(z.type) === -1)) return '구역 밖이에요';
      for (var j = 0; j < fp.length; j++) { var zz = zoneAt(fp[j][0], fp[j][1]); if (z !== zz) return '한 구역 안에만 놓을 수 있어요'; }
      return '';
    } catch (e) { return '놓을 수 없어요'; }
  }
  function m52MoveCommit(tx, ty) {
    if (!m52MoveItem) return false;
    var mv = m52MoveItem;
    var why = m52MoveValid(mv, tx, ty);
    if (why) { try { showToast('❌ ' + why); } catch (e0) {} return false; }
    m52MoveItem = null;
    try {
      mv.inst.x = tx; mv.inst.y = ty; mv.inst.rot = mv.rot;
      G.instances.push(mv.inst); reindexInstances(); bumpTopology(); refreshZones();
      selected = { kind: 'inst', id: mv.inst.uid };
      saveState(true); updateInspector(); updateHud();
      window.__M43_GHOST__ = null;
      m52Stat.itemMoves++; m52Last.move = { uid: mv.inst.uid, from: [mv.ox, mv.oy], to: [tx, ty], rot: mv.rot };
      showToast('🪑 ' + mv.def.name + ' 옮기기 완료');
      AudioFX.play('place');
    } catch (e1) { return false; }
    return true;
  }
  function m52ItemRotate() {
    try {
      var sel = selected; if (!sel || sel.kind !== 'inst') return false;
      var inst = instByUid(sel.id); if (!inst) return false;
      var def = ITEM_BY_ID[inst.itemId];
      if (!def.rotatable && def.placement !== 'floor') { showToast('회전할 수 없는 가구예요'); return false; }
      var oldRes = (inst.reserved || []).slice();
      for (var r = 1; r <= 3; r++) {
        var nr = ((inst.rot || 0) + r) % 4;
        var fp = footprintWorld(def, nr, inst.x, inst.y); var ok = true;
        for (var i = 0; i < fp.length; i++) {
          var c = fp[i];
          if (!inBounds(c[0], c[1])) { ok = false; break; }
          var t = G.tiles[c[1]][c[0]];
          if (t.wall || t.door || t.floor === 'road') { ok = false; break; }
          var uidHere = INST_AT.get(key2(c[0], c[1]));
          if (uidHere && uidHere !== inst.uid) { ok = false; break; }
        }
        if (ok) {
          inst.rot = nr; reindexInstances(); bumpTopology(); refreshZones(); saveState(true); updateHud();
          m52Stat.itemRots++; m52Last.rot = { uid: inst.uid, rot: nr };
          showToast('↻ ' + def.name + ' 회전!'); AudioFX.play('tap');
          return true;
        }
      }
      showToast('↻ 여기서는 돌릴 자리가 부족해요'); return false;
    } catch (e) { return false; }
  }

  /* 가구 옮기기 중 view 탭/이동 가로채기 */
  var m52ViewWrapped = false;
  function m52EnsureViewWrap() {
  if (m52ViewWrapped) return;
  try {
    var V52 = m52View();
    if (V52 && V52.pointerUp) {
      m52ViewWrapped = true;
      var __m52PtrUp = V52.pointerUp;
      V52.pointerUp = function (e) {
        if (m52MoveItem && e) {
          try {
            var r = viewport.getBoundingClientRect();
            var p = { x: e.clientX - r.left, y: e.clientY - r.top };
            var t = V52.screenToTile(p.x, p.y);
            if (t) {
              /* 최초 탭: 미리보기 위치로 이동 / 같은 칸 다시 탭: 확정 */
              if (m52MoveItem.__ghost && m52MoveItem.__gx === t.x && m52MoveItem.__gy === t.y) { m52MoveCommit(t.x, t.y); }
              else {
                m52MoveItem.__gx = t.x; m52MoveItem.__gy = t.y; m52MoveItem.__ghost = true;
                var why = m52MoveValid(m52MoveItem, t.x, t.y);
                var def = m52MoveItem.def; var fp = footprintWorld(def, m52MoveItem.rot, t.x, t.y);
                window.__M43_GHOST__ = { show: true, ok: !why, kind: 'item', cells: fp, item: { id: def.id, x: t.x, y: t.y, rot: m52MoveItem.rot },
                  label: why ? ('❌ ' + why) : ('🪑 ' + def.name + ' · 한 번 더 탭하면 놓기') };
                updateHud();
              }
            }
          } catch (e0) {}
          return;
        }
        return __m52PtrUp.apply(this, arguments);
      };
      var __m52PtrMove = V52.pointerMove;
      V52.pointerMove = function (e) {
        if (m52MoveItem && e && e.pointerType === 'mouse') {
          try {
            var r = viewport.getBoundingClientRect();
            var t = V52.screenToTile(e.clientX - r.left, e.clientY - r.top);
            if (t) {
              m52MoveItem.__gx = t.x; m52MoveItem.__gy = t.y; m52MoveItem.__ghost = true;
              var why = m52MoveValid(m52MoveItem, t.x, t.y);
              var def = m52MoveItem.def; var fp = footprintWorld(def, m52MoveItem.rot, t.x, t.y);
              window.__M43_GHOST__ = { show: true, ok: !why, kind: 'item', cells: fp, item: { id: def.id, x: t.x, y: t.y, rot: m52MoveItem.rot },
                label: why ? ('❌ ' + why) : ('🪑 ' + def.name + ' · 탭하면 놓기') };
            }
          } catch (e1) {}
          return;
        }
        if (m52MoveItem) return;
        return __m52PtrMove.apply(this, arguments);
      };
    }
  } catch (eV52) {}
  }
  m52EnsureViewWrap();

  /* 바 클릭 처리 */
  try {
    document.addEventListener('click', function (e) {
      var tg = e && e.target; if (!tg || !tg.closest) return;
      var btn = tg.closest('[data-m52a]'); if (!btn) return;
      e.preventDefault(); e.stopPropagation();
      var act = btn.getAttribute('data-m52a');
      var sel = (typeof selected !== 'undefined') ? selected : null;
      var z = (sel && sel.kind === 'zone') ? zoneById(sel.id) : null;
      try {
        if (act === 'whole') { m52SetMode = 'whole'; m52Stat.settap++; }
        else if (act === 'each') {
          m52SetMode = 'each';
          if (z) { m52InstEdit = { zoneId: z.id }; m52Stat.instedit++; try { selected = null; updateInspector(); } catch (e0) {} }
        }
        else if (act === 'back') { m52SetMode = 'root'; m52InstEdit = null; }
        else if (act === 'done' || act === 'idone') { m52SetMode = 'root'; m52InstEdit = null; }
        else if (act === 'reloc') { if (z && G.m52sets[z.id]) m52RelocStart(z.id); }
        else if (act === 'delall') { if (z && G.m52sets[z.id]) m52DeleteSetZone(z.id); }
        else if (act === 'imove') { m52ItemMoveStart(); }
        else if (act === 'irot') { m52ItemRotate(); }
        else if (act === 'idel') { if (sel && sel.kind === 'inst') { try { window.__HA_M44__.deleteInst(sel.id, 'm52'); } catch (e1) {} } }
        else if (act === 'movecancel') { m52ItemMoveCancel(); }
      } catch (e2) {}
      try { m52SyncBar(); renderStrip(); updateHud(); } catch (e3) {}
    }, true);
  } catch (eBC52) {}

  /* 내부 편집 상태가 풀리면(구역 선택 해제 등) 정리 */
  try {
    var __m52UpdateHud = updateHud;
    updateHud = function () {
      var r = __m52UpdateHud.apply(this, arguments);
      try { m52SyncBar(); } catch (e0) {}
      return r;
    };
  } catch (eHUD52) {}

  /* ================================================================
   * 11) 주기 동기화: 세트 바 · 5★ 배지 위치(확률표 비겹침)
   * ================================================================ */
  var m52LastBadgePos = null;
  function m52FixLegendaryBadge() {
    try {
      var fx = document.getElementById('m50RarFx');
      if (!fx || fx.hidden) return;
      var badge = fx.querySelector('.m50-rf-badge'); if (!badge) return;
      var dome = fx.querySelector('.m50-rf-dome');
      var odds = document.getElementById('m50BellOdds');
      var vh = (window.innerHeight || 800), vw = (window.innerWidth || 384);
      var badgeH = badge.offsetHeight || 26;
      var domeTop = dome ? dome.getBoundingClientRect().top : vh * 0.44 - 54;
      var minTop = 8;
      if (odds) { var orr = odds.getBoundingClientRect(); minTop = Math.max(minTop, orr.bottom + 4); }
      var topPx = Math.max(minTop, domeTop - badgeH - 4);
      /* 돔 위 공간이 확률표와 겹치면 확률표 바로 아래·돔 위 가운데에 놓는다 */
      if (topPx + badgeH > domeTop - 2) topPx = Math.max(minTop, domeTop - badgeH - 2);
      badge.style.top = Math.round(topPx + badgeH / 2) + 'px';
      badge.style.transform = 'translate(-50%, -50%)';
      badge.style.setProperty('--m52badge', '1');
      m52LastBadgePos = { top: Math.round(topPx), h: badgeH, domeTop: Math.round(domeTop), oddsBottom: odds ? Math.round(odds.getBoundingClientRect().bottom) : null, vh: vh };
    } catch (e0) {}
  }
  try {
    if (typeof setInterval === 'function') {
      setInterval(function () {
        try { m52EnsureViewWrap(); } catch (e0a) {}
        try { m52SyncBar(); } catch (e0) {}
        try { m52FixLegendaryBadge(); } catch (e1) {}
      }, 180);
    }
  } catch (eInt52) {}

  /* ================================================================
   * 12) 공개 API (테스트·진단)
   * ================================================================ */
  window.__HA_M52__ = {
    build: 'M5.2',
    /* M6.7.16 — m6716 시설 라이프 레이어가 이번 프레임 포즈 목록(byInst·byCat·groups)을 그대로 읽는다 (JSON 복제 없음) */
    _frame: function (t) { return m52BuildFrame(t); },
    prices: function () { return JSON.parse(JSON.stringify({ sets: M52_PRICES, roomRate: M52_ROOM_RATE, bedUp: M52_BED_UP, startCash: 3000 })); },
    econ: m52IsEcon,
    roomSets: function () { return JSON.parse(JSON.stringify(M52_ROOM_SETS)); },
    rotateXY: function (x, y, H) { return [H - 1 - y, x]; },
    quotes: function () { return JSON.parse(JSON.stringify(M52_QUOTES)); },
    charSkip: m52CharSkip,
    anchor: m52Anchor,
    poseList: function () {
      var t = (typeof performance !== 'undefined' && performance.now) ? performance.now() / 1000 : 0;
      var fr = m52BuildFrame(t); var out = [];
      for (var i = 0; i < fr.list.length; i++) {
        var sp = fr.list[i];
        out.push({ gid: sp.gid, kind: sp.kind, variant: sp.variant, instUid: sp.inst.uid, itemId: sp.inst.itemId, seat: sp.seat,
          wx: Math.round((sp.wx !== undefined ? sp.wx : sp.anchor.x) * 100) / 100, wz: Math.round((sp.wz !== undefined ? sp.wz : sp.anchor.z) * 100) / 100, wy: sp.wy, dir: sp.dir || 0,
          phase: sp.phaseT < 0.34 ? 'enter' : 'loop', phaseT: Math.round(sp.phaseT * 100) / 100,
          H: sp.H ? { x: sp.H.x, z: sp.H.z } : null, F: sp.F ? { x: sp.F.x, z: sp.F.z } : null,
          anchor: sp.anchor ? { x: sp.anchor.x, z: sp.anchor.z, wy: sp.anchor.wy } : null,
          grade: sp.grade || 1, state: sp.g.state, bubble: sp.g.bubble || '' });
      }
      return out;
    },
    poseState: function () { return JSON.parse(JSON.stringify(m52PoseStates)); },
    exitFxCount: function () { return m52ExitFx.length; },
    sets: function () { return G && G.m52sets ? JSON.parse(JSON.stringify(G.m52sets)) : {}; },
    setBar: function () {
      var bar = document.getElementById('m52SetBar');
      if (!bar) return { exists: false };
      var btns = [];
      try { var bs = bar.querySelectorAll('[data-m52a]'); for (var i = 0; i < bs.length; i++) btns.push({ act: bs[i].getAttribute('data-m52a'), text: (bs[i].textContent || '').trim(), rect: (function (r) { return { x0: Math.round(r.left), y0: Math.round(r.top), x1: Math.round(r.right), y1: Math.round(r.bottom), w: Math.round(r.width), h: Math.round(r.height) }; })(bs[i].getBoundingClientRect()) }); } catch (e0) {}
      var r = null; try { var rb = bar.getBoundingClientRect(); r = { x0: Math.round(rb.left), y0: Math.round(rb.top), x1: Math.round(rb.right), y1: Math.round(rb.bottom), w: Math.round(rb.width), h: Math.round(rb.height) }; } catch (e1) {}
      return { exists: true, hidden: !!bar.hidden, mode: bar.getAttribute('data-mode') || '', text: (bar.innerText || bar.textContent || '').replace(/\s+/g, ' ').trim(), btns: btns, rect: r };
    },
    mode: function () { return m52SetMode; },
    setMode: function (m) { if (m) { m52SetMode = m; m52SyncBar(); } return m52SetMode; },
    instEdit: function () { return m52InstEdit ? m52InstEdit.zoneId : null; },
    moveItem: function () { return m52MoveItem ? { uid: m52MoveItem.inst.uid, gx: m52MoveItem.__gx, gy: m52MoveItem.__gy } : null; },
    moveCommit: function (tx, ty) { return m52MoveCommit(tx, ty); },
    moveCancel: m52ItemMoveCancel,
    itemRotate: m52ItemRotate,
    deleteSet: m52DeleteSetZone,
    reloc: m52RelocStart,
    relocState: function () { return m52Reloc ? { oldZoneId: m52Reloc.oldZoneId, key: m52Reloc.key, refund: m52Reloc.prep.refund } : null; },
    relocCancel: function () { try { m43CancelPreset(true); } catch (e) {} return !!m52Reloc; },
    stampBuild: m52PresetBuildNow,
    deselect: function () { try { selected = null; if (typeof m43UpdateBar === 'function') m43UpdateBar(); if (typeof updateInspector === 'function') updateInspector(); if (typeof renderStrip === 'function') renderStrip(); } catch (e) {} },
    _best: function (key) { try { var p = (typeof M43_PRESET_BY_KEY !== 'undefined' ? M43_PRESET_BY_KEY[key] : null) || (typeof M46_BY_KEY !== 'undefined' ? M46_BY_KEY[key] : null); if (!p) return 'nopreset'; var b = m43PresetBestSpot(p); return b ? { rect: b.rect, total: b.quote.total, score: b.score, w: p.w, h: p.h } : null; } catch (e) { return 'ERR:' + String(e && e.stack || e); } },
    overlaySeen: function () { return m52OverlayCount; },
    overlayErr: function () { return window.__HA_M52_ERR__ || null; },
    _choose: function (gid) { try { var g = G.guests.find(function (x) { return x.id === gid; }); if (!g) return 'noguest'; var r = chooseService(g); return r ? { zone: r.zone.type, inst: r.inst.itemId, path: (r.path || []).length } : null; } catch (e) { return 'err:' + e; } },
    _chance: function (gid) { try { var g = G.guests.find(function (x) { return x.id === gid; }); var o = {}; for (var i = 0; i < G.zones.length; i++) { var z = G.zones[i]; if (z.status !== 'valid') continue; o[z.type] = m52ServiceChance(g, z); } return { ar: g.kind && g.kind.ar ? g.kind.ar.arch : '', ch: o, svc: g.servicesCount, tried: g.triedZones ? g.triedZones.length : -1 }; } catch (e) { return 'err:' + e; } },
    addFloat: function (tx, ty, text, color) { try { addFloat((tx + 0.5) * TILE, ty * TILE, text, color); return true; } catch (e) { return false; } },
    floatsNow: function () { try { return JSON.parse(JSON.stringify(window.__HA_M52_FLOATS__ || [])); } catch (e) { return []; } },
    setRefund: function (zid) { return m52SetRefund(G && G.m52sets ? G.m52sets[zid] : null); },
    badgePos: function () { return m52LastBadgePos; },
    stats: function () { return JSON.parse(JSON.stringify(m52Stat)); },
    last: function () { return JSON.parse(JSON.stringify(m52Last)); },
    resetStats: function () { m52Stat = { settap: 0, whole: 0, del: 0, move: 0, instedit: 0, itemMoves: 0, itemRots: 0, stampTap: 0, reloc: 0, relocCancel: 0 }; return true; },
    disposeAll: function () { m52PoseStates = {}; m52ExitFx = []; m52Frame = { t: -1, byInst: {}, byGid: {}, list: [] }; m52InstEdit = null; m52MoveItem = null; m52Reloc = null; m52SetMode = 'root'; return true; }
  };
  /* m43ApplyPreset 내부 훅 연결 */
  try { window.__HA_M52_AFTER_APPLY__ = m52AfterApplyPreset; } catch (eHK) {}
