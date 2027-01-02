/* =========================================================================
 * M6.7.4 — 주간 출석 도장(1~7일) & 7일 완주 🎰 랜덤 직원 뽑기
 * M6.7.6 — ✨ "달력 이모지 대신 1일차 배지" + 💰 출석 보상 즉시 잔액 동기화
 *   · Android/Chrome 노토 이모지의 달력 글리프(July 17)가 크게 그려져 날짜로 오해되던 문제 제거
 *       - 출석판 헤더: 🎁 주간 출석 도장 · 모달 헤더: 🎁 출석 도장 · 버튼/토스트의 달력 이모지 제거
 *       - 8번째 요약 칸: 크림/코랄 커스텀 텍스트 배지(`1주차` / `7일 완주` · 완주 시 `7일 완주` / `뽑기 열림`)
 *       - 확인 모달 상단: `1일차` ~ `7일차` + `DAY 1` ~ `DAY 7` 커스텀 둥근 배지 + 도장(체크) 아이콘
 *   · 보상 적용·저장 직후 refreshBalanceUi() 한 함수로 HUD + 타이틀 호텔 슬롯 카드 잔액을 즉시 동기화
 *       (reload 전까지 슬롯 카드가 옛 금액으로 남아 HUD 와 어긋나던 문제 · 7일 완주 후 주차/일차 표시도 즉시 갱신)
 *       → __HA_M34__.refreshIntro() (m34RenderIntro) 호출 · 새 저장 키 0
 * M6.7.5 — 🐞 타이틀 인라인 도장 칸 탭 시 확인 모달이 즉시 사라지던 버그 수정
 *   · 원인: 300ms tick() 이 타이틀이 열려 있으면(introVisible) 확인 모달을 무조건 closeConfirm('introHidden') →
 *           타이틀 위에서 띄운 확인 모달이 다음 tick(≤300ms)에 바로 닫혔음
 *   · 수정: 타이틀이 '새로 나타나는 순간'(false→true 전환)에만 자동 닫힘 · 열림 직후 350ms 배경 탭 무시 ·
 *           확인 모달 내부/배경 pointer·touch·click 전파 차단 · [취소]/[적용하기]/Escape 로만 닫힘
 *   · 🎉 타이틀 출석판 바로 위 코랄/골드 EVENT 배너(`#m674EventBanner`) — 탭하면 오늘 도장 확인 모달로 연결
 *           (오늘 가능 / 오늘 완료 · 내일 또 와요! / 🎰 뽑기 가능 상태 배지)
 *   · 타이틀 카드 안(기존 보조 버튼 4개 자리)에 7칸(1~6일 +1,000원 · 7일 🎰 직원 뽑기) 인라인 출석판
 *   · 오늘 차례 칸 탭 → 확인 모달 "지금 선택한 호텔('○○○')에 적용할까요?" [취소]/[적용하기]
 *       1~6일차: 반짝 파티클 + 쾅! 도장 탄성 애니메이션 + 현금 +1,000원 즉시 지급·저장 + 토스트
 *       7일차: 쾅! 도장 → 🎰 랜덤 직원 뽑기(슬롯 릴 1.8~2.2초 회전) → 실제 직원 명단 +1명(createStaff 재사용) → 결과 카드 → 다음 주 리셋
 *   · 게임 시작(진입) 시 오늘 아직 안 찍었으면 출석판 팝업 자동 표시(이미 찍었으면 안 띄움)
 *   · 상태는 별도 localStorage 키 ha_m674_att (기존 ha_* 키·슬롯 저장값 무변경)
 *   · alert/confirm/prompt 사용 0 · WebGL 0 · 미공개(숨김) 모드 문구 0
 * ========================================================================= */
(function () {
  'use strict';
  if (typeof window === 'undefined' || typeof document === 'undefined') return;

  var B = 'M6.7.13';
  var KEY = 'ha_m674_att';
  var STYLE_ID = 'm674AttStyle';
  var INLINE_ID = 'm674AttInline';
  var MODAL_ID = 'm674AttModal';
  var CONFIRM_ID = 'm674AttConfirm';
  var EVENT_ID = 'm674EventBanner';
  var CANVAS_ID = 'm674ReelCanvas';
  var DAY_CASH = 1000;
  var ROLE_POOL = ['reception', 'cleaner', 'builder', 'repair', 'server', 'chef'];
  var FALLBACK_NAMES = ['지훈', '미소', '태오', '수진', '현수', '하영', '준영', '소민', '기범', '채린', '도현', '유리', '하늘', '은결', '서린', '찬우', '나비', '도담', '아린', '시온'];
  var STAR_W = [{ s: 1, w: 20 }, { s: 2, w: 28 }, { s: 3, w: 29 }, { s: 4, w: 16 }, { s: 5, w: 7 }];
  /* M6.7.6 — 확인 모달 상단 배지용 도장(체크) 아이콘 — OS 이모지 글리프 편차 없이 항상 같은 모양 */
  var STAMP_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">' +
    '<circle cx="12" cy="12" r="9.2" fill="none" stroke="#d8563c" stroke-width="2.1"/>' +
    '<path d="M7.6 12.5l3 3 5.8-6.4" fill="none" stroke="#d8563c" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round"/>' +
    '</svg>';

  var A = {
    build: B,
    state: null,
    isOpen: false,
    confirmOpen: false,
    rolling: false,
    pendingDay: 0,
    pendingStaff: null,
    lastStaffObj: null,
    lastResult: null,
    showResult: false,
    reelIdx: [0, 0, 0],
    rollDur: 2000,
    rollStart: 0,
    rollTimer: null,
    reelRaf: null,
    stampAnim: null,
    lastAction: null,
    openedFrom: null,
    openReason: null,
    qaToday: null,
    lastSig: '',
    wasIntro: false,
    bootAt: 0,
    confirmOpenedAt: 0,
    introPrev: null,
    bannerTaps: 0,
    bootChecked: false,
    pendingAuto: false,
    enterAt: 0,
    autoDone: false,
    lastMsg: '',
    stats: { opens: 0, autoOpens: 0, confirms: 0, cancels: 0, stamps: 0, blocked: 0, draws: 0, drawBlocked: 0, finished: 0, closes: 0, errors: 0, consecutive: 0 },
    lastError: null
  };

  function nowMs() { return (typeof performance !== 'undefined' && performance.now) ? performance.now() : Date.now(); }
  function fmt(n) { var v = Math.round(Number(n) || 0); try { return v.toLocaleString('ko-KR'); } catch (e) { return String(v); } }
  function pad2(n) { return (n < 10 ? '0' : '') + n; }
  function escH(s) { try { if (typeof esc === 'function') return esc(s); } catch (e) {} return String(s === null || s === undefined ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function rnd() { try { var v = (typeof rng === 'function') ? rng() : Math.random(); return (v >= 0 && v < 1) ? v : Math.random(); } catch (e) { return Math.random(); } }

  function storageRead(k) { try { if (typeof storageGet === 'function') return storageGet(k); } catch (e) {} try { return localStorage.getItem(k); } catch (e2) { return null; } }
  function storageWrite(k, v) { try { if (typeof storageSet === 'function') return !!storageSet(k, v); } catch (e) {} try { localStorage.setItem(k, v); return true; } catch (e2) { return false; } }

  function todayKST() {
    if (A.qaToday) return A.qaToday;
    try {
      var f = new Intl.DateTimeFormat('en-CA', { timeZone: 'Asia/Seoul', year: 'numeric', month: '2-digit', day: '2-digit' });
      var parts = f.formatToParts(new Date()); var y = '', m = '', d = '';
      for (var i = 0; i < parts.length; i++) {
        if (parts[i].type === 'year') y = parts[i].value;
        else if (parts[i].type === 'month') m = parts[i].value;
        else if (parts[i].type === 'day') d = parts[i].value;
      }
      if (y && m && d) return y + '-' + m + '-' + d;
    } catch (e) {}
    var t = new Date(Date.now() + 9 * 3600 * 1000);
    return t.getUTCFullYear() + '-' + pad2(t.getUTCMonth() + 1) + '-' + pad2(t.getUTCDate());
  }

  /* ---------- 상태 ---------- */
  function defaultState() {
    return { v: 1, week: 1, day: 0, dates: [], lastStampDate: null, drawReady: false,
      totals: { stamps: 0, weeks: 0, draws: 0 }, lastDraw: null, createdAt: new Date().toISOString() };
  }
  function normState(o) {
    var st = defaultState();
    if (!o || typeof o !== 'object') return st;
    st.week = Math.max(1, parseInt(o.week, 10) || 1);
    st.day = Math.max(0, Math.min(7, parseInt(o.day, 10) || 0));
    st.dates = Array.isArray(o.dates) ? o.dates.filter(function (x) { return typeof x === 'string'; }).slice(0, 7) : [];
    st.lastStampDate = (typeof o.lastStampDate === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(o.lastStampDate)) ? o.lastStampDate : null;
    st.drawReady = !!(st.day >= 7);
    var t = (o.totals && typeof o.totals === 'object') ? o.totals : {};
    st.totals = { stamps: Math.max(0, parseInt(t.stamps, 10) || 0), weeks: Math.max(0, parseInt(t.weeks, 10) || 0), draws: Math.max(0, parseInt(t.draws, 10) || 0) };
    st.lastDraw = (o.lastDraw && typeof o.lastDraw === 'object' && o.lastDraw.name) ? o.lastDraw : null;
    if (typeof o.createdAt === 'string') st.createdAt = o.createdAt;
    /* 데이터 안전 정합: day 와 dates 길이 */
    if (st.dates.length !== st.day) { while (st.dates.length < st.day) st.dates.push(''); st.dates = st.dates.slice(0, st.day); }
    return st;
  }
  function loadAtt() {
    var raw = storageRead(KEY), o = null;
    try { o = raw ? JSON.parse(raw) : null; } catch (e) { o = null; }
    return normState(o);
  }
  function saveAtt(st) {
    try { return storageWrite(KEY, JSON.stringify(st)); } catch (e) { A.stats.errors++; A.lastError = String(e && e.message || e); return false; }
  }
  function sigOf(st) { return st.week + '|' + st.day + '|' + (st.lastStampDate || '') + '|' + (st.drawReady ? 1 : 0) + '|' + todayKST() + '|' + (A.rolling ? 1 : 0); }

  /* ---------- 게임 정보 헬퍼 ---------- */
  function introVisible() {
    try {
      var el = document.getElementById('m34Intro');
      if (!el) return false;
      if (el.hidden) return false;
      if (window.__HA_M34__ && typeof __HA_M34__.isIntroOpen === 'function') return !!__HA_M34__.isIntroOpen();
      return true;
    } catch (e) { return false; }
  }
  function activeSlotObj() { try { return (typeof m34ActiveSlot === 'function') ? m34ActiveSlot() : null; } catch (e) { return null; } }
  function activeHotelName() { var s = activeSlotObj(); return (s && s.name) ? String(s.name) : '나의 호텔'; }
  function roleLabelOf(role) {
    try { if (typeof M34_ROLE_LABEL !== 'undefined' && M34_ROLE_LABEL[role]) return M34_ROLE_LABEL[role]; } catch (e) {}
    try { if (typeof ROLE_INFO !== 'undefined' && ROLE_INFO[role] && ROLE_INFO[role].name) return ROLE_INFO[role].name; } catch (e2) {}
    return role || '직원';
  }
  function roleEmojiOf(role) {
    try { if (typeof ROLE_INFO !== 'undefined' && ROLE_INFO[role] && ROLE_INFO[role].emoji) return ROLE_INFO[role].emoji; } catch (e) {}
    return '👤';
  }
  function roleSyms() {
    var out = [];
    for (var i = 0; i < ROLE_POOL.length; i++) out.push(roleEmojiOf(ROLE_POOL[i]));
    return out;
  }
  function nameSyms() {
    try { if (typeof STAFF_NAMES !== 'undefined' && STAFF_NAMES && STAFF_NAMES.length) return STAFF_NAMES.slice(); } catch (e) {}
    return FALLBACK_NAMES.slice();
  }
  var STAR_SYMS = ['★', '★★', '★★★', '★★★★', '★★★★★'];

  /* =====================================================================
   * CSS
   * ===================================================================== */
  function injectStyle() {
    try {
      if (document.getElementById(STYLE_ID)) return;
      var st = document.createElement('style'); st.id = STYLE_ID;
      st.textContent = '' +
        /* 타이틀 인라인 출석판 */
        '.m674a-inline{display:flex;flex-direction:column;gap:3px;padding:5px 6px 5px;border-radius:14px;' +
        'background:rgba(255,255,255,.68);border:1.5px solid #e7c48f;box-sizing:border-box;' +
        'box-shadow:0 2px 8px rgba(160,120,60,.10),inset 0 1px 0 #fff;}' +
        '.m674a-inline-head{display:flex;align-items:center;justify-content:space-between;gap:6px;padding:0 1px;}' +
        '.m674a-inline-ttl{font-family:Jua,Pretendard,sans-serif;font-size:12.5px;color:#5a3a1c;line-height:1.05;letter-spacing:-.1px;}' +
        '.m674a-inline-week{font-size:9px;font-weight:800;color:#8a6a44;background:#fff7e6;border:1px solid #ecd3a8;border-radius:999px;padding:1px 6px;white-space:nowrap;line-height:1.3;}' +
        '.m674a-inline-msg{font-size:9px;font-weight:800;color:#8a6a44;text-align:center;line-height:1.3;word-break:keep-all;min-height:12px;}' +
        '.m674a-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:4px;}' +
        '.m674a-cell{position:relative;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1px;' +
        'min-height:50px;padding:3px 1px;box-sizing:border-box;border-radius:11px;border:1.5px dashed #e0c093;background:#fffdf8;' +
        'color:#7a5a3a;font-family:Pretendard,"Noto Sans KR",sans-serif;overflow:visible;}' +
        'button.m674a-cell{cursor:pointer;-webkit-tap-highlight-color:transparent;touch-action:manipulation;}' +
        'button.m674a-cell:active{transform:translateY(1px);}' +
        '.m674a-cell .m674a-cday{font-size:8.5px;font-weight:800;color:#9a7f62;line-height:1;}' +
        '.m674a-cell .m674a-cico{font-size:17px;line-height:1.05;}' +
        '.m674a-cell .m674a-crew{font-size:8px;font-weight:800;color:#b08a58;line-height:1.1;white-space:nowrap;letter-spacing:-.2px;}' +
        '.m674a-cell.next{border-style:solid;border-color:#e98a3c;background:linear-gradient(180deg,#fff7e8,#ffe9c9);' +
        'box-shadow:0 0 0 2px rgba(246,165,58,.35);animation:m674Pulse 1.4s ease-in-out infinite;}' +
        '.m674a-cell.next .m674a-crew{color:#c9583f;}' +
        '.m674a-cell.done{border-style:solid;border-color:#cfe3c0;background:#f4faef;}' +
        '.m674a-cell.jack{border-color:#e7c48f;}' +
        '.m674a-cell.jack.done{border-color:#e7c48f;background:#fff7e6;}' +
        '.m674a-cell.ready{border-style:solid;border-color:#e98a3c;background:linear-gradient(180deg,#fff7e8,#ffe2b8);' +
        'box-shadow:0 0 0 2px rgba(246,165,58,.35);animation:m674Pulse 1.4s ease-in-out infinite;cursor:pointer;}' +
        '.m674a-cell-info{border-style:solid;background:#fff6e4;border-color:#efd9b4;}' +
        /* M6.7.10 — 타이틀 인라인 출석판만 전체 압축(칸 44px 이상 유지 · 모달은 기존 크기 그대로): 4×2 그리드가 짧은 화면 안에 다 들어온다 */
        '#m674AttInline .m674a-cell{min-height:45px;padding:2px 1px;gap:0;border-radius:10px;}' +
        '#m674AttInline .m674a-cell .m674a-cday{font-size:8px;}' +
        '#m674AttInline .m674a-cell .m674a-cico{font-size:15px;line-height:1.05;}' +
        '#m674AttInline .m674a-cell .m674a-crew{font-size:8px;line-height:1.1;}' +
        '#m674AttInline .m674a-stamp{width:21px;height:21px;font-size:7.5px;border-width:1.8px;}' +
        '#m674AttInline .m674a-wkbadge{padding:2px 6px;gap:1px;border-radius:9px;}' +
        '#m674AttInline .m674a-wkbadge .m674a-wk-t{font-size:12px;}' +
        '#m674AttInline .m674a-wkbadge .m674a-wk-s{font-size:7.5px;}' +
        /* M6.7.6 — 8번째 요약 칸: 달력 이모지 대신 크림/코랄 커스텀 텍스트 배지 */
        '.m674a-wkbadge{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;padding:3px 7px;' +
        'border-radius:10px;border:1.5px solid #f2a04c;background:linear-gradient(180deg,#fff9ef,#ffe7cb);' +
        'box-sizing:border-box;line-height:1;box-shadow:inset 0 1px 0 #fff;}' +
        '.m674a-wkbadge .m674a-wk-t{font-family:Jua,Pretendard,sans-serif;font-size:13px;color:#c9583f;line-height:1;' +
        'white-space:nowrap;letter-spacing:-.1px;}' +
        '.m674a-wkbadge .m674a-wk-s{font-size:8px;font-weight:900;color:#b0702a;line-height:1;white-space:nowrap;letter-spacing:.1px;}' +
        '.m674a-wkbadge.ready{border-color:#e8862a;background:linear-gradient(180deg,#fff3dc,#ffd79f);}' +
        '.m674a-stamp{width:26px;height:26px;border-radius:50%;border:2px solid #c94c38;color:#c94c38;' +
        'font-family:Jua,Pretendard,sans-serif;font-size:8.5px;line-height:1;display:flex;align-items:center;justify-content:center;' +
        'transform:rotate(-10deg);background:rgba(255,255,255,.62);box-sizing:border-box;}' +
        '.m674a-cell.jack .m674a-stamp{border-color:#d98a1f;color:#d98a1f;}' +
        '.m674a-cell.just{box-shadow:0 0 0 3px #f6c453,0 0 20px rgba(246,180,60,.75)!important;animation:none!important;}' +
        '.m674a-cell.just .m674a-stamp{animation:m674Slam .52s cubic-bezier(.2,1.5,.4,1) both;}' +
        '.m674a-bang{position:absolute;top:-7px;right:-2px;z-index:2;font-family:Jua,Pretendard,sans-serif;font-size:13px;color:#d6482f;' +
        'text-shadow:0 1px 0 #fff,0 0 6px rgba(255,220,150,.9);pointer-events:none;animation:m674Bang .65s ease-out both;white-space:nowrap;}' +
        '.m674a-p{position:absolute;left:50%;top:50%;width:7px;height:7px;border-radius:50%;background:#f6b53a;pointer-events:none;opacity:0;' +
        'animation:m674Spark .72s ease-out forwards;z-index:2;}' +
        '.m674a-p:nth-child(3n){background:#e2704f;}.m674a-p:nth-child(3n+1){background:#f3cf5a;}' +
        '@keyframes m674Pulse{0%,100%{box-shadow:0 0 0 2px rgba(246,165,58,.30);}50%{box-shadow:0 0 0 4px rgba(246,165,58,.52);}}' +
        '@keyframes m674Slam{0%{transform:scale(2.6) rotate(-26deg);opacity:0;}55%{transform:scale(.84) rotate(-10deg);opacity:1;}75%{transform:scale(1.08) rotate(-10deg);opacity:1;}100%{transform:scale(1) rotate(-10deg);opacity:1;}}' +
        '@keyframes m674Bang{0%{transform:scale(.4) rotate(-12deg);opacity:0;}35%{transform:scale(1.25) rotate(-6deg);opacity:1;}100%{transform:scale(1) rotate(-6deg);opacity:0;}}' +
        '@keyframes m674Spark{0%{opacity:1;transform:translate(-50%,-50%) scale(.4);}100%{opacity:0;transform:translate(calc(-50% + var(--dx,0px)),calc(-50% + var(--dy,0px))) scale(1.1);}}' +
        /* M6.7.5 — 타이틀 이벤트 안내 배너 */
        '.m674e-banner{position:relative;display:flex;flex-direction:column;align-items:stretch;gap:1px;width:100%;flex:0 0 auto;' +
        'padding:5px 10px 6px;box-sizing:border-box;border-radius:14px;border:1.5px solid #f2a04c;' +
        'background:linear-gradient(135deg,#e8674a 0%,#d8563c 46%,#e8862a 100%);color:#fff;' +
        'font-family:Pretendard,"Noto Sans KR",sans-serif;text-align:left;cursor:pointer;overflow:hidden;' +
        'box-shadow:0 4px 12px rgba(200,84,36,.30),inset 0 1px 0 rgba(255,255,255,.35);' +
        '-webkit-tap-highlight-color:transparent;touch-action:manipulation;}' +
        '.m674e-banner:active{transform:translateY(1px);}' +
        '.m674e-banner.can{animation:m674eGlow 1.8s ease-in-out infinite;}' +
        '.m674e-banner.done{background:linear-gradient(135deg,#f6d9b4 0%,#f5e6cf 55%,#f3cf9a 100%);border-color:#e7c48f;' +
        'box-shadow:0 2px 8px rgba(160,120,60,.16),inset 0 1px 0 #fff;animation:none;}' +
        '.m674e-banner.draw{animation:m674eGlow 1.5s ease-in-out infinite;}' +
        '.m674e-top{display:flex;align-items:center;justify-content:space-between;gap:6px;}' +
        '.m674e-chip{display:inline-flex;align-items:center;gap:2px;padding:1px 7px;border-radius:999px;' +
        'background:#fff;color:#c9583f;font-family:Jua,Pretendard,sans-serif;font-size:10px;font-weight:800;' +
        'line-height:1.2;letter-spacing:.2px;white-space:nowrap;box-shadow:0 1px 2px rgba(120,40,10,.22);}' +
        '.m674e-banner.done .m674e-chip{color:#9a5a24;}' +
        '.m674e-status{display:inline-flex;align-items:center;padding:1px 7px;border-radius:999px;' +
        'background:#fff;color:#c9583f;font-size:9.5px;font-weight:900;line-height:1.3;white-space:nowrap;' +
        'box-shadow:0 1px 3px rgba(120,40,10,.22);}' +
        '.m674e-banner.can .m674e-status{animation:m674eBadge 1.1s ease-in-out infinite;}' +
        '.m674e-banner.done .m674e-status{background:rgba(255,255,255,.82);color:#7a6a58;box-shadow:none;}' +
        '.m674e-main{font-family:Jua,Pretendard,sans-serif;font-size:12.5px;line-height:1.2;color:#fff;' +
        'text-shadow:0 1px 2px rgba(130,40,10,.35);letter-spacing:-.1px;white-space:nowrap;}' +
        '.m674e-banner.done .m674e-main{color:#7a4a22;text-shadow:none;}' +
        '.m674e-sub{font-size:10px;font-weight:800;line-height:1.2;color:#fff6e4;' +
        'text-shadow:0 1px 1px rgba(130,40,10,.28);white-space:nowrap;letter-spacing:-.1px;}' +
        '.m674e-banner.done .m674e-sub{color:#8a6238;text-shadow:none;}' +
        '@keyframes m674eGlow{0%,100%{box-shadow:0 4px 12px rgba(200,84,36,.28),inset 0 1px 0 rgba(255,255,255,.35);}50%{box-shadow:0 4px 18px rgba(246,160,60,.62),inset 0 1px 0 rgba(255,255,255,.5);}}' +
        '@keyframes m674eBadge{0%,100%{transform:scale(1);}50%{transform:scale(1.07);}}' +
        /* 확인 모달 */
        '#m674AttConfirm{position:fixed;inset:0;z-index:10160;display:flex;align-items:center;justify-content:center;' +
        'padding:16px;box-sizing:border-box;font-family:Pretendard,"Noto Sans KR",sans-serif;}' +
        '#m674AttConfirm[hidden]{display:none!important;}' +
        '#m674AttConfirm .m674a-cf-dim{position:absolute;inset:0;background:rgba(40,24,12,.58);}' +
        '#m674AttConfirm .m674a-cf-card{position:relative;z-index:1;width:min(312px,100%);box-sizing:border-box;padding:16px 14px 12px;' +
        'border-radius:22px;border:1.5px solid #e3c193;background:linear-gradient(180deg,#fffdf7,#fbf1de);' +
        'box-shadow:0 20px 46px rgba(40,24,10,.42),inset 0 1px 0 #fff;display:flex;flex-direction:column;align-items:center;gap:7px;text-align:center;}' +
        '#m674AttConfirm .m674a-cf-badge{display:inline-flex;align-items:center;gap:8px;padding:7px 15px 6px 11px;border-radius:18px;' +
        'border:1.5px solid #f0a45a;background:linear-gradient(135deg,#fff9f0 0%,#ffe8cf 55%,#ffd7ad 100%);' +
        'box-shadow:0 3px 10px rgba(200,110,50,.22),inset 0 1px 0 #fff;line-height:1;box-sizing:border-box;}' +
        '#m674AttConfirm .m674a-cf-badge .m674a-cf-ico{display:flex;align-items:center;justify-content:center;width:26px;height:26px;flex:0 0 auto;' +
        'border-radius:50%;background:rgba(255,255,255,.88);border:1.5px dashed #e2704f;box-sizing:border-box;}' +
        '#m674AttConfirm .m674a-cf-badge .m674a-cf-ico svg{display:block;width:17px;height:17px;}' +
        '#m674AttConfirm .m674a-cf-badge .m674a-cf-txt{display:flex;flex-direction:column;align-items:flex-start;gap:2px;}' +
        '#m674AttConfirm .m674a-cf-badge .m674a-cf-day{font-family:Jua,Pretendard,sans-serif;font-size:21px;font-weight:400;color:#c9583f;' +
        'letter-spacing:-.2px;line-height:1;white-space:nowrap;}' +
        '#m674AttConfirm .m674a-cf-badge .m674a-cf-en{font-style:normal;font-size:9px;font-weight:900;color:#b0702a;letter-spacing:1.3px;line-height:1;white-space:nowrap;}' +
        '#m674AttConfirm .m674a-cf-ttl{font-family:Jua,Pretendard,sans-serif;font-size:18px;color:#5a3a1c;line-height:1.15;}' +
        '#m674AttConfirm .m674a-cf-msg{font-size:13px;font-weight:800;color:#4a2e16;line-height:1.45;word-break:keep-all;}' +
        '#m674AttConfirm .m674a-cf-rew{display:inline-flex;align-items:center;gap:4px;padding:5px 10px;border-radius:999px;' +
        'background:#fff4dd;border:1.5px solid #efc98a;color:#8a5417;font-size:12px;font-weight:900;line-height:1.3;}' +
        '#m674AttConfirm .m674a-cf-btns{display:flex;gap:7px;width:100%;margin-top:3px;}' +
        '#m674AttConfirm .m674a-cbtn{flex:1 1 0;min-height:44px;border-radius:13px;font-family:Jua,Pretendard,sans-serif;font-size:15px;' +
        'cursor:pointer;-webkit-tap-highlight-color:transparent;box-sizing:border-box;}' +
        '#m674AttConfirm .m674a-cbtn.cancel{border:1.5px solid #e3c193;background:#fffaf0;color:#7a5a3a;box-shadow:0 2px 0 rgba(214,178,120,.5);}' +
        '#m674AttConfirm .m674a-cbtn.ok{border:none;background:linear-gradient(180deg,#e2704f,#c9583f);color:#fff;box-shadow:0 3px 0 #a03f2b;}' +
        '#m674AttConfirm .m674a-cbtn:active{transform:translateY(2px);}' +
        /* 출석판 이벤트 모달 */
        '#m674AttModal{position:fixed;inset:0;z-index:10140;display:flex;align-items:center;justify-content:center;' +
        'padding:max(12px,env(safe-area-inset-top)) 12px max(12px,env(safe-area-inset-bottom));' +
        'font-family:Pretendard,"Noto Sans KR",sans-serif;box-sizing:border-box;}' +
        '#m674AttModal[hidden]{display:none!important;}' +
        '#m674AttModal .m674a-dim{position:absolute;inset:0;background:rgba(46,30,16,.52);}' +
        '#m674AttModal .m674a-card{position:relative;z-index:1;width:min(348px,100%);max-height:min(720px,88vh);' +
        'box-sizing:border-box;display:flex;flex-direction:column;gap:8px;padding:12px 12px 10px;border-radius:24px;' +
        'border:1.5px solid #e3c193;background:linear-gradient(180deg,#fffdf7,#fbf1de);' +
        'box-shadow:0 22px 50px rgba(40,24,10,.38),inset 0 1px 0 #fff;}' +
        '#m674AttModal .m674a-head{flex:0 0 auto;display:flex;align-items:center;justify-content:space-between;gap:8px;}' +
        '#m674AttModal .m674a-ttl{font-family:Jua,Pretendard,sans-serif;font-size:19px;line-height:1.15;color:#5a3a1c;letter-spacing:-.2px;}' +
        '#m674AttModal .m674a-x{flex:0 0 auto;width:34px;height:34px;border-radius:50%;border:1.5px solid #e3c193;' +
        'background:#fffaf0;color:#8a6a44;font-family:inherit;font-size:13px;font-weight:900;line-height:1;' +
        'display:flex;align-items:center;justify-content:center;cursor:pointer;-webkit-tap-highlight-color:transparent;}' +
        '#m674AttModal .m674a-sub{flex:0 0 auto;display:flex;align-items:center;justify-content:space-between;gap:6px;font-size:10.5px;font-weight:800;color:#8a6a44;}' +
        '#m674AttModal .m674a-sub #m674AttHotel{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}' +
        '#m674AttModal .m674a-body{flex:1 1 auto;min-height:0;overflow-y:auto;overscroll-behavior:contain;touch-action:pan-y;' +
        'display:flex;flex-direction:column;gap:8px;padding:1px 1px 2px;}' +
        '#m674AttModal .m674a-body .m674a-cell{min-height:56px;}' +
        '#m674AttModal .m674a-msg{font-size:10.5px;font-weight:800;color:#7a5a3a;text-align:center;line-height:1.4;word-break:keep-all;min-height:14px;}' +
        '#m674AttModal .m674a-msg.warn{color:#c9583f;}' +
        '#m674AttModal .m674a-action{flex:0 0 auto;width:100%;min-height:46px;border-radius:14px;border:none;cursor:pointer;' +
        'background:linear-gradient(180deg,#e2704f,#c9583f);color:#fff;font-family:Jua,Pretendard,sans-serif;font-size:16px;letter-spacing:.2px;' +
        'box-shadow:0 3px 0 #a03f2b;-webkit-tap-highlight-color:transparent;}' +
        '#m674AttModal .m674a-action:active{transform:translateY(2px);box-shadow:0 1px 0 #a03f2b;}' +
        '#m674AttModal .m674a-action:disabled{background:#e6d7c0;color:#9a8468;box-shadow:0 2px 0 #cbb595;cursor:default;transform:none;}' +
        '#m674AttModal .m674a-action[data-mode="draw"]{background:linear-gradient(180deg,#f6a53a,#e8862a);box-shadow:0 3px 0 #a85f12;}' +
        '#m674AttModal .m674a-reelwrap{display:flex;flex-direction:column;gap:6px;padding:8px;border-radius:16px;border:1.5px solid #ebd3ab;background:#fffaf1;}' +
        '#m674AttModal .m674a-reelwrap[hidden]{display:none!important;}' +
        '#m674AttModal .m674a-reel-ttl{font-family:Jua,Pretendard,sans-serif;font-size:14px;color:#5a3a1c;text-align:center;line-height:1.1;}' +
        '#m674AttModal #m674ReelCanvas{width:100%;height:auto;aspect-ratio:5/2;border-radius:12px;border:1.5px solid #e3c193;display:block;background:#fff8ea;}' +
        '#m674AttModal .m674a-result{display:flex;flex-direction:column;gap:5px;padding:8px;border-radius:14px;' +
        'border:1.5px solid #f0b56a;background:linear-gradient(180deg,#fff7ea,#ffeed3);}' +
        '#m674AttModal .m674a-result[hidden]{display:none!important;}' +
        '#m674AttModal .m674a-res-ttl{font-family:Jua,Pretendard,sans-serif;font-size:14px;color:#7a4a1c;text-align:center;line-height:1.2;}' +
        '#m674AttModal .m674a-res-ttl b{color:#c9583f;}' +
        '#m674AttModal .m674a-res-main{display:flex;align-items:center;gap:8px;}' +
        '#m674AttModal .m674a-res-face{flex:0 0 auto;width:64px;height:64px;border-radius:16px;overflow:hidden;border:1.5px solid #e3c193;background:#fff;display:flex;align-items:center;justify-content:center;}' +
        '#m674AttModal .m674a-res-face .m661-mini{width:64px!important;height:64px!important;display:block;}' +
        '#m674AttModal .m674a-res-face img{width:100%;height:100%;object-fit:cover;display:block;}' +
        '#m674AttModal .m674a-face-emo{font-size:32px;line-height:1;}' +
        '#m674AttModal .m674a-res-info{flex:1;min-width:0;display:flex;flex-direction:column;gap:3px;}' +
        '#m674AttModal .m674a-res-name{font-size:13px;font-weight:900;color:#4a2e16;line-height:1.2;}' +
        '#m674AttModal .m674a-res-name small{font-size:10.5px;font-weight:800;color:#8a6a44;}' +
        '#m674AttModal .m674a-res-sub{font-size:9.5px;font-weight:800;color:#b47a0e;line-height:1.25;}' +
        '#m674AttModal .m674a-res-stats{display:flex;flex-wrap:wrap;gap:3px;}' +
        '#m674AttModal .m674a-st{font-size:8.5px;font-weight:800;color:#6a5948;background:#fff;border:1px solid #ecd3a8;border-radius:7px;padding:1px 4px;white-space:nowrap;}' +
        '#m674AttModal .m674a-st b{color:#4a2e16;}' +
        '#m674AttModal .m674a-res-foot{font-size:9.5px;font-weight:800;color:#4a7a3b;text-align:center;line-height:1.35;word-break:keep-all;}' +
        '#m674AttModal .m674a-close{flex:0 0 auto;width:100%;min-height:42px;border-radius:14px;border:none;cursor:pointer;' +
        'background:linear-gradient(180deg,#e2704f,#c9583f);color:#fff;font-family:Jua,Pretendard,sans-serif;font-size:15px;letter-spacing:.3px;' +
        'box-shadow:0 3px 0 #a03f2b;-webkit-tap-highlight-color:transparent;}' +
        '#m674AttModal .m674a-close:active{transform:translateY(2px);box-shadow:0 1px 0 #a03f2b;}' +
        '@media (max-height:520px){#m674AttModal .m674a-card{max-height:94vh;padding:10px 10px 8px;gap:6px;border-radius:20px;}' +
        '#m674AttModal .m674a-ttl{font-size:16px;}#m674AttModal .m674a-close{min-height:38px;font-size:13px;}' +
        '#m674AttModal .m674a-body .m674a-cell{min-height:48px;}}' +
        '@media (max-height:700px){#m674AttInline .m674a-cell{min-height:45px;}}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { A.stats.errors++; A.lastError = String(e && e.message || e); }
  }

  /* =====================================================================
   * 셀 렌더 (인라인/모달 공용)
   * ===================================================================== */
  function cellsHtml(prefix, st, today, animDay) {
    var h = '';
    for (var d = 1; d <= 7; d++) {
      var done = st.day >= d;
      var jack = (d === 7);
      var canToday = (!done && !st.drawReady && st.day === d - 1 && st.lastStampDate !== today);
      var drawTile = (jack && st.drawReady);
      var just = (animDay === d);
      var cls = 'm674a-cell' + (done ? ' done' : '') + (canToday ? ' next' : '') + (jack ? ' jack' : '') + (drawTile ? ' ready' : '') + (just ? ' just' : '');
      var stampTxt = jack ? '완주' : '출석';
      var inner = '<span class="m674a-cday">' + d + '일' + (jack ? '차' : '') + (canToday ? ' · 오늘' : '') + '</span>' +
        (done ? '<span class="m674a-stamp">' + stampTxt + '</span>' : '<span class="m674a-cico">' + (canToday ? '👆' : (jack ? '🎰' : '🎁')) + '</span>') +
        '<span class="m674a-crew">' + (done ? (jack ? (drawTile ? '뽑기 GO!' : '완주!') : '완료') : (jack ? '직원 뽑기' : '+1,000')) + '</span>' +
        (just ? '<b class="m674a-bang">쾅!</b>' : '');
      if (canToday) h += '<button type="button" class="' + cls + '" id="' + prefix + 'Cell' + d + '" data-m674stamp="' + d + '" aria-label="' + d + '일차 출석 도장 찍기">' + inner + '</button>';
      else if (drawTile) h += '<button type="button" class="' + cls + '" id="' + prefix + 'Cell' + d + '" data-m674draw="1" aria-label="7일 완주 랜덤 직원 뽑기 열기">' + inner + '</button>';
      else h += '<div class="' + cls + '" id="' + prefix + 'Cell' + d + '" data-m674day="' + d + '">' + inner + '</div>';
    }
    var extra;
    if (st.day >= 7 && st.drawReady) extra = '<span class="m674a-wkbadge ready"><span class="m674a-wk-t">7일 완주</span><span class="m674a-wk-s">뽑기 열림</span></span>';
    else extra = '<span class="m674a-wkbadge"><span class="m674a-wk-t">' + st.week + '주차</span><span class="m674a-wk-s">7일 완주</span></span>';
    h += '<div class="m674a-cell m674a-cell-info">' + extra + '</div>';
    return h;
  }
  function weekLabel(st) { return st.week + '주차 · ' + (st.day >= 7 ? '7일 완주!' : (st.day + '/7일')); }
  function inlineMsg(st, today) {
    if (st.drawReady) return '🎉 7일 완주! 🎰 랜덤 직원 뽑기 버튼을 눌러 보세요!';
    if (st.lastStampDate === today) {
      if (st.day === 0) return '🎉 이번 주 완주! 새 주차 도장은 내일부터 찍을 수 있어요';
      return '✅ 오늘 ' + st.day + '일차 도장 완료! 내일 또 찍어요';
    }
    return '오늘 ' + (st.day + 1) + '일차 도장을 찍어 보세요 · 7일 완주하면 🎰 랜덤 직원!';
  }
  function modalMsg(st, today) {
    if (A.rolling) return '🎰 랜덤 직원이 나오는 중...';
    if (st.drawReady) return '🎉 7일 완주! 🎰 랜덤 직원 뽑기 버튼을 눌러 주세요';
    if (st.lastStampDate === today) {
      if (st.day === 0) return '🎉 이번 주 완주! 새 주차 도장은 내일부터 찍을 수 있어요.';
      return '✅ 오늘 도장 완료! 같은 날에는 한 번만 찍을 수 있어요.';
    }
    return '오늘 ' + (st.day + 1) + '일차 도장을 찍어 보세요! (1일 1회 · 매일 자정 갱신)';
  }
  function actionState(st, today) {
    if (A.rolling) return { text: '🎰 뽑는 중...', disabled: true, mode: 'rolling' };
    if (st.drawReady) return { text: '🎰 랜덤 직원 뽑기', disabled: false, mode: 'draw' };
    if (st.lastStampDate === today) {
      if (st.day === 0) return { text: '🎉 완주 완료! 내일부터 새 주차 도장', disabled: true, mode: 'done' };
      return { text: '✅ 오늘 출석 완료! 내일 또 만나요', disabled: true, mode: 'done' };
    }
    return { text: '🎁 오늘 ' + (st.day + 1) + '일차 도장 찍기', disabled: false, mode: 'stamp' };
  }

  function spawnAnim(cellId, day) {
    try {
      var el = document.getElementById(cellId);
      if (!el) return;
      el.classList.add('just');
      if (!el.querySelector('.m674a-bang')) {
        var b = document.createElement('b'); b.className = 'm674a-bang'; b.textContent = '쾅!'; el.appendChild(b);
      }
      for (var i = 0; i < 8; i++) {
        var p = document.createElement('i'); p.className = 'm674a-p';
        var ang = (Math.PI * 2 * i) / 8 + (day % 2 ? 0.35 : 0);
        var dist = 20 + (i % 3) * 8;
        p.style.setProperty('--dx', Math.round(Math.cos(ang) * dist) + 'px');
        p.style.setProperty('--dy', Math.round(Math.sin(ang) * dist) + 'px');
        p.style.animationDelay = (i * 16) + 'ms';
        el.appendChild(p);
      }
    } catch (e) {}
  }

  /* =====================================================================
   * 타이틀 인라인 출석판
   * ===================================================================== */
  function ensureInline() {
    try {
      var ex = document.getElementById(INLINE_ID);
      if (ex) { ensureBanner(); return ex; }
      var card = document.querySelector('#m34Intro .m34-intro-card');
      if (!card) return null;
      var box = document.createElement('div');
      box.id = INLINE_ID; box.className = 'm674a-inline';
      box.innerHTML = '<div class="m674a-inline-head"><span class="m674a-inline-ttl">🎁 주간 출석 도장</span><span class="m674a-inline-week" id="m674InWeek">1주차 · 0/7일</span></div>' +
        '<div class="m674a-grid" id="m674InGrid"></div>' +
        '<div class="m674a-inline-msg" id="m674InMsg"></div>';
      var start = document.getElementById('m34StartBtn');
      if (start && start.parentNode === card) card.insertBefore(box, start.nextSibling); else card.appendChild(box);
      box.addEventListener('click', function (ev) {
        try {
          var t = ev.target;
          var b = t && t.closest ? t.closest('[data-m674stamp]') : null;
          if (b) { ev.preventDefault(); ev.stopPropagation(); onCellClick(parseInt(b.getAttribute('data-m674stamp'), 10), 'inline'); return; }
          var dr = t && t.closest ? t.closest('[data-m674draw]') : null;
          if (dr) { ev.preventDefault(); ev.stopPropagation(); openAtt('manual-draw'); return; }
        } catch (e) {}
      });
      /* 도장 칸 pointer/touch 가 타이틀 핸들러로 새지 않게 (M6.7.5) */
      ['pointerdown', 'pointerup', 'touchstart', 'touchend'].forEach(function (n) {
        box.addEventListener(n, function (ev) { try { ev.stopPropagation(); } catch (e) {} }, { passive: true });
      });
      ensureBanner();
      return box;
    } catch (e) { A.stats.errors++; A.lastError = String(e && e.message || e); return null; }
  }

  /* ---------- M6.7.5 — 타이틀 이벤트 안내 배너 ---------- */
  function ensureBanner() {
    try {
      var ex = document.getElementById(EVENT_ID);
      if (ex) return ex;
      var inline = document.getElementById(INLINE_ID);
      if (!inline || !inline.parentNode) return null;
      var btn = document.createElement('button');
      btn.type = 'button'; btn.id = EVENT_ID; btn.className = 'm674e-banner';
      btn.setAttribute('aria-label', '출석 도장 이벤트 — 탭하면 오늘 도장 확인');
      btn.innerHTML = '<span class="m674e-top"><span class="m674e-chip">🎉 EVENT</span><span class="m674e-status" id="m674EventStatus"></span></span>' +
        '<span class="m674e-main">출석 도장 찍고 매일 +1,000원!</span>' +
        '<span class="m674e-sub">7일 완주하면 🎰 랜덤 직원!</span>';
      inline.parentNode.insertBefore(btn, inline);
      btn.addEventListener('click', function (ev) {
        try { ev.preventDefault(); ev.stopPropagation(); ev.stopImmediatePropagation && ev.stopImmediatePropagation(); } catch (e0) {}
        A.bannerTaps++;
        try {
          var st = A.state || (A.state = loadAtt());
          A.state = st;
          onCellClick((st.drawReady || st.day >= 7) ? 7 : (st.day + 1), 'banner');
        } catch (e1) { A.stats.errors++; A.lastError = String(e1 && e1.message || e1); }
      });
      ['pointerdown', 'pointerup', 'touchstart', 'touchend'].forEach(function (n) {
        btn.addEventListener(n, function (ev) { try { ev.stopPropagation(); } catch (e) {} }, { passive: true });
      });
      return btn;
    } catch (e) { A.stats.errors++; A.lastError = String(e && e.message || e); return null; }
  }
  function renderBanner(st, today) {
    try {
      var b = ensureBanner(); if (!b) return;
      var statusEl = document.getElementById('m674EventStatus');
      var drawReady = !!(st.drawReady || st.day >= 7);
      var stampedToday = (st.lastStampDate === today);
      var canToday = (!drawReady && !stampedToday);
      var done = (stampedToday && !drawReady);
      if (b.classList) {
        b.classList.toggle('can', canToday);
        b.classList.toggle('done', done);
        b.classList.toggle('draw', drawReady);
      }
      if (statusEl) statusEl.textContent = drawReady ? '🎰 뽑기 가능' : (stampedToday ? '오늘 완료 · 내일 또 와요!' : '오늘 가능');
      b.setAttribute('data-state', drawReady ? 'draw' : (stampedToday ? 'done' : 'can'));
    } catch (e) { A.stats.errors++; }
  }

  function renderInline(st, today, animDay) {
    try {
      var box = ensureInline(); if (!box) return;
      var wk = document.getElementById('m674InWeek'); if (wk) wk.textContent = weekLabel(st);
      var grid = document.getElementById('m674InGrid'); if (grid) grid.innerHTML = cellsHtml('m674In', st, today, animDay);
      var msg = document.getElementById('m674InMsg');
      if (msg) { msg.textContent = (A.lastMsg && (nowMs() - A.lastMsgAt < 2200)) ? A.lastMsg : inlineMsg(st, today); msg.style.color = (A.lastMsg && (nowMs() - A.lastMsgAt < 2200)) ? '#c9583f' : ''; }
      renderBanner(st, today);
      if (animDay) spawnAnim('m674InCell' + animDay, animDay);
    } catch (e) { A.stats.errors++; }
  }

  /* =====================================================================
   * 확인 모달
   * ===================================================================== */
  /* M6.7.6 — `1일차` ~ `7일차` + `DAY 1` ~ `DAY 7` 커스텀 둥근 배지 (달력 이모지 대체) */
  function confirmBadgeHtml(day) {
    var d = Math.max(1, Math.min(7, parseInt(day, 10) || 1));
    return '<span class="m674a-cf-ico">' + STAMP_SVG + '</span>' +
      '<span class="m674a-cf-txt"><span class="m674a-cf-day" id="m674AttConfirmDay">' + d + '일차</span>' +
      '<span class="m674a-cf-en" id="m674AttConfirmDayEn">' + (d === 7 ? '완주 · DAY 7' : 'DAY ' + d) + '</span></span>';
  }
  function ensureConfirm() {
    try {
      var el = document.getElementById(CONFIRM_ID);
      if (el) return el;
      el = document.createElement('div');
      el.id = CONFIRM_ID; el.className = 'm674a-confirm'; el.hidden = true;
      el.setAttribute('role', 'dialog'); el.setAttribute('aria-modal', 'true');
      el.setAttribute('aria-label', '출석 도장 적용 확인');
      el.innerHTML = '' +
        '<div class="m674a-cf-dim" id="m674AttConfirmDim" aria-hidden="true"></div>' +
        '<div class="m674a-cf-card" role="document">' +
          '<div class="m674a-cf-badge" id="m674AttConfirmEmoji" aria-hidden="true"></div>' +
          '<div class="m674a-cf-ttl" id="m674AttConfirmTitle">출석 도장</div>' +
          '<div class="m674a-cf-msg" id="m674AttConfirmMsg"></div>' +
          '<div class="m674a-cf-rew"><span>보상</span><span id="m674AttConfirmRew"></span></div>' +
          '<div class="m674a-cf-btns">' +
            '<button type="button" class="m674a-cbtn cancel" id="m674AttConfirmCancel">취소</button>' +
            '<button type="button" class="m674a-cbtn ok" id="m674AttConfirmOk">적용하기</button>' +
          '</div>' +
        '</div>';
      document.body.appendChild(el);
      /* M6.7.5 — 확인 모달 내부/배경 전파 차단 + 열림 직후 350ms 배경 탭 무시 */
      var cfCard = el.querySelector('.m674a-cf-card');
      if (cfCard) {
        cfCard.addEventListener('click', function (ev) { try { ev.stopPropagation(); } catch (eC) {} });
        ['pointerdown', 'pointerup', 'touchstart', 'touchend'].forEach(function (n) {
          cfCard.addEventListener(n, function (ev) { try { ev.stopPropagation(); } catch (eC) {} }, { passive: true });
        });
      }
      ['pointerdown', 'pointerup', 'touchstart', 'touchend'].forEach(function (n) {
        el.addEventListener(n, function (ev) { try { ev.stopPropagation(); } catch (eC) {} }, { passive: true });
      });
      var cancel = document.getElementById('m674AttConfirmCancel');
      if (cancel) cancel.addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {} closeConfirm('cancel'); });
      var ok = document.getElementById('m674AttConfirmOk');
      if (ok) ok.addEventListener('click', function (ev) {
        try { ev.preventDefault(); ev.stopPropagation(); } catch (e1) {}
        var d = A.pendingDay;
        closeConfirm('ok');
        applyStamp(d, { from: 'confirm' });
      });
      el.addEventListener('click', function (ev) {
        try {
          var t = ev.target;
          if (t === el || (t && t.id === 'm674AttConfirmDim')) {
            if (nowMs() - A.confirmOpenedAt < 350) return; /* 열기를 유발한 같은 탭/합성 클릭 무시 */
            closeConfirm('backdrop');
          }
        } catch (e2) {}
      });
      return el;
    } catch (e) { A.stats.errors++; A.lastError = String(e && e.message || e); return null; }
  }
  function openConfirm(day) {
    try {
      injectStyle(); ensureConfirm();
      var el = document.getElementById(CONFIRM_ID); if (!el) return false;
      var st = A.state || (A.state = loadAtt());
      var today = todayKST();
      if (st.drawReady || st.day >= 7) { openAtt('ready'); return false; }
      if (st.lastStampDate === today) { A.stats.blocked++; flashMsg('🌙 오늘은 이미 도장을 찍었어요! 내일 또 만나요'); return false; }
      if (day !== st.day + 1) { A.stats.blocked++; return false; }
      A.pendingDay = day;
      var name = activeHotelName();
      document.getElementById('m674AttConfirmEmoji').innerHTML = confirmBadgeHtml(day);
      document.getElementById('m674AttConfirmTitle').textContent = (day === 7) ? '7일차 완주 출석 도장' : (day + '일차 출석 도장');
      document.getElementById('m674AttConfirmMsg').textContent = '지금 선택한 호텔(\'' + name + '\')에 적용할까요?';
      document.getElementById('m674AttConfirmRew').textContent = (day === 7) ? '🎰 랜덤 직원 1명 뽑기' : '현금 +1,000원';
      el.hidden = false;
      A.confirmOpen = true;
      A.confirmOpenedAt = nowMs();
      A.openedFrom = introVisible() ? 'title' : 'game';
      A.stats.confirms++;
      return true;
    } catch (e) { A.stats.errors++; A.lastError = String(e && e.message || e); return false; }
  }
  function closeConfirm(by) {
    try {
      var el = document.getElementById(CONFIRM_ID);
      if (!el || el.hidden) { A.confirmOpen = false; return false; }
      el.hidden = true; A.confirmOpen = false;
      if (by === 'cancel' || by === 'backdrop') A.stats.cancels++;
      return true;
    } catch (e) { return false; }
  }

  /* =====================================================================
   * 출석판 이벤트 모달
   * ===================================================================== */
  function ensureAttModal() {
    try {
      var el = document.getElementById(MODAL_ID);
      if (el) return el;
      el = document.createElement('div');
      el.id = MODAL_ID; el.className = 'm674a-modal'; el.hidden = true;
      el.setAttribute('role', 'dialog'); el.setAttribute('aria-modal', 'true');
      el.setAttribute('aria-label', '주간 출석 도장');
      el.innerHTML = '' +
        '<div class="m674a-dim" id="m674AttDim" aria-hidden="true"></div>' +
        '<div class="m674a-card" role="document">' +
          '<div class="m674a-head">' +
            '<div class="m674a-ttl">🎁 출석 도장</div>' +
            '<button type="button" class="m674a-x" id="m674AttX" aria-label="출석 도장 닫기">✕</button>' +
          '</div>' +
          '<div class="m674a-sub"><span id="m674AttWeek">1주차 · 0/7일</span><span id="m674AttHotel"></span></div>' +
          '<div class="m674a-body" id="m674AttBody">' +
            '<div class="m674a-grid" id="m674AttBoard"></div>' +
            '<div class="m674a-msg" id="m674AttMsg"></div>' +
            '<button type="button" class="m674a-action" id="m674AttAction">🎁 오늘 도장 찍기</button>' +
            '<div class="m674a-reelwrap" id="m674AttReelWrap" hidden>' +
              '<div class="m674a-reel-ttl" id="m674AttReelTtl">🎰 랜덤 직원 뽑기</div>' +
              '<canvas id="' + CANVAS_ID + '" width="600" height="240"></canvas>' +
              '<div class="m674a-result" id="m674AttResult" hidden></div>' +
            '</div>' +
          '</div>' +
          '<button type="button" class="m674a-close" id="m674AttClose">닫기</button>' +
        '</div>';
      document.body.appendChild(el);
      var x = document.getElementById('m674AttX');
      if (x) x.addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e2) {} closeAtt('x'); });
      var cb = document.getElementById('m674AttClose');
      if (cb) cb.addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e3) {} closeAtt('button'); });
      el.addEventListener('click', function (ev) {
        try { var t = ev.target; if (t === el || (t && t.id === 'm674AttDim')) closeAtt('backdrop'); } catch (e4) {}
      });
      var board = document.getElementById('m674AttBoard');
      if (board) board.addEventListener('click', function (ev) {
        try {
          var t = ev.target;
          var b = t && t.closest ? t.closest('[data-m674stamp]') : null;
          if (b) { ev.preventDefault(); ev.stopPropagation(); onCellClick(parseInt(b.getAttribute('data-m674stamp'), 10), 'modal'); return; }
          var dr = t && t.closest ? t.closest('[data-m674draw]') : null;
          if (dr) { ev.preventDefault(); ev.stopPropagation(); startDraw(); return; }
        } catch (e5) {}
      });
      var act = document.getElementById('m674AttAction');
      if (act) act.addEventListener('click', function (ev) {
        try {
          ev.preventDefault(); ev.stopPropagation();
          var st = A.state || (A.state = loadAtt());
          var mode = act.getAttribute('data-mode');
          if (mode === 'draw') { startDraw(); return; }
          if (mode === 'stamp') { openConfirm(st.day + 1); return; }
          if (mode === 'done') { flashMsg('🌙 오늘은 이미 도장을 찍었어요! 내일 또 만나요'); A.stats.blocked++; }
        } catch (e6) {}
      });
      return el;
    } catch (e) { A.stats.errors++; A.lastError = String(e && e.message || e); return null; }
  }

  function resultHtml(res, isRecent) {
    if (!res) return '';
    var stats = res.stats || {};
    var keys = ['cook', 'kind', 'clean', 'repair', 'manage'];
    var labels = { cook: '요리', kind: '친절', clean: '청소', repair: '수리', manage: '경영' };
    var emos = { cook: '🍳', kind: '😊', clean: '🧹', repair: '🔧', manage: '📊' };
    try { if (typeof M34_STAT_KEYS !== 'undefined') keys = M34_STAT_KEYS.slice(); } catch (e0) {}
    try { if (typeof M34_STAT_LABEL !== 'undefined') labels = M34_STAT_LABEL; } catch (e1) {}
    try { if (typeof M34_STAT_EMOJI !== 'undefined') emos = M34_STAT_EMOJI; } catch (e2) {}
    var stHtml = '';
    for (var i = 0; i < keys.length; i++) {
      var k = keys[i];
      stHtml += '<span class="m674a-st">' + (emos[k] || '') + ' ' + (labels[k] || k) + ' <b>' + (Number(stats[k]) || 0) + '</b></span>';
    }
    var starN = Math.max(1, Math.min(5, parseInt(res.star, 10) || 1));
    var stars = '★'.repeat(starN) + '☆'.repeat(5 - starN);
    var face = '';
    try { if (A.lastStaffObj && window.__HA_M661__ && __HA_M661__.staffFaceHtml) face = __HA_M661__.staffFaceHtml(A.lastStaffObj, 64); } catch (e3) {}
    if (!face) face = '<span class="m674a-face-emo">' + (res.emoji || '👤') + '</span>';
    return '<div class="m674a-res-ttl">' + (isRecent ? '🎉 당첨 결과 · ' : '🎉 당첨! ') + '<b>' + escH(res.name) + '</b> ' + stars + '</div>' +
      '<div class="m674a-res-main">' +
        '<div class="m674a-res-face">' + face + '</div>' +
        '<div class="m674a-res-info">' +
          '<div class="m674a-res-name">' + escH(res.name) + ' <small>' + (res.emoji || '') + ' ' + escH(res.roleLabel || '') + '</small></div>' +
          '<div class="m674a-res-sub">' + stars + ' · 숙련 ' + (res.skill || res.star) + ' · 일당 ' + fmt(res.wagePerDay) + '원</div>' +
          '<div class="m674a-res-stats">' + stHtml + '</div>' +
        '</div>' +
      '</div>' +
      '<div class="m674a-res-foot">✅ 내 호텔 직원 명단에 합류! 저장했어요. 다음 주가 시작됩니다!</div>';
  }

  function renderModal(st, today, animDay) {
    try {
      var modal = document.getElementById(MODAL_ID);
      if (!modal || modal.hidden) return;
      var wk = document.getElementById('m674AttWeek'); if (wk) wk.textContent = weekLabel(st);
      var ht = document.getElementById('m674AttHotel'); if (ht) ht.textContent = '🏨 ' + activeHotelName();
      var board = document.getElementById('m674AttBoard'); if (board) board.innerHTML = cellsHtml('m674Att', st, today, animDay);
      var msg = document.getElementById('m674AttMsg');
      if (msg) {
        var flash = (A.lastMsg && (nowMs() - A.lastMsgAt < 2200));
        msg.textContent = flash ? A.lastMsg : modalMsg(st, today);
        msg.className = 'm674a-msg' + (flash ? ' warn' : '');
      }
      var act = actionState(st, today);
      var btn = document.getElementById('m674AttAction');
      if (btn) { btn.textContent = act.text; btn.disabled = !!act.disabled; btn.setAttribute('data-mode', act.mode); }
      var wrap = document.getElementById('m674AttReelWrap');
      var resBox = document.getElementById('m674AttResult');
      var showReel = (A.rolling || A.showResult);
      if (wrap) wrap.hidden = !showReel;
      var res = A.showResult ? (A.lastResult || st.lastDraw) : null;
      var recentRes = (!A.showResult && st.lastDraw) ? st.lastDraw : null;
      if (resBox) {
        if (res) { resBox.hidden = false; resBox.innerHTML = resultHtml(res, false); }
        else if (recentRes && !st.drawReady) { resBox.hidden = false; resBox.innerHTML = resultHtml(recentRes, true); }
        else { resBox.hidden = true; resBox.innerHTML = ''; }
      }
      if (showReel) { try { drawReel(A.rolling ? (nowMs() - A.rollStart) : A.rollDur); } catch (eR) {} }
      if (animDay) spawnAnim('m674AttCell' + animDay, animDay);
    } catch (e) { A.stats.errors++; }
  }

  function renderAll() {
    var st = A.state || (A.state = loadAtt());
    var today = todayKST();
    var animDay = (A.stampAnim && (nowMs() - A.stampAnim.at) < 1000) ? A.stampAnim.day : 0;
    renderInline(st, today, animDay);
    renderModal(st, today, animDay);
  }

  /* =====================================================================
   * 열기 / 닫기
   * ===================================================================== */
  function openAtt(reason) {
    try {
      injectStyle(); ensureInline(); ensureAttModal(); ensureConfirm();
      var modal = document.getElementById(MODAL_ID);
      if (!modal) return false;
      if (!A.isOpen) A.stats.opens++;
      if (reason === 'auto') A.stats.autoOpens++;
      A.openedFrom = introVisible() ? 'title' : 'game';
      A.openReason = reason || 'api';
      A.isOpen = true;
      A.state = loadAtt();
      modal.hidden = false;
      renderAll();
      try { var body = document.getElementById('m674AttBody'); if (body) body.scrollTop = 0; } catch (eS) {}
      return true;
    } catch (e) { A.stats.errors++; A.lastError = String(e && e.message || e); return false; }
  }
  function closeAtt(by) {
    try {
      if (A.rolling) return false; /* 회전 중에는 닫기 잠금 */
      var modal = document.getElementById(MODAL_ID);
      if (A.confirmOpen) closeConfirm('cancel');
      if (!modal || modal.hidden) { A.isOpen = false; return false; }
      modal.hidden = true;
      A.isOpen = false;
      A.showResult = false;
      A.stats.closes++;
      A.lastCloseBy = by || 'api';
      return true;
    } catch (e) { A.stats.errors++; return false; }
  }

  function flashMsg(text) {
    A.lastMsg = text; A.lastMsgAt = nowMs();
    try {
      var st = A.state || (A.state = loadAtt());
      var today = todayKST();
      var animDay = (A.stampAnim && (nowMs() - A.stampAnim.at) < 1000) ? A.stampAnim.day : 0;
      renderInline(st, today, animDay);
      renderModal(st, today, animDay);
    } catch (e) {}
  }

  /* =====================================================================
   * 도장 찍기
   * ===================================================================== */
  function onCellClick(day, src) {
    var st = A.state || (A.state = loadAtt());
    A.state = st;
    var today = todayKST();
    if (st.drawReady || st.day >= 7) { openAtt('ready'); return; }
    if (st.lastStampDate === today) { A.stats.blocked++; flashMsg('🌙 오늘은 이미 도장을 찍었어요! 내일 또 만나요'); return; }
    if (day !== st.day + 1) { A.stats.blocked++; return; }
    openConfirm(day);
  }

  /* M6.7.6 — 보상 적용·저장 직후 HUD 와 타이틀 호텔 슬롯 카드 잔액을 '한 함수'로 즉시 동기화 (reload 불필요) */
  function refreshBalanceUi() {
    try { if (typeof updateHud === 'function') updateHud(); } catch (e0) {}
    try { if (window.__HA_M34__ && typeof window.__HA_M34__.refreshIntro === 'function') window.__HA_M34__.refreshIntro(); } catch (e1) {}
  }

  function applyStamp(day, opts) {
    try {
      opts = opts || {};
      var st = A.state || (A.state = loadAtt());
      A.state = st;
      var today = todayKST();
      if (st.drawReady || st.day >= 7) { A.stats.blocked++; return { ok: false, reason: 'drawReady' }; }
      if (st.lastStampDate === today) { A.stats.blocked++; return { ok: false, reason: 'already' }; }
      if (day !== st.day + 1) { A.stats.blocked++; return { ok: false, reason: 'order' }; }
      st.day = day;
      st.dates.push(today);
      st.lastStampDate = today;
      st.totals.stamps = (st.totals.stamps || 0) + 1;
      var cash = 0;
      if (day <= 6) {
        cash = DAY_CASH;
        try { G.cash = Math.round(((Number(G.cash) || 0) + cash) * 100) / 100; } catch (eC) {}
      } else {
        st.drawReady = true;
      }
      A.stats.stamps++;
      A.stampAnim = { day: day, at: nowMs() };
      saveAtt(st);
      try { if (typeof saveState === 'function') saveState(true); } catch (eS) {}
      try { refreshBalanceUi(); } catch (eU) {}
      try { if (typeof renderStrip === 'function') renderStrip(); } catch (eR) {}
      var toastMsg = (day <= 6) ? ('🎁 ' + day + '일차 출석 도장! +1,000원') : '🎉 7일 완주! 🎰 랜덤 직원 뽑기 열림!';
      try { if (typeof showToast === 'function') showToast(toastMsg); } catch (eT) {}
      try { if (typeof AudioFX !== 'undefined' && AudioFX.play) AudioFX.play(day <= 6 ? 'ding' : 'fanfare'); } catch (eA) {}
      A.lastAction = { day: day, cash: cash, week: st.week, at: Date.now() };
      A.lastMsg = ''; A.lastMsgAt = 0;
      renderAll();
      if (day === 7) openAtt('week7');
      return { ok: true, day: day, cash: cash, drawReady: !!st.drawReady, week: st.week };
    } catch (e) { A.stats.errors++; A.lastError = String(e && e.message || e); return { ok: false, reason: 'error' }; }
  }

  /* =====================================================================
   * 7일차 🎰 랜덤 직원 뽑기 — 슬롯 릴 + 실제 직원 생성
   * ===================================================================== */
  function pickWinner() {
    var r = rnd(), acc = 0, star = 1;
    for (var i = 0; i < STAR_W.length; i++) { acc += STAR_W[i].w; if (r * 100 <= acc) { star = STAR_W[i].s; break; } }
    var pool = [];
    for (var j = 0; j < ROLE_POOL.length; j++) {
      var role = ROLE_POOL[j];
      var ok = false;
      try { ok = (typeof ROLE_INFO !== 'undefined' && ROLE_INFO && ROLE_INFO[role]); } catch (e) { ok = false; }
      if (ok) pool.push(role);
    }
    if (!pool.length) pool = ['reception'];
    var role2 = pool[Math.floor(rnd() * pool.length) % pool.length];
    return { star: star, role: role2 };
  }

  function rrA(c, x, y, w, h, r) {
    r = Math.min(r, w / 2, h / 2);
    c.beginPath();
    c.moveTo(x + r, y);
    c.arcTo(x + w, y, x + w, y + h, r);
    c.arcTo(x + w, y + h, x, y + h, r);
    c.arcTo(x, y + h, x, y, r);
    c.arcTo(x, y, x + w, y, r);
    c.closePath();
  }
  function drawReelSym(c, sym, ci, cx, cy, win) {
    c.textAlign = 'center'; c.textBaseline = 'middle';
    if (ci === 0) {
      c.font = '600 46px "Apple Color Emoji","Noto Color Emoji","Segoe UI Emoji",sans-serif';
      c.fillStyle = '#4a2e16';
      c.fillText(sym, cx, cy);
    } else if (ci === 1) {
      c.font = '800 30px Pretendard, "Noto Sans KR", sans-serif';
      c.fillStyle = win ? '#d99a1f' : '#c9a45a';
      c.fillText(sym, cx, cy);
    } else {
      c.font = '800 40px Jua, Pretendard, "Noto Sans KR", sans-serif';
      var s = 40; while (s > 16) { c.font = '800 ' + s + 'px Jua, Pretendard, "Noto Sans KR", sans-serif'; if (c.measureText(sym).width <= 172) break; s -= 2; }
      c.fillStyle = win ? '#5a3a1c' : '#8a6a44';
      c.fillText(sym, cx, cy);
    }
  }
  function drawReel(elapsed) {
    var cv = document.getElementById(CANVAS_ID); if (!cv) return;
    var c = cv.getContext('2d'); if (!c) return;
    var W = 600, H = 240;
    c.clearRect(0, 0, W, H);
    var bg = c.createLinearGradient(0, 0, 0, H);
    bg.addColorStop(0, '#fff8ea'); bg.addColorStop(1, '#f4e0bc');
    c.fillStyle = bg; c.fillRect(0, 0, W, H);
    var cols = [
      { syms: roleSyms(), win: A.reelIdx[0] | 0, stop: 0.68, speed: 1.5 },
      { syms: STAR_SYMS, win: Math.max(0, Math.min(4, A.reelIdx[1] | 0)), stop: 0.84, speed: 1.9 },
      { syms: nameSyms(), win: A.reelIdx[2] | 0, stop: 1.00, speed: 2.3 }
    ];
    var colW = W / 3, tileH = 80;
    var total = A.rollDur || 2000;
    var t = Math.min(elapsed || 0, total);
    for (var ci = 0; ci < 3; ci++) {
      var col = cols[ci], x0 = ci * colW, n = col.syms.length || 1;
      var stopAt = total * col.stop;
      var stopped = (!A.rolling) || (t >= stopAt);
      c.save();
      c.beginPath(); c.rect(x0 + 4, 0, colW - 8, H); c.clip();
      if (!stopped) {
        var off = (t / 1000) * col.speed * n + ci * 1.7;
        var base = Math.floor(off), frac = off - base;
        for (var k = -1; k <= 4; k++) {
          var sym = col.syms[(((base + k) % n) + n) % n];
          drawReelSym(c, sym, ci, x0 + colW / 2, (k - frac) * tileH + 20 + tileH / 2, false);
        }
      } else {
        var wsym = col.syms[Math.max(0, Math.min(n - 1, col.win | 0))];
        drawReelSym(c, wsym, ci, x0 + colW / 2, H / 2, true);
      }
      c.restore();
      c.strokeStyle = stopped ? '#e08a2a' : '#e2b25c';
      c.lineWidth = stopped ? 5 : 3;
      rrA(c, x0 + 10, H / 2 - tileH / 2 + 4, colW - 20, tileH - 8, 16);
      c.stroke();
    }
    c.strokeStyle = 'rgba(154,102,54,.35)'; c.lineWidth = 2;
    c.beginPath(); c.moveTo(colW, 8); c.lineTo(colW, H - 8); c.moveTo(colW * 2, 8); c.lineTo(colW * 2, H - 8); c.stroke();
  }
  function stopReelLoop() {
    if (A.reelRaf) {
      try { if (typeof cancelAnimationFrame === 'function') cancelAnimationFrame(A.reelRaf); else clearTimeout(A.reelRaf); } catch (e) {}
    }
    A.reelRaf = null;
  }
  function startReelLoop() {
    stopReelLoop();
    var step = function () {
      try {
        if (!A.rolling) return;
        var el = nowMs() - A.rollStart;
        drawReel(el);
        if (el >= A.rollDur) { finishDraw(); return; }
        A.reelRaf = (typeof requestAnimationFrame === 'function') ? requestAnimationFrame(step) : setTimeout(step, 16);
      } catch (e) {
        A.stats.errors++; A.lastError = String(e && e.message || e);
        try { finishDraw(); } catch (e2) {}
      }
    };
    drawReel(0);
    A.reelRaf = (typeof requestAnimationFrame === 'function') ? requestAnimationFrame(step) : setTimeout(step, 16);
  }

  function startDraw() {
    try {
      var st = A.state || (A.state = loadAtt());
      A.state = st;
      if (A.rolling) { A.stats.drawBlocked++; return { ok: false, reason: 'rolling' }; }
      if (!st.drawReady || st.day < 7) { A.stats.drawBlocked++; return { ok: false, reason: 'notReady' }; }
      var win = pickWinner();
      var s = null;
      try {
        var info = null;
        try { info = (typeof ROLE_INFO !== 'undefined' && ROLE_INFO) ? ROLE_INFO[win.role] : null; } catch (eI) { info = null; }
        s = createStaff(win.role, { skill: win.star, silent: true });
        if (s) {
          if (typeof m34EnsureStaff === 'function') m34EnsureStaff(s);
          s.skill = win.star;
          if (info && info.wage) s.wagePerDay = Math.round(info.wage * (0.8 + 0.08 * win.star));
        }
      } catch (e) { A.stats.errors++; A.lastError = String(e && e.message || e); s = null; }
      if (!s) { A.stats.errors++; return { ok: false, reason: 'createFailed' }; }
      A.pendingStaff = s;
      A.lastStaffObj = s;
      A.rolling = true;
      A.showResult = false;
      A.lastResult = null;
      A.stats.draws++;
      A.rollDur = 1800 + Math.floor(rnd() * 400);
      A.rollStart = nowMs();
      var syms0 = roleSyms(), syms2 = nameSyms();
      var rIdx = syms0.indexOf(roleEmojiOf(win.role)); if (rIdx < 0) rIdx = 0;
      var nIdx = syms2.indexOf(s.name); if (nIdx < 0) nIdx = 0;
      A.reelIdx = [rIdx, Math.max(0, Math.min(4, win.star - 1)), nIdx];
      A.lastMsg = ''; A.lastMsgAt = 0;
      openAtt(A.isOpen ? A.openReason : 'draw');
      renderAll();
      startReelLoop();
      if (A.rollTimer) { try { clearTimeout(A.rollTimer); } catch (eT) {} }
      A.rollTimer = setTimeout(function () { try { if (A.rolling) finishDraw(); } catch (e) {} }, A.rollDur + 140);
      return { ok: true, dur: A.rollDur };
    } catch (e) { A.stats.errors++; A.lastError = String(e && e.message || e); return { ok: false, reason: 'error' }; }
  }

  function finishDraw() {
    if (!A.rolling) return false;
    A.rolling = false;
    stopReelLoop();
    if (A.rollTimer) { try { clearTimeout(A.rollTimer); } catch (e0) {} A.rollTimer = null; }
    var s = A.pendingStaff;
    var st = A.state || (A.state = loadAtt());
    A.state = st;
    if (!s) { A.pendingStaff = null; renderAll(); return false; }
    var win = {
      id: s.id, name: s.name, role: s.role, roleLabel: roleLabelOf(s.role), emoji: roleEmojiOf(s.role),
      star: s.skill || s.skill, skill: s.skill, stats: JSON.parse(JSON.stringify(s.stats || {})),
      wagePerDay: s.wagePerDay || 0, date: todayKST(), at: Date.now()
    };
    st.lastDraw = win;
    st.totals.draws = (st.totals.draws || 0) + 1;
    st.totals.weeks = (st.totals.weeks || 0) + 1;
    st.week = (st.week || 1) + 1;
    st.day = 0; st.dates = []; st.drawReady = false;
    /* lastStampDate 는 오늘 유지 → 새 주차라도 같은 날 도장 중복 차단 */
    saveAtt(st);
    try { if (typeof saveState === 'function') saveState(true); } catch (eS) {}
    try { refreshBalanceUi(); } catch (eU) {}
    try { if (typeof renderStrip === 'function') renderStrip(); } catch (eR) {}
    A.lastResult = win;
    A.pendingStaff = null;
    A.showResult = true;
    A.stats.finished++;
    try { if (typeof AudioFX !== 'undefined' && AudioFX.play) AudioFX.play('fanfare'); } catch (eA) {}
    try { if (typeof showToast === 'function') showToast('🎉 ' + win.emoji + ' ' + win.roleLabel + ' ' + win.name + ' ★' + win.star + ' 합류!'); } catch (eT) {}
    try { if (window.__HA_M51__ && window.__HA_M51__.worldBurst) window.__HA_M51__.worldBurst(s.x, s.y, win.star); } catch (eW) {}
    renderAll();
    return true;
  }

  /* =====================================================================
   * 게임 진입 시 자동 팝업 (오늘 아직 안 찍었으면)
   * ===================================================================== */
  function anyBlocking() {
    var sels = ['#modalBg.show', '#itemSheetBg:not([hidden])', '#m34Monthly:not([hidden])', '#m34Idea:not([hidden])',
      '#haDiagModal:not([hidden])', '#m34Intro:not([hidden])', '#m49Opening:not([hidden])', '.sheet-bg:not([hidden])',
      '#viewport.m50-cutting', '#m62ReviewCard:not([hidden])', '#m673NotesModal:not([hidden])', '#m664PreviewModal:not([hidden])',
      '#m674RankModal:not([hidden])', '#m674AttModal:not([hidden])', '#m674AttConfirm:not([hidden])', '#m6713HelpModal:not([hidden])'];
    for (var i = 0; i < sels.length; i++) { try { if (document.querySelector(sels[i])) return true; } catch (e) {} }
    return false;
  }
  function maybeAuto() {
    try {
      var iv = introVisible();
      if (iv) { A.wasIntro = true; A.autoDone = false; return; }
      if (!window.__HA_DIAG__ || __HA_DIAG__.s1 !== 'JS_OK') return;
      if (A.wasIntro) { A.wasIntro = false; A.pendingAuto = true; A.enterAt = nowMs(); A.bootChecked = true; }
      else if (!A.bootChecked) {
        if (!A.bootAt) A.bootAt = nowMs();
        if (nowMs() - A.bootAt >= 500) { A.bootChecked = true; A.pendingAuto = true; A.enterAt = nowMs(); }
        return;
      }
      if (!A.pendingAuto) return;
      if (A.isOpen || A.confirmOpen || A.rolling) return;
      if (nowMs() - A.enterAt < 1100) return;
      if (anyBlocking()) return;
      var st = A.state || (A.state = loadAtt());
      A.pendingAuto = false; A.autoDone = true;
      if (st.lastStampDate === todayKST() && !st.drawReady) return; /* 오늘 이미 찍음 → 자동 팝업 없음 */
      openAtt('auto');
    } catch (e) { A.stats.errors++; }
  }

  /* ---------- Escape ---------- */
  try {
    document.addEventListener('keydown', function (e) {
      if (!e) return;
      var k = e.key || e.code;
      if (!(k === 'Escape' || k === 'Esc' || k === 27)) return;
      if (A.confirmOpen) { try { e.preventDefault(); e.stopPropagation(); } catch (e0) {} closeConfirm('escape'); return; }
      if (A.isOpen) { try { e.preventDefault(); e.stopPropagation(); } catch (e1) {} closeAtt('escape'); }
    }, true);
  } catch (eK) {}

  /* ---------- 주기 점검 ---------- */
  function tick() {
    try {
      if (!document.getElementById(INLINE_ID)) ensureInline();
      else if (!document.getElementById(EVENT_ID)) ensureBanner();
      var st = A.state || (A.state = loadAtt());
      A.state = st;
      var sig = sigOf(st);
      if (sig !== A.lastSig) { A.lastSig = sig; renderAll(); }
      /* M6.7.5 — 타이틀이 '새로 나타나는 순간'(false→true)에만 자동 닫힘.
       * 이전에는 타이틀이 열려 있으면(introVisible) 매 tick 마다 확인 모달을 닫아
       * 타이틀 인라인 출석판에서 띄운 "지금 선택한 호텔('○○○')에 적용할까요?" 가 즉시 사라졌다. */
      var iv = introVisible();
      if (A.introPrev === null || A.introPrev === undefined) {
        A.introPrev = iv;
      } else if (iv && !A.introPrev) {
        if (A.isOpen && !A.rolling) closeAtt('introShown');
        if (A.confirmOpen && !A.rolling) closeConfirm('introHidden');
        A.introPrev = iv;
      } else {
        A.introPrev = iv;
      }
      maybeAuto();
    } catch (e) { A.stats.errors++; }
  }

  function boot() {
    if (boot._done) return; boot._done = true;
    try { injectStyle(); } catch (e0) {}
    try { ensureInline(); } catch (e1) {}
    try { ensureAttModal(); } catch (e2) {}
    try { ensureConfirm(); } catch (e3) {}
    try { renderAll(); } catch (e4) {}
    try { A.introPrev = introVisible(); } catch (e4b) {}
    try { setInterval(tick, 300); } catch (e5) {}
  }
  try {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
    else boot();
  } catch (eB) {}
  try { setTimeout(boot, 120); } catch (eB2) {}

  /* =====================================================================
   * 공개 API (QA·진단용)
   * ===================================================================== */
  window.__HA_M674_ATT__ = {
    build: B,
    key: KEY,
    open: function (reason) { return openAtt(reason || 'api'); },
    close: function (by) { return closeAtt(by || 'api'); },
    isOpen: function () { return !!A.isOpen; },
    isConfirmOpen: function () { return !!A.confirmOpen; },
    rolling: function () { return !!A.rolling; },
    state: function () { return JSON.parse(JSON.stringify(loadAtt())); },
    today: function () { return todayKST(); },
    setTodayForQA: function (d) { A.qaToday = (d && /^\d{4}-\d{2}-\d{2}$/.test(d)) ? d : null; A.lastSig = ''; try { renderAll(); } catch (e) {} return todayKST(); },
    clearTodayForQA: function () { A.qaToday = null; A.lastSig = ''; return todayKST(); },
    resetStateForQA: function () { try { if (typeof localStorage !== 'undefined') localStorage.removeItem(KEY); } catch (e) {} A.state = loadAtt(); A.lastSig = ''; try { renderAll(); } catch (e2) {} return true; },
    requestStamp: function (day) { return openStampConfirmSafe(day); },
    applyStamp: function (day) { return applyStamp(day, { from: 'api' }); },
    confirmOk: function () { var d = A.pendingDay; closeConfirm('ok'); return applyStamp(d, { from: 'confirm' }); },
    confirmCancel: function () { return closeConfirm('cancel'); },
    draw: function () { return startDraw(); },
    finishNow: function () { try { return finishDraw(); } catch (e) { return false; } },
    lastResult: function () { return A.lastResult ? JSON.parse(JSON.stringify(A.lastResult)) : null; },
    lastAction: function () { return A.lastAction ? JSON.parse(JSON.stringify(A.lastAction)) : null; },
    pendingDay: function () { return A.pendingDay; },
    isBannerVisible: function () { var b = document.getElementById(EVENT_ID); if (!b) return false; var r = b.getBoundingClientRect(); return r.width > 0 && r.height > 0; },
    bannerText: function () { var b = document.getElementById(EVENT_ID); return b ? b.innerText.replace(/\s+/g, ' ').trim() : ''; },
    bannerState: function () { var b = document.getElementById(EVENT_ID); return b ? (b.getAttribute('data-state') || '') : ''; },
    confirmOpenedAt: function () { return A.confirmOpenedAt; },
    bannerTaps: function () { return A.bannerTaps; },
    stats: function () { return JSON.parse(JSON.stringify(A.stats)); },
    resetStats: function () { for (var k in A.stats) A.stats[k] = 0; A.lastError = null; return true; },
    lastError: function () { return A.lastError; },
    _A: A
  };
  function openStampConfirmSafe(day) {
    try { var st = A.state || (A.state = loadAtt()); return openConfirm(day || (st.day + 1)); } catch (e) { return false; }
  }
})();
