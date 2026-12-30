
  /* ==================================================================
   * M4.6 — 완성형 방 세트 기본 배치 · 튜토리얼(기본 1층 완성) ·
   *        설명충 호텔관리인 말풍선/하이라이트 가이드 · 인트로 더블탭 시작
   *  (동명님 2026-12-26 23:05~23:09)
   *   ① 구역 탭 기본 = 완성형 세트 카드(객실 3×3 · 식당 6×3↔3×6 · 바/스파/헬스장 4×3 · 수영장/댄스 4×4 · 로비/백오피스/복도)
   *      · 자유 구역 칠하기는 보조 버튼으로 유지 · ↻ 회전(6×3 ↔ 3×6) · 견적 == 실제 차감
   *      · M4.4 ✕ 삭제/↩ 되돌리기(5초)·철거 100% 환급 호환
   *   ② 새 호텔(고시원 스타터) 튜토리얼 1/5~5/5 → 기본 1층 호텔 완성
   *      1/5 첫 손님 맞이 → 2/5 객실 3×3 세트 → 3/5 복도 확장 → 4/5 식당 세트 → 5/5 첫 업그레이드 → 🎉 기본 1층 호텔 완성!
   *      · 🛎️ 설명충 호텔관리인 말풍선 + 👇 여기! 하이라이트(실제 버튼) + 접기/건너뛰기 + 운영 탭 다시 보기
   *   ③ 인트로(#m34Intro) 빈 배경/타이틀 더블클릭(더블탭) → 최근 호텔 이어하기 / 없으면 새 호텔 즉시 시작
   * ================================================================== */
  try { if (typeof window !== 'undefined') window.__M46_ACTIVE__ = true; } catch (eA46) {}

  /* ---------------- 1) 완성형 세트 프리셋 12종 ---------------- */
  var M46_PRESETS = [
    { key: 'room1', zone: 'room', name: '객실 1★ 세트', short: '객실 1★', emoji: '🛏️', w: 3, h: 3, floor: 'wood',
      items: ['bed_001', 'room_009', 'room_011', 'room_005'], sub: '침대+협탁+조명' },
    { key: 'room2', zone: 'room', name: '객실 2★ 세트', short: '객실 2★', emoji: '🛏️', w: 3, h: 3, floor: 'wood',
      items: ['bed_007', 'room_009', 'room_011', 'room_010', 'room_005'], sub: '원목침대+소품' },
    { key: 'room3', zone: 'room', name: '객실 3★ 세트', short: '객실 3★', emoji: '🛏️', w: 3, h: 3, floor: 'wood',
      items: ['bed_014', 'room_009', 'room_011', 'room_015', 'room_014'], sub: '헤드보드+냉장고' },
    /* M6.6 [동명님 #14695·#14707] — 현실 인테리어: 벽향 1자 배치 제거.
       중앙 통로(y1 전체) · 통로를 사이에 두고 마주보는 테이블((4,0)↔(4,2)) · 남쪽 오픈 주방 카운터(RES03) + 화구·냉장고·식기선반.
       문 앞 칸은 프리셋 견적이 자동으로 비워 둔다. */
    { key: 'restaurant', zone: 'restaurant', name: '레스토랑 세트', short: '레스토랑', emoji: '🍽️', w: 6, h: 3, floor: 'marble',
      items: ['RES03', 'RES04', 'RES05', 'RES01', 'RES01', 'RES01', 'RES01', 'RES07'], sub: '중앙 통로 + 마주보는 테이블 + 오픈 카운터',
      layout: [['RES03', 0, 2, 0], ['RES04', 2, 2, 0], ['RES05', 3, 2, 0], ['RES07', 5, 2, 0], ['RES01', 0, 0, 0], ['RES01', 1, 0, 0], ['RES01', 4, 0, 0], ['RES01', 4, 2, 0]],
      m46Rotates: true },
    { key: 'bar', zone: 'bar', name: '바 세트', short: '바', emoji: '🍸', w: 5, h: 3, floor: 'carpet',
      items: ['BAR01', 'BAR02', 'BAR02', 'BAR03', 'BAR05'], sub: '오픈 바 카운터 + 스툴',
      /* M6.6 — 중앙 오픈 바 카운터((1,1)~(2,1)) + 카운터를 바라보는 스툴 2개((1,2),(2,2)) + 벽면 술선반·네온사인 */
      layout: [['BAR01', 1, 1, 0], ['BAR02', 1, 2, 0], ['BAR02', 2, 2, 0], ['BAR03', 4, 0, 3], ['BAR05', 4, 1, 3]] },
    { key: 'spa', zone: 'spa', name: '스파 세트', short: '스파', emoji: '♨️', w: 4, h: 3, floor: 'spa',
      items: ['SPA02', 'SPA04', 'SPA05', 'SPA06', 'SPA07'], sub: '족욕탕+휴식' },
    { key: 'gym', zone: 'gym', name: '헬스장 세트', short: '헬스장', emoji: '🏋️', w: 4, h: 3, floor: 'wood',
      items: ['GYM02', 'GYM04', 'GYM05', 'GYM06', 'GYM07'], sub: '중앙 스트레칭 매트 + 기구',
      /* M6.6 — 벽 보고 운동 나열 금지: 가운데 스트레칭 매트((1,1)~(1,2)) · 사이클은 창가 모서리에서 중앙 응시 · 거울벽은 동쪽 벽 */
      layout: [['GYM02', 0, 0, 1], ['GYM04', 1, 1, 0], ['GYM05', 3, 0, 1], ['GYM06', 0, 1, 0], ['GYM07', 0, 2, 0]] },
    { key: 'pool', zone: 'pool', name: '수영장 세트', short: '수영장', emoji: '🏊', w: 4, h: 4, floor: 'spa',
      items: ['POL01', 'POL03', 'SPA06', 'SPA07'], sub: '파도풀+휴게' },
    { key: 'dance', zone: 'dance', name: '댄스 스테이지 세트', short: '댄스', emoji: '🕺', w: 4, h: 4, floor: 'carpet',
      items: ['DAN01', 'DAN02', 'DAN03', 'COM04'], sub: '무대+플로어+DJ' },
    { key: 'lobby', zone: 'lobby', name: '로비 세트', short: '로비', emoji: '🛎️', w: 4, h: 3, floor: 'marble',
      items: ['LOB01', 'LOB03', 'LOB06', 'LOB05'], sub: '프런트+소파+화분' },
    { key: 'backoffice', zone: 'backoffice', name: '백오피스 세트', short: '백오피스', emoji: '🗂️', w: 3, h: 2, floor: 'wood',
      items: ['COM04'], sub: '자판기+휴게' },
    { key: 'corridor', zone: 'corridor', name: '복도 세트', short: '복도', emoji: '🚪', w: 5, h: 2, floor: 'carpet',
      items: [], sub: '이동 +20%' }
  ];
  var M46_BY_KEY = {};
  (function m46IndexPresets() { for (var i = 0; i < M46_PRESETS.length; i++) M46_BY_KEY[M46_PRESETS[i].key] = M46_PRESETS[i]; })();

  function m46Esc(v) { return (typeof esc === 'function') ? esc(v) : String(v === null || v === undefined ? '' : v); }
  function m46State() {
    if (!G) return { skipped: false, folded: false, upgraded: false, serverGift: false, done: false, celebrated: false };
    if (!G.m46 || typeof G.m46 !== 'object') G.m46 = {};
    var s = G.m46;
    if (typeof s.skipped !== 'boolean') s.skipped = false;
    if (typeof s.folded !== 'boolean') s.folded = false;
    if (typeof s.upgraded !== 'boolean') s.upgraded = false;
    if (typeof s.serverGift !== 'boolean') s.serverGift = false;
    if (typeof s.done !== 'boolean') s.done = false;
    if (typeof s.celebrated !== 'boolean') s.celebrated = false;
    return s;
  }
  function m46Save() { try { saveState(true); } catch (e) {} }

  /* ---------------- 2) 프리셋 설치 + 회전(6×3 ↔ 3×6) + 바 확장 ---------------- */
  var m46PresetRot = false;
  (function m46InstallPresets() {
    try {
      if (typeof M43_PRESETS === 'undefined') return;
      M43_PRESETS.length = 0;
      for (var k in M43_PRESET_BY_KEY) { try { delete M43_PRESET_BY_KEY[k]; } catch (e0) {} }
      for (var i = 0; i < M46_PRESETS.length; i++) {
        M43_PRESETS.push(M46_PRESETS[i]);
        M43_PRESET_BY_KEY[M46_PRESETS[i].key] = M46_PRESETS[i];
      }
    } catch (e) {}
  })();
  /* M6.6 — 회전(6×3 ↔ 3×6) 시 고정 layout 좌표도 90° 시계회전: (x,y)->(H-1-y, x), rot+1 */
  function m46RotLayout(p) {
    if (!p || !p.layout || !p.layout.length) return null;
    var H = p.h, out = [];
    try {
      for (var i = 0; i < p.layout.length; i++) {
        var L = p.layout[i];
        var def = (typeof ITEM_BY_ID !== 'undefined' && ITEM_BY_ID) ? ITEM_BY_ID[L[0]] : null;
        if (!def) return null;
        var cs = footprintWorld(def, L[3] || 0, L[1], L[2]);
        var minX = 1e9, maxY = -1e9;
        for (var c = 0; c < cs.length; c++) {
          if (cs[c][0] < minX) minX = cs[c][0];
          if (cs[c][1] > maxY) maxY = cs[c][1];
        }
        out.push([L[0], (H - 1) - maxY, minX, ((L[3] || 0) + 1) % 4]);
      }
    } catch (eR) { return null; }
    return out;
  }
  function m46RotClone(p) {
    var lay = m46RotLayout(p);
    var o = { key: p.key, zone: p.zone, name: p.name, short: p.short, emoji: p.emoji, w: p.h, h: p.w, floor: p.floor,
      items: p.items.slice(), sub: p.sub, m46Rotates: true, m46Rot: true, rotated: true, origW: p.w, origH: p.h };
    if (lay && lay.length) o.layout = lay;
    return o;
  }
  function m46Oriented(p, rotated) { return rotated ? m46RotClone(p) : p; }
  function m46RectOf(x1, y1, p) { return { x1: x1, y1: y1, x2: x1 + p.w - 1, y2: y1 + p.h - 1 }; }

  var _m46OrigStartPreset = (typeof m43StartPreset === 'function') ? m43StartPreset : null;
  if (_m46OrigStartPreset) {
    m43StartPreset = function (key) {
      var base = M46_BY_KEY[key] || M43_PRESET_BY_KEY[key];
      if (!base) { return _m46OrigStartPreset(key); }
      if (!base.m46Rotates) {
        m46PresetRot = false;
        return _m46OrigStartPreset(key);
      }
      var pick = m46ChooseBest(key);
      var use = pick.rotated ? m46RotClone(base) : base, rot = !!pick.rotated;
      var prev = M43_PRESET_BY_KEY[key];
      M43_PRESET_BY_KEY[key] = use;
      try { _m46OrigStartPreset(key); } finally { M43_PRESET_BY_KEY[key] = prev || base; }
      m46PresetRot = rot;
      try { m46PatchPresetBar(); } catch (e2) {}
      return null;
    };
  }

  var _m46OrigUpdateBar = (typeof m43UpdateBar === 'function') ? m43UpdateBar : null;
  function m46AddAssureHint(bar) {
    /* M4.7 — 뮤즈 #355: 미리보기 바에 '실수해도 100% 환급' 짧은 안심 힌트 1줄 */
    try {
      if (!bar || bar.querySelector('.m47-assure')) return;
      var info = bar.querySelector('.m43-bar-info');
      if (!info || !info.parentNode) return;
      var sp = document.createElement('span');
      sp.className = 'm47-assure'; sp.textContent = '↩ 실수해도 100% 환급';
      info.parentNode.insertBefore(sp, info.nextSibling);
    } catch (e) {}
  }
  function m46PatchPresetBar() {
    if (!m43Preset) return;
    var bar = document.getElementById('m43Bar');
    if (!bar || bar.hidden) return;
    m46AddAssureHint(bar);
    var p = m43Preset.preset, q = m43Preset.quote;
    if (!p || !p.m46Rotates) return;
    var info = bar.querySelector('.m43-bar-info');
    if (info) {
      var ok = !!(q && q.ok);
      info.textContent = (p.emoji || '✨') + ' ' + (p.name || '세트') + ' ' + p.w + '×' + p.h + (ok ? '' : (' · ' + ((q && q.reason) || '빈 칸을 탭하세요')));
    }
    if (!bar.querySelector('#m46PresetRotBtn')) {
      var bld = bar.querySelector('#m43BuildBtn');
      if (bld && bld.parentNode) {
        var b = document.createElement('button');
        b.type = 'button'; b.id = 'm46PresetRotBtn'; b.className = 'm43-rotbtn2 m46-rotbtn';
        b.textContent = '↻ 회전';
        b.setAttribute('data-orient', p.w + 'x' + p.h);
        b.setAttribute('aria-label', '가로·세로 회전');
        bld.parentNode.insertBefore(b, bld);
      }
    }
  }
  if (_m46OrigUpdateBar) {
    m43UpdateBar = function () {
      _m46OrigUpdateBar();
      try { m46PatchPresetBar(); } catch (e) {}
    };
  }
  try {
    if (typeof m43SyncStrip === 'function') {
      const _m46OrigSyncStrip = m43SyncStrip;
      m43SyncStrip = function () {
        try {
          /* M4.6 — 쉬운 모드(구역 탭 밖)에서도 프리셋 미리보기 유지 */
          if (m43Preset && mode !== 'zone') return;
        } catch (e0) {}
        return _m46OrigSyncStrip();
      };
    }
  } catch (eSS46) {}

  function m46TogglePresetRot() {
    if (!m43Preset) return false;
    var cur = m43Preset.preset, key = m43Preset.key;
    var base = M46_BY_KEY[key];
    if (!base || !base.m46Rotates) return false;
    var target = (cur && cur.m46Rot) ? base : m46RotClone(base);
    var oldRect = m43Preset.rect;
    var rect = null, q = null, auto = false;
    if (oldRect) {
      var cx = (oldRect.x1 + oldRect.x2 + 1) / 2, cy = (oldRect.y1 + oldRect.y2 + 1) / 2;
      var x1 = Math.round(cx - target.w / 2), y1 = Math.round(cy - target.h / 2);
      rect = { x1: x1, y1: y1, x2: x1 + target.w - 1, y2: y1 + target.h - 1 };
      try { q = m43PresetQuote(target, rect); } catch (e) { q = null; }
    }
    if (!q || !q.ok) {
      var b = null;
      try { b = m43PresetBestSpot(target); } catch (e2) { b = null; }
      if (b) { rect = b.rect; q = b.quote; auto = true; }
    }
    m43Preset = { key: key, preset: target, rect: rect, quote: q, autoSpot: auto };
    m46PresetRot = !!target.m46Rot;
    try { m43PresetGhost(); } catch (e3) {}
    try { m43UpdateBar(); } catch (e4) {}
    try { updateHud(); } catch (e5) {}
    try { showToast('↻ ' + (target.name || '세트') + ' ' + target.w + '×' + target.h + ((q && q.ok) ? (' · ' + q.total.toLocaleString() + '원') : (' · ' + ((q && q.reason) || '여기엔 못 지어요')))); } catch (e6) {}
    return true;
  }

  /* ---------------- 3) 구역 탭 기본 = 완성형 세트 카드 + 자유 구역 칠하기 보조 ---------------- */
  var m46ZoneFree = false;
  function m46PresetCardHtml(p) {
    var zt = ZONE_TYPES[p.zone];
    var locked = !!(zt && zt.unlockStage > cityStage());
    var dims = p.m46Rotates ? (p.w + '×' + p.h + '↔') : (p.w + '×' + p.h);
    /* M5.0 — 카드 글씨 반토막: 아이콘+제목+크기만 (긴 소품 설명 숨김) */
    var sub = locked ? ('🔒 ' + zt.unlockStage + '단계') : dims;
    return '<button type="button" class="m43-pcard m46-pcard' + (locked ? ' locked' : '') + '" data-m43preset="' + m46Esc(p.key) + '">' +
      '<span class="tool-emoji">' + p.emoji + '</span>' +
      '<span class="tool-name">' + m46Esc(p.short || p.name) + '</span>' +
      '<span class="tool-cost">' + m46Esc(sub) + '</span></button>';
  }
  function m46ZoneFirstTool() {
    var order = (typeof m37ZoneOrder === 'function') ? m37ZoneOrder() : ZONE_ORDER;
    for (var i = 0; i < order.length; i++) if (ZONE_TYPES[order[i]] && ZONE_TYPES[order[i]].unlockStage <= cityStage()) return 'zone:' + order[i];
    return 'zone:room';
  }
  function m46SyncZoneStrip() {
    try {
      var strip = document.getElementById('toolStrip');
      if (!strip || mode !== 'zone' || !G) return;
      if (m43PresetListOpen) return;   /* M4.3 API 원샷 목록은 그대로 동작 */
      if (!m46ZoneFree) {
        var html = '';
        for (var i = 0; i < M43_PRESETS.length; i++) html += m46PresetCardHtml(M43_PRESETS[i]);
        strip.dataset.cols = '4';
        if (strip.innerHTML !== html) strip.innerHTML = html;
      } else {
        var oldEntry = strip.querySelector('[data-m43="oneshot-open"]');
        if (oldEntry && oldEntry.parentNode) oldEntry.parentNode.removeChild(oldEntry);
      }
    } catch (e) {}
  }

  function m46SyncZoneToggle() {
    try {
      var vp = document.getElementById('viewport');
      if (!vp) return;
      var b = document.getElementById('m46ZoneToggle');
      if (!b) {
        b = document.createElement('button');
        b.type = 'button'; b.id = 'm46ZoneToggle'; b.className = 'm46-ztoggle';
        b.setAttribute('data-m46', 'ztoggle');
        vp.appendChild(b);
      }
      var show = !!(G && mode === 'zone' && !(typeof m34IntroOpen !== 'undefined' && m34IntroOpen) && !m40EasyOn);
      if (b.hidden === show) b.hidden = !show;
      if (!show) return;
      var want = m46ZoneFree ? 'zonesets' : 'zonefree';
      if (b.getAttribute('data-mode') !== want) {
        b.setAttribute('data-mode', want);
        b.textContent = (want === 'zonefree') ? '🟩 자유 구역 칠하기' : '✨ 완성형 세트';
      }
    } catch (e) {}
  }

  /* ---------------- 4) 쉬운 모드 버튼 → 완성형 세트 미리보기 ---------------- */
  function m46PresetKeyForZone(zoneType) {
    var map = { restaurant: 'restaurant', bar: 'bar', spa: 'spa', gym: 'gym', pool: 'pool', dance: 'dance', lobby: 'lobby', corridor: 'corridor', backoffice: 'backoffice' };
    return map[zoneType] || null;
  }
  function m46StartEasyRoom() {
    try { if (m43Preset) m43CancelPreset(true); } catch (e0) {}
    try { m43StartPreset('room1'); } catch (e1) {}
    try { AudioFX.play('tap'); } catch (e2) {}
  }
  function m46StartZoneSet(type) {
    var key = m46PresetKeyForZone(type);
    if (!key) return;
    try { if (m43Preset) m43CancelPreset(true); } catch (e0) {}
    try { closeModal(); } catch (e1) {}
    try { m43StartPreset(key); } catch (e2) {}
  }

  /* ---------------- 5) 튜토리얼 1/5 ~ 5/5 (기본 1층 호텔 완성) ---------------- */
  function m46TutActive() {
    return !!(typeof G !== 'undefined' && G && G.startMode === 'goshiwon' && !G.tutDone);
  }
  function m46ValidCount(type) {
    var n = 0;
    if (!G || !G.zones) return 0;
    for (var i = 0; i < G.zones.length; i++) if (G.zones[i].type === type && G.zones[i].status === 'valid') n++;
    return n;
  }
  function m46CorridorExtended() {
    if (!G || !G.zones) return false;
    for (var i = 0; i < G.zones.length; i++) {
      var z = G.zones[i];
      if (z.type === 'corridor' && z.status === 'valid') {
        var w = z.x2 - z.x1 + 1, h = z.y2 - z.y1 + 1;
        if (w >= 16 || h >= 4) return true;
      }
    }
    return false;
  }
  function m46StepInfo() {
    if (!G || G.startMode !== 'goshiwon' || G.tutDone) return null;
    if ((G.stats.checkins || 0) < 1) return { n: 1, key: 'welcome' };
    if (m46ValidCount('room') < 3) return { n: 2, key: 'room' };
    if (!m46CorridorExtended()) return { n: 3, key: 'corridor' };
    if (m46ValidCount('restaurant') < 1) return { n: 4, key: 'restaurant' };
    var st = m46State();
    if (!st.upgraded) return { n: 5, key: 'upgrade' };
    return { n: 5, key: 'done' };
  }

  /* ---------------- 6) 완성형 세트 추천 자리 캐시 ---------------- */
  var m46Cache = { sig: '', best: {} };
  function m46WorldSig() {
    try { return [G.zones.length, G.instances.length, (G.repRev || 0), (G.goals ? G.goals.completed : 0), cityStage()].join(':'); } catch (e) { return '0'; }
  }
  function m46Best(key, rotated) {
    var sig = m46WorldSig();
    if (m46Cache.sig !== sig) { m46Cache = { sig: sig, best: {} }; }
    var ck = key + (rotated ? ':r' : '');
    if (Object.prototype.hasOwnProperty.call(m46Cache.best, ck)) return m46Cache.best[ck];
    var p = M46_BY_KEY[key];
    var out = null;
    if (p) {
      var use = m46Oriented(p, !!rotated);
      try { out = m43PresetBestSpot(use); } catch (e) { out = null; }
    }
    m46Cache.best[ck] = out;
    return out;
  }
  function m46DoorTier(b) { try { return (b && b.quote && b.quote.door) ? b.quote.door.tier : 9; } catch (e) { return 9; } }
  function m46ChooseBest(key) {
    var p = M46_BY_KEY[key];
    if (!p) return { best: null, rotated: false };
    if (!p.m46Rotates) return { best: m46Best(key, false), rotated: false };
    var bb = m46Best(key, false), br = m46Best(key, true);
    if (bb && br) {
      var bt = m46DoorTier(bb), rt = m46DoorTier(br);
      if (rt < bt || (rt === bt && br.quote.total < bb.quote.total)) return { best: br, rotated: true };
      return { best: bb, rotated: false };
    }
    if (bb) return { best: bb, rotated: false };
    if (br) return { best: br, rotated: true };
    return { best: null, rotated: false };
  }
  function m46BestAny(key) {
    var r = m46ChooseBest(key);
    return r.best ? Object.assign({ rotated: r.rotated }, r.best) : null;
  }

  /* ---------------- 7) 설명충 호텔관리인 가이드 DOM ---------------- */
  var m46Replay = null;
  var M46_REPLAY = [
    { n: 1, text: '1/5 · 첫 손님을 프런트 직원이 반갑게 맞이해요 😊' },
    { n: 2, text: '2/5 · [+ 방]으로 객실을 한 번에 지어요 🛏️' },
    { n: 3, text: '3/5 · [복도 확장]으로 복도를 5칸 늘려요 🚪' },
    { n: 4, text: '4/5 · [새 시설] → [레스토랑]으로 식당을 완성해요 🍽️' },
    { n: 5, text: '5/5 · [객실 업그레이드]로 침대를 올리면 1층 완성! 🎉' }
  ];
  function m46BuildGuideDom() {
    try {
      if (document.getElementById('m46Guide')) return;
      var g = document.createElement('div');
      g.id = 'm46Guide'; g.className = 'm46-guide'; g.hidden = true;
      g.innerHTML =
        '<div class="m46-ring" id="m46Ring" hidden></div>' +
        '<div class="m46-here" id="m46Here" hidden>👇 여기!</div>' +
        '<div class="m46-bubble" id="m46Bubble" hidden role="dialog" aria-label="호텔 관리인 안내">' +
          '<div class="m46-head"><span class="m46-ava" id="m46Ava">🛎️</span><span class="m46-role" id="m46Role">호텔 관리인</span><span class="m46-step" id="m46Step"></span></div>' +
          '<div class="m46-say" id="m46Say"></div>' +
          '<div class="m49-tip" id="m49Tip" hidden></div>' +
          '<div class="m46-acts">' +
            '<button type="button" class="m46-act" id="m46ActBtn" hidden></button>' +
            '<button type="button" class="m46-auto" id="m46AutoBtn">✅ 바로 설치</button>' +
            '<button type="button" class="m46-mini" id="m46FoldBtn">🖐️ 직접 해볼래요</button>' +
            '<button type="button" class="m46-x" id="m46SkipBtn" aria-label="안내 끄기" title="안내 끄기">✕</button>' +
          '</div>' +
        '</div>' +
        '<button type="button" class="m46-foldchip" id="m46FoldChip" hidden>🛎️ 관리인</button>';
      document.body.appendChild(g);
    } catch (e) {}
  }
  function m46el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function m46VisibleEl(el) {
    try {
      if (!el || el.hidden) return false;
      var cs = getComputedStyle(el);
      if (cs.display === 'none' || cs.visibility === 'hidden') return false;
      var r = el.getBoundingClientRect();
      return r.width > 1.5 && r.height > 1.5;
    } catch (e) { return false; }
  }
  function m46FindVisible(sel) {
    try {
      var el = document.querySelector(sel);
      if (!el || !m46VisibleEl(el)) return null;
      return el;
    } catch (e) { return null; }
  }
  function m46BlockingOverlay() {
    try {
      var sels = ['#modalBg.show', '#itemSheetBg:not([hidden])', '#m34Monthly:not([hidden])', '#m34Idea:not([hidden])', '#haDiagModal:not([hidden])', '#m34Intro:not([hidden])', '#m49Opening:not([hidden])'];
      for (var i = 0; i < sels.length; i++) {
        var el = document.querySelector(sels[i]);
        if (el && m46VisibleEl(el)) return el;
      }
    } catch (e) {}
    return null;
  }
  function m46AnyModalOpen() {
    try { var mb = m46el('modalBg'); return !!(mb && mb.classList && mb.classList.contains('show')); } catch (e) { return false; }
  }

  /* ---------------- 8) 가이드 모델(단계별 문구 · 누를 버튼) ---------------- */
  function m46ReplayModel() {
    if (!m46Replay) return null;
    var idx = Math.max(0, Math.min(M46_REPLAY.length - 1, m46Replay.idx || 0));
    var last = idx >= M46_REPLAY.length - 1;
    return { mode: 'replay', step: M46_REPLAY[idx].n, key: 'replay', head: '다시보기 ' + (idx + 1) + '/5',
      text: M46_REPLAY[idx].text, targetSel: null, replayNext: true, selfActLabel: last ? '✔ 완료' : '다음 ▶', actBtnMode: 'replay' };
  }
  function m46SolveTarget(info) {
    if (!G) return { sel: null, label: '' };
    var easyOn = (typeof m40EasyOn !== 'undefined') ? m40EasyOn : false;
    var k = info.key;
    if (k === 'welcome') {
      var sp = (typeof speed !== 'number') ? 1 : speed;
      if (sp < 2 && m46FindVisible('.spd-btn[data-spd="2"]')) return { sel: '.spd-btn[data-spd="2"]', label: '' };
      if (sp < 3 && m46FindVisible('.spd-btn[data-spd="3"]')) return { sel: '.spd-btn[data-spd="3"]', label: '' };
      return { sel: null, label: '' };
    }
    if (k === 'room') {
      if (m43Preset && m43Preset.preset && m43Preset.preset.zone === 'room' && m46FindVisible('#m43BuildBtn')) return { sel: '#m43BuildBtn', label: '' };
      if (easyOn && m46FindVisible('#m40Easy [data-m40="room"]')) return { sel: '#m40Easy [data-m40="room"]', label: '' };
      if (mode === 'zone' && !m46ZoneFree && m46FindVisible('#toolStrip [data-m43preset="room1"]')) return { sel: '#toolStrip [data-m43preset="room1"]', label: '' };
      if (mode !== 'zone' && m46FindVisible('.mode-btn[data-mode="zone"]')) return { sel: '.mode-btn[data-mode="zone"]', label: '' };
      var a1 = (m43Preset && m43Preset.preset && m43Preset.preset.zone === 'room') ? 'build' : 'room1';
      return { sel: '#m46ActBtn', label: (a1 === 'build') ? '✅ 확정' : '✅ 객실 세트 놓기', act: a1 };
    }
    if (k === 'corridor') {
      if (easyOn && m46FindVisible('#m40Easy [data-m40="cor"]')) return { sel: '#m40Easy [data-m40="cor"]', label: '' };
      return { sel: '#m46ActBtn', label: '🚪 복도 확장', act: 'corridor' };
    }
    if (k === 'restaurant') {
      if (m46AnyModalOpen() && m46FindVisible('#modalBody [data-m40zone="restaurant"]')) return { sel: '#modalBody [data-m40zone="restaurant"]', label: '' };
      if (m43Preset && m43Preset.preset && m43Preset.preset.zone === 'restaurant' && m46FindVisible('#m43BuildBtn')) return { sel: '#m43BuildBtn', label: '' };
      if (easyOn && m46FindVisible('#m40Easy [data-m40="fac"]')) return { sel: '#m40Easy [data-m40="fac"]', label: '' };
      if (mode === 'zone' && !m46ZoneFree && m46FindVisible('#toolStrip [data-m43preset="restaurant"]')) return { sel: '#toolStrip [data-m43preset="restaurant"]', label: '' };
      if (mode !== 'zone' && m46FindVisible('.mode-btn[data-mode="zone"]')) return { sel: '.mode-btn[data-mode="zone"]', label: '' };
      var a2 = (m43Preset && m43Preset.preset && m43Preset.preset.zone === 'restaurant') ? 'build' : 'restaurant';
      return { sel: '#m46ActBtn', label: (a2 === 'build') ? '✅ 확정' : '🍽️ 식당 세트 놓기', act: a2 };
    }
    if (k === 'upgrade') {
      if (easyOn && m46FindVisible('#m40Easy [data-m40="up"]')) return { sel: '#m40Easy [data-m40="up"]', label: '' };
      return { sel: '#m46ActBtn', label: '⬆️ 업그레이드', act: 'upgrade' };
    }
    return { sel: null, label: '' };
  }
  function m46StepText(info) {
    var st = m46State();
    var k = info.key;
    if (k === 'welcome') {
      var note = '';
      var sp = (typeof speed !== 'number') ? 1 : speed;
      if (sp < 2) note = ' 위쪽 [2x]를 누르면 더 빨리 볼 수 있어요!';
      else if (sp < 3) note = ' [3x]로 조금 더 빨리 볼까요?';
      return '안녕하세요! 호텔 관리인이에요 🛎️ 첫 손님이 로비로 오고 있어요.' + note;
    }
    if (k === 'room') {
      if (m43Preset && m43Preset.preset && m43Preset.preset.zone === 'room') {
        return '여기! [✅ 확정]를 누르면 객실 3×3 완성! 다른 빈 칸을 탭하면 자리를 옮겨요.';
      }
      return '2/5 · [+ 방]을 누르면 객실 3×3이 한 번에 지어져요.';
    }
    if (k === 'corridor') return '3/5 · [＋ 복도 확장]으로 복도를 5칸 늘려요.';
    if (k === 'restaurant') {
      if (m46AnyModalOpen()) return '여기! [🍽️ 레스토랑]의 [🛠️ 짓기]를 눌러요.';
      if (m43Preset && m43Preset.preset && m43Preset.preset.zone === 'restaurant') {
        return '여기! [✅ 확정]로 식당 완성! [↻ 회전]도 돼요.';
      }
      return '4/5 · [✨ 새 시설] → [레스토랑 🛠️ 짓기]를 눌러요.';
    }
    if (k === 'upgrade') return '5/5 · [⬆ 객실 업그레이드]를 누르면 원목 침대로 변해요.';
    return '';
  }
  function m46GuideModel() {
    if (!G) return null;
    try { if (typeof m34IntroOpen !== 'undefined' && m34IntroOpen) return null; } catch (e0) {}
    var st = m46State();
    if (st.done && !st.celebrated) {
      return { mode: 'celebrate', step: 5, key: 'celebrate', head: '완성!',
        text: '🎉 기본 1층 호텔 완성! 이제 바·스파 같은 새 시설로 키워 보세요.',
        targetSel: '#m46ActBtn', selfActLabel: '🎉 확인', actBtnMode: 'celebrate' };
    }
    if (m46Replay) return m46ReplayModel();
    if (!m46TutActive()) return null;
    if (st.skipped) return null;
    var info = m46StepInfo();
    if (!info || info.key === 'done') return null;
    var tg = m46SolveTarget(info);
    var text = m46StepText(info);
    return { mode: 'tutorial', step: info.n, key: info.key, head: info.n + '/5', text: text,
      targetSel: tg.sel, selfActLabel: tg.label || '', selfAct: tg.act || '', actBtnMode: (tg.sel === '#m46ActBtn') ? (tg.act || '') : '' };
  }

  /* ---------------- 9) 튜토리얼 진행 · 보상 · 완료 ---------------- */
  function m46EnsureServer() {
    try {
      var st = m46State();
      if (st.serverGift) return;
      st.serverGift = true;
      /* M5.8 — 레스토랑 세트 기본 포함: 서빙 전담 「콩이」(server) 1명 + 조리 전담 요리사(chef) 1명 */
      var joined = [];
      var st0 = walkableNear(G.entry.x, G.entry.y, null) || { x: G.entry.x, y: G.entry.y };
      if (staffCount('server') < 1) {
        var s = (typeof createStaff === 'function') ? createStaff('server', { skill: 3, silent: true }) : null;
        if (s) {
          s.nick = '콩이'; s.name = '콩이';
          try { s.x = st0.x; s.y = st0.y; } catch (e0) {}
          G.hireCounts['server'] = (G.hireCounts['server'] || 0) + 1;
          try { if (typeof m34EnsureStaff === 'function') m34EnsureStaff(s); } catch (e1) {}
          joined.push('🐰 콩이');
        }
      }
      if (staffCount('chef') < 1) {
        var c = (typeof createStaff === 'function') ? createStaff('chef', { skill: 3, silent: true }) : null;
        if (c) {
          try { c.x = st0.x; c.y = st0.y; } catch (e2) {}
          G.hireCounts['chef'] = (G.hireCounts['chef'] || 0) + 1;
          try { if (typeof m34EnsureStaff === 'function') m34EnsureStaff(c); } catch (e3) {}
          joined.push('🧑‍🍳 ' + c.name);
        }
      }
      if (joined.length) showToast('🍽️ 레스토랑 완성! ' + joined.join(' · ') + ' 가 함께 합류했어요');
      m46Save();
    } catch (e) {}
  }
  function m46CompleteTutorial() {
    try {
      var st = m46State();
      if (G.tutDone) return;
      G.tutDone = true;
      st.done = true;
      if (st.skipped) st.celebrated = true;
      m46Save();
      try { showToast('🎉 기본 1층 호텔 완성!'); } catch (e0) {}
      try { AudioFX.play('fanfare'); } catch (e1) {}
      try { renderStrip(); } catch (e2) {}
    } catch (e) {}
  }
  function m46OnUpgraded() {
    try {
      if (!m46TutActive()) return;
      var st = m46State();
      st.upgraded = true;
      var info = m46StepInfo();
      if (info && info.key === 'done') m46CompleteTutorial();
      else m46Save();
    } catch (e) {}
  }

  /* ---------------- 10) 하이라이트/말풍선 배치 ---------------- */
  var m46LastModel = null, m46LastTarget = null, m46LastCalc = 0, m46LastPlace = 0, m46LastBubbleSig = '';
  var m46PlaceArgs = null;
  function m46RectOverlapArea(a, b) {
    var w = Math.min(a.x1, b.x1) - Math.max(a.x0, b.x0);
    var h = Math.min(a.y1, b.y1) - Math.max(a.y0, b.y0);
    return (w > 0.5 && h > 0.5) ? w * h : 0;
  }
  function m46RectOfEl(el) {
    try {
      if (!el || !m46VisibleEl(el)) return null;
      var r = el.getBoundingClientRect();
      return { x0: r.left, y0: r.top, x1: r.right, y1: r.bottom, w: r.width, h: r.height };
    } catch (e) { return null; }
  }
  function m46HideGuideDom() {
    try {
      var g = m46el('m46Guide'); if (g) g.hidden = true;
      var b = m46el('m46Bubble'); if (b) b.hidden = true;
      var r = m46el('m46Ring'); if (r) r.hidden = true;
      var h = m46el('m46Here'); if (h) h.hidden = true;
      var c = m46el('m46FoldChip'); if (c) c.hidden = true;
      window.__HA_M32_STATE__ = { rec: (typeof G32_REC !== 'undefined') ? G32_REC : null, pulseRoom: false, pulseWall: null, pulseDoor: false, doorCell: null };
    } catch (e) {}
  }
  function m46PlaceBubble(tgtEl, overlayEl) {
    try {
      m46PlaceArgs = { t: tgtEl || null, o: overlayEl || null };
      var bubble = m46el('m46Bubble'); var vpEl = m46el('viewport');
      if (!bubble || !vpEl) return;
      var vp = vpEl.getBoundingClientRect();
      var vw = window.innerWidth, vh = window.innerHeight;
      var bw = bubble.offsetWidth, bh = bubble.offsetHeight;
      var obstacles = [];
      function obs(el, w) { var r = m46RectOfEl(el); if (r) { r.wt = (w === undefined ? 1 : w); obstacles.push(r); } }
      obs(document.querySelector('.topbar'), 2);
      obs(document.querySelector('.dock'), 2);
      obs(m46el('alertStrip'), 1.2);
      obs(m46el('toast'), 1.5);
      obs(m46el('m34CtxBar'), 2);
      obs(m46el('hireHint'), 1.5);
      obs(m46el('inspectPanel'), 2);
      obs(m46el('guidePill'), 1.5);
      var st = document.querySelector('.side-tools'); if (st && m46VisibleEl(st)) obs(st, 1.5);
      obs(m46el('m46ZoneToggle'), 2);
      obs(m46el('m46FoldChip'), 2);
      obs(m46el('m49Reaction'), 2);
      if (overlayEl) {
        var mod = overlayEl.querySelector ? overlayEl.querySelector('.modal') : null;
        if (mod) obs(mod, 2.5);
      }
      var tgtR = null;
      if (tgtEl) {
        var isSelf = (tgtEl.id === 'm46ActBtn' || (bubble.contains && bubble.contains(tgtEl)));
        if (!isSelf) {
          tgtR = m46RectOfEl(tgtEl);
          if (tgtR) {
            tgtR.wt = 3; obstacles.push(tgtR);
            /* 👇 여기! 배지 자리(대상 위/아래)도 말풍선이 가리지 않게 */
            /* M4.7 — 실제 배지 폭(≈60~66px)+여유. 간헐 1~2px 겹침 제거를 위해 추정 박스 확대 */
            var ehw = 74, ehh = 28;
            var tcx = tgtR.x0 + tgtR.w / 2;
            var ex = Math.max(4, Math.min(vw - ehw - 4, tcx - ehw / 2));
            var ey = Math.round(tgtR.y0 - ehh - 4);
            if (ey < 2) ey = Math.round(tgtR.y1 + 4);
            obstacles.push({ x0: ex, y0: ey, x1: ex + ehw, y1: ey + ehh, wt: 9 });
          }
        }
      }
      var pad = 6;
      var xL = vp.left + pad, xR = vp.right - pad, yT = vp.top + pad, yB = vp.bottom - pad;
      if (yB - yT < bh + 4) { yT = Math.min(yT, vh - bh - 4); yB = yT + bh + 4; }
      var xs = [xL, Math.round((xL + xR) / 2 - bw / 2), xR - bw, Math.max(pad, vw - bw - 54)];
      var ys = [yT, Math.max(pad, yB - bh), Math.round((yT + yB) / 2 - bh / 2), Math.max(pad, vh - bh - 4)];
      if (tgtR) {
        xs.push(Math.round(tgtR.x0 - bw - 6), Math.round(tgtR.x1 + 6));
        ys.push(Math.round(tgtR.y0 - bh - 6), Math.round(tgtR.y1 + 6));
      }
      var best = null;
      for (var yi = 0; yi < ys.length; yi++) {
        for (var xi = 0; xi < xs.length; xi++) {
          var cx = Math.max(2, Math.min(vw - bw - 2, xs[xi]));
          var cy = Math.max(2, Math.min(vh - bh - 2, ys[yi]));
          var rc = { x0: cx, y0: cy, x1: cx + bw, y1: cy + bh };
          var score = 0;
          for (var oi = 0; oi < obstacles.length; oi++) {
            var ov = m46RectOverlapArea(rc, obstacles[oi]);
            if (ov > 0) score += ov * obstacles[oi].wt * 10;
          }
          if (tgtR) {
            var dx = (cx + bw / 2) - (tgtR.x0 + tgtR.w / 2), dy = (cy + bh / 2) - (tgtR.y0 + tgtR.h / 2);
            score += Math.abs(dx) * 0.04 + Math.abs(dy) * 0.04;
          }
          /* 대상이 말풍선 안 버튼(축하 확인/폴백)이면 아래쪽에 배치해 건물을 덜 가린다 */
          score += (tgtR ? yi : (ys.length - 1 - yi)) * 1.5;
          if (!best || score < best.score) best = { x: cx, y: cy, score: score };
        }
      }
      if (best) {
        bubble.style.left = Math.round(best.x) + 'px';
        bubble.style.top = Math.round(best.y) + 'px';
      }
      try { if (window.__HA_M49__ && window.__HA_M49__.placeBubble) window.__HA_M49__.placeBubble(bubble); } catch (eM49p) {}
      /* M6.3.3 — 내용 높이가 반영되기 전에 배치돼 화면 밖으로 나간 말풍선은 다음 틱에 한 번 더 맞춘다 */
      try {
        var rChk = bubble.getBoundingClientRect();
        if (rChk && (rChk.bottom > vh + 0.5 || rChk.right > vw + 0.5 || rChk.top < -0.5 || rChk.left < -0.5)) {
          if (!bubble.__m46Replacing) {
            bubble.__m46Replacing = true;
            setTimeout(function () {
              bubble.__m46Replacing = false;
              try { m46PlaceBubble(tgtEl, overlayEl); } catch (eRp) {}
            }, 0);
          }
        }
      } catch (eRb) {}
    } catch (e) {}
  }
  function m46PlaceRing(ring, r) {
    if (!ring) return;
    var pad = 4;
    var x0 = Math.max(1, r.left - pad), y0 = Math.max(1, r.top - pad);
    var x1 = Math.min(window.innerWidth - 1, r.right + pad), y1 = Math.min(window.innerHeight - 1, r.bottom + pad);
    ring.style.left = Math.round(x0) + 'px'; ring.style.top = Math.round(y0) + 'px';
    ring.style.width = Math.max(8, Math.round(x1 - x0)) + 'px'; ring.style.height = Math.max(8, Math.round(y1 - y0)) + 'px';
    ring.hidden = false;
  }
  function m46PlaceHere(here, r, bubble) {
    if (!here) return;
    var hw = here.offsetWidth || 52, hh = here.offsetHeight || 18;
    var cx = r.left + r.width / 2;
    var left = Math.round(Math.max(4, Math.min(window.innerWidth - hw - 4, cx - hw / 2)));
    /* M6.2.3 [동명님 Android P1②] — '👇 여기!' 가 로드맵 알약(#m601DockHead)·HUD·말풍선을 가리지 않도록
     * 주변 UI 장애물을 피해 대상 위 → 도크 위 → 아래 순으로 자리를 고른다. */
    var prot = [];
    function addProt(el, pad) {
      try { if (!el || !m46VisibleEl(el)) return; var b = el.getBoundingClientRect(); prot.push({ x0: b.left - pad, y0: b.top - pad, x1: b.right + pad, y1: b.bottom + pad }); } catch (e) {}
    }
    addProt(document.getElementById('m601DockHead'), 2);
    addProt(document.getElementById('m62Hud'), 3);
    addProt(document.getElementById('m62GoalChip'), 3);
    addProt(document.getElementById('alertStrip'), 1);
    addProt(document.querySelector('.topbar'), 1);
    addProt(document.getElementById('m46Bubble'), 3);
    addProt(document.querySelector('.side-tools'), 1);
    addProt(document.getElementById('m61FloorRail'), 1);
    var tr = { x0: r.left, y0: r.top, x1: r.right, y1: r.bottom };
    function freeAt(top) {
      if (top < 2 || top + hh > window.innerHeight - 2) return false;
      var hr = { x0: left, y0: top, x1: left + hw, y1: top + hh };
      if (m46RectOverlapArea(hr, tr) > 0) return false;
      for (var i = 0; i < prot.length; i++) if (m46RectOverlapArea(hr, prot[i]) > 0) return false;
      return true;
    }
    var dockEl = document.querySelector('.dock');
    var dockTop = null; try { if (dockEl && m46VisibleEl(dockEl)) dockTop = dockEl.getBoundingClientRect().top; } catch (eD) {}
    var baseTop = Math.round(r.top - hh - 5);
    if (baseTop < 2) baseTop = Math.round(r.bottom + 5);
    var cands = [baseTop];
    if (dockTop !== null) cands.push(Math.round(dockTop - hh - 5));
    cands.push(Math.round(r.bottom + 5));
    if (dockTop !== null) cands.push(Math.round(dockTop - hh - 9));
    cands.push(Math.round(r.top - hh - 12));
    cands.push(Math.round(r.bottom + hh + 5));
    var top = null;
    for (var ci = 0; ci < cands.length; ci++) { if (freeAt(cands[ci])) { top = cands[ci]; break; } }
    if (top === null) top = Math.max(2, Math.min(window.innerHeight - hh - 2, baseTop));
    here.style.left = left + 'px'; here.style.top = top + 'px';
    here.hidden = false;
  }

  function m46UpdatePulse(model) {
    try {
      if (!model || model.mode !== 'tutorial' || !G || G.startMode !== 'goshiwon') {
        window.__HA_M32_STATE__ = { rec: (typeof G32_REC !== 'undefined') ? G32_REC : null, pulseRoom: false, pulseWall: null, pulseDoor: false, doorCell: null };
        return;
      }
      /* M5.9 P2 — 설치 감상 타임/컷신 연출 중에는 추천 자리 배지를 숨긴다 (방 완성 직후 잔존 배지 정리) */
      try {
        var _m59shw = (window.__HA_M51__ && window.__HA_M51__.isShowcasing && window.__HA_M51__.isShowcasing());
        var _m59cut = !!(window.__HA_M53__ && window.__HA_M53__.cut && window.__HA_M53__.cut().on);
        if (_m59shw || _m59cut) { window.__HA_M32_STATE__ = { rec: (typeof G32_REC !== 'undefined') ? G32_REC : null, pulseRoom: false, pulseWall: null, pulseDoor: false, doorCell: null }; return; }
      } catch (eM59p) {}
      if (model.key === 'room' && !(m43Preset && m43Preset.preset && m43Preset.preset.zone === 'room')) {
        var b2 = m46Best('room1', false);
        var rec2 = b2 ? b2.rect : ((typeof G32_REC !== 'undefined') ? G32_REC : null);
        if (rec2) {
          var _m59r1 = (typeof M46_BY_KEY !== 'undefined' && M46_BY_KEY.room1) ? M46_BY_KEY.room1 : null;
          var _m59rw = _m59r1 ? _m59r1.w : 3, _m59rh = _m59r1 ? _m59r1.h : 3;
          window.__HA_M32_STATE__ = { rec: { x1: rec2.x1, y1: rec2.y1, x2: rec2.x2, y2: rec2.y2 }, pulseRoom: true, pulseWall: null, pulseDoor: false, doorCell: null, label: '🟩 여기에 객실 ' + _m59rw + '×' + _m59rh + ' 세트를 지어요' };
        }
        return;
      }
      if (model.key === 'restaurant' && !m46AnyModalOpen() && !(m43Preset && m43Preset.preset && m43Preset.preset.zone === 'restaurant')) {
        var b4 = m46BestAny('restaurant');
        if (b4 && b4.rect) window.__HA_M32_STATE__ = { rec: { x1: b4.rect.x1, y1: b4.rect.y1, x2: b4.rect.x2, y2: b4.rect.y2 }, pulseRoom: true, pulseWall: null, pulseDoor: false, doorCell: null, label: '🍽️ 여기에 식당 세트를 지어요' };
        return;
      }
      window.__HA_M32_STATE__ = { rec: (typeof G32_REC !== 'undefined') ? G32_REC : null, pulseRoom: false, pulseWall: null, pulseDoor: false, doorCell: null };
    } catch (e) {}
  }

  function m46ApplyGuideDom(model) {
    var g = m46el('m46Guide');
    if (!g) { m46BuildGuideDom(); g = m46el('m46Guide'); }
    if (!g) return;
    var st = m46State();
    if (!model || st.skipped) { m46HideGuideDom(); m46LastTarget = null; return; }
    // M5.1 — 설치 감상 타임(약 3초) 동안은 몽실 대화창을 숨긴다
    try { if (window.__HA_M51__ && window.__HA_M51__.isShowcasing && window.__HA_M51__.isShowcasing()) { m46HideGuideDom(); m46LastTarget = null; return; } } catch (eM51s) {}
    if (st.folded) {
      g.hidden = false;
      var chipF = m46el('m46FoldChip'); if (chipF) chipF.hidden = true;
    }
    var overlay = m46BlockingOverlay();
    var tgtEl = null, tgtVisible = false;
    var isSelf = (model.targetSel === '#m46ActBtn');
    if (model.targetSel && !isSelf) {
      tgtEl = m46FindVisible(model.targetSel);
      tgtVisible = !!tgtEl;
    }
    if (overlay) {
      var inOverlay = !!(tgtEl && overlay.contains(tgtEl));
      if (!inOverlay) { m46HideGuideDom(); m46LastTarget = null; return; }
    }
    var bubble = m46el('m46Bubble'), ring = m46el('m46Ring'), here = m46el('m46Here'), act = m46el('m46ActBtn');
    if (!bubble) return;
    try { bubble.classList.toggle('m46-folded', !!st.folded); } catch (eBF) {}
    var autoBtn = m46el('m46AutoBtn');
    if (autoBtn) autoBtn.hidden = !m46AutoAvail(model);
    var foldBtn = m46el('m46FoldBtn');
    if (foldBtn) foldBtn.textContent = st.folded ? '🛎️ 다시 펼치기' : '🖐️ 직접 해볼래요';
    var stepEl = m46el('m46Step'); if (stepEl) stepEl.textContent = model.head || '';
    var say = m46el('m46Say'); if (say && say.textContent !== model.text) say.textContent = model.text;
    var needAct = isSelf || model.actBtnMode === 'replay' || model.actBtnMode === 'celebrate';
    if (act) {
      act.hidden = !needAct;
      if (needAct) {
        act.textContent = model.selfActLabel || ((model.actBtnMode === 'celebrate') ? '🎉 확인' : (model.actBtnMode === 'replay' ? '다음 ▶' : '✅ 하기'));
        if (model.actBtnMode === 'celebrate') act.setAttribute('data-act', 'celebrate');
        else if (model.actBtnMode === 'replay') act.setAttribute('data-act', 'replay');
        else act.setAttribute('data-act', 'fallback');
      }
    }
    var chip2 = m46el('m46FoldChip'); if (chip2) chip2.hidden = true;
    bubble.hidden = false; g.hidden = false;
    try { if (window.__HA_M49__ && window.__HA_M49__.applyBubble) window.__HA_M49__.applyBubble(model, bubble); } catch (eM49a) {}
    m46PlaceBubble(tgtEl, overlay);
    /* M6.3.3 — 내용 높이가 반영된 다음 프레임에 한 번 더 맞춰 화면 밖 배치 0 */
    try {
      if (typeof requestAnimationFrame === 'function') {
        requestAnimationFrame(function () { try { var bb2 = m46el('m46Bubble'); if (bb2 && !bb2.hidden) m46PlaceBubble(tgtEl, overlay); } catch (eRf) {} });
      }
    } catch (eRf0) {}
    if (isSelf) {
      var selfEl = m46el('m46ActBtn');
      if (selfEl && m46VisibleEl(selfEl)) {
        var sr = selfEl.getBoundingClientRect();
        m46PlaceRing(ring, sr);
        var br = bubble.getBoundingClientRect();
        m46PlaceHere(here, { left: sr.left, right: sr.right, top: br.top - 1, bottom: br.top - 1, width: sr.width, height: 1 }, bubble);
        m46LastTarget = { sel: '#m46ActBtn', el: selfEl, visible: true, self: true };
      } else { ring.hidden = true; here.hidden = true; }
    } else if (tgtVisible && tgtEl) {
      var tr = tgtEl.getBoundingClientRect();
      m46PlaceRing(ring, tr);
      m46PlaceHere(here, tr, bubble);
      m46LastTarget = { sel: model.targetSel, el: tgtEl, visible: true, self: false };
    } else {
      ring.hidden = true; here.hidden = true;
      m46LastTarget = { sel: model.targetSel || null, el: null, visible: false, self: false };
    }
    try { if (window.__HA_M49__ && window.__HA_M49__.afterApply) window.__HA_M49__.afterApply(model, bubble); } catch (eM49b) {}
  }

  function m46Refresh(force) {
    try {
      m46BuildGuideDom();
      var now = (typeof performance !== 'undefined' && performance.now) ? performance.now() : Date.now();
      if (!force && now - m46LastCalc < 110) return;
      m46LastCalc = now;
      if (G && G.startMode === 'goshiwon' && !G.tutDone) {
        if (m46ValidCount('room') >= 3 && G.goals && G.goals.completed < 1 && m46ValidCount('lobby') >= 1 && (G.stats.checkins || 0) >= 1) {
          try { checkGoals(); } catch (e0) {}
        }
        var info = m46StepInfo();
        if (info && info.key === 'done') m46CompleteTutorial();
        else if (info && info.key === 'upgrade') {
          var st0 = m46State();
          if (!st0.serverGift && m46ValidCount('restaurant') >= 1) m46EnsureServer();
        }
      }
      var model = m46GuideModel();
      try { if (window.__HA_M49__ && window.__HA_M49__.decorateModel) model = window.__HA_M49__.decorateModel(model) || model; } catch (eM49d) {}
      m46LastModel = model;
      m46ApplyGuideDom(model);
      m46UpdatePulse(model);
    } catch (e) {}
  }

  /* ---------------- 11) 가이드 동작 (접기·건너뛰기·확인·다시보기) ---------------- */
  function m46GuideSkip() {
    try {
      if (m46Replay) { m46Replay = null; m46Refresh(true); showToast('📖 관리인 다시 보기를 닫았어요'); return; }
      var st = m46State();
      if (m46TutActive()) {
        st.skipped = true; m46Save();
        try { g32GuideOff = true; } catch (e0) {}
        showToast('🧭 안내를 껐어요 · 운영 탭 [📖 관리인 튜토리얼 다시 보기]로 다시 켤 수 있어요');
      } else m46Refresh(true);
    } catch (e) {}
  }
  function m46GuideFold() {
    try {
      var st = m46State();
      st.folded = !st.folded;
      if (st.folded) showToast('🖐️ 직접 해볼래요! 빛나는 자리와 [👇 여기!]를 따라 눌러보세요');
      m46Refresh(true);
    } catch (e) {}
  }
  function m46AutoAvail(model) {
    try {
      if (!model || model.mode !== 'tutorial') return false;
      return ['welcome', 'room', 'corridor', 'restaurant', 'upgrade'].indexOf(model.key) >= 0;
    } catch (e) { return false; }
  }
  function m46ViewFocusZone(z) {
    try {
      if (!z || !view3d || !view3d.focusTile) return;
      var cx = Math.round((z.x1 + z.x2 + 1) / 2), cy = Math.round((z.y1 + z.y2 + 1) / 2);
      view3d.focusTile(cx, cy, Math.max(z.x2 - z.x1 + 1, z.y2 - z.y1 + 1) / 2 + 1.2);
    } catch (e) {}
  }
  /* ✅ 바로 설치 — 현재 튜토리얼 단계 대상을 자동으로 설치/진행 + 설치 구역으로 카메라 줌 인 */
  function m46GuideAuto() {
    try {
      if (typeof G === 'undefined' || !G) return false;
      var model = m46LastModel || m46GuideModel();
      if (!model || model.mode !== 'tutorial') return false;
      var k = model.key;
      if (k === 'welcome') {
        var sb = m46FindVisible('.spd-btn[data-spd="2"]') || m46FindVisible('.spd-btn[data-spd="3"]');
        if (sb && sb.click) sb.click();
        m46Refresh(true);
        return true;
      }
      if (k === 'room' || k === 'restaurant') {
        var wantZone = (k === 'room') ? 'room' : 'restaurant';
        var wantKey = (k === 'room') ? 'room1' : 'restaurant';
        var havePreset = !!(m43Preset && m43Preset.preset && m43Preset.preset.zone === wantZone);
        if (!havePreset) {
          try { if (m46AnyModalOpen()) closeModal(); } catch (eM) {}
          try { if (m43Preset) m43CancelPreset(true); } catch (eP) {}
          m43StartPreset(wantKey);
          havePreset = !!(m43Preset && m43Preset.preset && m43Preset.preset.zone === wantZone);
        }
        if (!havePreset) { try { showToast('🛠️ 설치할 자리를 찾지 못했어요 — 빈 칸을 직접 탭해 보세요'); } catch (e0) {} return false; }
        var ps = null;
        try { ps = window.__HA_M46__ && window.__HA_M46__.presetState ? window.__HA_M46__.presetState() : null; } catch (eS) {}
        if (!ps || !ps.ok) {
          var rsn = (ps && ps.reason) ? ps.reason : '설치할 자리가 없어요';
          try { m43CancelPreset(true); } catch (eC) {}
          try { showToast('🛠️ ' + rsn); } catch (e1) {}
          return false;
        }
        var cost = ps.total || 0;
        if (G.cash < cost) {
          try { m43CancelPreset(true); } catch (eD) {}
          try { showToast('💰 코인이 부족해요 · ' + (cost - Math.round(G.cash)).toLocaleString() + '원 더 필요해요'); } catch (e2) {}
          return false;
        }
        var b = m46el('m43BuildBtn');
        if (!b || b.disabled) { try { showToast('🛠️ 지금은 설치할 수 없어요'); } catch (e3) {} return false; }
        b.click();
        var z = null;
        for (var i = G.zones.length - 1; i >= 0; i--) if (G.zones[i].type === wantZone) { z = G.zones[i]; break; }
        m46ViewFocusZone(z);
        m46Refresh(true);
        try { if (window.__HA_M51__ && window.__HA_M51__.showcaseAfterAuto) window.__HA_M51__.showcaseAfterAuto(k, z); } catch (eM51a) {}
        return true;
      }
      if (k === 'corridor') {
        var costC = 0;
        try { var cl = m40CorridorExtList(); costC = cl.length ? (cl[0].cost || 0) : 0; } catch (eK) { costC = 0; }
        if (costC > G.cash) { try { showToast('💰 코인이 부족해요 · ' + Math.ceil(costC - G.cash).toLocaleString() + '원 더 필요해요'); } catch (e4) {} return false; }
        var r = m40EasyExpandCorridor();
        if (!r) { try { showToast('🚪 복도를 늘릴 자리를 찾지 못했어요'); } catch (e5) {} return false; }
        var cz = null;
        for (var m2 = 0; m2 < G.zones.length; m2++) if (G.zones[m2].type === 'corridor' && G.zones[m2].status === 'valid') cz = G.zones[m2];
        m46ViewFocusZone(cz);
        m46Refresh(true);
        try { if (window.__HA_M51__ && window.__HA_M51__.showcaseAfterAuto) window.__HA_M51__.showcaseAfterAuto(k, cz); } catch (eM51b) {}
        return true;
      }
      if (k === 'upgrade') {
        var st5 = null; try { st5 = m40UpgradeState(); } catch (eU) {}
        if (st5 && !st5.none && !st5.locked && G.cash < st5.priceDiff) { try { showToast('💰 코인이 부족해요 · ' + Math.ceil(st5.priceDiff - G.cash).toLocaleString() + '원 더 필요해요'); } catch (e6) {} return false; }
        var up = m40EasyUpgrade();
        if (up) {
          try { if (st5 && st5.zone) m46ViewFocusZone(st5.zone); } catch (e7) {}
          m46Refresh(true);
          try { if (window.__HA_M51__ && window.__HA_M51__.showcaseAfterAuto) window.__HA_M51__.showcaseAfterAuto(k, st5 && st5.zone); } catch (eM51c) {}
          return true;
        }
        return false;
      }
    } catch (e) {}
    return false;
  }
  function m46CelebrateOk() {
    try {
      var st = m46State();
      st.celebrated = true; m46Save(); m46Refresh(true);
    } catch (e) {}
  }
  function m46ReplayNext() {
    try {
      if (!m46Replay) return;
      m46Replay.idx = (m46Replay.idx || 0) + 1;
      if (m46Replay.idx >= M46_REPLAY.length) { m46Replay = null; showToast('📖 관리인 튜토리얼 다시 보기 완료!'); }
      m46Refresh(true);
    } catch (e) {}
  }
  function m46ReplayTutorial() {
    try {
      if (m46TutActive()) {
        var st = m46State();
        if (st.skipped || st.folded) {
          st.skipped = false; st.folded = false; m46Save();
          try { g32GuideOff = false; } catch (e0) {}
          m46Refresh(true);
          showToast('🛎️ 관리인 튜토리얼을 다시 시작했어요!');
          return 'resume';
        }
      }
      m46Replay = { idx: 0 };
      try { if (typeof m34IntroOpen !== 'undefined' && m34IntroOpen) m34EnterGame(); } catch (e1) {}
      m46Refresh(true);
      showToast('📖 관리인 튜토리얼 다시 보기');
      return 'replay';
    } catch (e) { return null; }
  }
  function m46ActFallback(kind) {
    try {
      if (kind === 'room1') { m46StartEasyRoom(); return; }
      if (kind === 'restaurant') {
        if (m43Preset) m43CancelPreset(true);
        /* M6.2.3 [GPT #509 P1②] — 자동 자리가 없으면 기존 객실 위에 겹친 고스트를 놓지 않고
         * 식당 안내 모달(총 설치비 + 조리/서빙 인력 비용)로 바로 연결한다. */
        var br = m46BestAny('restaurant');
        if (!br || !br.rect) {
          if (window.__HA_M62__ && typeof window.__HA_M62__.openFacilityGuide === 'function') { window.__HA_M62__.openFacilityGuide('restaurant'); return; }
          if (typeof m40OpenFacilities === 'function') { m40OpenFacilities(); return; }
        }
        m43StartPreset('restaurant');
        return;
      }
      if (kind === 'build') {
        var b = m46el('m43BuildBtn');
        if (b && !b.disabled && b.click) b.click();
        return;
      }
      if (kind === 'corridor') { m40EasyExpandCorridor(); return; }
      if (kind === 'upgrade') { m40EasyUpgrade(); return; }
    } catch (e) {}
  }

  /* ---------------- 12) 캡처 클릭 처리 (쉬운 모드 버튼 · 시설 모달 · 가이드 버튼 · 회전) ---------------- */
  (function m46BindCapture() {
    try {
      document.addEventListener('click', function (e) {
        var tg = e && e.target;
        if (!tg || !tg.closest) return;
        try {
          if (tg.closest('#m46PresetRotBtn')) {
            e.preventDefault(); e.stopPropagation();
            m46TogglePresetRot();
            return;
          }
          if (tg.closest('#m46FoldBtn')) { e.preventDefault(); e.stopPropagation(); m46GuideFold(); return; }
          if (tg.closest('#m46AutoBtn')) { e.preventDefault(); e.stopPropagation(); m46GuideAuto(); return; }
          if (tg.closest('#m46SkipBtn')) { e.preventDefault(); e.stopPropagation(); m46GuideSkip(); return; }
          if (tg.closest('#m46FoldChip')) { e.preventDefault(); e.stopPropagation(); m46GuideFold(); return; }
          if (tg.closest('#m46ActBtn')) {
            e.preventDefault(); e.stopPropagation();
            var m = m46LastModel;
            if (m && m.actBtnMode === 'celebrate') { m46CelebrateOk(); return; }
            if (m && m.actBtnMode === 'replay') { m46ReplayNext(); return; }
            if (m && m.selfAct) { m46ActFallback(m.selfAct); return; }
            return;
          }
          if (tg.closest('#m46ZoneToggle')) {
            e.preventDefault(); e.stopPropagation();
            m46ZoneFree = !m46ZoneFree;
            try { if (m43Preset) m43CancelPreset(true); } catch (e0) {}
            try { tool = m46ZoneFree ? m46ZoneFirstTool() : 'pan'; } catch (e1) {}
            try { renderStrip(); updateHud(); } catch (e2) {}
            try { showToast(m46ZoneFree ? '🟩 자유 구역 칠하기 — 빈 칸을 드래그해 직접 그려요' : '✨ 완성형 세트 — 카드를 골라 한 번에 지어요'); } catch (e3) {}
            return;
          }
          var zf = tg.closest('[data-m46="zonefree"]');
          if (zf) {
            e.preventDefault(); e.stopPropagation();
            m46ZoneFree = true;
            try { if (m43Preset) m43CancelPreset(true); } catch (e0) {}
            try { tool = m46ZoneFirstTool(); } catch (e1) {}
            try { renderStrip(); updateHud(); } catch (e2) {}
            try { showToast('🟩 자유 구역 칠하기 — 빈 칸을 드래그해 직접 그려요'); } catch (e3) {}
            return;
          }
          var zs = tg.closest('[data-m46="zonesets"]');
          if (zs) {
            e.preventDefault(); e.stopPropagation();
            m46ZoneFree = false;
            try { tool = 'pan'; } catch (e4) {}
            try { renderStrip(); updateHud(); } catch (e5) {}
            try { showToast('✨ 완성형 세트 — 카드를 골라 한 번에 지어요'); } catch (e6) {}
            return;
          }
          /* 쉬운 모드 ＋ 방 붙이기 → 완성형 객실 세트 미리보기 */
          if (tg.closest('#m40Easy [data-m40="room"]')) {
            e.preventDefault(); e.stopPropagation();
            m46StartEasyRoom();
            return;
          }
          /* 새 시설 모달의 짓기 버튼 → 완성형 세트 미리보기 */
          var zb = tg.closest('[data-m40zone]');
          if (zb) {
            e.preventDefault(); e.stopPropagation();
            m46StartZoneSet(zb.getAttribute('data-m40zone') || zb.dataset.m40zone);
            return;
          }
          /* 운영 탭: 관리인 튜토리얼 다시 보기 */
          if (tg.closest('.tool-card[data-tool="ops:m46replay"]')) {
            e.preventDefault(); e.stopPropagation();
            m46ReplayTutorial();
            return;
          }
          /* 인트로: 새 호텔로 시작 버튼 → 튜토리얼 스킵 상태 초기화 */
          if (tg.closest('#m34StartBtn')) {
            try {
              var sl = m34ActiveSlot();
              if (sl && !sl.buf) { g32GuideOff = false; try { localStorage.removeItem(G32_GUIDE_KEY); } catch (e7) {} }
            } catch (e8) {}
            return;
          }
        } catch (ex) { try { console.error('[M4.6] capture', ex); } catch (ey) {} }
      }, true);
    } catch (e) {}
  })();

  /* ---------------- 13) 기존 흐름 훅 ---------------- */
  try {
    const _m46PrevRenderStrip = renderStrip;
    renderStrip = function () {
      _m46PrevRenderStrip();
      try { m46SyncZoneStrip(); } catch (e1) {}
      try { m46SyncZoneToggle(); } catch (e3) {}
      try { m46PinEasyPrices(); } catch (e2) {}
    };
  } catch (eRS46) {}
  try {
    const _m46PrevSetMode = setMode;
    setMode = function (m) {
      try { if (m === 'zone' && mode !== 'zone') m46ZoneFree = false; } catch (e0) {}
      const r = _m46PrevSetMode(m);
      try { if (m === 'zone' && !m46ZoneFree && mode === 'zone') tool = 'pan'; } catch (e1) {}
      try { renderStrip(); updateHud(); } catch (e2) {}
      return r;
    };
  } catch (eSM46) {}
  try {
    const _m46PrevHud = updateHud;
    updateHud = function () {
      _m46PrevHud();
      try { m46SyncZoneToggle(); } catch (e0) {}
      try { m46PinEasyPrices(); } catch (e1) {}
      try { m46Refresh(false); } catch (e2) {}
    };
  } catch (eHud46) {}
  try {
    if (typeof m43ApplyPreset === 'function') {
      const _m46OrigApplyPreset = m43ApplyPreset;
      m43ApplyPreset = function (p, rect) {
        var pre = null;
        try { pre = m44MiniSnap(); } catch (e0) {}
        try {
          if (m44PendingOpen) {
            m44PendingOpen = false;
            if (m44PendingTimer) { clearTimeout(m44PendingTimer); m44PendingTimer = null; }
            m44PendingPre = null; m44PendingMeta = null; m44PendingToast = false;
          }
        } catch (e1) {}
        /* M5.5 — 복도 자동 연결: 경계 벽 자동 개방·환급을 되돌리기 스냅샷(pre) 안에서 먼저 수행 */
        try { if (window.__HA_M55_HOOK__ && window.__HA_M55_HOOK__.beforeApply) window.__HA_M55_HOOK__.beforeApply(p, rect); } catch (eM55p) {}
        var res = _m46OrigApplyPreset(p, rect);
        if (res) {
          /* 안쪽 paintZone 이 연 부분 배치 취소 → 프리셋 전체를 1스텝 되돌리기로 */
          try {
            if (m44PendingTimer) { clearTimeout(m44PendingTimer); m44PendingTimer = null; }
            m44PendingOpen = false; m44PendingPre = null; m44PendingMeta = null; m44PendingToast = false;
            if (pre) {
              var post = m44MiniSnap();
              var rec = m44DiffUndo(pre, post, { kind: 'preset', key: p.key, emoji: p.emoji || '✨', name: p.name || '세트' });
              if (rec) {
                var msg = (p.emoji || '✨') + ' ' + (p.name || '세트') + ' 완성! · ' + Math.abs(rec.dCash).toLocaleString() + '원';
                /* M6.3.2 [P2] — 완성 토스트 총액 통일: 식당은 설치비 + 합류 인력비(요리사 190 + 콩이 170) 합산 총액(4,860원) */
                try {
                  if (p.zone === 'restaurant') {
                    var addS32 = 0;
                    if (typeof staffCount === 'function' && typeof hireCost === 'function') {
                      if (staffCount('chef') < 1) addS32 += hireCost('chef');
                      if (staffCount('server') < 1) addS32 += hireCost('server');
                    }
                    if (addS32 > 0) msg = (p.emoji || '✨') + ' ' + (p.name || '세트') + ' 완성! · ' + (Math.abs(rec.dCash) + addS32).toLocaleString() + '원 (설치 ' + Math.abs(rec.dCash).toLocaleString() + ' + 인력 ' + addS32.toLocaleString() + ')';
                  }
                } catch (eT32) {}
                try { if (res && res.quote && res.quote.m55Connected) msg += ' · ✨ 복도 이어짐'; } catch (eM55m) {}
                setTimeout(function () {
                  try {
                    if (m44ActiveUndo) return;
                    m44ActiveUndo = rec;
                    m44ShowUndoToast(msg);
                    if (m44UndoTimer) clearTimeout(m44UndoTimer);
                    m44UndoTimer = setTimeout(function () { m44UndoTimer = null; m44ExpireUndo(); }, M44_UNDO_MS);
                    m44Stat.undoToasts++;
                    try { if (window.__HA_M42__ && window.__HA_M42__.layout) window.__HA_M42__.layout(); } catch (eL) {}
                  } catch (e2) {}
                }, 150);
              }
            }
          } catch (e3) {}
          try { checkGoals(); } catch (e4) {}
          try { if (res.zone && res.zone.type === 'restaurant' && m46TutActive()) m46EnsureServer(); } catch (e5) {}
          try { m46Refresh(true); } catch (e6) {}
        }
        return res;
      };
    }
  } catch (eAP46) {}
  try {
    if (typeof m34UpgradeInst === 'function') {
      const _m46OrigUpgradeInst = m34UpgradeInst;
      m34UpgradeInst = function (inst) {
        var r = _m46OrigUpgradeInst(inst);
        if (r) { try { m46OnUpgraded(); } catch (e0) {} }
        return r;
      };
    }
  } catch (eUP46) {}
  try {
    /* 튜토리얼 중에는 목표 달성 모달 대신 토스트 (관리인 흐름이 끊기지 않게) */
    const _m46PrevHookGoal = hookGoal;
    hookGoal = function (i) {
      try {
        if (G && G.startMode === 'goshiwon' && !G.tutDone) {
          try { AudioFX.play('fanfare'); } catch (e0) {}
          var c = (typeof GOAL_COPY !== 'undefined' && GOAL_COPY[i]) ? GOAL_COPY[i] : null;
          var next = (typeof GOAL_COPY !== 'undefined' && GOAL_COPY[i + 1]) ? GOAL_COPY[i + 1] : null;
          try { showToast('🎉 ' + (i + 1) + '단계 ' + (c ? c.title : '') + ' 달성!' + (next ? (' 다음 목표 ' + next.title + ' 해금!') : '')); } catch (e1) {}
          try { renderStrip(); } catch (e2) {}
          return;
        }
      } catch (e3) {}
      if (typeof _m46PrevHookGoal === 'function') return _m46PrevHookGoal(i);
    };
  } catch (eHG46) {}
  try {
    /* 옛 고시원 튜토리얼 UI(가이드 필) → M4.6 관리인 가이드가 대신 표시 */
    updateGoshiwonTutorial = function () {
      try {
        var pill = document.getElementById('guidePill');
        if (pill && pill.classList) pill.classList.remove('show');
        if (G && G.startMode === 'goshiwon' && !G.tutDone) {
          var info = m46StepInfo();
          if (!info || info.key === 'done') {
            if (G && !G.tutDone) m46CompleteTutorial();
          }
        }
        g32PrevAct = '';
      } catch (e) {}
    };
    g32TutorialStep = function () {
      var info = m46StepInfo();
      if (!info || info.key === 'done') return null;
      return { n: info.n, msg: m46StepText(info), btn: '', act: 'm46', ex: null };
    };
    runGoshiwonStep = function () { try { m46Refresh(true); } catch (e) {} };
  } catch (eUG46) {}
  try {
    const _m46PrevSnap = snapshot;
    snapshot = function () {
      const s = _m46PrevSnap();
      try { if (G && s) s.m46 = G.m46 ? JSON.parse(JSON.stringify(G.m46)) : null; } catch (e0) {}
      return s;
    };
    const _m46PrevRestore = restoreSnap;
    restoreSnap = function (snap) {
      const ok = _m46PrevRestore(snap);
      if (ok) { try { G.m46 = (snap && snap.m46 && typeof snap.m46 === 'object') ? snap.m46 : {}; } catch (e1) {} }
      return ok;
    };
  } catch (eSN46) {}

  /* ---------------- 14) 쉬운 모드 방 버튼 가격 라벨(세트 가격) ---------------- */
  function m46PinEasyPrices() {
    try {
      if (!G) return;
      var btn = document.querySelector('#m40Easy [data-m40="room"]');
      if (!btn) return;
      var sub = btn.querySelector('.m40-e-sub');
      if (!sub) return;
      var b = m46Best('room1', false);
      if (b && b.quote && b.quote.ok) {
        var txt = '세트 ' + b.quote.total.toLocaleString() + '원';
        if (sub.textContent !== txt) sub.textContent = txt;
      }
    } catch (e) {}
  }

  /* ---------------- 15) 인트로 더블탭 바로 시작 + 안내 1줄 ---------------- */
  function m46IntroInteractive(t) {
    if (!t || !t.closest) return true;
    try {
      return !!t.closest('input, textarea, select, button, a, [data-slot], .m34-slot, .m34-slotbox, .m34-sub-actions, #m34Monthly, #m34Idea');
    } catch (e) { return true; }
  }
  function m46AddIntroHint() {
    try {
      var sb = document.getElementById('m34StartBtn');
      if (!sb || !sb.parentNode) return;
      if (document.querySelector('.m46-intro-hint')) return;
      var d = document.createElement('div');
      d.className = 'm46-intro-hint';
      d.textContent = '👆 화면 빈 곳을 더블탭(더블클릭)하면 바로 시작!';
      sb.parentNode.insertBefore(d, sb.nextSibling);
    } catch (e) {}
  }
  function m46QuickStart() {
    try {
      if (typeof m34IntroOpen === 'undefined' || !m34IntroOpen) return false;
      if (!m34V4) m34V4 = m34V4Load();
      var active = m34ActiveSlot();
      var inp = document.getElementById('m34HotelName');
      var typed = inp ? String(inp.value || '').trim().slice(0, 24) : '';
      if (active && active.buf) {
        try { m34EnterGame(); } catch (e0) {}
        try { if (typeof m40OfflineAfterEnter === 'function') m40OfflineAfterEnter(); } catch (e1) {}
        return 'continue';
      }
      if (active) {
        if (typed) {
          var nk = m34NameKey(typed);
          var alive = m34SlotsAlive(), dup = false;
          for (var i = 0; i < alive.length; i++) if (alive[i].id !== active.id && m34NameKey(alive[i].name) === nk) dup = true;
          if (!dup && typed !== active.name) { active.name = typed; active.nameKey = nk; active.updatedAt = Date.now(); m34V4Persist(); }
        }
        try { g32GuideOff = false; } catch (e2) {}
        try { localStorage.removeItem(G32_GUIDE_KEY); } catch (e3) {}
        newGoshiwonGame();
        saveState(true);
        try { m34ResetViewAfterSlotChange(); } catch (e4) {}
      } else {
        var slot = m34CreateSlot(typed || '나의 첫 호텔');
        if (!slot) return false;
      }
      try { m34EnterGame(); } catch (e5) {}
      try { if (typeof m40OfflineAfterEnter === 'function') m40OfflineAfterEnter(); } catch (e6) {}
      return 'new';
    } catch (e) { return false; }
  }
  (function m46BindIntro() {
    try {
      var intro = document.getElementById('m34Intro');
      if (!intro || !intro.addEventListener) return;
      var lastT = 0, lastXY = null;
      intro.addEventListener('click', function (e) {
        try {
          if (typeof m34IntroOpen === 'undefined' || !m34IntroOpen) return;
          var t = e && e.target;
          if (m46IntroInteractive(t)) { lastT = 0; lastXY = null; return; }
          var now = Date.now();
          var cx = e.clientX || 0, cy = e.clientY || 0;
          if (lastT && (now - lastT) <= 420 && lastXY && Math.abs(cx - lastXY.x) <= 44 && Math.abs(cy - lastXY.y) <= 44) {
            lastT = 0; lastXY = null;
            m46QuickStart();
          } else { lastT = now; lastXY = { x: cx, y: cy }; }
        } catch (ex) {}
      });
    } catch (e) {}
  })();

  /* ---------------- 16) 부트 훅 · rAF 루프 · API ---------------- */
  (function m46BootInit() {
    try { m46BuildGuideDom(); } catch (e0) {}
    try { m46AddIntroHint(); } catch (e1) {}
    try {
      /* M6.3.3 — 말풍선 내용 높이가 바뀐 순간(레이아웃 직후) 다시 배치해 화면 밖 배치 0 */
      if (typeof ResizeObserver === 'function') {
        var bEl = m46el('m46Bubble');
        if (bEl && !bEl.__m46RO) {
          bEl.__m46RO = new ResizeObserver(function () {
            try { if (m46PlaceArgs && m46PlaceArgs.t) m46PlaceBubble(m46PlaceArgs.t, m46PlaceArgs.o); } catch (eRO) {}
          });
          try { bEl.__m46RO.observe(bEl); } catch (eRO2) {}
        }
      }
    } catch (eRO3) {}
    try { m46Refresh(true); } catch (e2) {}
  })();
  try {
    const H46 = window.__HA_M34_H__;
    if (H46 && typeof H46.bootAfter === 'function') {
      const _m46PrevBoot = H46.bootAfter;
      H46.bootAfter = function () {
        try { _m46PrevBoot(); } catch (e0) {}
        try { m46BuildGuideDom(); m46AddIntroHint(); m46Refresh(true); } catch (e1) {}
      };
    }
  } catch (eB46) {}
  try {
    if (typeof requestAnimationFrame === 'function') {
      const m46Loop = function () {
        try { if (m46LastModel || (G && (G.tutDone === false || (G.m46 && (G.m46.done || G.m46.folded))))) m46Refresh(false); } catch (e0) {}
        try { requestAnimationFrame(m46Loop); } catch (e1) {}
      };
      requestAnimationFrame(m46Loop);
    }
  } catch (eRAF46) {}

  /* API 패치: __HA_M43__.startPreset / presetState */
  try {
    if (window.__HA_M43__) {
      window.__HA_M43__.startPreset = function (key) { return m43StartPreset(key); };
      const _m43ps = window.__HA_M43__.presetState;
      window.__HA_M43__.presetState = function () {
        const s = _m43ps();
        if (s && m43Preset && m43Preset.preset) { s.w = m43Preset.preset.w; s.h = m43Preset.preset.h; s.rot = !!m43Preset.preset.rotated; }
        return s;
      };
    }
  } catch (eP46) {}

  function m46HitOk(el) {
    try {
      if (!el || !m46VisibleEl(el)) return false;
      var r = el.getBoundingClientRect();
      var pts = [[r.left + r.width / 2, r.top + r.height / 2], [r.left + 6, r.top + r.height / 2], [r.right - 6, r.top + r.height / 2], [r.left + r.width / 2, r.top + 6], [r.left + r.width / 2, r.bottom - 6]];
      for (var i = 0; i < pts.length; i++) {
        var hit = document.elementFromPoint(Math.max(0, Math.min(window.innerWidth - 1, pts[i][0])), Math.max(0, Math.min(window.innerHeight - 1, pts[i][1])));
        if (!hit || (hit !== el && !el.contains(hit))) return false;
      }
      return true;
    } catch (e) { return false; }
  }
  function m46GuideState() {
    // M5.1 — 감상 타임 중 guideState 를 부르면 [다음 안내 ›] 를 누른 것과 같이 바로 다음 단계로 (E2E 호환)
    try { if (window.__HA_M51__ && window.__HA_M51__.isShowcasing && window.__HA_M51__.isShowcasing()) window.__HA_M51__.skipShowcase(); } catch (eM51g) {}
    try { m46Refresh(true); } catch (e0) {}
    var st = m46State();
    var model = m46LastModel, tgt = m46LastTarget;
    var bubble = m46el('m46Bubble'), ring = m46el('m46Ring'), here = m46el('m46Here'), g = m46el('m46Guide'), chip = m46el('m46FoldChip');
    var out = {
      active: !!(g && !g.hidden), mode: model ? model.mode : null, step: model ? model.step : null, key: model ? model.key : null,
      head: model ? model.head : '', text: model ? model.text : '', tip: model ? (model.tip || '') : '',
      mood: model ? (model.mood || null) : null, finale: !!(model && model.finale),
      skipped: !!st.skipped, folded: !!st.folded, replay: !!m46Replay, done: !!st.done, celebrated: !!st.celebrated,
      tutDone: !!(G && G.tutDone), stepInfo: m46StepInfo(),
      target: { selector: (tgt && tgt.sel) || (model ? model.targetSel : null), found: !!(tgt && tgt.el), visible: !!(tgt && tgt.visible), self: !!(tgt && tgt.self),
        rect: tgt && tgt.el ? m46RectOfEl(tgt.el) : null, hit: tgt && tgt.el ? m46HitOk(tgt.el) : false },
      bubble: m46RectOfEl(bubble), ring: m46RectOfEl(ring), here: m46RectOfEl(here), chip: m46RectOfEl(chip),
      cost: 0
    };
    try {
      if (model) {
        if (model.key === 'room') { var q = (m43Preset && m43Preset.preset && m43Preset.preset.zone === 'room' && m43Preset.quote && m43Preset.quote.ok) ? m43Preset.quote.total : ((m46Best('room1', false) || {}).quote || {}).total; out.cost = q || 0; }
        else if (model.key === 'restaurant') { var q2 = (m43Preset && m43Preset.preset && m43Preset.preset.zone === 'restaurant' && m43Preset.quote && m43Preset.quote.ok) ? m43Preset.quote.total : (((m46BestAny('restaurant') || {}).quote) || {}).total; out.cost = q2 || 0; }
        else if (model.key === 'corridor') { try { var cl = m40CorridorExtList(); out.cost = cl.length ? cl[0].cost : 0; } catch (e5) { out.cost = 0; } }
        else if (model.key === 'upgrade') { try { var us = m40UpgradeState(); out.cost = (us && !us.none && !us.locked) ? us.priceDiff : 0; } catch (e6) { out.cost = 0; } }
      }
    } catch (e7) {}
    return out;
  }

  try {
    window.__HA_M46__ = {
      build: 'M6.6.1',
      presets: function () {
        return M43_PRESETS.map(function (p) { return { key: p.key, zone: p.zone, name: p.name, short: p.short, w: p.w, h: p.h, floor: p.floor, items: p.items.slice(), sub: p.sub, rotates: !!p.m46Rotates }; });
      },
      quote: function (key, x1, y1, rotated) {
        var p = M46_BY_KEY[key]; if (!p) return null;
        var use = m46Oriented(p, !!rotated);
        var q = m43PresetQuote(use, m46RectOf(x1, y1, use));
        return { ok: q.ok, reason: q.reason, total: q.total, floorCost: q.floorCost, wallCost: q.wallCost, furnCost: q.furnCost, doorNet: q.doorNet, door: q.door, w: use.w, h: use.h, rotated: !!use.m46Rot,
          items: (q.items || []).map(function (it) { return { id: it.id, x: it.x, y: it.y, rot: it.rot }; }), rect: q.rect, ring: q.ring };
      },
      quoteCustom: function (zone, floor, w, h, items, x, y) {
        var p = { key: '_custom', zone: zone, name: 'test', emoji: '✨', w: w, h: h, floor: floor, items: items, sub: '' };
        var q = m43PresetQuote(p, m46RectOf(x, y, p));
        return { ok: q.ok, reason: q.reason, total: q.total, floorCost: q.floorCost, wallCost: q.wallCost, furnCost: q.furnCost, doorNet: q.doorNet, door: q.door,
          items: (q.items || []).map(function (it) { return { id: it.id, x: it.x, y: it.y, rot: it.rot }; }), occ: Object.keys(q.occ || {}) };
      },
      bestCustom: function (zone, floor, w, h, items) {
        var p = { key: '_custom', zone: zone, name: 'test', emoji: '✨', w: w, h: h, floor: floor, items: items, sub: '' };
        var b = m43PresetBestSpot(p);
        return b ? { rect: b.rect, total: b.quote.total, door: b.quote.door, items: (b.quote.items || []).map(function (it) { return { id: it.id, x: it.x, y: it.y, rot: it.rot }; }) } : null;
      },
      bestSpot: function (key, rotated) {
        var p = M46_BY_KEY[key]; if (!p) return null;
        var use = m46Oriented(p, !!rotated);
        var b = m43PresetBestSpot(use);
        return b ? { rect: b.rect, total: b.quote.total, w: use.w, h: use.h, rotated: !!use.m46Rot, door: b.quote.door } : null;
      },
      bestAny: function (key) {
        try { var r = m46ChooseBest(key); return r.best ? Object.assign({ rotated: r.rotated, total: r.best.quote ? r.best.quote.total : 0, rect: r.best.rect, door: r.best.quote ? r.best.quote.door : null }, r.best) : null; } catch (e) { return null; }
      },
      solveTarget: function () { try { var i = m46StepInfo(); return i ? m46SolveTarget(i) : null; } catch (e) { return null; } },
      startPreset: function (key) { return m43StartPreset(key); },
      toggleRot: function () { return m46TogglePresetRot(); },
      buildPreset: function () { return (m43Preset && m43Preset.rect) ? m43ApplyPreset(m43Preset.preset, m43Preset.rect) : null; },
      cancelPreset: function () { try { m43CancelPreset(true); } catch (e) {} },
      presetState: function () {
        if (!m43Preset) return null;
        var p = m43Preset.preset, q = m43Preset.quote;
        return { key: m43Preset.key, rect: m43Preset.rect, ok: !!(q && q.ok), total: q ? q.total : null, reason: q ? q.reason : '', autoSpot: !!m43Preset.autoSpot,
          w: p.w, h: p.h, rot: !!p.rotated, hasRotBtn: !!m46el('m46PresetRotBtn'), zone: p.zone,
          items: (q && q.items) ? q.items.map(function (it) { return { id: it.id, x: it.x, y: it.y, rot: it.rot }; }) : [] };
      },
      zoneFree: function (on) {
        if (typeof on === 'boolean') { m46ZoneFree = on; try { renderStrip(); } catch (e) {} }
        return m46ZoneFree;
      },
      tutorialStep: function () { return m46StepInfo(); },
      guideState: m46GuideState,
      guideAuto: m46GuideAuto,
      guide: {
        skip: m46GuideSkip, fold: m46GuideFold, ok: m46CelebrateOk, replay: m46ReplayTutorial, next: m46ReplayNext,
        refresh: function () { m46Refresh(true); return m46GuideState(); }
      },
      quickStart: m46QuickStart,
      state: function () { return JSON.parse(JSON.stringify(m46State())); },
      complete: function () { try { m46CompleteTutorial(); m46Refresh(true); } catch (e) {} return !!G.tutDone; },
      resetTutorial: function () { try { m46Replay = null; var st = m46State(); st.skipped = false; st.folded = false; m46Refresh(true); } catch (e) {} return true; }
    };
  } catch (eAPI46) {}

  try { m46Refresh(true); } catch (eFinal46) {}

  /* ==================================================================
   * M4.7 — 뮤즈 #355: 첫 매출 순간 짧은 축하 한마디 (끊기지 않는 첫 5분 흐름)
   *   · 첫 손님 입장 → 첫 매출 → 관리인 2/5 안내로 자연스럽게 이어짐
   *   · 한 번만(1회) 표시 · 슬롯별 G.m46.firstSale 기록 · 짧은 반복 문구 쿨다운
   * ================================================================== */
  var m47LastSay = { key: '', at: 0 };
  function m47SayCooldown(key, text, ms) {
    try {
      var now = (typeof performance !== 'undefined' && performance.now) ? performance.now() : Date.now();
      if (m47LastSay.key === key && (now - m47LastSay.at) < (ms || 4000)) return false;
      m47LastSay.key = key; m47LastSay.at = now;
      showToast(text);
      return true;
    } catch (e) { return false; }
  }
  function m47OnFirstSale(src, amt) {
    try {
      if (!(amt > 0) || !G) return;
      if (G.startMode !== 'goshiwon') return;
      var st = m46State();
      if (st.firstSale) return;
      st.firstSale = true;
      m46Save();
      /* 2/5 안내가 곧이어 뜨므로 토스트는 한 줄만 · 파란 되기 전 이름은 원래 소스에서 */
      m47SayCooldown('firstSale', '🎉 첫 매출! 손님이 호텔을 기억하기 시작했어요', 8000);
      try { AudioFX.play('fanfare'); } catch (eA) {}
    } catch (e) {}
  }
  (function m47HookFirstSale() {
    try {
      if (typeof addRevenue !== 'function') return;
      var prevAddRevenue = addRevenue;
      addRevenue = function (src, amt) {
        var before = (G && G.stats) ? (G.stats.totalRevenue || 0) : 0;
        var r = prevAddRevenue.apply(this, arguments);
        try { if (before <= 0 && G && G.stats && (G.stats.totalRevenue || 0) > 0) m47OnFirstSale(src, amt); } catch (e0) {}
        return r;
      };
    } catch (eH) {}
  })();
  try {
    if (window.__HA_M46__) {
      window.__HA_M46__.firstSale = function () { return !!(m46State() || {}).firstSale; };
      window.__HA_M46__.copyVersion = 'M6.6.1';
    }
  } catch (eEx47) {}
