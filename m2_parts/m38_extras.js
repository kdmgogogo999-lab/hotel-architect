
  /* ==================================================================
   * M3.8 — 가상 인재 시장 · 2스테이지 지점 간 직원 이적 ·
   *        수상 기록 · 테마 보너스 · 적자 경고 · 첫 5분 칭찬 단계
   *  (UI 블록 안에서만 실행 — verify_m1 헤드리스에는 영향 없음)
   * ================================================================== */

  /* ---------------- 1) 기본 값 · 수상 기록 ---------------- */
  const M38_AWARD_DEFS = [
    { key: 'first', icon: '🎁', title: '첫 상 수상', test: function (s, lv) { return (s.gifts || 0) >= 1; } },
    { key: 'gift5', icon: '🏅', title: '5회 상 수상', test: function (s, lv) { return (s.gifts || 0) >= 5; } },
    { key: 'lv3', icon: '🌟', title: 'Lv.3 달성', test: function (s, lv) { return lv >= 3; } },
    { key: 'lv5', icon: '💫', title: 'Lv.5 달성', test: function (s, lv) { return lv >= 5; } },
    { key: 'tip50', icon: '💰', title: '팁 50원 돌파', test: function (s, lv) { return (s.tips || 0) >= 50; } },
    { key: 'owner', icon: '👑', title: '사장 임명', test: function (s, lv) { return !!(G && G.ownerStaffId === s.id); } }
  ];
  function m38DefaultFa() {
    return { listed: [], hired: [], ledger: { earned: 0, spent: 0, sold: 0, bought: 0 } };
  }
  function m38DefaultBranch() {
    return { stage: 1, theme: null, name: '', from: '', transfersOut: 0, transfersIn: 0 };
  }
  function m38Fa() {
    if (!G) return m38DefaultFa();
    if (!G.fa || typeof G.fa !== 'object') G.fa = m38DefaultFa();
    if (!G.fa.listed) G.fa.listed = [];
    if (!G.fa.hired) G.fa.hired = [];
    if (!G.fa.ledger) G.fa.ledger = { earned: 0, spent: 0, sold: 0, bought: 0 };
    return G.fa;
  }
  function m38Branch() {
    if (!G) return m38DefaultBranch();
    if (!G.branch || typeof G.branch !== 'object') G.branch = m38DefaultBranch();
    if (!G.branch.stage) G.branch.stage = 1;
    return G.branch;
  }
  function m38Ui() {
    if (!G) return {};
    if (!G.m38ui || typeof G.m38ui !== 'object') G.m38ui = {};
    return G.m38ui;
  }
  function m38EnsureStaff38(s) {
    if (!s) return s;
    try { m34EnsureStaff(s); } catch (e0) {}
    if (!Array.isArray(s.awards)) s.awards = [];
    return s;
  }
  function m38SyncAwards(s) {
    if (!s) return [];
    m38EnsureStaff38(s);
    let lv = 1;
    try { lv = m34Level(s); } catch (e0) {}
    for (let i = 0; i < M38_AWARD_DEFS.length; i++) {
      const d = M38_AWARD_DEFS[i];
      let ok = false;
      try { ok = !!d.test(s, lv); } catch (e1) { ok = false; }
      if (!ok) continue;
      let has = false;
      for (let k = 0; k < s.awards.length; k++) if (s.awards[k] && s.awards[k].key === d.key) { has = true; break; }
      if (!has) s.awards.push({ key: d.key, icon: d.icon, title: d.title, day: (G && G.day) ? G.day : 1 });
    }
    return s.awards;
  }
  function m38AwardList(s) { m38SyncAwards(s); return s.awards.slice(); }
  function m38SyncAllAwards() {
    if (!G || !G.staff) return;
    for (let i = 0; i < G.staff.length; i++) m38SyncAwards(G.staff[i]);
  }
  (function m38WrapGiveReward() {
    try {
      const orig = m34GiveReward;
      m34GiveReward = function (s) {
        const r = orig(s);
        if (r) { try { m38SyncAwards(s); } catch (e0) {} }
        return r;
      };
    } catch (e) {}
  })();

  /* ---------------- 2) 저장 스냅샷에 인재·지점·수상 기록 포함 (A/B 체크섬 그대로) ---------------- */
  const m38OrigSnapshot = snapshot;
  snapshot = function () {
    const snap = m38OrigSnapshot();
    try {
      m38SyncAllAwards();
      if (G && snap) {
        if (snap.staff && G.staff) {
          for (let i = 0; i < snap.staff.length && i < G.staff.length; i++) {
            const src = G.staff[i];
            snap.staff[i].awards = (src.awards || []).map(function (a) { return { key: a.key, icon: a.icon, title: a.title, day: a.day }; });
            if (src.m38From) snap.staff[i].m38From = src.m38From;
          }
        }
        snap.m38 = { fa: m38Fa(), branch: m38Branch(), ui: m38Ui() };
      }
    } catch (e) {}
    return snap;
  };
  function m38AfterRestore(snap) {
    if (!G) return;
    const m = (snap && snap.m38) || {};
    G.fa = (m.fa && typeof m.fa === 'object') ? m.fa : m38DefaultFa();
    if (!G.fa.listed) G.fa.listed = [];
    if (!G.fa.hired) G.fa.hired = [];
    if (!G.fa.ledger) G.fa.ledger = { earned: 0, spent: 0, sold: 0, bought: 0 };
    G.branch = (m.branch && typeof m.branch === 'object') ? m.branch : m38DefaultBranch();
    if (!G.branch.stage) G.branch.stage = 1;
    /* M6.7.12 — 4성급 호텔 업그레이드 표시: 스냅샷 branch 에 없더라도 슬롯 메타에 있으면 이어받는다 */
    try { var as12 = (typeof m34ActiveSlot === 'function') ? m34ActiveSlot() : null; if (as12 && (as12.star4Upgraded || (m.branch && m.branch.star4Upgraded))) G.branch.star4Upgraded = true; } catch (eS4) {}
    G.m38ui = (m.ui && typeof m.ui === 'object') ? m.ui : {};
    const rawStaff = (snap && snap.staff) || [];
    for (let i = 0; i < G.staff.length; i++) {
      const src = rawStaff[i] || {};
      G.staff[i].awards = Array.isArray(src.awards) ? src.awards.slice() : [];
      if (src.m38From) G.staff[i].m38From = src.m38From;
      // M3.8 인건비 보정 마이그레이션: 저장된 일당을 현재 ROLE_INFO.wage 기준으로 맞춤
      try { if (ROLE_INFO[G.staff[i].role] && G.staff[i].skill) G.staff[i].wagePerDay = Math.round(ROLE_INFO[G.staff[i].role].wage * (0.8 + 0.08 * G.staff[i].skill)); } catch (eW) {}
      m38EnsureStaff38(G.staff[i]);
      m38SyncAwards(G.staff[i]);
    }
  }
  const m38OrigRestoreSnap = restoreSnap;
  restoreSnap = function (snap) {
    const ok = m38OrigRestoreSnap(snap);
    if (!ok) return ok;
    try { m38AfterRestore(snap); } catch (e) {}
    return ok;
  };

  /* ---------------- 3) 직원 가치 산정 (애칭·5대 스탯·레벨·수상 경력 기반) ---------------- */
  function m38StaffValue(s) {
    if (!s) return 0;
    m38EnsureStaff38(s);
    let lv = 1;
    try { lv = m34Level(s); } catch (e0) {}
    const st = s.stats || {};
    const primary = M34_ROLE_PRIMARY[s.role] || 'kind';
    let statSum = 0;
    for (let i = 0; i < M34_STAT_KEYS.length; i++) {
      const k = M34_STAT_KEYS[i];
      statSum += (st[k] || 0) * (k === primary ? 1.4 : 0.7);
    }
    const awards = m38SyncAwards(s);
    const hire = (ROLE_INFO[s.role] && ROLE_INFO[s.role].hire) || 160;
    const raw = hire * 0.6 + statSum * 1.2 + (s.skill || 2) * 30 + (lv - 1) * 70 +
      (s.gifts || 0) * 30 + Math.min(120, (s.tips || 0) * 1.2) + awards.length * 40 + ((s.nick && String(s.nick).trim()) ? 25 : 0);
    return Math.max(120, Math.round(raw / 10) * 10);
  }
  const M38_BUYERS = ['몽글 비치 호텔', '구름 위 호텔', '달빛 스카이 호텔', '솜사탕 리조트', '별빛 한옥 스테이', '무지개 시티 호텔'];
  function m38OfferFor(s) {
    const v = m38StaffValue(s);
    const h = parseInt(hashStr(String(s.id) + ':' + ((G && G.day) || 1) + ':offer'), 16) || 0;
    const f = 0.85 + (h % 31) / 100; // 0.85 ~ 1.15
    return Math.round(v * f / 10) * 10;
  }
  function m38OfferHotel(s) {
    const h = parseInt(hashStr(String(s.id) + ':' + ((G && G.day) || 1) + ':buyer'), 16) || 0;
    return M38_BUYERS[h % M38_BUYERS.length];
  }
  function m38ListingPrice(s) {
    return Math.round(m38StaffValue(s) * 1.15 / 10) * 10;
  }

  /* ---------------- 4) 인재 매각 · 등록 · 스카우트 ---------------- */
  function m38SellGuard() {
    if (!G || !G.staff || G.staff.length <= 1) {
      try { showToast('👥 직원이 마지막 1명 남으면 매각할 수 없어요'); } catch (e) {}
      return false;
    }
    return true;
  }
  function m38CleanListed() {
    const fa = m38Fa();
    for (let i = fa.listed.length - 1; i >= 0; i--) {
      const L = fa.listed[i];
      if (!L || !G.staff.some(function (x) { return x.id === L.staffId; })) fa.listed.splice(i, 1);
    }
  }
  function m38SellStaff(staffId, price, via) {
    if (!G || !G.staff) return { ok: false, reason: 'no_game' };
    const idx = G.staff.findIndex(function (x) { return x.id === staffId; });
    if (idx === -1) return { ok: false, reason: 'not_found' };
    if (G.staff.length <= 1) { m38SellGuard(); return { ok: false, reason: 'last_staff' }; }
    const s = G.staff[idx];
    const nm = m34StaffLabel(s);
    const lv = m34Level(s);
    if (s.jobId) {
      const j = jobById(s.jobId);
      if (j) { j.assignedStaffId = null; if (j.state === 'assigned' || j.state === 'working') { j.state = 'queued'; j.progress = 0; } }
    }
    if (G.ownerStaffId === s.id) G.ownerStaffId = null;
    G.staff.splice(idx, 1);
    G.hireCounts[s.role] = Math.max(0, (G.hireCounts[s.role] || 1) - 1);
    const amt = Math.max(0, Math.round(price));
    G.cash += amt;
    const fa = m38Fa();
    fa.ledger.earned = (fa.ledger.earned || 0) + amt;
    fa.ledger.sold = (fa.ledger.sold || 0) + 1;
    fa.listed = fa.listed.filter(function (L) { return L.staffId !== staffId; });
    saveState(true);
    try { updateHud(); } catch (eH) {}
    try {
      showToast('🤝 ' + nm + '을(를) ' + amt.toLocaleString() + '원에 ' + (via === 'listing' ? '인재 시장에서 ' : '') + '매각했어요!');
      AudioFX.play('ding');
    } catch (eA) {}
    try { window.__HA_M38_LAST_SALE__ = { staffId: staffId, name: s.name, nick: s.nick || '', price: amt, via: via || 'instant', level: lv }; } catch (e1) {}
    return { ok: true, staffId: staffId, price: amt, name: s.name, nick: s.nick || '', level: lv, awards: (s.awards || []).length, via: via || 'instant' };
  }
  function m38ListStaff(staffId) {
    if (!m38SellGuard()) return null;
    const s = G.staff.find(function (x) { return x.id === staffId; });
    if (!s) return null;
    const fa = m38Fa();
    for (let i = 0; i < fa.listed.length; i++) if (fa.listed[i].staffId === staffId) { try { showToast('📋 이미 인재 시장에 등록된 직원이에요'); } catch (e0) {} return fa.listed[i].price; }
    if (fa.listed.length >= 5) { try { showToast('📋 인재 등록은 최대 5명까지'); } catch (e1) {} return null; }
    const price = m38ListingPrice(s);
    fa.listed.push({ staffId: staffId, price: price, day: G.day });
    saveState(true);
    try { showToast('📋 ' + m34StaffLabel(s) + ' 인재 등록 — 희망가 ' + price.toLocaleString() + '원'); } catch (e2) {}
    try { window.__HA_M38_LAST_LIST__ = { staffId: staffId, price: price }; } catch (e3) {}
    return price;
  }
  function m38UnlistStaff(staffId) {
    const fa = m38Fa();
    const n0 = fa.listed.length;
    fa.listed = fa.listed.filter(function (L) { return L.staffId !== staffId; });
    if (fa.listed.length !== n0) { saveState(true); try { showToast('📋 인재 등록을 취소했어요'); } catch (e) {} return true; }
    return false;
  }
  function m38ScoutPrice(role, star) {
    const hire = (ROLE_INFO[role] && ROLE_INFO[role].hire) || 170;
    return Math.round((hire * (1.0 + 0.55 * star) + star * star * 20) / 10) * 10;
  }
  function m38ProfileFor(seedStr) {
    const n = parseInt(hashStr(seedStr), 16) || 0;
    const skins = ['#ffe2c6', '#f7d2b4', '#e9bf9a', '#ffe9d6'];
    const hairs = ['#3b2a22', '#6b4423', '#2e3a4d', '#8f5d38', '#4f334a', '#c9a56a'];
    const styles = ['short', 'bun', 'bob', 'spiky'];
    return { skin: skins[n % skins.length], hair: hairs[(n >> 3) % hairs.length], style: styles[(n >> 5) % styles.length], trait: '' };
  }
  let m38BoardCache = null;
  function m38GenBoard(slotId, day, hiredIds) {
    let seed = (parseInt(hashStr(slotId + '|' + day + '|m38fa'), 16) || 1) >>> 0;
    function nr() { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; }
    const jobs = ['요리사', '청소부', '프론트', '벨보이', '바리스타', '수영장 안전요원'];
    const order = [0, 1, 2, 3, 4, 5];
    for (let i = order.length - 1; i > 0; i--) { const j = Math.floor(nr() * (i + 1)); const t = order[i]; order[i] = order[j]; order[j] = t; }
    const list = [];
    for (let n = 0; n < 3; n++) {
      const job = jobs[order[n]];
      let ad0 = null;
      for (let i = 0; i < M37_ADS.length; i++) if (M37_ADS[i].job === job) { ad0 = M37_ADS[i]; break; }
      if (!ad0) continue;
      const role = ad0.role;
      const r = nr();
      const star = r < 0.5 ? 3 : (r < 0.85 ? 4 : 5);
      let ad = ad0;
      for (let i = 0; i < M37_ADS.length; i++) if (M37_ADS[i].job === job && M37_ADS[i].star === star) { ad = M37_ADS[i]; break; }
      const id = 'fa_' + day + '_' + n + '_' + ad.id;
      if (hiredIds && hiredIds.indexOf(id) !== -1) continue;
      const name = STAFF_NAMES[Math.floor(nr() * STAFF_NAMES.length) % STAFF_NAMES.length];
      const stats = m37AdStats(ad);
      list.push({
        id: id, adId: ad.id, job: job, role: role, star: star, name: name,
        head: ad.head, line: ad.line, nick: M37_STAR_NICK[star] || '경력자',
        stats: stats, price: m38ScoutPrice(role, star),
        wagePerDay: Math.round(ROLE_INFO[role].wage * (0.8 + 0.08 * star)),
        xp: (star - 1) * 40, profile: m38ProfileFor(slotId + '|' + id)
      });
    }
    return list;
  }
  function m38FaBoard() {
    const slot = (typeof m34ActiveSlot === 'function') ? m34ActiveSlot() : null;
    const sid = slot ? slot.id : 'noslot';
    const key = sid + '|' + G.day;
    if (m38BoardCache && m38BoardCache.key === key) return m38BoardCache.list;
    const list = m38GenBoard(sid, G.day, m38Fa().hired);
    m38BoardCache = { key: key, list: list };
    return list;
  }
  function m38Scout(candId) {
    if (!G) return { ok: false, reason: 'no_game' };
    const list = m38FaBoard();
    let c = null, ci = -1;
    for (let i = 0; i < list.length; i++) if (list[i].id === candId) { c = list[i]; ci = i; break; }
    if (!c) return { ok: false, reason: 'no_candidate' };
    if (G.cash < c.price) { try { showToast('💰 코인이 부족해요 (스카우트 ' + c.price.toLocaleString() + '원)'); } catch (e0) {} return { ok: false, reason: 'no_cash' }; }
    if (G.staff.length >= 30) { try { showToast('👥 직원은 최대 30명까지'); } catch (e1) {} return { ok: false, reason: 'full' }; }
    G.cash -= c.price;
    G.daily.recruit = (G.daily.recruit || 0) + c.price;
    G.hireCounts[c.role] = (G.hireCounts[c.role] || 0) + 1;
    const s = createStaff(c.role, { skill: c.star, silent: true });
    m34EnsureStaff(s);
    s.skill = c.star;
    s.stats = JSON.parse(JSON.stringify(c.stats));
    s.wagePerDay = c.wagePerDay;
    s.nick = c.nick;
    s.xp = c.xp;
    s.appliedLv = m34Level(s);   // M4.5 — 스카우트 후보의 별★ 스탯에 레벨업 스탯이 이중 가산되지 않게 기준 레벨 기록
    s.gifts = 0;
    s.tips = 0;
    s.profile = JSON.parse(JSON.stringify(c.profile));
    s.m38From = { fa: true, star: c.star, job: c.job, head: c.head };
    s.awards = [];
    m38SyncAwards(s);
    s.bubble = (ROLE_INFO[c.role].emoji + ' ' + c.job + ' 출신 ' + c.name + ', 합격입니다!');
    s.bubbleT = 3.5;
    const fa = m38Fa();
    fa.hired.push(c.id);
    fa.ledger.spent = (fa.ledger.spent || 0) + c.price;
    fa.ledger.bought = (fa.ledger.bought || 0) + 1;
    if (ci !== -1) list.splice(ci, 1);
    saveState(true);
    try { updateHud(); } catch (eH) {}
    try {
      showToast('🤝 ' + c.nick + ' ' + c.name + ' (' + c.job + ' 출신 ' + c.star + '★) 영입! Lv.' + m34Level(s));
      AudioFX.play('fanfare');
    } catch (eA) {}
    try { window.__HA_M38_LAST_SCOUT__ = { staffId: s.id, candId: c.id, price: c.price, name: s.name, nick: s.nick, level: m34Level(s) }; } catch (e2) {}
    return { ok: true, staffId: s.id, candId: c.id, price: c.price, name: s.name, nick: s.nick, level: m34Level(s) };
  }
  function m38OnDayRoll() {
    try {
      const fa = m38Fa();
      if (!fa.listed.length) return;
      for (let i = fa.listed.length - 1; i >= 0; i--) {
        const L = fa.listed[i];
        const s = G.staff.find(function (x) { return x.id === L.staffId; });
        if (!s) { fa.listed.splice(i, 1); continue; }
        if (G.staff.length <= 1) continue;
        if (rng() < 0.45) {
          m38SellStaff(L.staffId, L.price, 'listing');
          fa.listed.splice(i, 1);
        }
      }
    } catch (e) {}
  }
  (function m38WrapRollDay() {
    try {
      const orig = rollDay;
      rollDay = function () {
        const r = orig();
        try { m38OnDayRoll(); } catch (e) {}
        try { m38DeficitWarn(); } catch (e2) {}
        return r;
      };
    } catch (e) {}
  })();

  /* ---------------- 5) 2스테이지 지점 이적 ---------------- */
  const M38_THEMES = [
    { key: 'city',   emoji: '🏙️', name: '몽글 시티 호텔',   bonus: '객실 요금 +5%',                desc: '도심 한복판, 객실 수입이 5% 올라요.' },
    { key: 'resort', emoji: '🏖️', name: '몽글 비치 리조트', bonus: '식당·바·스파·헬스장 이용료 +8%', desc: '바다 앞 리조트, 시설 이용료가 8% 올라요.' },
    { key: 'hanok',  emoji: '🏯', name: '몽글 한옥 스테이', bonus: '시작 자금 +600원 · 직원 작업 속도 +8%', desc: '고즈넉한 한옥, 직원들이 8% 더 빠르게 일해요.' }
  ];
  const M38_THEME_BY_KEY = {};
  for (let i = 0; i < M38_THEMES.length; i++) M38_THEME_BY_KEY[M38_THEMES[i].key] = M38_THEMES[i];
  function m38ThemeOf(branch) {
    if (!branch || !branch.theme) return null;
    return M38_THEME_BY_KEY[branch.theme] || null;
  }
  function m38BranchProgress() {
    const gc = (G && G.goals && G.goals.completed) || 0;
    const rev = (G && G.stats && G.stats.totalRevenue) || 0;
    return { goals: gc, goalsNeed: 2, revenue: Math.round(rev), revenueNeed: 5000 };
  }
  function m38BranchUnlocked() {
    const p = m38BranchProgress();
    return p.goals >= p.goalsNeed || p.revenue >= p.revenueNeed;
  }
  function m38ReadSlotSnap(slotId) {
    let slot = null;
    try { slot = m34SlotById(slotId); } catch (e0) {}
    if (!slot || !slot.buf) return null;
    const order = slot.buf === 'A' ? ['A', 'B'] : ['B', 'A'];
    for (let i = 0; i < order.length; i++) {
      const r = m34ReadSlotBuf(slotId, order[i]);
      if (r && r.snap) return r.snap;
    }
    return null;
  }
  function m38WriteSlotSnap(slotId, snap) {
    if (!m34V4) m34V4 = m34V4Load();
    const slot = m34SlotById(slotId);
    if (!slot || !snap) return false;
    try {
      const body = JSON.stringify(snap);
      const sum = hashStr(body);
      const cur = slot.buf === 'A' ? 'A' : (slot.buf === 'B' ? 'B' : null);
      const next = cur === 'A' ? 'B' : 'A';
      const rec = JSON.stringify({ schema: 4, slotId: slotId, revision: (slot.revision || 0) + 1, savedAt: Date.now(), state: body, checksum: sum });
      if (!storageSet(m34SlotKey(slotId, next), rec)) return false;
      const back = storageGet(m34SlotKey(slotId, next));
      if (!back) return false;
      const bj = JSON.parse(back);
      if (!bj || typeof bj.state !== 'string' || hashStr(bj.state) !== sum) return false;
      const parsed = JSON.parse(bj.state);
      if (!parsed || parsed.day !== snap.day || (parsed.staff || []).length !== (snap.staff || []).length) return false;
      slot.buf = next; slot.revision = (slot.revision || 0) + 1; slot.updatedAt = Date.now();
      slot.summary = { day: snap.day || 1, cash: Math.round(snap.cash || 0) };
      m34V4Persist();
      return true;
    } catch (e) { return false; }
  }
  /* M6.7.12 — 4성급 호텔(지점 이적 업그레이드) 상수·판정 */
  const M38_STAR4_COST = 50000;
  function m38Star4Snap(snap) { try { return !!(snap && snap.m38 && snap.m38.branch && snap.m38.branch.star4Upgraded); } catch (e0) { return false; } }
  function m38Star4Slot(slot) { try { return !!(slot && slot.star4Upgraded); } catch (e0) { return false; } }
  function m38ActiveStar4() { try { return !!(G && G.branch && G.branch.star4Upgraded) || m38Star4Slot(m34ActiveSlot()); } catch (e0) { return false; } }
  function m38BranchTargets() {
    const out = [];
    const active = m34ActiveSlot();
    const alive = m34SlotsAlive();
    for (let i = 0; i < alive.length; i++) {
      const sl = alive[i];
      if (active && sl.id === active.id) continue;
      const snap = m38ReadSlotSnap(sl.id);
      let stage = 1, theme = null, day = 0, cash = 0, staffN = 0, hasSave = false, star4 = m38Star4Slot(sl);
      if (snap) {
        hasSave = true;
        const b = (snap.m38 && snap.m38.branch) || null;
        if (b && b.stage) stage = b.stage;
        if (b && b.theme) theme = b.theme;
        if (m38Star4Snap(snap)) star4 = true;
        day = snap.day || 1;
        cash = Math.round(snap.cash || 0);
        staffN = (snap.staff || []).length;
      }
      out.push({ id: sl.id, name: sl.name, stage: stage, theme: theme, day: day, cash: cash, staff: staffN, hasSave: hasSave, star4: star4 });
    }
    return out;
  }
  function m38StaffCloneForTransfer(s, newId) {
    m38EnsureStaff38(s);
    m38SyncAwards(s);
    return {
      id: newId, role: s.role, name: s.name, skill: s.skill, wagePerDay: s.wagePerDay, hiredDay: s.hiredDay || 1,
      x: 0, y: 0, profile: s.profile ? JSON.parse(JSON.stringify(s.profile)) : null,
      nick: s.nick || '', xp: s.xp || 0, gifts: s.gifts || 0, tips: s.tips || 0,
      appliedLv: (typeof s.appliedLv === 'number' ? s.appliedLv : m34Level(s)),
      stats: s.stats ? JSON.parse(JSON.stringify(s.stats)) : null, moraleUntil: 0,
      awards: (s.awards || []).map(function (a) { return { key: a.key, icon: a.icon, title: a.title, day: a.day }; }),
      m38From: s.m38From ? JSON.parse(JSON.stringify(s.m38From)) : null
    };
  }
  function m38MakeBranchBaseSnap(themeKey, branchName, sourceName) {
    const th = M38_THEME_BY_KEY[themeKey] || M38_THEMES[0];
    const curSnap = snapshot();
    try {
      newGoshiwonGame();
      G.tutDone = true;
      G.branch = { stage: 2, theme: th.key, name: branchName, from: sourceName || '', transfersOut: 0, transfersIn: 0 };
      G.fa = m38DefaultFa();
      G.m38ui = { previewed: true };
      if (th.key === 'hanok') G.cash += 600;
      return snapshot();
    } finally {
      restoreSnap(curSnap);
    }
  }
  function m38CreateBranchSlot(themeKey, name) {
    if (!m34V4) m34V4 = m34V4Load();
    const alive = m34SlotsAlive();
    if (alive.length >= 10) { try { showToast('🏨 호텔은 최대 10개까지 만들 수 있어요'); } catch (e0) {} return null; }
    const th = M38_THEME_BY_KEY[themeKey] || M38_THEMES[0];
    let nm = String(name || '').trim().slice(0, 24);
    if (!nm) nm = th.name;
    const nk = m34NameKey(nm);
    for (let i = 0; i < alive.length; i++) if (m34NameKey(alive[i].name) === nk) { try { showToast('같은 이름의 호텔이 이미 있어요'); } catch (e1) {} return null; }
    const active = m34ActiveSlot();
    const srcName = active ? active.name : '';
    const snap = m38MakeBranchBaseSnap(th.key, nm, srcName);
    const id = m34Uuid();
    const now = Date.now();
    const slot = { id: id, name: nm, nameKey: nk, createdAt: now, updatedAt: now, deletedAt: null, buf: null, revision: 0, summary: null };
    m34V4.slots.push(slot);
    if (!m38WriteSlotSnap(id, snap)) {
      try { m34V4.slots.pop(); m34V4Persist(); } catch (e2) {}
      try { showToast('제2지점을 만드는 중 문제가 생겼어요'); } catch (e3) {}
      return null;
    }
    try { window.__HA_M38_LAST_BRANCH_CREATE__ = { slotId: id, name: nm, theme: th.key }; } catch (e4) {}
    return slot;
  }
  function m38TransferStaff(staffId, targetSlotId) {
    if (!G || !G.staff) return { ok: false, reason: 'no_game' };
    const idx = G.staff.findIndex(function (x) { return x.id === staffId; });
    if (idx === -1) return { ok: false, reason: 'staff_not_found' };
    const s = G.staff[idx];
    m38EnsureStaff38(s); m38SyncAwards(s);
    const active = m34ActiveSlot();
    if (!active) return { ok: false, reason: 'no_active_slot' };
    const target = m34SlotById(targetSlotId);
    if (!target) return { ok: false, reason: 'no_target' };
    if (target.id === active.id) return { ok: false, reason: 'same_slot' };
    const tsnap = m38ReadSlotSnap(target.id);
    if (!tsnap) return { ok: false, reason: 'no_target_save' };
    if (!tsnap.m38 || typeof tsnap.m38 !== 'object') tsnap.m38 = {};
    if (!tsnap.m38.branch || typeof tsnap.m38.branch !== 'object') tsnap.m38.branch = { stage: 1, theme: null, name: target.name || '', from: active.name || '', transfersOut: 0, transfersIn: 0 };
    if (!Array.isArray(tsnap.staff)) tsnap.staff = [];
    /* M6.7.12 — 아직 4성급이 아닌 대상 호텔을 처음 4성급으로 열 때만 50,000원 (이미 4성급이면 추가 차감 0) */
    const needUpgrade = !(m38Star4Snap(tsnap) || m38Star4Slot(target));
    const cashNow = Math.floor(Number(G.cash) || 0);
    if (needUpgrade && !(cashNow >= M38_STAR4_COST)) {
      return { ok: false, reason: 'need_cash', need: M38_STAR4_COST, cash: Math.max(0, cashNow), short: Math.max(0, M38_STAR4_COST - Math.max(0, cashNow)) };
    }
    tsnap.seq = (tsnap.seq || 0) + 1;
    let newId = 's_' + tsnap.seq;
    while (tsnap.staff.some(function (x) { return x.id === newId; })) { tsnap.seq++; newId = 's_' + tsnap.seq; }
    const clone = m38StaffCloneForTransfer(s, newId);
    const entry = tsnap.entry || { x: 7, y: 15 };
    clone.x = entry.x; clone.y = Math.max(0, entry.y - 1);
    tsnap.staff.push(clone);
    tsnap.m38.branch.transfersIn = (tsnap.m38.branch.transfersIn || 0) + 1;
    if (needUpgrade) { tsnap.m38.branch.star4Upgraded = true; tsnap.m38.branch.star4At = Date.now(); }
    const prevStar4 = !!target.star4Upgraded, prevStar4At = target.star4At;
    if (needUpgrade) { target.star4Upgraded = true; target.star4At = Date.now(); }
    if (!m38WriteSlotSnap(target.id, tsnap)) {
      if (needUpgrade) { target.star4Upgraded = prevStar4; if (prevStar4At === undefined) delete target.star4At; else target.star4At = prevStar4At; }
      return { ok: false, reason: 'write_failed' };
    }
    const back = m38ReadSlotSnap(target.id);
    const found = back ? back.staff.filter(function (x) { return x.id === clone.id && x.nick === clone.nick && x.xp === clone.xp && JSON.stringify(x.stats) === JSON.stringify(clone.stats) && JSON.stringify(x.awards) === JSON.stringify(clone.awards); }) : [];
    if (found.length !== 1) return { ok: false, reason: 'verify_failed' };
    if (s.jobId) {
      const j = jobById(s.jobId);
      if (j) { j.assignedStaffId = null; if (j.state === 'assigned' || j.state === 'working') { j.state = 'queued'; j.progress = 0; } }
    }
    if (G.ownerStaffId === s.id) G.ownerStaffId = null;
    G.staff.splice(idx, 1);
    G.hireCounts[s.role] = Math.max(0, (G.hireCounts[s.role] || 1) - 1);
    m38Branch().transfersOut = (m38Branch().transfersOut || 0) + 1;
    m38Fa().listed = m38Fa().listed.filter(function (L) { return L.staffId !== staffId; });
    /* M6.7.12 — 첫 4성급 오픈 비용은 원자적 1회 차감(음수 불가 · 차감 후 출발 호텔 저장) */
    let paid = 0;
    if (needUpgrade) {
      paid = Math.min(M38_STAR4_COST, Math.max(0, cashNow));
      G.cash = Math.max(0, Math.round((G.cash - paid) * 100) / 100);
      try { if (G.daily) G.daily.capex = (G.daily.capex || 0) + paid; } catch (eCapex) {}
    }
    saveState(true);
    let srcGone = false;
    try {
      const aslot = m34ActiveSlot();
      const sr = aslot ? m34ReadSlotBuf(aslot.id, aslot.buf) : null;
      srcGone = !!(sr && !(sr.snap.staff || []).some(function (x) { return x.id === s.id; }));
    } catch (e0) {}
    try { updateHud(); } catch (eH) {}
    const res = { ok: true, staffId: s.id, newId: clone.id, targetId: target.id, targetName: target.name, name: s.name, nick: s.nick || '', level: m34Level(s), awards: (clone.awards || []).length, verifiedSourceGone: srcGone, verifiedTargetHas: true, star4: !!(m38Star4Snap(back) || m38Star4Slot(target)), upgraded: needUpgrade, cost: paid, cashAfter: Math.floor(Number(G.cash) || 0) };
    try { window.__HA_M38_LAST_TRANSFER__ = res; } catch (e1) {}
    try { showToast(needUpgrade ? ('✈️ ' + m34StaffLabel(s) + '을(를) 「' + target.name + '」로 이적! ★★★★ 4성급 호텔 오픈 (−' + paid.toLocaleString() + '원)') : ('✈️ ' + m34StaffLabel(s) + '을(를) 「' + target.name + '」로 이적! 스탯·애칭·레벨·수상 그대로')); AudioFX.play('fanfare'); } catch (eA) {}
    return res;
  }

  /* ---------------- 6) 2스테이지 테마 보너스 ---------------- */
  (function m38WrapTheme() {
    try {
      const origRoomRate = roomRate;
      roomRate = function (zone) {
        let v = origRoomRate(zone);
        try { const b = G && G.branch; if (b && b.stage === 2 && b.theme === 'city') v = Math.round(v * 1.05); } catch (e) {}
        return v;
      };
      const origServiceFee = serviceFee;
      serviceFee = function (zone, def) {
        let v = origServiceFee(zone, def);
        try { const b = G && G.branch; if (b && b.stage === 2 && b.theme === 'resort') v = Math.round(v * 1.08); } catch (e) {}
        return v;
      };
      function m38StaffSpeed(s, j) {
        let f = 1;
        try { f = m34StaffSpeed(s, j); } catch (e0) { f = 1; }
        try { const b = G && G.branch; if (b && b.stage === 2 && b.theme === 'hanok') f = f * 1.08; } catch (e1) {}
        return f;
      }
      if (window.__HA_M34_H__) window.__HA_M34_H__.staffSpeed = m38StaffSpeed;
    } catch (e) {}
  })();

  /* ---------------- 7) 적자 경고 (운영비 역전 안내) ---------------- */
  function m38DeficitStreak() {
    try {
      if (!G || !G.history || G.history.length < 3) return 0;
      let n = 0;
      for (let i = G.history.length - 1; i >= 0 && i >= G.history.length - 6; i--) {
        if (G.history[i].net < 0) n++; else break;
      }
      return n;
    } catch (e) { return 0; }
  }
  function m38DeficitWarn() {
    const n = m38DeficitStreak();
    if (n < 3) return false;
    setTimeout(function () {
      try { showToast('⚠️ ' + n + '일 연속 적자 — 일당·유지비가 수입보다 커요. 직원을 정리(인재 매각)하거나 객실을 늘려보세요'); } catch (e) {}
    }, 2300);
    return true;
  }
  (function m38WrapDailyModal() {
    try {
      const orig = openDailyModal;
      openDailyModal = function () {
        orig();
        try {
          if (!G || !G.lastReport) return;
          const r = G.lastReport;
          const body = document.getElementById('modalBody');
          if (!body) return;
          const st = m38DeficitStreak();
          let extra = '';
          if (r.net < 0) {
            extra += '<div class="m38-warn">⚠️ <b>운영비 역전:</b> 수입 ' + Math.round(r.revTotal).toLocaleString() + '원보다 지출 ' + Math.round(r.expTotal).toLocaleString() + '원(인건비 ' + Math.round(r.wages).toLocaleString() + '원)이 커서 <b>' + Math.round(Math.abs(r.net)).toLocaleString() + '원 적자</b>예요.<br><small>직원 수를 줄이거나(해고·인재 매각) 객실·시설을 늘려 수입을 키워보세요.' + (st >= 2 ? ' (' + st + '일 연속 적자)' : '') + '</small></div>';
          } else {
            extra += '<div class="m38-ok">✅ 이번 정산은 흑자예요 (순이익 +' + Math.round(r.net).toLocaleString() + '원).</div>';
          }
          body.innerHTML += extra;
        } catch (e) {}
      };
    } catch (e) {}
  })();

  /* ---------------- 8) 첫 5분 감정 곡선: 직원 칭찬·애칭 단계 끼워넣기 ---------------- */
  function m38PraiseDone() {
    if (!G || !G.staff) return false;
    for (let i = 0; i < G.staff.length; i++) {
      const s = G.staff[i];
      if ((s.gifts || 0) > 0) return true;
      if (s.nick && String(s.nick).trim()) return true;
    }
    return false;
  }
  function m38OpenPraiseCard() {
    try {
      if (!G || !G.staff || !G.staff.length) return;
      let s = null;
      for (let i = 0; i < G.staff.length; i++) { if (G.staff[i].role === 'reception') { s = G.staff[i]; break; } }
      if (!s) s = G.staff[0];
      showToast('🎁 직원 카드에서 애칭을 짓거나 [상 주기]를 한 번 눌러줘요');
      m34OpenStaffCard(s);
    } catch (e) {}
  }
  (function m38WrapTutorial() {
    try {
      if (typeof g32TutorialStep !== 'function' || typeof runGoshiwonStep !== 'function') return;
      const origStep = g32TutorialStep;
      g32TutorialStep = function () {
        const st = origStep();
        if (!st) return st;
        if (st.n === 5) {
          if (!m38PraiseDone()) return { n: 5, msg: '5/6 · 🎁 직원에게 칭찬(상) 주거나 애칭 지어주기', btn: '직원 카드', act: 'praise' };
          return { n: 6, msg: '6/6 · 👷 인부·수리공 한 명 더 고용', btn: st.btn, act: st.act };
        }
        return { n: st.n, msg: String(st.msg || '').replace(/^(\d)\/5/, '$1/6'), btn: st.btn, act: st.act, ex: st.ex };
      };
      const origRun = runGoshiwonStep;
      runGoshiwonStep = function () {
        let st = null;
        try { st = g32TutorialStep(); } catch (e0) { st = null; }
        if (!st) { try { st = guideCurStep; } catch (e1) { st = null; } }
        if (st && st.act === 'praise') { m38OpenPraiseCard(); return; }
        return origRun();
      };
    } catch (e) {}
  })();
  function m38OnHudTick() {
    try { m38SyncAllAwards(); } catch (e0) {}
    try {
      if (!G || G.startMode !== 'goshiwon' || !G.tutDone) return;
      const ui = m38Ui();
      if (ui.previewed) return;
      ui.previewed = true;
      let ng = null;
      try { if (typeof m35NextGoal === 'function') ng = m35NextGoal(); } catch (e1) { ng = null; }
      if (ng) {
        const txt = String(ng.msg || '').replace(/^[^\s]+\s/, '');
        setTimeout(function () { try { showToast('🎯 다음 목표: ' + txt); } catch (e2) {} }, 2600);
      }
      try { saveState(); } catch (e3) {}
    } catch (e) {}
  }
  (function m38WrapHud() {
    try {
      const prev = updateHud;
      updateHud = function () { prev(); try { m38OnHudTick(); } catch (e) {} };
    } catch (e) {}
  })();

  /* ---------------- 9) 인트로 호텔 목록에 2스테이지 뱃지 ---------------- */
  (function m38WrapIntro() {
    try {
      const origRenderIntro = m34RenderIntro;
      m34RenderIntro = function () {
        origRenderIntro();
        try {
          const list = document.getElementById('m34SlotList');
          if (!list || !list.querySelectorAll) return;
          const rows = list.querySelectorAll('.m34-slot[data-slot]');
          for (let i = 0; i < rows.length; i++) {
            const sid = rows[i].dataset ? rows[i].dataset.slot : rows[i].getAttribute('data-slot');
            const snap = m38ReadSlotSnap(sid);
            const sl = m34SlotById(sid);
            if (m38Star4Snap(snap) || m38Star4Slot(sl)) {
              const badge = document.createElement('span');
              badge.className = 'm38-slot-star4';
              badge.textContent = '★★★★ 4성급';
              const main = rows[i].querySelector('.m34-slot-main');
              if (main) main.appendChild(badge);
            }
          }
        } catch (e1) {}
      };
    } catch (e) {}
  })();
  (function m38BindIntroBranch() {
    try {
      const btn = document.getElementById('m38IntroBranchBtn');
      if (btn && btn.addEventListener) btn.addEventListener('click', function () {
        try { m34EnterGame(); } catch (e0) {}
        setTimeout(function () { try { m38OpenBranch(); } catch (e1) {} }, 120);
      });
    } catch (e) {}
  })();

  /* ---------------- 10) UI: 인재 시장 모달 ---------------- */
  function m38StatChipsHtml(stats) {
    let h = '';
    for (let i = 0; i < M34_STAT_KEYS.length; i++) {
      const k = M34_STAT_KEYS[i];
      h += '<span class="m38-st">' + M34_STAT_EMOJI[k] + M34_STAT_LABEL[k] + ' <b>' + (stats ? (stats[k] || 0) : 0) + '</b></span>';
    }
    return h;
  }
  function m38Stars(star) { return '★'.repeat(star) + '☆'.repeat(5 - star); }
  function m38AwardsHtml(s) {
    const aw = m38AwardList(s);
    if (!aw.length) return '<span class="m38-aw-none">수상 없음</span>';
    return aw.map(function (a) { return '<span class="m38-aw">' + a.icon + ' ' + esc(a.title) + '</span>'; }).join('');
  }
  function m38FaModalHtml() {
    m38CleanListed();
    const fa = m38Fa();
    let html = '';
    html += '<div class="m38-fa-top">' +
      '<span class="m38-chip">💰 ' + Math.round(G.cash).toLocaleString() + '원</span>' +
      '<span class="m38-chip">🤝 매각 누적 ' + (fa.ledger.earned || 0).toLocaleString() + '원</span>' +
      '<span class="m38-chip">🕵️ 스카우트 ' + (fa.ledger.bought || 0) + '명</span>' +
      '<span class="m38-chip">👥 직원 ' + G.staff.length + '명</span></div>';

    // A) 스카우트 후보
    const board = m38FaBoard();
    html += '<div class="m38-sec-title">🏨 인재 시장 — 경력직 스타 스카우트 <small>매일 새 후보 · 3~5★</small></div>';
    if (!board.length) html += '<p class="m38-empty">오늘은 새 후보가 없어요. 내일 다시 확인해요.</p>';
    html += '<div class="m38-scout-list">';
    for (let i = 0; i < board.length; i++) {
      const c = board[i];
      const can = G.cash >= c.price;
      /* M6.6.1 [동명님 #15197] — 인재 시장 카드 대수술: 고퀄 초상화 + 이름 ★등급 + 핵심 스탯 1~2개 · 일당 + [스카우트 가격] */
      let _card661 = '';
      try { if (window.__HA_M661__ && typeof window.__HA_M661__.scoutCardHtml === 'function') _card661 = window.__HA_M661__.scoutCardHtml(c, can); } catch (e661) { _card661 = ''; }
      if (_card661) { html += _card661; continue; }
      html += '<div class="m38-scout-card" data-cand="' + esc(c.id) + '">' +
        '<div class="m38-scout-face">' + m37FaceSvg(c.profile, 42) + '</div>' +
        '<div class="m38-scout-main">' +
          '<div class="m38-scout-top"><b>' + esc(c.nick) + ' ' + esc(c.name) + '</b> <span class="m38-star">' + m38Stars(c.star) + '</span></div>' +
          '<div class="m38-scout-tag">' + (M37_JOB_EMOJI[c.job] || '👤') + ' ' + esc(c.job) + ' 출신 · 합류: ' + (M34_ROLE_LABEL[c.role] || '직원') + ' · Lv.' + c.star + '</div>' +
          '<div class="m38-scout-quote">「' + esc(c.head) + '」</div>' +
          '<div class="m38-scout-line">' + esc(c.line) + '</div>' +
          '<div class="m38-scout-stats">' + m38StatChipsHtml(c.stats) + '</div>' +
          '<div class="m38-scout-foot"><span>일당 ' + c.wagePerDay + '원</span>' +
            '<button class="hire-btn m38-scout-btn" type="button" data-scout="' + esc(c.id) + '" data-price="' + c.price + '"' + (can ? '' : ' disabled') + '>스카우트 ' + c.price.toLocaleString() + '원</button></div>' +
        '</div></div>';
    }
    html += '</div>';

    // B) 인재 등록 중인 내 직원
    if (fa.listed.length) {
      html += '<div class="m38-sec-title">📋 인재 등록 중 <small>매일 정산 때 다른 호텔이 데려갈 수 있어요</small></div>';
      for (let i = 0; i < fa.listed.length; i++) {
        const L = fa.listed[i];
        const s = G.staff.find(function (x) { return x.id === L.staffId; });
        if (!s) continue;
        const offer = m38OfferFor(s);
        html += '<div class="m38-listed-row" data-listed="' + esc(s.id) + '">' +
          '<div class="m38-listed-main">' + ((window.__HA_M661__ && __HA_M661__.staffFaceHtml) ? __HA_M661__.staffFaceHtml(s, 26) : '') + '<b>' + esc(m34StaffLabel(s)) + '</b> <span class="m38-lv">Lv.' + m34Level(s) + '</span><br>' +
          '<small>희망가 ' + L.price.toLocaleString() + '원 · 등록 ' + Math.max(0, G.day - L.day) + '일차</small></div>' +
          '<button class="m38-btn" type="button" data-unlist="' + esc(s.id) + '">등록 취소</button>' +
          '<button class="m38-btn go" type="button" data-accept="' + esc(s.id) + '" data-price="' + offer + '">💰 제안 수락 ' + offer.toLocaleString() + '원</button>' +
          '</div>';
      }
    }

    // C) 내 직원 매각
    html += '<div class="m38-sec-title">💼 내 직원 매각 <small>초상화·대표 스탯 2개로 간단히 · [자세히]에 전체 스탯</small></div>';
    if (G.staff.length <= 1) html += '<div class="m38-guard">🛡️ 직원이 마지막 1명 남으면 매각할 수 없어요.</div>';
    html += '<div class="m38-staff-list">';
    const listedIds = {};
    for (let i = 0; i < fa.listed.length; i++) listedIds[fa.listed[i].staffId] = 1;
    for (let i = 0; i < G.staff.length; i++) {
      const s = G.staff[i];
      m38EnsureStaff38(s);
      const lv = m34Level(s);
      const val = m38StaffValue(s);
      const offer = m38OfferFor(s);
      const buyer = m38OfferHotel(s);
      const isListed = !!listedIds[s.id];
      /* M6.6.2 P2-2 [뮤즈 #575 · GPT #576] — 매각 카드 단순화: 초상화 + 직무/이름/별 + 대표 스탯 2개 + 가치 + [인재 등록/즉시 매각] + 접힘 [자세히](나머지 스탯·수상) */
      let _row662 = '';
      try {
        if (window.__HA_M661__ && typeof __HA_M661__.staffRowHtml === 'function') {
          _row662 = __HA_M661__.staffRowHtml(s, {
            lv: lv, val: val, offer: offer, buyer: buyer, listed: isListed, canSell: G.staff.length > 1,
            detailHtml: '<div class="m38-staff-stats m661-allstats">' + m38StatChipsHtml(s.stats) + '</div>' + '<div class="m38-staff-awards m661-awards">' + m38AwardsHtml(s) + '</div>'
          });
        }
      } catch (eRow662) { _row662 = ''; }
      if (_row662) { html += _row662; continue; }
      html += '<div class="m38-staff-row" data-staff="' + esc(s.id) + '">' +
        '<div class="m38-staff-main">' +
          '<div class="m38-staff-name">' + ((window.__HA_M661__ && __HA_M661__.staffFaceHtml) ? __HA_M661__.staffFaceHtml(s, 26) : '') + ROLE_INFO[s.role].emoji + ' ' + esc(m34StaffLabel(s)) + ' <span class="m38-lv">Lv.' + lv + '</span> <span class="m38-skill">숙련 ' + (s.skill || 2) + '</span>' + (isListed ? ' <span class="m38-listed-badge">📋 등록 중</span>' : '') + '</div>' +
          '<div class="m38-staff-stats">' + m38StatChipsHtml(s.stats) + '</div>' +
          '<div class="m38-staff-awards">' + m38AwardsHtml(s) + '</div>' +
        '</div>' +
        '<div class="m38-staff-val"><b>가치 ' + val.toLocaleString() + '원</b>' +
          '<div class="m38-staff-btns">' +
            (isListed ? '' : '<button class="m38-btn" type="button" data-list="' + esc(s.id) + '">📋 인재 등록</button>') +
            '<button class="m38-btn go" type="button" data-sell="' + esc(s.id) + '" data-price="' + offer + '" data-buyer="' + esc(buyer) + '"' + (G.staff.length <= 1 ? ' disabled' : '') + '>💰 즉시 매각 ' + offer.toLocaleString() + '원</button>' +
          '</div>' +
          '<div class="m38-offer" data-offer="' + esc(s.id) + '"></div>' +
        '</div></div>';
    }
    html += '</div>';
    html += '<p class="m38-note">💡 즉시 매각·스카우트는 버튼을 한 번 더 눌러 확인해요. 매각 금액은 호텔 운영 수입과 별도로 코인에 바로 들어와요.</p>';
    return html;
  }
  let m38FaBound = false;
  function m38FaRefresh() { try { m38OpenFA(); } catch (e0) {} }
  function m38FaClick(e) {
    const t = e && e.target;
    if (!t || !t.closest) return;
    const body = document.getElementById('modalBody');
    if (!body || !body.querySelector || !body.querySelector('.m38-fa-top')) return;
    const scout = t.closest('[data-scout]');
    if (scout) {
      if (scout.dataset.confirm === '1') {
        const r = m38Scout(scout.dataset.scout);
        if (r && r.ok) m38FaRefresh();
        return;
      }
      scout.dataset.confirm = '1';
      scout.textContent = '정말 영입? ' + Number(scout.dataset.price || 0).toLocaleString() + '원';
      return;
    }
    const sell = t.closest('[data-sell]');
    if (sell) {
      const sid = sell.dataset.sell;
      const offerBox = body.querySelector('[data-offer="' + sid + '"]');
      if (sell.dataset.confirm === '1') {
        m38SellStaff(sid, Number(sell.dataset.price || 0), 'instant');
        m38FaRefresh();
        return;
      }
      sell.dataset.confirm = '1';
      sell.textContent = '✅ ' + Number(sell.dataset.price || 0).toLocaleString() + '원에 매각 확인';
      if (offerBox) offerBox.innerHTML = '🏨 <b>' + esc(sell.dataset.buyer || '다른 호텔') + '</b>에서 시세 제안 — 한 번 더 누르면 매각돼요.';
      return;
    }
    const listBtn = t.closest('[data-list]');
    if (listBtn) {
      const p = m38ListStaff(listBtn.dataset.list);
      if (p) m38FaRefresh();
      return;
    }
    const unlist = t.closest('[data-unlist]');
    if (unlist) { m38UnlistStaff(unlist.dataset.unlist); m38FaRefresh(); return; }
    const accept = t.closest('[data-accept]');
    if (accept) {
      if (accept.dataset.confirm === '1') {
        m38SellStaff(accept.dataset.accept, Number(accept.dataset.price || 0), 'listing');
        m38FaRefresh();
        return;
      }
      accept.dataset.confirm = '1';
      accept.textContent = '✅ ' + Number(accept.dataset.price || 0).toLocaleString() + '원에 수락 확인';
      return;
    }
  }
  function m38BindFA(body) {
    if (m38FaBound) return;
    const el = body || document.getElementById('modalBody');
    if (!el || !el.addEventListener) return;
    el.addEventListener('click', m38FaClick);
    m38FaBound = true;
  }
  function m38OpenFA() {
    try {
      const html = m38FaModalHtml();
      openModal('🤝 인재 시장 · 매각 & 스카우트', html, m38BindFA);
      try { AudioFX.play('tap'); } catch (eA) {}
    } catch (e) { try { showToast('인재 시장을 여는 중 문제가 생겼어요'); } catch (e2) {} }
  }

  /* ---------------- 11) UI: 지점 이적 모달 ---------------- */
  let m38BranchSelStaff = '';
  let m38BranchSelTheme = 'city';
  /* M6.7.12 — 지점 이적 모달: 다른 호텔 슬롯으로의 직원 이적만 남긴다 (새 지점 만들기·테마·스테이지 표기 제거) */
  function m38BranchModalHtml(selStaffId) {
    const branch = m38Branch();
    const active = m34ActiveSlot();
    const unlocked = m38BranchUnlocked();
    const pr = m38BranchProgress();
    const activeStar4 = !!(branch.star4Upgraded) || (active && active.star4Upgraded);
    const cashNow = Math.max(0, Math.floor(Number(G.cash) || 0));
    const short = Math.max(0, M38_STAR4_COST - cashNow);
    const canPay = cashNow >= M38_STAR4_COST;
    let html = '';
    html += '<div class="m38-fa-top">' +
      '<span class="m38-chip">🏨 ' + esc(active ? active.name : '내 호텔') + '</span>' +
      (activeStar4 ? '<span class="m38-chip m38-chip-star4">★★★★ 4성급 호텔</span>' : '') +
      '<span class="m38-chip">👥 직원 ' + G.staff.length + '명</span>' +
      '<span class="m38-chip">💰 ' + cashNow.toLocaleString() + '원</span>' +
      '</div>';
    if (!unlocked) {
      html += '<div class="m38-lock">🔒 <b>지점 이적 잠김</b> — 호텔이 <b>목표 2단계</b>를 달성하거나 <b>누적 수익 5,000원</b>을 넘으면 열려요.<br>' +
        '<small>현재: 목표 ' + pr.goals + '/' + pr.goalsNeed + '단계 · 누적 수익 ' + pr.revenue.toLocaleString() + '/' + pr.revenueNeed.toLocaleString() + '원</small></div>';
    } else {
      html += '<div class="m38-ok">✅ 지점 이적 가능! 키운 직원을 다른 호텔로 옮길 수 있어요. 스탯·애칭·레벨·수상 기록이 그대로 이어져요.</div>';
    }
    // 1) 이적할 직원 선택
    html += '<div class="m38-sec-title">1️⃣ 이적할 직원 선택</div><div class="m38-tsel-list">';
    for (let i = 0; i < G.staff.length; i++) {
      const s = G.staff[i];
      m38EnsureStaff38(s);
      const sel = (s.id === selStaffId);
      html += '<button class="m38-tsel' + (sel ? ' on' : '') + '" type="button" data-tsel="' + esc(s.id) + '">' +
        ROLE_INFO[s.role].emoji + ' <b>' + esc(m34StaffLabel(s)) + '</b> · Lv.' + m34Level(s) + ' · 수상 ' + (s.awards || []).length + '개</button>';
    }
    html += '</div>';

    // 2) 대상 호텔
    const targets = m38BranchTargets();
    html += '<div class="m38-sec-title">2️⃣ 대상 호텔 <small>다른 호텔 슬롯으로 이적</small></div>';
    if (!targets.length) html += '<p class="m38-empty">아직 다른 호텔이 없어요. 타이틀의 + 새 호텔로 호텔을 먼저 만들어 주세요.</p>';
    html += '<div class="m38-target-list">';
    for (let i = 0; i < targets.length; i++) {
      const tg = targets[i];
      const isStar4 = !!tg.star4;
      const afford = isStar4 || canPay;
      const dis = (unlocked && selStaffId && afford) ? '' : ' disabled';
      html += '<div class="m38-target' + (isStar4 ? ' star4' : '') + '">' +
        '<div class="m38-target-main"><b>' + esc(tg.name) + '</b> ' + (isStar4 ? '<span class="m38-star4-badge">★★★★ 4성급</span>' : '<span class="m38-star4-open">★★★★ 4성급 오픈</span>') + '<br>' +
        '<small>' + (tg.hasSave ? (tg.day + '일차 · 💰' + tg.cash.toLocaleString() + '원 · 👥' + tg.staff + '명') : '빈 슬롯') + '</small>' +
        (isStar4 ? '<div class="m38-cost ok">✅ 이미 4성급 호텔 · 이적 추가 비용 없음</div>' : '<div class="m38-cost' + (canPay ? ' ok' : ' short') + '">💎 4성급 호텔 오픈 <b>50,000원</b> · 보유 ' + cashNow.toLocaleString() + '원' + (short > 0 ? (' · <b>' + short.toLocaleString() + '원 부족</b>') : ' · <b>준비 완료</b>') + '</div>') +
        '</div>' +
        '<button class="m38-btn go m38-tgo" type="button" data-tgo="' + esc(tg.id) + '" data-star4="' + (isStar4 ? '1' : '0') + '"' + dis + '>' + (isStar4 ? '✈️ 여기로 이적' : '✈️ 4성급으로 이적') + '</button>' +
        '</div>';
    }
    html += '</div>';
    html += '<p class="m38-note">💡 출발 호텔에서는 직원이 빠지고, 대상 호텔에는 같은 스탯·애칭·레벨·수상 기록으로 한 명이 들어가요. 아직 4성급이 아닌 호텔은 <b>처음 4성급으로 열 때 50,000원</b>이 들고(입구 회전문 · 2배 프런트 · 2F부터 스카이라운지 분위기), 4성급이 된 뒤의 이적은 무료예요.</p>';
    return html;
  }
  let m38BranchBound = false;
  function m38BranchRerender() { try { m38OpenBranch(m38BranchSelStaff); } catch (e0) {} }
  function m38BranchClick(e) {
    const t = e && e.target;
    if (!t || !t.closest) return;
    const body = document.getElementById('modalBody');
    if (!body || !body.querySelector || !body.querySelector('.m38-tsel-list')) return;
    const tsel = t.closest('[data-tsel]');
    if (tsel) { m38BranchSelStaff = (m38BranchSelStaff === tsel.dataset.tsel) ? '' : tsel.dataset.tsel; m38BranchRerender(); return; }
    const tgo = t.closest('[data-tgo]');
    if (tgo) {
      if (!m38BranchSelStaff) { try { showToast('먼저 이적할 직원을 골라 주세요'); } catch (e1) {} return; }
      const up = (tgo.dataset.star4 !== '1');
      if (up && Math.floor(Number(G.cash) || 0) < M38_STAR4_COST) {
        try { showToast('💎 4성급 호텔 오픈에는 50,000원이 필요해요 (부족 ' + Math.max(0, M38_STAR4_COST - Math.floor(Number(G.cash) || 0)).toLocaleString() + '원)'); } catch (eC) {}
        m38BranchRerender(); return;
      }
      if (tgo.dataset.confirm === '1') {
        const r = m38TransferStaff(m38BranchSelStaff, tgo.dataset.tgo);
        if (r && r.ok) { m38BranchSelStaff = ''; m38BranchRerender(); }
        else {
          const msg = (r && r.reason === 'need_cash') ? ('💎 4성급 호텔 오픈에는 50,000원이 필요해요 (부족 ' + (r.short || 0).toLocaleString() + '원)') : ('✈️ 이적하지 못했어요 (' + (r ? r.reason : 'fail') + ')');
          try { showToast(msg); } catch (e2) {}
          m38BranchRerender();
        }
        return;
      }
      tgo.dataset.confirm = '1';
      tgo.textContent = up ? '✅ 50,000원 결제하고 이적 확인' : '✅ 정말 이적 확인';
      return;
    }
  }
  function m38BindBranch(body) {
    if (m38BranchBound) return;
    const el = body || document.getElementById('modalBody');
    if (!el || !el.addEventListener) return;
    el.addEventListener('click', m38BranchClick);
    m38BranchBound = true;
  }
  function m38OpenBranch(selStaffId) {
    try {
      if (typeof selStaffId === 'string') m38BranchSelStaff = selStaffId;
      // 선택된 직원이 없어졌으면 해제
      if (m38BranchSelStaff && !G.staff.some(function (x) { return x.id === m38BranchSelStaff; })) m38BranchSelStaff = '';
      const html = m38BranchModalHtml(m38BranchSelStaff);
      openModal('✈️ 지점 이적', html, m38BindBranch);
      try { AudioFX.play('tap'); } catch (eA) {}
    } catch (e) { try { showToast('지점 이적을 여는 중 문제가 생겼어요'); } catch (e2) {} }
  }

  /* ---------------- 12) 공개 API ---------------- */
  try {
    window.__HA_M38__ = {
      themes: M38_THEMES,
      openFA: m38OpenFA, openBranch: m38OpenBranch,
      staffValue: m38StaffValue, offerFor: m38OfferFor, offerHotel: m38OfferHotel, listingPrice: m38ListingPrice,
      sellGuard: m38SellGuard, sell: m38SellStaff, list: m38ListStaff, unlist: m38UnlistStaff,
      scoutPrice: m38ScoutPrice, board: m38FaBoard, scout: m38Scout, fa: m38Fa,
      branch: m38Branch, branchUnlocked: m38BranchUnlocked, branchProgress: m38BranchProgress,
      targets: m38BranchTargets, createBranch: m38CreateBranchSlot, transfer: m38TransferStaff,
      star4Cost: M38_STAR4_COST, activeStar4: m38ActiveStar4, isStar4Snap: m38Star4Snap, isStar4Slot: m38Star4Slot,
      readSlotSnap: m38ReadSlotSnap, writeSlotSnap: m38WriteSlotSnap,
      awards: m38AwardList, syncAwards: m38SyncAwards, praiseDone: m38PraiseDone,
      tutorialStep: function () { try { return g32TutorialStep(); } catch (e) { return null; } },
      deficitStreak: m38DeficitStreak,
      faModalHtml: m38FaModalHtml, branchModalHtml: m38BranchModalHtml,
      resetSel: function () { m38BranchSelStaff = ''; m38BranchSelTheme = 'city'; },
      themeName: function (k) { return M38_THEME_BY_KEY[k] ? M38_THEME_BY_KEY[k].name : ''; },
      roomRateNow: function (z) { return roomRate(z); },
      serviceFeeNow: function (z, d) { return serviceFee(z, d); },
      staffSpeedNow: function (s, j) { return (window.__HA_M34_H__ && window.__HA_M34_H__.staffSpeed) ? window.__HA_M34_H__.staffSpeed(s, j) : 1; },
      staffSpeedBase: function (s, j) { return m34StaffSpeed(s, j); },
      verifySlot: function (slotId) {
        const slot = m34SlotById(slotId);
        if (!slot) return null;
        const out = { id: slot.id, name: slot.name, buf: slot.buf, revision: slot.revision, summary: slot.summary || null, bufOk: {}, staff: [] };
        const bufs = ['A', 'B'];
        for (let i = 0; i < bufs.length; i++) {
          const b = bufs[i];
          const r = m34ReadSlotBuf(slotId, b);
          out.bufOk[b] = !!r;
          if (b === slot.buf && r) {
            out.staff = (r.snap.staff || []).map(function (s) { return { id: s.id, role: s.role, name: s.name, skill: s.skill, wagePerDay: s.wagePerDay, nick: s.nick || '', xp: s.xp || 0, gifts: s.gifts || 0, tips: s.tips || 0, stats: s.stats || null, awards: s.awards || [], m38From: s.m38From || null, profile: s.profile || null }; });
            out.branch = (r.snap.m38 && r.snap.m38.branch) || null;
            out.cash = r.snap.cash; out.day = r.snap.day;
          }
        }
        return out;
      },
      slotKeys: function (slotId) { return { A: !!storageGet(m34SlotKey(slotId, 'A')), B: !!storageGet(m34SlotKey(slotId, 'B')) }; }
    };
  } catch (e38) {}
