
  /* ==================================================================
   * M5.9 — 호텔 4계절 시스템 (배경·날씨 연출 + 수익·지출 연동)
   *   #12017·#12031 동명님 지시 · 뮤즈 #448 색감/멘트 · GPT #450 공식
   *   ① 7게임일/계절(28일/1년) · season = floor((day-1)/7) % 4 (봄→여름→가을→겨울)
   *      기존 저장 호텔은 현재 day 기준 자동 계산 — 저장값(126키) 무변경.
   *   ② 4계절 비주얼: 잔디·나무·지붕·햇살/조명 틴트·창문 불빛 + 입자(꽃잎/햇살/낙엽/눈)
   *      · 4벌 아틀라스 로드 금지 → 기존 아틀라스 프레임을 계절 색으로 캐시 틴트해 재사용
   *      · 입자 pool 상한 48 / 저사양 24 / 최저 12 / OFF · 화면 밖 culling
   *      · 1.7초 크로스페이드 · 비차단 알약 배너(2.5초·탭 즉시 닫기·첫 전환만 크게)
   *      · 몽실 계절 멘트 + 손님 계절 반응 말풍선(전환 첫날 1회, 연속 반복 금지)
   *   ③ 수익·지출: 수요 1.05/1.10/1.00/0.85 · 성공 팁 1.00/1.05/1.00/1.05
   *      테마 시설 ×1.15(없는 시설 제외 후 정규화) · 전력 ×0.90/1.35/0.85/1.55(차액만 반영·이중청구 0)
   *      유지비 ×1.00/1.00/1.00/1.05 · 일중 가동/보유시간 적산(자정 철거 꼼수 방지)
   *      초보 보호(첫 7일 완화·잔고 유보 900원 상한+차액 명시) · 원자 정산 hotelUUID:gameDay:DAY_CLOSE
   * ================================================================== */
  (function () {
    'use strict';
    if (typeof window === 'undefined' || typeof document === 'undefined') return;

    function m59Now() { try { return (typeof performance !== 'undefined' && performance.now) ? performance.now() : Date.now(); } catch (e) { return Date.now(); } }
    function m59Clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
    function m59Round1(v) { return Math.round((v || 0) * 10) / 10; }
    function m59Round2(v) { return Math.round((v || 0) * 100) / 100; }
    function m59Num(n) { return Math.round(n || 0).toLocaleString(); }
    function m59Esc(v) { return (typeof esc === 'function') ? esc(v) : String(v === null || v === undefined ? '' : v); }
    function m59HexRGB(h) { h = String(h).replace('#', ''); return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16)]; }

    /* ---------------- 0) 4계절 정의 (뮤즈 #448 Hex 그대로) ---------------- */
    var M59_SEASONS = [
      { key: 'spring', name: '봄', emoji: '🌸', startDay: 1,
        grass: '#8FD07A', grassA: 0.40, tree: '#A8D98D', treeAlt: '#FFB7C9', bush: '#8CC97A', flower: '#FFB7C9',
        roof: '#C97B5A', tint: '#FFF1C9', win: '#FFE9B8', winMul: 0.80,
        backdrop: ['#d7eccb', '#c6e4bb'],
        demand: 1.05, tip: 1.00, power: 0.90, maint: 1.00,
        theme: ['restaurant'],
        mongsil: '꽃잎이 살랑살랑~ 봄 손님 맞을 준비 끝났어요!',
        guest: '창밖에 꽃잎이 날려요… 사진 찍어야지!' },
      { key: 'summer', name: '여름', emoji: '☀️', startDay: 8,
        grass: '#4FAE5C', grassA: 0.44, tree: '#2F8F5B', treeAlt: '#2A7E50', bush: '#3E9A5B', flower: '#FF9DB5',
        roof: '#B85C48', tint: '#FFE7A3', win: '#FFD98A', winMul: 1.00,
        backdrop: ['#b6e0a6', '#9fd493'],
        demand: 1.10, tip: 1.05, power: 1.35, maint: 1.00,
        theme: ['pool', 'bar'],
        mongsil: '햇살이 쨍쨍해요! 시원한 방으로 모실게요!',
        guest: '햇살은 뜨거운데 방은 시원해서 좋아요.' },
      { key: 'autumn', name: '가을', emoji: '🍁', startDay: 15,
        grass: '#C2A15C', grassA: 0.54, tree: '#D98E4A', treeAlt: '#C65D3B', tree3: '#E3B341', bush: '#C98B3F', flower: '#E3B341',
        roof: '#8F4B3A', tint: '#FFD9A0', win: '#FFBE6B', winMul: 1.15,
        backdrop: ['#eed9a8', '#e0c288'],
        demand: 1.00, tip: 1.00, power: 0.85, maint: 1.00,
        theme: ['restaurant'],
        mongsil: '낙엽이 바스락바스락, 포근한 가을이 왔어요.',
        guest: '낙엽 밟는 소리가 좋아서 산책했어요.' },
      { key: 'winter', name: '겨울', emoji: '❄️', startDay: 22,
        grass: '#EEF4F8', grassA: 0.80, tree: '#3E6B5E', treeAlt: '#DCE9F2', bush: '#C7DCE8', flower: '#F7FBFF',
        roof: '#F7FBFF', tint: '#DCEEFF', win: '#FFB85C', winMul: 1.40,
        backdrop: ['#e6eff7', '#d5e3ee'],
        demand: 0.85, tip: 1.05, power: 1.55, maint: 1.05,
        theme: ['spa', 'restaurant'],
        mongsil: '눈이 소복소복 쌓였어요. 따뜻하게 모실게요!',
        guest: '눈 쌓인 지붕이 동화 속 호텔 같아요.' }
    ];
    var M59_THEME_LABEL = { restaurant: '레스토랑', pool: '수영장', bar: '바', spa: '스파', gym: '헬스장', lobby: '로비', dance: '댄스' };
    function m59SeasonOfDay(day) {
      var d = Math.floor(Number(day) || 1); if (!isFinite(d) || d < 1) d = 1;
      return Math.floor((d - 1) / 7) % 4;
    }
    function m59DayInSeason(day) { var d = Math.max(1, Math.floor(Number(day) || 1)); return ((d - 1) % 7) + 1; }
    function m59DaysToNext(day) { return 7 - m59DayInSeason(day); }
    function m59CurIdx() { try { return m59SeasonOfDay(G && G.day ? G.day : 1); } catch (e) { return 0; } }
    function m59Def(idx) { return M59_SEASONS[((idx | 0) % 4 + 4) % 4]; }

    /* ---------------- 1) 저장소 (기존 126키 무변경 · 별도 키만) ---------------- */
    var K59_STATE = 'ha_m59_season';
    var K59_PART = 'ha_m59_particles';
    var K59_CLOSE = 'ha_m59_close';
    function m59LsGet(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
    function m59LsSet(k, v) { try { localStorage.setItem(k, v); return true; } catch (e) { return false; } }
    function m59HotelId() {
      try {
        var M = window.__HA_M34__;
        if (M && M.activeSlot) { var s = M.activeSlot(); if (s && s.id) return String(s.id).replace(/[^a-zA-Z0-9_\-]/g, ''); }
      } catch (e) {}
      return 'default';
    }
    function m59StoreRead() { try { var o = JSON.parse(m59LsGet(K59_STATE) || '{}'); return (o && typeof o === 'object') ? o : {}; } catch (e) { return {}; } }
    function m59StoreWrite(o) { try { m59LsSet(K59_STATE, JSON.stringify(o)); } catch (e) {} }
    function m59SlotRec() {
      var st = m59StoreRead(); var id = m59HotelId();
      if (!st[id] || typeof st[id] !== 'object') st[id] = { announced: -1, bannerCount: 0, transitionCount: 0, reactionSeason: -1 };
      return { st: st, rec: st[id], id: id };
    }
    function m59SlotSave(rec) { var r = m59SlotRec(); r.rec = rec; r.st[r.id] = rec; m59StoreWrite(r.st); }

    /* ---------------- 2) 런타임 상태 ---------------- */
    var m59State = {
      transition: null,          /* { from, to, t0, dur, day } */
      announced: -1,
      bannerCount: 0,
      transitionCount: 0,
      lastBanner: null,
      banner: { visible: false, big: false, shownAt: 0, until: 0, season: -1, day: 0, text: '', dismissed: false },
      lastMongsil: null,
      lastReaction: null,
      reactionSeason: -1,
      pendingReaction: null,
      reactionCount: 0,
      acc: { t: 0, maint: 0, power: 0 },
      stat: { dayCloses: 0, dupCloses: 0, lastClose: null, lastDupTxn: null, lowWarns: 0, undoCancel: 0, bannerShows: 0, transitions: 0, reactions: 0 },
      lastLowWarn: null,
      booted: false,
      particleMode: 'on'
    };
    var m59Pool = [];
    var M59_POOL_MAX = 48;
    for (var pi = 0; pi < M59_POOL_MAX; pi++) m59Pool.push({ x: 0, y: 0, vx: 0, vy: 0, rot: 0, vr: 0, size: 0, phase: 0, kind: '', alpha: 1, seed: pi });
    var m59PoolInitFor = -1;
    function m59LowDevice() {
      try {
        var hc = navigator.hardwareConcurrency || 8;
        var dm = navigator.deviceMemory || 8;
        return (hc <= 2 || dm <= 2);
      } catch (e) { return false; }
    }
    function m59ParticleCap() {
      var mode = m59State.particleMode || 'on';
      if (mode === 'off') return 0;
      var low = m59LowDevice();
      if (mode === 'min') return 12;
      if (mode === 'low') return low ? 12 : 24;
      return low ? 12 : 48;
    }
    function m59SetParticleMode(mode) {
      if (['on', 'low', 'min', 'off'].indexOf(mode) === -1) mode = 'on';
      m59State.particleMode = mode; m59LsSet(K59_PART, mode);
      m59PoolInitFor = -1;
      try { if (m59PanelOpen) m59OpenPanel(); } catch (e) {}
      try { if (typeof updateHud === 'function') updateHud(); } catch (e2) {}
      return mode;
    }
    (function () { var pm = m59LsGet(K59_PART); if (pm && ['on', 'low', 'min', 'off'].indexOf(pm) !== -1) m59State.particleMode = pm; })();

    /* ---------------- 3) 계절 정보 · 배수 ---------------- */
    function m59Info(day) {
      var d = (day === undefined || day === null) ? (G ? G.day : 1) : day;
      var idx = m59SeasonOfDay(d); var S = m59Def(idx);
      var first7 = Math.floor(Number(d) || 1) <= 7;
      /* 초보 보호: 첫 7일은 계절 요금 변동 폭을 25%만 반영 (나머지 75% 완화) */
      var effPower = first7 ? (1 + (S.power - 1) * 0.25) : S.power;
      var effMaint = first7 ? (1 + (S.maint - 1) * 0.25) : S.maint;
      return { idx: idx, key: S.key, name: S.name, emoji: S.emoji, day: d, dayInSeason: m59DayInSeason(d), daysToNext: m59DaysToNext(d),
        demand: S.demand, tip: S.tip, power: effPower, maint: effMaint, powerBaseMult: S.power, maintBaseMult: S.maint,
        first7: first7, theme: S.theme.slice(), mongsil: S.mongsil, guest: S.guest, def: S };
    }
    function m59DemandMult() { try { return m59Info().demand; } catch (e) { return 1; } }
    function m59TipMult() { try { return m59Info().tip; } catch (e) { return 1; } }

    /* 테마 시설 가중치: 보유한 시설만 남기고 ×1.15 후 정규화 */
    function m59FacilityWeights(day) {
      var info = m59Info(day);
      var present = {};
      try {
        for (var i = 0; i < G.zones.length; i++) {
          var z = G.zones[i];
          if (z && z.status === 'valid' && z.type !== 'room' && z.type !== 'corridor' && z.type !== 'lobby' && z.type !== 'backoffice') present[z.type] = 1;
        }
      } catch (e) {}
      var types = Object.keys(present);
      var raw = {}, sum = 0;
      for (var j = 0; j < types.length; j++) {
        var w = (info.theme.indexOf(types[j]) !== -1) ? 1.15 : 1.0;
        raw[types[j]] = w; sum += w;
      }
      var out = { season: info.key, present: types, theme: [], nom: {}, raw: raw };
      for (var k = 0; k < types.length; k++) {
        out.nom[types[k]] = sum > 0 ? m59Round2(raw[types[k]] / sum) : 0;
        if (info.theme.indexOf(types[k]) !== -1) out.theme.push(types[k]);
      }
      return out;
    }
    try {
      if (typeof serviceChance === 'function') {
        var __m59PrevServiceChance = serviceChance;
        serviceChance = function (g, zone) {
          var p = __m59PrevServiceChance.apply(this, arguments);
          try {
            if (zone && zone.type) {
              var info = m59Info();
              if (info.theme.indexOf(zone.type) !== -1) p = Math.min(1, p * 1.15);
            }
          } catch (e0) {}
          return p;
        };
      }
    } catch (eSC59) {}

    /* ---------------- 4) 일중 가동/보유시간 적산 (자정 철거 꼼수 방지) ---------------- */
    function m59InstRates() {
      var maint = 0, power = 0;
      try {
        for (var i = 0; i < G.instances.length; i++) {
          var inst = G.instances[i]; var d = ITEM_BY_ID[inst.itemId]; if (!d) continue;
          maint += (d.maint || 0);
          if (inst.state === 'ready' || inst.state === 'in_use' || inst.state === 'dirty') power += (d.power || 0) * 0.25 * (typeof m60PowerMultForInst === 'function' ? m60PowerMultForInst(inst) : 1);   /* M6.0 — 2인 파티 숙박 객실 전력 ×1.25 */
        }
      } catch (e) {}
      return { maint: maint, power: power };
    }
    function m59AccReset() { m59State.acc = { t: 0, maint: 0, power: 0 }; }

    try {
      if (typeof updateGuests === 'function') {
        var __m59PrevUpdateGuests = updateGuests;
        updateGuests = function (dt) {
          var prevSpawnT = (G && typeof G.spawnT === 'number') ? G.spawnT : 0;
          __m59PrevUpdateGuests.apply(this, arguments);
          try {
            /* 수요 배수: spawnInterval ÷ 배수 (클램프 2.2~16초) */
            if (G && G.spawnT > prevSpawnT && prevSpawnT <= 0.35) {
              var dm = m59DemandMult();
              if (dm > 0 && dm !== 1) G.spawnT = m59Clamp(G.spawnT / dm, 2.2, 16);
            }
          } catch (e0) {}
          try {
            var dtv = (typeof dt === 'number' && dt > 0) ? dt : 0;
            if (dtv > 0 && G) {
              var r = m59InstRates();
              m59State.acc.t += dtv; m59State.acc.maint += r.maint * dtv; m59State.acc.power += r.power * dtv;
            }
          } catch (e1) {}
          try { m59FlushGuestReaction(); } catch (e2) {}
        };
      }
    } catch (eUG59) {}

    /* ---------------- 5) 원자 정산 (hotelUUID:gameDay:DAY_CLOSE) ---------------- */
    /* M6.0.1 — 저널은 단일 저장 revision(snapshot) 안의 m601.closeJournal 로 원자 커밋된다.
     * m601 이 있으면 별도 localStorage 키(ha_m59_close) 분할 쓰기를 하지 않는다. */
    function m59CloseStore() {
      try { if (typeof window !== 'undefined' && window.__HA_M601__ && typeof window.__HA_M601__.closeJournal === 'function') { var j0 = window.__HA_M601__.closeJournal(); if (j0 && typeof j0 === 'object') return j0; } } catch (eJ60) {}
      try { var o = JSON.parse(m59LsGet(K59_CLOSE) || '{}'); return (o && typeof o === 'object') ? o : {}; } catch (e) { return {}; }
    }
    function m59CloseStoreSave(o) {
      try { if (typeof window !== 'undefined' && window.__HA_M601__ && typeof window.__HA_M601__.setCloseJournal === 'function') { window.__HA_M601__.setCloseJournal(o); return; } } catch (eJ61) {}
      try { var ks = Object.keys(o); if (ks.length > 60) { ks.sort(function (a, b) { return (o[a].at || 0) - (o[b].at || 0); }); for (var i = 0; i < ks.length - 60; i++) delete o[ks[i]]; } m59LsSet(K59_CLOSE, JSON.stringify(o)); } catch (e) {}
    }
    function m59TxnOf(day) { return m59HotelId() + ':' + (day | 0) + ':DAY_CLOSE'; }

    function m59ComputeClose(day) {
      var info = m59Info(day);
      var wages = 0;
      try { for (var i = 0; i < G.staff.length; i++) wages += (G.staff[i].wagePerDay || 0); } catch (e) {}
      var inst = m59InstRates();
      var acc = m59State.acc;
      var maintBase = acc.t > 0.5 ? (acc.maint / acc.t) : inst.maint;
      var powerBase = acc.t > 0.5 ? (acc.power / acc.t) : inst.power;
      var maintSeason = maintBase * info.maint;
      var powerSeason = powerBase * info.power;
      var hvacDiff = powerSeason - powerBase;
      var maintDiff = maintSeason - maintBase;
      var extraRaw = hvacDiff + maintDiff;
      var extraPos = Math.max(0, extraRaw);
      var saving = Math.max(0, -extraRaw);
      /* 잔고 유보 900원: 추가비용 상한 축소 + 차액 명시 (기본 인건비/전력은 유지) */
      var coreRaw = wages + maintBase + powerBase;          /* 계절 요금 적용 전 기본 운영비 */
      var seasonTotalRaw = wages + maintSeason + powerSeason;
      var minReserve = 900;
      var allowedExtra = Math.max(0, G.cash - seasonTotalRaw - minReserve);
      /* extraRaw < 0(절약)이면 상한 없이 그대로 절약 반영 */
      var chargedExtra = extraPos;
      var deferred = 0;
      if (extraPos > 0 && chargedExtra > allowedExtra) { deferred = chargedExtra - allowedExtra; chargedExtra = allowedExtra; }
      var maintTarget = maintSeason, powerTarget = powerSeason;
      /* deferred(유보 900원 상한)만큼 냉난방 차액에서 먼저 덜어낸다 (이중 청구 금지) */
      if (deferred > 0) {
        var cutP = Math.min(deferred, Math.max(0, powerTarget - powerBase));
        powerTarget -= cutP; var rem = deferred - cutP;
        if (rem > 0) { var cutM = Math.min(rem, Math.max(0, maintTarget - maintBase)); maintTarget -= cutM; rem -= cutM; }
        if (rem > 0) powerTarget -= rem;
      }
      var wantTotal = wages + maintTarget + powerTarget;
      var fields = {
        season: info.key, seasonName: info.name, seasonEmoji: info.emoji,
        seasonDemand: info.demand, seasonTip: info.tip,
        seasonPowerMult: m59Round2(info.power), seasonMaintMult: m59Round2(info.maint),
        seasonBasePowerMult: info.powerBaseMult, seasonBaseMaintMult: info.maintBaseMult,
        seasonFirst7: info.first7,
        maintBase: m59Round1(maintBase), powerBase: m59Round1(powerBase),
        hvacDiff: m59Round1(hvacDiff), maintDiff: m59Round1(maintDiff),
        seasonExtraRaw: m59Round1(extraRaw), seasonChargedExtra: m59Round1(chargedExtra),
        seasonDeferred: m59Round1(deferred), seasonSaving: m59Round1(saving)
      };
      return { info: info, wages: wages, maintBase: maintBase, powerBase: powerBase, maintTarget: maintTarget, powerTarget: powerTarget,
        hvacDiff: hvacDiff, maintDiff: maintDiff, extraRaw: extraRaw, chargedExtra: chargedExtra, deferred: deferred,
        wantTotal: wantTotal, fields: fields, inst: inst, coreRaw: coreRaw, seasonTotalRaw: seasonTotalRaw };
    }

    function m59CloseDay(dayOverride) {
      if (typeof G === 'undefined' || !G) return null;
      var day = (dayOverride === undefined || dayOverride === null) ? (G.day | 0) : (dayOverride | 0);
      if (!day || day < 1) day = G.day | 0;
      var txn = m59TxnOf(day);
      var store = m59CloseStore();
      if (store[txn]) {
        m59State.stat.dupCloses++; m59State.stat.lastDupTxn = txn;
        try {
          if ((G.day | 0) <= day) { G.day = day + 1; G.daily = emptyDaily(G.day); m59AccReset(); saveState(); }
        } catch (eDup) {}
        m59State.stat.lastClose = { txn: txn, day: day, dup: true, charged: 0 };
        return JSON.parse(JSON.stringify(store[txn].report));
      }
      if (typeof __m59PrevRollDay !== 'function') return null;
      var c = m59ComputeClose(day);
      /* 기존 rollDay(기본) 계산을 우리 목표값과 정확히 일치하도록 카탈로그 가격을 동기 스케일 (호출 직후 원복) */
      var km = c.inst.maint > 0 ? (c.maintTarget / c.inst.maint) : 1;
      var kp = c.inst.power > 0 ? (c.powerTarget / c.inst.power) : 1;
      var touched = [], seenDef = {};
      try {
        for (var i = 0; i < G.instances.length; i++) {
          var def = ITEM_BY_ID[G.instances[i].itemId]; if (!def || seenDef[def.id]) continue;
          seenDef[def.id] = 1; touched.push([def, def.maint, def.power]);
          def.maint = (def.maint || 0) * km; def.power = (def.power || 0) * kp;
        }
      } catch (eT) {}
      var rep = null;
      try { rep = __m59PrevRollDay(); }
      finally {
        for (var j = 0; j < touched.length; j++) { touched[j][0].maint = touched[j][1]; touched[j][0].power = touched[j][2]; }
      }
      if (!rep) return null;
      var m59AtomicDone = false;
      try {
        var baseDeducted = c.wages + c.inst.maint * km + c.inst.power * kp;
        var delta = baseDeducted - c.wantTotal;
        if (Math.abs(delta) > 0.001) G.cash += delta;
        rep.maint = m59Round1(c.maintTarget);
        rep.power = m59Round1(c.powerTarget);
        rep.expTotal = m59Round1(c.wantTotal);
        rep.net = m59Round1((rep.revTotal || 0) - c.wantTotal);
        rep.cash = Math.round(G.cash);
        for (var k in c.fields) if (Object.prototype.hasOwnProperty.call(c.fields, k)) rep[k] = c.fields[k];
        rep.txn = txn;
        /* m51 식자재 자동구매 등 rollDay 뒤 차감분이 있으면 cash 만 갱신 */
        rep.cash = Math.round(G.cash);
        if (G.lastReport === rep) { /* same ref */ }
        /* history/lastReport 가 다른 객체를 가리켰다면 교체 */
        if (G.lastReport !== rep) G.lastReport = rep;
        if (G.history && G.history.length && G.history[G.history.length - 1] !== rep) G.history[G.history.length - 1] = rep;
        /* M6.0.1 — DAY_CLOSE 저널(txn) + 잔액 + day + 리포트를 동일 durable revision 객체 안에 원자 저장 */
        if (typeof window !== 'undefined' && window.__HA_M601__ && typeof window.__HA_M601__.commitDayClose === 'function') {
          m59AtomicDone = window.__HA_M601__.commitDayClose(txn, day, rep, store) === true;
        } else {
          try { saveState(true); } catch (eS) {}
        }
      } catch (ePatch) {}
      /* 원자 정산 기록 (M6.0.1 원자 커밋이 처리했으면 별도 저장 호출 없음) */
      try {
        if (!m59AtomicDone) {
          store[txn] = { day: day, at: Date.now(), txn: txn, report: JSON.parse(JSON.stringify(rep)) };
          m59CloseStoreSave(store);
        }
      } catch (eStore) {}
      m59State.stat.dayCloses++;
      m59State.stat.lastClose = { txn: txn, day: day, dup: false, charged: m59Round1(c.wantTotal), hvacDiff: m59Round1(c.hvacDiff), deferred: m59Round1(c.deferred), season: c.info.key };
      m59AccReset();
      /* 커밋 후 계절 전환: 배너 1회 + 몽실 멘트 + 손님 반응 */
      try {
        var prevInfo = m59Info(day);
        var nextIdx = m59SeasonOfDay(G.day);
        if (nextIdx !== prevInfo.idx) m59Transition(prevInfo.idx, nextIdx, G.day);
      } catch (eTr) {}
      return rep;
    }

    try {
      if (typeof rollDay === 'function') {
        var __m59PrevRollDay = rollDay;
        rollDay = function () { var r = m59CloseDay(undefined); return r; };
      }
    } catch (eRD59) {}

    /* ---------------- 6) 계절 전환 연출: 크로스페이드 + 배너 + 몽실 + 손님 반응 ---------------- */
    function m59Transition(fromIdx, toIdx, day) {
      if (fromIdx === toIdx) return false;
      var now = m59Now();
      m59State.transition = { from: fromIdx, to: toIdx, t0: now, dur: 1700, day: day };
      m59State.transitionCount++; m59State.stat.transitions++;
      m59State.announced = toIdx;
      var rec = m59SlotRec().rec;
      var firstEver = !(rec.bannerCount > 0);
      rec.announced = toIdx; rec.transitionCount = (rec.transitionCount || 0) + 1; rec.bannerCount = (rec.bannerCount || 0) + 1;
      m59SlotSave(rec);
      m59State.bannerCount = rec.bannerCount;
      m59PoolInitFor = -1;
      m59ShowBanner(toIdx, day, firstEver);
      var S = m59Def(toIdx);
      m59State.lastMongsil = { season: S.key, idx: toIdx, text: S.mongsil, day: day, at: Date.now() };
      m59State.pendingReaction = { season: toIdx, day: day };
      m59FlushGuestReaction();
      try { m59EnsureBadge(); m59UpdateBadge(); } catch (eB) {}
      return true;
    }
    function m59EnsureBannerDom() {
      try {
        var b = document.getElementById('m59SeasonBanner');
        if (b) return b;
        var vp = document.getElementById('viewport'); if (!vp) return null;
        b = document.createElement('div'); b.id = 'm59SeasonBanner'; b.className = 'm59-season-banner'; b.hidden = true;
        b.setAttribute('role', 'status'); b.setAttribute('aria-live', 'polite');
        b.innerHTML = '<div class="m59-sb-head"><span class="m59-sb-emoji" id="m59SbEmoji"></span><span class="m59-sb-title" id="m59SbTitle"></span></div>' +
          '<div class="m59-sb-line" id="m59SbLine"></div>';
        vp.appendChild(b);
        b.addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {} m59DismissBanner(true); });
        return b;
      } catch (e) { return null; }
    }
    function m59ShowBanner(idx, day, big) {
      var S = m59Def(idx);
      /* M6.0.1 — 모달/축하 토스트/컷신과 동시에 뜨지 않도록 단일 큐: 바쁘면 보류하고 닫힌 뒤 표시 */
      try {
        if (typeof window !== 'undefined' && window.__HA_M601__ && !window.__HA_M601__.bannerBypass && typeof window.__HA_M601__.holdBanner === 'function' && window.__HA_M601__.holdBanner(idx, day, big)) return false;
      } catch (eGB) {}
      var b = m59EnsureBannerDom(); if (!b) return false;
      var now = m59Now();
      b.hidden = false;
      b.className = 'm59-season-banner show ' + (big ? 'big' : 'small') + ' s-' + S.key;
      var em = document.getElementById('m59SbEmoji'), ti = document.getElementById('m59SbTitle'), li = document.getElementById('m59SbLine');
      if (em) em.textContent = S.emoji;
      if (ti) ti.textContent = big ? (S.name + '이 찾아왔어요!') : (S.name + ' 시작');
      if (li) li.textContent = '🛎️ 몽실: ' + S.mongsil;
      m59State.banner = { visible: true, big: !!big, shownAt: now, until: now + 2500, season: idx, seasonKey: S.key, day: day, text: (S.emoji + ' ' + S.name + ' — ' + S.mongsil), dismissed: false };
      m59State.lastBanner = { season: S.key, idx: idx, day: day, big: !!big, at: Date.now(), text: m59State.banner.text };
      m59State.stat.bannerShows++;
      /* 튜토리얼 알약/말풍선·컷신 카드와 겹치면 위치를 피해 올린다 */
      try { m59AvoidBannerOverlap(b); } catch (e0) {}
      try { if (m59BannerTimer) clearTimeout(m59BannerTimer); } catch (e1) {}
      m59BannerTimer = setTimeout(function () { m59DismissBanner(false); }, 2500);
      return true;
    }
    var m59BannerTimer = null;
    function m59DismissBanner(byTap) {
      try { if (m59BannerTimer) { clearTimeout(m59BannerTimer); m59BannerTimer = null; } } catch (e0) {}
      var b = document.getElementById('m59SeasonBanner');
      if (b) { b.hidden = true; b.className = 'm59-season-banner'; b.style.top = ''; }
      if (m59State.banner.visible) { m59State.banner.visible = false; m59State.banner.dismissed = !!byTap; }
    }
    function m59AvoidBannerOverlap(b) {
      var vp = document.getElementById('viewport'); if (!vp) return;
      var vr = vp.getBoundingClientRect(), br = b.getBoundingClientRect();
      b.style.top = '30px';
      br = b.getBoundingClientRect();
      var sels = ['#m46Bubble', '#m46Guide', '#m46FoldChip', '#m49ReactTxt', '#m49Reaction', '#m53Cut .m53-cut-card', '#m53Cut .m53-cut-badge', '#m51ShowBadge', '#m51Show', '#m56Card'];
      for (var i = 0; i < sels.length; i++) {
        var el = null; try { el = document.querySelector(sels[i]); } catch (e) {}
        if (!el || el.hidden) continue;
        var r = el.getBoundingClientRect();
        if (r.width < 2 || r.height < 2) continue;
        var ox = Math.min(br.right, r.right) - Math.max(br.left, r.left);
        var oy = Math.min(br.bottom, r.bottom) - Math.max(br.top, r.top);
        if (ox > 1 && oy > 1) {
          var newTop = Math.round(r.bottom - vr.top + 6);
          if (newTop + br.height > vr.height - 40) newTop = Math.max(6, Math.round(r.top - vr.top - br.height - 6));
          b.style.top = newTop + 'px';
          br = b.getBoundingClientRect();
        }
      }
    }
    function m59PickReactionGuest() {
      var prefer = [], any = [];
      try {
        for (var i = 0; i < G.guests.length; i++) {
          var g = G.guests[i]; if (!g) continue;
          if (g.m53cut || String(g.id).indexOf('c53_') === 0) continue;
          if (g.state === 'toExit' || g.state === 'resume') continue;
          var st = g.state;
          if (st === 'enter' || st === 'toFront' || st === 'waitFront' || st === 'toRoom') prefer.push(g);
          else any.push(g);
        }
      } catch (e) {}
      return prefer.length ? prefer[0] : (any.length ? any[0] : null);
    }
    function m59FlushGuestReaction() {
      var p = m59State.pendingReaction; if (!p) return false;
      if (typeof G === 'undefined' || !G) return false;
      var g = m59PickReactionGuest();
      if (!g) return false;
      var S = m59Def(p.season);
      if (m59State.reactionSeason === p.season) { m59State.pendingReaction = null; return false; }
      g.bubble = S.guest; g.bubbleT = Math.max(g.bubbleT || 0, 3.4);
      m59State.reactionSeason = p.season;
      m59State.lastReaction = { season: S.key, idx: p.season, gid: g.id, text: S.guest, day: p.day, at: Date.now() };
      m59State.reactionCount++; m59State.stat.reactions++;
      m59State.pendingReaction = null;
      var rec = m59SlotRec().rec; rec.reactionSeason = p.season; m59SlotSave(rec);
      return true;
    }

    /* ---------------- 7) 상단 HUD 계절 배지 ---------------- */
    function m59EnsureBadge() {
      try {
        var pill = document.getElementById('seasonPill');
        if (!pill) {
          var toprow2 = document.querySelector('.toprow2');
          var goal = document.getElementById('goalChip');
          pill = document.createElement('div');
          pill.id = 'seasonPill'; pill.className = 'pill season';
          pill.setAttribute('role', 'button'); pill.tabIndex = 0; pill.setAttribute('aria-label', '4계절 운영');
          if (toprow2 && goal && goal.parentNode === toprow2) toprow2.insertBefore(pill, goal);
          else if (toprow2) toprow2.appendChild(pill);
          pill.addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {} m59OpenPanel(); });
        }
        return pill;
      } catch (e) { return null; }
    }
    function m59UpdateBadge() {
      try {
        var info = m59Info();
        var pill = m59EnsureBadge(); if (!pill) return;
        var txt = info.emoji + ' ' + info.name;
        if (pill.textContent !== txt) pill.textContent = txt;
        pill.setAttribute('data-m59season', info.key);
        pill.setAttribute('data-m59day', String(info.day));
        pill.title = info.emoji + ' ' + info.name + ' · ' + info.day + '일차 (계절 ' + info.dayInSeason + '/7) · 수요 ×' + info.demand.toFixed(2) + ' · 전력 ×' + info.power.toFixed(2) + ' · 탭하면 4계절 운영';
      } catch (e) {}
    }
    try {
      if (typeof updateHud === 'function') {
        var __m59PrevUpdateHud = updateHud;
        updateHud = function () {
          var r = __m59PrevUpdateHud.apply(this, arguments);
          try { m59UpdateBadge(); } catch (e0) {}
          return r;
        };
      }
    } catch (eHud59) {}

    /* ---------------- 8) 운영 탭 4계절 요약 카드 + 설정 패널 ---------------- */
    var m59PanelOpen = false;
    function m59PanelHtml() {
      var info = m59Info();
      var S = info.def;
      var w = m59FacilityWeights();
      var themeTxt = w.theme.length ? w.theme.map(function (t) { return (M59_THEME_LABEL[t] || t) + ' ×1.15'; }).join(' · ') : '보유 테마 시설 없음';
      var nomTxt = w.present.length ? w.present.map(function (t) { return (M59_THEME_LABEL[t] || t) + ' ' + Math.round((w.nom[t] || 0) * 100) + '%'; }).join(' · ') : '시설 없음';
      var r = G && G.lastReport;
      var h = '';
      h += '<div class="m59-panel-head m59-p-' + S.key + '"><span class="m59-panel-emoji">' + S.emoji + '</span><div><b>' + S.name + '</b> · ' + info.day + '일차 (계절 ' + info.dayInSeason + '/7)' +
        '<br><small>' + (info.daysToNext <= 0 ? '오늘 밤 다음 계절로 바뀌어요' : (info.daysToNext + '일 뒤 ' + m59Def(info.idx + 1).emoji + ' ' + m59Def(info.idx + 1).name)) + ' · 7일마다 계절이 바뀌어요</small></div></div>';
      h += '<div class="section-title">이번 계절 수익·지출 배수</div>';
      h += '<div class="m59-grid">' +
        '<div class="m59-cell"><small>손님 수요</small><b>×' + info.demand.toFixed(2) + '</b></div>' +
        '<div class="m59-cell"><small>성공 팁</small><b>×' + info.tip.toFixed(2) + '</b></div>' +
        '<div class="m59-cell"><small>전력·냉난방</small><b>×' + info.power.toFixed(2) + '</b></div>' +
        '<div class="m59-cell"><small>유지비</small><b>×' + info.maint.toFixed(2) + '</b></div>' +
        '<div class="m59-cell wide"><small>테마 시설</small><b>' + m59Esc(themeTxt) + '</b></div>' +
        '<div class="m59-cell wide"><small>시설 가중치(정규화)</small><b>' + m59Esc(nomTxt) + '</b></div></div>';
      if (info.first7) h += '<div class="m59-note">🌱 첫 7일 초보 보호: 계절 요금 변동 폭을 25%만 반영해요.</div>';
      h += '<div class="m59-note">🏦 잔고 유보 900원: 하루 정산 뒤 잔고가 900원 아래로 내려가지 않게 계절 추가비용을 줄이고, 줄인 차액을 정산에 표시해요.</div>';
      h += '<div class="section-title">최근 일일 정산 — 계절 수익·지출</div>';
      if (r && r.season) {
        var hv = r.hvacDiff || 0;
        var hvTxt = (hv >= 0 ? '+' : '') + m59Num(hv) + '원';
        h += '<div class="kv"><span>계절</span><b>' + (r.seasonEmoji || '') + ' ' + m59Esc(r.seasonName || '') + ' (' + r.day + '일차)</b></div>';
        var sRows = [['room', '객실'], ['restaurant', '레스토랑'], ['bar', '바'], ['spa', '스파'], ['gym', '헬스장'], ['other', '기타']];
        for (var i = 0; i < sRows.length; i++) { var v = (r.rev && r.rev[sRows[i][0]]) || 0; if (v) h += '<div class="kv"><span>수입 · ' + sRows[i][1] + '</span><b>' + m59Num(v) + '원</b></div>'; }
        h += '<div class="kv"><span>수입 합계</span><b style="color:#1f7a5f">' + m59Num(r.revTotal) + '원</b></div>';
        h += '<div class="kv"><span>인건비</span><b>-' + m59Num(r.wages) + '원</b></div>';
        h += '<div class="kv"><span>유지비 <small>(기본 ' + m59Num(r.maintBase || 0) + ' · ×' + (r.seasonMaintMult || 1).toFixed(2) + ')</small></span><b>-' + m59Num(r.maint) + '원</b></div>';
        h += '<div class="kv"><span>전력 <small>(기본 ' + m59Num(r.powerBase || 0) + ' · ×' + (r.seasonPowerMult || 1).toFixed(2) + ')</small></span><b>-' + m59Num(r.power) + '원</b></div>';
        h += '<div class="kv m59-hvac"><span>└ 냉난방비 차액 <small>(' + (hv >= 0 ? '추가' : '절약') + ' · 이중 청구 없음)</small></span><b style="color:' + (hv >= 0 ? '#a94438' : '#1f7a5f') + '">' + hvTxt + '</b></div>';
        if (r.seasonDeferred > 0) h += '<div class="kv"><span>└ 유보 900원 상한으로 미청구 차액</span><b style="color:#a94438">-' + m59Num(r.seasonDeferred) + '원</b></div>';
        if (r.seasonFirst7) h += '<div class="kv"><span>└ 첫 7일 초보 보호 적용</span><b>완화</b></div>';
        h += '<div class="kv"><span><b>순이익</b></span><b style="color:' + ((r.net || 0) >= 0 ? '#1f7a5f' : '#b23c3a') + '">' + m59Num(r.net) + '원</b></div>';
      } else {
        h += '<div class="m59-note">아직 정산 기록이 없어요. 첫 정산 뒤 계절별 수익·지출과 냉난방비 차액이 여기에 표시돼요.</div>';
      }
      h += '<div class="section-title">입자 연출 설정</div>';
      var pm = m59State.particleMode;
      h += '<div class="m59-part-row">' +
        '<button type="button" class="m59-part-btn' + (pm === 'on' ? ' active' : '') + '" data-m59part="on">ON <small>48</small></button>' +
        '<button type="button" class="m59-part-btn' + (pm === 'low' ? ' active' : '') + '" data-m59part="low">줄이기 <small>24</small></button>' +
        '<button type="button" class="m59-part-btn' + (pm === 'min' ? ' active' : '') + '" data-m59part="min">최저 <small>12</small></button>' +
        '<button type="button" class="m59-part-btn' + (pm === 'off' ? ' active' : '') + '" data-m59part="off">OFF</button></div>';
      h += '<div class="m59-note">지금 입자 상한 <b>' + m59ParticleCap() + '개</b>' + (m59LowDevice() ? ' (저사양 기기 자동 24/12)' : '') + ' · 화면 밖 입자는 그리지 않아요.</div>';
      return h;
    }
    function m59OpenPanel() {
      try {
        if (typeof openModal !== 'function') return false;
        m59PanelOpen = true;
        openModal('🌸 4계절 운영', m59PanelHtml(), function (body) {
          try {
            body.querySelectorAll('[data-m59part]').forEach(function (b) {
              b.addEventListener('click', function () { m59SetParticleMode(b.getAttribute('data-m59part')); });
            });
            body.querySelectorAll('[data-m59close]').forEach(function (b) { b.addEventListener('click', m59ClosePanel); });
          } catch (e0) {}
        });
        try { var mb = document.getElementById('modalClose'); if (mb) mb.addEventListener('click', m59ClosePanel); } catch (e1) {}
        return true;
      } catch (e) { return false; }
    }
    function m59ClosePanel() { m59PanelOpen = false; }

    /* 일일 정산 모달에도 계절 손익(냉난방비 차액 별도) 덧붙임 */
    try {
      if (typeof openDailyModal === 'function') {
        var __m59PrevDaily = openDailyModal;
        openDailyModal = function () {
          var r = __m59PrevDaily.apply(this, arguments);
          try {
            var rep = G && G.lastReport;
            var body = document.getElementById('modalBody');
            if (rep && rep.season && body) {
              var hv = rep.hvacDiff || 0;
              var html = '<div class="section-title">' + (rep.seasonEmoji || '') + ' ' + m59Esc(rep.seasonName || '') + ' 계절 손익</div>' +
                '<div class="kv"><span>수요 ×' + (rep.seasonDemand || 1).toFixed(2) + ' · 팁 ×' + (rep.seasonTip || 1).toFixed(2) + '</span><b></b></div>' +
                '<div class="kv"><span>기본 전력 ' + m59Num(rep.powerBase || 0) + ' · 기본 유지비 ' + m59Num(rep.maintBase || 0) + '</span><b></b></div>' +
                '<div class="kv"><span>냉난방비 차액 <small>(' + (hv >= 0 ? '추가' : '절약') + ')</small></span><b style="color:' + (hv >= 0 ? '#a94438' : '#1f7a5f') + '">' + (hv >= 0 ? '+' : '') + m59Num(hv) + '원</b></div>' +
                (rep.seasonDeferred > 0 ? '<div class="kv"><span>유보 900원 상한으로 미청구 차액</span><b>-' + m59Num(rep.seasonDeferred) + '원</b></div>' : '') +
                (rep.seasonFirst7 ? '<div class="kv"><span>첫 7일 초보 보호</span><b>완화 적용</b></div>' : '');
              body.insertAdjacentHTML('beforeend', html);
            }
          } catch (e0) {}
          return r;
        };
      }
    } catch (eDM59) {}

    /* ---------------- 9) 건설 전 잔고 900원 미만 예상 경고 ---------------- */
    function m59WarnLowBalance(cost, label) {
      try {
        cost = Number(cost) || 0; if (cost <= 0 || typeof G === 'undefined' || !G) return false;
        var after = G.cash - cost;
        if (after < 900) {
          m59State.stat.lowWarns++;
          m59State.lastLowWarn = { cost: cost, label: label || '', cashBefore: Math.round(G.cash), after: Math.floor(after), need: Math.ceil(900 - after), day: G.day, at: Date.now() };
          try { showToast('⚠️ 공사 후 잔고 ' + Math.floor(after).toLocaleString() + '원 — 900원 미만이라 냉난방비 여유가 부족해요'); } catch (e0) {}
          return true;
        }
      } catch (e) {}
      return false;
    }
    try {
      if (typeof tryPlaceItem === 'function') {
        var __m59PrevTryPlace = tryPlaceItem;
        tryPlaceItem = function (itemId) {
          try { var d = ITEM_BY_ID[itemId]; if (d) m59WarnLowBalance(d.price, d.name); } catch (e0) {}
          return __m59PrevTryPlace.apply(this, arguments);
        };
      }
    } catch (eTP59) {}
    try {
      if (typeof m43ApplyPreset === 'function') {
        var __m59PrevApplyPreset = m43ApplyPreset;
        m43ApplyPreset = function (p, rect) {
          try {
            if (typeof m43PresetQuote === 'function') {
              var q = m43PresetQuote(p, rect);
              /* M6.2.3 — 패키지 고정가 선지급 브리지(__HA_M62_BRIDGE__)가 걸려 있으면 경고 기준 잔고도 실제 최종 잔고로 보정 */
              var br = (typeof window !== 'undefined' && window.__HA_M62_BRIDGE__) ? (Number(window.__HA_M62_BRIDGE__) || 0) : 0;
              if (q && q.ok) m59WarnLowBalance((q.total || 0) + br, (p && (p.name || p.short)) || '세트');
            }
          } catch (e0) {}
          return __m59PrevApplyPreset.apply(this, arguments);
        };
      }
    } catch (eAP59) {}

    /* ---------------- 10) ↩ 되돌리기(Undo) 시 컷신 '완성!'·감상 타임 즉시 취소 ---------------- */
    function m59OnUndo(rec) {
      try {
        var cancelled = false;
        var C = window.__HA_M53__;
        if (C && typeof C.cutCancel === 'function' && typeof C.cut === 'function') {
          var c = C.cut();
          if (c && c.on) { C.cutCancel('undo'); cancelled = true; }
        }
        var L = window.__HA_M51__;
        if (L && typeof L.isShowcasing === 'function' && L.isShowcasing()) {
          if (typeof L.clearCelebration === 'function') L.clearCelebration(); else if (L.skipShowcase) L.skipShowcase();
          cancelled = true;
        }
        try { var rx = document.getElementById('m49Reaction'); if (rx) { rx.hidden = true; rx.classList && rx.classList.remove('m49-react-pop'); } } catch (e0) {}
        try { var band = document.getElementById('m51Show'); if (band) band.hidden = true; } catch (e1) {}
        if (cancelled) m59State.stat.undoCancel++;
        return cancelled;
      } catch (e) { return false; }
    }
    try { window.__HA_M59_UNDO_HOOK__ = function (rec) { return m59OnUndo(rec); }; } catch (eU59) {}

    /* ---------------- 11) 시각 연출 API (m3_view 훅) ---------------- */
    var m59TintCache = {};
    function m59TintOf(key, tint, mode, alpha) {
      var ck = key + '|' + tint + '|' + mode + '|' + alpha;
      if (m59TintCache[ck]) return m59TintCache[ck];
      try {
        var V = window.__HA_VIEW3D__;
        if (!V || typeof V.frame !== 'function') return null;
        var fr = V.frame(key); if (!fr || !fr.im) return null;
        var f = fr.f, w = f[3], h = f[4];
        if (!(w > 0 && h > 0)) return null;
        var cv = document.createElement('canvas'); cv.width = w; cv.height = h;
        var c = cv.getContext('2d'); if (!c) return null;
        c.drawImage(fr.im, f[1], f[2], w, h, 0, 0, w, h);
        c.globalCompositeOperation = mode || 'source-atop';
        c.globalAlpha = (alpha === undefined) ? 0.6 : alpha;
        c.fillStyle = tint; c.fillRect(0, 0, w, h);
        c.globalCompositeOperation = 'source-over'; c.globalAlpha = 1;
        var out = { cv: cv, ax: f[5], ay: f[6], w: w, h: h };
        m59TintCache[ck] = out; return out;
      } catch (e) { return null; }
    }
    function m59SeasonStyle(idx) {
      var S = m59Def(idx);
      return { key: S.key, grassRGB: m59HexRGB(S.grass), grassA: S.grassA, tintRGB: m59HexRGB(S.tint), winRGB: m59HexRGB(S.win), winMul: S.winMul,
        backdrop: S.backdrop, grass: S.grass, roof: S.roof, tree: S.tree, treeAlt: S.treeAlt, tree3: S.tree3 || S.treeAlt, bush: S.bush, flower: S.flower };
    }
    function m59FadeInfo() {
      var tr = m59State.transition;
      if (!tr) return null;
      var f = m59Clamp((m59Now() - tr.t0) / (tr.dur || 1700), 0, 1);
      if (f >= 1) { m59State.transition = null; return null; }
      return { fade: f, from: tr.from, to: tr.to };
    }
    function m59DetailAt(x, y, seed) {
      var h = Math.sin((x * 127.1 + y * 311.7 + seed * 74.7)) * 43758.5453; return h - Math.floor(h);
    }
    function m59PoolInit(idx, W, H) {
      var cap = m59ParticleCap();
      var S = m59Def(idx);
      var kind = S.key;
      for (var i = 0; i < M59_POOL_MAX; i++) {
        var p = m59Pool[i];
        p.kind = kind;
        p.seed = i;
        p.x = m59DetailAt(i, 3, idx + 1) * (W || 384);
        p.y = m59DetailAt(i, 7, idx + 2) * (H || 560);
        p.phase = m59DetailAt(i, 11, idx + 3) * Math.PI * 2;
        if (kind === 'spring') { p.size = 2.6 + m59DetailAt(i, 5, 3) * 2.6; p.vx = -8 + m59DetailAt(i, 9, 4) * 16; p.vy = 16 + m59DetailAt(i, 13, 5) * 20; p.vr = -2.2 + m59DetailAt(i, 17, 6) * 4.4; p.rot = m59DetailAt(i, 19, 7) * 6.28; p.alpha = 0.75 + m59DetailAt(i, 21, 8) * 0.25; }
        else if (kind === 'summer') { p.size = 2.2 + m59DetailAt(i, 5, 3) * 3.2; p.vx = 2 + m59DetailAt(i, 9, 4) * 8; p.vy = -2 - m59DetailAt(i, 13, 5) * 5; p.vr = 0; p.rot = 0; p.alpha = 0.45 + m59DetailAt(i, 21, 8) * 0.4; }
        else if (kind === 'autumn') { p.size = 3.0 + m59DetailAt(i, 5, 3) * 3.0; p.vx = -14 + m59DetailAt(i, 9, 4) * 28; p.vy = 20 + m59DetailAt(i, 13, 5) * 24; p.vr = -3.2 + m59DetailAt(i, 17, 6) * 6.4; p.rot = m59DetailAt(i, 19, 7) * 6.28; p.alpha = 0.85; }
        else { p.size = 1.4 + m59DetailAt(i, 5, 3) * 2.4; p.vx = -6 + m59DetailAt(i, 9, 4) * 12; p.vy = 18 + m59DetailAt(i, 13, 5) * 26; p.vr = 0; p.rot = 0; p.alpha = 0.65 + m59DetailAt(i, 21, 8) * 0.35; }
      }
      m59PoolInitFor = idx;
    }
    function m59DrawLeaf(ctx, x, y, s, rot, col) {
      ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.fillStyle = col;
      ctx.beginPath(); ctx.moveTo(0, -s); ctx.quadraticCurveTo(s * 0.9, -s * 0.1, 0, s); ctx.quadraticCurveTo(-s * 0.9, -s * 0.1, 0, -s); ctx.fill();
      ctx.strokeStyle = 'rgba(120,70,30,0.35)'; ctx.lineWidth = Math.max(0.6, s * 0.12); ctx.beginPath(); ctx.moveTo(0, -s * 0.8); ctx.lineTo(0, s * 0.8); ctx.stroke();
      ctx.restore();
    }
    function m59DrawSparkle(ctx, x, y, s, a) {
      ctx.save(); ctx.translate(x, y); ctx.globalAlpha = a; ctx.fillStyle = '#FFF6C8';
      ctx.beginPath(); ctx.moveTo(0, -s); ctx.lineTo(s * 0.28, -s * 0.28); ctx.lineTo(s, 0); ctx.lineTo(s * 0.28, s * 0.28); ctx.lineTo(0, s); ctx.lineTo(-s * 0.28, s * 0.28); ctx.lineTo(-s, 0); ctx.lineTo(-s * 0.28, -s * 0.28); ctx.closePath(); ctx.fill();
      ctx.restore();
    }
    var m59DrawAPI = {
      backdrop: function () { try { var f = m59FadeInfo(); var a = m59SeasonStyle(m59CurIdx()).backdrop; if (f) { var b = m59SeasonStyle(f.from).backdrop; var t = f.fade; return ['rgb(' + Math.round(m59HexRGB(b[0])[0] * (1 - t) + m59HexRGB(a[0])[0] * t) + ',' + Math.round(m59HexRGB(b[0])[1] * (1 - t) + m59HexRGB(a[0])[1] * t) + ',' + Math.round(m59HexRGB(b[0])[2] * (1 - t) + m59HexRGB(a[0])[2] * t) + ')', 'rgb(' + Math.round(m59HexRGB(b[1])[0] * (1 - t) + m59HexRGB(a[1])[0] * t) + ',' + Math.round(m59HexRGB(b[1])[1] * (1 - t) + m59HexRGB(a[1])[1] * t) + ',' + Math.round(m59HexRGB(b[1])[2] * (1 - t) + m59HexRGB(a[1])[2] * t) + ')']; } return a; } catch (e) { return null; } },
      windowCol: function () { try { var S = m59Def(m59CurIdx()); return { rgb: m59HexRGB(S.win), mul: S.winMul }; } catch (e) { return null; } },
      /* 바닥(잔디) 계절 오버레이 + 바닥 디테일 · y=0.012 ~ 0.03 (객체보다 아래) */
      ground: function (a) {
        try {
          var ctx = a.ctx, project = a.project, cam = a.cam, tc = a.tc;
          if (!ctx || !tc || typeof G === 'undefined' || !G) return;
          var idx = m59CurIdx(); var st = m59SeasonStyle(idx);
          var fi = m59FadeInfo();
          var cols = G.cols, rows = G.rows;
          var W = a.W, H = a.H;
          function quad(x0, z0, x1, z1, y) {
            var p0 = project(x0, y, z0), p1 = project(x1, y, z0), p2 = project(x1, y, z1), p3 = project(x0, y, z1);
            ctx.beginPath(); ctx.moveTo(p0.x, p0.y); ctx.lineTo(p1.x, p1.y); ctx.lineTo(p2.x, p2.y); ctx.lineTo(p3.x, p3.y); ctx.closePath();
          }
          var gx0 = a.gx0, gx1 = a.gx1, gz0 = a.gz0, gz1 = a.gz1;
          ctx.save();
          for (var gy = gz0; gy <= gz1; gy++) {
            for (var gx = gx0; gx <= gx1; gx++) {
              var outside = (gx < 0 || gy < 0 || gx >= cols || gy >= rows);
              var isGrass = outside ? true : (a.FL_NAMES[tc.floorIdx[gy * cols + gx]] === 'grass');
              var p = project(gx + 0.5, 0, gy + 0.5);
              if (p.x < -60 || p.x > W + 60 || p.y < -60 || p.y > H + 60) continue;
              if (isGrass) {
                quad(gx, gy, gx + 1, gy + 1, 0.012);
                ctx.fillStyle = 'rgba(' + st.grassRGB[0] + ',' + st.grassRGB[1] + ',' + st.grassRGB[2] + ',' + st.grassA.toFixed(3) + ')';
                ctx.fill();
                if (fi) {
                  var fs = m59SeasonStyle(fi.from);
                  ctx.fillStyle = 'rgba(' + fs.grassRGB[0] + ',' + fs.grassRGB[1] + ',' + fs.grassRGB[2] + ',' + (fs.grassA * (1 - fi.fade)).toFixed(3) + ')';
                  ctx.fill();
                }
                /* 바닥 디테일: 봄 꽃 점 / 가을 낙엽 더미 / 겨울 발자국 점 */
                var dd = m59DetailAt(gx * 3 + 1, gy * 3 + 2, idx * 17 + 5);
                if (st.key === 'spring' && dd < 0.14) {
                  var fxp = project(gx + 0.25 + dd * 3, 0.02, gy + 0.3 + m59DetailAt(gx, gy, 31) * 0.4);
                  var fy2 = fxp.y; var fcol = dd < 0.05 ? '#FFE08A' : (dd < 0.10 ? '#FFFFFF' : '#FFB7C9');
                  ctx.fillStyle = fcol;
                  for (var fl = 0; fl < 3; fl++) { ctx.beginPath(); ctx.arc(fxp.x + (fl - 1) * 3.2 + dd * 6, fy2 + (fl % 2) * 2.4, 1.8, 0, Math.PI * 2); ctx.fill(); }
                } else if (st.key === 'autumn' && dd < 0.13) {
                  var lp = project(gx + 0.5 + (dd - 0.06) * 4, 0.02, gy + 0.62);
                  var colsL = ['#D98E4A', '#C65D3B', '#E3B341'];
                  for (var lf = 0; lf < 3; lf++) {
                    ctx.fillStyle = colsL[(lf + Math.floor(dd * 97)) % 3];
                    ctx.beginPath(); ctx.ellipse(lp.x + (lf - 1) * 4.2, lp.y + (lf % 2) * 2.2, 4.4, 2.2, (lf - 1) * 0.7, 0, Math.PI * 2); ctx.fill();
                  }
                } else if (st.key === 'winter' && dd < 0.16) {
                  var wp = project(gx + 0.5 + (dd - 0.08) * 5, 0.02, gy + 0.5 + (m59DetailAt(gx, gy, 41) - 0.5) * 0.4);
                  ctx.fillStyle = 'rgba(140,166,188,0.34)';
                  ctx.beginPath(); ctx.ellipse(wp.x - 2.4, wp.y, 2.6, 1.5, 0.2, 0, Math.PI * 2); ctx.fill();
                  ctx.beginPath(); ctx.ellipse(wp.x + 2.6, wp.y + 3.2, 2.6, 1.5, 0.2, 0, Math.PI * 2); ctx.fill();
                }
              } else if (st.key === 'winter' && !outside && a.FL_NAMES[tc.floorIdx[gy * cols + gx]] === 'road') {
                quad(gx, gy, gx + 1, gy + 1, 0.013);
                ctx.fillStyle = 'rgba(238,244,248,0.34)'; ctx.fill();
              }
            }
          }
          ctx.restore();
        } catch (e) { try { window.__HA_M59_ERR__ = String(e && e.stack || e); } catch (e2) {} }
      },
      /* 나무·꽃·돌·아치 등 장식 스프라이트 계절 틴트 (캐시된 작은 오프스크린 캔버스 재사용) */
      decor: function (a) {
        try {
          var o = a.o, sc = a.sc, ctx = a.ctx;
          var key = o.key || '';
          var isArch = (key === 'arch');
          var isTree = (key.indexOf('tree') === 0);
          var isBush = (key.indexOf('bush') === 0);
          var isFlower = (key.indexOf('flowers') === 0);
          var isStone = (key.indexOf('stone') === 0);
          if (!isArch && !isTree && !isBush && !isFlower && !isStone) return false;
          var idx = m59CurIdx(); var S = m59Def(idx);
          var tint = null, alpha = 0.62, snowCap = false;
          var seed = 0; try { seed = parseInt(String(o.u || '0').replace(/\D/g, '').slice(-3), 10) || 0; } catch (e0) {}
          if (isArch) { tint = S.roof; alpha = idx === 3 ? 0.55 : 0.38; snowCap = (idx === 3); }
          else if (isTree && key.indexOf('treeB') === 0) {
            tint = idx === 0 ? S.treeAlt : (idx === 1 ? S.tree : (idx === 2 ? S.treeAlt : S.tree));
            alpha = 0.66; snowCap = (idx === 3);
          } else if (isTree) {
            if (idx === 0) tint = S.tree; else if (idx === 1) tint = S.tree; else if (idx === 2) tint = [S.tree, S.treeAlt, S.tree3][seed % 3]; else tint = S.treeAlt;
            alpha = idx === 3 ? 0.68 : 0.64; snowCap = (idx === 3);
          } else if (isBush) { tint = S.bush; alpha = 0.62; snowCap = (idx === 3); }
          else if (isFlower) { tint = S.flower; alpha = idx === 3 ? 0.82 : 0.66; snowCap = (idx === 3); }
          else if (isStone) { if (idx === 3) { tint = '#F2F8FC'; alpha = 0.6; } else if (idx === 2) { tint = '#D9C7A0'; alpha = 0.45; } else return false; }
          if (!tint) return false;
          var tx = m59TintOf(key, tint, 'source-atop', alpha);
          if (!tx) return false;
          var V = window.__HA_VIEW3D__; var fr = V && V.frame ? V.frame(key) : null; if (!fr) return false;
          var f = fr.f;
          ctx.drawImage(tx.cv, 0, 0, tx.w, tx.h, o.sx - tx.ax * sc, o.sy - tx.ay * sc, tx.w * sc, tx.h * sc);
          if (idx === 3 && snowCap) {
            /* 겨울 눈 캡: 나무/관목/아치 윗부분에 소복하게 */
            var topY = o.sy - tx.ay * sc;
            var dw = tx.w * sc, dh = tx.h * sc;
            ctx.save();
            ctx.fillStyle = 'rgba(250,253,255,0.92)';
            if (isArch) { ctx.beginPath(); ctx.ellipse(o.sx, topY + dh * 0.09, dw * 0.34, dh * 0.055, 0, 0, Math.PI * 2); ctx.fill(); }
            else if (isTree) { ctx.beginPath(); ctx.ellipse(o.sx - dw * 0.10, topY + dh * 0.17, dw * 0.20, dh * 0.045, -0.15, 0, Math.PI * 2); ctx.fill(); ctx.beginPath(); ctx.ellipse(o.sx + dw * 0.14, topY + dh * 0.24, dw * 0.16, dh * 0.04, 0.2, 0, Math.PI * 2); ctx.fill(); }
            else if (isBush) { ctx.beginPath(); ctx.ellipse(o.sx, topY + dh * 0.22, dw * 0.26, dh * 0.08, 0, 0, Math.PI * 2); ctx.fill(); }
            else if (isFlower) { ctx.beginPath(); ctx.ellipse(o.sx, topY + dh * 0.45, dw * 0.34, dh * 0.16, 0, 0, Math.PI * 2); ctx.fill(); }
            ctx.restore();
          }
          return true;
        } catch (e) { try { window.__HA_M59_ERR__ = String(e && e.stack || e); } catch (e2) {} return false; }
      },
      /* 렌더 매 프레임: 계절 앰비언트 틴트(크로스페이드) + 날씨 입자 + 구름 그림자 — 오버레이(라벨/버튼)보다 먼저 */
      weather: function (a) {
        try {
          var ctx = a.ctx, t = a.t, dt = (a.dt && a.dt > 0) ? Math.min(0.05, a.dt) : 0.016, W = a.W, H = a.H;
          if (!ctx || typeof G === 'undefined' || !G) return;
          var idx = m59CurIdx(); var st = m59SeasonStyle(idx);
          var fi = m59FadeInfo();
          ctx.save();
          /* 앰비언트 계절 틴트 */
          var ta = st.key === 'winter' ? 0.15 : st.key === 'autumn' ? 0.11 : st.key === 'summer' ? 0.07 : 0.06;
          if (fi) {
            var fs = m59SeasonStyle(fi.from);
            var fa = fs.key === 'winter' ? 0.15 : fs.key === 'autumn' ? 0.11 : fs.key === 'summer' ? 0.07 : 0.06;
            ctx.fillStyle = 'rgba(' + fs.tintRGB[0] + ',' + fs.tintRGB[1] + ',' + fs.tintRGB[2] + ',' + (fa * (1 - fi.fade)).toFixed(3) + ')'; ctx.fillRect(0, 0, W, H);
            ta *= fi.fade;
          }
          ctx.fillStyle = 'rgba(' + st.tintRGB[0] + ',' + st.tintRGB[1] + ',' + st.tintRGB[2] + ',' + ta.toFixed(3) + ')'; ctx.fillRect(0, 0, W, H);
          if (st.key === 'winter') { ctx.fillStyle = 'rgba(200,224,246,0.06)'; ctx.fillRect(0, 0, W, H); }
          /* 여름: 구름 그림자 이동 */
          if (st.key === 'summer') {
            for (var c = 0; c < 2; c++) {
              var cxp = ((t * (9 + c * 5) + c * (W * 0.6) + 100) % (W + 360)) - 180;
              var cyp = H * (0.28 + c * 0.34);
              var cg = ctx.createRadialGradient(cxp, cyp, 10, cxp, cyp, 150);
              cg.addColorStop(0, 'rgba(34,52,72,0.085)'); cg.addColorStop(0.6, 'rgba(34,52,72,0.045)'); cg.addColorStop(1, 'rgba(34,52,72,0)');
              ctx.fillStyle = cg; ctx.beginPath(); ctx.ellipse(cxp, cyp, 150, 62, 0, 0, Math.PI * 2); ctx.fill();
            }
          }
          /* 입자 pool (상한 48/24/12/0 · 화면 밖 culling) */
          var cap = m59ParticleCap();
          if (m59PoolInitFor !== idx) m59PoolInit(idx, W, H);
          if (cap > 0) {
            var pal = st.key === 'spring' ? ['#FFB7C9', '#FFD9E4', '#FFFFFF'] : st.key === 'autumn' ? ['#D98E4A', '#C65D3B', '#E3B341'] : st.key === 'winter' ? ['#FFFFFF', '#EEF6FF'] : ['#FFF6C8'];
            var fadeIn = fi ? fi.fade : 1;
            for (var i = 0; i < cap; i++) {
              var p = m59Pool[i];
              var sway = Math.sin(t * 1.4 + p.phase) * (st.key === 'summer' ? 2 : 10);
              p.x += (p.vx + sway) * dt; p.y += p.vy * dt; p.rot += p.vr * dt;
              if (p.y > H + 16) { p.y = -14; p.x = Math.random() * W; }
              if (p.y < -20) { p.y = H + 12; p.x = Math.random() * W; }
              if (p.x < -18) p.x = W + 12; else if (p.x > W + 18) p.x = -12;
              if (p.x < -20 || p.x > W + 20 || p.y < -20 || p.y > H + 20) continue;
              ctx.globalAlpha = p.alpha * fadeIn;
              if (st.key === 'spring') {
                ctx.save(); ctx.translate(p.x, p.y); ctx.rotate(p.rot);
                ctx.fillStyle = pal[i % pal.length];
                ctx.beginPath(); ctx.ellipse(0, 0, p.size, p.size * 0.55, 0, 0, Math.PI * 2); ctx.fill();
                ctx.restore();
              } else if (st.key === 'summer') {
                var tw = 0.35 + 0.65 * Math.abs(Math.sin(t * 2.2 + p.phase));
                m59DrawSparkle(ctx, p.x, p.y, p.size * (0.7 + 0.5 * tw), p.alpha * tw * fadeIn);
              } else if (st.key === 'autumn') {
                m59DrawLeaf(ctx, p.x, p.y, p.size, p.rot, pal[i % pal.length]);
              } else {
                ctx.fillStyle = pal[i % pal.length];
                ctx.beginPath(); ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2); ctx.fill();
              }
            }
            ctx.globalAlpha = 1;
          }
          ctx.restore();
        } catch (e) { try { window.__HA_M59_ERR__ = String(e && e.stack || e); } catch (e2) {} }
      }
    };
    try { window.__HA_M59_DRAW__ = m59DrawAPI; } catch (eDraw59) {}

    /* ---------------- 12) 부팅 · 새 게임 훅 ---------------- */
    function m59SyncForHotel() {
      try {
        var rec = m59SlotRec().rec;
        var idx = m59CurIdx();
        /* 기존 저장: 현재 day 기준 자동 계산 — 첫 로드는 조용히 기준만 맞춘다(배너 없음) */
        rec.announced = idx;
        m59State.announced = idx;
        m59State.bannerCount = rec.bannerCount || 0;
        m59State.transitionCount = rec.transitionCount || 0;
        rec.reactionSeason = rec.reactionSeason === undefined ? -1 : rec.reactionSeason;
        m59SlotSave(rec);
        m59State.transition = null; m59State.pendingReaction = null;
        m59State.reactionSeason = rec.reactionSeason;
        m59AccReset();
        m59PoolInitFor = -1;
        m59TintCache = {};
        m59DismissBanner(false);
        m59EnsureBadge(); m59UpdateBadge();
      } catch (e) {}
    }
    try {
      var __m59NewGoshiwon = newGoshiwonGame;
      newGoshiwonGame = function () {
        var r = __m59NewGoshiwon.apply(this, arguments);
        try { m59SyncForHotel(); } catch (e0) {}
        return r;
      };
    } catch (eNG59) {}
    try {
      if (typeof newEmptyGame === 'function') {
        var __m59NewEmpty = newEmptyGame;
        newEmptyGame = function () {
          var r = __m59NewEmpty.apply(this, arguments);
          try { m59SyncForHotel(); } catch (e0) {}
          return r;
        };
      }
    } catch (eNE59) {}
    try {
      if (typeof loadState === 'function') {
        var __m59LoadState = loadState;
        loadState = function () {
          var r = __m59LoadState.apply(this, arguments);
          try { if (r) m59SyncForHotel(); } catch (e0) {}
          return r;
        };
      }
    } catch (eLS59) {}
    try {
      if (typeof restoreSnap === 'function') {
        var __m59RestoreSnap = restoreSnap;
        restoreSnap = function (snap) {
          var ok = __m59RestoreSnap.apply(this, arguments);
          try { if (ok) { m59AccReset(); m59PoolInitFor = -1; m59TintCache = {}; m59State.transition = null; m59DismissBanner(false); m59EnsureBadge(); m59UpdateBadge(); } } catch (e0) {}
          return ok;
        };
      }
    } catch (eRS59) {}
    try {
      if (window.__HA_M34_H__ && typeof window.__HA_M34_H__.bootAfter === 'function') {
        var __m59BootAfter = window.__HA_M34_H__.bootAfter;
        window.__HA_M34_H__.bootAfter = function () {
          var r = __m59BootAfter.apply(this, arguments);
          try { m59State.booted = true; m59EnsureBadge(); m59UpdateBadge(); m59EnsureBannerDom(); } catch (e0) {}
          return r;
        };
      }
    } catch (eBA59) {}

    /* ---------------- 12-b) P2 — 2/5 객실 단계 표기 통일 (진행 1/3→2/3→3/3 · 규격 · 비용) ---------------- */
    try {
      if (typeof m46StepText === 'function') {
        var __m59StepText = m46StepText;
        m46StepText = function (info) {
          var s = __m59StepText.apply(this, arguments) || '';
          try {
            if (G && G.m52econ && G.startMode === 'goshiwon' && info && info.key === 'room') {
              var soft = 0;
              for (var i = 0; i < G.zones.length; i++) {
                var z = G.zones[i]; if (!z || z.type !== 'room') continue;
                var rcs = z.reasonCodes || [];
                var okc = (z.status === 'valid') || (rcs.length && rcs.every(function (r) { return r === 'missing_furniture'; }));
                if (okc) soft++;
              }
              var cnt = Math.min(3, soft);
              var P = (typeof M46_BY_KEY !== 'undefined' && M46_BY_KEY.room1) ? M46_BY_KEY.room1 : null;
              var rw = P ? P.w : 4, rh = P ? P.h : 4;
              var cost = (typeof M52_PRICES !== 'undefined' && M52_PRICES.room1) ? M52_PRICES.room1 : 0;
              var costTxt = cost ? (' (' + m59Num(cost) + '원)') : '';
              if (m43Preset && m43Preset.preset && m43Preset.preset.zone === 'room') {
                return '2/5 · 객실 ' + cnt + '/3 — 여기! [✅ 확정]을 누르면 ' + rw + '×' + rh + ' 객실 완성!' + costTxt + ' 다른 빈 칸을 탭하면 자리를 옮겨요.';
              }
              return '2/5 · 객실 ' + cnt + '/3 — [＋ 방 붙이기]로 ' + rw + '×' + rh + ' 객실을 한 번에 지어요' + costTxt;
            }
          } catch (e0) {}
          return s;
        };
      }
    } catch (eST59) {}
    /* 스토리 레이어(m49)가 2/5 객실 단계 문구를 업그레이드 대사·3×3으로 바꿔치던 것 → 진행 1/3→2/3→3/3 · 4×4 · 비용으로 통일 */
    try {
      var _m59M49 = window.__HA_M49__;
      if (_m59M49 && typeof _m59M49.decorateModel === 'function') {
        var __m59Decorate = _m59M49.decorateModel;
        _m59M49.decorateModel = function (model) {
          var m = __m59Decorate.apply(this, arguments);
          try {
            if (m && m.mode === 'tutorial' && m.key === 'room' && G && G.startMode === 'goshiwon') {
              var soft = 0;
              for (var i = 0; i < G.zones.length; i++) {
                var z = G.zones[i]; if (!z || z.type !== 'room') continue;
                var rcs = z.reasonCodes || [];
                var okc = (z.status === 'valid') || (rcs.length && rcs.every(function (r) { return r === 'missing_furniture'; }));
                if (okc) soft++;
              }
              var cnt = Math.min(3, soft);
              var P = (typeof M46_BY_KEY !== 'undefined' && M46_BY_KEY.room1) ? M46_BY_KEY.room1 : null;
              var rw = P ? P.w : 4, rh = P ? P.h : 4;
              var cost = (typeof M52_PRICES !== 'undefined' && M52_PRICES.room1) ? M52_PRICES.room1 : 0;
              var costTxt = cost ? (' (' + m59Num(cost) + '원)') : '';
              if (m43Preset && m43Preset.preset && m43Preset.preset.zone === 'room') {
                m.text = '객실 ' + cnt + '/3 — 목표 3실! 여기! [✅ 확정]을 누르면 ' + rw + '×' + rh + ' 객실 완성!' + costTxt;
              } else {
                m.text = '객실 ' + cnt + '/3 — 목표 3실! [＋ 방 붙이기]로 ' + rw + '×' + rh + ' 객실을 지어요' + costTxt;
              }
              if (m.tip) m.tip = String(m.tip).replace(/3×3/g, rw + '×' + rh);
            }
          } catch (e0) {}
          return m;
        };
      }
    } catch (eDM59) {}

    /* ---------------- 13) 공개 API ---------------- */
    try {
      window.__HA_M59__ = {
        build: 'M6.3.0',
        seasons: function () { return M59_SEASONS.map(function (s) { return { key: s.key, name: s.name, emoji: s.emoji, grass: s.grass, tree: s.tree, treeAlt: s.treeAlt, roof: s.roof, tint: s.tint, win: s.win, demand: s.demand, tip: s.tip, power: s.power, maint: s.maint, theme: s.theme.slice(), mongsil: s.mongsil, guest: s.guest }; }); },
        seasonOf: m59SeasonOfDay,
        current: function () { return m59Info(); },
        info: m59Info,
        dayInSeason: m59DayInSeason,
        daysToNext: m59DaysToNext,
        demandMult: m59DemandMult,
        tipMult: m59TipMult,
        previewClose: function (day) {
          try {
            var d = (day === undefined) ? G.day : day;
            var c = m59ComputeClose(d);
            return { day: d, txn: m59TxnOf(d), season: c.info.key, wages: m59Round1(c.wages), maintBase: m59Round1(c.maintBase), powerBase: m59Round1(c.powerBase),
              maintTarget: m59Round1(c.maintTarget), powerTarget: m59Round1(c.powerTarget), hvacDiff: m59Round1(c.hvacDiff), extraRaw: m59Round1(c.extraRaw),
              chargedExtra: m59Round1(c.chargedExtra), deferred: m59Round1(c.deferred), wantTotal: m59Round1(c.wantTotal), fields: c.fields };
          } catch (e) { return null; }
        },
        closeDay: function (day) { return m59CloseDay(day); },
        txnOf: m59TxnOf,
        closeLog: function () { return m59CloseStore(); },
        closeStats: function () { return JSON.parse(JSON.stringify(m59State.stat)); },
        themeWeights: m59FacilityWeights,
        particleCap: m59ParticleCap,
        particleMode: function () { return m59State.particleMode; },
        setParticleMode: m59SetParticleMode,
        poolSize: function () { return m59Pool.length; },
        renderDebug: function () { return { poolSize: m59Pool.length, cap: m59ParticleCap(), mode: m59State.particleMode, transition: m59State.transition ? { from: m59State.transition.from, to: m59State.transition.to } : null, err: window.__HA_M59_ERR__ || null, tintCache: Object.keys(m59TintCache).length }; },
        banner: function () {
          var b = document.getElementById('m59SeasonBanner');
          var rect = null, vis = false;
          if (b && !b.hidden) { var r = b.getBoundingClientRect(); vis = r.width > 2 && r.height > 2; rect = { x0: Math.round(r.left), y0: Math.round(r.top), x1: Math.round(r.right), y1: Math.round(r.bottom), w: Math.round(r.width), h: Math.round(r.height) }; }
          return { visible: vis, state: JSON.parse(JSON.stringify(m59State.banner)), last: m59State.lastBanner ? JSON.parse(JSON.stringify(m59State.lastBanner)) : null, rect: rect, count: m59State.stat.bannerShows, text: b ? (b.innerText || '').replace(/\s+/g, ' ').trim() : '' };
        },
        dismissBanner: function () { m59DismissBanner(true); return true; },
        transition: function () { return m59State.transition ? JSON.parse(JSON.stringify(m59State.transition)) : null; },
        lastMongsil: function () { return m59State.lastMongsil ? JSON.parse(JSON.stringify(m59State.lastMongsil)) : null; },
        lastReaction: function () { return m59State.lastReaction ? JSON.parse(JSON.stringify(m59State.lastReaction)) : null; },
        pendingReaction: function () { return m59State.pendingReaction ? JSON.parse(JSON.stringify(m59State.pendingReaction)) : null; },
        flushReaction: m59FlushGuestReaction,
        transitionTo: function (idx, day) { return m59Transition(m59CurIdx(), idx, day || (G ? G.day : 1)); },
        showBanner: function (idx, day, big) {
          var pb = false;
          try { if (typeof window !== 'undefined' && window.__HA_M601__) { pb = window.__HA_M601__.bannerBypass; window.__HA_M601__.bannerBypass = true; } } catch (e0) {}
          try { return m59ShowBanner(idx, day, big); } finally { try { if (typeof window !== 'undefined' && window.__HA_M601__) window.__HA_M601__.bannerBypass = pb; } catch (e1) {} }
        },
        forceTransition: function (fromIdx, toIdx, day) { return m59Transition(fromIdx, toIdx, day || (G ? G.day : 1)); },
        badge: function () {
          var p = document.getElementById('seasonPill'); if (!p) return null;
          var r = p.getBoundingClientRect(); var tb = document.querySelector('.topbar'); var tr = tb ? tb.getBoundingClientRect() : null;
          return { exists: true, text: (p.textContent || '').trim(), season: p.getAttribute('data-m59season'), rect: { x0: Math.round(r.left), y0: Math.round(r.top), x1: Math.round(r.right), y1: Math.round(r.bottom), w: Math.round(r.width), h: Math.round(r.height) },
            insideTopbar: tr ? (r.left >= tr.left - 1 && r.right <= tr.right + 1 && r.top >= tr.top - 1 && r.bottom <= tr.bottom + 1) : null,
            topbarOverflow: tb ? (tb.scrollWidth - tb.clientWidth) : null };
        },
        openPanel: m59OpenPanel,
        panelHtml: m59PanelHtml,
        acc: function () { return { t: Math.round(m59State.acc.t * 100) / 100, maint: Math.round(m59State.acc.maint * 100) / 100, power: Math.round(m59State.acc.power * 100) / 100 }; },
        lowWarn: function () { return { count: m59State.stat.lowWarns, last: m59State.lastLowWarn ? JSON.parse(JSON.stringify(m59State.lastLowWarn)) : null }; },
        onUndo: m59OnUndo,
        resync: m59SyncForHotel
      };
    } catch (eAPI59) {}
  })();
