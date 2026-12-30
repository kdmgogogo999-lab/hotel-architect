/* =========================================================================
 * M6.6.1 — 「나홀로 호텔 키우기」 P0 소속 보존 마이그레이션 안내 · P2 마감
 *   · [P0 · GPT #548] 오염 저장 층별 소속 보존 마이그레이션 — 원본 백업 안내/진단 노출
 *   · [뮤즈 #547 P2] 평점 완만한 우상향 — 시설 보너스 리뷰 지속 반영 + 상향 드리프트
 *   · [뮤즈 #547 P2] 미세 팁(+1원) 최소 표기 5원 단위 합산 · HUD ✨/📸/👑 라벨/단위 보완
 *   · [GPT #548 추가] 헬스·DJ·라운지·바텐더 직원 idle 시설 내 순찰/작업 모션
 * ========================================================================= */
(function () {
  'use strict';
  if (typeof window === 'undefined' || typeof document === 'undefined') return;

  var B = 'M6.6.2';
  var M651 = {
    build: B,
    stats: { ratingLift: 0, ratingDrift: 0, ratingDriftBlocked: 0, ratingLiftBlocked: 0, patrolMoves: 0, patrolStops: 0, patrolEmotes: 0, tipMerged: 0, hudLabels: 0, migrationNotices: 0, auditNotices: 0, errors: 0 },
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
            t += '\n--- M6.6.1 가구 소속 마이그레이션 ---\n' + JSON.stringify({ from: mig.from, removed: mig.removed, crossRemoved: mig.crossRemoved, ambiguous: mig.ambiguousCount, hintMismatch: mig.hintMismatchCount || 0, backupKey: mig.backupKey, counts: mig.counts, resolved: (mig.resolved || []).slice(0, 12) });
          }
        } catch (e1) {}
        try {
          var m2 = M61();
          var aud = (m2 && m2.audit) ? m2.audit() : null;
          if (aud) {
            t += '\n--- M6.6.1 유일 UID 무결성 감사 ---\n' + JSON.stringify({ ok: aud.ok, corrupt: aud.corrupt, summary: aud.summary, signature: aud.signature, counts: aud.counts, issues: (aud.issues || []).slice(0, 12).map(function (x) { return { type: x.type, floor: x.floor, zoneId: x.zoneId || null, uid: x.uid || null, itemId: x.itemId || null, tag: x.tag || null, hintFloor: x.hintFloor !== undefined ? x.hintFloor : null, text: x.text }; }) });
            var ci = (m2.corruptionInfo) ? m2.corruptionInfo() : null;
            if (ci) {
              t += '\n[무결성 감사 요약] ' + JSON.stringify({ corrupt: ci.corrupt, audits: ci.audits, corruptions: ci.corruptions, slotId: ci.slotId || null, priorGood: ci.priorGood ? { source: ci.priorGood.source, slotId: ci.priorGood.slotId, buf: ci.priorGood.buf, revision: ci.priorGood.revision, savedAt: ci.priorGood.savedAt, day: ci.priorGood.day, cash: ci.priorGood.cash, rooms: ci.priorGood.rooms, unlocked: ci.priorGood.unlocked, counts: ci.priorGood.counts } : null, backupReason: ci.backupMeta ? ci.backupMeta.reason : null, firstBackupKey: ci.firstBackupKey || null, firstBackupAt: ci.firstBackupAt || null, diagKey: ci.diagKey || null, diagCount: ci.diagCount || 0, backupKey: 'ha_m651_corrupt_backup' });
            }
          }
        } catch (e2) {}
        return t;
      };
      wrapped.__m651 = true;
      window.__HA_DIAG_TEXT__ = wrapped;
      M651._diagPatched = true;
    } catch (e) { M651.stats.errors++; }
  }
  function m651AuditParts(aud) {
    var parts = [];
    try {
      var s = (aud && aud.summary) || {};
      if (s.missingRequired) parts.push('필수 가구가 빈 구역 ' + s.missingRequired + '곳');
      if (s.floorMismatch) parts.push('소속이 어긋난 가구 ' + s.floorMismatch + '개');
      if (s.zoneViolation) parts.push('허용 구역 밖 가구 ' + s.zoneViolation + '개');
      if (s.ghostZone) parts.push('영업 불가 구역 ' + s.ghostZone + '개');
      if (s.dupUid) parts.push('중복 UID ' + s.dupUid + '개');
    } catch (e) {}
    return parts;
  }
  function m651MigrationNotice(force) {
    try {
      var m = M61(); if (!m || !m.integrity) return null;
      var inf = m.integrity();
      if (M651._noticeShown && !force) return M651.lastMigrationNotice;
      /* M6.6.1 [P0] 유일 UID 무결성 감사 결과가 오염이면 이 안내를 최우선으로 */
      var aud = null; try { aud = (m.audit) ? m.audit() : null; } catch (eA0) {}
      if (aud && aud.corrupt) {
        var parts = m651AuditParts(aud);
        var top = parts.length ? parts.join(' · ') : ((aud.issues && aud.issues[0] && aud.issues[0].text) || '가구 구성 이상');
        var msgA = '⚠️ 저장된 가구 점검이 필요해요 — ' + top + ' · 원본은 자동 백업했어요';
        var la = m.lastAuditInfo ? m.lastAuditInfo() : null;
        M651.lastMigrationNotice = { at: Date.now(), msg: msgA, kind: 'audit', from: (la && la.from) || 'restore', corrupt: true,
          issues: (aud.issues || []).length, summary: aud.summary, backupKey: inf.backupKey || 'ha_m651_corrupt_backup', tools: parts };
        M651._noticeShown = true; M651.stats.auditNotices++;
        try { if (typeof showToast === 'function') showToast(msgA); } catch (eT0) {}
        try { m651PatchDiag(); } catch (eD0) {}
        try { m652RenderAuditUI(); } catch (eU0) {}
        return M651.lastMigrationNotice;
      }
      var mig = inf.lastMigration;
      if (!mig) return null;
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
   * 1-b) M6.6.1 [P0 · GPT #551] 유일 UID 오염 감사 — 경고 칩 · 점검 패널 카드 · 복구 안내 모달
   * ====================================================================== */
  function m652Esc(s) { try { return (typeof esc === 'function') ? esc(s) : String(s == null ? '' : s); } catch (e) { return String(s == null ? '' : s); } }
  function m652InjectStyle() {
    try {
      if (document.getElementById('m652Style')) return;
      var st = document.createElement('style'); st.id = 'm652Style';
      st.textContent = '' +
        '#m652AuditChip{position:fixed;left:6px;bottom:66px;z-index:9500;display:flex;align-items:center;gap:4px;padding:7px 10px;border-radius:12px;background:#fff3e0;border:1.5px solid #e08a2a;color:#8a4a10;font:800 11px/1.2 Pretendard,sans-serif;box-shadow:0 3px 8px rgba(120,70,20,.22);cursor:pointer;max-width:210px}' +
        '#m652AuditChip:active{transform:scale(.97)}' +
        '#m652AuditCard{background:#fff6ea;border:1.5px solid #e0a04a;border-radius:10px;padding:8px 10px;margin:0 0 8px;font-size:11px;color:#5a3a18;line-height:1.45}' +
        '#m652AuditCard h4{margin:0 0 4px;font-size:12px;color:#9a4a10}' +
        '#m652AuditCard .m652-iss{margin:3px 0;padding-left:10px;text-indent:-10px}' +
        '#m652AuditCard .m652-guide{margin-top:5px;font-weight:800;color:#7a4a12}' +
        '#m652AuditCard .m652-sub{font-size:10px;color:#8a6a44;margin-top:3px}' +
        '#m652AuditCard .m652-det{margin-top:4px;font-size:9.5px;color:#937454}' +
        '#m652AuditCard .m652-det summary{cursor:pointer;font-weight:700;color:#8a6a44;outline:none}' +
        '#m652AuditCard .m652-det div{word-break:break-all;margin-top:2px}' +
        '#m652AuditCard .m652-restore{margin-top:6px;padding:7px 10px;border-radius:9px;border:0;background:#2f8f6a;color:#fff;font:800 11px Pretendard,sans-serif;width:100%}' +
        '#m652AuditCard .m652-mini{margin-top:6px;display:flex;flex-wrap:wrap;gap:6px}' +
        '#m652AuditCard .m652-export{flex:1;min-width:110px;padding:6px 8px;border-radius:9px;border:1px solid #c9a56e;background:#fffdf8;color:#6a4a1e;font:800 10.5px Pretendard,sans-serif}' +
        '#m653Confirm .m653-cf-row{display:flex;gap:8px;justify-content:space-between;font-size:11.5px;padding:4px 0;border-bottom:1px dashed #ead6b6}' +
        '#m653Confirm .m653-cf-row b{color:#7a4a12;flex:none}' +
        '#m653Confirm .m653-cf-row span{text-align:right;word-break:keep-all;overflow-wrap:anywhere}' +
        '#m653Confirm .m653-cf-row span.m653-cf-val{display:flex;flex-direction:column;align-items:flex-end;gap:3px}' +
        '#m653Confirm .m653-cf-tag{display:inline-block;padding:1px 6px;border-radius:8px;background:#eaf5ee;border:1px solid #bfe0cd;color:#2f7a58;font:800 10px/1.4 Pretendard,sans-serif;white-space:nowrap}' +
        '#modalTitle{word-break:keep-all;overflow-wrap:break-word;text-wrap:balance}' +
        '#m653Confirm .m653-det{margin-top:6px;font-size:9.5px;color:#937454}' +
        '#m653Confirm .m653-det summary{cursor:pointer;font-weight:700;color:#8a6a44;outline:none}' +
        '#m653Confirm .m653-det div{margin-top:2px;word-break:break-all}' +
        '#m653Confirm .m653-warn{margin-top:8px;padding:6px 8px;border-radius:9px;background:#fff3e0;border:1px solid #e0a04a;color:#8a4a10;font-weight:800;font-size:11px}' +
        '#m653Confirm .m653-cf-btns{display:flex;gap:6px;margin-top:10px}' +
        '#m653Confirm .m653-cf-btns button{flex:1;min-height:38px;border-radius:10px;border:1px solid #d8c09a;background:#fffdf8;font:800 12px Pretendard,sans-serif;color:#5a3d18}' +
        '#m653Confirm #m653RestoreConfirmBtn{background:#2f8f6a;border-color:#2f8f6a;color:#fff}' +
        'body.m653-ip-open #m62GoalChip{display:none !important}' +
        'body.m653-ip-down #inspectPanel{top:var(--m653-ip-top) !important;max-height:var(--m653-ip-maxh) !important}' +
        '#m652AuditChip .m652-chip-dot{width:8px;height:8px;border-radius:50%;background:#e08a2a;flex:none}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { M651.stats.errors++; }
  }
  function m652AuditIssuesFast(aud, max) {
    var out = [];
    try {
      var iss = (aud && aud.issues) || [];
      for (var i = 0; i < iss.length && out.length < (max || 6); i++) out.push(m653Humanize(iss[i].text || ''));
      if (iss.length > out.length) out.push('… 외 ' + (iss.length - out.length) + '건');
    } catch (e) {}
    return out;
  }
  function m653FmtTime(ms) {
    try {
      if (!ms) return '기록 없음';
      var d = new Date(ms);
      var p = function (n) { return (n < 10 ? '0' : '') + n; };
      return d.getFullYear() + '-' + p(d.getMonth() + 1) + '-' + p(d.getDate()) + ' ' + p(d.getHours()) + ':' + p(d.getMinutes());
    } catch (e) { return '기록 없음'; }
  }
  function m653Humanize(text) {
    try {
      return String(text == null ? '' : text).replace(/\b[A-Za-z]{1,4}\d{2,4}\b|bed_\d{3}/g, function (mm) {
        try { var d = (typeof ITEM_BY_ID !== 'undefined' && ITEM_BY_ID[mm]) ? ITEM_BY_ID[mm] : null; return (d && d.name) ? d.name : mm; } catch (e) { return mm; }
      });
    } catch (e) { return String(text == null ? '' : text); }
  }
  function m652AuditCardHtml(aud, compact) {
    var h = '<div id="m652AuditCard" data-corrupt="1">';
    h += '<h4>⚠️ 저장된 가구 점검이 필요해요</h4>';
    var iss = m652AuditIssuesFast(aud, compact ? 4 : 8);
    for (var i = 0; i < iss.length; i++) h += '<div class="m652-iss">· ' + m652Esc(iss[i]) + '</div>';
    var ci = null; try { ci = (M61() && M61().corruptionInfo) ? M61().corruptionInfo() : null; } catch (eC) {}
    /* 이전 정상 저장본 제안은 이슈 바로 아래에(모달 본문 앞쪽 — 테스트·가시성) */
    try {
      if (ci && ci.priorGood) {
        if (!compact) h += '<div class="m652-sub">이전 정상 저장본이 발견됐어요 (' + m652Esc((ci.priorGood.counts || []).join('/')) + ' · ' + m652Esc(ci.priorGood.source) + ' · ' + m652Esc(ci.priorGood.buf) + '버퍼 · ' + m652Esc(m653FmtTime(ci.priorGood.savedAt)) + ' · ' + (ci.priorGood.day || 0) + '일차) — 안전하게 복원할 수 있어요.' + (ci.priorGood.pinned ? ' (후보 고정됨)' : '') + '</div>';
      } else if (ci && ci.pinError) {
        h += '<div class="m652-sub">⚠️ 복원 후보를 저장하지 못했어요 — 정상 저장본은 덮어쓰지 않고 보호 중이에요. 저장 공간을 확인해 주세요.</div>';
      }
      if (ci && (ci.priorGood || ci.pinError) && !compact) h += '<div class="m652-sub">복원하기 전까지 자동저장을 잠시 멈춰 두었어요 — 정상 저장본 사본을 덮어쓰지 않기 위해서예요.</div>';
    } catch (eP0) {}
    var fk = (ci && ci.firstBackupKey) || 'ha_m651_corrupt_backup';
    var fat = ci ? (ci.firstBackupAt || null) : null;
    var dg = (ci && ci.diagCount) || 0;
    h += '<div class="m652-guide">최초 원본은 안전한 백업에 보관해 두었어요 — 자동으로 가구를 옮기거나 지우지 않았어요.</div>';
    h += '<div class="m652-sub">최초 원본 백업 시각: ' + m652Esc(m653FmtTime(fat)) + ' · 진단 ' + dg + '건 기록' + (ci && ci.slotId ? (' · 슬롯 ' + m652Esc(String(ci.slotId).slice(0, 8)) + '…') : '') + '</div>';
    h += '<details class="m652-det"><summary>자세히</summary>' +
      '<div>최초 원본 백업 키: ' + m652Esc(fk) + ' (이전 키 ha_m651_corrupt_backup 호환 저장)</div>' +
      '<div>복원 후보 고정 키: ' + m652Esc((ci && ci.pinKey) || '-') + '</div>' +
      '<div>최신 진단 키: ' + m652Esc((ci && ci.diagKey) || '-') + '</div></details>';
    try {
      var ld = (ci && ci.backupMeta && ci.backupMeta.latestDiag) || null;
      if (!compact && ld && ld.audit && (ld.audit.issues || []).length) {
        var latestTxt = (ld.audit.issues || []).slice(0, 2).map(function (x) { return m653Humanize(x.text || ''); }).join(' / ');
        h += '<div class="m652-sub">최근 진단: ' + m652Esc(latestTxt) + '</div>';
      }
    } catch (eLd) {}
    h += '<div class="m652-sub">복구 안내: 필수 가구가 빈 구역에는 해당 가구를 직접 다시 놓거나 구역을 철거 후 다시 지어 주세요. 소속이 어긋난 가구는 원래 층으로 옮겨 주세요.</div>';
    try {
      if (ci && ci.priorGood) {
        h += '<button type="button" id="m652RestoreBtn" class="m652-restore">↩ 이전 정상 저장본으로 복원</button>';
      } else if (ci && ci.pinError) {
        h += '<div class="m652-sub">⚠️ 복원 후보를 고정하지 못해 복원 버튼을 열지 않았어요 — 정상 저장본은 덮어쓰지 않고 보호 중이에요.</div>';
      } else {
        h += '<div class="m652-sub">이전 정상 저장본이 없어 자동 복원하지 않았어요 — 원본만 보존했어요.</div>';
      }
    } catch (eP) {}
    h += '<div class="m652-mini"><button type="button" id="m653ExportBtn" class="m652-export">📋 백업 JSON 복사·내보내기</button></div>';
    h += '</div>';
    return h;
  }
  function m652InjectInspectorCard() {
    try {
      var panel = document.getElementById('inspectPanel');
      var body = document.getElementById('inspectBody');
      if (!panel || !body) return false;
      var m = M61(); var aud = (m && m.audit) ? m.audit() : null;
      var old = document.getElementById('m652AuditCard');
      if (!aud || !aud.corrupt) { if (old && old.parentNode) old.parentNode.removeChild(old); return false; }
      var html = m652AuditCardHtml(aud, true);
      /* M6.6.1 [P2] 안정 컨테이너: #inspectBody 재렌더로 복원 버튼 DOM이 갈리지 않도록 #inspectPanel 직속(ip-head 바로 뒤)에 고정 */
      var holder = document.getElementById('m653AuditCardHolder');
      if (!holder) {
        holder = document.createElement('div'); holder.id = 'm653AuditCardHolder';
        var head = panel.querySelector('.ip-head');
        if (head && head.parentNode === panel) panel.insertBefore(holder, head.nextSibling);
        else panel.insertBefore(holder, body);
      }
      if (old && old.parentNode && old.parentNode !== holder) old.parentNode.removeChild(old);
      var sig = (aud.signature || '') + '|' + ((aud.issues || []).length) + '|' + (m.corruptionInfo ? JSON.stringify((m.corruptionInfo() || {}).priorGood || null) : '') + '|' + html.length;
      /* M6.6.1 — 카드가 실제로 없으면(정상 상태에서 제거된 뒤 재오염) data-sig 가 같아도 다시 그린다 */
      if (holder.getAttribute('data-sig') !== sig || !holder.querySelector('#m652AuditCard')) { holder.innerHTML = html; holder.setAttribute('data-sig', sig); }
      return true;
    } catch (e) { return false; }
  }
  function m652OpenAuditModal() {
    try {
      var m = M61();
      /* M6.6.1 [P0] 모달을 열기 직전 재스캔/핀 확인 — 후보가 바뀌거나 사라졌으면 약속 문구·버튼도 갱신 */
      try { if (m && m.rescanPriorGood) m.rescanPriorGood(); } catch (eRS0) {}
      var aud = (m && m.audit) ? m.audit() : null;
      if (!aud || !aud.corrupt) return false;
      if (typeof openModal === 'function') {
        openModal('⚠️ 가구 점검 · 복구 안내', '<div style="font-size:12px;color:#4a3a2e">' + m652AuditCardHtml(aud, false) + '</div>');
        return true;
      }
      return false;
    } catch (e) { return false; }
  }
  function m652RenderAuditUI() {
    try {
      m652InjectStyle();
      var m = M61(); var aud = (m && m.audit) ? m.audit() : null;
      var chip = document.getElementById('m652AuditChip');
      if (!aud || !aud.corrupt) {
        if (chip && chip.parentNode) chip.parentNode.removeChild(chip);
        var card0 = document.getElementById('m652AuditCard'); if (card0 && card0.parentNode) card0.parentNode.removeChild(card0);
        /* M6.6.1 — 제거 시 서명도 초기화해 이후 재오염 시 카드가 다시 그려지도록 한다 */
        var hd0 = document.getElementById('m653AuditCardHolder');
        if (hd0) { try { hd0.removeAttribute('data-sig'); } catch (eSig) {} }
        return false;
      }
      var parts = m651AuditParts(aud);
      var chipTxt = '⚠️ 가구 점검 필요' + (parts.length ? (' · ' + parts[0]) : '') + ' · 원본 백업됨';
      if (!chip) {
        chip = document.createElement('div'); chip.id = 'm652AuditChip'; chip.setAttribute('role', 'button'); chip.setAttribute('tabindex', '0');
        chip.innerHTML = '<span class="m652-chip-dot"></span><span class="m652-chip-txt"></span>';
        chip.addEventListener('click', function () { try { m652OpenAuditModal(); } catch (e0) {} });
        (document.body || document.documentElement).appendChild(chip);
      }
      var tx = chip.querySelector('.m652-chip-txt'); if (tx) tx.textContent = chipTxt; else chip.textContent = chipTxt;
      chip.setAttribute('data-corrupt', '1');
      m652InjectInspectorCard();
      m652SyncGeometry();
      try { m653ClampPanel(); } catch (eCl) {}
      return true;
    } catch (e) { M651.stats.errors++; return false; }
  }
  /* M6.6.1 [P2 · GPT #554] UI 겹침 0px — 칩은 하단 도크 위로(도크 겹침 0) · 점검 패널은 HUD 아래로 내리고(공간이 없으면 퀘스트 알약 숨김) 제목 겹침 0 */
  /* M6.6.1 [P0] 점검 패널 높이 클램프 — 복원 카드가 붙어 패널이 길어져도 아래(컨텍스트 바·하단 도크)와 겹치지 않게 한다(넘치면 패널 내부 스크롤) */
  function m653ClampPanel() {
    try {
      var ip = document.getElementById('inspectPanel');
      if (!ip) return;
      if (!ip.classList.contains('show')) {
        if (ip.__m653Clamp) { ip.style.maxHeight = ip.__m653Clamp.prev || ''; if (ip.style.overflowY === 'auto') ip.style.overflowY = ''; delete ip.__m653Clamp; }
        return;
      }
      var r = ip.getBoundingClientRect();
      if (r.height <= 0) return;
      var limit = (window.innerHeight || document.documentElement.clientHeight || 0);
      var dock = document.querySelector('.dock');
      if (dock) { var dr = dock.getBoundingClientRect(); if (dr.height > 1 && dr.top > r.top + 4) limit = Math.min(limit, dr.top); }
      ['m34CtxBar', 'guidePill', 'hireHint', 'm602SwapBar'].forEach(function (id) {
        var el = document.getElementById(id);
        if (!el || el.hidden) return;
        var er = el.getBoundingClientRect();
        if (er.height > 1 && er.width > 1 && er.top > r.top + 4) limit = Math.min(limit, er.top);
      });
      var avail = Math.floor(limit - r.top - 6);
      if (avail >= 140 && Math.ceil(r.height) > avail + 1) {
        if (!ip.__m653Clamp) ip.__m653Clamp = { prev: ip.style.maxHeight || '', prevOverflow: ip.style.overflowY || '' };
        ip.style.maxHeight = avail + 'px';
        ip.style.overflowY = 'auto';
      } else if (ip.__m653Clamp) {
        ip.style.maxHeight = ip.__m653Clamp.prev || '';
        ip.style.overflowY = ip.__m653Clamp.prevOverflow || '';
        delete ip.__m653Clamp;
      }
    } catch (e) {}
  }
  /* M6.6.1 — 컨텍스트 바/도크/알림이 늦게 나타나거나 사라져도 점검 패널이 겹치지 않도록 레이아웃 변화를 감시 */
  var m653ClampWatching = false, m653ClampPending = false;
  function m653ScheduleClamp() {
    if (m653ClampPending) return;
    m653ClampPending = true;
    var run = function () { m653ClampPending = false; try { m653ClampPanel(); } catch (e) {} };
    try { if (window.requestAnimationFrame) window.requestAnimationFrame(run); else setTimeout(run, 16); } catch (eS) { setTimeout(run, 16); }
  }
  function m653WatchLayout() {
    try {
      if (m653ClampWatching) return;
      m653ClampWatching = true;
      var onChg = function () { m653ScheduleClamp(); };
      ['m34CtxBar', 'guidePill', 'hireHint', 'm602SwapBar'].forEach(function (id) {
        var el = document.getElementById(id);
        if (!el || !window.MutationObserver) return;
        try { new MutationObserver(onChg).observe(el, { attributes: true, attributeFilter: ['class', 'style', 'hidden'] }); } catch (eO) {}
      });
      try { window.addEventListener('resize', onChg); } catch (eR) {}
    } catch (e) {}
  }
  function m652SyncGeometryInner() {
    try {
      var chip = document.getElementById('m652AuditChip');
      if (chip) {
        var dock = document.querySelector('.dock');
        var vh = window.innerHeight || (document.documentElement && document.documentElement.clientHeight) || 0;
        var dockTop = dock ? dock.getBoundingClientRect().top : vh;
        var bottom = Math.max(4, Math.ceil(vh - dockTop + 6));
        var want = bottom + 'px';
        if (chip.style.bottom !== want) chip.style.bottom = want;
        if (chip.style.left !== '6px') chip.style.left = '6px';
      }
      var ip = document.getElementById('inspectPanel');
      if (!ip || !ip.classList || !ip.classList.contains('show')) {
        document.body.classList.remove('m653-ip-open');
        document.body.classList.remove('m653-ip-down');
        return;
      }
      /* 패널이 열려 있는 동안은 상태 유지(깜박임 0 — 닫힐 때 위에서 두 클래스 모두 해제) */
      if (document.body.classList.contains('m653-ip-down') || document.body.classList.contains('m653-ip-open')) return;
      /* ① 점검 패널을 HUD(칩·퀘스트 알약) 아래로 내린다 — m42Layout 인라인 스타일을 이기도록 CSS 변수 + !important */
      var head = ip.querySelector('.ip-head') || ip;
      var hud = document.getElementById('m62Hud');
      if (!hud) return;
      var vpEl = document.getElementById('viewport');
      var vpR = vpEl ? vpEl.getBoundingClientRect() : { top: 0, bottom: window.innerHeight };
      var hudR = hud.getBoundingClientRect();
      var hr0 = head.getBoundingClientRect();
      var oW0 = Math.min(hr0.right, hudR.right) - Math.max(hr0.left, hudR.left);
      var oH0 = Math.min(hr0.bottom, hudR.bottom) - Math.max(hr0.top, hudR.top);
      if (!(oW0 > 0.5 && oH0 > 0.5 && hudR.height > 1)) return;   /* HUD 와 겹치지 않으면 그대로 */
      try {
        var desiredTop = Math.ceil(hudR.bottom + 6 - vpR.top);
        var limitY = vpR.bottom;
        ['m34CtxBar', 'guidePill', 'hireHint'].forEach(function (id) {
          var el = document.getElementById(id);
          if (el && !el.hidden) {
            var r = el.getBoundingClientRect();
            if (r.height > 1 && Math.min(hr0.right, r.right) - Math.max(hr0.left, r.left) > 0.5 && r.top < limitY) limitY = r.top;
          }
        });
        var avail = Math.floor(limitY - (vpR.top + desiredTop) - 4);
        if (avail >= 96) {
          document.documentElement.style.setProperty('--m653-ip-top', desiredTop + 'px');
          document.documentElement.style.setProperty('--m653-ip-maxh', avail + 'px');
          document.body.classList.add('m653-ip-down');
          return;
        }
      } catch (e2) {}
      /* ② 내릴 공간이 없으면(작은 화면) 퀘스트 알약을 패널 열림 중 숨김 */
      var gc = document.getElementById('m62GoalChip');
      if (!gc) return;
      var gr = gc.getBoundingClientRect();
      if (gr.width <= 0 || gr.height <= 0) return;
      var ovW = Math.min(hr0.right, gr.right) - Math.max(hr0.left, gr.left);
      var ovH = Math.min(hr0.bottom, gr.bottom) - Math.max(hr0.top, gr.top);
      if (ovW > 0.5 && ovH > 0.5) document.body.classList.add('m653-ip-open');
    } catch (e) {}
  }
  /* M6.6.1 — 어떤 조기 반환(이미 내림/겹침 없음/공간 없음)에서도 높이 클램프가 적용되도록 래퍼로 감싼다 */
  function m652SyncGeometry() {
    try { m652SyncGeometryInner(); } catch (e0) {}
    try { m653ClampPanel(); } catch (e1) {}
  }
  function m653OpenRestoreConfirm() {
    try {
      var m = M61();
      /* M6.6.1 [P0] 모달을 열기 직전 재스캔/핀 확인 — 후보 상태가 바뀌었으면 약속 문구 갱신, 없으면 버튼 숨김 */
      try { if (m && m.rescanPriorGood) m.rescanPriorGood(); } catch (eRS) {}
      try { m652RenderAuditUI(); } catch (eRU) {}
      var ci = (m && m.corruptionInfo) ? m.corruptionInfo() : null;
      var pg = ci && ci.priorGood;
      if (!pg) {
        try { showToast(ci && ci.pinError ? '⚠️ 복원 후보를 저장하지 못했어요 — 정상 저장본은 보호 중이에요' : '⚠️ 복원할 수 있는 정상 저장본이 없어요'); } catch (eT0) {}
        return false;
      }
      var slot = null; try { slot = __HA_M34__.activeSlot(); } catch (eS) {}
      var hotelName = pg.slotName || (slot && slot.name) || '알 수 없음';
      var slotId = pg.slotId || (slot && slot.id) || '-';
      var when = m653FmtTime(pg.savedAt);
      var floors = (pg.unlockedFloors && pg.unlockedFloors.length) ? pg.unlockedFloors.join('·') : ((pg.unlocked || 0) + '개 층');
      var pinTag = pg.pinned ? '<span class="m653-cf-tag">' + (pg.buf ? (m652Esc(pg.buf) + '버퍼 r' + (pg.revision || 0) + ' · ') : '') + '후보 고정됨</span>' : (pg.buf ? '<span class="m653-cf-tag">' + m652Esc(pg.buf) + '버퍼 r' + (pg.revision || 0) + '</span>' : '');
      var h = '<div id="m653Confirm">' +
        '<div class="m653-cf-row"><b>① 대상 호텔</b><span>' + m652Esc(hotelName) + '</span></div>' +
        '<div class="m653-cf-row"><b>② 슬롯 ID</b><span>' + m652Esc(String(slotId)) + '</span></div>' +
        '<div class="m653-cf-row"><b>③ 백업 시각</b><span class="m653-cf-val">' + m652Esc(when) + ' · ' + (pg.day || 0) + '게임일차' + pinTag + '</span></div>' +
        '<div class="m653-cf-row"><b>④ 되돌아갈 진행</b><span>잔액 ' + Number(pg.cash || 0).toLocaleString() + '원 · 객실 ' + (pg.rooms || 0) + '칸 · 해금 층 ' + m652Esc(floors) + ' · 가구 ' + m652Esc((pg.counts || []).join('/')) + '</span></div>' +
        '<div class="m653-warn">현재 상태는 별도 백업 후 복원됩니다 · 실패 시 복원 중단</div>' +
        '<details class="m653-det"><summary>자세히</summary>' +
        '<div>복원 전 상태 백업 키: ha_m653_pre_restore_' + m652Esc(String(slotId)) + '</div>' +
        '<div>복원 후 저장과 재읽기 검증이 모두 통과한 경우에만 후보 고정을 풀어요.</div></details>' +
        '<div class="m653-cf-btns"><button type="button" id="m653RestoreCancel">취소</button><button type="button" id="m653RestoreConfirmBtn">복원 실행</button></div>' +
        '</div>';
      if (typeof openModal === 'function') { openModal('↩ 이전 정상 저장본으로 복원', h); return true; }
      return false;
    } catch (e) { return false; }
  }
  function m653ExportBackup() {
    try {
      var m = M61(); var js = (m && m.exportBackupJson) ? m.exportBackupJson() : null;
      if (!js) { try { showToast('⚠️ 내보낼 백업이 없어요'); } catch (e0) {} return null; }
      /* ① 파일 다운로드 — 실제 시도 성공/실패 기록 */
      var dlOk = false;
      var dlName = 'ha_m653_backup_' + Date.now() + '.json';
      try {
        var blob = new Blob([js], { type: 'application/json' });
        var a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = dlName;
        document.body.appendChild(a); a.click();
        setTimeout(function () { try { URL.revokeObjectURL(a.href); if (a.parentNode) a.parentNode.removeChild(a); } catch (e3) {} }, 600);
        dlOk = true;
      } catch (e4) { dlOk = false; }
      /* ② 클립보드 복사 — Promise 성공/실패를 정확히 반영(권한 거부·실패 시 거짓 성공 안내 금지) */
      function m653ExportDone(clipOk, clipState) {
        try {
          M651.lastExport = { at: Date.now(), clipboard: clipOk, clipboardState: clipState, download: dlOk, fileName: dlOk ? dlName : null };
          if (clipOk && dlOk) showToast('📋 백업 JSON을 복사하고 파일로도 내보냈어요');
          else if (clipOk) showToast('📋 백업 JSON을 복사했어요');
          else if (dlOk) showToast('⬇ 백업 JSON 파일을 내보냈어요 (클립보드 복사 불가)');
          else showToast('⚠️ 백업을 복사·내보내지 못했어요');
        } catch (e5) {}
      }
      var clip = null;
      try { clip = (typeof navigator !== 'undefined' && navigator.clipboard && typeof navigator.clipboard.writeText === 'function') ? navigator.clipboard : null; } catch (eN) { clip = null; }
      if (!clip) { m653ExportDone(false, 'unavailable'); return js; }
      var settled = false;
      var finish = function (ok, st) { if (settled) return; settled = true; m653ExportDone(!!ok, st || (ok ? 'ok' : 'reject')); };
      try {
        var p = clip.writeText(js);
        if (p && typeof p.then === 'function') {
          p.then(function () { finish(true, 'ok'); }, function (err) { finish(false, 'reject:' + String((err && err.name) || err || 'error')); });
        } else if (p === undefined) {
          /* 구형 API — 반환이 없어 성공 여부를 확인할 수 없으므로 성공 단정 금지: 다운로드 결과로 안내 */
          finish(false, 'unverified');
        } else { finish(true, 'ok'); }
        /* Promise 가 응답하지 않는 환경에서도 다운로드 결과는 알린다 */
        setTimeout(function () { if (!settled) finish(false, 'timeout'); }, 1200);
      } catch (eC) { finish(false, 'throw'); }
      return js;
    } catch (e) { return null; }
  }
  /* 복원 버튼(이전 정상 저장본이 검증된 경우에만) → 명시적 확인 모달 → 복원 실행 · 점검 패널 갱신 시 카드 재삽입 */
  try {
    document.addEventListener('click', function (ev) {
      try {
        var t = ev && ev.target; if (!t || !t.closest) return;
        if (t.closest('#m652RestoreBtn')) {
          ev.preventDefault(); ev.stopPropagation();
          m653OpenRestoreConfirm(); return;
        }
        if (t.closest('#m653RestoreCancel')) { ev.preventDefault(); ev.stopPropagation(); try { if (typeof closeModal === 'function') closeModal(); } catch (e0) {} return; }
        if (t.closest('#m653RestoreConfirmBtn')) {
          ev.preventDefault(); ev.stopPropagation();
          var m = M61(); if (!m || !m.restorePriorGood) return;
          var r = m.restorePriorGood();
          if (r && r.ok) { try { if (typeof closeModal === 'function') closeModal(); } catch (e0) {} try { if (typeof showToast === 'function') showToast('↩ 이전 정상 저장본으로 복원했어요'); } catch (e1) {} try { m652RenderAuditUI(); } catch (e2) {} }
          else {
            var rsn = String((r && r.reason) || '');
            var commitFail = rsn.indexOf('commit_') === 0;
            try {
              if (commitFail) showToast('⚠️ 복원 저장이 완료되지 않았어요 — 후보와 백업은 안전해요. 다시 시도해 주세요');
              else if (rsn === 'pre_restore_failed') showToast('⚠️ 현재 상태를 백업하지 못해 복원을 멈췄어요 — 저장 공간을 확인해 주세요');
              else if (rsn.indexOf('reverify_') === 0) showToast('⚠️ 복원할 수 없어요 — 후보 검증에 실패했어요');
              else if (rsn === 'no_prior_good') showToast('⚠️ 복원할 수 있는 정상 저장본이 없어요');
              else showToast('⚠️ 복원할 수 없어요 — 후보 검증에 실패했어요');
            } catch (e3) {}
            /* M6.6.1 [P0 · GPT #560] 커밋 실패는 재시도 가능 — 확인 모달과 복원 버튼을 유지하고 상태·후보만 다시 확인 */
            if (commitFail) {
              try { if (m.rescanPriorGood) m.rescanPriorGood(); } catch (e5c) {}
              try { m652RenderAuditUI(); } catch (e6c) {}
              return;
            }
            /* M6.5.4 — 실패 시 모달을 닫고 재스캔·UI 갱신(더 이상 약속하지 않도록) */
            try { if (typeof closeModal === 'function') closeModal(); } catch (e4) {}
            try { if (m.rescanPriorGood) m.rescanPriorGood(); } catch (e5) {}
            try { m652RenderAuditUI(); } catch (e6) {}
          }
          return;
        }
        if (t.closest('#m653ExportBtn')) { ev.preventDefault(); ev.stopPropagation(); m653ExportBackup(); return; }
      } catch (e) {}
    }, true);
  } catch (eDel) {}
  try {
    if (typeof updateInspector === 'function') {
      var __m652PrevUpdateInspector = updateInspector;
      updateInspector = function () {
        var r = __m652PrevUpdateInspector.apply(this, arguments);
        try { m652InjectInspectorCard(); } catch (e0) {}
        try { m653ClampPanel(); } catch (e1) {}
        return r;
      };
    }
  } catch (eUI652) {}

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
              var gd651 = m651DriftGuard();
              if (gd651 && gd651.blocked) { M651.stats.ratingLiftBlocked = (M651.stats.ratingLiftBlocked || 0) + 1; }
              else {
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
              /* M6.6.1 [뮤즈 #550 P2] 장기 운영에도 4.0+ 유지 — 시설 수·해금 층에 연동한 청결·가격 만족도 하한 (방만 있을 때는 작동 안 함 → 시설 확장마다 우상향) */
              var cleanFloor = clamp651(58 + fs.facCount * 5 + Math.max(0, (fs.unlocked || 1) - 1) * 1.6, 0, 94);
              var priceFloor = clamp651(52 + fs.facCount * 6 + Math.max(0, (fs.unlocked || 1) - 1) * 1.8, 0, 92);
              if (typeof rev.factors.clean === 'number' && rev.factors.clean < cleanFloor) { var bC = rev.factors.clean; rev.factors.clean = Math.round(cleanFloor * 10) / 10; dClean += rev.factors.clean - bC; }
              var dPrice = 0;
              if (typeof rev.factors.price === 'number' && rev.factors.price < priceFloor) { var bP = rev.factors.price; rev.factors.price = Math.round(priceFloor); dPrice = rev.factors.price - bP; }
              var a = 0.15;
              if (g1.rep) {
                if (g1.rep.clean !== undefined) g1.rep.clean = clamp651(g1.rep.clean + dClean * a, 0, 100);
                if (g1.rep.kind !== undefined) g1.rep.kind = clamp651(g1.rep.kind + dKind * a, 0, 100);
                if (g1.rep.wait !== undefined) g1.rep.wait = clamp651(g1.rep.wait + dWait * a, 0, 100);
                if (g1.rep.price !== undefined && dPrice) g1.rep.price = clamp651(g1.rep.price + dPrice * a, 0, 100);
                /* 시설등급 목표로 수렴 가속 — 기존 m65 0.15 위에 추가 0.15 */
                var tg = clamp651(rev.factors.grade || 0, 0, 100);
                if (g1.rep.grade !== undefined && tg > g1.rep.grade) g1.rep.grade = clamp651(g1.rep.grade + (tg - g1.rep.grade) * 0.15, 0, 100);
              }
              M651.stats.ratingLift++;
              }
            }
          }
        }
      } catch (e) { M651.stats.errors++; }
      return r;
    };
  }
  /* M6.6.1 [P2 · GPT #554] 영업 불능·감사 경고 중에는 자동 평점 상향 드리프트 즉시 정지 */
  function m651DriftGuard() {
    try {
      var m = M61();
      var aud = (m && m.audit) ? m.audit() : null;
      if (aud && aud.corrupt) return { blocked: true, reason: 'audit_corrupt', summary: aud.summary || null };
      var sm = (aud && aud.summary) || {};
      if ((sm.ghostZone || 0) > 0) return { blocked: true, reason: 'ghost_zone', summary: sm };
      if ((sm.missingRequired || 0) > 0) return { blocked: true, reason: 'missing_required', summary: sm };
      var rooms = 0;
      try {
        var M = (m && m.__M) ? m.__M : null;
        if (M && M.floors) for (var f = 0; f < M.floors.length; f++) {
          var fl = M.floors[f]; if (!fl) continue;
          var zs = fl.zones || [];
          for (var i = 0; i < zs.length; i++) if (zs[i] && zs[i].type === 'room' && zs[i].status === 'valid') rooms++;
        }
      } catch (eR) {}
      if (rooms <= 0) return { blocked: true, reason: 'no_valid_room', rooms: 0 };
      return { blocked: false, rooms: rooms };
    } catch (e) { return { blocked: false }; }
  }
  function m651RatingDriftTick() {
    try {
      var g = G651(); if (!g || !g.rep) return;
      var gd = m651DriftGuard();
      if (gd && gd.blocked) {
        M651.stats.ratingDriftBlocked = (M651.stats.ratingDriftBlocked || 0) + 1;
        M651.lastDriftBlocked = { at: r2(now651()), reason: gd.reason, summary: gd.summary || null, atMs: Date.now() };
        return;
      }
      var m65 = M65(); if (!m65 || !m65.facilityState) return;
      var fs = m65.facilityState();
      if (!fs || !fs.facCount) return;
      var floorV = Math.min(90, 55 + fs.facCount * 5 + Math.max(0, (fs.unlocked || 1) - 1) * 2);
      var waitFloor = Math.max(50, floorV - 8);
      var priceFloorV = Math.min(90, 50 + fs.facCount * 6 + Math.max(0, (fs.unlocked || 1) - 1) * 1.8);
      var gradeFloorV = Math.min(96, 60 + fs.facCount * 6 + Math.max(0, (fs.unlocked || 1) - 1) * 2);
      var up = 0.03;
      var dAny = 0;
      var bump = function (k, fl2) {
        if (typeof g.rep[k] !== 'number') return;
        if (g.rep[k] < fl2) { var b = g.rep[k]; var gap = fl2 - b; var step = up + Math.min(0.12, gap * 0.004); g.rep[k] = Math.min(fl2, b + step); dAny += (g.rep[k] - b); }
      };
      bump('clean', floorV); bump('kind', floorV); bump('wait', waitFloor); bump('price', priceFloorV); bump('grade', gradeFloorV);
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
  var M651_PATROL_EMOTE = { bartender: '🍸 칵테일', gymkeeper: '🤸 스트레칭', dj: '💿 선곡', loungemgr: '🥂 서빙' };
  function m652Walkable(f, x, y) {
    try {
      var m = M61();
      if (m && m.canWalkAt) return !!m.canWalkAt(f, x, y, null);
    } catch (e) {}
    return false;
  }
  function m652ZoneWalkCells(f, z) {
    var out = [];
    for (var y = z.y1; y <= z.y2; y++) for (var x = z.x1; x <= z.x2; x++) {
      if (m652Walkable(f, x, y)) out.push([x, y]);
    }
    return out;
  }
  function m652BfsPath(f, z, sx, sy, tx, ty, allowed) {
    var key = function (x, y) { return x + ',' + y; };
    if (sx === tx && sy === ty) return [];
    var q = [[sx, sy]], prev = {}, found = false;
    prev[key(sx, sy)] = null;
    var dirs = [[1, 0], [-1, 0], [0, 1], [0, -1]];
    var head = 0;
    while (head < q.length) {
      var cur = q[head++];
      for (var i = 0; i < 4; i++) {
        var nx = cur[0] + dirs[i][0], ny = cur[1] + dirs[i][1], k = key(nx, ny);
        if (nx < z.x1 || nx > z.x2 || ny < z.y1 || ny > z.y2) continue;
        if (!allowed[k]) continue;
        if (Object.prototype.hasOwnProperty.call(prev, k)) continue;
        prev[k] = cur;
        if (nx === tx && ny === ty) { found = true; head = q.length + 1; break; }
        q.push([nx, ny]);
      }
      if (found) break;
    }
    if (!found) return null;
    var path = [], c = [tx, ty];
    while (c && !(c[0] === sx && c[1] === sy)) { path.push(c); c = prev[key(c[0], c[1])]; }
    path.reverse();
    return path;
  }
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
        var st = M651._patrol[s.id] || (M651._patrol[s.id] = { path: null, waitUntil: 0, moves: 0, stops: 0, emotes: 0, lastEmote: null, snaps: 0, startX: s.x, startY: s.y });
        if (s.jobId || s.state !== 'idle' || s.m58Chef || s.m45Desk) { st.path = null; continue; }
        var f = s.floor | 0;
        var z = m651ZoneForRole(s); if (!z) { st.path = null; continue; }
        var cx = Math.floor(s.x), cy = Math.floor(s.y);
        if (!m652Walkable(f, cx, cy)) {
          /* 시작 자리가 벽/가구와 겹치면 구역 내 가장 가까운 통과 가능 셀로 안전 스냅 */
          var wc = m652ZoneWalkCells(f, z), best = null, bd = 1e9;
          for (var w = 0; w < wc.length; w++) { var dd = Math.abs(wc[w][0] - cx) + Math.abs(wc[w][1] - cy); if (dd < bd) { bd = dd; best = wc[w]; } }
          if (!best) continue;
          s.x = best[0] + 0.5; s.y = best[1] + 0.5; st.snaps++; st.path = null;
          continue;
        }
        if (!st.path || !st.path.length) {
          if (now651() < st.waitUntil) continue;
          var cells = m652ZoneWalkCells(f, z);
          if (cells.length < 2) { st.waitUntil = now651() + 1.5; continue; }
          var allowed = {}; for (var c1 = 0; c1 < cells.length; c1++) allowed[cells[c1][0] + ',' + cells[c1][1]] = 1;
          var tries = 0, dest = null, path = null;
          while (tries < 8) {
            var cand = cells[Math.floor(Math.random() * cells.length)];
            if (cand[0] === cx && cand[1] === cy) { tries++; continue; }
            var pth = m652BfsPath(f, z, cx, cy, cand[0], cand[1], allowed);
            if (pth && pth.length) {
              dest = cand; path = pth;
              if (pth.length >= 2 || tries >= 5) break;
            }
            tries++;
          }
          if (!dest || !path) { st.waitUntil = now651() + 1.2; continue; }
          st.path = path.map(function (c2) { return { x: c2[0] + 0.5, y: c2[1] + 0.5 }; });
          st.moves++;
        }
        /* 통과 가능 셀(인접 4방향)만 따라 이동 — 벽/가구 충돌 0 */
        var speed = 0.9, rem = speed * d;
        while (rem > 0 && st.path && st.path.length) {
          var wp = st.path[0];
          var dx = wp.x - s.x, dy = wp.y - s.y;
          var dist = Math.sqrt(dx * dx + dy * dy);
          if (dist <= rem + 0.0001) {
            s.x = wp.x; s.y = wp.y; rem -= dist;
            st.path.shift();
            M651.stats.patrolMoves++;
          } else {
            s.x += dx / dist * rem; s.y += dy / dist * rem; rem = 0;
            M651.stats.patrolMoves++;
          }
        }
        if (!st.path || !st.path.length) {
          st.path = null;
          st.waitUntil = now651() + 1.6 + Math.random() * 1.4;
          st.stops++; M651.stats.patrolStops++;
          var em = M651_PATROL_EMOTE[s.role] || '✨';
          s.bubble = em; s.bubbleT = 2.2;
          try { s.m64Essential = true; } catch (eE) {}   /* 일상 대사 숨김 분류(classifyBubble64)에 지워지지 않고 서비스 아이콘 텍스트로 표시 */
          st.lastEmote = em; st.emotes++; M651.stats.patrolEmotes++;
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
  try { setInterval(function () { try { if (document.hidden) return; m651EnsureHudLabels(); m652SyncGeometry(); m652InjectInspectorCard(); m653ClampPanel(); } catch (e) {} }, 400); } catch (eIV) {}
  try { if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { try { m653WatchLayout(); } catch (e) {} }); else m653WatchLayout(); setTimeout(m653WatchLayout, 200); } catch (eW0) {}

  /* 복원 직후 감시 시드 초기화 + 마이그레이션 안내 예약 */
  try {
    var __m651PrevRestore = restoreSnap;
    restoreSnap = function () {
      var ok = __m651PrevRestore.apply(this, arguments);
      try {
        M651._tipJar = {}; M651._patrol = {}; M651._noticeShown = false;
        if (ok) {
          setTimeout(function () { try { m651PatchDiag(); m651MigrationNotice(false); m652RenderAuditUI(); } catch (e0) {} }, 500);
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
    try { setTimeout(function () { m651MigrationNotice(false); try { m652RenderAuditUI(); } catch (e4) {} }, 450); } catch (e3) {}
  }
  try { setTimeout(boot651, 250); } catch (eB) {}

  window.__HA_M651__ = {
    build: B,
    stats: function () { return JSON.parse(JSON.stringify(M651.stats)); },
    resetStats: function () { M651.stats = { ratingLift: 0, ratingDrift: 0, ratingDriftBlocked: 0, ratingLiftBlocked: 0, patrolMoves: 0, patrolStops: 0, patrolEmotes: 0, tipMerged: 0, hudLabels: 0, migrationNotices: 0, auditNotices: 0, errors: 0 }; M651.lastDrift = null; M651.lastDriftBlocked = null; return true; },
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
    driftState: function () { return { lastDrift: M651.lastDrift ? JSON.parse(JSON.stringify(M651.lastDrift)) : null, lastDriftBlocked: M651.lastDriftBlocked ? JSON.parse(JSON.stringify(M651.lastDriftBlocked)) : null, stats: { ratingDrift: M651.stats.ratingDrift, ratingLift: M651.stats.ratingLift, ratingDriftBlocked: M651.stats.ratingDriftBlocked || 0, ratingLiftBlocked: M651.stats.ratingLiftBlocked || 0 } }; },
    driftTick: function () { m651RatingDriftTick(); return true; },
    driftGuard: function () { return m651DriftGuard(); },
    openRestoreConfirm: function () { return m653OpenRestoreConfirm(); },
    lastExport: function () { return M651.lastExport ? JSON.parse(JSON.stringify(M651.lastExport)) : null; },
    exportBackupJson: function () { try { return M61().exportBackupJson(); } catch (e) { return null; } },
    exportBackup: function () { return m653ExportBackup(); },
    syncGeometry: function () { m652SyncGeometry(); try { m653ClampPanel(); } catch (e) {} return true; },
    clampPanel: function () { m653ClampPanel(); return true; },
    auditCardHtml: function (compact) { try { return m652AuditCardHtml(M61().audit(), !!compact); } catch (e) { return null; } },
    patrol: function () { return JSON.parse(JSON.stringify(M651._patrol)); },
    patrolStats: function () { return { moves: M651.stats.patrolMoves, stops: M651.stats.patrolStops, emotes: M651.stats.patrolEmotes, roles: Object.keys(M651_PATROL_ROLES) }; },
    auditNotice: function () { try { return m652AuditCardHtml(M61().audit(), true); } catch (e) { return null; } },
    auditUI: function () { try { m652RenderAuditUI(); var chip = document.getElementById('m652AuditChip'); var card = document.getElementById('m652AuditCard'); return { chip: chip ? (chip.textContent || '').replace(/\s+/g, ' ').trim() : null, card: card ? (card.textContent || '').replace(/\s+/g, ' ').trim() : null }; } catch (e) { return null; } },
    openAuditCard: function () { return m652OpenAuditModal(); },
    refilterAuditUI: function () { try { m652RenderAuditUI(); } catch (e) {} return true; },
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
