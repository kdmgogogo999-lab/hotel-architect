/* =========================================================================
 * M6.7.16 — 🎪 전 시설 「손님이 즐기는 모습」 연출 강화
 *   대상 6종: 🍽️ 레스토랑 · 🍸 바 · ♨️ 스파 · 🏋️ 헬스장 · 🪩 댄스홀 · 🌇 스카이라운지
 *   [기획 #20939 "식당은 식탁에 앉아서 음식을 즐기는거처럼 모든시설들 즐기는 모습이 표현됐으면 좋겠어"]
 *
 *   · 기존 M5.2 포즈(식탁 착석·스툴·욕조·운동·댄스)는 그대로 두고, 그 위에 "즐기는 티"가
 *     한눈에 보이도록 소품·모션·이펙트를 얹는다 (기존 연출 무손상).
 *   · 스카이라운지(SK01 전망창 · SK03 티테이블 · SK04 서비스 바)는 M5.2 포즈가 없어 손님이
 *     그냥 서 있던 자리 → 전용 포즈(창가 감상 · 티타임 · 라운지 한 잔)를 이 파트가 그려 준다.
 *   · 댄스홀 네온 플로어(DH02)는 요가 포즈로 그려지던 것을 댄스 포즈로 (m52FurnGeo 한 줄 수정).
 *   · 과밀 방지 기준 (뮤즈 #703):
 *       말풍선 시설당 동시 ≤2 (손님 1~2명=1 · 3명 이상=2) · 화면 전체 ≤4
 *       상시 연출(김·반짝임·음표 느린 루프) 시설당 ≤3 · 순간 연출 시설당 동시 1
 *       파티클 시설당 ≤12 · 화면 전체 ≤60
 *       말풍선 표시 1.8~2.4초 · 같은 시설 다음 말풍선까지 최소 1.2초 · 같은 문구 20초 쿨다운
 *       말풍선은 머리 위로만(얼굴·음식·간판 무가림) · 상단 칩·? 버튼·목표 알약 침범 금지(겹치면 아이콘으로 강등)
 *   · 안 보이는 층(비활성 층)은 계산·드로우 정지 · 이용 종료/층 전환/reload 시 잔여물 즉시 0
 *   · 새 저장 키 0 · 브라우저 저장소 미사용 · city_v2 무접촉
 * ========================================================================= */
(function () {
  'use strict';
  if (typeof window === 'undefined' || typeof document === 'undefined') return;

  var B = 'M6.7.16';
  var M = window.__HA_M6716__ = window.__HA_M6716__ || {};
  M.build = B;

  /* 과밀 방지 상한·타이밍 (뮤즈 #703) */
  var CAP = {
    BUB_FAC: 2, BUB_SCREEN: 4,
    PERSIST_FAC: 3, TRANSIENT_FAC: 1,
    PART_FAC: 12, PART_SCREEN: 60,
    BUB_DUR_MIN: 1.8, BUB_DUR_MAX: 2.4, BUB_GAP: 1.2, TEXT_CD: 20
  };
  M.caps = CAP;

  var CATS = ['rest', 'bar', 'spa', 'gym', 'dance', 'sky'];
  var ST = M.stats = M.stats || {};
  (function () {
    ST.frames = 0; ST.itemCalls = 0; ST.errors = 0; ST.vdraw = 0;
    ST.draws = { rest: 0, bar: 0, spa: 0, gym: 0, dance: 0, sky: 0, virtual: 0 };
    ST.bubblesShown = { rest: 0, bar: 0, spa: 0, gym: 0, dance: 0, sky: 0 };
    ST.bubbleNow = 0; ST.bubbleMaxScreen = 0; ST.bubbleMaxFac = 0; ST.bubbleIcons = 0; ST.bubbleSkips = 0;
    ST.partNow = 0; ST.partMaxScreen = 0; ST.partMaxFac = 0;
    ST.active = { rest: 0, bar: 0, spa: 0, gym: 0, dance: 0, sky: 0 };
    ST.emitters = { rest: 0, bar: 0, spa: 0, gym: 0, dance: 0, sky: 0 };
    ST.lastBubbles = []; ST.cleanups = 0; ST.cleanedBubbles = 0; ST.sessions = 0; ST.sessionDrops = 0;
    ST.decor = { danceFloor: 0 };
  })();

  function nowS() { try { return (typeof performance !== 'undefined' && performance.now) ? performance.now() / 1000 : Date.now() / 1000; } catch (e) { return Date.now() / 1000; } }
  function gObj() { try { return (typeof G !== 'undefined' && G) ? G : null; } catch (e) { return null; } }
  function hash(n) { var x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
  function numId(g) {
    try {
      if (g && typeof g.id === 'number') return g.id;
      var s = String((g && g.id) || ''), h = 0;
      for (var i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) % 100000;
      return h + (Number(g && g.kindId) || 0);
    } catch (e) { return 1; }
  }
  function defDims(def) {
    var w = 0, h = 0;
    if (def && def.footprint) for (var i = 0; i < def.footprint.length; i++) { var c = def.footprint[i]; if (c[0] + 1 > w) w = c[0] + 1; if (c[1] + 1 > h) h = c[1] + 1; }
    return { w: w || 1, h: h || 1 };
  }
  function l2w(inst, lx, lz) {
    var def = ITEM_BY_ID[inst.itemId]; var d = defDims(def); var w0 = d.w, h0 = d.h;
    var r = (((inst && inst.rot) || 0) % 4 + 4) % 4;
    if (r === 0) return { x: inst.x + lx, z: inst.y + lz };
    if (r === 1) return { x: inst.x + (h0 - lz), z: inst.y + lx };
    if (r === 2) return { x: inst.x + (w0 - lx), z: inst.y + (h0 - lz) };
    return { x: inst.x + lz, z: inst.y + (w0 - lx) };
  }
  function dirOf(vx, vz) { var a = Math.atan2(vx, vz), d = Math.round(a / (Math.PI / 4)); return ((d % 8) + 8) % 8; }
  function instOf(uid) { try { return (typeof instByUid === 'function') ? instByUid(uid) : null; } catch (e) { return null; } }
  function zoneTypeOfInst(inst) {
    try { var z = zoneAt(inst.x, inst.y); return z ? z.type : ''; } catch (e) { return ''; }
  }
  function onActiveFloor(g) {
    try { if (window.__HA_M61__ && typeof window.__HA_M61__.isOnActive === 'function') return !!window.__HA_M61__.isOnActive(g); } catch (e) {}
    return true;
  }

  /* ======================================================================
   * 1) 라이프 목록 — 이번 프레임에 시설을 "즐기는" 손님 전부
   *    · m52 프레임(식탁·바·스파·헬스·댄스·소파 포즈) + m6716 가상 포즈(스카이라운지)
   * ====================================================================== */
  var LIFE = { t: -1, list: [], byInst: {}, byCat: { rest: [], bar: [], spa: [], gym: [], dance: [], sky: [] }, groups: {}, groupKeys: [] };

  function m52Frame(t) {
    try {
      var A = window.__HA_M52__;
      if (A && typeof A._frame === 'function') return A._frame(t);
    } catch (e) { ST.errors++; }
    return null;
  }

  function catOfPose(sp) {
    if (!sp || !sp.g) return '';
    var k = sp.kind, cat = '';
    if (k === 'table') cat = 'rest';
    else if (k === 'bar') cat = 'bar';
    else if (k === 'spa' || k === 'pool') cat = 'spa';
    else if (k === 'gym') cat = 'gym';
    else if (k === 'dance') cat = 'dance';
    else if (k === 'sofa') { if (sp.inst && zoneTypeOfInst(sp.inst) === 'skylounge') cat = 'sky'; }
    return cat;
  }

  /* 스카이라운지 전용 포즈 (M5.2 에 없는 SK01 전망창 · SK03 티테이블 · SK04 서비스 바) */
  function skySpec(g, inst, base, t) {
    var def = ITEM_BY_ID[inst.itemId]; if (!def) return null;
    var d = defDims(def), cx = d.w / 2, cz = d.h / 2;
    var ri = (inst.reserved && inst.reserved.indexOf(g.id) >= 0) ? inst.reserved.indexOf(g.id) : 0;
    var gh = hash(numId(g));
    if (base === 'LOB08') {
      /* 노을 전망창: 창 바로 앞에 서서 감상 (살짝 3/4 각도) */
      var side = (ri % 2 === 0) ? -0.34 : 0.34;
      var sp0 = l2w(inst, cx + side, d.h + 0.10);
      var cw0 = l2w(inst, cx, cz);
      var vx0 = cw0.x - sp0.x, vz0 = cw0.z - sp0.z;
      return { virtual: true, cat: 'sky', variant: 'window', posture: 'stand', g: g, gid: g.id, inst: inst, base: base,
        wx: sp0.x, wz: sp0.z, wy: 0.02, dir: dirOf(vx0, vz0), ph: gh * 6.28, phaseT: 1, anchor: { x: sp0.x, z: sp0.z, wy: 0.92 }, seat: ri };
    }
    if (base === 'RES01') {
      /* 별빛 티테이블: 식탁 앞에 앉아 차 한 잔 */
      var seats = [{ lx: cx, lz: cz + 0.42 }, { lx: cx, lz: cz - 0.42 }];
      var seat = seats[ri % 2];
      var sw = l2w(inst, seat.lx, seat.lz), cw = l2w(inst, cx, cz);
      var vx = cw.x - sw.x, vz = cw.z - sw.z; var vl = Math.hypot(vx, vz) || 1;
      return { virtual: true, cat: 'sky', variant: 'tea', posture: 'seat', g: g, gid: g.id, inst: inst, base: base,
        wx: sw.x, wz: sw.z, wy: 0.43, dir: dirOf(vx / vl, vz / vl), fx: vx / vl, fz: vz / vl, ph: gh * 6.28, phaseT: 1,
        cxw: cw.x, czw: cw.z, anchor: { x: sw.x, z: sw.z, wy: 0.98 }, seat: ri };
    }
    if (base === 'BAR01') {
      /* 구름 서비스 바: 카운터 앞에 기대어 한 잔 */
      var side2 = (ri % 2 === 0) ? -0.36 : 0.36;
      var sp1 = l2w(inst, cx + side2, d.h + 0.12);
      var cw1 = l2w(inst, cx, cz);
      var vx1 = cw1.x - sp1.x, vz1 = cw1.z - sp1.z; var vl1 = Math.hypot(vx1, vz1) || 1;
      return { virtual: true, cat: 'sky', variant: 'loungebar', posture: 'stand', g: g, gid: g.id, inst: inst, base: base,
        wx: sp1.x, wz: sp1.z, wy: 0.02, dir: dirOf(vx1 / vl1, vz1 / vl1), fx: vx1 / vl1, fz: vz1 / vl1, ph: gh * 6.28, phaseT: 1,
        anchor: { x: sp1.x, z: sp1.z, wy: 0.92 }, seat: ri };
    }
    return null;
  }

  /* M6.7.16 [GPT #704] — 이용 세션 토큰: 손님 id + 시설/자리 + 상태 + 주문 id. 세션이 바뀌면 이전 세션의 말풍선·순간연출은 즉시 무효 */
  function sessOf(g, inst) {
    try {
      return String(g.id) + '|' + (inst ? inst.uid : '') + '|' + String(g.state || '') + '|' + (g.m51 ? String(g.m51.orderId || g.m51.phase || '') : '');
    } catch (e) { return String(g && g.id); }
  }

  function getLife(t) {
    if (LIFE.t === t) return LIFE;
    var list = [], byInst = {}, byCat = { rest: [], bar: [], spa: [], gym: [], dance: [], sky: [] }, groups = {};
    var G0 = gObj();
    if (G0 && G0.guests) {
      var fr = m52Frame(t);
      if (fr && fr.list) {
        for (var i = 0; i < fr.list.length; i++) {
          var sp = fr.list[i]; if (!sp || !sp.g) continue;
          var cat = catOfPose(sp); if (!cat) continue;
          var g = sp.g;
          var zid = g.serviceZoneId || (sp.inst ? (zoneTypeOfInst(sp.inst) + ':' + sp.inst.zoneId || '') : '') || '';
          /* 같은 구역 묶음 키: 시설 종류 + 서비스 구역 id(없으면 인스턴스 위치) */
          var zkey = g.serviceZoneId || (sp.inst ? (Math.round(sp.inst.x / 8) + ',' + Math.round(sp.inst.y / 8)) : '0');
          var it = { virtual: false, cat: cat, kind: sp.kind, variant: sp.variant, g: g, gid: g.id, inst: sp.inst, zoneId: g.serviceZoneId || null,
            wx: sp.wx, wz: sp.wz, wy: sp.wy, dir: sp.dir | 0, fx: sp.fx || 0, fz: sp.fz || 0, anchor: sp.anchor, phaseT: sp.phaseT || 0,
            seat: sp.seat || 0, cxw: sp.cxw, czw: sp.czw, tub: !!sp.tub, rx: sp.rx || 0.36, stand: !!sp.stand, ph: hash(numId(g) * 3 + 1) * 6.28 };
          it.sess = sessOf(g, sp.inst);
          list.push(it); byCat[cat].push(it);
          var arr = byInst[sp.inst.uid]; if (!arr) { arr = []; byInst[sp.inst.uid] = arr; } arr.push(it);
          var gk = cat + '|' + zkey; (groups[gk] = groups[gk] || []).push(it);
        }
      }
      /* 스카이라운지 가상 포즈 */
      for (var j = 0; j < G0.guests.length; j++) {
        var g2 = G0.guests[j]; if (!g2) continue;
        if (g2.state !== 'using' && g2.state !== 'waitServe') continue;
        if (!g2.serviceUid) continue;
        var inst = instOf(g2.serviceUid); if (!inst) continue;
        var def = ITEM_BY_ID[inst.itemId]; if (!def || def.m64fac !== 'skylounge') continue;
        if (!onActiveFloor(g2)) continue;
        var base = def.baseItemId || inst.itemId;
        if (base === 'LOB03') continue;                 /* 구름 소파는 M5.2 소파 포즈가 그린다 */
        var vs = skySpec(g2, inst, base, t); if (!vs) continue;
        vs.sess = sessOf(g2, inst);
        list.push(vs); byCat.sky.push(vs);
        var arr2 = byInst[inst.uid]; if (!arr2) { arr2 = []; byInst[inst.uid] = arr2; } arr2.push(vs);
        var zkey2 = g2.serviceZoneId || (Math.round(inst.x / 8) + ',' + Math.round(inst.y / 8));
        var gk2 = 'sky|' + zkey2; (groups[gk2] = groups[gk2] || []).push(vs);
      }
    }
    var gkeys = Object.keys(groups).sort();
    for (var kk = 0; kk < gkeys.length; kk++) groups[gkeys[kk]].sort(function (a, b) { return String(a.gid) < String(b.gid) ? -1 : 1; });
    LIFE = { t: t, list: list, byInst: byInst, byCat: byCat, groups: groups, groupKeys: gkeys };
    for (var c = 0; c < CATS.length; c++) ST.active[CATS[c]] = byCat[CATS[c]].length;
    return LIFE;
  }

  /* ======================================================================
   * 2) 가상 포즈 손님 그리기 (m51 item 훅에서 호출 → 가구와 같은 깊이 순서)
   * ====================================================================== */
  function guestFrame(g, dir) {
    try {
      var V = window.__HA_VIEW3D__; if (!V || !V.frame) return null;
      var key = V.charKey ? V.charKey('guest:' + g.kindId, dir) : ('guest:' + g.kindId + ':' + dir);
      var fr = V.frame(key);
      return (fr && fr.im && fr.f) ? fr : null;
    } catch (e) { return null; }
  }
  function drawVirtualGuest(a, v) {
    var ctx = a.ctx, ppu = a.cam.ppu, sc = ppu / 96;
    var fr = guestFrame(v.g, v.dir | 0); if (!fr) return false;
    var im = fr.im, f = fr.f;
    var ek = clamp(v.phaseT / 0.34, 0, 1); ek = 1 - Math.pow(1 - ek, 2);
    var t = a.t || nowS();
    ctx.save();
    if (v.posture === 'seat') {
      var s = 0.84 * (0.82 + 0.18 * ek), sc2 = sc * s, seatSrc = 76;
      var bob = Math.sin(t * 1.6 + v.ph) * 0.010;
      var p = a.project(v.wx, v.wy + bob, v.wz);
      var dx = p.x - f[5] * sc2, dy = p.y - seatSrc * sc2;
      ctx.fillStyle = 'rgba(255,244,214,0.92)'; ctx.globalAlpha = 0.9;
      ctx.beginPath(); ctx.ellipse(p.x, p.y + ppu * 0.03, ppu * 0.24, ppu * 0.09, 0, 0, 6.2832); ctx.fill();
      ctx.globalAlpha = 1;
      ctx.drawImage(im, f[1], f[2], f[3], seatSrc, dx, dy, f[3] * sc2, seatSrc * sc2);
      v._sx = p.x; v._sy = p.y;
    } else {
      var s2 = 0.95 * (0.84 + 0.16 * ek), sc2b = sc * s2;
      var p2 = a.project(v.wx, v.wy, v.wz);
      var bob2 = 0;
      if (v.variant === 'loungebar') bob2 = Math.sin(t * 2.1 + v.ph) * 0.012;
      ctx.fillStyle = 'rgba(60,40,20,0.20)';
      ctx.beginPath(); ctx.ellipse(p2.x, p2.y, ppu * 0.25, ppu * 0.105, 0, 0, 6.2832); ctx.fill();
      ctx.drawImage(im, f[1], f[2], f[3], f[4], p2.x - f[5] * sc2b, p2.y - f[6] * sc2b - bob2 * ppu, f[3] * sc2b, f[4] * sc2b);
      v._sx = p2.x; v._sy = p2.y;
    }
    ctx.restore();
    return true;
  }

  /* ======================================================================
   * 3) 그리기 헬퍼 (경량 Canvas 2D)
   * ====================================================================== */
  var FC = null;   /* 이번 프레임 파티클/방출 카운터 */
  function resetFC() { FC = { part: { rest: 0, bar: 0, spa: 0, gym: 0, dance: 0, sky: 0 }, partTotal: 0, emit: { rest: 0, bar: 0, spa: 0, gym: 0, dance: 0, sky: 0 } }; }
  function takePart(cat) {
    if (!FC) return false;
    if (FC.part[cat] >= CAP.PART_FAC || FC.partTotal >= CAP.PART_SCREEN) return false;
    FC.part[cat]++; FC.partTotal++;
    return true;
  }
  function takeEmit(cat) {
    if (!FC) return false;
    if (FC.emit[cat] >= CAP.PERSIST_FAC) return false;
    FC.emit[cat]++;
    return true;
  }
  function puff(ctx, x, y, r, alpha, col) {
    if (alpha <= 0.01 || r <= 0.3) return;
    ctx.globalAlpha = alpha; ctx.fillStyle = col || '#ffffff';
    ctx.beginPath(); ctx.arc(x, y, r, 0, 6.2832); ctx.fill();
  }
  function star4(ctx, x, y, r, alpha, col) {
    if (alpha <= 0.01 || r <= 0.3) return;
    ctx.globalAlpha = alpha; ctx.fillStyle = col || '#fff2ae';
    ctx.beginPath();
    ctx.moveTo(x, y - r);
    ctx.quadraticCurveTo(x + r * 0.22, y - r * 0.22, x + r, y);
    ctx.quadraticCurveTo(x + r * 0.22, y + r * 0.22, x, y + r);
    ctx.quadraticCurveTo(x - r * 0.22, y + r * 0.22, x - r, y);
    ctx.quadraticCurveTo(x - r * 0.22, y - r * 0.22, x, y - r);
    ctx.closePath(); ctx.fill();
  }
  function ringStroke(ctx, x, y, rx, ry, lw, alpha, col) {
    if (alpha <= 0.01) return;
    ctx.globalAlpha = alpha; ctx.strokeStyle = col || '#ffffff'; ctx.lineWidth = lw;
    ctx.beginPath(); ctx.ellipse(x, y, rx, ry, 0, 0, 6.2832); ctx.stroke();
  }
  function emojiAt(ctx, txt, x, y, size, alpha, rot) {
    if (alpha <= 0.01) return;
    ctx.globalAlpha = alpha;
    ctx.font = Math.round(size) + 'px sans-serif';
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    if (rot) { ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.fillText(txt, 0, 0); ctx.restore(); }
    else ctx.fillText(txt, x, y);
  }
  function drawBlush(ctx, x, y, ppu, alpha, col) {
    if (alpha <= 0.02) return;
    ctx.save(); ctx.globalAlpha = alpha; ctx.fillStyle = col || '#ff8fa3';
    ctx.beginPath(); ctx.ellipse(x - 0.072 * ppu, y, 0.042 * ppu, 0.027 * ppu, 0, 0, 6.2832); ctx.fill();
    ctx.beginPath(); ctx.ellipse(x + 0.072 * ppu, y, 0.042 * ppu, 0.027 * ppu, 0, 0, 6.2832); ctx.fill();
    ctx.restore();
  }
  /* 작은 칵테일 잔 (마티니 글라스 + 액체 + 장식) */
  function drawCocktail(ctx, x, y, s, tilt, col, t, ph) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(tilt || 0);
    var gg = s * 0.085;
    ctx.fillStyle = 'rgba(255,255,255,0.9)'; ctx.strokeStyle = '#8a5a6a'; ctx.lineWidth = Math.max(1, s * 0.018);
    ctx.beginPath(); ctx.moveTo(-gg, -gg * 0.9); ctx.lineTo(gg, -gg * 0.9); ctx.lineTo(0, gg * 0.35); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.fillStyle = col || '#ff9db5';
    ctx.beginPath(); ctx.moveTo(-gg * 0.72, -gg * 0.42); ctx.lineTo(gg * 0.72, -gg * 0.42); ctx.lineTo(0, gg * 0.28); ctx.closePath(); ctx.fill();
    /* 올리브/체리 장식 */
    ctx.fillStyle = '#e8573a'; ctx.beginPath(); ctx.arc(-gg * 0.15, -gg * 0.52, Math.max(1, s * 0.018), 0, 6.2832); ctx.fill();
    ctx.strokeStyle = '#8a5a6a'; ctx.lineWidth = Math.max(1, s * 0.016);
    ctx.beginPath(); ctx.moveTo(0, gg * 0.35); ctx.lineTo(0, gg * 1.0); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(-gg * 0.5, gg * 1.0); ctx.lineTo(gg * 0.5, gg * 1.0); ctx.stroke();
    ctx.restore();
  }
  /* 작은 따뜻한 찻잔 */
  function drawTeacup(ctx, x, y, s, t, ph) {
    var w = s * 0.16, h = s * 0.13;
    ctx.save();
    ctx.fillStyle = '#fff8ee'; ctx.strokeStyle = '#b98860'; ctx.lineWidth = Math.max(1, s * 0.017);
    if (ctx.roundRect) { ctx.beginPath(); ctx.roundRect(x - w / 2, y - h, w, h, w * 0.24); ctx.fill(); ctx.stroke(); }
    else { ctx.fillRect(x - w / 2, y - h, w, h); ctx.strokeRect(x - w / 2, y - h, w, h); }
    ctx.fillStyle = '#e7b877'; ctx.beginPath(); ctx.ellipse(x, y - h + 1, w * 0.40, h * 0.20, 0, 0, 6.2832); ctx.fill();
    ctx.strokeStyle = '#b98860';
    ctx.beginPath(); ctx.arc(x + w / 2 + w * 0.14, y - h * 0.52, w * 0.26, -1.15, 1.15); ctx.stroke();
    /* 길게 우러나는 차 향기 김 2줄 */
    ctx.strokeStyle = 'rgba(255,255,255,0.85)'; ctx.lineWidth = Math.max(1.1, s * 0.026); ctx.lineCap = 'round';
    for (var k = 0; k < 2; k++) {
      var p = ((t * 0.5 + k * 0.5 + ph * 0.13) % 1 + 1) % 1;
      ctx.globalAlpha = Math.sin(p * Math.PI) * 0.55;
      var sx = x + (k - 0.5) * w * 0.32 + Math.sin(t * 2.2 + k * 2 + ph) * w * 0.16;
      var sy = y - h - s * 0.02 - p * s * 0.22;
      ctx.beginPath(); ctx.moveTo(sx, sy); ctx.quadraticCurveTo(sx + w * 0.22 * Math.sin(t * 3 + k), sy - s * 0.05, sx, sy - s * 0.09); ctx.stroke();
    }
    ctx.restore();
  }

  /* ======================================================================
   * 4) 시설별 이펙트 (overlay 훅 · m52 오버레이 뒤에 그린다)
   * ====================================================================== */
  function eatingOf(it) { var g = it.g, o = g.m51 || {}; return (o.phase === 'eat') || (g.state === 'using' && it.kind === 'table'); }

  function fxRest(a, life, t) {
    var ctx = a.ctx, ppu = a.cam.ppu, list = life.byCat.rest;
    for (var i = 0; i < list.length; i++) {
      var it = list[i]; if (!eatingOf(it)) continue;
      var gh = it.ph;
      /* ① 접시 위 모락모락 김 (상시 · 시설당 3명까지) */
      if (takeEmit('rest')) {
        var bp = a.project(it.cxw, 0.60, it.czw);
        for (var k = 0; k < 3; k++) {
          if (!takePart('rest')) break;
          var ph = ((t * 0.42 + k / 3 + gh * 0.8) % 1 + 1) % 1;
          puff(ctx, bp.x + Math.sin(t * 1.7 + k * 2.1 + gh * 5) * 0.05 * ppu + (k - 1) * 0.042 * ppu,
            bp.y - 0.03 * ppu - ph * 0.32 * ppu, (0.045 + 0.06 * ph) * ppu, Math.sin(ph * Math.PI) * 0.42);
        }
      }
      /* ② 볼 발그레 (먹는 내내) */
      var hp = a.project(it.anchor.x, it.anchor.wy, it.anchor.z);
      drawBlush(ctx, hp.x, hp.y + 0.150 * ppu, ppu, 0.34 + 0.12 * Math.sin(t * 4.4 + gh * 9));
      ST.draws.rest++;
    }
    /* ③ 순간 연출: 한입 💛 (시설당 동시 1개) */
    var e = transientAt('rest', list, t);
    if (e) {
      var it2 = e.it; if (eatingOf(it2)) {
        var hp2 = a.project(it2.anchor.x, it2.anchor.wy, it2.anchor.z);
        var s = Math.sin(e.k * Math.PI);
        emojiAt(ctx, '💛', hp2.x + 0.17 * ppu, hp2.y + 0.02 * ppu - e.k * 0.10 * ppu, 0.17 * ppu, s * 0.95);
        ST.draws.rest++;
      }
    }
  }

  function fxBar(a, life, t) {
    var ctx = a.ctx, ppu = a.cam.ppu, list = life.byCat.bar;
    for (var i = 0; i < list.length; i++) {
      var it = list[i], gh = it.ph;
      /* ① 반짝이는 칵테일 잔 (m52 잔 위치와 동일한 계산식) */
      var lift = Math.abs(Math.sin(t * 2.1 + gh));
      var gp = a.project(it.wx + it.fx * 0.16, it.wy + 0.30 + lift * 0.12, it.wz + it.fz * 0.16);
      if (takeEmit('bar')) {
        for (var k = 0; k < 2; k++) {
          if (!takePart('bar')) break;
          var tw = 0.5 + 0.5 * Math.sin(t * (3.1 + k * 1.3) + k * 2.2 + gh * 7);
          star4(ctx, gp.x + (k ? 0.085 : -0.10) * ppu * 1, gp.y - (k ? 0.035 : 0.105) * ppu, (0.030 + 0.022 * tw) * ppu, (0.35 + 0.6 * tw));
        }
      }
      /* ② 볼 발그레 */
      var hp = a.project(it.anchor.x, it.anchor.wy, it.anchor.z);
      drawBlush(ctx, hp.x, hp.y + 0.150 * ppu, ppu, 0.26 + 0.08 * Math.sin(t * 2.1 + gh * 9), '#ff9db5');
      ST.draws.bar++;
    }
    /* ③ 순간 연출: 잔 부딪힘 ✦✦ (시설당 동시 1개) */
    var e = transientAt('bar', list, t);
    if (e) {
      var it2 = e.it; var gh2 = it2.ph;
      var lift2 = Math.abs(Math.sin(t * 2.1 + gh2));
      var gp2 = a.project(it2.wx + it2.fx * 0.16, it2.wy + 0.30 + lift2 * 0.12, it2.wz + it2.fz * 0.16);
      var k2 = e.k, s = Math.sin(k2 * Math.PI);
      var rr = (0.05 + 0.10 * k2) * ppu;
      star4(ctx, gp2.x - rr * 0.9, gp2.y - rr * 0.8, rr * 0.55, s, '#ffe9a8');
      star4(ctx, gp2.x + rr * 0.9, gp2.y - rr * 0.5, rr * 0.45, s, '#ffe9a8');
      star4(ctx, gp2.x, gp2.y - rr * 1.25, rr * 0.38, s, '#ffffff');
      ST.draws.bar++;
    }
  }

  function fxSpa(a, life, t) {
    var ctx = a.ctx, ppu = a.cam.ppu, list = life.byCat.spa;
    for (var i = 0; i < list.length; i++) {
      var it = list[i], gh = it.ph;
      var isPool = (it.kind === 'pool');
      if (it.variant === 'massage') {
        var hm = a.project(it.anchor.x, it.anchor.wy + 0.12, it.anchor.z);
        drawBlush(ctx, hm.x, hm.y + 0.05 * ppu, ppu, 0.30, '#ff9db5');
        ST.draws.spa++;
        continue;
      }
      /* ① 따뜻한 김 올라옴 (상시 · 시설당 3명까지) */
      if (takeEmit('spa')) {
        var wp = a.project(it.wx, it.wy + 0.02, it.wz);
        for (var k = 0; k < 3; k++) {
          if (!takePart('spa')) break;
          var ph = ((t * 0.34 + k / 3 + gh * 0.7) % 1 + 1) % 1;
          var px = wp.x + Math.sin(t * 1.4 + k * 2.3 + gh * 5) * 0.09 * ppu + (k - 1) * 0.10 * ppu;
          puff(ctx, px, wp.y - 0.05 * ppu - ph * 0.44 * ppu, (0.055 + 0.085 * ph) * ppu, Math.sin(ph * Math.PI) * 0.36);
        }
        /* 물결 물방울 반짝 */
        if (takePart('spa')) {
          var sp = ((t * 0.6 + gh) % 1 + 1) % 1;
          star4(ctx, wp.x + Math.sin(t * 1.3 + gh * 4) * it.rx * 0.55 * ppu, wp.y - 0.02 * ppu - sp * 0.10 * ppu, 0.035 * ppu, Math.sin(sp * Math.PI) * 0.75, '#ffffff');
        }
      }
      /* ② 볼 발그레 + ♨️ / ~ 릴랙스 표시 */
      var hp = a.project(it.anchor.x, it.anchor.wy, it.anchor.z);
      drawBlush(ctx, hp.x, hp.y + 0.150 * ppu, ppu, 0.40 + 0.14 * Math.sin(t * 1.5 + gh * 9));
      if (takePart('spa')) {
        var ph2 = ((t * 0.30 + gh * 0.37) % 1 + 1) % 1;
        emojiAt(ctx, '♨️', hp.x + 0.22 * ppu, hp.y - 0.02 * ppu - ph2 * 0.30 * ppu, 0.15 * ppu, Math.sin(ph2 * Math.PI) * 0.85);
      }
      if (takePart('spa')) {
        /* ~ 물결 릴랙스 마크 (좌우로 살랑) */
        var ph3 = ((t * 0.26 + gh * 0.61 + 0.3) % 1 + 1) % 1;
        var rx3 = hp.x - 0.26 * ppu, ry3 = hp.y + 0.04 * ppu - ph3 * 0.24 * ppu;
        var al3 = Math.sin(ph3 * Math.PI) * 0.8;
        ctx.save(); ctx.globalAlpha = al3; ctx.strokeStyle = '#ffffff'; ctx.lineWidth = Math.max(1.4, ppu * 0.03); ctx.lineCap = 'round';
        ctx.beginPath(); ctx.moveTo(rx3 - 0.06 * ppu, ry3); ctx.quadraticCurveTo(rx3 - 0.02 * ppu, ry3 - 0.05 * ppu, rx3, ry3); ctx.quadraticCurveTo(rx3 + 0.02 * ppu, ry3 + 0.05 * ppu, rx3 + 0.06 * ppu, ry3); ctx.stroke();
        ctx.restore();
      }
      ST.draws.spa++;
    }
    /* ③ 순간 연출: ♡ 둥실 (시설당 동시 1개) */
    var e = transientAt('spa', list, t);
    if (e) {
      var it2 = e.it; var hp4 = a.project(it2.anchor.x, it2.anchor.wy, it2.anchor.z);
      var s = Math.sin(e.k * Math.PI);
      emojiAt(ctx, '♡', hp4.x - 0.05 * ppu + Math.sin(e.k * 5) * 0.06 * ppu, hp4.y + 0.02 * ppu - e.k * 0.26 * ppu, 0.17 * ppu, s * 0.95, 0);
      ST.draws.spa++;
    }
  }

  function fxGym(a, life, t) {
    var ctx = a.ctx, ppu = a.cam.ppu, list = life.byCat.gym;
    for (var i = 0; i < list.length; i++) {
      var it = list[i], gh = it.ph, v = it.variant;
      var beat = Math.abs(Math.sin(t * (v === 'run' ? 9 : v === 'cycle' ? 7.5 : v === 'lift' ? 3.0 : 1.2) + gh));
      /* ① 바닥 리듬 링 (상시 · 시설당 3명까지) */
      if (takeEmit('gym') && takePart('gym')) {
        var fp = a.project(it.wx, 0.035, it.wz);   /* 바닥 리듬 링은 항상 지면에 */
        var col = v === 'yoga' ? '#9be3b0' : (v === 'run' ? '#8fd6ff' : v === 'cycle' ? '#ffd27a' : '#ff9d7a');
        ringStroke(ctx, fp.x, fp.y, (0.24 + 0.06 * beat) * ppu, (0.11 + 0.03 * beat) * ppu, Math.max(1.4, ppu * 0.028), 0.28 + 0.34 * beat, col);
      }
      /* ② 땀방울 톡 + 볼 발그레 */
      var hp = a.project(it.anchor.x, it.anchor.wy, it.anchor.z);
      if (v !== 'yoga') drawBlush(ctx, hp.x, hp.y + 0.150 * ppu, ppu, 0.34 + 0.14 * beat, '#ff8d8d');
      if (takePart('gym')) {
        var ph = ((t * 1.1 + gh * 0.7) % 1 + 1) % 1;
        var dx = hp.x + (0.16 + ph * 0.10) * ppu, dy = hp.y + 0.05 * ppu - ph * 0.16 * ppu + ph * ph * 0.10 * ppu;
        ctx.save(); ctx.globalAlpha = (1 - ph) * 0.9; ctx.fillStyle = '#bfe9ff';
        ctx.beginPath(); ctx.arc(dx, dy, Math.max(1.3, ppu * 0.026), 0, 6.2832); ctx.fill();
        ctx.globalAlpha = (1 - ph) * 0.9; ctx.fillStyle = '#ffffff';
        ctx.beginPath(); ctx.arc(dx - ppu * 0.008, dy - ppu * 0.008, Math.max(0.6, ppu * 0.010), 0, 6.2832); ctx.fill();
        ctx.restore();
      }
      ST.draws.gym++;
    }
    /* ③ 순간 연출: 힘! 링 펄스 (시설당 동시 1개) */
    var e = transientAt('gym', list, t);
    if (e) {
      var it2 = e.it; var fp2 = a.project(it2.wx, it2.wy + 0.03, it2.wz);
      var rr = (0.22 + 0.26 * e.k) * ppu;
      ringStroke(ctx, fp2.x, fp2.y, rr, rr * 0.48, Math.max(1.6, ppu * 0.034), (1 - e.k) * 0.7, it2.variant === 'yoga' ? '#b6f0c8' : '#ffe08a');
      emojiAt(ctx, it2.variant === 'yoga' ? '🧘' : '💪', fp2.x + 0.16 * ppu, fp2.y - (0.60 + e.k * 0.16) * ppu, 0.16 * ppu, Math.sin(e.k * Math.PI) * 0.95);
      ST.draws.gym++;
    }
  }

  function fxDance(a, life, t) {
    var ctx = a.ctx, ppu = a.cam.ppu, list = life.byCat.dance;
    var DCOL = ['#ff5ea8', '#4fd8ff', '#ffd34d', '#a970ff', '#67e08a'];
    for (var i = 0; i < list.length; i++) {
      var it = list[i], gh = it.ph;
      var beat = Math.abs(Math.sin(t * 8 + gh));
      /* ① 컬러 라이트 바닥 스포트 링 2겹 (상시 · 시설당 3명까지) */
      if (takeEmit('dance')) {
        var fp = a.project(it.wx, it.wy + 0.02, it.wz);
        var c1 = DCOL[(Math.floor(t * 1.6 + i) % DCOL.length + DCOL.length) % DCOL.length];
        var c2 = DCOL[(Math.floor(t * 1.6 + i + 2) % DCOL.length + DCOL.length) % DCOL.length];
        if (takePart('dance')) ringStroke(ctx, fp.x, fp.y, (0.30 + 0.05 * beat) * ppu, (0.15 + 0.025 * beat) * ppu, Math.max(1.6, ppu * 0.032), 0.42 + 0.30 * beat, c1);
        if (takePart('dance')) ringStroke(ctx, fp.x, fp.y, (0.20 - 0.03 * beat) * ppu, (0.10 - 0.015 * beat) * ppu, Math.max(1.3, ppu * 0.026), 0.30 + 0.26 * (1 - beat), c2);
      }
      /* ② 박자에 맞춘 음표 ♪♫ 상승 (손님마다 위상 분리) */
      if (takePart('dance')) {
        var ph = ((t * 0.85 + gh * 0.37) % 1 + 1) % 1;
        var hp = a.project(it.anchor.x, it.anchor.wy, it.anchor.z);
        var note = (Math.floor(t * 1.25 + gh * 3) % 2 === 0) ? '♪' : '♫';
        emojiAt(ctx, note, hp.x + (gh > 0.5 ? 0.20 : -0.20) * ppu + Math.sin(ph * 6.28) * 0.05 * ppu, hp.y - 0.02 * ppu - ph * 0.34 * ppu, 0.17 * ppu, Math.sin(ph * Math.PI) * 0.9);
      }
      ST.draws.dance++;
    }
    /* ③ 순간 연출: 반짝 ✦ (시설당 동시 1개) */
    var e = transientAt('dance', list, t);
    if (e) {
      var it2 = e.it; var hp2 = a.project(it2.anchor.x, it2.anchor.wy, it2.anchor.z);
      var rr2 = (0.06 + 0.16 * e.k) * ppu, s = Math.sin(e.k * Math.PI);
      star4(ctx, hp2.x - rr2, hp2.y - 0.10 * ppu - rr2 * 0.3, rr2 * 0.42, s, '#ffe9a8');
      star4(ctx, hp2.x + rr2, hp2.y - 0.14 * ppu - rr2 * 0.2, rr2 * 0.36, s, '#ffffff');
      star4(ctx, hp2.x, hp2.y - 0.22 * ppu - rr2 * 0.4, rr2 * 0.30, s, '#ffe9a8');
      ST.draws.dance++;
    }
  }

  function fxSky(a, life, t) {
    var ctx = a.ctx, ppu = a.cam.ppu, list = life.byCat.sky;
    for (var i = 0; i < list.length; i++) {
      var it = list[i], gh = it.ph, v = it.variant || '';
      if (it.kind === 'sofa') v = 'sofa';
      /* ① 반짝이는 별 + 하트 (상시 · 시설당 3명까지) */
      if (takeEmit('sky')) {
        var hp = a.project(it.anchor.x, it.anchor.wy, it.anchor.z);
        for (var k = 0; k < 2; k++) {
          if (!takePart('sky')) break;
          var tw = 0.5 + 0.5 * Math.sin(t * (2.2 + k * 0.7) + k * 2.4 + gh * 6);
          star4(ctx, hp.x + (k ? 0.20 : -0.22) * ppu + Math.sin(t * 1.1 + k * 2 + gh * 3) * 0.03 * ppu, hp.y - (k ? 0.02 : 0.12) * ppu - tw * 0.04 * ppu, (0.028 + 0.026 * tw) * ppu, 0.30 + 0.62 * tw, k ? '#fff2ae' : '#dfefff');
        }
      }
      if (v === 'window') {
        /* 전망창 별빛 반짝 (창 근처) */
        if (takePart('sky')) {
          var cw = l2w(it.inst, defDims(ITEM_BY_ID[it.inst.itemId]).w / 2, defDims(ITEM_BY_ID[it.inst.itemId]).h / 2);
          var cwp = a.project(cw.x + 0.35, 0.95, cw.z - 0.25);
          var tw2 = 0.5 + 0.5 * Math.sin(t * 2.6 + gh * 5);
          star4(ctx, cwp.x, cwp.y, (0.035 + 0.03 * tw2) * ppu, 0.30 + 0.55 * tw2, '#fff6c4');
        }
        ST.draws.sky++;
      } else if (v === 'tea') {
        /* 티테이블 위 찻잔 + 차 향기 */
        var tp = a.project(it.cxw, 0.62, it.czw);
        drawTeacup(ctx, tp.x, tp.y, ppu, t, gh);
        ST.draws.sky++;
      } else if (v === 'loungebar') {
        /* 라운지 한 잔: 잔 들고 기울이며 마시기 */
        var lift = Math.abs(Math.sin(t * 2.0 + gh));
        var gp = a.project(it.wx + (it.fx || 0) * 0.16, 0.30 + lift * 0.13, it.wz + (it.fz || 0) * 0.16);
        drawCocktail(ctx, gp.x, gp.y, ppu, -0.22 * Math.cos(t * 2.0 + gh) - 0.12, '#ffb65e', t, gh);
        if (takePart('sky')) {
          var tw3 = 0.5 + 0.5 * Math.sin(t * 3.0 + gh * 4);
          star4(ctx, gp.x + 0.09 * ppu, gp.y - 0.10 * ppu, (0.026 + 0.022 * tw3) * ppu, 0.35 + 0.6 * tw3, '#fff2ae');
        }
        ST.draws.sky++;
      } else if (v === 'sofa') {
        ST.draws.sky++;
      }
    }
    /* ② 순간 연출: 📷 포토 타임 플래시(창가) · ♡(소파/티타임) · ✦(라운지) — 시설당 동시 1개 */
    var e = transientAt('sky', list, t);
    if (e) {
      var it2 = e.it; var v2 = it2.variant || (it2.kind === 'sofa' ? 'sofa' : '');
      var hp2 = a.project(it2.anchor.x, it2.anchor.wy, it2.anchor.z);
      var s = Math.sin(e.k * Math.PI);
      if (v2 === 'window') {
        /* 찰칵: 부드러운 흰 플래시 + 별 반짝 */
        var fx0 = hp2.x + 0.06 * ppu, fy0 = hp2.y + 0.15 * ppu;
        var rad = (0.10 + 0.30 * e.k) * ppu;
        var gr = ctx.createRadialGradient(fx0, fy0, 1, fx0, fy0, rad);
        gr.addColorStop(0, 'rgba(255,255,255,' + (s * 0.85).toFixed(3) + ')');
        gr.addColorStop(0.5, 'rgba(255,246,200,' + (s * 0.35).toFixed(3) + ')');
        gr.addColorStop(1, 'rgba(255,246,200,0)');
        ctx.save(); ctx.fillStyle = gr; ctx.beginPath(); ctx.arc(fx0, fy0, rad, 0, 6.2832); ctx.fill(); ctx.restore();
        emojiAt(ctx, '📷', fx0 + 0.12 * ppu, fy0 - 0.06 * ppu - e.k * 0.10 * ppu, 0.17 * ppu, s * 0.95);
      } else if (v2 === 'tea' || v2 === 'sofa') {
        emojiAt(ctx, '♡', hp2.x + 0.20 * ppu + Math.sin(e.k * 5) * 0.05 * ppu, hp2.y - e.k * 0.22 * ppu, 0.17 * ppu, s * 0.95);
      } else {
        star4(ctx, hp2.x + 0.18 * ppu, hp2.y - 0.10 * ppu - e.k * 0.12 * ppu, (0.05 + 0.05 * e.k) * ppu, s, '#ffe9a8');
      }
      ST.draws.sky++;
    }
  }

  /* ======================================================================
   * 5) 순간 연출 관리자 (시설당 동시 1개 · 0.7초 · 쿨다운 2.4~3.6초)
   * ====================================================================== */
  var TR = {};
  function transientAt(cat, list, t) {
    var r = TR[cat];
    if (!r) r = TR[cat] = { until: 0, nextAt: 0, gid: null, sess: null, dur: 0.7, n: 0 };
    if (!list || !list.length) { if (r.until) ST.cleanups++; r.until = 0; r.nextAt = t + 0.8; r.gid = null; r.sess = null; return null; }
    if (t < r.until && r.gid != null) {
      for (var i = 0; i < list.length; i++) if (String(list[i].gid) === String(r.gid) && list[i].sess === r.sess) return { it: list[i], k: clamp((t - (r.until - r.dur)) / r.dur, 0, 1) };
      ST.sessionDrops++; r.until = 0; r.gid = null; r.sess = null; return null;   /* 손님이 사라졌거나 세션이 바뀜 → 즉시 정리 */
    }
    if (t >= r.nextAt) {
      var pick = list[r.n % list.length]; r.n++;
      r.gid = pick.gid; r.sess = pick.sess;
      r.dur = 0.7; r.until = t + r.dur; r.nextAt = t + r.dur + 2.4 + hash(r.n * 7.7) * 1.3;
      return { it: pick, k: 0 };
    }
    return null;
  }

  /* ======================================================================
   * 6) 말풍선 (시설당 ≤2 · 화면 ≤4 · 1.8~2.4초 · 최소 1.2초 간격 · 같은 문구 20초 쿨다운)
   *    머리 위로만 · 상단 UI/? 버튼/목표 알약과 겹치면 아이콘으로 강등
   * ====================================================================== */
  var PHRASES = {
    rest: ['😋 맛있다!', '🍽️ 냠냠 최고', '😋 한 입 더!', '🍽️ 잘 먹어요~'],
    bar: ['🍸 짠!', '🥂 기분 좋은 한 잔', '🍸 한 잔 더~', '♪ 참 좋은 밤'],
    spa: ['♨️ 아~ 좋다', '😌 힐링 중~', '♨️ 물이 딱 좋아'],
    gym: ['💪 힘차게!', '🔥 땀 뻘뻘!', '💦 개운해~'],
    dance: ['🪩 신난다!', '♪♫ 한 곡 더!', '🕺 춤신춤왕!'],
    sky: ['🌇 노을 최고~', '✨ 별이 쏟아져', '📷 찰칵!', '🥂 하늘 위 한 잔']
  };
  var BUB = {};
  var TEXT_CD = {};

  function pickPhrase(cat, t, n) {
    var arr = PHRASES[cat] || []; if (!arr.length) return '';
    for (var i = 0; i < arr.length; i++) {
      var txt = arr[(n + i) % arr.length];
      var key = cat + '|' + txt;
      if (!TEXT_CD[key] || t - TEXT_CD[key] >= CAP.TEXT_CD) return txt;
    }
    return '';   /* 모두 최근에 쓴 문구 → 이번엔 쉰다 */
  }

  /* UI 장애물(뷰포트·캔버스 좌표) — 250ms 캐시 */
  var UI_R = { at: -1, W: 0, rects: [] };
  function uiRects(a) {
    var now = nowS();
    if (Math.abs(now - UI_R.at) < 0.25 && UI_R.W === a.W) return UI_R.rects;
    var out = [];
    try {
      var cv = document.querySelector('#viewport canvas');
      var cr = (cv && cv.getBoundingClientRect) ? cv.getBoundingClientRect() : null;
      if (!cr || cr.width < 2) cr = document.getElementById('viewport').getBoundingClientRect();
      var ids = ['alertStrip', 'm62Hud', 'm62GoalChip', 'm66Coach', 'm62ReviewCard', 'm6710InfoCard', 'm6713HelpBtn', 'm63SlotBar', 'm34CtxBar', 'm66TalentToast', 'm66MissionChip', 'm61FloorRail', 'guidePill'];
      for (var i = 0; i < ids.length; i++) {
        var el = document.getElementById(ids[i]); if (!el || el.hidden) continue;
        var cs = null; try { cs = getComputedStyle(el); } catch (e0) {}
        if (cs && (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity || '1') < 0.05)) continue;
        var r = el.getBoundingClientRect(); if (r.width < 2 || r.height < 2) continue;
        out.push({ x0: r.left - cr.left, y0: r.top - cr.top, x1: r.right - cr.left, y1: r.bottom - cr.top });
      }
      var st = document.querySelector('.side-tools');
      if (st) { var sr = st.getBoundingClientRect(); if (sr.width > 2 && sr.height > 2) out.push({ x0: sr.left - cr.left, y0: sr.top - cr.top, x1: sr.right - cr.left, y1: sr.bottom - cr.top }); }
    } catch (e) {}
    UI_R = { at: now, W: a.W, rects: out };
    return out;
  }
  function hitAny(rc, list, pad) {
    for (var i = 0; i < list.length; i++) {
      var b = list[i];
      if (rc.x0 < b.x1 + pad && rc.x1 > b.x0 - pad && rc.y0 < b.y1 + pad && rc.y1 > b.y0 - pad) return true;
    }
    return false;
  }

  function drawBubblePill(ctx, text, ax, ay, W, alpha) {
    ctx.save(); ctx.globalAlpha = alpha;
    ctx.font = 'bold 10.5px Pretendard, sans-serif';
    var tw = Math.min(W - 14, ctx.measureText(text).width + 18), th = 21;
    var cx = clamp(ax, 4 + tw / 2, W - 4 - tw / 2);
    var x0 = cx - tw / 2, y0 = ay - 12 - th, x1 = x0 + tw, y1 = y0 + th;
    var tailX = clamp(ax, x0 + 9, x1 - 9);
    ctx.fillStyle = 'rgba(255,252,244,0.97)'; ctx.strokeStyle = '#e2ae74'; ctx.lineWidth = 1.2;
    ctx.beginPath(); ctx.moveTo(tailX - 4, y1 - 0.5); ctx.lineTo(tailX + 4, y1 - 0.5); ctx.lineTo(tailX, y1 + 5); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.beginPath();
    if (ctx.roundRect) ctx.roundRect(x0, y0, tw, th, 10); else ctx.rect(x0, y0, tw, th);
    ctx.fillStyle = 'rgba(255,252,244,0.97)'; ctx.fill(); ctx.strokeStyle = '#e2ae74'; ctx.lineWidth = 1.2; ctx.stroke();
    ctx.fillStyle = '#4a3528'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText(text, cx, y0 + th / 2 + 0.5);
    ctx.restore();
    return { x0: x0, y0: y0, x1: x1, y1: y1 };
  }
  function drawBubbleIcon(ctx, iconTxt, ax, ay, alpha) {
    var r = 10;
    ctx.save(); ctx.globalAlpha = alpha;
    ctx.beginPath(); ctx.arc(ax, ay - r - 4, r, 0, 6.2832); ctx.fillStyle = 'rgba(255,252,244,0.97)'; ctx.fill();
    ctx.strokeStyle = '#e2ae74'; ctx.lineWidth = 1.2; ctx.stroke();
    ctx.font = Math.round(r * 1.15) + 'px sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText(iconTxt, ax, ay - r - 3);
    ctx.restore();
    return { x0: ax - r, y0: ay - 2 * r - 4, x1: ax + r, y1: ay - 4 };
  }

  function drawBubbles(a, life, t) {
    var ctx = a.ctx, W = a.W || 384, H = a.H || 600;
    var groups = life.groups, gkeys = life.groupKeys;
    var k;
    for (k in BUB) {
      if (!groups[k]) { /* 구역/시설이 사라지면 잔여 말풍선 즉시 정리 (멱등 cleanup) */
        if (BUB[k] && BUB[k].list && BUB[k].list.length) { ST.cleanedBubbles += BUB[k].list.length; ST.cleanups++; }
        delete BUB[k];
      }
    }
    var ui = uiRects(a);
    var placed = [], total = 0, perFac = { rest: 0, bar: 0, spa: 0, gym: 0, dance: 0, sky: 0 };
    var out = [];
    for (var gi = 0; gi < gkeys.length; gi++) {
      var gk = gkeys[gi], items = groups[gk], cat = gk.split('|')[0];
      if (!items || !items.length) continue;
      var quota = items.length >= 3 ? CAP.BUB_FAC : 1;
      var rec = BUB[gk];
      if (!rec) rec = BUB[gk] = { list: [], nextAt: t + 0.15, n: 0 };
      /* 만료·손님 이탈 정리 */
      for (var q = rec.list.length - 1; q >= 0; q--) {
        var e0 = rec.list[q], still = false;
        var sameSess = false;
        for (var ii = 0; ii < items.length; ii++) if (String(items[ii].gid) === String(e0.gid)) { still = true; if (items[ii].sess === e0.sess) sameSess = true; break; }
        if (!still || !sameSess || (t - e0.start) >= e0.dur) { if (still && !sameSess) ST.sessionDrops++; rec.list.splice(q, 1); }
      }
      /* 새 말풍선 시작 */
      if (rec.list.length < quota && t >= rec.nextAt) {
        var cand = null;
        for (var ci = 0; ci < items.length; ci++) {
          var itc = items[(rec.list.length + ci + rec.n) % items.length];
          var used = false;
          for (var u = 0; u < rec.list.length; u++) if (String(rec.list[u].gid) === String(itc.gid)) { used = true; break; }
          if (used) continue;
          if (itc.g && itc.g.bubbleT > 0.05) continue;         /* 다른 말풍선(주문 등)과 겹치지 않게 양보 */
          if (cat === 'rest' && !eatingOf(itc)) continue;
          cand = itc; break;
        }
        if (cand) {
          var txt = pickPhrase(cat, t, rec.n);
          if (txt) {
            var dur = CAP.BUB_DUR_MIN + hash(rec.n * 3.3 + t) * (CAP.BUB_DUR_MAX - CAP.BUB_DUR_MIN);
            rec.list.push({ gid: cand.gid, sess: cand.sess, text: txt, start: t, dur: dur, cat: cat });
            rec.n++;
            TEXT_CD[cat + '|' + txt] = t;
            ST.bubblesShown[cat] = (ST.bubblesShown[cat] || 0) + 1;
            rec.nextAt = (rec.list.length < quota) ? (t + CAP.BUB_GAP) : (t + dur + CAP.BUB_GAP);
          } else rec.nextAt = t + 1.0;
        } else rec.nextAt = t + 0.5;
      }
      /* 그리기 */
      for (var li = 0; li < rec.list.length; li++) {
        var e = rec.list[li];
        var age = t - e.start; if (age < 0 || age >= e.dur) continue;
        var it = null; for (var j2 = 0; j2 < items.length; j2++) if (String(items[j2].gid) === String(e.gid)) { it = items[j2]; break; }
        if (!it) continue;
        var hp = a.project(it.anchor.x, it.anchor.wy, it.anchor.z);
        /* 화면 밖 손님은 말풍선을 그리지 않는다 (가장자리에 붙지 않게) */
        if (hp.x < -14 || hp.x > W + 14 || hp.y < -10 || hp.y > H + 16) continue;
        /* 머리 위 게이지(진행 링) 위로: 게이지는 anchor + 0.28 world 높이에 14px 박스로 그려진다 */
        var ghi = (e.cat === 'rest') ? 10 : Math.round(0.19 * a.cam.ppu + 10);
        var ax = clamp(hp.x, 20, W - 20), ay = clamp(hp.y - ghi, 58, H - 10);
        var alpha = Math.min(1, Math.min(age * 9, (e.dur - age) * 5.5));
        if (total >= CAP.BUB_SCREEN || perFac[e.cat] >= CAP.BUB_FAC) { ST.bubbleSkips++; continue; }
        /* 겹침 검사: 말풍선은 머리 위 한 자리 — 상단 UI/? 버튼/목표 알약 또는 앞 말풍선과 겹치면 아이콘으로 강등 */
        ctx.save(); ctx.font = 'bold 10.5px Pretendard, sans-serif';
        var tw = Math.min(W - 14, ctx.measureText(e.text).width + 18), th = 21;
        ctx.restore();
        var cx = clamp(ax, 4 + tw / 2, W - 4 - tw / 2);
        var rc = { x0: cx - tw / 2, y0: ay - 12 - th, x1: cx + tw / 2, y1: ay - 12 };
        var iconTxt = String(e.text).split(' ')[0] || '💬';
        var drawn = null, minY = 0;
        try { minY = ui.length ? Math.max.apply(null, ui.map(function (r) { return r.y1; }).concat([0])) : 0; } catch (eM) { minY = 0; }
        if (rc.y0 < 4 || hitAny(rc, ui, 2) || hitAny(rc, placed, 2)) {
          /* 위로 한 번 밀어 본다 (상단 UI 위로는 더 못 올라감) */
          var rcUp = { x0: rc.x0, y0: rc.y0 - (th + 6), x1: rc.x1, y1: rc.y1 - (th + 6) };
          if (rcUp.y0 > 4 && !hitAny(rcUp, ui, 2) && !hitAny(rcUp, placed, 2)) { drawn = drawBubblePill(ctx, e.text, ax, ay - (th + 6), W, alpha); }
          else {
            var ric = { x0: ax - 10, y0: ay - 24, x1: ax + 10, y1: ay - 4 };
            if (!hitAny(ric, ui, 1) && !hitAny(ric, placed, 1)) drawn = drawBubbleIcon(ctx, iconTxt, ax, ay, alpha);
            if (!drawn) { ST.bubbleSkips++; continue; }
            ST.bubbleIcons++;
          }
        } else {
          drawn = drawBubblePill(ctx, e.text, ax, ay, W, alpha);
        }
        if (drawn) {
          placed.push(drawn); total++; perFac[e.cat] = (perFac[e.cat] || 0) + 1;
          out.push({ cat: e.cat, text: e.text, x0: Math.round(drawn.x0), y0: Math.round(drawn.y0), x1: Math.round(drawn.x1), y1: Math.round(drawn.y1) });
        }
      }
    }
    ST.bubbleNow = total;
    if (total > ST.bubbleMaxScreen) ST.bubbleMaxScreen = total;
    for (var c in perFac) if (perFac[c] > ST.bubbleMaxFac) ST.bubbleMaxFac = perFac[c];
    ST.lastBubbles = out;
  }

  /* ======================================================================
   * 7) 훅 연결 (charSkip · anchor · item · overlay)
   * ====================================================================== */
  /* M6.7.16 — 댄스홀 '네온 플로어'(DH02) 바닥을 컬러 네온 체크로 빛나게 (가구 스프라이트 위 · 춤추는 손님 아래) */
  var NEON_COL = ['#ff5ea8', '#4fd8ff', '#ffd34d', '#a970ff', '#67e08a', '#ff8a5a'];
  function preItem(a) {
    if (!a || !a.inst) return;
    var inst = a.inst, def = ITEM_BY_ID[inst.itemId];
    if (!def || def.m64fac !== 'dancehall') return;
    if ((def.baseItemId || inst.itemId) !== 'GYM04') return;
    var ctx = a.ctx, ppu = a.cam.ppu, t = a.t || nowS();
    var cells = null; try { cells = window.__HA.instCells(inst); } catch (eC) { cells = null; }
    var minX = inst.x, maxX = inst.x + 1, minY = inst.y, maxY = inst.y + 1;
    if (cells && cells.length) {
      minX = 1e9; maxX = -1e9; minY = 1e9; maxY = -1e9;
      for (var ci = 0; ci < cells.length; ci++) { if (cells[ci][0] < minX) minX = cells[ci][0]; if (cells[ci][0] + 1 > maxX) maxX = cells[ci][0] + 1; if (cells[ci][1] < minY) minY = cells[ci][1]; if (cells[ci][1] + 1 > maxY) maxY = cells[ci][1] + 1; }
    }
    var ix0 = minX + 0.05, ix1 = maxX - 0.05, iz0 = minY + 0.05, iz1 = maxY - 0.05;
    var p1 = a.project(ix0, 0.035, iz0), p2 = a.project(ix1, 0.035, iz0), p3 = a.project(ix1, 0.035, iz1), p4 = a.project(ix0, 0.035, iz1);
    ctx.save();
    ctx.beginPath(); ctx.moveTo(p1.x, p1.y); ctx.lineTo(p2.x, p2.y); ctx.lineTo(p3.x, p3.y); ctx.lineTo(p4.x, p4.y); ctx.closePath();
    ctx.fillStyle = 'rgba(44,22,74,0.62)'; ctx.fill();
    ctx.strokeStyle = 'rgba(255,120,220,0.75)'; ctx.lineWidth = Math.max(1.4, ppu * 0.026); ctx.stroke();
    /* 타일마다 네온 사각 펄스 */
    var nx = Math.max(1, Math.round(maxX - minX)), nz = Math.max(1, Math.round(maxY - minY));
    for (var gy = 0; gy < nz; gy++) for (var gx = 0; gx < nx; gx++) {
      var fx0 = minX + gx + 0.16, fx1 = minX + gx + 0.84, fz0 = minY + gy + 0.16, fz1 = minY + gy + 0.84;
      var q1 = a.project(fx0, 0.04, fz0), q2 = a.project(fx1, 0.04, fz0), q3 = a.project(fx1, 0.04, fz1), q4 = a.project(fx0, 0.04, fz1);
      var beat = Math.abs(Math.sin(t * 4 + gx * 1.7 + gy * 2.3));
      var col = NEON_COL[(gx + gy * 2 + Math.floor(t * 2.5)) % NEON_COL.length];
      ctx.globalAlpha = 0.30 + 0.42 * beat;
      ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(q1.x, q1.y); ctx.lineTo(q2.x, q2.y); ctx.lineTo(q3.x, q3.y); ctx.lineTo(q4.x, q4.y); ctx.closePath(); ctx.fill();
    }
    ctx.restore();
    ST.decor.danceFloor++;   /* 바닥 데코(가구 연출) — 손님 이용 이펙트 카운터와 분리 */
  }

  function itemLife(a) {
    if (!a || !a.inst) return;
    var life = getLife(a.t || nowS());
    var arr = life.byInst[a.inst.uid];
    if (!arr || !arr.length) return;
    ST.itemCalls++;
    for (var i = 0; i < arr.length; i++) {
      var v = arr[i]; if (!v.virtual) continue;
      try { if (drawVirtualGuest(a, v)) { ST.vdraw++; ST.draws.virtual++; } } catch (e) { ST.errors++; }
    }
  }

  function overlayLife(a) {
    if (!a || !a.ctx) return;
    try { if (document.hidden) return; } catch (eH) {}
    var t = a.t || nowS();
    try { if (a.cam && a.cam.ppu < 8) return; } catch (e0) {}
    var life = getLife(t);
    ST.frames++;
    resetFC();
    try { fxRest(a, life, t); } catch (e1) { ST.errors++; }
    try { fxBar(a, life, t); } catch (e2) { ST.errors++; }
    try { fxSpa(a, life, t); } catch (e3) { ST.errors++; }
    try { fxGym(a, life, t); } catch (e4) { ST.errors++; }
    try { fxDance(a, life, t); } catch (e5) { ST.errors++; }
    try { fxSky(a, life, t); } catch (e6) { ST.errors++; }
    try { drawBubbles(a, life, t); } catch (e7) { ST.errors++; }
    /* 상한 계측 */
    ST.partNow = FC ? FC.partTotal : 0;
    if (FC) {
      if (FC.partTotal > ST.partMaxScreen) ST.partMaxScreen = FC.partTotal;
      for (var c in FC.part) { ST.emitters[c] = FC.emit[c]; if (FC.part[c] > ST.partMaxFac) ST.partMaxFac = FC.part[c]; }
    }
  }

  function hookDraw() {
    var D = window.__HA_M51_DRAW__;
    if (!D || typeof D.item !== 'function' || typeof D.overlay !== 'function') return false;
    if (!D.__m6716Item) {
      var origItem = D.item;
      D.item = function (a) {
        try { preItem(a); } catch (eP) { ST.errors++; }
        var r; try { r = origItem.apply(this, arguments); } catch (e0) {}
        try { itemLife(a); } catch (e1) { ST.errors++; }
        return r;
      };
      D.__m6716Item = true;
    }
    if (!D.__m6716Overlay) {
      var origOv = D.overlay;
      D.overlay = function (a) {
        var r; try { r = origOv.apply(this, arguments); } catch (e0) {}
        try { overlayLife(a); } catch (e1) { ST.errors++; }
        return r;
      };
      D.__m6716Overlay = true;
    }
    return true;
  }
  function hookM52() {
    var A = window.__HA_M52__; if (!A) return false;
    if (!A.__m6716Skip && typeof A.charSkip === 'function') {
      var oSkip = A.charSkip;
      A.charSkip = function (o, t) {
        try { if (oSkip.apply(this, arguments)) return true; } catch (e0) {}
        try {
          if (o && o.kind === 'guest') {
            var life = getLife(t || nowS());
            for (var i = 0; i < life.byCat.sky.length; i++) { var v = life.byCat.sky[i]; if (v.virtual && String(v.gid) === String(o.id)) return true; }
          }
        } catch (e1) { ST.errors++; }
        return false;
      };
      A.__m6716Skip = true;
    }
    if (!A.__m6716Anchor && typeof A.anchor === 'function') {
      var oAn = A.anchor;
      A.anchor = function (g, t) {
        var r = null; try { r = oAn.apply(this, arguments); } catch (e0) {}
        if (r) return r;
        try {
          if (g) {
            var life = getLife(t || nowS());
            for (var i = 0; i < life.byCat.sky.length; i++) {
              var v = life.byCat.sky[i];
              if (v.virtual && String(v.gid) === String(g.id)) {
                var V = window.__HA_VIEW3D__; if (!V || !V.project) return null;
                var an = v.anchor;
                return { head: V.project(an.x, an.wy, an.z), gauge: V.project(an.x, an.wy + 0.28, an.z) };
              }
            }
          }
        } catch (e1) { ST.errors++; }
        return r;
      };
      A.__m6716Anchor = true;
    }
    return true;
  }

  /* 멱등 cleanup: 말풍선·순간연출·세션 예약 전부 해제 (완료·취소·퇴실·철거·층 전환·reload 모두 같은 경로) */
  function cleanup() {
    try {
      var nb = 0;
      for (var k in BUB) { if (BUB[k] && BUB[k].list) nb += BUB[k].list.length; delete BUB[k]; }
      for (var k2 in TR) delete TR[k2];
      ST.cleanedBubbles += nb; ST.cleanups++;
      ST.bubbleNow = 0; ST.lastBubbles = [];
      return { bubbles: nb, groups: 0 };
    } catch (e) { ST.errors++; return null; }
  }
  function hookFloor() {
    try {
      var m = window.__HA_M61__;
      if (m && typeof m.switchFloor === 'function' && !m.__m6716Switch) {
        var osf = m.switchFloor;
        m.switchFloor = function () { var r = osf.apply(this, arguments); try { cleanup(); } catch (e) {} return r; };
        m.__m6716Switch = true;
      }
    } catch (e) {}
  }
  function boot6716() {
    try { hookM52(); } catch (e0) {}
    try { hookDraw(); } catch (e1) {}
    try { hookFloor(); } catch (e2) {}
  }
  try { setTimeout(boot6716, 600); } catch (eB1) {}
  try { setTimeout(function () { boot6716(); }, 1800); } catch (eB2) {}
  try { setInterval(function () { try { if (!document.hidden) boot6716(); } catch (e) {} }, 1500); } catch (eIV) {}

  /* ======================================================================
   * 8) 공개 API (QA · 진단)
   * ====================================================================== */
  M.life = function (t) {
    var L = getLife((typeof t === 'number') ? t : nowS());
    var o = { t: L.t, count: L.list.length, cats: {}, virtual: 0, bubbles: ST.lastBubbles.slice() };
    for (var c = 0; c < CATS.length; c++) o.cats[CATS[c]] = L.byCat[CATS[c]].length;
    for (var i = 0; i < L.list.length; i++) if (L.list[i].virtual) o.virtual++;
    return o;
  };
  M.virtualAll = function () {
    var L = getLife(nowS()); var out = [];
    for (var c in L.byCat) for (var i = 0; i < L.byCat[c].length; i++) { var v = L.byCat[c][i]; if (v.virtual) out.push({ gid: v.gid, variant: v.variant, posture: v.posture, dir: v.dir, wx: Math.round(v.wx * 100) / 100, wz: Math.round(v.wz * 100) / 100, inst: v.inst.uid }); }
    return out;
  };
  M.getStats = function () { return JSON.parse(JSON.stringify({ stats: ST, textCd: TEXT_CD, bubKeys: Object.keys(BUB), tr: TR, bub: BUB })); };
  M.resetStats = function () {
    ST.frames = 0; ST.itemCalls = 0; ST.errors = 0; ST.vdraw = 0;
    for (var c = 0; c < CATS.length; c++) { ST.draws[CATS[c]] = 0; ST.bubblesShown[CATS[c]] = 0; ST.emitters[CATS[c]] = 0; }
    ST.draws.virtual = 0; ST.decor.danceFloor = 0; ST.bubbleNow = 0; ST.bubbleMaxScreen = 0; ST.bubbleMaxFac = 0; ST.bubbleIcons = 0; ST.bubbleSkips = 0;
    ST.partNow = 0; ST.partMaxScreen = 0; ST.partMaxFac = 0; ST.lastBubbles = [];
    return true;
  };
  M.resetSched = function () { for (var k in BUB) delete BUB[k]; for (var k2 in TEXT_CD) delete TEXT_CD[k2]; for (var k3 in TR) delete TR[k3]; return true; };
  M.cleanup = cleanup;
  M.cleanState = function () { return { bubKeys: Object.keys(BUB), trKeys: Object.keys(TR), bubbleNow: ST.bubbleNow, bubblesShown: JSON.parse(JSON.stringify(ST.bubblesShown)) }; };
  M.activeAll = function () { return JSON.parse(JSON.stringify(ST.active)); };
  M.capsInfo = function () { return JSON.parse(JSON.stringify(CAP)); };
})();
