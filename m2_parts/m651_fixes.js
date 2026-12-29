/* =========================================================================
 * M6.5.1 — 「나홀로 호텔 키우기」 P0 소속 보존 마이그레이션 안내 · P2 마감
 *   · [P0 · GPT #548] 오염 저장 층별 소속 보존 마이그레이션 — 원본 백업 안내/진단 노출
 *   · [뮤즈 #547 P2] 평점 완만한 우상향 — 시설 보너스 리뷰 지속 반영 + 상향 드리프트
 *   · [뮤즈 #547 P2] 미세 팁(+1원) 최소 표기 5원 단위 합산 · HUD ✨/📸/👑 라벨/단위 보완
 *   · [GPT #548 추가] 헬스·DJ·라운지·바텐더 직원 idle 시설 내 순찰/작업 모션
 * ========================================================================= */
(function () {
  'use strict';
  if (typeof window === 'undefined' || typeof document === 'undefined') return;

  var B = 'M6.5.1';
  var M651 = {
    build: B,
    stats: { ratingLift: 0, ratingDrift: 0, patrolMoves: 0, patrolStops: 0, tipMerged: 0, hudLabels: 0, migrationNotices: 0, errors: 0 },
    lastDrift: null, lastMigrationNotice: null,
    _tipJar: {}, _patrol: {}, _hudLabeled: false, _diagPatched: false, _noticeShown: false
  };

  function G651() { try { return (typeof G !== 'undefined') ? G : null; } catch (e) { return null; } }
  function M61() { try { return window.__HA_M61__ || null; } catch (e) { return null; } }
  function M65() { try { return window.__HA_M65__ || null; } catch (e) { return null; } }
  function r2(v) { return Math.round((Number(v) || 0) * 100) / 100; }
  function clamp651(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function now651() { var g = G651(); return (g && typeof g.gameTime === 'number') ? g.gameTime : 0; }

  /* ======================================================================
   * 0) 공통 CSS — HUD 라벨/단위 · (진단 패널은 기존 스타일 사용)
   * ====================================================================== */
  function injectStyle651() {
    try {
      if (document.getElementById('m651Style')) return;
      var st = document.createElement('style'); st.id = 'm651Style';
      st.textContent = '' +
        '#m62Hud .m62-chip{gap:2px !important;padding:2px 6px !important}' +
        '#m62Hud .m651-hud-lbl{font-size:9px;font-weight:900;color:#8a5a20;letter-spacing:-0.2px}' +
        '#m62Hud .m651-hud-unit{font-size:9px;font-weight:800;color:#8a5a20;margin-left:-1px}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { M651.stats.errors++; }
  }

  /* ======================================================================
   * 1) [P0 · GPT #548] 오염 저장 마이그레이션 백업/안내 (진단 패널 + 토스트)
   * ====================================================================== */
  function m651PatchDiag() {
    try {
      if (M651._diagPatched || typeof window.__HA_DIAG_TEXT__ !== 'function') return;
      var prev = window.__HA_DIAG_TEXT__;
      var wrapped = function () {
        var t = '';
        try { t = prev.apply(this, arguments) || ''; } catch (e0) {}
        try {
          var mi = (M61() && M61().migrationInfo) ? M61().migrationInfo() : null;
          var mig = mi && mi.lastMigration;
          if (mig) {
            t += '\n--- M6.5.1 가구 소속 마이그레이션 ---\n' + JSON.stringify({ from: mig.from, removed: mig.removed, crossRemoved: mig.crossRemoved, ambiguous: mig.ambiguousCount, backupKey: mig.backupKey, counts: mig.counts, resolved: (mig.resolved || []).slice(0, 12) });
          }
        } catch (e1) {}
        return t;
      };
      wrapped.__m651 = true;
      window.__HA_DIAG_TEXT__ = wrapped;
      M651._diagPatched = true;
    } catch (e) { M651.stats.errors++; }
  }
  function m651MigrationNotice(force) {
    try {
      var m = M61(); if (!m || !m.integrity) return null;
      var inf = m.integrity();
      var mig = inf.lastMigration;
      if (!mig) return null;
      if (M651._noticeShown && !force) return M651.lastMigrationNotice;
      var amb = mig.ambiguousCount || 0, rm = mig.removed || 0, cr = mig.crossRemoved || 0;
      if (!(rm || cr || amb || mig.dedupedSame || mig.floorFix)) return null;
      var msg = amb > 0
        ? ('🛠️ 저장된 가구를 정리했어요 — 애매한 ' + amb + '개는 원본을 백업해 두었어요')
        : ('🛠️ 저장된 가구를 정리했어요 — 원본은 자동 백업했어요');
      M651.lastMigrationNotice = { at: Date.now(), msg: msg, from: mig.from, removed: rm, crossRemoved: cr, dedupedSame: mig.dedupedSame || 0, ambiguous: amb, backupKey: mig.backupKey || inf.backupKey || 'ha_m651_corrupt_backup' };
      M651._noticeShown = true;
      M651.stats.migrationNotices++;
      try { if (typeof showToast === 'function') showToast(msg); } catch (eT) {}
      try { m651PatchDiag(); } catch (eD) {}
      return M651.lastMigrationNotice;
    } catch (e) { M651.stats.errors++; return null; }
  }

  /* ======================================================================
   * 2) [뮤즈 #547 P2 · GPT #548] 평점 완만한 우상향
   *    - 시설 보너스가 체크아웃 리뷰의 청결·친절·대기 점수에 지속 반영
   *    - 시설이 있는 동안 평판 하한(quality floor)으로 아주 천천히 상향 드리프트(자연 변동은 유지)
   * ====================================================================== */
  var __m651PrevFinalize = (typeof finalizeGuest === 'function') ? finalizeGuest : null;
  if (__m651PrevFinalize) {
    finalizeGuest = function (g) {
      var g0 = G651();
      var prevLast = (g0 && g0.reviews && g0.reviews.length) ? g0.reviews[g0.reviews.length - 1] : null;
      var r = __m651PrevFinalize.apply(this, arguments);
      try {
        var g1 = G651();
        if (g1 && g1.reviews && g1.reviews.length && g1.reviews[g1.reviews.length - 1] !== prevLast && g && g.hadRoom) {
          var rev = g1.reviews[g1.reviews.length - 1];
          if (rev && rev.factors) {
            var fs = (M65() && M65().facilityState) ? M65().facilityState() : null;
            if (fs && fs.facCount > 0) {
              var lift = Math.min(14, fs.facCount * 2.5 + Math.max(0, (fs.unlocked || 1) - 1) * 0.8);
              var dClean = 0, dKind = 0, dWait = 0;
              var addLift = function (k, amt) {
                if (typeof rev.factors[k] !== 'number') return 0;
                var before = rev.factors[k];
                rev.factors[k] = clamp651(Math.round((before + amt) * 10) / 10, 0, 100);
                return rev.factors[k] - before;
              };
              dClean = addLift('clean', lift);
              dKind = addLift('kind', lift);
              dWait = addLift('wait', lift * 0.6);
              var a = 0.15;
              if (g1.rep) {
                if (g1.rep.clean !== undefined) g1.rep.clean = clamp651(g1.rep.clean + dClean * a, 0, 100);
                if (g1.rep.kind !== undefined) g1.rep.kind = clamp651(g1.rep.kind + dKind * a, 0, 100);
                if (g1.rep.wait !== undefined) g1.rep.wait = clamp651(g1.rep.wait + dWait * a, 0, 100);
                /* 시설등급 목표로 수렴 가속 — 기존 m65 0.15 위에 추가 0.15 */
                var tg = clamp651(rev.factors.grade || 0, 0, 100);
                if (g1.rep.grade !== undefined && tg > g1.rep.grade) g1.rep.grade = clamp651(g1.rep.grade + (tg - g1.rep.grade) * 0.15, 0, 100);
              }
              M651.stats.ratingLift++;
            }
          }
        }
      } catch (e) { M651.stats.errors++; }
      return r;
    };
  }
  function m651RatingDriftTick() {
    try {
      var g = G651(); if (!g || !g.rep) return;
      var m65 = M65(); if (!m65 || !m65.facilityState) return;
      var fs = m65.facilityState();
      if (!fs || !fs.facCount) return;
      var floorV = Math.min(86, 55 + fs.facCount * 5 + Math.max(0, (fs.unlocked || 1) - 1) * 2);
      var waitFloor = Math.max(50, floorV - 8);
      var up = 0.02;
      var dAny = 0;
      var bump = function (k, fl2) {
        if (typeof g.rep[k] !== 'number') return;
        if (g.rep[k] < fl2) { var b = g.rep[k]; g.rep[k] = Math.min(fl2, g.rep[k] + up); dAny += (g.rep[k] - b); }
      };
      bump('clean', floorV); bump('kind', floorV); bump('wait', waitFloor);
      if (dAny > 0) {
        M651.stats.ratingDrift++;
        M651.lastDrift = { at: r2(now651()), floorV: floorV,
          rep: { clean: r2(g.rep.clean), wait: r2(g.rep.wait), grade: r2(g.rep.grade), kind: r2(g.rep.kind), price: r2(g.rep.price) } };
      }
    } catch (e) { M651.stats.errors++; }
  }

  /* ======================================================================
   * 3) [뮤즈 #547 P2] 미세 팁(+1원) 최소 표기 — 5원 단위로 모아서 표기
   *    (실제 지급 금액은 그대로 · 표시만 최소 5원 단위로 합산)
   * ====================================================================== */
  var __m651PrevAddFloat = (typeof addFloat === 'function') ? addFloat : null;
  if (__m651PrevAddFloat) {
    addFloat = function (x, y, text, color) {
      try {
        if (text && typeof text === 'string') {
          var mt = /^(?:.*·\s*)?팁 \+(\d+(?:\.\d+)?)원$/.exec(text);
          if (mt) {
            var amt = Number(mt[1]);
            if (isFinite(amt) && amt > 0 && amt < 5) {
              var key = Math.round(x / 24) + ',' + Math.round(y / 24) + '|' + (color || '');
              var jar = M651._tipJar[key] || (M651._tipJar[key] = { sum: 0, x: x, y: y, color: color, count: 0 });
              jar.sum = Math.round((jar.sum + amt) * 100) / 100; jar.count++;
              jar.x = x; jar.y = y;
              M651.stats.tipMerged++;
              if (jar.sum >= 5) {
                var txt = '팁 +' + Math.round(jar.sum) + '원';
                var col = jar.color; delete M651._tipJar[key];
                return __m651PrevAddFloat.call(this, x, y, txt, col);
              }
              return;   /* 5원 미만은 모아 두고 바로 띄우지 않음 */
            }
          }
        }
      } catch (e) { M651.stats.errors++; }
      return __m651PrevAddFloat.apply(this, arguments);
    };
  }

  /* ======================================================================
   * 4) [뮤즈 #547 P2] HUD ✨/📸/👑 무설명 숫자에 짧은 라벨/단위
   * ====================================================================== */
  function m651EnsureHudLabels() {
    try {
      if (M651._hudLabeled) return true;
      var fc = document.getElementById('m62FeverChip'), ab = document.getElementById('m62AlbumBtn'), rc = document.getElementById('m62RegChip');
      if (!fc || !ab || !rc) return false;
      var addLbl = function (el, lbl, afterEl, unit) {
        if (!el || el.getAttribute('data-m651-lbl') === '1') return;
        var span = document.createElement('span'); span.className = 'm651-hud-lbl'; span.textContent = lbl;
        var first = el.querySelector('span');
        if (first && first.nextSibling) el.insertBefore(span, first.nextSibling); else el.appendChild(span);
        if (unit && afterEl && afterEl.parentNode) {
          var us = document.createElement('span'); us.className = 'm651-hud-unit'; us.textContent = unit;
          afterEl.parentNode.insertBefore(us, afterEl.nextSibling);
        }
        el.setAttribute('data-m651-lbl', '1');
        M651.stats.hudLabels++;
      };
      addLbl(fc, '몽글', document.getElementById('m62FeverTxt'), '');
      addLbl(ab, '앨범', document.getElementById('m62AlbumN'), '');
      addLbl(rc, '단골', document.getElementById('m62RegN'), '명');
      if (fc.getAttribute('data-m651-lbl') === '1' && ab.getAttribute('data-m651-lbl') === '1' && rc.getAttribute('data-m651-lbl') === '1') M651._hudLabeled = true;
      return M651._hudLabeled;
    } catch (e) { M651.stats.errors++; return false; }
  }

  /* ======================================================================
   * 5) [GPT #548 추가] 직원 실제 행동 모션 — 시설 전담 직원(헬스·DJ·라운지·바텐더)이
   *    idle 일 때 제자리에 멈춰 있지 않고 시설 안을 주기적으로 순찰/작업 이동한다.
   * ====================================================================== */
  var M651_PATROL_ROLES = { gymkeeper: 'gym', dj: 'dancehall', loungemgr: 'skylounge', bartender: 'bar' };
  function m651ZoneForRole(staff) {
    try {
      var m = M61(); if (!m || !m.__M || !m.__M.floors) return null;
      var fl = m.__M.floors[staff.floor | 0]; if (!fl) return null;
      var needType = M651_PATROL_ROLES[staff.role];
      for (var i = 0; i < fl.zones.length; i++) {
        var z = fl.zones[i]; if (z && z.type === needType && z.status === 'valid') return z;
      }
    } catch (e) {}
    return null;
  }
  function m651PatrolTick(dt) {
    try {
      var g = G651(); if (!g || !g.staff) return;
      var d = (typeof dt === 'number' && dt > 0) ? dt : 0.25;
      for (var i = 0; i < g.staff.length; i++) {
        var s = g.staff[i]; if (!s) continue;
        if (!M651_PATROL_ROLES[s.role]) continue;
        var st = M651._patrol[s.id] || (M651._patrol[s.id] = { tx: null, ty: null, waitUntil: 0, moves: 0, stops: 0, startX: s.x, startY: s.y });
        if (s.jobId || s.state !== 'idle' || s.m58Chef || s.m45Desk) { st.tx = null; st.ty = null; continue; }
        var z = m651ZoneForRole(s); if (!z) continue;
        if (st.tx === null || st.ty === null) {
          if (now651() < st.waitUntil) continue;
          var cells = [];
          for (var y = z.y1; y <= z.y2; y++) for (var x = z.x1; x <= z.x2; x++) {
            if (Math.abs((x + 0.5) - s.x) + Math.abs((y + 0.5) - s.y) < 0.6) continue;
            cells.push([x, y]);
          }
          if (!cells.length) continue;
          var c = cells[Math.floor(Math.random() * cells.length)];
          st.tx = c[0] + 0.5; st.ty = c[1] + 0.5;
          st.moves++;
        }
        var dx = st.tx - s.x, dy = st.ty - s.y;
        var dist = Math.sqrt(dx * dx + dy * dy);
        var speed = 0.9;
        if (dist <= speed * d + 0.01) {
          s.x = st.tx; s.y = st.ty; st.tx = null; st.ty = null;
          st.waitUntil = now651() + 1.6 + Math.random() * 1.4;
          st.stops++;
          M651.stats.patrolStops++;
        } else {
          s.x += dx / dist * speed * d; s.y += dy / dist * speed * d;
          M651.stats.patrolMoves++;
        }
        s.path = [];
      }
    } catch (e) { M651.stats.errors++; }
  }

  /* 0.5게임초 주기 — 평점 드리프트 · HUD 라벨 확인 / 0.25초 주기 — 직원 순찰 */
  var __m651PrevSimulate = simulate;
  var _m651Acc = 0, _m651PatrolAcc = 0;
  simulate = function (dt) {
    var r = __m651PrevSimulate.apply(this, arguments);
    try {
      var d = (typeof dt === 'number' && isFinite(dt)) ? dt : 0;
      _m651Acc += d;
      if (_m651Acc >= 0.5) {
        _m651Acc = 0;
        m651RatingDriftTick();
        m651EnsureHudLabels();
      }
      _m651PatrolAcc += d;
      if (_m651PatrolAcc >= 0.25) {
        var pd = _m651PatrolAcc; _m651PatrolAcc = 0;
        m651PatrolTick(pd);
      }
    } catch (e) { M651.stats.errors++; }
    return r;
  };
  try { setInterval(function () { try { if (document.hidden) return; m651EnsureHudLabels(); } catch (e) {} }, 400); } catch (eIV) {}

  /* 복원 직후 감시 시드 초기화 + 마이그레이션 안내 예약 */
  try {
    var __m651PrevRestore = restoreSnap;
    restoreSnap = function () {
      var ok = __m651PrevRestore.apply(this, arguments);
      try {
        M651._tipJar = {}; M651._patrol = {}; M651._noticeShown = false;
        if (ok) {
          setTimeout(function () { try { m651PatchDiag(); m651MigrationNotice(false); } catch (e0) {} }, 500);
        }
      } catch (e1) {}
      return ok;
    };
  } catch (eRS651) {}

  /* 부트 */
  function boot651() {
    try { injectStyle651(); } catch (e0) {}
    try { m651PatchDiag(); } catch (e1) {}
    try { m651EnsureHudLabels(); } catch (e2) {}
    try { setTimeout(function () { m651MigrationNotice(false); }, 450); } catch (e3) {}
  }
  try { setTimeout(boot651, 250); } catch (eB) {}

  window.__HA_M651__ = {
    build: B,
    stats: function () { return JSON.parse(JSON.stringify(M651.stats)); },
    resetStats: function () { M651.stats = { ratingLift: 0, ratingDrift: 0, patrolMoves: 0, patrolStops: 0, tipMerged: 0, hudLabels: 0, migrationNotices: 0, errors: 0 }; M651.lastDrift = null; return true; },
    injectStyle: injectStyle651,
    ensureHudLabels: function () { return m651EnsureHudLabels(); },
    hudLabels: function () {
      try {
        var get = function (id) { var e = document.getElementById(id); return e ? (e.textContent || '').replace(/\s+/g, ' ').trim() : null; };
        return { fever: get('m62FeverChip'), album: get('m62AlbumBtn'), reg: get('m62RegChip'),
          feverLbl: !!(document.querySelector('#m62FeverChip .m651-hud-lbl')), albumLbl: !!(document.querySelector('#m62AlbumBtn .m651-hud-lbl')), regLbl: !!(document.querySelector('#m62RegChip .m651-hud-lbl')),
          regUnit: !!(document.querySelector('#m62RegChip .m651-hud-unit')) };
      } catch (e) { return null; }
    },
    tipJar: function () { return JSON.parse(JSON.stringify(M651._tipJar)); },
    clearTipJar: function () { M651._tipJar = {}; return true; },
    driftState: function () { return { lastDrift: M651.lastDrift ? JSON.parse(JSON.stringify(M651.lastDrift)) : null, stats: { ratingDrift: M651.stats.ratingDrift, ratingLift: M651.stats.ratingLift } }; },
    driftTick: function () { m651RatingDriftTick(); return true; },
    patrol: function () { return JSON.parse(JSON.stringify(M651._patrol)); },
    patrolStats: function () { return { moves: M651.stats.patrolMoves, stops: M651.stats.patrolStops, roles: Object.keys(M651_PATROL_ROLES) }; },
    migrationInfo: function () { try { return (M61() && M61().migrationInfo) ? M61().migrationInfo() : null; } catch (e) { return null; } },
    lastMigrationNotice: function () { return M651.lastMigrationNotice ? JSON.parse(JSON.stringify(M651.lastMigrationNotice)) : null; },
    showMigrationNotice: function (force) { return m651MigrationNotice(force === false ? false : true); },
    backupMeta: function () { try { return (M61() && M61().backupMeta) ? M61().backupMeta() : null; } catch (e) { return null; } },
    readBackup: function () { try { return (M61() && M61().readBackup) ? M61().readBackup() : null; } catch (e) { return null; } },
    clearBackup: function () { try { return (M61() && M61().clearBackup) ? M61().clearBackup() : false; } catch (e) { return false; } },
    diagText: function () { try { return (typeof window.__HA_DIAG_TEXT__ === 'function') ? window.__HA_DIAG_TEXT__() : null; } catch (e) { return null; } },
    __M: M651
  };
})();
