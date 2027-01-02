
  /* =========================================================================
   * M6.7.13 — 「나홀로 호텔 키우기」 ❓ 아이콘 · 화면 설명서
   *   · 게임 화면 왼쪽 위(상단 상태 바 바로 아래)에 크림/우드 톤 원형 [ ? ] 버튼 #m6713HelpBtn
   *       (44×44 터치 영역 · 상단 바/경고 알림/오른쪽 툴바/도크와 겹침 0 · 알림 줄이 늘면 그 아래로 이동)
   *   · 탭 → 크림/우드 모달 「❓ 아이콘 · 화면 설명서」 (#m6713HelpModal)
   *       - 스크롤 가능 · ✕ / 바깥 탭 / 닫기 버튼 / Escape 로 닫기
   *       - 게임 흐름·일시정지·저장값 무간섭 (새 저장 키 0 · 브라우저 저장소 사용 안 함)
   *       - 섹션 4개: 상단 상태 바 · 오른쪽 툴바 · 하단 버튼 · 특수 표시 · 핵심 시스템
   *   · 실제 현재 게임 화면에 있는 버튼/아이콘만 정확히 설명 · 미공개 모드 스포일러 0
   * ========================================================================= */
  (function () {
    'use strict';
    if (typeof window === 'undefined' || typeof document === 'undefined') return;

    var B = 'M6.7.16';
    var BTN_ID = 'm6713HelpBtn';
    var MODAL_ID = 'm6713HelpModal';
    var BODY_ID = 'm6713HelpBody';
    var STYLE_ID = 'm6713Style';

    /* 아이콘 + 이름 + 한 줄 쉬운 설명 (섹션 4개) */
    var SECTIONS = [
      { id: 'top', icon: '📱', title: '상단 상태 바', items: [
        { icoTxt: '1일', badge: 'date', name: '날짜 · 시간', desc: '게임 안 날짜와 시각이에요. 탭하면 하루 120초와 다음 정산까지 남은 시간을 알려줘요.' },
        { ico: '💰', name: '보유 코인', desc: '지금 가진 돈이에요. 탭하면 오늘 매출과 지출을 한눈에 볼 수 있어요.' },
        { ico: '⭐', name: '평판', desc: '호텔 별점(5점 만점)과 리뷰 수예요. 별점이 높을수록 더 높은 등급의 손님이 찾아와요.' },
        { ico: '🏨', name: '객실 · 투숙객 · 대기 팀', desc: '객실 사용/전체 · 손님 현재/누적(🏨4/10 · 👥26/312명) · 기다리는 팀 수 순서예요. 👥 앞은 지금 있는 손님, 뒤는 누적 체크인 수예요.' },
        { ico: '⏸', icoTxt: '⏸ 1x', name: '일시정지 · 1배속', desc: '⏸를 누르면 게임이 멈추고, 1x를 누르면 다시 1배속으로 움직여요.' },
        { ico: '🍁', name: '계절', desc: '봄·여름·가을·겨울이 7일씩 돌아가요. 탭하면 계절별 손님 수요와 전기료를 볼 수 있어요.' },
        { ico: '🎯', name: '단계 로드맵 배지', desc: '지금 몇 단계인지 보여줘요. 탭하면 1~6단계 미션 로드맵이 열려요.' },
        { ico: '🏆', name: '명예의 전당', desc: '내 호텔 자산 등급과 명예의 전당, 자랑용 기록 인증 카드를 열어요.' },
        { ico: '🗺️', name: '부지 확장', desc: '빈 잔디를 넓히는 확장 화면을 열어요. 오른쪽 툴바의 🗺️ 확장과 같은 기능이에요.' },
        { ico: '🔊', name: '소리', desc: '배경음과 효과음을 켜고 꺼요.' },
        { ico: '🆕', name: '업데이트 소식', desc: '타이틀 화면 오른쪽 위에 있어요. 새 버전에서 바뀐 점을 볼 수 있어요.' },
        { ico: '❓', name: '도움말', desc: '바로 이 설명서예요. 왼쪽 위 ? 버튼을 누르면 언제든 다시 열려요.' }
      ] },
      { id: 'side', icon: '🧰', title: '오른쪽 툴바', items: [
        { ico: '＋', icoTxt: '＋ －', name: '확대 · 축소', desc: '화면을 확대하거나 축소해요.' },
        { ico: '⌖', name: '호텔 (중앙)', desc: '호텔 한가운데로 화면을 바로 옮겨요.' },
        { ico: '🎬', name: '타이틀', desc: '타이틀 화면으로 돌아가요. 하던 내용은 그대로 저장돼 있어요.' },
        { ico: '🗺️', name: '확장', desc: '땅을 넓혀 새 객실과 시설을 지을 공간을 만들어요.' },
        { ico: '📋', name: '점검', desc: '점검 패널을 열어 고칠 곳을 찾고, 원클릭으로 바로 고쳐요.' },
        { ico: '🏷️', name: '라벨', desc: '가격·이름 라벨 표시를 켜고 꺼요.' },
        { ico: '⋯', name: '더보기', desc: '자주 쓰는 버튼만 남기고 접어요. 한 번 더 누르면 다시 펼쳐져요.' },
        { ico: '1F', icoTxt: '1F~5F', name: '층 전환', desc: '보는 층을 바꿔요. 지금 보고 있는 층에는 ‘보는 중’이 붙어요.' }
      ] },
      { id: 'bottom', icon: '🧱', title: '하단 버튼', items: [
        { ico: '🛏️', name: '＋ 방', desc: '테마를 고르면 2번 탭으로 객실이 바로 완성돼요.' },
        { ico: '🍽️', name: '시설', desc: '식당·바·스파·헬스장 같은 시설을 지어요.' },
        { ico: '👷', name: '직원', desc: '직원을 고용하고 인재 시장에서 스카우트해요.' },
        { ico: '⭐', name: '장기 목표 · 접기', desc: '맨 위 알약은 장기 목표 진행도예요. [▼ 접기]를 누르면 도크를 접어 게임 화면을 넓혀요.' }
      ] },
      { id: 'special', icon: '✨', title: '특수 표시 · 핵심 시스템', items: [
        { ico: '⚠️', name: '경고 구역', desc: '빨간 경고가 있는 구역을 탭하면 왜 그런지와 [🚪 문 자동 달기] 같은 해결 버튼이 나와요. 작은 ⚠ N을 누르면 목록이 열려요.' },
        { ico: '⏳', name: '대기 중', desc: '상단 ⏳N팀은 아직 들어오지 못하고 기다리는 팀 수예요. 방이나 직원이 부족하면 늘어나요.' },
        { ico: '💢', name: '불만', desc: '손님 머리 위 💢는 기다리거나 불편하다는 표시예요. 빨리 응대해 주세요.' },
        { ico: '👑', name: '단골', desc: '다시 찾아온 단골 손님이에요. 다시 오면 팁을 더 주고, 최대 8명까지 모아요.' },
        { ico: '★★★★', icoTxt: '★★★★', name: '4성급 호텔 2호점 (지점 이적)', desc: '지점 이적으로 2호점을 내면 4성급 호텔이 돼요. 첫 이적만 50,000원이고, 이미 4성급인 호텔로 다시 이적하면 무료예요. 회전문·2배 프런트·2층부터 스카이라운지가 생겨요. 6단계 로드맵은 50,000원이 모이면 ✨ 준비 완료, 4성급을 열면 ✅ 완료로 바뀌어요.' },
        { ico: '🎁', name: '주간 출석 도장', desc: '하루 한 칸씩 도장을 찍어요(6일까지 +1,000원). 7일째에는 🎰 랜덤 직원 1명을 뽑아요.' }
      ] }
    ];

    var M = window.__HA_M6713__ = window.__HA_M6713__ || {};
    M.build = B;
    M.stats = M.stats || { opens: 0, closes: 0, xCloses: 0, backdropCloses: 0, buttonCloses: 0, escCloses: 0, btnClicks: 0, errors: 0 };
    var ST = M.stats;
    M.isOpen = false;
    M.lastCloseBy = null;
    M.lastOpenAt = 0;
    M.lastCloseAt = 0;
    M.lastError = null;

    function nowMs() { return (typeof performance !== 'undefined' && performance.now) ? performance.now() : Date.now(); }
    function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }

    /* ---------- CSS (크림/우드 톤 · m673/m674 모달과 같은 결) ---------- */
    function injectStyle713() {
      try {
        if (document.getElementById(STYLE_ID)) return;
        var st = document.createElement('style'); st.id = STYLE_ID;
        st.textContent = '' +
          '#m6713HelpBtn{position:absolute;left:8px;top:30px;z-index:23;width:44px;height:44px;min-width:44px;min-height:44px;' +
          'box-sizing:border-box;padding:0;border-radius:50%;border:1.5px solid #d3a868;' +
          'background:radial-gradient(circle at 34% 28%,#fffdf6 0%,#f9ecd4 55%,#eed7b0 100%);color:#6b4a22;' +
          'font-family:Jua,Pretendard,"Noto Sans KR",sans-serif;font-size:23px;font-weight:900;line-height:1;' +
          'display:flex;align-items:center;justify-content:center;cursor:pointer;' +
          'box-shadow:0 4px 10px rgba(60,40,16,.30),inset 0 1px 0 #fff,inset 0 -2px 0 rgba(190,150,90,.22);' +
          '-webkit-tap-highlight-color:transparent;touch-action:manipulation;}' +
          '#m6713HelpBtn:active{transform:scale(.94);box-shadow:0 2px 6px rgba(60,40,16,.26),inset 0 1px 0 #fff;}' +
          '@media (max-height:520px){#m6713HelpBtn{width:40px;height:40px;min-width:40px;min-height:40px;font-size:20px;left:6px;top:26px;}}' +
          /* 모달 */
          '#m6713HelpModal{position:fixed;inset:0;z-index:10150;display:flex;align-items:center;justify-content:center;' +
          'padding:max(14px,env(safe-area-inset-top)) 14px max(14px,env(safe-area-inset-bottom));' +
          'font-family:Pretendard,"Noto Sans KR",sans-serif;box-sizing:border-box;}' +
          '#m6713HelpModal[hidden]{display:none!important;}' +
          '#m6713HelpModal .m6713-dim{position:absolute;inset:0;background:rgba(46,30,16,.52);}' +
          '#m6713HelpModal .m6713-card{position:relative;z-index:1;width:min(352px,100%);max-height:min(700px,90vh);' +
          'box-sizing:border-box;display:flex;flex-direction:column;gap:8px;padding:14px 12px 12px;border-radius:24px;' +
          'border:1.5px solid #e3c193;background:linear-gradient(180deg,#fffdf7,#fbf1de);' +
          'box-shadow:0 22px 50px rgba(40,24,10,.38),inset 0 1px 0 #fff;}' +
          '#m6713HelpModal .m6713-head{flex:0 0 auto;display:flex;align-items:center;justify-content:space-between;gap:8px;}' +
          '#m6713HelpModal .m6713-ttl{font-family:Jua,Pretendard,sans-serif;font-size:19px;line-height:1.15;color:#4a3018;letter-spacing:-.2px;}' +
          '#m6713HelpModal .m6713-x{flex:0 0 auto;width:38px;height:38px;min-width:38px;min-height:38px;border-radius:50%;border:1.5px solid #e3c193;' +
          'background:linear-gradient(180deg,#fffaf0,#fdeed4);color:#6b4a22;font-size:15px;font-weight:900;line-height:1;' +
          'display:flex;align-items:center;justify-content:center;cursor:pointer;-webkit-tap-highlight-color:transparent;touch-action:manipulation;}' +
          '#m6713HelpModal .m6713-x:active{transform:scale(.94);}' +
          '#m6713HelpModal .m6713-sub{flex:0 0 auto;font-size:11px;font-weight:700;color:#8a6f52;padding:0 2px;}' +
          '#m6713HelpModal .m6713-body{min-height:0;overflow-y:auto;-webkit-overflow-scrolling:touch;touch-action:pan-y;overscroll-behavior:contain;' +
          'display:flex;flex-direction:column;gap:10px;padding:2px 4px 4px 2px;}' +
          '#m6713HelpModal .m6713-sec{display:flex;flex-direction:column;gap:5px;}' +
          '#m6713HelpModal .m6713-sec-h{display:flex;align-items:center;gap:6px;font-family:Jua,Pretendard,sans-serif;font-size:14px;line-height:1.2;' +
          'color:#5a3d18;background:linear-gradient(180deg,#fff6df,#fbe9c4);border:1px solid #ecd2a0;border-radius:12px;padding:6px 9px;}' +
          '#m6713HelpModal .m6713-item{display:flex;align-items:flex-start;gap:8px;padding:6px 7px;border-radius:11px;' +
          'background:#fffdf8;border:1px solid #f0e1c6;}' +
          '#m6713HelpModal .m6713-ico{flex:0 0 auto;min-width:32px;height:32px;box-sizing:border-box;padding:0 3px;display:flex;align-items:center;' +
          'justify-content:center;border-radius:9px;background:linear-gradient(180deg,#fff8ea,#f9ead0);border:1px solid #e8d2ab;' +
          'font-size:16px;line-height:1;white-space:nowrap;}' +
          '#m6713HelpModal .m6713-ico.txt{font-family:Pretendard,"Noto Sans KR",sans-serif;font-size:10px;font-weight:900;color:#6b4a22;letter-spacing:-.3px;}' +
          '#m6713HelpModal .m6713-ico.date{font-family:Jua,Pretendard,sans-serif;font-size:11.5px;font-weight:900;color:#8a4b12;letter-spacing:-.3px;' +
          'background:linear-gradient(180deg,#fff3cf,#ffd98f);border:1px solid #e0ae5a;}' +
          '#m6713HelpModal .m6713-ico.star{font-size:9px;color:#c98a1a;letter-spacing:-.5px;}' +
          '#m6713HelpModal .m6713-main{min-width:0;flex:1;display:flex;flex-direction:column;gap:1px;}' +
          '#m6713HelpModal .m6713-name{font-size:12.5px;font-weight:800;color:#3a2a20;line-height:1.3;}' +
          '#m6713HelpModal .m6713-desc{font-size:11px;line-height:1.45;color:#5c4a3a;word-break:keep-all;overflow-wrap:anywhere;}' +
          '#m6713HelpModal .m6713-close{flex:0 0 auto;width:100%;min-height:44px;border-radius:14px;border:none;' +
          'background:linear-gradient(180deg,#e98a3c,#d36e24);color:#fff;font-family:Jua,Pretendard,sans-serif;font-size:15px;font-weight:900;' +
          'box-shadow:0 3px 0 #a04a1a;cursor:pointer;-webkit-tap-highlight-color:transparent;touch-action:manipulation;}' +
          '#m6713HelpModal .m6713-close:active{transform:translateY(2px);box-shadow:0 1px 0 #a04a1a;}' +
          '@media (max-height:520px){#m6713HelpModal .m6713-card{padding:10px 10px 9px;gap:6px;border-radius:20px;}' +
          '#m6713HelpModal .m6713-ttl{font-size:16px;}#m6713HelpModal .m6713-sub{font-size:10px;}' +
          '#m6713HelpModal .m6713-item{padding:5px 6px;}#m6713HelpModal .m6713-close{min-height:40px;font-size:14px;}}';
        (document.head || document.documentElement).appendChild(st);
      } catch (e) { ST.errors++; M.lastError = String(e && e.message || e); }
    }

    /* ---------- 본문 HTML ---------- */
    function buildBodyHtml() {
      var h = '', i, j;
      for (i = 0; i < SECTIONS.length; i++) {
        var s = SECTIONS[i];
        h += '<div class="m6713-sec" data-m6713sec="' + s.id + '">' +
          '<div class="m6713-sec-h"><span aria-hidden="true">' + s.icon + '</span>' + esc(s.title) + '</div>';
        for (j = 0; j < s.items.length; j++) {
          var it = s.items[j];
          var icoCls = 'm6713-ico' + (it.icoTxt ? ' txt' : '') + (it.ico === '★★★★' ? ' star' : '') + (it.badge === 'date' ? ' date' : '');
          var ico = it.icoTxt ? it.icoTxt : it.ico;
          h += '<div class="m6713-item" data-m6713item="' + s.id + '-' + (j + 1) + '">' +
            '<span class="' + icoCls + '" aria-hidden="true">' + esc(ico) + '</span>' +
            '<div class="m6713-main"><div class="m6713-name">' + esc(it.name) + '</div>' +
            '<div class="m6713-desc">' + esc(it.desc) + '</div></div></div>';
        }
        h += '</div>';
      }
      return h;
    }

    /* ---------- ? 도움말 버튼 (게임 화면 왼쪽 위 · ⚠ 알림 + 몽글 칩 줄 + 목표 알약 + 동적 카드 아래) ---------- */
    function layoutHelpBtn() {
      try {
        var vp = document.getElementById('viewport'); var btn = document.getElementById(BTN_ID);
        if (!vp || !btn) return;
        var vr = vp.getBoundingClientRect();
        var top = 30, blockers = [];
        var COL_L = 6, COL_R = 56;    /* ? 버튼이 쓰는 왼쪽 열(뷰포트 기준 x 8..52) */
        function consider(el, pad) {
          try {
            if (!el || el === btn || el === vp) return;
            if (el.hidden === true) return;
            var cs = getComputedStyle(el);
            if (cs.display === 'none' || cs.visibility === 'hidden') return;
            var r = el.getBoundingClientRect();
            if (r.width < 2 || r.height < 2) return;
            if (r.bottom <= vr.top + 2 || r.top >= vr.top + vr.height - 2) return;
            /* 왼쪽 열과 가로로 겹치는 요소만 (오른쪽 툴바·중앙 카드 등은 제외) */
            if (r.right <= vr.left + COL_L || r.left >= vr.left + COL_R) return;
            var bottomRel = r.bottom - vr.top;
            if (bottomRel > 4 && bottomRel < vr.height * 0.62) {
              var want = bottomRel + (pad === undefined ? 6 : pad);
              if (want > top) { top = want; blockers.push((el.id || el.className || 'card') + ':' + Math.round(bottomRel)); }
            }
          } catch (eC) {}
        }
        /* 왼쪽 위에 쌓이는 실제 UI 높이를 순서대로 계산한다 (M6.7.14 — 몽글 칩 줄·목표 알약을 덮던 P2 수정) */
        consider(document.getElementById('alertStrip'));      /* ⚠ 경고 칩 줄 */
        consider(document.getElementById('m62Hud'));          /* ✨ 몽글 칩 줄 + 🎯 목표 알약 */
        consider(document.getElementById('m62GoalChip'));
        consider(document.getElementById('m59SeasonBanner'));
        consider(document.getElementById('m46ZoneToggle'));
        /* M6.7.15 [기획 #20836] — 동적 코칭/알림 카드를 실제로 감지해 절대 덮지 않는다 (표시·닫힘·이동 즉시 재계산) */
        consider(document.getElementById('m66Coach'), 8);
        consider(document.querySelector('.m66-coach'), 8);
        consider(document.getElementById('m62ReviewCard'));
        consider(document.getElementById('m6710InfoCard'));
        consider(document.getElementById('m66TalentToast'));
        /* M6.7.16 [뮤즈 #701 P2] — 좌측으로 올라오는 하단 칩(추천 방 자리 바·컨텍스트 바)과도 최소 여백 확보 */
        consider(document.getElementById('m63SlotBar'), 4);
        consider(document.getElementById('m34CtxBar'), 4);
        top = Math.round(top);
        var cur = btn.style.top;
        if (cur !== (top + 'px')) btn.style.top = top + 'px';
        M.lastLayout = { at: nowMs(), top: top, blockers: blockers, vpH: Math.round(vr.height) };
        /* ⚠ 목록 팝업도 ? 버튼 아래에서 열리게 (겹침 0) */
        var pop = document.getElementById('m50AlertPop');
        if (pop) pop.style.top = (top + 50) + 'px';
      } catch (e) { ST.errors++; }
    }
    /* M6.7.15 — 코칭 카드가 뜨거나 닫힐 때(또는 위치가 바뀔 때) 즉시 재계산: MutationObserver + rAF + 250ms */
    var _m6713RafPend = false;
    function _m6713Schedule() {
      if (_m6713RafPend) return; _m6713RafPend = true;
      var run = function () { _m6713RafPend = false; try { layoutHelpBtn(); } catch (e) {} };
      try { if (window.requestAnimationFrame) requestAnimationFrame(run); else setTimeout(run, 16); } catch (e) { try { setTimeout(run, 16); } catch (e2) {} }
    }
    function _m6713Observe() {
      try {
        if (_m6713Observe._done || typeof MutationObserver === 'undefined') return;
        var vp = document.getElementById('viewport'); if (!vp) return;
        _m6713Observe._done = true;
        var mo = new MutationObserver(function () { try { layoutHelpBtn(); } catch (e0) {} _m6713Schedule(); });
        mo.observe(vp, { childList: true, subtree: true, attributes: true, attributeFilter: ['class', 'style', 'hidden'] });
        var m2 = new MutationObserver(function () { _m6713Schedule(); });
        m2.observe(document.body, { childList: true });
        try { window.addEventListener('resize', _m6713Schedule); } catch (e1) {}
      } catch (e) {}
    }
    function ensureBtn() {
      try {
        var ex = document.getElementById(BTN_ID);
        if (ex) { layoutHelpBtn(); return ex; }
        var vp = document.getElementById('viewport');
        if (!vp) return null;
        var btn = document.createElement('button');
        btn.id = BTN_ID; btn.type = 'button'; btn.className = 'm6713-help-btn';
        btn.textContent = '?';
        btn.setAttribute('aria-haspopup', 'dialog');
        btn.setAttribute('aria-controls', MODAL_ID);
        btn.setAttribute('aria-label', '도움말 — 아이콘 · 화면 설명서 열기');
        btn.title = '도움말 — 아이콘 · 화면 설명서';
        btn.addEventListener('click', function (ev) {
          try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {}
          try { ev.stopImmediatePropagation && ev.stopImmediatePropagation(); } catch (e1) {}
          ST.btnClicks++;
          openHelp();
        });
        vp.appendChild(btn);
        layoutHelpBtn();
        return btn;
      } catch (e) { ST.errors++; M.lastError = String(e && e.message || e); return null; }
    }

    /* ---------- 모달 ---------- */
    function ensureModal() {
      try {
        var el = document.getElementById(MODAL_ID);
        if (el) return el;
        el = document.createElement('div');
        el.id = MODAL_ID; el.className = 'm6713-modal'; el.hidden = true;
        el.setAttribute('role', 'dialog'); el.setAttribute('aria-modal', 'true');
        el.setAttribute('aria-label', '아이콘 · 화면 설명서');
        el.innerHTML = '' +
          '<div class="m6713-dim" id="m6713HelpDim" aria-hidden="true"></div>' +
          '<div class="m6713-card" role="document">' +
            '<div class="m6713-head">' +
              '<div class="m6713-ttl">❓ 아이콘 · 화면 설명서</div>' +
              '<button type="button" class="m6713-x" id="m6713HelpX" aria-label="아이콘 · 화면 설명서 닫기">✕</button>' +
            '</div>' +
            '<div class="m6713-sub">게임 화면의 아이콘과 버튼을 한눈에 볼 수 있어요 · 아래로 스크롤해요</div>' +
            '<div class="m6713-body" id="' + BODY_ID + '">' + buildBodyHtml() + '</div>' +
            '<button type="button" class="m6713-close" id="m6713HelpClose">닫기</button>' +
          '</div>';
        document.body.appendChild(el);

        var x = document.getElementById('m6713HelpX');
        if (x) x.addEventListener('click', function (ev) {
          try { ev.preventDefault(); ev.stopPropagation(); } catch (e2) {}
          closeHelp('x');
        });
        var cb = document.getElementById('m6713HelpClose');
        if (cb) cb.addEventListener('click', function (ev) {
          try { ev.preventDefault(); ev.stopPropagation(); } catch (e3) {}
          closeHelp('button');
        });
        el.addEventListener('click', function (ev) {
          try {
            var t = ev.target;
            if (t === el || (t && t.id === 'm6713HelpDim')) closeHelp('backdrop');
          } catch (e4) {}
        });
        return el;
      } catch (e) { ST.errors++; M.lastError = String(e && e.message || e); return null; }
    }

    function openHelp() {
      try {
        injectStyle713();
        var modal = ensureModal();
        if (!modal) return false;
        if (!M.isOpen) ST.opens++;
        M.isOpen = true;
        modal.hidden = false;
        M.lastOpenAt = nowMs();
        try { var bd = document.getElementById(BODY_ID); if (bd) bd.scrollTop = 0; } catch (eS) {}
        try { if (typeof AudioFX !== 'undefined' && AudioFX && AudioFX.play) AudioFX.play('tap'); } catch (eA) {}
        return true;
      } catch (e) { ST.errors++; M.lastError = String(e && e.message || e); return false; }
    }
    function closeHelp(by) {
      try {
        var modal = document.getElementById(MODAL_ID);
        if (!modal || modal.hidden) { M.isOpen = false; return false; }
        modal.hidden = true;
        M.isOpen = false;
        ST.closes++;
        if (by === 'x') ST.xCloses++;
        else if (by === 'backdrop') ST.backdropCloses++;
        else if (by === 'button') ST.buttonCloses++;
        else if (by === 'escape') ST.escCloses++;
        M.lastCloseBy = by || 'api';
        M.lastCloseAt = nowMs();
        return true;
      } catch (e) { ST.errors++; M.lastError = String(e && e.message || e); return false; }
    }

    /* ---------- Escape ---------- */
    try {
      document.addEventListener('keydown', function (e) {
        if (!M.isOpen || !e) return;
        var k = e.key || e.code;
        if (k === 'Escape' || k === 'Esc' || k === 27) {
          try { e.preventDefault(); e.stopPropagation(); } catch (e0) {}
          closeHelp('escape');
        }
      }, true);
    } catch (eK) {}

    /* ---------- 유지 · 레이아웃 추적 ---------- */
    function tick713() {
      try {
        if (!document.getElementById(BTN_ID)) ensureBtn();
        else layoutHelpBtn();
        if (!document.getElementById(MODAL_ID)) ensureModal();
      } catch (e) { ST.errors++; }
    }
    function boot713() {
      if (boot713._done) return; boot713._done = true;
      try { injectStyle713(); } catch (e0) {}
      try { ensureBtn(); } catch (e1) {}
      try { ensureModal(); } catch (e2) {}
      try { _m6713Observe(); } catch (e4) {}
      try { setInterval(tick713, 250); } catch (e3) {}
    }
    try {
      if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot713);
      else boot713();
    } catch (eB) {}
    try { setTimeout(boot713, 120); } catch (eB2) {}

    /* ---------- 공개 API (QA·진단용) ---------- */
    M.open = function () { return openHelp(); };
    M.close = function (by) { return closeHelp(by || 'api'); };
    M.sections = function () { return JSON.parse(JSON.stringify(SECTIONS)); };
    M.html = function () { return buildBodyHtml(); };
    M.layoutBtn = layoutHelpBtn;
    M.lastLayout = null;
    M.scheduleLayout = _m6713Schedule;
    M.btnState = function () {
      var b = document.getElementById(BTN_ID); var r = b ? b.getBoundingClientRect() : null;
      var vp = document.getElementById('viewport'); var vr = vp ? vp.getBoundingClientRect() : null;
      return { exists: !!b, visible: !!(b && r && r.width > 0 && r.height > 0 && getComputedStyle(b).display !== 'none'),
        rect: r ? [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height), Math.round(r.right), Math.round(r.bottom)] : null,
        vp: vr ? [Math.round(vr.left), Math.round(vr.top), Math.round(vr.width), Math.round(vr.height)] : null,
        font: b ? getComputedStyle(b).fontSize : null };
    };
    M.state = function () {
      var m = document.getElementById(MODAL_ID); var r = m ? m.getBoundingClientRect() : null;
      var card = m ? m.querySelector('.m6713-card') : null; var cr = card ? card.getBoundingClientRect() : null;
      var bd = document.getElementById(BODY_ID);
      return { open: !!M.isOpen, hidden: m ? !!m.hidden : null,
        rect: r ? [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)] : null,
        cardRect: cr ? [Math.round(cr.left), Math.round(cr.top), Math.round(cr.right), Math.round(cr.bottom)] : null,
        title: m ? ((m.querySelector('.m6713-ttl') || {}).textContent || '') : '',
        bodyScroll: bd ? bd.scrollHeight : 0, bodyClient: bd ? bd.clientHeight : 0,
        scrollTop: bd ? bd.scrollTop : 0,
        sections: m ? Array.prototype.map.call(m.querySelectorAll('.m6713-sec'), function (s) { return s.getAttribute('data-m6713sec'); }) : [],
        items: m ? m.querySelectorAll('.m6713-item').length : 0,
        lastCloseBy: M.lastCloseBy };
    };
    M.getStats = function () { return JSON.parse(JSON.stringify(ST)); };
    M.resetStats = function () { for (var k in ST) ST[k] = 0; M.lastCloseBy = null; M.lastError = null; return true; };
  })();
