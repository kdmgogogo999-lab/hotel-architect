/* =========================================================================
 * M6.7.4 — 🏆 명예의 전당(자산 등급제 · 내 호텔 슬롯 TOP 10) & 📸 내 기록 인증 카드
 *   · 진입: 타이틀 카드 좌측 상단 칩 #m674TitleBtn(🏆 랭킹/인증, DM소프트 왼쪽 · 겹침 0px)
 *           + 게임 안 상단 #m674RankBtn(🏆, .toprow2 우측 · 타이틀에서는 숨김)
 *   · #m674RankModal (크림/우드 톤 · z-index 10120 · 순수 click 즉시 · hidden 시 display:none)
 *       ① 내 호텔 등급 — 누적 최고 자산(고수위) 기준 동→은→금→다이아→재벌 5단계
 *          임계값 0 / 10,000 / 50,000 / 200,000 / 500,000원
 *          (300게임일 실측 감사: 1주차 ~1.5천 · 2층 ~5천 · 4층 ~1.2만 · 50일 ~2.4만 · 100일 ~10만 · 150일 ~20만 · 300일 ~48만)
 *       ② 내 호텔 슬롯 TOP 10 — 저장된 모든 활성 슬롯(m34 슬롯) 최고 자산 / 보유 자산 / 일 매출 정렬 · 1~3위 메달
 *          호텔이 1개뿐이면 "새 호텔을 만들어 기록을 겨뤄 보세요" 한 줄 안내
 *       ③ 내 기록 인증 카드 — Canvas 2D 1080×1080 크림/골드/우드 PNG
 *          [📸 이미지 저장](<a download="hotel-record.png"> blob:) · [📋 문구 복사](클립보드 + 선택 가능한 fallback textarea)
 *          개인정보(실명·이메일·전화·계정ID) 0 — 호텔 이름/숫자/등급/날짜/체크섬만 들어간다.
 *   · 고수위(최고 자산)는 스냅샷 s.m674.best 로 저장(구 세이브는 cash 로 안전 초기화, 새 필드 없으면 무시)
 *   · alert/confirm/prompt 사용 0 · WebGL 0 · 미공개(숨김) 모드 문구 0
 * ========================================================================= */
(function () {
  'use strict';
  if (typeof window === 'undefined' || typeof document === 'undefined') return;

  var B = 'M6.7.8';
  var MODAL_ID = 'm674RankModal';
  var STYLE_ID = 'm674RankStyle';
  var TITLE_BTN_ID = 'm674TitleBtn';
  var TOP_BTN_ID = 'm674RankBtn';
  var CANVAS_ID = 'm674CardCanvas';
  var CARD_W = 1080, CARD_H = 1080;

  /* 자산 등급 5단계 — 300게임일 실측 감사(m664_300day_audit) 기준으로 조정 */
  var TIERS = [
    { key: 'bronze',  name: '동',    emoji: '🥉', min: 0,      color: '#b5824f', color2: '#8a5c30', soft: '#f3e2cd' },
    { key: 'silver',  name: '은',    emoji: '🥈', min: 10000,  color: '#9aa6b2', color2: '#6f7c8a', soft: '#e8edf2' },
    { key: 'gold',    name: '금',    emoji: '🥇', min: 50000,  color: '#dda02a', color2: '#b47a0e', soft: '#fdeccb' },
    { key: 'diamond', name: '다이아', emoji: '💎', min: 200000, color: '#45b0dd', color2: '#2a7fa8', soft: '#dcf2fb' },
    { key: 'tycoon',  name: '재벌',  emoji: '👑', min: 500000, color: '#d0553f', color2: '#a23a29', soft: '#fbe2db' }
  ];
  var SORTS = [
    { key: 'best', label: '최고 자산' },
    { key: 'cash', label: '보유 자산' },
    { key: 'rev',  label: '일 매출' }
  ];

  var M674 = {
    build: B,
    isOpen: false,
    sort: 'best',
    openedFrom: null,
    best: 0,          /* 현재 호텔 누적 최고 자산(고수위) */
    bestSlot: null,
    lastSaveHref: null,
    blobUrl: null,
    stats: { opens: 0, closes: 0, clicks: 0, backdropCloses: 0, escCloses: 0, xCloses: 0, introCloses: 0, copyOk: 0, copyFail: 0, saveClicks: 0, sortChanges: 0, draws: 0, errors: 0 },
    lastOpenAt: 0, lastCloseAt: 0, lastCloseBy: null, lastError: null
  };

  function nowMs() { return (typeof performance !== 'undefined' && performance.now) ? performance.now() : Date.now(); }
  function fmt(n) { var v = Math.round(Number(n) || 0); try { return v.toLocaleString('ko-KR'); } catch (e) { return String(v).replace(/\B(?=(\d{3})+(?!\d))/g, ','); } }
  function clampN(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function escH(s) { try { if (typeof esc === 'function') return esc(s); } catch (e) {} return String(s === null || s === undefined ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function pad2(n) { return (n < 10 ? '0' : '') + n; }

  /* ---------- 등급 계산 ---------- */
  function tierIndexFor(asset) {
    var a = Number(asset) || 0, i = 0;
    for (var k = 0; k < TIERS.length; k++) if (a >= TIERS[k].min) i = k;
    return i;
  }
  function tierProgress(asset) {
    var a = Math.max(0, Number(asset) || 0);
    var idx = tierIndexFor(a);
    var cur = TIERS[idx];
    var next = (idx + 1 < TIERS.length) ? TIERS[idx + 1] : null;
    if (!next) return { idx: idx, cur: cur, next: null, pct: 100, remain: 0 };
    var pct = clampN((a - cur.min) / (next.min - cur.min) * 100, 0, 100);
    return { idx: idx, cur: cur, next: next, pct: pct, remain: Math.max(0, next.min - a) };
  }
  function tierInfo(asset) {
    var tp = tierProgress(asset);
    return { key: tp.cur.key, name: tp.cur.name, emoji: tp.cur.emoji, min: tp.cur.min, idx: tp.idx,
      next: tp.next ? { key: tp.next.key, name: tp.next.name, emoji: tp.next.emoji, min: tp.next.min } : null,
      pct: Math.round(tp.pct * 10) / 10, remain: tp.remain };
  }

  /* ---------- 게임 상태 값 읽기 ---------- */
  function repToStars(rep) {
    rep = rep || {};
    var v = (Number(rep.clean) || 50) * 0.25 + (Number(rep.wait) || 50) * 0.15 + (Number(rep.grade) || 50) * 0.25 + (Number(rep.kind) || 50) * 0.15 + (Number(rep.price) || 50) * 0.20;
    return clampN(1 + 4 * v / 100, 1, 5);
  }
  function liveStars() {
    try { var s = (typeof repStars === 'function') ? repStars() : repToStars(G && G.rep); return Math.round(clampN(Number(s) || 3, 1, 5) * 10) / 10; }
    catch (e) { return 3; }
  }
  function revSum(rev) {
    var t = 0; if (!rev || typeof rev !== 'object') return 0;
    for (var k in rev) if (Object.prototype.hasOwnProperty.call(rev, k)) t += Number(rev[k]) || 0;
    return Math.round(t);
  }
  function dailyFrom(dayObj, lastReport, history) {
    var cur = revSum(dayObj && dayObj.rev);
    if (cur > 0) return { value: cur, label: 'today' };
    if (lastReport && Number(lastReport.revTotal) > 0) return { value: Math.round(Number(lastReport.revTotal)), label: 'recent' };
    var h = history || [];
    for (var i = h.length - 1; i >= 0; i--) {
      if (h[i] && Number(h[i].revTotal) > 0) return { value: Math.round(Number(h[i].revTotal)), label: 'recent' };
    }
    return { value: 0, label: 'today' };
  }
  function liveDaily() {
    try { return dailyFrom(G && G.daily, G && G.lastReport, G && G.history); } catch (e) { return { value: 0, label: 'today' }; }
  }
  function snapDaily(snap) {
    try { return dailyFrom(snap && snap.daily, snap && snap.lastReport, snap && snap.history); } catch (e) { return { value: 0, label: 'today' }; }
  }

  function activeSlotObj() { try { return (typeof m34ActiveSlot === 'function') ? m34ActiveSlot() : null; } catch (e) { return null; } }
  function activeSlotId() { var s = activeSlotObj(); return s ? s.id : null; }
  function ensureBestSlot() {
    var id = activeSlotId();
    if (id !== M674.bestSlot) { M674.bestSlot = id; M674.best = 0; }
  }
  function liveAsset() {
    try { ensureBestSlot(); return Math.max(0, Math.round(Number(G && G.cash) || 0)); } catch (e) { return 0; }
  }
  function liveBest() {
    try { ensureBestSlot(); return Math.max(Number(M674.best) || 0, liveAsset()); } catch (e) { return Number(M674.best) || 0; }
  }

  /* ---------- 스냅샷/복원 훅 (최고 자산 고수위 저장 · 구 세이브 안전) ---------- */
  try {
    var __m674PrevSnap = (typeof snapshot === 'function') ? snapshot : null;
    if (__m674PrevSnap && !__m674PrevSnap.__m674) {
      var __m674SnapWrap = function () {
        var s = __m674PrevSnap.apply(this, arguments);
        try { if (s) { s.m674 = { best: liveBest() }; } } catch (e0) {}
        return s;
      };
      __m674SnapWrap.__m674 = true;
      snapshot = __m674SnapWrap;
    }
    var __m674PrevRestore = (typeof restoreSnap === 'function') ? restoreSnap : null;
    if (__m674PrevRestore && !__m674PrevRestore.__m674) {
      var __m674RestoreWrap = function (snapArg) {
        var ok = __m674PrevRestore.apply(this, arguments);
        try {
          if (ok) {
            M674.bestSlot = activeSlotId();
            var b = 0;
            try { b = Number(snapArg && snapArg.m674 && snapArg.m674.best) || 0; } catch (eB) { b = 0; }
            M674.best = Math.max(b, Math.round(Number(snapArg && snapArg.cash) || 0), 0);
          }
        } catch (e1) {}
        return ok;
      };
      __m674RestoreWrap.__m674 = true;
      restoreSnap = __m674RestoreWrap;
    }
    /* 새 게임 시작 시 고수위 리셋 */
    try {
      if (typeof newGoshiwonGame === 'function' && !newGoshiwonGame.__m674) {
        var __m674PrevGoshi = newGoshiwonGame;
        var __m674GoshiWrap = function () { var r = __m674PrevGoshi.apply(this, arguments); try { M674.bestSlot = activeSlotId(); M674.best = liveAsset(); } catch (e) {} return r; };
        __m674GoshiWrap.__m674 = true;
        newGoshiwonGame = __m674GoshiWrap;
      }
    } catch (eG) {}
    try {
      if (typeof newGame === 'function' && !newGame.__m674) {
        var __m674PrevNew = newGame;
        var __m674NewWrap = function () { var r = __m674PrevNew.apply(this, arguments); try { M674.bestSlot = activeSlotId(); M674.best = liveAsset(); } catch (e) {} return r; };
        __m674NewWrap.__m674 = true;
        newGame = __m674NewWrap;
      }
    } catch (eN) {}
    try {
      if (typeof newEmptyGame === 'function' && !newEmptyGame.__m674) {
        var __m674PrevEmpty = newEmptyGame;
        var __m674EmptyWrap = function () { var r = __m674PrevEmpty.apply(this, arguments); try { M674.bestSlot = activeSlotId(); M674.best = liveAsset(); } catch (e) {} return r; };
        __m674EmptyWrap.__m674 = true;
        newEmptyGame = __m674EmptyWrap;
      }
    } catch (eE) {}
  } catch (eHook) {}

  /* ---------- 슬롯 목록 읽기 ---------- */
  function readSlotSnap(slot) {
    try {
      if (!slot || typeof m34ReadSlotBuf !== 'function') return null;
      if (slot.buf) { var r = m34ReadSlotBuf(slot.id, slot.buf); if (r && r.snap) return r.snap; }
      var other = (slot.buf === 'A') ? 'B' : 'A';
      var r2 = m34ReadSlotBuf(slot.id, other); if (r2 && r2.snap) return r2.snap;
    } catch (e) {}
    return null;
  }

  function slotRecords() {
    var out = [];
    try {
      if (typeof m34V4 === 'undefined' || !m34V4) { try { m34V4 = m34V4Load(); } catch (e0) {} }
      var alive = (typeof m34SlotsAlive === 'function') ? m34SlotsAlive() : [];
      var actId = (m34V4 && m34V4.activeId) || null;
      for (var i = 0; i < alive.length; i++) {
        var s = alive[i];
        var isActive = s.id === actId;
        var fresh = false; try { fresh = (typeof m34SlotIsFresh === 'function') ? !!m34SlotIsFresh(s) : false; } catch (eF) {}
        var rec = { id: s.id, name: s.name || '나의 호텔', active: isActive, fresh: fresh, cash: 0, best: 0, day: 1, stars: 3, rev: 0 };
        if (isActive) {
          rec.cash = liveAsset(); rec.best = liveBest();
          rec.day = Math.max(1, Math.round(Number(G && G.day) || 1));
          rec.stars = liveStars(); rec.rev = liveDaily().value;
        } else {
          var snap = readSlotSnap(s);
          if (snap) {
            rec.cash = Math.max(0, Math.round(Number(snap.cash) || 0));
            rec.best = Math.max(rec.cash, Math.round(Number(snap.m674 && snap.m674.best) || 0));
            rec.day = Math.max(1, Math.round(Number(snap.day) || 1));
            rec.stars = Math.round(clampN(repToStars(snap.rep), 1, 5) * 10) / 10;
            rec.rev = snapDaily(snap).value;
          } else {
            var sm = s.summary || {};
            rec.cash = Math.max(0, Math.round(Number(sm.cash) || 0));
            rec.best = rec.cash; rec.day = Math.max(1, Math.round(Number(sm.day) || 1));
          }
        }
        out.push(rec);
      }
    } catch (e) { M674.stats.errors++; M674.lastError = String(e && e.message || e); }
    return out;
  }

  function ranked(metric) {
    var key = metric || M674.sort || 'best';
    if (key !== 'best' && key !== 'cash' && key !== 'rev') key = 'best';
    var recs = slotRecords();
    recs.sort(function (a, b) {
      if (a.fresh !== b.fresh) return a.fresh ? 1 : -1;
      var d = (Number(b[key]) || 0) - (Number(a[key]) || 0);
      if (d !== 0) return d;
      var d2 = (Number(b.best) || 0) - (Number(a.best) || 0);
      if (d2 !== 0) return d2;
      return String(a.name).localeCompare(String(b.name));
    });
    return recs.slice(0, 10);
  }

  /* ---------- 인증 코드(체크섬) · 날짜 ---------- */
  function checksumFor(name, asset, day) {
    var str = String(name || '') + '|' + Math.round(Number(asset) || 0) + '|' + Math.round(Number(day) || 0);
    var h1 = 0x811c9dc5;
    for (var i = 0; i < str.length; i++) {
      h1 ^= str.charCodeAt(i);
      h1 = (h1 + ((h1 << 1) + (h1 << 4) + (h1 << 7) + (h1 << 8) + (h1 << 24))) >>> 0;
    }
    var h2 = 0x9e3779b9;
    for (var j = str.length - 1; j >= 0; j--) {
      h2 ^= str.charCodeAt(j);
      h2 = (typeof Math.imul === 'function') ? (Math.imul(h2, 0x85ebca6b) >>> 0) : ((h2 * 2654435761) >>> 0);
    }
    var v = ((h1 ^ (h2 >>> 13)) & 0xFFFF);
    return ('0000' + v.toString(16).toUpperCase()).slice(-4);
  }

  function dateKST() {
    try {
      var f = new Intl.DateTimeFormat('en-CA', { timeZone: 'Asia/Seoul', year: 'numeric', month: '2-digit', day: '2-digit' });
      var parts = f.formatToParts(new Date()); var y = '', m = '', d = '';
      for (var i = 0; i < parts.length; i++) {
        if (parts[i].type === 'year') y = parts[i].value;
        else if (parts[i].type === 'month') m = parts[i].value;
        else if (parts[i].type === 'day') d = parts[i].value;
      }
      if (y && m && d) return y + '.' + m + '.' + d;
    } catch (e) {}
    var t = new Date(Date.now() + 9 * 3600 * 1000);
    return t.getUTCFullYear() + '.' + pad2(t.getUTCMonth() + 1) + '.' + pad2(t.getUTCDate());
  }

  /* ---------- 현재 호텔 기록 ---------- */
  function record() {
    var s = activeSlotObj();
    var name = (s && s.name) ? String(s.name) : '나의 호텔';
    var asset = liveAsset();
    var best = liveBest();
    var day = Math.max(1, Math.round(Number(G && G.day) || 1));
    var stars = liveStars();
    var dl = liveDaily();
    var tp = tierProgress(best);
    return {
      name: name, asset: asset, best: best, day: day, stars: stars,
      rev: dl.value, revLabel: dl.label,
      tier: tp.cur, tierIdx: tp.idx, next: tp.next, remain: tp.remain, pct: tp.pct,
      code: checksumFor(name, best, day), date: dateKST()
    };
  }

  function sentence(rec) {
    rec = rec || record();
    return '🏆 [나홀로 호텔 키우기] \'' + rec.name + '\' ' + rec.tier.name + ' 등급! 자산 ' + fmt(rec.best) + '원 · 일 매출 ' + fmt(rec.rev) + '원 · ★' + rec.stars.toFixed(1) + ' (' + rec.day + '일차) #' + rec.code;
  }

  /* =====================================================================
   * CSS
   * ===================================================================== */
  function injectStyle() {
    try {
      if (document.getElementById(STYLE_ID)) return;
      var st = document.createElement('style'); st.id = STYLE_ID;
      st.textContent = '' +
        '#m34Intro .m34-intro-card{position:relative;}' +
        /* 타이틀 좌측 상단 칩 (DM소프트 왼쪽 · 기존 배치 무변화) */
        '#m674TitleBtn{position:absolute;top:14px;left:14px;z-index:3;display:inline-flex;align-items:center;justify-content:center;' +
        'height:24px;padding:0 9px;box-sizing:border-box;border-radius:999px;border:1px solid #e7c48f;' +
        'background:linear-gradient(180deg,#fffaf0,#fdeed4);color:#6b4a22;font-family:Pretendard,"Noto Sans KR",sans-serif;' +
        'font-size:10.5px;font-weight:800;line-height:1;letter-spacing:-.1px;white-space:nowrap;cursor:pointer;' +
        'box-shadow:0 1px 0 rgba(214,178,120,.55),inset 0 1px 0 rgba(255,255,255,.85);' +
        '-webkit-tap-highlight-color:transparent;touch-action:manipulation;}' +
        '#m674TitleBtn:active{transform:translateY(1px);}' +
        '@media (max-height:520px){#m674TitleBtn{top:10px;left:10px;height:22px;font-size:10px;padding:0 8px;}}' +
        /* 게임 안 상단 🏆 버튼 (타이틀에서는 숨김) */
        '#m674RankBtn{margin-left:auto;flex:0 0 auto;display:inline-flex;align-items:center;justify-content:center;gap:3px;' +
        'height:32px;min-width:46px;padding:0 8px;box-sizing:border-box;border-radius:999px;border:1px solid #e7c48f;' +
        'background:linear-gradient(180deg,#fffaf0,#fdeed4);color:#6b4a22;font-family:Pretendard,"Noto Sans KR",sans-serif;' +
        'font-size:11px;font-weight:800;line-height:1;white-space:nowrap;cursor:pointer;' +
        'box-shadow:0 1px 0 rgba(214,178,120,.55),inset 0 1px 0 rgba(255,255,255,.85);' +
        '-webkit-tap-highlight-color:transparent;touch-action:manipulation;}' +
        '#m674RankBtn:active{transform:translateY(1px);}' +
        '@media (max-height:520px){#m674RankBtn{height:24px;min-width:36px;font-size:10px;padding:0 6px;}}' +
        /* 모달 */
        '#m674RankModal{position:fixed;inset:0;z-index:10120;display:flex;align-items:center;justify-content:center;' +
        'padding:max(12px,env(safe-area-inset-top)) 12px max(12px,env(safe-area-inset-bottom));' +
        'font-family:Pretendard,"Noto Sans KR",sans-serif;box-sizing:border-box;}' +
        '#m674RankModal[hidden]{display:none!important;}' +
        '#m674RankModal .m674-dim{position:absolute;inset:0;background:rgba(46,30,16,.52);}' +
        '#m674RankModal .m674-card{position:relative;z-index:1;width:min(348px,100%);max-height:min(720px,88vh);' +
        'box-sizing:border-box;display:flex;flex-direction:column;gap:8px;padding:12px 12px 10px;border-radius:24px;' +
        'border:1.5px solid #e3c193;background:linear-gradient(180deg,#fffdf7,#fbf1de);' +
        'box-shadow:0 22px 50px rgba(40,24,10,.38),inset 0 1px 0 #fff;}' +
        '#m674RankModal .m674-head{flex:0 0 auto;display:flex;align-items:center;justify-content:space-between;gap:8px;}' +
        '#m674RankModal .m674-ttl{font-family:Jua,Pretendard,sans-serif;font-size:19px;line-height:1.15;color:#5a3a1c;letter-spacing:-.2px;}' +
        '#m674RankModal .m674-x{flex:0 0 auto;width:34px;height:34px;border-radius:50%;border:1.5px solid #e3c193;' +
        'background:#fffaf0;color:#8a6a44;font-family:inherit;font-size:13px;font-weight:900;line-height:1;' +
        'display:flex;align-items:center;justify-content:center;cursor:pointer;-webkit-tap-highlight-color:transparent;}' +
        '#m674RankModal .m674-x:active{transform:scale(.94);}' +
        '#m674RankModal .m674-body{flex:1 1 auto;min-height:0;overflow-y:auto;overscroll-behavior:contain;touch-action:pan-y;' +
        'display:flex;flex-direction:column;gap:8px;padding:1px 1px 2px;}' +
        '#m674RankModal .m674-sec{flex:0 0 auto;display:flex;flex-direction:column;gap:6px;padding:10px 10px 10px;' +
        'border-radius:16px;border:1.5px solid #eed9bb;background:#fffaf1;}' +
        '#m674RankModal .m674-sec-ttl{display:flex;align-items:center;justify-content:space-between;gap:6px;' +
        'font-size:12px;font-weight:900;color:#6b4a22;letter-spacing:-.1px;}' +
        '#m674RankModal .m674-sec-ttl small{font-size:9.5px;font-weight:700;color:#9a7f62;}' +
        /* ① 내 호텔 등급 */
        '#m674RankModal .m674-tier-top{display:flex;align-items:center;gap:8px;}' +
        '#m674RankModal .m674-tier-badge{flex:0 0 auto;display:inline-flex;align-items:center;gap:4px;height:34px;padding:0 11px;' +
        'border-radius:999px;background:linear-gradient(180deg,var(--tc),var(--tc2));color:#fff;font-weight:900;font-size:14px;' +
        'box-shadow:0 2px 6px rgba(80,50,20,.22),inset 0 1px 0 rgba(255,255,255,.45);white-space:nowrap;}' +
        '#m674RankModal .m674-tier-emoji{font-size:15px;line-height:1;}' +
        '#m674RankModal .m674-tier-hotel{flex:1;min-width:0;display:flex;flex-direction:column;line-height:1.2;}' +
        '#m674RankModal .m674-tier-hotel span{font-size:13px;font-weight:900;color:#4a2e16;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}' +
        '#m674RankModal .m674-tier-hotel small{font-size:9.5px;font-weight:700;color:#9a7f62;}' +
        '#m674RankModal .m674-tier-nums{display:flex;align-items:center;gap:5px;flex-wrap:wrap;font-size:10.5px;font-weight:700;color:#7a5a3a;}' +
        '#m674RankModal .m674-tier-nums b{color:#4a2e16;font-size:11.5px;font-weight:900;}' +
        '#m674RankModal .m674-tier-nums i{font-style:normal;color:#c8a878;}' +
        '#m674RankModal .m674-bar{width:100%;height:12px;border-radius:999px;background:#f0e2c8;border:1px solid #e3c193;overflow:hidden;}' +
        '#m674RankModal .m674-bar-fill{height:100%;border-radius:999px;min-width:2px;}' +
        '#m674RankModal .m674-tier-next{font-size:10.5px;font-weight:800;color:#7a5a3a;word-break:keep-all;}' +
        '#m674RankModal .m674-tier-next b{color:#c9583f;}' +
        '#m674RankModal .m674-ladder{display:flex;align-items:center;gap:3px;flex-wrap:wrap;}' +
        '#m674RankModal .m674-lad{display:inline-flex;align-items:center;gap:2px;height:20px;padding:0 5px;border-radius:999px;' +
        'border:1px solid #ead7b8;background:#fff;color:#9a8468;font-size:9px;font-weight:800;white-space:nowrap;}' +
        '#m674RankModal .m674-lad.on{border-color:var(--tc);background:var(--tc);color:#fff;}' +
        /* ② TOP 10 */
        '#m674RankModal .m674-sorts{display:flex;gap:4px;}' +
        '#m674RankModal .m674-sort{flex:1 1 0;min-width:0;height:30px;border-radius:10px;border:1.5px solid #e7c48f;background:#fffdf8;' +
        'color:#7a5a3a;font-family:inherit;font-size:10.5px;font-weight:800;cursor:pointer;white-space:nowrap;' +
        '-webkit-tap-highlight-color:transparent;}' +
        '#m674RankModal .m674-sort.on{background:linear-gradient(180deg,#f6a53a,#e8862a);border-color:#ffd28e;color:#fff;box-shadow:0 2px 0 #a85f12;}' +
        '#m674RankModal .m674-list{display:flex;flex-direction:column;gap:4px;}' +
        '#m674RankModal .m674-row{display:flex;align-items:center;gap:6px;padding:6px 7px;border-radius:12px;border:1.5px solid #f0e0c6;background:#fffdf8;}' +
        '#m674RankModal .m674-row.active{border-color:#e9a66f;background:linear-gradient(180deg,#fff5ec,#ffe9d6);box-shadow:0 2px 6px rgba(201,88,63,.12);}' +
        '#m674RankModal .m674-rank{flex:0 0 auto;width:24px;text-align:center;font-size:15px;font-weight:900;color:#9a7f62;line-height:1;}' +
        '#m674RankModal .m674-rank .m674-rank-num{font-size:12px;}' +
        '#m674RankModal .m674-row-main{flex:1;min-width:0;display:flex;flex-direction:column;gap:1px;}' +
        '#m674RankModal .m674-row-name{font-size:11.5px;font-weight:900;color:#4a2e16;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;display:flex;align-items:center;gap:4px;}' +
        '#m674RankModal .m674-now{flex:0 0 auto;font-size:8.5px;font-weight:800;color:#c9583f;background:#fff;border:1px solid rgba(201,88,63,.4);border-radius:999px;padding:1px 5px;line-height:1.3;}' +
        '#m674RankModal .m674-fresh{flex:0 0 auto;font-size:8.5px;font-weight:800;color:#4a7a3b;background:#f0f9ea;border:1px solid #b7dca5;border-radius:999px;padding:1px 5px;line-height:1.3;}' +
        '#m674RankModal .m674-row-sub{font-size:9.5px;font-weight:700;color:#9a7f62;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}' +
        '#m674RankModal .m674-row-val{flex:0 0 auto;text-align:right;font-size:12px;font-weight:900;color:#5a3a1c;line-height:1.15;white-space:nowrap;}' +
        '#m674RankModal .m674-row-val small{display:block;font-size:8.5px;font-weight:700;color:#9a7f62;}' +
        '#m674RankModal .m674-more-hint{font-size:10px;font-weight:800;color:#8a6a44;text-align:center;padding:6px 4px 2px;background:#fff7e8;border:1px dashed #e3c193;border-radius:10px;}' +
        /* ③ 인증 카드 */
        '#m674RankModal .m674-cert-preview{width:100%;display:flex;justify-content:center;}' +
        '#m674RankModal #m674CardCanvas{width:min(240px,100%);height:auto;aspect-ratio:1/1;border-radius:14px;border:1.5px solid #e3c193;' +
        'box-shadow:0 6px 16px rgba(80,50,20,.18);display:block;background:#fffaf0;}' +
        '#m674RankModal .m674-btns{display:flex;gap:6px;}' +
        '#m674RankModal .m674-btn{flex:1 1 0;min-width:0;min-height:42px;display:inline-flex;align-items:center;justify-content:center;gap:4px;' +
        'border-radius:12px;font-family:Jua,Pretendard,sans-serif;font-size:13px;letter-spacing:.2px;text-decoration:none;cursor:pointer;' +
        'box-sizing:border-box;-webkit-tap-highlight-color:transparent;white-space:nowrap;}' +
        '#m674RankModal .m674-btn-save{border:none;background:linear-gradient(180deg,#e2704f,#c9583f);color:#fff;box-shadow:0 3px 0 #a03f2b;}' +
        '#m674RankModal .m674-btn-save:active{transform:translateY(2px);box-shadow:0 1px 0 #a03f2b;}' +
        '#m674RankModal .m674-btn-copy{border:1.5px solid #e7c48f;background:linear-gradient(180deg,#fffaf0,#fdeed4);color:#6b4a22;' +
        'box-shadow:0 2px 0 rgba(214,178,120,.55),inset 0 1px 0 rgba(255,255,255,.85);}' +
        '#m674RankModal .m674-btn-copy:active{transform:translateY(1px);}' +
        '#m674RankModal .m674-copy-status{min-height:14px;font-size:10px;font-weight:800;color:#4a7a3b;text-align:center;word-break:keep-all;}' +
        '#m674RankModal .m674-copy-status.warn{color:#b4521c;}' +
        '#m674RankModal .m674-copy-fallback{width:100%;box-sizing:border-box;min-height:54px;resize:none;border-radius:10px;border:1.5px solid #e3c193;' +
        'background:#fffdf8;color:#5a3a1c;font-family:inherit;font-size:10px;font-weight:700;line-height:1.4;padding:6px 8px;}' +
        '#m674RankModal .m674-copy-fallback[hidden]{display:none!important;}' +
        /* M6.7.8 — 인증 카드 [문구 복사] 바로 아래 스토어 댓글 자랑 한 줄 안내 + 모달 하단 다음 업데이트 투표 진입 */
        '#m674RankModal .m674-store-cta{flex:0 0 auto;margin-top:-3px;text-align:center;font-size:10.5px;font-weight:800;color:#7a5a3a;line-height:1.35;word-break:keep-all;}' +
        '#m674RankModal .m674-vote-btn{flex:0 0 auto;width:100%;min-height:38px;border-radius:14px;border:1.5px solid #e7c48f;cursor:pointer;' +
        'background:linear-gradient(180deg,#fffaf0,#fdeed4);color:#6b4a22;font-family:Jua,Pretendard,sans-serif;font-size:13.5px;letter-spacing:.2px;' +
        'box-shadow:0 2px 0 rgba(214,178,120,.55),inset 0 1px 0 rgba(255,255,255,.85);-webkit-tap-highlight-color:transparent;}' +
        '#m674RankModal .m674-vote-btn:active{transform:translateY(1px);}' +
        '#m674RankModal .m674-close{flex:0 0 auto;width:100%;min-height:42px;border-radius:14px;border:none;cursor:pointer;' +
        'background:linear-gradient(180deg,#e2704f,#c9583f);color:#fff;font-family:Jua,Pretendard,sans-serif;font-size:15px;letter-spacing:.3px;' +
        'box-shadow:0 3px 0 #a03f2b;-webkit-tap-highlight-color:transparent;}' +
        '#m674RankModal .m674-close:active{transform:translateY(2px);box-shadow:0 1px 0 #a03f2b;}' +
        '@media (max-height:520px){#m674RankModal .m674-card{max-height:94vh;padding:10px 10px 8px;gap:6px;border-radius:20px;}' +
        '#m674RankModal .m674-ttl{font-size:16px;}#m674RankModal .m674-close{min-height:38px;font-size:13px;}#m674RankModal .m674-vote-btn{min-height:34px;font-size:12px;}}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { M674.stats.errors++; M674.lastError = String(e && e.message || e); }
  }

  /* =====================================================================
   * 진입 버튼 (타이틀 칩 + 게임 안 상단 버튼)
   * ===================================================================== */
  function bindOpen(el) {
    el.addEventListener('click', function (ev) {
      try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {}
      try { ev.stopImmediatePropagation && ev.stopImmediatePropagation(); } catch (eSI) {}
      M674.stats.clicks++;
      openRank();
    });
  }
  function ensureTitleBtn() {
    try {
      var ex = document.getElementById(TITLE_BTN_ID);
      if (ex) return ex;
      var card = document.querySelector('#m34Intro .m34-intro-card');
      if (!card) return null;
      var btn = document.createElement('button');
      btn.id = TITLE_BTN_ID; btn.type = 'button'; btn.className = 'm674-title-btn';
      btn.textContent = '🏆 랭킹/인증';
      btn.setAttribute('aria-haspopup', 'dialog');
      btn.setAttribute('aria-controls', MODAL_ID);
      btn.setAttribute('aria-label', '명예의 전당과 기록 인증 카드 열기');
      bindOpen(btn);
      card.appendChild(btn);
      return btn;
    } catch (e) { M674.stats.errors++; M674.lastError = String(e && e.message || e); return null; }
  }
  function ensureTopBtn() {
    try {
      var ex = document.getElementById(TOP_BTN_ID);
      if (ex) return ex;
      var host = document.querySelector('.topbar .toprow2') || document.querySelector('.topbar .toprow');
      if (!host) return null;
      var btn = document.createElement('button');
      btn.id = TOP_BTN_ID; btn.type = 'button'; btn.className = 'm674-rank-btn';
      btn.textContent = '🏆';
      btn.title = '명예의 전당 · 기록 인증 카드';
      btn.setAttribute('aria-haspopup', 'dialog');
      btn.setAttribute('aria-controls', MODAL_ID);
      btn.setAttribute('aria-label', '명예의 전당과 기록 인증 카드 열기');
      bindOpen(btn);
      host.appendChild(btn);
      return btn;
    } catch (e) { M674.stats.errors++; M674.lastError = String(e && e.message || e); return null; }
  }
  function introVisible() {
    try {
      var el = document.getElementById('m34Intro');
      if (!el) return false;
      if (el.hidden) return false;
      if (window.__HA_M34__ && typeof __HA_M34__.isIntroOpen === 'function') return !!__HA_M34__.isIntroOpen();
      return true;
    } catch (e) { return false; }
  }

  /* =====================================================================
   * 모달 마크업
   * ===================================================================== */
  function ensureModal() {
    try {
      var el = document.getElementById(MODAL_ID);
      if (el) return el;
      el = document.createElement('div');
      el.id = MODAL_ID; el.className = 'm674-modal'; el.hidden = true;
      el.setAttribute('role', 'dialog'); el.setAttribute('aria-modal', 'true');
      el.setAttribute('aria-label', '명예의 전당과 기록 인증 카드');
      el.innerHTML = '' +
        '<div class="m674-dim" id="m674RankDim" aria-hidden="true"></div>' +
        '<div class="m674-card" role="document">' +
          '<div class="m674-head">' +
            '<div class="m674-ttl">🏆 명예의 전당</div>' +
            '<button type="button" class="m674-x" id="m674RankX" aria-label="명예의 전당 닫기">✕</button>' +
          '</div>' +
          '<div class="m674-body" id="m674RankBody">' +
            '<section class="m674-sec" id="m674TierSec">' +
              '<div class="m674-sec-ttl"><span>① 내 호텔 등급</span><small>누적 최고 자산 기준</small></div>' +
              '<div id="m674TierBody"></div>' +
            '</section>' +
            '<section class="m674-sec" id="m674TopSec">' +
              '<div class="m674-sec-ttl"><span>② 내 호텔 슬롯 TOP 10</span><small>저장된 호텔</small></div>' +
              '<div class="m674-sorts" id="m674Sorts"></div>' +
              '<div class="m674-list" id="m674List"></div>' +
            '</section>' +
            '<section class="m674-sec" id="m674CertSec">' +
              '<div class="m674-sec-ttl"><span>③ 내 기록 인증 카드</span><small>1080×1080 PNG</small></div>' +
              '<div class="m674-cert-preview"><canvas id="' + CANVAS_ID + '" width="' + CARD_W + '" height="' + CARD_H + '"></canvas></div>' +
              '<div class="m674-btns">' +
                '<a id="m674SaveLink" class="m674-btn m674-btn-save" download="hotel-record.png" href="#" role="button">📸 이미지 저장</a>' +
                '<button id="m674CopyBtn" class="m674-btn m674-btn-copy" type="button">📋 문구 복사</button>' +
              '</div>' +
              '<div id="m674StoreCta" class="m674-store-cta"><span aria-hidden="true">💬</span> 스토어 댓글에 그대로 붙여넣어 자랑해 보세요!</div>' +
              '<div id="m674CopyStatus" class="m674-copy-status" aria-live="polite"></div>' +
              '<textarea id="m674CopyFallback" class="m674-copy-fallback" readonly hidden></textarea>' +
            '</section>' +
          '</div>' +
          '<button type="button" class="m674-vote-btn" id="m674VoteBtn">🗳️ 다음 업데이트 투표하기</button>' +
          '<button type="button" class="m674-close" id="m674RankClose">닫기</button>' +
        '</div>';
      document.body.appendChild(el);

      var x = document.getElementById('m674RankX');
      if (x) x.addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e2) {} closeRank('x'); });
      var cb = document.getElementById('m674RankClose');
      if (cb) cb.addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e3) {} closeRank('button'); });
      el.addEventListener('click', function (ev) {
        try { var t = ev.target; if (t === el || (t && t.id === 'm674RankDim')) closeRank('backdrop'); } catch (e4) {}
      });
      var sorts = document.getElementById('m674Sorts');
      if (sorts) sorts.addEventListener('click', function (ev) {
        try {
          var t = ev.target; var b = t && t.closest ? t.closest('[data-m674sort]') : null;
          if (!b) return;
          ev.preventDefault(); ev.stopPropagation();
          var k = b.getAttribute('data-m674sort') || 'best';
          if (M674.sort !== k) { M674.sort = k; M674.stats.sortChanges++; renderRank(); }
        } catch (e5) {}
      });
      var copyBtn = document.getElementById('m674CopyBtn');
      if (copyBtn) copyBtn.addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e6) {} doCopy(); });
      var voteBtn = document.getElementById('m674VoteBtn');
      if (voteBtn) voteBtn.addEventListener('click', function (ev) {
        try { ev.preventDefault(); ev.stopPropagation(); } catch (e8) {}
        M674.stats.voteClicks = (M674.stats.voteClicks || 0) + 1;
        try {
          if (window.__HA_M678__ && window.__HA_M678__.openVote) { closeRank('voteOpen'); window.__HA_M678__.openVote('rank'); }
        } catch (e9) {}
      });
      var saveLink = document.getElementById('m674SaveLink');
      if (saveLink) saveLink.addEventListener('click', function (ev) {
        try { ev.stopPropagation(); M674.stats.saveClicks++; if (!M674.lastSaveHref || M674.lastSaveHref === '#') { ev.preventDefault(); setCopyStatus('이미지를 다시 준비하고 있어요. 잠시 후 다시 눌러 주세요.', true); renderRank(); } } catch (e7) {}
      });
      return el;
    } catch (e) { M674.stats.errors++; M674.lastError = String(e && e.message || e); return null; }
  }

  /* =====================================================================
   * 모달 내용 렌더
   * ===================================================================== */
  function renderTierHtml(rec) {
    var tp = tierProgress(rec.best);
    var ladder = '';
    for (var i = 0; i < TIERS.length; i++) {
      var t = TIERS[i];
      ladder += '<span class="m674-lad' + (i === tp.idx ? ' on' : '') + '" style="--tc:' + t.color + '">' + t.emoji + ' ' + t.name + '</span>';
    }
    var nextTxt = tp.next
      ? ('다음 등급 ' + tp.next.emoji + ' ' + tp.next.name + '까지 <b>' + fmt(tp.remain) + '원</b> 남았어요')
      : '👑 최고 등급 재벌 달성!';
    return '' +
      '<div class="m674-tier-top">' +
        '<div class="m674-tier-badge" style="--tc:' + tp.cur.color + ';--tc2:' + tp.cur.color2 + ';--ts:' + tp.cur.soft + '">' +
          '<span class="m674-tier-emoji">' + tp.cur.emoji + '</span><span class="m674-tier-name">' + tp.cur.name + ' 등급</span>' +
        '</div>' +
        '<div class="m674-tier-hotel"><span>「' + escH(rec.name) + '」</span><small>누적 최고 자산 기준</small></div>' +
      '</div>' +
      '<div class="m674-tier-nums"><span>보유 자산 <b>' + fmt(rec.asset) + '원</b></span><i>·</i><span>최고 자산 <b>' + fmt(rec.best) + '원</b></span></div>' +
      '<div class="m674-bar" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="' + Math.round(tp.pct) + '">' +
        '<div class="m674-bar-fill" id="m674TierFill" style="width:' + tp.pct.toFixed(1) + '%;background:linear-gradient(90deg,' + tp.cur.color + ',' + tp.cur.color2 + ')"></div>' +
      '</div>' +
      '<div class="m674-tier-next" id="m674TierNext">' + nextTxt + '</div>' +
      '<div class="m674-ladder">' + ladder + '</div>';
  }

  function renderListHtml(metric) {
    var key = metric || M674.sort || 'best';
    var recs = ranked(key);
    var h = '';
    if (!recs.length) {
      h += '<div class="m674-more-hint">아직 저장된 호텔이 없어요. 새 호텔을 시작해 보세요!</div>';
      return h;
    }
    for (var i = 0; i < recs.length; i++) {
      var r = recs[i];
      var medal = (i === 0) ? '🥇' : (i === 1) ? '🥈' : (i === 2) ? '🥉' : ('<span class="m674-rank-num">' + (i + 1) + '</span>');
      var tp = tierProgress(r.fresh ? 0 : r.best);
      var val, vlab;
      if (key === 'cash') { val = fmt(r.cash) + '원'; vlab = '보유 자산'; }
      else if (key === 'rev') { val = fmt(r.rev) + '원'; vlab = '일 매출'; }
      else { val = fmt(r.best) + '원'; vlab = '최고 자산'; }
      h += '<div class="m674-row' + (r.active ? ' active' : '') + (r.fresh ? ' fresh' : '') + '" data-m674slot="' + escH(r.id) + '">' +
        '<div class="m674-rank">' + medal + '</div>' +
        '<div class="m674-row-main">' +
          '<div class="m674-row-name">' + escH(r.name) + (r.active ? '<span class="m674-now">사용 중</span>' : '') + (r.fresh ? '<span class="m674-fresh">새 호텔</span>' : '') + '</div>' +
          '<div class="m674-row-sub">' + tp.cur.emoji + ' ' + (r.fresh ? '시작 전' : tp.cur.name + ' 등급') + ' · ' + r.day + '일차 · ★' + r.stars.toFixed(1) + '</div>' +
        '</div>' +
        '<div class="m674-row-val">' + val + '<small>' + vlab + '</small></div>' +
      '</div>';
    }
    if (recs.length <= 1) h += '<div class="m674-more-hint" id="m674MoreHint">🏨 새 호텔을 만들어 기록을 겨뤄 보세요</div>';
    return h;
  }

  function renderSorts() {
    var h = '';
    for (var i = 0; i < SORTS.length; i++) {
      var s = SORTS[i];
      h += '<button type="button" class="m674-sort' + (M674.sort === s.key ? ' on' : '') + '" data-m674sort="' + s.key + '" aria-pressed="' + (M674.sort === s.key ? 'true' : 'false') + '">' + s.label + '</button>';
    }
    return h;
  }

  function setCopyStatus(msg, warn) {
    try {
      var el = document.getElementById('m674CopyStatus');
      if (!el) return;
      el.textContent = msg || '';
      el.className = 'm674-copy-status' + (warn ? ' warn' : '');
    } catch (e) {}
  }

  function renderRank() {
    try {
      var rec = record();
      var tierBody = document.getElementById('m674TierBody');
      if (tierBody) tierBody.innerHTML = renderTierHtml(rec);
      var sorts = document.getElementById('m674Sorts');
      if (sorts) sorts.innerHTML = renderSorts();
      var list = document.getElementById('m674List');
      if (list) list.innerHTML = renderListHtml(M674.sort);
      drawCard(rec);
      prepareSaveLink();
      var fb = document.getElementById('m674CopyFallback');
      if (fb) { fb.hidden = true; fb.value = ''; }
      setCopyStatus('', false);
      M674.stats.draws++;
      return rec;
    } catch (e) { M674.stats.errors++; M674.lastError = String(e && e.message || e); return null; }
  }

  /* =====================================================================
   * Canvas 2D 인증 카드 (1080×1080)
   * ===================================================================== */
  function rrect(c, x, y, w, h, r) {
    r = Math.min(r, w / 2, h / 2);
    c.beginPath();
    c.moveTo(x + r, y);
    c.arcTo(x + w, y, x + w, y + h, r);
    c.arcTo(x + w, y + h, x, y + h, r);
    c.arcTo(x, y + h, x, y, r);
    c.arcTo(x, y, x + w, y, r);
    c.closePath();
  }
  function fitFont(c, text, weight, size, family, maxW) {
    var s = size;
    while (s > 18) {
      c.font = weight + ' ' + s + 'px ' + family;
      if (c.measureText(text).width <= maxW) break;
      s -= 2;
    }
    c.font = weight + ' ' + s + 'px ' + family;
    return s;
  }

  function drawCard(rec) {
    var cv = document.getElementById(CANVAS_ID);
    if (!cv) return null;
    var W = CARD_W, H = CARD_H;
    if (cv.width !== W) cv.width = W;
    if (cv.height !== H) cv.height = H;
    var c = cv.getContext('2d');
    if (!c) return null;
    try { c.setTransform(1, 0, 0, 1, 0, 0); } catch (e0) {}
    c.clearRect(0, 0, W, H);
    var SANS = 'Pretendard, "Noto Sans KR", sans-serif';
    var TITLE = 'Jua, Pretendard, "Noto Sans KR", sans-serif';

    /* 배경 (크림 → 골드) */
    var bg = c.createLinearGradient(0, 0, 0, H);
    bg.addColorStop(0, '#fffbf2'); bg.addColorStop(0.5, '#fdf4e0'); bg.addColorStop(1, '#f5e2bc');
    c.fillStyle = bg; c.fillRect(0, 0, W, H);
    /* 은은한 골드 원 장식 */
    c.save(); c.globalAlpha = 0.13; c.fillStyle = '#e6b764';
    c.beginPath(); c.arc(980, 60, 280, 0, Math.PI * 2); c.fill();
    c.beginPath(); c.arc(70, 1030, 250, 0, Math.PI * 2); c.fill();
    c.restore();
    /* 우드 프레임 + 골드 라인 */
    c.lineWidth = 28; c.strokeStyle = '#9a6636'; rrect(c, 24, 24, W - 48, H - 48, 60); c.stroke();
    c.lineWidth = 8; c.strokeStyle = '#e2b25c'; rrect(c, 56, 56, W - 112, H - 112, 42); c.stroke();

    c.textAlign = 'center'; c.textBaseline = 'middle';

    /* 상단: 나홀로 호텔 키우기 · DM소프트 */
    c.fillStyle = '#8a6a44'; c.font = '700 34px ' + SANS;
    c.fillText('나홀로 호텔 키우기 · DM소프트', W / 2, 122);
    c.strokeStyle = '#d8b06a'; c.lineWidth = 3;
    c.beginPath(); c.moveTo(W / 2 - 180, 160); c.lineTo(W / 2 + 180, 160); c.stroke();

    /* 호텔명 */
    var nm = String(rec.name || '나의 호텔');
    fitFont(c, nm, '800', 82, TITLE, 860);
    c.fillStyle = '#4a2e16';
    c.fillText(nm, W / 2, 250);

    /* 등급 배지 */
    var t = rec.tier;
    var bw = 400, bh = 96, bx = (W - bw) / 2, by = 322;
    var tg = c.createLinearGradient(0, by, 0, by + bh);
    tg.addColorStop(0, t.color); tg.addColorStop(1, t.color2);
    c.fillStyle = tg; rrect(c, bx, by, bw, bh, 48); c.fill();
    c.lineWidth = 5; c.strokeStyle = '#fff7e6'; rrect(c, bx, by, bw, bh, 48); c.stroke();
    c.fillStyle = '#ffffff'; c.font = '800 46px ' + TITLE;
    c.fillText('★ ' + t.name + ' 등급 ★', W / 2, by + bh / 2 + 2);

    /* 2×2 스탯 박스 */
    var boxes = [
      ['보유 자산', fmt(rec.asset) + '원'],
      ['최고 자산', fmt(rec.best) + '원'],
      [rec.revLabel === 'recent' ? '최근 일 매출' : '오늘의 매출', fmt(rec.rev) + '원'],
      ['평점 · 일차', '★ ' + rec.stars.toFixed(1) + ' · ' + rec.day + '일차']
    ];
    var bwid = 430, bhei = 150, gx = 90, gy = 462, gapx = 40, gapy = 26;
    for (var i = 0; i < 4; i++) {
      var col = i % 2, row = (i - col) / 2;
      var x = gx + col * (bwid + gapx), y = gy + row * (bhei + gapy);
      c.fillStyle = 'rgba(255,255,255,0.80)'; rrect(c, x, y, bwid, bhei, 28); c.fill();
      c.lineWidth = 3; c.strokeStyle = '#e7c48f'; rrect(c, x, y, bwid, bhei, 28); c.stroke();
      c.fillStyle = '#9a7f62'; c.font = '700 29px ' + SANS;
      c.fillText(boxes[i][0], x + bwid / 2, y + 42);
      fitFont(c, boxes[i][1], '800', 50, SANS, bwid - 44);
      c.fillStyle = '#5a3a1c';
      c.fillText(boxes[i][1], x + bwid / 2, y + 101);
    }

    /* 날짜 */
    c.fillStyle = '#8a6a44'; c.font = '700 30px ' + SANS;
    c.fillText(rec.date + ' 기준', W / 2, 832);

    /* 구분선 */
    c.strokeStyle = '#d8b06a'; c.lineWidth = 3;
    c.beginPath(); c.moveTo(W / 2 - 250, 874); c.lineTo(W / 2 + 250, 874); c.stroke();

    /* 체크섬 인증 코드 */
    c.fillStyle = '#7a4a1c'; c.font = '800 46px ' + SANS;
    c.fillText('인증 코드  #' + rec.code, W / 2, 926);
    /* 하단 문구 */
    c.fillStyle = '#8a6a44'; c.font = '700 32px ' + SANS;
    c.fillText('피클 미니앱 스토어에서 무료 플레이', W / 2, 990);

    return cv;
  }

  function prepareSaveLink() {
    try {
      var cv = document.getElementById(CANVAS_ID);
      var link = document.getElementById('m674SaveLink');
      if (!cv || !link) return;
      var setHref = function (href) {
        try {
          if (M674.blobUrl && M674.blobUrl !== href && typeof URL !== 'undefined' && URL.revokeObjectURL) { try { URL.revokeObjectURL(M674.blobUrl); } catch (eR) {} }
          M674.blobUrl = (href && href.indexOf('blob:') === 0) ? href : M674.blobUrl;
          M674.lastSaveHref = href;
          link.setAttribute('href', href);
          link.setAttribute('download', 'hotel-record.png');
        } catch (eS) { M674.stats.errors++; }
      };
      if (cv.toBlob) {
        cv.toBlob(function (blob) {
          try {
            if (blob && typeof URL !== 'undefined' && URL.createObjectURL) setHref(URL.createObjectURL(blob));
            else setHref(cv.toDataURL('image/png'));
          } catch (eB) { try { setHref(cv.toDataURL('image/png')); } catch (eD) {} }
        }, 'image/png');
      } else {
        setHref(cv.toDataURL('image/png'));
      }
    } catch (e) { M674.stats.errors++; M674.lastError = String(e && e.message || e); }
  }

  /* =====================================================================
   * 문구 복사 (클립보드 → 실패 시 선택 가능한 textarea fallback)
   * ===================================================================== */
  function showCopyFallback(text, msg) {
    try {
      var fb = document.getElementById('m674CopyFallback');
      if (fb) { fb.hidden = false; fb.value = text; try { fb.focus(); fb.select(); } catch (eS) {} }
      setCopyStatus(msg || '복사가 안 되면 아래 문구를 길게 눌러 선택해 복사해 주세요.', true);
    } catch (e) {}
  }
  function doCopy() {
    var rec = record();
    var txt = sentence(rec);
    try {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(txt).then(function () {
          M674.stats.copyOk++;
          setCopyStatus('복사 완료! 스토어 댓글에 붙여넣어 보세요', false);
        }, function () {
          /* execCommand 재시도 → 실패 시 fallback textarea */
          var ok = false;
          try {
            var ta = document.createElement('textarea');
            ta.value = txt; ta.setAttribute('readonly', '');
            ta.style.position = 'fixed'; ta.style.left = '-9999px'; ta.style.top = '0';
            document.body.appendChild(ta); ta.select();
            ok = document.execCommand && document.execCommand('copy');
            document.body.removeChild(ta);
          } catch (eT) { ok = false; }
          if (ok) { M674.stats.copyOk++; setCopyStatus('복사 완료! 스토어 댓글에 붙여넣어 보세요', false); }
          else { M674.stats.copyFail++; showCopyFallback(txt, '복사가 안 되면 아래 문구를 길게 눌러 선택해 복사해 주세요.'); }
        });
        return true;
      }
    } catch (e0) {}
    var ok2 = false;
    try {
      var ta2 = document.createElement('textarea');
      ta2.value = txt; ta2.setAttribute('readonly', '');
      ta2.style.position = 'fixed'; ta2.style.left = '-9999px'; ta2.style.top = '0';
      document.body.appendChild(ta2); ta2.select();
      ok2 = document.execCommand && document.execCommand('copy');
      document.body.removeChild(ta2);
    } catch (e1) { ok2 = false; }
    if (ok2) { M674.stats.copyOk++; setCopyStatus('복사 완료! 스토어 댓글에 붙여넣어 보세요', false); }
    else { M674.stats.copyFail++; showCopyFallback(txt, '복사가 안 되면 아래 문구를 길게 눌러 선택해 복사해 주세요.'); }
    return false;
  }

  /* =====================================================================
   * 열기 / 닫기
   * ===================================================================== */
  function openRank() {
    try {
      injectStyle();
      var modal = ensureModal();
      if (!modal) return false;
      /* 다른 공지 팝업이 열려 있으면 정리 */
      try { if (window.__HA_M673__ && __HA_M673__.isOpen && __HA_M673__.isOpen()) __HA_M673__.close('m674'); } catch (eC) {}
      M674.openedFrom = introVisible() ? 'title' : 'game';
      if (!M674.isOpen) M674.stats.opens++;
      M674.isOpen = true;
      modal.hidden = false;
      M674.lastOpenAt = nowMs();
      renderRank();
      try { var body = document.getElementById('m674RankBody'); if (body) body.scrollTop = 0; } catch (eS) {}
      return true;
    } catch (e) { M674.stats.errors++; M674.lastError = String(e && e.message || e); return false; }
  }

  function closeRank(by) {
    try {
      var modal = document.getElementById(MODAL_ID);
      if (!modal || modal.hidden) { M674.isOpen = false; return false; }
      modal.hidden = true;
      M674.isOpen = false;
      M674.stats.closes++;
      if (by === 'backdrop') M674.stats.backdropCloses++;
      else if (by === 'escape') M674.stats.escCloses++;
      else if (by === 'x') M674.stats.xCloses++;
      else if (by === 'introHidden') M674.stats.introCloses++;
      M674.lastCloseBy = by || 'api';
      M674.lastCloseAt = nowMs();
      return true;
    } catch (e) { M674.stats.errors++; return false; }
  }

  /* ---------- Escape ---------- */
  try {
    document.addEventListener('keydown', function (e) {
      if (!M674.isOpen || !e) return;
      var k = e.key || e.code;
      if (k === 'Escape' || k === 'Esc' || k === 27) {
        try { e.preventDefault(); e.stopPropagation(); } catch (e0) {}
        closeRank('escape');
      }
    }, true);
  } catch (eK) {}

  /* ---------- 주기 점검: 버튼 유지 · 타이틀 닫힘 시 자동 닫힘 · 게임 안 버튼 표시 제어 ---------- */
  function tick() {
    try {
      if (!document.getElementById(TITLE_BTN_ID)) ensureTitleBtn();
      var tb = document.getElementById(TOP_BTN_ID);
      if (!tb) tb = ensureTopBtn();
      if (tb) {
        var showTop = !introVisible();
        var cur = tb.style.display;
        if (showTop) { if (cur === 'none') tb.style.display = ''; }
        else { if (cur !== 'none') tb.style.display = 'none'; }
      }
      if (M674.isOpen && M674.openedFrom === 'title' && !introVisible()) closeRank('introHidden');
    } catch (e) { M674.stats.errors++; }
  }

  function boot() {
    if (boot._done) return; boot._done = true;
    try { injectStyle(); } catch (e0) {}
    try { ensureTitleBtn(); } catch (e1) {}
    try { ensureModal(); } catch (e2) {}
    try { tick(); } catch (e3) {}
    try { setInterval(tick, 300); } catch (e4) {}
  }
  try {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
    else boot();
  } catch (eB) {}
  try { setTimeout(boot, 120); } catch (eB2) {}

  /* =====================================================================
   * 공개 API (QA·진단용)
   * ===================================================================== */
  window.__HA_M674__ = {
    build: B,
    open: function () { return openRank(); },
    close: function (by) { return closeRank(by || 'api'); },
    isOpen: function () { return !!M674.isOpen; },
    tiers: function () { return JSON.parse(JSON.stringify(TIERS)); },
    tierOf: function (asset) { return tierInfo(asset); },
    checksumFor: function (name, asset, day) { return checksumFor(name, asset, day); },
    slots: function () { return slotRecords(); },
    ranked: function (metric) { return ranked(metric); },
    record: function () { return JSON.parse(JSON.stringify(record())); },
    sentence: function () { return sentence(record()); },
    cardDataUrl: function () { try { var cv = document.getElementById(CANVAS_ID); return cv ? cv.toDataURL('image/png') : null; } catch (e) { return null; } },
    cardSize: function () { try { var cv = document.getElementById(CANVAS_ID); return cv ? { w: cv.width, h: cv.height } : null; } catch (e) { return null; } },
    saveHref: function () { return M674.lastSaveHref; },
    drawCard: function () { try { return !!drawCard(record()); } catch (e) { return false; } },
    copy: function () { return doCopy(); },
    setSort: function (k) { if (k === 'best' || k === 'cash' || k === 'rev') { M674.sort = k; if (M674.isOpen) renderRank(); return true; } return false; },
    best: function () { return liveBest(); },
    stats: function () { return JSON.parse(JSON.stringify(M674.stats)); },
    resetStats: function () { for (var k in M674.stats) M674.stats[k] = 0; M674.lastCloseBy = null; M674.lastError = null; return true; },
    lastCloseBy: function () { return M674.lastCloseBy; },
    lastError: function () { return M674.lastError; },
    _M: M674
  };
})();
