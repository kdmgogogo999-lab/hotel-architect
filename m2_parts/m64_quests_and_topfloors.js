/* =========================================================================
 * M6.4 — 벽 딱 붙이기 후속 · 시설 유도 퀘스트(무료 직원 합류) · 전 시설 전담 직원 ·
 *        4F 몽글 댄스홀 · 5F 구름 위 스카이라운지 · 2~5F 기본 중앙 복도 ·
 *        일상 대사 숨김 + 머리 위 감정 아이콘 배지
 *   [동명님 #13679·#13720·#13737·#13824·#13856·#13870 · GPT #517 · 뮤즈 #519 · GPT #534/뮤즈 #535]
 *   · BUILD=M6.6.1
 * ========================================================================= */
(function () {
  'use strict';
  if (typeof window === 'undefined' || typeof document === 'undefined') return;

  var B = 'M6.6.5';
  var M64 = {
    build: B,
    stats: { questOpens: 0, questDones: 0, rewards: 0, skippedRoles: 0, popups: 0, legacySkip: 0,
      bonusPays: 0, forceCorr: 0, corrFloors: [], quoteWaives: 0, dailyMuted: 0, emotes: 0, errors: 0, prebuiltRewards: 0 },
    _tickAcc: 0, _lastGoalAttr: '', _corrMemo: {}, _corrTimer: null, _popupPending: null, _popupOpen: false, _popupTimer: null, _initAt: Date.now(),
    _lastBonus: null, _lastCorr: null
  };

  function G64() { try { return (typeof G !== 'undefined') ? G : null; } catch (e) { return null; } }
  function m61() { return (typeof window !== 'undefined' && window.__HA_M61__) ? window.__HA_M61__ : null; }
  function num64(n) { try { return Math.round(Number(n) || 0).toLocaleString('ko-KR'); } catch (e) { return String(n); } }
  function esc64(v) { return String(v === null || v === undefined ? '' : v).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function toast64(msg) { try { if (typeof showToast === 'function') showToast(msg); else if (typeof toast === 'function') toast(msg); } catch (e) {} }
  function save64() { try { saveState(true); } catch (e) {} }
  function now64() { try { var g = G64(); return (g && g.gameTime) || 0; } catch (e) { return 0; } }
  function staffById64(id) { var g = G64(); if (!g || !g.staff) return null; for (var i = 0; i < g.staff.length; i++) if (g.staff[i] && g.staff[i].id === id) return g.staff[i]; return null; }
  function guestById64(id) { var g = G64(); if (!g || !g.guests) return null; for (var i = 0; i < g.guests.length; i++) if (g.guests[i] && g.guests[i].id === id) return g.guests[i]; return null; }
  function staffN64(role) { var g = G64(); var n = 0; if (g && g.staff) for (var i = 0; i < g.staff.length; i++) if (g.staff[i] && g.staff[i].role === role) n++; return n; }

  /* ======================================================================
   * 1) 새 시설: 4F 몽글 댄스홀 · 5F 구름 위 스카이라운지 (존 타입 · 아이템 · 프리셋)
   * ====================================================================== */
  /* ZONE_TYPES 등록은 로드 시 항상 (저장 복원 restoreSnap → refreshZones → validateZone 이 requiredTags 를 읽으므로 필수).
   * 화면 노출(프리셋 카드·가구 시트·구역 순서)은 아래 facilityUnlocked64 로 4F/5F 해금 후에만 허용 → 미구현 시설 숨김 원칙 유지 */
  try {
    ZONE_TYPES.dancehall = { name: '몽글 댄스홀', emoji: '🪩', color: '#a05ad0', minCells: 6, unlockStage: 1,
      requiredTags: ['dancehall_core'], hint: '별빛 무대·네온 플로어 필수 (셀프서비스 · DJ 호스트 보너스)' };
    ZONE_TYPES.skylounge = { name: '구름 위 스카이라운지', emoji: '🌇', color: '#e08a5a', minCells: 6, unlockStage: 1,
      requiredTags: ['skylounge_core'], hint: '노을 전망창·구름 소파 필수 (셀프서비스 · 라운지 매니저 보너스)' };
  } catch (eZT0) { M64.stats.errors++; }
  function facilityUnlocked64(kind) {
    try {
      if (kind === 'dancehall') return floorUnlocked64(3);
      if (kind === 'skylounge') return floorUnlocked64(4);
    } catch (e) {}
    return false;
  }
  function m64SyncFacilityTypes() {
    try {
      if (floorUnlocked64(3)) m64RegisterPreset64('dancehall');
      if (floorUnlocked64(4)) m64RegisterPreset64('skylounge');
    } catch (eZT) { M64.stats.errors++; }
  }
  /* 구역 탭 순서: 해금된 층의 새 시설만 노출 (4F 댄스홀 · 5F 스카이라운지) */
  try {
    if (typeof m37ZoneOrder === 'function') {
      var __m64PrevZoneOrder = m37ZoneOrder;
      m37ZoneOrder = function () {
        var o = __m64PrevZoneOrder.apply(this, arguments) || [];
        return o.filter(function (t2) { return (t2 !== 'dancehall' && t2 !== 'skylounge') || facilityUnlocked64(t2); });
      };
    }
  } catch (eZO64) {}

  function reg64(o) {
    try {
      if (ITEM_BY_ID[o.id]) return ITEM_BY_ID[o.id];
      var fp = fpCells(o.fp);
      var price = priceWithCells(TIER_COMM_BASE[o.tier - 1], fp.length, o.placement || 'floor');
      return registerItem({
        id: o.id, name: o.name, categoryId: o.zone, tier: o.tier, themeTags: [o.zone],
        description: o.desc, footprint: fp, rotatable: true, placement: o.placement || 'floor',
        price: price, power: o.power || 2, comfort: o.comfort || 12,
        serviceTags: o.zoneTags.slice(), zoneTags: o.zoneTags.slice(),
        capacity: o.cap || 0, unlockStage: 1, allowedZones: [o.zone], repFocus: 'grade',
        emoji: o.emoji, color: o.color, shape: o.shape || 'block', role: 'prop',
        baseItemId: o.base, m64fac: o.zone
      });
    } catch (e) { M64.stats.errors++; return null; }
  }

  /* 4F 몽글 댄스홀 — 별빛 무대(2×2) · 네온 플로어(1×2) · 몽글 DJ 부스(2×1) */
  reg64({ id: 'DH01', zone: 'dancehall', name: '별빛 무대', fp: '2x2', tier: 4, comfort: 28, cap: 3, zoneTags: ['dancehall_core'],
    base: 'BAR08', emoji: '🪩', color: '#6a3fa0', shape: 'block', power: 4,
    desc: '빙글빙글 미러볼 빛이 쏟아지는 무대 — 여기서 한 곡 추면 밤이 반짝여요.' });
  reg64({ id: 'DH02', zone: 'dancehall', name: '네온 플로어', fp: '1x2', tier: 3, comfort: 18, cap: 2, zoneTags: ['dancehall_core'],
    base: 'GYM04', emoji: '🟪', color: '#e85a9a', shape: 'block', power: 2,
    desc: '박자에 맞춰 바닥이 반짝반짝, 신나게 춤추기 딱 좋은 플로어.' });
  reg64({ id: 'DH03', zone: 'dancehall', name: '몽글 DJ 부스', fp: '2x1', tier: 3, comfort: 14, cap: 0, zoneTags: ['dancehall_decor'],
    base: 'BAR01', emoji: '🎧', color: '#8a5aa8', shape: 'counter', power: 2,
    desc: '오늘 밤 분위기를 만드는 DJ 부스 — 음악만큼 신나는 댄스홀.' });

  /* 5F 구름 위 스카이라운지 — 노을 전망창(2×1) · 구름 소파(2×1) · 별빛 티테이블(1×1) */
  reg64({ id: 'SK01', zone: 'skylounge', name: '노을 전망창', fp: '2x1', tier: 4, comfort: 22, cap: 1, zoneTags: ['skylounge_core'],
    base: 'LOB08', emoji: '🌇', color: '#f2a65a', shape: 'wall', power: 1,
    desc: '해 질 녘 노을부터 밤하늘 별똥별까지 한눈에 담기는 통창.' });
  reg64({ id: 'SK02', zone: 'skylounge', name: '구름 소파', fp: '2x1', tier: 4, comfort: 24, cap: 2, zoneTags: ['skylounge_core'],
    base: 'LOB03', emoji: '🛋️', color: '#e08a7a', shape: 'block', power: 1,
    desc: '구름처럼 폭신한 소파 — 하늘을 보며 잠시 쉬어 가는 자리.' });
  reg64({ id: 'SK03', zone: 'skylounge', name: '별빛 티테이블', fp: '1x1', tier: 3, comfort: 14, cap: 2, zoneTags: ['skylounge_core'],
    base: 'RES01', emoji: '🫖', color: '#e6c27a', shape: 'block', power: 1,
    desc: '별빛이 은은하게 비치는 작은 티테이블.' });
  /* M6.6 — 스카이라운지 전용 서비스 바 (오픈 라운지 카운터) */
  reg64({ id: 'SK04', zone: 'skylounge', name: '구름 서비스 바', fp: '2x1', tier: 4, comfort: 18, cap: 1, zoneTags: ['skylounge_core'],
    base: 'BAR01', emoji: '🍹', color: '#c58ad8', shape: 'counter', power: 2,
    desc: '구름 위에서 한 잔 — 라운지 한가운데서 노을을 담아내는 오픈 서비스 바.' });

  /* 프리셋 등록 (m46 프리셋 목록에 합류) */
  /* M6.6 [동명님 #14695·#14707] — 현실 인테리어 재배치
     · 4F 몽글 댄스홀: 중앙 DJ 부스((2,1)~(3,1)) + 바로 앞 중앙 댄스 플로어((2,2)~(3,2)) + 가장자리 별빛 무대((0,1)~(1,2)) · 입구 통로는 정면 전체
     · 5F 스카이라운지: 전망창(북쪽 벽 (0,0)~(1,0)) · 마주보는 구름 소파 2개((3,0),(5,0)) 사이 별빛 티테이블((4,0)) · 남쪽 구름 서비스 바((0,2)~(1,2)) */
  var M64_PRESETS = [
    { key: 'dancehall', zone: 'dancehall', name: '몽글 댄스홀', short: '댄스홀', emoji: '🪩', w: 6, h: 3, floor: 'carpet',
      items: ['DH01', 'DH02', 'DH03'], sub: '중앙 DJ 부스 + 댄스 플로어',
      layout: [['DH03', 2, 1, 2], ['DH02', 2, 2, 1], ['DH01', 0, 1, 0]] },
    { key: 'skylounge', zone: 'skylounge', name: '구름 위 스카이라운지', short: '스카이라운지', emoji: '🌇', w: 6, h: 3, floor: 'marble',
      items: ['SK01', 'SK02', 'SK02', 'SK03', 'SK04'], sub: '전망창+마주보는 소파+서비스 바',
      layout: [['SK01', 0, 0, 0], ['SK03', 4, 0, 0], ['SK02', 3, 0, 1], ['SK02', 5, 0, 3], ['SK04', 0, 2, 0]] }
  ];
  /* 프리셋 등록도 해당 층 해금 후에만 (해금 전 구역 카드/세트 목록 노출 0) */
  function m64RegisterPreset64(key) {
    try {
      for (var pi = 0; pi < M64_PRESETS.length; pi++) {
        var pp0 = M64_PRESETS[pi];
        if (pp0.key !== key) continue;
        if (typeof M43_PRESET_BY_KEY !== 'undefined' && M43_PRESET_BY_KEY && !M43_PRESET_BY_KEY[pp0.key]) M43_PRESET_BY_KEY[pp0.key] = pp0;
        if (typeof M46_BY_KEY !== 'undefined' && M46_BY_KEY && !M46_BY_KEY[pp0.key]) M46_BY_KEY[pp0.key] = pp0;
        if (typeof M43_PRESETS !== 'undefined' && M43_PRESETS && !M43_PRESETS.some(function (x) { return x && x.key === pp0.key; })) M43_PRESETS.push(pp0);
        if (typeof M46_PRESETS !== 'undefined' && M46_PRESETS && !M46_PRESETS.some(function (x) { return x && x.key === pp0.key; })) M46_PRESETS.push(pp0);
      }
    } catch (ePR) { M64.stats.errors++; }
  }

  /* 새 호텔(m52econ) 고정가 — 4F 댄스홀 6,000원 · 5F 스카이라운지 9,000원 */
  var M64_PRICE = { dancehall: 6000, skylounge: 9000 };
  var __m64PrevPresetQuote = (typeof m43PresetQuote === 'function') ? m43PresetQuote : null;
  if (__m64PrevPresetQuote) {
    try {
      m43PresetQuote = function (p, rect) {
        var q = __m64PrevPresetQuote.apply(this, arguments);
        try {
          if (q && q.ok && p && M64_PRICE[p.key] !== undefined && G && G.m52econ) { q.m64Fix = M64_PRICE[p.key]; q.m64Nat = q.total; q.total = q.m64Fix; }
        } catch (e0) {}
        return q;
      };
    } catch (eQ64) {}
  }
  /* 실제 차감을 고정가에 맞추는 사후 정산 (m52 세트 회계와 같은 방식) */
  try {
    var __m64PrevAfter = window.__HA_M52_AFTER_APPLY__;
    window.__HA_M52_AFTER_APPLY__ = function (z, q, p, rect) {
      try { if (typeof __m64PrevAfter === 'function') __m64PrevAfter.apply(this, arguments); } catch (e0) {}
      try {
        if (!z || !q || !p || M64_PRICE[p.key] === undefined) return;
        if (!(G && G.m52econ) || q.m64Fix === undefined) return;
        var T = q.m64Fix;
        var m41Add = 0;
        var L = window.__HA_M41_LAST__ || [];
        for (var mi = 0; mi < L.length; mi++) {
          if (L[mi] && L[mi].zoneId === z.id) {
            m41Add += (L[mi].cost || 0);
            var dd = G.tiles[L[mi].y] && G.tiles[L[mi].y][L[mi].x];
            if (dd && dd.door) { dd.pd = false; dd.pw = false; }
          }
        }
        var preCharged = (q.floorCost || 0) + (q.wallCost || 0) + (q.furnCost || 0) + m41Add;
        var fixDelta = preCharged - T;
        if (fixDelta !== 0) { G.cash += fixDelta; G.daily.capex = Math.max(0, (G.daily.capex || 0) - fixDelta); }
        var txId = (G.paidTxIds && G.paidTxIds.length) ? G.paidTxIds[G.paidTxIds.length - 1] : '';
        var insts = [];
        for (var i = 0; i < G.instances.length; i++) if (G.instances[i].paidTxId === txId) insts.push(G.instances[i]);
        for (var fc = 0; fc < (q.floorCells || []).length; fc++) { var c = q.floorCells[fc]; var tt = G.tiles[c[1]] && G.tiles[c[1]][c[0]]; if (tt) tt.pf = false; }
        for (var wc = 0; wc < (q.newWalls || []).length; wc++) { var c2 = q.newWalls[wc]; var tw = G.tiles[c2[1]] && G.tiles[c2[1]][c2[0]]; if (tw) { tw.pw = false; tw.pd = false; } }
        if (q.door) { var dt = G.tiles[q.door.y] && G.tiles[q.door.y][q.door.x]; if (dt && dt.door) { dt.pd = false; dt.pw = false; } }
        var wsum = 0;
        for (var j = 0; j < insts.length; j++) { var def = ITEM_BY_ID[insts[j].itemId]; wsum += (def && def.price) || 0; }
        var left = T, uids = [];
        for (var k = 0; k < insts.length; k++) {
          var def2 = ITEM_BY_ID[insts[k].itemId];
          var share = (k === insts.length - 1) ? Math.max(0, left) : Math.floor(T * ((def2 && def2.price) || 0) / Math.max(1, wsum));
          insts[k].paidCost = share; insts[k].m52set = p.key; left -= share; uids.push(insts[k].uid);
        }
        if (!G.m52sets) G.m52sets = {};
        G.m52sets[z.id] = { key: p.key, name: p.name || p.short || p.key, emoji: p.emoji || '✨', total: T, natural: q.m64Nat || null,
          itemUids: uids, rect: { x1: rect.x1, y1: rect.y1, x2: rect.x2, y2: rect.y2 },
          floorCells: (q.floorCells || []).map(function (c) { return [c[0], c[1]]; }),
          ringCells: (q.newWalls || []).map(function (c) { return [c[0], c[1]]; }),
          doorCell: q.door ? [q.door.x, q.door.y] : null, at: (G.day || 1) };
      } catch (e1) { M64.stats.errors++; }
    };
  } catch (eA64) {}

  /* ======================================================================
   * 2) 전담 직원 직군 확장 (헬스장 관리 · DJ 호스트 · 라운지 매니저 · 바텐더)
   * ====================================================================== */
  try {
    if (typeof ROLE_INFO !== 'undefined' && ROLE_INFO) {
      if (!ROLE_INFO.bartender) ROLE_INFO.bartender = { name: '바텐더', emoji: '🍸', hire: 120, wage: 24, desc: '바에서 음료를 만들고 서빙해요 (바 전담 서빙 · 팁 보너스)' };
      if (!ROLE_INFO.gymkeeper) ROLE_INFO.gymkeeper = { name: '헬스장 관리 직원', emoji: '🧹', hire: 100, wage: 20, desc: '헬스장을 상주하며 기구 정리·청결 유지 · 이용 손님 만족도/팁 보너스' };
      if (!ROLE_INFO.dj) ROLE_INFO.dj = { name: 'DJ 호스트', emoji: '🎧', hire: 150, wage: 24, desc: '몽글 댄스홀 무대를 이끌며 분위기·만족도/결제 보너스' };
      if (!ROLE_INFO.loungemgr) ROLE_INFO.loungemgr = { name: '라운지 매니저', emoji: '🥂', hire: 180, wage: 26, desc: '구름 위 스카이라운지 응대 · 만족도/결제 보너스' };
      /* M6.7.15 [기획 #20808·#20824] — 귀여운 3D 스파 테라피스트 (스파 전담 · 크림 카피바라) */
      if (!ROLE_INFO.spatherapist) ROLE_INFO.spatherapist = { name: '스파 테라피스트', emoji: '♨️', hire: 140, wage: 22, desc: '스파 손님 곁에서 따뜻한 수건·아로마 케어 (이용 수익 +20% · 만족도 보너스)' };
    }
    if (typeof STAFF_TRAITS !== 'undefined' && STAFF_TRAITS) {
      if (!STAFF_TRAITS.bartender) STAFF_TRAITS.bartender = ['유쾌함', '손놀림', '기억력'];
      if (!STAFF_TRAITS.gymkeeper) STAFF_TRAITS.gymkeeper = ['부지런함', '정리정돈', '친절'];
      if (!STAFF_TRAITS.dj) STAFF_TRAITS.dj = ['흥폭발', '박자감', '센스'];
      if (!STAFF_TRAITS.loungemgr) STAFF_TRAITS.loungemgr = ['우아함', '배려심', '눈썰미'];
      if (!STAFF_TRAITS.spatherapist) STAFF_TRAITS.spatherapist = ['다정함', '손길', '향기'];
    }
    if (typeof UNIFORM_INFO !== 'undefined' && UNIFORM_INFO && !UNIFORM_INFO.spatherapist) UNIFORM_INFO.spatherapist = '세이지 스파 가운 · 흰 수건 · 나무 대야';
    if (typeof M33_STAFF_SHORT !== 'undefined' && M33_STAFF_SHORT && !M33_STAFF_SHORT.spatherapist) M33_STAFF_SHORT.spatherapist = '스파 테라피스트';
  } catch (eRI) { M64.stats.errors++; }

  /* ======================================================================
   * 2-b) M6.6.1 [동명님 #14492 · #14512 · #14523] 전담 직원 4종 일반 고용
   *   바텐더 · 헬스장 관리 · DJ 호스트 · 라운지 매니저 — 해당 시설이 지어져 있으면
   *   [직원] 탭 · 직원 빠른 고용 모달에 고용 카드 노출(없는 시설은 숨김).
   *   계약비: 바텐더 120 · 헬스장 관리 100 · DJ 호스트 150 · 라운지 매니저 180원 (일당 기존 유지)
   *   시설 퀘스트 첫 1명 무료 합류는 createStaff 직접 지급이라 계약비 0원 그대로.
   * ====================================================================== */
  var M655_FAC_ROLE_ZONE = { bartender: 'bar', gymkeeper: 'gym', dj: 'dancehall', loungemgr: 'skylounge', spatherapist: 'spa' };
  var M655_FAC_ROLE_ORDER = ['bartender', 'gymkeeper', 'spatherapist', 'dj', 'loungemgr'];
  /* M6.6 [동명님 #14678] — 시설 미보유 시 보여 줄 잠김 카드 문구 */
  var M655_FAC_ROLE_LABEL = { bartender: '바텐더', gymkeeper: '헬스장 관리', dj: 'DJ 호스트', loungemgr: '라운지 매니저', spatherapist: '스파 테라피스트' };
  var M655_FAC_ROLE_FACNAME = { bartender: '바', gymkeeper: '헬스장', dj: '댄스홀', loungemgr: '스카이라운지', spatherapist: '스파' };
  function m655FacilityRoleVisible(role) {
    try {
      var zone = M655_FAC_ROLE_ZONE[role];
      if (!zone) return false;
      return !!validZoneOfKind(zone);
    } catch (e) { return false; }
  }
  function m655HireRoles() {
    var out = [];
    try {
      if (typeof STAFF_ROLES !== 'undefined' && STAFF_ROLES) for (var i = 0; i < STAFF_ROLES.length; i++) out.push(STAFF_ROLES[i]);
      for (var k = 0; k < M655_FAC_ROLE_ORDER.length; k++) {
        var r = M655_FAC_ROLE_ORDER[k];
        if (m655FacilityRoleVisible(r) && out.indexOf(r) === -1) out.push(r);
      }
    } catch (e) {}
    return out;
  }
  function m655FacilityStandCell(z) {
    try {
      var M = m61(); var f = (z.floorId | 0);
      var cells = [];
      for (var y = z.y1; y <= z.y2; y++) for (var x = z.x1; x <= z.x2; x++) {
        var ok = false;
        if (M && M.canWalkAt) { try { ok = !!M.canWalkAt(f, x, y, null); } catch (eW) { ok = false; } }
        else if (typeof canWalk === 'function' && f === 0) { try { ok = !!canWalk(x, y, null); } catch (eC) { ok = false; } }
        if (ok) cells.push([x, y]);
      }
      if (!cells.length) return null;
      var cx = (z.x1 + z.x2 + 1) / 2, cy = (z.y1 + z.y2 + 1) / 2, best = null, bd = 1e9;
      for (var i = 0; i < cells.length; i++) {
        var d = Math.abs(cells[i][0] + 0.5 - cx) + Math.abs(cells[i][1] + 0.5 - cy);
        if (d < bd) { bd = d; best = cells[i]; }
      }
      return best;
    } catch (e) { return null; }
  }
  /* 직접 고용한 전담 직원은 해당 시설 층·구역 안에 배치 → 순찰·상주 효과가 바로 작동 */
  try {
    var __m655PrevHireStaff = hireStaff;
    hireStaff = function (role) {
      var s = __m655PrevHireStaff.apply(this, arguments);
      try {
        if (s && M655_FAC_ROLE_ZONE[role]) {
          var z = validZoneOfKind(M655_FAC_ROLE_ZONE[role]);
          if (z) {
            var sc = m655FacilityStandCell(z);
            if (sc) { s.x = sc[0] + 0.5; s.y = sc[1] + 0.5; s.path = []; s.state = 'idle'; }
            if (typeof z.floorId === 'number') s.floor = z.floorId | 0;
          }
        }
      } catch (eHP) { M64.stats.errors++; }
      return s;
    };
  } catch (eHS655) { M64.stats.errors++; }
  /* [직원] 탭(strip mode='staff') — 시설이 있는 전담 직원 카드를 끝에 추가(없는 시설은 숨김) */
  try {
    if (typeof renderStrip === 'function') {
      var __m655PrevRenderStrip = renderStrip;
      renderStrip = function () {
        var r = __m655PrevRenderStrip.apply(this, arguments);
        try {
          if (mode === 'staff') {
            var strip = document.getElementById('toolStrip');
            if (strip) {
              var add = '';
              for (var i = 0; i < M655_FAC_ROLE_ORDER.length; i++) {
                var role = M655_FAC_ROLE_ORDER[i];
                if (!m655FacilityRoleVisible(role)) continue;
                if (strip.querySelector('[data-tool="hire:' + role + '"]')) continue;
                var info = ROLE_INFO[role]; if (!info) continue;
                add += '<button class="tool-card" data-tool="hire:' + role + '">' +
                  '<span class="tool-emoji">' + info.emoji + '</span>' +
                  '<span class="tool-name">' + esc64(info.name) + ' (' + staffCount(role) + '명)</span>' +
                  '<span class="tool-cost">' + hireCost(role).toLocaleString() + '원</span>' +
                  '<span class="tool-meta">일당 ' + info.wage + '원~</span></button>';
              }
              /* M6.6 [동명님 #14678] — 시설이 아직 없으면 숨기지 않고 🔒 잠김 카드로 미리 표시 */
              for (var lk = 0; lk < M655_FAC_ROLE_ORDER.length; lk++) {
                var lrole = M655_FAC_ROLE_ORDER[lk];
                if (m655FacilityRoleVisible(lrole)) continue;
                if (strip.querySelector('[data-m66lockrole="' + lrole + '"]')) continue;
                var lfac = M655_FAC_ROLE_FACNAME[lrole] || '', llab = M655_FAC_ROLE_LABEL[lrole] || lrole;
                add += '<button type="button" class="tool-card m66-strip-lock locked" data-m66lockrole="' + lrole + '">' +
                  '<span class="tool-emoji">🔒</span>' +
                  '<span class="tool-name">' + esc64(llab) + '</span>' +
                  '<span class="tool-cost">🔒 ' + esc64(llab) + '</span>' +
                  '<span class="tool-meta">' + esc64(lfac) + ' 완공 시 열림</span></button>';
              }
              if (add && typeof strip.insertAdjacentHTML === 'function') strip.insertAdjacentHTML('beforeend', add);
            }
          }
        } catch (eRS0) { M64.stats.errors++; }
        return r;
      };
    }
  } catch (eRS655) { M64.stats.errors++; }

  /* ======================================================================
   * 3) 퀘스트 정의 · 상태 · 원자적 보상 원장 (G.m64)
   * ====================================================================== */
  var QUESTS = [
    { id: 'q_restaurant', kind: 'restaurant', floor: 1, needFloor: -1, emoji: '🍽️', qname: '레스토랑',
      title: '이제 레스토랑을 추가해 볼까요?',
      sub: '방 4개 완성! 손님이 따뜻한 아침을 찾고 있어요.',
      reward: [{ role: 'chef', label: '요리사 1명', line: '맛있는 아침, 제가 책임질게요!' },
               { role: 'server', label: '서빙 직원 1명', line: '주문 받고 생글생글 나를게요!' }],
      rewardTxt: '👨‍🍳 요리사 1명 + 🐰 서빙 직원 1명 무료 합류!' },
    { id: 'q_bar', kind: 'bar', floor: -1, needFloor: -1, emoji: '🍸', qname: '바',
      title: '저녁 손님을 위한 바를 열어 볼까요?',
      sub: '레스토랑이 문을 열었어요. 이제는 저녁 한 잔, 바가 필요할 때예요.',
      reward: [{ role: 'bartender', label: '바텐더 1명', line: '한 잔, 제가 시원하게 말아 올릴게요!' }],
      rewardTxt: '🍸 바텐더 1명 무료 합류!' },
    { id: 'q_gym', kind: 'gym', floor: 2, needFloor: 2, emoji: '🏋️', qname: '헬스장',
      title: '건강한 휴식, 헬스장을 만들어 볼까요?',
      sub: '3F가 열렸어요! 머물다 가는 손님에게 몸도 마음도 가벼운 휴식을 선물해요.',
      reward: [{ role: 'gymkeeper', label: '헬스장 관리 직원 1명', line: '기구는 제가 늘 반짝반짝하게 관리할게요!' }],
      rewardTxt: '🧹 헬스장 관리 직원 1명 무료 합류! (청결·만족도·팁 보너스)' },
    { id: 'q_dancehall', kind: 'dancehall', floor: 3, needFloor: 3, emoji: '🪩', qname: '몽글 댄스홀',
      title: '신나는 밤, 몽글 댄스홀을 열어 볼까요?',
      sub: '4F가 열렸어요! 미러볼 아래에서 신나게 한 곡, 밤이 반짝이는 댄스홀을 지어요.',
      reward: [{ role: 'dj', label: 'DJ 호스트 1명', line: '오늘 밤 무대는 제가 뜨겁게 달굴게요!' }],
      rewardTxt: '🎧 DJ 호스트 1명 무료 합류! (즐거움·결제 보너스)' },
    { id: 'q_skylounge', kind: 'skylounge', floor: 4, needFloor: 4, emoji: '🌇', qname: '구름 위 스카이라운지',
      title: '구름 위 야경, 스카이라운지를 완성해 볼까요?',
      sub: '5F가 열렸어요! 노을과 별똥별을 한잔에 담는 전망 라운지를 완성해요.',
      reward: [{ role: 'loungemgr', label: '라운지 매니저 1명', line: '구름 위 한 잔, 제가 특별하게 모실게요!' }],
      rewardTxt: '🌇 라운지 매니저 1명 무료 합류! (만족도·결제 보너스) · 5F 완공 보너스 +300원' }
  ];
  function questById(id) { for (var i = 0; i < QUESTS.length; i++) if (QUESTS[i].id === id) return QUESTS[i]; return null; }
  function questByKind(kind) { for (var i = 0; i < QUESTS.length; i++) if (QUESTS[i].kind === kind) return QUESTS[i]; return null; }

  function def64() { return { v: 1, quests: {}, ledger: {}, pendingPopup: null, legacySave: false }; }
  function norm64(o) {
    var s = def64();
    if (!o || typeof o !== 'object') return s;
    if (o.quests && typeof o.quests === 'object') s.quests = o.quests;
    if (o.ledger && typeof o.ledger === 'object') s.ledger = o.ledger;
    s.pendingPopup = o.pendingPopup || null;
    /* M6.6.5 [P1-2] — 구 세이브(퀘스트 엔진 도입 전) 판정은 세이브에 영구 기록해 엄격히 분리 */
    s.legacySave = !!o.legacySave;
    return s;
  }
  function ensure64() {
    var g = G64(); if (!g) return null;
    if (!g.m64 || typeof g.m64 !== 'object') g.m64 = def64();
    if (!g.m64.quests || typeof g.m64.quests !== 'object') g.m64.quests = {};
    if (!g.m64.ledger || typeof g.m64.ledger !== 'object') g.m64.ledger = {};
    return g.m64;
  }
  /* 스냅샷/복원에 G.m64 포함 (저장·재접속 후에도 퀘스트·보상 원장 보존) */
  try {
    var __m64Snap = snapshot;
    snapshot = function () {
      var s = __m64Snap.apply(this, arguments);
      try { if (G && s) s.m64 = JSON.parse(JSON.stringify(G.m64 || def64())); } catch (e0) {}
      return s;
    };
    var __m64Restore = restoreSnap;
    restoreSnap = function (snapArg) {
      var ok = __m64Restore.apply(this, arguments);
      try {
        if (ok && G) {
          G.m64 = norm64(snapArg && snapArg.m64);
          M64._tickAcc = 0; M64._corrMemo = {};
          try { setTimeout(m64EnsureAllCorridors, 0); } catch (eT) {}
        }
      } catch (e1) { M64.stats.errors++; }
      return ok;
    };
  } catch (eSN64) {}

  /* ---- 시설 판정 도우미 ---- */
  function allZoneList64() {
    var out = [];
    try {
      var M = m61();
      if (M && M.ready && M.ready() && M.__M && M.__M.floors) {
        for (var f = 0; f < 5; f++) {
          var fl = M.__M.floors[f]; if (!fl) continue;
          for (var i = 0; i < fl.zones.length; i++) if (fl.zones[i]) out.push(fl.zones[i]);
        }
        return out;
      }
    } catch (e0) {}
    var g = G64(); return (g && g.zones) ? g.zones : [];
  }
  function validZoneOfKind(kind) {
    var zs = allZoneList64();
    for (var i = 0; i < zs.length; i++) {
      var z = zs[i];
      if (z && z.type === kind && z.status === 'valid') return z;
    }
    return null;
  }
  function floorUnlocked64(f) {
    try { var M = m61(); if (M && M.floor) { var inf = M.floor(f); return !!(inf && inf.unlocked); } } catch (e0) {}
    return f <= 0;
  }
  function rooms1FValid64() {
    var zs = allZoneList64(), n = 0;
    for (var i = 0; i < zs.length; i++) {
      var z = zs[i];
      if (z && z.type === 'room' && z.status === 'valid' && ((z.floorId | 0) === 0)) n++;
    }
    return n;
  }
  function servedCount64(kind) {
    var g = G64(); if (!g || !g.stats) return 0;
    if (kind === 'restaurant') return g.stats.restaurantServed || 0;
    if (kind === 'bar') return g.stats.barServed || 0;
    if (kind === 'gym') return g.stats.gymUsed || 0;
    if (kind === 'dancehall') return g.stats.dancehallUsed || 0;
    if (kind === 'skylounge') return g.stats.skyloungeUsed || 0;
    return 0;
  }
  function questTarget64(kind) {
    if (M64_PRICE[kind] !== undefined) return M64_PRICE[kind];
    try { var pr = window.__HA_M52__ && __HA_M52__.prices && __HA_M52__.prices(); if (pr && pr.sets && pr.sets[kind] !== undefined) return pr.sets[kind]; } catch (e0) {}
    return 0;
  }

  /* ---- 보상 지급 (원자적 · 중복 0) ---- */
  function findStandCell64(z) {
    try {
      if (!z) return null;
      var cells = [];
      for (var y = z.y1; y <= z.y2; y++) for (var x = z.x1; x <= z.x2; x++) {
        if (typeof canWalk === 'function' && canWalk(x, y, null)) cells.push([x, y]);
      }
      if (!cells.length) return null;
      var cx = (z.x1 + z.x2 + 1) / 2, cy = (z.y1 + z.y2 + 1) / 2, best = null, bd = 1e9;
      for (var i = 0; i < cells.length; i++) {
        var d = Math.abs(cells[i][0] + 0.5 - cx) + Math.abs(cells[i][1] + 0.5 - cy);
        if (d < bd) { bd = d; best = cells[i]; }
      }
      return best;
    } catch (e) { return null; }
  }
  function grantRewards64(D) {
    var S = ensure64(); var g = G64();
    if (!S || !g) return null;
    if (S.ledger[D.id]) return S.ledger[D.id];
    var rec = { at: now64(), day: g.day || 1, roles: [], staffIds: [], skipped: [], names: [], legacy: false };
    var z = validZoneOfKind(D.kind);
    for (var i = 0; i < D.reward.length; i++) {
      var rw = D.reward[i];
      /* 이미 그 직군이 있으면 중복 지급하지 않는다 (원장에 기록하고 넘어감) */
      if (staffN64(rw.role) >= 1) { rec.skipped.push(rw.role); M64.stats.skippedRoles++; continue; }
      var s = null;
      try { s = (typeof createStaff === 'function') ? createStaff(rw.role, { silent: true, skill: 4 }) : null; } catch (eCS) { s = null; }
      if (!s) { rec.skipped.push(rw.role); continue; }
      s.m64Reward = D.id; s.m64RewardRole = rw.role;
      /* 시설 앞/안에 서서 일하게 — 시설 중앙 통로 칸 */
      var sc = findStandCell64(z);
      if (sc) { s.x = sc[0]; s.y = sc[1]; s.path = []; s.state = 'idle'; }
      if (typeof z === 'object' && z && typeof z.floorId === 'number') s.floor = z.floorId | 0;
      /* 합류 첫 인사 — 유일하게 허용되는 텍스트 말풍선(이름표+한 줄 인사) */
      s.nick = rw.label.replace(/\s*\d+명/, '');
      s.bubble = rw.line; s.bubbleT = 9; s.m64Essential = true;
      rec.roles.push(rw.role); rec.staffIds.push(s.id); rec.names.push(rw.label);
      M64.stats.rewards++;
    }
    /* 5F 완공 보너스 */
    if (D.id === 'q_skylounge') {
      try { g.cash += 300; g.daily.rev.m64bonus = (g.daily.rev.m64bonus || 0) + 300; rec.bonus = 300; } catch (eB) {}
    }
    S.ledger[D.id] = rec;
    try { if (typeof bumpTopology === 'function') bumpTopology(); } catch (eBT) {}
    save64();
    return rec;
  }

  /* ---- 퀘스트 엔진 (상태 전이) ---- */
  function m64QuestTick(forceNow) {
    try {
      try { m64SyncFacilityTypes(); } catch (eS1) {}
      var g = G64(); var S = ensure64();
      if (!g || !S) return;
      if (!g.tiles) return;
      /* M6.6.5 [P1-2] — 구 세이브(legacy) 판정을 엄격히 분리:
         퀘스트 엔진이 한 번도 상태를 남기지 않은 세이브에서 이미 퀘스트 시설이 지어져 있을 때만 legacySave.
         신규 게임(M6.6.4+)은 퀘스트 상태가 쌓이므로, 시설을 퀘스트보다 먼저 지었어도 퀘스트 도달 시 무료 직원을 1회 지급한다. */
      var isLegacySave = !!S.legacySave;
      if (!isLegacySave) {
        var qKeys0 = 0;
        for (var qk0 in S.quests) { if (Object.prototype.hasOwnProperty.call(S.quests, qk0)) qKeys0++; }
        if (qKeys0 === 0) {
          for (var lq0 = 0; lq0 < QUESTS.length; lq0++) {
            if (validZoneOfKind(QUESTS[lq0].kind)) { isLegacySave = true; S.legacySave = true; break; }
          }
        }
      }
      for (var i = 0; i < QUESTS.length; i++) {
        var D = QUESTS[i];
        var st = S.quests[D.id];
        if (!st) st = S.quests[D.id] = { state: 'locked' };
        if (st.state === 'done') continue;
        var z = validZoneOfKind(D.kind);
        if (st.state === 'locked') {
          if (z) {
            if (isLegacySave) {
              /* 구 세이브 호환: 이미 지어져 있으면 보상 없이 완료 처리(다음 퀘스트로 자연 연계) */
              st.state = 'done'; st.legacyDone = true; st.doneAt = now64();
              S.ledger[D.id] = { legacy: true, skippedAll: true, at: now64(), day: g.day || 1 };
              M64.stats.legacySkip++;
              continue;
            }
            /* M6.6.5 [P1-2] 신규 게임: 퀘스트보다 먼저 지은 시설도 퀘스트 도달 시 무료 직원 보상 1회 지급.
               원장(S.ledger)으로 중복 지급 차단 → 아래 built 판정으로 이어져 첫 손님 응대 후 done. */
            st.state = 'built'; st.builtAt = now64(); st.used0 = servedCount64(D.kind); st.prebuilt = true;
            var recPre = grantRewards64(D);
            M64.stats.prebuiltRewards++;
            if (recPre && recPre.roles && recPre.roles.length) toast64('🎁 ' + D.rewardTxt);
            save64();
            /* 아래 built 블록에서 cur > used0 판정 (used0 = 현재 서비스 수 → 다음 손님 응대 시 done) */
          } else {
            var canOpen = false;
            if (i === 0) canOpen = (rooms1FValid64() >= 4);
            else { var prev = S.quests[QUESTS[i - 1].id]; canOpen = !!(prev && prev.state === 'done'); }
            if (D.needFloor >= 0) canOpen = canOpen && floorUnlocked64(D.needFloor);
            if (canOpen) {
              st.state = 'open'; st.openedAt = now64(); st.prompted = false;
              M64.stats.questOpens++;
              S.pendingPopup = D.id;
            }
            break;
          }
        }
        if (st.state === 'open') {
          if (z) {
            st.state = 'built'; st.builtAt = now64(); st.used0 = servedCount64(D.kind);
            grantRewards64(D);
            save64();
          } else break;
        }
        if (st.state === 'built') {
          if (!z) { st.state = 'open'; st.used0 = null; break; }   /* 철거 시 다시 열림 (원장은 유지 → 재지급 0) */
          var cur = servedCount64(D.kind);
          if (cur > (st.used0 || 0)) {
            st.state = 'done'; st.doneAt = now64(); M64.stats.questDones++;
            toast64('🎉 ' + D.emoji + ' ' + D.qname + ' 첫 손님 응대 완료!');
            save64();
            continue;   /* 다음 퀘스트 즉시 판정 */
          }
          break;
        }
      }
      /* 대기 중인 팝업을 띄운다 — M6.6.1: 모달이 닫혀 있으면 즉시, 다른 모달이 떠 있으면 짧게 재시도 후 표시 */
      if (S.pendingPopup) {
        var Dp = questById(S.pendingPopup);
        var stp = Dp ? S.quests[Dp.id] : null;
        if (Dp && stp && stp.state === 'open' && !stp.prompted) {
          if (!m64ModalBusy()) { m64OpenQuestPopup(Dp); }
          else if (!M64._popupTimer) {
            var _m64Ptries = 0;
            var _m64Pfire = function () {
              try {
                var S2 = ensure64(); var Dp2 = questById(S2 && S2.pendingPopup); var stp2 = Dp2 ? S2.quests[Dp2.id] : null;
                if (!(Dp2 && stp2 && stp2.state === 'open' && !stp2.prompted)) { M64._popupTimer = null; return; }
                if (m64ModalBusy() && _m64Ptries < 25) { _m64Ptries++; M64._popupTimer = setTimeout(_m64Pfire, 40); return; }
                M64._popupTimer = null;
                if (!m64ModalBusy()) m64OpenQuestPopup(Dp2);
              } catch (ePt) { M64._popupTimer = null; }
            };
            M64._popupTimer = setTimeout(_m64Pfire, 40);
          }
        } else S.pendingPopup = null;
      }
      /* 진행 중 퀘스트 시설의 해금 단계 완화 (퀘스트가 열려 있으면 바로 지을 수 있게) */
      for (var qi = 0; qi < QUESTS.length; qi++) {
        var Dq = QUESTS[qi], stq = S.quests[Dq.id];
        if (stq && (stq.state === 'open' || stq.state === 'built') && ZONE_TYPES[Dq.kind] && ZONE_TYPES[Dq.kind].unlockStage > 1 && stq.state === 'open') {
          ZONE_TYPES[Dq.kind].unlockStage = 1;
        }
      }
    } catch (e) { M64.stats.errors++; }
  }

  /* ======================================================================
   * 4) 퀘스트 UI (진행바 + [지금 짓기]/[나중에] 팝업 · 칩 · 클릭)
   * ====================================================================== */
  function inject64Style() {
    try {
      if (document.getElementById('m64Style')) return;
      var st = document.createElement('style'); st.id = 'm64Style';
      st.textContent = '' +
        '.m64q{padding:2px 2px 4px;font-size:12px;line-height:1.5;color:#3d2f22}' +
        '.m64q-badge{display:inline-block;background:#ffe9b8;color:#7a4a12;border-radius:10px;padding:1px 8px;font-size:10.5px;font-weight:700;margin-bottom:4px}' +
        '.m64q-title{font-size:15px;font-weight:800;margin:2px 0 4px;color:#2f2216}' +
        '.m64q-sub{margin:0 0 8px;font-size:11.5px;color:#6a5946}' +
        '.m64q-reward{background:#fff6dc;border:1px solid #f0c36b;border-radius:10px;padding:7px 9px;font-size:12px;margin-bottom:4px}' +
        '.m64q-note{margin:0 0 8px;font-size:10.5px;color:#857257}' +
        '.m64q-prog-txt{font-size:11.5px;font-weight:700;margin-bottom:3px}' +
        '.m64q-bar{height:10px;border-radius:6px;background:#efe2cc;overflow:hidden;margin-bottom:10px}' +
        '.m64q-bar i{display:block;height:100%;background:linear-gradient(90deg,#f7b955,#f08a3c);border-radius:6px}' +
        '.m64q-acts{display:flex;gap:6px}' +
        '.m64q-acts button{flex:1;min-height:38px;border-radius:11px;border:none;font-weight:800;font-size:12.5px;cursor:pointer}' +
        '.m64q-go{background:#f0a03c;color:#fff;box-shadow:0 3px 0 #c87c20}' +
        '.m64q-go[disabled]{background:#d9cdbb;box-shadow:0 3px 0 #b8ab97;color:#fff}' +
        '.m64q-later{background:#f3ead9;color:#6b5a44;border:1px solid #d9c7a6 !important}' +
        'body.m63-simple #m62GoalChip[data-m64quest="1"]{pointer-events:auto;cursor:pointer;box-shadow:0 0 0 1.5px #f0a03c inset}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { M64.stats.errors++; }
  }
  function m64ModalBusy() {
    try {
      var mb = document.getElementById('modalBg');
      if (mb && (mb.classList.contains('show') || (mb.style && mb.style.display === 'flex' && !mb.classList.contains('hidden')))) return true;
      /* M6.6.1 — 타이틀(인트로) 위로 퀘스트 팝업이 겹쳐 뜨지 않게: 인트로가 열려 있으면 대기 */
      try { if (window.__HA_M34__ && typeof __HA_M34__.isIntroOpen === 'function' && __HA_M34__.isIntroOpen()) return true; } catch (eM34) {}
      var ip = document.getElementById('inspectPanel'); if (ip && ip.classList.contains('show')) return false;
      if (typeof modalOpen === 'function') { try { if (modalOpen()) return true; } catch (e0) {} }
    } catch (e) {}
    return false;
  }
  function m64OpenQuestPopup(D) {
    try {
      var g = G64(); var S = ensure64(); if (!g || !S) return false;
      var st = S.quests[D.id]; if (!st) return false;
      var tgt = questTarget64(D.kind);
      var cash = Math.floor(g.cash || 0);
      var pct = tgt > 0 ? Math.max(0, Math.min(100, Math.round(cash / tgt * 100))) : 100;
      var canGo = (cash >= tgt);
      /* M6.6.1 [뮤즈 #547 P2] 방4(레스토랑) 팝업 보상 중복 표기 제거 — rewardTxt 에 이미 있는 항목은 반복하지 않음 */
      var frag = D.reward.filter(function (r) { return String(D.rewardTxt || '').indexOf(r.label) === -1; }).map(function (r) { return '· ' + r.label; }).join('<br>');
      var html = '<div class="m64q">' +
        '<span class="m64q-badge">✨ 새 시설 퀘스트</span>' +
        '<div class="m64q-title">' + D.emoji + ' ' + esc64(D.title) + '</div>' +
        '<p class="m64q-sub">' + esc64(D.sub) + '</p>' +
        '<div class="m64q-reward">🎁 완공 보상: <b>' + esc64(D.rewardTxt) + '</b>' + (frag ? '<br>' + frag : '') + '</div>' +
        '<p class="m64q-note">계약비는 호텔이 낼게요 · 일당은 내일부터 나가요</p>' +
        '<div class="m64q-prog-txt">보유 <b>' + num64(cash) + '원</b> · 짓기 <b>' + num64(tgt) + '원</b></div>' +
        '<div class="m64q-bar"><i style="width:' + pct + '%"></i></div>' +
        '<div class="m64q-acts">' +
        '<button type="button" class="m64q-go" data-m64qgo="1"' + (canGo ? '' : ' disabled') + '>' + (canGo ? ('🏗️ 지금 짓기 (' + num64(tgt) + '원)') : ('모으는 중 ' + pct + '%')) + '</button>' +
        '<button type="button" class="m64q-later" data-m64qlater="1">나중에</button>' +
        '</div></div>';
      st.prompted = true; S.pendingPopup = null; M64.stats.popups++;
      if (typeof openModal === 'function') {
        openModal('🎯 시설 퀘스트 — ' + D.qname, html, function (body) {
          try {
            var go = body.querySelector('[data-m64qgo]');
            if (go) go.addEventListener('click', function (ev) {
              try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {}
              var g2 = G64();
              if (!g2 || g2.cash < questTarget64(D.kind)) { toast64('💰 아직 모으는 중이에요 (' + num64(g2 ? g2.cash : 0) + '원 / ' + num64(questTarget64(D.kind)) + '원)'); return; }
              try { closeModal(); } catch (e1) {}
              setTimeout(function () { m64StartBuild(D); }, 80);
            });
            var lt = body.querySelector('[data-m64qlater]');
            if (lt) lt.addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {} try { closeModal(); } catch (e1) {} toast64('🎯 퀘스트는 목표 칩에 남아 있어요 — 돈이 모이면 다시 눌러요'); });
          } catch (eB) {}
        });
        M64._popupOpen = true;
        return true;
      }
      return false;
    } catch (e) { M64.stats.errors++; return false; }
  }
  /* [지금 짓기] → 해당 층으로 이동해 시설 확정 모달 열기 (실패 시 다른 층도 시도) */
  function m64StartBuild(D) {
    try {
      var M = m61();
      var order = [];
      if (D.floor >= 0 && floorUnlocked64(D.floor)) order.push(D.floor);
      var cur0 = (typeof floorNow === 'function') ? floorNow() : 0;
      if (order.indexOf(cur0) === -1) order.push(cur0);
      for (var f = 0; f < 5; f++) if (order.indexOf(f) === -1 && floorUnlocked64(f)) order.push(f);
      for (var i = 0; i < order.length; i++) {
        var fl = order[i];
        try { if (M && M.switchFloor) M.switchFloor(fl, { force: true }); } catch (e0) {}
        var ok = false;
        try { ok = (window.__HA_M63__ && __HA_M63__.openFacilityConfirm) ? window.__HA_M63__.openFacilityConfirm(D.kind) : false; } catch (e1) { ok = false; }
        if (ok) return true;
      }
      if (D.floor >= 0 && !floorUnlocked64(D.floor)) toast64('🔓 ' + (D.floor + 1) + 'F를 먼저 열면 추천 자리에 바로 지을 수 있어요!');
      else toast64('🏗️ 지금은 지을 자리가 없어요 — 복도·층을 조금 넓혀 주세요');
      return false;
    } catch (e) { M64.stats.errors++; return false; }
  }

  /* 목표 칩 문구 훅 (m62NextGoal 최상단에서 호출) */
  function goalText64() {
    try {
      var g = G64(); var S = ensure64(); if (!g || !S) return null;
      /* 고장 알림은 퀘스트 칩보다 우선 — 수리 목표(m62)로 넘긴다 */
      try { if (window.__HA_M63__ && typeof window.__HA_M63__.brokenAll === 'function' && window.__HA_M63__.brokenAll().length > 0) return null; } catch (eBk64) {}
      for (var i = 0; i < QUESTS.length; i++) {
        var D = QUESTS[i], st = S.quests[D.id];
        if (!st) continue;
        if (st.state === 'open') {
          var tgt = questTarget64(D.kind), cash = Math.floor(g.cash || 0);
          if (cash >= tgt) return D.emoji + ' ' + D.qname + ' 짓기 — 완공 보상 ' + D.reward[0].label + ' 무료!';
          return D.emoji + ' ' + D.qname + ' 짓기 — ' + num64(cash) + '원 / ' + num64(tgt) + '원 모으기';
        }
        if (st.state === 'built') return D.emoji + ' ' + D.qname + ' 첫 손님 맞이하기';
      }
    } catch (e) {}
    return null;
  }
  function syncChipAttr64() {
    try {
      var chip = document.getElementById('m62GoalChip');
      if (!chip) return;
      var gt = goalText64();
      var on = gt && /짓기|맞이하기/.test(gt) ? '1' : '';
      if (chip.getAttribute('data-m64quest') !== on) chip.setAttribute('data-m64quest', on);
    } catch (e) {}
  }
  document.addEventListener('click', function (ev) {
    try {
      var t = ev && ev.target; if (!t || !t.closest) return;
      if (t.closest('#m62GoalChip') && t.closest('#m62GoalChip').getAttribute('data-m64quest') === '1') {
        var S = ensure64(); if (!S) return;
        for (var i = 0; i < QUESTS.length; i++) {
          var D = QUESTS[i], st = S.quests[D.id];
          if (st && (st.state === 'open' || st.state === 'built')) {
            ev.preventDefault(); ev.stopPropagation();
            if (st.state === 'open') m64OpenQuestPopup(D);
            else toast64('🧑‍🍳 ' + D.emoji + ' ' + D.qname + '에 첫 손님이 오길 기다리고 있어요!');
            return;
          }
        }
      }
    } catch (e) {}
  }, true);

  /* m63 시설 설치 확정/실패 후 훅 */
  function onAfterSuccess64(kind, zone) {
    try { m64QuestTick(true); syncChipAttr64(); } catch (e) { M64.stats.errors++; }
    /* M6.6.1 — 완공 직후 퀘스트 판정이 한 박자 늦게 갱신되더라도 팝업이 250ms 안에 뜨도록 짧은 재판정 */
    try { setTimeout(function () { try { m64QuestTick(true); syncChipAttr64(); } catch (e1) {} }, 30); } catch (e0) {}
    try { setTimeout(function () { try { m64QuestTick(true); syncChipAttr64(); } catch (e2) {} }, 90); } catch (e3) {}
  }
  /* m63 견적 훅 — 퀘스트 보상 대기 중이면 인력 계약비 0원(무료 합류) 표기 */
  function adjustQuote64(kind, outQ, rect) {
    try {
      if (!outQ || !outQ.ok) return;
      var S = ensure64(); if (!S) return;
      var D = questByKind(kind); if (!D) return;
      var st = S.quests[D.id];
      if (!st || st.state !== 'open' || S.ledger[D.id]) return;
      var waived = 0;
      if (outQ.staff) for (var i = 0; i < outQ.staff.length; i++) waived += outQ.staff[i].cost || 0;
      outQ.staff = [];
      outQ.staffTotal = 0;
      outQ.grand = outQ.total;
      outQ.waived = waived;
      outQ.rewardTxt = D.rewardTxt;
      outQ.grandTxt = '총 설치비 ' + num64(outQ.total) + '원 · ' + D.rewardTxt + ' (계약비 0원 면제)';
      M64.stats.quoteWaives++;
    } catch (e) { M64.stats.errors++; }
  }

  /* ======================================================================
   * 5) 전 시설 전담 직원 효과 (셀프서비스 시설 만족도·팁·청결 + 리뷰)
   * ====================================================================== */
  var FAC_REVIEWS = {
    gym: ['헬스장이 깨끗하고 관리도 잘 되어 있어요!', '아침 운동하고 개운하게 하루를 시작했어요!', '기구가 정리정돈되어 있어서 쓰기 편했어요.'],
    dancehall: ['댄스홀에서 신나게 춤추고 왔어요! 밤이 반짝였어요 ✨', 'DJ 음악에 맞춰 다 같이 춤추니 여행이 꿈같아요!', '미러볼 아래에서 한 곡, 최고의 밤이었어요!'],
    skylounge: ['구름 위에서 본 노을과 야경이 정말 최고였어요!', '스카이라운지 한 잔, 별을 보며 마신 여행 최고의 밤!', '별똥별이 쏟아지는 창가 자리, 꼭 다시 오고 싶어요.']
  };
  var FAC_REVIEW_CD = { gym: 0, dancehall: 0, skylounge: 0 };
  function pushFacilityReview64(z, g, bonusTxt) {
    try {
      var G2 = G64(); if (!G2 || !z) return;
      var t = now64();
      if (t - (FAC_REVIEW_CD[z.type] || 0) < 6) return;
      if (Math.random() > 0.45) return;
      FAC_REVIEW_CD[z.type] = t;
      if (!G2.reviews) G2.reviews = [];
      if (G2.reviews.length > 70) return;
      var lines = FAC_REVIEWS[z.type]; if (!lines || !lines.length) return;
      var txt = lines[Math.floor(Math.random() * lines.length)];
      var nm = (g && g.name) ? g.name : '손님';
      G2.reviews.push({ id: 'r_m64_' + (++G2.seq), guestName: nm, kindId: g && g.kindId, stars: 5, text: txt, mood: 'good',
        facility: z.type, facilityName: ZONE_TYPES[z.type] ? ZONE_TYPES[z.type].name : z.type,
        at: G2.day || 1, day: G2.day || 1, converted: false, m64bonus: bonusTxt || '' });
      if (typeof hookToast === 'function' && false) hookToast(txt);
    } catch (e) {}
  }
  function onServiceUse64(g, z, inst, fee) {
    try {
      if (!z) return;
      var role = z.type === 'gym' ? 'gymkeeper' : z.type === 'dancehall' ? 'dj' : z.type === 'skylounge' ? 'loungemgr' : null;
      if (!role || staffN64(role) < 1) return;
      var sat = z.type === 'gym' ? 4 : 8;
      var rate = z.type === 'gym' ? 0.15 : z.type === 'dancehall' ? 0.25 : 0.20;
      var bonus = Math.max(1, Math.round((fee || 0) * rate));
      var txt = z.type === 'gym' ? '🧹 관리 직원 덕분에 쾌적해요!' : z.type === 'dancehall' ? '🪩 DJ 호스트와 신나는 한 곡!' : '🌇 라운지 매니저의 특별 응대!';
      if (g) { g.satisfaction = Math.min(100, (g.satisfaction || 0) + sat); g.paid = (g.paid || 0) + bonus; }
      try { if (typeof addRevenue === 'function') addRevenue(z.type === 'gym' ? 'gym' : z.type, bonus); } catch (eAR) {}
      try { if (typeof addFloat === 'function' && g) addFloat((g.x + 0.5) * TILE, g.y * TILE, '+' + bonus + '원 ' + txt, '#2f9e7f'); } catch (eF) {}
      if (z.type === 'gym') { try { z.clean = Math.min(100, (z.clean || 100) + 6); } catch (eC) {} }
      M64.stats.bonusPays++;
      M64._lastBonus = { at: Date.now(), type: z.type, role: role, fee: fee || 0, bonus: bonus, sat: sat, gid: g ? g.id : null };
      pushFacilityReview64(z, g, txt);
      /* 시설 직원이 일하는 모습: 살짝 기쁨 아이콘 */
      var stList = G64().staff || [];
      for (var i = 0; i < stList.length; i++) if (stList[i] && stList[i].role === role) { pushEmote64('staff', stList[i].id, z.type === 'gym' ? '💖' : '😄', 1.8); break; }
      save64();
    } catch (e) { M64.stats.errors++; }
  }
  /* 바텐더 — 바 서빙 잡음은 바텐더가 맡고 팁 보너스 */
  try {
    var __m64PrevEnqueue = enqueueJob;
    enqueueJob = function (kind, targetUid, zoneId, extra) {
      var j = __m64PrevEnqueue.apply(this, arguments);
      try {
        if (j && kind === 'serve' && j.requiredRole === 'server' && staffN64('bartender') >= 1) {
          var z = zoneId ? zoneById(zoneId) : null;
          if (z && z.type === 'bar') j.requiredRole = 'bartender';
        }
      } catch (e0) {}
      return j;
    };
  } catch (eEJ64) {}
  try {
    var __m64PrevAddRevenue = addRevenue;
    addRevenue = function (src, amt) {
      var r = __m64PrevAddRevenue.apply(this, arguments);
      try {
        if (src === 'bar' && amt > 0 && staffN64('bartender') >= 1 && G && G.daily && G.daily.rev) {
          var bonus = Math.max(1, Math.round(amt * 0.15));
          /* M6.5 [GPT #545 P2] 바 보너스 잔액 미반영 수정 — 장부·통계와 함께 실제 G.cash 에도 가산 */
          G.cash = Math.round((G.cash + bonus) * 100) / 100;
          G.daily.rev.bar += bonus;
          if (G.stats) G.stats.totalRevenue = (G.stats.totalRevenue || 0) + bonus;
          M64.stats.bonusPays++;
          M64._lastBonus = { at: Date.now(), type: 'bar', role: 'bartender', fee: amt, bonus: bonus, sat: 4, gid: null };
        }
      } catch (e1) {}
      return r;
    };
  } catch (eAR64) {}

  /* ======================================================================
   * 6) 2~5F 기본 중앙 복도 자동 확장 (1F 와 같은 깔끔한 복도 4..19 × 7..8)
   *   [동명님 #13856] — 기존 세이브의 지어진 구역·가구는 절대 덮지 않고 빈 칸만 안전하게 연장
   * ====================================================================== */
  var M64_COR = { x1: 4, y1: 7, x2: 19, y2: 8 };
  function ensureTopCorridor64(f) {
    try {
      try { m64SyncFacilityTypes(); } catch (eS0) {}
      var M = m61();
      if (!M || !M.ready || !M.ready() || !M.__M) return null;
      var MM = M.__M; var fl = MM.floors && MM.floors[f];
      if (!fl || !fl.unlocked || !fl.tiles || !fl.tiles.length) return null;
      var rows = fl.tiles.length, cols = fl.tiles[0].length;
      var zs = fl.zones || [];
      var corZ = null, hasFull = false;
      for (var zi = 0; zi < zs.length; zi++) {
        var z0 = zs[zi];
        if (z0 && z0.type === 'corridor') {
          if (!corZ || (z0.m62landing && !corZ.m62landing)) corZ = z0;
          if (z0.x1 <= M64_COR.x1 && z0.x2 >= M64_COR.x2 && z0.y1 <= M64_COR.y1 && z0.y2 >= M64_COR.y2) hasFull = true;
        }
      }
      if (hasFull) return { already: true, f: f };
      /* 막힌 칸 지도 (다른 구역 · 가구 · 벽 · 문 · 도로) */
      var zm = {}, im = {};
      for (var zi2 = 0; zi2 < zs.length; zi2++) {
        var zz = zs[zi2]; if (!zz || zz.type === 'corridor') continue;
        for (var ci = 0; ci < ffCells64(zz).length; ci++) zm[ffCells64(zz)[ci][0] + ',' + ffCells64(zz)[ci][1]] = 1;
      }
      for (var ii = 0; ii < (fl.instances || []).length; ii++) { var it = fl.instances[ii]; if (it) im[it.x + ',' + it.y] = 1; }
      function freeCell(x, y) {
        if (x < 0 || y < 0 || x >= cols || y >= rows) return false;
        if (zm[x + ',' + y] || im[x + ',' + y]) return false;
        var t = fl.tiles[y][x]; if (!t) return false;
        if (t.floor === 'road') return false;
        if (t.door) return false;
        /* 랜딩(작은 5×2 복도)의 빈 테두리 벽은 중앙 복도로 이어 붙일 때 길로 바꾼다 (유료 벽 pw 는 보존) */
        if (t.wall && (t.pw || !corZ || !corZ.m62landing)) return false;
        return true;
      }
      /* M6.7.10 [동명님 #19590 P0] — 자동 복도는 '이미 있는 복도의 같은 줄(y=7..8) 일직선 연장'만 한다.
         · 기존 복도를 다른 자리로 옮기거나 줄이지 않는다 (서·북 땅 확장으로 좌표가 밀려도 그대로 둔다 → 복도가 방 위로 되돌아가던 문제 차단)
         · 복도가 없는 층에는 새 복도를 자동으로 만들지 않는다 (랜딩 복도 · 사용자가 [복도 연장]을 직접 탭할 때만 생긴다) */
      var nl, nr;
      if (corZ) {
        if (corZ.y1 !== 7 || corZ.y2 !== 8) return { already: true, f: f };   /* 다른 줄에 있는 구 세이브 복도는 건드리지 않는다 */
        nl = corZ.x1; nr = corZ.x2;
        for (var x = corZ.x1 - 1; x >= M64_COR.x1; x--) { if (freeCell(x, 7) && freeCell(x, 8)) nl = x; else break; }
        for (var x2 = corZ.x2 + 1; x2 <= M64_COR.x2; x2++) { if (freeCell(x2, 7) && freeCell(x2, 8)) nr = x2; else break; }
        if (nl === corZ.x1 && nr === corZ.x2) return { already: true, f: f };
      } else {
        /* 복도가 없는 빈 층: 중앙 4..19 자리가 통째로 비어 있을 때만 만든다 (구역·가구가 있는 층은 자동 생성 금지) */
        if (fl.zones && fl.zones.length) return null;
        for (var cxk = M64_COR.x1; cxk <= M64_COR.x2; cxk++) { if (!freeCell(cxk, 7) || !freeCell(cxk, 8)) return null; }
        nl = M64_COR.x1; nr = M64_COR.x2;
      }
      var prevCtx = (typeof M.activeFloor === 'function') ? M.activeFloor() : 0;
      try { if (M.useFloor) M.useFloor(f); } catch (eUF) {}
      var zmod = null;
      if (corZ) {
        corZ.x1 = nl; corZ.x2 = nr;   /* y 줄(7..8)은 그대로 · 절대 줄이거나 옮기지 않는다 */
        corZ.cells = ffRectCells64(nl, 7, nr, 8); corZ.area = corZ.cells.length; corZ.m64cor = true;
        zmod = corZ;
      } else {
        zmod = { id: 'z_' + (++G.seq), type: 'corridor', name: '중앙 복도', x1: nl, y1: 7, x2: nr, y2: 8, clean: 100, status: 'invalid',
          reasonCodes: [], grade: 1, comfort: 0, area: (nr - nl + 1) * 2, amenityTags: [], cells: ffRectCells64(nl, 7, nr, 8), m64cor: true, m62landing: false };
        fl.zones.push(zmod);
      }
      for (var cy = 7; cy <= 8; cy++) for (var cx = nl; cx <= nr; cx++) {
        var tt = fl.tiles[cy][cx];
        if (!tt) continue;
        tt.floor = 'carpet'; tt.pf = false; tt.wall = false; tt.door = false; tt.pw = false; tt.pd = false;
      }
      /* 복도 둘레 벽 (빈 칸만 · 기존 문·벽·구역·가구 보존) */
      for (var ry = 6; ry <= 9; ry++) for (var rx = nl - 1; rx <= nr + 1; rx++) {
        if (rx >= nl && rx <= nr && ry >= 7 && ry <= 8) continue;
        if (rx < 0 || ry < 0 || rx >= cols || ry >= rows) continue;
        if (zm[rx + ',' + ry] || im[rx + ',' + ry]) continue;
        var wt = fl.tiles[ry][rx]; if (!wt) continue;
        if (wt.floor === 'road') continue;
        if (wt.wall || wt.door) continue;
        wt.wall = true; wt.pw = false; wt.pd = false;
      }
      try { if (typeof refreshZones === 'function') refreshZones(); } catch (eRZ) {}
      try { if (M.refreshAll) M.refreshAll(); } catch (eRA) {}
      try { if (M.useFloor) M.useFloor(prevCtx); } catch (eRS2) {}   /* 확장 전 보던 층으로 복귀 */
      M64.stats.forceCorr++;
      if (M64.stats.corrFloors.indexOf(f) === -1) M64.stats.corrFloors.push(f);
      M64._lastCorr = { f: f, x1: nl, x2: nr, created: !corZ, at: Date.now() };
      try { if (typeof bumpTopology === 'function') bumpTopology(); } catch (eBT) {}
      try { if (M.railSync) M.railSync(); } catch (eRS) {}
      save64();
      return { f: f, x1: nl, x2: nr, created: !corZ, expanded: true };
    } catch (e) { M64.stats.errors++; return null; }
  }
  /* m61 존은 cells 가 없을 수 있음 → rect 로 계산 */
  function ffCells64(z) {
    if (z && z.cells && z.cells.length) return z.cells;
    return ffRectCells64(z.x1, z.y1, z.x2, z.y2);
  }
  function ffRectCells64(x1, y1, x2, y2) {
    var out = [];
    for (var y = y1; y <= y2; y++) for (var x = x1; x <= x2; x++) out.push([x, y]);
    return out;
  }
  function m64EnsureAllCorridors() {
    try {
      var M = m61(); if (!M || !M.ready || !M.ready()) return;
      for (var f = 1; f < 5; f++) {
        var inf = null; try { inf = M.floor(f); } catch (e0) {}
        if (!inf || !inf.unlocked) continue;
        ensureTopCorridor64(f);
      }
    } catch (e) { M64.stats.errors++; }
  }

  /* ======================================================================
   * 7) 일상 대사 숨김 + 머리 위 감정 아이콘 배지 (💖 💥 🌧️ 💢 😄)
   * ====================================================================== */
  var ICONS64 = ['💖', '💥', '🌧️', '💢', '😄'];
  function pushEmote64(kind, id, icon, dur) {
    try {
      if (ICONS64.indexOf(icon) === -1) return false;
      var e = kind === 'staff' ? staffById64(id) : guestById64(id);
      if (!e) return false;
      if (e.m64Essential && (e.bubbleT || 0) > 0) return false;   /* 첫 인사·경고 텍스트는 덮지 않음 */
      e.bubble = icon; e.bubbleT = dur || 1.6; e.m64Essential = false;
      M64.stats.emotes++;
      return true;
    } catch (e) { return false; }
  }
  function onDailyQuote64(qrec) {
    try {
      if (!qrec) return;
      M64.stats.dailyMuted++;
      var icon = '😄';
      var txt = String(qrec.text || '');
      var lk = qrec.lineKind || '';
      if (lk === 'served' || lk === 'super' || lk === 'extra') icon = '💖';
      else if (lk === 'imp') icon = '🌧️';
      else if (lk === 'fail') icon = '💢';
      else if (/최악|불만|화가|화나|분노|엉망|별로/.test(txt)) icon = '💥';
      else if (/늦|기다|복잡|짜증|밀려/.test(txt)) icon = '💢';
      else if (/아쉬|피곤|우울|잠|빈 방|떠나/.test(txt)) icon = '🌧️';
      else if (/맛있|최고|감사|좋|사랑|행복|예뻐|반짝|고마워/.test(txt)) icon = '💖';
      if (qrec.staffId) pushEmote64('staff', qrec.staffId, icon, 1.9);
      else if (qrec.guestId) pushEmote64('guest', qrec.guestId, icon, 1.9);
      else if (qrec.who === 'kong' || qrec.who === 'chef') {
        /* staffId 없는 요리/콩이 대사 → 해당 역할 직원에게 표시 */
        var g = G64(); if (g && g.staff) for (var i = 0; i < g.staff.length; i++) {
          var s = g.staff[i]; if (s && (s.role === 'chef' || s.role === 'server')) { pushEmote64('staff', s.id, icon, 1.9); break; }
        }
      }
    } catch (e) {}
  }
  /* m3_view speech 필터: 텍스트로 남길 것인지 · 아이콘으로 바꿀 것인지 */
  function classifyBubble64(kind, id, text) {
    try {
      text = String(text || '');
      if (ICONS64.indexOf(text) !== -1) return { keep: false, icon: text };
      var e = (kind === 'staff') ? staffById64(id) : guestById64(id);
      if (e && e.m64Essential) return { keep: true };
      /* 중요 경고만 텍스트 유지 */
      if (/막혔|막힘|고장|결제 오류|프런트 없음|길 막힘|🚫|⛔|⚠|🔧/.test(text)) return { keep: true };
      if (/최악|불만|화가|화나|분노|엉망|별로|😡|🤬/.test(text)) return { keep: false, icon: '💥' };
      if (/⏰|늦어|늦네|기다렸|복잡|붐비|짜증|밀려|시끄/.test(text)) return { keep: false, icon: '💢' };
      if (/😢|빈 방|아쉬|피곤|우울|💤|지쳤|힘들|떠날/.test(text)) return { keep: false, icon: '🌧️' };
      if (/😋|맛있|좋네|감사|최고|사랑|💖|만족|단골|행복|포근|예뻐|반짝|고마워|환대/.test(text)) return { keep: false, icon: '💖' };
      return { keep: false, icon: '😄' };
    } catch (e) { return { keep: true }; }
  }

  /* ======================================================================
   * 8) 게임 틱 (simulate 래핑) — 퀘스트 판정 · 직원 상주 효과 · 감정 아이콘
   * ====================================================================== */
  var m64FaceT = 0;
  function m64GameTick(dt) {
    try {
      var g = G64(); if (!g) return;
      m64QuestTick(false);
      syncChipAttr64();
      /* 첫 인사 텍스트 배지 만료 정리 */
      for (var i = 0; i < (g.staff || []).length; i++) {
        var s = g.staff[i];
        if (s && s.m64Essential && (s.bubbleT || 0) <= 0) { s.m64Essential = false; s.bubble = ''; }
      }
      /* 전담 직원 상주 효과: 시설 청결 유지 + 가끔 감정 아이콘(일하는 모습) */
      m64FaceT += dt;
      if (m64FaceT >= 2.4) {
        m64FaceT = 0;
        var zs = allZoneList64();
        for (var zi = 0; zi < zs.length; zi++) {
          var z = zs[zi]; if (!z) continue;
          var role = z.type === 'gym' ? 'gymkeeper' : z.type === 'dancehall' ? 'dj' : z.type === 'skylounge' ? 'loungemgr' : null;
          if (!role) continue;
          var n = staffN64(role); if (n < 1) continue;
          if (z.status === 'valid' && typeof z.clean === 'number' && z.clean < 100) z.clean = Math.min(100, z.clean + 1.5);
          if (Math.random() < 0.5) {
            for (var si = 0; si < (g.staff || []).length; si++) {
              var stf = g.staff[si];
              if (stf && stf.role === role && !stf.bubbleT) {
                var ic = z.type === 'gym' ? '😄' : z.type === 'dancehall' ? '😄' : '💖';
                pushEmote64('staff', stf.id, ic, 1.6);
                break;
              }
            }
          }
        }
      }
    } catch (e) { M64.stats.errors++; }
  }
  try {
    var __m64PrevSim = simulate;
    simulate = function (dt) {
      var r = __m64PrevSim.apply(this, arguments);
      try {
        var d = (typeof dt === 'number' && isFinite(dt)) ? dt : 0;
        M64._tickAcc += d;
        if (M64._tickAcc >= 0.5) {
          var step = M64._tickAcc; M64._tickAcc = 0;
          m64GameTick(step);
        }
      } catch (e) { M64.stats.errors++; }
      return r;
    };
  } catch (eSM64) {}

  /* m61 해금·층 이동 훅 (window API 래핑 + 주기 점검) */
  function hookM61Api64() {
    try {
      var M = m61(); if (!M || M.__m64Hooked) return;
      M.__m64Hooked = true;
      var __un = M.unlock, __cf = M.confirmUnlock, __sw = M.switchFloor;
      M.unlock = function () {
        var r = __un.apply(this, arguments);
        try { m64EnsureAllCorridors(); } catch (e0) {}
        return r;
      };
      M.confirmUnlock = function () {
        var r = __cf.apply(this, arguments);
        try { m64EnsureAllCorridors(); } catch (e0) {}
        return r;
      };
      M.switchFloor = function (f) {
        var r = __sw.apply(this, arguments);
        try { if (f >= 1) ensureTopCorridor64(f); } catch (e0) {}
        return r;
      };
    } catch (e) {}
  }

  /* ======================================================================
   * 9) 초기화 · 주기 점검 · 공개 API
   * ====================================================================== */
  function m64Boot() {
    try { m64SyncFacilityTypes(); } catch (eST0) {}
    try { inject64Style(); } catch (e0) {}
    try { hookM61Api64(); } catch (e1) {}
    try { m64EnsureAllCorridors(); } catch (e2) {}
    try { m64QuestTick(true); } catch (e3) {}
    try { syncChipAttr64(); } catch (e4) {}
  }
  try { setTimeout(m64Boot, 250); } catch (e) {}
  try {
    M64._corrTimer = setInterval(function () {
      try {
        if (typeof document !== 'undefined' && document.hidden) return;
        hookM61Api64();
        m64EnsureAllCorridors();
        syncChipAttr64();
        var S = ensure64();
        if (S && S.pendingPopup && !m64ModalBusy()) m64QuestTick(false);
      } catch (e) { M64.stats.errors++; }
    }, 320);
  } catch (eIV) {}
  /* 해금 확인 버튼 클릭 직후 동기 보강 */
  document.addEventListener('click', function (ev) {
    try {
      var t = ev && ev.target; if (!t || !t.closest) return;
      if (t.closest('[data-m61confirm]') || t.closest('[data-m61go]') || t.closest('[data-m61unlock]')) {
        setTimeout(function () { try { m64EnsureAllCorridors(); m64QuestTick(false); } catch (e0) {} }, 60);
        setTimeout(function () { try { m64EnsureAllCorridors(); m64QuestTick(false); syncChipAttr64(); } catch (e0) {} }, 260);
      }
    } catch (e) {}
  }, true);

  window.__HA_M64__ = {
    build: B,
    stats: function () { return JSON.parse(JSON.stringify(M64.stats)); },
    resetStats: function () { M64.stats = { questOpens: 0, questDones: 0, rewards: 0, skippedRoles: 0, popups: 0, legacySkip: 0, bonusPays: 0, forceCorr: 0, corrFloors: [], quoteWaives: 0, dailyMuted: 0, emotes: 0, errors: 0, prebuiltRewards: 0 }; return true; },
    quests: function () { var S = ensure64(); return S ? JSON.parse(JSON.stringify(S)) : null; },
    questDefs: function () { return JSON.parse(JSON.stringify(QUESTS)); },
    goalText: goalText64,
    adjustQuote: adjustQuote64,
    onAfterSuccess: onAfterSuccess64,
    onServiceUse: onServiceUse64,
    onDailyQuote: onDailyQuote64,
    classifyBubble: classifyBubble64,
    pushEmote: pushEmote64,
    tick: function () { m64QuestTick(true); return true; },
    openQuestPopup: function (id) { var D = questById(id); return D ? m64OpenQuestPopup(D) : false; },
    startBuild: function (id) { var D = questById(id); return D ? m64StartBuild(D) : false; },
    facilityUnlocked: facilityUnlocked64,
    facilityRoleVisible: m655FacilityRoleVisible,
    hireRoles: m655HireRoles,
    facilityStandCell: m655FacilityStandCell,
    ensureTopCorridors: m64EnsureAllCorridors,
    ensureTopCorridor: ensureTopCorridor64,
    lastBonus: function () { return M64._lastBonus ? JSON.parse(JSON.stringify(M64._lastBonus)) : null; },
    lastCorr: function () { return M64._lastCorr ? JSON.parse(JSON.stringify(M64._lastCorr)) : null; },
    prices: function () { return JSON.parse(JSON.stringify({ dancehall: M64_PRICE.dancehall, skylounge: M64_PRICE.skylounge })); },
    presets: function () { return M64_PRESETS.map(function (p) { return { key: p.key, zone: p.zone, w: p.w, h: p.h, items: p.items.slice(), layout: (p.layout || []).slice() }; }); },
    probe: function () { return { ready: !!(m61() && m61().ready && m61().ready()), rooms1: rooms1FValid64(), zones: allZoneList64().map(function (z) { return z.type + ':' + z.status + ':f' + (z.floorId | 0); }), quests: ensure64() ? ensure64().quests : null }; },
    __M: M64
  };
})();
