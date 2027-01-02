/* =========================================================================
 * M6.7.8 — 💬 댓글·한줄평 유도 3종 세트 (동명님 #18739 · #18744 · #18756)
 *   ① 기분 좋을 때 딱 1번 — 슬림 미니 카드 (가운데 화면을 덮는 모달 아님 · 딤/블러 0)
 *      · 2층 해금 / 5층 완공 순간 → 층 해금 축하 모달이 닫힌 뒤 게임 화면 '하단 여백(독 바로 위)'에
 *        좌우 10px 슬림 카드가 조용히 올라온다 · 자동 닫힘 7초 · 작은 ✕ · [다시 안 보기] · [🗳️ 투표하기]
 *      · "🎉 2층 오픈 축하해요!" / "🎉 5층 완공 축하해요!"
 *        + "재밌게 키우고 계시면 피클 스토어 댓글에 응원 한 줄만 남겨 주세요. 다음 업데이트에 큰 힘이 돼요!"
 *      · 별점 요구·보상 조건 0 · 2층 해금 또는 5층 완공 중 딱 1회만 (한 번 보거나 닫으면 반복 노출 0)
 *      · 다른 모달이 열려 있으면 그 위에 띄우지 않는다 (모달이 닫힌 뒤에만 · 3분 지나면 조용히 접음)
 *   ② 다음 업데이트 투표 (1/2/3)
 *      · 여는 곳: 🏆 랭킹/인증 모달 하단 [🗳️ 다음 업데이트 투표하기] · 슬림 카드 [🗳️ 투표하기] 뿐
 *        (타이틀·인게임 메인 화면에 새 버튼/배너 0 — 평소 화면 100% 깔끔)
 *      · "다음 업데이트, 어떤 걸 먼저 볼까요?"
 *          1. 🧖 카피바라 온천   2. 🐧 펭귄 젤라또   3. 🐱 고양이 북카페
 *      · 하나를 탭 → 클립보드 원터치 복사("1번 카피바라 온천") + 토스트
 *        "1번 카피바라 온천 투표! 피클 스토어 댓글에 '1'만 톡 남겨 주세요!" + 선택 상태 하이라이트
 *   ③ 저장: 새 키 ha_m678_review 1개만 (기존 ha_* 저장값 이름·크기 무접촉)
 *      · { v:1, shown:1, shownKind:'f1'|'f4', shownAt, never:0|1, vote:1|2|3, voteAt, voteCopiedAt }
 * ========================================================================= */
(function () {
  'use strict';
  if (typeof window === 'undefined' || typeof document === 'undefined') return;

  var B = 'M6.7.15';
  var KEY = 'ha_m678_review';
  var CARD_ID = 'm678ReviewCard';
  var TOAST_ID = 'm678Toast';
  var VOTE_ID = 'm678VoteModal';
  var STYLE_ID = 'm678Style';
  var AUTO_MS = 7000;          /* 슬림 카드 자동 닫힘 7초 */
  var PENDING_TTL_MS = 180000; /* 2층/5층 순간이 모달에 가려졌을 때 기다려 주는 최대 3분 */
  var TOAST_MS = 2600;
  var Q_TEXT = '다음 업데이트, 어떤 걸 먼저 볼까요?';
  var BODY_TEXT = '재밌게 키우고 계시면 피클 스토어 댓글에 응원 한 줄만 남겨 주세요. 다음 업데이트에 큰 힘이 돼요!';
  var TITLE_2F = '🎉 2층 오픈 축하해요!';
  var TITLE_5F = '🎉 5층 완공 축하해요!';
  var OPTIONS = [
    { n: 1, emoji: '🧖', name: '카피바라 온천', label: '1. 🧖 카피바라 온천' },
    { n: 2, emoji: '🐧', name: '펭귄 젤라또', label: '2. 🐧 펭귄 젤라또' },
    { n: 3, emoji: '🐱', name: '고양이 북카페', label: '3. 🐱 고양이 북카페' }
  ];
  /* 화면을 덮는(딤이 있는) 다른 모달들 — 이 중 하나라도 열려 있으면 슬림 카드를 띄우지 않는다 */
  var MODAL_SELS = ['#m61FloorModal', '#m673NotesModal', '#m674RankModal', '#m674AttModal', '#m674AttConfirm',
    '#m664PreviewModal', '#m678VoteModal', '#modalBg', '#itemSheetBg', '#m34Monthly', '#m34Idea',
    '#m49Opening', '#m49Reaction', '#haDiagModal', '#m602SwapBar', '#m6713HelpModal'];

  var M678 = {
    build: B,
    cardOpen: false,
    cardKind: null,
    voteOpen: false,
    vote: null,
    voteFrom: null,
    lastVote: null,
    lastCloseBy: null,
    lastError: null,
    shownAt: 0,
    stats: { pendingSet: 0, shows: 0, closes: 0, autos: 0, xs: 0, nevers: 0, votesOpen: 0, voteClicks: 0, voteCopyOk: 0, voteCopyFail: 0, errors: 0 }
  };
  var prev = null;
  var pending = null;
  var _autoT = null;
  var _toastT = null;

  function nowMs() { return (typeof performance !== 'undefined' && performance.now) ? performance.now() : Date.now(); }
  function $(id) { try { return document.getElementById(id); } catch (e) { return null; } }

  /* ---------- 저장 (새 키 ha_m678_review 1개만) ---------- */
  function readState() {
    try { var r = localStorage.getItem(KEY); var o = r ? JSON.parse(r) : null; if (o && typeof o === 'object') return o; } catch (e) {}
    return {};
  }
  function writeState(o) {
    try { o = o || {}; o.v = 1; localStorage.setItem(KEY, JSON.stringify(o)); return true; } catch (e) { M678.stats.errors++; return false; }
  }
  function oneShotDone() {
    var st = readState();
    return !!(Number(st.shown) || Number(st.never));
  }

  /* ---------- 화면 상태 ---------- */
  function introVisible() {
    try {
      var el = $('m34Intro');
      if (!el) return false;
      if (el.hidden) return false;
      if (window.__HA_M34__ && typeof __HA_M34__.isIntroOpen === 'function') return !!__HA_M34__.isIntroOpen();
      return true;
    } catch (e) { return false; }
  }
  function elVisible(el) {
    try {
      if (!el || el.hidden) return false;
      var cs = getComputedStyle(el);
      if (!cs || cs.display === 'none' || cs.visibility === 'hidden' || cs.pointerEvents === 'none') return false;
      if (Number(cs.opacity) < 0.05) return false;
      var r = el.getBoundingClientRect();
      return r.width > 8 && r.height > 8;
    } catch (e) { return false; }
  }
  function anyModalOpen() {
    try {
      if (introVisible()) return true;
      for (var i = 0; i < MODAL_SELS.length; i++) {
        var el = document.querySelector(MODAL_SELS[i]);
        if (el && elVisible(el)) return true;
      }
    } catch (e) { M678.stats.errors++; M678.lastError = String(e && e.message || e); }
    return false;
  }
  function floorUnlocked(f) {
    try {
      if (!window.__HA_M61__ || typeof window.__HA_M61__.floor !== 'function') return null;
      var fi = window.__HA_M61__.floor(f);
      return fi ? !!fi.unlocked : null;
    } catch (e) { return null; }
  }

  /* =====================================================================
   * CSS — 크림/우드 톤 (m673·m674 와 같은 결) · 트랜지션/애니메이션 0 (즉시 표시)
   * ===================================================================== */
  function injectStyle() {
    try {
      if ($(STYLE_ID)) return;
      var st = document.createElement('style'); st.id = STYLE_ID;
      st.textContent = '' +
        /* ① 슬림 미니 카드 — 화면 하단 여백(독 바로 위) · 좌우 10px · 가운데 캔버스/딤 없음 */
        '#m678ReviewCard{position:fixed;left:10px;right:10px;bottom:88px;z-index:46;box-sizing:border-box;' +
        'padding:8px 30px 7px 12px;border-radius:16px;border:1.5px solid #e3c193;' +
        'background:linear-gradient(180deg,#fffdf7,#fbf1de);color:#5a3a1c;' +
        'font-family:Pretendard,"Noto Sans KR",sans-serif;text-align:left;' +
        'box-shadow:0 8px 20px rgba(40,24,10,.22),inset 0 1px 0 #fff;' +
        '-webkit-tap-highlight-color:transparent;touch-action:manipulation;}' +
        '#m678ReviewCard[hidden]{display:none!important;}' +
        '#m678ReviewCard .m678-ttl{font-family:Jua,Pretendard,sans-serif;font-size:12.5px;line-height:1.25;color:#5a3a1c;letter-spacing:-.1px;' +
        'padding-right:2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}' +
        '#m678ReviewCard .m678-body-txt{margin-top:2px;font-size:10px;line-height:1.42;font-weight:700;color:#6b4a22;word-break:keep-all;}' +
        '#m678ReviewCard .m678-acts{display:flex;align-items:center;justify-content:flex-end;gap:6px;margin-top:5px;}' +
        '#m678ReviewCard .m678-link{display:inline-flex;align-items:center;justify-content:center;height:24px;padding:0 9px;box-sizing:border-box;' +
        'border-radius:999px;border:1px solid #e7c48f;background:#fffaf0;color:#7a5a3a;font-family:inherit;font-size:10px;font-weight:800;' +
        'line-height:1;white-space:nowrap;cursor:pointer;-webkit-tap-highlight-color:transparent;}' +
        '#m678ReviewCard .m678-link:active{transform:translateY(1px);}' +
        '#m678ReviewCard .m678-link-vote{border-color:#ffd28e;background:linear-gradient(180deg,#f6a53a,#e8862a);color:#fff;font-weight:900;' +
        'box-shadow:0 1px 0 #a85f12;}' +
        '#m678ReviewCard .m678-x{position:absolute;top:2px;right:2px;width:28px;height:28px;padding:0;border:none;border-radius:50%;' +
        'background:transparent;color:#9a7f62;font-family:inherit;font-size:12px;font-weight:900;line-height:1;cursor:pointer;' +
        'display:flex;align-items:center;justify-content:center;-webkit-tap-highlight-color:transparent;}' +
        '#m678ReviewCard .m678-x:active{background:#f3e2c8;}' +
        /* ② 다음 업데이트 투표 모달 (랭킹/인증 모달 하단 · 슬림 카드 [투표하기] 로만 열림) */
        '#m678VoteModal{position:fixed;inset:0;z-index:10130;display:flex;align-items:center;justify-content:center;' +
        'padding:max(12px,env(safe-area-inset-top)) 14px max(12px,env(safe-area-inset-bottom));' +
        'font-family:Pretendard,"Noto Sans KR",sans-serif;box-sizing:border-box;}' +
        '#m678VoteModal[hidden]{display:none!important;}' +
        '#m678VoteModal .m678v-dim{position:absolute;inset:0;background:rgba(46,30,16,.52);}' +
        '#m678VoteModal .m678v-card{position:relative;z-index:1;width:min(342px,100%);max-height:min(640px,88vh);box-sizing:border-box;' +
        'display:flex;flex-direction:column;gap:8px;padding:14px 14px 12px;border-radius:24px;border:1.5px solid #e3c193;' +
        'background:linear-gradient(180deg,#fffdf7,#fbf1de);box-shadow:0 22px 50px rgba(40,24,10,.38),inset 0 1px 0 #fff;}' +
        '#m678VoteModal .m678v-head{display:flex;align-items:center;justify-content:space-between;gap:8px;}' +
        '#m678VoteModal .m678v-ttl{font-family:Jua,Pretendard,sans-serif;font-size:18px;line-height:1.15;color:#5a3a1c;letter-spacing:-.2px;}' +
        '#m678VoteModal .m678v-x{flex:0 0 auto;width:34px;height:34px;border-radius:50%;border:1.5px solid #e3c193;background:#fffaf0;' +
        'color:#8a6a44;font-family:inherit;font-size:13px;font-weight:900;line-height:1;display:flex;align-items:center;justify-content:center;' +
        'cursor:pointer;-webkit-tap-highlight-color:transparent;}' +
        '#m678VoteModal .m678v-x:active{transform:scale(.94);}' +
        '#m678VoteModal .m678v-q{font-size:13.5px;font-weight:900;color:#4a2e16;line-height:1.35;word-break:keep-all;padding:0 2px;}' +
        '#m678VoteModal .m678v-opts{display:flex;flex-direction:column;gap:7px;}' +
        '#m678VoteModal .m678v-opt{width:100%;min-height:46px;display:flex;align-items:center;justify-content:flex-start;padding:0 14px;box-sizing:border-box;' +
        'border-radius:14px;border:1.5px solid #e7c48f;background:linear-gradient(180deg,#fffdf8,#fff7e8);color:#5a3a1c;font-family:Jua,Pretendard,sans-serif;' +
        'font-size:15px;letter-spacing:.1px;cursor:pointer;text-align:left;box-shadow:0 2px 0 rgba(214,178,120,.45),inset 0 1px 0 #fff;' +
        '-webkit-tap-highlight-color:transparent;}' +
        '#m678VoteModal .m678v-opt:active{transform:translateY(1px);}' +
        '#m678VoteModal .m678v-opt.on{border-color:#e98a3c;background:linear-gradient(180deg,#ffe7c4,#ffd79f);color:#4a2e16;' +
        'box-shadow:0 2px 0 #c9792c,inset 0 1px 0 #fff;}' +
        '#m678VoteModal .m678v-opt.on:after{content:"✓";margin-left:auto;font-size:15px;font-weight:900;color:#c9583f;}' +
        '#m678VoteModal .m678v-status{min-height:16px;font-size:11px;font-weight:800;line-height:1.4;color:#4a7a3b;text-align:center;word-break:keep-all;}' +
        '#m678VoteModal .m678v-status.warn{color:#b4521c;}' +
        '#m678VoteModal .m678v-hint{font-size:10px;font-weight:700;color:#9a7f62;text-align:center;line-height:1.4;word-break:keep-all;}' +
        '#m678VoteModal .m678v-close{width:100%;min-height:46px;border-radius:14px;border:none;cursor:pointer;' +
        'background:linear-gradient(180deg,#e2704f,#c9583f);color:#fff;font-family:Jua,Pretendard,sans-serif;font-size:16px;letter-spacing:.3px;' +
        'box-shadow:0 3px 0 #a03f2b;-webkit-tap-highlight-color:transparent;}' +
        '#m678VoteModal .m678v-close:active{transform:translateY(2px);box-shadow:0 1px 0 #a03f2b;}' +
        '@media (max-height:520px){#m678VoteModal .m678v-card{padding:10px 10px 8px;gap:6px;border-radius:20px;}' +
        '#m678VoteModal .m678v-ttl{font-size:16px;}#m678VoteModal .m678v-opt{min-height:40px;font-size:13.5px;}#m678VoteModal .m678v-close{min-height:40px;font-size:14px;}}' +
        /* 우하단/하단 짧은 확인 토스트 (복사 완료 안내) */
        '#m678Toast{position:fixed;left:50%;bottom:96px;transform:translateX(-50%);z-index:10190;max-width:calc(100% - 28px);' +
        'box-sizing:border-box;padding:8px 13px;border-radius:999px;border:1.5px solid #e3c193;background:linear-gradient(180deg,#fffdf7,#fbf1de);' +
        'color:#5a3a1c;font-family:Pretendard,"Noto Sans KR",sans-serif;font-size:11.5px;font-weight:800;line-height:1.35;text-align:center;' +
        'word-break:keep-all;box-shadow:0 8px 20px rgba(40,24,10,.28);pointer-events:none;}' +
        '#m678Toast[hidden]{display:none!important;}' +
        '#m678Toast.warn{color:#b4521c;border-color:#f0b56a;}' +
        '@media (max-height:520px){#m678Toast{bottom:64px;font-size:10.5px;padding:6px 11px;}}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { M678.stats.errors++; M678.lastError = String(e && e.message || e); }
  }

  /* =====================================================================
   * ① 슬림 미니 카드
   * ===================================================================== */
  function positionCard() {
    var el = $(CARD_ID); if (!el) return;
    try {
      var d = document.querySelector('.dock');
      var b = 88;
      if (d) {
        var r = d.getBoundingClientRect();
        if (r.height > 8) b = Math.max(8, Math.round(window.innerHeight - r.top + 6));
      }
      el.style.bottom = b + 'px';
    } catch (e) {}
  }

  function ensureCard() {
    try {
      var el = $(CARD_ID);
      if (el) return el;
      el = document.createElement('div');
      el.id = CARD_ID; el.className = 'm678-card'; el.hidden = true;
      el.setAttribute('role', 'status'); el.setAttribute('aria-live', 'polite');
      el.setAttribute('aria-label', '응원 한 줄 부탁드려요');
      el.innerHTML = '' +
        '<button type="button" class="m678-x" id="m678ReviewX" aria-label="닫기">✕</button>' +
        '<div class="m678-ttl" id="m678ReviewTitle"></div>' +
        '<div class="m678-body-txt" id="m678ReviewBody"></div>' +
        '<div class="m678-acts">' +
          '<button type="button" class="m678-link m678-link-vote" id="m678ReviewVote">🗳️ 투표하기</button>' +
          '<button type="button" class="m678-link" id="m678ReviewNever">다시 안 보기</button>' +
        '</div>';
      document.body.appendChild(el);
      var stop = function (ev) { try { ev.stopPropagation(); } catch (e0) {} };
      el.addEventListener('pointerdown', stop);
      el.addEventListener('touchstart', stop, { passive: true });
      el.addEventListener('click', stop);
      var bx = $('m678ReviewX');
      if (bx) bx.addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e1) {} hideCard('x'); });
      var bn = $('m678ReviewNever');
      if (bn) bn.addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e2) {} hideCard('never'); });
      var bv = $('m678ReviewVote');
      if (bv) bv.addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e3) {} openVote('card'); });
      return el;
    } catch (e) { M678.stats.errors++; M678.lastError = String(e && e.message || e); return null; }
  }

  function showCard(kind) {
    try {
      injectStyle();
      var el = ensureCard();
      if (!el) return false;
      var k = (kind === 'f4') ? 'f4' : 'f1';
      var t = $('m678ReviewTitle'), b = $('m678ReviewBody');
      if (t) t.textContent = (k === 'f4') ? TITLE_5F : TITLE_2F;
      if (b) b.textContent = BODY_TEXT;
      el.setAttribute('data-kind', k);
      positionCard();
      el.hidden = false;
      M678.cardOpen = true; M678.cardKind = k; M678.shownAt = nowMs();
      M678.stats.shows++;
      var st = readState();
      st.shown = 1; st.shownKind = k; st.shownAt = Date.now();
      writeState(st);
      try { clearTimeout(_autoT); } catch (e0) {}
      _autoT = setTimeout(function () { hideCard('auto'); }, AUTO_MS);
      return true;
    } catch (e) { M678.stats.errors++; M678.lastError = String(e && e.message || e); return false; }
  }

  function hideCard(by) {
    try {
      var el = $(CARD_ID);
      try { clearTimeout(_autoT); } catch (e0) {}
      if (!el || el.hidden) { M678.cardOpen = false; return false; }
      el.hidden = true;
      M678.cardOpen = false;
      M678.stats.closes++;
      var why = by || 'api';
      if (why === 'auto') M678.stats.autos++;
      else if (why === 'x') M678.stats.xs++;
      else if (why === 'never') {
        M678.stats.nevers++;
        var st = readState(); st.never = 1; st.neverAt = Date.now(); st.shown = 1; writeState(st);
      }
      M678.lastCloseBy = why;
      return true;
    } catch (e) { M678.stats.errors++; return false; }
  }

  /* =====================================================================
   * ② 다음 업데이트 투표 (1/2/3) — 랭킹/인증 모달 하단 · 슬림 카드 [투표하기] 로만 열림
   * ===================================================================== */
  function optByN(n) {
    n = Number(n) | 0;
    for (var i = 0; i < OPTIONS.length; i++) if (OPTIONS[i].n === n) return OPTIONS[i];
    return null;
  }
  function voteCopyText(n) { var o = optByN(n); return o ? (o.n + '번 ' + o.name) : ''; }
  function voteToastText(n) {
    var o = optByN(n); if (!o) return '';
    return o.n + '번 ' + o.name + ' 투표! 피클 스토어 댓글에 \'' + o.n + '\'만 톡 남겨 주세요!';
  }

  function ensureVoteModal() {
    try {
      var el = $(VOTE_ID);
      if (el) return el;
      el = document.createElement('div');
      el.id = VOTE_ID; el.className = 'm678v-modal'; el.hidden = true;
      el.setAttribute('role', 'dialog'); el.setAttribute('aria-modal', 'true');
      el.setAttribute('aria-label', '다음 업데이트 투표');
      var opts = '';
      for (var i = 0; i < OPTIONS.length; i++) {
        var o = OPTIONS[i];
        opts += '<button type="button" class="m678v-opt" id="m678VoteOpt' + o.n + '" data-m678vote="' + o.n + '" aria-pressed="false">' + o.label + '</button>';
      }
      el.innerHTML = '' +
        '<div class="m678v-dim" id="m678VoteDim" aria-hidden="true"></div>' +
        '<div class="m678v-card" role="document">' +
          '<div class="m678v-head">' +
            '<div class="m678v-ttl">🗳️ 다음 업데이트 투표</div>' +
            '<button type="button" class="m678v-x" id="m678VoteX" aria-label="투표 닫기">✕</button>' +
          '</div>' +
          '<div class="m678v-q" id="m678VoteQ">' + Q_TEXT + '</div>' +
          '<div class="m678v-opts" id="m678VoteOpts">' + opts + '</div>' +
          '<div class="m678v-status" id="m678VoteStatus" aria-live="polite"></div>' +
          '<div class="m678v-hint">하나를 고르면 복사돼요 · 피클 스토어 댓글에 붙여넣어 주세요!</div>' +
          '<button type="button" class="m678v-close" id="m678VoteClose">닫기</button>' +
        '</div>';
      document.body.appendChild(el);
      var x = $('m678VoteX'); if (x) x.addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e1) {} closeVote('x'); });
      var cb = $('m678VoteClose'); if (cb) cb.addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e2) {} closeVote('button'); });
      el.addEventListener('click', function (ev) {
        try { var t = ev.target; if (t === el || (t && t.id === 'm678VoteDim')) closeVote('backdrop'); } catch (e3) {}
      });
      var box = $('m678VoteOpts');
      if (box) box.addEventListener('click', function (ev) {
        try {
          var t = ev.target; var b = (t && t.closest) ? t.closest('[data-m678vote]') : null;
          if (!b) return;
          ev.preventDefault(); ev.stopPropagation();
          selectVote(parseInt(b.getAttribute('data-m678vote'), 10) | 0);
        } catch (e4) {}
      });
      return el;
    } catch (e) { M678.stats.errors++; M678.lastError = String(e && e.message || e); return null; }
  }

  function applyHighlight(n) {
    try {
      for (var i = 0; i < OPTIONS.length; i++) {
        var b = $('m678VoteOpt' + OPTIONS[i].n);
        if (!b) continue;
        var on = (Number(n) === OPTIONS[i].n);
        if (on) { if (b.className.indexOf(' on') < 0) b.className = b.className + ' on'; }
        else b.className = b.className.replace(/\s+on\b/g, '');
        b.setAttribute('aria-pressed', on ? 'true' : 'false');
      }
    } catch (e) {}
  }
  function setVoteStatus(msg, warn) {
    try {
      var el = $('m678VoteStatus'); if (!el) return;
      el.textContent = msg || '';
      el.className = 'm678v-status' + (warn ? ' warn' : '');
    } catch (e) {}
  }
  function showToast678(msg, warn) {
    try {
      var el = $(TOAST_ID);
      if (!el) {
        el = document.createElement('div'); el.id = TOAST_ID; el.className = 'm678-toast';
        el.setAttribute('role', 'status'); el.setAttribute('aria-live', 'polite');
        document.body.appendChild(el);
      }
      el.textContent = msg || '';
      el.className = 'm678-toast' + (warn ? ' warn' : '');
      el.hidden = false;
      try { clearTimeout(_toastT); } catch (e0) {}
      _toastT = setTimeout(function () { try { el.hidden = true; } catch (e1) {} }, TOAST_MS);
    } catch (e) {}
  }

  function execCopy(txt) {
    var ok = false;
    try {
      var ta = document.createElement('textarea');
      ta.value = txt; ta.setAttribute('readonly', '');
      ta.style.position = 'fixed'; ta.style.left = '-9999px'; ta.style.top = '0';
      document.body.appendChild(ta); ta.select();
      ok = !!(document.execCommand && document.execCommand('copy'));
      document.body.removeChild(ta);
    } catch (e) { ok = false; }
    return ok;
  }
  function copyText(txt, cb) {
    try {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(txt).then(function () { cb(true); }, function () { cb(execCopy(txt)); });
        return;
      }
    } catch (e0) {}
    cb(execCopy(txt));
  }

  function selectVote(n) {
    var o = optByN(n); if (!o) return false;
    M678.vote = o.n; M678.stats.voteClicks++;
    applyHighlight(o.n);
    var txt = voteCopyText(o.n), msg = voteToastText(o.n);
    M678.lastVote = { n: o.n, text: txt, msg: msg, copied: null, at: Date.now() };
    var st = readState(); st.vote = o.n; st.voteAt = Date.now(); writeState(st);
    setVoteStatus('복사하는 중…', false);
    copyText(txt, function (ok) {
      try {
        var lv = M678.lastVote || { n: o.n, text: txt, msg: msg };
        lv.copied = !!ok; lv.at = Date.now(); M678.lastVote = lv;
        var st2 = readState(); st2.vote = o.n; st2.voteAt = st2.voteAt || Date.now(); st2.voteCopiedAt = Date.now(); st2.voteCopied = ok ? 1 : 0; writeState(st2);
        if (ok) {
          M678.stats.voteCopyOk++;
          setVoteStatus(msg, false);
          showToast678(msg, false);
        } else {
          M678.stats.voteCopyFail++;
          var w = '복사가 안 되면 피클 스토어 댓글에 \'' + o.n + '\'만 직접 적어 주세요!';
          setVoteStatus(w, true);
          showToast678(w, true);
        }
      } catch (e) { M678.stats.errors++; }
    });
    return true;
  }

  function openVote(from) {
    try {
      injectStyle();
      var m = ensureVoteModal();
      if (!m) return false;
      if (M678.cardOpen) hideCard('vote');
      M678.voteOpen = true; M678.voteFrom = from || 'api'; M678.stats.votesOpen++;
      var st = readState();
      var sel = (M678.vote != null) ? M678.vote : (st.vote || null);
      applyHighlight(sel ? Number(sel) : null);
      setVoteStatus('', false);
      m.hidden = false;
      return true;
    } catch (e) { M678.stats.errors++; M678.lastError = String(e && e.message || e); return false; }
  }

  function closeVote(by) {
    try {
      var m = $(VOTE_ID);
      if (!m || m.hidden) { M678.voteOpen = false; return false; }
      m.hidden = true;
      M678.voteOpen = false;
      M678.lastVoteCloseBy = by || 'api';
      M678.stats.voteCloses = (M678.stats.voteCloses || 0) + 1;
      return true;
    } catch (e) { M678.stats.errors++; return false; }
  }

  /* ---------- Escape: 투표 모달이 열려 있으면 먼저 닫는다 ---------- */
  try {
    document.addEventListener('keydown', function (e) {
      if (!M678.voteOpen || !e) return;
      var k = e.key || e.code;
      if (k === 'Escape' || k === 'Esc' || k === 27) {
        try { e.preventDefault(); e.stopPropagation(); } catch (e0) {}
        try { e.stopImmediatePropagation && e.stopImmediatePropagation(); } catch (eSI) {}
        closeVote('escape');
      }
    }, true);
  } catch (eK) {}

  /* =====================================================================
   * 순간 감지 — 2층 해금(f=1) / 5층 완공(f=4) 전환을 딱 1번
   *   · 타이틀에서는 동작 안 함 · 게임 화면이 열려 있을 때만
   *   · 다른 모달이 열려 있으면 그 위에 띄우지 않고, 모달이 닫힌 뒤에만 보여 준다
   * ===================================================================== */
  function pendingInterval() { return 300; }

  function tick() {
    try {
      var ing = !introVisible();
      var u1 = floorUnlocked(1), u4 = floorUnlocked(4);
      if (!ing || u1 === null || u4 === null) { prev = null; return; }
      if (prev === null) { prev = { f1: !!u1, f4: !!u4 }; }
      else {
        var hit = null;
        if (!prev.f1 && u1) hit = 'f1';
        else if (!prev.f4 && u4) hit = 'f4';
        prev = { f1: !!u1, f4: !!u4 };
        if (hit && !pending && !oneShotDone() && !M678.cardOpen) {
          pending = { kind: hit, at: Date.now() };
          M678.stats.pendingSet++;
        }
      }
      if (M678.cardOpen && anyModalOpen()) hideCard('modal');
      if (pending) {
        if (Date.now() - pending.at > PENDING_TTL_MS) { pending = null; }
        else if (!oneShotDone() && !M678.cardOpen && !anyModalOpen()) {
          var k = pending.kind; pending = null;
          showCard(k);
        }
      }
    } catch (e) { M678.stats.errors++; M678.lastError = String(e && e.message || e); }
  }

  function onResize() { if (M678.cardOpen) positionCard(); }
  try { window.addEventListener('resize', onResize); } catch (eR) {}
  try { window.addEventListener('orientationchange', onResize); } catch (eR2) {}

  function boot678() {
    if (boot678._done) return; boot678._done = true;
    try { injectStyle(); } catch (e0) {}
    try { tick(); } catch (e1) {}
    try { setInterval(tick, pendingInterval()); } catch (e2) {}
  }
  try {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot678);
    else boot678();
  } catch (eB) {}
  try { setTimeout(boot678, 120); } catch (eB2) {}

  /* =====================================================================
   * 공개 API (QA·진단용)
   * ===================================================================== */
  window.__HA_M678__ = {
    build: B,
    key: KEY,
    openVote: function (from) { return openVote(from || 'api'); },
    closeVote: function (by) { return closeVote(by || 'api'); },
    isVoteOpen: function () { return !!M678.voteOpen; },
    lastVoteCloseBy: function () { return M678.lastVoteCloseBy || null; },
    voteText: function (n) { return voteCopyText(n); },
    voteToast: function (n) { return voteToastText(n); },
    voteOptions: function () { return JSON.parse(JSON.stringify(OPTIONS)); },
    voteQuestion: function () { return Q_TEXT; },
    selectVote: function (n) { return selectVote(n); },
    lastVote: function () { return M678.lastVote ? JSON.parse(JSON.stringify(M678.lastVote)) : null; },
    hideCard: function (by) { return hideCard(by || 'api'); },
    card: function () {
      var el = $(CARD_ID);
      var r = el ? el.getBoundingClientRect() : null;
      return {
        open: !!M678.cardOpen, kind: M678.cardKind, hidden: el ? !!el.hidden : null,
        title: ($('m678ReviewTitle') || {}).textContent || '', body: ($('m678ReviewBody') || {}).textContent || '',
        rect: r ? [Math.round(r.left * 10) / 10, Math.round(r.top * 10) / 10, Math.round(r.right * 10) / 10, Math.round(r.bottom * 10) / 10] : null,
        autoMs: AUTO_MS, pending: pending ? pending.kind : null, lastCloseBy: M678.lastCloseBy
      };
    },
    state: function () { return readState(); },
    resetState: function () { try { localStorage.removeItem(KEY); } catch (e) {} M678.vote = null; prev = null; pending = null; return true; },
    anyModalOpen: function () { return anyModalOpen(); },
    stats: function () { return JSON.parse(JSON.stringify(M678.stats)); },
    resetStats: function () { for (var k in M678.stats) M678.stats[k] = 0; M678.lastError = null; M678.lastCloseBy = null; return true; },
    lastError: function () { return M678.lastError; },
    _M: M678
  };
})();
