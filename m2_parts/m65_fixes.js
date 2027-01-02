/* =========================================================================
 * M6.5 — 「나홀로 호텔 키우기」
 *   P1  m51 식당 이동(walk) reload 정지 — 이동감시 연결 · 재탐색 상한 후 안전 정리(결제 중복 0)
 *   ·   상단 👥 N명 = 호텔 안 전체 손님 실시간 집계 (로비·대기·이동·객실·식당·바·헬스·댄스·라운지, 중복 제거)
 *   ·   평점 성장 체감 — 시설·다층 확장 가중치 재조정 (초반 2.9 → 시설 확충 3.8~4.5+)
 *   ·   결론형 UI 공통 CSS · 팝업 조작 차단 해소(모달 뒤로 통과) · 상층 완공 자동 포커스
 *   ·   상층 구경 중 몽실 1/5 카드 숨김 · 오프닝 컷2 초상화 입체감
 *   [동명님 #13993·#14021 · GPT #545 · 뮤즈 #542]
 * ========================================================================= */
(function () {
  'use strict';
  if (typeof window === 'undefined' || typeof document === 'undefined') return;

  var B = 'M6.6.5';
  var M65 = {
    build: B,
    stats: { m51Repaths: 0, m51RepathTries: 0, m51StallCancels: 0, m51MaxStale: 0, guardTicks: 0, ratingBoosts: 0, ratingReviews: 0, focusCount: 0, hudTicks: 0, errors: 0 },
    m51Track: {}, lastM51: null, lastRating: null, lastFocus: null, _facSig: null, _facTickAcc: 0, _lastHud: null, _bootAt: Date.now()
  };

  function G65() { try { return (typeof G !== 'undefined') ? G : null; } catch (e) { return null; } }
  function M61() { try { return window.__HA_M61__ || null; } catch (e) { return null; } }
  function M51() { try { return window.__HA_M51__ || null; } catch (e) { return null; } }
  function round2(v) { return Math.round((Number(v) || 0) * 100) / 100; }
  function clamp65(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function now65() { var g = G65(); return (g && typeof g.gameTime === 'number') ? g.gameTime : 0; }
  function activeFloor65() { try { var m = M61(); if (m && typeof m.active === 'function') return m.active() | 0; } catch (e) {} return 0; }

  /* ======================================================================
   * 0) 공통 CSS — 결론형(<details>) · 모달 뒤로 조작 통과 · 초상화 입체감 · 상층 카드 숨김
   * ====================================================================== */
  function injectStyle65() {
    try {
      if (document.getElementById('m65Style')) return;
      var st = document.createElement('style'); st.id = 'm65Style';
      st.textContent = '' +
        '.m65-concl-main{margin:2px 0 4px !important;font-size:15.5px !important;line-height:1.35}' +
        '.m65-concl-reward{margin:0 0 2px;font-size:13px;font-weight:800;color:#9a5b12}' +
        '.m65-concl-sub{margin:0 0 6px;font-size:10.5px;color:#857257}' +
        '.m65-det{margin:4px 0 8px;font-size:11px;color:#6b5a44}' +
        '.m65-det>summary{cursor:pointer;font-weight:800;color:#8a6a3c;padding:4px 0;list-style:none}' +
        '.m65-det>summary::-webkit-details-marker{display:none}' +
        '.m65-det>summary::before{content:"▸ "}' +
        '.m65-det[open]>summary::before{content:"▾ "}' +
        '.m65-bal{margin:2px 0 6px}' +
        '.m62-pm-det{margin-top:2px;font-size:10.5px;color:#7a6a55}' +
        '.m62-pm-det>summary{cursor:pointer;font-weight:800;color:#a07a44;list-style:none}' +
        '.m62-pm-det>summary::-webkit-details-marker{display:none}' +
        '.m62-pm-det>summary::before{content:"▸ "}' +
        '.m62-pm-det[open]>summary::before{content:"▾ "}' +
        '.m62-pm-det>span{display:block;margin-top:2px}' +
        /* M6.5 [뮤즈 #542] 퀘스트/바 팝업이 떠 있어도 층 버튼·하단 조작은 계속 누를 수 있게:
           모달 배경은 클릭 통과 · 카드는 층 레일(우 46px)·하단 도크(아래 56px)를 비켜 배치해 가리지 않는다 */
        '#modalBg{pointer-events:none !important;padding-right:56px !important;padding-bottom:60px !important}' +
        '#modalBg .modal{pointer-events:auto !important}' +
        /* 상층 구경 중에는 1F 전용 몽실 1/5 안내 카드 숨김 */
        'body.m65-upfloor #m46Bubble,body.m65-upfloor #m46Guide,body.m65-upfloor #m49Tip,body.m65-upfloor #m46Ring,body.m65-upfloor #m46Here,body.m65-upfloor #m46FoldChip{display:none !important;visibility:hidden !important}' +
        /* M6.5 오프닝 컷2 첫 손님 「하늘」 초상화 입체감·음영 보강 */
        '.m601-cut-guest{position:relative;overflow:hidden;box-shadow:inset 0 -12px 20px rgba(120,80,40,.20),inset 0 8px 14px rgba(255,255,255,.55),0 4px 10px rgba(120,80,40,.18)}' +
        '.m601-cut-guest::after{content:"";position:absolute;inset:0;border-radius:50%;pointer-events:none;background:radial-gradient(circle at 30% 24%,rgba(255,255,255,.40),rgba(255,255,255,0) 46%),radial-gradient(circle at 72% 84%,rgba(110,70,40,.26),rgba(110,70,40,0) 58%)}' +
        '.m601-cut-guest-img{filter:drop-shadow(0 2px 2px rgba(90,60,30,.22)) saturate(1.04)}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { M65.stats.errors++; }
  }

  /* ======================================================================
   * 1) [동명님 #14021] 상단 👥 N명 = 호텔 안 전체 손님 실시간 집계
   * ====================================================================== */
  var __m65PrevHudInfo = (typeof m60HudInfo === 'function') ? m60HudInfo : null;
  if (__m65PrevHudInfo) {
    m60HudInfo = function () {
      var h = __m65PrevHudInfo.apply(this, arguments);
      try {
        var g = G65();
        if (h && g && g.guests) {
          var total = 0, seen = {};
          for (var i = 0; i < g.guests.length; i++) {
            var ge = g.guests[i]; if (!ge) continue;
            if (ge.m53cut || String(ge.id).indexOf('c53_') === 0) continue;
            var st = ge.state;
            if (st === 'toExit' || st === 'resume') continue;   /* 퇴장·재개 전환은 제외 */
            if (seen[ge.id]) continue;
            seen[ge.id] = 1; total++;
          }
          h.totalGuests = total;
          h.roomPax = h.pax || 0;
          var chk = Math.max(0, Math.round(Number((G.stats && G.stats.checkins) || 0)));
          h.checkins = chk;
          h.text = '🏨' + h.rooms + '/' + h.op + ((total > 0 || chk > 0) ? ('·👥' + total + '/' + chk + '명') : '') + (h.teams > 0 ? ('·⏳' + h.teams + '팀') : '');
          h.title = '객실 ' + h.rooms + '/' + h.op + ' · 현재 투숙 ' + total + '명 / 누적 ' + chk + '명 · 대기 ' + (h.waitGuests || 0) + '명';
          M65._lastHud = { total: total, rooms: h.rooms, op: h.op, inRoom: h.roomPax, teams: h.teams, text: h.text };
          M65.stats.hudTicks++;
        }
      } catch (e) { M65.stats.errors++; }
      return h;
    };
  }

  /* ======================================================================
   * 2) 평점 성장 체감 [동명님 #542 · GPT #545] — 시설·다층 확장 가중치
   *    초반: 1★ 객실만 → 시설등급 낮음(2.9★) / 식당·바·헬스·댄스·라운지 완공 + 다층 개방 → 3.8~4.5★+
   * ====================================================================== */
  var FAC_BONUS65 = { restaurant: 12, bar: 10, gym: 8, dancehall: 10, skylounge: 12, spa: 8 };
  function facState65() {
    var out = { open: [], unlocked: 0, facCount: 0, types: {}, roomTiers: [], avgTier: 1, rooms: 0, sig: '' };
    try {
      var g = G65(); var m = M61();
      var floors = (m && m.__M && m.__M.floors) || null;
      var zonesAll = [];
      if (floors && floors.length) {
        for (var f = 0; f < floors.length; f++) {
          var fl = floors[f]; if (!fl) continue;
          if (fl.unlocked) out.unlocked++;
          for (var zi = 0; zi < fl.zones.length; zi++) if (fl.zones[zi]) zonesAll.push(fl.zones[zi]);
        }
      } else if (g && g.zones) zonesAll = g.zones;
      for (var i = 0; i < zonesAll.length; i++) {
        var z = zonesAll[i]; if (!z || z.status !== 'valid') continue;
        if (z.type === 'room') out.rooms++;
        if (FAC_BONUS65[z.type] !== undefined && !out.types[z.type]) { out.types[z.type] = 1; out.facCount++; out.open.push(z.type); }
        if (z.type === 'room') {
          /* 객실 침대 최고 등급 */
          var best = 0, flz = floors ? floors[z.floorId | 0] : null;
          var insts = flz ? flz.instances : (g ? g.instances : []);
          for (var k = 0; k < insts.length; k++) {
            var it = insts[k]; if (!it) continue;
            if (it.x < z.x1 || it.x > z.x2 || it.y < z.y1 || it.y > z.y2) continue;
            var def = ITEM_BY_ID[it.itemId]; if (!def || (def.zoneTags || []).indexOf('bed') === -1) continue;
            var t = def.tier || 1; if (t > best) best = t;
          }
          out.roomTiers.push(best || 1);
        }
      }
      if (out.roomTiers.length) { var sm = 0; for (var r = 0; r < out.roomTiers.length; r++) sm += out.roomTiers[r]; out.avgTier = sm / out.roomTiers.length; }
      if (out.unlocked < 1) out.unlocked = 1;
      out.open.sort();
      out.sig = out.open.join(',') + '|' + out.unlocked + '|' + out.rooms + '|' + out.avgTier.toFixed(2);
    } catch (e) { M65.stats.errors++; }
    return out;
  }
  function gradeTarget65(roomTier, comfort, fs) {
    try {
      fs = fs || facState65();
      var tier = Math.max(1, Math.min(5, Number(roomTier) || 1));
      var base = tier * 18;
      var bonus = 0;
      for (var t in fs.types) if (Object.prototype.hasOwnProperty.call(fs.types, t)) bonus += (FAC_BONUS65[t] || 0);
      var floorBonus = Math.max(0, (fs.unlocked || 1) - 1) * 5;
      var roomBonus = Math.min(8, fs.rooms || 0);
      var comf = Math.min(30, Math.max(0, Number(comfort) || 0)) * 0.15;
      return clamp65(Math.round(base + bonus + floorBonus + roomBonus + comf), 0, 100);
    } catch (e) { return 50; }
  }
  /* 결제 리뷰(f.factors)에 시설·다층 가중치 반영 — rep EMA 도 같은 델타만큼 보정 */
  var __m65PrevFinalizeGuest = (typeof finalizeGuest === 'function') ? finalizeGuest : null;
  if (__m65PrevFinalizeGuest) {
    finalizeGuest = function (g) {
      var g0 = G65();
      var prevLast = (g0 && g0.reviews && g0.reviews.length) ? g0.reviews[g0.reviews.length - 1] : null;
      var r = __m65PrevFinalizeGuest.apply(this, arguments);
      try {
        var g1 = G65();
        if (g1 && g1.reviews && g1.reviews.length && g1.reviews[g1.reviews.length - 1] !== prevLast && g && g.hadRoom) {
          var rev = g1.reviews[g1.reviews.length - 1];
          if (rev && rev.factors) {
            var fs = facState65();
            var oldGrade = rev.factors.grade || 0;
            var tier = g.roomTier || Math.max(1, Math.round(oldGrade / 20));
            var newGrade = gradeTarget65(tier, g.comfort, fs);
            var dG = newGrade - oldGrade;
            rev.factors.grade = newGrade;
            var oldKind = rev.factors.kind || 0;
            var newKind = Math.min(100, oldKind + (fs.facCount * 6));
            var dK = newKind - oldKind;
            rev.factors.kind = newKind;
            var a = 0.15;
            if (g1.rep) {
              if (g1.rep.grade !== undefined) g1.rep.grade = clamp65(g1.rep.grade + dG * a, 0, 100);
              if (g1.rep.kind !== undefined) g1.rep.kind = clamp65(g1.rep.kind + dK * a, 0, 100);
            }
            M65.stats.ratingReviews++;
            M65.lastRating = { at: round2(now65()), day: g1.day || 1, stars: round2(repStars()), grade: newGrade, tier: tier, facCount: fs.facCount, unlocked: fs.unlocked, revId: rev.id };
          }
        }
      } catch (e) { M65.stats.errors++; }
      return r;
    };
  }
  /* 시설 완공·층 해금 순간 평점 즉시 상승 (체감) + 상층 완공 자동 줌/센터 */
  function facilityTick65(force) {
    try {
      var g = G65(); if (!g) return;
      var fs = facState65();
      var sig = fs.sig;
      if (M65._facSig === null) { M65._facSig = sig; M65._facN = fs.facCount; M65._facU = fs.unlocked; return; }
      if (sig === M65._facSig) return;
      var added = (fs.facCount > (M65._facN || 0)) || (fs.unlocked > (M65._facU || 0));
      M65._facSig = sig;
      if (added && g.rep) {
        var target = gradeTarget65(fs.avgTier, 0, fs);
        var before = repStars();
        if (g.rep.grade !== undefined) g.rep.grade = clamp65(g.rep.grade * 0.72 + target * 0.28, 0, 100);
        if (g.rep.kind !== undefined) g.rep.kind = clamp65((g.rep.kind || 50) + 3, 0, 100);
        M65.stats.ratingBoosts++;
        M65.lastRating = { at: round2(now65()), day: g.day || 1, stars: round2(repStars()), starsBefore: round2(before), gradeTarget: target, facCount: fs.facCount, unlocked: fs.unlocked, open: fs.open.slice(), boost: true };
      }
      M65._facN = fs.facCount; M65._facU = fs.unlocked;
    } catch (e) { M65.stats.errors++; }
  }
  /* 상층(2F+) 완공 직후 부드러운 자동 줌/센터 */
  var m65SeenValid = {};
  function focusUpperTick65() {
    try {
      var m = M61(); var g = G65();
      if (!m || !g || !m.ready || !m.ready() || !m.__M) return;
      var floors = m.__M.floors; if (!floors) return;
      var act = activeFloor65();
      for (var f = 1; f < floors.length; f++) {
        var fl = floors[f]; if (!fl || !fl.unlocked) continue;
        for (var zi = 0; zi < fl.zones.length; zi++) {
          var z = fl.zones[zi]; if (!z || z.status !== 'valid') continue;
          var key = f + ':' + z.id;
          if (m65SeenValid[key]) continue;
          m65SeenValid[key] = 1;
          if (f !== act) continue;
          /* 막 완공된 시설 — 카메라가 아직 그 시설을 비추지 않으면 부드럽게 중심으로 */
          var v = window.__HA_VIEW3D__ || (typeof view3d !== 'undefined' ? view3d : null);
          if (!v || !v.focusTile) continue;
          var cx = (z.x1 + z.x2 + 1) / 2, cz = (z.y1 + z.y2 + 1) / 2;
          var cs = null; try { cs = v.camState ? v.camState() : null; } catch (eC) {}
          var far = !cs || Math.abs(cs.gx - cx) > 3.5 || Math.abs(cs.gz - cz) > 3.5;
          if (far) {
            v.focusTile(cx, cz, Math.max(z.x2 - z.x1 + 1, z.y2 - z.y1 + 1) / 2);
            M65.stats.focusCount++;
            M65.lastFocus = { at: round2(now65()), floor: f, zoneId: z.id, type: z.type, cx: cx, cz: cz };
          }
        }
      }
    } catch (e) { M65.stats.errors++; }
  }

  /* ======================================================================
   * 3) [P1 · GPT #545] m51 식당 이동(walk) reload 영구 정지 차단
   *    · 이동 감시(stall guard)를 m51 walk 에도 연결
   *    · 2.5게임초 정지 → 경로 재탐색(최대 3회) → 실패/상한 초과 시 주문·좌석예약·job·reserved 안전 정리 후 정상 퇴장(결제 중복 0)
   * ====================================================================== */
  function m65M51Sig(g, o) {
    return [o.phase || '?', g.floor | 0, Math.round((g.x || 0) * 10), Math.round((g.y || 0) * 10), g.path ? g.path.length : 0,
      isFinite(g.timer) ? Math.round((g.timer || 0) * 10) : 'x', Math.round((o.waitT || 0) * 10),
      g.m61Elev ? ('el:' + (g.m61Elev.state || '') + ':' + (g.m61Elev.target | 0)) : '', o.hold ? 1 : 0].join('|');
  }
  function m65M51Vertical(g) {
    try {
      if (g.m61Elev) return true;
      var p = g.path && g.path[0];
      if (p && typeof p.f === 'number' && p.f !== (g.floor | 0)) return true;
    } catch (e) {}
    return false;
  }
  function m65M51Repath(g, o) {
    try {
      var M = M51(); if (!M || typeof M.seatPath !== 'function') return false;
      var tbl = o && o.tableUid ? instByUid(o.tableUid) : null;
      if (!tbl || !M.tableAt || !M.tableAt(tbl)) return false;
      var p = M.seatPath(g, tbl, o.seat | 0);
      if (p) { g.path = p; g.state = 'm51'; g.timer = 0; return true; }
    } catch (e) { M65.stats.errors++; }
    return false;
  }
  function m65M51Cleanup(g, why) {
    var o = g ? g.m51 : null;
    try {
      var M = M51();
      if (M && typeof M.cancelOrder === 'function' && o) {
        M.cancelOrder(g, o);   /* claim 해제 · 관련 job 취소 · reserved/좌석 반납(finishServiceUse) · startExit — 결제 0 */
      } else {
        try { if (typeof M.dropGuestJobs === 'function') M.dropGuestJobs(g); } catch (e0) {}
        g.m51 = null; g.timer = 0;
        try { finishServiceUse(g); } catch (e1) {}
        try { startExit(g); } catch (e2) {}
      }
      M65.stats.m51StallCancels++;
      M65.lastM51 = { at: round2(now65()), gid: g.id, why: why || 'm51-stall', phase: o ? o.phase : null, floor: g.floor | 0 };
      try { if (typeof saveState === 'function') saveState(true); } catch (eS) {}
    } catch (e) { M65.stats.errors++; }
  }
  function m65M51GuardTick() {
    var g = G65(); if (!g || !g.guests) return;
    var now = now65();
    var seen = {};
    for (var i = 0; i < g.guests.length; i++) {
      var ge = g.guests[i]; if (!ge) continue;
      var key = String(ge.id); seen[key] = 1;
      if (ge.m53cut) { delete M65.m51Track[key]; continue; }
      if (ge.state !== 'm51' || !ge.m51) { delete M65.m51Track[key]; continue; }
      var o = ge.m51;
      var sig = m65M51Sig(ge, o);
      var tr = M65.m51Track[key];
      if (!tr || tr.sig !== sig) { M65.m51Track[key] = { sig: sig, since: now, retries: 0, phase: o.phase || '?' }; continue; }
      var stale = now - tr.since;
      if (stale > M65.stats.m51MaxStale) M65.stats.m51MaxStale = round2(stale);
      var vertical = m65M51Vertical(ge);
      if (o.phase === 'walk') {
        if (stale < (vertical ? 25 : 2.5)) continue;
        if (tr.retries < 3) {
          tr.retries++;
          M65.stats.m51RepathTries++;
          if (m65M51Repath(ge, o)) { M65.stats.m51Repaths++; tr.sig = m65M51Sig(ge, o); tr.since = now; continue; }
          tr.since = now;   /* 재탐색 실패 → 다음 주기(2.5게임초)에 재시도, 3회 초과 시 안전 정리 */
          continue;
        }
        m65M51Cleanup(ge, 'm51-walk-stall');
        delete M65.m51Track[key];
        continue;
      }
      if (o.phase === 'eat') continue;   /* eat 은 base using 타이머로 진행 */
      if (o.hold) continue;              /* 직원 없음 등 의도된 대기([콩이 부르기]) */
      if (stale >= 40 && !vertical) {
        m65M51Cleanup(ge, 'm51-' + (o.phase || '?') + '-stall');
        delete M65.m51Track[key];
      }
    }
    for (var k in M65.m51Track) if (Object.prototype.hasOwnProperty.call(M65.m51Track, k) && !seen[k]) delete M65.m51Track[k];
  }

  /* 0.5게임초 주기 감시 + 시설/평점 틱 + HUD 상층 카드 숨김 클래스 */
  var __m65PrevSimulate = simulate;
  simulate = function (dt) {
    var r = __m65PrevSimulate.apply(this, arguments);
    try {
      M65._facTickAcc += (typeof dt === 'number' && dt > 0) ? dt : 0;
      if (M65._facTickAcc >= 0.5) {
        M65._facTickAcc = 0;
        M65.stats.guardTicks++;
        m65M51GuardTick();
        facilityTick65();
        focusUpperTick65();
      }
    } catch (e) { M65.stats.errors++; }
    return r;
  };
  try { setInterval(function () { try { if (typeof document !== 'undefined' && document.hidden) return; facilityTick65(); focusUpperTick65(); } catch (e) {} }, 320); } catch (eIV) {}

  /* 상층 구경 중 몽실 1/5 카드 숨김 클래스 */
  function upFloorClassTick() {
    try {
      var f = activeFloor65();
      var on = f > 0;
      if (document.body) {
        if (on && !document.body.classList.contains('m65-upfloor')) document.body.classList.add('m65-upfloor');
        else if (!on && document.body.classList.contains('m65-upfloor')) document.body.classList.remove('m65-upfloor');
      }
    } catch (e) {}
  }
  try { setInterval(upFloorClassTick, 250); } catch (e0) {}

  /* 팝업(모달)이 떠 있을 때 층 버튼·하단 버튼을 누르면 모달을 정리하고 조작이 이어지게 */
  document.addEventListener('click', function (ev) {
    try {
      var t = ev && ev.target; if (!t || !t.closest) return;
      if (t.closest('#modalBg')) return;
      if (t.closest('.m61-rail-btn') || t.closest('#m40Easy button') || t.closest('.dock button')) {
        var mb = document.getElementById('modalBg');
        if (mb && mb.classList.contains('show')) { try { closeModal(); } catch (e1) {} }
      }
    } catch (e) {}
  }, true);

  /* 저장된 세이브 로드 후 감시 시드 초기화 */
  try {
    var __m65PrevRestore = restoreSnap;
    restoreSnap = function () {
      var ok = __m65PrevRestore.apply(this, arguments);
      try { M65.m51Track = {}; M65._facSig = null; m65SeenValid = {}; } catch (e0) {}
      return ok;
    };
  } catch (eRS65) {}

  /* 부트 */
  function boot65() {
    try { injectStyle65(); } catch (e0) {}
    try {
      var fs = facState65(); M65._facSig = fs.sig; M65._facN = fs.facCount; M65._facU = fs.unlocked;
      var m = M61();
      if (m && m.__M && m.__M.floors) {
        for (var f = 1; f < m.__M.floors.length; f++) {
          var fl = m.__M.floors[f]; if (!fl) continue;
          for (var zi = 0; zi < fl.zones.length; zi++) if (fl.zones[zi] && fl.zones[zi].status === 'valid') m65SeenValid[f + ':' + fl.zones[zi].id] = 1;
        }
      }
    } catch (e1) {}
    try { upFloorClassTick(); } catch (e2) {}
  }
  try { setTimeout(boot65, 200); } catch (eB) {}

  window.__HA_M65__ = {
    build: B,
    stats: function () { return JSON.parse(JSON.stringify(M65.stats)); },
    resetStats: function () { M65.stats = { m51Repaths: 0, m51RepathTries: 0, m51StallCancels: 0, m51MaxStale: 0, guardTicks: 0, ratingBoosts: 0, ratingReviews: 0, focusCount: 0, hudTicks: 0, errors: 0 }; M65.lastM51 = null; M65.lastRating = null; M65.lastFocus = null; return true; },
    facilityState: function () { return facState65(); },
    facilityTick: function () { facilityTick65(true); return true; },
    ratingInfo: function () {
      var g = G65(); var fs = facState65();
      return { stars: g && typeof repStars === 'function' ? round2(repStars()) : 0, rep: g ? JSON.parse(JSON.stringify(g.rep || {})) : null,
        gradeTargetAvg: gradeTarget65(fs.avgTier, 20, fs), gradeTargetMax: gradeTarget65(5, 30, fs), facilities: fs.open, unlocked: fs.unlocked, rooms: fs.rooms, avgTier: round2(fs.avgTier), lastRating: M65.lastRating };
    },
    m51GuardTick: function () { m65M51GuardTick(); return true; },
    m51Track: function () { return JSON.parse(JSON.stringify(M65.m51Track)); },
    lastM51: function () { return M65.lastM51 ? JSON.parse(JSON.stringify(M65.lastM51)) : null; },
    lastFocus: function () { return M65.lastFocus ? JSON.parse(JSON.stringify(M65.lastFocus)) : null; },
    lastRating: function () { return M65.lastRating ? JSON.parse(JSON.stringify(M65.lastRating)) : null; },
    hud: function () { try { return m60HudInfo(); } catch (e) { return null; } },
    hudLast: function () { return M65._lastHud ? JSON.parse(JSON.stringify(M65._lastHud)) : null; },
    activeFloor: activeFloor65,
    forceFocusTick: function () { focusUpperTick65(); return true; },
    injectStyle: injectStyle65,
    /* QA 보조 — SFX 상태/볼륨/동시재생 상한 */
    sfxState: function () { try { return (typeof AudioFX !== 'undefined' && AudioFX.state) ? AudioFX.state() : null; } catch (e) { return null; } },
    setSfxVolume: function (v) { try { return (typeof AudioFX !== 'undefined' && AudioFX.setVolume) ? AudioFX.setVolume(v) : null; } catch (e) { return null; } },
    sfxBurst: function () {
      try {
        var names = ['tap', 'place', 'coin', 'ding', 'buildDone', 'fanfare', 'questDone', 'fever', 'emoteHeart', 'err'];
        for (var i = 0; i < names.length; i++) { try { AudioFX.play(names[i]); } catch (e) {} }
        return AudioFX.state ? AudioFX.state() : null;
      } catch (e) { return null; }
    },
    /* QA 보조 — 내부 함수 검증용 */
    _addRevenue: function (src, amt) { try { return addRevenue(src, amt); } catch (e) { return null; } },
    _finalizeGuest: function (g) { try { return finalizeGuest(g); } catch (e) { return null; } },
    __M: M65
  };
})();
