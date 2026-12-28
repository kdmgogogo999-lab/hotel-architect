/* =====================================================================
 * M6.0 — 서빙 토끼 「콩이」 3D 모델 빌더 (bake-time, Three.js r160 harness)
 *
 *   window.__HA_M60_BAKE__.kongParts(opt) → H3CB.build() parts
 *     opt.serve  : true = 트레이 돔 뚜껑 열림(서빙 순간) · false = 닫힘(보행/대기)
 *     opt.noEars : true = 크기 실측용(귀 제외 몸통 높이)
 *
 *   기존 손님·요리사와 같은 H3CB(버텍스 컬러 병합 파츠 · 6파츠 리그) 파이프라인.
 *   크림 토끼 털 · 긴 아기 귀(오른쪽 끝 살짝 접힘) · 둥근 머리/볼터치/입체 코
 *   · 파스텔 민트 앞치마(흰 레이스·주머니) · 피치 목수건 · 뒤 허리 리본
 *   · 은색 트레이 + 돔 뚜껑(서빙 순간 열림) + 따끈한 번.
 * ===================================================================== */
(function () {
  var B = (typeof window !== 'undefined') ? window.__HA_BAKE__ : null;
  if (!B) { try { console.error('[m60] __HA_BAKE__ missing'); } catch (e) {} return; }

  /* h3MakeCharGroup 파츠 피벗 (m2_3d_chars.js h3MakeCharGroup 와 동일) */
  var PIV = {
    torso: [0, 0, 0], head: [0, 0.54, 0], armL: [-0.205, 0.4, 0], armR: [0.205, 0.4, 0],
    legL: [-0.075, 0.16, 0], legR: [0.075, 0.16, 0], tail: [0, 0.22, -0.15]
  };

  /* M6.0 콩이 팔레트 (뮤즈 #451/#454 기준) */
  var C = {
    cream: '#fff6e8', creamSoft: '#fffaf2', creamDeep: '#f0dcc0', inner: '#ffcdc0',
    blush: '#ff9fb4', eye: '#3a2a22', nose: '#e88b8b', mouth: '#b97a6a',
    mint: '#98e0cc', mintDeep: '#6cc9b2', mintLine: '#55b29b', lace: '#ffffff',
    peach: '#ffb489', peachDeep: '#f28d62', silver: '#e6edf4', silverD: '#8a9aac',
    silverL: '#fbfdff', bun: '#f4c98a', bunD: '#d9a05c', plate: '#fffdf8',
    spark: '#ffe98a', sparkD: '#f2c14e', steam: '#ffffff'
  };

  function kongParts(opt) {
    opt = opt || {};
    var cb = new B.H3CB();
    function add(part, geo, hex, x, y, z, rx, ry, rz, sx, sy, sz) {
      var p = PIV[part] || [0, 0, 0];
      cb.add(part, geo, hex,
        (x || 0) - p[0], (y || 0) - p[1], (z || 0) - p[2],
        rx || 0, ry || 0, rz || 0,
        sx === undefined ? 1 : sx, sy === undefined ? 1 : sy, sz === undefined ? 1 : sz);
    }
    function sph(part, hex, r, x, y, z, sx, sy, sz, ws, hs) {
      add(part, B.h3Sph(r, ws || 12, hs || 9), hex, x, y, z, 0, 0, 0, sx, sy, sz);
    }
    function box(part, hex, w, h, d, rd, x, y, z, rx, ry, rz) {
      add(part, B.h3RBox(w, h, d, rd === undefined ? 0.02 : rd), hex, x, y, z, rx, ry, rz);
    }
    function cyl(part, hex, rt, rb, h, x, y, z, rx, ry, rz, seg) {
      add(part, B.h3Cyl(rt, rb, h, seg || 12), hex, x, y, z, rx, ry, rz);
    }
    function cap(part, hex, r, len, x, y, z, rx, ry, rz, sx, sy, sz) {
      add(part, B.h3Cap(r, len, 8), hex, x, y, z, rx, ry, rz, sx, sy, sz);
    }
    function tor(part, hex, R, r, x, y, z, rx, ry, rz, arc) {
      add(part, B.h3Tor(R, r, arc, 8, 18), hex, x, y, z, rx, ry, rz);
    }
    function cone(part, hex, r, h, x, y, z, rx, ry, rz) {
      add(part, B.h3Cone(r, h, 10), hex, x, y, z, rx, ry, rz);
    }

    /* ---------- 발 (작은 아기 토끼 앞발 두 개) ---------- */
    sph('legL', C.cream, 0.062, -0.098, 0.050, 0.072, 1.0, 0.62, 1.34);
    sph('legR', C.cream, 0.062, 0.098, 0.050, 0.072, 1.0, 0.62, 1.34);
    sph('legL', C.inner, 0.030, -0.098, 0.046, 0.135, 1.0, 0.55, 0.5);
    sph('legR', C.inner, 0.030, 0.098, 0.046, 0.135, 1.0, 0.55, 0.5);

    /* ---------- 꼬리 (뽀송한 토끼 꼬리) ---------- */
    sph('tail', C.creamSoft, 0.080, 0, 0.205, -0.205, 1.0, 1.0, 0.92);
    sph('tail', C.cream, 0.048, 0.035, 0.245, -0.245, 1.0, 1.0, 0.9);

    /* ---------- 몸통 (짧고 둥근 아기 토끼) ---------- */
    sph('torso', C.cream, 0.195, 0, 0.285, 0, 1.0, 1.04, 0.92);
    sph('torso', C.creamSoft, 0.150, 0, 0.225, 0.055, 1.0, 1.0, 0.85);

    /* ---------- 파스텔 민트 앞치마 (가슴~배 전체 + 흰 레이스 + 주머니) ---------- */
    sph('torso', C.mint, 0.158, 0, 0.305, 0.108, 1.02, 1.16, 0.50);
    /* 앞치마 흰 레이스 윗단 */
    sph('torso', C.lace, 0.092, 0, 0.452, 0.150, 1.58, 0.24, 0.44);
    sph('torso', C.lace, 0.040, -0.135, 0.428, 0.100, 0.9, 0.5, 0.6);
    sph('torso', C.lace, 0.040, 0.135, 0.428, 0.100, 0.9, 0.5, 0.6);
    /* 주머니 + 흰 테두리 */
    box('torso', C.mintDeep, 0.118, 0.078, 0.022, 0.020, 0, 0.252, 0.196);
    box('torso', C.lace, 0.118, 0.016, 0.026, 0.006, 0, 0.286, 0.198);
    /* 허리끈 */
    tor('torso', C.lace, 0.188, 0.016, 0, 0.236, 0.0, Math.PI / 2, 0, 0);
    /* 뒤 허리 리본 (두 고리 + 매듭 + 꼬리) */
    sph('torso', C.peach, 0.074, -0.080, 0.238, -0.188, 1.25, 0.88, 0.52);
    sph('torso', C.peach, 0.074, 0.080, 0.238, -0.188, 1.25, 0.88, 0.52);
    sph('torso', C.peachDeep, 0.036, 0, 0.238, -0.205, 1.0, 1.0, 0.7);
    box('torso', C.peach, 0.036, 0.115, 0.022, 0.010, -0.046, 0.172, -0.192, 0.12, 0, 0.26);
    box('torso', C.peach, 0.036, 0.115, 0.022, 0.010, 0.046, 0.172, -0.192, 0.12, 0, -0.26);

    /* ---------- 피치 목수건 (목 둘레 + 매듭 + 꼬리) ---------- */
    tor('torso', C.peach, 0.118, 0.038, 0, 0.462, 0.004, Math.PI / 2, 0, 0);
    sph('torso', C.peachDeep, 0.042, 0.056, 0.432, 0.132, 1.15, 1.0, 0.8);
    box('torso', C.peach, 0.058, 0.112, 0.028, 0.014, 0.066, 0.366, 0.148, 0.08, 0, -0.16);

    /* ---------- 팔 ---------- */
    /* 왼팔: 몸 옆으로 자연스럽게 */
    cap('armL', C.cream, 0.048, 0.072, -0.236, 0.316, 0.050, 0, 0, 0.30);
    sph('armL', C.cream, 0.052, -0.262, 0.206, 0.064, 1.0, 0.95, 1.0);
    /* 오른팔: 어깨 위로 굽혀 트레이를 머리 옆 어깨 높이 위로 (뮤즈 #462: 팔이 보이는 서빙 자세) */
    cap('armR', C.cream, 0.046, 0.070, 0.252, 0.462, 0.030, -0.28, 0.10, -0.72);
    cap('armR', C.cream, 0.043, 0.062, 0.280, 0.555, 0.054, -0.10, 0.05, -0.30);
    sph('armR', C.cream, 0.053, 0.286, 0.630, 0.064, 1.0, 0.95, 1.0);

    /* ---------- 은색 트레이 + 돔 뚜껑 (어깨 위로 든 자세) ---------- */
    var T = { x: 0.286, y: 0.678, z: 0.068 };
    cyl('armR', C.silver, 0.146, 0.128, 0.024, T.x, T.y, T.z, 0, 0, 0, 20);
    tor('armR', C.silverD, 0.146, 0.014, T.x, T.y + 0.012, T.z, Math.PI / 2, 0, 0);
    cyl('armR', C.silverL, 0.126, 0.126, 0.012, T.x, T.y + 0.014, T.z, 0, 0, 0, 18);
    if (!opt.serve) {
      /* 돔 뚜껑 닫힘 */
      sph('armR', C.silver, 0.134, T.x, T.y + 0.094, T.z, 1.0, 0.64, 1.0);
      sph('armR', C.silverD, 0.028, T.x, T.y + 0.190, T.z, 1.0, 0.9, 1.0);
      sph('armR', C.silverL, 0.026, T.x - 0.050, T.y + 0.144, T.z + 0.056, 1.15, 0.55, 0.6);
    } else {
      /* 돔 뚜껑 열림(서빙 순간): 살짝 들어올려 기울임 + 접시 위 따끈한 번 + 반짝임 */
      sph('armR', C.silver, 0.134, T.x + 0.072, T.y + 0.238, T.z - 0.030, 1.0, 0.64, 1.0, -0.52, 0.30, 0.72);
      sph('armR', C.silverD, 0.028, T.x + 0.100, T.y + 0.316, T.z - 0.050, 1.0, 0.9, 1.0);
      cyl('armR', C.plate, 0.096, 0.084, 0.016, T.x, T.y + 0.030, T.z, 0, 0, 0, 16);
      sph('armR', C.bun, 0.060, T.x, T.y + 0.074, T.z, 1.10, 0.86, 1.10);
      sph('armR', C.bunD, 0.022, T.x, T.y + 0.126, T.z - 0.012, 1.0, 0.8, 1.0);
      sph('armR', C.lace, 0.018, T.x - 0.028, T.y + 0.106, T.z + 0.048, 1.0, 0.5, 0.5);
      /* 반짝임(작은 별 3개) */
      sph('armR', C.spark, 0.024, T.x - 0.110, T.y + 0.212, T.z + 0.070, 1.0, 1.0, 0.7);
      sph('armR', C.spark, 0.018, T.x + 0.010, T.y + 0.268, T.z + 0.085, 1.0, 1.0, 0.7);
      sph('armR', C.sparkD, 0.015, T.x + 0.128, T.y + 0.198, T.z + 0.020, 1.0, 1.0, 0.7);
      /* 김 몽글 (작은 흰 구 2개) */
      sph('armR', C.steam, 0.032, T.x - 0.026, T.y + 0.176, T.z + 0.012, 1.0, 1.0, 0.9);
      sph('armR', C.steam, 0.024, T.x + 0.040, T.y + 0.214, T.z + 0.004, 1.0, 1.0, 0.9);
    }

    /* ---------- 머리 (둥근 아기 토끼 머리) ---------- */
    sph('head', C.cream, 0.176, 0, 0.556, 0.004, 1.04, 0.98, 1.0);
    sph('head', C.cream, 0.086, -0.150, 0.508, 0.020, 1.0, 0.90, 0.82);
    sph('head', C.cream, 0.086, 0.150, 0.508, 0.020, 1.0, 0.90, 0.82);
    /* 흰 주둥이 · 입체 코 · 입 */
    sph('head', C.creamSoft, 0.080, 0, 0.512, 0.132, 1.22, 0.80, 0.56);
    sph('head', C.nose, 0.023, 0, 0.538, 0.182, 1.22, 0.92, 0.82);
    sph('head', C.mouth, 0.011, -0.018, 0.508, 0.176, 1.35, 0.55, 0.60);
    sph('head', C.mouth, 0.011, 0.018, 0.508, 0.176, 1.35, 0.55, 0.60);
    /* 눈 (세로 타원 + 흰 하이라이트) */
    sph('head', C.eye, 0.030, -0.068, 0.566, 0.150, 1.0, 1.32, 0.62);
    sph('head', C.eye, 0.030, 0.068, 0.566, 0.150, 1.0, 1.32, 0.62);
    sph('head', C.lace, 0.011, -0.060, 0.579, 0.168, 1.0, 1.0, 0.8);
    sph('head', C.lace, 0.011, 0.076, 0.579, 0.168, 1.0, 1.0, 0.8);
    /* 볼터치 */
    sph('head', C.blush, 0.034, -0.118, 0.512, 0.126, 1.15, 0.68, 0.42);
    sph('head', C.blush, 0.034, 0.118, 0.512, 0.126, 1.15, 0.68, 0.42);

    if (!opt.noEars) {
      /* ---------- 긴 아기 토끼 귀 (뮤즈 #462: 길이 ≥ 머리 높이 · 왼쪽 곧게 · 오른쪽 끝 살짝 접힘 · 안쪽 분홍) ----------
       *   머리 높이 ≈ 0.345 (r 0.176 · y 0.383~0.728) → 귀 길이 0.36 (캡슐 r0.045 + len 0.27) */
      cap('head', C.cream, 0.045, 0.270, -0.086, 0.880, 0.006, 0, 0, 0.10);
      cap('head', C.inner, 0.025, 0.226, -0.080, 0.886, 0.038, 0, 0, 0.10);
      /* 오른쪽 귀: 아래는 곧게(길이 0.26), 끝은 옆으로 살짝 접힘 */
      cap('head', C.cream, 0.045, 0.170, 0.092, 0.828, 0.004, 0, 0, -0.13);
      cap('head', C.inner, 0.025, 0.128, 0.088, 0.834, 0.036, 0, 0, -0.13);
      cap('head', C.cream, 0.038, 0.120, 0.148, 0.958, 0.014, 0, 0, -1.02);
      cap('head', C.inner, 0.020, 0.088, 0.146, 0.952, 0.040, 0, 0, -1.02);
    }
    return cb.build();
  }

  window.__HA_M60_BAKE__ = { kongParts: kongParts, palette: C, version: 'M6.0' };
})();
