/* =========================================================================
 * M6.6.2 — Round 24 P2 마감 (뮤즈 #575 · GPT #576)
 *   P2-3  +원 플로팅 텍스트 동시 표시 상한(5) + 근접·단시간 합산
 *   P2-4  리뷰 카드 ↔ HUD/목표(퀘스트) 알약 ↔ 코칭/미션 칩 겹침 0px 클램프
 *   P2-5  같은 호텔 타이틀 왕복 시 미리보기·확정 바 취소 (m34_extras/m3_view 훅과 함께)
 *   P2-6  2F 다회 확장 뒤 '방을 붙일 수 있어요' 토스트는 실제 신규 방 pill 이 있을 때만
 * ========================================================================= */
(function () {
  'use strict';
  if (typeof window === 'undefined' || typeof document === 'undefined') return;

  var B = 'M6.6.4';
  var M662 = {
    build: B,
    stats: { floatCalls: 0, floatIn: 0, floatOut: 0, floatMerged: 0, floatCapped: 0, floatDroppedAmt: 0,
      reviewClamps: 0, reviewMoved: 0, titleFlushes: 0, extToasts: 0, extRoomToast: 0, extNoRoomToast: 0, errors: 0 },
    lastFloat: null, lastReviewCard: null, lastExtToast: null
  };
  var FLOAT_MAX_REV = 5;
  var FLOAT_MERGE_TILES = 1.35;
  var FLOAT_MERGE_LIFE = 0.62;
  function tilePx() { try { return (typeof TILE === 'number' && TILE > 0) ? TILE : 32; } catch (e) { return 32; } }

  /* ---------------- P2-3: +원 플로팅 합산·상한 ---------------- */
  function prepareFloats(arr) {
    try {
      if (!arr || !arr.length) { return arr || []; }
      var T = tilePx();
      var revRx = /^\+\s*([\d,]+)\s*원(.*)$/;
      var revs = [], others = [];
      for (var i = 0; i < arr.length; i++) {
        var f = arr[i]; if (!f) continue;
        var m = revRx.exec(String(f.text || ''));
        if (m) {
          var amt = parseInt(String(m[1]).replace(/,/g, ''), 10) || 0;
          revs.push({ x: f.x, y: f.y, text: f.text, suffix: m[2] || '', color: f.color || '#d9931c', life: (typeof f.life === 'number' ? f.life : 1.2), amt: amt });
        } else {
          others.push(f);
        }
      }
      if (!revs.length) { M662.stats.floatCalls++; M662.stats.floatIn = arr.length; M662.stats.floatOut = arr.length; M662.lastFloat = { in: arr.length, out: arr.length, rev: 0 }; return arr; }
      /* 최신(life 큰 것) 우선 */
      revs.sort(function (a, b) { return (b.life || 0) - (a.life || 0); });
      var outRev = [];
      var dropped = 0, droppedAmt = 0, merged = 0;
      for (var r = 0; r < revs.length; r++) {
        var x = revs[r];
        var best = null, bestD = 1e9;
        for (var k = 0; k < outRev.length; k++) {
          var o = outRev[k];
          if ((o.suffix || '') !== (x.suffix || '')) continue;
          if (Math.abs((o.life || 0) - (x.life || 0)) > FLOAT_MERGE_LIFE) continue;
          var d = Math.hypot((o.x - x.x) / T, (o.y - x.y) / T);
          if (d <= FLOAT_MERGE_TILES && d < bestD) { bestD = d; best = o; }
        }
        if (best) {
          best.amt += x.amt; best.merged = (best.merged || 0) + 1;
          best.life = Math.max(best.life || 0, x.life || 0);
          if ((x.life || 0) > (best.life || 0)) { best.x = x.x; best.y = x.y; }
          merged++;
          continue;
        }
        if (outRev.length >= FLOAT_MAX_REV) {
          /* 상한 초과(M6.6.3 · 뮤즈 #578 P2): 근처(2.3타일) 합산 가능한 표시가 있으면 흡수,
             멀리 있어도 가장 가까운 +원 표시에 합산해 표시 합계 = 실제 합계 일치(drop 0) */
          var nb = null, nbD = 1e9;
          for (var k2 = 0; k2 < outRev.length; k2++) {
            var o2 = outRev[k2];
            if ((o2.suffix || '') !== (x.suffix || '')) continue;
            var d2 = Math.hypot((o2.x - x.x) / T, (o2.y - x.y) / T);
            if (d2 <= 2.3 && d2 < nbD) { nbD = d2; nb = o2; }
          }
          if (!nb) {
            for (var k3 = 0; k3 < outRev.length; k3++) {
              var o3 = outRev[k3];
              if ((o3.suffix || '') !== (x.suffix || '')) continue;
              var d3 = Math.hypot((o3.x - x.x) / T, (o3.y - x.y) / T);
              if (d3 < nbD) { nbD = d3; nb = o3; }
            }
          }
          if (nb) { nb.amt += x.amt; nb.merged = (nb.merged || 0) + 1; merged++; }
          else { dropped++; droppedAmt += x.amt; }
          continue;
        }
        outRev.push({ x: x.x, y: x.y, suffix: x.suffix || '', color: x.color, life: x.life, amt: x.amt, merged: 0, suffixTxt: x.suffix || '' });
      }
      /* 결과 표시 목록: 합산된 금액으로 text 재구성 */
      var out = [];
      for (var oi = 0; oi < others.length; oi++) out.push(others[oi]);
      for (var ri = 0; ri < outRev.length; ri++) {
        var q = outRev[ri];
        out.push({ x: q.x, y: q.y, text: '+' + Number(q.amt).toLocaleString() + '원' + (q.suffix || ''), color: q.color, life: q.life, amt: q.amt, merged: q.merged || 0 });
      }
      M662.stats.floatCalls++;
      M662.stats.floatIn = arr.length;
      M662.stats.floatOut = out.length;
      M662.stats.floatMerged += merged;
      M662.stats.floatCapped += dropped;
      M662.stats.floatDroppedAmt += droppedAmt;
      M662.lastFloat = { in: arr.length, out: out.length, revIn: revs.length, revOut: outRev.length, merged: merged, capped: dropped, droppedAmt: droppedAmt,
        sumIn: (function () { var s = 0; for (var z = 0; z < revs.length; z++) s += revs[z].amt; return s; })(),
        sumOut: (function () { var s = 0; for (var z2 = 0; z2 < outRev.length; z2++) s += outRev[z2].amt; return s; })(),
        shown: outRev.map(function (v) { return { text: '+' + v.amt + '원' + (v.suffix || ''), x: Math.round(v.x), y: Math.round(v.y), merged: v.merged || 0 }; }) };
      return out;
    } catch (e) { M662.stats.errors++; return arr; }
  }

  /* ---------------- P2-4: 리뷰 카드 y 클램프 (퀘스트 알약·HUD·코칭·미션 칩과 0px) ---------------- */
  function clampReviewCard() {
    try {
      var el = document.getElementById('m62ReviewCard'); if (!el) return;
      var cs = null; try { cs = getComputedStyle(el); } catch (eCs) {}
      if (el.hidden || (cs && (cs.display === 'none' || cs.visibility === 'hidden'))) return;
      var vp = document.getElementById('viewport'); if (!vp) return;
      var vpr = vp.getBoundingClientRect();
      var r = el.getBoundingClientRect();
      if (r.width < 2 || r.height < 2) return;
      var ids = ['m62Hud', 'm62GoalChip', '66MissionChip', 'm66MissionChip', 'm66Coach', 'alertStrip', '66TalentToast', 'm66TalentToast'];
      var need = 60;
      var hits = [];
      for (var i = 0; i < ids.length; i++) {
        var o = document.getElementById(ids[i]); if (!o || o === el || o.hidden) continue;
        var ocs = null; try { ocs = getComputedStyle(o); } catch (e2) {}
        if (ocs && (ocs.display === 'none' || ocs.visibility === 'hidden')) continue;
        var or = o.getBoundingClientRect(); if (or.width < 2 || or.height < 2) continue;
        if (or.right <= r.left + 0.5 || or.left >= r.right - 0.5) continue;
        if (or.bottom <= vpr.top || or.top >= vpr.top + vpr.height) continue;
        var bt = Math.ceil(or.bottom - vpr.top + 4);
        if (bt > need) need = bt;
        hits.push(ids[i]);
      }
      var maxTop = Math.round(vpr.height * 0.55);
      if (need > maxTop) need = maxTop;
      if (need < 4) need = 4;
      var v = need + 'px';
      var prev = el.style.top || '';
      if (prev !== v) {
        el.style.top = v;
        M662.stats.reviewMoved++;
        M662.stats.reviewClamps++;
      }
      M662.lastReviewCard = { top: need, prev: prev, hits: hits, vpTop: Math.round(vpr.top), rect: [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)] };
    } catch (e) { M662.stats.errors++; }
  }

  function bind() {
    /* 리뷰 카드가 뜨거나 HUD 높이가 바뀌면 즉시 클램프 */
    try {
      var rc = document.getElementById('m62ReviewCard');
      if (rc && typeof MutationObserver !== 'undefined' && !clampReviewCard._mo) {
        var mo = new MutationObserver(function () { try { clampReviewCard(); } catch (e) {} try { requestAnimationFrame(function () { try { clampReviewCard(); } catch (e2) {} }); } catch (eR) {} });
        mo.observe(rc, { attributes: true, attributeFilter: ['hidden', 'class', 'style'], childList: true, subtree: true, characterData: true });
        clampReviewCard._mo = mo;
      }
      var hud = document.getElementById('m62Hud');
      if (hud && typeof MutationObserver !== 'undefined' && !clampReviewCard._hmo) {
        var mo2 = new MutationObserver(function () { try { clampReviewCard(); } catch (e3) {} });
        mo2.observe(hud, { attributes: true, attributeFilter: ['hidden', 'class', 'style'], childList: true, subtree: true, characterData: true });
        clampReviewCard._hmo = mo2;
      }
    } catch (e0) {}
    try { setInterval(function () { if (!document.hidden) clampReviewCard(); }, 330); } catch (e1) {}
    try { window.addEventListener('resize', function () { try { clampReviewCard(); } catch (e2) {} }); } catch (e3) {}
  }

  /* ---------------- P2-6: 확장 뒤 '방을 붙일 수 있어요' 토스트 조건 헬퍼 ---------------- */
  function roomSlotsReady() {
    try {
      if (!window.__HA_M63__ || typeof window.__HA_M63__.slots !== 'function') return 0;
      var sl = window.__HA_M63__.slots(true) || [];
      var n = 0;
      for (var i = 0; i < sl.length; i++) {
        if (!sl[i]) continue;
        if (sl[i].kind === 'room' && !sl[i].planned && sl[i].state === 'ready') n++;
      }
      return n;
    } catch (e) { return 0; }
  }
  function noteExtToast(roomN, cost, kind) {
    M662.stats.extToasts++;
    if (roomN > 0) M662.stats.extRoomToast++; else M662.stats.extNoRoomToast++;
    M662.lastExtToast = { kind: kind || 'ext', at: Date.now(), roomSlots: roomN, cost: cost || 0, msg: roomN > 0 ? 'room' : 'plain' };
    return roomN > 0;
  }
  function noteTitleFlush(reason) { M662.stats.titleFlushes++; M662.lastTitleFlush = { reason: reason || 'title', at: Date.now() }; }

  function boot() {
    try { bind(); } catch (e) {}
  }
  try { if (document.readyState !== 'loading') setTimeout(boot, 260); else document.addEventListener('DOMContentLoaded', function () { setTimeout(boot, 260); }); } catch (eB) {}

  window.__HA_M662__ = {
    build: B,
    prepareFloats: prepareFloats,
    clampReviewCard: clampReviewCard,
    roomSlotsReady: roomSlotsReady,
    noteExtToast: noteExtToast,
    noteTitleFlush: noteTitleFlush,
    floatMax: FLOAT_MAX_REV,
    stats: function () { return JSON.parse(JSON.stringify(M662.stats)); },
    resetStats: function () { for (var k in M662.stats) M662.stats[k] = 0; M662.lastFloat = null; M662.lastReviewCard = null; M662.lastExtToast = null; return true; },
    lastFloat: function () { return M662.lastFloat ? JSON.parse(JSON.stringify(M662.lastFloat)) : null; },
    lastReviewCard: function () { return M662.lastReviewCard ? JSON.parse(JSON.stringify(M662.lastReviewCard)) : null; },
    lastExtToast: function () { return M662.lastExtToast ? JSON.parse(JSON.stringify(M662.lastExtToast)) : null; },
    lastTitleFlush: function () { return M662.lastTitleFlush ? JSON.parse(JSON.stringify(M662.lastTitleFlush)) : null; },
    __M: M662
  };
})();
