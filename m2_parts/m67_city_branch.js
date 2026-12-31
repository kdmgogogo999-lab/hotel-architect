/* =========================================================================
 * M6.7.0 — 「나홀로 호텔 키우기」 2단계 🏙️ 나홀로 도시 키우기 (은행·무역·소프트·로봇공장·게임회사)
 *   · 1호점 평판 ★4.0 + 오픈 투자금 30,000원 해금 게이트
 *   · 시티 5개 산업 구역 레일 (1구역 🤖 로봇공장 → 2구역 💻 소프트회사 → 3구역 🚢 무역회사
 *     → 4구역 🎮 게임회사 → 5구역 🏦 은행) — 1호점 1F~5F 층 레일에 대응
 *   · 구역별 전용 시설 3~4종: 빈 타일 탭 → 원터치 건설 모달 → 시설 탭 → 업그레이드 · 수확 · 시너지
 *   · 통합 지갑(공유 자금) 단일 원장: ha_m67_ledger_<slotId> · txId 멱등 · read-back 검증 fail-closed
 *   · 시티 평판 ★1.0 → ★4.0 게이지 + 3단계 「나홀로 귀여운 게임회사 키우기」 🔒 추후 업데이트 예정 티저
 *   · 1호점 데이터·기존 저장값 100% 보존 (G.m67 네임스페이스만 추가 · 미해금 시 localStorage 쓰기 0)
 * ========================================================================= */
(function () {
  'use strict';
  if (typeof window === 'undefined' || typeof document === 'undefined') return;

  var B67 = 'M6.7.0';

  /* ======================================================================
   * 0) 밸런스 상수 (GPT 밸런스 피드백 즉시 반영용 — 코드 상단 분리)
   * ====================================================================== */
  /* 10배 스케일 경제 (기획 #17024) — 2단계는 1호점 대비 해금비·건설비·수익이 약 10배 */
  var M67_BAL = {
    unlockStars: 4.0,          // 2단계 해금 — 1호점 평판 ★4.0 이상
    unlockCost: 100000,        // 2단계 해금 — 오픈 투자금 10만원 (1호점 ★4.0 필수)
    repNeed: 12,               // 시티 평판 ★4.0 도달에 필요한 도시 점수(시설 레벨 합)
    maxLv: 5,                  // 시설 최고 레벨
    costMul: 1.6,              // 업그레이드 비용 배수 (cost × 1.6^lv — 묵직한 스케일)
    bankAllBonus: 0.20,        // 🏦 은행 1Lv당 타 구역 수익 증폭 +20% (은행 1~2Lv → +20~50%)
    gameFanBonus: 0.08,        // 🎮 게임회사 1Lv당 타 구역 팬덤 보너스 +8%
    robotSynBonus: 0.12,       // 🤖 로봇공장 1Lv당 💻 소프트·🚢 무역 시너지 +12%
    softSynBonus: 0.12,        // 💻 소프트 1Lv당 🎮 게임·🚢 무역 시너지 +12%
    gridW: 4, gridH: 4         // 구역별 부지 4×4 = 16칸
  };

  /* 시티 5개 산업 구역 (1호점 1F~5F 층 레일에 대응) */
  var M67_SECTORS = [
    {
      key: 'robot', no: 1, name: '뚝딱 로봇공장', short: '🤖 공장', emoji: '🤖', cheer: '로봇팔이 뚝딱뚝딱, 오늘도 열일 중!', color: '#ff9d5c', color2: '#b4561c',
      sky: ['#160f06', '#2a1a0a', '#120c06'],
      unlock: null,   // 시티 해금 시 기본 오픈
      facs: [
        { id: 'line',   name: '기본 라인',       short: '기본 라인', emoji: '⚙️', cost: 20000,  cycle: 15, per: 450,  lvPow: 1, kind: 'auto', desc: '꾸준한 제조' },
        { id: 'arm',    name: '자동화 로봇 암',  short: '로봇 암', emoji: '🦾', cost: 45000,  cycle: 16, per: 900,  lvPow: 1, kind: 'auto', desc: '자동화 제조' },
        { id: 'aiLine', name: '스마트 AI 조립라인', short: 'AI 라인', emoji: '🤖', cost: 90000,  cycle: 18, per: 1600, lvPow: 1, kind: 'auto', desc: 'AI 스마트 제조' },
        { id: 'autoFac', name: '무인 풀오토 팩토리', short: '풀오토', emoji: '🏭', cost: 180000, cycle: 20, per: 3000, lvPow: 1, kind: 'auto', desc: '무인 최고급 제조' }
      ]
    },
    {
      key: 'soft', no: 2, name: '반짝 소프트', short: '💻 소프트', emoji: '💻', cheer: '소프트 신작 대박! 다운로드가 쭉쭉!', color: '#7aa8ff', color2: '#3559b8',
      sky: ['#0a1230', '#16234d', '#0c1430'],
      unlock: { cost: 50000, points: 2 },
      facs: [
        { id: 'app',   name: '앱 스튜디오',  short: '앱 스튜디오', emoji: '📱', cost: 30000,  cycle: 20, per: 650,  lvPow: 1.55, kind: 'auto', desc: '성장형 개발' },
        { id: 'cloud', name: '클라우드 센터', short: '클라우드', emoji: '☁️', cost: 60000,  cycle: 20, per: 1000, lvPow: 1.55, kind: 'auto', desc: '성장형 개발' },
        { id: 'ailab', name: 'AI 연구소',    short: 'AI 연구소', emoji: '🧠', cost: 120000, cycle: 22, per: 1700, lvPow: 1.55, kind: 'auto', desc: '성장형 개발' }
      ]
    },
    {
      key: 'trade', no: 3, name: '물결 무역', short: '🚢 무역', emoji: '🚢', cheer: '무역선 출항! 공장 물건이 돈으로 돌아옵니다!', color: '#4fc3e8', color2: '#1f6e8f',
      sky: ['#04202e', '#0b3550', '#051a28'],
      unlock: { cost: 80000, points: 5 },
      facs: [
        { id: 'cargo', name: '화물 터미널', short: '화물 터미널', emoji: '📦', cost: 35000,  cycle: 22, per: 2200, lvPow: 1, kind: 'collect', desc: '주기 수출 정산' },
        { id: 'ship',  name: '수출선',      short: '수출선', emoji: '🚢', cost: 70000,  cycle: 28, per: 4800, lvPow: 1, kind: 'collect', desc: '주기 수출 정산' },
        { id: 'port',  name: '항만 크레인', short: '항만 크레인', emoji: '🏗️', cost: 140000, cycle: 32, per: 9500, lvPow: 1, kind: 'collect', desc: '큰 수출 정산' }
      ]
    },
    {
      key: 'game', no: 4, name: '두근 게임회사', short: '🎮 게임', emoji: '🎮', cheer: '두근두근 신작 출시 준비 중!', color: '#c08cff', color2: '#5c339e',
      sky: ['#190a2c', '#2b144d', '#150926'],
      unlock: { cost: 120000, points: 8 },
      facs: [
        { id: 'studio',  name: '게임 스튜디오', short: '스튜디오', emoji: '🕹️', cost: 40000,  cycle: 20, per: 900,  lvPow: 1, kind: 'auto',    desc: '꾸준한 개발' },
        { id: 'hit',     name: '히트작 스튜디오', short: '히트작', emoji: '👾', cost: 80000,  cycle: 25, per: 2200, lvPow: 1, kind: 'collect', desc: '히트작 출시!' },
        { id: 'esports', name: 'e스포츠 아레나', short: '아레나', emoji: '🏆', cost: 160000, cycle: 30, per: 4200, lvPow: 1, kind: 'collect', desc: '히트작 출시!' }
      ]
    },
    {
      key: 'bank', no: 5, name: '통통 은행', short: '🏦 은행', emoji: '🏦', cheer: '은행 생기니까 도시가 부자 된 기분이에요!', color: '#ffd35c', color2: '#a67c1c',
      sky: ['#0b1226', '#1b2442', '#0a0f1e'],
      unlock: { cost: 200000, points: 11 },
      facs: [
        { id: 'branch',   name: '도시 은행 본점', short: '은행 본점', emoji: '🏦', cost: 50000,  cycle: 20, per: 1600, lvPow: 1, kind: 'auto', desc: '안정 배당' },
        { id: 'vault',    name: '금고 타워',     short: '금고 타워', emoji: '💎', cost: 110000, cycle: 22, per: 3100, lvPow: 1, kind: 'auto', desc: '안정 배당' },
        { id: 'exchange', name: '증권 거래소',   short: '거래소', emoji: '📈', cost: 250000, cycle: 25, per: 6000, lvPow: 1, kind: 'auto', desc: '도시 수익 증폭' }
      ]
    }
  ];
  var M67_SEC_BY_KEY = {}; var M67_FAC = {};
  (function () {
    for (var si = 0; si < M67_SECTORS.length; si++) {
      var sc = M67_SECTORS[si]; M67_SEC_BY_KEY[sc.key] = sc; M67_FAC[sc.key] = {};
      for (var fi = 0; fi < sc.facs.length; fi++) { var f = sc.facs[fi]; f.sector = sc.key; M67_FAC[sc.key][f.id] = f; }
    }
  })();

  var M67 = {
    build: B67, stats: { built: 0, upgrades: 0, collects: 0, autoPays: 0, switches: 0, unlocks: 0, sectorUnlocks: 0, dupTx: 0, ledgerFails: 0, reconciles: 0, txOk: 0, txFail: 0, errors: 0 },
    visible: false, floats: [], raf: 0, lastTs: 0, hudAt: 0, saveAt: 0, lastLedgerPrev: null,
    ready: false, lastTapAt: 0
  };

  /* ======================================================================
   * 1) 유틸
   * ====================================================================== */
  function G67() { try { return (typeof G !== 'undefined') ? G : null; } catch (e) { return null; } }
  function cent67(v) { return Math.round((Number(v) || 0) * 100) / 100; }
  function fmt67(n) { n = Math.round(Number(n) || 0); return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ','); }
  /* 한국어 큰 숫자 단위 — 1.5만 · 12만 · 147만 · 1.2억 (HUD·버튼용 · 모달은 콤마 정확값 병기) */
  function fmtS67(n) {
    n = Math.round(Number(n) || 0); var a = Math.abs(n); var sgn = n < 0 ? '-' : ''; a = a;
    if (a >= 100000000) { return sgn + (Math.floor((a / 100000000) * 10) / 10) + '억'; }
    if (a >= 10000) { var m = a / 10000; return sgn + (m >= 100 ? Math.round(m) : Math.floor(m * 10) / 10) + '만'; }
    return fmt67(n);
  }
  function round10(v) { return Math.round((Number(v) || 0) * 10) / 10; }
  function clone67(o) { try { return JSON.parse(JSON.stringify(o)); } catch (e) { return null; } }
  function esc67(v) { return String(v === null || v === undefined ? '' : v).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function clamp67(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function toast67(msg) { try { if (typeof showToast === 'function') showToast(msg); } catch (e) {} }
  function sfx67(name) { try { if (typeof AudioFX !== 'undefined' && AudioFX && AudioFX.play) AudioFX.play(name); } catch (e) {} }
  function save67(force) { try { if (typeof saveState === 'function') return saveState(!!force); } catch (e) {} return false; }
  function repStars67() { try { return Math.round(repStars() * 100) / 100; } catch (e) { return 0; } }
  function slot67() {
    try { if (typeof window.__HA_M34__ === 'object' && window.__HA_M34__ && window.__HA_M34__.activeSlot) { var s = window.__HA_M34__.activeSlot(); if (s && s.id) return String(s.id); } } catch (e) {}
    try { if (typeof m653Slug === 'function') return String(m653Slug()); } catch (e2) {}
    return 'legacy';
  }

  /* ======================================================================
   * 2) 상태 (G.m67 — 기존 스냅샷에 얹혀 저장 · 구 세이브에는 없음 → 기본값)
   * ====================================================================== */
  function newSector67(def) {
    return { key: def.key, unlocked: def.key === 'robot', buildings: [] };
  }
  function newCity67() {
    var secs = [];
    for (var i = 0; i < M67_SECTORS.length; i++) secs.push(newSector67(M67_SECTORS[i]));
    return { v: 1, t: 0, seq: 1, cur: 0, rep: 1, sectors: secs, stats: { built: 0, upgrades: 0, collects: 0, earned: 0, auto: 0 } };
  }
  function def67() {
    return { v: 1, unlocked: false, cur: 'hotel', swSeq: 0, txSeq: 0, unlockedAt: 0, city: null };
  }
  function normFac67(b, def) {
    if (!b || typeof b !== 'object') return null;
    if (!M67_FAC[def.key] || !M67_FAC[def.key][b.f]) return null;
    return {
      id: b.id | 0, f: String(b.f), x: clamp67(b.x | 0, 0, M67_BAL.gridW - 1), y: clamp67(b.y | 0, 0, M67_BAL.gridH - 1),
      lv: clamp67(b.lv | 0 || 1, 1, M67_BAL.maxLv), tm: Math.max(0, Number(b.tm) || 0),
      ready: b.ready ? 1 : 0, n: b.n | 0
    };
  }
  function normCity67(c) {
    var nc = newCity67();
    if (!c || typeof c !== 'object') return nc;
    nc.t = Math.max(0, Number(c.t) || 0);
    nc.seq = Math.max(1, c.seq | 0 || 1);
    nc.cur = clamp67(c.cur | 0, 0, M67_SECTORS.length - 1);
    if (Array.isArray(c.sectors)) {
      for (var i = 0; i < M67_SECTORS.length; i++) {
        var src = c.sectors[i]; var def = M67_SECTORS[i];
        if (!src || typeof src !== 'object') continue;
        var sec = nc.sectors[i];
        sec.unlocked = (i === 0) ? true : !!src.unlocked;
        var seenTile = {}, seenId = {};
        if (Array.isArray(src.buildings)) {
          for (var j = 0; j < src.buildings.length; j++) {
            var b = normFac67(src.buildings[j], def);
            if (!b) continue;
            var tkey = b.x + ',' + b.y; if (seenTile[tkey]) continue; seenTile[tkey] = 1;
            if (!b.id || seenId[b.id]) b.id = (nc.seq++);
            seenId[b.id] = 1; if (b.id >= nc.seq) nc.seq = b.id + 1;
            sec.buildings.push(b);
          }
        }
      }
    }
    if (!nc.sectors[nc.cur] || !nc.sectors[nc.cur].unlocked) { nc.cur = 0; }
    if (c.stats && typeof c.stats === 'object') {
      nc.stats.built = c.stats.built | 0; nc.stats.upgrades = c.stats.upgrades | 0; nc.stats.collects = c.stats.collects | 0;
      nc.stats.earned = Number(c.stats.earned) || 0; nc.stats.auto = Number(c.stats.auto) || 0;
    }
    return nc;
  }
  function norm67(m) {
    var d = def67();
    if (!m || typeof m !== 'object') return d;
    d.unlocked = !!m.unlocked; d.cur = (m.cur === 'city' && d.unlocked) ? 'city' : 'hotel';
    d.swSeq = m.swSeq | 0; d.txSeq = m.txSeq | 0; d.unlockedAt = m.unlockedAt | 0;
    d.city = m.city ? normCity67(m.city) : (d.unlocked ? newCity67() : null);
    return d;
  }
  function state67() {
    var g = G67(); if (!g) return def67();
    if (!g.m67 || typeof g.m67 !== 'object') { g.m67 = def67(); return g.m67; }
    if (g.m67.v !== 1) { g.m67 = norm67(g.m67); return g.m67; }
    if (g.m67.unlocked && !g.m67.city) g.m67.city = newCity67();
    return g.m67;
  }
  function sec67(city, si) { return (city && city.sectors && city.sectors[si | 0]) ? city.sectors[si | 0] : null; }
  function facDef67(si, b) {
    var sc = M67_SECTORS[si | 0]; if (!sc || !b) return null;
    return (M67_FAC[sc.key] && M67_FAC[sc.key][b.f]) ? M67_FAC[sc.key][b.f] : null;
  }
  function facAt67(sec, idx) {
    if (!sec || !sec.buildings) return -1;
    var x = (idx | 0) % M67_BAL.gridW, y = Math.floor((idx | 0) / M67_BAL.gridW);
    for (var i = 0; i < sec.buildings.length; i++) { var b = sec.buildings[i]; if (b.x === x && b.y === y) return i; }
    return -1;
  }

  /* ======================================================================
   * 3) 통합 지갑 — 단일 원장 (ha_m67_ledger_<slotId> · txId 멱등 · read-back fail-closed)
   * ====================================================================== */
  function ledgerKey67() { return 'ha_m67_ledger_' + slot67(); }
  function ledgerRead67() {
    try {
      var raw = storageGet(ledgerKey67()); if (!raw) return null;
      var o = JSON.parse(raw);
      if (!o || typeof o.body !== 'string' || hashStr(o.body) !== o.sum) return null;
      var p = JSON.parse(o.body);
      if (!p || p.v !== 1) return null;
      if (!Array.isArray(p.txIds)) p.txIds = [];
      p.sum = o.sum;
      return p;
    } catch (e) { return null; }
  }
  function ledgerWrite67(rec) {
    try {
      var key = ledgerKey67();
      var prevRaw = null; try { prevRaw = storageGet(key); } catch (e0) { prevRaw = null; }
      var payload = { v: 1, slot: rec.slot || slot67(), rev: rec.rev | 0, cash: cent67(rec.cash), cur: rec.cur || 'hotel',
        txIds: (rec.txIds || []).slice(-160), last: rec.last || null, updatedAt: rec.updatedAt || Date.now() };
      var body = JSON.stringify(payload);
      var sum = hashStr(body);
      var full = '{"v":1,"sum":"' + sum + '","body":' + JSON.stringify(body) + '}';
      if (!storageSet(key, full)) return { ok: false, prevRaw: prevRaw };
      var back = storageGet(key);
      if (!back) return { ok: false, prevRaw: prevRaw };
      var o = null; try { o = JSON.parse(back); } catch (e1) { o = null; }
      if (!o || typeof o.body !== 'string' || hashStr(o.body) !== o.sum || o.sum !== sum) return { ok: false, prevRaw: prevRaw };
      return { ok: true, prevRaw: prevRaw, sum: sum, body: body };
    } catch (e) { return { ok: false, prevRaw: null }; }
  }
  function ledgerRestorePrev67(prevRaw) {
    try {
      var key = ledgerKey67();
      if (prevRaw === null || prevRaw === undefined) { if (typeof localStorage !== 'undefined' && localStorage.removeItem) localStorage.removeItem(key); }
      else if (typeof localStorage !== 'undefined' && localStorage.setItem) localStorage.setItem(key, String(prevRaw));
    } catch (e) {}
  }
  /* 원장 확보 — 없으면 생성(호출 시점에서만), G.cash 와 어긋나면 스냅샷(G.cash) 기준으로 재정합 */
  function ledgerEnsure67() {
    try {
      var g = G67(); if (!g) return null;
      var led = ledgerRead67();
      if (!led) {
        var rec = { v: 1, slot: slot67(), rev: 1, cash: cent67(g.cash), cur: state67().cur, txIds: ['seed:' + slot67()],
          last: { id: 'seed', delta: 0, reason: 'seed', at: Date.now() }, updatedAt: Date.now() };
        var w = ledgerWrite67(rec);
        if (!w.ok) { M67.stats.ledgerFails++; return null; }
        return rec;
      }
      if (Math.abs((Number(led.cash) || 0) - (Number(g.cash) || 0)) > 0.004 || (led.cur || 'hotel') !== state67().cur) {
        M67.stats.reconciles++;
        var rec2 = clone67(led); rec2.rev = (led.rev | 0) + 1; rec2.cash = cent67(g.cash); rec2.cur = state67().cur; rec2.updatedAt = Date.now();
        rec2.last = { id: 'reconcile:' + rec2.rev, delta: cent67((Number(g.cash) || 0) - (Number(led.cash) || 0)), reason: 'reconcile', at: rec2.updatedAt };
        rec2.txIds = (rec2.txIds || []).slice(-160); rec2.txIds.push(rec2.last.id);
        var w2 = ledgerWrite67(rec2);
        if (!w2.ok) { M67.stats.ledgerFails++; return null; }
        return rec2;
      }
      return led;
    } catch (e) { M67.stats.ledgerFails++; return null; }
  }
  /* 원자적 지출/수입 — txId 중복은 무동작(멱등), 원장 read-back 실패 시 G.cash 불변(fail-closed) */
  function tx67(txId, delta, reason) {
    try {
      var g = G67(); if (!g) return { ok: false, reason: 'no_game' };
      if (!txId) return { ok: false, reason: 'no_txid' };
      var led = ledgerEnsure67(); if (!led) { M67.stats.txFail++; return { ok: false, reason: 'no_ledger' }; }
      if ((led.txIds || []).indexOf(txId) !== -1) { M67.stats.dupTx++; return { ok: true, dup: true, cash: cent67(g.cash), led: led }; }
      delta = cent67(delta);
      var next = cent67((Number(g.cash) || 0) + delta);
      if (delta < 0 && next < 0) { M67.stats.txFail++; return { ok: false, reason: 'cash', cash: g.cash }; }
      var rec = clone67(led);
      rec.rev = (led.rev | 0) + 1; rec.cash = next; rec.cur = state67().cur; rec.updatedAt = Date.now();
      rec.last = { id: txId, delta: delta, reason: reason || '', at: rec.updatedAt };
      rec.txIds = (rec.txIds || []).slice(-160); rec.txIds.push(txId);
      var w = ledgerWrite67(rec);
      if (!w.ok) { M67.stats.ledgerFails++; M67.stats.txFail++; return { ok: false, reason: 'ledger_write' }; }
      g.cash = next; M67.stats.txOk++;
      return { ok: true, cash: next, led: rec };
    } catch (e) { M67.stats.txFail++; return { ok: false, reason: 'exception' }; }
  }
  /* 호텔 쪽 저장(수입/지출 직접 변경) 후 원장 미러 동기화 — 실패해도 저장은 유지(다음 tx 에서 재정합) */
  function ledgerSync67() {
    try {
      var led = ledgerRead67(); if (!led) return;
      var g = G67(); if (!g) return;
      var cur = state67().cur;
      if (Math.abs((Number(led.cash) || 0) - (Number(g.cash) || 0)) > 0.004 || (led.cur || 'hotel') !== cur) {
        var rec = clone67(led); rec.rev = (led.rev | 0) + 1; rec.cash = cent67(g.cash); rec.cur = cur; rec.updatedAt = Date.now();
        rec.last = { id: 'sync:' + rec.rev, delta: 0, reason: 'save_sync', at: rec.updatedAt };
        rec.txIds = (rec.txIds || []).slice(-160); rec.txIds.push(rec.last.id);
        ledgerWrite67(rec);
      }
    } catch (e) {}
  }

  /* ======================================================================
   * 4) 계산 — 시설 수입 · 시너지 · 업그레이드 비용 · 시티 평판
   * ====================================================================== */
  function totalLv67(city, key) {
    if (!city || !city.sectors) return 0;
    var si = -1; for (var i = 0; i < M67_SECTORS.length; i++) if (M67_SECTORS[i].key === key) { si = i; break; }
    if (si < 0) return 0;
    var sec = city.sectors[si]; if (!sec || !sec.unlocked) return 0;
    var s = 0; for (var j = 0; j < sec.buildings.length; j++) s += sec.buildings[j].lv;
    return s;
  }
  function points67(city) {
    var s = 0; if (!city || !city.sectors) return 0;
    for (var i = 0; i < city.sectors.length; i++) { var sec = city.sectors[i]; if (!sec || !sec.unlocked) continue; for (var j = 0; j < sec.buildings.length; j++) s += sec.buildings[j].lv; }
    return s;
  }
  function rep67(city) {
    var pts = points67(city); var need = M67_BAL.repNeed;
    var prog = need > 0 ? Math.min(1, pts / need) : 0;
    var rep = Math.round((1 + 3 * prog) * 100) / 100;
    return { points: pts, need: need, progress: prog, rep: rep, reached: rep >= 3.999 };
  }
  function income67(city, si, b) {
    var def = facDef67(si, b); if (!def) return 0;
    var sc = M67_SECTORS[si];
    var base = def.per * Math.pow(b.lv, def.lvPow || 1);
    var mul = 1;
    var bankLv = totalLv67(city, 'bank') - (sc.key === 'bank' ? b.lv : 0);
    var gameLv = totalLv67(city, 'game') - (sc.key === 'game' ? b.lv : 0);
    if (bankLv > 0) mul *= 1 + M67_BAL.bankAllBonus * bankLv;
    if (gameLv > 0) mul *= 1 + M67_BAL.gameFanBonus * gameLv;
    if (sc.key === 'soft' || sc.key === 'trade') { var r = totalLv67(city, 'robot'); if (r > 0) mul *= 1 + M67_BAL.robotSynBonus * r; }
    if (sc.key === 'game' || sc.key === 'trade') { var sf = totalLv67(city, 'soft'); if (sf > 0) mul *= 1 + M67_BAL.softSynBonus * sf; }
    return Math.max(1, Math.round(base * mul));
  }
  function upgradeCost67(b, si) {
    var def = facDef67(si, b); if (!def) return 0;
    if (b.lv >= M67_BAL.maxLv) return 0;
    return Math.round(def.cost * Math.pow(M67_BAL.costMul, b.lv));
  }
  function synergyInfo67(city, si, b) {
    var sc = M67_SECTORS[si]; var out = [];
    var bankLv = totalLv67(city, 'bank') - (sc.key === 'bank' ? b.lv : 0);
    var gameLv = totalLv67(city, 'game') - (sc.key === 'game' ? b.lv : 0);
    if (bankLv > 0) out.push('🏦 은행 +' + Math.round(M67_BAL.bankAllBonus * bankLv * 100) + '%');
    if (gameLv > 0) out.push('🎮 팬덤 +' + Math.round(M67_BAL.gameFanBonus * gameLv * 100) + '%');
    if (sc.key === 'soft' || sc.key === 'trade') { var r = totalLv67(city, 'robot'); if (r > 0) out.push('🤖 로봇 +' + Math.round(M67_BAL.robotSynBonus * r * 100) + '%'); }
    if (sc.key === 'game' || sc.key === 'trade') { var sf = totalLv67(city, 'soft'); if (sf > 0) out.push('💻 소프트 +' + Math.round(M67_BAL.softSynBonus * sf * 100) + '%'); }
    return out;
  }

  /* ======================================================================
   * 5) 해금 게이트 · 구역 해금 · 자금 액션
   * ====================================================================== */
  function unlockInfo67() {
    var st = state67();
    var stars = repStars67(); var cash = G67() ? (Number(G67().cash) || 0) : 0;
    var need = M67_BAL.unlockStars, cost = M67_BAL.unlockCost;
    var starsOk = stars >= need - 1e-9, cashOk = cash >= cost - 1e-9;
    return { stars: stars, needStars: need, cost: cost, cash: cash, starsOk: starsOk, cashOk: cashOk, unlocked: !!st.unlocked, ok: !st.unlocked && starsOk && cashOk };
  }
  function unlock67() {
    try {
      var st = state67();
      if (st.unlocked) return { ok: true, already: true, cur: st.cur };
      var info = unlockInfo67();
      if (!info.starsOk) { toast67('⭐ 1호점 평판 ★4.0 달성 후 열려요 · 지금 ★' + info.stars.toFixed(1)); sfx67('err'); return { ok: false, reason: 'stars', info: info }; }
      if (!info.cashOk) { toast67('💰 오픈 투자금 ' + fmt67(info.cost) + '원이 필요해요'); sfx67('err'); return { ok: false, reason: 'cash', info: info }; }
      var tx = tx67('unlock:' + slot67() + ':city', -info.cost, 'unlock_city');
      if (!tx.ok) { toast67('⚠️ 통합 지갑 기록 실패 — 잠시 후 다시 시도해 주세요'); return { ok: false, reason: 'ledger' }; }
      if (tx.dup) return { ok: true, already: true };
      st.unlocked = true; st.unlockedAt = Date.now(); st.city = newCity67(); st.cur = 'hotel';
      var sw = switch67('city', { skipUnlockModal: true });
      if (!sw.ok) { toast67('⚠️ 저장 실패 — 잠시 후 다시 시도해 주세요'); return { ok: false, reason: 'switch' }; }
      M67.stats.unlocks++;
      try { sfx67('questDone'); } catch (e0) {}
      toast67('🎉 호텔 평판 ★4.0 달성! 이제 호텔 너머, 나홀로 도시 키우기가 열렸어요!');
      return { ok: true, unlocked: true, cash: G67().cash, cur: state67().cur };
    } catch (e) { M67.stats.errors++; return { ok: false, reason: 'exception' }; }
  }
  function sectorInfo67(si) {
    si = si | 0; var sc = M67_SECTORS[si]; if (!sc) return null;
    var st = state67(); var city = st.city; var sec = sec67(city, si);
    var pts = city ? points67(city) : 0;
    var cost = sc.unlock ? sc.unlock.cost : 0, needPts = sc.unlock ? sc.unlock.points : 0;
    var unlocked = !!(sec && sec.unlocked);
    var cash = G67() ? (Number(G67().cash) || 0) : 0;
    return { si: si, key: sc.key, name: sc.name, short: sc.short, emoji: sc.emoji, unlocked: unlocked, cost: cost, needPoints: needPts,
      points: pts, pointsOk: pts >= needPts, cashOk: cash >= cost, cash: cash, ok: !unlocked && pts >= needPts && cash >= cost, cur: city ? city.cur : 0 };
  }
  function unlockSector67(si) {
    try {
      si = si | 0; var st = state67(); var city = st.city; if (!st.unlocked || !city) return { ok: false, reason: 'locked' };
      var sc = M67_SECTORS[si]; var sec = sec67(city, si); if (!sc || !sec) return { ok: false, reason: 'range' };
      if (sec.unlocked) { switchSector67(si); return { ok: true, already: true }; }
      var info = sectorInfo67(si);
      if (!info.pointsOk) { toast67('🏙️ 도시 점수 ' + info.needPoints + ' 필요 · 지금 ' + info.points); sfx67('err'); return { ok: false, reason: 'points', info: info }; }
      if (!info.cashOk) { toast67('💰 ' + fmtS67(info.cost) + '원이 필요해요'); sfx67('err'); return { ok: false, reason: 'cash', info: info }; }
      var tx = tx67('sec:' + slot67() + ':' + sc.key, -info.cost, 'unlock_sector:' + sc.key);
      if (!tx.ok) { toast67('⚠️ 통합 지갑 기록 실패'); return { ok: false, reason: 'ledger' }; }
      if (tx.dup) return { ok: true, already: true };
      sec.unlocked = true; city.cur = si; M67.stats.sectorUnlocks++;
      sfx67('fanfare'); save67(true); applyMode67();
      return { ok: true, si: si, cash: G67().cash };
    } catch (e) { M67.stats.errors++; return { ok: false, reason: 'exception' }; }
  }
  function build67(idx, facId) {
    try {
      var st = state67(); if (!st.unlocked || !st.city) return { ok: false, reason: 'locked' };
      var city = st.city; var si = city.cur | 0; var sec = sec67(city, si); var sc = M67_SECTORS[si];
      if (!sec || !sec.unlocked) return { ok: false, reason: 'sector_locked' };
      idx = idx | 0; if (idx < 0 || idx >= M67_BAL.gridW * M67_BAL.gridH) return { ok: false, reason: 'range' };
      if (facAt67(sec, idx) !== -1) return { ok: false, reason: 'occupied' };
      var def = M67_FAC[sc.key][facId]; if (!def) return { ok: false, reason: 'fac' };
      var cost = def.cost; var g = G67();
      if (g.cash < cost) { toast67('💰 자금 부족 · ' + fmtS67(cost) + '원 필요'); sfx67('err'); return { ok: false, reason: 'cash', cost: cost, cash: g.cash }; }
      st.txSeq = (st.txSeq | 0) + 1;
      var tx = tx67('build:' + st.txSeq, -cost, 'build:' + def.id);
      if (!tx.ok) { toast67('⚠️ 통합 지갑 기록 실패 — 건설 취소'); return { ok: false, reason: 'ledger' }; }
      var b = { id: city.seq++, f: def.id, x: idx % M67_BAL.gridW, y: Math.floor(idx / M67_BAL.gridW), lv: 1, tm: 0, ready: 0, n: 0 };
      sec.buildings.push(b); city.stats.built++; M67.stats.built++;
      sfx67('place'); float67(si, b, def.emoji + ' 건설!', '#ffffff');
      if (sc.cheer) toastCity67(sc.emoji + ' ' + sc.cheer);
      updateHud67(); save67(false);
      return { ok: true, bi: sec.buildings.length - 1, building: b, cost: cost, cash: g.cash };
    } catch (e) { M67.stats.errors++; return { ok: false, reason: 'exception' }; }
  }
  function upgrade67(bi) {
    try {
      var st = state67(); var city = st.city; if (!st.unlocked || !city) return { ok: false, reason: 'locked' };
      var si = city.cur | 0; var sec = sec67(city, si); var b = sec && sec.buildings[bi | 0]; if (!b) return { ok: false, reason: 'no_building' };
      var def = facDef67(si, b); if (!def) return { ok: false, reason: 'fac' };
      if (b.lv >= M67_BAL.maxLv) return { ok: false, reason: 'max' };
      var cost = upgradeCost67(b, si); var g = G67();
      if (g.cash < cost) { toast67('💰 자금 부족 · ' + fmtS67(cost) + '원 필요'); sfx67('err'); return { ok: false, reason: 'cash', cost: cost }; }
      st.txSeq = (st.txSeq | 0) + 1;
      var tx = tx67('upg:' + st.txSeq, -cost, 'upgrade:' + def.id);
      if (!tx.ok) { toast67('⚠️ 통합 지갑 기록 실패 — 업그레이드 취소'); return { ok: false, reason: 'ledger' }; }
      b.lv++; city.stats.upgrades++; M67.stats.upgrades++;
      sfx67('fanfare'); float67(si, b, '⬆️ Lv.' + b.lv, '#fff2a8');
      updateHud67(); save67(false);
      return { ok: true, lv: b.lv, cost: cost, cash: g.cash };
    } catch (e) { M67.stats.errors++; return { ok: false, reason: 'exception' }; }
  }
  function collectReady67(bi) {
    try {
      var st = state67(); var city = st.city; if (!st.unlocked || !city) return { ok: false, reason: 'locked' };
      var si = city.cur | 0; var sec = sec67(city, si); var b = sec && sec.buildings[bi | 0]; if (!b) return { ok: false, reason: 'no_building' };
      var def = facDef67(si, b); if (!def) return { ok: false, reason: 'fac' };
      if (def.kind !== 'collect' || !b.ready) return { ok: false, reason: 'not_ready' };
      var inc = income67(city, si, b);
      b.n = (b.n | 0) + 1;
      var tx = tx67('col:' + b.id + ':' + b.n, inc, 'collect:' + def.id);
      if (!tx.ok) { toast67('⚠️ 통합 지갑 기록 실패 — 수확 취소'); return { ok: false, reason: 'ledger' }; }
      b.ready = 0; b.tm = 0; city.stats.collects++; city.stats.earned += inc; M67.stats.collects++;
      sfx67('fanfare'); float67(si, b, '+' + fmt67(inc) + '원', '#ffe08a');
      try { sfx67('coin'); } catch (e0) {}
      updateHud67(); save67(false);
      return { ok: true, income: inc, cash: G67().cash };
    } catch (e) { M67.stats.errors++; return { ok: false, reason: 'exception' }; }
  }
  function tick67(dt) {
    try {
      var st = state67(); if (!st.unlocked || !st.city) return { ok: false };
      var city = st.city; var g = G67(); if (!g) return { ok: false };
      dt = Number(dt) || 0; if (dt < 0) dt = 0; if (dt > 600) dt = 600;
      if (dt > 0) {
        city.t = (city.t || 0) + dt;
        for (var si = 0; si < city.sectors.length; si++) {
          var sec = city.sectors[si]; if (!sec || !sec.unlocked) continue;
          for (var i = 0; i < sec.buildings.length; i++) {
            var b = sec.buildings[i]; var def = facDef67(si, b); if (!def) continue;
            if (def.kind === 'collect') {
              if (!b.ready) {
                b.tm = (b.tm || 0) + dt;
                if (b.tm >= def.cycle) { b.tm = def.cycle; b.ready = 1; M67.stats.ready = (M67.stats.ready || 0) + 1; if (M67.visible) { float67(si, b, (def.emoji || '') + ' 준비!', '#9fe0ff'); sfx67('ding'); } }
              }
            } else {
              b.tm = (b.tm || 0) + dt;
              var guard = 0;
              while (b.tm >= def.cycle && guard < 40) {
                b.tm -= def.cycle; guard++;
                var inc = income67(city, si, b);
                b.n = (b.n | 0) + 1;
                var tx = tx67('inc:' + b.id + ':' + b.n, inc, 'income:' + def.id);
                if (tx.ok) {
                  city.stats.earned += inc; city.stats.auto += inc; M67.stats.autoPays++;
                  if (M67.visible) float67(si, b, '+' + fmt67(inc) + '원', '#ffe08a');
                } else { b.tm += def.cycle; break; }
              }
            }
          }
        }
      }
      return { ok: true, t: city.t, cash: g.cash };
    } catch (e) { M67.stats.errors++; return { ok: false }; }
  }

  /* ======================================================================
   * 6) 지점 전환 (호텔 ↔ 시티) — 미리보기/모달 정리 · 원장 커밋 · 저장
   * ====================================================================== */
  function flush67() {
    try { if (typeof window !== 'undefined' && typeof window.__HA_M63_FLUSH__ === 'function') window.__HA_M63_FLUSH__('branch'); } catch (e0) {}
    try { if (typeof m43CancelPreset === 'function') m43CancelPreset(true); } catch (e1) {}
    try { if (typeof m43SetGhost === 'function') m43SetGhost(null); } catch (e2) {}
    try { if (window.__HA_M58__ && typeof window.__HA_M58__.deselect === 'function') window.__HA_M58__.deselect(); } catch (e3) {}
    try { if (window.__HA_M63__ && typeof window.__HA_M63__.closeMore === 'function') window.__HA_M63__.closeMore(); } catch (e4) {}
    try { var t = document.getElementById('toast'); if (t) t.classList.remove('show'); } catch (e5) {}
    M67.floats = [];
  }
  function switch67(target, opts) {
    opts = opts || {};
    try {
      if (target !== 'hotel' && target !== 'city') return { ok: false, reason: 'bad_target' };
      var st = state67();
      if (target === 'city' && !st.unlocked) { if (!opts.skipUnlockModal) openUnlock67(); return { ok: false, reason: 'locked' }; }
      if (st.cur === target && !opts.force) { applyMode67(); return { ok: true, same: true, cur: target }; }
      var prev = st.cur;
      flush67();
      try { closeModal(); } catch (e0) {}
      var swSeq = (st.swSeq | 0) + 1;
      var swId = 'sw:' + slot67() + ':' + swSeq + ':' + target;
      var led = ledgerEnsure67();
      if (!led) { toast67('⚠️ 통합 지갑 기록 실패 — 전환 취소'); return { ok: false, reason: 'ledger' }; }
      var prevRaw = null;
      if ((led.txIds || []).indexOf(swId) === -1) {
        var rec = clone67(led);
        rec.rev = (led.rev | 0) + 1; rec.cash = cent67(G67().cash); rec.cur = target; rec.updatedAt = Date.now();
        rec.last = { id: swId, delta: 0, reason: 'switch:' + target, at: rec.updatedAt };
        rec.txIds = (rec.txIds || []).slice(-160); rec.txIds.push(swId);
        var w = ledgerWrite67(rec);
        if (!w.ok) { M67.stats.ledgerFails++; toast67('⚠️ 통합 지갑 기록 실패 — 전환 취소'); return { ok: false, reason: 'ledger' }; }
        prevRaw = w.prevRaw;
      }
      st.cur = target; st.swSeq = swSeq;
      var saved = false; try { saved = saveState(true); } catch (e1) { saved = false; }
      if (saved === false) {
        st.cur = prev; st.swSeq = swSeq - 1;
        ledgerRestorePrev67(prevRaw);
        toast67('⚠️ 저장 실패 — 전환 취소');
        return { ok: false, reason: 'save' };
      }
      ledgerSync67();
      M67.stats.switches++;
      applyMode67();
      return { ok: true, cur: target, seq: swSeq, cash: G67().cash };
    } catch (e) { M67.stats.errors++; return { ok: false, reason: 'exception' }; }
  }
  function switchSector67(si) {
    try {
      si = si | 0; var st = state67(); var city = st.city; if (!st.unlocked || !city) return { ok: false, reason: 'locked' };
      var sec = sec67(city, si); if (!sec) return { ok: false, reason: 'range' };
      if (!sec.unlocked) { openSectorUnlock67(si); return { ok: false, reason: 'sector_locked' }; }
      if (city.cur === si) return { ok: true, same: true };
      city.cur = si; M67.floats = [];
      try { closeModal(); } catch (e0) {}
      save67(false);
      updateHud67(); renderNow67();
      return { ok: true, cur: si, key: M67_SECTORS[si].key };
    } catch (e) { return { ok: false, reason: 'exception' }; }
  }

  /* ======================================================================
   * 7) 스타일 · DOM
   * ====================================================================== */
  function injectStyle67() {
    try {
      if (document.getElementById('m67Style')) return;
      var st = document.createElement('style'); st.id = 'm67Style';
      st.textContent = '' +
        /* --- 호텔 상단 지점 스위처 --- */
        '.m67-sw{margin-left:auto;display:flex;gap:3px;align-items:center;flex-shrink:0;}' +
        '.m67-sw-b{display:inline-flex;align-items:center;justify-content:center;min-height:26px;padding:2px 7px;border-radius:999px;border:1.4px solid #e6c48a;background:rgba(255,252,244,.95);color:#5a3d18;font-size:10.5px;font-weight:800;line-height:1.1;white-space:nowrap;cursor:pointer;font-family:inherit;box-sizing:border-box;}' +
        '.m67-sw-b.on{background:linear-gradient(180deg,#fff3c4,#ffd9e6);border-color:#f0a53a;}' +
        '.m67-sw-b.lock{background:#f1ece1;color:#7a6a55;border-color:#d9cdb8;}' +
        '.m67-sw.compact .m67-sw-b{padding:2px 5px;font-size:10px;}' +
        /* --- 시티 모드: 호텔 화면 정리 --- */
        'body.m67-city .app .topbar,body.m67-city .app .viewport,body.m67-city .app .dock{visibility:hidden !important;}' +
        /* --- 시티 오버레이 --- */
        '#m67City{position:fixed;inset:0;z-index:30;display:flex;flex-direction:column;box-sizing:border-box;font-family:inherit;color:#eaf1ff;' +
          'background:linear-gradient(180deg,#0a1230 0%,#142349 55%,#0c1226 100%);padding-top:max(4px,env(safe-area-inset-top));padding-bottom:max(4px,env(safe-area-inset-bottom));overflow:hidden;}' +
        '#m67City[hidden]{display:none !important;}' +
        '.m67c-head{position:relative;flex:0 0 auto;padding:6px 10px 4px;display:flex;flex-direction:column;gap:4px;box-sizing:border-box;}' +
        '.m67c-row1{display:flex;align-items:center;gap:6px;min-width:0;}' +
        '.m67c-brand{font-size:13px;font-weight:900;letter-spacing:-.02em;color:#ffe9a8;white-space:nowrap;}' +
        '.m67c-wallet{margin-left:auto;display:inline-flex;align-items:center;gap:3px;padding:3px 10px;border-radius:999px;background:rgba(255,235,180,.14);border:1.4px solid rgba(255,215,120,.55);color:#ffe9a8;font-size:13px;font-weight:900;white-space:nowrap;}' +
        '.m67c-row2{display:flex;align-items:center;gap:6px;min-width:0;}' +
        '.m67c-sec{display:inline-flex;align-items:center;gap:3px;font-size:11.5px;font-weight:900;color:#dbe8ff;white-space:nowrap;}' +
        '.m67c-repwrap{display:flex;align-items:center;gap:5px;margin-left:auto;min-width:0;}' +
        '.m67c-repTxt{font-size:10.5px;font-weight:900;color:#ffe9a8;white-space:nowrap;}' +
        '.m67c-gauge{width:64px;height:8px;border-radius:999px;background:rgba(255,255,255,.14);overflow:hidden;flex:0 0 auto;}' +
        '.m67c-gauge i{display:block;height:100%;width:0%;border-radius:999px;background:linear-gradient(90deg,#ffd35c,#ff9d5c);transition:width .25s ease;}' +
        '.m67c-pts{font-size:10px;font-weight:800;color:#bfd0f0;white-space:nowrap;}' +
        '.m67c-row3{display:flex;align-items:center;gap:6px;min-width:0;}' +
        '.m67c-switch{display:flex;gap:3px;align-items:center;flex:0 0 auto;}' +
        '.m67c-sw{display:inline-flex;align-items:center;justify-content:center;min-height:26px;padding:2px 8px;border-radius:999px;border:1.4px solid rgba(255,215,120,.5);background:rgba(255,255,255,.08);color:#dbe8ff;font-size:10.5px;font-weight:800;white-space:nowrap;font-family:inherit;cursor:pointer;box-sizing:border-box;}' +
        '.m67c-sw.on{background:linear-gradient(180deg,#ffe9a8,#ffc97a);border-color:#ffd35c;color:#3d2a08;}' +
        '.m67c-teaser{margin-left:auto;font-size:9.5px;font-weight:800;color:#9fb4e0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0;}' +
        '.m67c-teaser.done{color:#ffe08a;}' +
        '.m67c-stage{position:relative;flex:1 1 auto;min-height:0;margin:0 6px;border-radius:16px;overflow:hidden;border:1.4px solid rgba(255,255,255,.10);background:#0a0f22;}' +
        '#m67Canvas{display:block;width:100%;height:100%;touch-action:manipulation;}' +
        '.m67c-toast{position:absolute;left:50%;bottom:10px;transform:translateX(-50%) translateY(4px);z-index:5;background:rgba(20,28,52,.94);color:#fff;border:1.2px solid rgba(255,215,120,.4);padding:6px 13px;border-radius:999px;font-size:11.5px;font-weight:800;opacity:0;pointer-events:none;transition:opacity .2s ease,transform .2s ease;white-space:nowrap;max-width:calc(100% - 16px);overflow:hidden;text-overflow:ellipsis;}' +
        '.m67c-toast.show{opacity:1;transform:translateX(-50%) translateY(0);}' +
        /* 우측 5개 구역 레일 (1호점 1F~5F 레일에 대응) */
        '.m67c-rail{position:absolute;right:4px;top:8px;z-index:4;display:flex;flex-direction:column;gap:4px;width:50px;box-sizing:border-box;}' +
        '.m67r-btn{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1px;min-height:44px;padding:3px 1px;border-radius:10px;border:1.4px solid rgba(255,255,255,.18);background:rgba(16,24,48,.86);color:#dbe8ff;font-family:inherit;cursor:pointer;box-sizing:border-box;width:50px;}' +
        '.m67r-btn b{font-size:9.5px;font-weight:900;letter-spacing:-.03em;white-space:nowrap;line-height:1.1;}' +
        '.m67r-btn small{font-size:8px;font-weight:800;color:#9fb4e0;white-space:nowrap;line-height:1.1;}' +
        '.m67r-btn.on{background:linear-gradient(180deg,#ffe9a8,#ffc97a);border-color:#ffd35c;color:#3d2a08;box-shadow:0 3px 10px rgba(255,180,60,.35);}' +
        '.m67r-btn.on small{color:#5a3d18;}' +
        '.m67r-btn.locked{background:rgba(10,14,28,.78);color:#8494b8;border-style:dashed;}' +
        '.m67r-btn.locked small{color:#7d8db0;}' +
        '.m67r-btn.next{border-color:rgba(255,215,120,.75);animation:m67Pulse 1s ease-in-out infinite alternate;}' +
        '@keyframes m67Pulse{0%{box-shadow:0 0 0 rgba(255,215,120,0)}100%{box-shadow:0 0 10px rgba(255,215,120,.55)}}' +
        /* 하단 범례 (현재 구역 전용 시설) */
        '.m67c-foot{flex:0 0 auto;padding:5px 8px 4px;display:flex;flex-direction:column;gap:3px;box-sizing:border-box;}' +
        '.m67c-legend{display:grid;grid-template-columns:repeat(4,1fr);gap:4px;align-items:stretch;}' +
        '.m67c-lb{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:0;min-height:38px;padding:2px 2px;border-radius:10px;border:1.3px solid rgba(255,255,255,.18);background:rgba(18,28,56,.82);color:#eaf1ff;font-size:9px;font-weight:800;white-space:nowrap;font-family:inherit;cursor:pointer;box-sizing:border-box;min-width:0;overflow:hidden;text-overflow:ellipsis;line-height:1.15;}' +
        '.m67c-lb em{font-style:normal;color:#ffe08a;font-size:9px;line-height:1.1;}' +
        '.m67c-hint{text-align:center;font-size:9px;font-weight:800;color:#8fa4cc;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}' +
        /* 모달 내부 */
        '.m67m-sub{font-size:12px;font-weight:800;color:#5a3d18;text-align:center;margin-bottom:6px;}' +
        '.m67m-grid{display:grid;grid-template-columns:1fr 1fr;gap:6px;}' +
        '.m67m-card{display:flex;flex-direction:column;align-items:center;gap:1px;padding:7px 4px;border-radius:12px;border:1.5px solid #e6c48a;background:linear-gradient(180deg,#fffdf6,#fff3dc);color:#5a3d18;font-family:inherit;cursor:pointer;box-sizing:border-box;}' +
        '.m67m-card .m67m-ico{font-size:24px;line-height:1.1;}' +
        '.m67m-card b{font-size:12px;font-weight:900;}' +
        '.m67m-card small{font-size:9.5px;font-weight:800;color:#8a6a40;}' +
        '.m67m-card em{font-style:normal;font-size:11.5px;font-weight:900;color:#c05a12;}' +
        '.m67m-card.lack{opacity:.55;filter:grayscale(.4);}' +
        '.m67m-foot{margin-top:7px;text-align:center;font-size:9.5px;font-weight:800;color:#8a6a40;}' +
        '.m67b-head{display:flex;align-items:center;gap:8px;margin-bottom:5px;}' +
        '.m67b-ico{font-size:30px;line-height:1;}' +
        '.m67b-name{font-size:15px;font-weight:900;color:#5a3d18;}' +
        '.m67b-lv{font-size:11px;font-weight:900;color:#c05a12;}' +
        '.m67b-row{display:flex;justify-content:space-between;align-items:center;gap:6px;padding:5px 8px;margin-top:4px;border-radius:9px;background:#fff7e6;border:1px solid #eedaae;font-size:11.5px;font-weight:800;color:#6b4a20;}' +
        '.m67b-row b{font-weight:900;color:#3d2a08;}' +
        '.m67b-ready{margin-top:6px;padding:6px 8px;border-radius:10px;background:linear-gradient(180deg,#fff3c4,#ffe08a);border:1.5px solid #f0a53a;text-align:center;font-size:12px;font-weight:900;color:#7a3c06;}' +
        '.m67b-acts{display:flex;gap:5px;margin-top:9px;}' +
        '.m67b-btn{flex:1 1 auto;min-height:40px;padding:6px 8px;border-radius:12px;border:1.5px solid #e6c48a;background:#fffdf6;color:#5a3d18;font-size:12px;font-weight:900;font-family:inherit;cursor:pointer;box-sizing:border-box;}' +
        '.m67b-btn.go{background:linear-gradient(180deg,#ffe9a8,#ffc97a);border-color:#f0a53a;}' +
        '.m67b-btn:disabled{opacity:.5;}' +
        '.m67u-hero{text-align:center;font-size:17px;font-weight:900;color:#3d2a08;}' +
        '.m67u-sub{text-align:center;font-size:11px;font-weight:800;color:#8a6a40;margin:2px 0 8px;}' +
        '.m67u-row{display:flex;justify-content:space-between;align-items:center;padding:6px 9px;margin-top:5px;border-radius:10px;background:#fff7e6;border:1px solid #eedaae;font-size:12px;font-weight:800;color:#6b4a20;}' +
        '.m67u-row b{font-weight:900;color:#3d2a08;}' +
        '.m67u-bar{height:9px;border-radius:999px;background:#eadfc6;overflow:hidden;margin-top:4px;}' +
        '.m67u-bar i{display:block;height:100%;border-radius:999px;background:linear-gradient(90deg,#ffd35c,#ff9d5c);}' +
        '.m67u-go{display:block;width:100%;margin-top:10px;min-height:44px;border-radius:13px;border:1.5px solid #f0a53a;background:linear-gradient(180deg,#ffe9a8,#ffc97a);color:#3d2a08;font-size:14px;font-weight:900;font-family:inherit;cursor:pointer;}' +
        '.m67u-go.off{opacity:.5;filter:grayscale(.35);}' +
        '.m67u-foot{margin-top:7px;text-align:center;font-size:9.5px;font-weight:800;color:#8a6a40;}' +
        '.m67-rm-bar{height:7px;border-radius:999px;background:#eadfc6;overflow:hidden;margin:3px 0 6px;}' +
        '.m67-rm-bar i{display:block;height:100%;border-radius:999px;background:linear-gradient(90deg,#ffd35c,#ff9d5c);}' +
        '.m67-rm-city{cursor:pointer;}' +
        '';
      document.head.appendChild(st);
    } catch (e) {}
  }

  function ensureSwitch67() {
    try {
      var host = document.querySelector('.toprow2'); if (!host) return null;
      var el = document.getElementById('m67Switch');
      if (el) { if (el.parentNode !== host) host.appendChild(el); return el; }
      el = document.createElement('div'); el.id = 'm67Switch'; el.className = 'm67-sw'; el.setAttribute('role', 'group'); el.setAttribute('aria-label', '지점 전환');
      el.innerHTML = '<button type="button" class="m67-sw-b" data-m67sw="hotel">🏨 호텔</button><button type="button" class="m67-sw-b" data-m67sw="city">🔒 도시 ★4.0</button>';
      host.appendChild(el);
      return el;
    } catch (e) { return null; }
  }
  function ensureCity67() {
    try {
      var el = document.getElementById('m67City');
      if (el) return el;
      el = document.createElement('div'); el.id = 'm67City'; el.hidden = true; el.setAttribute('role', 'region'); el.setAttribute('aria-label', '나홀로 도시 키우기');
      el.innerHTML = '' +
        '<div class="m67c-head">' +
          '<div class="m67c-row1">' +
            '<span class="m67c-brand">🏙️ 나홀로 도시 키우기</span>' +
            '<span class="m67c-wallet" id="m67Wallet">💰 0</span>' +
          '</div>' +
          '<div class="m67c-row2">' +
            '<span class="m67c-sec" id="m67SecName">🤖 로봇공장</span>' +
            '<div class="m67c-repwrap">' +
              '<span class="m67c-repTxt" id="m67RepTxt">⭐ 1.0 / ★4.0</span>' +
              '<div class="m67c-gauge"><i id="m67RepBar"></i></div>' +
              '<span class="m67c-pts" id="m67Pts">점수 0/30</span>' +
            '</div>' +
          '</div>' +
          '<div class="m67c-row3">' +
            '<div class="m67c-switch">' +
              '<button type="button" class="m67c-sw" data-m67sw="hotel">🏨 호텔</button>' +
              '<button type="button" class="m67c-sw on" data-m67sw="city">🏙️ 도시</button>' +
            '</div>' +
            '<span class="m67c-teaser" id="m67Teaser">3단계 🔒 게임회사 키우기 · ★4.0 해금</span>' +
          '</div>' +
        '</div>' +
        '<div class="m67c-stage">' +
          '<canvas id="m67Canvas"></canvas>' +
          '<div class="m67c-rail" id="m67Rail" role="navigation" aria-label="도시 구역 전환"></div>' +
          '<div class="m67c-toast" id="m67Toast"></div>' +
        '</div>' +
        '<div class="m67c-foot">' +
          '<div class="m67c-legend" id="m67Legend"></div>' +
          '<div class="m67c-hint" id="m67Hint">빈 땅 탭 → 건설 · 시설 탭 → 업그레이드/수확</div>' +
        '</div>';
      document.body.appendChild(el);
      var raill = el.querySelector('#m67Rail');
      var rh = '';
      for (var i = 0; i < M67_SECTORS.length; i++) {
        var sc = M67_SECTORS[i];
        rh += '<button type="button" class="m67r-btn" data-m67sec="' + i + '" aria-label="' + esc67(sc.name) + ' 구역">' +
          '<b>' + esc67(sc.short) + '</b><small></small></button>';
      }
      raill.innerHTML = rh;
      var cv = el.querySelector('#m67Canvas');
      if (cv) {
        cv.addEventListener('pointerup', m67CanvasTap);
      }
      return el;
    } catch (e) { return null; }
  }
  var m67ToastT = 0;
  function toastCity67(msg) {
    try {
      var t = document.getElementById('m67Toast'); if (!t) return;
      t.textContent = msg; t.classList.add('show');
      clearTimeout(m67ToastT); m67ToastT = setTimeout(function () { try { t.classList.remove('show'); } catch (e) {} }, 1900);
    } catch (e) {}
  }
  function toastAny67(msg) { if (M67.visible) toastCity67(msg); else toast67(msg); }

  function syncSwitch67() {
    try {
      var st = state67();
      var locked = !st.unlocked;
      /* 목표 칩(goalChip)이 보이는 동안은 스위처를 컴팩트(🏨 + 도시)로 줄여 목표 칩 가림 0px 유지 */
      var goalVis = false;
      try {
        var gc = document.getElementById('goalChip');
        if (gc) { var gcs = getComputedStyle(gc); goalVis = !(gcs.display === 'none' || gcs.visibility === 'hidden' || parseFloat(gcs.opacity || '1') < 0.05) && gc.getBoundingClientRect().width > 1; }
      } catch (eGC) {}
      var swBox = document.getElementById('m67Switch');
      if (swBox) { var swCls = 'm67-sw' + (goalVis ? ' compact' : ''); if (swBox.className !== swCls) swBox.className = swCls; }
      var sws = document.querySelectorAll('#m67Switch [data-m67sw]');
      for (var i = 0; i < sws.length; i++) {
        var b = sws[i]; var t = b.getAttribute('data-m67sw');
        if (t === 'hotel') {
          b.className = 'm67-sw-b' + (st.cur === 'hotel' ? ' on' : '');
          b.textContent = goalVis ? '🏨' : '🏨 호텔';
          b.title = '1호점 나홀로 호텔 키우기';
        } else {
          b.className = 'm67-sw-b' + (st.cur === 'city' ? ' on' : (locked ? ' lock' : ''));
          b.textContent = locked ? (goalVis ? '🔒 도시' : '🔒 도시 ★4.0') : '🏙️ 도시';
          b.title = locked ? ('2단계 나홀로 도시 키우기 — 1호점 ★' + M67_BAL.unlockStars.toFixed(1) + ' + ' + fmt67(M67_BAL.unlockCost) + '원 해금') : '2단계 나홀로 도시 키우기';
        }
      }
      var csw = document.querySelectorAll('#m67City .m67c-sw[data-m67sw]');
      for (var j = 0; j < csw.length; j++) {
        var cb = csw[j]; var ct = cb.getAttribute('data-m67sw');
        cb.className = 'm67c-sw' + ((ct === 'hotel' && st.cur === 'hotel') || (ct === 'city' && st.cur === 'city') ? ' on' : '');
      }
    } catch (e) {}
  }
  function updateHud67() {
    try {
      if (!G67()) return;
      var st = state67(); var city = st.city;
      var cashTxt = '💰 ' + fmtS67(Math.round((Number(G67().cash) || 0)));
      var w = document.getElementById('m67Wallet'); if (w) { w.textContent = cashTxt; w.title = fmt67(G67().cash) + '원'; }
      if (city) {
        var info = rep67(city); var si = city.cur | 0; var sc = M67_SECTORS[si];
        var sn = document.getElementById('m67SecName'); if (sn) sn.textContent = sc.emoji + ' ' + sc.no + '구역 · ' + sc.name;
        var rt = document.getElementById('m67RepTxt'); if (rt) rt.textContent = '⭐ ' + info.rep.toFixed(1) + ' / ★4.0';
        var bar = document.getElementById('m67RepBar'); if (bar) bar.style.width = Math.round(info.progress * 100) + '%';
        var pt = document.getElementById('m67Pts'); if (pt) pt.textContent = '점수 ' + info.points + '/' + info.need;
        var ts = document.getElementById('m67Teaser');
        if (ts) {
          if (info.reached) { ts.textContent = '🎉 도시 ★4.0 달성! 3단계 🔒 게임회사 키우기 준비 중'; ts.className = 'm67c-teaser done'; }
          else { ts.textContent = '3단계 🔒 게임회사 키우기 · ★4.0 해금'; ts.className = 'm67c-teaser'; }
        }
        /* 구역 레일 */
        var rbs = document.querySelectorAll('#m67Rail [data-m67sec]');
        for (var i = 0; i < rbs.length; i++) {
          var rb = rbs[i]; var idx = parseInt(rb.getAttribute('data-m67sec'), 10) | 0; var sdef = M67_SECTORS[idx]; var ssec = city.sectors[idx];
          var un = !!(ssec && ssec.unlocked); var on = (idx === si);
          var cls = 'm67r-btn' + (on ? ' on' : (un ? '' : ' locked')) + ((!un && idx === nextLockedSector67(city)) ? ' next' : '');
          if (rb.className !== cls) rb.className = cls;
          var sm = rb.querySelector('small');
          var stxt = on ? '보는 중' : (un ? '열림' : ('🔒 ' + fmtS67(sdef.unlock.cost)));
          if (sm && sm.textContent !== stxt) sm.textContent = stxt;
          rb.title = un ? (sdef.name + ' 구역으로 이동') : ('🔒 ' + sdef.name + ' — 도시 점수 ' + sdef.unlock.points + ' · ' + fmt67(sdef.unlock.cost) + '원');
        }
        /* 범례 (현재 구역 전용 시설 3~4종) */
        var lg = document.getElementById('m67Legend');
        var lhtml = '';
        for (var f = 0; f < sc.facs.length; f++) {
          var fd = sc.facs[f];
          lhtml += '<button type="button" class="m67c-lb" data-m67quick="' + esc67(fd.id) + '" title="' + esc67(fd.name + ' · ' + fmt67(fd.cost) + '원 · ' + fd.desc) + '">' +
            fd.emoji + ' ' + esc67(fd.short || fd.name) + '<em>' + fmtS67(fd.cost) + '</em></button>';
        }
        if (lg && lg.getAttribute('data-m67sig') !== sc.key) { lg.innerHTML = lhtml; lg.style.gridTemplateColumns = 'repeat(' + sc.facs.length + ',1fr)'; lg.setAttribute('data-m67sig', sc.key); }
        var hn = document.getElementById('m67Hint');
        if (hn) hn.textContent = '빈 땅 탭 → 건설 · 시설 탭 → 업그레이드/수확 · 💳 통합 지갑';
      }
    } catch (e) {}
  }
  function nextLockedSector67(city) {
    for (var i = 1; i < M67_SECTORS.length; i++) { var s = city.sectors[i]; if (!s || !s.unlocked) return i; }
    return -1;
  }

  /* ======================================================================
   * 8) 모달 — 해금 · 건설 · 시설 · 구역 해금 · 다음 이야기(로드맵)
   * ====================================================================== */
  function openUnlock67() {
    try {
      var info = unlockInfo67();
      var pct = clamp67(Math.round(info.stars / info.needStars * 100), 0, 100);
      var html = '<div class="m67u" data-m67u="unlock">' +
        '<div class="m67u-hero">🏙️ 나홀로 도시 키우기</div>' +
        '<div class="m67u-sub">🤖 로봇 · 💻 소프트 · 🚢 무역 · 🎮 게임 · 🏦 은행</div>' +
        '<div class="m67u-row"><span>⭐ 1호점 평판</span><b id="m67uStars">' + info.stars.toFixed(1) + ' / ★' + info.needStars.toFixed(1) + (info.starsOk ? ' ✅' : '') + '</b></div>' +
        '<div class="m67u-bar"><i style="width:' + pct + '%"></i></div>' +
        '<div class="m67u-row"><span>💰 오픈 투자금</span><b id="m67uCash">' + fmt67(info.cost) + '원 (' + fmtS67(info.cost) + ')' + (info.cashOk ? ' ✅' : ' · 지금 ' + fmtS67(info.cash) + '원') + '</b></div>' +
        '<button type="button" class="m67u-go' + (info.ok ? '' : ' off') + '" id="m67UnlockGo" data-m67act="unlock" data-m67ok="' + (info.ok ? '1' : '0') + '">🏙️ 해금하고 오픈하기</button>' +
        '<div class="m67u-foot">💳 호텔과 하나의 통합 지갑으로 연결</div>' +
        '</div>';
      if (typeof openModal === 'function') openModal('🏙️ 2단계 · 나홀로 도시 키우기', html);
    } catch (e) {}
  }
  function openBuild67(idx) {
    try {
      var st = state67(); if (!st.unlocked || !st.city) { openUnlock67(); return; }
      var city = st.city; var si = city.cur | 0; var sc = M67_SECTORS[si]; var sec = sec67(city, si);
      idx = idx | 0;
      if (idx < 0 || idx >= M67_BAL.gridW * M67_BAL.gridH) {
        idx = -1; for (var k = 0; k < M67_BAL.gridW * M67_BAL.gridH; k++) { if (facAt67(sec, k) === -1) { idx = k; break; } }
        if (idx < 0) { toastCity67('🏙️ 빈 땅이 없어요'); return; }
      }
      if (facAt67(sec, idx) !== -1) { openBuilding67(facAt67(sec, idx)); return; }
      var cash = Number(G67().cash) || 0;
      var cards = '';
      for (var i = 0; i < sc.facs.length; i++) {
        var fd = sc.facs[i]; var lack = cash < fd.cost;
        cards += '<button type="button" class="m67m-card' + (lack ? ' lack' : '') + '" data-m67act="build" data-m67type="' + esc67(fd.id) + '" data-m67tile="' + idx + '">' +
          '<span class="m67m-ico">' + fd.emoji + '</span><b>' + esc67(fd.name) + '</b><small>' + esc67(fd.desc) + '</small><em>' + fmt67(fd.cost) + '원</em></button>';
      }
      var html = '<div class="m67m" data-m67m="build">' +
        '<div class="m67m-sub">' + sc.emoji + ' ' + esc67(sc.name) + ' · 빈 땅 · 💰 ' + fmt67(Math.round(cash)) + '원</div>' +
        '<div class="m67m-grid">' + cards + '</div>' +
        '<div class="m67m-foot">💳 하나의 통합 지갑 · 원터치 건설</div></div>';
      if (typeof openModal === 'function') openModal('🏗️ 무엇을 지을까요?', html);
    } catch (e) {}
  }
  function openBuilding67(bi) {
    try {
      var st = state67(); var city = st.city; if (!st.unlocked || !city) return;
      var si = city.cur | 0; var sc = M67_SECTORS[si]; var sec = sec67(city, si);
      bi = bi | 0; var b = sec && sec.buildings[bi]; if (!b) return;
      var def = facDef67(si, b); if (!def) return;
      var inc = income67(city, si, b);
      var isCol = def.kind === 'collect';
      var syn = synergyInfo67(city, si, b);
      var html = '<div class="m67b" data-m67m="building" data-m67bi="' + bi + '">' +
        '<div class="m67b-head"><span class="m67b-ico">' + def.emoji + '</span><div><div class="m67b-name">' + esc67(def.name) + '</div><div class="m67b-lv">' + esc67(sc.name) + ' · Lv.' + b.lv + ' / ' + M67_BAL.maxLv + '</div></div></div>' +
        '<div class="m67b-row"><span>💰 수입</span><b>' + fmt67(inc) + '원 / ' + def.cycle + '초 ' + (isCol ? '수확' : '자동 입금') + '</b></div>' +
        '<div class="m67b-row"><span>✨ 시너지</span><b>' + (syn.length ? esc67(syn.join(' · ')) : '—') + '</b></div>';
      if (isCol) {
        if (b.ready) html += '<div class="m67b-ready" data-m67ready="1">' + def.emoji + ' 수확 준비 완료! +' + fmt67(inc) + '원</div>';
        else html += '<div class="m67b-row"><span>⏳ 다음 수확</span><b data-m67next="1">' + Math.max(0, Math.ceil(def.cycle - (b.tm || 0))) + '초</b></div>';
      } else {
        html += '<div class="m67b-row"><span>⏳ 다음 입금</span><b data-m67next="1">' + Math.max(0, Math.ceil(def.cycle - (b.tm || 0))) + '초</b></div>';
      }
      var upCost = upgradeCost67(b, si);
      html += '<div class="m67b-acts">';
      if (upCost > 0) {
        var nextInc = (function () { var bb = { lv: b.lv + 1, f: b.f, id: b.id }; return income67(city, si, bb); })();
        html += '<button type="button" class="m67b-btn go" data-m67act="upgrade" data-m67idx="' + bi + '">⬆️ 업그레이드 · ' + fmt67(upCost) + '원<br><small style="font-weight:800;font-size:10px;">Lv.' + (b.lv + 1) + ' → ' + fmt67(nextInc) + '원</small></button>';
      } else {
        html += '<button type="button" class="m67b-btn" disabled>🏆 최고 등급</button>';
      }
      if (isCol && b.ready) html += '<button type="button" class="m67b-btn go" data-m67act="collect" data-m67idx="' + bi + '">' + def.emoji + ' 수확 +' + fmt67(inc) + '원</button>';
      html += '<button type="button" class="m67b-btn" data-m67act="close">닫기</button></div>' +
        '<div class="m67m-foot">💳 통합 지갑 · 지금 ' + fmt67(Math.round(G67().cash)) + '원</div></div>';
      if (typeof openModal === 'function') openModal(def.emoji + ' ' + def.name + ' Lv.' + b.lv, html);
    } catch (e) {}
  }
  function openSectorUnlock67(si) {
    try {
      var info = sectorInfo67(si); if (!info) return;
      var sc = M67_SECTORS[si | 0];
      var pct = clamp67(Math.round(info.points / Math.max(1, info.needPoints) * 100), 0, 100);
      var html = '<div class="m67u" data-m67u="sector">' +
        '<div class="m67u-hero">' + sc.emoji + ' ' + sc.no + '구역 · ' + esc67(sc.name) + '</div>' +
        '<div class="m67u-sub">' + esc67(sc.facs.map(function (f) { return f.emoji + ' ' + f.name; }).join(' · ')) + '</div>' +
        '<div class="m67u-row"><span>🏙️ 도시 점수</span><b>' + info.points + ' / ' + info.needPoints + (info.pointsOk ? ' ✅' : '') + '</b></div>' +
        '<div class="m67u-bar"><i style="width:' + pct + '%"></i></div>' +
        '<div class="m67u-row"><span>💰 구역 해금 비용</span><b>' + fmt67(info.cost) + '원 (' + fmtS67(info.cost) + ')' + (info.cashOk ? ' ✅' : ' · 지금 ' + fmtS67(info.cash) + '원') + '</b></div>' +
        '<button type="button" class="m67u-go' + (info.ok ? '' : ' off') + '" data-m67act="secunlock" data-m67si="' + (si | 0) + '" data-m67ok="' + (info.ok ? '1' : '0') + '">' + sc.emoji + ' 해금하고 열기</button>' +
        '<div class="m67u-foot">💳 통합 지갑으로 결제</div></div>';
      if (typeof openModal === 'function') openModal(sc.emoji + ' ' + sc.no + '구역 · ' + sc.name, html);
    } catch (e) {}
  }
  function openRoadmap67() {
    try { if (window.__HA_M66__ && typeof window.__HA_M66__.openRoadmap === 'function') window.__HA_M66__.openRoadmap(); } catch (e) {}
    patchRoadmap67();
  }
  function patchRoadmap67() {
    try {
      var mt = document.getElementById('modalTitle');
      if (!mt || String(mt.textContent || '').indexOf('다음 이야기') === -1) return false;
      var mb = document.getElementById('modalBody'); if (!mb) return false;
      var st = state67(); var info = unlockInfo67();
      var cur = repStars67();
      var r67 = st.city ? rep67(st.city) : { rep: 1, progress: 0, points: 0, need: M67_BAL.repNeed, reached: false };
      var cityRow, cityBar = '';
      if (st.unlocked) {
        cityRow = '<div class="m66-rm-row now m67-rm-city" data-m66rm="2" data-m67rm="city" role="button" tabindex="0"><span class="m66-rm-n">2</span>' +
          '<div class="m66-rm-main"><b>나홀로 도시 키우기</b><small>🤖 로봇 · 💻 소프트 · 🚢 무역 · 🎮 게임 · 🏦 은행</small></div>' +
          '<span class="m66-rm-badge now">⭐ ' + r67.rep.toFixed(1) + ' / ★4.0 · ' + r67.points + '/' + r67.need + '</span></div>';
        cityBar = '<div class="m67-rm-bar"><i style="width:' + Math.round(r67.progress * 100) + '%"></i></div>';
      } else {
        cityRow = '<div class="m66-rm-row locked m67-rm-city" data-m66rm="2" data-m67rm="city-locked" role="button" tabindex="0"><span class="m66-rm-n">2</span>' +
          '<div class="m66-rm-main"><b>나홀로 도시 키우기</b><small>🤖 로봇 · 💻 소프트 · 🚢 무역 · 🎮 게임 · 🏦 은행</small></div>' +
          '<span class="m66-rm-badge">🔒 1호점 ★4.0 해금 · 지금 ★' + cur.toFixed(1) + '</span></div>' +
          '<div class="m67-rm-bar"><i style="width:' + clamp67(Math.round(cur / 4.0 * 100), 0, 100) + '%"></i></div>';
      }
      var s3badge = (st.unlocked && r67.reached) ? '🔒 추후 업데이트 예정 · 도시 ★4.0 달성!' : '🔒 추후 업데이트 예정 · 도시 ★4.0 해금';
      var html = '<div class="m66-rm">' +
        '<p class="m66-rm-lead">DM소프트 유니버스 · 1호점 <b>★' + cur.toFixed(1) + '</b> · 도시 <b>★' + r67.rep.toFixed(1) + '</b></p>' +
        '<div class="m66-rm-row now" data-m66rm="1"><span class="m66-rm-n">1</span>' +
          '<div class="m66-rm-main"><b>나홀로 호텔 키우기</b><small>🏨 호텔 경영</small></div>' +
          '<span class="m66-rm-badge now">플레이 중</span></div>' +
        cityRow + cityBar +
        '<div class="m66-rm-row locked" data-m66rm="3" data-m67rm="gameco" aria-disabled="true"><span class="m66-rm-n">3</span>' +
          '<div class="m66-rm-main"><b>나홀로 귀여운 게임회사 키우기</b><small>🎮 게임회사</small></div>' +
          '<span class="m66-rm-badge">' + s3badge + '</span></div>' +
        '<div class="m66-rm-row locked" data-m66rm="4" data-m67rm="tour" aria-disabled="true"><span class="m66-rm-n">4</span>' +
          '<div class="m66-rm-main"><b>나홀로 귀여운 관광지 키우기</b><small>🎡 관광지</small></div>' +
          '<span class="m66-rm-badge">🔒 추후 업데이트 예정 · 3단계 ★4.0 해금</span></div>' +
        '<p class="m66-rm-foot">💳 하나의 통합 지갑으로 연결 — 나중에 \'나홀로 귀여운 도시 키우기\'로 확장!</p>' +
        '<p class="m66-rm-note">🔒 3~4단계 추후 업데이트 예정 · 지금은 도시 ★4.0 목표!</p>' +
        '</div>';
      mb.innerHTML = html;
      return true;
    } catch (e) { return false; }
  }

  /* ======================================================================
   * 9) 캔버스 — 도심 야경 · 아스팔트 도로 · 골드 창문 빌딩 타일 그리드
   * ====================================================================== */
  var M67_STARS = null;
  function stars67() {
    if (M67_STARS) return M67_STARS;
    var arr = []; var seed = 20261231;
    function rnd() { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; }
    for (var i = 0; i < 46; i++) arr.push({ x: rnd(), y: rnd() * 0.55, r: rnd() * 1.3 + 0.4, a: rnd() * 0.6 + 0.25, tw: rnd() * 6.28 });
    M67_STARS = arr; return arr;
  }
  function geom67(cvs) {
    var W = cvs.clientWidth || 360, H = cvs.clientHeight || 480;
    var cols = M67_BAL.gridW, rows = M67_BAL.gridH;
    var padL = 8, padR = 60, padT = 34, padB = 12;   /* 우측 60px = 5개 구역 레일 자리 */
    var gap = 5;
    var availW = W - padL - padR, availH = H - padT - padB;
    var cw = Math.floor((availW - gap * (cols - 1)) / cols);
    var ch = Math.floor((availH - gap * (rows - 1)) / rows);
    var cap = 92; if (cw > cap) cw = cap; if (ch > cap) ch = cap;
    if (cw < 30) cw = 30; if (ch < 30) ch = 30;
    var gw = cols * cw + gap * (cols - 1), gh = rows * ch + gap * (rows - 1);
    var ox = padL + Math.round((availW - gw) / 2), oy = padT + Math.round((availH - gh) / 2);
    if (oy < padT) oy = padT;
    return { W: W, H: H, cols: cols, rows: rows, cw: cw, ch: ch, gap: gap, ox: ox, oy: oy, gw: gw, gh: gh };
  }
  function tileRect67(g, idx) {
    var x = (idx % g.cols) * (g.cw + g.gap) + g.ox, y = Math.floor(idx / g.cols) * (g.ch + g.gap) + g.oy;
    return { x: x, y: y, w: g.cw, h: g.ch };
  }
  function rr67(ctx, x, y, w, h, r) {
    r = Math.min(r, w / 2, h / 2);
    ctx.beginPath();
    ctx.moveTo(x + r, y); ctx.lineTo(x + w - r, y); ctx.quadraticCurveTo(x + w, y, x + w, y + r);
    ctx.lineTo(x + w, y + h - r); ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
    ctx.lineTo(x + r, y + h); ctx.quadraticCurveTo(x, y + h, x, y + h - r);
    ctx.lineTo(x, y + r); ctx.quadraticCurveTo(x, y, x + r, y); ctx.closePath();
  }
  function float67(si, b, txt, color) {
    try {
      var city = state67().city; if (!city || (city.cur | 0) !== (si | 0)) return;
      var cvs = document.getElementById('m67Canvas'); if (!cvs) return;
      var g = geom67(cvs); var idx = b.y * g.cols + b.x; var rc = tileRect67(g, idx);
      M67.floats.push({ x: rc.x + rc.w / 2, y: rc.y + rc.h * 0.4, txt: txt, color: color || '#ffe08a', t0: (typeof performance !== 'undefined' ? performance.now() : Date.now()) });
      if (M67.floats.length > 14) M67.floats.shift();
    } catch (e) {}
  }
  function draw67() {
    try {
      var cvs = document.getElementById('m67Canvas'); if (!cvs) return;
      var st = state67(); var city = st.city; if (!city) return;
      var dpr = Math.min(2, window.devicePixelRatio || 1);
      var W = cvs.clientWidth || 360, H = cvs.clientHeight || 480;
      if (cvs.width !== Math.floor(W * dpr) || cvs.height !== Math.floor(H * dpr)) { cvs.width = Math.max(1, Math.floor(W * dpr)); cvs.height = Math.max(1, Math.floor(H * dpr)); }
      var ctx = cvs.getContext('2d'); if (!ctx) return;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      var nowMs = (typeof performance !== 'undefined' ? performance.now() : Date.now());
      var si = city.cur | 0; var sc = M67_SECTORS[si]; var sec = sec67(city, si);
      var g = geom67(cvs);

      /* 밤하늘 그라데이션 (구역별 테마) */
      var grad = ctx.createLinearGradient(0, 0, 0, H);
      grad.addColorStop(0, sc.sky[0]); grad.addColorStop(0.58, sc.sky[1]); grad.addColorStop(1, sc.sky[2]);
      ctx.fillStyle = grad; ctx.fillRect(0, 0, W, H);

      /* 별 + 달 (도심 야경) */
      var stars = stars67(); var tSec = nowMs / 1000;
      for (var i = 0; i < stars.length; i++) {
        var s = stars[i]; var tw = 0.55 + 0.45 * Math.sin(tSec * 1.6 + s.tw);
        ctx.globalAlpha = s.a * tw; ctx.fillStyle = '#dfeaff';
        ctx.beginPath(); ctx.arc(s.x * W, s.y * H * 0.7, s.r, 0, 6.283); ctx.fill();
      }
      ctx.globalAlpha = 1;
      var mx = W * 0.84, my = 34;
      var mg = ctx.createRadialGradient(mx, my, 2, mx, my, 40);
      mg.addColorStop(0, 'rgba(255,240,190,.55)'); mg.addColorStop(1, 'rgba(255,240,190,0)');
      ctx.fillStyle = mg; ctx.beginPath(); ctx.arc(mx, my, 40, 0, 6.283); ctx.fill();
      ctx.fillStyle = '#fff3c4'; ctx.beginPath(); ctx.arc(mx, my, 13, 0, 6.283); ctx.fill();
      ctx.fillStyle = sc.sky[0]; ctx.beginPath(); ctx.arc(mx + 6, my - 4, 11, 0, 6.283); ctx.fill();

      /* 원경 스카이라인 실루엣 + 골드 창문 */
      var sky = [0.22, 0.34, 0.18, 0.42, 0.28, 0.5, 0.24, 0.38, 0.2, 0.46, 0.3, 0.2, 0.4, 0.26];
      var bw = W / sky.length;
      for (var b1 = 0; b1 < sky.length; b1++) {
        var bh = sky[b1] * H * 0.55; var bx = b1 * bw; var by = g.oy - 6 - bh;
        ctx.fillStyle = 'rgba(128,156,214,.16)'; ctx.fillRect(bx, by, bw * 0.86, bh);
        ctx.fillStyle = 'rgba(255,211,92,.5)';
        for (var wy = 0; wy < Math.floor(bh / 12); wy++) for (var wx = 0; wx < 3; wx++) {
          if (((b1 * 7 + wy * 3 + wx * 5) % 4) === 0) ctx.fillRect(bx + 4 + wx * (bw * 0.86 - 8) / 3, by + 4 + wy * 12, 4, 5);
        }
      }

      /* 도심 아스팔트 도로 바탕 */
      var rx = 4, ry = g.oy - 14, rw = W - 8, rh = g.gh + 28;
      ctx.fillStyle = 'rgba(14,18,30,.72)'; rr67(ctx, rx, ry, rw, rh, 14); ctx.fill();
      ctx.strokeStyle = 'rgba(255,255,255,.07)'; ctx.lineWidth = 1; rr67(ctx, rx, ry, rw, rh, 14); ctx.stroke();
      /* 도로 중앙선 (점선 골드) */
      ctx.strokeStyle = 'rgba(255,210,110,.20)'; ctx.lineWidth = 1.5; ctx.setLineDash([7, 7]);
      ctx.beginPath(); ctx.moveTo(g.ox - 4, g.oy + g.gh / 2); ctx.lineTo(g.ox + g.gw + 4, g.oy + g.gh / 2); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(g.ox + g.gw / 2, g.oy - 8); ctx.lineTo(g.ox + g.gw / 2, g.oy + g.gh + 8); ctx.stroke();
      ctx.setLineDash([]);

      /* 구역 타이틀 배지 (좌상단) */
      ctx.font = '900 11px Pretendard, sans-serif'; ctx.textBaseline = 'middle'; ctx.textAlign = 'left';
      ctx.fillStyle = 'rgba(10,16,32,.72)'; rr67(ctx, 8, 8, 118, 22, 11); ctx.fill();
      ctx.fillStyle = sc.color; ctx.fillText(sc.no + '구역 · ' + sc.name, 16, 20);

      /* 빈 땅 + 시설 타일 */
      var pulse = 0.5 + 0.5 * Math.sin(tSec * 3.2);
      for (var ty = 0; ty < g.rows; ty++) for (var tx = 0; tx < g.cols; tx++) {
        var idx = ty * g.cols + tx; var rc = tileRect67(g, idx);
        var bi = facAt67(sec, idx);
        if (bi === -1) {
          ctx.fillStyle = 'rgba(255,255,255,.05)'; rr67(ctx, rc.x, rc.y, rc.w, rc.h, 10); ctx.fill();
          ctx.strokeStyle = 'rgba(255,215,120,' + (0.20 + 0.18 * pulse) + ')'; ctx.lineWidth = 1.2; ctx.setLineDash([4, 4]);
          rr67(ctx, rc.x + 0.5, rc.y + 0.5, rc.w - 1, rc.h - 1, 10); ctx.stroke(); ctx.setLineDash([]);
          ctx.fillStyle = 'rgba(200,214,245,.5)'; ctx.font = '900 15px Pretendard, sans-serif'; ctx.textAlign = 'center';
          ctx.fillText('＋', rc.x + rc.w / 2, rc.y + rc.h / 2);
          continue;
        }
        var b = sec.buildings[bi]; var def = facDef67(si, b); if (!def) continue;
        drawBld67(ctx, rc, b, def, sc, tSec, pulse);
      }

      /* 떠오르는 +원 */
      for (var f = M67.floats.length - 1; f >= 0; f--) {
        var fl = M67.floats[f]; var age = (nowMs - fl.t0) / 1000;
        if (age > 1.25) { M67.floats.splice(f, 1); continue; }
        var alpha = Math.max(0, 1 - age / 1.25);
        ctx.globalAlpha = alpha; ctx.font = '900 12px Pretendard, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.lineWidth = 3; ctx.strokeStyle = 'rgba(8,12,24,.85)'; ctx.strokeText(fl.txt, fl.x, fl.y - age * 26);
        ctx.fillStyle = fl.color; ctx.fillText(fl.txt, fl.x, fl.y - age * 26);
        ctx.globalAlpha = 1;
      }
      /* 시티 평판 진행 바 (하단) */
      var info = rep67(city);
      ctx.fillStyle = 'rgba(8,12,24,.6)'; rr67(ctx, 10, H - 14, W - 20, 6, 3); ctx.fill();
      ctx.fillStyle = sc.color; rr67(ctx, 10, H - 14, Math.max(6, (W - 20) * info.progress), 6, 3); ctx.fill();
    } catch (e) { M67.stats.errors++; }
  }
  function drawBld67(ctx, rc, b, def, sc, tSec, pulse) {
    var pad = 4; var x = rc.x + pad, y = rc.y + pad, w = rc.w - pad * 2, h = rc.h - pad * 2;
    /* 바닥 그림자 */
    ctx.fillStyle = 'rgba(0,0,0,.35)'; rr67(ctx, x + 2, y + 5, w, h, 10); ctx.fill();
    /* 건물 본체 */
    var bg = ctx.createLinearGradient(0, y, 0, y + h);
    bg.addColorStop(0, def.emoji && b.lv >= 4 ? '#fff0b8' : '#e9eefb'); bg.addColorStop(1, '#b9c4de');
    ctx.fillStyle = bg; rr67(ctx, x, y, w, h, 10); ctx.fill();
    ctx.strokeStyle = def.color || sc.color; ctx.lineWidth = 1.6; rr67(ctx, x + 0.6, y + 0.6, w - 1.2, h - 1.2, 10); ctx.stroke();
    /* 지붕 띠 + 레벨 표시 */
    ctx.fillStyle = sc.color; rr67(ctx, x + 5, y + 5, w - 10, 11, 5); ctx.fill();
    ctx.font = '900 8px Pretendard, sans-serif'; ctx.textAlign = 'right'; ctx.textBaseline = 'middle';
    ctx.fillStyle = '#3d2506'; ctx.fillText('Lv.' + b.lv, x + w - 9, y + 11);
    /* 골드 창문 */
    var winCols = 3, winRows = 1;
    var ww = 6, wh = 6;
    var startX = x + w / 2 - (winCols * (ww + 5) - 5) / 2, startY = y + 19;
    for (var ry = 0; ry < winRows; ry++) for (var rx = 0; rx < winCols; rx++) {
      var lit = ((b.id * 7 + ry * 3 + rx * 5 + b.lv) % 3) !== 0;
      ctx.fillStyle = lit ? '#ffd35c' : 'rgba(60,74,108,.55)';
      ctx.fillRect(startX + rx * (ww + 5), startY + ry * (wh + 4), ww, wh);
    }
    /* 유형 아이콘 */
    ctx.textAlign = 'center';
    ctx.font = '900 ' + Math.round(Math.min(21, rc.w * 0.3)) + 'px Pretendard, sans-serif';
    ctx.fillStyle = '#1b2540'; ctx.fillText(def.emoji, x + w / 2, y + h * 0.5);
    /* 이름 */
    ctx.font = '900 9px Pretendard, sans-serif'; ctx.fillStyle = '#26334f';
    var nm = (def.short || def.name);
    if (nm.length > 6) nm = nm.slice(0, 5) + '…';
    ctx.fillText(nm, x + w / 2, y + h - 15);
    /* 진행 바 */
    var pg = def.kind === 'collect' ? (b.ready ? 1 : Math.min(1, (b.tm || 0) / def.cycle)) : Math.min(1, (b.tm || 0) / def.cycle);
    ctx.fillStyle = 'rgba(20,30,54,.35)'; rr67(ctx, x + 6, y + h - 6, w - 12, 3, 1.5); ctx.fill();
    ctx.fillStyle = b.ready ? '#ffd35c' : sc.color; rr67(ctx, x + 6, y + h - 6, Math.max(2, (w - 12) * pg), 3, 1.5); ctx.fill();
    /* 수확 준비 반짝 배지 */
    if (def.kind === 'collect' && b.ready) {
      var br = 9 + 2.5 * pulse;
      ctx.fillStyle = 'rgba(255,211,92,' + (0.28 + 0.25 * pulse) + ')'; ctx.beginPath(); ctx.arc(x + w - 8, y + 8, br + 5, 0, 6.283); ctx.fill();
      ctx.fillStyle = '#ffd35c'; ctx.beginPath(); ctx.arc(x + w - 8, y + 8, 9, 0, 6.283); ctx.fill();
      ctx.fillStyle = '#5a3200'; ctx.font = '900 11px Pretendard, sans-serif'; ctx.fillText('!', x + w - 8, y + 9);
    }
  }
  function m67CanvasTap(ev) {
    try {
      if (!M67.visible) return;
      var cvs = ev.currentTarget || ev.target; if (!cvs || !cvs.getBoundingClientRect) return;
      var r = cvs.getBoundingClientRect();
      var px = (ev.clientX !== undefined ? ev.clientX : (ev.touches && ev.touches[0] ? ev.touches[0].clientX : 0)) - r.left;
      var py = (ev.clientY !== undefined ? ev.clientY : (ev.touches && ev.touches[0] ? ev.touches[0].clientY : 0)) - r.top;
      var g = geom67(cvs);
      var idx = -1;
      for (var ty = 0; ty < g.rows; ty++) for (var tx = 0; tx < g.cols; tx++) {
        var rc = tileRect67(g, ty * g.cols + tx);
        if (px >= rc.x && px <= rc.x + rc.w && py >= rc.y && py <= rc.y + rc.h) { idx = ty * g.cols + tx; }
      }
      if (idx < 0) return;
      var st = state67(); var city = st.city; if (!city) return;
      var si = city.cur | 0; var sec = sec67(city, si);
      var bi = facAt67(sec, idx);
      M67.lastTapAt = Date.now();
      if (bi === -1) openBuild67(idx); else openBuilding67(bi);
    } catch (e) { M67.stats.errors++; }
  }
  function renderNow67() { try { if (M67.visible) draw67(); } catch (e) {} }

  /* ======================================================================
   * 10) 도시 시계 루프 (rAF — 시티 화면일 때만)
   * ====================================================================== */
  function loop67(ts) {
    M67.raf = 0;
    try {
      if (!M67.visible) return;
      var dt = M67.lastTs ? Math.min(0.5, Math.max(0, (ts - M67.lastTs) / 1000)) : 0;
      M67.lastTs = ts;
      if (dt > 0) tick67(dt);
      draw67();
      if (ts - M67.hudAt > 160) { M67.hudAt = ts; updateHud67(); /* 모달 열림 시 다음 수확 카운트 갱신 */ try { var nb = document.querySelector('#modalBody [data-m67next]'); if (nb) { var st = state67(); var city = st.city; var wrap = document.querySelector('#modalBody [data-m67m="building"]'); if (wrap && city) { var bi = parseInt(wrap.getAttribute('data-m67bi'), 10) | 0; var sec = sec67(city, city.cur | 0); var b = sec && sec.buildings[bi]; var def = b && facDef67(city.cur | 0, b); if (b && def) nb.textContent = Math.max(0, Math.ceil(def.cycle - (b.tm || 0))) + '초'; } } } catch (eN) {} }
      if (ts - M67.saveAt > 5000) { M67.saveAt = ts; try { save67(false); } catch (eS) {} }
    } catch (e) { M67.stats.errors++; }
    M67.raf = requestAnimationFrame(loop67);
  }
  function ensureLoop67() {
    try { if (!M67.raf) { M67.lastTs = 0; M67.raf = requestAnimationFrame(loop67); } } catch (e) {}
  }

  /* ======================================================================
   * 11) 모드 적용 (호텔 ↔ 시티 화면)
   * ====================================================================== */
  function applyMode67() {
    try {
      injectStyle67();
      ensureSwitch67(); ensureCity67();
      var st = state67();
      var on = !!(st.unlocked && st.cur === 'city');
      var was = M67.visible;
      M67.visible = on;
      if (document.body && document.body.classList) document.body.classList.toggle('m67-city', on);
      var ov = document.getElementById('m67City'); if (ov) ov.hidden = !on;
      syncSwitch67(); updateHud67();
      if (on) {
        if (!was) { M67.lastTs = 0; M67.hudAt = 0; }
        ensureLoop67(); draw67();
      } else {
        try { if (window.__HA_M46__ || true) { var cv = document.getElementById('mapCanvas'); if (cv && window.dispatchEvent) window.dispatchEvent(new Event('resize')); } } catch (eR) {}
      }
    } catch (e) { M67.stats.errors++; }
  }

  /* ======================================================================
   * 12) 클릭 위임
   * ====================================================================== */
  document.addEventListener('click', function (ev) {
    try {
      var t = ev && ev.target; if (!t || !t.closest) return;
      /* 지점 스위처 (호텔 상단 · 시티 헤더 공통) */
      var sw = t.closest('[data-m67sw]');
      if (sw) {
        ev.preventDefault(); ev.stopPropagation();
        var target = sw.getAttribute('data-m67sw');
        if (target === 'city' && !state67().unlocked) { openUnlock67(); return; }
        if (target === state67().cur) { return; }
        switch67(target); return;
      }
      /* 구역 레일 */
      var sb = t.closest('[data-m67sec]');
      if (sb) {
        ev.preventDefault(); ev.stopPropagation();
        var si = parseInt(sb.getAttribute('data-m67sec'), 10) | 0;
        var sec = state67().city ? state67().city.sectors[si] : null;
        if (sec && sec.unlocked) switchSector67(si); else openSectorUnlock67(si);
        return;
      }
      /* 하단 범례 → 빈 땅 건설 모달 */
      var qk = t.closest('[data-m67quick]');
      if (qk) {
        ev.preventDefault(); ev.stopPropagation();
        var st0 = state67(); if (!st0.unlocked || !st0.city) return;
        var city0 = st0.city; var sec0 = sec67(city0, city0.cur | 0);
        var idx = -1; for (var k = 0; k < M67_BAL.gridW * M67_BAL.gridH; k++) { if (facAt67(sec0, k) === -1) { idx = k; break; } }
        if (idx < 0) { toastCity67('🏙️ 빈 땅이 없어요'); return; }
        openBuild67(idx); return;
      }
      /* 모달 액션 */
      var a = t.closest('[data-m67act]');
      if (a) {
        var act = a.getAttribute('data-m67act');
        ev.preventDefault(); ev.stopPropagation();
        if (act === 'unlock') {
          var ur = unlock67();
          if (ur.ok) { try { closeModal(); } catch (e1) {} }
          else if (ur.reason === 'stars' || ur.reason === 'cash') { try { openUnlock67(); } catch (e2) {} }
          return;
        }
        if (act === 'build') {
          var ty = a.getAttribute('data-m67type'); var tile = parseInt(a.getAttribute('data-m67tile'), 10) | 0;
          var br = build67(tile, ty);
          if (br.ok) { try { closeModal(); } catch (e3) {} renderNow67(); }
          else { try { openBuild67(tile); } catch (e4) {} }
          return;
        }
        if (act === 'upgrade') {
          var bi = parseInt(a.getAttribute('data-m67idx'), 10) | 0;
          var upr = upgrade67(bi);
          if (upr.ok) { try { openBuilding67(bi); } catch (e5) {} renderNow67(); }
          else if (upr.reason === 'cash') { try { openBuilding67(bi); } catch (e6) {} }
          return;
        }
        if (act === 'collect') {
          var bi2 = parseInt(a.getAttribute('data-m67idx'), 10) | 0;
          var cr = collectReady67(bi2);
          if (cr.ok) { try { openBuilding67(bi2); } catch (e7) {} renderNow67(); }
          return;
        }
        if (act === 'close') { try { closeModal(); } catch (e8) {} return; }
        if (act === 'secunlock') {
          var sis = parseInt(a.getAttribute('data-m67si'), 10) | 0;
          var sr = unlockSector67(sis);
          if (sr.ok) { try { closeModal(); } catch (e9) {} renderNow67(); }
          else if (sr.reason === 'points' || sr.reason === 'cash') { try { openSectorUnlock67(sis); } catch (e10) {} }
          return;
        }
        return;
      }
      /* 다음 이야기(로드맵) 시티 행 */
      var rm = t.closest('[data-m67rm]');
      if (rm) {
        var kind = rm.getAttribute('data-m67rm');
        if (kind === 'city' || kind === 'city-locked') {
          ev.preventDefault(); ev.stopPropagation();
          if (state67().unlocked) { try { closeModal(); } catch (e11) {} switch67('city'); }
          else { try { closeModal(); } catch (e12) {} openUnlock67(); }
          return;
        }
        if (kind === 'gameco') { ev.preventDefault(); ev.stopPropagation(); if (typeof showToast === 'function') showToast('🔒 3단계 나홀로 귀여운 게임회사 키우기 — 추후 업데이트 예정!'); return; }
      }
      /* m66 다음 이야기 모달이 열린 직후 → 시티 진행도 버전으로 교체 */
      var mt = document.getElementById('modalTitle');
      if (mt && String(mt.textContent || '').indexOf('다음 이야기') !== -1) { patchRoadmap67(); }
    } catch (e) { M67.stats.errors++; }
  }, true);

  /* 탭(터치) 환경: pointerup 으로 처리 · 리사이즈 시 캔버스 재드로 */
  try {
    var __m67PrevPaused = (window.__HA_M58__ && typeof window.__HA_M58__.simPaused === 'function') ? window.__HA_M58__.simPaused : null;
    if (__m67PrevPaused) {
      window.__HA_M58__.simPaused = function () {
        try { if (M67.visible) return true; } catch (e) {}
        return __m67PrevPaused.apply(this, arguments);
      };
    }
  } catch (eP) {}

  /* ======================================================================
   * 13) 저장/복원 훅 (G.m67 은 기존 스냅샷에 얹혀 저장 · 구 세이브 100% 호환)
   * ====================================================================== */
  try {
    var __m67PrevSnap = snapshot;
    snapshot = function () {
      var s = __m67PrevSnap.apply(this, arguments);
      try { if (s && typeof G !== 'undefined' && G) { s.m67 = JSON.parse(JSON.stringify(state67())); } } catch (e0) {}
      return s;
    };
    var __m67PrevRestore = restoreSnap;
    restoreSnap = function (snapArg) {
      var ok = __m67PrevRestore.apply(this, arguments);
      try {
        if (ok && typeof G !== 'undefined' && G) {
          G.m67 = norm67(snapArg && snapArg.m67);
          M67.floats = []; M67.lastTs = 0;
          if (G.m67.unlocked) { try { ledgerEnsure67(); } catch (eL) {} }
          applyMode67();
        }
      } catch (e1) { M67.stats.errors++; }
      return ok;
    };
    var __m67PrevSave = saveState;
    saveState = function () {
      var r = __m67PrevSave.apply(this, arguments);
      try { if (r && typeof G !== 'undefined' && G && G.m67 && G.m67.unlocked) ledgerSync67(); } catch (eS) { M67.stats.errors++; }
      return r;
    };
  } catch (eSR) {}

  /* 새 게임 시작 시 호텔 화면으로 */
  try {
    var __m67WrapNew = function (fn) {
      if (typeof fn !== 'function') return fn;
      return function () { var r = fn.apply(this, arguments); try { M67.visible = false; M67.floats = []; if (document.body && document.body.classList) document.body.classList.remove('m67-city'); var ov = document.getElementById('m67City'); if (ov) ov.hidden = true; syncSwitch67(); } catch (e) {} return r; };
    };
    if (typeof newGame === 'function') newGame = __m67WrapNew(newGame);
    if (typeof newGoshiwonGame === 'function') newGoshiwonGame = __m67WrapNew(newGoshiwonGame);
    if (typeof newEmptyGame === 'function') newEmptyGame = __m67WrapNew(newEmptyGame);
  } catch (eNW) {}

  /* ======================================================================
   * 14) 부트
   * ====================================================================== */
  function boot67() {
    try {
      injectStyle67(); ensureSwitch67(); ensureCity67();
      try { if (window.__HA_M66__ && typeof window.__HA_M66__.openRoadmap === 'function' && !window.__HA_M66__.openRoadmap.__m67wrapped) {
        var o = window.__HA_M66__.openRoadmap;
        var w = function () { var r = o.apply(this, arguments); try { patchRoadmap67(); } catch (e) {} return r; };
        w.__m67wrapped = true; window.__HA_M66__.openRoadmap = w;
      } } catch (eRM) {}
      applyMode67();
      M67.ready = true;
      try {
        if (window.ResizeObserver) { var ov = document.getElementById('m67City'); if (ov) new ResizeObserver(function () { try { if (M67.visible) draw67(); } catch (e0) {} }).observe(ov); }
      } catch (eRO) {}
      try { setInterval(function () { try { if (!document.hidden) { if (M67.visible) { updateHud67(); } else { syncSwitch67(); } } } catch (e1) {} }, 800); } catch (eI) {}
      /* 목표 칩(goalChip) 표시 상태가 바뀌는 즉시 스위처를 컴팩트/전체로 전환 (겹침·잘림 0px) */
      try {
        var wrapGuide = function (host) {
          if (!host || typeof host.updateGuidePill !== 'function' || host.updateGuidePill.__m67w) return;
          var og = host.updateGuidePill;
          var wg = function () { var r = og.apply(this, arguments); try { syncSwitch67(); } catch (eWG) {} return r; };
          wg.__m67w = 1; host.updateGuidePill = wg;
        };
        wrapGuide(window.__HA_M32__); wrapGuide(window.__HA_M31__);
      } catch (eWG2) {}
      try {
        var gc0 = document.getElementById('goalChip');
        if (gc0 && window.MutationObserver) new MutationObserver(function () { try { syncSwitch67(); } catch (eMO) {} }).observe(gc0, { attributes: true, attributeFilter: ['style', 'class', 'hidden'] });
      } catch (eMO2) {}
      try {
        if (document.body && window.MutationObserver) new MutationObserver(function () { try { syncSwitch67(); } catch (eMO3) {} }).observe(document.body, { attributes: true, attributeFilter: ['class'] });
      } catch (eMO4) {}
    } catch (e) { M67.stats.errors++; }
  }
  try {
    var H67 = window.__HA_M34_H__;
    if (H67 && typeof H67.bootAfter === 'function') {
      var __m67PrevBoot = H67.bootAfter;
      H67.bootAfter = function () { try { __m67PrevBoot(); } catch (e) {} try { boot67(); } catch (e2) {} };
    } else {
      try { setTimeout(boot67, 0); } catch (e3) {}
    }
  } catch (eBH) {}

  /* ======================================================================
   * 15) 공개 API
   * ====================================================================== */
  window.__HA_M67__ = {
    build: B67,
    BAL: M67_BAL, SECTORS: M67_SECTORS,
    state: function () { try { return JSON.parse(JSON.stringify(state67())); } catch (e) { return null; } },
    info: function () {
      var st = state67(); var c = st.city;
      var r = c ? rep67(c) : { points: 0, need: M67_BAL.repNeed, progress: 0, rep: 1, reached: false };
      return { unlocked: !!st.unlocked, cur: st.cur, vis: !!M67.visible, sector: c ? (c.cur | 0) : 0, city: c ? JSON.parse(JSON.stringify(c)) : null,
        rep: r.rep, progress: r.progress, points: r.points, need: r.need, reached: r.reached,
        cash: (G67() ? cent67(G67().cash) : 0), stats: JSON.parse(JSON.stringify(M67.stats)) };
    },
    unlockInfo: unlockInfo67,
    unlock: unlock67,
    openUnlock: openUnlock67,
    switchTo: switch67,
    switchSector: switchSector67,
    sectorInfo: function (si) { return sectorInfo67(si); },
    unlockSector: unlockSector67,
    openSectorUnlock: openSectorUnlock67,
    openBuild: openBuild67,
    openBuilding: openBuilding67,
    build: build67,
    upgrade: upgrade67,
    collect: collectReady67,
    tick: tick67,
    tx: tx67,
    ledger: function () { try { return ledgerRead67(); } catch (e) { return null; } },
    ledgerKey: ledgerKey67,
    slot: slot67,
    income: function (si, lv, facId) {
      try {
        var st = state67(); var city = st.city; if (!city) return 0;
        var b = { id: 1, f: facId, lv: lv | 1 };
        return income67(city, si | 0, b);
      } catch (e) { return 0; }
    },
    incomeOf: function (si, bi) {
      try { var st = state67(); var city = st.city; var sec = sec67(city, si | 0); var b = sec && sec.buildings[bi | 0]; return b ? income67(city, si | 0, b) : 0; } catch (e) { return 0; }
    },
    upgradeCost: function (si, bi) {
      try { var st = state67(); var city = st.city; var sec = sec67(city, si | 0); var b = sec && sec.buildings[bi | 0]; return b ? upgradeCost67(b, si | 0) : 0; } catch (e) { return 0; }
    },
    points: function () { try { return state67().city ? points67(state67().city) : 0; } catch (e) { return 0; } },
    rep: function () { try { var c = state67().city; return c ? rep67(c) : null; } catch (e) { return null; } },
    openRoadmap: openRoadmap67,
    patchRoadmap: patchRoadmap67,
    toast: function (m) { if (M67.visible) toastCity67(m); else toast67(m); },
    mode: applyMode67,
    draw: draw67,
    geom: function () { try { var cv = document.getElementById('m67Canvas'); return cv ? geom67(cv) : null; } catch (e) { return null; } },
    resetStats: function () { for (var k in M67.stats) M67.stats[k] = 0; }
  };
})();
