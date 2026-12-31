/* =========================================================================
 * M6.6.5 — 300게임일 무치트 건강검진 감사(data/m664_300day_audit.md) P1 2건 + P2 1건
 *   [P1-1] 목표 5단계 「도시의 랜드마크」 '전 시설 운영' 조건을 간단 모드 [시설]에서
 *          실제로 지을 수 있는 시설 기준(8종: 객실·로비·레스토랑·바·스파·헬스장·댄스홀·스카이라운지)으로 교정.
 *          (기존 ZONE_ORDER 7종에 있던 backoffice 는 간단 모드 [시설] 목록에 없어 평생 6/7 로 막혔음)
 *   [P1-2] 퀘스트 오픈 전 시설 선건설 시 무료 직원 보상 스킵 문제 → m64_quests_and_topfloors.js 내부에서 수정
 *          (구 세이브 legacySave 엄격 분리 · 신규 게임은 1회 지급 · 원장 중복 차단)
 *   [P2]   5F 완공 후 goalChip 이 "⭐ 손님 만족 리뷰 모으기"만 반복하던 문제 →
 *          m62NextGoal 꼬리에서 m665GoalChipHint() 로 남은 실제 목표 조건을 결론형 한 줄 안내
 * ========================================================================= */
(function () {
  'use strict';
  if (typeof window === 'undefined') return;

  var B = 'M6.6.5';
  var M665 = {
    build: B,
    stats: { goalProgressCalls: 0, goalHintCalls: 0, errors: 0 },
    lastHint: null
  };

  /* M6.6.5 목표 5단계 '전 시설 운영' 기준 — 간단 모드 [시설] 6종 + 기본으로 존재하는 객실·로비 = 8종.
     두 모드(간단 모드 · 직접 꾸미기) 모두 실제 플레이로 전부 지을 수 있는 시설만 포함한다. */
  var M665_ZONE_REQ = ['room', 'lobby', 'restaurant', 'bar', 'spa', 'gym', 'dancehall', 'skylounge'];
  var M665_FAC_ORDER = ['restaurant', 'bar', 'spa', 'gym', 'dancehall', 'skylounge'];
  var M665_FAC = {
    restaurant: { name: '레스토랑', emoji: '🍽️' },
    bar: { name: '바', emoji: '🍸' },
    spa: { name: '스파', emoji: '♨️' },
    gym: { name: '헬스장', emoji: '🏋️' },
    dancehall: { name: '댄스홀', emoji: '🪩' },
    skylounge: { name: '스카이라운지', emoji: '🌇' }
  };

  function G665() { try { return (typeof G !== 'undefined') ? G : null; } catch (e) { return null; } }
  function validCount665(type) {
    try { if (typeof countValidType === 'function') return countValidType(type) || 0; } catch (e) {}
    try {
      var g = G665(), n = 0;
      if (g && g.zones) for (var i = 0; i < g.zones.length; i++) if (g.zones[i] && g.zones[i].type === type && g.zones[i].status === 'valid') n++;
      return n;
    } catch (e2) { return 0; }
  }
  function operated665(type) {
    try {
      var n = validCount665(type);
      if (n <= 0) return false;
      var g = G665(); var st = (g && g.stats) || {};
      if (type === 'room' || type === 'lobby' || type === 'backoffice') return true;
      if (type === 'restaurant') return (st.restaurantServed || 0) > 0;
      if (type === 'bar') return (st.barServed || 0) > 0;
      if (type === 'spa') return (st.spaUsed || 0) > 0;
      if (type === 'gym') return (st.gymUsed || 0) > 0;
      if (type === 'dancehall') return (st.dancehallUsed || 0) > 0;
      if (type === 'skylounge') return (st.skyloungeUsed || 0) > 0;
      return true;
    } catch (e) { return false; }
  }

  /* ---------- P1-1: goalProgress(4) '전 시설 운영' 8종 기준으로 교정 ---------- */
  var __m665PrevGoalProgress = (typeof goalProgress === 'function') ? goalProgress : null;
  if (__m665PrevGoalProgress) {
    goalProgress = function (i) {
      try {
        if (i === 4) {
          var r = __m665PrevGoalProgress.call(this, i);
          M665.stats.goalProgressCalls++;
          if (r && r.items && r.items.length >= 1) {
            var okN = 0;
            for (var k = 0; k < M665_ZONE_REQ.length; k++) if (operated665(M665_ZONE_REQ[k])) okN++;
            r.items[0] = { label: '전 시설 운영 (' + M665_ZONE_REQ.length + '종)', cur: okN, need: M665_ZONE_REQ.length, ok: okN >= M665_ZONE_REQ.length };
            var met = true;
            for (var j = 0; j < r.items.length; j++) if (!r.items[j].ok) met = false;
            r.met = met;
          }
          return r;
        }
        return __m665PrevGoalProgress.apply(this, arguments);
      } catch (e) {
        M665.stats.errors++;
        try { return __m665PrevGoalProgress.apply(this, arguments); } catch (e2) { return { met: false, items: [] }; }
      }
    };
    /* 목표 문구(상세 목록)도 새 기준에 맞춘다 — verify_m1 은 title/done/next 만 검사 */
    try {
      if (typeof GOAL_COPY !== 'undefined' && GOAL_COPY && GOAL_COPY[4]) {
        GOAL_COPY[4].cond = '전 시설 운영, 평판 4.5, 누적 투숙객 300명, 고유 손님 20종 방문';
      }
    } catch (eGC) {}
  }

  /* ---------- P2: 5F 완공 후 goalChip 남은 실제 조건 결론형 한 줄 ---------- */
  function firstFacilityGap665() {
    for (var k = 0; k < M665_FAC_ORDER.length; k++) {
      var t = M665_FAC_ORDER[k], f = M665_FAC[t];
      if (validCount665(t) <= 0) return { kind: t, name: f.name, emoji: f.emoji, mode: 'build' };
      if (!operated665(t)) return { kind: t, name: f.name, emoji: f.emoji, mode: 'use' };
    }
    return null;
  }
  function repTxt665() {
    try { var r = (typeof repStars === 'function') ? repStars() : 0; return (Math.round((Number(r) || 0) * 10) / 10).toFixed(1); }
    catch (e) { return '0.0'; }
  }
  function m665GoalChipHint() {
    try {
      var g = G665(); if (!g) return null;
      M665.stats.goalHintCalls++;
      var done = (g.goals && g.goals.completed) || 0;
      if (done >= 5) { M665.lastHint = '🏆 모든 목표 달성 — 새 도시가 기다려요!'; return M665.lastHint; }
      var gp = (typeof goalProgress === 'function') ? goalProgress(done) : null;
      if (!gp || !gp.items || !gp.items.length) return null;
      var bad = null;
      for (var i = 0; i < gp.items.length; i++) { if (gp.items[i] && !gp.items[i].ok) { bad = gp.items[i]; break; } }
      if (!bad) return null;
      var out = null;
      var rep = repTxt665();
      if (done === 3) {
        if (/스파/.test(bad.label)) out = (validCount665('spa') > 0) ? '♨️ 스파 첫 손님 맞이하기' : '♨️ 스파 짓기 — ✨ 새 시설';
        else if (/헬스장/.test(bad.label)) out = (validCount665('gym') > 0) ? '🏋️ 헬스장 첫 손님 맞이하기' : '🏋️ 헬스장 짓기 — ✨ 새 시설';
        else if (/평판/.test(bad.label)) out = '⭐ 평판 4.0★까지 — 지금 ' + rep + '★';
        else if (/재방문/.test(bad.label)) out = '🔄 재방문 손님 ' + bad.cur + '/' + bad.need + '명';
      } else if (done === 4) {
        if (/전 시설/.test(bad.label)) {
          var gap = firstFacilityGap665();
          if (gap) out = '🏙️ 전 시설 ' + bad.cur + '/' + bad.need + ' — ' + gap.emoji + ' ' + gap.name + (gap.mode === 'build' ? ' 짓기' : ' 첫 손님 맞이');
          else out = '🏙️ 전 시설 운영 ' + bad.cur + '/' + bad.need;
        }
        else if (/평판/.test(bad.label)) out = '⭐ 평판 4.5★까지 — 지금 ' + rep + '★';
        else if (/누적 투숙객/.test(bad.label)) out = '🧳 누적 투숙객 ' + bad.cur + '/' + bad.need + '명';
        else if (/고유 손님/.test(bad.label)) out = '🎭 고유 손님 ' + bad.cur + '/' + bad.need + '종';
      }
      if (!out) {
        if (/평판/.test(bad.label)) out = '⭐ 평판 ' + ((bad.need || 0) / 10).toFixed(1) + '★까지 — 지금 ' + rep + '★';
        else out = '🎯 ' + bad.label + ' ' + bad.cur + '/' + bad.need;
      }
      M665.lastHint = out;
      return out;
    } catch (e) {
      M665.stats.errors++;
      return null;
    }
  }
  /* m62NextGoal(전역 IIFE 내부)이 호출할 수 있게 전역 함수로 노출 */
  window.m665GoalChipHint = m665GoalChipHint;

  try {
    window.__HA_M665__ = {
      build: B,
      zoneReq: M665_ZONE_REQ.slice(),
      facilities: M665_FAC_ORDER.slice(),
      operated: operated665,
      validCount: validCount665,
      hint: m665GoalChipHint,
      goalProgress: function (i) { return goalProgress(i); },
      stats: function () { return JSON.parse(JSON.stringify(M665.stats)); },
      resetStats: function () { M665.stats = { goalProgressCalls: 0, goalHintCalls: 0, errors: 0 }; M665.lastHint = null; return true; },
      lastHint: function () { return M665.lastHint; }
    };
  } catch (e) {}
})();
