
  /* ==================================================================
   * M5.4 — 퀄리티 집중 패치
   *   ① 침대 와상 이불·베개 아이소메트릭 리디자인 (Canvas 2D · 아틀라스 재굽기 0)
   *   ② 프런트 직원 무조건 데스크 '안쪽' 배치 + 벽→직원→상판 깊이 정렬
   *   ③ UI 옥에 티 (토스트 폭/시트 회피 · '설치하는 중' 배너 상태 · 플로팅 텍스트 겹침)
   *   ④ 식당 튜토리얼 자금 게이트 (cash >= 레스토랑 세트 비용일 때만 1회 시작)
   *   ⑤ 튜토리얼 카메라 호흡 (줌 인 ↔ 풀샷 · 사용자 드래그/핀치 시 즉시 양보)
   * ================================================================== */
  try { if (typeof window !== 'undefined') window.__M54_ACTIVE__ = true; } catch (eM54A) {}

  function m54Ms() { try { return (typeof performance !== 'undefined' && performance.now) ? performance.now() : Date.now(); } catch (e) { return Date.now(); } }
  function m54Clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function m54Hash(n) { var x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
  function m54Num(n) { return Math.round(n).toLocaleString(); }

  /* ================================================================
   * 1) 침대 와상 — 이불·베개 아이소메트릭 드로잉 (M5.4.1 정밀 보정)
   *    - m52DrawPose('bed') 가 m54DrawBedScene 을 우선 호출한다
   *    - M541_BED: 30종 침대의 베이크 3D 모델 실측표 (단위=타일, along a=머리 0 → 발 2 / across b=폭)
   *        ys  = 매트리스(시트) 윗면 높이 · yd = 이불 윗면 높이 · a1 = 이불 발치 끝
   *        b0/b1 = 이불 좌우 폭 · sa0..sb1 = 매트리스 윗면(시트) 영역
   *        pl  = 베개 [{a0,a1,b0,b1,t=윗면,b=밑면}] · gl = 좌석별 손님 머리 가로 위치
   *        sh  = 1 원형 침대 · 2 해먹(처짐 곡면) · 3 이불 오버레이 생략(이층 벙커) · rad = 모서리 반경
   *    - 이불·시트·베개·손님 머리를 모두 실측 매트리스 안쪽에만 놓는다 (프레임 밖 삐져나옴 0)
   * ================================================================ */
  var M541_BED = {
    bed_001: { ys: 0.29, yd: 0.394, a1: 1.85, b0: 0.08, b1: 0.92, sa0: 0.13, sa1: 1.87, sb0: 0.10, sb1: 0.90, pl: [{ a0: 0.26, a1: 0.54, b0: 0.26, b1: 0.74, t: 0.445, b: 0.29 }], gl: [0.5] },
    bed_002: { ys: 0.34, yd: 0.46, a1: 1.62, b0: 0.22, b1: 0.78, sa0: 0.38, sa1: 1.62, sb0: 0.22, sb1: 0.78, pl: [{ a0: 0.45, a1: 0.67, b0: 0.29, b1: 0.71, t: 0.505, b: 0.435 }], gl: [0.5] },
    bed_003: { ys: 0.50, yd: 0.52, a1: 1.74, b0: 0.24, b1: 0.76, sa0: 0.16, sa1: 1.74, sb0: 0.22, sb1: 0.78, pl: [{ a0: 0.40, a1: 0.64, b0: 0.30, b1: 0.70, t: 0.595, b: 0.525 }], gl: [0.5], sh: 2, curve: 0.66 },
    bed_004: { ys: 0.805, yd: 0.812, a1: 1.86, b0: 0.10, b1: 0.90, sa0: 0.14, sa1: 1.86, sb0: 0.10, sb1: 0.90, pl: [{ a0: 0.25, a1: 0.51, b0: 0.21, b1: 0.79, t: 0.8675, b: 0.7925 }], gl: [0.5] },
    bed_005: { ys: 0.21, yd: 0.236, a1: 1.83, b0: 0.14, b1: 0.86, sa0: 0.17, sa1: 1.83, sb0: 0.14, sb1: 0.86, pl: [{ a0: 0.19, a1: 0.45, b0: 0.25, b1: 0.75, t: 0.295, b: 0.205 }], gl: [0.5] },
    bed_006: { ys: 0.18, yd: 0.276, a1: 1.84, b0: 0.11, b1: 0.89, sa0: 0.17, sa1: 1.83, sb0: 0.12, sb1: 0.88, pl: [{ a0: 0.29, a1: 0.47, b0: 0.24, b1: 0.76, t: 0.31, b: 0.14 }], gl: [0.5] },
    bed_007: { ys: 0.38, yd: 0.478, a1: 1.87, b0: 0.10, b1: 0.90, sa0: 0.15, sa1: 1.85, sb0: 0.13, sb1: 0.87, pl: [{ a0: 0.27, a1: 0.53, b0: 0.162, b1: 0.838, t: 0.533, b: 0.367 }], gl: [0.5] },
    bed_008: { ys: 0.34, yd: 0.441, a1: 1.85, b0: 0.08, b1: 0.92, sa0: 0.14, sa1: 1.88, sb0: 0.095, sb1: 0.905, pl: [{ a0: 0.145, a1: 0.415, b0: 0.2334, b1: 0.7666, t: 0.4625, b: 0.3775 }], gl: [0.5] },
    bed_009: { ys: 0.34, yd: 0.441, a1: 1.85, b0: 0.08, b1: 0.92, sa0: 0.14, sa1: 1.88, sb0: 0.095, sb1: 0.905, pl: [{ a0: 0.145, a1: 0.415, b0: 0.2334, b1: 0.7666, t: 0.4625, b: 0.3775 }], gl: [0.5] },
    bed_010: { ys: 0.35, yd: 0.456, a1: 1.85, b0: 0.12, b1: 0.88, sa0: 0.14, sa1: 1.88, sb0: 0.10, sb1: 0.90, pl: [{ a0: 0.25, a1: 0.55, b0: 0.13, b1: 0.47, t: 0.58, b: 0.46 }, { a0: 0.25, a1: 0.55, b0: 0.53, b1: 0.87, t: 0.58, b: 0.46 }], gl: [0.30, 0.70] },
    bed_011: { ys: 0.392, yd: 0.398, a1: 1.80, b0: 0.10, b1: 0.90, sa0: 0.20, sa1: 1.80, sb0: 0.10, sb1: 0.90, pl: [{ a0: 0.31, a1: 0.61, b0: 0.12, b1: 0.88, t: 0.495, b: 0.385 }], gl: [0.5] },
    bed_012: { ys: 0.17, yd: 0.415, a1: 1.83, b0: 0.13, b1: 0.87, sa0: 0.15, sa1: 1.85, sb0: 0.11, sb1: 0.89, pl: [{ a0: 0.31, a1: 0.57, b0: 0.25, b1: 0.75, t: 0.44, b: 0.32 }], gl: [0.5], nosheet: 1 },
    bed_013: { ys: 0.34, yd: 0.441, a1: 1.85, b0: 0.08, b1: 1.92, sa0: 0.14, sa1: 1.88, sb0: 0.095, sb1: 1.905, pl: [{ a0: 0.145, a1: 0.415, b0: 0.2095, b1: 0.9535, t: 0.4625, b: 0.3775 }, { a0: 0.145, a1: 0.415, b0: 1.0465, b1: 1.7905, t: 0.4625, b: 0.3775 }], gl: [0.5815, 1.4185] },
    bed_014: { ys: 0.40, yd: 0.492, a1: 1.63, b0: 0.10, b1: 0.90, sa0: 0.11, sa1: 1.57, sb0: 0.12, sb1: 0.88, pl: [{ a0: 0.216, a1: 0.464, b0: 0.162, b1: 0.838, t: 0.5556, b: 0.395 }], gl: [0.5] },
    bed_015: { ys: 0.34, yd: 0.441, a1: 1.85, b0: 0.08, b1: 0.92, sa0: 0.14, sa1: 1.88, sb0: 0.095, sb1: 0.905, pl: [{ a0: 0.145, a1: 0.415, b0: 0.2334, b1: 0.7666, t: 0.4625, b: 0.3775 }], gl: [0.5] },
    bed_016: { ys: 0.34, yd: 0.417, a1: 1.865, b0: 0.14, b1: 1.86, sa0: 0.13, sa1: 1.89, sb0: 0.15, sb1: 1.85, pl: [{ a0: 0.18, a1: 0.42, b0: 0.275, b1: 0.825, t: 0.48, b: 0.40 }, { a0: 0.18, a1: 0.42, b0: 1.175, b1: 1.725, t: 0.48, b: 0.40 }], gl: [0.55, 1.45] },
    bed_017: { ys: 0.34, yd: 0.441, a1: 1.85, b0: 0.08, b1: 0.92, sa0: 0.14, sa1: 1.88, sb0: 0.095, sb1: 0.905, pl: [{ a0: 0.145, a1: 0.415, b0: 0.2334, b1: 0.7666, t: 0.4625, b: 0.3775 }], gl: [0.5] },
    bed_018: { ys: 0.34, yd: 0.441, a1: 1.85, b0: 0.08, b1: 0.92, sa0: 0.14, sa1: 1.88, sb0: 0.095, sb1: 0.905, pl: [{ a0: 0.145, a1: 0.415, b0: 0.2334, b1: 0.7666, t: 0.4625, b: 0.3775 }], gl: [0.5] },
    bed_019: { ys: 0.34, yd: 0.441, a1: 1.85, b0: 0.08, b1: 1.92, sa0: 0.14, sa1: 1.88, sb0: 0.095, sb1: 1.905, pl: [{ a0: 0.145, a1: 0.415, b0: 0.2095, b1: 0.9535, t: 0.4625, b: 0.3775 }, { a0: 0.145, a1: 0.415, b0: 1.0465, b1: 1.7905, t: 0.4625, b: 0.3775 }], gl: [0.5815, 1.4185] },
    bed_020: { ys: 0.345, yd: 0.36, a1: 1.64, b0: 0.36, b1: 1.64, sa0: 0.26, sa1: 1.74, sb0: 0.26, sb1: 1.74, pl: [{ a0: 0.49, a1: 0.91, b0: 0.51, b1: 0.99, t: 0.47, b: 0.37 }, { a0: 0.49, a1: 0.91, b0: 1.01, b1: 1.49, t: 0.47, b: 0.37 }], gl: [0.75, 1.25], sh: 1, rad: 0.55 },
    bed_021: { ys: 0.34, yd: 0.441, a1: 1.85, b0: 0.08, b1: 0.92, sa0: 0.14, sa1: 1.88, sb0: 0.095, sb1: 0.905, pl: [{ a0: 0.145, a1: 0.415, b0: 0.2334, b1: 0.7666, t: 0.4625, b: 0.3775 }], gl: [0.5] },
    bed_022: { ys: 0.34, yd: 0.441, a1: 1.85, b0: 0.08, b1: 0.92, sa0: 0.14, sa1: 1.88, sb0: 0.095, sb1: 0.905, pl: [{ a0: 0.145, a1: 0.415, b0: 0.2334, b1: 0.7666, t: 0.4625, b: 0.3775 }], gl: [0.5] },
    bed_023: { ys: 0.34, yd: 0.458, a1: 1.85, b0: 0.08, b1: 0.92, sa0: 0.14, sa1: 1.88, sb0: 0.095, sb1: 0.905, pl: [{ a0: 0.145, a1: 0.415, b0: 0.2334, b1: 0.7666, t: 0.4625, b: 0.3775 }], gl: [0.5] },
    bed_024: { ys: 0.34, yd: 0.441, a1: 1.85, b0: 0.08, b1: 0.92, sa0: 0.14, sa1: 1.88, sb0: 0.095, sb1: 0.905, pl: [{ a0: 0.145, a1: 0.415, b0: 0.2334, b1: 0.7666, t: 0.4625, b: 0.3775 }], gl: [0.5] },
    bed_025: { ys: 0.34, yd: 0.441, a1: 1.85, b0: 0.08, b1: 1.92, sa0: 0.14, sa1: 1.88, sb0: 0.095, sb1: 1.905, pl: [{ a0: 0.145, a1: 0.415, b0: 0.2095, b1: 0.9535, t: 0.4625, b: 0.3775 }, { a0: 0.145, a1: 0.415, b0: 1.0465, b1: 1.7905, t: 0.4625, b: 0.3775 }], gl: [0.5815, 1.4185] },
    bed_026: { ys: 0.382, yd: 0.426, a1: 1.86, b0: 0.12, b1: 1.88, sa0: 0.17, sa1: 1.87, sb0: 0.12, sb1: 1.88, pl: [{ a0: 0.16, a1: 0.40, b0: 0.256, b1: 0.926, t: 0.48, b: 0.40 }, { a0: 0.16, a1: 0.40, b0: 1.074, b1: 1.744, t: 0.48, b: 0.40 }], gl: [0.591, 1.409] },
    bed_027: { ys: 0.50, yd: 0.52, a1: 1.82, b0: 0.24, b1: 0.76, sa0: 0.10, sa1: 1.82, sb0: 0.22, sb1: 0.78, pl: [{ a0: 0.30, a1: 0.54, b0: 0.30, b1: 0.70, t: 0.595, b: 0.525 }], gl: [0.5], sh: 2, curve: 0.76 },
    bed_028: { ys: 0.34, yd: 0.441, a1: 1.85, b0: 0.08, b1: 1.92, sa0: 0.14, sa1: 1.88, sb0: 0.095, sb1: 1.905, pl: [{ a0: 0.145, a1: 0.415, b0: 0.2095, b1: 0.9535, t: 0.4625, b: 0.3775 }, { a0: 0.145, a1: 0.415, b0: 1.0465, b1: 1.7905, t: 0.4625, b: 0.3775 }], gl: [0.5815, 1.4185] },
    bed_029: { ys: 0.34, yd: 0.441, a1: 1.85, b0: 0.08, b1: 0.92, sa0: 0.14, sa1: 1.88, sb0: 0.095, sb1: 0.905, pl: [{ a0: 0.145, a1: 0.415, b0: 0.2334, b1: 0.7666, t: 0.4625, b: 0.3775 }], gl: [0.5] },
    bed_030: { ys: 0.30, yd: 0.392, a1: 1.87, b0: 0.11, b1: 1.89, sa0: 0.12, sa1: 1.88, sb0: 0.10, sb1: 1.90, pl: [{ a0: 0.21, a1: 0.47, b0: 0.256, b1: 0.926, t: 0.485, b: 0.395 }, { a0: 0.21, a1: 0.47, b0: 1.074, b1: 1.744, t: 0.485, b: 0.395 }], gl: [0.591, 1.409] }
  };
  var M541_DEF = { ys: 0.34, yd: 0.441, a1: 1.85, b0: 0.08, b1: 0.92, sa0: 0.14, sa1: 1.88, sb0: 0.095, sb1: 0.905,
    pl: [{ a0: 0.145, a1: 0.415, b0: 0.2334, b1: 0.7666, t: 0.4625, b: 0.3775 }], gl: [0.5] };
  /* 손님 스프라이트 안에서 얼굴(머리) 중심·가슴선이 차지하는 세로 비율 (실측: 얼굴 0.48 · 가슴 0.66) */
  var M541_GUEST = { headRow: 0.48, chestRow: 0.66, scale: 1.12 };
  var M541_CEL = 0.7431448254773942;   /* meta.el(42°) cos — 화면에서 세로 낙차 비율 */
  /* 이전 버전 호환: 침대별 이불 윗면 높이 표 */
  function m54BedTopsCompat() {
    var t = {}; for (var k in M541_BED) if (Object.prototype.hasOwnProperty.call(M541_BED, k)) t[k] = M541_BED[k].yd;
    return t;
  }
  /* 1★ 포근 베이지 · 2★ 소프트 블루 · 3★ 크림 골드 · 4★ 블러시 로즈 · 5★ 로열 아이보리 라벤더 */
  var M54_BLANKET_PAL = {
    1: { top: '#fdf0d8', mid: '#f4e0bf', low: '#e6caa0', deep: '#c7a273', cuff: '#fffbf1', line: '#ad8860', fold: '#d5b98d', hi: '#fffdf6' },
    2: { top: '#eef6ff', mid: '#dbeafb', low: '#c4daf3', deep: '#9dbde3', cuff: '#ffffff', line: '#86a8d2', fold: '#b8d2ef', hi: '#ffffff' },
    3: { top: '#fff8dd', mid: '#f6e7b8', low: '#e9d28d', deep: '#c9a559', cuff: '#fffdf2', line: '#ab8947', fold: '#dcc384', hi: '#fffef4' },
    4: { top: '#fff0f1', mid: '#f9dde1', low: '#eec6cd', deep: '#cf9fa9', cuff: '#fffcfc', line: '#b98894', fold: '#e3bcc4', hi: '#fffafa' },
    5: { top: '#f8f4ff', mid: '#ebe3fb', low: '#d9cdf3', deep: '#b3a2d8', cuff: '#ffffff', line: '#9a89c4', fold: '#cbbdec', hi: '#ffffff' }
  };
  function m54BedBaseId(inst) { try { var d = ITEM_BY_ID[inst.itemId]; return (d && d.baseItemId) ? d.baseItemId : inst.itemId; } catch (e) { return inst.itemId; } }
  /* 월드(x,z) → 침대 로컬 발자국 좌표(0..w0, 0..h0) */
  function m54W2L(inst, wx, wz) {
    var d = m52DefDims(ITEM_BY_ID[inst.itemId]); var w0 = d.w, h0 = d.h; var r = m52Rot(inst);
    if (r === 0) return { x: wx - inst.x, z: wz - inst.y };
    if (r === 1) return { x: wz - inst.y, z: inst.x + h0 - wx };
    if (r === 2) return { x: inst.x + w0 - wx, z: inst.y + h0 - wz };
    return { x: inst.y + w0 - wz, z: wx - inst.x };
  }
  /* along(머리→발) · across(폭) 로컬 좌표 → 화면 픽셀 */
  function m54BedPt(a, g, al, ac, wy) {
    var lx = g.alongZ ? ac : al, lz = g.alongZ ? al : ac;
    var w = m52L2W(g.inst, lx, lz);
    return a.project(w.x, wy, w.z);
  }
  function m54PathPts(ctx, pts) {
    if (!pts || !pts.length) return;
    ctx.beginPath(); ctx.moveTo(pts[0].x, pts[0].y);
    for (var i = 1; i < pts.length; i++) ctx.lineTo(pts[i].x, pts[i].y);
    ctx.closePath();
  }
  function m54IsoEllipse(a, g, cAl, cAc, rAl, rAc, wy, N) {
    var pts = []; N = N || 18;
    for (var i = 0; i < N; i++) {
      var ang = (i / N) * Math.PI * 2;
      pts.push(m54BedPt(a, g, cAl + Math.sin(ang) * rAl, cAc + Math.cos(ang) * rAc, wy));
    }
    return pts;
  }
  function m54RoundRectLocal(al0, al1, ac0, ac1, rad, seg) {
    rad = Math.max(0.02, Math.min(rad, (al1 - al0) / 2, (ac1 - ac0) / 2));
    var out = [], i, ang;
    var cs = [[al0 + rad, ac0 + rad, Math.PI, Math.PI * 1.5], [al1 - rad, ac0 + rad, Math.PI * 1.5, Math.PI * 2],
              [al1 - rad, ac1 - rad, 0, Math.PI * 0.5], [al0 + rad, ac1 - rad, Math.PI * 0.5, Math.PI]];
    for (var c = 0; c < 4; c++) {
      for (i = 0; i <= seg; i++) {
        ang = cs[c][2] + (cs[c][3] - cs[c][2]) * (i / seg);
        out.push([cs[c][0] + Math.cos(ang) * rad, cs[c][1] + Math.sin(ang) * rad]);
      }
    }
    return out;
  }
  function m54MapLocal(a, g, locArr, wy, wob) {
    var out = [];
    for (var i = 0; i < locArr.length; i++) {
      var p = m54BedPt(a, g, locArr[i][0] + (wob ? wob[0] : 0), locArr[i][1] + (wob ? wob[1] : 0), wy);
      out.push(p);
    }
    return out;
  }

  function m54BedGeo(sp) {
    var inst = sp.inst; var def = ITEM_BY_ID[inst.itemId];
    var dim = m52DefDims(def); var w0 = dim.w, h0 = dim.h;
    var alongZ = (h0 >= w0);
    var L = alongZ ? h0 : w0, W = alongZ ? w0 : h0;
    var H = m54W2L(inst, sp.H.x, sp.H.z), F = m54W2L(inst, sp.F.x, sp.F.z);
    var aH = alongZ ? H.z : H.x, aF = alongZ ? F.z : F.x;
    var base = m54BedBaseId(inst);
    var T = M541_BED[base] || M541_DEF;
    var tier = m54Clamp((def && def.tier) || 1, 1, 5);
    var gl = (T.gl && T.gl.length) ? T.gl : [W / 2];
    var seat = ((sp.seat || 0) % gl.length + gl.length) % gl.length;
    var bLane = gl[seat];
    var pls = T.pl || M541_DEF.pl;
    var pl = pls[0], pb = 1e9;
    for (var i = 0; i < pls.length; i++) {
      var d = Math.abs((pls[i].b0 + pls[i].b1) / 2 - bLane);
      if (d < pb) { pb = d; pl = pls[i]; }
    }
    var aHead = (pl.a0 + pl.a1) / 2;
    /* 손님 스프라이트 실측 높이 → 가슴선(이불 윗단) */
    var frg = null; try { frg = m52GuestFrame(sp.g, 2); } catch (e0) {}
    var fh = (frg && frg.f) ? frg.f[4] : 96;
    var dhw = fh * M541_GUEST.scale / 96;
    var a0 = aHead + (M541_GUEST.chestRow - M541_GUEST.headRow) * dhw;
    if (a0 < pl.a1 + 0.035) a0 = pl.a1 + 0.035;
    if (a0 > T.a1 - 0.30) a0 = T.a1 - 0.30;
    return { inst: inst, w0: w0, h0: h0, alongZ: alongZ, L: L, W: W, aH: aH, aF: aF, bLane: bLane, base: base, tier: tier, T: T,
      ys: T.ys, yd: T.yd, sa0: T.sa0, sa1: T.sa1, sb0: T.sb0, sb1: T.sb1, a1: T.a1, b0: T.b0, b1: T.b1,
      a0: a0, aHead: aHead, pl: pl, pls: pls, sh: T.sh || 0, rad: T.rad || 0, curve: T.curve || 0, dhw: dhw,
      pal: M54_BLANKET_PAL[tier], breathe: 0 };
  }

  /* 이불 옆 헴: 매트리스 윗면 경계에서 이불 두께만큼만 수직으로 떨어지는 얇은 말림 (프레임 관통 0) */
  function m54DrawBedDrape(a, g, col) {
    var ctx = a.ctx, ppu = a.cam.ppu;
    if (g.sh === 1 || g.sh === 2) return;
    var yTop = g.yd;
    var drop = m54Clamp(g.yd - g.ys + 0.008, 0.025, 0.12);
    var dpx = drop * M541_CEL * ppu;
    var r = g.rad || Math.min(0.05, (g.b1 - g.b0) * 0.12);
    var edges = [
      { al0: g.a0 + r * 0.7, al1: g.a1 - r * 0.7, ac0: g.b0 + 0.010, ac1: g.b0 + 0.010, dB: -1, foot: false },
      { al0: g.a0 + r * 0.7, al1: g.a1 - r * 0.7, ac0: g.b1 - 0.010, ac1: g.b1 - 0.010, dB: 1, foot: false },
      { al0: g.a1 - 0.006, al1: g.a1 - 0.006, ac0: g.b0 + r * 0.7, ac1: g.b1 - r * 0.7, dB: 0, foot: true }
    ];
    for (var e = 0; e < edges.length; e++) {
      var ed = edges[e];
      var ldx = g.alongZ ? ed.dB : (ed.foot ? 1 : 0);
      var ldz = g.alongZ ? (ed.foot ? 1 : 0) : ed.dB;
      var wv = m52L2Wvec(g.inst, ldx, ldz);
      if (wv.x + wv.z < 0.15) continue;          /* 뒤쪽(카메라 반대) 면은 생략 */
      var segN = 6, topPts = [], botPts = [];
      for (var i = 0; i <= segN; i++) {
        var k = i / segN;
        var al = ed.al0 + (ed.al1 - ed.al0) * k, ac = ed.ac0 + (ed.ac1 - ed.ac0) * k;
        var pt = m54BedPt(a, g, al, ac, yTop);
        topPts.push(pt);
        var wvx = Math.sin(k * Math.PI * 3.1 + e * 1.3) * 0.011 * ppu;
        botPts.push({ x: pt.x + wvx, y: pt.y + dpx * (0.88 + 0.12 * Math.cos(k * Math.PI * 3.1 + e)) });
      }
      var mTop = { x: (topPts[0].x + topPts[segN].x) / 2, y: (topPts[0].y + topPts[segN].y) / 2 };
      var mBot = { x: (botPts[0].x + botPts[segN].x) / 2, y: (botPts[0].y + botPts[segN].y) / 2 };
      var grad = ctx.createLinearGradient(mTop.x, mTop.y, mBot.x, mBot.y);
      grad.addColorStop(0, col.mid); grad.addColorStop(0.55, col.low); grad.addColorStop(1, col.deep);
      ctx.save();
      ctx.beginPath(); ctx.moveTo(topPts[0].x, topPts[0].y);
      for (var t1 = 1; t1 <= segN; t1++) ctx.lineTo(topPts[t1].x, topPts[t1].y);
      for (var t2 = segN; t2 >= 0; t2--) ctx.lineTo(botPts[t2].x, botPts[t2].y);
      ctx.closePath();
      ctx.fillStyle = grad; ctx.fill();
      /* 얇은 주름 1~2줄 */
      ctx.strokeStyle = col.line; ctx.globalAlpha = 0.22; ctx.lineWidth = Math.max(1, ppu * 0.010); ctx.lineCap = 'round';
      for (var f = 2; f < segN; f += 2) {
        var t3 = topPts[f], b3 = botPts[f];
        ctx.beginPath(); ctx.moveTo(t3.x + (b3.x - t3.x) * 0.18, t3.y + (b3.y - t3.y) * 0.18);
        ctx.lineTo(t3.x + (b3.x - t3.x) * 0.86, t3.y + (b3.y - t3.y) * 0.86); ctx.stroke();
      }
      /* 밑단 헴 하이라이트 */
      ctx.globalAlpha = 0.40; ctx.strokeStyle = col.cuff; ctx.lineWidth = Math.max(1, ppu * 0.012);
      ctx.beginPath(); ctx.moveTo(botPts[0].x, botPts[0].y - 1);
      for (var t4 = 1; t4 <= segN; t4++) ctx.lineTo(botPts[t4].x, botPts[t4].y - 1);
      ctx.stroke();
      ctx.restore();
    }
  }

  /* 매트리스 위 호텔 화이트 시트 (머리~가슴) — 실측 매트리스 영역 안쪽에만 */
  function m54DrawBedSheet(a, g, col) {
    var ctx = a.ctx, ppu = a.cam.ppu, T = g.T;
    if (g.sh === 2 || (T && T.nosheet)) return;
    var yS = g.ys + 0.006;
    ctx.save();
    if (g.sh === 1) {
      var ep = m54IsoEllipse(a, g, 1.0, 1.0, 0.735, 0.735, yS, 28);
      m54PathPts(ctx, ep);
      var e0 = m54BedPt(a, g, 0.30, 0.30, yS), e1 = m54BedPt(a, g, 1.70, 1.70, yS);
      var eg = ctx.createLinearGradient(e0.x, e0.y, e1.x, e1.y);
      eg.addColorStop(0, '#fffdf9'); eg.addColorStop(0.55, '#fbf4e8'); eg.addColorStop(1, '#f3e8d5');
      ctx.fillStyle = eg; ctx.fill();
      ctx.strokeStyle = col.line; ctx.globalAlpha = 0.28; ctx.lineWidth = Math.max(1, ppu * 0.011); ctx.stroke();
      ctx.restore(); return;
    }
    var aE = Math.min(g.sa1, g.a0 + 0.08);
    var loc = m54RoundRectLocal(g.sa0, aE, g.sb0, g.sb1, 0.05, 3);
    var pts = m54MapLocal(a, g, loc, yS, null);
    m54PathPts(ctx, pts);
    var s0 = m54BedPt(a, g, g.sa0, g.sb0, yS), s1 = m54BedPt(a, g, aE, g.sb1, yS);
    var gr = ctx.createLinearGradient(s0.x, s0.y, s1.x, s1.y);
    gr.addColorStop(0, '#fffdf9'); gr.addColorStop(0.55, '#fbf4e8'); gr.addColorStop(1, '#f3e8d5');
    ctx.fillStyle = gr; ctx.fill();
    ctx.save(); ctx.clip();
    ctx.lineJoin = 'round'; ctx.strokeStyle = col.deep; ctx.globalAlpha = 0.14; ctx.lineWidth = Math.max(3, ppu * 0.045);
    m54PathPts(ctx, pts); ctx.stroke();
    ctx.restore();
    ctx.strokeStyle = col.line; ctx.globalAlpha = 0.28; ctx.lineWidth = Math.max(1, ppu * 0.011); ctx.stroke();
    ctx.restore();
  }

  /* 베개: 실측 베개 영역에 맞춘 납작한 아이소 베개 + 머리 중심 아래 눌림 음영 */
  function m54DrawBedPillow(a, g, p, dentA, dentB, breathe) {
    var ctx = a.ctx, ppu = a.cam.ppu, col = g.pal;
    var cAl = (p.a0 + p.a1) / 2, halfA = (p.a1 - p.a0) / 2, cAc = (p.b0 + p.b1) / 2, halfB = (p.b1 - p.b0) / 2;
    var yP = p.t + 0.006 + breathe * 0.004;
    var yB = Math.max(g.ys + 0.008, p.b);
    function pillowLoc() {
      var N = 30, out = [];
      for (var i = 0; i < N; i++) {
        var ang = (i / N) * Math.PI * 2;
        var cx0 = Math.cos(ang), sy0 = Math.sin(ang);
        var ex = (cx0 < 0 ? -1 : 1) * Math.pow(Math.abs(cx0), 0.5), ey = (sy0 < 0 ? -1 : 1) * Math.pow(Math.abs(sy0), 0.5);
        out.push([cAl + ey * Math.max(0.02, halfA - 0.005), cAc + ex * Math.max(0.02, halfB - 0.005)]);
      }
      return out;
    }
    ctx.save();
    /* 매트리스 위 접촉 그림자 */
    m54PathPts(ctx, m54IsoEllipse(a, g, cAl + 0.02, cAc, halfA * 1.05 + 0.015, halfB * 1.04 + 0.015, g.ys + 0.012, 18));
    ctx.fillStyle = 'rgba(108,80,50,0.20)'; ctx.fill();
    /* 베개 두께(옆면) — 밑면→중간→윗면 3겹으로 둥근 볼륨 (한 겹 slab처럼 보이지 않게) */
    var thick = yP - yB;
    if (thick > 0.02) {
      m54PathPts(ctx, m54MapLocal(a, g, pillowLoc(), yB, null));
      ctx.fillStyle = col.deep; ctx.globalAlpha = 0.50; ctx.fill(); ctx.globalAlpha = 1;
      m54PathPts(ctx, m54MapLocal(a, g, pillowLoc(), yB + thick * 0.45, null));
      ctx.fillStyle = col.low; ctx.fill();
      ctx.strokeStyle = col.line; ctx.globalAlpha = 0.26; ctx.lineWidth = Math.max(1, ppu * 0.01); ctx.stroke();
      ctx.globalAlpha = 1;
    }
    /* 베개 윗면 */
    m54PathPts(ctx, m54MapLocal(a, g, pillowLoc(), yP, null));
    var c0 = m54BedPt(a, g, p.a0, p.b0, yP), c1 = m54BedPt(a, g, p.a1, p.b1, yP);
    var gr = ctx.createLinearGradient(c0.x, c0.y, c1.x, c1.y);
    gr.addColorStop(0, '#ffffff'); gr.addColorStop(0.62, col.cuff); gr.addColorStop(1, col.mid);
    ctx.fillStyle = gr; ctx.fill();
    ctx.strokeStyle = col.line; ctx.globalAlpha = 0.5; ctx.lineWidth = Math.max(1, ppu * 0.012); ctx.stroke();
    ctx.globalAlpha = 1;
    /* 머리 아래 눌림 음영 (머리 중심 = dentA · dentB) */
    m54PathPts(ctx, m54IsoEllipse(a, g, dentA, dentB, halfA * 0.66, halfB * 0.58, yP + 0.004, 16));
    ctx.fillStyle = 'rgba(150,118,82,0.12)'; ctx.fill();
    m54PathPts(ctx, m54IsoEllipse(a, g, dentA, dentB, halfA * 0.40, halfB * 0.34, yP + 0.004, 14));
    ctx.fillStyle = 'rgba(132,100,66,0.11)'; ctx.fill();
    /* 윗면 하이라이트 (발쪽 가장자리) */
    ctx.strokeStyle = col.hi; ctx.globalAlpha = 0.8; ctx.lineWidth = Math.max(1.2, ppu * 0.015); ctx.lineCap = 'round';
    ctx.beginPath();
    for (var i2 = 0; i2 <= 8; i2++) {
      var kk = i2 / 8;
      var hp = m54BedPt(a, g, p.a1 - 0.025, p.b0 + halfB * 0.4 + halfB * 1.2 * kk, yP + 0.010);
      if (i2 === 0) ctx.moveTo(hp.x, hp.y); else ctx.lineTo(hp.x, hp.y);
    }
    ctx.stroke();
    ctx.restore();
  }

  /* 손님: 머리 중심을 베개 눌림 중앙에 정확히 얹고, 상반신만 이불 위로 보이게 눕힌 스프라이트 */
  function m54DrawBedGuest(a, sp, g, opt) {
    var ctx = a.ctx, ppu = a.cam.ppu, sc = ppu / 96;
    var fr = m52GuestFrame(sp.g, 2); if (!m52Has(fr)) return null;
    var im = fr.im, f = fr.f;
    var ek = m52Clamp(sp.phaseT / 0.38, 0, 1); ek = 1 - Math.pow(1 - ek, 2);
    var k = ((opt && opt.scale) || M541_GUEST.scale) * (0.88 + 0.12 * ek);
    var sc2 = sc * k;
    var dw = f[3] * sc2, dh = f[4] * sc2;
    var breath = (opt && opt.breath) || 0;
    var pHd = m54BedPt(a, g, g.aHead, g.bLane, g.pl.t + 0.02);
    var pFt = m54BedPt(a, g, g.aF, g.bLane, g.yd);
    var vx = pFt.x - pHd.x, vy = pFt.y - pHd.y; var vl = Math.hypot(vx, vy) || 1; vx /= vl; vy /= vl;
    var off = (0.48 - M541_GUEST.headRow) * dh;          /* 머리 중심 → 스프라이트 중심 */
    var mid = { x: pHd.x + vx * off, y: pHd.y + vy * off };
    var theta = Math.atan2(-vx, vy);                      /* 스프라이트 +y(아래) = 머리→발 화면 방향 */
    var bobPx = breath * ppu * 0.9;
    ctx.save();
    ctx.translate(mid.x, mid.y + (1 - ek) * 3); ctx.rotate(theta);
    ctx.scale(1 + breath * 0.012, 1 + breath * 0.022);
    ctx.drawImage(im, f[1], f[2], f[3], f[4], -dw / 2, -dh * 0.48 - bobPx * 0.2, dw, dh);
    ctx.restore();
    return { theta: theta, dw: dw, dh: dh, mid: mid };
  }

  /* 이불 윗면 + 접힌 커프 + 대각선 주름 음영 + 하이라이트 (실측 이불 영역 안쪽에만) */
  function m54DrawBedBlanket(a, g, col, breathe) {
    var ctx = a.ctx, ppu = a.cam.ppu;
    var yT = g.yd + breathe * 0.004;
    var a0 = g.a0 - breathe * 0.006, a1 = g.a1, b0 = g.b0, b1 = g.b1;
    var cw = m54Clamp((a1 - a0) * 0.22, 0.12, 0.17);            /* 접힌 커프 폭 */
    var rad = g.rad || Math.min(0.05, (b1 - b0) * 0.12);
    var curve = (g.sh === 2);
    function wy(al) {
      if (!curve) return yT;
      var c = g.curve || 0.66; var tt = m54Clamp((al - 1) / c, -1, 1);
      return 0.66 - (1 - tt * tt) * 0.2 + 0.042 + breathe * 0.004;
    }
    function mapPts(loc) {
      var out = [];
      for (var i = 0; i < loc.length; i++) out.push(m54BedPt(a, g, loc[i][0], loc[i][1], wy(loc[i][0])));
      return out;
    }
    /* 1) 이불 윗면 (둥근 모서리 + 살짝 물결) */
    var loc = m54RoundRectLocal(a0, a1, b0, b1, rad, 4);
    var pts = [];
    for (var i = 0; i < loc.length; i++) {
      var wv = Math.sin(loc[i][0] * 5.2 + loc[i][1] * 3.1) * 0.004;
      pts.push(m54BedPt(a, g, loc[i][0] + wv, loc[i][1] + wv * 0.7, wy(loc[i][0])));
    }
    ctx.save();
    m54PathPts(ctx, pts);
    var g0 = m54BedPt(a, g, a0, b0, wy(a0)), g1 = m54BedPt(a, g, a1, b1, wy(a1));
    var grad = ctx.createLinearGradient(g0.x, g0.y, g1.x, g1.y);
    grad.addColorStop(0, col.top); grad.addColorStop(0.5, col.mid); grad.addColorStop(1, col.low);
    ctx.fillStyle = grad; ctx.fill();

    /* 윗면 안쪽: 부드러운 볼륨 음영 + 대각선 주름 (clip) */
    ctx.save(); ctx.clip();
    ctx.lineJoin = 'round';
    ctx.strokeStyle = col.deep; ctx.globalAlpha = 0.20; ctx.lineWidth = Math.max(4, ppu * 0.070);
    m54PathPts(ctx, pts); ctx.stroke();
    ctx.globalAlpha = 1;
    for (var d = 0; d < 3; d++) {
      var k0 = 0.22 + d * 0.26;
      var q0 = m54BedPt(a, g, a0 + (a1 - a0) * k0, b0 + 0.06, wy(a0 + (a1 - a0) * k0));
      var q1 = m54BedPt(a, g, a0 + (a1 - a0) * (k0 + 0.13), b1 - 0.06, wy(a0 + (a1 - a0) * (k0 + 0.13)));
      var qm = m54BedPt(a, g, a0 + (a1 - a0) * (k0 + 0.065), (b0 + b1) / 2 + 0.10 * (b1 - b0), wy(a0 + (a1 - a0) * (k0 + 0.065)));
      ctx.strokeStyle = col.fold; ctx.globalAlpha = 0.38; ctx.lineWidth = Math.max(2, ppu * 0.034); ctx.lineCap = 'round';
      ctx.beginPath(); ctx.moveTo(q0.x, q0.y); ctx.quadraticCurveTo(qm.x, qm.y, q1.x, q1.y); ctx.stroke();
      var h0 = m54BedPt(a, g, a0 + (a1 - a0) * (k0 + 0.03), b0 + 0.10, wy(a0 + (a1 - a0) * (k0 + 0.03)));
      var h1 = m54BedPt(a, g, a0 + (a1 - a0) * (k0 + 0.16), b1 - 0.10, wy(a0 + (a1 - a0) * (k0 + 0.16)));
      var hm = m54BedPt(a, g, a0 + (a1 - a0) * (k0 + 0.095), (b0 + b1) / 2 + 0.09 * (b1 - b0), wy(a0 + (a1 - a0) * (k0 + 0.095)));
      ctx.strokeStyle = col.hi; ctx.globalAlpha = 0.32; ctx.lineWidth = Math.max(1.4, ppu * 0.022);
      ctx.beginPath(); ctx.moveTo(h0.x, h0.y); ctx.quadraticCurveTo(hm.x, hm.y, h1.x, h1.y); ctx.stroke();
    }
    ctx.restore();

    /* 2) 접힌 윗단 커프 (turn-down cuff) — 이불 밖으로 살짝 도톰하게 접힌 흰 단 */
    var yC = 0.017 + breathe * 0.004;
    var cLoc = m54RoundRectLocal(a0 - 0.012, a0 + cw, b0 + 0.004, b1 - 0.004, Math.min(rad, 0.05), 3);
    function cuffPt(a2, c2, dy) { return m54BedPt(a, g, a2, c2, wy(a2) + yC + dy); }
    /* 커프 아래 드리운 그림자 */
    ctx.save();
    ctx.globalAlpha = 0.28; ctx.fillStyle = col.deep;
    var shPts = [];
    for (var s1 = 0; s1 < cLoc.length; s1++) shPts.push(cuffPt(cLoc[s1][0] + 0.03, cLoc[s1][1], -0.016));
    m54PathPts(ctx, shPts); ctx.fill();
    ctx.restore();
    /* 커프 윗면 */
    var cPts = [];
    for (var c1 = 0; c1 < cLoc.length; c1++) cPts.push(cuffPt(cLoc[c1][0], cLoc[c1][1], 0));
    m54PathPts(ctx, cPts);
    var cg0 = m54BedPt(a, g, a0, b0, wy(a0) + yC), cg1 = m54BedPt(a, g, a0 + cw, b1, wy(a0 + cw) + yC);
    var cgrad = ctx.createLinearGradient(cg0.x, cg0.y, cg1.x, cg1.y);
    cgrad.addColorStop(0, '#ffffff'); cgrad.addColorStop(0.55, col.cuff); cgrad.addColorStop(1, col.top);
    ctx.fillStyle = cgrad; ctx.fill();
    ctx.strokeStyle = col.line; ctx.globalAlpha = 0.5; ctx.lineWidth = Math.max(1, ppu * 0.012); ctx.stroke();
    ctx.globalAlpha = 1;
    /* 커프 윗단 하이라이트 */
    ctx.strokeStyle = col.hi; ctx.globalAlpha = 0.9; ctx.lineWidth = Math.max(1.3, ppu * 0.018); ctx.lineCap = 'round';
    ctx.beginPath();
    for (var i2 = 0; i2 <= 8; i2++) {
      var hlx = m54BedPt(a, g, a0 + 0.008, b0 + (b1 - b0) * (i2 / 8), wy(a0 + 0.008) + yC + 0.012);
      if (i2 === 0) ctx.moveTo(hlx.x, hlx.y); else ctx.lineTo(hlx.x, hlx.y);
    }
    ctx.stroke();
    ctx.restore();
  }

  var m54BedFrame = { t: -1, drawn: {} };
  var m54BedStat = { scenes: 0, byRot: {}, lastBase: '', lastTier: 0, lastDraw: null };
  function m54DrawBedScene(a, sp, breathe) {
    try {
      if (!a || !sp || !sp.inst) return;
      var fr = m54BedFrame;
      if (fr.t !== a.t) { fr.t = a.t; fr.drawn = {}; }
      var g = m54BedGeo(sp);
      m54BedStat.scenes++;
      m54BedStat.byRot[g.inst.uid] = (m54BedStat.byRot[g.inst.uid] || 0) + 1;
      m54BedStat.lastBase = g.base; m54BedStat.lastTier = g.tier;
      m54BedStat.lastDraw = { uid: g.inst.uid, rot: (g.inst.rot || 0) % 4, alongZ: g.alongZ, tier: g.tier, breathe: Math.round((breathe || 0) * 1000) / 1000,
        a0: Math.round(g.a0 * 1000) / 1000, a1: g.a1, b0: g.b0, b1: g.b1, sh: g.sh };
      g.breathe = breathe || 0;
      var col = g.pal;
      if (!fr.drawn[g.inst.uid]) { if (g.sh !== 2 && g.sh !== 3) m54DrawBedDrape(a, g, col); fr.drawn[g.inst.uid] = true; }
      m54DrawBedSheet(a, g, col);
      for (var i = 0; i < g.pls.length; i++) {
        var p = g.pls[i]; var isSeat = (p === g.pl);
        m54DrawBedPillow(a, g, p, isSeat ? g.aHead : (p.a0 + p.a1) / 2, isSeat ? g.bLane : (p.b0 + p.b1) / 2, g.breathe);
      }
      m54DrawBedGuest(a, sp, g, { breath: g.breathe, scale: M541_GUEST.scale });
      if (g.sh !== 3) m54DrawBedBlanket(a, g, col, g.breathe);
    } catch (e) { try { window.__HA_M54_BEDERR__ = String(e && e.stack || e); } catch (e2) {} }
  }

  /* ================================================================
   * 2) 프런트 직원 데스크 안쪽 — 진단/QA 헬퍼
   * ================================================================ */
  function m54FrontInfo() {
    var out = { ok: false, desk: null, planInside: false, reception: [], recCount: 0, orderOk: false, customerSideAvoided: false,
      drawOrder: { desk: -1, staff: -1, staffAll: [], total: 0 } };
    try {
      if (typeof G === 'undefined' || !G) return out;
      var fd = (typeof findFrontDesk === 'function') ? findFrontDesk() : null;
      var plan = (window.__HA_M45__ && window.__HA_M45__.deskPlan) ? window.__HA_M45__.deskPlan() : null;
      out.desk = fd ? { uid: fd.uid, x: fd.x, y: fd.y, rot: fd.rot || 0 } : null;
      out.planInside = !!(plan && plan.inside);
      out.planSpots = plan ? plan.spots.length : 0;
      var rec = [];
      for (var i = 0; i < G.staff.length; i++) {
        var s = G.staff[i]; if (s.role !== 'reception') continue;
        var dk = s.m45Desk || null;
        rec.push({ id: s.id, x: s.x, y: s.y, atDesk: !!s.m45AtDesk, hasDesk: !!dk, wx: dk ? Math.round(dk.wx * 1000) / 1000 : null,
          wz: dk ? Math.round(dk.wz * 1000) / 1000 : null, slot: dk ? dk.slot : -1, vslot: dk ? !!dk.vslot : false });
      }
      out.reception = rec; out.recCount = rec.length;
      var dobj = (m54View() && m54View().drawOrder) ? m54View().drawOrder() : [];
      out.drawOrder.total = dobj.length;
      for (var k = 0; k < dobj.length; k++) {
        var o = dobj[k];
        if (fd && o.k === 'item' && o.u === fd.uid) out.drawOrder.desk = k;
        if (o.k === 'char' && o.id) { for (var r = 0; r < rec.length; r++) if (rec[r].id === o.id) out.drawOrder.staffAll.push({ k: k, id: o.id, d: o.d }); }
      }
      out.drawOrder.staff = out.drawOrder.staffAll.length ? out.drawOrder.staffAll[0].k : -1;
      out.orderOk = (out.drawOrder.desk > out.drawOrder.staff && out.drawOrder.staff >= 0);
      out.customerSideAvoided = rec.length > 0 && rec.every(function (r) {
        if (!fd || r.wx === null || r.wz === null) return false;
        var f = (window.__HA_M45__ && window.__HA_M45__.frontVec) ? window.__HA_M45__.frontVec(fd.rot || 0) : [0, 1];
        var sz = instSize(fd);
        var cx = fd.x + sz.w / 2, cz = fd.y + sz.h / 2;
        var along = (r.wx - cx) * f[0] + (r.wz - cz) * f[1];
        return along <= 0.01;   /* 데스크 중심보다 손님 쪽(앞, 양수)이면 실패 */
      });
      out.ok = !!(fd && plan && rec.length > 0 && rec.every(function (r) { return r.atDesk && r.wx !== null; }) && out.orderOk && out.customerSideAvoided);
    } catch (e) { out.err = String(e); }
    return out;
  }

  /* ================================================================
   * 3) UI 옥에 티 — 토스트(시트 열림 시 폭/회피) · '설치하는 중' 배지 · 플로팅 텍스트
   * ================================================================ */
  function m54ToastInfo() {
    try {
      var t = document.getElementById('toast'); if (!t) return null;
      var cs = getComputedStyle(t); var r = t.getBoundingClientRect();
      var sheet = document.getElementById('itemSheetBg');
      var sheetOn = !!(sheet && !sheet.hidden);
      var sr = sheetOn ? (document.getElementById('itemSheet') || sheet).getBoundingClientRect() : null;
      var overlapSheet = 0;
      if (sr) overlapSheet = Math.max(0, Math.min(r.right, sr.right) - Math.max(r.left, sr.left)) * Math.max(0, Math.min(r.bottom, sr.bottom) - Math.max(r.top, sr.top));
      return { on: t.classList.contains('show'), text: (t.textContent || '').trim(), w: Math.round(r.width), h: Math.round(r.height),
        lines: Math.max(1, Math.round(r.height / Math.max(10, parseFloat(cs.lineHeight) || 15))), sheetOpen: sheetOn, overlapSheet: Math.round(overlapSheet),
        left: Math.round(r.left), right: Math.round(r.right), top: Math.round(r.top), maxWidth: cs.maxWidth, vw: window.innerWidth };
    } catch (e) { return null; }
  }

  function m54InstallActive() {
    try {
      if (typeof m43Preset !== 'undefined' && m43Preset) return true;
    } catch (e) {}
    try {
      var g = (typeof window !== 'undefined') ? window.__HA_M43_GHOST__ : null;
      if (g && g.show) return true;
    } catch (e1) {}
    try {
      var bar = document.getElementById('m43Bar');
      if (bar && !bar.hidden && getComputedStyle(bar).display !== 'none' && bar.getBoundingClientRect().height > 1) return true;
    } catch (e2) {}
    try { if (window.__HA_M51__ && window.__HA_M51__.isShowcasing && window.__HA_M51__.isShowcasing()) return true; } catch (e3) {}
    return false;
  }
  function m54CutInfo() { try { return window.__HA_M53__ ? window.__HA_M53__.cut() : null; } catch (e) { return null; } }
  /* '🛠️ 설치하는 중…' 배지는 실제 설치(프리셋/드래그/감상) 중일 때만 — 일반 선택 모드에서 상주 금지 */
  function m54BadgeShouldShow() {
    var c = m54CutInfo();
    if (!c || !c.on) return false;
    if (c.state === 'install') return m54InstallActive();
    return true;
  }
  function m54BadgeInfo() {
    var b = document.getElementById('m53CutBadge');
    var c = m54CutInfo();
    return { exists: !!b, text: b ? (b.textContent || '').trim() : '', visible: !!(b && b.style.display !== 'none' && !b.hidden && getComputedStyle(b).display !== 'none'),
      cutOn: !!(c && c.on), cutState: c ? c.state : 'off', installActive: m54InstallActive(), shouldShow: m54BadgeShouldShow() };
  }
  function m54ApplyBadge() {
    try {
      var b = document.getElementById('m53CutBadge'); if (!b) return;
      var want = m54BadgeShouldShow();
      var cur = b.style.display !== 'none';
      if (cur !== want) b.style.display = want ? '' : 'none';
    } catch (e) {}
  }

  /* ================================================================
   * 4) 식당 튜토리얼 자금 게이트 — cash >= 레스토랑 완성형 세트 비용일 때만 1회 시작
   * ================================================================ */
  function m54RestaurantCost() {
    try {
      var b = (typeof m46BestAny === 'function') ? m46BestAny('restaurant') : null;
      if (b && b.quote && typeof b.quote.total === 'number' && b.quote.total > 0) return b.quote.total;
      if (b && typeof b.total === 'number' && b.total > 0) return b.total;
    } catch (e) {}
    try {
      if (typeof M52_PRICES !== 'undefined' && M52_PRICES.restaurant) return M52_PRICES.restaurant;
    } catch (e1) {}
    try {
      var p = (typeof M46_BY_KEY !== 'undefined') ? M46_BY_KEY.restaurant : null;
      if (p && typeof m43PresetQuote === 'function') {
        var q = m43PresetQuote(p, { x1: 0, y1: 0, x2: (p.w || 6) - 1, y2: (p.h || 3) - 1 });
        if (q && typeof q.total === 'number' && q.total > 0) return q.total;
      }
    } catch (e2) {}
    return 4500;
  }
  function m54GateInfo() {
    var out = { cost: 4500, cash: 0, open: false, need: 0, stepKey: null, waiting: false, gated: false, guideShown: false, guideText: '', cutKey: null };
    try {
      out.cost = m54RestaurantCost();
      out.cash = (typeof G !== 'undefined' && G) ? (G.cash || 0) : 0;
      out.open = out.cash >= out.cost;
      out.need = Math.max(0, Math.ceil(out.cost - out.cash));
      var info = (typeof m46StepInfo === 'function') ? m46StepInfo() : null;
      out.stepKey = info ? info.key : null;
      out.gated = m54GatedNow();
      out.waiting = out.gated;
      out.tutDone = !!(G && G.tutDone);
      try { var gd = document.getElementById('m46Guide'); var bb = document.getElementById('m46Bubble'); out.guideShown = !!(gd && !gd.hidden && bb && !bb.hidden && getComputedStyle(gd).display !== 'none'); out.guideText = (document.getElementById('m46Say') || {}).textContent || ''; } catch (eg) {}
      var st = (typeof m46State === 'function') ? m46State() : null;
      out.skipped = !!(st && st.skipped);
      try { out.cutKey = m53CutStepKey(); } catch (ek) {}
      try { var pulse = window.__HA_M32_STATE__; out.pulse = !!(pulse && pulse.pulseRoom); } catch (ep) {}
      var c = m54CutInfo(); out.cutOn = !!(c && c.on); out.cutStepKey = c && c.on ? (c.stepKey || null) : null; out.cutState = c ? c.state : 'off';
    } catch (e) { out.err = String(e); }
    return out;
  }
  function m54GatedNow() {
    try {
      if (typeof G === 'undefined' || !G || G.startMode !== 'goshiwon' || G.tutDone) return false;
      var info = (typeof m46StepInfo === 'function') ? m46StepInfo() : null;
      if (info && info.key === 'restaurant' && (G.cash || 0) < m54RestaurantCost()) return true;
    } catch (e) {}
    return false;
  }
  /* 가이드 말풍선(몽실 대화창·펄스 하이라이트) 억제: 자금이 모자란 동안 식당 단계는 화면에 띄우지 않는다.
     ※ m46StepInfo 자체는 그대로 두어(단계 'restaurant' 유지) 튜토리얼 완료 오판·단계 되돌림을 막는다. */
  try {
    var __m54GuideModel = m46GuideModel;
    m46GuideModel = function () {
      var m = __m54GuideModel.apply(this, arguments);
      try {
        if (m && m.mode === 'tutorial' && m.key === 'restaurant' && (G.cash || 0) < m54RestaurantCost()) {
          m54GateBlocks++;
          return null;
        }
      } catch (e) {}
      return m;
    };
  } catch (eGM54) {}
  /* 레스토랑 컷신(손님 배고픔 → 몽실 제안 → 설치)도 자금 충족 전에는 시작하지 않는다 */
  try {
    var __m54CutStepKey = m53CutStepKey;
    m53CutStepKey = function () {
      var k = __m54CutStepKey.apply(this, arguments);
      try {
        if (k === 'restaurant' && (G.cash || 0) < m54RestaurantCost()) return null;
      } catch (e) {}
      return k;
    };
    try { if (window.__HA_M53__) window.__HA_M53__.cutStepKey = m53CutStepKey; } catch (eAPI) {}
  } catch (eCK54) {}
  var m54GateBlocks = 0;
  /* 레스토랑 컷신 진행 중 자금이 기준 아래로 떨어지면 연출을 조용히 중단(미완료 처리·손님 정리) */
  function m54GateAbortCheck() {
    try {
      if (typeof G === 'undefined' || !G) return;
      var c = m54CutInfo(); if (!c || !c.on) return;
      if (c.stepKey !== 'restaurant') return;
      /* 이미 레스토랑을 지었으면(설치비로 잔액이 줄어든 것은 정상) 중단하지 않는다 */
      try { if (typeof m46ValidCount === 'function' && m46ValidCount('restaurant') >= 1) return; } catch (e0) {}
      if ((G.cash || 0) >= m54RestaurantCost()) return;
      try { window.__HA_M53__.cutStop(); } catch (e0) {}
      for (var i = G.guests.length - 1; i >= 0; i--) {
        if (G.guests[i] && String(G.guests[i].id).indexOf('c53_') === 0) G.guests.splice(i, 1);
      }
      m54GateAborts++;
      try { if (typeof m46Refresh === 'function') m46Refresh(true); } catch (e1) {}
    } catch (e) {}
  }
  var m54GateAborts = 0;

  /* ================================================================
   * 5) 튜토리얼 카메라 호흡 — 줌 인(대상) ↔ 풀샷(fitView) · 사용자 조작 시 즉시 양보
   * ================================================================ */
  var m54Cam = { mode: 'idle', cancels: 0, zoomsIn: 0, fulls: 0, lastFull: null, log: [] };
  function m54View() { try { return (typeof window !== 'undefined' && window.__HA_VIEW3D__) ? window.__HA_VIEW3D__ : null; } catch (e) { return null; } }
  function m54Log(o) { try { o.t = Math.round(m54Ms()); m54Cam.log.push(o); if (m54Cam.log.length > 80) m54Cam.log.shift(); } catch (e) {} }
  function m54CamMoving() {
    var v = m54View(); if (!v || !v.camState) return false;
    var cs = v.camState();
    return Math.abs(cs.ppu - cs.ppuT) > 0.35 || Math.abs(cs.tx - cs.gx) > 0.04 || Math.abs(cs.tz - cs.gz) > 0.04;
  }
  function m54M50Cut() { try { return !!(window.__HA_M50__ && window.__HA_M50__.cutActive && window.__HA_M50__.cutActive()); } catch (e) { return false; } }
  /* 사용자 드래그/핀치/휠: 자동 카메라 전환을 즉시 양보(현재 화면에서 정지) */
  function m54CamCancel(why) {
    if (m54Cam.mode !== 'focus' && m54Cam.mode !== 'full') return false;
    if (!m54CamMoving()) return false;
    var v = m54View(); if (!v) return false;
    try {
      var cs = v.camState();
      if (v.setCam) v.setCam({ gx: cs.tx, gz: cs.tz, ppuT: cs.ppu, snap: true });
      m54Cam.mode = 'manual'; m54Cam.cancels++;
      m54Log({ k: 'cancel', why: why || 'user' });
      return true;
    } catch (e) { return false; }
  }
  function m54CamFull(why) {
    var v = m54View(); if (!v || !v.fitTarget) return null;
    try {
      if (m54M50Cut()) return null;
      var tgt = v.fitTarget();
      if (v.setCam) v.setCam({ gx: tgt.gx, gz: tgt.gz, ppuT: tgt.ppuT });
      m54Cam.mode = 'full'; m54Cam.fulls++; m54Cam.lastFull = tgt;
      m54Log({ k: 'full', why: why || '', ppuT: Math.round(tgt.ppuT * 100) / 100, gx: Math.round(tgt.gx * 100) / 100, gz: Math.round(tgt.gz * 100) / 100 });
      return tgt;
    } catch (e) { return null; }
  }
  function m54CamZoomIn(why) {
    m54Cam.mode = 'focus'; m54Cam.zoomsIn++;
    m54Log({ k: 'zoomIn', why: why || '' });
  }
  var m54Prev = { cutOn: false, cutState: '', cutN: 0, show: false };
  function m54CamTick() {
    try {
      var c = m54CutInfo();
      var on = !!(c && c.on), st = c ? c.state : '', n = c ? c.n : 0;
      var show = false; try { show = !!(window.__HA_M51__ && window.__HA_M51__.isShowcasing && window.__HA_M51__.isShowcasing()); } catch (e1) {}
      if (on && (!m54Prev.cutOn || st !== m54Prev.cutState || n !== m54Prev.cutN)) {
        if (st === 'enter' || st === 'watch' || st === 'use' || st === 'desire') m54CamZoomIn('cut:' + st + ':n' + n);
      }
      if (!on && m54Prev.cutOn) m54CamFull('cut-end');
      if (show && !m54Prev.show) m54CamZoomIn('showcase');
      if (!show && m54Prev.show && !on) m54CamFull('showcase-end');
      m54Prev.cutOn = on; m54Prev.cutState = st; m54Prev.cutN = n; m54Prev.show = show;
    } catch (e) {}
  }
  function m54CamInfo() {
    var v = m54View(); var cs = v && v.camState ? v.camState() : null;
    var ft = v && v.fitTarget ? v.fitTarget() : null;
    return { mode: m54Cam.mode, zoomsIn: m54Cam.zoomsIn, fulls: m54Cam.fulls, cancels: m54Cam.cancels, moving: m54CamMoving(),
      cam: cs, full: ft, log: m54Cam.log.slice(-24),
      fullShot: !!(cs && ft && Math.abs(cs.ppuT - ft.ppuT) < 0.6 && Math.abs(cs.gx - ft.gx) < 0.05 && Math.abs(cs.gz - ft.gz) < 0.05) };
  }
  /* 사용자 카메라 조작 감시 (드래그·핀치·휠) */
  (function () {
    try {
      var vp = document.getElementById('viewport'); if (!vp || !vp.addEventListener) return;
      var pts = {}, moved = 0;
      function ids() { var n = 0; for (var k in pts) if (Object.prototype.hasOwnProperty.call(pts, k)) n++; return n; }
      vp.addEventListener('pointerdown', function (e) {
        try { pts[e.pointerId] = { x: e.clientX, y: e.clientY }; if (ids() >= 2) m54CamCancel('pinch'); } catch (e0) {}
      }, true);
      window.addEventListener('pointermove', function (e) {
        try {
          var p0 = pts[e.pointerId]; if (!p0) return;
          var d = Math.hypot(e.clientX - p0.x, e.clientY - p0.y);
          if (d > 0) { moved += d; p0.x = e.clientX; p0.y = e.clientY; if (moved > 6) m54CamCancel('drag'); }
        } catch (e1) {}
      }, true);
      function up(e) { try { delete pts[e.pointerId]; if (!ids()) moved = 0; } catch (e2) {} }
      window.addEventListener('pointerup', up, true);
      window.addEventListener('pointercancel', up, true);
      vp.addEventListener('wheel', function () { m54CamCancel('wheel'); }, { capture: true, passive: true });
    } catch (eW) {}
  })();

  /* ================================================================
   * 6) rAF 루프: 배지 표시 제어 · 게이트 중단 · 카메라 호흡
   * ================================================================ */
  function m54Tick() {
    try { m54ApplyBadge(); } catch (e0) {}
    try { m54GateAbortCheck(); } catch (e1) {}
    try { m54CamTick(); } catch (e2) {}
  }
  try {
    if (typeof requestAnimationFrame === 'function') {
      var m54Loop = function () { m54Tick(); try { requestAnimationFrame(m54Loop); } catch (e) {} };
      requestAnimationFrame(m54Loop);
    }
  } catch (eRAF54) {}

  /* ================================================================
   * 7) 공개 API (QA · 진단)
   * ================================================================ */
  window.__HA_M54__ = {
    build: 'M5.4.1',
    bedTops: m54BedTopsCompat(),
    bedTable: M541_BED,
    guestMetrics: M541_GUEST,
    palettes: M54_BLANKET_PAL,
    bedStat: function () { return JSON.parse(JSON.stringify(m54BedStat)); },
    resetBedStat: function () { m54BedStat = { scenes: 0, byRot: {}, err: null }; return true; },
    bedGeo: function (sp) {
      try {
        var g = m54BedGeo(sp);
        return { base: g.base, tier: g.tier, ys: g.ys, yd: g.yd, yTop: g.yd, alongZ: g.alongZ, L: g.L, W: g.W, aH: g.aH, aF: g.aF, bLane: g.bLane,
          aHead: g.aHead, a0: g.a0, a1: g.a1, b0: g.b0, b1: g.b1, sa0: g.sa0, sa1: g.sa1, sb0: g.sb0, sb1: g.sb1, sh: g.sh, dhw: g.dhw,
          pl: { a0: g.pl.a0, a1: g.pl.a1, b0: g.pl.b0, b1: g.pl.b1, t: g.pl.t, b: g.pl.b }, gl: g.T.gl };
      } catch (e) { return null; }
    },
    /* 현재 살아 있는 수면 포즈(베드)의 기하 + 화면 좌표(이불 윗면 4모서리·베개/눌림/머리 중심·커프) */
    bedProbe: function () {
      try {
        var t = (typeof performance !== 'undefined' && performance.now) ? performance.now() / 1000 : 0;
        var fr = m52BuildFrame(t); var out = [];
        var v = m54View();
        for (var i = 0; i < fr.list.length; i++) {
          var sp = fr.list[i]; if (sp.kind !== 'bed' || !sp.inst) continue;
          var g = m54BedGeo(sp);
          var P = function (al, ac, wy) { var p = m54BedPt({ project: function (x, y, z) { return v.project(x, y, z); } }, g, al, ac, wy); return { x: Math.round(p.x * 10) / 10, y: Math.round(p.y * 10) / 10 }; };
          var yT = g.yd;
          out.push({ gid: sp.gid, instUid: sp.inst.uid, itemId: sp.inst.itemId, rot: sp.inst.rot || 0, x: sp.inst.x, y: sp.inst.y,
            geo: { base: g.base, tier: g.tier, alongZ: g.alongZ, L: g.L, W: g.W, ys: g.ys, yd: g.yd, yTop: g.yd, aH: g.aH, aF: g.aF, bLane: g.bLane, aHead: g.aHead,
              a0: g.a0, a1: g.a1, b0: g.b0, b1: g.b1, sa0: g.sa0, sa1: g.sa1, sb0: g.sb0, sb1: g.sb1, sh: g.sh, dhw: g.dhw,
              pl: { a0: g.pl.a0, a1: g.pl.a1, b0: g.pl.b0, b1: g.pl.b1, t: g.pl.t, b: g.pl.b }, drapeDrop: Math.round(m54Clamp(g.yd - g.ys + 0.008, 0.025, 0.12) * 1000) / 1000 },
            corners: [P(g.a0, g.b0, yT), P(g.a1, g.b0, yT), P(g.a1, g.b1, yT), P(g.a0, g.b1, yT)],
            pillowC: P((g.pl.a0 + g.pl.a1) / 2, (g.pl.b0 + g.pl.b1) / 2, g.pl.t),
            dentC: P(g.aHead, g.bLane, g.pl.t),
            headC: P(g.aHead, g.bLane, g.pl.t + 0.02),
            cuffC: P(g.a0 + 0.06, g.bLane, yT + 0.022),
            headScr: (function () { var p = v.project(sp.H.x, g.yd, sp.H.z); return { x: Math.round(p.x * 10) / 10, y: Math.round(p.y * 10) / 10 }; })(),
            footScr: (function () { var p = v.project(sp.F.x, g.yd, sp.F.z); return { x: Math.round(p.x * 10) / 10, y: Math.round(p.y * 10) / 10 }; })(),
            headWorld: { x: sp.H.x, z: sp.H.z }, footWorld: { x: sp.F.x, z: sp.F.z } });
        }
        return out;
      } catch (e) { return [{ err: String(e) }]; }
    },
    front: m54FrontInfo,
    gate: m54GateInfo,
    restaurantCost: m54RestaurantCost,
    cam: m54CamInfo,
    camCancel: m54CamCancel,
    camFull: m54CamFull,
    toast: m54ToastInfo,
    badge: m54BadgeInfo,
    installActive: m54InstallActive,
    floats: function () { try { return JSON.parse(JSON.stringify((window.__HA_M52_FLOATS__ || []).filter(function (f) { return !f.seed; }))); } catch (e) { return []; } },
    labels: function () { try { var v = m54View(); return (v.allLabels ? v.allLabels() : (v.debug().labels || [])); } catch (e) { return []; } }
  };
