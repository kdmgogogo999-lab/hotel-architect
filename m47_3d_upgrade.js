/* =====================================================================
 * M4.7 — Muse #352 3D detail upgrade (bake-time override, injected into bake_m3_harness.html)
 *
 *   window.__HA_M47_BAKE__ = { staff(staff), guest(kind), item(itemId) }
 *   - 상세 규칙: 머리 45~50% 2.2등신 · RoundedBox/Capsule/눌린 Sphere · 따뜻한 톤 · metalness 0
 *   - 핵심 캐릭터 4종: 프런트(캡모자·스카프·별배지) / 하우스키핑(번·A라인 앞치마·수건롤·스프레이)
 *                      / 요리사(구름 셰프모자·토마토 목수건·국자) / 손님(캐리어·여행모자·지도/폰·피부톤 3종)
 *   - 대표 가구: 프런트데스크(LOB01) · 침대 1★(bed_001)/2★(bed_007)/3★(bed_014) ·
 *                식탁(RES01)/조리대(RES03) · 대형화분(LOB06) · 소파(LOB03)
 *   - 나머지 100종 가구는 기존 B.h3GetModel 그대로 사용
 * ===================================================================== */
(function () {
  var B = window.__HA_BAKE__;
  if (!B) { try { console.error('[m47] __HA_BAKE__ missing'); } catch (e) {} return; }
  var THREE = B.THREE;
  var H3CB = B.H3CB, H3MB = B.H3MB;

  /* ---------- Muse #352 팔레트 ---------- */
  var C = {
    cream: '#FFF3E2', creamSoft: '#FFF8EE', peach: '#FF9E8A', peachSoft: '#FFC4B2', mint: '#8FD8C7',
    sage: '#A8C3A0', sky: '#AEDFF7', mustard: '#F2C14E', coral: '#FF8A7A', lavender: '#C9B8E8',
    tomato: '#F2785C', woodDesk: '#C98B5E', woodBed1: '#B07A52', woodDeep: '#8A6248',
    terracotta: '#D97D5A', soil: '#6B4A3A', leafA: '#6FBF8F', leafB: '#8FD8A8', leafC: '#4E9E72',
    skin1: '#FFE3C9', skin2: '#F2C49B', skin3: '#C68863', blush: '#FFB7A5', eye: '#2d221c',
    white: '#FFFFFF', gold: '#F2C14E', shoe: '#5b4033', hair: '#3b2a22', hair2: '#6b4a35', hair3: '#2a2420',
    brown: '#8A6248', steel: '#D9DEE4', steelDark: '#9aa3ad', pot: '#E8EDF2', clay: '#F5E6D3'
  };

  /* ---------- 신규 재질 (metalness 전부 0) ---------- */
  function mat(key, spec) { if (!B.H3_MAT[key]) B.H3_MAT[key] = spec; }
  mat('m47Cream',    { color: 0xFFF3E2, roughness: 0.66, metalness: 0, tex: 'fabric', bumpScale: 0.02 });
  mat('m47CreamS',   { color: 0xFFF8EE, roughness: 0.90, metalness: 0, tex: 'fabric', bumpScale: 0.025 });
  mat('m47Peach',    { color: 0xFF9E8A, roughness: 0.90, metalness: 0, tex: 'fabric', bumpScale: 0.025 });
  mat('m47PeachS',   { color: 0xFFC4B2, roughness: 0.90, metalness: 0, tex: 'fabric', bumpScale: 0.025 });
  mat('m47Mint',     { color: 0x8FD8C7, roughness: 0.88, metalness: 0, tex: 'fabric', bumpScale: 0.025 });
  mat('m47MintP',    { color: 0x8FD8C7, roughness: 0.70, metalness: 0, tex: 'plaster', bumpScale: 0.02 });
  mat('m47Sage',     { color: 0xA8C3A0, roughness: 0.90, metalness: 0, tex: 'fabric', bumpScale: 0.03 });
  mat('m47Sky',      { color: 0xAEDFF7, roughness: 0.90, metalness: 0, tex: 'fabric', bumpScale: 0.025 });
  mat('m47Mustard',  { color: 0xF2C14E, roughness: 0.90, metalness: 0, tex: 'fabric', bumpScale: 0.025 });
  mat('m47Coral',    { color: 0xFF8A7A, roughness: 0.85, metalness: 0, tex: 'fabric', bumpScale: 0.025 });
  mat('m47Lavender', { color: 0xC9B8E8, roughness: 0.90, metalness: 0, tex: 'fabric', bumpScale: 0.025 });
  mat('m47Tomato',   { color: 0xF2785C, roughness: 0.88, metalness: 0, tex: 'fabric', bumpScale: 0.025 });
  mat('m47WoodDesk', { color: 0xC98B5E, roughness: 0.65, metalness: 0, tex: 'wood', bumpScale: 0.035 });
  mat('m47WoodBed1', { color: 0xB07A52, roughness: 0.65, metalness: 0, tex: 'wood', bumpScale: 0.035 });
  mat('m47WoodDeep', { color: 0x8A6248, roughness: 0.65, metalness: 0, tex: 'wood', bumpScale: 0.04 });
  mat('m47Terra',    { color: 0xD97D5A, roughness: 0.85, metalness: 0, tex: 'plaster', bumpScale: 0.03 });
  mat('m47Soil',     { color: 0x6B4A3A, roughness: 0.95, metalness: 0, tex: 'plaster', bumpScale: 0.04 });
  mat('m47LeafA',    { color: 0x6FBF8F, roughness: 0.85, metalness: 0, tex: 'fabric', bumpScale: 0.03 });
  mat('m47LeafB',    { color: 0x8FD8A8, roughness: 0.85, metalness: 0, tex: 'fabric', bumpScale: 0.03 });
  mat('m47LeafC',    { color: 0x4E9E72, roughness: 0.85, metalness: 0, tex: 'fabric', bumpScale: 0.03 });
  mat('m47GoldS',    { color: 0xF2C14E, roughness: 0.34, metalness: 0, tex: 'brass', rough: 'brass' });
  mat('m47Lamp',     { color: 0xFFD9A0, roughness: 0.45, metalness: 0, emissive: 0xFFD9A0, emissiveIntensity: 0.85, glow: true });
  mat('m47Porcelain',{ color: 0xFFFCF6, roughness: 0.34, metalness: 0, tex: 'tile', bumpScale: 0.005 });
  mat('m47Steel',    { color: 0xD9DEE4, roughness: 0.34, metalness: 0, tex: 'brass', bumpScale: 0.01 });
  mat('m47SteelD',   { color: 0x9AA3AD, roughness: 0.42, metalness: 0, tex: 'brass', bumpScale: 0.012 });
  mat('m47Brown',    { color: 0x8A6248, roughness: 0.72, metalness: 0, tex: 'fabric', bumpScale: 0.02 });
  mat('m47Stone',    { color: 0xC9C3B8, roughness: 0.9, metalness: 0, tex: 'road', bumpScale: 0.03 });
  mat('m47Shadow',   { color: 0xffffff, roughness: 1.0, metalness: 0, tex: 'm47ShadowTex', transparent: true, opacity: 1.0, depthWrite: false });
  // 부드러운 타원 접지 그림자 텍스처 (radial gradient)
  (function () {
    try {
      var cv = document.createElement('canvas'); cv.width = 128; cv.height = 128;
      var c = cv.getContext('2d');
      c.clearRect(0, 0, 128, 128);
      var g = c.createRadialGradient(64, 64, 4, 64, 64, 62);
      g.addColorStop(0, 'rgba(30,24,18,0.36)');
      g.addColorStop(0.5, 'rgba(30,24,18,0.20)');
      g.addColorStop(0.82, 'rgba(30,24,18,0.06)');
      g.addColorStop(1, 'rgba(30,24,18,0)');
      c.fillStyle = g;
      c.beginPath(); c.arc(64, 64, 62, 0, Math.PI * 2); c.fill();
      var t = new THREE.CanvasTexture(cv);
      t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true;
      B.H3TEX.m47ShadowTex = { map: t };
    } catch (eS) { try { console.error('[m47] shadow tex fail', eS); } catch (e2) {} }
  })();

  /* =====================================================================
   * 공통 캐릭터 헬퍼 (H3CB 안에서 사용)
   * ===================================================================== */
  // 공통 얼굴 — 세로 타원 눈 + 흰 하이라이트 + 볼터치 + 작은 입
  function m47Face(cb, opt) {
    opt = opt || {};
    var H = 'head', fy = opt.fy === undefined ? -0.045 : opt.fy, fz = opt.fz === undefined ? 0.146 : opt.fz;
    var ex = opt.ex || 0.064, ey = opt.ey || 1.32, er = opt.er || 0.026;
    var eyeC = opt.eye || C.eye;
    for (var i = 0; i < 2; i++) {
      var sx = i === 0 ? -1 : 1;
      cb.sph(H, eyeC, er, sx * ex, fy + 0.012, fz, 1.0, ey, 0.62);
      cb.sph(H, '#ffffff', er * 0.42, sx * ex - 0.008, fy + 0.012 + er * 0.55, fz + 0.022, 1, 1, 1);
      cb.sph(H, opt.blush || C.blush, opt.br || 0.034, sx * (opt.bx || 0.112), fy - 0.045, fz - 0.025, 1.18, 0.7, 0.42);
    }
    // 입 — 작은 반원
    cb.sph(H, opt.mouth || '#c96a5a', 0.02, 0, fy - 0.062, fz + 0.008, 1.45, 0.52, 0.6);
  }
  function m47Shoes(cb, part, y, col) {
    cb.sph(part, col || C.shoe, 0.058, 0, y, 0.016, 1.05, 0.62, 1.22);
  }
  // 머리(2.2등신): 중심 world y=0.52 (head 로컬 -0.02), r=0.17
  function m47HeadBase(cb, skinHex) {
    var H = 'head';
    cb.sph(H, skinHex, 0.17, 0, -0.02, 0, 1.03, 0.97, 0.98);
  }
  function m47Hair(cb, hairHex, style) {
    var H = 'head';
    // 뒤통수·옆머리 캡 (얼굴은 가리지 않게 뒤쪽 위주)
    cb.sph(H, hairHex, 0.174, 0, -0.005, -0.022, 1.02, 0.86, 0.98);
    cb.sph(H, hairHex, 0.168, 0, -0.06, -0.05, 1.0, 0.8, 0.78);
    // 앞머리 (이마 위)
    cb.sph(H, hairHex, 0.09, 0, 0.118, 0.082, 1.22, 0.40, 0.72);
    if (style === 'bun') { cb.sph(H, hairHex, 0.07, 0, 0.17, -0.09); }
    else if (style === 'bob') {
      cb.sph(H, hairHex, 0.085, -0.14, -0.04, -0.01, 0.72, 1.28, 0.9);
      cb.sph(H, hairHex, 0.085, 0.14, -0.04, -0.01, 0.72, 1.28, 0.9);
    } else if (style === 'spiky') {
      for (var i = 0; i < 3; i++) cb.cone(H, hairHex, 0.05, 0.1, -0.07 + i * 0.07, 0.15, -0.02, -0.12, 0, (i - 1) * 0.28);
    }
  }
  function m47TorsoBase(cb, bodyHex, bellyHex, skirtHex) {
    // 몸통: 짧고 통통 (y 0.17~0.36)
    cb.cap('torso', bodyHex, 0.152, 0.085, 0, 0.262, 0, 0, 0, 0, 1.05, 1.0, 0.9);
    if (bellyHex) cb.sph('torso', bellyHex, 0.115, 0, 0.25, 0.075, 1.08, 1.05, 0.62);
    if (skirtHex) { // A라인 스커트(위가 좁고 아래가 넓게)
      cb.cyl('torso', skirtHex, 0.152, 0.19, 0.17, 0, 0.135, 0, 0, 0, 0, 14);
      cb.tor('torso', skirtHex, 0.19, 0.03, 0, 0.055, 0, Math.PI / 2, 0, 0);
    }
    // 목
    cb.cyl('torso', C.skin1, 0.062, 0.07, 0.05, 0, 0.355, 0, 0, 0, 0, 10);
  }
  function m47Arm(cb, part, sleeveHex, handHex) {
    cb.cap(part, sleeveHex, 0.05, 0.085, 0, -0.075, 0, 0, 0, 0, 1, 1, 1);
    cb.sph(part, handHex || C.skin1, 0.05, 0, -0.168, 0);
  }
  function m47Legs(cb, pantsHex, skinHex) {
    for (var i = 0; i < 2; i++) {
      var part = i === 0 ? 'legL' : 'legR';
      cb.cap(part, pantsHex, 0.052, 0.062, 0, -0.052, 0);
      m47Shoes(cb, part, -0.118);
    }
  }

  /* =====================================================================
   * 직원 5역할 — M4.7 (#352 핵심 3역할 + 건설/수리 정합 업그레이드)
   * ===================================================================== */
  function m47Staff(staff) {
    var role = staff.role || 'server';
    var pf = staff.profile || { skin: C.skin1, hair: C.hair, style: 'short' };
    var skin = pf.skin || C.skin1, hair = pf.hair || C.hair, style = pf.style || 'short';
    var cb = new H3CB();

    if (role === 'reception') {
      /* ---- 프런트: 크림 유니폼 · 피치 캡모자(별 배지) · 스카프 매듭 · 명찰 ---- */
      m47Legs(cb, C.woodDeep, skin);
      m47TorsoBase(cb, C.cream, null, null);
      // 유니폼 재킷 포인트: 허리 벨트(피치) + 단추
      cb.box('torso', C.peach, 0.30, 0.045, 0.26, 0.02, 0, 0.185, 0.005, 0, 0, 0);
      cb.sph('torso', C.gold, 0.022, 0, 0.185, 0.135, 1, 1, 0.5);
      // 셔츠 V + 스카프 매듭(볼록) + 스카프 꼬리
      cb.box('torso', C.white, 0.09, 0.13, 0.03, 0.015, 0, 0.30, 0.118, 0.06, 0, 0);
      cb.tor('torso', C.peach, 0.105, 0.036, 0, 0.352, 0, Math.PI / 2, 0, 0);
      cb.sph('torso', C.peach, 0.05, 0.03, 0.335, 0.125, 1.1, 1.0, 0.8);
      cb.box('torso', C.peach, 0.07, 0.13, 0.035, 0.025, 0.07, 0.27, 0.125, 0.1, 0, -0.18);
      // 가슴 명찰(둥근 사각) + 골드 링
      cb.box('torso', C.creamSoft, 0.105, 0.062, 0.03, 0.02, -0.085, 0.295, 0.125);
      cb.box('torso', C.gold, 0.03, 0.022, 0.02, 0.008, -0.085, 0.295, 0.14);
      // 팔
      for (var i = 0; i < 2; i++) m47Arm(cb, i === 0 ? 'armL' : 'armR', C.cream, skin);
      // 머리 + 짧은 머리 + 캡모자
      m47HeadBase(cb, skin);
      m47Hair(cb, hair, style);
      var H = 'head';
      // 캡 챙(앞으로 살짝) + 돔 + 별 배지
      cb.sph(H, C.peach, 0.176, 0, 0.104, -0.005, 1.02, 0.56, 1.02);
      cb.cyl(H, C.peach, 0.170, 0.176, 0.062, 0, 0.088, 0, 0, 0, 0, 16);
      cb.box(H, '#F08A76', 0.24, 0.026, 0.15, 0.013, 0, 0.066, 0.185, 0.10, 0, 0);
      cb.sph(H, C.gold, 0.034, 0, 0.132, 0.165, 1, 1, 0.55);
      cb.sph(H, C.gold, 0.017, 0, 0.132, 0.182, 1, 1, 0.5);
      cb.cyl(H, C.cream, 0.177, 0.177, 0.016, 0, 0.057, 0, 0, 0, 0, 16);
      m47Face(cb, { fy: -0.048, fz: 0.152, bx: 0.116 });
      return cb.build();
    }

    if (role === 'cleaner') {
      /* ---- 하우스키핑: 세이지 원피스 + A라인 앞치마 · 번 머리끈 · 수건롤 · 스프레이/걸레 ---- */
      m47Legs(cb, C.creamSoft, skin);
      m47TorsoBase(cb, C.sage, null, C.sage);
      // A라인 앞치마 (몸통보다 넓게 퍼짐) + 어깨끈
      cb.cyl('torso', C.creamSoft, 0.15, 0.20, 0.17, 0, 0.125, 0.035, 0, 0, 0, 16);
      cb.box('torso', C.creamSoft, 0.20, 0.26, 0.035, 0.03, 0, 0.25, 0.115, 0.03, 0, 0);
      cb.box('torso', C.creamSoft, 0.035, 0.14, 0.03, 0.012, -0.07, 0.335, 0.11, 0.05, 0, 0.28);
      cb.box('torso', C.creamSoft, 0.035, 0.14, 0.03, 0.012, 0.07, 0.335, 0.11, 0.05, 0, -0.28);
      // 앞치마 주머니 + 접힌 수건 롤(하늘) + 흰 수건 롤
      cb.box('torso', '#F1E6D2', 0.17, 0.085, 0.03, 0.02, 0, 0.205, 0.14);
      cb.cyl('torso', C.white, 0.032, 0.032, 0.12, 0.045, 0.235, 0.155, 0, 0, Math.PI / 2, 10);
      cb.cyl('torso', C.sky, 0.026, 0.026, 0.09, -0.05, 0.23, 0.158, 0, 0, Math.PI / 2, 10);
      // 허리끈(피치) + 뒤 리본
      cb.tor('torso', C.peach, 0.168, 0.022, 0, 0.215, 0.012, Math.PI / 2, 0, 0);
      cb.sph('torso', C.peach, 0.055, 0, 0.215, -0.155, 1.25, 0.9, 0.6);
      // 팔: 왼손에 걸레(하늘), 오른손에 스프레이 병
      m47Arm(cb, 'armL', C.sage, skin); m47Arm(cb, 'armR', C.sage, skin);
      cb.box('armL', C.sky, 0.115, 0.03, 0.10, 0.014, -0.01, -0.205, 0.04, 0.25, 0, 0.15);
      cb.box('armL', C.white, 0.11, 0.022, 0.02, 0.01, -0.01, -0.19, 0.085, 0.25, 0, 0.15);
      cb.cyl('armR', C.mint, 0.034, 0.04, 0.10, 0.0, -0.215, 0.035, 0, 0, 0, 10);
      cb.cyl('armR', C.creamSoft, 0.016, 0.02, 0.05, 0.0, -0.155, 0.035, 0, 0, 0, 8);
      cb.box('armR', C.peach, 0.03, 0.022, 0.05, 0.008, 0.0, -0.145, 0.06, 0, 0, 0);
      // 머리 + 번 + 머리끈 + 머리띠
      m47HeadBase(cb, skin);
      m47Hair(cb, hair, style);
      cb.sph('head', hair, 0.082, 0, 0.165, -0.06);
      cb.tor('head', C.peach, 0.062, 0.02, 0, 0.135, -0.065, 0.3, 0, 0);
      cb.tor('head', C.white, 0.170, 0.02, 0, 0.075, -0.005, 0.26, 0, 0, Math.PI * 2);
      cb.sph('head', C.white, 0.03, 0.14, 0.052, 0.06, 1, 1, 0.8);
      m47Face(cb, { fy: -0.048, fz: 0.152, bx: 0.114 });
      return cb.build();
    }

    if (role === 'server') {
      /* ---- 요리사: 구름형 셰프모자(구 3~4개) · 토마토 목수건 · 둥근 배 · 국자 ---- */
      m47Legs(cb, C.brown, skin);
      // 둥근 배가 나온 몸통 + 더블버튼 재킷
      cb.cap('torso', C.creamSoft, 0.156, 0.075, 0, 0.266, 0, 0, 0, 0, 1.08, 1.0, 0.94);
      cb.sph('torso', C.creamSoft, 0.128, 0, 0.245, 0.06, 1.08, 1.05, 0.72);
      cb.sph('torso', C.gold, 0.018, -0.05, 0.31, 0.145, 1, 1, 0.5);
      cb.sph('torso', C.gold, 0.018, 0.05, 0.31, 0.145, 1, 1, 0.5);
      cb.sph('torso', C.gold, 0.018, -0.05, 0.24, 0.168, 1, 1, 0.5);
      cb.sph('torso', C.gold, 0.018, 0.05, 0.24, 0.168, 1, 1, 0.5);
      cb.cyl('torso', C.skin1, 0.062, 0.07, 0.05, 0, 0.36, 0, 0, 0, 0, 10);
      // 목수건(토마토) + 매듭 볼륨 + 꼬리
      cb.tor('torso', C.tomato, 0.11, 0.038, 0, 0.352, 0, Math.PI / 2, 0, 0);
      cb.sph('torso', C.tomato, 0.05, 0.035, 0.335, 0.125, 1.15, 1.0, 0.8);
      cb.box('torso', C.tomato, 0.075, 0.12, 0.035, 0.025, 0.075, 0.28, 0.13, 0.1, 0, -0.15);
      // 팔 + 소매 감은 자락 + 국자(오른손)·접시(왼손)
      for (var j = 0; j < 2; j++) m47Arm(cb, j === 0 ? 'armL' : 'armR', C.creamSoft, skin);
      cb.cyl('armR', C.steelDark, 0.014, 0.016, 0.24, 0.01, -0.215, 0.06, 0.35, 0, 0, 8);
      cb.sph('armR', C.steel, 0.055, 0.01, -0.30, 0.105, 1, 0.5, 1);
      cb.cyl('armL', C.creamSoft, 0.115, 0.10, 0.022, 0, -0.235, 0.05, 0, 0, 0, 16);
      cb.tor('armL', C.peach, 0.115, 0.014, 0, -0.225, 0.05, 0, 0, 0);
      // 머리 + 셰프모자(구름형: 구 4개 + 밴드)
      m47HeadBase(cb, skin);
      m47Hair(cb, hair, style);
      cb.cyl('head', C.creamSoft, 0.15, 0.165, 0.085, 0, 0.135, 0, 0, 0, 0, 16);
      cb.cyl('head', '#EFE2CC', 0.168, 0.168, 0.03, 0, 0.10, 0, 0, 0, 0, 16);
      cb.sph('head', C.creamSoft, 0.115, -0.085, 0.225, 0.0, 1, 0.95, 1);
      cb.sph('head', C.creamSoft, 0.115, 0.085, 0.225, 0.0, 1, 0.95, 1);
      cb.sph('head', C.creamSoft, 0.13, 0, 0.25, 0.01, 1, 0.95, 1);
      cb.sph('head', C.creamSoft, 0.10, 0, 0.22, -0.085, 1, 0.95, 1);
      cb.sph('head', C.creamSoft, 0.09, -0.03, 0.26, 0.09, 1, 0.9, 1);
      m47Face(cb, { fy: -0.042, fz: 0.152, bx: 0.116, br: 0.038 });
      return cb.build();
    }

    if (role === 'builder') {
      /* ---- 건설 인부: 머스타드 안전모 + 멜빵 작업복 + 망치 ---- */
      m47Legs(cb, C.woodDeep, skin);
      m47TorsoBase(cb, C.creamSoft, null, null);
      cb.box('torso', C.mustard, 0.24, 0.20, 0.035, 0.03, 0, 0.27, 0.118);
      cb.box('torso', C.mustard, 0.04, 0.13, 0.03, 0.012, -0.085, 0.335, 0.105, 0.05, 0, 0.22);
      cb.box('torso', C.mustard, 0.04, 0.13, 0.03, 0.012, 0.085, 0.335, 0.105, 0.05, 0, -0.22);
      cb.tor('torso', C.woodDeep, 0.16, 0.03, 0, 0.215, 0, Math.PI / 2, 0, 0);
      cb.box('torso', C.woodDeep, 0.09, 0.09, 0.06, 0.02, 0.125, 0.2, 0.12);
      for (var a = 0; a < 2; a++) m47Arm(cb, a === 0 ? 'armL' : 'armR', C.creamSoft, skin);
      cb.cyl('armR', C.woodDeep, 0.016, 0.018, 0.3, 0.01, -0.22, 0.055, 0.9, 0, 0, 8);
      cb.box('armR', C.steelDark, 0.15, 0.07, 0.07, 0.025, 0.01, -0.36, 0.155, 0.9, 0, 0);
      m47HeadBase(cb, skin); m47Hair(cb, hair, style);
      cb.sph('head', C.mustard, 0.185, 0, 0.115, -0.005, 1, 0.6, 1.02);
      cb.cyl('head', C.mustard, 0.208, 0.208, 0.026, 0, 0.106, 0.03, 0, 0, 0, 18);
      cb.box('head', '#E0AC38', 0.04, 0.04, 0.34, 0.014, 0, 0.2, 0);
      m47Face(cb, { fy: -0.05, fz: 0.152, bx: 0.116 });
      return cb.build();
    }

    /* ---- 수리공 ---- */
    m47Legs(cb, C.steelDark, skin);
    m47TorsoBase(cb, C.woodDeep, null, null);
    cb.box('torso', '#5B7DB0', 0.24, 0.2, 0.035, 0.03, 0, 0.27, 0.118);
    cb.box('torso', '#5B7DB0', 0.04, 0.13, 0.03, 0.012, -0.085, 0.335, 0.105, 0.05, 0, 0.22);
    cb.box('torso', '#5B7DB0', 0.04, 0.13, 0.03, 0.012, 0.085, 0.335, 0.105, 0.05, 0, -0.22);
    cb.tor('torso', C.gold, 0.16, 0.03, 0, 0.215, 0, Math.PI / 2, 0, 0);
    for (var q = 0; q < 2; q++) m47Arm(cb, q === 0 ? 'armL' : 'armR', C.woodDeep, skin);
    cb.cyl('armR', C.steelDark, 0.014, 0.016, 0.26, 0.01, -0.21, 0.06, 1.1, 1.1, 0, 8);
    m47HeadBase(cb, skin); m47Hair(cb, hair, style);
    cb.sph('head', '#5B7DB0', 0.178, 0, 0.115, -0.005, 1, 0.58, 1.02);
    cb.box('head', '#5B7DB0', 0.24, 0.024, 0.14, 0.012, 0, 0.098, 0.178, 0.09, 0, 0);
    m47Face(cb, { fy: -0.05, fz: 0.152, bx: 0.116 });
    return cb.build();
  }

  /* =====================================================================
   * 손님 — 기존 120종(12종족×10아키타입) 유지 + #352 대표 손님 업그레이드
   *   머리 비율 50% · 어깨 캐리어/백팩 볼록 · 여행모자/선글라스 · 손에 지도/폰 · 피부톤 3종
   * ===================================================================== */
  function mergeGeo(a, b) {
    var g1 = a.index ? a.toNonIndexed() : a, g2 = b.index ? b.toNonIndexed() : b;
    var out = new THREE.BufferGeometry();
    var names = ['position', 'normal', 'uv', 'color'];
    for (var i = 0; i < names.length; i++) {
      var nm = names[i], a1 = g1.attributes[nm], a2 = g2.attributes[nm];
      if (!a1 && !a2) continue;
      var n = (a1 ? a1.array.length : 0) + (a2 ? a2.array.length : 0);
      var arr = new Float32Array(n);
      if (a1) arr.set(a1.array, 0);
      if (a2) arr.set(a2.array, a1 ? a1.array.length : 0);
      out.setAttribute(nm, new THREE.BufferAttribute(arr, (a1 || a2).itemSize));
    }
    out.computeBoundingSphere(); out.computeBoundingBox();
    return out;
  }
  function scaleGeoAbout(geo, cy, s) {
    var g = geo.clone();
    g.translate(0, -cy, 0); g.scale(s, s, s); g.translate(0, cy, 0);
    g.computeBoundingSphere(); g.computeBoundingBox();
    return g;
  }
  function addColor(geo, hex) {
    var c = new THREE.Color(hex);
    var n = geo.attributes.position.count;
    var arr = new Float32Array(n * 3);
    for (var i = 0; i < n; i++) { arr[i * 3] = c.r; arr[i * 3 + 1] = c.g; arr[i * 3 + 2] = c.b; }
    geo.setAttribute('color', new THREE.BufferAttribute(arr, 3));
    return geo;
  }
  function recolorRegion(geo, pred, hex) {
    var pos = geo.attributes.position, col = geo.attributes.color;
    if (!col) return geo;
    var c = new THREE.Color(hex);
    for (var i = 0; i < pos.count; i++) {
      if (pred(pos.getX(i), pos.getY(i), pos.getZ(i))) { col.setXYZ(i, c.r, c.g, c.b); }
    }
    col.needsUpdate = true;
    return geo;
  }

  function m47Guest(kind) {
    var parts = B.h3GuestModel(kind);   // 기존 120종 베이스 (종족 귀·꼬리·부리·아키타입 모자/안경 유지)
    var ar = kind.ar || {}, sp = kind.sp || {}, id = kind.id || 0;
    // 1) 머리 비율 50% (약 +6%) — 2.2등신 통통
    if (parts.head) parts.head = scaleGeoAbout(parts.head, 0.54, 1.06);
    // 2) 피부톤 3종 로테이션 — 손(armL/armR 로컬 y<-0.15) 색 교체
    var skin = [C.skin1, C.skin2, C.skin3][id % 3];
    ['armL', 'armR'].forEach(function (k) { if (parts[k]) recolorRegion(parts[k], function (x, y) { return y < -0.148; }, skin); });
    // 3) #352 대표 손님 소품: 등에 캐리어/백팩 볼록 + 왼손에 지도/폰 + 여행모자/선글라스
    var cb = new H3CB();
    var bagC = (id % 2 === 0) ? C.coral : C.mustard;
    // 어깨 뒤 백팩 볼록 (몸통 뒤쪽 -z)
    cb.sph('torso', bagC, 0.125, 0, 0.30, -0.135, 1.15, 0.95, 0.72);
    cb.box('torso', '#F7E3B0', 0.11, 0.035, 0.02, 0.01, 0, 0.33, -0.205);
    cb.box('torso', '#F7E3B0', 0.03, 0.12, 0.02, 0.008, 0, 0.30, -0.21);
    // 어깨끈 2
    cb.box('torso', bagC, 0.028, 0.14, 0.03, 0.01, -0.085, 0.35, 0.105, 0.1, 0, 0.12);
    cb.box('torso', bagC, 0.028, 0.14, 0.03, 0.01, 0.085, 0.35, 0.105, 0.1, 0, -0.12);
    // 왼손에 작은 지도(또는 휴대폰)
    if (id % 2 === 0) {
      cb.box('armL', '#FDF6E3', 0.10, 0.012, 0.085, 0.006, 0.0, -0.205, 0.045, 0.55, 0.2, 0.15);
      cb.box('armL', '#E8C9A0', 0.02, 0.008, 0.07, 0.003, -0.02, -0.206, 0.05, 0.55, 0.2, 0.15);
      cb.box('armL', '#E8C9A0', 0.02, 0.008, 0.07, 0.003, 0.02, -0.198, 0.035, 0.55, 0.2, 0.15);
    } else {
      cb.box('armL', '#3A3F4C', 0.06, 0.012, 0.10, 0.006, 0.0, -0.205, 0.04, 0.6, 0, 0.1);
      cb.box('armL', '#A9D8FF', 0.05, 0.008, 0.085, 0.003, 0.0, -0.212, 0.042, 0.6, 0, 0.1);
    }
    // 여행모자 보강: 모자 없는 아키타입엔 작은 밀짚모자(크림+머스타드 띠)
    if (ar.hat === 'none') {
      cb.cyl('head', '#F4DFA8', 0.155, 0.175, 0.028, 0, 0.15, 0, 0, 0, 0, 14);
      cb.cyl('head', '#F4DFA8', 0.105, 0.12, 0.075, 0, 0.19, 0, 0, 0, 0, 14);
      cb.cyl('head', C.coral, 0.123, 0.123, 0.025, 0, 0.165, 0, 0, 0, 0, 14);
    } else if (ar.hat === 'cap') {
      // 여행모자: 모자 위에 선글라스(검정 렌즈 2개) 얹기
      cb.box('head', '#2A2A33', 0.07, 0.03, 0.02, 0.01, -0.05, 0.185, 0.105);
      cb.box('head', '#2A2A33', 0.07, 0.03, 0.02, 0.01, 0.05, 0.185, 0.105);
      cb.box('head', '#2A2A33', 0.03, 0.012, 0.014, 0.004, 0, 0.185, 0.11);
    }
    var extra = cb.build();
    for (var k in extra) parts[k] = parts[k] ? mergeGeo(parts[k], extra[k]) : extra[k];
    return parts;
  }

  /* =====================================================================
   * 대표 가구 7종 (#352) — H3MB 빌더
   * ===================================================================== */
  function m47Item(itemId) {
    var def = B.ITEM_BY_ID ? B.ITEM_BY_ID[itemId] : null;
    var handlers = {
      LOB01: buildFrontDesk, bed_001: buildBed1, bed_007: buildBed2, bed_014: buildBed3,
      RES01: buildTable, RES03: buildKitchenCounter, LOB06: buildBigPlant, LOB03: buildSofa
    };
    var fn = handlers[itemId];
    if (!fn || !def) return B.h3GetModel(itemId);
    var sz = B.h3FootprintSize(def);
    var mb = new H3MB();
    fn(mb, def, sz.w, sz.h);
    var comp = mb.compile();
    comp.w = sz.w; comp.h = sz.h;
    var maxY = 0.4;
    for (var i = 0; i < comp.buckets.length; i++) {
      var bb = comp.buckets[i].geometry.boundingBox;
      if (bb && bb.max.y > maxY) maxY = bb.max.y;
    }
    comp.maxY = maxY;
    return comp;
  }
  function shadowPlane(mb, w, d, y) { mb.plane('m47Shadow', w * 0.93, d * 0.90, 0, y === undefined ? 0.014 : y, 0, 0); }

  /* ---- 1) 프런트데스크 LOB01 (2x1) ---- */
  function buildFrontDesk(B0) {
    var i, x;
    shadowPlane(B0, 1.96, 0.66);
    // 받침(우드 딥) + 곡면 배 나온 몸통(우드)
    B0.box('m47WoodDeep', 1.88, 0.09, 0.56, 0.045, 0, 0.045, 0);
    B0.box('m47WoodDesk', 1.84, 0.44, 0.5, 0.14, 0, 0.30, 0.0);
    B0.box('m47WoodDesk', 0.5, 0.4, 0.1, 0.09, -0.46, 0.30, 0.2);
    B0.box('m47WoodDesk', 0.5, 0.4, 0.1, 0.09, 0.0, 0.30, 0.2);
    B0.box('m47WoodDesk', 0.5, 0.4, 0.1, 0.09, 0.46, 0.30, 0.2);
    // 앞면 민트 패널 3장 + 골드 트림
    for (i = 0; i < 3; i++) {
      x = -0.6 + i * 0.6;
      B0.box('m47MintP', 0.5, 0.30, 0.06, 0.045, x, 0.30, 0.255);
      B0.box('m47GoldS', 0.34, 0.022, 0.025, 0.01, x, 0.30, 0.292);
    }
    B0.box('m47GoldS', 1.86, 0.028, 0.035, 0.012, 0, 0.485, 0.275);
    // 상판(크림) — 모서리 두껍게
    B0.box('m47Cream', 1.98, 0.085, 0.68, 0.038, 0, 0.56, 0);
    B0.box('m47CreamS', 1.9, 0.03, 0.04, 0.012, 0, 0.512, 0.30);
    // 골드 벨(돔 + 버튼 + 받침)
    B0.cyl('m47GoldS', 0.095, 0.095, 0.018, -0.58, 0.612, 0.11, 0, 0, 0, 14);
    B0.sph('m47GoldS', 0.08, -0.58, 0.648, 0.11, 1, 0.72, 1);
    B0.cyl('m47WoodDeep', 0.022, 0.022, 0.034, -0.58, 0.69, 0.11, 0, 0, 0, 8);
    B0.sph('m47CreamS', 0.02, -0.58, 0.71, 0.11);
    // 작은 꽃병 + 꽃 3송이
    B0.lathe('m47Porcelain', [[0.03, 0], [0.065, 0.02], [0.06, 0.11], [0.035, 0.145]], 12, -0.27, 0.602, 0.10);
    B0.sph('m47LeafA', 0.045, -0.30, 0.79, 0.10, 1.0, 0.75, 0.9);
    B0.sph('m47LeafC', 0.04, -0.24, 0.78, 0.10, 1.0, 0.75, 0.9);
    B0.sph('m47Peach', 0.05, -0.285, 0.835, 0.105, 1, 0.85, 1);
    B0.sph('m47Mustard', 0.032, -0.285, 0.845, 0.125);
    B0.sph('m47Lavender', 0.038, -0.235, 0.81, 0.12);
    // 키카드 스탠드(작은 나무 거치대 + 카드 3장)
    B0.box('m47WoodDeep', 0.2, 0.035, 0.11, 0.015, 0.02, 0.63, 0.08);
    B0.box('m47Cream', 0.15, 0.05, 0.012, 0.006, 0.02, 0.675, 0.075, -0.32, 0, 0);
    B0.box('m47Mint', 0.15, 0.02, 0.012, 0.006, 0.02, 0.70, 0.085, -0.32, 0, 0);
    B0.box('m47GoldS', 0.05, 0.02, 0.014, 0.006, -0.02, 0.659, 0.078, -0.32, 0, 0);
    // 작은 체크인 태블릿(스크린) 오른쪽
    B0.box('m47WoodDeep', 0.2, 0.02, 0.14, 0.01, 0.62, 0.612, -0.02);
    B0.box('black', 0.22, 0.17, 0.03, 0.02, 0.62, 0.72, -0.04, -0.22, 0.15, 0);
    B0.box('screen', 0.185, 0.135, 0.015, 0.01, 0.62, 0.723, -0.028, -0.22, 0.15, 0);
    // 뒤쪽 둥근 벽시계(둥근 백보드에 거치 — 스프라이트에서도 자연스럽게)
    B0.box('m47WoodDesk', 0.62, 0.5, 0.07, 0.05, -0.3, 0.89, -0.25);
    B0.box('m47Cream', 0.52, 0.4, 0.04, 0.04, -0.3, 0.89, -0.222);
    B0.cyl('m47WoodDesk', 0.05, 0.06, 0.16, -0.3, 0.66, -0.25, 0, 0, 0, 8);
    B0.tor('m47GoldS', 0.14, 0.024, -0.3, 1.02, -0.195, 0, 0, 0);
    B0.cyl('m47CreamS', 0.125, 0.125, 0.03, -0.3, 1.02, -0.198, Math.PI / 2, 0, 0, 18);
    B0.box('m47WoodDeep', 0.014, 0.085, 0.014, 0.005, -0.3, 1.055, -0.185);
    B0.box('m47WoodDeep', 0.06, 0.014, 0.014, 0.005, -0.272, 1.02, -0.185);
    B0.sph('m47GoldS', 0.018, -0.3, 1.02, -0.18);
    // 오른쪽 코너 화분(작은 잎)
    B0.cyl('m47Terra', 0.07, 0.085, 0.1, 0.85, 0.655, 0.05, 0, 0, 0, 10);
    B0.sph('m47LeafA', 0.075, 0.85, 0.745, 0.05, 1.1, 0.8, 1);
    B0.sph('m47LeafC', 0.05, 0.80, 0.73, 0.07);
    // 따뜻한 조명
    B0.light(0.62, 0.72, 0.0, 0xcfe0ff, 0.45, 2.0);
    B0.light(-0.28, 0.85, 0.05, 0xffc070, 1.1, 3.8);
  }

  /* ---- 2) 침대 1★ bed_001 간이 매트 (1x2) ---- */
  function buildBed1(B0) {
    shadowPlane(B0, 0.95, 1.92);
    // 낮은 프레임 4각 스터브
    for (var i = 0; i < 2; i++) for (var j = 0; j < 2; j++)
      B0.box('m47WoodBed1', 0.09, 0.07, 0.09, 0.03, i ? 0.36 : -0.36, 0.035, j ? 0.82 : -0.82);
    B0.box('m47WoodBed1', 0.88, 0.10, 1.86, 0.05, 0, 0.10, 0);
    // 매트리스(크림) + 이불(하늘)
    B0.box('m47CreamS', 0.80, 0.15, 1.74, 0.07, 0, 0.215, 0);
    B0.box('m47Sky', 0.84, 0.10, 1.02, 0.05, 0, 0.315, 0.32);
    // 접힌 담요 끝단(크림 밴드 2줄)
    B0.box('m47CreamS', 0.85, 0.06, 0.17, 0.03, 0, 0.355, -0.155);
    B0.box('m47Sky', 0.86, 0.035, 0.06, 0.017, 0, 0.372, -0.05);
    // 발치 접힌 끝 + 드리운 자락
    B0.box('m47CreamS', 0.84, 0.05, 0.20, 0.025, 0, 0.335, 0.745);
    B0.box('m47Sky', 0.76, 0.16, 0.04, 0.02, 0, 0.25, 0.905);
    // 통통 베개 1개
    B0.sph('m47CreamS', 0.17, 0, 0.36, -0.60, 1.42, 0.5, 0.82);
    B0.sph('m47CreamS', 0.10, 0, 0.375, -0.60, 1.5, 0.5, 1.0);
    // 침대 옆 작은 러그(발치 옆)
    B0.cyl('m47PeachS', 0.17, 0.17, 0.014, -0.30, 0.012, 0.70, 0, 0, 0, 16);
    B0.cyl('m47CreamS', 0.12, 0.12, 0.016, -0.30, 0.014, 0.70, 0, 0, 0, 16);
    B0.cyl('m47PeachS', 0.075, 0.075, 0.018, -0.30, 0.016, 0.70, 0, 0, 0, 14);
  }

  /* ---- 3) 침대 2★ bed_007 (아치 헤드보드 · 베개 2 · 민트 쿠션 · 작은 램프) ---- */
  function buildBed2(B0) {
    shadowPlane(B0, 0.95, 1.92);
    var i;
    for (i = 0; i < 2; i++) for (var j = 0; j < 2; j++)
      B0.box('m47WoodDesk', 0.085, 0.11, 0.085, 0.03, i ? 0.33 : -0.33, 0.055, j ? 0.80 : -0.80);
    B0.box('m47WoodDesk', 0.80, 0.13, 1.80, 0.055, 0, 0.175, 0);
    // 아치 헤드보드: 두 기둥 + 반원 아치 + 안쪽 패널
    B0.box('m47WoodDesk', 0.085, 0.52, 0.085, 0.03, -0.30, 0.38, -0.885);
    B0.box('m47WoodDesk', 0.085, 0.52, 0.085, 0.03, 0.30, 0.38, -0.885);
    B0.tor('m47WoodDesk', 0.30, 0.05, 0, 0.635, -0.885, 0, 0, 0, Math.PI);
    B0.box('m47CreamS', 0.56, 0.30, 0.07, 0.05, 0, 0.50, -0.875);
    B0.sph('m47WoodDesk', 0.05, -0.30, 0.65, -0.885);
    B0.sph('m47WoodDesk', 0.05, 0.30, 0.65, -0.885);
    // 매트리스 + 피치 이불 + 접힌 크림단
    B0.box('m47CreamS', 0.74, 0.15, 1.70, 0.07, 0, 0.305, 0);
    B0.box('m47PeachS', 0.78, 0.095, 1.02, 0.047, 0, 0.405, 0.28);
    B0.box('m47CreamS', 0.79, 0.055, 0.17, 0.027, 0, 0.445, -0.19);
    B0.box('m47PeachS', 0.80, 0.045, 0.2, 0.022, 0, 0.40, 0.765);
    // 베개 2개(통통) + 민트 쿠션 1개
    B0.sph('m47CreamS', 0.16, -0.17, 0.45, -0.60, 1.05, 0.52, 0.80);
    B0.sph('m47CreamS', 0.16, 0.17, 0.45, -0.60, 1.05, 0.52, 0.80);
    B0.sph('m47Mint', 0.115, 0, 0.47, -0.335, 1.25, 0.62, 0.5);
    B0.sph('m47Mint', 0.07, 0.10, 0.50, -0.33, 1.2, 0.6, 0.5);
    // 사이드 테이블 + 작은 램프(emissive)
    B0.cyl('m47WoodDesk', 0.14, 0.14, 0.035, 0.39, 0.40, -0.83, 0, 0, 0, 14);
    B0.cyl('m47WoodDeep', 0.035, 0.045, 0.38, 0.39, 0.21, -0.83, 0, 0, 0, 8);
    B0.cyl('m47WoodDeep', 0.1, 0.11, 0.025, 0.39, 0.03, -0.83, 0, 0, 0, 12);
    B0.cyl('m47GoldS', 0.03, 0.045, 0.06, 0.39, 0.45, -0.83, 0, 0, 0, 10);
    B0.sph('m47Lamp', 0.085, 0.39, 0.545, -0.83, 1, 0.85, 1);
    B0.sph('m47CreamS', 0.016, 0.39, 0.63, -0.83);
    B0.light(0.39, 0.55, -0.80, 0xffd9a0, 0.85, 2.8);
  }

  /* ---- M4.8 — 수제 곡면 천(양면 그리드) 헬퍼 · 3★ 캐노피 아치 드레이프 (뮤즈 #357) ----
   *   뮤즈 #357: 납작 원판(눌린 Sphere) 2개 → 4기둥을 깔끔히 덮는 직사각 아치 곡면 + 주름 프릴/발랑스
   *   bed_014 전용. 다른 가구/캐릭터는 건드리지 않는다. */
  function m48SheetGeo(nu, nv, fn, uvScale) {
    var cols = nu + 1, rows = nv + 1, P = [], N = [], i, j;
    for (j = 0; j < rows; j++) for (i = 0; i < cols; i++) P.push(fn(i / nu, j / nv));
    for (j = 0; j < rows; j++) for (i = 0; i < cols; i++) {
      var a = P[j * cols + Math.max(0, i - 1)], b = P[j * cols + Math.min(nu, i + 1)];
      var c = P[Math.max(0, j - 1) * cols + i], d = P[Math.min(nv, j + 1) * cols + i];
      var ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2];
      var vx = d[0] - c[0], vy = d[1] - c[1], vz = d[2] - c[2];
      var nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
      var l = Math.sqrt(nx * nx + ny * ny + nz * nz) || 1;
      N.push([nx / l, ny / l, nz / l]);
    }
    var pos = [], nor = [], uv = [], su = uvScale ? uvScale[0] : 1, sv = uvScale ? uvScale[1] : 1;
    function tri(ia, ib, ic, flip) {
      var ids = flip ? [ia, ic, ib] : [ia, ib, ic];
      for (var k = 0; k < 3; k++) {
        var id = ids[k], ii = id % cols, jj = (id - ii) / cols, p = P[id], n = N[id];
        pos.push(p[0], p[1], p[2]);
        nor.push(flip ? -n[0] : n[0], flip ? -n[1] : n[1], flip ? -n[2] : n[2]);
        uv.push((ii / nu) * su, (jj / nv) * sv);
      }
    }
    for (j = 0; j < nv; j++) for (i = 0; i < nu; i++) {
      var A = j * cols + i, B = A + 1, C = A + cols, D = C + 1;
      tri(A, B, C, false); tri(B, D, C, false);
      tri(A, B, C, true); tri(B, D, C, true);
    }
    var g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    g.computeBoundingBox(); g.computeBoundingSphere();
    return g;
  }
  var _m48Canopy = null;
  function m48CanopyGeos() {
    if (_m48Canopy) return _m48Canopy;
    var halfW = 0.405, zA = -1.015, zB = 0.715, yEdge = 1.148, rise = 0.096;
    function archY(u) {
      var c = Math.max(0, Math.cos(Math.abs(u) * Math.PI * 0.5));
      return yEdge + rise * Math.pow(c, 0.86);
    }
    function zSag(v) { return -0.020 * Math.sin(Math.PI * v); }
    // 1) 메인 아치 드레이프: 4기둥 사이를 덮는 직사각 곡면 (x 아치 + z 살짝 처짐)
    var top = m48SheetGeo(20, 12, function (u, v) {
      var su = u * 2 - 1;
      return [su * halfW, archY(su) + zSag(v), zA + v * (zB - zA)];
    }, [2.2, 4.0]);
    // 2) 좌우 옆 주름 프릴 (7주름 + 물결 밑단)
    function sideFrill(sgn) {
      return m48SheetGeo(44, 3, function (u, v) {
        var ph = u * Math.PI * 2 * 7.0;
        var wv = 0.5 + 0.5 * Math.sin(ph + 0.7);
        var x = sgn * (halfW - 0.004 + 0.022 * wv);
        var h = 0.074 + 0.016 * Math.cos(ph + 0.7);
        return [x, yEdge + zSag(u) - v * h, zA + u * (zB - zA)];
      }, [3.5, 0.6]);
    }
    // 3) 앞뒤 발랑스: 아치 단면을 따라 늘어진 짧은 주름 커튼
    function valance(zEnd, dir, hBase, vEnd) {
      return m48SheetGeo(30, 3, function (u, v) {
        var su = u * 2 - 1, ph = u * Math.PI * 2 * 6.0;
        var wv = 0.5 + 0.5 * Math.sin(ph + 0.5);
        var h = hBase * (0.80 + 0.20 * Math.cos(ph + 0.5));
        return [su * halfW, archY(su) + zSag(vEnd) - v * h, zEnd + dir * (0.004 + 0.010 * wv)];
      }, [2.2, 0.5]);
    }
    // 4) 앞 발랑스 밑단 라벤더 띠 (M4.7 라벤더 포인트 유지)
    var hFront = 0.112;
    var hem = m48SheetGeo(30, 1, function (u, v) {
      var su = u * 2 - 1, ph = u * Math.PI * 2 * 6.0;
      var h = hFront * (0.80 + 0.20 * Math.cos(ph + 0.5));
      return [su * halfW, archY(su) - h + 0.016 - v * 0.026, zB + 0.018];
    }, [2.2, 0.3]);
    _m48Canopy = { top: top, sideL: sideFrill(-1), sideR: sideFrill(1), front: valance(zB, 1, hFront, 1), back: valance(zA, -1, 0.082, 0), hem: hem };
    return _m48Canopy;
  }

  /* ---- 4) 침대 3★ bed_014 (4기둥 캐노피 + 처진 천 · 높은 헤드보드 · 베개2+쿠션2 · 발치 벤치 · 램프2) ---- */
  function buildBed3(B0) {
    shadowPlane(B0, 0.95, 1.92);
    var i, sx, sz;
    // 발치 벤치 공간 확보를 위해 침대 길이 1.58 (z -0.95..0.63)
    var z0 = -0.95, z1 = 0.63, zc = (z0 + z1) / 2, zl = z1 - z0;
    // legs
    for (i = 0; i < 2; i++) for (var j = 0; j < 2; j++)
      B0.box('m47WoodDeep', 0.085, 0.13, 0.085, 0.03, i ? 0.34 : -0.34, 0.065, j ? z1 - 0.06 : z0 + 0.06);
    // frame + gold trim
    B0.box('m47WoodDeep', 0.82, 0.13, zl, 0.055, 0, 0.19, zc);
    B0.box('m47GoldS', 0.84, 0.024, 0.04, 0.012, 0, 0.255, z1 + 0.005);
    // 높은 헤드보드 + 라벤더 패널 + 금장 버튼
    B0.box('m47WoodDeep', 0.80, 0.70, 0.09, 0.06, 0, 0.60, z0 - 0.005);
    B0.box('m47Lavender', 0.60, 0.46, 0.06, 0.04, 0, 0.62, z0 + 0.035);
    for (i = 0; i < 3; i++) B0.sph('m47GoldS', 0.022, -0.18 + i * 0.18, 0.72, z0 + 0.065, 1, 1, 0.5);
    // 4기둥 캐노피
    for (i = 0; i < 2; i++) for (j = 0; j < 2; j++) {
      sx = i ? 0.38 : -0.38; sz = j ? z1 + 0.05 : z0 - 0.03;
      B0.cyl('m47WoodDeep', 0.034, 0.04, 1.14, sx, 0.57, sz, 0, 0, 0, 10);
      B0.sph('m47GoldS', 0.048, sx, 1.16, sz);
    }
    // 상단 프레임 + M4.8 아치 드레이프 캐노피 천(직사각 곡면 · 주름 프릴/발랑스 · 라벤더 밑단)
    B0.box('m47WoodDeep', 0.80, 0.045, 0.045, 0.018, 0, 1.12, z0 - 0.03);
    B0.box('m47WoodDeep', 0.80, 0.045, 0.045, 0.018, 0, 1.12, z1 + 0.05);
    var C48 = m48CanopyGeos();
    B0.push(C48.top, 'm47CreamS', 0, 0, 0, 0, 0, 0, 1, 1, 1);
    B0.push(C48.sideL, 'm47CreamS', 0, 0, 0, 0, 0, 0, 1, 1, 1);
    B0.push(C48.sideR, 'm47CreamS', 0, 0, 0, 0, 0, 0, 1, 1, 1);
    B0.push(C48.front, 'm47CreamS', 0, 0, 0, 0, 0, 0, 1, 1, 1);
    B0.push(C48.back, 'm47CreamS', 0, 0, 0, 0, 0, 0, 1, 1, 1);
    B0.push(C48.hem, 'm47Lavender', 0, 0, 0, 0, 0, 0, 1, 1, 1);
    // 매트리스 + 크림 이불 + 라벤더 러너(금장 라인)
    B0.box('m47CreamS', 0.76, 0.15, zl - 0.12, 0.07, 0, 0.325, zc);
    B0.box('m47Cream', 0.80, 0.095, 0.94, 0.047, 0, 0.425, 0.16);
    B0.box('m47CreamS', 0.81, 0.055, 0.16, 0.027, 0, 0.462, -0.29);
    B0.box('m47Lavender', 0.81, 0.05, 0.24, 0.024, 0, 0.447, 0.50);
    B0.box('m47GoldS', 0.815, 0.02, 0.03, 0.01, 0, 0.475, 0.40);
    // 베개 2 + 쿠션 2(라벤더)
    B0.sph('m47CreamS', 0.155, -0.175, 0.475, -0.66, 1.05, 0.52, 0.80);
    B0.sph('m47CreamS', 0.155, 0.175, 0.475, -0.66, 1.05, 0.52, 0.80);
    B0.sph('m47Lavender', 0.11, -0.11, 0.50, -0.43, 1.2, 0.62, 0.5);
    B0.sph('m47PeachS', 0.105, 0.14, 0.49, -0.42, 1.2, 0.62, 0.5);
    // 발치 벤치 + 쿠션
    B0.box('m47WoodDeep', 0.68, 0.075, 0.22, 0.03, 0, 0.30, 0.80);
    for (i = 0; i < 2; i++) for (j = 0; j < 2; j++)
      B0.box('m47WoodDeep', 0.07, 0.20, 0.07, 0.025, i ? 0.28 : -0.28, 0.17, j ? 0.87 : 0.73);
    B0.sph('m47Lavender', 0.13, 0, 0.365, 0.80, 1.9, 0.34, 0.62);
    // 램프 2 (헤드보드 기둥 안쪽)
    for (i = 0; i < 2; i++) {
      sx = i ? 0.335 : -0.335;
      B0.cyl('m47GoldS', 0.03, 0.045, 0.08, sx, 0.74, -0.86, 0, 0, 0, 10);
      B0.sph('m47Lamp', 0.075, sx, 0.83, -0.86, 1, 0.85, 1);
    }
    B0.light(0, 0.9, -0.3, 0xffd9a0, 1.15, 3.6);
  }

  /* ---- 5) 식탁 RES01 2인테이블 (1x1) ---- */
  function buildTable(B0) {
    shadowPlane(B0, 0.9, 0.9);
    // 둥근 상판(우드) + 크림 림 + 중앙 받침
    B0.cyl('m47WoodDesk', 0.36, 0.36, 0.06, 0, 0.50, 0, 0, 0, 0, 22);
    B0.tor('m47CreamS', 0.355, 0.02, 0, 0.535, 0, Math.PI / 2, 0, 0);
    B0.cyl('m47WoodDeep', 0.04, 0.05, 0.46, 0, 0.24, 0, 0, 0, 0, 10);
    B0.cyl('m47WoodDeep', 0.19, 0.22, 0.045, 0, 0.03, 0, 0, 0, 0, 18);
    // 아치 등받이 의자 2 (토마토 쿠션)
    for (var s = -1; s <= 1; s += 2) {
      var cz = s * 0.43, ry = s > 0 ? 0 : Math.PI;  // 등받이는 바깥쪽
      var bx = 0, bz = cz + s * 0.135;
      B0.box('m47WoodDesk', 0.30, 0.05, 0.30, 0.025, bx, 0.37, cz, 0, 0, 0);
      B0.box('m47Tomato', 0.265, 0.055, 0.265, 0.028, bx, 0.415, cz, 0, 0, 0);
      B0.sph('m47Tomato', 0.105, bx, 0.43, cz, 1.25, 0.5, 1.25);
      for (var q = 0; q < 2; q++) for (var r = 0; r < 2; r++)
        B0.box('m47WoodDeep', 0.04, 0.36, 0.04, 0.015, bx + (q ? 0.12 : -0.12), 0.18, cz + (r ? 0.12 : -0.12));
      // 아치 등받이 (기둥 2 + 반원 아치)
      B0.box('m47WoodDesk', 0.04, 0.34, 0.04, 0.015, bx - 0.12, 0.56, bz);
      B0.box('m47WoodDesk', 0.04, 0.34, 0.04, 0.015, bx + 0.12, 0.56, bz);
      B0.tor('m47WoodDesk', 0.12, 0.024, bx, 0.72, bz, 0, 0, 0, Math.PI);
      B0.sph('m47WoodDesk', 0.03, bx - 0.12, 0.73, bz);
      B0.sph('m47WoodDesk', 0.03, bx + 0.12, 0.73, bz);
    }
    // 식기: 접시 2 + 컵 2 + 꽃병 + 메뉴판 스탠드
    B0.cyl('m47Porcelain', 0.085, 0.07, 0.02, -0.14, 0.54, -0.05, 0, 0, 0, 14);
    B0.sph('m47CreamS', 0.05, -0.14, 0.565, -0.05, 1.25, 0.55, 1.1);
    B0.sph('m47Tomato', 0.024, -0.125, 0.585, -0.04);
    B0.sph('m47LeafA', 0.022, -0.16, 0.58, -0.06);
    B0.cyl('m47Porcelain', 0.085, 0.07, 0.02, 0.16, 0.54, 0.02, 0, 0, 0, 14);
    B0.sph('m47CreamS', 0.045, 0.16, 0.563, 0.02, 1.25, 0.5, 1.1);
    B0.cyl('m47Porcelain', 0.036, 0.03, 0.075, -0.24, 0.568, 0.14, 0, 0, 0, 10);
    B0.cyl('m47Mint', 0.037, 0.031, 0.02, -0.24, 0.60, 0.14, 0, 0, 0, 10);
    B0.cyl('m47Porcelain', 0.036, 0.03, 0.075, 0.25, 0.568, -0.12, 0, 0, 0, 10);
    B0.cyl('m47Mint', 0.037, 0.031, 0.02, 0.25, 0.60, -0.12, 0, 0, 0, 10);
    B0.lathe('m47Porcelain', [[0.02, 0], [0.05, 0.02], [0.045, 0.09], [0.022, 0.12]], 10, 0.02, 0.535, -0.24);
    B0.sph('m47LeafA', 0.04, 0.02, 0.68, -0.24, 1, 0.8, 1);
    B0.sph('m47Peach', 0.042, 0.02, 0.72, -0.24);
    B0.sph('m47Mustard', 0.018, 0.02, 0.725, -0.215);
    // 메뉴판 스탠드
    B0.box('m47WoodDeep', 0.10, 0.02, 0.06, 0.01, 0.03, 0.542, 0.20);
    B0.box('m47CreamS', 0.11, 0.13, 0.016, 0.01, 0.03, 0.61, 0.195, -0.25, 0, 0);
    B0.box('m47GoldS', 0.085, 0.02, 0.012, 0.006, 0.03, 0.64, 0.178, -0.25, 0, 0);
    B0.box('m47Tomato', 0.06, 0.014, 0.012, 0.004, 0.03, 0.60, 0.18, -0.25, 0, 0);
  }

  /* ---- 6) 주방카운터 RES03 (2x1) — 크림 조리대 + 우드 상판 + 냄비(뚜껑 손잡이) + 접시 스택 ---- */
  function buildKitchenCounter(B0) {
    shadowPlane(B0, 1.96, 0.66);
    var i;
    B0.box('m47WoodDeep', 1.9, 0.07, 0.56, 0.03, 0, 0.035, 0);
    B0.box('m47Cream', 1.88, 0.72, 0.56, 0.075, 0, 0.43, 0);
    // 앞면 가로줄 2개(그루브) + 손잡이
    B0.box('m47PeachS', 1.74, 0.028, 0.02, 0.01, 0, 0.56, 0.283);
    B0.box('m47PeachS', 1.74, 0.028, 0.02, 0.01, 0, 0.30, 0.283);
    B0.box('m47GoldS', 0.3, 0.026, 0.03, 0.012, -0.5, 0.43, 0.288);
    B0.box('m47GoldS', 0.3, 0.026, 0.03, 0.012, 0.5, 0.43, 0.288);
    // 우드 상판(모서리 둥글게 두껍게)
    B0.box('m47WoodDesk', 1.96, 0.08, 0.66, 0.035, 0, 0.83, 0);
    // 냄비(뚜껑 손잡이) + 김
    B0.cyl('black', 0.155, 0.155, 0.02, -0.45, 0.88, 0.0, 0, 0, 0, 18);
    B0.cyl('m47Steel', 0.15, 0.145, 0.17, -0.45, 0.97, 0.0, 0, 0, 0, 16);
    B0.cyl('m47SteelD', 0.165, 0.165, 0.028, -0.45, 1.065, 0.0, 0, 0, 0, 16);
    B0.sph('m47WoodDeep', 0.036, -0.45, 1.10, 0.0);
    B0.box('m47WoodDeep', 0.06, 0.03, 0.03, 0.012, -0.62, 1.0, 0);
    B0.box('m47WoodDeep', 0.06, 0.03, 0.03, 0.012, -0.28, 1.0, 0);
    B0.steam(-0.45, 1.12, 0, 3, 0.09, 0.9);
    // 프라이팬 + 접시 스택
    B0.cyl('black', 0.12, 0.12, 0.02, 0.0, 0.88, 0.05, 0, 0, 0, 16);
    B0.cyl('m47SteelD', 0.125, 0.11, 0.035, 0.0, 0.905, 0.05, 0, 0, 0, 16);
    B0.box('m47WoodDeep', 0.2, 0.025, 0.035, 0.012, 0.19, 0.92, 0.05, 0, 0, -0.12);
    for (i = 0; i < 5; i++) B0.cyl('m47Porcelain', 0.095 - i * 0.004, 0.09 - i * 0.004, 0.018, 0.30, 0.902 + i * 0.02, -0.05, 0, 0, 0, 16);
    B0.cyl('m47Porcelain', 0.075, 0.06, 0.05, 0.30, 1.03, -0.05, 0, 0, 0, 14);
    // 도마 + 토마토 2개
    B0.box('woodLight', 0.28, 0.035, 0.2, 0.015, 0.66, 0.888, 0.06);
    B0.sph('m47Tomato', 0.05, 0.60, 0.93, 0.075, 1, 0.85, 1);
    B0.sph('m47Tomato', 0.045, 0.72, 0.925, 0.045, 1, 0.85, 1);
    B0.sph('m47LeafA', 0.02, 0.60, 0.972, 0.075);
    // 메뉴판 스탠드(카운터 위)
    B0.box('m47WoodDeep', 0.11, 0.02, 0.05, 0.01, -0.08, 0.885, 0.25);
    B0.box('m47CreamS', 0.12, 0.1, 0.016, 0.008, -0.08, 0.94, 0.245, -0.3, 0, 0);
    B0.light(-0.42, 1.0, 0.2, 0xffb066, 0.6, 2.2);
  }

  /* ---- 7) 대형화분 LOB06 (1x1) — 테라코타 사다리꼴 + 테두리 링 + 3톤 11잎 + 작은 돌 3개 ---- */
  function buildBigPlant(B0) {
    shadowPlane(B0, 0.72, 0.72);
    // 사다리꼴 화분(위가 넓게) + 테두리 링 + 아래 굽
    B0.lathe('m47Terra', [[0.17, 0], [0.22, 0.015], [0.30, 0.40], [0.325, 0.47], [0.33, 0.52], [0.29, 0.52], [0.275, 0.46], [0.215, 0.06]], 18, 0, 0, 0);
    B0.tor('m47Terra', 0.33, 0.034, 0, 0.52, 0, Math.PI / 2, 0, 0);
    B0.cyl('m47Soil', 0.285, 0.285, 0.05, 0, 0.47, 0, 0, 0, 0, 18);
    // 흙 위 작은 돌 3개
    B0.sph('m47Stone', 0.045, 0.14, 0.50, 0.11, 1.2, 0.7, 1);
    B0.sph('m47Stone', 0.035, -0.15, 0.495, 0.10, 1.1, 0.65, 1);
    B0.sph('m47Stone', 0.03, 0.02, 0.495, -0.17, 1.1, 0.6, 1);
    // 줄기 + 가지
    B0.cyl('m47WoodDeep', 0.045, 0.062, 0.5, 0, 0.72, 0, 0, 0, 0, 10);
    B0.cyl('m47WoodDeep', 0.028, 0.036, 0.26, -0.14, 0.86, 0.02, 0, 0, 0.6, 8);
    B0.cyl('m47WoodDeep', 0.028, 0.036, 0.26, 0.14, 0.88, -0.02, 0, 0, -0.6, 8);
    B0.cyl('m47WoodDeep', 0.026, 0.032, 0.24, 0.0, 0.95, -0.12, 0.5, 0, 0, 8);
    // 잎 11장 — 3톤(#6FBF8F/#8FD8A8/#4E9E72), 크기·각도·높이 다르게
    var leafMats = ['m47LeafA', 'm47LeafB', 'm47LeafC'];
    var N = 11;
    for (var i = 0; i < N; i++) {
      var a = i * 0.571 + (i % 2) * 0.2;
      var rr = 0.16 + (i % 3) * 0.07 + (i % 4 === 0 ? 0.04 : 0);
      var yy = 0.80 + ((i * 3) % 5) * 0.085 + (i % 2) * 0.03;
      var sm = leafMats[i % 3];
      var ll = 0.15 + (i % 4) * 0.022;
      B0.sph(sm, ll, Math.cos(a) * rr, yy, Math.sin(a) * rr, 1.45, 0.40, 0.92, 0.15, -a, 0.36 * ((i % 3) - 1));
    }
    // 꼭대기 잎 2장(서 있는 잎)
    B0.sph('m47LeafB', 0.15, 0.0, 1.16, 0.0, 0.86, 1.25, 0.8, 0.2, 0.4, 0);
    B0.sph('m47LeafA', 0.12, 0.08, 1.10, -0.08, 0.8, 1.15, 0.7, -0.2, 0.8, 0);
  }

  /* ---- 8) 대기소파 LOB03 (2x1) — 세이지 + 부푼 방석 2 + 크림/피치 쿠션 2 + 접힌 담요 ---- */
  function buildSofa(B0) {
    shadowPlane(B0, 1.9, 0.66);
    var i;
    // 다리(우드 딥) + 베이스
    for (i = 0; i < 2; i++) for (var j = 0; j < 2; j++)
      B0.cyl('m47WoodDeep', 0.038, 0.03, 0.11, i ? 0.78 : -0.78, 0.055, j ? 0.22 : -0.22, 0, 0, 0, 8);
    B0.box('m47WoodDeep', 1.76, 0.12, 0.58, 0.05, 0, 0.16, 0);
    // 등받이 + 팔걸이 한 덩어리 곡선(캡슐)
    B0.box('m47Sage', 1.62, 0.50, 0.22, 0.105, 0, 0.52, -0.24, -0.10, 0, 0);
    B0.cap('m47Sage', 0.145, 0.42, -0.80, 0.42, 0.0, 0, 0, Math.PI / 2, 1, 1, 1);
    B0.cap('m47Sage', 0.145, 0.42, 0.80, 0.42, 0.0, 0, 0, Math.PI / 2, 1, 1, 1);
    B0.sph('m47Sage', 0.16, -0.80, 0.42, 0.18, 1.0, 1.15, 0.95);
    B0.sph('m47Sage', 0.16, 0.80, 0.42, 0.18, 1.0, 1.15, 0.95);
    // 부푼 방석 2개
    for (i = -1; i <= 1; i += 2) {
      B0.box('m47Sage', 0.72, 0.16, 0.54, 0.08, i * 0.37, 0.305, 0.02);
      B0.sph('m47Sage', 0.26, i * 0.37, 0.335, 0.02, 1.35, 0.42, 1.0);
    }
    B0.box('m47Sage', 0.03, 0.1, 0.5, 0.012, 0, 0.32, 0.03);
    // 쿠션 2개(크림 + 피치)
    B0.sph('m47CreamS', 0.135, -0.46, 0.505, -0.08, 1.2, 0.9, 0.62);
    B0.sph('m47Peach', 0.135, 0.42, 0.50, -0.10, 1.2, 0.85, 0.62);
    // 팔걸이 위 접힌 담요(머스타드 띠)
    B0.box('m47CreamS', 0.165, 0.065, 0.42, 0.03, -0.80, 0.585, 0.06);
    B0.box('m47Mustard', 0.17, 0.02, 0.07, 0.01, -0.80, 0.62, 0.16);
    B0.box('m47CreamS', 0.165, 0.065, 0.42, 0.03, 0.80, 0.565, 0.05);
  }

  /* ---------- export ---------- */
  window.__HA_M47_BAKE__ = { staff: m47Staff, guest: m47Guest, item: m47Item, version: 'M4.7' };
  try { console.log('[m47] 3D upgrade override ready'); } catch (e) {}
})();
