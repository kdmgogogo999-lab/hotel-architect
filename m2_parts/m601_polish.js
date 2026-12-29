
  /* ==================================================================
   * M6.0.1 — 90점 기초 공사 (M6.1 다층 이전 필수 P0 정리)
   *   A. 말풍선·UI·HUD 핫픽스: 전 화자 중복 말풍선 병합(m51/m3_view 훅) · HUD 👥 간격 ·
   *      목표 알약 정리 · 모달/계절 배너 단일 큐 · 하단 패널 접기(▲열기/▼접기, 빈 공간 ≥75%) ·
   *      첫 5분 목표 1개만 노출 · 우측 툴 컴팩트 + 더보기(⋯) · 대비 ≥4.5:1
   *   B. 저장 원자성: DAY_CLOSE 저널+잔액+day+리포트 단일 durable revision 원자 커밋 ·
   *      0.01 고정 소수(cent) · 고장 침대 '수리공 180원 부르기' 원터치 · 튜토리얼 회귀 금지 ·
   *      객실 상태 카드(영업중/정원/고장/청소) · 바 전담 서버 추천 배지
   *   C. 게임스토리: 오프닝 3컷 고정 · 계절별 사건 퀘스트 4종 · 손님 이름/한 줄 사연/재방문 ·
   *      장기 목표 로드맵 알약(⭐·1F→5F 예정, 접기 가능)
   *   D. #468 GPT Round 2 P0/P1: zoneId 단위 occupancy lock · M6.0 예약/파티 영구 저장 +
   *      고아 예약 안전 복구 · tryBook 전체 원자 롤백 · HUD 3명 잘림 · 퀸 Zz/배지 겹침 ·
   *      3★ 객실 침대(싱글/퀸/트윈) 직접 교체 UI(차액 미리 표시)
   * ================================================================== */
  /* M6.4 — 튜토리얼 첫 손님 「하늘」 파스텔 초상화 (256×256 WebP · 몽실과 동일 화풍, images 생성) */
  var M601_GUEST_IMG = 'data:image/webp;base64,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';
  try {
    var __m64gs = document.createElement('style'); __m64gs.id = 'm64GuestStyle';
    __m64gs.textContent = '.m601-cut-guest{width:100%;height:100%;display:block;} .m601-cut-guest-img{width:100%;height:100%;object-fit:cover;display:block;border-radius:50%;}';
    document.head.appendChild(__m64gs);
  } catch (eGS64) {}
  var m601Win = (typeof window !== 'undefined');
  var m601Dom = m601Win && (typeof document !== 'undefined');

  var M601 = {
    stats: {
      quoteMerged: 0, bannerDeferred: 0, bannerShown: 0, bannerFlushed: 0, lastBannerDeferred: null,
      dockToggles: 0, bedSwaps: 0, repairsCalled: 0, barHires: 0, questRewards: 0, questSpawns: 0,
      openingRuns: 0, lastDayClose: null, lastRecover: null, lastBedSwap: null, lastQuest: null,
      speechFiltered: 0
    },
    ui: { dockCollapsed: false, roadmapCollapsed: false, sideMoreClosed: false },
    bannerQueue: null,
    bannerBypass: false,
    replayOpening: false,
    lastStory: '',
    lastStepKey: '',
    first5LastGoal: null,
    test: { failTryBookAfterPay: false },
    sawTick: false,
    questCd: 0,
    guestCardAudit: 0
  };

  function m601Cent(v) { var n = Number(v); if (!isFinite(n)) n = 0; return Math.round(n * 100) / 100; }
  function m601Round1(v) { return Math.round((Number(v) || 0) * 10) / 10; }
  function m601Now() { try { return (typeof performance !== 'undefined' && performance.now) ? performance.now() : Date.now(); } catch (e) { return Date.now(); } }
  function m601Hash(s) { var h = 2166136261; s = String(s == null ? '' : s); for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = (h * 16777619) >>> 0; } return (h >>> 0); }
  function m601Esc(v) { try { return (typeof esc === 'function') ? esc(v) : String(v == null ? '' : v); } catch (e) { return String(v == null ? '' : v); } }
  function m601G() { try { return (typeof G !== 'undefined') ? G : null; } catch (e) { return null; } }
  function m601Meta() {
    var g = m601G(); if (!g) return null;
    if (!g.m601 || typeof g.m601 !== 'object') g.m601 = {};
    return g.m601;
  }
  function m601Toast(msg) { try { if (typeof showToast === 'function') showToast(msg); } catch (e) {} }
  function m601Num(n) { try { return Math.round(Number(n) || 0).toLocaleString(); } catch (e) { return String(Math.round(Number(n) || 0)); } }
  function m601InstByUid(uid) { try { var i = (typeof instByUid === 'function') ? instByUid(uid) : null; if (i) return i; for (var k = 0; k < G.instances.length; k++) if (G.instances[k] && G.instances[k].uid === uid) return G.instances[k]; } catch (e) {} return null; }
  function m601GuestById(id) { try { for (var i = 0; i < G.guests.length; i++) if (G.guests[i] && G.guests[i].id === id) return G.guests[i]; } catch (e) {} return null; }
  function m601Zones() { try { return (G && G.zones) || []; } catch (e) { return []; } }

  /* ==================================================================
   * 1) 손님 이름 · 한 줄 사연 · 재방문 "지난번 그 방"  (C3)
   * ================================================================== */
  var M601_NAMES = ['하늘', '민준', '서윤', '도윤', '지우', '예린', '시우', '수아', '현우', '다은', '준서', '채원',
    '건우', '소율', '유준', '하린', '은호', '가은', '태윤', '나윤', '시온', '연우', '로운', '아린'];
  var M601_STORIES = [
    '먼 길을 달려와 문 앞에서 숨을 고르고 있어요.',
    '오늘은 꼭 푹 쉬고 싶다고 했어요.',
    '기념일이라 예쁜 방을 찾고 있어요.',
    '출장을 마치고 포근한 침대가 그립대요.',
    '친구에게 이 호텔을 추천받았대요.',
    '비 오는 날이라 따뜻한 방이 좋대요.',
    '생일 여행을 왔어요. 작은 촛불도 기대 중이에요.',
    '아침 조식 냄새를 맡고 일부러 들렀어요.',
    '오래된 단골 호텔을 다시 찾고 싶었대요.',
    '조용히 책을 읽을 방을 찾고 있어요.',
    '첫 여행이라 설레는 마음이 가득해요.',
    '야근을 마치고 꿀맛 같은 잠을 원해요.'
  ];
  var M601_REVISIT_LINE = '지난번 그 방, 또 주세요!';
  var M601_OPENING_GUEST = { name: '하늘', story: '저… 먼 길 달려왔어요! 오늘 밤 묵을 수 있는 방 한 칸 있을까요? ☺️' };

  function m601AssignGuest(g) {
    try {
      if (!g || !g.id) return null;
      if (g.m601 && g.m601.name && g.m601.story) return g.m601;
      var meta = m601Meta(); if (!meta) return null;
      var seed = m601Hash(String(g.id) + '|' + (typeof G.rev === 'number' ? G.rev : ''));
      var name = M601_NAMES[seed % M601_NAMES.length];
      var si = (Math.floor(seed / 31) + (meta.storySeq || 0)) % M601_STORIES.length;
      if (M601_STORIES[si] === M601.lastStory) si = (si + 1) % M601_STORIES.length;
      M601.lastStory = M601_STORIES[si];
      meta.storySeq = ((meta.storySeq || 0) + 1) % M601_STORIES.length;
      if (!meta.visitors || typeof meta.visitors !== 'object') meta.visitors = {};
      var seen = meta.visitors[name] || 0;
      meta.visitors[name] = seen + 1;
      var revisit = seen > 0;
      var rec = { name: name, story: M601_STORIES[si], revisit: revisit, visitNo: seen + 1, line: revisit ? M601_REVISIT_LINE : '' };
      g.m601 = rec;
      return rec;
    } catch (e) { return null; }
  }
  function m601GuestCardHtml(g, rec) {
    if (!g || !rec) return '';
    var h = '<div class="m601-guestcard" data-guest="' + m601Esc(g.id) + '">';
    h += '<div class="m601-gc-name">🧳 <b>' + m601Esc(rec.name) + '</b>' + (rec.revisit ? ' <span class="m601-gc-revisit">🔁 재방문</span>' : ' <span class="m601-gc-first">첫 방문</span>') + '</div>';
    h += '<div class="m601-gc-story">💬 ' + m601Esc(rec.story) + '</div>';
    if (rec.revisit) h += '<div class="m601-gc-line">🔁 "' + m601Esc(rec.line || M601_REVISIT_LINE) + '"</div>';
    h += '</div>';
    return h;
  }
  function m601GuestCard(gid) {
    var g = m601GuestById(gid); if (!g) return null;
    var rec = g.m601 || m601AssignGuest(g);
    return { id: gid, name: rec ? rec.name : '', story: rec ? rec.story : '', revisit: !!(rec && rec.revisit), line: rec ? rec.line : '', html: m601GuestCardHtml(g, rec) };
  }

  /* ==================================================================
   * 2) 계절별 사건 퀘스트 4종 (M5.9 연동)  (C2)
   * ================================================================== */
  var M601_QUESTS = [
    { key: 'spring', seasonIdx: 0, emoji: '🌸', title: '🌸 벚꽃 축제 손님', short: '벚꽃 축제 손님', guestName: '미소',
      story: '벚꽃 축제를 보러 먼 길을 왔어요.', bubble: '🌸 벚꽃 아래에서 사진 찍고 싶어요!', doneBubble: '🌸 최고의 봄날이었어요!', reward: 150, rep: 0.1 },
    { key: 'summer', seasonIdx: 1, emoji: '☀️', title: '☀️ 피서객 바캉스', short: '피서객 바캉스', guestName: '태양',
      story: '시원한 방에서 바캉스를 즐기러 왔어요.', bubble: '☀️ 시원한 방에서 바캉스 중이에요!', doneBubble: '☀️ 최고의 여름휴가였어요!', reward: 150, rep: 0.1 },
    { key: 'autumn', seasonIdx: 2, emoji: '🍁', title: '🍁 단풍 여행객', short: '단풍 여행객', guestName: '가을',
      story: '단풍이 예쁜 길을 따라 여행 중이에요.', bubble: '🍁 단풍 사진을 잔뜩 찍었어요!', doneBubble: '🍁 가을 여행 최고였어요!', reward: 150, rep: 0.1 },
    { key: 'winter', seasonIdx: 3, emoji: '❄️', title: '❄️ 첫눈 커플', short: '첫눈 커플', guestName: '눈송',
      story: '첫눈 오는 날 함께 묵을 방을 찾고 있어요.', bubble: '❄️ 첫눈이 오네요, 함께라서 더 좋아요!', doneBubble: '❄️ 첫눈이 우리를 반겨줬어요!', reward: 150, rep: 0.1 }
  ];
  function m601SeasonIdx() {
    try { if (window.__HA_M59__ && typeof window.__HA_M59__.info === 'function' && G) { var inf = window.__HA_M59__.info(G.day); if (inf && typeof inf.idx === 'number') return inf.idx; } } catch (e) {}
    try { return Math.floor((Math.max(1, (G && G.day) || 1) - 1) / 7) % 4; } catch (e2) { return 0; }
  }
  function m601QuestKey() {
    try { var idx = m601SeasonIdx(); var cyc = Math.floor((Math.max(1, G.day || 1) - 1) / 28); return M601_QUESTS[idx].key + ':' + cyc; } catch (e) { return 'spring:0'; }
  }
  function m601ActiveQuest() {
    try {
      var meta = m601Meta(); if (!meta) return null;
      if (!meta.quests || typeof meta.quests !== 'object') meta.quests = {};
      var qkey = m601QuestKey();
      if (!meta.quests[qkey]) {
        var q0 = M601_QUESTS[m601SeasonIdx()];
        meta.quests[qkey] = { qkey: qkey, key: q0.key, seasonIdx: q0.seasonIdx, cycle: Math.floor((Math.max(1, G.day || 1) - 1) / 28), spawned: false, guestId: null, done: false, rewarded: false, doneDay: null, tries: 0 };
      }
      var rec = meta.quests[qkey];
      var q = M601_QUESTS[rec.seasonIdx] || M601_QUESTS[0];
      return { qkey: qkey, rec: rec, def: q, done: !!rec.done, title: q.title, reward: q.reward, rep: q.rep, active: !rec.done };
    } catch (e) { return null; }
  }
  function m601AddRepStars(delta) {
    try {
      var before = (typeof repStars === 'function') ? repStars() : 0;
      var r = G && G.rep; if (!r) return { before: before, after: before, delta: 0 };
      var add = (Number(delta) / 4) * 100;
      var keys = ['clean', 'wait', 'grade', 'kind', 'price'];
      for (var i = 0; i < keys.length; i++) r[keys[i]] = Math.max(0, Math.min(100, (Number(r[keys[i]]) || 0) + add));
      var after = (typeof repStars === 'function') ? repStars() : before;
      return { before: Math.round(before * 100) / 100, after: Math.round(after * 100) / 100, delta: Math.round((after - before) * 100) / 100 };
    } catch (e) { return null; }
  }
  function m601QuestComplete(aq, guest) {
    try {
      if (!aq || !aq.rec || aq.rec.done) return false;
      var q = aq.def, rec = aq.rec;
      if (q.key === 'winter') {
        /* M6.0.2 ❄️ 첫눈 커플 — 실제 2인 커플 파티(예약 완료)일 때만 달성한다 */
        var wp = (guest && guest.m60 && guest.m60.partyId && typeof M60 !== 'undefined') ? M60.parties[guest.m60.partyId] : null;
        if (!wp || wp.type !== 'couple' || !wp.memberIds || wp.memberIds.length < 2) return false;
        if (!m601GuestById(wp.memberIds[0]) || !m601GuestById(wp.memberIds[1])) return false;
        var wbk = (wp.bookingId && M60.bookings[wp.bookingId]) ? M60.bookings[wp.bookingId] : null;
        if (!wbk || wbk.state === 'CANCELLED' || wbk.state === 'FAILED') return false;
      }
      rec.done = true; rec.rewarded = true; rec.doneDay = G.day;
      try { if (typeof addRevenue === 'function') addRevenue('other', q.reward); else G.cash = m601Cent(G.cash + q.reward); } catch (e0) { G.cash = m601Cent(G.cash + q.reward); }
      G.cash = m601Cent(G.cash);
      var repRes = m601AddRepStars(q.rep);
      rec.repRes = repRes;
      try { addFloat((guest.x + 0.5) * TILE, guest.y * TILE, '+' + q.reward + '원', '#d9931c'); } catch (e1) {}
      try { guest.bubble = q.doneBubble; guest.bubbleT = 3.0; } catch (e2) {}
      m601Toast(q.title + ' 환대 완료! +' + q.reward + '원 · ⭐+' + q.rep);
      M601.stats.questRewards++;
      M601.stats.lastQuest = { qkey: aq.qkey, key: q.key, reward: q.reward, rep: q.rep, repRes: repRes, guestId: guest.id, day: G.day, at: Date.now() };
      try { saveState(true); } catch (e3) {}
      return true;
    } catch (e) { return false; }
  }
  function m601QuestSpawnOne(q, aq) {
    try {
      if (!G || !q) return null;
      var baseSpawn = (typeof __m60OrigSpawnGuest === 'function') ? __m60OrigSpawnGuest : null;
      if (!baseSpawn) return null;
      var fr = (typeof freeRooms === 'function') ? freeRooms() : [];
      if (!fr || !fr.length) return null;
      var cap = 99; try { cap = guestCap(); } catch (e0) {}
      if (G.guests.length >= cap) return null;
      if (q.key === 'winter') {
        /* M6.0.2 ❄️ 첫눈 커플: 실제 2인 커플 파티로만 스폰 (단일 손님으로는 절대 발동하지 않는다) */
        if (typeof m60SpawnParty !== 'function') return null;
        var cq = (typeof m60FindCandidates === 'function') ? m60FindCandidates('couple') : [];
        if (!cq || !cq.length) return null;
        if (G.guests.length + 2 > cap) return null;
        var pair = m60SpawnParty('couple');
        if (!pair || pair.length < 2) return null;
        for (var cpi = 0; cpi < 2; cpi++) {
          var cpg = pair[cpi];
          cpg.m601 = { name: q.guestName, story: q.story, revisit: false, visitNo: 1, line: '', quest: q.key };
          cpg.m601Quest = { qkey: aq ? aq.qkey : null, key: q.key, seasonIdx: q.seasonIdx, title: q.title, bubble: q.bubble, doneBubble: q.doneBubble, reward: q.reward, rep: q.rep, couple: true, member: cpi };
          try { cpg.bubble = q.bubble; cpg.bubbleT = 3.4; } catch (eCP) {}
        }
        if (aq && aq.rec) { aq.rec.spawned = true; aq.rec.guestId = pair[0].id; aq.rec.memberIds = [pair[0].id, pair[1].id]; aq.rec.tries = (aq.rec.tries || 0) + 1; aq.rec.couple = true; }
        M601.stats.questSpawns++;
        m601Toast(q.emoji + ' 이번 계절 사건 퀘스트: ' + q.short + ' 도착!');
        return pair[0];
      }
      var ng = baseSpawn();
      if (!ng) return null;
      ng.m601 = { name: q.guestName, story: q.story, revisit: false, visitNo: 1, line: '', quest: q.key };
      ng.m601Quest = { qkey: aq ? aq.qkey : null, key: q.key, seasonIdx: q.seasonIdx, title: q.title, bubble: q.bubble, doneBubble: q.doneBubble, reward: q.reward, rep: q.rep };
      try { ng.bubble = q.bubble; ng.bubbleT = 3.4; } catch (e1) {}
      if (aq && aq.rec) { aq.rec.spawned = true; aq.rec.guestId = ng.id; aq.rec.tries = (aq.rec.tries || 0) + 1; }
      M601.stats.questSpawns++;
      m601Toast(q.emoji + ' 이번 계절 사건 퀘스트: ' + q.short + ' 도착!');
      return ng;
    } catch (e) { return null; }
  }
  function m601QuestTick(dt, force) {
    try {
      if (typeof G === 'undefined' || !G) return null;
      if (!force) {
        if (!M601.sawTick) return null;
        /* 타이틀/오프닝 컷신 등 시뮬 정지 중에는 사건 퀘스트 손님을 스폰하지 않는다 */
        try { if (m601Win && window.__HA_M34__ && typeof window.__HA_M34__.isIntroOpen === 'function' && window.__HA_M34__.isIntroOpen()) return null; } catch (eP0) {}
        try {
          if (m601Dom) {
            var introEl = document.getElementById('m34Intro'); if (introEl && !introEl.hidden) return null;
            var openEl = document.getElementById('m49Opening'); if (openEl && !openEl.hidden) return null;
          }
        } catch (eP1) {}
        try { if (window.__HA_M58__ && typeof window.__HA_M58__.simPaused === 'function' && window.__HA_M58__.simPaused()) return null; } catch (eP2) {}
      }
      var aq = m601ActiveQuest(); if (!aq) return null;
      var q = aq.def, rec = aq.rec;
      if (rec.done) return { qkey: aq.qkey, done: true };
      if (rec.spawned && rec.guestId) {
        var g = m601GuestById(rec.guestId);
        if (!g) { rec.spawned = false; rec.guestId = null; rec.memberIds = null; }
        else if (q.key === 'winter') {
          /* M6.0.2 ❄️ 첫눈 커플: 두 멤버가 실제 커플 예약으로 투숙(STAY)에 들어갔을 때만 완료 */
          var wp2 = (g.m60 && g.m60.partyId && typeof M60 !== 'undefined') ? M60.parties[g.m60.partyId] : null;
          var wbk2 = (wp2 && wp2.bookingId && M60.bookings[wp2.bookingId]) ? M60.bookings[wp2.bookingId] : null;
          var pairOk = !!(wp2 && wp2.type === 'couple' && wp2.memberIds && wp2.memberIds.length >= 2 && m601GuestById(wp2.memberIds[0]) && m601GuestById(wp2.memberIds[1]));
          if (pairOk && wbk2 && (wbk2.state === 'STAY' || wbk2.state === 'CHECKOUT')) { m601QuestComplete(aq, g); return { qkey: aq.qkey, done: true }; }
          if (wp2 && wp2.state === 'FAILED') { rec.spawned = false; rec.guestId = null; rec.memberIds = null; }
        }
        else if (g.state === 'toRoom' || g.state === 'inRoom') { m601QuestComplete(aq, g); return { qkey: aq.qkey, done: true }; }
      }
      if (!rec.spawned) {
        var nowG = Number(G.gameTime) || 0;
        if (force || nowG >= M601.questCd) {
          M601.questCd = nowG + 6;
          var ng = m601QuestSpawnOne(q, aq);
          if (ng) return { qkey: aq.qkey, spawned: true, guestId: ng.id };
        }
      }
      return { qkey: aq.qkey, done: false, spawned: !!rec.spawned, guestId: rec.guestId };
    } catch (e) { return null; }
  }
  function m601QuestState() {
    var aq = m601ActiveQuest();
    var meta = m601Meta();
    var out = { current: aq ? { qkey: aq.qkey, key: aq.def.key, title: aq.def.title, short: aq.def.short, reward: aq.def.reward, rep: aq.def.rep, done: !!aq.rec.done, spawned: !!aq.rec.spawned, guestId: aq.rec.guestId, doneDay: aq.rec.doneDay } : null,
      quests: M601_QUESTS.map(function (q) { return { key: q.key, seasonIdx: q.seasonIdx, title: q.title, reward: q.reward, rep: q.rep }; }),
      all: (meta && meta.quests) ? JSON.parse(JSON.stringify(meta.quests)) : {}, rewards: M601.stats.questRewards };
    return out;
  }

  /* ==================================================================
   * 3) DAY_CLOSE 단일 durable revision 원자 커밋 + 0.01 cent 정밀도  (B1/B2)
   * ================================================================== */
  var m601JournalMem = null;
  function m601ReadLegacyJournal() {
    try { if (typeof localStorage !== 'undefined') { var raw = localStorage.getItem('ha_m59_close'); if (raw) { var o = JSON.parse(raw); if (o && typeof o === 'object') return o; } } } catch (e) {}
    return {};
  }
  function m601CloseJournal() {
    if (!m601JournalMem) m601JournalMem = m601ReadLegacyJournal();
    return m601JournalMem;
  }
  function m601SetCloseJournal(o) { if (o && typeof o === 'object') m601JournalMem = o; return true; }
  function m601TrimJournal(o) {
    try {
      var ks = Object.keys(o || {});
      if (ks.length > 60) { ks.sort(function (a, b) { return ((o[a] && o[a].at) || 0) - ((o[b] && o[b].at) || 0); }); for (var i = 0; i < ks.length - 60; i++) delete o[ks[i]]; }
    } catch (e) {}
    return o;
  }
  function m601MergeJournal(extra) {
    try {
      var cur = m601CloseJournal();
      if (!extra || typeof extra !== 'object') return cur;
      for (var k in extra) if (Object.prototype.hasOwnProperty.call(extra, k)) {
        if (!cur[k] || ((extra[k] && extra[k].at) || 0) >= ((cur[k] && cur[k].at) || 0)) cur[k] = extra[k];
      }
      return m601TrimJournal(cur);
    } catch (e) { return m601CloseJournal(); }
  }
  function m601CommitDayClose(txn, day, rep, store) {
    try {
      var g = m601G(); if (!g || !rep) return false;
      if (!store || typeof store !== 'object') store = m601CloseJournal();
      g.cash = m601Cent(g.cash);
      rep.cash = g.cash;
      try { if (typeof rep.revTotal === 'number' && typeof rep.expTotal === 'number') rep.net = m601Cent(rep.revTotal - rep.expTotal); } catch (eN) {}
      try { rep.day = day; } catch (eD) {}
      store[txn] = { day: day, at: Date.now(), txn: txn, report: JSON.parse(JSON.stringify(rep)), cash: g.cash, saveRevNext: (g.saveRev || 0) + 1 };
      m601TrimJournal(store);
      m601JournalMem = store;
      var meta = m601Meta(); if (meta) meta.lastCloseTxn = txn;
      var ok = false;
      try { ok = (typeof saveState === 'function') ? (saveState(true) !== false) : false; } catch (eS) { ok = false; }
      M601.stats.lastDayClose = { txn: txn, day: day, ok: ok, cash: g.cash, saveRev: g.saveRev || null, journal: true, at: Date.now() };
      M601.lastCommit = M601.stats.lastDayClose;
      return true;   /* 별도 localStorage 분할 쓰기 금지 — 저널은 방금 저장된 revision snapshot 안에 함께 들어갔다 */
    } catch (e) { return false; }
  }

  /* ==================================================================
   * 4) M6.0 예약·파티 영구 저장 + 고아 예약 안전 복구  (#468 P0 #2)
   * ================================================================== */
  function m601M60Export() {
    try {
      if (typeof M60 === 'undefined') return null;
      return { seq: M60.seq || 0, parties: JSON.parse(JSON.stringify(M60.parties || {})), bookings: JSON.parse(JSON.stringify(M60.bookings || {})),
        poseState: JSON.parse(JSON.stringify(M60.poseState || {})), stats: JSON.parse(JSON.stringify(M60.stats || {})) };
    } catch (e) { return null; }
  }
  function m601M60Import(state) {
    try {
      if (typeof M60 === 'undefined') return false;
      try { if (typeof m60Reset === 'function') m60Reset(); } catch (e0) {}
      if (state && typeof state === 'object') {
        M60.seq = state.seq || 0;
        M60.parties = state.parties || {};
        M60.bookings = state.bookings || {};
        M60.poseState = state.poseState || {};
        if (state.stats && typeof state.stats === 'object') {
          for (var k in state.stats) if (Object.prototype.hasOwnProperty.call(state.stats, k)) M60.stats[k] = state.stats[k];
        }
      }
      if (typeof G !== 'undefined' && G) M60.Gref = G;
      return true;
    } catch (e) { return false; }
  }
  function m601MetaClone(g) {
    var m = (g && g.m601) ? g.m601 : {};
    var out = {};
    var keys = ['storySeq', 'visitors', 'quests', 'tutHwm', 'firstGuest', 'opening3Done', 'openingRewardDone', 'lastCloseTxn', 'first5Done'];
    for (var i = 0; i < keys.length; i++) if (m[keys[i]] !== undefined) {
      try { out[keys[i]] = JSON.parse(JSON.stringify(m[keys[i]])); } catch (e) { out[keys[i]] = m[keys[i]]; }
    }
    return out;
  }
  function m601ApplyMeta(g, meta) {
    try {
      if (!g) return;
      if (!g.m601 || typeof g.m601 !== 'object') g.m601 = {};
      if (meta && typeof meta === 'object') {
        for (var k in meta) if (Object.prototype.hasOwnProperty.call(meta, k)) g.m601[k] = meta[k];
      }
    } catch (e) {}
  }
  function m601RecoverOrphans() {
    var g = m601G(); if (!g || !g.instances || typeof M60 === 'undefined') return 0;
    var fixed = 0;
    try {
      /* 1) 멤버가 사라진 파티/예약 정리 */
      for (var pid in M60.parties) {
        if (!Object.prototype.hasOwnProperty.call(M60.parties, pid)) continue;
        var p = M60.parties[pid]; if (!p) continue;
        var alive = 0;
        for (var mi = 0; mi < (p.memberIds || []).length; mi++) if (m601GuestById(p.memberIds[mi])) alive++;
        if (alive < 2) {
          p.state = 'FAILED';
          if (p.bookingId && M60.bookings[p.bookingId]) {
            var bk0 = M60.bookings[p.bookingId];
            if (bk0.state !== 'READY' && bk0.state !== 'CANCELLED') { bk0.state = 'CANCELLED'; try { bk0.history.push('RECOVER_CANCEL'); } catch (eH) {} }
          }
          fixed++;
        }
      }
      /* 2) 예약 검증 (멤버·파티·존·침대) */
      for (var bid in M60.bookings) {
        if (!Object.prototype.hasOwnProperty.call(M60.bookings, bid)) continue;
        var bk = M60.bookings[bid]; if (!bk) continue;
        if (bk.state === 'CANCELLED' || bk.state === 'READY') continue;
        var ok = true, p2 = M60.parties[bk.partyId];
        for (var i2 = 0; i2 < (bk.memberIds || []).length; i2++) if (!m601GuestById(bk.memberIds[i2])) ok = false;
        if (!p2) ok = false;
        if (!(typeof zoneById === 'function' && zoneById(bk.zoneId))) ok = false;
        if (ok) for (var bi = 0; bi < (bk.bedUids || []).length; bi++) if (!m601InstByUid(bk.bedUids[bi])) ok = false;
        if (!ok) {
          for (var bi2 = 0; bi2 < (bk.bedUids || []).length; bi2++) {
            var inst2 = m601InstByUid(bk.bedUids[bi2]); if (!inst2) continue;
            if (!inst2.reserved) inst2.reserved = [];
            for (var rj = inst2.reserved.length - 1; rj >= 0; rj--) if ((bk.memberIds || []).indexOf(inst2.reserved[rj]) !== -1) inst2.reserved.splice(rj, 1);
            if (inst2.reserved.length === 0 && inst2.state === 'in_use') inst2.state = 'ready';
          }
          bk.state = 'CANCELLED'; try { bk.history.push('RECOVER_CANCEL'); } catch (eH2) {}
          if (p2) p2.state = 'FAILED';
          for (var i3 = 0; i3 < (bk.memberIds || []).length; i3++) { var gm3 = m601GuestById(bk.memberIds[i3]); if (gm3 && gm3.m60) gm3.m60 = null; }
          fixed++;
        }
      }
      /* 3) 파티 없는 손님의 고아 m60 링크 정리 */
      for (var gi = 0; gi < g.guests.length; gi++) {
        var gg2 = g.guests[gi]; if (!gg2 || !gg2.m60) continue;
        var pp = gg2.m60.partyId ? M60.parties[gg2.m60.partyId] : null;
        if (!pp || pp.state === 'FAILED') { gg2.m60 = null; fixed++; }
      }
      /* 4) 침대 reserved 고아 ID 제거 (구버전 저장: party/booking 유실 → 침대 예약만 잔존) */
      for (var ii = 0; ii < g.instances.length; ii++) {
        var it = g.instances[ii]; if (!it) continue;
        if (!it.reserved || !it.reserved.length) { if (it.state === 'in_use' && !m601InstHasActiveGuest(it)) { it.state = 'ready'; fixed++; } continue; }
        for (var ri = it.reserved.length - 1; ri >= 0; ri--) {
          var rid = it.reserved[ri]; var rg = m601GuestById(rid); var keep = false;
          if (rg) {
            if (rg.m60 && rg.m60.partyId && M60.parties[rg.m60.partyId]) {
              var pR = M60.parties[rg.m60.partyId];
              var rbk = (pR.bookingId && M60.bookings[pR.bookingId]) ? M60.bookings[pR.bookingId] : null;
              if (rbk && rbk.state !== 'CANCELLED' && rbk.bedUids && rbk.bedUids.indexOf(it.uid) !== -1 && rg.roomUid) keep = true;
            } else if (!rg.m60 && (rg.roomUid === it.uid || rg.state === 'toRoom' || rg.state === 'inRoom' || (rg.state === 'checkin' && rg.frontUid === it.uid))) keep = true;
          }
          if (!keep) { it.reserved.splice(ri, 1); fixed++; }
        }
        if (it.reserved.length === 0 && it.state === 'in_use') { it.state = 'ready'; fixed++; }
      }
      /* 5) 저장 중이던(toRoom→resume) 2인 파티 멤버는 예약이 유효하면 방으로 재개 */
      for (var gx = 0; gx < g.guests.length; gx++) {
        var gq = g.guests[gx]; if (!gq || !gq.m60 || !gq.m60.partyId) continue;
        var pq = M60.parties[gq.m60.partyId]; if (!pq || !pq.bookingId) continue;
        var bq = M60.bookings[pq.bookingId]; if (!bq || bq.state === 'CANCELLED' || bq.state === 'READY' || bq.state === 'CLEANING' || bq.state === 'CHECKOUT') continue;
        if (gq.state === 'resume') {
          var bedUid = bq.bedUids.length === 1 ? bq.bedUids[0] : bq.bedUids[(gq.m60.role === 1) ? 1 : 0];
          var bi3 = m601InstByUid(bedUid);
          if (bi3 && bi3.reserved && bi3.reserved.indexOf(gq.id) !== -1) {
            var pa = (typeof m60BFSPath === 'function') ? m60BFSPath(gq.x, gq.y, bq.zoneId, bi3) : null;
            if (pa) {
              var d3 = (typeof m60Def === 'function') ? (m60Def(bi3) || { tier: 3 }) : { tier: 3 };
              gq.zoneId = bq.zoneId; gq.stayZoneId = bq.zoneId; gq.roomUid = bedUid; gq.hadRoom = true;
              gq.path = pa.path; gq.state = 'toRoom';
              gq.timer = 18 + (d3.tier || 3) * 2 + (gq.m60.role === 1 ? 0.5 : 0); gq.timerMax = gq.timer;
              fixed++;
            }
          }
        }
      }
    } catch (e) {}
    M601.stats.lastRecover = { fixed: fixed, at: Date.now() };
    if (fixed) { try { m60Evt('recover', { fixed: fixed }); } catch (eE) {} }
    return fixed;
  }
  function m601InstHasActiveGuest(inst) {
    try { for (var i = 0; i < G.guests.length; i++) { var g = G.guests[i]; if (g && g.roomUid === inst.uid && g.state !== 'toExit' && g.state !== 'resume') return true; } } catch (e) {}
    return false;
  }

  /* ---- snapshot / restoreSnap / saveState 래핑 (기존 모듈 래퍼 체인 바깥) ---- */
  var __m601PrevSnapshot = snapshot;
  snapshot = function () {
    var s = __m601PrevSnapshot.apply(this, arguments);
    try {
      var g = m601G();
      if (s && g) {
        s.cash = m601Cent(g.cash);
        var ex = { v: 1, closeJournal: JSON.parse(JSON.stringify(m601CloseJournal())), ui: JSON.parse(JSON.stringify(M601.ui)),
          m60: m601M60Export(), meta: m601MetaClone(g), guests: {} };
        for (var i = 0; i < g.guests.length; i++) {
          var gg = g.guests[i]; if (!gg) continue;
          ex.guests[gg.id] = { m60: gg.m60 ? JSON.parse(JSON.stringify(gg.m60)) : null, m601: gg.m601 ? JSON.parse(JSON.stringify(gg.m601)) : null, m601Quest: gg.m601Quest ? JSON.parse(JSON.stringify(gg.m601Quest)) : null };
        }
        s.m601 = ex;
        s.m601DayCloseTxn = (g.m601 && g.m601.lastCloseTxn) ? g.m601.lastCloseTxn : null;
      }
    } catch (e) {}
    return s;
  };
  var __m601PrevRestoreSnap = restoreSnap;
  restoreSnap = function (snapArg) {
    var ok = __m601PrevRestoreSnap.apply(this, arguments);
    if (!ok) return ok;
    try {
      var g = m601G(); if (!g) return ok;
      if (snapArg && typeof snapArg.cash === 'number') g.cash = m601Cent(snapArg.cash);
      var ex = (snapArg && snapArg.m601 && typeof snapArg.m601 === 'object') ? snapArg.m601 : null;
      if (ex) {
        if (ex.closeJournal) m601MergeJournal(ex.closeJournal);
        if (ex.ui) M601.ui = { dockCollapsed: !!ex.ui.dockCollapsed, roadmapCollapsed: !!ex.ui.roadmapCollapsed, sideMoreClosed: !!ex.ui.sideMoreClosed };
        if (ex.meta) m601ApplyMeta(g, ex.meta);
        if (ex.guests) {
          for (var gid in ex.guests) if (Object.prototype.hasOwnProperty.call(ex.guests, gid)) {
            var rec = ex.guests[gid]; var gg = m601GuestById(gid);
            if (gg && rec) { if (rec.m60) gg.m60 = rec.m60; if (rec.m601) gg.m601 = rec.m601; if (rec.m601Quest) gg.m601Quest = rec.m601Quest; }
          }
        }
        m601M60Import(ex.m60);
      } else {
        m601M60Import(null);
      }
      try { m601RecoverOrphans(); } catch (eRO) {}
      if (m601Dom) { try { m601ApplyUiState(); } catch (eUI) {} }
    } catch (e) {}
    return ok;
  };
  var __m601PrevSaveState = saveState;
  saveState = function (force) {
    try { var g = m601G(); if (g) g.cash = m601Cent(g.cash); } catch (e) {}
    return __m601PrevSaveState.apply(this, arguments);
  };

  /* ==================================================================
   * 5) zoneId 단위 occupancy lock + HUD zoneId 카운트  (#468 P0 #1)
   * ================================================================== */
  function m601ZoneOccInfo(z) {
    var out = { zoneId: z ? z.id : null, locked: false, beds: 0, broken: 0, usable: 0, reserved: [], guestIds: [], sameBedReserved: false };
    if (!z) return out;
    try {
      for (var i = 0; i < G.instances.length; i++) {
        var it = G.instances[i]; if (!it) continue;
        if (it.x < z.x1 || it.x > z.x2 || it.y < z.y1 || it.y > z.y2) continue;
        var d = ITEM_BY_ID[it.itemId]; if (!d) continue;
        if (d.zoneTags.indexOf('bed') === -1) continue;
        out.beds++;
        if (it.state === 'broken') out.broken++;
        if (it.state === 'ready' || it.state === 'in_use') out.usable++;
        if (it.reserved && it.reserved.length) {
          out.locked = true;
          for (var r = 0; r < it.reserved.length; r++) out.reserved.push(it.reserved[r]);
        }
        if (it.state === 'in_use') out.locked = true;
      }
      if (G.guests) {
        for (var gi = 0; gi < G.guests.length; gi++) {
          var g = G.guests[gi]; if (!g) continue;
          if (g.state === 'toExit' || g.state === 'resume') continue;
          if (g.zoneId === z.id || g.stayZoneId === z.id) { out.locked = true; out.guestIds.push(g.id); }
        }
      }
    } catch (e) {}
    return out;
  }
  function m601ZoneLocked(z) { return m601ZoneOccInfo(z).locked; }
  function m601PartiesInZone(z) {
    var ids = {}; try {
      for (var pid in M60.parties) { if (!Object.prototype.hasOwnProperty.call(M60.parties, pid)) continue; var p = M60.parties[pid]; if (!p || !p.bookingId) continue; var bk = M60.bookings[p.bookingId]; if (bk && bk.zoneId === z.id && bk.state !== 'CANCELLED' && bk.state !== 'READY') ids[pid] = 1; }
    } catch (e) {}
    return Object.keys(ids);
  }

  /* ---- m60FindCandidates 래핑: 같은 객실의 다른 침대까지 점유로 간주 ---- */
  var __m601OrigFindCandidates = (typeof m60FindCandidates === 'function') ? m60FindCandidates : null;
  if (__m601OrigFindCandidates) {
    m60FindCandidates = function (type) {
      var out = __m601OrigFindCandidates.apply(this, arguments) || [];
      var res = [];
      for (var i = 0; i < out.length; i++) {
        var c = out[i]; if (!c || !c.zone) continue;
        try {
          /* 후보 침대 자체는 비어 있으나 같은 zone 에 다른 침대 예약/손님이 있으면 탈락 */
          var occ = m601ZoneOccInfo(c.zone);
          var ownReserved = false;
          for (var bi = 0; bi < c.beds.length; bi++) if (c.beds[bi].reserved && c.beds[bi].reserved.length) ownReserved = true;
          if (ownReserved || occ.locked) { try { M60.stats.zoneLocked = (M60.stats.zoneLocked || 0) + 1; } catch (eS) {} continue; }
        } catch (e) {}
        res.push(c);
      }
      return res;
    };
  }
  /* ---- freeRooms 래핑: 단일 손님도 점유된 객실(다른 침대 포함)에는 못 들어감 ---- */
  var __m601PrevFreeRooms = freeRooms;
  freeRooms = function () {
    var list = __m601PrevFreeRooms.apply(this, arguments) || [];
    var out = [];
    for (var i = 0; i < list.length; i++) {
      var r = list[i]; if (!r || !r.zone) continue;
      try { if (m601ZoneOccInfo(r.zone).locked) { try { M60.stats.strangerBlocked++; } catch (eS) {} continue; } } catch (e) {}
      out.push(r);
    }
    return out;
  };

  /* ---- m60TryBook 전체 원자 롤백 버전 ---- */
  function m601GuestRollSnap(g) {
    if (!g) return null;
    return { state: g.state, x: g.x, y: g.y, timer: g.timer, timerMax: g.timerMax, zoneId: g.zoneId, stayZoneId: g.stayZoneId,
      roomUid: g.roomUid, roomTier: g.roomTier, comfort: g.comfort, hadRoom: g.hadRoom, path: g.path ? JSON.parse(JSON.stringify(g.path)) : [],
      bubble: g.bubble, bubbleT: g.bubbleT, paid: g.paid, satisfaction: g.satisfaction, frontUid: g.frontUid };
  }
  function m601GuestRollRestore(g, s) {
    if (!g || !s) return;
    for (var k in s) if (Object.prototype.hasOwnProperty.call(s, k)) g[k] = s[k];
  }
  function m601TryBook(party, initiator) {
    if (typeof G === 'undefined' || !G) return { ok: false, reason: 'noG' };
    try { if (typeof m60Ensure === 'function' && !m60Ensure()) return { ok: false, reason: 'noG' }; } catch (e) {}
    if (party.bookingId && M60.bookings[party.bookingId]) {
      var eb = M60.bookings[party.bookingId];
      if (eb.state !== M60_STATE.CANCELLED && eb.state !== M60_STATE.FAILED) return { ok: true, booking: eb, already: true };
    }
    var ga = m60MemberOf(party, 0), gb = m60MemberOf(party, 1);
    if (!ga || !gb) return { ok: false, reason: 'missing' };
    if (ga.state === 'toExit' || gb.state === 'toExit' || ga.state === 'resume' || gb.state === 'resume') return { ok: false, reason: 'exiting' };
    var cands = m60FindCandidates(party.type);
    for (var ci = 0; ci < cands.length; ci++) {
      var cand = cands[ci];
      /* 후보 재검증: 같은 침대 + 같은 zone 점유까지 원자 확인 */
      var freeOk = true;
      for (var bi = 0; bi < cand.beds.length; bi++) {
        var inst = cand.beds[bi];
        if (!inst || !inst.reserved || inst.reserved.length !== 0) { freeOk = false; break; }
        if (inst.state !== 'ready' && inst.state !== 'in_use') { freeOk = false; break; }
        var d = m60Def(inst); if (!d || (d.capacity || 1) < (cand.beds.length === 1 ? 2 : 1)) { freeOk = false; break; }
      }
      try {
        if (freeOk) {
          var occ = m601ZoneOccInfo(cand.zone);
          /* 다른 침대의 예약/사용 중이면 탈락 (이 후보의 침대는 아직 비어 있으므로 occ.locked = 같은 객실 다른 침대 점유) */
          if (occ.locked) freeOk = false;
        }
      } catch (eO) {}
      if (!freeOk) { try { M60.stats.overbookBlocked++; } catch (eS0) {} continue; }
      var pa = m60BFSPath(ga.x, ga.y, cand.zone.id, m60BedForMember(cand, 0)); if (!pa) continue;
      var pb = m60BFSPath(gb.x, gb.y, cand.zone.id, m60BedForMember(cand, 1)); if (!pb) continue;

      /* 전체 스냅샷 — 침대뿐 아니라 현금/매출/통계/멤버 상태/파티/목표까지 원자 롤백 */
      var fullSnap = null;
      var booking = null;
      try {
        fullSnap = {
          cash: G.cash, daily: JSON.parse(JSON.stringify(G.daily)), stats: JSON.parse(JSON.stringify(G.stats)),
          goals: JSON.parse(JSON.stringify(G.goals || {})), m46: G.m46 ? JSON.parse(JSON.stringify(G.m46)) : null,
          m60stats: JSON.parse(JSON.stringify(M60.stats)), seq: M60.seq, saveRev: G.saveRev,
          repLength: 0, rep: null,
          ga: m601GuestRollSnap(ga), gb: m601GuestRollSnap(gb),
          partyBk: party.bookingId, partyState: party.state, partyTip: party.tipGiven,
          lastReport: G.lastReport ? JSON.parse(JSON.stringify(G.lastReport)) : null,
          histLen: (G.history || []).length,
          beds: cand.beds.map(function (b) { return { b: b, res: b.reserved.slice(), state: b.state }; })
        };
        try { fullSnap.rep = JSON.parse(JSON.stringify(G.rep || null)); } catch (eRep) {}
        booking = {
          id: 'bk_' + (++M60.seq), partyId: party.id, type: party.type, family: cand.family,
          zoneId: cand.zone.id, roomUid: cand.beds[0].uid, bedUids: cand.beds.map(function (b) { return b.uid; }),
          slotIds: cand.slots.slice(), bedKind: (cand.family === 'queen' ? 'queen' : 'twin'),
          memberIds: [ga.id, gb.id], state: M60_STATE.RESERVING, history: [M60_STATE.RESERVING],
          createdAt: Date.now(), day: G.day + (G.gameTime ? Math.round(G.gameTime / DAY_SECONDS * 10) / 10 : 0),
          fee: 0, baseRate: 0, paid: 0, payCount: 0, checkoutIds: {}, checkoutCount: 0, roomCheckouts: 0, cleanJobs: 0, cleanJobIds: {},
          stayAt: null, doneAt: null, hearts: 0, lines: [], waves: 0, wave: null, tipGiven: false, powerMult: 1.25
        };
        if (cand.beds.length === 1) {
          var b0 = cand.beds[0];
          b0.reserved = [ga.id, gb.id];
          b0.state = 'in_use';
        } else {
          cand.beds[0].reserved.push(ga.id); cand.beds[0].state = 'in_use';
          cand.beds[1].reserved.push(gb.id); cand.beds[1].state = 'in_use';
        }
        /* 불변식 재검증 — 위반 시 전체 롤백 */
        var bad = false;
        for (var vi = 0; vi < cand.beds.length; vi++) {
          var vb = cand.beds[vi]; var vdef = m60Def(vb);
          if (vb.reserved.length > (vdef.capacity || 1)) { bad = true; break; }
          for (var ri = 0; ri < vb.reserved.length; ri++) {
            var rid = vb.reserved[ri];
            if (rid !== ga.id && rid !== gb.id) { bad = true; break; }
          }
          if (bad) break;
        }
        if (!bad) {
          /* 같은 zone 에 다른 예약/손님이 끼어들었는지 최종 확인 */
          try {
            var occ2 = m601ZoneOccInfo(cand.zone);
            var otherReserved = 0;
            for (var rr = 0; rr < occ2.reserved.length; rr++) if (occ2.reserved[rr] !== ga.id && occ2.reserved[rr] !== gb.id) otherReserved++;
            for (var gg = 0; gg < occ2.guestIds.length; gg++) if (occ2.guestIds[gg] !== ga.id && occ2.guestIds[gg] !== gb.id) otherReserved++;
            if (otherReserved > 0) bad = true;
          } catch (eO2) {}
        }
        if (bad) throw new Error('invariant');
        var base = roomRate(cand.zone);
        var fee = Math.round(base * 1.5);
        booking.baseRate = base; booking.fee = fee;
        addRevenue('room', fee);
        booking.paid = fee; booking.payCount = 1;
        ga.paid += fee;
        M60.stats.feeTotal += fee;
        M60.stats.lastFee = { base: base, fee: fee, mult: 1.5, zoneId: cand.zone.id, family: cand.family };
        try { addFloat((ga.x + 0.5) * TILE, ga.y * TILE, '+' + fee + '원', '#d9931c'); } catch (eF) {}
        /* 테스트 주입: 결제 이후 실패해도 현금/매출/멤버/침대 모두 원자 롤백되어야 한다 */
        if (M601.test && M601.test.failTryBookAfterPay) throw new Error('injected_after_pay');
        m60BindMember(ga, booking, 0, pa);
        m60BindMember(gb, booking, 1, pb);
        booking.state = M60_STATE.RESERVED; booking.history.push(M60_STATE.RESERVED);
        booking.state = M60_STATE.CHECKIN; booking.history.push(M60_STATE.CHECKIN);
        M60.bookings[booking.id] = booking; party.bookingId = booking.id; party.state = 'BOOKED';
        M60.stats.bookings++;
        try { G.stats.checkins++; if (G.stats.uniqueKinds[ga.kindId]) G.stats.returnGuests++; else G.stats.uniqueKinds[ga.kindId] = 1; } catch (eS) {}
        try { checkGoals(); } catch (eG) {}
        m60Evt('book', { id: booking.id, party: party.id, zone: cand.zone.id, family: cand.family, fee: fee });
        return { ok: true, booking: booking };
      } catch (err) {
        /* 전체 원자 롤백 */
        try {
          for (var si = 0; si < fullSnap.beds.length; si++) { fullSnap.beds[si].b.reserved = fullSnap.beds[si].res.slice(); fullSnap.beds[si].b.state = fullSnap.beds[si].state; }
          G.cash = fullSnap.cash; G.daily = fullSnap.daily; G.stats = fullSnap.stats; G.goals = fullSnap.goals;
          if (fullSnap.m46 !== null) G.m46 = fullSnap.m46;
          if (fullSnap.rep !== null) G.rep = fullSnap.rep;
          M60.stats = fullSnap.m60stats; M60.seq = fullSnap.seq;
          if (booking && M60.bookings[booking.id]) delete M60.bookings[booking.id];
          party.bookingId = fullSnap.partyBk; party.state = fullSnap.partyState; party.tipGiven = fullSnap.partyTip;
          m601GuestRollRestore(ga, fullSnap.ga); m601GuestRollRestore(gb, fullSnap.gb);
          G.lastReport = fullSnap.lastReport; if (G.history && G.history.length > fullSnap.histLen) G.history.length = fullSnap.histLen;
          M60.stats.rollbacks = (fullSnap.m60stats && fullSnap.m60stats.rollbacks ? fullSnap.m60stats.rollbacks : 0) + 1;
        } catch (eR) {}
        m60Evt('rollback', { cand: cand.family, err: String(err && err.message || err), full: true });
        return { ok: false, reason: 'rollback' };
      }
    }
    return { ok: false, reason: 'noroom' };
  }
  /* m60 내부 호출(guestCheckin 래퍼 등)은 전역 식별자 재대입으로 m601TryBook 을 쓰게 된다 */
  if (typeof m60TryBook === 'function') { try { m60TryBook = m601TryBook; } catch (eTB) {} }

  /* ==================================================================
   * 6) HUD zoneId 카운트 · 👥 간격 · 3명 잘림  (#468 P1 / A2)
   * ================================================================== */
  var __m601OrigM60HudInfo = (typeof m60HudInfo === 'function') ? m60HudInfo : null;
  if (__m601OrigM60HudInfo) {
    m60HudInfo = function () {
      var h = __m601OrigM60HudInfo.apply(this, arguments);
      try {
        if (typeof G !== 'undefined' && G && G.guests) {
          var op = 0, roomZones = {};
          for (var i = 0; i < G.zones.length; i++) { var z = G.zones[i]; if (z && z.type === 'room' && z.status === 'valid') { op++; roomZones[z.id] = 1; } }
          var roomSet = {}, pax = 0;
          for (var j = 0; j < G.guests.length; j++) {
            var g = G.guests[j]; if (!g) continue;
            if (g.m53cut || String(g.id).indexOf('c53_') === 0) continue;
            var st = g.state;
            if (st === 'toExit' || st === 'resume') continue;
            if (st === 'toRoom' || st === 'inRoom') {
              var zid = g.zoneId || g.stayZoneId || null;
              if (!zid && g.roomUid) { try { var it = instByUid(g.roomUid); if (it) { var zz = zoneAt(it.x, it.y); if (zz) zid = zz.id; } } catch (e0) {} }
              if (!zid || !roomZones[zid]) continue;
              roomSet[zid] = 1; pax++;
            }
          }
          var rooms = Object.keys(roomSet).length;
          if (rooms > op) rooms = op;
          h.op = op; h.rooms = rooms; h.inRoom = rooms; h.pax = pax; h.roomIds = Object.keys(roomSet);
          h.text = '🏨' + rooms + '/' + op + (pax > 0 ? ('·👥' + pax + '명') : '') + (h.teams > 0 ? ('·⏳' + h.teams + '팀') : '');
          h.title = '객실 ' + rooms + '/' + op + ' · 투숙 ' + pax + '명 · 대기 ' + h.teams + '팀' + (h.waitGuests > 0 ? ('(' + h.waitGuests + '명)') : '');
        }
      } catch (e) {}
      return h;
    };
  }
  function m601RenderHudPill() {
    if (!m601Dom) return;
    var el = document.getElementById('guestPill'); if (!el) return;
    var t = el.textContent || '';
    if (!t || el.getAttribute('data-m601html') === t) return;
    /* textContent 는 '🏨X/Y·👥Z명·⏳W팀' 그대로 유지하고, 아이콘/구분점만 span 으로 감싸 간격을 보정 */
    if (t.length > 40) return;
    var safe = m601Esc(t).replace(/🏨/g, '<span class="m601-hico">🏨</span>')
      .replace(/👥/g, '<span class="m601-hico m601-hico-gap">👥</span>')
      .replace(/⏳/g, '<span class="m601-hico m601-hico-gap">⏳</span>')
      .replace(/·/g, '<span class="m601-hdot">·</span>');
    el.innerHTML = '<span class="m601-hudwrap">' + safe + '</span>';
    el.setAttribute('data-m601html', t);
  }

  /* ==================================================================
   * 7) 고장 침대 · 객실 상태 카드 · 튜토리얼 회귀 금지 · 바 전담 서버  (B3/B4)
   * ================================================================== */
  function m601RoomStatus(z) {
    var out = { zoneId: z ? z.id : null, open: !!(z && z.status === 'valid'), capacity: 0, occupied: 0, broken: 0, clean: z ? Math.round(z.clean || 0) : 0,
      beds: 0, usable: 0, brokenBed: false, reason: '', label: '' };
    if (!z) return out;
    try {
      for (var i = 0; i < G.instances.length; i++) {
        var it = G.instances[i]; if (!it) continue;
        if (it.x < z.x1 || it.x > z.x2 || it.y < z.y1 || it.y > z.y2) continue;
        var d = ITEM_BY_ID[it.itemId]; if (!d || d.zoneTags.indexOf('bed') === -1) continue;
        out.beds++;
        if (it.state === 'broken') out.broken++;
        if (it.state === 'ready' || it.state === 'in_use') { out.usable++; out.capacity += (d.capacity || 1); out.occupied += (it.reserved ? it.reserved.length : 0); }
      }
      out.brokenBed = !!(z.type === 'room' && z.status !== 'valid' && (z.reasonCodes || []).indexOf('missing_furniture') !== -1 && out.broken > 0 && out.usable === 0);
      if (out.brokenBed) { out.reason = '침대 고장 · 수리공 180원 부르기'; out.label = out.reason; }
      else if (!out.open) out.label = '영업중지';
      else out.label = '영업중';
    } catch (e) {}
    return out;
  }
  function m601ReasonLabel(z, r) {
    try { if (!z || r !== 'missing_furniture') return null; var st = m601RoomStatus(z); if (st.brokenBed) return '침대 고장 · 수리공 180원 부르기'; } catch (e) {}
    return null;
  }
  function m601BrokenBedZones() {
    var out = [];
    try { var zs = m601Zones(); for (var i = 0; i < zs.length; i++) { var st = m601RoomStatus(zs[i]); if (st.brokenBed) out.push({ zone: zs[i], status: st }); } } catch (e) {}
    return out;
  }
  function m601CallRepair(zoneId) {
    var g = m601G(); if (!g) return { ok: false, reason: 'noG' };
    var hasRepair = false; try { hasRepair = (typeof staffCount === 'function') && staffCount('repair') > 0; } catch (e) {}
    var cost = 0, hired = null;
    if (!hasRepair) {
      try { cost = (typeof hireCost === 'function') ? hireCost('repair') : 180; } catch (e0) { cost = 180; }
      if (g.cash < cost) { m601Toast('💰 코인이 부족해요 (수리공 ' + cost + '원)'); return { ok: false, reason: 'cash', cost: cost }; }
      try { hired = hireStaff('repair'); } catch (e1) { hired = null; }
      if (!hired) return { ok: false, reason: 'hire', cost: cost };
      M601.stats.repairsCalled++;
    }
    var queued = 0;
    try {
      var z = zoneId ? zoneById(zoneId) : null;
      for (var i = 0; i < g.instances.length; i++) {
        var it = g.instances[i]; if (!it || it.state !== 'broken') continue;
        if (z && (it.x < z.x1 || it.x > z.x2 || it.y < z.y1 || it.y > z.y2)) continue;
        var exists = false;
        for (var j = 0; j < g.jobs.length; j++) if (g.jobs[j] && g.jobs[j].kind === 'repair' && g.jobs[j].targetUid === it.uid && g.jobs[j].state !== 'done') { exists = true; break; }
        if (!exists) { try { enqueueJob('repair', it.uid, zoneId || null); queued++; } catch (e2) {} }
      }
      try { retryBlockedJobs(); } catch (e3) {}
      try { updateHud(); } catch (e4) {}
      try { saveState(true); } catch (e5) {}
    } catch (e) {}
    m601Toast(hired ? ('🔧 수리공을 불렀어요 (' + m601Num(cost) + '원) — 고장 난 침대를 고쳐요!') : '🔧 수리공이 고장 난 침대를 고치러 갑니다');
    return { ok: true, hired: !!hired, cost: cost, queued: queued };
  }
  function m601TutHwmSet(n) {
    try { var meta = m601Meta(); if (!meta) return; if (!(meta.tutHwm >= n)) meta.tutHwm = n; } catch (e) {}
  }
  /* ---- m46StepInfo 래핑: 완료한 단계보다 뒤로 절대 되돌아가지 않는다 (고장/철거 회귀 금지) ---- */
  var __m601OrigM46StepInfo = (typeof m46StepInfo === 'function') ? m46StepInfo : null;
  if (__m601OrigM46StepInfo) {
    m46StepInfo = function () {
      var info = __m601OrigM46StepInfo.apply(this, arguments);
      try {
        if (typeof G === 'undefined' || !G) return info;
        if (G.tutDone) return null;                      /* 완료된 튜토리얼은 절대 되살리지 않는다 */
        if (!info) return info;
        if (G.startMode !== 'goshiwon') return info;
        var meta = m601Meta(); if (!meta) return info;
        var hwm = meta.tutHwm || 0;
        if (info.key !== 'done' && info.n > hwm) { meta.tutHwm = info.n; hwm = info.n; }
        if (info.key !== 'done' && info.n < hwm) {
          var keyOf = { 1: 'welcome', 2: 'room', 3: 'corridor', 4: 'restaurant', 5: 'upgrade' };
          return { n: hwm, key: keyOf[hwm] || info.key, held: true };
        }
      } catch (e) {}
      return info;
    };
  }
  /* ---- m35NextGoal 래핑: 고장 침대 객실은 '침대 고장 · 수리공 180원 부르기' 단일 목표 + 원터치 ---- */
  var __m601OrigNextGoal = (typeof m35NextGoal === 'function') ? m35NextGoal : null;
  if (__m601OrigNextGoal) {
    m35NextGoal = function () {
      try {
        var bb = m601BrokenBedZones();
        if (bb.length) {
          var z0 = bb[0].zone;
          return { key: 'brokenbed:' + z0.id, msg: '🔧 침대 고장 · 수리공 180원 부르기', btn: '수리공 부르기', m601: 'brokenbed',
            run: function () {
              try { selected = { kind: 'zone', id: z0.id }; inspectorOpen = true; inspectPanel.classList.add('show'); updateInspector(); } catch (e0) {}
              try { var cx = (z0.x1 + z0.x2 + 1) / 2, cy = (z0.y1 + z0.y2 + 1) / 2; if (view3d && view3d.focusTile) view3d.focusTile(cx, cy, Math.max(z0.x2 - z0.x1 + 1, z0.y2 - z0.y1 + 1) / 2 + 1); } catch (e1) {}
              m601CallRepair(z0.id);
            } };
        }
      } catch (e) {}
      var g = __m601OrigNextGoal.apply(this, arguments);
      try { if (g && typeof g.msg === 'string' && g.msg.indexOf('🎯 ') === 0) { g.msg = g.msg.slice(2); } } catch (e2) {}
      return g;
    };
  }
  function m601BarSplitNeeded() {
    try {
      var bar = false, rest = false;
      for (var i = 0; i < G.zones.length; i++) { var z = G.zones[i]; if (!z || z.status !== 'valid') continue; if (z.type === 'bar') bar = true; else if (z.type === 'restaurant') rest = true; }
      if (!bar || !rest) return false;
      var servers = 0; for (var j = 0; j < G.staff.length; j++) if (G.staff[j] && G.staff[j].role === 'server') servers++;
      return servers < 2;
    } catch (e) { return false; }
  }
  function m601HireServer() {
    var g = m601G(); if (!g) return { ok: false };
    var cost = 0; try { cost = hireCost('server'); } catch (e) { cost = 170; }
    if (g.cash < cost) { m601Toast('💰 코인이 부족해요 (서버 ' + m601Num(cost) + '원)'); return { ok: false, reason: 'cash', cost: cost }; }
    var s = null; try { s = hireStaff('server'); } catch (e2) { s = null; }
    if (!s) return { ok: false, reason: 'hire' };
    M601.stats.barHires++;
    m601Toast('🍹 바 전담 서버를 채용했어요 (' + m601Num(cost) + '원)');
    try { updateHud(); } catch (e3) {}
    try { saveState(true); } catch (e4) {}
    return { ok: true, staffId: s.id, cost: cost };
  }

  /* ==================================================================
   * 8) 3★ 객실 침대 싱글/퀸/트윈 직접 교체 UI (차액 미리 표시)  (#468 P1)
   * ================================================================== */
  var M601_BED_KINDS = {
    single: { id: 'bed_014', label: '싱글', size: '1×2' },
    queen: { id: 'bed_013', label: '퀸', size: '2×2' },
    twin: { id: 'bed_016', label: '트윈', size: '2×2' }
  };
  function m601KindOfBed(inst) {
    try {
      var k = (typeof m60BedKind === 'function') ? m60BedKind(inst) : null;
      if (k === 'queen' || k === 'twin' || k === 'single') return k;
      var d = ITEM_BY_ID[inst.itemId]; if (d && (d.capacity || 1) >= 2) return (d.baseItemId === 'bed_016' || d.id === 'bed_016') ? 'twin' : 'queen';
      return 'single';
    } catch (e) { return 'single'; }
  }
  function m601FindRoomBed(z) {
    var best = null, bestTier = 0;
    try {
      for (var i = 0; i < G.instances.length; i++) {
        var it = G.instances[i]; if (!it) continue;
        if (it.x < z.x1 || it.x > z.x2 || it.y < z.y1 || it.y > z.y2) continue;
        var d = ITEM_BY_ID[it.itemId]; if (!d || d.zoneTags.indexOf('bed') === -1) continue;
        if (!best || (d.tier || 1) > bestTier) { best = it; bestTier = d.tier || 1; }
      }
    } catch (e) {}
    return best;
  }
  function m601BedSwapOptions(z) {
    var out = [];
    if (!z || z.type !== 'room') return out;
    var oldInst = m601FindRoomBed(z);
    var curKind = oldInst ? m601KindOfBed(oldInst) : null;
    var occ = m601ZoneOccInfo(z);
    var occupied = false;
    try {
      if (occ.locked) occupied = true;
      if (G.guests) for (var gi = 0; gi < G.guests.length; gi++) { var gg = G.guests[gi]; if (!gg) continue; if (gg.state === 'toExit' || gg.state === 'resume') continue; if (gg.zoneId === z.id || gg.stayZoneId === z.id) { occupied = true; break; } }
    } catch (e) {}
    var kinds = ['single', 'queen', 'twin'];
    for (var ki = 0; ki < kinds.length; ki++) {
      var kind = kinds[ki], kd = M601_BED_KINDS[kind], def = ITEM_BY_ID[kd.id];
      var o = { kind: kind, label: kd.label, size: kd.size, itemId: kd.id, itemName: def ? def.name : kd.id, cur: kind === curKind, curKind: curKind,
        price: def ? def.price : 0, refund: 0, diff: 0, diffText: '', can: false, reason: '', spot: null, oldInst: oldInst, zoneId: z.id };
      try {
        var basis = oldInst ? ((oldInst.paidCost !== undefined && oldInst.paidCost !== null) ? oldInst.paidCost : oldInst.paidPrice) : 0;
        var txBasis = oldInst ? String(oldInst.paidTxId || '') : '';
        if (txBasis.indexOf('tx_starter_') === 0 || txBasis.indexOf('tx_gift_') === 0) basis = 0;
        o.refund = Math.floor((basis || 0) * (typeof DEMOLISH_REFUND !== 'undefined' ? DEMOLISH_REFUND : 1));
        o.diff = Math.round(o.price - o.refund);
        o.diffText = (o.diff === 0) ? '차액 0원' : ((o.diff > 0 ? '차액 +' : '차액 ') + m601Num(o.diff) + '원');
      } catch (eD) {}
      if (!oldInst) { o.reason = '객실에 침대가 없어요'; }
      else if (o.cur) { o.reason = '이미 ' + kd.label + ' 침대예요'; }
      else if (!def) { o.reason = '침대 정보를 찾을 수 없어요'; }
      else if (def.unlockStage && typeof cityStage === 'function' && def.unlockStage > cityStage()) { o.reason = '🔒 ' + def.unlockStage + '단계에 해금되는 침대예요'; }
      else if (occupied) { o.reason = '손님이 있는 객실은 교체할 수 없어요'; }
      else if (G.cash + o.refund < o.price) { o.reason = '코인이 부족해요 (필요 ' + m601Num(o.price - o.refund) + '원)'; }
      else {
        /* 배치 가능한 자리 탐색 + 빈 객실·접근 경로 사전 검증 */
        var spots = m601FindBedSpots(z, kd.id, oldInst);
        if (!spots.length) { o.reason = '새 침대를 놓을 자리가 부족해요'; }
        else {
          var firstReason = '';
          for (var si = 0; si < spots.length; si++) {
            var sp = spots[si];
            var proto = { uid: oldInst.uid, itemId: kd.id, x: sp.x, y: sp.y, rot: 0, state: 'ready', reserved: [], paidPrice: o.price, paidCost: o.price, paidTxId: 'tx_probe', source: 'paid', progress: 1, broken: false };
            var chk = m601ProbeBedSpot(z, oldInst, proto);
            if (chk.ok) { o.can = true; o.spot = { x: sp.x, y: sp.y, rot: 0 }; break; }
            if (!firstReason) firstReason = chk.reason || '배치할 수 없어요';
          }
          if (!o.can) o.reason = firstReason || '배치할 수 없어요';
        }
      }
      out.push(o);
    }
    return out;
  }
  function m601FindBedSpots(z, newId, oldInst) {
    var spots = [];
    try {
      var def = ITEM_BY_ID[newId]; if (!def) return spots;
      var fp = rotFootprint(def, 0);
      var w = 0, h = 0;
      for (var i = 0; i < fp.length; i++) { if (fp[i][0] + 1 > w) w = fp[i][0] + 1; if (fp[i][1] + 1 > h) h = fp[i][1] + 1; }
      var occupied = {};
      for (var k = 0; k < G.instances.length; k++) {
        var it = G.instances[k]; if (!it || it === oldInst) continue;
        var cs = instCells(it); for (var c = 0; c < cs.length; c++) occupied[cs[c][0] + ',' + cs[c][1]] = 1;
      }
      for (var y = z.y1; y <= z.y2 - h + 1; y++) {
        for (var x = z.x1; x <= z.x2 - w + 1; x++) {
          var ok = true;
          for (var j = 0; j < fp.length; j++) {
            var cx = x + fp[j][0], cy = y + fp[j][1];
            if (cx < z.x1 || cx > z.x2 || cy < z.y1 || cy > z.y2) { ok = false; break; }
            if (occupied[cx + ',' + cy]) { ok = false; break; }
            var t = G.tiles[cy] && G.tiles[cy][cx];
            if (!t || t.wall || t.door || t.floor === 'road') { ok = false; break; }
          }
          if (ok) spots.push({ x: x, y: y, rot: 0, dist: oldInst ? (Math.abs(x - oldInst.x) + Math.abs(y - oldInst.y)) : 0 });
        }
      }
      spots.sort(function (a, b) { return a.dist - b.dist; });
    } catch (e) {}
    return spots;
  }
  function m601ProbeBedSpot(z, oldInst, proto) {
    var idx = -1, ok = false, reason = '';
    try {
      idx = G.instances.indexOf(oldInst);
      if (idx >= 0) G.instances.splice(idx, 1);
      G.instances.push(proto);
      reindexInstances();
      var reach = computeReach(null);
      validateZone(z, reach);
      if (z.status === 'valid') {
        var actor = { isGuest: true, zoneId: z.id };
        var st = walkableNear(G.entry.x, G.entry.y, actor) || walkableNear(G.entry.x, G.entry.y, null);
        var acc = instAccess(proto);
        if (st) for (var i = 0; i < acc.length; i++) {
          if (!canWalk(acc[i][0], acc[i][1], actor)) continue;
          if (bfsPath(st.x, st.y, acc[i][0], acc[i][1], actor)) { ok = true; break; }
        }
        if (!ok) reason = '접근 경로가 막혀요';
      } else {
        var rcs = z.reasonCodes || [];
        reason = rcs.indexOf('missing_furniture') !== -1 ? '방에 침대가 필요해요' : (rcs.indexOf('disconnected') !== -1 ? '통로가 막혀요' : '객실 구조가 깨져요');
      }
    } catch (e) { ok = false; reason = '검증 오류'; }
    try {
      var ni = G.instances.indexOf(proto); if (ni >= 0) G.instances.splice(ni, 1);
      if (idx >= 0) G.instances.splice(idx, 0, oldInst);
      reindexInstances(); refreshZones();
    } catch (e2) {}
    return { ok: ok, reason: reason };
  }
  function m601BedSwap(zid, kind, dryRun) {
    var g = m601G(); if (!g) return { ok: false, reason: 'noG' };
    var z = (typeof zoneById === 'function') ? zoneById(zid) : null;
    if (!z || z.type !== 'room') return { ok: false, reason: '객실을 찾을 수 없어요' };
    var opts = m601BedSwapOptions(z);
    var opt = null;
    for (var i = 0; i < opts.length; i++) if (opts[i].kind === kind) opt = opts[i];
    if (!opt) return { ok: false, reason: '지원하지 않는 침대 종류예요' };
    if (dryRun) return opt;
    if (!opt.can) { m601Toast('⚠ ' + opt.reason); return { ok: false, reason: opt.reason, opt: opt }; }
    var oldInst = opt.oldInst, spot = opt.spot, kd = M601_BED_KINDS[kind];
    try {
      /* 기존 침대 제거 + 관련 작업 정리 */
      for (var j = g.jobs.length - 1; j >= 0; j--) {
        if (g.jobs[j] && g.jobs[j].targetUid === oldInst.uid) {
          var jid = g.jobs[j].id;
          for (var si = 0; si < g.staff.length; si++) { if (g.staff[si] && g.staff[si].jobId === jid) { g.staff[si].jobId = null; g.staff[si].state = 'idle'; g.staff[si].path = []; g.staff[si].bubble = ''; g.staff[si].bubbleT = 0; } }
          g.jobs.splice(j, 1);
        }
      }
      var oi = g.instances.indexOf(oldInst);
      if (oi >= 0) g.instances.splice(oi, 1);
      /* 차액 정산 (기존 환급 - 새 가격) */
      if (opt.refund) { g.cash = m601Cent(g.cash + opt.refund); g.daily.refunds = m601Cent((g.daily.refunds || 0) + opt.refund); }
      g.cash = m601Cent(g.cash - opt.price); g.daily.capex = m601Cent((g.daily.capex || 0) + opt.price);
      var txId = 'tx_' + (++g.seq);
      var newInst = { uid: 'i_' + (++g.seq), itemId: kd.id, x: spot.x, y: spot.y, rot: 0, state: 'ready', paidPrice: opt.price, paidTxId: txId, paidCost: opt.price, source: 'paid', reserved: [], progress: 1, broken: false };
      g.instances.push(newInst);
      try { reindexInstances(); } catch (eR) {}
      try { bumpTopology(); } catch (eB) {}
      var z2 = zoneById(zid);
      var finalOk = !!(z2 && z2.status === 'valid');
      if (!finalOk) {
        /* 안전 롤백: 검증 실패 시 원상 복구 */
        g.instances.splice(g.instances.indexOf(newInst), 1);
        g.instances.splice(oi, 0, oldInst);
        try { reindexInstances(); bumpTopology(); } catch (eB2) {}
        m601Toast('⚠ 객실 구조가 깨져 교체할 수 없어요');
        return { ok: false, reason: '교체 후 객실이 무효가 돼요' };
      }
      try { updateHud(); } catch (eH) {}
      try { saveState(true); } catch (eS) {}
      M601.stats.bedSwaps++;
      M601.stats.lastBedSwap = { zoneId: zid, from: opt.curKind, to: kind, itemId: kd.id, diff: opt.diff, refund: opt.refund, price: opt.price, uid: newInst.uid, at: Date.now() };
      m601Toast('🛏️ ' + kd.label + ' 침대로 교체했어요 (' + opt.diffText + ')');
      return { ok: true, kind: kind, itemId: kd.id, uid: newInst.uid, diff: opt.diff, refund: opt.refund, price: opt.price };
    } catch (e) {
      m601Toast('⚠ 침대 교체 중 문제가 생겼어요');
      return { ok: false, reason: 'err:' + String(e && e.message || e) };
    }
  }

  /* ---- 인스펙터 HTML ---- */
  function m601RoomInspectorHtml(z) {
    var h = '';
    var st = m601RoomStatus(z);
    h += '<div class="m601-roomstat" data-zone="' + m601Esc(z.id) + '">' +
      '<div class="m601-rs-row">' +
        '<span class="m601-rs ' + (st.open ? 'on' : 'off') + '">' + (st.open ? '🟢 영업중' : '🔴 영업중지') + '</span>' +
        '<span class="m601-rs">👥 정원 ' + st.capacity + '명 · 투숙 ' + st.occupied + '명</span>' +
        '<span class="m601-rs ' + (st.broken ? 'warn' : '') + '">🔧 고장 ' + st.broken + '</span>' +
        '<span class="m601-rs">🧹 청소 ' + st.clean + '%</span>' +
      '</div>';
    if (st.brokenBed) {
      h += '<button type="button" class="sub-btn m601-repair-btn" data-m601repair="' + m601Esc(z.id) + '">🔧 침대 고장 · 수리공 180원 부르기</button>';
    }
    h += '</div>';
    /* 3★ 객실(또는 3★ 침대 보유 객실): 동일 등급 싱글/퀸/트윈 직접 교체 */
    var oldBed = m601FindRoomBed(z);
    var tier3 = false;
    try { if (oldBed) { var dd = ITEM_BY_ID[oldBed.itemId]; tier3 = !!(dd && (dd.tier || 1) >= 3); } } catch (e) {}
    if (z.grade >= 3 || tier3) {
      var opts = m601BedSwapOptions(z);
      var curKind = opts.length ? opts[0].curKind : null;
      h += '<div class="m601-bedswap" data-zone="' + m601Esc(z.id) + '">' +
        '<div class="m601-bs-title">🛏️ 3★ 침대 종류 <small>(동일 등급 직접 교체)</small></div><div class="m601-bs-row">';
      for (var i = 0; i < opts.length; i++) {
        var o = opts[i];
        var cls = 'm601-bs-btn' + (o.cur ? ' on' : '') + (o.can ? '' : ' blocked');
        var tip = o.cur ? '현재 침대예요' : (o.can ? ('교체 · ' + o.diffText) : o.reason);
        h += '<button type="button" class="' + cls + '" data-m601bed="' + o.kind + '" data-zone="' + m601Esc(z.id) + '" title="' + m601Esc(tip) + '">' +
          '<b>' + o.label + '</b> <small>' + o.size + '</small><em>' + (o.cur ? '사용 중' : m601Esc(o.can ? o.diffText : '교체 불가')) + '</em></button>';
      }
      h += '</div>';
      if (curKind) h += '<div class="m601-bs-note">현재: ' + m601Esc(M601_BED_KINDS[curKind] ? M601_BED_KINDS[curKind].label : curKind) + ' · 빈 객실·접근 경로 사전 검증 후 교체</div>';
      h += '</div>';
    }
    return h;
  }
  function m601BarBadgeHtml(z) {
    if (!m601BarSplitNeeded()) return '';
    return '<div class="m601-barbox"><button type="button" class="sub-btn m601-bar-btn" data-m601bar="1">🍹 바 전담 서버 추천 · 1탭 채용</button></div>';
  }

  /* ==================================================================
   * 9) 오프닝 3컷 고정 (C1) + m49 훅
   * ================================================================== */
  function m601OpeningLines() {
    try {
      if (M601.replayOpening) return null;
      var g = m601G();
      if (!g) return null;
      if (g.startMode !== 'goshiwon' || g.tutDone) return null;
      var st = null; try { st = window.__HA_M49__ && window.__HA_M49__.openingState ? window.__HA_M49__.openingState() : null; } catch (e0) {}
      if (st && st.mode === 'replay') return null;
      var gm = M601_OPENING_GUEST;
      return [
        '이 호텔, 다시 열어보자!',
        '「' + gm.name + '」 — ' + gm.story,
        '첫 팁 +3원 — 작은 팁 하나가 호텔의 첫 마음이 돼요!'
      ];
    } catch (e) { return null; }
  }
  function m601OnOpeningCut(idx) {
    try {
      if (!m601Dom || M601.replayOpening) return;
      var ov = document.getElementById('m49Opening'); if (!ov) return;
      ov.setAttribute('data-m601cut', String(idx + 1));
      var ribbon = ov.querySelector('.m49-ribbon span');
      if (ribbon) ribbon.textContent = '🎀 몽실 지배인의 첫 인사 · ' + (idx + 1) + '/3';
      var nm = ov.querySelector('.m49-open-name');
      var pt = document.getElementById('m49OpenPortrait');
      if (idx === 0) {
        if (nm) nm.innerHTML = '<b>몽실</b><small>호텔 지배인</small>';
      } else if (idx === 1) {
        /* M6.4 [동명님 #13737] — 오프닝 컷2 첫 손님 「하늘」: 이모지(🧳) 대신 몽실과 같은 파스텔 일러스트 초상화 */
        if (pt) pt.innerHTML = '<div class="m601-cut-guest"><img class="m601-cut-guest-img" alt="첫 손님 하늘" src="' + M601_GUEST_IMG + '"></div>';
        if (nm) nm.innerHTML = '<b>' + m601Esc(M601_OPENING_GUEST.name) + '</b><small>첫 손님</small>';
      } else if (idx === 2) {
        if (nm) nm.innerHTML = '<b>첫 팁 +3원</b><small>감정 보상</small>';
        if (pt) { try { if (window.__HA_M49__ && window.__HA_M49__.portraitSvg) pt.innerHTML = window.__HA_M49__.portraitSvg('celebrate'); } catch (eP) {} }
      }
      M601.stats.openingCut = idx + 1;
    } catch (e) {}
  }
  function m601OnOpeningFinish(result, mode) {
    try {
      if (mode === 'replay' || M601.replayOpening) { M601.replayOpening = false; M601.stats.openingRuns++; return; }
      var meta = m601Meta(); if (!meta) return;
      meta.opening3Done = true;
      if (!meta.firstGuest) meta.firstGuest = JSON.parse(JSON.stringify(M601_OPENING_GUEST));
      if (!meta.openingRewardDone) {
        meta.openingRewardDone = true;
        if (result === 'start') m601Toast('🪙 첫 손님의 사연과 첫 팁 +3원의 설렘을 기억해요!');
      }
      M601.stats.openingRuns++;
      try { saveState(true); } catch (eS) {}
    } catch (e) {}
  }

  /* ==================================================================
   * 10) 모달/계절 배너 단일 큐 (A3)
   * ================================================================== */
  function m601BlockReason() {
    try {
      var mb = document.getElementById('modalBg'); if (mb && mb.classList && mb.classList.contains('show')) return 'modal';
      var ids = ['m49Opening', 'm34Intro', 'm34Monthly', 'm34Idea', 'haDiagModal'];
      for (var i = 0; i < ids.length; i++) { var e = document.getElementById(ids[i]); if (e && !e.hidden) { var cs = getComputedStyle(e); if (cs.display !== 'none' && cs.visibility !== 'hidden') { var r = e.getBoundingClientRect(); if (r.width > 2 && r.height > 2) return ids[i]; } } }
      var sb = document.getElementById('itemSheetBg'); if (sb && !sb.hidden) return 'sheet';
      var t = document.getElementById('toast');
      if (t && t.classList && t.classList.contains('show')) {
        var tx = t.textContent || '';
        if (/🎉|달성|완성|축하/.test(tx)) return 'celebrationToast';
      }
      var cut = document.getElementById('m53Cut');
      if (cut && !cut.hidden) { var card = document.querySelector('#m53Cut .m53-cut-card'); if (card && card.getBoundingClientRect().width > 2) return 'cutscene'; }
      var m46b = document.getElementById('m46Bubble');
      if (m46b && !m46b.hidden && getComputedStyle(m46b).display !== 'none' && m46b.getBoundingClientRect().width > 2) {
        if ((m46b.textContent || '').indexOf('1층 호텔 완성') !== -1) return 'celebrate';
      }
    } catch (e) {}
    return '';
  }
  function m601HoldBanner(idx, day, big) {
    try {
      var br = m601Dom ? m601BlockReason() : '';
      if (br) {
        M601.bannerQueue = { idx: idx, day: day, big: !!big };
        M601.stats.bannerDeferred++;
        M601.stats.lastBannerDeferred = { idx: idx, day: day, big: !!big, block: br, at: Date.now() };
        return true;
      }
      M601.stats.bannerShown++;
    } catch (e) {}
    return false;
  }
  function m601FlushBannerQueue() {
    try {
      if (!m601Dom || !M601.bannerQueue) return false;
      if (m601BlockReason()) return false;
      var q = M601.bannerQueue; M601.bannerQueue = null;
      if (window.__HA_M59__ && typeof window.__HA_M59__.showBanner === 'function') {
        window.__HA_M59__.showBanner(q.idx, q.day, q.big);
        M601.stats.bannerFlushed++;
        M601.stats.lastBannerFlushed = { idx: q.idx, day: q.day, at: Date.now() };
        return true;
      }
    } catch (e) {}
    return false;
  }

  /* ==================================================================
   * 11) 하단 패널 접기 · 로드맵 알약 · 우측 툴 컴팩트 · 첫 5분 1목표 (A2/A4/C4)
   * ================================================================== */
  function m601ApplyUiState() {
    if (!m601Dom) return;
    try {
      var dock = document.querySelector('.dock');
      if (dock) dock.classList.toggle('m601-collapsed', !!M601.ui.dockCollapsed);
      var tg = document.getElementById('m601DockToggle');
      if (tg) { tg.textContent = M601.ui.dockCollapsed ? '▲ 열기' : '▼ 접기'; tg.setAttribute('aria-expanded', M601.ui.dockCollapsed ? 'false' : 'true'); }
      var rp = document.getElementById('m601RoadmapPill');
      if (rp) { rp.classList.toggle('m601-rm-mini', !!M601.ui.roadmapCollapsed); rp.setAttribute('aria-expanded', M601.ui.roadmapCollapsed ? 'false' : 'true'); }
      var st = document.querySelector('.side-tools');
      if (st) st.classList.toggle('m601-more-closed', !!M601.ui.sideMoreClosed);
      var mb = document.getElementById('m601MoreBtn');
      if (mb) { mb.classList.toggle('active', !M601.ui.sideMoreClosed); mb.setAttribute('aria-expanded', M601.ui.sideMoreClosed ? 'false' : 'true'); }
      m601UpdateDockRoadmap();
      try { if (window.__HA_M42__ && window.__HA_M42__.layout) window.__HA_M42__.layout(); } catch (eL) {}
    } catch (e) {}
  }
  function m601UpdateDockRoadmap() {
    if (!m601Dom) return;
    var el = document.getElementById('m601RoadmapText'); if (!el) return;
    var stars = 3; try { stars = (typeof repStars === 'function') ? repStars() : 3; } catch (e) {}
    stars = Math.round(stars * 10) / 10;
    var target = stars < 4.5 ? 4.5 : 5.0;
    var txt = M601.ui.roadmapCollapsed ? '🗺️ 목표' : ('⭐' + stars.toFixed(1) + '→' + target.toFixed(1) + ' · 🏨 1F→5F 예정');
    if (el.textContent !== txt) el.textContent = txt;
    var rp = document.getElementById('m601RoadmapPill');
    if (rp) rp.title = '장기 목표 로드맵 — 별점 ' + stars.toFixed(1) + ' → ' + target.toFixed(1) + ' · 층수 1F → 5F 예정 (M6.1) · 탭하면 접기/펼치기';
  }
  function m601ToggleDock(force) {
    M601.ui.dockCollapsed = (typeof force === 'boolean') ? force : !M601.ui.dockCollapsed;
    M601.stats.dockToggles++;
    m601ApplyUiState();
    try { if (typeof resize === 'function') resize(); } catch (e) {}
    try { if (window.__HA_M42__ && window.__HA_M42__.layout) window.__HA_M42__.layout(); } catch (e2) {}
    return M601.ui.dockCollapsed;
  }
  function m601ToggleMore(force) {
    M601.ui.sideMoreClosed = (typeof force === 'boolean') ? force : !M601.ui.sideMoreClosed;
    m601ApplyUiState();
    return M601.ui.sideMoreClosed;
  }
  function m601ToggleRoadmap(force) {
    M601.ui.roadmapCollapsed = (typeof force === 'boolean') ? force : !M601.ui.roadmapCollapsed;
    m601ApplyUiState();
    return M601.ui.roadmapCollapsed;
  }
  function m601EnsureDockUi() {
    if (!m601Dom) return;
    try {
      var dock = document.querySelector('.dock');
      if (dock && !document.getElementById('m601DockHead')) {
        var head = document.createElement('div');
        head.id = 'm601DockHead'; head.className = 'm601-dock-head';
        head.innerHTML = '<button type="button" id="m601RoadmapPill" class="m601-roadmap" aria-label="장기 목표 로드맵" aria-expanded="true"><span id="m601RoadmapText">🗺️ 목표</span></button>' +
          '<button type="button" id="m601DockToggle" class="m601-dock-toggle" aria-expanded="true">▼ 접기</button>';
        dock.insertBefore(head, dock.firstChild);
      }
      var st = document.querySelector('.side-tools');
      if (st) {
        try { st.classList.add('m601-tidy'); } catch (e0) {}
        if (!document.getElementById('m601MoreBtn')) {
          var extraIds = ['roomTplBtn', 'm34HomeBtn', 'm53ExpandBtn', 'm50LabelBtn'];
          for (var i = 0; i < extraIds.length; i++) { var b = document.getElementById(extraIds[i]); if (b) b.classList.add('m601-extra'); }
          var mb = document.createElement('button');
          mb.id = 'm601MoreBtn'; mb.type = 'button'; mb.className = 'icon-btn cam m601-more-btn';
          mb.title = '더보기 (자주 쓰는 4개만 남기고 접기)'; mb.setAttribute('aria-label', '더보기 버튼 접기/펼치기');
          mb.textContent = '⋯';
          st.appendChild(mb);
        }
      }
      m601ApplyUiState();
    } catch (e) {}
  }
  function m601SyncFirst5Class() {
    if (!m601Dom) return;
    try {
      var g = m601G();
      var first5 = !!(g && g.startMode === 'goshiwon' && !g.tutDone);
      var b = document.body;
      if (b && b.classList) {
        if (b.classList.contains('m601-first5') !== first5) b.classList.toggle('m601-first5', first5);
      }
      try { if (typeof m46Refresh === 'function' && first5) { var info = m46StepInfo(); var k = info ? (info.n + ':' + info.key) : 'none'; if (k !== M601.lastStepKey) { M601.lastStepKey = k; m46Refresh(true); } } } catch (eR) {}
    } catch (e) {}
  }
  function m601First5Goals() {
    var out = [];
    if (!m601Dom) return out;
    var ids = ['guidePill', 'goalChip', 'm46Bubble', 'm46FoldChip'];
    for (var i = 0; i < ids.length; i++) {
      var e = document.getElementById(ids[i]); if (!e || e.hidden) continue;
      var cs = getComputedStyle(e); if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity || '1') < 0.05) continue;
      var r = e.getBoundingClientRect(); if (r.width < 2 || r.height < 2) continue;
      out.push({ id: ids[i], text: (e.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 80) });
    }
    return out;
  }
  function m601AppendAlertChips() {
    if (!m601Dom) return;
    try {
      var strip = document.getElementById('alertStrip'); if (!strip) return;
      var chips = [];
      var aq = m601ActiveQuest();
      /* M6.2.3 — m62 첫 방 휴식/첫 계절 미션 중에는 계절 퀘스트 칩을 아예 만들지 않는다(매 틱 추가→삭제 깜빡임 0). */
      var qHid = false; try { qHid = !!(window.__HA_M62_QUEST_HIDDEN__ && window.__HA_M62_QUEST_HIDDEN__()); } catch (eQ) {}
      if (aq && !aq.rec.done && !qHid) chips.push({ cls: 'm601-quest-chip', txt: aq.def.emoji + ' ' + aq.def.short + ' +' + aq.def.reward + '원' });
      if (m601BarSplitNeeded()) chips.push({ cls: 'm601-bar-chip', txt: '🍹 바 서버 추천', act: 'bar' });
      /* 멱등 갱신 — 원하는 칩 목록이 이미 그대로면 DOM 을 다시 만들지 않는다(깜빡임·리플로우 0) */
      var sig = ''; for (var si = 0; si < chips.length; si++) sig += (si ? '|' : '') + chips[si].cls + ':' + chips[si].txt + ':' + (chips[si].act || '');
      if (strip._m601ChipSig === sig && strip.querySelectorAll('.m601-chip').length === chips.length) return;
      strip._m601ChipSig = sig;
      var olds = strip.querySelectorAll('.m601-chip'); for (var i = 0; i < olds.length; i++) olds[i].parentNode.removeChild(olds[i]);
      for (var j = 0; j < chips.length; j++) {
        var el = document.createElement('div');
        el.className = 'alert-badge m601-chip ' + chips[j].cls;
        el.textContent = chips[j].txt;
        if (chips[j].act) { el.setAttribute('role', 'button'); el.setAttribute('data-m601act', chips[j].act); el.setAttribute('tabindex', '0'); }
        strip.appendChild(el);
      }
    } catch (e) {}
  }

  /* ==================================================================
   * 12) updateHud / updateGuests / spawnGuest / m60SpawnParty / overlay 래핑
   * ================================================================== */
  function m601OnHud() {
    if (!m601Dom) return;
    try { var g = m601G(); if (g) g.cash = m601Cent(g.cash); } catch (e0) {}
    try { m601RenderHudPill(); } catch (e1) {}
    try { m601SyncFirst5Class(); } catch (e2) {}
    try { m601UpdateDockRoadmap(); } catch (e3) {}
    try { m601AppendAlertChips(); } catch (e4) {}
    try { m601FlushBannerQueue(); } catch (e5) {}
    try { m601QuestTick(0); } catch (e6) {}
  }
  if (typeof updateHud === 'function') {
    var __m601PrevUpdateHud = updateHud;
    updateHud = function () {
      var r = __m601PrevUpdateHud.apply(this, arguments);
      try { m601OnHud(); } catch (e) {}
      return r;
    };
  }
  if (typeof updateGuests === 'function') {
    var __m601PrevUpdateGuests = updateGuests;
    updateGuests = function (dt) {
      M601.sawTick = true;
      var r = __m601PrevUpdateGuests.apply(this, arguments);
      try { m601QuestTick(dt); } catch (e0) {}
      return r;
    };
  }
  /* spawn 래핑: 손님 이름/사연/재방문 부여 (2인 파티 멤버 둘 다 포함) */
  if (typeof spawnGuest === 'function') {
    var __m601PrevSpawnGuest = spawnGuest;
    spawnGuest = function () {
      var g = __m601PrevSpawnGuest.apply(this, arguments);
      try {
        if (g) {
          m601AssignGuest(g);
          if (g.m601 && g.m601.revisit && !g.m601Quest && (!g.bubbleT || g.bubbleT <= 0)) { g.bubble = '🛏️ ' + (g.m601.line || M601_REVISIT_LINE); g.bubbleT = 2.6; }
        }
      } catch (e0) {}
      return g;
    };
  }
  if (typeof m60SpawnParty === 'function') {
    var __m601PrevSpawnParty = m60SpawnParty;
    m60SpawnParty = function () {
      var arr = __m601PrevSpawnParty.apply(this, arguments);
      try { if (arr && arr.length) for (var i = 0; i < arr.length; i++) if (arr[i]) m601AssignGuest(arr[i]); } catch (e0) {}
      return arr;
    };
  }
  /* 퀸/트윈 두 명: 💤 를 각자 레인 쪽으로 비켜 그리고(가운데 배지와 겹침 0), 하트/손흔들기 연출 유지 */
  if (typeof m60BedOverlay === 'function') {
    m60BedOverlay = function (a, sp, t, ctx) {
      try {
        if (!sp || sp.kind !== 'bed' || !sp.g || !sp.g.m60) return false;
        var party = m60PartyOf(sp.g); if (!party) return false;
        var bk = party.bookingId ? M60.bookings[party.bookingId] : null;
        if (!bk) return false;
        var g = sp.g; var ppu = a.cam.ppu;
        var now = m60Now();
        var ps = M60.poseState[bk.id];
        var stayAt = (ps && ps.stayAt) || now;
        if (typeof m60OverlayStat !== 'undefined') m60OverlayStat.frames++;
        var activeIdx = (Math.floor((now - stayAt) / 3) % 2 === 0) ? 0 : 1;
        var myIdx = (g.m60.role === 1) ? 1 : 0;
        if (myIdx === activeIdx) {
          var hp = a.project(sp.anchor.x, sp.anchor.wy + 0.05, sp.anchor.z);
          var laneDx = (myIdx === 0 ? -48 : 52);
          for (var k = 0; k < 3; k++) {
            var phq = ((now / 2.9 + k / 3 + m52Hash(m52NumId(g))) % 1 + 1) % 1;
            ctx.save();
            ctx.globalAlpha = Math.sin(phq * Math.PI) * 0.9;
            ctx.font = Math.round((11 + phq * 7) * 1.05) + 'px sans-serif';
            ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
            ctx.fillText('💤', hp.x + laneDx + phq * 14 + Math.sin(phq * 6 + k) * 4, hp.y - 2 - phq * 30);
            ctx.restore();
            if (typeof m60OverlayStat !== 'undefined') m60OverlayStat.zzDrawn++;
          }
        }
        if (bk.family === 'queen' && ps && now < (ps.heartUntil || 0)) {
          var hx = a.project(sp.anchor.x, sp.anchor.wy + 0.20, sp.anchor.z);
          var life = Math.max(0, Math.min(1, (ps.heartUntil - now) / 0.5));
          /* M6.0.1 — 이모지 폰트에 의존하지 않는 벡터 하트(헤드리스·모든 기기에서 동일하게 보이도록) */
          var rise = (1.5 - Math.max(0, ps.heartUntil - now)) * 10;
          var hs = Math.max(7, ppu * 0.20);
          var hcx = hx.x + ppu * 0.04, hcy = hx.y - 10 - rise;
          ctx.save();
          ctx.globalAlpha = 0.95 * life;
          ctx.translate(hcx, hcy);
          ctx.beginPath();
          ctx.moveTo(0, hs * 0.42);
          ctx.bezierCurveTo(-hs * 0.98, -hs * 0.32, -hs * 0.46, -hs * 0.98, 0, -hs * 0.42);
          ctx.bezierCurveTo(hs * 0.46, -hs * 0.98, hs * 0.98, -hs * 0.32, 0, hs * 0.42);
          ctx.closePath();
          ctx.fillStyle = '#ff6b9d'; ctx.fill();
          ctx.lineWidth = Math.max(1.5, hs * 0.14); ctx.strokeStyle = '#fff7fa'; ctx.stroke();
          ctx.restore();
          ctx.save();
          ctx.globalAlpha = 0.85 * life;
          ctx.font = 'bold ' + Math.round(Math.max(9, hs * 0.55)) + 'px sans-serif';
          ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
          ctx.fillStyle = '#e0457b';
          ctx.fillText('+1', hcx, hcy - hs * 1.02);
          ctx.restore();
          if (typeof m60OverlayStat !== 'undefined') { m60OverlayStat.heartsDrawn++; m60OverlayStat.lastHeartAt = now; }
        }
        if (typeof m60OverlayStat !== 'undefined') m60OverlayStat.last = { bookingId: bk.id, family: bk.family, pose: ps ? ps.pose : -1, heartActive: !!(bk.family === 'queen' && ps && now < (ps.heartUntil || 0)), activeZz: activeIdx, twin: bk.family !== 'queen' };
        for (var wi = 0; wi < M60.waveFx.length; wi++) {
          var w = M60.waveFx[wi]; var age = now - w.at; if (age < 0 || age > 1.5) continue;
          var wp = a.project(w.x + 0.5, 0.9 + age * 0.25, w.z + 0.5);
          ctx.save(); ctx.globalAlpha = Math.max(0, 1 - age / 1.5);
          ctx.font = Math.round(15 * ppu / 48) + 'px sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
          ctx.fillText('👋', wp.x + Math.sin(age * 14) * 4, wp.y);
          ctx.restore();
          if (typeof m60OverlayStat !== 'undefined') m60OverlayStat.waveDrawn++;
        }
        return true;
      } catch (eOV) { return false; }
    };
  }
  /* 퀸/트윈 두 명 머리 위 진행 배지(게이지)가 서로 겹치지 않게 두 번째 멤버 게이지를 위로 비켜 */
  if (m601Dom && window.__HA_M52__ && typeof window.__HA_M52__.anchor === 'function') {
    var __m601OrigM52Anchor = window.__HA_M52__.anchor;
    window.__HA_M52__.anchor = function (g, t) {
      var a = __m601OrigM52Anchor.apply(this, arguments);
      try {
        if (a && a.gauge && g && g.m60 && g.m60.partyId && g.state === 'inRoom' && typeof M60 !== 'undefined') {
          var pp = M60.parties[g.m60.partyId]; var bk = (pp && pp.bookingId) ? M60.bookings[pp.bookingId] : null;
          if (bk && (bk.family === 'queen' || bk.family === 'twinBed')) {
            if (g.m60.role === 1) a.gauge = { x: a.gauge.x + 8, y: a.gauge.y - 21 };
            else a.gauge = { x: a.gauge.x - 4, y: a.gauge.y };
          }
        }
      } catch (e) {}
      return a;
    };
  }

  /* ==================================================================
   * 13) DOM 초기화 · 이벤트 위임 · 공개 API
   * ================================================================== */
  if (m601Dom) {
    try {
      document.addEventListener('click', function (ev) {
        try {
          var t = ev && ev.target; if (!t || !t.closest) return;
          var tg = t.closest('#m601DockToggle');
          if (tg) { ev.preventDefault(); m601ToggleDock(); return; }
          var rp = t.closest('#m601RoadmapPill');
          if (rp) { ev.preventDefault(); m601ToggleRoadmap(); return; }
          var mb = t.closest('#m601MoreBtn');
          if (mb) { ev.preventDefault(); m601ToggleMore(); return; }
          var rb = t.closest('[data-m601repair]');
          if (rb) { ev.preventDefault(); ev.stopPropagation(); m601CallRepair(rb.getAttribute('data-m601repair')); return; }
          var bb = t.closest('[data-m601bar], .m601-chip[data-m601act="bar"]');
          if (bb) { ev.preventDefault(); ev.stopPropagation(); m601HireServer(); return; }
          var sb = t.closest('[data-m601bed]');
          if (sb) { ev.preventDefault(); ev.stopPropagation(); var zi = sb.getAttribute('data-zone'); m601BedSwap(zi, sb.getAttribute('data-m601bed')); return; }
        } catch (e) {}
      }, false);
      var m601Init = function () {
        m601EnsureDockUi();
        try { m601SyncFirst5Class(); } catch (e0) {}
        try { m601OnHud(); } catch (e1) {}
        try { m601ApplyUiState(); } catch (e2) {}
      };
      if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', m601Init); else m601Init();
      try { setTimeout(m601Init, 60); } catch (eT) {}
      try { setInterval(function () { try { m601FlushBannerQueue(); } catch (e) {} }, 160); } catch (eI) {}
    } catch (eInit) {}
  }

  /* m49 다시보기(replay) 시에는 기존 대본 유지 */
  if (m601Dom && window.__HA_M49__ && typeof window.__HA_M49__.openReplay === 'function') {
    var __m601OrigOpenReplay = window.__HA_M49__.openReplay.bind(window.__HA_M49__);
    window.__HA_M49__.openReplay = function () {
      M601.replayOpening = true;
      try { return __m601OrigOpenReplay(); } catch (e) { return false; }
    };
  }
  /* m49 suppressPending(테스트/스킵) 시 오프닝 상태 정리 */
  if (m601Dom && window.__HA_M49__ && typeof window.__HA_M49__.suppressPending === 'function') {
    var __m601OrigSuppressPending = window.__HA_M49__.suppressPending.bind(window.__HA_M49__);
    window.__HA_M49__.suppressPending = function () {
      var r = false;
      try { r = __m601OrigSuppressPending(); } catch (e) {}
      try { var ov = document.getElementById('m49Opening'); if (ov) { ov.hidden = true; ov.removeAttribute('data-m601cut'); } } catch (e2) {}
      return r;
    };
  }

  /* 인스펙터 훅: 객실 상태 카드 · 고장 침대 버튼 · 3★ 침대 교체 UI · 바 전담 서버 배지 · 손님 카드 */
  if (m601Dom && window.__HA_M34_H__) {
    try {
      var H601 = window.__HA_M34_H__;
      if (typeof H601.zoneInspectorHtml === 'function') {
        var __m601OrigZoneHtml = H601.zoneInspectorHtml;
        H601.zoneInspectorHtml = function (z) {
          var base = '';
          try { base = __m601OrigZoneHtml.apply(this, arguments) || ''; } catch (e0) {}
          try {
            if (z && z.type === 'room') base += m601RoomInspectorHtml(z);
            else if (z && (z.type === 'bar' || z.type === 'restaurant')) base += m601BarBadgeHtml(z);
          } catch (e1) {}
          return base;
        };
      }
      if (typeof H601.guestInspectorHtml === 'function') {
        var __m601OrigGuestHtml = H601.guestInspectorHtml;
        H601.guestInspectorHtml = function (g) {
          var base = '';
          try { base = __m601OrigGuestHtml.apply(this, arguments) || ''; } catch (e0) {}
          try { if (g) { var rec = g.m601 || m601AssignGuest(g); if (rec) base += m601GuestCardHtml(g, rec); } } catch (e1) {}
          return base;
        };
      }
    } catch (eH) {}
  }

  /* m60 공개 API 보강 (#468 테스트/검증용) */
  try {
    if (m601Win && window.__HA_M60__) {
      window.__HA_M60__.exportState = m601M60Export;
      window.__HA_M60__.importState = m601M60Import;
      window.__HA_M60__.recoverOrphans = m601RecoverOrphans;
      window.__HA_M60__.zoneOcc = function (zid) { var z = (typeof zoneById === 'function') ? zoneById(zid) : null; return m601ZoneOccInfo(z); };
      window.__HA_M60__.zoneLocked = function (zid) { var z = (typeof zoneById === 'function') ? zoneById(zid) : null; return m601ZoneLocked(z); };
      window.__HA_M60__.tryBook = m601TryBook;
      window.__HA_M60__.guestRoll = function (gid) { var g = m601GuestById(gid); return g ? m601GuestRollSnap(g) : null; };
    }
  } catch (eAPI60) {}
  /* m35 API 는 함수 참조를 저장해 둔 값이라, 래핑된 m35NextGoal 을 쓰도록 참조를 갱신 */
  try { if (m601Win && window.__HA_M35__) window.__HA_M35__.nextGoal = function () { return m35NextGoal(); }; } catch (eAPI35) {}

  /* ---------------- 공개 API ---------------- */
  try {
    if (m601Win) {
      window.__HA_M601__ = {
        build: 'M6.5.2',
        cent: m601Cent,
        stats: function () { return JSON.parse(JSON.stringify(M601.stats)); },
        ui: function () { return JSON.parse(JSON.stringify(M601.ui)); },
        /* A1 중복 말풍선 */
        quoteMerge: function () { try { return window.__HA_M51__ ? window.__HA_M51__.quoteMerge() : null; } catch (e) { return null; } },
        resetQuoteMerge: function () { try { if (window.__HA_M51__) window.__HA_M51__.resetQuoteMerge(); } catch (e) {} return true; },
        /* A3 배너 큐 */
        holdBanner: m601HoldBanner,
        flushBanner: m601FlushBannerQueue,
        bannerQueue: function () { return M601.bannerQueue ? JSON.parse(JSON.stringify(M601.bannerQueue)) : null; },
        blockReason: m601BlockReason,
        /* A4 패널 토글 */
        setDockCollapsed: m601ToggleDock,
        toggleDock: m601ToggleDock,
        dockState: function () {
          if (!m601Dom) return null;
          var dock = document.querySelector('.dock'); var head = document.getElementById('m601DockHead'); var tg = document.getElementById('m601DockToggle');
          var vp = document.getElementById('viewport');
          var dr = dock ? dock.getBoundingClientRect() : null; var vr = vp ? vp.getBoundingClientRect() : null;
          var vh = (typeof window !== 'undefined' && window.innerHeight) ? window.innerHeight : 0;
          return { collapsed: !!M601.ui.dockCollapsed, dockH: dr ? Math.round(dr.height) : 0, vpY: vr ? Math.round(vr.top) : 0, vpH: vr ? Math.round(vr.height) : 0,
            vh: vh, vpRatio: vh ? Math.round((vr ? vr.height : 0) / vh * 1000) / 1000 : 0,
            freeRatio: vh ? Math.round(((vh - (dr ? dr.height : 0) - (vr ? vr.top : 0)) / vh) * 1000) / 1000 : 0,
            toggleText: tg ? tg.textContent : '', headVisible: !!(head && head.getBoundingClientRect().height > 2) };
        },
        setSideMore: m601ToggleMore, setRoadmapCollapsed: m601ToggleRoadmap,
        first5Goals: m601First5Goals,
        /* B1 원자 저장 */
        closeJournal: m601CloseJournal,
        setCloseJournal: m601SetCloseJournal,
        commitDayClose: m601CommitDayClose,
        lastDayClose: function () { return M601.stats.lastDayClose ? JSON.parse(JSON.stringify(M601.stats.lastDayClose)) : null; },
        recoverOrphans: m601RecoverOrphans,
        m60Export: m601M60Export, m60Import: m601M60Import,
        /* B3 고장 침대 */
        reasonLabel: m601ReasonLabel,
        nextGoal: function () { try { var g = m35NextGoal(); return g ? { key: g.key, msg: g.msg, btn: g.btn, m601: g.m601 || null } : null; } catch (e) { return null; } },
        roomStatus: function (zid) { var z = (typeof zoneById === 'function') ? zoneById(zid) : null; return z ? m601RoomStatus(z) : null; },
        brokenBedZones: function () { return m601BrokenBedZones().map(function (b) { return { zoneId: b.zone.id, broken: b.status.broken, usable: b.status.usable }; }); },
        callRepair: m601CallRepair,
        /* B4 바 전담 서버 */
        barSplitNeeded: m601BarSplitNeeded,
        hireServer: m601HireServer,
        /* C1 오프닝 3컷 */
        openingLines: m601OpeningLines,
        onOpeningCut: m601OnOpeningCut,
        /* M6.4 QA — 다시보기 중에도 특정 컷 연출을 강제로 적용해 검증/스크린샷 */
        _forceCut: function (idx) { var sv = M601.replayOpening; M601.replayOpening = false; try { m601OnOpeningCut(idx | 0); } finally { M601.replayOpening = sv; } return true; },
        onOpeningFinish: m601OnOpeningFinish,
        openingState: function () {
          var st = null; try { st = window.__HA_M49__ && window.__HA_M49__.openingState ? window.__HA_M49__.openingState() : null; } catch (e) {}
          var ov = m601Dom ? document.getElementById('m49Opening') : null;
          return { visible: !!(ov && !ov.hidden), cut: ov ? (parseInt(ov.getAttribute('data-m601cut') || '0', 10) || 0) : 0,
            texts: m601OpeningLines() || (st ? st.lines : []), lines: st ? st.lines : [], mode: st ? st.mode : null,
            done: !!(m601G() && m601G().m601 && m601G().m601.opening3Done), firstGuest: M601_OPENING_GUEST };
        },
        openingGuest: function () { return JSON.parse(JSON.stringify(M601_OPENING_GUEST)); },
        /* C2 계절 퀘스트 */
        quests: function () { return JSON.parse(JSON.stringify(M601_QUESTS)); },
        questState: m601QuestState,
        questTick: m601QuestTick,
        questForceSpawn: function () { var aq = m601ActiveQuest(); if (!aq) return null; var ng = m601QuestSpawnOne(aq.def, aq); return ng ? ng.id : null; },
        /* C3 손님 이름/사연 */
        guestCard: m601GuestCard,
        assignGuest: m601AssignGuest,
        /* C4 로드맵 */
        roadmap: function () { var el = m601Dom ? document.getElementById('m601RoadmapText') : null; var rp = m601Dom ? document.getElementById('m601RoadmapPill') : null; return { text: el ? el.textContent : '', collapsed: !!M601.ui.roadmapCollapsed, visible: !!(rp && rp.getBoundingClientRect().height > 2) }; },
        /* P1 3★ 침대 교체 */
        bedKinds: M601_BED_KINDS,
        bedSwapOptions: function (zid) { var z = (typeof zoneById === 'function') ? zoneById(zid) : null; return z ? m601BedSwapOptions(z) : []; },
        bedSwap: m601BedSwap,
        /* test hooks */
        setFailTryBookAfterPay: function (v) { M601.test.failTryBookAfterPay = !!v; return true; },
        resetTestFlags: function () { M601.test.failTryBookAfterPay = false; return true; },
        _toast: function (msg) { m601Toast(String(msg)); return true; },
        _updateHud: function () { try { if (typeof updateHud === 'function') updateHud(); } catch (e) {} return true; },
      };
    }
  } catch (eAPI601) {}
