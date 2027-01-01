
  /* ==================================================================
   * M3.4 · DM소프트 인트로 · 호텔별 다중 세이브(ha_v4) · 월간 선물 ·
   *        쉬운 건축(벽+문 자동 완성 / 3×3 방 템플릿 / 100% 환급) ·
   *        방 가구 슬롯 & 제자리 업그레이드 · 객실 AI 생각 · 청소 대기 ·
   *        직원 역할 라벨 · 애칭 · 상 주기 · 팁 성장 · 5대 스탯 · 전직 · 사장 · 해고
   *  (UI 블록 안에서만 실행 — verify_m1 헤드리스에는 영향 없음)
   * ================================================================== */

  /* ---------------- 1. 월간 12개월 한정 아이템 (뮤즈 #318) ---------------- */
  const M34_MONTHLY = [
    { m: 1,  id: 'mon_01', name: '눈꽃 벽난로 소파',      emoji: '🛋️', color: '#cfe0f2', base: 'LOB03',    desc: '포근한 불빛 옆에 앉으면 겨울 손님도 스르르 녹아요.', claim: '새해 첫 선물 도착! 따뜻한 1월을 시작해요.' },
    { m: 2,  id: 'mon_02', name: '하트 리본 침대',        emoji: '🛏️', color: '#f2b6c9', base: 'bed_013',  desc: '폭신한 이불 위에 분홍 리본이 살랑이는 달콤한 침대예요.', claim: '사랑 가득한 선물이 왔어요. 달콤한 밤 되세요!' },
    { m: 3,  id: 'mon_03', name: '벚꽃 창가 테이블',      emoji: '🌸', color: '#f6c9d8', base: 'RES02',    desc: '창밖에 벚꽃이 흩날리는 듯한 봄빛 테이블이에요.', claim: '봄바람과 함께 벚꽃 선물이 도착했어요!' },
    { m: 4,  id: 'mon_04', name: '튤립 정원 화분',        emoji: '🌷', color: '#f0a35e', base: 'LOB06',    desc: '알록달록 튤립이 방 안까지 봄을 데려와요.', claim: '꽃향기 솔솔, 4월 한정 화분을 받았어요!' },
    { m: 5,  id: 'mon_05', name: '카네이션 액자 장식',    emoji: '💐', color: '#e88a9a', base: 'LOB05',    desc: '고마운 마음을 벽에 걸어 두는 따뜻한 장식이에요.', claim: '감사한 마음을 담은 선물이 도착했어요.' },
    { m: 6,  id: 'mon_06', name: '수국 우산 스탠드',      emoji: '☂️', color: '#9fb7d9', base: 'SPA05',    desc: '비 오는 날에도 몽글하게 반짝이는 수국 장식이에요.', claim: '장마도 예쁘게! 6월 한정 선물을 받았어요.' },
    { m: 7,  id: 'mon_07', name: '수박 파라솔 의자',      emoji: '⛱️', color: '#f26d6d', base: 'RES09',    desc: '시원한 수박빛 그늘에서 쉬어 가는 여름 의자예요.', claim: '여름휴가 기분 제대로! 시원한 선물이 왔어요.' },
    { m: 8,  id: 'mon_08', name: '별빛 해먹 침대',        emoji: '🌌', color: '#5c6bc0', base: 'bed_003',  desc: '밤하늘 별을 보며 흔들흔들 잠드는 해먹이에요.', claim: '반짝이는 밤의 선물, 별빛 해먹을 받았어요!' },
    { m: 9,  id: 'mon_09', name: '보름달 등불',           emoji: '🌕', color: '#f2c14e', base: 'room_011', desc: '둥근 달빛이 객실을 은은하게 밝혀 줘요.', claim: '풍성한 한가위처럼 둥근 선물이 도착했어요.' },
    { m: 10, id: 'mon_10', name: '호박 마녀 모자 램프',   emoji: '🎃', color: '#f08a4b', base: 'room_011', desc: '장난꾸러기 호박이 모자를 쓴 할로윈 램프예요.', claim: '깜짝 선물 등장! 오싹하게 귀여운 10월이에요.' },
    { m: 11, id: 'mon_11', name: '단풍 책장 소파',        emoji: '🍁', color: '#c96f4a', base: 'BAR07',    desc: '붉은 단풍 아래서 책 읽기 좋은 아늑한 자리예요.', claim: '가을 끝자락, 포근한 선물이 도착했어요.' },
    { m: 12, id: 'mon_12', name: '크리스마스 트리 벽난로', emoji: '🎄', color: '#d94b4b', base: 'room_018', desc: '반짝이는 트리와 벽난로가 한 번에 찾아온 연말 장식이에요.', claim: '메리 크리스마스! 올해 마지막 선물을 받았어요.' }
  ];
  const M34_MONTHLY_BY_ID = {};
  (function m34RegisterMonthly() {
    for (let i = 0; i < M34_MONTHLY.length; i++) {
      const mm = M34_MONTHLY[i];
      M34_MONTHLY_BY_ID[mm.id] = mm;
      if (ITEM_BY_ID[mm.id]) continue;
      const base = ITEM_BY_ID[mm.base];
      if (!base) continue;
      registerItem({
        id: mm.id, name: mm.name, categoryId: 'monthly', tier: base.tier, themeTags: ['월간'],
        description: mm.desc, footprint: base.footprint.map(function (c) { return [c[0], c[1]]; }), rotatable: base.rotatable !== false,
        placement: base.placement, price: 0, power: 0, comfort: base.comfort || 6,
        serviceTags: [], zoneTags: base.zoneTags.slice(), capacity: base.capacity || 0, unlockStage: 1,
        allowedZones: ['*'], repFocus: base.repFocus || 'grade', emoji: mm.emoji, color: mm.color,
        shape: base.shape, role: 'prop', monthlyMonth: mm.m, baseItemId: mm.base
      });
    }
  })();

  /* ---------------- 2. 저장 구조 v4 (호텔 이름별 UUID A/B 슬롯 + 공통 원장) ---------------- */
  const V4_INDEX_KEY = 'ha_v4_index';
  const V4_SLOT_PREFIX = 'ha_v4_slot_';
  let m34V4 = null;
  let m34LastSaveAt = 0;
  let m34IntroOpen = false;

  function m34Uuid() {
    let s = '';
    for (let i = 0; i < 4; i++) s += Math.floor(Math.random() * 0x10000).toString(16).padStart(4, '0');
    return s.slice(0, 8) + '-' + s.slice(8, 12) + '-' + s.slice(12, 16);
  }
  function m34MonthKey(d) {
    try {
      const f = new Intl.DateTimeFormat('en-CA', { timeZone: 'Asia/Seoul', year: 'numeric', month: '2-digit' });
      const parts = f.formatToParts(d || new Date());
      let y = '', m = '';
      for (let i = 0; i < parts.length; i++) { if (parts[i].type === 'year') y = parts[i].value; else if (parts[i].type === 'month') m = parts[i].value; }
      if (y && m) return y + '-' + m;
    } catch (e) {}
    const t = new Date((d || new Date()).getTime() + 9 * 3600 * 1000);
    return t.getUTCFullYear() + '-' + String(t.getUTCMonth() + 1).padStart(2, '0');
  }
  function m34SlotKey(id, buf) { return V4_SLOT_PREFIX + id + '_' + buf; }
  function m34ReadSlotBuf(id, buf) {
    try {
      const raw = storageGet(m34SlotKey(id, buf));
      if (!raw) return null;
      const o = JSON.parse(raw);
      if (!o || typeof o.state !== 'string') return null;
      if (hashStr(o.state) !== o.checksum) return null;
      return { snap: JSON.parse(o.state), meta: o };
    } catch (e) { return null; }
  }
  function m34LegacySnapshotRaw() {
    try {
      let ptr = null;
      try { ptr = JSON.parse(storageGet(SK_PTR) || 'null'); } catch (e0) { ptr = null; }
      const order = (ptr && ptr.active === 'B') ? [SK_B, SK_A] : [SK_A, SK_B];
      for (let i = 0; i < order.length; i++) {
        const raw = storageGet(order[i]);
        if (!raw) continue;
        try {
          const slot = JSON.parse(raw);
          if (!slot || typeof slot.body !== 'string') continue;
          if (hashStr(slot.body) !== slot.sum) continue;
          const snap = JSON.parse(slot.body);
          if (snap && snap.schemaVersion === SCHEMA_VERSION && snap.catalogVersion === CATALOG_VERSION) return slot.body;
        } catch (e1) { continue; }
      }
    } catch (e2) {}
    return null;
  }
  function m34V4WriteSlotFirst(id, stateBody) {
    try {
      const sum = hashStr(stateBody);
      const rec = JSON.stringify({ schema: 4, slotId: id, revision: 1, savedAt: Date.now(), state: stateBody, checksum: sum });
      if (!storageSet(m34SlotKey(id, 'A'), rec)) return false;
      const back = storageGet(m34SlotKey(id, 'A'));
      if (!back) return false;
      const bj = JSON.parse(back);
      if (!bj || typeof bj.state !== 'string' || hashStr(bj.state) !== sum) return false;
      return true;
    } catch (e) { return false; }
  }
  function m34V4LegacyPresent() {
    try { return !!(storageGet(SK_PTR) || storageGet(SK_A) || storageGet(SK_B)); } catch (e) { return false; }
  }
  // 기존 ha_* 저장을 활성 슬롯으로 이관 시도. 실제 읽기 검증까지 성공했을 때만 done=true.
  function m34TryCompleteMigration(idx) {
    if (!idx.migration) idx.migration = { done: false, at: 0, sourceHash: '', legacyKeys: [] };
    if (idx.migration.done) return true;
    const legacyRaw = m34LegacySnapshotRaw();
    if (!legacyRaw) {
      // 이관할 저장이 없으면(신규 설치/기존 키 없음) 완료 처리. 키는 있는데 읽기 실패라면 미완료 유지.
      if (!m34V4LegacyPresent()) { idx.migration.done = true; idx.migration.at = Date.now(); }
      return !!idx.migration.done;
    }
    let slot = null;
    for (let i = 0; i < idx.slots.length; i++) if (idx.slots[i].id === idx.activeId && !idx.slots[i].deletedAt) { slot = idx.slots[i]; break; }
    if (!slot) { for (let i = 0; i < idx.slots.length; i++) if (!idx.slots[i].deletedAt) { slot = idx.slots[i]; break; } }
    if (!slot) return false;
    if (slot.buf) return false;   // 이미 새 게임이 저장된 슬롯은 덮어쓰지 않음
    if (!m34V4WriteSlotFirst(slot.id, legacyRaw)) return false;
    slot.buf = 'A'; slot.revision = 1; slot.updatedAt = Date.now();
    try { const s = JSON.parse(legacyRaw); slot.summary = { day: s.day || 1, cash: Math.round(s.cash || 0) }; } catch (e2) {}
    idx.migration.done = true; idx.migration.at = Date.now();
    return true;
  }
  function m34V4Migrate() {
    const idx = {
      schema: 4, activeId: null, slots: [],
      migration: { done: false, at: Date.now(), sourceHash: '', legacyKeys: [] },
      eventLedger: { maxSeenMonth: null, lastSeenTime: 0, claimed: {} }
    };
    try {
      const keys = [];
      try {
        const n = (typeof localStorage !== 'undefined' && localStorage.length) ? localStorage.length : 0;
        for (let i = 0; i < n; i++) {
          const k = localStorage.key(i);
          if (k && k.indexOf('ha_') === 0 && k.indexOf('ha_v4_') !== 0) keys.push(k);
        }
      } catch (e0) {}
      keys.sort();
      idx.migration.legacyKeys = keys.slice();
      idx.migration.sourceHash = hashStr(keys.map(function (k) { return k + ':' + ((storageGet(k) || '').length); }).join('|'));
    } catch (e1) {}
    const id = m34Uuid();
    const now = Date.now();
    const slot = { id: id, name: '나의 첫 호텔', nameKey: '나의 첫 호텔', createdAt: now, updatedAt: now, deletedAt: null, buf: null, revision: 0, summary: null };
    idx.slots.push(slot);
    idx.activeId = id;
    m34TryCompleteMigration(idx);
    try { storageSet(V4_INDEX_KEY, JSON.stringify(idx)); } catch (e3) {}
    return idx;
  }
  function m34V4Load() {
    let idx = null;
    try { idx = JSON.parse(storageGet(V4_INDEX_KEY) || 'null'); } catch (e) { idx = null; }
    if (idx && (idx.schema !== 4 || !Array.isArray(idx.slots) || !idx.slots.length)) idx = null;
    if (!idx) idx = m34V4Migrate();
    // M3.5 — 7일 지난 휴지통 항목 정리 (삭제 표시 후 7일 경과 시 슬롯·버퍼 제거)
    try { if (typeof m35PurgeTrashIdx === 'function') m35PurgeTrashIdx(idx); } catch (eTr) {}
    if (!idx.eventLedger) idx.eventLedger = { maxSeenMonth: null, lastSeenTime: 0, claimed: {} };
    if (!idx.eventLedger.claimed) idx.eventLedger.claimed = {};
    // 이전에 이관이 미완료였다면 다시 시도 (성공했을 때만 done=true 저장)
    if (idx.migration && idx.migration.done === false) {
      if (m34TryCompleteMigration(idx)) { try { storageSet(V4_INDEX_KEY, JSON.stringify(idx)); } catch (e4) {} }
    }
    return idx;
  }
  function m34V4Persist() { try { storageSet(V4_INDEX_KEY, JSON.stringify(m34V4)); } catch (e) {} }
  function m34SlotsAlive() {
    const out = [];
    if (!m34V4 || !m34V4.slots) return out;
    for (let i = 0; i < m34V4.slots.length; i++) if (!m34V4.slots[i].deletedAt) out.push(m34V4.slots[i]);
    return out;
  }
  function m34ActiveSlot() {
    const alive = m34SlotsAlive();
    if (!alive.length) return null;
    for (let i = 0; i < alive.length; i++) if (alive[i].id === m34V4.activeId) return alive[i];
    m34V4.activeId = alive[0].id;
    return alive[0];
  }
  function m34SlotById(id) {
    if (!m34V4 || !m34V4.slots) return null;
    for (let i = 0; i < m34V4.slots.length; i++) if (m34V4.slots[i].id === id && !m34V4.slots[i].deletedAt) return m34V4.slots[i];
    return null;
  }
  function m34NameKey(n) {
    try { n = String(n || '').normalize('NFKC'); } catch (e) {}
    return String(n || '').trim().toLowerCase().replace(/\s+/g, ' ');
  }
  function m34ValidName(n) {
    const t = String(n || '').trim();
    if (!t.length || t.length > 24) return null;
    return t;
  }

  /* M6.6.1 — 타이틀 슬롯 '시작하기 / 이어하기' 판정 (기존 세이브 호환)
   *  초기(카운터만 시작) 상태: 1일차 · 3,000원 · 카운터 1개 · 직원 2명 · 기록 0 · 상층 없음
   *  진행 흔적이 있으면 '이어하기'. summary.played 플래그가 없는 구 세이브는 슬롯 버퍼를 직접 검사한다. */
  const m34FreshCache = {};
  function m34LiveProgressed() {
    try {
      if (typeof G === 'undefined' || !G) return false;
      if ((G.day || 1) > 1) return true;
      const startCash = (typeof START_CASH === 'number' && START_CASH > 0) ? START_CASH : 3000;
      if (Math.round(G.cash || 0) !== startCash) return true;
      const st = G.stats || {};
      const keys = ['checkins', 'totalRevenue', 'returnGuests', 'restaurantServed', 'barServed', 'spaUsed', 'gymUsed', 'reviewsTotal'];
      for (let i = 0; i < keys.length; i++) if ((st[keys[i]] || 0) > 0) return true;
      if (st.uniqueKinds && Object.keys(st.uniqueKinds).length) return true;
      if ((G.history && G.history.length) || G.lastReport) return true;
      if (G.tutDone) return true;
      if ((G.staff || []).length > 2) return true;
      const inst = G.instances || [];
      if (inst.length > 1) return true;
      for (let i = 0; i < inst.length; i++) {
        const it = inst[i] || {}; const tx = String(it.paidTxId || '');
        if ((it.source && it.source !== 'starter') || (tx && tx.indexOf('tx_starter_') !== 0 && tx.indexOf('tx_gift_') !== 0)) return true;
      }
      if ((G.zones || []).length > 1) return true;
      try { if (G.m62 && (G.m62.firstRoomDone || (G.m62.firstRoomZoneId && !G.m62.counterStart))) return true; } catch (e62) {}
      try {
        if (window.__HA_M61__ && typeof window.__HA_M61__.ready === 'function' && window.__HA_M61__.ready() && window.__HA_M61__.__M && window.__HA_M61__.__M.floors) {
          const fl = window.__HA_M61__.__M.floors;
          for (let f = 1; f < fl.length; f++) { if (fl[f] && (fl[f].unlocked || (fl[f].instances && fl[f].instances.length))) return true; }
        }
      } catch (e61) {}
      return false;
    } catch (e) { return false; }
  }
  function m34SnapshotProgressed(snap) {
    try {
      if (!snap) return false;
      if ((snap.day || 1) > 1) return true;
      if (Math.round(snap.cash || 0) !== 3000) return true;
      const st = snap.stats || {};
      const keys = ['checkins', 'totalRevenue', 'returnGuests', 'restaurantServed', 'barServed', 'spaUsed', 'gymUsed', 'reviewsTotal'];
      for (let i = 0; i < keys.length; i++) if ((st[keys[i]] || 0) > 0) return true;
      if (st.uniqueKinds && Object.keys(st.uniqueKinds).length) return true;
      if ((snap.history && snap.history.length) || snap.lastReport) return true;
      if (snap.tutDone) return true;
      if ((snap.staff || []).length > 2) return true;
      const inst = snap.instances || [];
      if (inst.length > 1) return true;
      for (let i = 0; i < inst.length; i++) {
        const it = inst[i] || {}; const tx = String(it.paidTxId || '');
        if ((it.source && it.source !== 'starter') || (tx && tx.indexOf('tx_starter_') !== 0 && tx.indexOf('tx_gift_') !== 0)) return true;
      }
      if ((snap.zones || []).length > 1) return true;
      if (snap.m62 && (snap.m62.firstRoomDone || (snap.m62.firstRoomZoneId && !snap.m62.counterStart))) return true;
      const m61 = snap.m61;
      if (m61 && m61.floors) {
        for (let f = 1; f < m61.floors.length; f++) {
          const fl = m61.floors[f]; if (!fl) continue;
          if (fl.unlocked || (fl.instances && fl.instances.length) || (fl.zones && fl.zones.length)) return true;
        }
      }
      return false;
    } catch (e) { return false; }
  }
  function m34SlotIsFresh(slot) {
    try {
      if (!slot || !slot.buf) return true;
      const sm = slot.summary || null;
      if (sm && typeof sm.played === 'boolean') return !sm.played;
      const ck = slot.id + ':' + (slot.revision || 0) + ':' + (slot.buf || '');
      if (m34FreshCache[ck] !== undefined) return m34FreshCache[ck];
      let fresh = true;
      if (sm) {
        if ((sm.day || 1) > 1) fresh = false;
        else if (typeof sm.cash === 'number' && Math.round(sm.cash) !== 3000) fresh = false;
      }
      if (fresh) {
        let r = m34ReadSlotBuf(slot.id, slot.buf);
        if (!r) r = m34ReadSlotBuf(slot.id, slot.buf === 'A' ? 'B' : 'A');
        if (r && r.snap) fresh = !m34SnapshotProgressed(r.snap);
      }
      m34FreshCache[ck] = fresh;
      return fresh;
    } catch (e) { return true; }
  }

  let m34SaveWarnAt = 0;
  /* M6.6.1 [P0 · GPT #560] 저장 단계 진단 — restorePriorGood() 커밋 판정(commit_save_failed / commit_index_failed)에 사용 */
  let m34SaveDiag = { at: 0, ok: null, stage: null, slotId: null, forced: false, detail: null };
  function m34SaveMarkDiag(stage, slotId, forced, detail) {
    try { m34SaveDiag = { at: Date.now(), ok: stage === 'ok', stage: stage || null, slotId: slotId || null, forced: !!forced, detail: detail ? String(detail) : null }; } catch (e) {}
  }
  function m34SaveFailWarn() {
    try {
      const now = Date.now();
      if (now - m34SaveWarnAt < 8000) return;
      m34SaveWarnAt = now;
      if (typeof showToast === 'function') showToast('⚠️ 저장 공간이 부족해 저장되지 않았습니다');
    } catch (e) {}
  }
  function m34Save(force) {
    const now = Date.now();
    if (!force && now - m34LastSaveAt < 2500) { saveDirty = true; return false; }
    m34LastSaveAt = now; saveDirty = false;
    let slotIdDiag = null;
    try {
      /* M6.6.1 [P0 · 뮤즈 #556 · GPT #557] 오염 상태 + 복원 후보 존재 중에는 자동저장(강제 저장·m34EnterGame 포함)을
         일시정지 — 검증된 정상 버퍼·핀 고정 후보를 덮어쓰지 않는다(진단 키 갱신은 오염 로드 시 별도 유지) */
      if (typeof m654AutosaveGuard === 'function') {
        var g654 = m654AutosaveGuard();
        if (g654 && g654.block) {
          try {
            if (typeof M61 !== 'undefined' && M61.integrity) {
              M61.integrity.autosaveBlocked = (M61.integrity.autosaveBlocked || 0) + 1;
              M61.integrity.lastAutosaveBlocked = { at: now, reason: g654.reason, candidate: g654.candidate || null, forced: !!force, pinKey: g654.pinKey || null };
              if (M61.m654) M61.m654.blockedSaves = (M61.m654.blockedSaves || 0) + 1;
            }
          } catch (e654) {}
          m34SaveMarkDiag('guard_blocked', null, force, g654.reason);
          return false;
        }
      }
      if (!m34V4) m34V4 = m34V4Load();
      const slot = m34ActiveSlot();
      if (!slot) { m34SaveMarkDiag('no_slot', null, force); m34SaveFailWarn(); return false; }
      slotIdDiag = slot.id;
      const snap = snapshot();
      snap.saveRev = (snap.saveRev || 0) + 1;
      G.saveRev = snap.saveRev;
      const body = JSON.stringify(snap);
      const sum = hashStr(body);
      const cur = slot.buf === 'A' ? 'A' : (slot.buf === 'B' ? 'B' : null);
      const next = cur === 'A' ? 'B' : 'A';
      const rec = JSON.stringify({ schema: 4, slotId: slot.id, revision: (slot.revision || 0) + 1, savedAt: now, state: body, checksum: sum });
      /* M6.6.1 [P0 · GPT #560] 슬롯 버퍼 + 인덱스 쓰기를 한 커밋으로 처리 — 인덱스 실패 시 버퍼를 되돌려
         버퍼 revision 이 인덱스보다 앞서 revision_future 로 탈락하는 일을 막는다 */
      const nextKey = m34SlotKey(slot.id, next);
      let prevRaw = null; try { prevRaw = storageGet(nextKey); } catch (ePR) { prevRaw = null; }
      const oldBuf = slot.buf, oldRev = slot.revision, oldUpd = slot.updatedAt, oldSummary = slot.summary, oldActive = m34V4.activeId;
      const rollbackM34Save = function (stage, detail) {
        try { slot.buf = oldBuf; slot.revision = oldRev; slot.updatedAt = oldUpd; slot.summary = oldSummary; m34V4.activeId = oldActive; } catch (eRB0) {}
        try {
          if (prevRaw === null || prevRaw === undefined) { if (typeof localStorage !== 'undefined' && typeof localStorage.removeItem === 'function') localStorage.removeItem(nextKey); }
          else if (typeof localStorage !== 'undefined' && typeof localStorage.setItem === 'function') localStorage.setItem(nextKey, prevRaw);
        } catch (eRB1) {}
        m34SaveMarkDiag(stage, slot.id, force, detail);
        m34SaveFailWarn();
        return false;
      };
      if (!storageSet(nextKey, rec)) { m34SaveMarkDiag('slot_write', slot.id, force); m34SaveFailWarn(); return false; }
      const back = storageGet(nextKey);
      if (!back) { m34SaveMarkDiag('slot_readback', slot.id, force); m34SaveFailWarn(); return false; }
      let bj = null; try { bj = JSON.parse(back); } catch (eBJ) { bj = null; }
      if (!bj || typeof bj.state !== 'string' || hashStr(bj.state) !== sum) { m34SaveMarkDiag('slot_readback', slot.id, force); m34SaveFailWarn(); return false; }
      slot.buf = next; slot.revision = (slot.revision || 0) + 1; slot.updatedAt = now;
      slot.summary = { day: G.day, cash: Math.round(G.cash), played: m34LiveProgressed() };
      m34V4.activeId = slot.id;
      let idxOk = false;
      try { idxOk = storageSet(V4_INDEX_KEY, JSON.stringify(m34V4)); } catch (eIW) { idxOk = false; }
      if (!idxOk) return rollbackM34Save('index_write', 'setItem_failed');
      /* 인덱스 재읽기 확인 — 슬롯 revision·buf 가 실제로 반영됐는지 */
      let idxBack = null; try { idxBack = JSON.parse(storageGet(V4_INDEX_KEY) || 'null'); } catch (eIR) { idxBack = null; }
      let idxSlot = null;
      if (idxBack && Array.isArray(idxBack.slots)) { for (let ii = 0; ii < idxBack.slots.length; ii++) if (idxBack.slots[ii] && idxBack.slots[ii].id === slot.id) { idxSlot = idxBack.slots[ii]; break; } }
      if (!idxSlot || idxSlot.revision !== slot.revision || idxSlot.buf !== next || idxSlot.updatedAt !== now) return rollbackM34Save('index_readback', 'mismatch');
      m34SaveMarkDiag('ok', slot.id, force);
      return true;
    } catch (e) { m34SaveMarkDiag('exception', slotIdDiag, force, (e && e.message) || e); m34SaveFailWarn(); return false; }
  }
  function m34Load() {
    try {
      if (!m34V4) m34V4 = m34V4Load();
      const slot = m34ActiveSlot();
      if (!slot || !slot.buf) return false;
      const order = slot.buf === 'A' ? ['A', 'B'] : ['B', 'A'];
      for (let i = 0; i < order.length; i++) {
        const r = m34ReadSlotBuf(slot.id, order[i]);
        if (r && restoreSnap(r.snap)) { saveDirty = false; return true; }
      }
    } catch (e) {}
    return false;
  }
  // 브라우저에서는 v4 슬롯 저장으로 교체 (헤드리스는 원래 saveState/loadState 유지 → verify_m1 18/18)
  saveState = m34Save;
  loadState = m34Load;

  /* ---------------- 3. 월간 이벤트 원장 ---------------- */
  function m34MonthlyClaimed(m) {
    if (!m34V4) m34V4 = m34V4Load();
    const mk = m34MonthKey().slice(0, 4) + '-' + String(m).padStart(2, '0');
    return !!m34V4.eventLedger.claimed[mk];
  }
  function m34MonthlyOwned(itemId) {
    if (!m34V4) m34V4 = m34V4Load();
    const c = m34V4.eventLedger.claimed;
    for (const k in c) if (c[k] === itemId) return true;
    return false;
  }
  function m34ItemLocked(d) {
    if (!d) return false;
    if (!d.monthlyMonth) return false;
    return !m34MonthlyOwned(d.id);
  }
  function m34SheetCost(d) {
    if (d.monthlyMonth) return (m34MonthlyOwned(d.id) ? '🎁 선물 · ★' : '🔒 월간 · ★') + d.tier;
    return d.price.toLocaleString() + '원 · ★' + d.tier;
  }
  function m34SheetMeta(d, locked) {
    if (d.monthlyMonth) return locked ? ('🔒 ' + d.monthlyMonth + '월 한정 선물') : ('🎁 ' + d.monthlyMonth + '월 선물 · 배치 가능');
    return locked ? ('🔒 ' + d.unlockStage + '단계 해금') : (fpSizeLabel(d) + ' · ' + d.unlockStage + '단계');
  }
  const m34OrigHTC = handleToolClick;
  handleToolClick = function (id) {
    if (id && id.indexOf('item:') === 0) {
      const d = ITEM_BY_ID[id.slice(5)];
      if (d && m34ItemLocked(d)) { showToast('🔒 ' + d.name + '은(는) ' + d.monthlyMonth + '월에 받을 수 있는 월간 선물이에요'); return; }
    }
    return m34OrigHTC(id);
  };

  function m34ClaimMonthly() {
    if (!m34V4) m34V4 = m34V4Load();
    const mk = m34MonthKey();
    const m = parseInt(mk.slice(5, 7), 10) || 1;
    const def = M34_MONTHLY[m - 1];
    const led = m34V4.eventLedger;
    if (led.claimed[mk]) return null;
    led.claimed[mk] = def.id;
    if (!led.maxSeenMonth || mk > led.maxSeenMonth) led.maxSeenMonth = mk;
    led.lastSeenTime = Date.now();
    m34V4Persist();
    try { AudioFX.play('fanfare'); } catch (e) {}
    return def;
  }
  function m34RenderMonthly() {
    const body = document.getElementById('m34MonthlyBody');
    if (!body) return;
    const mk = m34MonthKey();
    const curM = parseInt(mk.slice(5, 7), 10) || 1;
    const cur = M34_MONTHLY[curM - 1];
    const claimed = !!(m34V4 && m34V4.eventLedger.claimed[mk]);
    let html = '<div class="m34-now ' + (claimed ? 'done' : '') + '">';
    html += '<div class="m34-now-month">' + curM + '월 한정 선물</div>';
    html += '<div class="m34-now-emoji">' + cur.emoji + '</div>';
    html += '<div class="m34-now-name">' + esc(cur.name) + '</div>';
    html += '<div class="m34-now-desc">' + esc(cur.desc) + '</div>';
    if (claimed) html += '<div class="m34-claim-msg">🎉 ' + esc(cur.claim) + '</div>';
    html += '<button class="' + (claimed ? 'm34-claim-btn done' : 'm34-claim-btn') + '" id="m34ClaimBtn" type="button"' + (claimed ? ' disabled' : '') + '>' + (claimed ? '수령 완료 ✓' : '🎁 선물 받기') + '</button>';
    html += '</div>';
    html += '<div class="m34-cal-title">📅 1~12월 한정 아이템 미리보기</div>';
    html += '<div class="m34-cal">';
    for (let i = 0; i < M34_MONTHLY.length; i++) {
      const it = M34_MONTHLY[i];
      const itMk = mk.slice(0, 4) + '-' + String(it.m).padStart(2, '0');
      const got = !!m34V4.eventLedger.claimed[itMk];
      const isNow = (it.m === curM);
      const cls = 'm34-cal-item' + (isNow ? ' now' : '') + (got ? ' got' : '') + (it.m < curM && !got ? ' past' : '');
      html += '<div class="' + cls + '"><div class="m34-cal-m">' + it.m + '월' + (got ? ' ✓' : '') + '</div><div class="m34-cal-e">' + it.emoji + '</div><div class="m34-cal-n">' + esc(it.name) + '</div><div class="m34-cal-d">' + esc(it.desc) + '</div></div>';
    }
    html += '</div>';
    html += '<div class="m34-cal-note">🎁 월간 선물은 모든 호텔이 함께 쓰는 공통 원장으로, 한 달에 한 번만 받을 수 있어요. 받은 선물은 [가구 → 월간]에서 무료로 배치할 수 있어요.</div>';
    body.innerHTML = html;
  }
  function m34OpenMonthly() {
    if (!m34V4) m34V4 = m34V4Load();
    m34RenderMonthly();
    const el = document.getElementById('m34Monthly');
    if (el) { el.hidden = false; if (el.classList) el.classList.add('show'); }
    try { AudioFX.play('tap'); } catch (e) {}
  }
  function m34CloseMonthly() {
    const el = document.getElementById('m34Monthly');
    if (el) { el.hidden = true; if (el.classList) el.classList.remove('show'); }
  }

  /* ---------------- 4. 인트로 타이틀 화면 ---------------- */
  function m34RenderIntro() {
    if (!m34V4) m34V4 = m34V4Load();
    m34ActiveSlot();
    const list = document.getElementById('m34SlotList');
    const alive = m34SlotsAlive();
    const active = m34ActiveSlot();
    if (list) {
      let html = '';
      for (let i = 0; i < alive.length; i++) {
        const s = alive[i];
        const isA = active && s.id === active.id;
        const meta = s.summary ? (s.summary.day + '일차 · ' + (s.summary.cash || 0).toLocaleString() + '원') : '새 호텔';
        const fresh = m34SlotIsFresh(s);
        const goLabel = fresh ? '시작하기' : '이어하기';
        html += '<div class="m34-slot' + (isA ? ' active' : '') + '" data-slot="' + esc(s.id) + '">' +
          '<span class="m34-slot-ico">' + (isA ? '🏨' : '🏩') + '</span>' +
          '<span class="m34-slot-main"><b>' + esc(s.name) + '</b><small>' + esc(meta) + '</small></span>' +
          (isA ? '<span class="m34-slot-now">사용 중</span>' : '') +
          '<button class="m34-slot-go' + (fresh ? ' fresh' : '') + '" type="button" data-go="' + esc(s.id) + '" aria-label="' + esc(s.name) + ' ' + goLabel + '">' + goLabel + '</button>' +
          '<button class="m34-slot-del" type="button" data-del="' + esc(s.id) + '" aria-label="호텔 삭제">🗑</button></div>';
      }
      list.innerHTML = html;
    }
    const input = document.getElementById('m34HotelName');
    if (input && active) input.value = active.name;
    const startBtn = document.getElementById('m34StartBtn');
    if (startBtn) startBtn.textContent = '+ 새 호텔 시작하기';
    try { if (typeof m35RenderTrash === 'function') m35RenderTrash(); } catch (eTr) {}
  }
  function m34ResetViewAfterSlotChange() {
    try { if (typeof window !== 'undefined' && typeof window.__HA_M63_FLUSH__ === 'function') window.__HA_M63_FLUSH__('hotel'); } catch (e0) {}
    try { selected = null; } catch (e1) {}
    try { inspectorOpen = false; inspectPanel.classList.remove('show'); } catch (e2) {}
    try { dragStartTile = null; dragCurTile = null; } catch (e3) {}
    try { if (view3d && view3d.centerCamera) view3d.centerCamera(); else centerCamera(); } catch (e4) {}
    try { renderStrip(); updateHud(); } catch (e5) {}
  }
  function m34SwitchSlot(id) {
    if (!m34V4) m34V4 = m34V4Load();
    if (id === m34V4.activeId) { m34RenderIntro(); return; }
    const target = m34SlotById(id);
    if (!target) return;
    saveState(true);
    m34V4.activeId = id;
    m34V4Persist();
    const ok = m34Load();
    if (!ok) { newGoshiwonGame(); saveState(true); }
    m34ResetViewAfterSlotChange();
    m34RenderIntro();
    showToast('🏨 「' + target.name + '」 호텔로 전환했어요');
    try { AudioFX.play('tap'); } catch (e) {}
  }
  function m34EnterGame() {
    m34IntroOpen = false;
    /* M6.6.2 P2-5 — 타이틀에서 같은 호텔로 돌아올 때도 이전 미리보기/확정 바가 남지 않게 */
    try { if (typeof window !== 'undefined' && typeof window.__HA_M63_FLUSH__ === 'function') window.__HA_M63_FLUSH__('title'); } catch (eTf4) {}
    const el = document.getElementById('m34Intro');
    if (el) { el.hidden = true; if (el.classList) el.classList.remove('show'); }
    try { saveState(true); } catch (e1) {}
    try { AudioFX.play('ding'); } catch (e2) {}
    try { if (view3d && view3d.centerCamera) view3d.centerCamera(); else centerCamera(); } catch (e3) {}
    try { renderStrip(); updateHud(); } catch (e4) {}
    showToast('🏨 나홀로 호텔에 오신 걸 환영해요!');
  }
  /* M6.6.1 — 저장된 호텔 카드 우측 버튼(시작하기/이어하기): 그 슬롯을 즉시 선택+진입 */
  function m34QuickEnterSlot(id) {
    try {
      if (!id) return false;
      if (!m34V4) m34V4 = m34V4Load();
      const target = m34SlotById(id);
      if (!target) return false;
      if (m34SlotIsFresh(target)) {
        try { g32GuideOff = false; } catch (eG0) {}
        try { localStorage.removeItem(G32_GUIDE_KEY); } catch (eG1) {}
      }
      if (m34V4.activeId !== id) m34SwitchSlot(id);
      m34EnterGame();
      return true;
    } catch (e) { return false; }
  }
  /* M6.6.1 — 하단 '+ 새 호텔 시작하기': 이름칸이 지금 호텔 이름 그대로면 기본 이름으로 새 슬롯을 만들고 바로 시작 */
  function m34StartNewFromTitle() {
    try {
      if (!m34V4) m34V4 = m34V4Load();
      const active = m34ActiveSlot();
      const inp = document.getElementById('m34HotelName');
      let typed = inp ? String(inp.value || '').trim().slice(0, 24) : '';
      if (active && typed && m34NameKey(typed) === m34NameKey(active.name)) typed = '';
      if (typed) {
        const nk = m34NameKey(typed);
        const alive = m34SlotsAlive();
        for (let i = 0; i < alive.length; i++) if (m34NameKey(alive[i].name) === nk) { typed = ''; break; }
      }
      try { g32GuideOff = false; } catch (eG0) {}
      try { localStorage.removeItem(G32_GUIDE_KEY); } catch (eG1) {}
      const slot = m34CreateSlot(typed);
      if (!slot) return null;
      m34EnterGame();
      return slot;
    } catch (e) { return null; }
  }
  function m34ShowIntro() {
    /* M6.6.2 P2-5 [GPT #576] — 타이틀(홈) 진입 시에도 미리보기·확정 바를 취소해 같은 호텔 이어하기에 남지 않게 */
    try { if (typeof window !== 'undefined' && typeof window.__HA_M63_FLUSH__ === 'function') window.__HA_M63_FLUSH__('title'); } catch (eTf0) {}
    try { if (window.__HA_M662__ && typeof window.__HA_M662__.noteTitleFlush === 'function') window.__HA_M662__.noteTitleFlush('showIntro'); } catch (eTf1) {}
    m34V4 = m34V4Load();
    m34RenderIntro();
    m34IntroOpen = true;
    const el = document.getElementById('m34Intro');
    if (el) { el.hidden = false; if (el.classList) el.classList.add('show'); }
    const cb = document.getElementById('m34CtxBar');
    if (cb) cb.hidden = true;
  }
  function m34CreateSlot(name) {
    if (!m34V4) m34V4 = m34V4Load();
    const alive = m34SlotsAlive();
    if (alive.length >= 10) { showToast('호텔은 최대 10개까지 만들 수 있어요'); return null; }
    let nm = m34ValidName(name);
    if (!nm) {
      let n = alive.length + 1;
      nm = '새 호텔 ' + n;
      for (let guard = 0; guard < 30; guard++) {
        const ck = m34NameKey(nm); let dup = false;
        for (let i = 0; i < alive.length; i++) if (m34NameKey(alive[i].name) === ck) { dup = true; break; }
        if (!dup) break;
        n++; nm = '새 호텔 ' + n;
      }
    }
    const nk = m34NameKey(nm);
    for (let i = 0; i < alive.length; i++) if (m34NameKey(alive[i].name) === nk) { showToast('같은 이름의 호텔이 이미 있어요'); return null; }
    saveState(true);
    const now = Date.now();
    const slot = { id: m34Uuid(), name: nm, nameKey: nk, createdAt: now, updatedAt: now, deletedAt: null, buf: null, revision: 0, summary: null };
    m34V4.slots.push(slot);
    m34V4.activeId = slot.id;
    m34V4Persist();
    newGoshiwonGame();
    saveState(true);
    m34ResetViewAfterSlotChange();
    m34RenderIntro();
    showToast('🏨 새 호텔 「' + nm + '」을(를) 시작했어요!');
    return slot;
  }
  function m34RenameActiveSlot(name) {
    if (!m34V4) m34V4 = m34V4Load();
    const active = m34ActiveSlot();
    if (!active) return false;
    const nm = m34ValidName(name);
    if (!nm) { showToast('호텔 이름은 1~24자로 입력해 주세요'); return false; }
    const nk = m34NameKey(nm);
    const alive = m34SlotsAlive();
    for (let i = 0; i < alive.length; i++) if (alive[i].id !== active.id && m34NameKey(alive[i].name) === nk) { showToast('같은 이름의 호텔이 이미 있어요'); return false; }
    active.name = nm; active.nameKey = nk; active.updatedAt = Date.now();
    m34V4Persist();
    m34RenderIntro();
    showToast('🏨 호텔 이름을 「' + nm + '」(으)로 저장했어요');
    return true;
  }
  function m34DeleteSlot(id) {
    if (!m34V4) m34V4 = m34V4Load();
    const slot = m34SlotById(id);
    if (!slot) return false;
    slot.deletedAt = Date.now();
    m34V4Persist();
    if (m34V4.activeId === id) {
      const alive = m34SlotsAlive();
      if (alive.length) {
        m34V4.activeId = alive[0].id;
        m34V4Persist();
        const ok = m34Load();
        if (!ok) { newGoshiwonGame(); saveState(true); }
        m34ResetViewAfterSlotChange();
      } else {
        const ns = { id: m34Uuid(), name: '나의 첫 호텔', nameKey: '나의 첫 호텔', createdAt: Date.now(), updatedAt: Date.now(), deletedAt: null, buf: null, revision: 0, summary: null };
        m34V4.slots.push(ns);
        m34V4.activeId = ns.id;
        m34V4Persist();
        newGoshiwonGame();
        saveState(true);
        m34ResetViewAfterSlotChange();
      }
    }
    m34RenderIntro();
    showToast('🗑 호텔을 삭제했어요 (7일 동안 휴지통에 보관)');
    return true;
  }

  (function m34BindIntro() {
    const intro = document.getElementById('m34Intro');
    if (intro && intro.addEventListener) {
      intro.addEventListener('click', function (e) {
        const t = e && e.target;
        if (!t || !t.closest) return;
        if (t.closest('#m35TrashToggle')) {
          if (typeof m35ToggleTrash === 'function') m35ToggleTrash();
          return;
        }
        const tr = t.closest('[data-restore]');
        if (tr) { if (typeof m34RestoreSlot === 'function') m34RestoreSlot(tr.getAttribute('data-restore') || tr.dataset.restore); return; }
        const go = t.closest('[data-go]');
        if (go) { m34QuickEnterSlot(go.getAttribute('data-go') || go.dataset.go); return; }
        const del = t.closest('[data-del]');
        if (del) {
          const wrap = del.closest('.m34-slot');
          if (del.dataset.confirm === '1') { m34DeleteSlot(del.dataset.del); return; }
          del.dataset.confirm = '1'; del.textContent = '정말 삭제?';
          if (wrap) wrap.classList.add('confirm');
          return;
        }
        const slot = t.closest('[data-slot]');
        if (slot) { m34SwitchSlot(slot.dataset.slot); return; }
        if (t.closest('#m34SaveName')) { const inp = document.getElementById('m34HotelName'); m34RenameActiveSlot(inp ? inp.value : ''); return; }
        if (t.closest('#m34StartBtn')) { m34StartNewFromTitle(); return; }
        if (t.closest('#m34GiftBtn')) { m34OpenMonthly(); return; }
        if (t.closest('#m34IdeaBtn')) { const el = document.getElementById('m34Idea'); if (el) el.hidden = false; return; }
      });
    }
    const idea = document.getElementById('m34Idea');
    if (idea && idea.addEventListener) {
      idea.addEventListener('click', function (e) {
        const t = e && e.target;
        if (!t) return;
        if (t === idea || (t.closest && t.closest('#m34IdeaClose'))) idea.hidden = true;
      });
    }
    const mon = document.getElementById('m34Monthly');
    if (mon && mon.addEventListener) {
      mon.addEventListener('click', function (e) {
        const t = e && e.target;
        if (!t || !t.closest) return;
        if (t.closest('#m34MonthlyClose') || t === mon) { m34CloseMonthly(); return; }
        if (t.closest('#m34ClaimBtn')) {
          const def = m34ClaimMonthly();
          if (def) { m34RenderMonthly(); showToast('🎁 ' + def.claim); try { updateHud(); } catch (e0) {} }
          return;
        }
      });
    }
    const home = document.getElementById('m34HomeBtn');
    if (home && home.addEventListener) home.addEventListener('click', function () { try { if (typeof window !== 'undefined' && typeof window.__HA_M63_FLUSH__ === 'function') window.__HA_M63_FLUSH__('title'); } catch (eTf2) {} try { if (window.__HA_M662__ && typeof window.__HA_M662__.noteTitleFlush === 'function') window.__HA_M662__.noteTitleFlush('home'); } catch (eTf3) {} try { saveState(true); } catch (e) {} m34ShowIntro(); });
    const tplBtn = document.getElementById('roomTplBtn');
    if (tplBtn && tplBtn.addEventListener) {
      tplBtn.addEventListener('click', function () {
        if (tool === 'roomtpl') { tool = 'pan'; showToast('🏠 방 템플릿 OFF'); }
        else { tool = 'roomtpl'; showToast('🏠 빈 땅을 탭하면 3×3 고시원 방(바닥+벽+문+침대)이 한 번에!'); }
        if (tplBtn.classList) tplBtn.classList.toggle('active', tool === 'roomtpl');
        try { AudioFX.play('tap'); } catch (e) {}
      });
    }
  })();

  /* ---------------- 5. 쉬운 건축: 벽+문 자동 완성 / 3×3 방 템플릿 / 100% 환급 ---------------- */
  function m34ZoneRing(z) {
    const ring = [];
    for (let y = z.y1 - 1; y <= z.y2 + 1; y++) {
      for (let x = z.x1 - 1; x <= z.x2 + 1; x++) {
        if (x >= z.x1 && x <= z.x2 && y >= z.y1 && y <= z.y2) continue;
        if (!inBounds(x, y)) continue;
        ring.push([x, y]);
      }
    }
    return ring;
  }
  function m34PickDoorCell(z, ring) {
    let reach = null;
    try { reach = computeReach(null); } catch (e0) { reach = null; }
    let best = null, bestScore = 1e9;
    for (let i = 0; i < ring.length; i++) {
      const c = ring[i];
      const x = c[0], y = c[1];
      // orthogonally adjacent to zone interior?
      let touches = false;
      for (let d = 0; d < DIRS.length; d++) {
        const nx = x + DIRS[d][0], ny = y + DIRS[d][1];
        if (nx >= z.x1 && nx <= z.x2 && ny >= z.y1 && ny <= z.y2) { touches = true; break; }
      }
      if (!touches) continue;
      if (!inBounds(x, y)) continue;
      const t = G.tiles[y][x];
      if (t.wall || t.door || t.floor === 'road' || INST_AT.has(key2(x, y))) continue;
      // has walkable & reachable neighbour outside the zone
      let ok = false;
      for (let d = 0; d < DIRS.length; d++) {
        const nx = x + DIRS[d][0], ny = y + DIRS[d][1];
        if (nx >= z.x1 && nx <= z.x2 && ny >= z.y1 && ny <= z.y2) continue;
        if (!inBounds(nx, ny)) continue;
        if (!canWalk(nx, ny, null)) continue;
        if (reach && !reach[ny * G.cols + nx]) continue;
        ok = true; break;
      }
      if (!ok) continue;
      const score = Math.abs(x - G.entry.x) + (y === z.y2 + 1 ? 0 : 60) + (y === z.y1 - 1 ? 25 : 0);
      if (score < bestScore) { bestScore = score; best = c; }
    }
    return best;
  }
  function m34AutoWallQuote(z) {
    const ring = m34ZoneRing(z);
    let doorCell = null;
    for (let i = 0; i < ring.length; i++) if (G.tiles[ring[i][1]][ring[i][0]].door) { doorCell = ring[i]; break; }
    const newDoor = doorCell ? null : m34PickDoorCell(z, ring);
    const doorPick = doorCell || newDoor;
    const wallCells = [];
    for (let i = 0; i < ring.length; i++) {
      const c = ring[i];
      if (doorPick && c[0] === doorPick[0] && c[1] === doorPick[1]) continue;
      const t = G.tiles[c[1]][c[0]];
      if (t.floor === 'road') continue;
      if (t.wall || t.door) continue;
      if (INST_AT.has(key2(c[0], c[1]))) continue;
      wallCells.push(c);
    }
    let cost = wallCells.length * WALL_COST;
    if (newDoor) cost += DOOR_COST;
    return { ring: ring, doorCell: doorPick, newDoor: newDoor, wallCells: wallCells, cost: cost, changes: wallCells.length + (newDoor ? 1 : 0) };
  }
  function m34AutoWallZone(z) {
    if (!z) return false;
    const q = m34AutoWallQuote(z);
    if (!q.changes) { showToast('✅ 이 구역은 벽과 문이 이미 완성돼 있어요'); return false; }
    if (G.cash < q.cost) { showToast('코인이 부족해요 (벽+문 자동 완성 ' + q.cost.toLocaleString() + '원)'); return false; }
    let total = 0;
    if (q.newDoor) {
      const t = G.tiles[q.newDoor[1]][q.newDoor[0]];
      t.door = true; t.wall = false; t.pd = true; t.pw = false; total += DOOR_COST;
    }
    for (let i = 0; i < q.wallCells.length; i++) {
      const c = q.wallCells[i];
      const t = G.tiles[c[1]][c[0]];
      t.wall = true; t.door = false; t.pw = true; t.pd = false; total += WALL_COST;
    }
    G.cash -= total; G.daily.capex += total;
    bumpTopology();
    saveState(true);
    try { AudioFX.play('place'); } catch (e0) {}
    showToast('🧱 벽+문 자동 완성! 벽 ' + q.wallCells.length + '칸' + (q.newDoor ? ' + 문 1개' : '') + ' · ' + total.toLocaleString() + '원');
    try { updateHud(); } catch (e1) {}
    return true;
  }
  function m34PlaceRoomTemplate(tx, ty) {
    if (!G) return null;
    const x1 = Math.max(1, Math.min(G.cols - 4, tx - 1));
    const y1 = Math.max(1, Math.min(G.rows - 5, ty - 1));
    const x2 = x1 + 2, y2 = y1 + 2;
    // 1) 내부 3×3 + 둘레 링 검사
    for (let y = y1; y <= y2; y++) for (let x = x1; x <= x2; x++) {
      const t = G.tiles[y][x];
      if (t.wall || t.door) { showToast('빈 땅(벽·문 없는 자리)에 놓아주세요'); return null; }
      if (t.floor === 'road') { showToast('도로 위에는 방을 지을 수 없어요'); return null; }
      if (INST_AT.has(key2(x, y))) { showToast('가구가 있는 자리에는 방을 지을 수 없어요'); return null; }
      if (ZONE_AT.has(key2(x, y))) { showToast('이미 구역이 있는 자리예요'); return null; }
    }
    const ring = [];
    for (let y = y1 - 1; y <= y2 + 1; y++) for (let x = x1 - 1; x <= x2 + 1; x++) {
      if (x >= x1 && x <= x2 && y >= y1 && y <= y2) continue;
      if (!inBounds(x, y)) { showToast('부지 가장자리에는 방을 지을 수 없어요'); return null; }
      const t = G.tiles[y][x];
      if (t.floor === 'road' || INST_AT.has(key2(x, y))) { showToast('둘레에 도로·가구가 있어 방을 지을 수 없어요'); return null; }
      ring.push([x, y]);
    }
    const zTmp = { x1: x1, y1: y1, x2: x2, y2: y2 };
    let doorCell = null;
    for (let i = 0; i < ring.length; i++) if (G.tiles[ring[i][1]][ring[i][0]].door) { doorCell = ring[i]; break; }
    const newDoor = doorCell ? null : m34PickDoorCell(zTmp, ring);
    const doorPick = doorCell || newDoor;
    const wallCells = [];
    for (let i = 0; i < ring.length; i++) {
      const c = ring[i];
      if (doorPick && c[0] === doorPick[0] && c[1] === doorPick[1]) continue;
      const t = G.tiles[c[1]][c[0]];
      if (t.wall || t.door) continue;
      wallCells.push(c);
    }
    // 2) 비용 합산 (바닥 + 벽 + 문 + 간이 매트)
    let floorCost = 0;
    for (let y = y1; y <= y2; y++) for (let x = x1; x <= x2; x++) if (G.tiles[y][x].floor !== 'wood') floorCost += FLOORS.wood.cost;
    const bedDef = ITEM_BY_ID['bed_001'];
    const bedX = x1, bedY = y1 + 1, bedRot = 1;
    const total = floorCost + wallCells.length * WALL_COST + (newDoor ? DOOR_COST : 0) + bedDef.price;
    if (G.cash < total) { showToast('코인이 부족해요 (3×3 고시원 방 합산 ' + total.toLocaleString() + '원)'); return null; }
    // 3) 1회 합산 차감
    G.cash -= total; G.daily.capex += total;
    const txId = 'tx_tpl_' + (++G.seq);
    G.paidTxIds.push(txId);
    for (let y = y1; y <= y2; y++) for (let x = x1; x <= x2; x++) { if (G.tiles[y][x].floor !== 'wood') { G.tiles[y][x].floor = 'wood'; G.tiles[y][x].pf = true; } }
    if (newDoor) { const t = G.tiles[newDoor[1]][newDoor[0]]; t.door = true; t.wall = false; t.pd = true; t.pw = false; }
    for (let i = 0; i < wallCells.length; i++) { const t = G.tiles[wallCells[i][1]][wallCells[i][0]]; t.wall = true; t.door = false; t.pw = true; t.pd = false; }
    const aw0 = G.autoWall; G.autoWall = false;
    let z = null;
    try { z = paintZone('room', x1, y1, x2, y2); } catch (eP) { z = null; }
    G.autoWall = aw0;
    if (!z) { G.cash += total; G.daily.capex -= total; showToast('방 템플릿을 지을 수 없어요'); return null; }
    const inst = { uid: 'i_' + (++G.seq), itemId: 'bed_001', x: bedX, y: bedY, rot: bedRot, state: 'pending_build', paidPrice: bedDef.price, paidTxId: txId, paidCost: bedDef.price, source: 'paid', reserved: [], progress: 0, broken: false };
    G.instances.push(inst);
    reindexInstances();
    enqueueJob('build', inst.uid, z.id, { paidTxId: txId });
    bumpTopology();
    saveState(true);
    try { AudioFX.play('place'); } catch (e0) {}
    addFloat((x1 + 1.5) * TILE, y1 * TILE, '🏠 방 템플릿!', '#3d7fd0');
    showToast('🏠 3×3 고시원 방 완성! 바닥+벽+문+간이 매트 (' + total.toLocaleString() + '원)');
    try { selected = { kind: 'zone', id: z.id }; if (!inspectorOpen) { inspectorOpen = true; inspectPanel.classList.add('show'); } updateInspector(); } catch (e1) {}
    try { updateHud(); } catch (e2) {}
    return z;
  }

  /* ---------------- 6. 방 가구 슬롯 & 제자리 업그레이드 ---------------- */
  const M34_FAMILIES = {
    // M3.5 — 5★ 캐노피(시그니처 bed_030)까지 끊김 없이 업그레이드 (brief: bed_001 → … → bed_027 → bed_030)
    bed:   { label: '침대', emoji: '🛏️', ids: ['bed_001', 'bed_007', 'bed_014', 'bed_021', 'bed_027', 'bed_030'] },
    sofa:  { label: '소파', emoji: '🛋️', ids: ['LOB03', 'room_020'] },
    tv:    { label: 'TV',   emoji: '📺', ids: ['room_022'] },
    desk:  { label: '책상', emoji: '🗄️', ids: ['room_002', 'room_008', 'room_014', 'room_023', 'room_030'] },
    plant: { label: '화분', emoji: '🪴', ids: ['LOB06', 'room_024', 'room_028'] }
  };
  const M34_FAMILY_KEYS = ['bed', 'sofa', 'tv', 'desk', 'plant'];
  function m34SlotOfItem(itemId) {
    for (let i = 0; i < M34_FAMILY_KEYS.length; i++) {
      const k = M34_FAMILY_KEYS[i];
      if (M34_FAMILIES[k].ids.indexOf(itemId) !== -1) return k;
    }
    return null;
  }
  function m34UpgradeInfo(inst) {
    if (!inst) return null;
    const fk = m34SlotOfItem(inst.itemId);
    if (!fk) return null;
    const fam = M34_FAMILIES[fk];
    const idx = fam.ids.indexOf(inst.itemId);
    if (idx < 0 || idx + 1 >= fam.ids.length) return null;
    const cur = ITEM_BY_ID[inst.itemId], next = ITEM_BY_ID[fam.ids[idx + 1]];
    if (!cur || !next) return null;
    return { fam: fk, next: next, priceDiff: Math.max(0, next.price - cur.price) };
  }
  function m34CanFit(inst, nextDef) {
    const cells = footprintWorld(nextDef, inst.rot, inst.x, inst.y);
    const z = zoneAt(inst.x, inst.y);
    for (let i = 0; i < cells.length; i++) {
      const c = cells[i];
      if (!inBounds(c[0], c[1])) return false;
      const t = G.tiles[c[1]][c[0]];
      if (t.wall || t.door || t.floor === 'road') return false;
      const uidHere = INST_AT.get(key2(c[0], c[1]));
      if (uidHere && uidHere !== inst.uid) return false;
      if (z && zoneAt(c[0], c[1]) !== z) return false;
    }
    return true;
  }
  function m34UpgradeInst(inst) {
    if (!inst) return null;
    const info = m34UpgradeInfo(inst);
    if (!info) { showToast('더 이상 업그레이드할 수 없는 가구예요'); return null; }
    if (!m34CanFit(inst, info.next)) { showToast('자리가 부족해요 — 넓은 자리로 옮기거나 다른 가구를 정리해 주세요'); return null; }
    if (G.cash < info.priceDiff) { showToast('코인이 부족해요 (업그레이드 차액 ' + info.priceDiff.toLocaleString() + '원)'); return null; }
    const oldTier = (ITEM_BY_ID[inst.itemId] || {}).tier || 1;
    G.cash -= info.priceDiff; G.daily.capex += info.priceDiff;
    const txId = 'tx_up_' + (++G.seq);
    G.paidTxIds.push(txId);
    inst.paidCost = (inst.paidCost !== undefined ? inst.paidCost : inst.paidPrice || 0) + info.priceDiff;
    inst.itemId = info.next.id;
    inst.paidPrice = info.next.price;
    inst.source = 'paid';
    reindexInstances();
    bumpTopology();
    saveState(true);
    try { AudioFX.play('fanfare'); } catch (e0) {}
    addFloat((inst.x + 0.5) * TILE, inst.y * TILE, '⬆️ ' + info.next.tier + '★ 업그레이드!', '#d9931c');
    showToast('⬆️ ' + info.next.name + ' (' + oldTier + '★ → ' + info.next.tier + '★) · 차액 ' + info.priceDiff.toLocaleString() + '원');
    try { renderStrip(); updateHud(); } catch (e1) {}
    return inst;
  }
  function m34FindInZoneItem(z, famKey) {
    const fam = M34_FAMILIES[famKey];
    for (let i = 0; i < G.instances.length; i++) {
      const it = G.instances[i];
      if (it.x < z.x1 || it.x > z.x2 || it.y < z.y1 || it.y > z.y2) continue;
      if (fam.ids.indexOf(it.itemId) !== -1) return it;
    }
    return null;
  }
  function m34InstallSlot(z, famKey) {
    if (!z) return null;
    const fam = M34_FAMILIES[famKey];
    if (!fam) return null;
    const existing = m34FindInZoneItem(z, famKey);
    if (existing) { selected = { kind: 'inst', id: existing.uid }; updateInspector(); return existing; }
    const def = ITEM_BY_ID[fam.ids[0]];
    if (!def) return null;
    if (G.cash < def.price) { showToast('코인이 부족해요 (' + def.name + ' ' + def.price.toLocaleString() + '원)'); return null; }
    let spot = null;
    for (let y = z.y1; y <= z.y2 && !spot; y++) {
      for (let x = z.x1; x <= z.x2 && !spot; x++) {
        for (let r = 0; r < 4 && !spot; r++) {
          const cells = footprintWorld(def, r, x, y);
          let ok = true;
          for (let i = 0; i < cells.length; i++) {
            const c = cells[i];
            if (c[0] < z.x1 || c[0] > z.x2 || c[1] < z.y1 || c[1] > z.y2) { ok = false; break; }
            const t = G.tiles[c[1]][c[0]];
            if (t.wall || t.door || t.floor === 'road' || INST_AT.has(key2(c[0], c[1]))) { ok = false; break; }
          }
          if (ok) spot = { x: x, y: y, rot: r };
        }
      }
    }
    if (!spot) { showToast('객실에 자리가 없어요 — 가구를 하나 정리해 주세요'); return null; }
    const cost = def.price;
    G.cash -= cost; G.daily.capex += cost;
    const txId = 'tx_' + (++G.seq);
    G.paidTxIds.push(txId);
    const inst = { uid: 'i_' + (++G.seq), itemId: def.id, x: spot.x, y: spot.y, rot: spot.rot, state: 'pending_build', paidPrice: cost, paidTxId: txId, paidCost: cost, source: 'paid', reserved: [], progress: 0, broken: false };
    G.instances.push(inst);
    reindexInstances();
    enqueueJob('build', inst.uid, z.id, { paidTxId: txId });
    bumpTopology();
    saveState(true);
    selected = { kind: 'inst', id: inst.uid };
    try { AudioFX.play('place'); } catch (e0) {}
    addFloat((spot.x + 0.5) * TILE, spot.y * TILE, '📐 ' + fam.label + ' 주문!', '#3d7fd0');
    showToast('🛋️ ' + fam.label + ' 슬롯에 ' + def.name + ' 주문! (' + cost.toLocaleString() + '원)');
    try { updateInspector(); updateHud(); } catch (e1) {}
    return inst;
  }
  function m34ZoneInspectorHtml(z) {
    if (!z || z.type !== 'room') return '';
    let html = '<div class="ip-sec"><h4>🛋️ 방 가구 슬롯 — 빈 슬롯을 탭하면 1★ 기본 가구 설치</h4><div class="m34-slots">';
    for (let i = 0; i < M34_FAMILY_KEYS.length; i++) {
      const k = M34_FAMILY_KEYS[i], fam = M34_FAMILIES[k];
      const it = m34FindInZoneItem(z, k);
      if (it) {
        const d = ITEM_BY_ID[it.itemId];
        html += '<button class="m34-slot-chip filled" type="button" data-m34slot="' + k + '" data-zone="' + esc(z.id) + '">' + fam.emoji + ' ' + esc(d.name) + '<small>★' + d.tier + '</small></button>';
      } else {
        html += '<button class="m34-slot-chip" type="button" data-m34slot="' + k + '" data-zone="' + esc(z.id) + '">＋ ' + fam.label + '</button>';
      }
    }
    html += '</div><div class="m34-slot-hint">설치된 가구를 탭하면 <b>⬆️ 업그레이드</b>(다음 별등급, 차액만 결제)할 수 있어요.</div></div>';
    return html;
  }
  function m34InstInspectorHtml(inst, d) {
    const info = m34UpgradeInfo(inst);
    if (!info) return '';
    return '<div class="m34-up-hint">⬆️ 다음 별등급: <b>' + info.next.name + ' (' + info.next.tier + '★)</b> · 차액 ' + info.priceDiff.toLocaleString() + '원</div>';
  }
  function m34GuestInspectorHtml(g) {
    const th = (g.thoughts || []).slice(-5);
    let html = '<div class="ip-sec"><h4>💭 최근 AI 생각</h4>';
    if (!th.length) html += '<div class="m34-th-empty">아직 생각을 남기지 않았어요</div>';
    else for (let i = th.length - 1; i >= 0; i--) html += '<div class="m34-th-row">💭 ' + esc(th[i].text) + ' <small>' + esc(th[i].time || '') + '</small></div>';
    html += '<div class="m34-th-hint">방 안 가구(침대·소파·책상·TV·화분·미니바)에 따라 생각이 달라져요.</div></div>';
    return html;
  }

  /* ---------------- 7. 직원: 역할 라벨 · 애칭 · 5대 스탯 · 상 · 팁 성장 · 전직 · 사장 · 해고 ---------------- */
  const M34_STAT_KEYS = ['cook', 'kind', 'clean', 'repair', 'manage'];
  const M34_STAT_LABEL = { cook: '요리', kind: '친절', clean: '청소', repair: '수리', manage: '경영' };
  const M34_STAT_EMOJI = { cook: '🍳', kind: '😊', clean: '🧹', repair: '🔧', manage: '📊' };
  /* M5.8 — 요리사(chef) 분리 · server = 서빙 전담 콩이 */
  const M34_ROLE_LABEL = { reception: '프런트', cleaner: '청소', builder: '인부', repair: '수리공', server: '콩이', chef: '요리사' };
  const M34_ROLE_PRIMARY = { reception: 'kind', cleaner: 'clean', builder: 'repair', repair: 'repair', server: 'kind', chef: 'cook' };
  const M34_ROLE_STAT_BASE = {
    reception: { cook: 18, kind: 56, clean: 22, repair: 14, manage: 34 },
    cleaner:   { cook: 10, kind: 26, clean: 60, repair: 16, manage: 12 },
    builder:   { cook: 8,  kind: 20, clean: 26, repair: 48, manage: 16 },
    repair:    { cook: 8,  kind: 16, clean: 16, repair: 62, manage: 18 },
    server:    { cook: 40, kind: 52, clean: 22, repair: 10, manage: 20 },
    chef:      { cook: 58, kind: 30, clean: 24, repair: 8,  manage: 18 }
  };
  function m34EnsureStaff(s) {
    if (!s) return s;
    if (!s.stats) {
      const base = M34_ROLE_STAT_BASE[s.role] || M34_ROLE_STAT_BASE.reception;
      const k = (s.skill || 2);
      s.stats = {};
      const seed = hashStr(String(s.id || 'x'));
      for (let i = 0; i < M34_STAT_KEYS.length; i++) {
        const key = M34_STAT_KEYS[i];
        const jit = (parseInt(seed.charAt(i % seed.length) || '0', 16) % 7) - 3;
        s.stats[key] = clamp(Math.round(base[key] + (k - 2) * 4 + jit), 1, 100);
      }
      if (s.xp === undefined) s.xp = 0;
      if (s.gifts === undefined) s.gifts = 0;
      if (s.tips === undefined) s.tips = 0;
      if (s.nick === undefined) s.nick = '';
      if (s.moraleUntil === undefined) s.moraleUntil = 0;
    }
    // M4.5 — 불러온 직원의 레벨업 스탯 누락분 1회 소급 보정 (appliedLv 로 중복 방지)
    try { m34SyncLevelStats(s); } catch (eLv) {}
    return s;
  }
  function m34StaffLabel(s) {
    if (!s) return '';
    m34EnsureStaff(s);
    const rl = M34_ROLE_LABEL[s.role] || (ROLE_INFO[s.role] ? ROLE_INFO[s.role].name : s.role);
    return (G && G.ownerStaffId === s.id ? '👑 ' : '') + rl + (s.nick ? ' · ' + s.nick : '');
  }
  function m34StaffTraitLabel(s) {
    return (M34_ROLE_LABEL[s.role] || '직원') + (s.nick ? ' · ' + s.nick : '');
  }
  // M4.5 — 레벨 상한 9 → 99 (동명님: "레벨9에서 왜 경험치만먹고 랩업안되며 능력치는 왜안올라") · 40xp 당 1레벨 유지
  const M34_MAX_LEVEL = 99;
  const M34_XP_PER_LEVEL = 40;
  function m34Level(s) { return clamp(1 + Math.floor((s.xp || 0) / M34_XP_PER_LEVEL), 1, M34_MAX_LEVEL); }
  // 레벨 n 오를 때마다 주력 스탯 +2 · 나머지 스탯 +1 (1~100 상한)
  function m34ApplyLevelStats(s, fromLv, toLv) {
    if (!s || !s.stats) return 0;
    const a = Math.max(1, fromLv | 0), b = Math.min(M34_MAX_LEVEL, toLv | 0);
    if (b <= a) return 0;
    const n = b - a;
    const primary = M34_ROLE_PRIMARY[s.role] || 'kind';
    for (let i = 0; i < M34_STAT_KEYS.length; i++) {
      const key = M34_STAT_KEYS[i];
      const inc = (key === primary ? 2 : 1) * n;
      s.stats[key] = clamp(Math.round((s.stats[key] || 0) + inc), 1, 100);
    }
    return n;
  }
  function m34SyncLevelStats(s) {
    if (!s || !s.stats) return 0;
    const cur = m34Level(s);
    const applied = (typeof s.appliedLv === 'number' && s.appliedLv >= 1) ? s.appliedLv : 1;
    let gained = 0;
    if (cur > applied) gained = m34ApplyLevelStats(s, applied, cur);
    if (s.appliedLv !== cur) s.appliedLv = cur;
    return gained;
  }
  /* M4.7 — 뮤즈 #355: 직원 레벨업 짧은 소감 한 줄 (직종별 3종 · id·레벨로 결정적 선택 → 같은 직원은 늘 같은 말) */
  const M47_LV_REMARK = {
    reception: ['오늘은 손님 이름을 더 많이 외웠어요!', '웃으며 맞이할 준비 됐어요!', '체크인이 점점 술술 풀려요!'],
    cleaner:   ['먼지가 보이면 못 참겠어요!', '방이 반짝반짝해요!', '쓸고 닦는 솜씨가 늘었어요!'],
    builder:   ['손이 빨라졌어요! 벽도 금방 세워요', '망치질이 가벼워졌어요!', '공사 소리가 경쾌해졌죠?'],
    repair:    ['고장 신고는 저에게 맡겨 주세요!', '공구가 손에 착착 붙어요!', '이제 눈 감고도 고쳐요!'],
    server:    ['오늘 요리는 자신 있어요!', '접시가 더 빠르게 나갑니다!', '손님 접시가 반짝반짝해요!']
  };
  function m47StaffRemark(s, lv) {
    try {
      const arr = M47_LV_REMARK[s.role] || M47_LV_REMARK.server;
      const key = String(s.id || '') + ':' + lv;
      let h = 7;
      for (let i = 0; i < key.length; i++) h = (Math.imul(h, 31) + key.charCodeAt(i)) & 0x7fffffff;
      return arr[h % arr.length];
    } catch (e) { return ''; }
  }
  function m34AddXp(s, xp) {
    if (!s) return;
    m34EnsureStaff(s);
    const before = m34Level(s);
    s.xp = (s.xp || 0) + xp;
    m34SyncLevelStats(s);
    const after = m34Level(s);
    if (after > before) {
      const tag = (after >= M34_MAX_LEVEL) ? ('Lv.' + after + ' MAX') : ('Lv.' + after);
      let remark = '';
      try { remark = m47StaffRemark(s, after); } catch (eR) {}
      /* M6.5 [동명님 #13993] 직원 레벨업 토스트 결론형 — 레벨 숫자·개발 용어 제거, 결과만 */
      const m65UpMsg = ({ reception: '체크인이 더 빨라졌어요!', cleaner: '청소가 빨라졌어요!', builder: '공사가 빨라졌어요!', repair: '수리가 빨라졌어요!', server: '서빙이 빨라졌어요!', chef: '요리가 빨라졌어요!', bartender: '바 서빙이 빨라졌어요!', gymkeeper: '헬스장 관리가 더 꼼꼼해졌어요!', dj: '분위기가 더 신나졌어요!', loungemgr: '라운지 응대가 더 다정해졌어요!' })[s.role] || '일 처리가 더 빨라졌어요!';
      showToast('⬆️ ' + m34StaffLabel(s) + ' — ' + m65UpMsg);
      try { AudioFX.play('fanfare'); } catch (e0) {}
    }
  }
  // core 훅 (헤드리스에서는 window.__HA_M34_H__ 없음 → 영향 0)
  function m34StaffSpeed(s, j) {
    if (!G || !s || !j) return 1;
    m34EnsureStaff(s);
    const key = (j.kind === 'serve') ? 'cook' : (j.kind === 'clean') ? 'clean' : (j.kind === 'build' || j.kind === 'repair') ? 'repair' : 'kind';
    let f = 1 + (s.stats[key] - 35) / 160;
    f += (m34Level(s) - 1) * 0.05;
    if ((s.moraleUntil || 0) > G.gameTime) f += 0.25;
    if (G.ownerStaffId) f += (G.ownerStaffId === s.id ? 0.20 : 0.12);
    return Math.max(0.6, Math.min(2.2, f));
  }
  function m34StaffWorkReward(worker, j) {
    if (!worker || !j) return;
    m34EnsureStaff(worker);
    let xp = 6, tip = 0;
    if (j.kind === 'serve') { xp = 14; tip = 3; }
    else if (j.kind === 'clean') { xp = 9; tip = 1; }
    else if (j.kind === 'repair') { xp = 9; tip = 1; }
    if (tip > 0) {
      /* M5.9 — 성공 팁만 계절 배수(봄1.00/여름1.05/가을1.00/겨울1.05) */
      try { if (window.__HA_M59__ && window.__HA_M59__.tipMult) tip = Math.round(tip * window.__HA_M59__.tipMult() * 100) / 100; } catch (eM59t) {}
      worker.tips = (worker.tips || 0) + tip;
      G.cash += tip; G.daily.rev.other = (G.daily.rev.other || 0) + tip;
      addFloat((worker.x + 0.5) * TILE, worker.y * TILE, '팁 +' + tip + '원', '#2f9e7f');
    }
    m34AddXp(worker, xp);
  }
  function m34OnCheckinDone(g) {
    if (!g || g.state !== 'toRoom') return;
    let s = null;
    for (let i = 0; i < G.staff.length; i++) if (G.staff[i].role === 'reception') { s = G.staff[i]; break; }
    if (!s) return;
    m34EnsureStaff(s);
    let m59ctip = 1;
    try { if (window.__HA_M59__ && window.__HA_M59__.tipMult) m59ctip = Math.round(1 * window.__HA_M59__.tipMult() * 100) / 100; } catch (eM59tc) {}
    s.tips = (s.tips || 0) + m59ctip;
    G.cash += m59ctip; G.daily.rev.other = (G.daily.rev.other || 0) + m59ctip;
    addFloat((s.x + 0.5) * TILE, s.y * TILE, '팁 +' + m59ctip + '원', '#2f9e7f');
    m34AddXp(s, 6);
  }
  function m34GiveReward(s) {
    if (!s) return false;
    if (G.cash < 50) { showToast('코인이 부족해요 (상 주기 50원)'); return false; }
    G.cash -= 50;
    m34EnsureStaff(s);
    s.gifts = (s.gifts || 0) + 1;
    s.moraleUntil = G.gameTime + 20;
    addFloat((s.x + 0.5) * TILE, s.y * TILE, '🎁 상 +50원!', '#d9931c');
    m34AddXp(s, 12);
    try { AudioFX.play('fanfare'); } catch (e0) {}
    showToast('🎁 ' + m34StaffLabel(s) + '에게 상을 줬어요! 20초 동안 신나게 일해요');
    saveState(true);
    return true;
  }
  function m34SetOwner(id) {
    if (!G) return;
    if (G.ownerStaffId === id) { G.ownerStaffId = null; showToast('👑 사장(총지배인) 임명을 해제했어요'); }
    else {
      const s = staffById(id);
      if (!s) return;
      G.ownerStaffId = id;
      try { AudioFX.play('fanfare'); } catch (e0) {}
      showToast('👑 ' + m34StaffLabel(s) + '을(를) 사장(총지배인)으로 임명! 지점 작업 효율 +12% · 본인 +20%');
    }
    saveState(true);
    updateHud();
  }
  function m34ChangeRole(s, role) {
    if (!s || !ROLE_INFO[role] || s.role === role) return false;
    m34EnsureStaff(s);
    if (s.jobId) {
      const j = jobById(s.jobId);
      if (j) { j.assignedStaffId = null; if (j.state === 'assigned' || j.state === 'working') { j.state = 'queued'; j.progress = 0; } }
      s.jobId = null; s.state = 'idle'; s.path = [];
    }
    s.role = role;
    s.wagePerDay = Math.round(ROLE_INFO[role].wage * (0.8 + 0.08 * (s.skill || 2)));
    const pk = M34_ROLE_PRIMARY[role];
    if (pk) s.stats[pk] = clamp((s.stats[pk] || 20) + 6, 1, 100);
    saveState(true);
    try { AudioFX.play('fanfare'); } catch (e0) {}
    showToast('🔄 ' + m34StaffLabel(s) + '(으)로 직무 전환 완료!');
    try { renderStrip(); updateHud(); } catch (e1) {}
    return true;
  }
  function m34FireConfirmed(s) {
    if (!s) return;
    if (G.ownerStaffId === s.id) G.ownerStaffId = null;
    const nm = m34StaffLabel(s);
    fireStaff(s.id);
    showToast('👋 ' + nm + '을(를) 해고했어요 (일당 절감)');
    try { updateHud(); } catch (e1) {}
  }
  function m34StaffInspectorHtml(s) {
    m34EnsureStaff(s);
    let html = '<div class="ip-sec"><div class="m34-statline">';
    for (let i = 0; i < M34_STAT_KEYS.length; i++) {
      const k = M34_STAT_KEYS[i];
      html += '<span>' + M34_STAT_EMOJI[k] + M34_STAT_LABEL[k] + ' <b>' + s.stats[k] + '</b></span>';
    }
    const lvI = m34Level(s);
    html += '</div><div class="m34-statline">Lv.<b>' + lvI + '</b> · ' + (lvI >= M34_MAX_LEVEL ? '경험치 MAX' : ('경험치 ' + (s.xp || 0))) + ' · 받은 팁 <b>' + (s.tips || 0) + '</b> · 상 ' + (s.gifts || 0) + '회' + (G.ownerStaffId === s.id ? ' · 👑 사장' : '') + '</div>';
    html += '<button class="sub-btn" id="m34OpenCardBtn" style="margin-top:6px" data-staffcard="' + esc(s.id) + '">🪪 직원 카드 열기 (애칭·상·전직·사장·해고)</button></div>';
    return html;
  }
  function m34OpenStaffCard(sOrId) {
    const s = (typeof sOrId === 'string') ? staffById(sOrId) : sOrId;
    if (!s) return;
    m34EnsureStaff(s);
    const role = ROLE_INFO[s.role];
    const rl = M34_ROLE_LABEL[s.role] || role.name;
    const lv = m34Level(s);
    const xpIn = (s.xp || 0) % M34_XP_PER_LEVEL;
    const isMax = lv >= M34_MAX_LEVEL;
    const isOwner = G.ownerStaffId === s.id;
    let html = '<div class="m34-card">';
    html += '<div class="m34-card-head"><div class="m34-card-role">' + role.emoji + ' ' + rl + (isOwner ? ' <span class="m34-owner-badge">👑 사장</span>' : '') + '</div>';
    html += '<div class="m34-card-sub">Lv.' + lv + (isMax ? ' · 경험치 MAX' : (' · 경험치 ' + xpIn + '/40')) + ' · 일당 ' + s.wagePerDay + '원 · ' + esc(s.profile && s.profile.trait || '') + '</div></div>';
    html += '<div class="m34-nick-row"><input id="m34NickInput" class="m34-nick-input" type="text" maxlength="12" placeholder="애칭/이름 (비우면 역할명만)" value="' + esc(s.nick || '') + '" /><button class="hire-btn" id="m34NickSave" type="button">애칭 저장</button></div>';
    html += '<div class="m34-stats">';
    for (let i = 0; i < M34_STAT_KEYS.length; i++) {
      const k = M34_STAT_KEYS[i], v = s.stats[k];
      html += '<div class="m34-stat-row"><span class="m34-stat-l">' + M34_STAT_EMOJI[k] + ' ' + M34_STAT_LABEL[k] + '</span><span class="m34-stat-track"><span class="m34-stat-fill" style="width:' + v + '%"></span></span><b class="m34-stat-v">' + v + '</b></div>';
    }
    html += '</div>';
    html += '<div class="m34-card-meta">🎁 상 ' + (s.gifts || 0) + '회 · 💰 손님 팁 ' + (s.tips || 0) + ' · ' + ((s.moraleUntil || 0) > G.gameTime ? '🔥 신남!' : '😊 평온') + '</div>';
    html += '<div class="m34-card-actions">';
    html += '<button class="m34-act-btn" id="m34RewardBtn" type="button">🎁 상 주기<small>50원 · 사기·경험치↑</small></button>';
    html += '<button class="m34-act-btn' + (isOwner ? ' on' : '') + '" id="m34OwnerBtn" type="button">' + (isOwner ? '👑 사장 해임' : '👑 사장 임명') + '<small>지점 작업 효율↑</small></button>';
    html += '</div>';
    html += '<div class="m34-sub-title">🔄 직무 전환</div><div class="m34-role-btns">';
    for (let i = 0; i < STAFF_ROLES.length; i++) {
      const r = STAFF_ROLES[i];
      html += '<button class="m34-role-btn' + (s.role === r ? ' active' : '') + '" type="button" data-role="' + r + '">' + ROLE_INFO[r].emoji + ' ' + (M34_ROLE_LABEL[r] || ROLE_INFO[r].name) + '</button>';
    }
    html += '</div>';
    html += '<div class="m34-fire-row"><button class="sub-btn" id="m34FireBtn" type="button">✂️ 해고</button></div>';
    html += '</div>';
    openModal('🪪 ' + role.emoji + ' ' + rl + (s.nick ? ' · ' + s.nick : ''), html, function (body) {
      const q = function (sel) { return body.querySelector(sel); };
      const nickIn = q('#m34NickInput');
      const saveBtn = q('#m34NickSave');
      if (saveBtn) saveBtn.addEventListener('click', function () {
        const v = String(nickIn ? nickIn.value : '').trim().slice(0, 12);
        s.nick = v;
        saveState(true);
        showToast(v ? ('🏷️ 애칭을 「' + v + '」(으)로 저장했어요') : '🏷️ 애칭을 지웠어요 — 역할명만 표시돼요');
        m34OpenStaffCard(s);
      });
      const rw = q('#m34RewardBtn');
      if (rw) rw.addEventListener('click', function () { m34GiveReward(s); m34OpenStaffCard(s); });
      const ow = q('#m34OwnerBtn');
      if (ow) ow.addEventListener('click', function () { m34SetOwner(s.id); m34OpenStaffCard(s); });
      const fb = q('#m34FireBtn');
      if (fb) fb.addEventListener('click', function () {
        if (fb.dataset.confirm === '1') { closeModal(); m34FireConfirmed(s); return; }
        fb.dataset.confirm = '1'; fb.textContent = '정말 해고할까요? 한 번 더 탭';
      });
      const rb = body.querySelectorAll('[data-role]');
      for (let i = 0; i < rb.length; i++) {
        rb[i].addEventListener('click', function () {
          const r = rb[i].dataset.role;
          if (m34ChangeRole(s, r)) m34OpenStaffCard(s);
        });
      }
    });
  }

  /* ---------------- 8. 객실 AI 생각 · 걷기 · 청소/수리 중 대기 ---------------- */
  const M34_THOUGHTS = {
    bed1: ['삐걱… 나 지금 자는 거 맞아?', '등이 먼저 체크아웃하겠네.', '이불아, 우리 오늘 좀 버텨보자.'],
    bedHigh: ['아… 몸이 녹는다, 녹아.', '알람아, 오늘은 나 찾지 마.', '이 침대 집에 가져가고 싶다.'],
    desk: ['좋아, 오늘 일은 여기서 끝낸다.', '커피만 있으면 완벽한데.', '앉자마자 집중력 +10.'],
    sofa: ['여기 앉으면 못 일어나는 거 알지?', '잠깐만… 진짜 잠깐만 쉴게.', '이 폭신함, 반칙 아니야?'],
    tvNone: ['벽이랑 눈싸움 중…', '심심한데, TV는 어디 숨었지?', '휴대폰 배터리가 버텨줄 텐데.'],
    tvYes: ['채널 돌리다 하루 다 가겠네.', '침대에서 보는 TV가 제일 맛있지.', '리모컨아, 오늘 잘 부탁해.'],
    plant: ['초록이 있으니까 방이 살아나네.', '너도 목마르니? 나도 그래.', '왠지 공기가 맑아진 기분.'],
    minibar: ['열어보면 지갑이 위험해…', '하나만, 딱 하나만 먹자.', '이 유혹은 호텔이 설계한 거야.'],
    window: ['와, 여기 서 있으면 멍 때리기 딱이다.', '오늘 하늘 열일하네.', '사진 한 장 찍어야겠다.']
  };
  function m34RefreshRoomStatus() {
    if (!G || !G.zones) return;
    const jobKind = {};
    for (let i = 0; i < G.jobs.length; i++) jobKind[G.jobs[i].targetUid] = G.jobs[i].kind;
    for (let zi = 0; zi < G.zones.length; zi++) {
      const z = G.zones[zi];
      if (z.type !== 'room') continue;
      let clean = false, repair = false, anyBed = false, usableBed = false;
      for (let i = 0; i < G.instances.length; i++) {
        const inst = G.instances[i];
        if (inst.x < z.x1 || inst.x > z.x2 || inst.y < z.y1 || inst.y > z.y2) continue;
        const d = ITEM_BY_ID[inst.itemId];
        if (!d || d.zoneTags.indexOf('bed') === -1) continue;
        anyBed = true;
        if (inst.state === 'broken') repair = true;
        else if (inst.state === 'dirty') clean = true;
        else if (inst.state === 'ready' || inst.state === 'in_use') usableBed = true;
      }
      for (let i = 0; i < G.instances.length; i++) {
        const inst = G.instances[i];
        if (inst.x < z.x1 || inst.x > z.x2 || inst.y < z.y1 || inst.y > z.y2) continue;
        if (jobKind[inst.uid] === 'clean') clean = true;
        if (jobKind[inst.uid] === 'repair') repair = true;
      }
      if (!anyBed) z.m34Status = '';
      else if (repair) z.m34Status = 'REPAIRING';
      else if (clean || (z.clean < 70 && !usableBed)) z.m34Status = 'CLEANING';
      else z.m34Status = 'READY';
    }
  }
  function m34FindWaitingRoom() {
    if (!G || !G.zones) return null;
    for (let i = 0; i < G.zones.length; i++) {
      const z = G.zones[i];
      if (z.type !== 'room' || z.status !== 'valid') continue;
      if (z.m34Status === 'CLEANING' || z.m34Status === 'REPAIRING') return z;
    }
    return null;
  }
  function m34HasWaitingRoom() {
    try { m34RefreshRoomStatus(); return !!m34FindWaitingRoom(); } catch (e) { return false; }
  }
  function m34WaitForCleaning(g) {
    m34RefreshRoomStatus();
    const z = m34FindWaitingRoom();
    if (!z) return false;
    g.state = 'waitClean';
    g.timer = 1.5;
    g.m34WaitZone = z.id;
    g.bubble = '방 청소 중이네, 잠깐 기다릴까?';
    g.bubbleT = 3.4;
    return true;
  }
  function m34SlowCleanReview(g) {
    const z = g.m34WaitZone ? zoneById(g.m34WaitZone) : null;
    try {
      G.reviews.push({
        id: 'r_' + (++G.seq), day: G.day, guest: g.kind.code + ' ' + g.kind.name, archetype: g.kind.label,
        stars: 2, satisfaction: 30, factors: { clean: 60, wait: 10, grade: 40, kind: 50, price: 80 },
        text: '방 청소를 너무 오래 기다렸어요. 다음엔 빠르게 준비해 주세요.',
        zoneId: z ? z.id : null, zoneName: z ? z.name : '객실', paid: g.paid, reason: 'SLOW_CLEAN'
      });
      if (G.reviews.length > 60) G.reviews.shift();
      G.stats.reviewsTotal++;
      for (const k of ['clean', 'wait', 'grade', 'kind', 'price']) {
        const val = { clean: 60, wait: 10, grade: 40, kind: 50, price: 80 }[k];
        G.rep[k] = G.rep[k] * 0.85 + val * 0.15;
      }
    } catch (e0) {}
  }
  function m34PickThought(z) {
    let bedTier = 0, hasTV = false, hasSofa = false, hasDesk = false, hasPlant = false, hasMini = false;
    for (let i = 0; i < G.instances.length; i++) {
      const inst = G.instances[i];
      if (inst.x < z.x1 || inst.x > z.x2 || inst.y < z.y1 || inst.y > z.y2) continue;
      const d = ITEM_BY_ID[inst.itemId];
      if (!d) continue;
      if (d.zoneTags.indexOf('bed') !== -1) { if (!bedTier || d.tier < bedTier) bedTier = d.tier; }
      if (d.zoneTags.indexOf('tv') !== -1) hasTV = true;
      if (d.zoneTags.indexOf('fridge') !== -1) hasMini = true;
      if (['LOB03', 'room_020', 'BAR07', 'SPA07'].indexOf(d.id) !== -1) hasSofa = true;
      if (['room_002', 'room_008', 'room_014', 'room_023', 'room_030', 'room_009'].indexOf(d.id) !== -1) hasDesk = true;
      if (['LOB06', 'room_024', 'room_028', 'SPA06'].indexOf(d.id) !== -1) hasPlant = true;
    }
    const pools = [];
    if (bedTier === 1) pools.push({ w: 3, list: M34_THOUGHTS.bed1 });
    else if (bedTier >= 2) pools.push({ w: 3, list: M34_THOUGHTS.bedHigh });
    pools.push({ w: 2.5, list: hasTV ? M34_THOUGHTS.tvYes : M34_THOUGHTS.tvNone });
    if (hasDesk) pools.push({ w: 2, list: M34_THOUGHTS.desk });
    if (hasSofa) pools.push({ w: 2, list: M34_THOUGHTS.sofa });
    if (hasPlant) pools.push({ w: 1.6, list: M34_THOUGHTS.plant });
    if (hasMini) pools.push({ w: 1.6, list: M34_THOUGHTS.minibar });
    let tot = 0;
    for (let i = 0; i < pools.length; i++) tot += pools[i].w;
    let r = rng() * tot, pickP = pools[0];
    for (let i = 0; i < pools.length; i++) { r -= pools[i].w; if (r <= 0) { pickP = pools[i]; break; } }
    const list = pickP.list;
    return list[Math.floor(rng() * list.length) % list.length];
  }
  function m34GuestTick(g, dt) {
    if (!g) return;
    if (g.m34ThoughtT > 0) g.m34ThoughtT -= dt;
    if (g.thinkCd > 0) g.thinkCd -= dt;
    if (g.state === 'waitClean') {
      g.waitSec += dt; g.timer -= dt;
      if (g.timer <= 0) {
        g.timer = 1.5;
        guestCheckin(g);
        if (g.state === 'toRoom') { g.bubble = '🧹 청소 끝! 들어갈게요'; g.bubbleT = 2.4; }
      }
      if (g.state === 'waitClean' && g.waitSec > g.patience * 1.8) {
        m34SlowCleanReview(g);
        g.satisfaction = 30; g.bubble = '⏰ 청소가 너무 오래 걸려요'; g.bubbleT = 2.6;
        startExit(g);
      }
      return 'skip';
    }
    if (g.state !== 'inRoom') return;
    const z = g.zoneId ? zoneById(g.zoneId) : null;
    if (!z) return;
    if (g.path && g.path.length) { moveEntity(g, dt, 1.5); return; }
    g.m34WanderT = (g.m34WanderT === undefined ? 1.5 + rng() * 2.5 : g.m34WanderT) - dt;
    if (g.m34WanderT > 0) return;
    g.m34WanderT = 3.0 + rng() * 3.4;
    // wander to a furniture inside the room
    const insts = [];
    for (let i = 0; i < G.instances.length; i++) {
      const it = G.instances[i];
      if (it.x < z.x1 || it.x > z.x2 || it.y < z.y1 || it.y > z.y2) continue;
      if (instUsable(it)) insts.push(it);
    }
    if (insts.length) {
      const pickOne = insts[Math.floor(rng() * insts.length) % insts.length];
      const actor = { isGuest: true, zoneId: z.id };
      const st = walkableNear(Math.round(g.x), Math.round(g.y), actor);
      if (st) {
        const acc = instAccess(pickOne).filter(function (c) { return c[0] >= z.x1 && c[0] <= z.x2 && c[1] >= z.y1 && c[1] <= z.y2 && canWalk(c[0], c[1], actor); });
        for (let i = 0; i < acc.length; i++) {
          const p = bfsPath(st.x, st.y, acc[i][0], acc[i][1], actor);
          if (p && p.length && p.length <= 8) { g.path = p; break; }
        }
      }
    }
    // thought bubble: cooldown >= 12s, at most 3 shown at once
    if ((g.thinkCd || 0) <= 0) {
      let showing = 0;
      for (let i = 0; i < G.guests.length; i++) if ((G.guests[i].m34ThoughtT || 0) > 0) showing++;
      if (showing < 3) {
        const th = m34PickThought(z);
        if (th) {
          g.m34Thought = th; g.m34ThoughtT = 4.6;
          g.thinkCd = 12 + rng() * 6;
          if (!g.thoughts) g.thoughts = [];
          g.thoughts.push({ day: G.day, time: (typeof timeStr === 'function' ? timeStr() : ''), text: th });
          if (g.thoughts.length > 5) g.thoughts.shift();
        }
      } else {
        g.thinkCd = 2.5;
      }
    }
  }
  function m34GuestAtCheckin() {
    if (!G) return false;
    for (let i = 0; i < G.guests.length; i++) if (G.guests[i].state === 'checkin') return true;
    return false;
  }

  /* ---------------- 9. 컨텍스트 액션 바 (선택한 대상에 맞는 원터치 버튼) ---------------- */
  let m34CtxSig = '';
  function m34UpdateCtxBar() {
    const bar = document.getElementById('m34CtxBar');
    if (!bar) return;
    if (m34IntroOpen) { if (!bar.hidden) { bar.hidden = true; m34CtxSig = ''; } return; }
    let html = '', sig = '';
    try {
      if (selected && selected.kind === 'zone') {
        const z = zoneById(selected.id);
        if (z) {
          const q = m34AutoWallQuote(z);
          sig = 'z:' + z.id + '|' + q.changes + '|' + q.cost + '|' + Math.round(G.cash);
          html = '<button class="m34-ctx-btn" type="button" data-act="autozone" data-zone="' + esc(z.id) + '">' + (q.changes ? ('🧱 벽+문 자동 완성 <small>' + q.cost.toLocaleString() + '원</small>') : '✅ 벽·문 완성됨') + '</button>';
          if (z.type === 'room') html += '<button class="m34-ctx-btn alt" type="button" data-act="slotpanel">🛋️ 방 가구 슬롯</button>';
        }
      } else if (selected && selected.kind === 'inst') {
        const inst = instByUid(selected.id);
        if (inst) {
          const info = m34UpgradeInfo(inst);
          sig = 'i:' + inst.uid + '|' + inst.itemId + '|' + (info ? info.next.id + ':' + info.priceDiff : '-') + '|' + Math.round(G.cash);
          if (info) html = '<button class="m34-ctx-btn" type="button" data-act="upgrade" data-inst="' + esc(inst.uid) + '">⬆️ 업그레이드 → ' + info.next.tier + '★ ' + esc(info.next.name) + ' <small>차액 ' + info.priceDiff.toLocaleString() + '원</small></button>';
        }
      } else if (selected && selected.kind === 'staff') {
        const s = staffById(selected.id);
        if (s) {
          sig = 's:' + s.id + '|' + s.role + '|' + (s.nick || '');
          html = '<button class="m34-ctx-btn" type="button" data-act="staffcard" data-staff="' + esc(s.id) + '">🪪 ' + esc(m34StaffLabel(s)) + ' 카드 열기</button>';
        }
      }
    } catch (e0) {}
    if (sig === m34CtxSig) { if (bar.hidden !== !html) bar.hidden = !html; return; }
    m34CtxSig = sig;
    bar.innerHTML = html;
    bar.hidden = !html;
  }
  (function m34BindCtxBar() {
    const bar = document.getElementById('m34CtxBar');
    if (!bar || !bar.addEventListener) return;
    bar.addEventListener('click', function (e) {
      const t = e && e.target;
      if (!t || !t.closest) return;
      const btn = t.closest('[data-act]');
      if (!btn) return;
      const act = btn.dataset.act;
      if (act === 'autozone') { m34AutoWallZone(zoneById(btn.dataset.zone)); updateInspector(); }
      else if (act === 'upgrade') { const inst = instByUid(btn.dataset.inst); if (m34UpgradeInst(inst)) updateInspector(); }
      else if (act === 'staffcard') { m34OpenStaffCard(btn.dataset.staff); }
      else if (act === 'slotpanel') { inspectorOpen = true; inspectPanel.classList.add('show'); updateInspector(); }
      try { AudioFX.play('tap'); } catch (e2) {}
    });
  })();
  (function m34BindInspectBody() {
    if (!inspectBody || !inspectBody.addEventListener) return;
    inspectBody.addEventListener('click', function (e) {
      const t = e && e.target;
      if (!t || !t.closest) return;
      const chip = t.closest('[data-m34slot]');
      if (chip) {
        const z = zoneById(chip.dataset.zone);
        if (z) { m34InstallSlot(z, chip.dataset.m34slot); updateInspector(); }
        return;
      }
      const cardBtn = t.closest('[data-staffcard]');
      if (cardBtn) { m34OpenStaffCard(cardBtn.dataset.staffcard); }
    });
  })();

  /* ---------------- 10. HUD 갱신 훅 + 부트 ---------------- */
  function m34OnHud() {
    try { m34RefreshRoomStatus(); } catch (e0) {}
    try { m34UpdateCtxBar(); } catch (e1) {}
    const tb = document.getElementById('roomTplBtn');
    if (tb && tb.classList) tb.classList.toggle('active', typeof tool !== 'undefined' && tool === 'roomtpl');
  }
  (function () {
    const prevHud = updateHud;
    updateHud = function () { prevHud(); try { m34OnHud(); } catch (e) {} };
  })();

  function m34BootAfter() {
    try {
      m34V4 = m34V4Load();
      m34ActiveSlot();
      let skip = false;
      try { skip = /[?&]skipintro=1/.test(location.search || ''); } catch (e0) {}
      if (skip) { m34IntroOpen = false; const el = document.getElementById('m34Intro'); if (el) el.hidden = true; }
      else m34ShowIntro();
    } catch (e1) {}
  }

  // 핸드오프 훅 (core → M34, 헤드리스에서는 존재하지 않음)
  try {
    window.__HA_M34_H__ = {
      staffSpeed: m34StaffSpeed,
      staffWorkReward: m34StaffWorkReward,
      waitForCleaning: m34WaitForCleaning,
      guestTick: m34GuestTick,
      checkinDone: m34OnCheckinDone,
      hasWaitingRoom: m34HasWaitingRoom,
      zoneInspectorHtml: m34ZoneInspectorHtml,
      guestInspectorHtml: function (g) { return m34GuestInspectorHtml(g); },
      staffInspectorHtml: m34StaffInspectorHtml,
      instInspectorHtml: m34InstInspectorHtml,
      placeRoomTemplate: m34PlaceRoomTemplate,
      bootAfter: m34BootAfter
    };
  } catch (eH) {}

  try {
    window.__HA_M34__ = {
      monthly: M34_MONTHLY,
      families: M34_FAMILIES,
      monthKey: m34MonthKey,
      monthlyClaimed: m34MonthlyClaimed,
      monthlyOwned: m34MonthlyOwned,
      claimMonthly: m34ClaimMonthly,
      openMonthly: m34OpenMonthly,
      closeMonthly: m34CloseMonthly,
      showIntro: m34ShowIntro,
      /* M6.7.6 — 타이틀 호텔 슬롯 카드(잔액·일차)만 다시 그린다 (타이틀 열지 않음 · 감싼 m34RenderIntro 동적 호출) */
      refreshIntro: function () { try { return m34RenderIntro(); } catch (eRI) { return false; } },
      getTool: function () { return tool; },
      enterGame: m34EnterGame,
      isIntroOpen: function () { return m34IntroOpen; },
      slots: function () { return m34SlotsAlive().map(function (s) { return { id: s.id, name: s.name, buf: s.buf, summary: s.summary || null, active: m34V4 && m34V4.activeId === s.id, fresh: m34SlotIsFresh(s) }; }); },
      slotFresh: m34SlotIsFresh,
      quickEnter: m34QuickEnterSlot,
      startNew: m34StartNewFromTitle,
      activeSlot: function () { return m34ActiveSlot(); },
      switchSlot: m34SwitchSlot,
      createSlot: m34CreateSlot,
      renameSlot: m34RenameActiveSlot,
      deleteSlot: m34DeleteSlot,
      autoWallQuote: m34AutoWallQuote,
      autoWallZone: m34AutoWallZone,
      placeRoomTemplate: m34PlaceRoomTemplate,
      upgradeInfo: m34UpgradeInfo,
      upgradeInst: m34UpgradeInst,
      installSlot: m34InstallSlot,
      openStaffCard: m34OpenStaffCard,
      ensureStaff: m34EnsureStaff,
      staffLabel: m34StaffLabel,
      level: m34Level,
      maxLevel: M34_MAX_LEVEL,
      xpPerLevel: M34_XP_PER_LEVEL,
      syncLevelStats: m34SyncLevelStats,
      applyLevelStats: m34ApplyLevelStats,
      addXp: m34AddXp,
      giveReward: m34GiveReward,
      setOwner: m34SetOwner,
      changeRole: m34ChangeRole,
      refreshRoomStatus: m34RefreshRoomStatus,
      save: function () { return saveState(true); },
      lastSaveFail: function () { try { return JSON.parse(JSON.stringify(m34SaveDiag)); } catch (e) { return null; } },
      index: function () { return m34V4; }
    };
  } catch (e34) {}

  /* ==================================================================
   * M3.5 — 휴지통 7일 복구 · 입구 아치 대시보드 · 다음 1개 목표 카드
   *  (동명님 피드백 2026-12-26 11:21 + BENCHMARK_IDADOSI / BENCHMARK_TYCOON_SIMPLIFY)
   * ================================================================== */

  /* ---------------- 1) 휴지통 (삭제 후 7일간 보관 → 복구 가능) ---------------- */
  const M35_TRASH_DAYS = 7;
  const M35_DAY_MS = 24 * 60 * 60 * 1000;
  let m35TrashOpen = false;
  function m35StorageRemove(k) { try { if (typeof localStorage !== 'undefined' && localStorage.removeItem) localStorage.removeItem(k); } catch (e) {} }
  function m35DeletedSlots() {
    const out = [];
    if (!m34V4 || !m34V4.slots) return out;
    for (let i = 0; i < m34V4.slots.length; i++) { const sl = m34V4.slots[i]; if (sl && sl.deletedAt) out.push(sl); }
    out.sort(function (a, b) { return (b.deletedAt || 0) - (a.deletedAt || 0); });
    return out;
  }
  function m35DaysLeft(slot) {
    const left = M35_TRASH_DAYS * M35_DAY_MS - (Date.now() - (slot.deletedAt || 0));
    return Math.max(0, Math.ceil(left / M35_DAY_MS));
  }
  // 순수 index 정리(로드 시 사용 — m34V4 가 아직 없을 때도 동작)
  function m35PurgeTrashIdx(idx, persist) {
    if (!idx || !idx.slots) return 0;
    let removed = 0, changed = false;
    for (let i = idx.slots.length - 1; i >= 0; i--) {
      const sl = idx.slots[i];
      if (!sl || !sl.deletedAt) continue;
      if (Date.now() - sl.deletedAt < M35_TRASH_DAYS * M35_DAY_MS) continue;
      m35StorageRemove(m34SlotKey(sl.id, 'A')); m35StorageRemove(m34SlotKey(sl.id, 'B'));
      idx.slots.splice(i, 1); removed++; changed = true;
    }
    if (changed && persist !== false) { try { storageSet(V4_INDEX_KEY, JSON.stringify(idx)); } catch (e) {} }
    // 활성 슬롯이 사라졌으면 살아 있는 첫 슬롯으로
    const alive = idx.slots.filter(function (x) { return !x.deletedAt; });
    if (alive.length && !alive.some(function (x) { return x.id === idx.activeId; })) { idx.activeId = alive[0].id; try { storageSet(V4_INDEX_KEY, JSON.stringify(idx)); } catch (e2) {} }
    return removed;
  }
  function m35PurgeTrash() {
    if (!m34V4) m34V4 = m34V4Load();
    const n = m35PurgeTrashIdx(m34V4, false);
    if (n) { try { storageSet(V4_INDEX_KEY, JSON.stringify(m34V4)); } catch (e) {} }
    return n;
  }
  function m35ToggleTrash(force) {
    m35TrashOpen = (force === undefined) ? !m35TrashOpen : !!force;
    const list = document.getElementById('m35TrashList');
    const tg = document.getElementById('m35TrashToggle');
    if (tg) tg.dataset.open = m35TrashOpen ? '1' : '0';
    if (list) list.hidden = !m35TrashOpen || !m35DeletedSlots().length;
    try { if (AudioFX && AudioFX.play) AudioFX.play('tap'); } catch (e) {}
  }
  function m35RenderTrash() {
    const trash = m35DeletedSlots();
    const cnt = document.getElementById('m35TrashCount');
    const tg = document.getElementById('m35TrashToggle');
    const list = document.getElementById('m35TrashList');
    if (cnt) cnt.textContent = trash.length ? ('(' + trash.length + ')') : '';
    if (tg) {
      tg.disabled = !trash.length;
      if (tg.classList) tg.classList.toggle('empty', !trash.length);
      if (!trash.length) { m35TrashOpen = false; tg.dataset.open = '0'; }
    }
    if (!list) return;
    if (!trash.length) { list.hidden = true; list.innerHTML = ''; return; }
    let html = '';
    for (let i = 0; i < trash.length; i++) {
      const sl = trash[i];
      const left = m35DaysLeft(sl);
      const meta = sl.summary ? (sl.summary.day + '일차 · ' + (sl.summary.cash || 0).toLocaleString() + '원 · ') : '';
      html += '<div class="m35-trash-row" data-trash="' + esc(sl.id) + '">' +
        '<span class="m35-trash-main"><b>🏩 ' + esc(sl.name) + '</b><small>' + esc(meta) + left + '일 남음 · 복구 가능</small></span>' +
        '<button class="m35-trash-restore" type="button" data-restore="' + esc(sl.id) + '">♻️ 복구</button></div>';
    }
    list.innerHTML = html;
    list.hidden = !m35TrashOpen;
  }
  function m34RestoreSlot(id) {
    if (!m34V4) m34V4 = m34V4Load();
    const tr = m35DeletedSlots();
    let slot = null;
    for (let i = 0; i < tr.length; i++) if (tr[i].id === id) { slot = tr[i]; break; }
    if (!slot) return false;
    const alive = m34SlotsAlive();
    if (alive.length >= 10) { showToast('호텔은 최대 10개까지예요 — 하나를 정리한 뒤 복구해 주세요'); return false; }
    let nm = slot.name || '복구한 호텔';
    const nk = m34NameKey(nm);
    let dup = false;
    for (let i = 0; i < alive.length; i++) if (m34NameKey(alive[i].name) === nk) { dup = true; break; }
    if (dup) { nm = (nm + ' (복구)').slice(0, 24); slot.nameKey = m34NameKey(nm); }
    const bufOk = !!(m34ReadSlotBuf(slot.id, 'A') || m34ReadSlotBuf(slot.id, 'B'));
    slot.name = nm; slot.deletedAt = null; slot.updatedAt = Date.now();
    if (!bufOk) { slot.buf = null; slot.revision = 0; slot.summary = null; }
    m34V4Persist();
    m34RenderIntro();
    showToast('♻️ 「' + nm + '」 호텔을 복구했어요' + (bufOk ? '' : ' (빈 호텔로 시작)'));
    try { AudioFX.play('ding'); } catch (e) {}
    return true;
  }

  /* ---------------- 2) 입구 아치 대시보드 (이다도시 벤치마크) ---------------- */
  function m35OpenArchDashboard() {
    try {
      const rv = (G.daily && G.daily.rev) ? G.daily.rev : {};
      const revToday = (rv.room || 0) + (rv.restaurant || 0) + (rv.bar || 0) + (rv.spa || 0) + (rv.gym || 0) + (rv.other || 0);
      const arrivals = (G.daily && G.daily.arrivals) || 0;
      const inHotel = G.guests ? G.guests.length : 0;
      if (!m34V4) m34V4 = m34V4Load();
      const slot = m34ActiveSlot();
      const curName = slot ? slot.name : '';
      const stars = Math.max(1, Math.min(5, Math.round(repStars())));
      let html = '<div class="m35-arch-modal">';
      html += '<div class="m35-stat-row">';
      html += '<div class="m35-arch-stat"><small>🚶 오늘 입장 손님</small><b>' + arrivals + '명</b></div>';
      html += '<div class="m35-arch-stat"><small>💰 오늘 매출</small><b>' + Math.round(revToday).toLocaleString() + '원</b></div>';
      html += '</div>';
      html += '<div class="m35-arch-stat" style="margin-bottom:8px"><small>🏨 ' + (G.day || 1) + '일차 · 지금 호텔 안</small><b>' + inHotel + '명 · ' + '★'.repeat(stars) + '</b></div>';
      html += '<div class="section-title" style="margin:2px 0 3px">호텔 이름 변경</div>';
      html += '<div class="m35-arch-rename"><input id="m35ArchName" type="text" maxlength="24" value="' + esc(curName) + '" placeholder="호텔 이름 (1~24자)" autocomplete="off" />';
      html += '<button class="m34-mini-btn" id="m35ArchRename" type="button">이름 저장</button></div>';
      html += '<p style="margin:6px 0 0;font-size:10.5px;color:#7a6a5a">입구 아치를 탭하면 언제든 이 대시보드가 열려요.</p>';
      html += '</div>';
      openModal('🚪 입구 아치 · 호텔 대시보드', html, function (body) {
        const q = function (sel) { return body.querySelector(sel); };
        const btn = q('#m35ArchRename');
        if (btn) btn.addEventListener('click', function () {
          const inp = q('#m35ArchName');
          const ok = m34RenameActiveSlot(inp ? inp.value : '');
          if (ok) { try { m34RenderIntro(); } catch (e0) {} }
        });
      });
    } catch (e) { try { showToast('입구 대시보드를 여는 중 문제가 생겼어요'); } catch (e2) {} }
  }

  /* ---------------- 3) 다음 1개 목표 카드 (일반 화면) ----------------
   * 가이드/튜토리얼이 끝난 뒤에도 화면에는 '지금 할 일 딱 1개'만 보여 준다.
   * 카드(=guidePill)를 탭하면 그 위치로 이동하거나 그 메뉴를 연다. */
  let m35GoalCur = null;
  function m35GoalFocusTile(tx, ty, r) {
    try {
      if (view3d && view3d.focusTile) view3d.focusTile(tx, ty, r || 1.2);
      else if (typeof centerOnTile === 'function') centerOnTile(tx, ty);
    } catch (e) {}
  }
  function m35NextGoal() {
    try {
      if (!G) return null;
      const zones = G.zones || [];
      // 1) 미완성 구역
      for (let i = 0; i < zones.length; i++) {
        const z = zones[i];
        if (z.status !== 'valid') {
          const why = (z.reasonCodes || []).map(function (r) { return (typeof REASON_LABEL !== 'undefined' && REASON_LABEL[r]) || r; }).filter(Boolean).slice(0, 2).join(' · ');
          return { key: 'zone:' + z.id + ':' + (z.reasonCodes || []).join(','), msg: '⚠ 「' + z.name + '」 마무리' + (why ? ' — ' + why : ''), btn: '보러 가기', run: function () {
            const cx = (z.x1 + z.x2 + 1) / 2, cy = (z.y1 + z.y2 + 1) / 2;
            m35GoalFocusTile(cx, cy, Math.max(z.x2 - z.x1 + 1, z.y2 - z.y1 + 1) / 2 + 1);
            try { selected = { kind: 'zone', id: z.id }; inspectorOpen = true; inspectPanel.classList.add('show'); updateInspector(); } catch (e1) {}
          } };
        }
      }
      // 2) 고장 난 가구
      for (let i = 0; i < G.instances.length; i++) {
        const it = G.instances[i];
        if (it.state === 'broken') {
          const d = (typeof ITEM_BY_ID !== 'undefined') ? ITEM_BY_ID[it.itemId] : null;
          return { key: 'broken:' + it.uid, msg: '🔧 ' + (d ? d.name : '가구') + ' 고치기', btn: '보러 가기', run: function () {
            m35GoalFocusTile(it.x + 0.5, it.y + 0.5, 1.4);
            try { selected = { kind: 'inst', id: it.uid }; inspectorOpen = true; inspectPanel.classList.add('show'); updateInspector(); } catch (e1) {}
          } };
        }
      }
      // 3) 청소 대기
      let dirtyN = 0, dirtyFirst = null;
      for (let i = 0; i < G.instances.length; i++) { const it = G.instances[i]; if (it.state === 'dirty') { dirtyN++; if (!dirtyFirst) dirtyFirst = it; } }
      if (dirtyN) {
        const it = dirtyFirst, d = (typeof ITEM_BY_ID !== 'undefined') ? ITEM_BY_ID[it.itemId] : null;
        return { key: 'dirty:' + it.uid + ':' + dirtyN, msg: '🧹 청소 대기 ' + dirtyN + '개 — ' + (d ? d.name : '침대'), btn: '보러 가기', run: function () {
          m35GoalFocusTile(it.x + 0.5, it.y + 0.5, 1.4);
          try { selected = { kind: 'inst', id: it.uid }; inspectorOpen = true; inspectPanel.classList.add('show'); updateInspector(); } catch (e1) {}
        } };
      }
      // 4) 막힌 작업
      for (let i = 0; i < G.jobs.length; i++) {
        const j = G.jobs[i];
        if (j.state === 'blocked') {
          const it = (typeof instByUid === 'function') ? instByUid(j.targetUid) : null;
          const z = (j.zoneId && typeof zoneById === 'function') ? zoneById(j.zoneId) : null;
          const tx = it ? it.x + 0.5 : (z ? (z.x1 + z.x2 + 1) / 2 : (G.entry ? G.entry.x + 0.5 : 8));
          const ty = it ? it.y + 0.5 : (z ? (z.y1 + z.y2 + 1) / 2 : (G.entry ? G.entry.y - 2 : 12));
          return { key: 'blocked:' + j.id, msg: '🚫 막힌 작업 — 길을 열어 주세요', btn: '보러 가기', run: function () { m35GoalFocusTile(tx, ty, 1.6); } };
        }
      }
      // 5) 빈 객실 없음 → 방 하나 더
      let roomN = 0, roomFree = 0;
      for (let i = 0; i < zones.length; i++) if (zones[i].type === 'room') { roomN++; if (zones[i].status === 'valid') roomFree++; }
      const busy = (G.guests || []).filter(function (g) { return g.state === 'inRoom' || g.state === 'toRoom'; }).length;
      if (roomN === 0) {
        return { key: 'noroom', msg: '🛏️ 손님이 쉴 객실을 하나 만들어요', btn: '방 템플릿', run: function () {
          try { setMode('build'); tool = 'roomtpl'; renderStrip(); showToast('🏠 빈 땅을 탭하면 3×3 고시원 방이 한 번에 만들어져요'); } catch (e1) {}
        } };
      }
      if (roomFree > 0 && busy >= roomFree) {
        return { key: 'full:' + roomFree, msg: '🛏️ 객실 ' + roomFree + '칸 모두 사용 중 — 방을 하나 더 지어요', btn: '방 템플릿', run: function () {
          try { setMode('build'); tool = 'roomtpl'; renderStrip(); showToast('🏠 빈 땅을 탭하면 3×3 고시원 방이 한 번에 만들어져요'); } catch (e1) {}
        } };
      }
      // 6) 직원 — 프런트 없음
      if (!staffCount('reception')) {
        return { key: 'noreception', msg: '🛎️ 체크인할 프런트 직원을 고용해요', btn: '직원 보기', run: function () { try { setMode('staff'); renderStrip(); } catch (e1) {} } };
      }
      // 6.5) M3.7 — 부족 시설 불만 리뷰 해결 (기존 1~6 우선순위 뒤·일반 목표 앞)
      if (typeof m37NextReviewGoal === 'function') {
        const rg = m37NextReviewGoal();
        if (rg) return rg;
      }
      // 7) 목표 5단계 중 다음 항목
      if (typeof goalProgress === 'function') {
        let st = Math.min(4, G.goals.completed || 0);
        const gp = goalProgress(st);
        if (gp && gp.items) {
          let next = null;
          for (let i = 0; i < gp.items.length; i++) if (!gp.items[i].ok) { next = gp.items[i]; break; }
          if (next) return { key: 'goal' + st + ':' + next.label + ':' + next.cur + '/' + next.need, msg: '🎯 ' + next.label + ' ' + next.cur + '/' + next.need, btn: '목표 보기', run: function () { try { if (typeof openGoalsModal === 'function') openGoalsModal(); } catch (e1) {} } };
        }
      }
    } catch (e) {}
    return null;
  }
  function m35GoalCardTick(pill) {
    // 고시원 튜토리얼이 끝난 일반 플레이에서만: 단일 목표 카드
    if (!G || G.startMode !== 'goshiwon' || !G.tutDone) return false;
    const goal = m35NextGoal();
    if (!goal) return false;
    m35GoalCur = goal;
    const txt = document.getElementById('guideText');
    const goBtn = document.getElementById('guideGo');
    if (txt) txt.textContent = goal.msg;
    if (goBtn) goBtn.textContent = goal.btn;
    try { g32SetPulse(null); } catch (eP) {}
    return true;
  }
  function m35RunNextGoal() {
    if (!G || G.startMode !== 'goshiwon' || !G.tutDone) return false;
    if (!m35GoalCur) return false;
    try { (m35GoalCur.run || function () {})(); } catch (e) {}
    try { showToast('🎯 ' + m35GoalCur.msg.replace(/^[^\s]+\s/, '')); } catch (e2) {}
    return true;
  }

  /* ---------------- 4) 손님 입장 카운터 (오늘 입장 손님 수) ---------------- */
  function m35GuestSpawned(g) {
    try { if (G && G.daily) G.daily.arrivals = (G.daily.arrivals || 0) + 1; } catch (e) {}
  }

  // __HA_M34_H__ 에 훅 추가 + M3.5 공개 API
  try { if (window.__HA_M34_H__) window.__HA_M34_H__.guestSpawned = m35GuestSpawned; } catch (eH5) {}
  try {
    window.__HA_M35__ = {
      openArch: m35OpenArchDashboard,
      restore: m34RestoreSlot,
      purgeTrash: m35PurgeTrash,
      deletedSlots: function () { return m35DeletedSlots().map(function (s) { return { id: s.id, name: s.name, deletedAt: s.deletedAt, daysLeft: m35DaysLeft(s), summary: s.summary || null }; }); },
      toggleTrash: m35ToggleTrash,
      nextGoal: m35NextGoal,
      goalTick: m35GoalCardTick
    };
  } catch (e35) {}

  /* ==================================================================
   * M3.7 — 블라인드 구인광고 30종 · 5종 시설 불만→칭찬 리뷰 확장 루프 ·
   *        리뷰 해결 → 다음 목표 카드 연동 · 정체 공개/애칭/첫 근무 말풍선
   *  (UI 블록 안에서만 실행 — verify_m1 헤드리스에는 영향 없음)
   * ================================================================== */

  /* ---------------- 1) 블라인드 구인광고 30종 (뮤즈 #326 · 6직군 × 1~5★) ---------------- */
  const M37_ADS = [
    { id: 'ad01', job: '요리사', role: 'server', star: 1, head: '라면은 기가 막히게 끓입니다', line: '물 조절 하나는 자신 있어요, 나머지는 배우면서 할게요.' },
    { id: 'ad02', job: '요리사', role: 'server', star: 2, head: '동네 분식집 3년, 손은 빠릅니다', line: '주문이 밀려도 당황하지 않고 차례대로 쳐냅니다.' },
    { id: 'ad03', job: '요리사', role: 'server', star: 3, head: '호텔 주방에서 소스 담당이었습니다', line: '간 맞추는 감각은 검증됐고, 플레이팅도 깔끔해요.' },
    { id: 'ad04', job: '요리사', role: 'server', star: 4, head: '미슐랭 2스타 은둔 요리사', line: '이름은 숨겼지만, 한 입이면 왜 별을 받았는지 압니다.' },
    { id: 'ad05', job: '요리사', role: 'server', star: 5, head: '전설의 셰프, 마지막 주방을 찾습니다', line: '제 요리를 맛보러 손님이 호텔을 예약하게 만들게요.' },
    { id: 'ad06', job: '청소부', role: 'cleaner', star: 1, head: '청소는… 열심히 하겠습니다', line: '구석은 가끔 놓쳐도, 시키면 바로 달려갑니다.' },
    { id: 'ad07', job: '청소부', role: 'cleaner', star: 2, head: '자취 7년차, 방 하나는 반짝입니다', line: '기본 청소는 빠르고 꼼꼼하게 끝냅니다.' },
    { id: 'ad08', job: '청소부', role: 'cleaner', star: 3, head: '호텔 객실 청소 경력자입니다', line: '체크아웃 후 20분이면 다음 손님 맞을 준비 완료예요.' },
    { id: 'ad09', job: '청소부', role: 'cleaner', star: 4, head: '청소의 전설의 고수', line: '먼지 한 톨도 제 눈을 피하지 못합니다.' },
    { id: 'ad10', job: '청소부', role: 'cleaner', star: 5, head: '청소계의 살아있는 신화', line: '제가 다녀간 객실은 새 방보다 깨끗하다는 소문이 돕니다.' },
    { id: 'ad11', job: '프론트', role: 'reception', star: 1, head: '웃는 얼굴 하나는 자신 있어요', line: '길 안내는 조금 헤매도 친절함으로 커버할게요.' },
    { id: 'ad12', job: '프론트', role: 'reception', star: 2, head: '카페 알바 2년, 응대는 익숙합니다', line: '줄이 길어져도 차분하게 한 분씩 모십니다.' },
    { id: 'ad13', job: '프론트', role: 'reception', star: 3, head: '호텔 프론트 경력, 컴플레인도 척척', line: '화난 손님도 웃으며 돌아가게 만드는 게 특기예요.' },
    { id: 'ad14', job: '프론트', role: 'reception', star: 4, head: 'VIP 전담 컨시어지 출신입니다', line: '손님이 말하기 전에 필요한 걸 먼저 알아챕니다.' },
    { id: 'ad15', job: '프론트', role: 'reception', star: 5, head: '전설의 호텔리어, 얼굴이 곧 브랜드', line: '저를 보러 다시 오는 단골이 줄을 설 거예요.' },
    { id: 'ad16', job: '벨보이', role: 'builder', star: 1, head: '힘은 셉니다, 길은 배우는 중', line: '짐은 번쩍 들지만 객실 번호는 한 번 더 확인할게요.' },
    { id: 'ad17', job: '벨보이', role: 'builder', star: 2, head: '택배 상하차 출신, 짐 다루기 달인', line: '무거운 캐리어도 흠집 없이 옮깁니다.' },
    { id: 'ad18', job: '벨보이', role: 'builder', star: 3, head: '호텔 벨보이 경력자입니다', line: '로비에서 객실까지, 안내와 짐 운반을 한 번에 끝내요.' },
    { id: 'ad19', job: '벨보이', role: 'builder', star: 4, head: '짐의 무게만 봐도 층을 압니다', line: '손님보다 먼저 엘리베이터를 잡아두는 센스까지 갖췄어요.' },
    { id: 'ad20', job: '벨보이', role: 'builder', star: 5, head: '전설의 벨캡틴, 로비의 지휘자', line: '제가 있으면 로비가 한 편의 공연처럼 돌아갑니다.' },
    { id: 'ad21', job: '바리스타', role: 'server', star: 1, head: '커피는 좋아합니다, 아주 많이', line: '라떼아트는 하트… 비슷한 모양까지는 그려요.' },
    { id: 'ad22', job: '바리스타', role: 'server', star: 2, head: '카페 알바 1년, 샷은 정확합니다', line: '바쁜 아침에도 주문 실수 없이 뽑아냅니다.' },
    { id: 'ad23', job: '바리스타', role: 'server', star: 3, head: '스페셜티 카페 출신 바리스타', line: '원두 상태만 봐도 오늘의 추출법을 정합니다.' },
    { id: 'ad24', job: '바리스타', role: 'server', star: 4, head: '라떼아트 대회 입상자입니다', line: '컵 위에 그림을 그려 손님 사진을 부르는 커피를 만들어요.' },
    { id: 'ad25', job: '바리스타', role: 'server', star: 5, head: '전설의 바리스타, 한 잔의 예술가', line: '제 커피 한 잔 때문에 호텔 조식이 유명해질 거예요.' },
    { id: 'ad26', job: '수영장 안전요원', role: 'repair', star: 1, head: '수영은 합니다, 개헤엄이지만요', line: '호루라기 부는 타이밍 하나는 기가 막힙니다.' },
    { id: 'ad27', job: '수영장 안전요원', role: 'repair', star: 2, head: '인명구조 자격증 보유자입니다', line: '기본 구조 동작은 몸에 배어 있어요.' },
    { id: 'ad28', job: '수영장 안전요원', role: 'repair', star: 3, head: '워터파크 안전요원 경력자', line: '붐비는 풀에서도 위험한 순간을 먼저 포착합니다.' },
    { id: 'ad29', job: '수영장 안전요원', role: 'repair', star: 4, head: '해변 구조대 출신, 눈썰미가 다릅니다', line: '물결만 봐도 누가 힘든지 알아챕니다.' },
    { id: 'ad30', job: '수영장 안전요원', role: 'repair', star: 5, head: '전설의 라이프가드, 풀장의 수호신', line: '제가 지키는 수영장은 부모님들이 가장 안심하는 곳이 됩니다.' }
  ];
  const M37_AD_BY_ID = {};
  M37_ADS.forEach(function (a) { M37_AD_BY_ID[a.id] = a; });
  const M37_JOB_EMOJI = { '요리사': '🍳', '청소부': '🧹', '프론트': '🛎️', '벨보이': '🧳', '바리스타': '☕', '수영장 안전요원': '🏊' };
  const M37_STAR_NICK = { 1: '새내기', 2: '실력파', 3: '경력자', 4: '베테랑', 5: '전설' };
  const M37_STAR_STORY = {
    1: '아직 서툴지만 배우려는 마음만은 누구보다 커요.',
    2: '작은 가게에서 단단히 익힌 손놀림이 무기래요.',
    3: '호텔 현장을 경험해 본 든든한 즉시전력이에요.',
    4: '업계에서 이름난 베테랑, 이번엔 새 호텔에 힘을 보탠대요.',
    5: '업계의 전설로 불리는 인물, 마지막 무대를 호텔로 골랐어요.'
  };
  const M37_FIRST_BUBBLE = {
    '요리사': '🍳 주방은 내가 책임질게요! 첫 주문 들어왔어요!',
    '청소부': '🧹 먼지 한 톨도 못 지나가요!',
    '프론트': '🛎️ 어서 오세요! 웃는 얼굴로 맞이할게요!',
    '벨보이': '🧳 짐은 제가 번쩍 들게요!',
    '바리스타': '☕ 향 좋은 커피 뽑아볼게요!',
    '수영장 안전요원': '🛟 물가를 꼼꼼히 살필게요!'
  };
  const M37_AD_FREE_CD = 30000;
  const M37_AD_PAID = 150;
  let m37AdBoard = null;
  const m37HiredAdIds = {};
  const m37PendingFirstWork = {};

  function m37AdById(id) { return M37_AD_BY_ID[id] || null; }
  function m37AdNick(ad) { return M37_STAR_NICK[ad.star] || '경력자'; }
  function m37AdCost(ad) { return Math.round(ROLE_INFO[ad.role].hire * (0.7 + 0.45 * ad.star) / 10) * 10; }
  function m37AdStats(ad) {
    const base = M34_ROLE_STAT_BASE[ad.role] || M34_ROLE_STAT_BASE.reception;
    const seed = hashStr(ad.id);
    const out = {};
    for (let i = 0; i < M34_STAT_KEYS.length; i++) {
      const k = M34_STAT_KEYS[i];
      const primary = (M34_ROLE_PRIMARY[ad.role] === k);
      const jit = (parseInt(seed.charAt(i % seed.length) || '0', 16) % 7) - 3;
      out[k] = clamp(Math.round(base[k] + (ad.star - 2) * (primary ? 11 : 4) + jit), 1, 100);
    }
    return out;
  }
  function m37AdRange(ad, key) {
    const v = m37AdStats(ad)[key];
    const band = Math.max(3, Math.round(6 - ad.star * 0.5));
    return [Math.max(1, v - band), Math.min(100, v + band)];
  }
  function m37DrawAds() {
    const groups = {};
    for (let i = 0; i < M37_ADS.length; i++) { const a = M37_ADS[i]; (groups[a.job] = groups[a.job] || []).push(a); }
    const jobs = Object.keys(groups);
    for (let i = jobs.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); const t = jobs[i]; jobs[i] = jobs[j]; jobs[j] = t; }
    const picks = [];
    for (let i = 0; i < jobs.length && picks.length < 3; i++) {
      const pool = groups[jobs[i]].filter(function (a) { return !m37HiredAdIds[a.id]; });
      if (!pool.length) continue;
      picks.push(pool[Math.floor(Math.random() * pool.length) % pool.length]);
    }
    // 30명을 모두 채용한 뒤에는 다시 돌아온다
    for (let i = 0; picks.length < 3 && i < 30; i++) {
      const a = M37_ADS[Math.floor(Math.random() * M37_ADS.length) % M37_ADS.length];
      if (picks.indexOf(a) === -1) picks.push(a);
    }
    m37AdBoard = { cands: picks.map(function (a) { return a.id; }), nextFreeAt: Date.now() + M37_AD_FREE_CD };
    return m37AdBoard;
  }
  function m37EnsureAds() {
    if (!m37AdBoard) { m37DrawAds(); return m37AdBoard; }
    // 채용으로 빈자리가 생기면 새 후보로 채운다 (무료 갱신 타이머는 유지)
    const cands = m37AdBoard.cands.filter(function (id) { return !!m37AdById(id) && !m37HiredAdIds[id]; });
    m37AdBoard.cands = cands;
    let guard = 0;
    while (m37AdBoard.cands.length < 3 && guard < 60) {
      guard++;
      const a = M37_ADS[Math.floor(Math.random() * M37_ADS.length) % M37_ADS.length];
      if (m37HiredAdIds[a.id]) continue;
      if (m37AdBoard.cands.indexOf(a.id) !== -1) continue;
      m37AdBoard.cands.push(a.id);
    }
    return m37AdBoard;
  }
  function m37AdFreeLeft() { if (!m37AdBoard) return 0; return Math.max(0, Math.ceil(((m37AdBoard.nextFreeAt || 0) - Date.now()) / 1000)); }
  function m37AdFreeRefresh() {
    if (!m37AdBoard) m37AdBoard = m37EnsureAds();
    if (Date.now() < (m37AdBoard.nextFreeAt || 0)) {
      showToast('🔄 무료 갱신은 ' + m37AdFreeLeft() + '초 후에 가능해요');
      return false;
    }
    m37DrawAds();
    if (m37RecruitIsOpen()) m37OpenRecruit();
    showToast('📣 새 블라인드 이력서 3장이 도착했어요!');
    return true;
  }
  function m37AdPaidRefresh() {
    if (G.cash < M37_AD_PAID) { showToast('코인이 부족해요 (광고비 ' + M37_AD_PAID + '원)'); return false; }
    G.cash -= M37_AD_PAID; G.daily.recruit = (G.daily.recruit || 0) + M37_AD_PAID;
    m37DrawAds();
    saveState(true); updateHud();
    if (m37RecruitIsOpen()) m37OpenRecruit();
    showToast('📣 ' + M37_AD_PAID + '원 광고로 새 후보 3명을 받았어요!');
    return true;
  }
  function m37SilSvg() {
    return '<svg viewBox="0 0 64 64" width="44" height="44" aria-hidden="true">' +
      '<circle cx="32" cy="22" r="11" fill="#b9a58c"/>' +
      '<path d="M10 60c2-15 11-22 22-22s20 7 22 22z" fill="#b9a58c"/>' +
      '<circle cx="53" cy="14" r="10" fill="#fff8e8" stroke="#e0a12a" stroke-width="2"/>' +
      '<text x="53" y="18" text-anchor="middle" font-size="12" font-weight="900" fill="#b07718">?</text></svg>';
  }
  let m37RecruitOpenFlag = false;
  function m37RecruitIsOpen() { return m37RecruitOpenFlag; }
  function m37RenderAdCardsHtml() {
    const board = m37EnsureAds();
    let html = '';
    for (let i = 0; i < board.cands.length; i++) {
      const ad = m37AdById(board.cands[i]);
      if (!ad) continue;
      const cost = m37AdCost(ad);
      const can = G.cash >= cost;
      const stats = m37AdStats(ad);
      let stHtml = '';
      for (let k = 0; k < M34_STAT_KEYS.length; k++) {
        const key = M34_STAT_KEYS[k];
        const rg = m37AdRange(ad, key);
        const primary = (M34_ROLE_PRIMARY[ad.role] === key);
        stHtml += '<span class="m37-ad-stat' + (primary ? ' primary' : '') + '">' + M34_STAT_EMOJI[key] + M34_STAT_LABEL[key] + ' ' + rg[0] + '~' + rg[1] + '</span>';
      }
      html += '<div class="m37-ad-card" data-ad="' + ad.id + '">' +
        '<div class="m37-sil">' + m37SilSvg() + '</div>' +
        '<div class="m37-ad-main">' +
          '<div class="m37-ad-top"><span class="m37-ad-job">' + (M37_JOB_EMOJI[ad.job] || '👤') + ' ' + esc(ad.job) + '</span>' +
            '<span class="m37-ad-stars">' + '★'.repeat(ad.star) + '☆'.repeat(5 - ad.star) + '</span>' +
            '<span class="m37-ad-tier">' + ad.star + '★</span></div>' +
          '<div class="m37-ad-quote">「' + esc(ad.head) + '」</div>' +
          '<div class="m37-ad-line">' + esc(ad.line) + '</div>' +
          '<div class="m37-ad-stats">' + stHtml + '</div>' +
          '<div class="m37-ad-foot"><span class="m37-ad-role">합류: ' + (M34_ROLE_LABEL[ad.role] || ROLE_INFO[ad.role].name) + ' · 일당 ' + Math.round(ROLE_INFO[ad.role].wage * (0.8 + 0.08 * ad.star)) + '원</span>' +
            '<button class="hire-btn m37-hire-btn" type="button" data-hire="' + ad.id + '"' + (can ? '' : ' disabled') + '>고용 ' + cost.toLocaleString() + '원</button></div>' +
        '</div></div>';
    }
    return html;
  }
  function m37RecruitHeaderHtml() {
    const left = m37AdFreeLeft();
    const freeOn = left <= 0;
    return '<div class="m37-ad-head">📣 얼굴을 숨긴 블라인드 이력서 3장 — 별 등급과 스탯 범위를 보고 골라요. 고용하면 정체(얼굴·이름·서사)가 공개돼요.</div>' +
      '<div class="m37-ad-refresh">' +
        '<button class="m37-ad-ref-btn" id="m37AdFree" type="button"' + (freeOn ? '' : ' disabled') + '>' + (freeOn ? '🔄 무료 새 후보' : '🔄 무료 갱신 ' + left + '초 후') + '</button>' +
        '<button class="m37-ad-ref-btn paid" id="m37AdPaid" type="button">💰 광고 ' + M37_AD_PAID + '원 · 새 후보</button>' +
        '<span class="m37-ad-cash">💰 ' + Math.round(G.cash).toLocaleString() + '원</span>' +
      '</div>' +
      '<button class="m50-bell-entry" id="m37AdBellBtn" type="button">🔔 황금 벨 스카우트 <small>무료 조회 · 코인 전용</small></button>';
  }
  function m37BindRecruit(body) {
    if (!body || !body.querySelector) return;
    const freeBtn = body.querySelector('#m37AdFree');
    if (freeBtn) freeBtn.addEventListener('click', function () { m37AdFreeRefresh(); });
    const paidBtn = body.querySelector('#m37AdPaid');
    if (paidBtn) paidBtn.addEventListener('click', function () { m37AdPaidRefresh(); });
    const bellBtn = body.querySelector('#m37AdBellBtn');
    if (bellBtn) bellBtn.addEventListener('click', function () {
      m37RecruitOpenFlag = false;
      try { if (window.__HA_M50__ && window.__HA_M50__.openBell) window.__HA_M50__.openBell(); } catch (eBell) {}
    });
    const hires = body.querySelectorAll('[data-hire]');
    for (let i = 0; i < hires.length; i++) {
      hires[i].addEventListener('click', function () {
        const id = hires[i].dataset.hire;
        try { m37HireAd(id); } catch (e) { showToast('고용 처리 중 문제가 생겼어요'); }
      });
    }
  }
  function m37OpenRecruit() {
    try {
      m37AdBoard = m37EnsureAds();
      m37RecruitOpenFlag = true;
      const html = m37RecruitHeaderHtml() + '<div class="m37-ad-list">' + m37RenderAdCardsHtml() + '</div>' +
        '<p class="m37-ad-note">고용 즉시 정체 공개 → 애칭 짓기 → 첫 근무 때 성격 말풍선이 한 번 나와요.</p>';
      openModal('📣 블라인드 구인광고 · 오늘의 후보 3명', html, m37BindRecruit);
      try { AudioFX.play('tap'); } catch (eA) {}
    } catch (e) { try { showToast('구인광고를 여는 중 문제가 생겼어요'); } catch (e2) {} }
  }
  function m37FaceSvg(p, size) {
    p = p || {};
    const skin = p.skin || '#ffe2c6', hair = p.hair || '#3b2a22';
    const st = p.style || 'short';
    let hp = '';
    if (st === 'bun') hp = '<circle cx="32" cy="9" r="7" fill="' + hair + '"/><path d="M12 31c0-13 9-20 20-20s20 7 20 20c-4-6-10-9-20-9s-16 3-20 9z" fill="' + hair + '"/>';
    else if (st === 'bob') hp = '<path d="M9 37c0-16 9-25 23-25s23 9 23 25c0 6-3 10-6 10V31c-4-6-10-9-17-9s-13 3-17 9v16c-3 0-6-4-6-10z" fill="' + hair + '"/>';
    else if (st === 'spiky') hp = '<path d="M12 31l4-13 5 7 5-13 5 12 5-7 4 14c-4-6-10-9-14-9s-10 3-14 9z" fill="' + hair + '"/>';
    else hp = '<path d="M12 31c0-13 9-20 20-20s20 7 20 20c-4-6-10-9-20-9s-16 3-20 9z" fill="' + hair + '"/>';
    return '<svg class="m37-face" viewBox="0 0 64 64" width="' + size + '" height="' + size + '" aria-hidden="true">' +
      '<circle cx="32" cy="35" r="20" fill="' + skin + '"/>' + hp +
      '<circle cx="25" cy="36" r="2.3" fill="#4a3a2e"/><circle cx="39" cy="36" r="2.3" fill="#4a3a2e"/>' +
      '<path d="M26 44c3 3 9 3 12 0" stroke="#c96f5a" stroke-width="2" fill="none" stroke-linecap="round"/></svg>';
  }
  function m37OpenReveal(s, ad) {
    if (!s || !ad) return;
    m34EnsureStaff(s);
    const lv = m34Level(s);
    const roleEmoji = ROLE_INFO[ad.role].emoji;
    const rl = M34_ROLE_LABEL[ad.role] || ROLE_INFO[ad.role].name;
    let html = '<div class="m37-reveal">';
    html += '<div class="m37-reveal-face">' + ((window.__HA_M661__ && __HA_M661__.roleFaceHtml) ? __HA_M661__.roleFaceHtml(ad.role, 72, ad.job) : m37FaceSvg(s.profile, 72)) + '</div>';
    html += '<div class="m37-reveal-job">' + roleEmoji + ' ' + esc(rl) + ' · ' + '★'.repeat(ad.star) + ' · ' + esc(ad.job) + ' 출신</div>';
    html += '<div class="m37-reveal-name">' + esc(s.name) + ' <small>「' + esc(ad.head) + '」</small></div>';
    html += '<div class="m37-reveal-story">' + esc(ad.line) + '<br>' + esc(M37_STAR_STORY[ad.star] || '') + '</div>';
    html += '<div class="m37-reveal-stats">';
    for (let i = 0; i < M34_STAT_KEYS.length; i++) {
      const k = M34_STAT_KEYS[i], v = s.stats[k];
      html += '<div class="m34-stat-row"><span class="m34-stat-l">' + M34_STAT_EMOJI[k] + ' ' + M34_STAT_LABEL[k] + '</span><span class="m34-stat-track"><span class="m34-stat-fill" style="width:' + v + '%"></span></span><b class="m34-stat-v">' + v + '</b></div>';
    }
    html += '</div>';
    html += '<div class="m37-nick-row"><input id="m37RevealNick" class="m34-nick-input" type="text" maxlength="12" placeholder="애칭을 지어 주세요" value="' + esc(s.nick || '') + '" autocomplete="off" /><button class="hire-btn" id="m37RevealNickSave" type="button">애칭 저장</button></div>';
    html += '<button class="m34-start-btn m37-join-btn" id="m37RevealJoin" type="button">🎉 호텔에 합류!</button>';
    html += '<div class="m37-reveal-hint">첫 근무를 시작하면 성격이 드러나는 말풍선이 한 번 보여요.</div>';
    html += '</div>';
    openModal('🎉 블라인드 이력서 공개 — ' + s.name, html, function (body) {
      const q = function (sel) { return body.querySelector(sel); };
      const inp = q('#m37RevealNick');
      const saveBtn = q('#m37RevealNickSave');
      const joinBtn = q('#m37RevealJoin');
      const applyNick = function () {
        const v = String(inp ? inp.value : '').trim().slice(0, 12);
        s.nick = v;
        saveState(true);
        return v;
      };
      if (saveBtn) saveBtn.addEventListener('click', function () {
        const v = applyNick();
        showToast(v ? ('🏷️ 애칭을 「' + v + '」로 저장했어요') : '🏷️ 애칭을 비웠어요 — 역할명만 표시돼요');
        updateHud();
      });
      if (joinBtn) joinBtn.addEventListener('click', function () {
        applyNick();
        closeModal();
        showToast('🎉 ' + m34StaffLabel(s) + ' 합류! 첫 근무를 기다려요');
        try { AudioFX.play('fanfare'); } catch (eA) {}
        try { renderStrip(); } catch (eR) {}
        updateHud();
      });
    });
  }
  function m37HireAd(id) {
    const ad = m37AdById(id);
    if (!ad) return null;
    if (m37HiredAdIds[ad.id]) { showToast('이미 호텔에 합류한 지원자예요'); return null; }
    const cost = m37AdCost(ad);
    if (G.cash < cost) { showToast('코인이 부족해요 (' + cost.toLocaleString() + '원)'); return null; }
    G.cash -= cost;
    G.daily.recruit = (G.daily.recruit || 0) + cost;
    G.hireCounts[ad.role] = (G.hireCounts[ad.role] || 0) + 1;
    const s = createStaff(ad.role, { skill: ad.star, silent: true });
    m34EnsureStaff(s);
    s.skill = ad.star;
    s.stats = m37AdStats(ad);
    s.wagePerDay = Math.round(ROLE_INFO[ad.role].wage * (0.8 + 0.08 * ad.star));
    s.nick = m37AdNick(ad);
    s.m37AdId = ad.id;
    m37HiredAdIds[ad.id] = true;
    m37PendingFirstWork[s.id] = { line: M37_FIRST_BUBBLE[ad.job] || '💪 열심히 일할게요!', dueAt: G.gameTime + 3.0 };
    if (m37AdBoard) m37AdBoard.cands = m37AdBoard.cands.filter(function (x) { return x !== ad.id; });
    m37AdBoard = m37EnsureAds();
    saveState(true);
    try { updateHud(); } catch (eH) {}
    m37RecruitOpenFlag = false;
    m37OpenReveal(s, ad);
    try { window.__HA_M37_LAST_HIRE__ = { staffId: s.id, adId: ad.id, cost: cost }; } catch (eL) {}
    return s;
  }

  /* ---------------- 2) 5종 시설(식당·바·휘트니스·수영장·댄스 스테이지) + 신규 가구 6종 ---------------- */
  try {
    if (ZONE_TYPES && !ZONE_TYPES.pool) {
      ZONE_TYPES.pool = { name: '수영장', emoji: '🏊', color: '#3fa8c9', minCells: 6, unlockStage: 2, requiredTags: ['pool_core'], hint: '풀장(몽글 파도풀 등) 필수' };
    }
    if (ZONE_TYPES && !ZONE_TYPES.dance) {
      ZONE_TYPES.dance = { name: '댄스 스테이지', emoji: '🕺', color: '#a05ad0', minCells: 4, unlockStage: 2, requiredTags: ['dance_core'], hint: '무대·플로어 필수' };
    }
  } catch (eZT) {}
  function m37ZoneOrder() { return ZONE_ORDER.concat(['pool', 'dance']); }

  const M37_FAC_ITEMS = [
    { id: 'POL01', zone: 'pool',  name: '몽글 파도풀',        tier: 2, fp: '2x1', power: 2, comfort: 16, cap: 2, color: '#57b7d4', emoji: '🏊', shape: 'block', base: 'SPA02', desc: '잔잔한 파도가 밀려오는 넓은 풀. 아이부터 어른까지 편하게 놀기 좋아요.' },
    { id: 'POL02', zone: 'pool',  name: '선셋 인피니티풀',    tier: 3, fp: '2x2', power: 3, comfort: 26, cap: 3, color: '#f2a65a', emoji: '🌅', shape: 'block', base: 'SPA03', desc: '노을이 비치는 가장자리 풀. 사진 찍기 좋고 분위기가 살아요.' },
    { id: 'POL03', zone: 'pool',  name: '버블 스파풀',        tier: 2, fp: '2x1', power: 2, comfort: 14, cap: 2, color: '#7fc8d9', emoji: '🫧', shape: 'block', base: 'SPA02', desc: '따뜻한 거품이 보글보글 올라오는 작은 풀. 수영 뒤 몸 풀기 딱이에요.' },
    { id: 'DAN01', zone: 'dance', name: '반짝 미러볼 스테이지', tier: 3, fp: '2x2', power: 4, comfort: 24, cap: 3, color: '#6a3fa0', emoji: '🪩', shape: 'block', base: 'BAR08', desc: '빛이 빙글빙글 돌아가는 무대. 음악만 틀면 파티 시작이에요.' },
    { id: 'DAN02', zone: 'dance', name: '네온 비트 플로어',   tier: 2, fp: '1x2', power: 2, comfort: 14, cap: 2, color: '#e85a9a', emoji: '🟪', shape: 'block', base: 'GYM04', desc: '박자에 맞춰 바닥이 반짝이는 댄스 플로어. 밟을수록 신나요.' },
    { id: 'DAN03', zone: 'dance', name: 'DJ 몽글 부스',       tier: 2, fp: '2x1', power: 3, comfort: 12, cap: 0, color: '#8a5aa8', emoji: '🎧', shape: 'counter', base: 'BAR01', desc: '귀여운 DJ 부스에서 음악이 흘러나와요. 밤 분위기를 확 끌어올려 줘요.' }
  ];
  (function m37RegisterFacItems() {
    try {
      if (!ZONE_CATS || ZONE_CATS.indexOf('pool') === -1) { ZONE_CATS.push('pool'); }
      if (!ZONE_CATS || ZONE_CATS.indexOf('dance') === -1) { ZONE_CATS.push('dance'); }
      if (typeof CAT_LABEL !== 'undefined') { CAT_LABEL.pool = '수영장'; CAT_LABEL.dance = '댄스'; }
    } catch (eC) {}
    for (let i = 0; i < M37_FAC_ITEMS.length; i++) {
      const it = M37_FAC_ITEMS[i];
      if (ITEM_BY_ID[it.id]) continue;
      const fp = fpCells(it.fp);
      const tag = it.zone === 'pool' ? 'pool_core' : 'dance_core';
      registerItem({
        id: it.id, name: it.name, categoryId: it.zone, tier: it.tier, themeTags: [it.zone],
        description: it.desc, footprint: fp, rotatable: true, placement: 'floor',
        price: priceWithCells(TIER_COMM_BASE[it.tier - 1], fp.length, 'floor'),
        power: it.power, comfort: it.comfort, serviceTags: [tag], zoneTags: [tag], capacity: it.cap,
        unlockStage: 2, allowedZones: [it.zone], repFocus: 'grade', emoji: it.emoji, color: it.color,
        shape: it.shape, role: 'prop', baseItemId: it.base, m37Facility: it.zone
      });
    }
  })();

  const M37_FACS = [
    { key: 'restaurant', zone: 'restaurant', name: '식당', emoji: '🍽️', zoneName: '레스토랑', item: 'RES01', factor: 'wait', hint: '테이블+조리 설비',
      complain: ['배고파서 내려갔는데 요리가 너무 늦게 나와요. 기다리다 지쳤어요.', '방은 좋은데 밥 먹을 데가 마땅치 않아서 아쉬웠어요.'],
      praise: ['식당 생기고 나서 아침이 달라졌어요. 따뜻하게 바로 나와서 좋네요!', '요리 기다리는 시간도 줄고 맛도 괜찮아서 또 오고 싶어요.'] },
    { key: 'bar', zone: 'bar', name: '바', emoji: '🍸', zoneName: '바', item: 'BAR01', factor: 'grade', hint: '바카운터',
      complain: ['밤에 가볍게 한잔할 데가 없네요. 술 바가 있었으면 좋겠어요.', '분위기는 좋은데 저녁에 즐길 거리가 부족해요.'],
      praise: ['바 생기니까 밤 분위기가 확 살아요. 한잔하면서 쉬기 딱 좋아요.', '조용히 얘기 나누기 좋은 자리라 여행 마지막 밤이 더 좋았어요.'] },
    { key: 'gym', zone: 'gym', name: '휘트니스', emoji: '🏋️', zoneName: '헬스장', item: 'GYM02', factor: 'grade', hint: '운동 기구',
      complain: ['운동하려고 왔는데 휘트니스가 없어서 아쉬웠어요.', '며칠 묵는 동안 몸 풀 데가 없네요.'],
      praise: ['아침에 가볍게 운동하고 조식 먹으니 하루가 개운해요!', '기구도 깔끔하고 붐비지 않아서 편하게 썼어요.'] },
    { key: 'pool', zone: 'pool', name: '수영장', emoji: '🏊', zoneName: '수영장', item: 'POL01', factor: 'grade', hint: '풀장 가구',
      complain: ['더운 날 왔는데 수영장이 없어서 아쉬웠어요.', '아이들이 물놀이할 데가 없어서 심심해하네요.'],
      praise: ['수영장 생기고 나서 호텔이 휴양지 같아졌어요. 물도 깨끗해요!', '낮에 수영하고 쉬니까 제대로 놀러 온 기분이에요.'] },
    { key: 'dance', zone: 'dance', name: '댄스 스테이지', emoji: '🕺', zoneName: '댄스 스테이지', item: 'DAN01', factor: 'grade', hint: '무대·플로어',
      complain: ['음악은 좋은데 춤출 스테이지가 없네요.', '밤에 신나게 놀 데가 부족해요.'],
      praise: ['스테이지 생기니까 밤마다 분위기가 살아요. 다들 신났어요!', '춤추고 웃고, 여행에서 제일 기억에 남는 밤이었어요.'] }
  ];
  const M37_FAC_BY_KEY = {};
  M37_FACS.forEach(function (f) { M37_FAC_BY_KEY[f.key] = f; });
  function m37FacByKey(k) { return M37_FAC_BY_KEY[k] || null; }
  function m37FacBuiltZones(key) {
    const f = m37FacByKey(key);
    const out = [];
    if (!f || !G) return out;
    /* M6.1.2 — 표시층(active/ctx)이 아닌 호텔 전체 1F~5F 시설 상태 기준 (층 왕복으로 완공 판정이 흔들리지 않음) */
    try {
      if (typeof window !== 'undefined' && window.__HA_M61__ && window.__HA_M61__.ready && window.__HA_M61__.ready() && window.__HA_M61__.__M && window.__HA_M61__.__M.floors) {
        const floors = window.__HA_M61__.__M.floors;
        for (let fi = 0; fi < floors.length; fi++) {
          const fl = floors[fi]; if (!fl) continue;
          const zs = fl.zones || [];
          for (let i = 0; i < zs.length; i++) if (zs[i] && zs[i].type === f.zone && zs[i].status === 'valid') out.push(zs[i]);
        }
        return out;
      }
    } catch (e0) {}
    for (let i = 0; i < (G.zones || []).length; i++) {
      const z = G.zones[i];
      if (z && z.type === f.zone && z.status === 'valid') out.push(z);
    }
    return out;
  }
  function m37FacBuilt(key) {
    return m37FacBuiltZones(key).length > 0;
  }
  function m37FacUnlocked(f) {
    const zt = (ZONE_TYPES && ZONE_TYPES[f.zone]) ? ZONE_TYPES[f.zone] : null;
    return !zt || zt.unlockStage <= cityStage();
  }
  function m37FacilityCount() {
    let n = 0;
    for (let i = 0; i < M37_FACS.length; i++) if (m37FacBuilt(M37_FACS[i].key)) n++;
    return n;
  }
  function m37FacComplainCount(key) {
    let n = 0;
    try { for (let i = 0; i < G.reviews.length; i++) { const r = G.reviews[i]; if (r.kind === 'facility' && r.facility === key && r.mood === 'bad' && !r.converted) n++; } } catch (e) {}
    return n;
  }
  function m37AddFacilityReview(f, mood, g, baseReview) {
    const lines = mood === 'good' ? f.praise : f.complain;
    const text = lines[Math.floor(Math.random() * lines.length) % lines.length];
    const rev = {
      id: 'r_' + (++G.seq), day: G.day, guest: g ? (g.kind.code + ' ' + g.kind.name) : '호텔 손님', archetype: g ? g.kind.label : '',
      stars: mood === 'good' ? 5 : 2, satisfaction: mood === 'good' ? 92 : 34,
      factors: { clean: 80, wait: 55, grade: mood === 'good' ? 92 : 30, kind: 75, price: 75 },
      text: text, zoneId: null, zoneName: f.zoneName, paid: g ? g.paid : 0,
      kind: 'facility', facility: f.key, facilityName: f.name, facilityEmoji: f.emoji, mood: mood, converted: false
    };
    G.reviews.push(rev);
    if (G.reviews.length > 60) G.reviews.shift();
    G.stats.reviewsTotal++;
    const k = f.factor;
    if (G.rep && G.rep[k] !== undefined) {
      G.rep[k] = clamp(G.rep[k] * (mood === 'good' ? 0.86 : 0.94) + (mood === 'good' ? 94 : 26) * (mood === 'good' ? 0.14 : 0.06), 0, 100);
    }
    return rev;
  }
  function m37ReviewAfter(review, g) {
    try {
      if (!G || !G.zones) return;
      const missing = [], built = [];
      for (let i = 0; i < M37_FACS.length; i++) {
        const f = M37_FACS[i];
        if (m37FacBuilt(f.key)) built.push(f);
        else if (m37FacUnlocked(f)) missing.push(f);
      }
      if (!missing.length && !built.length) return;
      if (Math.random() > 0.5) return;
      const arch = (g && g.kind && g.kind.ar && g.kind.ar.arch) || '';
      const pref = {
        foodie: ['restaurant', 'bar'], music: ['dance', 'bar'], swimmer: ['pool'], worker: ['gym', 'restaurant'],
        family: ['pool', 'restaurant'], photo: ['pool', 'dance'], vip: ['bar', 'pool', 'dance'],
        backpacker: ['restaurant', 'pool'], sleepy: ['pool'], reader: ['restaurant', 'pool'],
        critic: ['restaurant', 'bar', 'gym', 'pool', 'dance']
      }[arch] || [];
      const choices = [];
      for (let i = 0; i < missing.length; i++) choices.push({ f: missing[i], mood: 'bad', w: (pref.indexOf(missing[i].key) !== -1 ? 2.2 : 1) * 1.15 });
      for (let i = 0; i < built.length; i++) choices.push({ f: built[i], mood: 'good', w: (pref.indexOf(built[i].key) !== -1 ? 2.2 : 1) });
      if (!choices.length) return;
      let tot = 0;
      for (let i = 0; i < choices.length; i++) tot += choices[i].w;
      let r = Math.random() * tot, pickC = choices[0];
      for (let i = 0; i < choices.length; i++) { r -= choices[i].w; if (r <= 0) { pickC = choices[i]; break; } }
      m37AddFacilityReview(pickC.f, pickC.mood, g, review);
    } catch (e) {}
  }
  function m37OnFacilityBuilt(f) {
    if (!f) return;
    let converted = 0;
    try {
      for (let i = 0; i < G.reviews.length; i++) {
        const r = G.reviews[i];
        if (r.kind === 'facility' && r.facility === f.key && r.mood === 'bad' && !r.converted) {
          r.converted = true; r.mood = 'good'; r.convertedDay = G.day;
          r.text = f.praise[(i + G.day) % f.praise.length];
          r.stars = Math.max(4, Math.min(5, (r.stars || 2) + 2));
          r.satisfaction = Math.max(80, r.satisfaction || 0);
          converted++;
        }
      }
      // 칭찬 리뷰 새로 도착 (뮤즈 칭찬 대사 2줄)
      for (let i = 0; i < Math.min(2, f.praise.length); i++) {
        const rev = {
          id: 'r_' + (++G.seq), day: G.day, guest: '호텔 손님', archetype: '',
          stars: 5, satisfaction: 95, factors: { clean: 85, wait: 75, grade: 95, kind: 85, price: 80 },
          text: f.praise[i], zoneId: null, zoneName: f.zoneName, paid: 0,
          kind: 'facility', facility: f.key, facilityName: f.name, facilityEmoji: f.emoji, mood: 'good', converted: false, fresh: true
        };
        G.reviews.push(rev);
        if (G.reviews.length > 60) G.reviews.shift();
        G.stats.reviewsTotal++;
      }
      const k = f.factor;
      if (G.rep) {
        if (G.rep[k] !== undefined) G.rep[k] = clamp(G.rep[k] * 0.80 + 96 * 0.20, 0, 100);
        if (G.rep.grade !== undefined) G.rep.grade = clamp(G.rep.grade + 2, 0, 100);
      }
    } catch (e) {}
    try {
      showToast('🎉 ' + f.emoji + ' ' + f.name + ' 완성! 불만 리뷰 ' + converted + '건 → 칭찬 전환 · 방문객 +10% · 명성 UP');
      AudioFX.play('fanfare');
    } catch (e2) {}
  }
  const m37FacPrev = {};
  let m37FacInit = false, m37FacGRef = null;
  /* M6.1.2 — 시설 최초 완공 보상은 영구 1회 마커(G.m51.rewardedZones[fac:key])로 고정 */
  function m37RewardMarker(f) {
    try {
      if (!G) return null;
      if (!G.m51 || typeof G.m51 !== 'object') G.m51 = {};
      if (!G.m51.rewardedZones || typeof G.m51.rewardedZones !== 'object') G.m51.rewardedZones = {};
      return G.m51.rewardedZones['fac:' + f.key] || null;
    } catch (e) { return null; }
  }
  function m37MarkReward(f, zoneId, baseline) {
    try {
      if (!G) return;
      if (!G.m51 || typeof G.m51 !== 'object') G.m51 = {};
      if (!G.m51.rewardedZones || typeof G.m51.rewardedZones !== 'object') G.m51.rewardedZones = {};
      if (G.m51.rewardedZones['fac:' + f.key]) return;
      G.m51.rewardedZones['fac:' + f.key] = { key: f.key, zoneId: zoneId || null, baseline: !!baseline, day: G.day || 1, at: Math.round((G.gameTime || 0) * 100) / 100 };
    } catch (e) {}
  }
  function m37FacilityTick() {
    if (!G || !G.zones) return;
    if (!m37FacInit || m37FacGRef !== G) {
      // 새 호텔(로드·전환·새 게임)에서는 기준 상태만 다시 잡는다 — 가짜 '완성' 이벤트 금지
      m37FacInit = true; m37FacGRef = G;
      for (let k in m37PendingFirstWork) delete m37PendingFirstWork[k];
      for (let i = 0; i < M37_FACS.length; i++) {
        const key = M37_FACS[i].key;
        const zs = m37FacBuiltZones(key);
        m37FacPrev[key] = zs.length > 0;
        /* 기존 완공 시설은 보상 기준선만 기록 (업그레이드 직후 재보상 0) */
        if (zs.length > 0) m37MarkReward(M37_FACS[i], zs[0].id, true);
      }
      return;
    }
    for (let i = 0; i < M37_FACS.length; i++) {
      const f = M37_FACS[i];
      const zs = m37FacBuiltZones(f.key);
      const now = zs.length > 0;
      const prev = !!m37FacPrev[f.key];
      m37FacPrev[f.key] = now;
      if (now && !prev && !m37RewardMarker(f)) {
        m37MarkReward(f, zs[0] ? zs[0].id : null, false);
        m37OnFacilityBuilt(f);
      }
    }
  }
  // 방문객 보너스: 지은 시설 1종당 손님 등장 간격 단축(+10%) · 2종마다 수용 인원 +1 (최대 +2)
  (function m37WrapSpawn() {
    try {
      const origUpdateGuests = updateGuests;
      updateGuests = function (dt) {
        origUpdateGuests(dt);
        try {
          const n = m37FacilityCount();
          if (n > 0 && G && G.spawnT > 0) G.spawnT = Math.max(0, G.spawnT - dt * 0.10 * n);
        } catch (e) {}
      };
      const origGuestCap = guestCap;
      guestCap = function () {
        const base = origGuestCap();
        try { return base + Math.min(2, Math.floor(m37FacilityCount() / 2)); } catch (e) { return base; }
      };
    } catch (eW) {}
  })();

  /* ---------------- 3) 리뷰 모달 (불만 → 바로 짓기) + 시설 보너스 표시 ---------------- */
  function m37JumpFacility(key) {
    const f = m37FacByKey(key);
    if (!f) return false;
    const zt = ZONE_TYPES[f.zone];
    try { closeModal(); } catch (e0) {}
    if (!zt) return false;
    if (zt.unlockStage > cityStage()) {
      showToast('🔒 ' + f.name + '은(는) ' + zt.unlockStage + '단계에 해금돼요');
      return false;
    }
    let z = null;
    for (let i = 0; i < G.zones.length; i++) if (G.zones[i].type === f.zone) { z = G.zones[i]; break; }
    if (z) {
      // 구역은 있는데 아직 미완성 → 필요한 가구 시트를 바로 연다
      try {
        setMode('item');
        itemFilter = f.zone;
        tool = 'item:' + f.item;
        renderStrip();
        try { m33OpenSheet(); } catch (eS) {}
        showToast(f.emoji + ' ' + f.name + '에 필요한 가구를 놓아 완성하세요!');
      } catch (e1) {}
      try {
        const cx = (z.x1 + z.x2 + 1) / 2, cy = (z.y1 + z.y2 + 1) / 2;
        if (view3d && view3d.focusTile) view3d.focusTile(cx, cy, Math.max(z.x2 - z.x1 + 1, z.y2 - z.y1 + 1) / 2 + 1);
        else centerOnTile(cx, cy);
      } catch (e2) {}
      return true;
    }
    /* M6.2.3 [GPT #509 P1②] — '식당 바로 짓기' 가 기존 객실 위에 자유 구역 고스트를 겹쳐 놓지 않도록,
       새 시설 안내 모달(총 설치비 + 조리/서빙 인력 비용)로 바로 연결한다. */
    try {
      if (window.__HA_M62__ && typeof window.__HA_M62__.openFacilityGuide === 'function') {
        window.__HA_M62__.openFacilityGuide(f.zone);
        try { if (typeof AudioFX !== 'undefined' && AudioFX.play) AudioFX.play('tap'); } catch (eA) {}
        return true;
      }
      if (typeof m40OpenFacilities === 'function') { m40OpenFacilities(); return true; }
      setMode('zone');
      tool = 'zone:' + f.zone;
      renderStrip();
      AudioFX.play('tap');
      showToast(f.emoji + ' ' + f.name + ' 구역을 드래그해 칠하고 ' + f.hint + '를 놓아요!');
    } catch (e3) {}
    return true;
  }
  function m37ReviewsModalHtml() {
    const builtN = m37FacilityCount();
    let html = '';
    html += '<div class="m37-rv-summary">🏆 시설 보너스: 방문 속도 +' + (builtN * 10) + '% · 수용 인원 +' + Math.min(2, Math.floor(builtN / 2)) + ' · 지은 시설 ' + builtN + '/5</div>';
    html += '<div class="m37-fac-list">';
    for (let i = 0; i < M37_FACS.length; i++) {
      const f = M37_FACS[i];
      const built = m37FacBuilt(f.key);
      const unlocked = m37FacUnlocked(f);
      if (built) {
        html += '<div class="m37-fac-row good" data-fac="' + f.key + '"><span class="m37-fac-emoji">' + f.emoji + '</span>' +
          '<div class="m37-fac-main"><b>' + esc(f.name) + ' <span class="m37-fac-ok">✓ 운영 중 · 방문 +10%</span></b>' +
          '<small>“' + esc(f.praise[i % f.praise.length]) + '”</small></div></div>';
      } else if (unlocked) {
        const bad = m37FacComplainCount(f.key);
        html += '<div class="m37-fac-row bad" data-fac="' + f.key + '"><span class="m37-fac-emoji">' + f.emoji + '</span>' +
          '<div class="m37-fac-main"><b>' + esc(f.name) + ' <span class="m37-fac-miss">부족 · 손님 불만' + (bad ? ' ' + bad + '건' : '') + '</span></b>' +
          '<small>“' + esc(f.complain[i % f.complain.length]) + '”</small>' +
          '<small class="m37-fac-hint">필요: ' + esc(f.hint) + '</small></div>' +
          '<button class="m37-build-btn" type="button" data-build="' + f.key + '">🔨 바로 짓기</button></div>';
      } else {
        const zt = ZONE_TYPES[f.zone];
        html += '<div class="m37-fac-row locked" data-fac="' + f.key + '"><span class="m37-fac-emoji">' + f.emoji + '</span>' +
          '<div class="m37-fac-main"><b>' + esc(f.name) + ' <span class="m37-fac-miss">🔒 ' + (zt ? zt.unlockStage : '?') + '단계 해금</span></b>' +
          '<small>단계를 올리면 이 시설을 지어 손님 리뷰를 바꿀 수 있어요.</small></div></div>';
      }
    }
    html += '</div>';
    const list = (G.reviews || []).slice().reverse().slice(0, 30);
    html += '<div class="section-title" style="margin-top:8px">체크아웃 리뷰 ' + (G.stats.reviewsTotal || 0) + '개</div>';
    if (!list.length) html += '<p>아직 리뷰가 없어요. 손님이 체크아웃하면 리뷰가 쌓입니다.</p>';
    else {
      html += list.map(function (rv) {
        let badge = '';
        if (rv.kind === 'facility') {
          const cls = rv.mood === 'good' ? 'good' : 'bad';
          badge = '<span class="m37-rev-fac ' + cls + '">' + (rv.facilityEmoji || '🏨') + ' ' + esc(rv.facilityName || '시설') + ' ' + (rv.mood === 'good' ? (rv.converted ? '✓ 칭찬 전환' : '칭찬') : '불만') + '</span>';
        }
        let buildBtn = '';
        if (rv.kind === 'facility' && rv.mood === 'bad' && !rv.converted) {
          const ff = m37FacByKey(rv.facility);
          if (ff && !m37FacBuilt(ff.key) && m37FacUnlocked(ff)) buildBtn = '<button class="m37-build-btn sm" type="button" data-build="' + ff.key + '">🔨 바로 짓기</button>';
        }
        const zid = rv.zoneId || '';
        return '<div class="list-row rev-row" data-zone="' + esc(zid) + '"><div class="grow"><strong>' + '★'.repeat(rv.stars) + ' ' + esc(rv.guest) + '</strong>' + badge +
          ' <small>· ' + rv.day + '일차 · ' + esc(rv.zoneName) + '</small><br><small>' + esc(rv.text) + '</small><br>' +
          '<small>청결 ' + rv.factors.clean + ' · 대기 ' + rv.factors.wait + ' · 등급 ' + rv.factors.grade + ' · 친절 ' + rv.factors.kind + ' · 가격 ' + rv.factors.price + '</small></div>' +
          buildBtn + '<span style="font-size:10px;color:var(--muted)">→ 이동</span></div>';
      }).join('');
    }
    return html;
  }
  function m37BindReviewsModal(body) {
    if (!body || !body.querySelectorAll) return;
    const bb = body.querySelectorAll('[data-build]');
    for (let i = 0; i < bb.length; i++) {
      bb[i].addEventListener('click', function (e) {
        try { if (e && e.stopPropagation) e.stopPropagation(); } catch (e0) {}
        m37JumpFacility(bb[i].dataset.build);
      });
    }
    const rows = body.querySelectorAll('.rev-row');
    for (let i = 0; i < rows.length; i++) {
      rows[i].addEventListener('click', function (e) {
        try { if (e && e.target && e.target.closest && e.target.closest('[data-build]')) return; } catch (e0) {}
        const z = zoneById(rows[i].dataset.zone);
        if (z) {
          const cx = (z.x1 + z.x2) / 2, cy = (z.y1 + z.y2) / 2;
          try { if (view3d && view3d.focusTile) view3d.focusTile(cx, cy, 1.6); else centerOnTile(cx, cy); } catch (e1) {}
          showToast('📍 ' + z.name + '(으)로 이동');
        }
        closeModal();
      });
    }
  }
  try {
    openReviewsModal = function () {
      m37FacilityTick();
      let html = '';
      try { html = m37ReviewsModalHtml(); } catch (e1) { html = '<p>리뷰를 불러오지 못했어요.</p>'; }
      openModal('⭐ 리뷰 · 시설 의견 (' + (G.stats.reviewsTotal || 0) + ')', html, m37BindReviewsModal);
    };
  } catch (eOR) {}
  function m37ReviewCardSub() {
    try {
      const total = (G.stats && G.stats.reviewsTotal) || 0;
      let bad = 0;
      for (let i = 0; i < G.reviews.length; i++) { const r = G.reviews[i]; if (r.kind === 'facility' && r.mood === 'bad' && !r.converted) bad++; }
      return total + '개' + (bad ? ' · 불만 ' + bad : '');
    } catch (e) { return ((G && G.stats && G.stats.reviewsTotal) || 0) + '개'; }
  }
  function m37NextReviewGoal() {
    try {
      let latest = null;
      for (let i = G.reviews.length - 1; i >= 0; i--) {
        const r = G.reviews[i];
        if (r.kind === 'facility' && r.mood === 'bad' && !r.converted) { latest = r; break; }
      }
      if (!latest) return null;
      const f = m37FacByKey(latest.facility);
      if (!f || m37FacBuilt(f.key) || !m37FacUnlocked(f)) return null;
      return {
        key: 'm37review:' + f.key + ':' + G.reviews.length,
        msg: '⭐ 리뷰 해결: ' + f.name + ' 짓기',
        btn: f.emoji + ' 바로 짓기',
        run: function () { m37JumpFacility(f.key); }
      };
    } catch (e) { return null; }
  }

  /* ---------------- 4) HUD 틱: 첫 근무 성격 말풍선 · 시설 완성 감지 ---------------- */
  function m37OnHudTick() {
    try { m37FacilityTick(); } catch (e0) {}
    try {
      if (!G || !G.staff) return;
      for (let i = 0; i < G.staff.length; i++) {
        const s = G.staff[i];
        const p = m37PendingFirstWork[s.id];
        // 첫 근무 시작(작업 배정) 또는 합류 직후 첫 출근(3초 뒤)에 성격 말풍선을 딱 한 번
        if (p && (s.state === 'working' || G.gameTime >= p.dueAt)) {
          delete m37PendingFirstWork[s.id];
          s.bubble = p.line; s.bubbleT = 3.8;
        }
      }
    } catch (e1) {}
  }
  (function () {
    const prev = updateHud;
    updateHud = function () { prev(); try { m37OnHudTick(); } catch (e) {} };
  })();

  // 코어 훅 추가: 체크아웃 리뷰 저장 직후 (헤드리스에는 훅 없음)
  try { if (window.__HA_M34_H__) window.__HA_M34_H__.reviewAfter = m37ReviewAfter; } catch (eH37) {}

  try {
    window.__HA_M37__ = {
      ads: M37_ADS,
      openRecruit: m37OpenRecruit,
      board: function () { return m37AdBoard ? { cands: m37AdBoard.cands.slice(), nextFreeAt: m37AdBoard.nextFreeAt } : null; },
      drawAds: m37DrawAds,
      ensureAds: m37EnsureAds,
      freeLeft: m37AdFreeLeft,
      freeRefresh: m37AdFreeRefresh,
      paidRefresh: m37AdPaidRefresh,
      hire: m37HireAd,
      adCost: m37AdCost,
      adStats: m37AdStats,
      adRange: m37AdRange,
      adById: m37AdById,
      faceSvg: m37FaceSvg,
      openReveal: m37OpenReveal,
      facilities: function () {
        return M37_FACS.map(function (f) {
          return { key: f.key, name: f.name, zone: f.zone, built: m37FacBuilt(f.key), unlocked: m37FacUnlocked(f), complaints: m37FacComplainCount(f.key) };
        });
      },
      facBuilt: m37FacBuilt, facCount: m37FacilityCount, addFacilityReview: m37AddFacilityReview, reviewAfter: m37ReviewAfter,
      complain: function (key) { const f = m37FacByKey(key); return f ? m37AddFacilityReview(f, 'bad', null, null) : null; },
      praise: function (key) { const f = m37FacByKey(key); return f ? m37AddFacilityReview(f, 'good', null, null) : null; },
      facInfo: function (key) { const f = m37FacByKey(key); return f ? { key: f.key, name: f.name, zone: f.zone, item: f.item, hint: f.hint, complain: f.complain.slice(), praise: f.praise.slice() } : null; },
      facilityTick: m37FacilityTick, jumpFacility: m37JumpFacility, openReviews: function () { openReviewsModal(); },
      reviewsHtml: m37ReviewsModalHtml, reviewCardSub: m37ReviewCardSub, nextReviewGoal: m37NextReviewGoal,
      onFacilityBuilt: m37OnFacilityBuilt, zoneOrder: m37ZoneOrder, facItems: M37_FAC_ITEMS,
      hudTick: m37OnHudTick,
      pendingFirstWork: function () { return Object.keys(m37PendingFirstWork); },
      hiredAds: function () { return Object.keys(m37HiredAdIds); }
    };
  } catch (e37) {}
