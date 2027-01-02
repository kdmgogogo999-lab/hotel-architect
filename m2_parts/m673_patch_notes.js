/* =========================================================================
 * M6.7.3 — 타이틀 [🆕 업데이트 소식] 작은 칩 버튼 + 크림/우드 톤 공지 팝업
 *   · 타이틀(#m34Intro .m34-intro-card) 우측 상단 모서리에 작은 칩 버튼 #m673NotesBtn
 *       (DM소프트 · 타이틀 · 👀 게임 미리보기 · 💾 저장 안내와 겹침 0px · 카드 레이아웃 무변화)
 *   · 탭(순수 click · 즉시 · 트랜지션 0ms) → #m673NotesModal (크림/우드 톤 · 최신 버전부터)
 *       - v6.7.3 (최신) · v6.7.2 · v6.7.1 · v6.6.5
 *       - 닫기: [닫기] 버튼 · 배경 탭 · ✕ · Escape
 *   · 저장값·게임 로직·시작/이어하기 흐름 무간섭 (hidden 일 때 display:none 완전 격리)
 *   · 미공개(숨김) 모드 이름은 어떤 형태로도 노출하지 않는다.
 * ========================================================================= */
(function () {
  'use strict';
  if (typeof window === 'undefined' || typeof document === 'undefined') return;

  var B = 'M6.7.16';
  var BTN_ID = 'm673NotesBtn';
  var MODAL_ID = 'm673NotesModal';
  var LIST_ID = 'm673NotesList';
  var STYLE_ID = 'm673Style';

  /* 최신 버전이 맨 위 — 짧고 쉬운 핵심만 */
  var NOTES = [
    { v: 'v6.7.16', latest: true, items: [
      '🍽️ 레스토랑 손님이 식탁에 앉아 김 나는 요리를 냠냠 — 먹는 내내 볼 발그레 + "맛있다!" 말풍선이 살랑살랑!' ,
      '🍸 바에서는 반짝이는 칵테일 한 잔 · ♨️ 스파 욕조에 몸을 담그고 ~ 릴랙스 · 🏋️ 헬스장은 리듬 링과 땀방울 톡톡!',
      '🪩 댄스홀은 컬러 스포트라이트 아래 ♪♫ 신나게 · 🌇 스카이라운지는 창가 노을 감상과 📷 찰칵 · 소파·티테이블 한 잔의 여유까지!',
      '✨ 이제 모든 시설에서 "손님이 저걸 즐기고 있구나"가 한눈에 보여요 · ❓ 버튼이 추천 방 칩을 가리지 않게 정리했어요'
    ] },
    { v: 'v6.7.15', latest: false, items: [
      '♨️ 스파에 귀여운 3D 직원 「스파 테라피스트」가 새로 합류했어요 — 크림색 아기 카피바라가 머리에 흰 수건을 얹고 세이지빛 스파 가운을 입고 미소 지어요!',
      '🛁 손님이 스파를 이용하면 스파 테라피스트가 다가가 따뜻한 수건·아로마 케어 모션을 보여줘요 (걷기·케어 6프레임 자연스러운 움직임 · 은은한 스팀과 하트!)',
      '💰 스파 테라피스트가 근무 중이면 스파 이용 수익 +20% · 손님 만족도가 살짝 올라가요 · [직원] 창에서 고용할 수 있어요 (스파 완공 후)',
      '🚪 출입문이 없어 경고가 뜨던 스파·시설 구역에 문을 자동으로 달아 줘요 · ❓ 버튼이 코칭 알림 카드를 덮지 않도록 바로 아래로 내려갔어요'
    ] },
    { v: 'v6.7.14', latest: false, items: [
      '🚪 4성급 호텔 회전문을 건물 정문(로비 입구 문) 한가운데에 다시 설치했어요 — 문틀과 벽 방향에 딱 맞게 안착!',
      '❓ 왼쪽 위 ? 도움말 버튼이 ✨ 몽글 칩·목표 알약·배너를 덮지 않도록 그 아래로 내렸어요 · 맨 위 줄 알약 잘림도 정리',
      '★★★★ 4성급 표시는 이제 화면에 계속 붙어 있지 않아요 — 4성급 호텔에 들어올 때 잠깐 환영 인사만 보여주고 사라져요 (회전문·2배 프런트·스카이라운지 연출은 그대로!) · 맨 위 손님 알약은 👥현재/누적명으로 보여줘요'
    ] },
    { v: 'v6.7.13', latest: false, items: [
      '❓ 왼쪽 위 ? 도움말 버튼 추가 — 게임 화면의 모든 아이콘과 버튼을 한눈에 보는 「아이콘 · 화면 설명서」',
      '📖 상단 상태 바 · 오른쪽 툴바 · 하단 버튼 · 특수 표시까지 아이콘마다 이름과 한 줄 설명을 볼 수 있어요'
    ] },
    { v: 'v6.7.12', latest: false, items: [
      '✈️ 지점 이적 화면을 깔끔하게 정리했어요 — 다른 호텔로 직원을 옮기는 기능만 남겼어요',
      '★★★★ 이적하면 4성급 호텔 업그레이드! 입구 회전문 · 2배로 큰 프런트 데스크 · 2층부터 스카이라운지 분위기 (처음 4성급으로 열 때 50,000원 · 나머지는 유저가 직접 꾸며요)',
      '🗺️ 상단 단계 배지를 누르면 1~6단계 미션 로드맵이 열려요 — 6단계는 🏨 호텔 2호점 내기!',
      '💾 저장 안정성 보강 — 가끔 뜨던 \'저장되지 않았어요\' 알림을 고쳤어요'
    ] },
    { v: 'v6.7.11', latest: false, items: [
      '🛎️ 입구 체크인 병목 수리 — 리셉션 직원 수만큼 여러 팀이 동시에 체크인해요 (프런트 줄이 빨리 줄어요)',
      '🍹 서빙 병렬 응대 — 바 직원이 바쁘거나 막혀도 서빙 직원이 함께 주문을 받아요',
      '🧭 건물 밖 동선에 남은 직원은 복도로 자동 복구 — 막힌 작업 하나가 다른 직원까지 막지 않아요',
      '📋 평판 알림이 실제 원인(체크인 줄 · 서빙 병목 · 동선 막힘)을 알려주고, 직원이 충분하면 고용을 부추기지 않아요',
      '💰 돈 카드 합계에 기타 시설/보너스 표시 · 🎁 출석 2일차 문구를 \'내일 열려요\'로 고쳤어요'
    ] },
    { v: 'v6.7.10', latest: false, items: [
      '💬 한또니 님 제보 반영 감사! "댓글로 클릭이 안 되는 곳을 알려 주신 한또니 님 덕분에 전체 화면을 꼼꼼히 점검해 고쳤습니다. 함께 게임을 만들어 주셔서 진심으로 감사합니다!"',
      '🗺️ 땅 확장 시 복도가 이상하게 붙던 버그 수정 — 1F~5F 모든 층에서 땅만 깔끔하게 넓어져요',
      '🖱️ 눌러도 반응이 없던 곳 수리 — 날짜·코인·투숙객 칩, 출석 지난/다음 날 칸을 누르면 지금 정보를 한 줄로 보여줘요',
      '⚠️ 경고 표시를 누르면 왜 경고인지와 고치는 방법을 바로 알려줘요'
    ] },
    { v: 'v6.7.9', latest: false, items: [
      '📱 작은 화면에서도 타이틀 아래 출석 도장 5~7일차와 저장 안내까지 잘리지 않고 다 보여요!',
      '✨ 타이틀 카드 여백을 정리해 한 화면에 더 깔끔하게 담았어요'
    ] },
    { v: 'v6.7.8', latest: false, items: [
      '💬 2층 오픈 · 5층 완공 순간, 응원 한 줄만 살짝 부탁드려요!',
      '🗳️ 다음 업데이트 투표 — 카피바라 온천 · 펭귄 젤라또 · 고양이 북카페',
      '🏆 랭킹/인증 문구를 스토어 댓글에 붙여넣어 자랑해 보세요!'
    ] },
    { v: 'v6.7.6', latest: false, items: [
      '✨ 달력 대신 깔끔한 \'1일차\' 배지로 변경했어요',
      '💰 출석 보상 적용 즉시 호텔 목록 잔액도 바로 갱신됩니다',
      '🎟️ 7일 완주하면 다음 주 1일차부터 다시 시작!'
    ] },
    { v: 'v6.7.5', latest: false, items: [
      '✨ 타이틀 출석 도장 확인창이 바로 사라지던 문제를 고쳤어요',
      '🎉 첫 화면에 출석 이벤트 배너 추가 — 매일 +1,000원 · 7일 완주하면 🎰 랜덤 직원!'
    ] },
    { v: 'v6.7.4', latest: false, items: [
      '✨ 주간 출석 도장 이벤트 · 7일 완주하면 🎰 랜덤 직원 뽑기!',
      '🏆 명예의 전당 랭킹 · 📸 내 기록 인증 카드'
    ] },
    { v: 'v6.7.3', latest: false, items: [
      '🆕 업데이트 소식 창 추가'
    ] },
    { v: 'v6.7.2', latest: false, items: [
      '🧳 투숙객 북적북적 2.39배! (5F 스카이라운지 9배!)',
      '🧾 소모품·시설 유지비 균형 반영',
      '📊 댄스홀·스카이라운지 정산 복구'
    ] },
    { v: 'v6.7.1', latest: false, items: [
      '💾 원활한 저장을 위한 앱 다운로드 안내 추가'
    ] },
    { v: 'v6.6.5', latest: false, items: [
      '🎯 5단계 목표 조건 개선',
      '🎁 무료 직원 지급 오류 수정'
    ] }
  ];

  var M673 = {
    build: B,
    isOpen: false,
    stats: { opens: 0, closes: 0, clicks: 0, backdropCloses: 0, escCloses: 0, xCloses: 0, autoCloses: 0, errors: 0 },
    lastOpenAt: 0, lastCloseAt: 0, lastCloseBy: null, lastError: null
  };

  function nowMs() {
    return (typeof performance !== 'undefined' && performance.now) ? performance.now() : Date.now();
  }

  /* ---------- CSS (트랜지션·애니메이션 0 → 즉시 표시) ---------- */
  function injectStyle673() {
    try {
      if (document.getElementById(STYLE_ID)) return;
      var st = document.createElement('style'); st.id = STYLE_ID;
      st.textContent = '' +
        /* 칩 버튼: 카드 우측 상단 모서리 (flex 흐름 밖 → 기존 배치 무변화) */
        '#m34Intro .m34-intro-card{position:relative;}' +
        '#m673NotesBtn{position:absolute;top:9px;right:12px;z-index:3;display:inline-flex;align-items:center;' +
        'justify-content:center;gap:3px;height:22px;padding:0 8px;box-sizing:border-box;border-radius:999px;' +
        'border:1px solid #e7c48f;background:linear-gradient(180deg,#fffaf0,#fdeed4);color:#6b4a22;' +
        'font-family:Pretendard,"Noto Sans KR",sans-serif;font-size:10px;font-weight:800;line-height:1;' +
        'letter-spacing:-.1px;white-space:nowrap;cursor:pointer;' +
        'box-shadow:0 1px 0 rgba(214,178,120,.55),inset 0 1px 0 rgba(255,255,255,.85);' +
        '-webkit-tap-highlight-color:transparent;touch-action:manipulation;}' +
        '#m673NotesBtn:active{transform:translateY(1px);box-shadow:0 0 0 rgba(214,178,120,.55);}' +
        '@media (max-height:520px){#m673NotesBtn{top:6px;right:8px;height:22px;font-size:9.5px;padding:0 7px;}}' +
        /* 모달 */
        '#m673NotesModal{position:fixed;inset:0;z-index:10100;display:flex;align-items:center;justify-content:center;' +
        'padding:max(16px,env(safe-area-inset-top)) 16px max(16px,env(safe-area-inset-bottom));' +
        'font-family:Pretendard,"Noto Sans KR",sans-serif;box-sizing:border-box;}' +
        '#m673NotesModal[hidden]{display:none!important;}' +
        '#m673NotesModal .m673-dim{position:absolute;inset:0;background:rgba(46,30,16,.50);}' +
        '#m673NotesModal .m673-card{position:relative;z-index:1;width:min(340px,100%);max-height:min(660px,86vh);' +
        'box-sizing:border-box;display:flex;flex-direction:column;gap:8px;padding:14px 14px 12px;border-radius:24px;' +
        'border:1.5px solid #e3c193;background:linear-gradient(180deg,#fffdf7,#fbf1de);' +
        'box-shadow:0 22px 50px rgba(40,24,10,.38),inset 0 1px 0 #fff;}' +
        '#m673NotesModal .m673-head{flex:0 0 auto;display:flex;align-items:center;justify-content:space-between;gap:8px;}' +
        '#m673NotesModal .m673-ttl{font-family:Jua,Pretendard,sans-serif;font-size:19px;line-height:1.15;' +
        'color:#5a3a1c;letter-spacing:-.2px;}' +
        '#m673NotesModal .m673-x{flex:0 0 auto;width:34px;height:34px;border-radius:50%;border:1.5px solid #e3c193;' +
        'background:#fffaf0;color:#8a6a44;font-family:inherit;font-size:13px;font-weight:900;line-height:1;' +
        'display:flex;align-items:center;justify-content:center;cursor:pointer;-webkit-tap-highlight-color:transparent;}' +
        '#m673NotesModal .m673-x:active{transform:scale(.94);}' +
        '#m673NotesModal .m673-sub{flex:0 0 auto;font-size:11px;font-weight:700;color:#9a7f62;padding:0 2px;}' +
        '#m673NotesModal .m673-list{display:flex;flex-direction:column;gap:8px;min-height:0;overflow-y:auto;' +
        'overscroll-behavior:contain;touch-action:pan-y;padding:1px 1px 2px;}' +
        '#m673NotesModal .m673-ver{flex:0 0 auto;display:flex;flex-direction:column;gap:6px;padding:9px 10px;' +
        'border-radius:16px;border:1.5px solid #eed9bb;background:#fffaf1;}' +
        '#m673NotesModal .m673-ver.latest{border-color:#f0b56a;background:linear-gradient(180deg,#fff7ea,#ffefd6);' +
        'box-shadow:0 3px 10px rgba(214,150,60,.16);}' +
        '#m673NotesModal .m673-vrow{display:flex;align-items:center;gap:6px;}' +
        '#m673NotesModal .m673-vtag{display:inline-flex;align-items:center;height:20px;padding:0 8px;border-radius:999px;' +
        'background:#6b4a22;color:#fff6e6;font-size:10.5px;font-weight:900;letter-spacing:.3px;}' +
        '#m673NotesModal .m673-ver.latest .m673-vtag{background:linear-gradient(180deg,#e98a3c,#d36e24);}' +
        '#m673NotesModal .m673-badge{font-size:9.5px;font-weight:900;color:#c9583f;background:#fff;' +
        'border:1px solid #f0b56a;border-radius:999px;padding:1px 6px;line-height:1.4;}' +
        '#m673NotesModal .m673-ul{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:3px;}' +
        '#m673NotesModal .m673-ul li{position:relative;padding-left:11px;font-size:12px;line-height:1.45;' +
        'font-weight:700;color:#5c4632;word-break:keep-all;}' +
        '#m673NotesModal .m673-ul li:before{content:"";position:absolute;left:1px;top:6px;width:5px;height:5px;' +
        'border-radius:50%;background:#d9a35a;}' +
        '#m673NotesModal .m673-close{flex:0 0 auto;width:100%;min-height:44px;border-radius:14px;border:none;' +
        'cursor:pointer;background:linear-gradient(180deg,#e2704f,#c9583f);color:#fff;' +
        'font-family:Jua,Pretendard,sans-serif;font-size:16px;letter-spacing:.3px;box-shadow:0 3px 0 #a03f2b;' +
        '-webkit-tap-highlight-color:transparent;}' +
        '#m673NotesModal .m673-close:active{transform:translateY(2px);box-shadow:0 1px 0 #a03f2b;}' +
        '@media (max-height:520px){#m673NotesModal .m673-card{padding:10px 10px 9px;gap:6px;border-radius:20px;}' +
        '#m673NotesModal .m673-ttl{font-size:16px;}#m673NotesModal .m673-sub{font-size:10px;}' +
        '#m673NotesModal .m673-close{min-height:40px;font-size:14px;}}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { M673.stats.errors++; M673.lastError = String(e && e.message || e); }
  }

  /* ---------- 타이틀 작은 칩 버튼 ---------- */
  function ensureButton() {
    try {
      var ex = document.getElementById(BTN_ID);
      if (ex) return ex;
      var card = document.querySelector('#m34Intro .m34-intro-card');
      if (!card) return null;
      var btn = document.createElement('button');
      btn.id = BTN_ID;
      btn.type = 'button';
      btn.className = 'm673-notes-btn';
      btn.textContent = '🆕 업데이트 소식';
      btn.setAttribute('aria-haspopup', 'dialog');
      btn.setAttribute('aria-controls', MODAL_ID);
      btn.setAttribute('aria-label', '업데이트 소식 보기');
      btn.addEventListener('click', function (ev) {
        try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {}
        try { ev.stopImmediatePropagation && ev.stopImmediatePropagation(); } catch (eSI) {}
        M673.stats.clicks++;
        openNotes();
      });
      card.appendChild(btn);
      return btn;
    } catch (e) { M673.stats.errors++; M673.lastError = String(e && e.message || e); return null; }
  }

  /* ---------- 모달 ---------- */
  function buildListHtml() {
    var h = '', i, j;
    for (i = 0; i < NOTES.length; i++) {
      var n = NOTES[i];
      h += '<div class="m673-ver' + (n.latest ? ' latest' : '') + '" data-m673ver="' + n.v + '">' +
        '<div class="m673-vrow"><span class="m673-vtag">' + n.v + '</span>' +
        (n.latest ? '<span class="m673-badge">최신</span>' : '') + '</div>' +
        '<ul class="m673-ul">';
      for (j = 0; j < n.items.length; j++) h += '<li>' + n.items[j] + '</li>';
      h += '</ul></div>';
    }
    return h;
  }

  function ensureModal() {
    try {
      var el = document.getElementById(MODAL_ID);
      if (el) return el;
      el = document.createElement('div');
      el.id = MODAL_ID; el.className = 'm673-modal'; el.hidden = true;
      el.setAttribute('role', 'dialog'); el.setAttribute('aria-modal', 'true');
      el.setAttribute('aria-label', '업데이트 소식');
      el.innerHTML = '' +
        '<div class="m673-dim" id="m673NotesDim" aria-hidden="true"></div>' +
        '<div class="m673-card" role="document">' +
          '<div class="m673-head">' +
            '<div class="m673-ttl">🆕 업데이트 소식</div>' +
            '<button type="button" class="m673-x" id="m673NotesX" aria-label="업데이트 소식 닫기">✕</button>' +
          '</div>' +
          '<div class="m673-sub">최신 버전부터 차례로 보여드려요</div>' +
          '<div class="m673-list" id="' + LIST_ID + '">' + buildListHtml() + '</div>' +
          '<button type="button" class="m673-close" id="m673NotesClose">닫기</button>' +
        '</div>';
      document.body.appendChild(el);

      var x = document.getElementById('m673NotesX');
      if (x) x.addEventListener('click', function (ev) {
        try { ev.preventDefault(); ev.stopPropagation(); } catch (e2) {}
        closeNotes('x');
      });
      var cb = document.getElementById('m673NotesClose');
      if (cb) cb.addEventListener('click', function (ev) {
        try { ev.preventDefault(); ev.stopPropagation(); } catch (e3) {}
        closeNotes('button');
      });
      /* 바깥(딤) 탭 → 즉시 닫기 */
      el.addEventListener('click', function (ev) {
        try {
          var t = ev.target;
          if (t === el || (t && t.id === 'm673NotesDim')) closeNotes('backdrop');
        } catch (e4) {}
      });
      return el;
    } catch (e) { M673.stats.errors++; M673.lastError = String(e && e.message || e); return null; }
  }

  function openNotes() {
    try {
      injectStyle673();
      var modal = ensureModal();
      if (!modal) return false;
      if (!M673.isOpen) M673.stats.opens++;
      M673.isOpen = true;
      modal.hidden = false;
      M673.lastOpenAt = nowMs();
      try { var lst = document.getElementById(LIST_ID); if (lst) lst.scrollTop = 0; } catch (eS) {}
      return true;
    } catch (e) { M673.stats.errors++; M673.lastError = String(e && e.message || e); return false; }
  }

  function closeNotes(by) {
    try {
      var modal = document.getElementById(MODAL_ID);
      if (!modal || modal.hidden) { M673.isOpen = false; return false; }
      modal.hidden = true;
      M673.isOpen = false;
      M673.stats.closes++;
      if (by === 'backdrop') M673.stats.backdropCloses++;
      else if (by === 'escape') M673.stats.escCloses++;
      else if (by === 'x') M673.stats.xCloses++;
      else if (by === 'introHidden') M673.stats.autoCloses++;
      M673.lastCloseBy = by || 'api';
      M673.lastCloseAt = nowMs();
      return true;
    } catch (e) { M673.stats.errors++; return false; }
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

  /* ---------- Escape ---------- */
  try {
    document.addEventListener('keydown', function (e) {
      if (!M673.isOpen || !e) return;
      var k = e.key || e.code;
      if (k === 'Escape' || k === 'Esc' || k === 27) {
        try { e.preventDefault(); e.stopPropagation(); } catch (e0) {}
        closeNotes('escape');
      }
    }, true);
  } catch (eK) {}

  /* ---------- 상태 감시: 타이틀이 닫히면 모달도 자동 닫힘 · 버튼 유지 ---------- */
  function tick673() {
    try {
      if (M673.isOpen && !introVisible()) closeNotes('introHidden');
      if (!document.getElementById(BTN_ID)) ensureButton();
    } catch (e) { M673.stats.errors++; }
  }

  function boot673() {
    if (boot673._done) return; boot673._done = true;
    try { injectStyle673(); } catch (e0) {}
    try { ensureButton(); } catch (e1) {}
    try { ensureModal(); } catch (e2) {}
    try { setInterval(tick673, 300); } catch (e3) {}
  }
  try {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot673);
    else boot673();
  } catch (eB) {}
  try { setTimeout(boot673, 120); } catch (eB2) {}

  /* =====================================================================
   * 공개 API (QA·진단용)
   * ===================================================================== */
  window.__HA_M673__ = {
    build: B,
    open: function () { return openNotes(); },
    close: function (by) { return closeNotes(by || 'api'); },
    isOpen: function () { return !!M673.isOpen; },
    notes: function () { return JSON.parse(JSON.stringify(NOTES)); },
    versions: function () { var a = [], i; for (i = 0; i < NOTES.length; i++) a.push(NOTES[i].v); return a; },
    stats: function () { return JSON.parse(JSON.stringify(M673.stats)); },
    resetStats: function () { for (var k in M673.stats) M673.stats[k] = 0; M673.lastCloseBy = null; M673.lastError = null; return true; },
    lastOpenAt: function () { return M673.lastOpenAt; },
    lastCloseAt: function () { return M673.lastCloseAt; },
    lastCloseBy: function () { return M673.lastCloseBy; },
    lastError: function () { return M673.lastError; },
    _M: M673
  };
})();
