
  /* ==================================================================
   * M6.1.3 — 잔여 P1 4건 마감 (뮤즈 #489 3건 · GPT #490 1건)
   *   A. [GPT #490 P1] m51OnNewDay 전층 M61.floors[0..4] 식당 판정 + 날짜별 1회 마커 G.m51.stockBuyDay (m51_extras.js)
   *   B. [뮤즈 #489 P1 ①] snapshot/restore guest/job m51 매칭 = guest.id/job.id Map + 깊은 복사 (m612_fixes.js)
   *   C. [뮤즈 #489 P1 ②] paidOrderIds/deductedOrderIds 상한 400건 정리(FIFO·날짜, 진행 중 주문 ID 보존) (m51_extras.js)
   *   D. [뮤즈 #489 P1 ③] snap.m51 없는 구 세이브 로드 시 이전 세션 G.m51 완전 초기화 (이 파일, outermost 래퍼)
   *   · 기완공 시설의 rewardedZones 'baseline:true' 무보상 기준선은 의도된 동작(M6_1_3_NOTES.md 참고)
   * ================================================================== */
  (function () {
    'use strict';
    if (typeof window === 'undefined') return;

    var M613 = {
      stats: { legacyResets: 0, normalized: 0, markPrunes: 0, lastReset: null, lastPrune: null, snapshots: 0 }
    };
    function m613Json(v) { try { return JSON.parse(JSON.stringify(v)); } catch (e) { return null; } }
    function m613EmptyStore() {
      return { paidOrderIds: {}, deductedOrderIds: {}, rewardedZones: {}, stockBuyDay: {} };
    }
    function m613NormalizeStore(s) {
      var o = (s && typeof s === 'object') ? s : {};
      if (!o.paidOrderIds || typeof o.paidOrderIds !== 'object') o.paidOrderIds = {};
      if (!o.deductedOrderIds || typeof o.deductedOrderIds !== 'object') o.deductedOrderIds = {};
      if (!o.rewardedZones || typeof o.rewardedZones !== 'object') o.rewardedZones = {};
      if (!o.stockBuyDay || typeof o.stockBuyDay !== 'object') o.stockBuyDay = {};
      return o;
    }
    function m613StoreCounts() {
      try {
        if (typeof G === 'undefined' || !G || !G.m51) return { paid: 0, deducted: 0, rewarded: 0, stockBuyDay: 0, total: 0 };
        var s = G.m51;
        var paid = Object.keys(s.paidOrderIds || {}).length;
        var ded = Object.keys(s.deductedOrderIds || {}).length;
        var rew = Object.keys(s.rewardedZones || {}).length;
        var sbd = Object.keys(s.stockBuyDay || {}).length;
        return { paid: paid, deducted: ded, rewarded: rew, stockBuyDay: sbd, total: paid + ded + rew + sbd };
      } catch (e) { return { paid: 0, deducted: 0, rewarded: 0, stockBuyDay: 0, total: 0 }; }
    }

    /* D) 구 세이브(snap.m51 없음) 로드 → 이전 세션 G.m51 완전 초기화 보장
     *    · outermost restoreSnap 래퍼: m612(G.m51 복원·m51ResumeAfterLoad) 다음에 실행된다.
     *    · snap.m51 이 있으면 정규화, 없으면 깨끗한 빈 저장소로 교체(이전 호텔의 paidOrderIds·deductedOrderIds·
     *      rewardedZones·stockBuyDay 잔존 0).
     *    · 로드 직후 C) 멱등 마커 상한(400건)도 한 번 정리한다. */
    try {
      var __m613PrevRestoreSnap = restoreSnap;
      restoreSnap = function (snapArg) {
        var prevCountsBefore = m613StoreCounts();
        var ok = __m613PrevRestoreSnap.apply(this, arguments);
        try {
          if (ok && typeof G !== 'undefined' && G) {
            var hasSnapM51 = !!(snapArg && snapArg.m51 && typeof snapArg.m51 === 'object');
            if (!hasSnapM51) {
              var prevCounts = prevCountsBefore;
              G.m51 = m613EmptyStore();
              M613.stats.legacyResets++;
              M613.stats.lastReset = { at: Date.now(), day: G.day || 1, cleared: prevCounts, guests: (G.guests || []).length };
            } else {
              G.m51 = m613NormalizeStore(G.m51);
              M613.stats.normalized++;
            }
            try {
              if (window.__HA_M51__ && typeof window.__HA_M51__.capMarks === 'function') {
                var pr = window.__HA_M51__.capMarks();
                if (pr && (pr.paid || pr.deducted)) { M613.stats.markPrunes++; M613.stats.lastPrune = pr; }
              }
            } catch (eC) {}
          }
        } catch (e0) {}
        return ok;
      };
    } catch (eR) {}

    try {
      window.__HA_M613__ = {
        build: 'M6.6.1',
        stats: function () { return m613Json(M613.stats) || {}; },
        resetStats: function () { M613.stats = { legacyResets: 0, normalized: 0, markPrunes: 0, lastReset: null, lastPrune: null, snapshots: 0 }; return true; },
        storeCounts: m613StoreCounts,
        emptyStore: m613EmptyStore,
        normalizeStore: m613NormalizeStore,
        orderMarkCap: 400
      };
      try { if (window.__HA_M612__) window.__HA_M612__.build = 'M6.1.3'; } catch (eB612) {}
      try { if (window.__HA_M611__) window.__HA_M611__.build = 'M6.1.3'; } catch (eB611) {}
      try { if (window.__HA_M51__) window.__HA_M51__.build = 'M6.1.3'; } catch (eB51) {}
    } catch (eAPI) {}
  })();
