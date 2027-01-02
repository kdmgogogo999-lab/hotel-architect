/* =====================================================================
 * M6.7.15 — 스파 전담 3D 동물 수인 「스파 테라피스트」 (베이크 전용 빌더)
 *
 *   window.__HA_M6715_BAKE__.build() → H3CB.build() parts (포즈는 러너가 rig 회전으로 적용)
 *   window.__HA_M6715_BAKE__.POSES  → 걷기 2프레임 + 케어 6프레임 포즈 정의
 *
 *   귀여운 크림색 아기 카피바라 · 머리에 접은 흰 수건 · 세이지/민트 스파 가운+앞치마
 *   · 왼손에 작은 나무 대야(물+수건) · 오른손에 아로마 병
 *   기존 M6.6.2 수인 직원 9종과 같은 H3CB(버텍스 컬러 병합 파츠 · 7파츠 리그) 파이프라인.
 *   비율: 2등신 치비 · 머리 크게 · 짧은 팔다리 · 발끝 y=0 (기존 수인과 동일)
 * ===================================================================== */
(function () {
  var B = (typeof window !== 'undefined') ? window.__HA_BAKE__ : null;
  if (!B) { try { console.error('[m6715] __HA_BAKE__ missing'); } catch (e) {} return; }

  /* h3MakeCharGroup 파츠 피벗 (m2_3d_chars.js h3MakeCharGroup 와 동일) */
  var PIV = {
    torso: [0, 0, 0], head: [0, 0.54, 0], armL: [-0.205, 0.4, 0], armR: [0.205, 0.4, 0],
    legL: [-0.075, 0.16, 0], legR: [0.075, 0.16, 0], tail: [0, 0.22, -0.15]
  };
  var EYE = '#3a2a22', WHITE = '#ffffff', MOUTH = '#b97a6a';

  function mk(cb) {
    function add(part, geo, hex, x, y, z, rx, ry, rz, sx, sy, sz) {
      var p = PIV[part] || [0, 0, 0];
      cb.add(part, geo, hex, (x || 0) - p[0], (y || 0) - p[1], (z || 0) - p[2],
        rx || 0, ry || 0, rz || 0,
        sx === undefined ? 1 : sx, sy === undefined ? 1 : sy, sz === undefined ? 1 : sz);
    }
    function sph(part, hex, r, x, y, z, sx, sy, sz) { add(part, B.h3Sph(r, 12, 9), hex, x, y, z, 0, 0, 0, sx, sy, sz); }
    function box(part, hex, w, h, d, rd, x, y, z, rx, ry, rz) { add(part, B.h3RBox(w, h, d, rd === undefined ? 0.02 : rd), hex, x, y, z, rx, ry, rz); }
    function cyl(part, hex, rt, rb, h, x, y, z, rx, ry, rz, seg) { add(part, B.h3Cyl(rt, rb, h, seg || 12), hex, x, y, z, rx, ry, rz); }
    function cap(part, hex, r, len, x, y, z, rx, ry, rz, sx, sy, sz) { add(part, B.h3Cap(r, len, 8), hex, x, y, z, rx, ry, rz, sx, sy, sz); }
    function tor(part, hex, R, r, x, y, z, rx, ry, rz, arc) { add(part, B.h3Tor(R, r, arc, 8, 18), hex, x, y, z, rx, ry, rz); }
    function cone(part, hex, r, h, x, y, z, rx, ry, rz) { add(part, B.h3Cone(r, h, 10), hex, x, y, z, rx, ry, rz); }
    return { add: add, sph: sph, box: box, cyl: cyl, cap: cap, tor: tor, cone: cone };
  }

  function spaTherapist(H) {
    var fur = '#efd2a6', furDark = '#d3a878', furLight = '#fbf0d9';
    var robe = '#8fd3bf', robeDark = '#68b9a3', robeTrim = '#fffdf7';
    var slipper = '#79b7a6';
    /* ---- 다리: 짧은 치비 다리 + 세이지 슬리퍼 ---- */
    for (var i = 0; i < 2; i++) {
      var part = i === 0 ? 'legL' : 'legR';
      var sx = i === 0 ? -0.088 : 0.088;
      H.cap(part, furDark, 0.055, 0.055, sx, 0.095, 0.004);
      H.sph(part, slipper, 0.062, sx, 0.050, 0.030, 1.05, 0.62, 1.32);
      H.sph(part, robeTrim, 0.020, sx, 0.076, 0.075, 1.25, 0.55, 0.55);   /* 슬리퍼 장식 */
    }
    /* ---- 몸통: 통통 카피바라 몸 + 세이지 스파 가운/앞치마 ---- */
    H.sph('torso', fur, 0.185, 0, 0.300, 0.0, 1.0, 1.05, 0.92);
    H.sph('torso', robe, 0.190, 0, 0.292, 0.006, 1.0, 1.01, 0.94);
    H.sph('torso', furLight, 0.128, 0, 0.268, 0.096, 1.02, 1.02, 0.62);         /* 앞치마 안쪽 크림 배 */
    H.sph('torso', robe, 0.152, 0, 0.262, 0.086, 1.02, 0.94, 0.58);            /* 세이지 앞치마 */
    H.box('torso', robeTrim, 0.098, 0.118, 0.030, 0.014, 0, 0.366, 0.150, 0.06, 0, 0);   /* 흰 가운 깃 */
    H.sph('torso', '#e7f7f0', 0.026, 0, 0.386, 0.172, 1.35, 0.80, 0.55);       /* 목수건 매듭 */
    H.tor('torso', robeTrim, 0.190, 0.020, 0, 0.243, 0.0, Math.PI / 2, 0, 0);  /* 허리 흰 띠 */
    H.box('torso', robeDark, 0.108, 0.068, 0.024, 0.020, 0, 0.212, 0.186);     /* 앞치마 주머니 */
    H.box('torso', robeTrim, 0.108, 0.014, 0.027, 0.006, 0, 0.243, 0.189);
    H.sph('torso', '#f2c14e', 0.020, 0.104, 0.334, 0.160, 1.0, 1.0, 0.35);     /* 금색 명찰 */
    H.box('torso', '#fff3cf', 0.040, 0.030, 0.012, 0.006, -0.104, 0.330, 0.166);  /* 이름표 */

    /* ---- 팔: 민트 소매 + 카피바라 손 ---- */
    H.cap('armL', robe, 0.052, 0.082, -0.238, 0.332, 0.030, 0, 0, 0.24);
    H.sph('armL', fur, 0.052, -0.262, 0.238, 0.046, 1.0, 0.95, 1.0);
    H.tor('armL', robeTrim, 0.052, 0.012, -0.254, 0.262, 0.040, 0.24, 0, 0);
    H.cap('armR', robe, 0.052, 0.082, 0.238, 0.332, 0.030, 0, 0, -0.24);
    H.sph('armR', fur, 0.052, 0.262, 0.238, 0.046, 1.0, 0.95, 1.0);
    H.tor('armR', robeTrim, 0.052, 0.012, 0.254, 0.262, 0.040, 0.24, 0, 0);

    /* ---- 머리: 큰 둥근 카피바라 머리 ---- */
    H.sph('head', fur, 0.195, 0, 0.600, 0.004, 1.05, 0.97, 1.0);
    H.sph('head', fur, 0.086, -0.152, 0.556, 0.030, 1.0, 0.90, 0.86);   /* 볼살 */
    H.sph('head', fur, 0.086, 0.152, 0.556, 0.030, 1.0, 0.90, 0.86);
    /* 카피바라 넓고 둥근 주둥이 */
    H.sph('head', furLight, 0.102, 0, 0.548, 0.132, 1.26, 0.86, 0.74);
    H.sph('head', furLight, 0.058, 0, 0.512, 0.170, 1.45, 0.62, 0.55);   /* 아랫입술 턱 */
    /* 코 (둥근 갈색) + 콧구멍 */
    H.sph('head', '#6b4a34', 0.030, 0, 0.596, 0.204, 1.35, 0.82, 0.72);
    H.sph('head', '#4a3020', 0.009, -0.020, 0.592, 0.230, 1, 1, 0.6);
    H.sph('head', '#4a3020', 0.009, 0.020, 0.592, 0.230, 1, 1, 0.6);
    /* 입 (작은 미소) */
    H.sph('head', MOUTH, 0.011, -0.022, 0.522, 0.207, 1.35, 0.55, 0.6);
    H.sph('head', MOUTH, 0.011, 0.022, 0.522, 0.207, 1.35, 0.55, 0.6);
    /* 눈: 크고 다정한 세로 타원 + 흰 하이라이트 */
    H.sph('head', '#ffffff', 0.043, -0.080, 0.646, 0.162, 1.0, 1.24, 0.50);
    H.sph('head', '#ffffff', 0.043, 0.080, 0.646, 0.162, 1.0, 1.24, 0.50);
    H.sph('head', EYE, 0.035, -0.080, 0.644, 0.172, 1.0, 1.26, 0.60);
    H.sph('head', EYE, 0.035, 0.080, 0.644, 0.172, 1.0, 1.26, 0.60);
    H.sph('head', WHITE, 0.0135, -0.069, 0.662, 0.192, 1.0, 1.0, 0.8);
    H.sph('head', WHITE, 0.0135, 0.091, 0.662, 0.192, 1.0, 1.0, 0.8);
    H.sph('head', WHITE, 0.0065, -0.088, 0.628, 0.196, 1.0, 1.0, 0.8);
    H.sph('head', WHITE, 0.0065, 0.072, 0.628, 0.196, 1.0, 1.0, 0.8);
    /* 볼터치 */
    H.sph('head', '#ffb0b3', 0.036, -0.132, 0.566, 0.140, 1.15, 0.68, 0.42);
    H.sph('head', '#ffb0b3', 0.036, 0.132, 0.566, 0.140, 1.15, 0.68, 0.42);
    /* 카피바라 작고 둥근 귀 */
    H.sph('head', furDark, 0.060, -0.152, 0.752, -0.002, 1.0, 1.0, 0.72);
    H.sph('head', '#c08f63', 0.034, -0.152, 0.752, 0.034, 1.0, 1.0, 0.5);
    H.sph('head', furDark, 0.060, 0.152, 0.752, -0.002, 1.0, 1.0, 0.72);
    H.sph('head', '#c08f63', 0.034, 0.152, 0.752, 0.034, 1.0, 1.0, 0.5);
    /* 머리 위 앞머리 뭉치 */
    H.sph('head', furLight, 0.066, 0, 0.748, 0.094, 1.25, 0.55, 0.72);

    /* ---- 머리에 접은 흰 수건 (온천 카피바라!) + 앞면 세이지 줄무늬 ---- */
    H.box('head', '#fffdf8', 0.268, 0.078, 0.160, 0.034, 0, 0.868, 0.010, 0, 0, 0.035);
    H.box('head', '#eef0ea', 0.270, 0.014, 0.164, 0.006, 0, 0.834, 0.010, 0, 0, 0.035);
    H.box('head', '#e4e9e3', 0.268, 0.012, 0.162, 0.005, 0, 0.892, 0.010, 0, 0, 0.035);
    H.box('head', '#9fd8c8', 0.272, 0.022, 0.034, 0.005, 0, 0.872, 0.086, 0, 0, 0.035);
    H.sph('head', '#fffdf8', 0.078, 0, 0.906, 0.062, 1.50, 0.46, 0.55);       /* 접힌 수건 앞면 (흰색) */

    /* ---- 꼬리: 카피바라 짧은 꼬랑지 ---- */
    H.sph('tail', fur, 0.066, 0, 0.238, -0.186, 1.0, 0.95, 0.9);
    H.sph('tail', furDark, 0.040, 0, 0.252, -0.232, 1.0, 0.9, 0.8);

    /* ---- 왼손: 작은 나무 대야 (물 + 접은 수건) ---- */
    H.cyl('armL', '#c79a6a', 0.076, 0.060, 0.108, -0.284, 0.142, 0.072, 0, 0, 0, 12);
    H.tor('armL', '#a87c4e', 0.074, 0.013, -0.284, 0.190, 0.072, Math.PI / 2, 0, 0);
    H.cyl('armL', '#bfe6e0', 0.062, 0.062, 0.016, -0.284, 0.190, 0.072, 0, 0, 0, 12);
    H.box('armL', '#fffdf8', 0.092, 0.030, 0.062, 0.012, -0.284, 0.214, 0.072, 0.10, 0, 0.18);
    H.box('armL', '#9fd8c8', 0.094, 0.010, 0.064, 0.004, -0.284, 0.208, 0.074, 0.10, 0, 0.18);

    /* ---- 오른손: 아로마 병 (민트빛 유리 + 나무 마개 + 라벨) ---- */
    H.cyl('armR', '#bfe0c8', 0.036, 0.042, 0.112, 0.286, 0.168, 0.070, 0, 0, 0, 10);
    H.cyl('armR', '#8fc7a8', 0.026, 0.026, 0.030, 0.286, 0.236, 0.070, 0, 0, 0, 10);
    H.cyl('armR', '#c79a6a', 0.020, 0.020, 0.028, 0.286, 0.264, 0.070, 0, 0, 0, 8);
    H.box('armR', '#fff7e0', 0.052, 0.036, 0.012, 0.006, 0.286, 0.164, 0.109);
    H.sph('armR', '#e79cc0', 0.012, 0.286, 0.166, 0.116, 1.2, 0.7, 0.5);      /* 라벨 꽃 */
  }

  /* 포즈: 파츠 피벗 회전 (라디안) — 걷기 2프레임 + 케어 6프레임 */
  var POSES = {
    idle: {},
    w0: { legL: -0.62, legR: 0.62, armL: 0.55, armR: -0.55, torso: 0.055, head: -0.03, tailY: 0.30 },
    w1: { legL: 0.62, legR: -0.62, armL: -0.55, armR: 0.55, torso: 0.055, head: 0.03, tailY: -0.30 },
    /* 케어: 따뜻한 수건/대야를 두 손으로 들어 건네는 부드러운 6프레임 */
    c0: { armL: -0.55, armR: -0.55, torso: 0.07, head: 0.10, tailY: 0.15 },
    c1: { armL: -1.05, armR: -1.05, torso: 0.13, head: 0.19, tailY: -0.10 },
    c2: { armL: -1.30, armR: -1.30, torso: 0.10, head: 0.05, tailY: 0.20 },
    c3: { armL: -1.08, armR: -1.22, armLz: 0.20, armRz: -0.16, torso: 0.05, head: 0.02, headZ: 0.12, tailY: -0.25 },
    c4: { armL: -0.86, armR: -0.86, torso: 0.09, head: 0.16, headZ: -0.05, tailY: 0.18 },
    c5: { armL: -0.34, armR: -0.34, torso: 0.035, head: 0.04, headZ: -0.07, tailY: -0.12 }
  };

  function applyPose(group, poseName) {
    var p = POSES[poseName] || {};
    var q = group.userData.parts || {};
    if (q.legL) q.legL.rotation.set(p.legL || 0, 0, 0);
    if (q.legR) q.legR.rotation.set(p.legR || 0, 0, 0);
    if (q.armL) q.armL.rotation.set(p.armL || 0, 0, p.armLz || 0);
    if (q.armR) q.armR.rotation.set(p.armR || 0, 0, -(p.armRz || 0));
    if (q.torso) q.torso.rotation.set(p.torso || 0, 0, 0);
    if (q.head) q.head.rotation.set(p.head || 0, 0, p.headZ || 0);
    if (q.tail) q.tail.rotation.set(0, p.tailY || 0, 0);
  }

  function build() {
    var cb = new B.H3CB();
    var H = mk(cb);
    spaTherapist(H);
    return cb.build();
  }

  window.__HA_M6715_BAKE__ = { build: build, applyPose: applyPose, POSES: POSES, version: 'M6.7.15' };
})();
