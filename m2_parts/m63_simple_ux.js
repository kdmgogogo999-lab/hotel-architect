
  /* ==================================================================
   * M6.3 — 합친 C안: 설치·배치 UX 전면 단순화 + GPT #515 P1/P2 + 300일 안전망
   *   A. 기본 하단 도크 = 딱 3버튼 [＋ 방] [시설] [직원] · 나머지는 ⋯ → 고급 꾸미기 (ha_ux_mode 기본 simple)
   *   B. 반짝이는 빈 슬롯(층별 청사진 — 기존 배치에서 파생 · 저장값 무변환) → 방/식당/바/복도 카드
   *      1탭 미리보기 → 2탭 확정 → 취소/되돌리기 · 첫 방 2탭 완성 · 시설 3탭 이하 완성
   *   C. GPT #515 P1/P2 — 고장 알림 → 수리 단일 모달 + 기본 UI 철거 숨김 ·
   *      식당 4,860원(4,500+360) 통일 · 2F 해금 차단 문구 AND · 성공 직후 자동 접힘 · 검사창 가구 슬롯 2열 정리
   *   D. 뮤즈 #512 300일 안전망 — 점검 패널 정확 진단 + 원클릭 복구 · 잔액<0 긴급 구제 모달 ·
   *      바 영업 0/1 점검 · 평점 2.9 벽/4.5 경로 안내
   *   E. [P0] 벽 뚫기 수정 — walkableNear 안전 BFS · 경로 목표 벽 금지 · 퇴실 경로(zoneId null) 보정 ·
   *      moveEntity 벽 교차 차단 · 시각 보간 벽 스냅 · 복도→방 경로 벽 교차 0
   *   F. 층별 예쁜 고정 슬롯 청사진 — 1F 카운터→중앙복도→방1~4 · 2F 식당+방2 · 3F 헬스장+방2 ·
   *      4F 방2(+연회·댄스 예정) · 5F 방1(+스카이라운지 예정) · 미구현 시설은 계속 숨김
   * ================================================================== */
  (function () {
    'use strict';
    if (typeof window === 'undefined' || typeof document === 'undefined') return;

    var M63_BUILD = 'M6.6.5';
    var UX_KEY = 'ha_ux_mode';
    var M63 = { uxMode: 'simple', ready: false, preview: null, moreOpen: false, slotCache: null };
    var stat = { modeSets: 0, dockRenders: 0, moreOpens: 0, slotTaps: 0, previews: 0, slotBuilds: 0, facOpens: 0, facBuilds: 0,
      repairModals: 0, repairDone: 0, recoveries: 0, rescues: 0, rescueShown: 0, tidy: 0, ratingOpens: 0, negSince: 0, negTicks: 0, wallBlocks: 0 };

    function esc63(v) { try { return (typeof esc === 'function') ? esc(v) : String(v == null ? '' : v); } catch (e) { return String(v == null ? '' : v); } }
    function num63(n) { try { return Math.round(Number(n) || 0).toLocaleString(); } catch (e) { return String(Math.round(Number(n) || 0)); } }
    function toast63(m) { try { showToast(m); } catch (e) {} }
    function save63() { try { saveState(true); } catch (e) {} }
    function isSimple() { return M63.uxMode !== 'advanced'; }
    function floorNow() { try { return (window.__HA_M61__ && __HA_M61__.active) ? (__HA_M61__.active() | 0) : 0; } catch (e) { return 0; } }
    function stageNow() { try { return (typeof cityStage === 'function') ? cityStage() : 1; } catch (e) { return 1; } }
    function staffN(role) { try { var n = 0; for (var i = 0; i < (G.staff || []).length; i++) if (G.staff[i] && G.staff[i].role === role) n++; return n; } catch (e) { return 0; } }
    function hireC(role) { try { return (typeof hireCost === 'function') ? hireCost(role) : 0; } catch (e) { return 0; } }
    function toolNow() { try { return (window.__HA_M34__ && __HA_M34__.getTool) ? __HA_M34__.getTool() : 'pan'; } catch (e) { return 'pan'; } }
    function modalOpen() { try { var mb = document.getElementById('modalBg'); return !!(mb && mb.classList && mb.classList.contains('show')); } catch (e) { return false; } }

    /* ---------------- 0-c) M6.6.1 [GPT #573 P1-1] — 캔버스 탭 → 모달 직후 같은 터치의 합성 mouse/click 차단 ----------------
     *  pointerup → 모달 open → touchend → mousedown/up/click 이 그 좌표의 모달 카드(예: 바 8,000원)나 배경에
     *  그대로 들어가던 문제. 모달을 연 직후 600ms 안에 새 pointerdown 없이 오는 click/mousedown/mouseup 은 삼킨다.
     *  새 탭(독립 pointerdown)이 오면 즉시 해제 → 2탭=미리보기, 3탭=건설은 정상. */
    var m661TapGuard = { openedAt: 0, downAt: 0, downN: 0, seenN: 0, blocked: 0, lastBlockAt: 0 };
    function m661NowMs() { try { return (typeof performance !== 'undefined' && performance.now) ? performance.now() : Date.now(); } catch (e) { return Date.now(); } }
    function m661GuardArm() {
      try { m661TapGuard.openedAt = m661NowMs(); m661TapGuard.seenN = m661TapGuard.downN; m661TapGuard.blocked = 0; } catch (e) {}
    }
    function m661GuardFresh() {
      var tg = m661TapGuard;
      if (!tg.openedAt) return false;
      if (tg.downN > tg.seenN) { tg.openedAt = 0; return true; }
      if (m661NowMs() - tg.openedAt > 600) { tg.openedAt = 0; return true; }
      return false;
    }
    function m661GuardSynthetic() { return !!m661TapGuard.openedAt && !m661GuardFresh(); }
    (function () {
      var mark = function () { try { m661TapGuard.downN++; m661TapGuard.downAt = m661NowMs(); } catch (e) {} };
      try { document.addEventListener('pointerdown', mark, true); } catch (e0) {}
      /* PointerEvent 가 없는 구형 웹뷰만 mousedown 폴백(터치 합성 mousedown 을 새 입력으로 오인하지 않게) */
      try { if (typeof window === 'undefined' || !window.PointerEvent) document.addEventListener('mousedown', mark, true); } catch (e1) {}
      try {
        document.addEventListener('click', function (ev) {
          try {
            if (m661GuardSynthetic()) {
              m661TapGuard.blocked++; m661TapGuard.lastBlockAt = Date.now();
              ev.preventDefault(); ev.stopPropagation(); if (ev.stopImmediatePropagation) ev.stopImmediatePropagation();
              return;
            }
          } catch (e2) {}
        }, true);
      } catch (e3) {}
      try {
        var swallow = function (ev) {
          try { if (m661GuardSynthetic()) { ev.preventDefault(); ev.stopPropagation(); if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } } catch (e4) {}
        };
        document.addEventListener('mousedown', swallow, true);
        document.addEventListener('mouseup', swallow, true);
      } catch (e5) {}
    })();

    /* ---------------- 0-b) M6.3.1 도우미: 3F 헬스장 해금 정합 · 층 무관 고장 목록 · 확장 청사진 ---------------- */
    /* [P1-3] 3F(인덱스 2)가 열렸거나 4단계면 헬스장 해금 — ZONE_TYPES.gym.unlockStage 와 헬스장 아이템 unlockStage 를 동기화.
       3F 를 열었는데 헬스장이 4단계 잠금으로 남아 3F 청사진(헬스장+방2)을 완성 못하던 문제 수정. */
    function m63GymOpen() {
      try {
        if (typeof cityStage === 'function' && cityStage() >= 4) return true;
        var M = (window.__HA_M61__ && __HA_M61__.__M) ? __HA_M61__.__M : null;
        if (M && M.floors && M.floors[2] && M.floors[2].unlocked) return true;
      } catch (e) {}
      return false;
    }
    function m63SyncGymUnlock() {
      try {
        if (typeof ZONE_TYPES === 'undefined' || !ZONE_TYPES.gym) return;
        var want = m63GymOpen() ? 1 : 4;
        if (ZONE_TYPES.gym.unlockStage !== want) ZONE_TYPES.gym.unlockStage = want;
        if (!M63._gymItems) {
          var arr = [];
          try {
            for (var i = 0; i < CATALOG.length; i++) {
              var d = CATALOG[i]; if (!d) continue;
              if ((d.allowedZones && d.allowedZones.indexOf('gym') !== -1) || (d.zoneTags && d.zoneTags.indexOf('gym_equip') !== -1)) { arr.push({ d: d, orig: d.unlockStage }); }
            }
          } catch (e0) {}
          M63._gymItems = arr;
        }
        for (var j = 0; j < M63._gymItems.length; j++) {
          var it = M63._gymItems[j];
          if (it.d.unlockStage !== want) it.d.unlockStage = want;
        }
      } catch (e) {}
    }
    /* 층 무관 고장 가구 목록 (M61 allInstances → {inst, floorId}) */
    function m63BrokenAll(zoneId) {
      var out = [];
      try {
        var z = null;
        if (zoneId) { try { z = zoneById(zoneId); } catch (eZ) { z = null; } }
        var list = [];
        if (window.__HA_M61__ && __HA_M61__.allInstances) list = __HA_M61__.allInstances();
        else list = G.instances || [];
        for (var i = 0; i < list.length; i++) {
          var it = list[i];
          if (!it || it.state !== 'broken') continue;
          if (z) {
            var fz = (typeof z.floorId === 'number') ? z.floorId : 0;
            var fi = (typeof it.floorId === 'number') ? it.floorId : 0;
            if (fi !== fz) continue;
            if (it.x < z.x1 || it.x > z.x2 || it.y < z.y1 || it.y > z.y2) continue;
          }
          out.push(it);
        }
      } catch (e) {}
      return out;
    }
    function m63ZoneOfInst(it) {
      try {
        var f = (typeof it.floorId === 'number') ? (it.floorId | 0) : floorNow();
        var M = (window.__HA_M61__ && __HA_M61__.__M) ? __HA_M61__.__M : null;
        if (M && M.zMap && M.zMap[f]) {
          var id = M.zMap[f].get(key2(it.x, it.y));
          if (id && M.zoneAll) return M.zoneAll.get(id) || null;
        }
      } catch (e) {}
      try { return (typeof zoneAt === 'function') ? zoneAt(it.x, it.y) : null; } catch (e2) { return null; }
    }
    function m63FloorHasCorridor() {
      try { for (var i = 0; i < G.zones.length; i++) if (G.zones[i] && G.zones[i].type === 'corridor') return true; } catch (e) {}
      return false;
    }
    function m63RoomsOnFloor0() {
      try { var n = 0; for (var i = 0; i < G.zones.length; i++) if (G.zones[i] && G.zones[i].type === 'room') n++; return n; } catch (e) { return 0; }
    }
    /* 1F ‘복도 연장’ 후보 (기존 m40 확장 산식 재사용 · 5칸 단위) */
    function m63CorridorExtList() {
      try { if (typeof m40CorridorExtList === 'function') return m40CorridorExtList(); } catch (e) {}
      return [];
    }
    function m63FindExtQ(rect) {
      try {
        var l = m63CorridorExtList();
        for (var i = 0; i < l.length; i++) {
          var q = l[i];
          if (q.x1 === rect.x1 && q.y1 === rect.y1 && q.x2 === rect.x2 && q.y2 === rect.y2) return q;
        }
      } catch (e) {}
      return null;
    }

    /* ---------------- 0) CSS ---------------- */
    function m63InjectCss() {
      try {
        if (document.getElementById('m63Style')) return;
        var st = document.createElement('style');
        st.id = 'm63Style';
        st.textContent = `
body.m63-simple .m63-dock { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 6px; width: 100%; }
.m63-dock { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 6px; width: 100%; }
.m63-btn { display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 1px; min-height: 52px; padding: 5px 4px; border-radius: 14px; border: 1.6px solid #ecd2a4; background: #fffaf0; color: #4a3320; cursor: pointer; box-shadow: 0 3px 0 #e4cfa4, inset 0 1px 0 #fff; touch-action: manipulation; }
.m63-btn:active { transform: translateY(1px); box-shadow: 0 1px 0 #e4cfa4; }
.m63-btn .m63-ico { font-size: 17px; line-height: 1.05; }
.m63-btn b { font-size: 13px; font-weight: 900; line-height: 1.15; white-space: nowrap; }
.m63-btn small { font-size: 9px; font-weight: 700; color: #7a6a58; line-height: 1.15; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 100%; }
.m63-btn.m63-b-room { border-color: #e9b46a; background: linear-gradient(180deg, #fff8e6, #ffe9b8); box-shadow: 0 3px 0 #d6a651, inset 0 1px 0 #fff; }
.m63-btn.m63-b-room b { font-size: 14px; }
@media (max-width: 400px) { .m63-btn { min-height: 46px; padding: 3px 2px; border-radius: 12px; } .m63-btn .m63-ico { font-size: 15px; } .m63-btn b { font-size: 12px; } .m63-btn.m63-b-room b { font-size: 12.5px; } .m63-btn small { font-size: 8px; } }

#m63MoreMenu { position: absolute; z-index: 34; min-width: 186px; max-width: 240px; background: rgba(255,253,247,.98); border: 1.6px solid #e6c48a; border-radius: 14px; box-shadow: 0 8px 22px rgba(90,60,20,.28); padding: 6px; display: flex; flex-direction: column; gap: 4px; }
#m63MoreMenu[hidden] { display: none; }
#m63MoreMenu .m63-mm-head { font-size: 10px; font-weight: 800; color: #8a6a40; padding: 2px 6px 1px; }
#m63MoreMenu .m63-mm-item { display: flex; align-items: center; gap: 6px; width: 100%; text-align: left; border: 1.3px solid #ecd6ac; background: #fffaf0; color: #4a3320; border-radius: 10px; padding: 7px 9px; font-size: 12px; font-weight: 800; cursor: pointer; min-height: 38px; }
#m63MoreMenu .m63-mm-item small { font-size: 9.5px; color: #7a6a58; font-weight: 700; margin-left: auto; }
#m63MoreMenu .m63-mm-item.m63-mm-main { border-color: #e0a23c; background: linear-gradient(180deg,#fff6d8,#ffe6a8); font-size: 13px; font-weight: 900; }
#m63MoreMenu .m63-mm-item:active { transform: translateY(1px); }

#m63SlotBar { position: absolute; left: 50%; bottom: 8px; transform: translateX(-50%); z-index: 30; display: flex; align-items: center; gap: 6px; max-width: calc(100% - 16px); padding: 6px 8px; border-radius: 14px; background: rgba(255,251,240,.98); border: 1.6px solid #e0a23c; box-shadow: 0 6px 18px rgba(90,60,20,.28); }
#m63SlotBar[hidden] { display: none; }
#m63SlotBar .m63-sb-txt { font-size: 10.5px; font-weight: 800; color: #5a3d18; line-height: 1.25; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
#m63SlotBar .m63-sb-ok { flex-shrink: 0; border: none; border-radius: 999px; padding: 8px 12px; background: #f0a53a; color: #fff; font-size: 11.5px; font-weight: 900; cursor: pointer; box-shadow: 0 2px 0 #c9831e; min-height: 38px; }
#m63SlotBar .m63-sb-no { flex-shrink: 0; border: 1.3px solid #d9c39a; border-radius: 999px; padding: 7px 11px; background: #fbf5e8; color: #6b4a20; font-size: 11px; font-weight: 800; cursor: pointer; min-height: 38px; }

.m63-slot-modal .m63-cards { display: flex; flex-direction: column; gap: 6px; }
.m63-slot-modal .m63-card { display: flex; align-items: center; gap: 8px; width: 100%; text-align: left; border: 1.5px solid #ecd2a4; background: #fffaf0; border-radius: 13px; padding: 8px 10px; cursor: pointer; color: #4a3320; min-height: 48px; }
.m63-slot-modal .m63-card .m63-c-ico { font-size: 22px; flex-shrink: 0; }
.m63-slot-modal .m63-card .m63-c-main { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 1px; }
.m63-slot-modal .m63-card b { font-size: 13px; font-weight: 900; }
.m63-slot-modal .m63-card small { font-size: 10px; font-weight: 700; color: #6b5540; line-height: 1.25; }
.m63-slot-modal .m63-card .m63-c-go { flex-shrink: 0; font-size: 11px; font-weight: 900; color: #a6761f; }
.m63-slot-modal .m63-card:disabled, .m63-slot-modal .m63-card.m63-off { opacity: .55; cursor: default; }
.m63-slot-modal .m63-card.m63-primary { border-color: #e0a23c; background: linear-gradient(180deg,#fff6d8,#ffedc0); }
.m63-fc-lead { margin: 0 0 8px; font-size: 11.5px; font-weight: 800; color: #6b4a20; line-height: 1.35; }
.m63-row { display: flex; justify-content: space-between; gap: 8px; padding: 5px 0; border-bottom: 1px dotted #e6d5b8; font-size: 11px; font-weight: 700; color: #6b5540; }
.m63-row b { color: #4a2f14; font-weight: 900; text-align: right; }
.m63-row b.m63-short { color: #a94438; }
.m63-rg-top { display: flex; justify-content: space-between; align-items: center; gap: 6px; flex-wrap: wrap; margin: 0 0 8px; font-size: 11.5px; font-weight: 800; color: #6b4a20; }
.m63-rg-now b, .m63-rg-weak b { color: #3f2a12; font-weight: 900; }
.m63-rg-card { display: flex; align-items: center; justify-content: space-between; gap: 8px; padding: 7px 8px; margin-bottom: 6px; border: 1.3px solid #ecd9b8; border-radius: 12px; background: #fffdf8; }
.m63-rg-card.weak { border-color: #e8a23c; background: linear-gradient(180deg, #fff8e6, #ffefc8); }
.m63-rg-l { display: flex; align-items: center; gap: 6px; min-width: 0; flex: 1; }
.m63-rg-ico { font-size: 17px; line-height: 1; flex-shrink: 0; }
.m63-rg-mid { display: flex; flex-direction: column; min-width: 0; gap: 1px; }
.m63-rg-nm { font-size: 12.5px; font-weight: 900; color: #4a3218; white-space: nowrap; }
.m63-rg-tag { font-style: normal; font-size: 9px; font-weight: 900; color: #a0520f; background: #ffe2a8; border-radius: 999px; padding: 1px 6px; margin-left: 3px; }
.m63-rg-desc { font-size: 10px; font-weight: 700; color: #7d6a52; white-space: normal; word-break: keep-all; line-height: 1.25; }
.m63-rg-r { display: flex; flex-direction: column; align-items: flex-end; gap: 3px; flex-shrink: 0; }
.m63-rg-v { font-size: 12.5px; font-weight: 900; color: #4a2f14; white-space: nowrap; }
.m63-rg-btn { flex-shrink: 0; border: 1.3px solid #e0a23c; background: #fff4d9; color: #6b4713; border-radius: 999px; padding: 5px 10px; font-size: 10.5px; font-weight: 900; cursor: pointer; min-height: 30px; white-space: nowrap; }
@media (max-height: 520px) {
  .m63-rg-card { padding: 4px 6px; margin-bottom: 4px; }
  .m63-rg-desc { font-size: 9px; }
  .m63-rg-btn { min-height: 26px; padding: 4px 8px; font-size: 9.5px; }
  .m63-rg-ico { font-size: 14px; }
}
.m63-acts { display: flex; gap: 6px; justify-content: flex-end; margin-top: 10px; flex-wrap: wrap; }
.m63-ok { border: none; border-radius: 999px; padding: 9px 14px; background: #f0a53a; color: #fff; font-size: 12px; font-weight: 900; cursor: pointer; min-height: 42px; }
.m63-ok:disabled { opacity: .5; }
.m63-no { border: 1.4px solid #d9c39a; border-radius: 999px; padding: 9px 13px; background: #fbf5e8; color: #6b4a20; font-size: 11.5px; font-weight: 800; cursor: pointer; min-height: 42px; }
.m63-warn { margin: 6px 0 0; font-size: 10.5px; font-weight: 800; color: #a94438; line-height: 1.35; }
.m63-ok-txt { color: #2f7d4f; }

#m63Diag { margin-top: 6px; padding: 6px 0 0; border-top: 1px dashed #e0c9a0; }
#m63Diag h4 { margin: 0 0 4px; font-size: 11px; color: #7a4a20; }
#m63Diag .m63-drow { display: flex; align-items: center; gap: 4px; justify-content: space-between; font-size: 10.5px; font-weight: 800; color: #6b4a20; padding: 3px 0; line-height: 1.3; }
#m63Diag .m63-drow span { flex: 1; min-width: 0; }
#m63Diag .m63-dbtn { flex-shrink: 0; border: 1.2px solid #e0a23c; background: #fff4d9; color: #6b4713; border-radius: 999px; padding: 3px 8px; font-size: 10px; font-weight: 900; cursor: pointer; min-height: 28px; }
#m63Diag .m63-dok { font-size: 10.5px; font-weight: 800; color: #2f7d4f; }

/* GPT #515 (5) — 검사창 가구 슬롯 2열 넉넉하게: '간이 매트'·'접이식 러기지랙' 줄바꿈 정리 */
.ip-sec .m34-slots { grid-template-columns: repeat(2, minmax(0, 1fr)) !important; gap: 4px; }
.ip-sec .m34-slot-chip { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; font-size: 10px; padding: 4px 5px; line-height: 1.25; min-width: 0; }
.ip-sec .m34-slot-chip small { font-size: 8.5px; }

/* 고급 꾸미기(자유 도구) 중에는 간단 모드용 관리인 튜토리얼 말풍선을 숨겨 하단 탭과의 겹침 0 */
body.m63-advanced #m46Guide { display: none !important; }
/* [Muse #518 P2] 토스트가 다음 목표 칩(#m62GoalChip)을 덮지 않도록 — 토스트 표시 중에는 목표 칩을 아래로 내림 */
/* [Muse #518 P2] 고용 행 전체 탭 가능 시각 */
.m40-sq-row { cursor: pointer; }
.m40-sq-row:active { background: rgba(240,165,58,.12); }

/* 기본(간단) 모드에서 파괴·철거 버튼 숨김 — 고급 꾸미기에서만 노출 */
body.m63-simple #m34CtxBar .m44-del-btn,
body.m63-simple #m44SelX,
body.m63-simple #ipEraseZone,
body.m63-simple #toolStrip [data-tool="demolish"],
body.m63-simple #toolStrip [data-tool="zoneerase"] { display: none !important; }

/* M6.3.1 [P2] — 방/시설 메뉴의 중복 '직접 꾸미기' 정리: 간단 모드에서는 ⋯ 더보기에만 노출 */
body.m63-simple .m62-pm-direct,
body.m63-simple .m40-sq-extra-btn[data-m40="edit"],
body.m63-simple .m40-sq-extra { display: none !important; }
/* M6.3.1 [P2] — 고장 목표 칩은 탭하면 수리 모달(층 무관) */
body.m63-simple #m62GoalChip[data-m63goalrepair="1"] { pointer-events: auto; cursor: pointer; }
/* M6.3.1 [P2] — 리뷰 팝업은 점검 패널(z18+)보다 아래 · 패널 열림 중에는 숨김 */
body.m63-simple #m62ReviewCard { z-index: 14; }
body.m63-simple #m62ReviewCard.m63-rc-off { display: none !important; }
`;
        (document.head || document.documentElement).appendChild(st);
      } catch (e) {}
    }

    /* ---------------- 1) UX 모드 (ha_ux_mode: simple 기본 / advanced 롤백) ---------------- */
    function m63LoadMode() {
      var v = null;
      try { v = storageGet(UX_KEY); } catch (e) {}
      M63.uxMode = (v === 'advanced') ? 'advanced' : 'simple';
      return M63.uxMode;
    }
    function m63SaveMode() { try { storageSet(UX_KEY, M63.uxMode); } catch (e) {} }
    function m63ApplyBodyClass() {
      try {
        document.body.classList.toggle('m63-simple', isSimple());
        document.body.classList.toggle('m63-advanced', !isSimple());
      } catch (e) {}
    }
    function m63SyncDock(force) {
      try {
        var bar = document.getElementById('m40Easy');
        if (!bar) return;
        if (!isSimple()) { if (!bar.hidden) bar.hidden = true; return; }
        var staffN0 = (G && G.staff) ? G.staff.length : 0;
        var sig = [stageNow(), Math.round((G && G.cash) || 0), staffN0, floorNow(), (G && G.zones ? G.zones.length : 0), (G && G.instances ? G.instances.length : 0)].join('|');
        if (!force && sig === m63SyncDock._sig && !bar.hidden && bar.querySelector && bar.querySelector('.m63-dock')) return;
        m63SyncDock._sig = sig;
        var stagesUnlocked = stageNow();
        var facSub = stagesUnlocked >= 4 ? '식당·바·스파·헬스' : (stagesUnlocked >= 3 ? '식당·바' : (stagesUnlocked >= 2 ? '식당' : '2단계 해금'));
        /* M6.3.2 [P2] — 첫 [+ 방] 표기 통일: 중앙 복도 미설치면 '복도 먼저 · 1,515원', 복도 설치 후 '400원~ · 2탭' */
        var roomSub = '400원~ · 2탭';
        try {
          if (typeof m63NeedsCorridorFirst === 'function' && m63NeedsCorridorFirst()) {
            var cfq32 = m63CorridorFirstQuote();
            roomSub = '복도 먼저 · ' + num63(cfq32 && cfq32.q ? cfq32.q.total : 1515) + '원';
          }
        } catch (eRs32) {}
        bar.innerHTML = '<div class="m63-dock" id="m63Dock" data-ux="simple">' +
          '<button type="button" class="m63-btn m63-b-room" data-m40="room" aria-label="＋ 방 — 테마를 골라 2탭 만에 방 완성"><span class="m63-ico">🛏️</span><b>＋ 방</b><small>' + roomSub + '</small></button>' +
          '<button type="button" class="m63-btn m63-b-fac" data-m40="fac" aria-label="시설 — 식당·바·스파·헬스장"><span class="m63-ico">🍽️</span><b>시설</b><small>' + facSub + '</small></button>' +
          '<button type="button" class="m63-btn m63-b-staff" data-m40="staff" aria-label="직원 — 고용·인재"><span class="m63-ico">👷</span><b>직원</b><small>' + staffN0 + '명 근무 중</small></button>' +
          '</div>';
        bar.hidden = false;
        stat.dockRenders++;
      } catch (e) {}
    }
    function m63SetUxMode(mode, silent) {
      mode = (mode === 'advanced') ? 'advanced' : 'simple';
      if (M63.uxMode === mode && M63.ready) { m63ApplyBodyClass(); m63SyncDock(true); return M63.uxMode; }
      M63.uxMode = mode;
      M63.ready = true;
      stat.modeSets++;
      m63SaveMode();
      m63ApplyBodyClass();
      if (mode === 'advanced') {
        try { m40SetEasy(false, true); } catch (e1) {}
        try { m63CloseMore(); } catch (e2) {}
        try { tool = 'pan'; selected = null; inspectorOpen = false; inspectPanel.classList.remove('show'); } catch (e3) {}
        if (!silent) toast63('🛠️ 고급 꾸미기 — 건설·구역·가구·복도 도구가 열렸어요');
      } else {
        try { m40SetEasy(true, true); } catch (e4) {}
        try { m63CloseMore(); } catch (e5) {}
        if (!silent) toast63('✨ 간단 모드 — [+ 방] [시설] [직원] 3버튼만 써요');
      }
      try { m63SyncDock(true); } catch (e6) {}
      try { var mmR = m63EnsureMoreMenu(); if (mmR) { mmR.innerHTML = m63MoreMenuHtml(); } } catch (e6b) {}
      try { updateHud(); } catch (e7) {}
      try { save63(); } catch (e8) {}
      return M63.uxMode;
    }

    /* ---------------- 2) ⋯ → 고급 꾸미기 메뉴 ---------------- */
    function m63EnsureMoreMenu() {
      var vp = document.getElementById('viewport'); if (!vp) return null;
      var mm = document.getElementById('m63MoreMenu');
      if (mm) return mm;
      mm = document.createElement('div');
      mm.id = 'm63MoreMenu'; mm.hidden = true; mm.setAttribute('role', 'menu');
      vp.appendChild(mm);
      return mm;
    }
    function m63MoreMenuHtml() {
      var adv = !isSimple();
      return '<div class="m63-mm-head">⋯ 더보기</div>' +
        '<button type="button" class="m63-mm-item m63-mm-main" role="menuitem" data-m63="uxmode">' + (adv ? '✨ 간단 모드로 돌아가기 <small>3버튼</small>' : '🛠️ 고급 꾸미기 <small>건설·구역·가구</small>') + '</button>' +
        '<button type="button" class="m63-mm-item" role="menuitem" data-m63="upgrade">⬆️ 방 업그레이드 <small>차액 확인</small></button>' +
        '<button type="button" class="m63-mm-item" role="menuitem" data-m63="rating">⭐ 평점 올리기 <small>4.5 경로</small></button>' +
        /* M6.6 — 오늘의 미션 · DM소프트 다음 이야기(티저) */
        '<button type="button" class="m63-mm-item" role="menuitem" data-m63="missions">🎁 오늘의 미션 <small>3개 + 출석</small></button>' +
        '<button type="button" class="m63-mm-item" role="menuitem" data-m63="roadmap">🗺️ 다음 이야기 <small>DM소프트</small></button>' +
        '<button type="button" class="m63-mm-item" role="menuitem" data-m63="inspect">📋 점검 패널 <small>원클릭 복구</small></button>' +
        '<button type="button" class="m63-mm-item" role="menuitem" data-m40="rev">⭐ 리뷰</button>' +
        '<button type="button" class="m63-mm-item" role="menuitem" data-m40="fa" title="인재 시장 — 경력직 인재 영입">🤝 인재</button>' +
        '<button type="button" class="m63-mm-item" role="menuitem" data-m40="branch">✈️ 지점</button>' +
        (adv ? '' : '<button type="button" class="m63-mm-item" role="menuitem" data-m40="edit">🛠️ 직접 꾸미기</button>');
    }
    function m63OpenMore() {
      var mm = m63EnsureMoreMenu(); if (!mm) return;
      mm.innerHTML = m63MoreMenuHtml();
      var st = document.querySelector('.side-tools');
      var vp = document.getElementById('viewport');
      if (st && vp) {
        var sr = st.getBoundingClientRect(), vr = vp.getBoundingClientRect();
        mm.style.top = Math.round(Math.max(4, sr.bottom - vr.top + 4)) + 'px';
        mm.style.right = '6px';
        mm.style.left = 'auto';
      }
      mm.hidden = false;
      /* M6.6 — 짧은 화면(384×369)에서도 메뉴가 잘리지 않게: 넘치면 4px부터 스크롤 */
      try {
        mm.style.maxHeight = ''; mm.style.overflowY = '';
        var vr2 = vp.getBoundingClientRect(), mr2 = mm.getBoundingClientRect();
        if (mr2.height > vr2.height - 8) { mm.style.top = '4px'; mm.style.maxHeight = Math.max(60, Math.round(vr2.height - 8)) + 'px'; mm.style.overflowY = 'auto'; }
        else if ((mr2.bottom - vr2.top) > vr2.height - 4) { mm.style.top = Math.max(4, Math.round(vr2.height - mr2.height - 4)) + 'px'; }
      } catch (eFit) {}
      M63.moreOpen = true;
      stat.moreOpens++;
      try { if (window.__HA_M63_MORE_OPEN__) window.__HA_M63_MORE_OPEN__(); } catch (e) {}
    }
    function m63CloseMore() {
      var mm = document.getElementById('m63MoreMenu');
      if (mm) mm.hidden = true;
      M63.moreOpen = false;
    }
    function m63ToggleMore() { if (M63.moreOpen) m63CloseMore(); else m63OpenMore(); }

    /* ---------------- 3) 층별 청사진 슬롯 (기존 배치에서 파생 · 무변환) ---------------- */
    var M63_BLUEPRINTS = {
      0: [
        { id: 'f0_cor', kind: 'corridor', label: '중앙 복도', hint: '카운터 앞 중앙 복도', rect: { x1: 4, y1: 7, x2: 19, y2: 8 } },
        { id: 'f0_room1', kind: 'room', label: '방 1', hint: '복도에 딱 맞는 방', rect: { x1: 4, y1: 2, x2: 7, y2: 5 } },
        { id: 'f0_room2', kind: 'room', label: '방 2', hint: '복도에 딱 맞는 방', rect: { x1: 9, y1: 2, x2: 12, y2: 5 } },
        { id: 'f0_room3', kind: 'room', label: '방 3', hint: '복도에 딱 맞는 방', rect: { x1: 14, y1: 2, x2: 17, y2: 5 } },
        { id: 'f0_room4', kind: 'room', label: '방 4', hint: '복도에 딱 맞는 방', rect: { x1: 19, y1: 2, x2: 22, y2: 5 } }
      ],
      1: [
        { id: 'f1_room1', kind: 'room', label: '방 1', hint: '2F 방', rect: { x1: 7, y1: 2, x2: 10, y2: 5 } },
        { id: 'f1_room2', kind: 'room', label: '방 2', hint: '2F 방', rect: { x1: 12, y1: 2, x2: 15, y2: 5 } },
        { id: 'f1_rest', kind: 'restaurant', label: '식당', hint: '2F 식당', rect: { x1: 5, y1: 10, x2: 10, y2: 12 } }
      ],
      2: [
        { id: 'f2_room1', kind: 'room', label: '방 1', hint: '3F 방', rect: { x1: 7, y1: 2, x2: 10, y2: 5 } },
        { id: 'f2_room2', kind: 'room', label: '방 2', hint: '3F 방', rect: { x1: 12, y1: 2, x2: 15, y2: 5 } },
        { id: 'f2_gym', kind: 'gym', label: '헬스장', hint: '3F 휘트니스', rect: { x1: 7, y1: 10, x2: 10, y2: 12 } }
      ],
      3: [
        { id: 'f3_room1', kind: 'room', label: '방 1', hint: '4F 방', rect: { x1: 7, y1: 2, x2: 10, y2: 5 } },
        { id: 'f3_room2', kind: 'room', label: '방 2', hint: '4F 방', rect: { x1: 12, y1: 2, x2: 15, y2: 5 } },
        { id: 'f3_dancehall', kind: 'dancehall', label: '몽글 댄스홀', hint: '4F 몽글 댄스홀', rect: { x1: 5, y1: 10, x2: 10, y2: 12 } }
      ],
      4: [
        { id: 'f4_room1', kind: 'room', label: '방 1', hint: '5F 방', rect: { x1: 7, y1: 2, x2: 10, y2: 5 } },
        { id: 'f4_skylounge', kind: 'skylounge', label: '구름 위 스카이라운지', hint: '5F 구름 위 스카이라운지', rect: { x1: 5, y1: 10, x2: 10, y2: 12 } }
      ]
    };

    function m63CorridorQuote(rect) {
      var out = { ok: false, reason: '', floorCells: [], wallCells: [], floorCost: 0, wallCost: 0, doorCost: 0, total: 0 };
      if (!G || !rect) { out.reason = '상태 없음'; return out; }
      for (var y = rect.y1; y <= rect.y2; y++) for (var x = rect.x1; x <= rect.x2; x++) {
        if (!inBounds(x, y)) { out.reason = '부지 밖이에요'; return out; }
        var t = G.tiles[y][x];
        if (t.floor === 'road') { out.reason = '도로 위에는 복도를 놓을 수 없어요'; return out; }
        if (t.wall || t.door) { out.reason = '벽·문이 있는 자리예요'; return out; }
        if (INST_AT.has(key2(x, y))) { out.reason = '가구가 있는 자리예요'; return out; }
        if (ZONE_AT.has(key2(x, y))) { out.reason = '이미 구역이 있는 자리예요'; return out; }
        if (t.floor !== 'carpet') out.floorCells.push([x, y]);
      }
      for (var y2 = rect.y1 - 1; y2 <= rect.y2 + 1; y2++) for (var x2 = rect.x1 - 1; x2 <= rect.x2 + 1; x2++) {
        if (x2 >= rect.x1 && x2 <= rect.x2 && y2 >= rect.y1 && y2 <= rect.y2) continue;
        if (!inBounds(x2, y2)) { out.reason = '부지 가장자리예요'; return out; }
        var t2 = G.tiles[y2][x2];
        if (t2.floor === 'road') continue;
        if (t2.wall || t2.door) continue;
        if (INST_AT.has(key2(x2, y2))) continue;
        if (ZONE_AT.has(key2(x2, y2))) continue;
        out.wallCells.push([x2, y2]);
      }
      out.floorCost = out.floorCells.length * FLOORS.carpet.cost;
      out.wallCost = out.wallCells.length * WALL_COST;
      out.doorCost = DOOR_COST;
      out.total = out.floorCost + out.wallCost + out.doorCost;
      out.ok = true;
      return out;
    }
    function m63BuildCorridorAt(rect) {
      var q = m63CorridorQuote(rect);
      if (!q.ok) { toast63('🚪 ' + (q.reason || '여기에 복도를 놓을 수 없어요')); return null; }
      if (G.cash < q.total) { toast63('💰 코인이 부족해요 — 복도 ' + num63(q.total) + '원 (지금 ' + num63(G.cash) + '원)'); return null; }
      var bk = null;
      try {
        bk = { cash: G.cash, capex: G.daily.capex || 0, refunds: G.daily.refunds || 0, seq: G.seq, txLen: (G.paidTxIds || []).length, tiles: [] };
        for (var y = rect.y1 - 1; y <= rect.y2 + 1; y++) for (var x = rect.x1 - 1; x <= rect.x2 + 1; x++) {
          if (!inBounds(x, y)) continue; var tt = G.tiles[y][x];
          bk.tiles.push({ x: x, y: y, floor: tt.floor, wall: !!tt.wall, door: !!tt.door, pf: !!tt.pf, pw: !!tt.pw, pd: !!tt.pd });
        }
      } catch (e0) { bk = null; }
      try {
        for (var i = 0; i < q.floorCells.length; i++) { var c = q.floorCells[i]; var tf = G.tiles[c[1]][c[0]]; tf.floor = 'carpet'; tf.pf = true; }
        for (var j = 0; j < q.wallCells.length; j++) { var c2 = q.wallCells[j]; var tw = G.tiles[c2[1]][c2[0]]; tw.wall = true; tw.door = false; tw.pw = true; tw.pd = false; }
        G.cash -= (q.floorCost + q.wallCost); G.daily.capex += (q.floorCost + q.wallCost);
        var z = null;
        try { z = paintZone('corridor', rect.x1, rect.y1, rect.x2, rect.y2); } catch (eP) { z = null; }
        if (!z) {
          if (bk) {
            G.cash = bk.cash; G.daily.capex = bk.capex; G.daily.refunds = bk.refunds; G.seq = bk.seq;
            if (G.paidTxIds && G.paidTxIds.length > bk.txLen) G.paidTxIds.length = bk.txLen;
            for (var k = 0; k < bk.tiles.length; k++) { var s = bk.tiles[k]; var tr = G.tiles[s.y][s.x]; tr.floor = s.floor; tr.wall = s.wall; tr.door = s.door; tr.pf = s.pf; tr.pw = s.pw; tr.pd = s.pd; }
          }
          toast63('❌ 복도를 놓을 수 없어요'); return null;
        }
        var doors = 0;
        try {
          if (window.__HA_M39__) {
            var dq = __HA_M39__.doorQuote(z.id);
            if (dq && dq.spots && dq.spots.length && G.cash >= dq.cost) { var dr = __HA_M39__.autoDoors(z.id); if (dr && dr.ok) doors = dr.added; }
          }
        } catch (eD) {}
        try { bumpTopology(); } catch (eB) {}
        try { refreshZones(); } catch (eR) {}
        save63();
        try { updateHud(); } catch (eH) {}
        return { zone: z, cost: q.floorCost + q.wallCost + (doors ? DOOR_COST : 0), doors: doors };
      } catch (e) { return null; }
    }

    function m63StaffNeeds(kind) {
      var out = [];
      if (kind === 'restaurant') {
        if (staffN('chef') < 1) out.push({ role: 'chef', name: '요리사', cost: hireC('chef') });
        if (staffN('server') < 1) out.push({ role: 'server', name: '콩이(서빙)', cost: hireC('server') });
      } else if (kind === 'bar') {
        if (staffN('server') < 1) out.push({ role: 'server', name: '콩이(서빙)', cost: hireC('server') });
      }
      return out;
    }
    function m63StaffTxt(list) {
      if (!list || !list.length) return '추가 인력 없음';
      var parts = [];
      for (var i = 0; i < list.length; i++) parts.push(list[i].name + ' ' + num63(list[i].cost) + '원');
      return parts.join(' · ');
    }
    function m63QuoteKindAt(kind, rect) {
      var stage = stageNow();
      try { m63SyncGymUnlock(); } catch (eG0) {}
      if (kind === 'corridor_ext') {
        var qe = m63FindExtQ(rect);
        if (!qe) return { ok: false, reason: '복도 확장 자리가 없어요' };
        return { ok: true, total: qe.cost, staff: [], staffTotal: 0, grand: qe.cost, grandTxt: '복도 +5칸 확장 ' + num63(qe.cost) + '원' + (qe.refund ? (' (벽 환급 ' + num63(qe.refund) + '원 포함)') : ''), reason: '' };
      }
      if (kind === 'corridor') {
        var qc = m63CorridorQuote(rect);
        if (!qc.ok) return { ok: false, reason: qc.reason };
        return { ok: true, total: qc.floorCost + qc.wallCost, staff: [], staffTotal: 0, grand: qc.total, grandTxt: num63(qc.total) + '원 (바닥·벽 ' + num63(qc.floorCost + qc.wallCost) + '원 + 자동 문 ' + num63(DOOR_COST) + '원)', reason: '' };
      }
      if (kind === 'room') {
        var pk = (window.__HA_M62__ && __HA_M62__.quotePackageAt) ? __HA_M62__.quotePackageAt('natural', rect) : null;
        if (!pk || !pk.ok) return { ok: false, reason: (pk && pk.reason) || '이 자리엔 방이 안 맞아요' };
        return { ok: true, total: pk.total, staff: [], staffTotal: 0, grand: pk.total, grandTxt: '🌿 포근 내추럴 ' + num63(pk.total) + '원 (바닥·벽·문·가구 포함)', reason: '' };
      }
      var zt = ZONE_TYPES[kind];
      if (!zt) return { ok: false, reason: '알 수 없는 시설' };
      if (zt.unlockStage > stage) return { ok: false, locked: true, reason: '🔒 ' + zt.unlockStage + '단계 해금' };
      var p = (typeof M43_PRESET_BY_KEY !== 'undefined' && M43_PRESET_BY_KEY) ? M43_PRESET_BY_KEY[kind] : null;
      if (!p) return { ok: false, reason: '프리셋 없음' };
      var q = m43PresetQuote(p, rect);
      if (!q || !q.ok) return { ok: false, reason: (q && q.reason) || '이 자리엔 안 맞아요' };
      var staff = m63StaffNeeds(kind);
      var st = 0; for (var i = 0; i < staff.length; i++) st += staff[i].cost || 0;
      var grand = q.total + st;
      var grandTxt = st > 0 ? ('설치 ' + num63(q.total) + '원 + 인력 ' + num63(st) + '원 = 최소 ' + num63(grand) + '원') : ('총 설치비 ' + num63(q.total) + '원');
      var outQ = { ok: true, total: q.total, staff: staff, staffTotal: st, grand: grand, grandTxt: grandTxt, preset: p, reason: '' };
      /* M6.4 — 시설 유도 퀘스트 보상(계약비 0원 무료 합류) 안내·금액 보정 훅 */
      try { if (window.__HA_M64__ && typeof window.__HA_M64__.adjustQuote === 'function') window.__HA_M64__.adjustQuote(kind, outQ, rect); } catch (eM64q) {}
      return outQ;
    }

    function m63RectFreeForSlot(rect, excludeZones) {
      for (var y = rect.y1; y <= rect.y2; y++) for (var x = rect.x1; x <= rect.x2; x++) {
        if (!inBounds(x, y)) return false;
        if (ZONE_AT.has(key2(x, y))) return false;
        if (INST_AT.has(key2(x, y))) return false;
        var t = G.tiles[y][x];
        if (t.wall || t.door || t.floor === 'road') return false;
      }
      return true;
    }
    function m63ZoneOverlapsRect(z, rect) {
      return !(z.x2 < rect.x1 || z.x1 > rect.x2 || z.y2 < rect.y1 || z.y1 > rect.y2);
    }
    /* M6.3.1 — 복도 주변 다음 방 추천 자리(4×4 패키지) 스캔. 추천 방 1~4 를 다 채운 뒤에도 방을 계속 지을 수 있게.
       다른 구역·가구·벽·도로·확장 복도 자리와 겹치지 않는 곳만 견적이 통과한 자리로 돌려준다. */
    function m63NextRoomCandidates(limit, avoidRects) {
      var out = [];
      try {
        var f = floorNow();
        var _ck = [f, G.seq, G.zones.length, G.instances.length, stageNow(), (limit | 0), JSON.stringify(avoidRects || [])].join('|');
        if (M63.ncCache && M63.ncCache.k === _ck) return JSON.parse(JSON.stringify(M63.ncCache.list));
        var cors = [];
        for (var i = 0; i < G.zones.length; i++) if (G.zones[i] && G.zones[i].type === 'corridor') cors.push(G.zones[i]);
        if (!cors.length) return out;
        var bp = M63_BLUEPRINTS[f] || [];
        var planned = [];
        for (var b = 0; b < bp.length; b++) if (bp[b].planned) planned.push(bp[b].rect);
        var ax = 0, ay = 0, nn = 0;
        for (var c = 0; c < cors.length; c++) { ax += (cors[c].x1 + cors[c].x2) / 2; ay += (cors[c].y1 + cors[c].y2) / 2; nn++; }
        ax /= Math.max(1, nn); ay /= Math.max(1, nn);
        var seen = {};
        var cands = [];
        for (var ci = 0; ci < cors.length; ci++) {
          var cz = cors[ci];
          /* M6.6 [동명님 #14875·#14913] — 4×4 방이 복도와 공유 벽 1장으로 딱 붙는 flush 조건(dx==2 || dy==2)이
             복도 위쪽·왼쪽에서도 성립하도록 스캔 시작을 -5 로 (기존 -4 는 dx/dy==1 이 되어 후보 0개). 전 층 공통. */
          var minX = Math.max(0, cz.x1 - 5), maxX = Math.min(G.cols - 4, cz.x2 + 2);
          var minY = Math.max(0, cz.y1 - 5), maxY = Math.min(G.rows - 4, cz.y2 + 2);
          for (var y1 = minY; y1 <= maxY; y1++) for (var x1 = minX; x1 <= maxX; x1++) {
            var rect = { x1: x1, y1: y1, x2: x1 + 3, y2: y1 + 3 };
            if (!(rect.x2 < cz.x1 || rect.x1 > cz.x2 || rect.y2 < cz.y1 || rect.y1 > cz.y2)) continue;
            var dx = rect.x1 > cz.x2 ? rect.x1 - cz.x2 : (cz.x1 > rect.x2 ? cz.x1 - rect.x2 : 0);
            var dy = rect.y1 > cz.y2 ? rect.y1 - cz.y2 : (cz.y1 > rect.y2 ? cz.y1 - rect.y2 : 0);
            /* M6.4 [동명님 #13662] — 복도와 '빈 잔디 틈 0칸'으로 딱 붙는 자리만: 맞닿은 변이 겹치고 직교 거리 2칸(=공유 벽 1장).
               기존 max(dx,dy)<=2 는 대각(2,2)·엇갈림 자리를 허용해 복도 옆에 한 칸 띄운 듯 어긋난 방이 지어졌다. */
            var xOverlap = (rect.x1 <= cz.x2 && rect.x2 >= cz.x1);
            var yOverlap = (rect.y1 <= cz.y2 && rect.y2 >= cz.y1);
            var flush = (xOverlap && dy === 2) || (yOverlap && dx === 2);
            if (!flush) continue;
            var k = x1 + ',' + y1; if (seen[k]) continue; seen[k] = 1;
            if (!m63RectFreeForSlot(rect)) continue;
            var bad = false;
            for (var p = 0; p < planned.length; p++) if (m63ZoneOverlapsRect(planned[p], rect)) { bad = true; break; }
            if (!bad && avoidRects) for (var a = 0; a < avoidRects.length; a++) if (m63ZoneOverlapsRect(avoidRects[a], rect)) { bad = true; break; }
            if (bad) continue;
            var q = null;
            try { q = (window.__HA_M62__ && __HA_M62__.quotePackageAt) ? __HA_M62__.quotePackageAt('natural', rect) : null; } catch (eQ) { q = null; }
            if (!q || !q.ok) continue;
            var d = q.door || null;
            var score = (d ? (Math.abs(d.x - ax) + Math.abs(d.y - ay)) : 60) + (rect.y1 > cz.y2 ? 0.5 : 0);
            cands.push({ rect: rect, score: score });
          }
        }
        cands.sort(function (a, b2) { return a.score - b2.score; });
        /* M6.6 [동명님 #14875·#14913] — 복도 위/아래/좌/우 골고루: 최고점 1개 + 다른 방향 1개 + 나머지 점수순 */
        var sideOf63 = function (r) { return r.y2 < cz.y1 ? 'up' : (r.y1 > cz.y2 ? 'down' : (r.x2 < cz.x1 ? 'left' : 'right')); };
        var clashWith63 = function (r2) {
          for (var o = 0; o < out.length; o++) {
            var orr = out[o].rect;
            /* M6.4 — 추천 자리끼리 겹치지 않게. (rect 는 벽 링 제외 좌표라 가장자리 2칸 차이 = 벽 1장 공유 딱 붙음 · 잔디 틈 0) */
            if (!(r2.x2 + 1 < orr.x1 || r2.x1 - 1 > orr.x2 || r2.y2 + 1 < orr.y1 || r2.y1 - 1 > orr.y2)) return true;
          }
          return false;
        };
        var _has63 = function (r) { for (var h = 0; h < out.length; h++) if (out[h].rect.x1 === r.x1 && out[h].rect.y1 === r.y1) return true; return false; };
        for (var s = 0; s < cands.length && out.length < limit; s++) { if (clashWith63(cands[s].rect)) continue; out.push({ rect: cands[s].rect, score: cands[s].score, side: sideOf63(cands[s].rect) }); break; }
        if (out.length >= 1 && out.length < limit) {
          var fs63 = out[0].side;
          for (var s2 = 0; s2 < cands.length && out.length < limit; s2++) {
            if (sideOf63(cands[s2].rect) === fs63) continue;
            if (clashWith63(cands[s2].rect)) continue;
            out.push({ rect: cands[s2].rect, score: cands[s2].score, side: sideOf63(cands[s2].rect) }); break;
          }
        }
        for (var s3 = 0; s3 < cands.length && out.length < limit; s3++) {
          var r3 = cands[s3].rect; if (_has63(r3) || clashWith63(r3)) continue;
          out.push({ rect: r3, score: cands[s3].score, side: sideOf63(r3) });
        }
        try { M63.ncCache = { k: _ck, list: JSON.parse(JSON.stringify(out)) }; } catch (eC) {}
      } catch (e) {}
      return out;
    }
    function m63ActiveSlots(force) {
      try {
        if (!G || !G.tiles) return [];
        try { m63SyncGymUnlock(); } catch (eSG) {}
        var f = floorNow();
        /* 서명: 바뀌면 재계산 (프레임마다 견적 계산 금지) */
        var wallN = 0, doorN = 0;
        for (var yy = 0; yy < G.rows; yy++) { var row = G.tiles[yy]; for (var xx = 0; xx < G.cols; xx++) { var tt = row[xx]; if (!tt) continue; if (tt.wall) wallN++; if (tt.door) doorN++; } }
        var sig = [f, G.seq, G.zones.length, G.instances.length, wallN, doorN, stageNow()].join('|');
        if (!force && M63.slotCache && M63.slotCache.sig === sig) return M63.slotCache.slots;
        var slots = [];
        var bp = M63_BLUEPRINTS[f] || [];
        var hasCorridor = false;
        for (var z = 0; z < G.zones.length; z++) if (G.zones[z].type === 'corridor') hasCorridor = true;
        for (var i = 0; i < bp.length; i++) {
          var b = bp[i];
          var rect = b.rect;
          /* 기존 구역과 겹치면 이미 지은 것(또는 다른 배치) → 슬롯 숨김 */
          var overlapped = null;
          for (var z2 = 0; z2 < G.zones.length; z2++) { if (m63ZoneOverlapsRect(G.zones[z2], rect)) { overlapped = G.zones[z2]; break; } }
          if (b.planned) {
            if (overlapped) continue;
            if (!m63RectFreeForSlot(rect)) continue;
            slots.push({ id: b.id, floor: f, kind: b.kind, label: b.label, canvasLabel: b.canvasLabel || ('✨ ' + b.label), hint: b.hint || '', rect: rect, planned: true, state: 'planned', quote: null });
            continue;
          }
          if (b.kind === 'corridor') {
            if (hasCorridor || overlapped) continue;
            var qc = m63CorridorQuote(rect);
            if (!qc.ok) continue;
            slots.push({ id: b.id, floor: f, kind: 'corridor', label: b.label, canvasLabel: '✨ ' + b.label, hint: b.hint || '', rect: rect, state: 'ready', quote: qc });
            continue;
          }
          /* 방·시설 슬롯: 복도가 있어야 연결된다 (1F 는 중앙 복도 완성 후, 상층은 자동 랜딩 복도) */
          if (!hasCorridor) continue;
          if (overlapped) continue;
          var q = m63QuoteKindAt(b.kind, rect);
          if (!q || !q.ok) continue;
          slots.push({ id: b.id, floor: f, kind: b.kind, label: b.label, canvasLabel: '✨ ' + b.label, hint: b.hint || '', rect: rect, state: 'ready', quote: q });
        }
        /* M6.3.1 [동명님 #13468] — 청사진 방 1~4 는 ‘첫 4실 추천’일 뿐 제한이 아니다.
           추천 방을 다 채우면 복도 연장 + 다음 방 추천 자리(방 5·6 …)를 계속 내준다. */
        var baseRoomLeft = 0;
        for (var si = 0; si < slots.length; si++) if (slots[si].kind === 'room' && !slots[si].derived) baseRoomLeft++;
        if (f === 0 && hasCorridor && baseRoomLeft === 0) {
          var extList = m63CorridorExtList();
          var extRects = [];
          for (var ei = 0; ei < extList.length; ei++) extRects.push({ x1: extList[ei].x1, y1: extList[ei].y1, x2: extList[ei].x2, y2: extList[ei].y2 });
          if (extList.length) {
            var eq = extList[0];
            slots.push({ id: 'derived_ext_' + eq.x1 + '_' + eq.y1, floor: f, kind: 'corridor_ext', label: '복도 연장', canvasLabel: '✨ 복도 연장', hint: '방 5·6 자리를 위해 복도를 늘려요', rect: { x1: eq.x1, y1: eq.y1, x2: eq.x2, y2: eq.y2 }, state: 'ready', derived: true, quote: { ok: true, total: eq.cost, grand: eq.cost, grandTxt: '복도 +5칸 확장 ' + num63(eq.cost) + '원' } });
          }
          var nc = m63NextRoomCandidates(2, extRects);
          var nRoom = m63RoomsOnFloor0();
          for (var ni = 0; ni < nc.length; ni++) {
            var qn = m63QuoteKindAt('room', nc[ni].rect);
            if (!qn || !qn.ok) continue;
            slots.push({ id: 'derived_next_' + nc[ni].rect.x1 + '_' + nc[ni].rect.y1, floor: f, kind: 'room', label: '방 ' + (nRoom + ni + 1), canvasLabel: '✨ 방 ' + (nRoom + ni + 1), hint: '복도 옆 다음 방 자리', rect: nc[ni].rect, state: 'ready', quote: qn, derived: true });
          }
        } else if (f >= 1 && hasCorridor && baseRoomLeft === 0) {
          /* M6.6 [동명님 #14913] — 2F~5F 도 1F 처럼: 청사진 방을 다 지으면 복도 연장 + 복도 위/아래/좌/우 빈 잔디공간에
             추천 방 슬롯을 계속 내준다(기존에는 1F 만 복도 연장 슬롯·후보 방이 나왔음). */
          var extListF = m63CorridorExtList();
          var extRectsF = [];
          for (var efi = 0; efi < extListF.length; efi++) extRectsF.push({ x1: extListF[efi].x1, y1: extListF[efi].y1, x2: extListF[efi].x2, y2: extListF[efi].y2 });
          if (extListF.length) {
            var eqF = extListF[0];
            slots.push({ id: 'derived_ext_' + eqF.x1 + '_' + eqF.y1, floor: f, kind: 'corridor_ext', label: '복도 연장', canvasLabel: '✨ 복도 연장', hint: '빈 잔디 공간을 넓혀 추천 방 자리를 열어요', rect: { x1: eqF.x1, y1: eqF.y1, x2: eqF.x2, y2: eqF.y2 }, state: 'ready', derived: true, quote: { ok: true, total: eqF.cost, grand: eqF.cost, grandTxt: '복도 +5칸 확장 ' + num63(eqF.cost) + '원' } });
          }
          var nc2 = m63NextRoomCandidates(2, extRectsF);
          for (var nj = 0; nj < nc2.length; nj++) {
            var qn2 = m63QuoteKindAt('room', nc2[nj].rect);
            if (!qn2 || !qn2.ok) continue;
            slots.push({ id: 'derived_next_' + nc2[nj].rect.x1 + '_' + nc2[nj].rect.y1, floor: f, kind: 'room', label: '추천 방 자리', canvasLabel: '✨ 추천 방 자리', hint: '복도 옆 다음 방 자리', rect: nc2[nj].rect, state: 'ready', quote: qn2, derived: true });
          }
        } else if (f >= 1 && hasCorridor && baseRoomLeft > 0) {
          /* M6.6.1 [뮤즈 #572] — 3~5F 복도 연장 등장 조건 안내: 추천 방을 다 짓기 전에는 흐린 안내 pill 만 보여 준다 */
          try {
            var extHintL = m63CorridorExtList();
            if (extHintL && extHintL.length) {
              var eh0 = extHintL[0];
              slots.push({ id: 'derived_ext_hint_' + f, floor: f, kind: 'corridor_ext_hint', label: '복도 연장', canvasLabel: '🚪 복도 연장 · 추천 방 다 지으면 열림', hint: '추천 방을 다 지으면 복도 연장이 열려요', rect: { x1: eh0.x1, y1: eh0.y1, x2: eh0.x2, y2: eh0.y2 }, state: 'planned', planned: true, derived: true, hintOnly: true, quote: null });
            }
          } catch (eHint) {}
        }
        M63.slotCache = { sig: sig, slots: slots };
        return slots;
      } catch (e) { return []; }
    }
    function m63SlotsVisible() {
      try {
        if (!G || !G.tiles) return false;
        var intro = document.getElementById('m34Intro'); if (intro && !intro.hidden) return false;
        var op = document.getElementById('m49Opening'); if (op && !op.hidden) return false;
        if (window.__HA_M50__ && __HA_M50__.cutActive && __HA_M50__.cutActive()) return false;
        if (modalOpen()) return false;
        if (window.__HA_M58__ && __HA_M58__.simPaused && __HA_M58__.simPaused()) return false;
        return true;
      } catch (e) { return false; }
    }

    /* ---------------- 4) 슬롯 렌더 (Canvas 2D 오버레이 훅) ---------------- */
    function m63RectHit63(a, b, pad) {
      var p = (pad === undefined) ? 2 : pad;
      return !(a.x1 <= b.x0 - p || a.x0 >= b.x1 + p || a.y1 <= b.y0 - p || a.y0 >= b.y1 + p);
    }
    function m63DomBlocks63() {
      var out = [];
      try {
        var vp = document.getElementById('viewport'); if (!vp) return out;
        var vr = vp.getBoundingClientRect();
        /* M6.7.16 [뮤즈 #701 P2] — ? 도움말 버튼(#m6713HelpBtn)과 정보 카드(#m6710InfoCard)도 장애물로: 알림·코칭 카드가 ? 를 아래로 밀었을 때 '방 5·400원' 칩이 ? 를 덮던 겹침 제거 */
        var ids = ['m62Hud', 'm66Coach', 'm66MissionChip', 'm62ReviewCard', 'toast', 'm61FloorRail', 'alertStrip', 'm63SlotBar', 'm34CtxBar', 'm66TalentToast', 'm6713HelpBtn', 'm6710InfoCard'];
        for (var i = 0; i < ids.length; i++) {
          var el = document.getElementById(ids[i]); if (!el) continue;
          if (el.hidden) continue;
          var cs = null; try { cs = getComputedStyle(el); } catch (eCs) {}
          if (cs && (cs.display === 'none' || cs.visibility === 'hidden')) continue;
          var r = el.getBoundingClientRect(); if (r.width < 2 || r.height < 2) continue;
          out.push({ x0: r.left - vr.left, y0: r.top - vr.top, x1: r.right - vr.left, y1: r.bottom - vr.top });
        }
        var st = document.querySelector('.side-tools');
        if (st) { var sr = st.getBoundingClientRect(); if (sr.width > 2 && sr.height > 2) out.push({ x0: sr.left - vr.left, y0: sr.top - vr.top, x1: sr.right - vr.left, y1: sr.bottom - vr.top }); }
      } catch (e) {}
      return out;
    }
    /* M6.6.1 [뮤즈 #572 · GPT #573 P2] — 슬롯 라벨 알약을 서로·DOM 오버레이(HUD·목표·미션 칩·리뷰·코칭·토스트·층 레일·우측 버튼)와
       겹치지 않게 위/아래로 밀어 배치하고, 탭 히트박스를 최소 40px 높이로 넓힌다. */
    function m63PlacePills(a, q) {
      try {
        var ctx = a.ctx;
        var W = a.W || 384, H = a.H || 0;
        if (!(H > 0)) { try { H = document.getElementById('viewport').clientHeight || 660; } catch (eH) { H = 660; } }
        var blocked = m63DomBlocks63();
        var placed = [];
        var size = 10, hh = size + 7, pad = 12;
        ctx.save();
        for (var i = 0; i < q.length; i++) {
          var it = q[i];
          ctx.font = 'bold ' + size + 'px Pretendard, sans-serif';
          var tw = ctx.measureText(it.label).width + pad;
          var offs = [0, -1, 1, -2, 2, -3, 3, -4, 4];
          var bestX = it.cx, bestY = it.cy;
          for (var oi = 0; oi < offs.length; oi++) {
            var cy = it.cy + offs[oi] * (hh + 3);
            if (cy - hh / 2 < 3) cy = 3 + hh / 2;
            if (cy + hh / 2 > H - 3) continue;
            var safeR = W - 3;
            try { if (window.__HA_M633__ && typeof __HA_M633__.pillRightLimit === 'function') { var lim = __HA_M633__.pillRightLimit(cy, hh, W); if (typeof lim === 'number' && lim < safeR) safeR = lim; } } catch (eLim) {}
            var px = it.cx - tw / 2;
            var maxPx = (safeR > tw + 3) ? (safeR - tw) : 3;
            if (px < 3) px = 3;
            if (px > maxPx) px = maxPx;
            var rc = { x0: px, y0: cy - hh / 2, x1: px + tw, y1: cy + hh / 2 };
            var hit = false;
            for (var b = 0; b < blocked.length && !hit; b++) if (m63RectHit63(rc, blocked[b], 2)) hit = true;
            for (var p2 = 0; p2 < placed.length && !hit; p2++) if (m63RectHit63(rc, placed[p2], 3)) hit = true;
            if (oi === 0) { bestX = px + tw / 2; bestY = cy; }
            if (!hit) { bestX = px + tw / 2; bestY = cy; break; }
          }
          var opts = it.s.planned
            ? { bg: 'rgba(255,247,232,0.92)', border: '#d9c39a', fg: '#7a6244', size: size }
            : { bg: 'rgba(255,251,236,0.96)', border: '#efa43a', fg: '#6b4a20', size: size };
          if (a.pill) a.pill(it.label, Math.round(bestX), Math.round(bestY), opts);
          try {
            var _lr = (typeof window !== 'undefined') ? window.__HA_LAST_PILL_RECT__ : null;
            if (_lr && _lr.text === String(it.label)) {
              var eh = Math.max(0, (40 - (_lr.y1 - _lr.y0)) / 2);
              var ey = Math.max(0, eh * 0.6) + 2;
              placed.push({ x0: _lr.x0, y0: _lr.y0, x1: _lr.x1, y1: _lr.y1 });
              M63.pillRects.push({ slotId: it.s.id, kind: it.s.kind, planned: !!it.s.planned, x0: _lr.x0 - 6, y0: _lr.y0 - ey, x1: _lr.x1 + 6, y1: _lr.y1 + ey, tx0: _lr.x0, ty0: _lr.y0, tx1: _lr.x1, ty1: _lr.y1, text: String(it.label) });
            }
          } catch (eLR) {}
        }
        ctx.restore();
      } catch (e) {}
    }
    function m63DrawOverlay(a) {
      try {
        if (!a || !a.ctx || !a.project) return;
        if (window.__HA_M63_DRAW_STATE__) window.__HA_M63_DRAW_STATE__.count = 0;
        if (!m63SlotsVisible()) return;
        var slots = m63ActiveSlots();
        if (!slots.length && !M63.preview) return;
        var ctx = a.ctx, project = a.project, t = a.t || 0;
        var pulse = 0.5 + 0.5 * Math.sin(t * 3.4);
        var drawn = 0;
        /* M6.4 — 화면에 그린(클램프된) 슬롯 라벨의 최종 좌표를 탭 hit-test 용으로 기록 */
        M63.pillRects = [];
        var labelQ = [];
        for (var i = 0; i < slots.length; i++) {
          var s = slots[i]; var r = s.rect;
          var pts = [project(r.x1, 0.07, r.y1), project(r.x2 + 1, 0.07, r.y1), project(r.x2 + 1, 0.07, r.y2 + 1), project(r.x1, 0.07, r.y2 + 1)];
          if (!pts[0] || !pts[2]) continue;
          ctx.save();
          ctx.beginPath();
          ctx.moveTo(pts[0].x, pts[0].y); for (var k = 1; k < 4; k++) ctx.lineTo(pts[k].x, pts[k].y); ctx.closePath();
          ctx.fillStyle = 'rgba(255,214,102,' + (0.10 + 0.10 * pulse).toFixed(3) + ')';
          ctx.fill();
          ctx.strokeStyle = s.hintOnly ? 'rgba(190,170,130,' + (0.34 + 0.2 * pulse).toFixed(3) + ')' : 'rgba(232,150,40,' + (0.62 + 0.34 * pulse).toFixed(3) + ')';
          ctx.lineWidth = 2.2; ctx.setLineDash([6, 4]); ctx.lineDashOffset = -t * 14;
          ctx.stroke(); ctx.setLineDash([]);
          /* 반짝이는 별 */
          var cx = (pts[0].x + pts[1].x + pts[2].x + pts[3].x) / 4, cy = (pts[0].y + pts[1].y + pts[2].y + pts[3].y) / 4;
          var tw = 0.55 + 0.45 * Math.sin(t * 5.2 + i * 1.3);
          ctx.globalAlpha = 0.55 + 0.45 * tw;
          ctx.fillStyle = '#ffd36b';
          ctx.font = 'bold 13px sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
          ctx.fillText('✦', cx - 14, cy - 4); ctx.fillText('✧', cx + 16, cy + 2);
          ctx.globalAlpha = 1;
          /* 라벨 */
          var label = s.canvasLabel || ('✨ ' + s.label);
          if (s.quote && s.quote.grand && !s.planned) label += ' · ' + num63(s.quote.grand || s.quote.total) + '원';
          labelQ.push({ s: s, label: label, cx: Math.round(cx), cy: Math.round(pts[0].y - 6) });
          ctx.restore();
          drawn++;
        }
        m63PlacePills(a, labelQ);
        /* 1탭 미리보기 강조 */
        if (M63.preview && M63.preview.rect) {
          var pr = M63.preview.rect;
          var pp = [project(pr.x1, 0.08, pr.y1), project(pr.x2 + 1, 0.08, pr.y1), project(pr.x2 + 1, 0.08, pr.y2 + 1), project(pr.x1, 0.08, pr.y2 + 1)];
          var pcx = (pp[0].x + pp[1].x + pp[2].x + pp[3].x) / 4, pcy = (pp[0].y + pp[1].y + pp[2].y + pp[3].y) / 4;
          ctx.save();
          ctx.beginPath(); ctx.moveTo(pp[0].x, pp[0].y); for (var k2 = 1; k2 < 4; k2++) ctx.lineTo(pp[k2].x, pp[k2].y); ctx.closePath();
          ctx.fillStyle = 'rgba(240,165,58,0.22)'; ctx.fill();
          ctx.strokeStyle = '#e0891c'; ctx.lineWidth = 3; ctx.setLineDash([8, 4]); ctx.stroke(); ctx.setLineDash([]);
          if (a.pill) a.pill('👀 미리보기 · ' + (M63.preview.label || ''), Math.round(pcx), Math.round(pp[0].y - 8), { bg: '#e0891c', fg: '#fff', size: 10.5 });
          ctx.restore();
        }
        if (window.__HA_M63_DRAW_STATE__) { window.__HA_M63_DRAW_STATE__.count = drawn; window.__HA_M63_DRAW_STATE__.at = Date.now(); }
      } catch (e) {}
    }

    /* 슬롯 탭 → 카드 모달 */
    function m63SlotByTile(tx, ty) {
      var slots = m63ActiveSlots();
      for (var i = 0; i < slots.length; i++) {
        var r = slots[i].rect;
        if (tx >= r.x1 && tx <= r.x2 && ty >= r.y1 && ty <= r.y2) return slots[i];
      }
      return null;
    }
    function m63OnCanvasTap(sx, sy, tt) {
      try {
        if (!isSimple()) return false;
        if (toolNow() !== 'pan') return false;
        /* M6.4 [GPT #534 P2] — 클램프돼 다시 그려진 라벨의 최종 렌더 좌표로 먼저 hit-test (방 2 라벨을 눌렀는데 방 1 이 열리던 문제) */
        var prs = M63.pillRects || [];
        var bestPr = null, bestD = 1e9;
        for (var pi = 0; pi < prs.length; pi++) {
          var pr = prs[pi];
          if (typeof pr.x0 !== 'number') continue;
          if (sx >= pr.x0 - 2 && sx <= pr.x1 + 2 && sy >= pr.y0 - 2 && sy <= pr.y1 + 2) {
            var pcx0 = (pr.x0 + pr.x1) / 2, pcy0 = (pr.y0 + pr.y1) / 2;
            var dd0 = (sx - pcx0) * (sx - pcx0) + (sy - pcy0) * (sy - pcy0);
            if (dd0 < bestD) { bestD = dd0; bestPr = pr; }
          }
        }
        if (bestPr) {
          var sp = m63FindSlot(bestPr.slotId);
          if (sp) {
            stat.slotTaps++; stat.pillHits = (stat.pillHits || 0) + 1;
            if (sp.planned) { toast63(sp.kind === 'corridor_ext_hint' ? '🚪 추천 방을 다 지으면 복도 연장이 열려요' : ('🏗️ ' + (sp.label || '이 자리') + '는 다음 업데이트에 열려요')); return true; }
            m661GuardArm();
            m63OpenSlotCard(sp.id);
            return true;
          }
        }
        if (!tt) return false;
        var s = m63SlotByTile(tt.x, tt.y);
        if (!s) return false;
        stat.slotTaps++;
        if (s.planned) { toast63(s.kind === 'corridor_ext_hint' ? '🚪 추천 방을 다 지으면 복도 연장이 열려요' : ('🏗️ ' + (s.label || '이 자리') + '는 다음 업데이트에 열려요 — 지금은 방을 지어 보세요')); return true; }
        m661GuardArm();
        m63OpenSlotCard(s.id);
        return true;
      } catch (e) { return false; }
    }
    function m63FindSlot(id) {
      var slots = m63ActiveSlots();
      for (var i = 0; i < slots.length; i++) if (slots[i].id === id) return slots[i];
      return null;
    }
    var M63_SLOT_KINDS = [
      { kind: 'room', emoji: '🛏️', name: '방', desc: '테마 1탭 — 바닥·벽·문·가구 일괄 완성' },
      { kind: 'restaurant', emoji: '🍽️', name: '식당', desc: '레스토랑 세트 + 조리사·콩이' },
      { kind: 'bar', emoji: '🍸', name: '바', desc: '바 카운터·스툴·네온 + 서버' },
      { kind: 'corridor', emoji: '🚪', name: '복도', desc: '이동 속도 +20% · 방과 자동 문 연결' }
    ];
    function m63OpenSlotCard(slotId) {
      try {
        var s = m63FindSlot(slotId);
        if (!s) { toast63('이 자리는 이미 채워졌어요'); return false; }
        if (s.planned) { toast63(s.kind === 'corridor_ext_hint' ? '🚪 추천 방을 다 지으면 복도 연장이 열려요' : ('🏗️ ' + (s.label || '이 자리') + '는 다음 업데이트에 열려요')); return false; }
        /* M6.3.1 [P1-1] — 중앙 복도 슬롯은 복도 설치만 노출 (방·식당·바 옵션 숨김) */
        var kinds = M63_SLOT_KINDS;
        if (s.kind === 'corridor') {
          kinds = [{ kind: 'corridor', emoji: '🚪', name: '중앙 복도', desc: '방 1~4가 문으로 자동 연결 · 이동 +20%' }];
        } else if (s.kind === 'corridor_ext') {
          kinds = [{ kind: 'corridor_ext', emoji: '🚪', name: '복도 연장', desc: '복도를 +5칸 늘려 방 5·6 자리를 열어요' }];
        } else if (s.kind !== 'room') {
          /* M6.3.1 [P1-3] — 청사진 시설 슬롯(헬스장 등)은 해당 시설 카드를 최우선으로 노출 */
          var hasOwn = false; for (var ki = 0; ki < kinds.length; ki++) if (kinds[ki].kind === s.kind) { hasOwn = true; break; }
          if (!hasOwn && ZONE_TYPES[s.kind]) {
            var ztk = ZONE_TYPES[s.kind];
            kinds = [{ kind: s.kind, emoji: ztk.emoji, name: ztk.name, desc: ztk.hint || '' }].concat(kinds);
          }
        }
        var lead = (s.kind === 'corridor')
          ? ('✨ <b>' + esc63(s.label) + '</b> 자리 — 먼저 복도를 놓고, 이어서 방을 붙여요.<br>복도가 있어야 방이 문으로 자동 연결돼요 (문 막힘 0).')
          : (s.kind === 'corridor_ext'
            ? ('✨ <b>' + esc63(s.label) + '</b> — 복도를 이어 늘려 방을 더 지을 자리를 만들어요.<br>1탭 미리보기 → 2탭 확정 · 취소하면 아무것도 달라지지 않아요.')
            : ('✨ <b>' + esc63(s.label) + '</b> 자리 — 무엇을 지을까요?<br>1탭 미리보기 → 2탭 확정 · 취소하면 아무것도 달라지지 않아요.'));
        var title = (s.kind === 'corridor') ? ('🚪 ' + esc63(s.label) + ' — 복도 설치')
          : (s.kind === 'corridor_ext' ? ('🚪 복도 연장 — 다음 방 자리')
            : ('✨ ' + esc63(s.label) + ' 자리 — 무엇을 지을까요?'));
        var html = '<div class="m63-slot-modal">' +
          '<p class="m63-fc-lead">' + lead + '</p>' +
          '<div class="m63-cards">';
        for (var i = 0; i < kinds.length; i++) {
          var kd = kinds[i];
          var q = m63QuoteKindAt(kd.kind, s.rect);
          /* 이미 이 층에 같은 시설(식당/바)이 있으면 2번째는 흐리게 안내 */
          var dupFac = (kd.kind === 'restaurant' || kd.kind === 'bar') && (function () { for (var z = 0; z < G.zones.length; z++) if (G.zones[z].type === kd.kind && G.zones[z].status === 'valid') return true; return false; })();
          var off = !q || !q.ok;
          var after = (q && q.ok) ? Math.round((G.cash - q.grand) * 100) / 100 : 0;
          var line, go;
          if (off) { line = (q && q.reason) || '이 자리에는 안 맞아요'; go = '–'; }
          else {
            line = q.grandTxt + ' · 보유 ' + num63(G.cash) + '원 → ' + num63(after) + '원' + (after < 0 ? (' · 부족 ' + num63(-after) + '원') : '');
            go = after < 0 ? '코인 부족' : '미리보기 ›';
          }
          html += '<button type="button" class="m63-card' + (off ? ' m63-off' : '') + ((kd.kind === s.kind || s.kind === 'corridor') && !off ? ' m63-primary' : '') + '" data-m63slotkind="' + kd.kind + '"' + (off ? ' disabled aria-disabled="true"' : '') + '>' +
            '<span class="m63-c-ico">' + kd.emoji + '</span>' +
            '<span class="m63-c-main"><b>' + kd.name + '</b><small>' + esc63(line) + (dupFac ? ' · 이미 1개 운영 중' : '') + '</small></span>' +
            '<span class="m63-c-go">' + go + '</span></button>';
        }
        html += '</div><div class="m63-acts"><button type="button" class="m63-no" data-m63slotclose="1">취소</button></div></div>';
        openModal(title, html, function (body) {
          try {
            var cs = body.querySelectorAll('[data-m63slotkind]');
            for (var ci = 0; ci < cs.length; ci++) {
              cs[ci].addEventListener('click', function (ev) {
                try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {}
                if (this.disabled) return;
                var kd = this.getAttribute('data-m63slotkind');
                try { closeModal(); } catch (e1) {}
                m63PreviewSlot(slotId, kd);
              });
            }
            var cl = body.querySelector('[data-m63slotclose]');
            if (cl) cl.addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {} try { closeModal(); } catch (e1) {} });
          } catch (eB) {}
        });
        return true;
      } catch (e) { return false; }
    }

    /* 1탭 미리보기 → #m63SlotBar (2탭 확정) */
    function m63EnsureSlotBar() {
      var vp = document.getElementById('viewport'); if (!vp) return null;
      var bar = document.getElementById('m63SlotBar');
      if (bar) return bar;
      bar = document.createElement('div'); bar.id = 'm63SlotBar'; bar.hidden = true; bar.setAttribute('role', 'dialog');
      vp.appendChild(bar);
      return bar;
    }
    function m63PreviewSlot(slotId, kind) {
      try {
        var s = m63FindSlot(slotId);
        if (!s) return null;
        var q = m63QuoteKindAt(kind, s.rect);
        if (!q || !q.ok) { toast63('❌ ' + ((q && q.reason) || '이 자리에는 지을 수 없어요')); return null; }
        if (G.cash < q.grand) { toast63('💰 코인이 부족해요 — ' + (q.grandTxt || '') + ' (지금 ' + num63(G.cash) + '원)'); return null; }
        var kd = null; for (var i = 0; i < M63_SLOT_KINDS.length; i++) if (M63_SLOT_KINDS[i].kind === kind) kd = M63_SLOT_KINDS[i];
        if (kind === 'corridor_ext') kd = { kind: 'corridor_ext', emoji: '🚪', name: '복도 연장' };
        /* M6.6.1 [GPT #573 P1-2] — 미리보기 생성 시의 층·슬롯·rect 를 함께 박아 둔다 */
        M63.preview = { slotId: slotId, kind: kind, floor: floorNow(), rect: { x1: s.rect.x1, y1: s.rect.y1, x2: s.rect.x2, y2: s.rect.y2 }, quote: q, label: (kd ? kd.emoji + ' ' + kd.name : kind) };
        stat.previews++;
        var bar = m63EnsureSlotBar();
        var after = Math.round((G.cash - q.grand) * 100) / 100;
        var nm = kd ? (kd.emoji + ' ' + kd.name) : kind;
        if (bar) {
          bar.innerHTML = '<span class="m63-sb-txt">👀 ' + esc63(nm) + ' · ' + esc63(q.grandTxt) + ' · 잔액 ' + num63(after) + '원</span>' +
            '<button type="button" class="m63-sb-ok" data-m63confirm="1">✅ 여기에 짓기 (' + num63(q.grand) + '원)</button>' +
            '<button type="button" class="m63-sb-no" data-m63cancel="1">취소</button>';
          bar.hidden = false;
        }
        try { if (window.__HA_VIEW3D__ && __HA_VIEW3D__.focusTile) __HA_VIEW3D__.focusTile((s.rect.x1 + s.rect.x2 + 1) / 2, (s.rect.y1 + s.rect.y2 + 1) / 2, Math.max(s.rect.x2 - s.rect.x1, s.rect.y2 - s.rect.y1) / 2 + 1.2); } catch (eF) {}
        try { updateHud(); } catch (eH) {}
        return M63.preview;
      } catch (e) { return null; }
    }
    function m63CancelPreview(silent) {
      M63.preview = null;
      var bar = document.getElementById('m63SlotBar'); if (bar) bar.hidden = true;
      if (!silent) toast63('↩ 취소했어요 — 아무것도 바뀌지 않았어요');
      return true;
    }
    function m63SameRect63(a, b) {
      try { return !!(a && b && a.x1 === b.x1 && a.y1 === b.y1 && a.x2 === b.x2 && a.y2 === b.y2); } catch (e) { return false; }
    }
    /* M6.6.1 [GPT #573 P1-2] — 층 변경·호텔 전환 시 미리보기·고스트 즉시 취소 */
    function m63FlushPreview(reason) {
      var had = !!M63.preview;
      try { M63.preview = null; } catch (e0) {}
      try { var bar = document.getElementById('m63SlotBar'); if (bar) bar.hidden = true; } catch (e1) {}
      try { if (typeof m43CancelPreset === 'function') m43CancelPreset(true); } catch (e2) {}
      try { if (typeof m43SetGhost === 'function') m43SetGhost(null); } catch (e3) {}
      try { if (window.__HA_M43__ && typeof window.__HA_M43__.cancelPreset === 'function') window.__HA_M43__.cancelPreset(true); } catch (e4) {}
      try { M63.flushCount = (M63.flushCount || 0) + 1; M63.lastFlush = { reason: String(reason || ''), had: had, at: Date.now() }; } catch (e5) {}
      return had;
    }
    function m63BuildKindAt(kind, rect, opts) {
      opts = opts || {};
      /* M6.3.1 [P1-2] — 건설 단일 트랜잭션: 어떤 경로로 들어와도 남아 있는 m43 프리셋/고스트를 먼저 정리 */
      try { if (typeof m43CancelPreset === 'function') m43CancelPreset(true); } catch (eP0) {}
      if (kind === 'corridor_ext') {
        var qe = m63FindExtQ(rect);
        if (!qe) { toast63('❌ 복도 확장 자리가 없어요'); return null; }
        var re = null;
        try { re = m40ApplyCorridorExt(qe); } catch (eE) { re = null; }
        if (!re) return null;
        stat.slotBuilds++; stat.extBuilds = (stat.extBuilds || 0) + 1;
        var ze = null; try { ze = zoneById(re.zoneId); } catch (eZ2) { ze = null; }
        return { kind: 'corridor_ext', zone: ze, cost: re.cost };
      }
      if (kind === 'corridor') {
        var r = m63BuildCorridorAt(rect);
        if (!r || !r.zone) return null;
        stat.slotBuilds++;
        return { kind: 'corridor', zone: r.zone, cost: r.cost, doors: r.doors };
      }
      if (kind === 'room') {
        var key = opts.pkg || 'natural';
        var rr = (window.__HA_M62__ && __HA_M62__.buildPackageAt) ? __HA_M62__.buildPackageAt(key, rect) : null;
        if (!rr || !rr.zone) return null;
        stat.slotBuilds++;
        return { kind: 'room', zone: rr.zone, cost: 0 };
      }
      /* 시설 프리셋 */
      var q = m63QuoteKindAt(kind, rect);
      if (!q || !q.ok) { toast63('❌ ' + ((q && q.reason) || '이 자리에는 지을 수 없어요')); return null; }
      if (G.cash < q.grand) { toast63('💰 코인이 부족해요 — ' + (q.grandTxt || '') + ' (지금 ' + num63(G.cash) + '원)'); return null; }
      var p = q.preset || (M43_PRESET_BY_KEY && M43_PRESET_BY_KEY[kind]);
      if (!p) return null;
      var res = null;
      try { res = m43ApplyPreset(p, rect); } catch (eP) { res = null; }
      if (!res || !res.zone) return null;
      var hired = [];
      try {
        for (var i = 0; i < (q.staff || []).length; i++) {
          var need = q.staff[i];
          if (staffN(need.role) < 1 && G.cash >= need.cost) {
            var hs = hireStaff(need.role); if (hs) hired.push(need.role);
          }
        }
      } catch (eH) {}
      stat.slotBuilds++; stat.facBuilds++;
      return { kind: kind, zone: res.zone, cost: res.quote ? res.quote.total : q.total, staffCost: q.staffTotal, hired: hired };
    }
    function m63ConfirmPreview() {
      try {
        var pv = M63.preview;
        if (!pv) return null;
        /* M6.6.1 [GPT #573 P1-2] — 미리보기 생성 시 층·슬롯·rect 와 현재 활성 층/슬롯이 다르면 즉시 취소 + 유료 건설 차단.
           이전 rect 로 확정하는 fallback 은 완전히 제거(현재 슬롯 rect 로만). */
        var curF = floorNow();
        if (typeof pv.floor !== 'number' || pv.floor !== curF) {
          m63CancelPreview(true);
          toast63('↩ 층이 바뀌어 미리보기를 취소했어요 — 이 층에서는 지을 수 없어요');
          return null;
        }
        var s = m63FindSlot(pv.slotId);
        if (!s || s.planned || s.floor !== curF || !s.rect || !m63SameRect63(pv.rect, s.rect)) {
          m63CancelPreview(true);
          toast63('↩ 자리가 바뀌어 미리보기를 취소했어요 — 아무것도 달라지지 않았어요');
          return null;
        }
        var rect = { x1: s.rect.x1, y1: s.rect.y1, x2: s.rect.x2, y2: s.rect.y2 };
        var q = m63QuoteKindAt(pv.kind, rect);
        if (!q || !q.ok) { toast63('❌ ' + ((q && q.reason) || '이 자리에는 지을 수 없어요')); return null; }
        if (G.cash < q.grand) { toast63('💰 코인이 부족해요 — ' + (q.grandTxt || '') + ' (지금 ' + num63(G.cash) + '원)'); m63CancelPreview(true); return null; }
        var r = m63BuildKindAt(pv.kind, rect);
        M63.preview = null;
        var bar = document.getElementById('m63SlotBar'); if (bar) bar.hidden = true;
        if (!r || !r.zone) { return null; }
        var kd = null; for (var i = 0; i < M63_SLOT_KINDS.length; i++) if (M63_SLOT_KINDS[i].kind === pv.kind) kd = M63_SLOT_KINDS[i];
        if (pv.kind === 'corridor_ext') kd = { emoji: '🚪', name: '복도 연장' };
        var nm = kd ? (kd.emoji + ' ' + kd.name) : pv.kind;
        var __extRoomN662 = 0;
        if (pv.kind === 'corridor_ext') {
          try { if (window.__HA_M662__ && typeof window.__HA_M662__.roomSlotsReady === 'function') __extRoomN662 = window.__HA_M662__.roomSlotsReady(); } catch (eRn662) {}
          try { if (window.__HA_M662__ && typeof window.__HA_M662__.noteExtToast === 'function') window.__HA_M662__.noteExtToast(__extRoomN662, q.grand, 'm63'); } catch (eNt662) {}
        }
        toast63('✅ ' + nm + ' 완성! ' + num63(q.grand) + '원' + (pv.kind === 'corridor_ext' && __extRoomN662 > 0 ? ' · 새 방 자리 열림 🛏️' : '') + (r.hired && r.hired.length ? ' · ' + r.hired.map(function (x) { return x === 'chef' ? '요리사' : '콩이'; }).join('·') + ' 합류' : ''));
        m63AfterSuccess(pv.kind, r.zone);
        return r;
      } catch (e) { return null; }
    }

    /* 성공 직후 자동 접힘 — 검사창·하단 보조 바(철거/취소)·직접 꾸미기 바 정리 */
    function m63AfterSuccess(kind, zone) {
      try {
        M63.preview = null;
        var sb = document.getElementById('m63SlotBar'); if (sb) sb.hidden = true;
        try { closeModal(); } catch (e0) {}
        /* M6.3.1 [P1-2] — 두 경로(지도 슬롯 · 하단 [시설]) 모두 동일한 단일 정리: m43 프리셋/고스트/바 완전 종료 + 3버튼 도크 복귀 */
        try { if (typeof m43CancelPreset === 'function') m43CancelPreset(true); } catch (eP1) {}
        try { if (window.__HA_M43__ && __HA_M43__.cancelPreset) __HA_M43__.cancelPreset(true); } catch (eP2) {}
        try { if (typeof m43SetGhost === 'function') m43SetGhost(null); } catch (eP3) {}
        try { var dockEl = document.querySelector('.dock'); if (dockEl && dockEl.classList) { dockEl.classList.remove('m43-preset-on'); dockEl.classList.remove('m43-item-on'); } } catch (eP4) {}
        try { var easyBar = document.getElementById('m40Easy'); if (easyBar && isSimple()) easyBar.hidden = false; } catch (eP5) {}
        try { renderStrip(); } catch (eP6) {}
        try { selected = null; inspectorOpen = false; } catch (e1) {}
        try { var ip = document.getElementById('inspectPanel'); if (ip && ip.classList) ip.classList.remove('show'); } catch (e2) {}
        try { var cb = document.getElementById('m34CtxBar'); if (cb) cb.hidden = true; } catch (e3) {}
        try { var b43 = document.getElementById('m43Bar'); if (b43) b43.hidden = true; } catch (e4) {}
        try { var c43 = document.getElementById('m43Cancel'); if (c43) c43.hidden = true; } catch (e4b) {}
        try { var m52sb = document.getElementById('m52SetBar'); if (m52sb) m52sb.hidden = true; } catch (e5) {}
        try { if (window.__HA_M52__ && __HA_M52__.setMode) __HA_M52__.setMode('root'); } catch (e6) {}
        try { if (window.__HA_M61__ && __HA_M61__.refreshAll) __HA_M61__.refreshAll(); } catch (e7) {}
        try { save63(); } catch (e8) {}
        try { updateHud(); } catch (e9) {}
        stat.tidy++;
        try { if (window.__HA_M62__ && __HA_M62__.scheduleTidy) __HA_M62__.scheduleTidy(); } catch (e10) {}
        try { if (window.__HA_M64__ && typeof window.__HA_M64__.onAfterSuccess === 'function') window.__HA_M64__.onAfterSuccess(kind, zone); } catch (eM64s) {}
        setTimeout(function () { try { m63TidyBars(); } catch (e) {} }, 3300);
      } catch (e) {}
    }
    function m63TidyBars() {
      try { var cb = document.getElementById('m34CtxBar'); if (cb) cb.hidden = true; } catch (e1) {}
      try { var b43 = document.getElementById('m43Bar'); if (b43) b43.hidden = true; } catch (e2) {}
      try { var c43 = document.getElementById('m43Cancel'); if (c43) c43.hidden = true; } catch (e3) {}
      /* M6.3.1 — 건설 직후 자동 정리는 사용자가 방금 연 점검 패널·모달을 닫지 않는다 */
      var keepInspect = false;
      try { keepInspect = !!(M63.inspectOpenedAt && (Date.now() - M63.inspectOpenedAt) < 3500) || modalOpen(); } catch (ek) {}
      if (!keepInspect) {
        try { var ip = document.getElementById('inspectPanel'); if (ip && ip.classList) ip.classList.remove('show'); } catch (e4) {}
        try { selected = null; inspectorOpen = false; } catch (e6) {}
      }
      try { var sb = document.getElementById('m63SlotBar'); if (sb && !M63.preview) sb.hidden = true; } catch (e5) {}
    }

    /* ---------------- 5) 시설 [시설] — 3탭 이하 완성 (추천 자리 + 총액 확인) ---------------- */
    function m63FindBestSlotFor(kind) {
      try {
        var slots = m63ActiveSlots();
        for (var i = 0; i < slots.length; i++) if (slots[i].kind === kind && slots[i].state === 'ready' && !slots[i].planned) return slots[i];
      } catch (e) {}
      /* 현재 층 청사진 슬롯에 없으면 그 층 청사진의 같은 종류 → 미사용이면 사용? 아니면 bestAny 폴백 */
      try {
        var bp = M63_BLUEPRINTS[floorNow()] || [];
        for (var b = 0; b < bp.length; b++) {
          if (bp[b].kind !== kind || bp[b].planned) continue;
          var q = m63QuoteKindAt(kind, bp[b].rect);
          if (q && q.ok) return { id: bp[b].id, floor: floorNow(), kind: kind, label: bp[b].label, rect: bp[b].rect, quote: q };
        }
      } catch (e1) {}
      try {
        var ba = (window.__HA_M46__ && kind !== 'room' && kind !== 'corridor') ? __HA_M46__.bestAny(kind) : null;
        if (ba && ba.rect) {
          var q2 = m63QuoteKindAt(kind, ba.rect);
          if (q2 && q2.ok) return { id: 'auto_' + kind, floor: floorNow(), kind: kind, label: (ZONE_TYPES[kind] ? ZONE_TYPES[kind].name : kind), rect: ba.rect, quote: q2 };
        }
      } catch (e2) {}
      return null;
    }
    /* [시설] 카드 모달은 m62의 '새 시설 — 단계별 해금' (data-m40zone 버튼) 유지. 여기서는 확정 모달을 연다. */
    function m63OpenFacilityConfirm(type) {
      try {
        stat.facOpens++;
        if (!ZONE_TYPES[type]) return false;
        try { m63SyncGymUnlock(); } catch (eG1) {}
        /* M6.3.1 [P1-2] — m46StartZoneSet 이 먼저 띄운 m43 프리셋 고스트를 단일 확정 모달로 넘어오면서 조용히 정리 */
        try { if (typeof m43CancelPreset === 'function') m43CancelPreset(true); } catch (eP0) {}
        var stage = stageNow();
        var zt = ZONE_TYPES[type];
        if (zt.unlockStage > stage) { toast63('🔒 ' + zt.name + '은 ' + zt.unlockStage + '단계에 해금돼요'); return false; }
        var slot = m63FindBestSlotFor(type);
        var rect = slot ? slot.rect : null;
        if (!rect) { toast63('🏗️ ' + zt.name + '을 지을 자리가 없어요 — 복도·빈 자리를 먼저 만들어 주세요'); return false; }
        var q = m63QuoteKindAt(type, rect);
        if (!q || !q.ok) { toast63('❌ ' + ((q && q.reason) || '이 자리에는 지을 수 없어요')); return false; }
        var after = Math.round((G.cash - q.grand) * 100) / 100;
        var f = floorNow() + 1;
        var staffLine = '';
        if (q.staff && q.staff.length) {
          var sp = []; for (var i = 0; i < q.staff.length; i++) sp.push(q.staff[i].name + ' ' + num63(q.staff[i].cost) + '원');
          staffLine = sp.join(' + ') + ' = ' + num63(q.staffTotal) + '원';
        }
        var shortage = Math.max(0, q.grand - G.cash);
        /* M6.5 [동명님 #13993 · 뮤즈 #542] 설치 확인 결론형 — 핵심 한 줄 + 상세는 접힘 */
        var m65RewardShort = q.rewardTxt ? String(q.rewardTxt).replace(/\s*1명/g, '').replace(/\s*\([^)]*\)/g, '').replace(/\s+/g, ' ').trim() : '';
        var html = '<div class="m63-fc m65-concl">' +
          '<p class="m63-fc-lead m65-concl-main"><b>' + esc63(zt.name) + ' 짓기 · ' + num63(q.grand) + '원</b></p>' +
          (m65RewardShort ? '<p class="m65-concl-reward">🎁 완공 보상 — ' + esc63(m65RewardShort) + '</p>' : '') +
          (q.rewardTxt ? '<p class="m65-concl-sub">계약비 0원 · 일당은 내일부터</p>' : '') +
          '<details class="m65-det"><summary>상세 보기</summary>' +
          '<div class="m63-row"><span>대상</span><b>' + esc63(zt.emoji + ' ' + zt.name) + ' · ' + f + 'F (' + rect.x1 + ',' + rect.y1 + ') 추천 자리</b></div>' +
          '<div class="m63-row"><span>설치비</span><b>' + num63(q.total) + '원</b></div>' +
          '<div class="m63-row"><span>인력</span><b>' + (staffLine || (q.rewardTxt ? '🎁 완공 보상으로 무료 합류 (계약비 0원)' : '추가 인력 없음')) + '</b></div>' +
          '<div class="m63-row"><span>총액</span><b>' + esc63(q.grandTxt) + '</b></div>' +
          '<div class="m63-row"><span>보유 → 후 잔액</span><b class="' + (shortage > 0 ? 'm63-short' : '') + '">' + num63(G.cash) + '원 → ' + num63(after) + '원' + (shortage > 0 ? (' · 부족 ' + num63(shortage) + '원') : '') + '</b></div>' +
          (q.rewardTxt ? '<p class="m63-fc-lead m64-reward-line" style="margin-top:6px">🎁 완공 보상: <b>' + esc63(q.rewardTxt) + '</b><br>계약비는 호텔이 낼게요 · 일당은 내일부터 나가요</p>' : '') +
          (type === 'restaurant' && !q.rewardTxt ? '<p class="m63-fc-lead" style="margin-top:6px">🍽️ 레스토랑: <b>설치 4,500원 + 인력 360원(요리사 190 + 콩이 170) = 최소 4,860원</b> 기준이에요.</p>' : '') +
          '</details>' +
          '<div class="m63-acts"><button type="button" class="m63-ok" data-m63facok="1"' + (shortage > 0 ? ' disabled' : '') + '>' + zt.emoji + ' 짓기 (' + num63(q.grand) + '원)</button>' +
          '<button type="button" class="m63-no" data-m63faccancel="1">취소</button></div></div>';
        openModal(zt.emoji + ' ' + zt.name + ' — 설치 확인', html, function (body) {
          try {
            var ok = body.querySelector('[data-m63facok]');
            if (ok) ok.addEventListener('click', function (ev) {
              try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {}
              try { closeModal(); } catch (e1) {}
              try { if (typeof m43CancelPreset === 'function') m43CancelPreset(true); } catch (eP1) {}
              var r = m63BuildKindAt(type, rect);
              if (r && r.zone) { toast63('✅ ' + zt.name + ' 완성!' + (q && q.grand ? (' ' + num63(q.grand) + '원' + (q.staffTotal ? (' (설치 ' + num63(q.total) + ' + 인력 ' + num63(q.staffTotal) + ')') : '')) : '')); m63AfterSuccess(type, r.zone); }
              else { try { m63AfterSuccess(type, null); } catch (eF) {} }
            });
            var no = body.querySelector('[data-m63faccancel]');
            if (no) no.addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {} try { closeModal(); } catch (e1) {} });
          } catch (eB) {}
        });
        stat.facOpens++;
        return true;
      } catch (e) { return false; }
    }
    /* 하단 3버튼 [시설] → m62 '새 시설' 모달 (data-m63facold) → 여기서 확정 모달 */
    function m63OpenFacilityChooser() {
      try {
        if (typeof m40OpenFacilities === 'function') { m40OpenFacilities(); return true; }
      } catch (e) {}
      return false;
    }

    /* ---------------- 5-b) M6.3.1 [P1-1] 중앙 복도 우선 루트 (신규 1F) ---------------- */
    /* 신규 게임: 1F 에 복도가 없고 방도 아직 없다(또는 카운터만 시작) → [+ 방] 첫 탭은 중앙 복도 설치.
       기존 자유 배치 세이브(방이 이미 깔린 세이브)는 이 루트를 강제하지 않는다(무변환 보존). */
    function m63NeedsCorridorFirst() {
      try {
        if (typeof G === 'undefined' || !G || !G.tiles) return false;
        if (floorNow() !== 0) return false;
        if (m63FloorHasCorridor()) return false;
        var roomN = m63RoomsOnFloor0();
        var cs = !!(G.m62 && G.m62.counterStart && !G.m62.firstRoomDone);
        if (roomN > 0 && !cs) return false;
        var bp = M63_BLUEPRINTS[0] && M63_BLUEPRINTS[0][0];
        if (!bp) return false;
        /* 기존 구역·가구가 복도 청사진 자리를 막고 있으면 강제하지 않는다 */
        for (var z = 0; z < G.zones.length; z++) if (m63ZoneOverlapsRect(G.zones[z], bp.rect)) return false;
        if (!m63RectFreeForSlot(bp.rect)) return false;
        return true;
      } catch (e) { return false; }
    }
    function m63CorridorFirstQuote() {
      try {
        var bp = M63_BLUEPRINTS[0] && M63_BLUEPRINTS[0][0];
        if (!bp) return null;
        var q = m63CorridorQuote(bp.rect);
        if (!q || !q.ok) return null;
        return { rect: bp.rect, q: q, label: bp.label || '중앙 복도' };
      } catch (e) { return null; }
    }
    function m63OpenCorridorFirst() {
      try {
        var cf = m63CorridorFirstQuote();
        if (!cf) { toast63('🚪 복도를 놓을 자리를 찾지 못했어요'); return false; }
        stat.corridorFirstOpens = (stat.corridorFirstOpens || 0) + 1;
        var q = cf.q;
        var after = Math.round((G.cash - q.total) * 100) / 100;
        var shortage = Math.max(0, q.total - G.cash);
        var r = cf.rect;
        var html = '<div class="m63-cf m65-concl">' +
          /* M6.5 [동명님 #13993 · 뮤즈 #542] 중앙 복도 창 결론형 — "중앙 복도 설치 · 1,515원" */
          '<p class="m63-fc-lead m65-concl-main"><b>중앙 복도 설치 · ' + num63(q.total) + '원</b></p>' +
          '<p class="m65-concl-sub">방은 복도에 문으로 자동 연결돼요 · 1F (' + r.x1 + ',' + r.y1 + ')</p>' +
          '<p class="m63-row m65-bal"><span>보유 → 후 잔액</span><b class="' + (shortage > 0 ? 'm63-short' : '') + '">' + num63(G.cash) + '원 → ' + num63(after) + '원' + (shortage > 0 ? (' · 부족 ' + num63(shortage) + '원') : '') + '</b></p>' +
          '<details class="m65-det"><summary>상세 보기</summary>' +
          '<div class="m63-row"><span>1단계</span><b>🚪 중앙 복도 · 1F (' + r.x1 + ',' + r.y1 + ') 추천 자리 (' + (r.x2 - r.x1 + 1) + '×' + (r.y2 - r.y1 + 1) + ')</b></div>' +
          '<div class="m63-row"><span>복도 비용</span><b>' + num63(q.floorCost) + '원 (바닥) + ' + num63(q.wallCost) + '원 (벽) + ' + num63(q.doorCost) + '원 (자동 문) = ' + num63(q.total) + '원</b></div>' +
          '<p class="m63-fc-lead" style="margin-top:6px">💡 복도 다음에는 <b>[+ 방]</b> → 테마 선택으로 방 1~4를 이어서 지어요. 시작 자금 3,000원이면 복도 + 방 3실까지 바로 가능해요.</p>' +
          '</details>' +
          '<div class="m63-acts"><button type="button" class="m63-ok" data-m63corfirstok="1"' + (shortage > 0 ? ' disabled' : '') + '>🚪 중앙 복도 짓기 (' + num63(q.total) + '원)</button>' +
          '<button type="button" class="m63-no" data-m63corfirstcancel="1">취소</button></div></div>';
        openModal('🚪 중앙 복도 먼저 — 방이 문으로 자동 연결돼요', html, function (body) {
          try {
            var ok = body.querySelector('[data-m63corfirstok]');
            if (ok) ok.addEventListener('click', function (ev) {
              try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {}
              try { closeModal(); } catch (e1) {}
              var res = m63BuildKindAt('corridor', cf.rect);
              if (res && res.zone) {
                stat.corridorFirsts = (stat.corridorFirsts || 0) + 1;
                toast63('✅ 중앙 복도 완성! 이제 [+ 방]으로 방을 붙여요 (' + num63(q.total) + '원)');
                m63AfterSuccess('corridor', res.zone);
              }
            });
            var no = body.querySelector('[data-m63corfirstcancel]');
            if (no) no.addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {} try { closeModal(); } catch (e1) {} });
          } catch (eB) {}
        });
        return true;
      } catch (e) { return false; }
    }
    /* m62 [+ 방] 클릭 가로채기 진입점: true 를 돌려주면 m62 기본(테마 모달)을 열지 않는다 */
    function m63OnRoomButton() {
      try {
        if (!isSimple()) return false;
        if (m63NeedsCorridorFirst()) return m63OpenCorridorFirst();
        /* M6.4 — 추천 방 자리가 없으면 자유 배치로 새지 않고 복도 연장/안내로 닫는다 */
        var slots = m63ActiveSlots(true);
        var hasRoom = false, ext = null;
        for (var i = 0; i < slots.length; i++) {
          if (slots[i].kind === 'room' && slots[i].state === 'ready' && !slots[i].planned) hasRoom = true;
          if (slots[i].kind === 'corridor_ext') ext = slots[i];
        }
        if (!hasRoom) {
          if (ext) { toast63('🚪 방 자리가 가득 찼어요 — 복도를 먼저 늘려요'); m63OpenSlotCard(ext.id); return true; }
          toast63('🛏️ 지을 자리가 없어요 — 복도·층을 넓혀 주세요'); return true;
        }
        return false;
      } catch (e) { return false; }
    }
    /* 리뷰 팝업 차단: 점검 패널·모달이 열려 있으면 리뷰 카드를 띄우지 않음 */
    function m63ReviewCardBlocked() {
      try {
        var ip = document.getElementById('inspectPanel');
        if (ip && ip.classList && ip.classList.contains('show')) return true;
        if (modalOpen()) return true;
      } catch (e) {}
      return false;
    }
    function m63HideReviewCard() {
      try {
        var el = document.getElementById('m62ReviewCard');
        if (!el) return;
        if (m63ReviewCardBlocked()) { el.hidden = true; if (el.classList) el.classList.remove('show'); }
      } catch (e) {}
    }

    /* ---------------- 6) GPT #515 P1 — 고장 알림 → 수리 단일 모달 + 철거 숨김 ---------------- */
    /* M6.3.1 [P2] — 고장 목록은 전 층 기준(2F·3F 에서도 1F 고장 알림 → 수리 모달 접근) */
    function m63BrokenList(zoneId) { return m63BrokenAll(zoneId); }
    function m63RepairInfo(zoneId) {
      var broken = m63BrokenAll(zoneId);
      var repairN = staffN('repair');
      var cost = hireC('repair') || 180;
      var pay = repairN < 1 ? cost : 0;
      var first = broken[0] || null;
      var fz = first ? m63ZoneOfInst(first) : null;
      var zid = zoneId || (fz ? fz.id : null);
      var fls = (typeof first.floorId === 'number') ? (first.floorId | 0) : 0;
      return { broken: broken.length, zoneId: zid, repairN: repairN, hireCost: cost, pay: pay, canAfford: G.cash >= pay, instUid: first ? first.uid : null, floors: fls };
    }
    function m63OpenRepairModal(zoneId) {
      try {
        var inf = m63RepairInfo(zoneId);
        if (!inf.broken) { toast63('🔧 고장 난 가구가 없어요'); return false; }
        stat.repairModals++;
        var z = inf.zoneId ? zoneById(inf.zoneId) : null;
        var zFloor = (z && typeof z.floorId === 'number') ? (z.floorId | 0) : 0;
        var zLabel = z ? (esc63(z.name) + (zFloor !== floorNow() ? (' · ' + (zFloor + 1) + 'F') : '')) : '';
        var after = Math.round((G.cash - inf.pay) * 100) / 100;
        var html = '<div class="m63-rep">' +
          '<p class="m63-fc-lead">🔧 고장 난 가구 <b>' + inf.broken + '개</b>' + (z ? (' · ' + zLabel) : '') + ' — 수리 방법을 골라 주세요.</p>' +
          '<div class="m63-row"><span>대상</span><b>' + (z ? ('🛏️ ' + zLabel) : ('🔧 고장 가구 ' + inf.broken + '개 (전 층)')) + '</b></div>' +
          '<div class="m63-row"><span>수리공 고용</span><b>' + (inf.repairN < 1 ? (num63(inf.hireCost) + '원 · 보유 ' + num63(G.cash) + '원 → ' + num63(after) + '원' + (inf.canAfford ? '' : ' · 부족 ' + num63(-after) + '원')) : '이미 근무 중 (' + inf.repairN + '명)') + '</b></div>' +
          '<div class="m63-row"><span>원터치 수리</span><b class="m63-ok-txt">' + (inf.repairN < 1 ? ('수리공 고용 시 ' + num63(inf.hireCost) + '원') : '무료 — 바로 고쳐요') + '</b></div>' +
          '<div class="m63-acts">' +
          (inf.repairN < 1 ? ('<button type="button" class="m63-ok" data-m63rep="hire"' + (inf.canAfford ? '' : ' disabled') + '>🔧 수리공 고용 (' + num63(inf.hireCost) + '원)</button>') : '') +
          '<button type="button" class="m63-ok" data-m63rep="instant"' + (inf.canAfford ? '' : ' disabled') + '>⚡ 원터치 수리' + (inf.pay ? (' (' + num63(inf.pay) + '원)') : ' (무료)') + '</button>' +
          '<button type="button" class="m63-no" data-m63repcancel="1">취소</button></div></div>';
        openModal('🔧 고장 수리 — 방법을 골라 주세요', html, function (body) {
          try {
            var hb = body.querySelector('[data-m63rep="hire"]');
            if (hb) hb.addEventListener('click', function (ev) {
              try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {}
              var r = m63HireThenRepair(inf.zoneId);
              if (!r || !r.ok) { if (r && r.reason === 'cash') { /* toast shown */ } return; }
              stat.repairDone++;
              try { closeModal(); } catch (e2) {}
              m63AfterSuccess('repair', null);
            });
            var ib = body.querySelector('[data-m63rep="instant"]');
            if (ib) ib.addEventListener('click', function (ev) {
              try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {}
              var r = m63InstantRepair(inf.zoneId);
              if (r && r.ok) { try { closeModal(); } catch (e1) {} m63AfterSuccess('repair', null); }
            });
            var cb = body.querySelector('[data-m63repcancel]');
            if (cb) cb.addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {} try { closeModal(); } catch (e1) {} });
          } catch (eB) {}
        });
        return true;
      } catch (e) { return false; }
    }
    function m63RepairAllNow(zoneId, label) {
      var list = m63BrokenAll(zoneId);
      for (var i = 0; i < list.length; i++) { list[i].state = 'ready'; list[i].broken = false; }
      try { refreshZones(); } catch (eR) {}
      try { if (window.__HA_M61__ && __HA_M61__.refreshAll) __HA_M61__.refreshAll(); } catch (eR2) {}
      try { updateInspector(); } catch (eI) {}
      try { updateHud(); } catch (eH) {}
      try { saveState(true); } catch (eS) {}
      stat.repairDone++;
      toast63((label || '⚡ 원터치 수리 완료') + ' — ' + list.length + '개 고장 가구를 바로 고쳤어요');
      return list.length;
    }
    function m63InstantRepair(zoneId) {
      try {
        var inf = m63RepairInfo(zoneId);
        if (!inf.broken) return { ok: false, reason: 'none' };
        if (inf.repairN < 1 && G.cash < inf.hireCost) { toast63('💰 코인이 부족해요 — 수리공 고용 ' + num63(inf.hireCost) + '원'); return { ok: false, reason: 'cash' }; }
        if (inf.repairN < 1) { var hired = hireStaff('repair'); if (!hired) return { ok: false, reason: 'hire' }; try { bumpTopology(); } catch (eB) {} }
        var n = m63RepairAllNow(zoneId, '⚡ 원터치 수리 완료');
        return { ok: true, repaired: n, hired: inf.repairN < 1, cost: inf.pay };
      } catch (e) { return { ok: false }; }
    }
    /* 수리공 고용 버튼: 고용(180원) → 전 층 고장 가구 즉시 수리 (2F·3F 에서 1F 고장도 해결) */
    function m63HireThenRepair(zoneId) {
      try {
        var inf = m63RepairInfo(zoneId);
        if (!inf.broken) return { ok: false, reason: 'none' };
        if (inf.repairN < 1) {
          if (G.cash < inf.hireCost) { toast63('💰 코인이 부족해요 — 수리공 고용 ' + num63(inf.hireCost) + '원'); return { ok: false, reason: 'cash' }; }
          var hired = null; try { hired = hireStaff('repair'); } catch (eH) { hired = null; }
          if (!hired) return { ok: false, reason: 'hire' };
          try { bumpTopology(); } catch (eB2) {}
        }
        var n = m63RepairAllNow(zoneId, '🔧 수리공 고용 완료 — 고장 가구 수리');
        return { ok: true, hired: inf.repairN < 1, cost: inf.pay, repaired: n, queued: 0 };
      } catch (e) { return { ok: false }; }
    }

    /* ---------------- 7) 점검 패널 정확 진단 + 원클릭 복구 (뮤즈 #512) ---------------- */
    function m63ZoneReachable(z, reach) {
      try {
        if (!z) return false;
        for (var y = z.y1; y <= z.y2; y++) for (var x = z.x1; x <= z.x2; x++) {
          if (!inBounds(x, y)) continue;
          if (canWalk(x, y, null) && reach && reach[y * G.cols + x]) return true;
        }
      } catch (e) {}
      return false;
    }
    function m63Diagnose() {
      var out = [];
      try {
        if (!G) return out;
        var reach = null; try { reach = computeReach(null); } catch (e0) { reach = null; }
        var zs = G.zones || [];
        /* 1) 미완성 구역 */
        var inv = [];
        for (var i = 0; i < zs.length; i++) if (zs[i].status !== 'valid') inv.push(zs[i]);
        for (var ii = 0; ii < Math.min(3, inv.length); ii++) {
          var z = inv[ii];
          var why = (z.reasonCodes || []).map(function (r) { return (typeof REASON_LABEL !== 'undefined' && REASON_LABEL[r]) || r; }).join(' · ');
          var act = 'focus', btn = '보러 가기';
          if ((z.reasonCodes || []).indexOf('missing_furniture') !== -1) { var st0 = null; try { st0 = window.__HA_M602__ && __HA_M602__.roomStatus ? __HA_M602__.roomStatus(z) : null; } catch (eS) {} if (st0 && st0.brokenBed) { act = 'repair'; btn = '🔧 수리'; } }
          else if ((z.reasonCodes || []).indexOf('no_door') !== -1 || (z.reasonCodes || []).indexOf('blocked_door') !== -1 || (z.reasonCodes || []).indexOf('disconnected') !== -1) { act = 'autodoor'; btn = '🚪 문 자동'; }
          out.push({ code: 'zone', text: '⚠ 「' + z.name + '」 미완성' + (why ? (' — ' + why) : ''), btn: btn, act: act, zoneId: z.id });
        }
        if (inv.length > 3) out.push({ code: 'zone_more', text: '⚠ 미완성 구역 외 ' + (inv.length - 3) + '개', btn: '', act: '' });
        /* 2) 고장 — M6.3.1: 전 층 기준(2F·3F 에서도 1F 고장 표시·수리 모달 접근) */
        var brokenAll = m63BrokenAll(null);
        var broken = brokenAll.length;
        if (broken > 0) {
          var repN = staffN('repair');
          var otherF = 0;
          for (var bf = 0; bf < brokenAll.length; bf++) if (((brokenAll[bf].floorId | 0) || 0) !== floorNow()) otherF++;
          out.push({ code: 'broken', text: '🔧 고장 ' + broken + '개' + (otherF > 0 ? (' (다른 층 ' + otherF + '개 포함)') : '') + (repN < 1 ? (' · 수리공 없음 (' + num63(hireC('repair') || 180) + '원)') : ' · 수리공 ' + repN + '명'), btn: repN < 1 ? '🔧 수리공 고용' : '🔧 수리', act: 'repair' });
        }
        /* 3) 청소 대기 */
        var dirty = 0, dirtyUid = null;
        for (var d = 0; d < G.instances.length; d++) if (G.instances[d] && G.instances[d].state === 'dirty') { dirty++; if (!dirtyUid) dirtyUid = G.instances[d].uid; }
        if (dirty > 0) out.push({ code: 'dirty', text: '🧹 청소 대기 ' + dirty + '개' + (staffN('cleaner') < 1 ? ' · 청소 직원 없음' : ''), btn: staffN('cleaner') < 1 ? '🧹 청소 직원 고용' : '🧹 청소 부르기', act: staffN('cleaner') < 1 ? 'hire:cleaner' : 'clean', instUid: dirtyUid });
        /* 4) 막힌 작업 */
        var blocked = 0;
        for (var j = 0; j < G.jobs.length; j++) if (G.jobs[j] && G.jobs[j].state === 'blocked') blocked++;
        if (blocked > 0) out.push({ code: 'blocked', text: '🚫 막힌 작업 ' + blocked + '개 — 길·문 막힘', btn: '🚪 길 점검', act: 'autodoor' });
        /* 5) 직원 부재 */
        var rooms = 0, rest = 0, bar = 0, buildPending = 0;
        for (var z2 = 0; z2 < zs.length; z2++) { if (zs[z2].type === 'room') rooms++; if (zs[z2].type === 'restaurant' && zs[z2].status === 'valid') rest++; if (zs[z2].type === 'bar' && zs[z2].status === 'valid') bar++; }
        for (var j2 = 0; j2 < G.jobs.length; j2++) if (G.jobs[j2] && G.jobs[j2].kind === 'build') buildPending++;
        if (rooms > 0 && staffN('reception') < 1) out.push({ code: 'staff', text: '🛎️ 프런트 직원 없음 — 체크인 정지', btn: '🛎️ 고용 (' + num63(hireC('reception')) + '원)', act: 'hire:reception' });
        if (rooms > 0 && staffN('cleaner') < 1 && (dirty > 0 || true)) out.push({ code: 'staff', text: '🧹 청소 직원 없음 — 객실 청결 저하', btn: '🧹 고용 (' + num63(hireC('cleaner')) + '원)', act: 'hire:cleaner' });
        if (buildPending > 0 && staffN('builder') < 1) out.push({ code: 'staff', text: '👷 건설 인부 없음 — 공사 대기 ' + buildPending + '개', btn: '👷 고용 (' + num63(hireC('builder')) + '원)', act: 'hire:builder' });
        if (rest > 0 && staffN('chef') < 1) out.push({ code: 'staff', text: '🧑‍🍳 요리사 없음 — 식당 조리 정지', btn: '🧑‍🍳 고용 (' + num63(hireC('chef')) + '원)', act: 'hire:chef' });
        if ((rest > 0 || bar > 0) && staffN('server') < 1) out.push({ code: 'staff', text: '🐰 콩이(서빙) 없음 — 주문 서빙 정지', btn: '🐰 고용 (' + num63(hireC('server')) + '원)', act: 'hire:server' });
        /* 6) 동선 단절 */
        if (reach) {
          for (var z3 = 0; z3 < zs.length; z3++) {
            var zz = zs[z3]; if (!zz || zz.status !== 'valid') continue;
            if (zz.type === 'room' && !m63ZoneReachable(zz, reach)) out.push({ code: 'path', text: '🚧 「' + zz.name + '」 길이 끊겼어요', btn: '🚪 문 자동', act: 'autodoor', zoneId: zz.id });
          }
        }
        /* 6-b) 유효 객실인데 침대 앞(접근칸)이 막혀 체크인 불가 — 정확한 원인 + 원클릭 */
        var noAcc = [];
        for (var z5 = 0; z5 < zs.length; z5++) {
          var zr = zs[z5]; if (!zr || zr.type !== 'room' || zr.status !== 'valid') continue;
          var anyBedAcc = false, anyBed2 = false;
          for (var bi2 = 0; bi2 < G.instances.length; bi2++) {
            var bed = G.instances[bi2]; if (!bed) continue;
            if (bed.x < zr.x1 || bed.x > zr.x2 || bed.y < zr.y1 || bed.y > zr.y2) continue;
            var bd = ITEM_BY_ID[bed.itemId]; if (!bd || bd.zoneTags.indexOf('bed') === -1) continue;
            anyBed2 = true;
            var accL = []; try { accL = instAccess(bed) || []; } catch (eA2) {}
            for (var ai2 = 0; ai2 < accL.length; ai2++) {
              var ac = accL[ai2];
              if (canWalk(ac[0], ac[1], { isGuest: true, zoneId: zr.id }) && (!reach || reach[ac[1] * G.cols + ac[0]])) { anyBedAcc = true; break; }
            }
            if (anyBedAcc) break;
          }
          if (anyBed2 && !anyBedAcc) noAcc.push(zr);
        }
        for (var na = 0; na < Math.min(2, noAcc.length); na++) {
          out.push({ code: 'room_access', text: '🚧 「' + noAcc[na].name + '」 침대 앞이 막혀 체크인 불가', btn: '🔧 점검', act: 'focus', zoneId: noAcc[na].id });
        }
        /* 6-c) 방금 손님이 문 막힘으로 체크인 실패 — 최근(90게임초)만 표시 */
        if (M63.lastBlock && (G.gameTime || 0) - M63.lastBlock.at < 90) {
          out.push({ code: 'block_event', text: '🚧 손님이 「문이 막혔어요」로 체크인 실패 (' + M63.lastBlock.floor + 'F ' + M63.lastBlock.x + ',' + M63.lastBlock.y + ' 부근)', btn: '🚪 문 자동', act: 'autodoor' });
        }
        /* 7) 체크인 정지 — M6.3.1 [P2]: ‘모든 침대 사용 중(만실)’은 정상 대기이므로 장애로 표기하지 않는다.
           빈 유효 객실이 있는데도 배정이 실패하는 경우(청결 70 미만 · 유효 객실 0)만 장애로 진단. */
        if (rooms > 0) {
          var freeN = 0; try { freeN = (typeof freeRooms === 'function') ? freeRooms().length : 0; } catch (eF2) {}
          if (freeN === 0 && broken === 0 && dirty === 0) {
            var validRooms = 0, cleanBlocked = 0, freeBedBlocked = 0, occBeds = 0;
            for (var z4 = 0; z4 < zs.length; z4++) {
              var zr4 = zs[z4]; if (!zr4 || zr4.type !== 'room' || zr4.status !== 'valid') continue;
              validRooms++;
              if ((zr4.clean || 0) < 70) { cleanBlocked++; continue; }
              for (var b4 = 0; b4 < G.instances.length; b4++) {
                var it4 = G.instances[b4]; if (!it4) continue;
                if (it4.x < zr4.x1 || it4.x > zr4.x2 || it4.y < zr4.y1 || it4.y > zr4.y2) continue;
                var dd4 = ITEM_BY_ID[it4.itemId]; if (!dd4 || (dd4.zoneTags || []).indexOf('bed') === -1) continue;
                var cap4 = Math.max(1, dd4.capacity || 1);
                if (it4.state === 'in_use' || (it4.reserved && it4.reserved.length >= cap4)) occBeds++;
                else if (it4.state === 'ready') freeBedBlocked++;
              }
            }
            if (validRooms === 0) {
              out.push({ code: 'checkin_stall', text: '⛔ 체크인 정지 — 유효 객실 0', btn: '🔧 점검', act: 'autodoor' });
            } else if (cleanBlocked > 0 || freeBedBlocked > 0) {
              out.push({ code: 'checkin_stall', text: '⛔ 체크인 정지 — 들어갈 수 있는 객실 0 (청결 70 미만)', btn: '🧹 청소 부르기', act: 'clean' });
            }
            /* 그 외: 모든 침대 사용 중(만실) = 정상 대기 → 장애 아님(진단 0) */
          }
        }
        /* 8) 바 영업 0/1 — 전 층 바 기준(위층 바 포함) */
        var baAll = m63BarAudit();
        if (baAll.validBar > 0 && baAll.served === 0 && staffN('server') < baAll.restaurants + baAll.validBar) {
          out.push({ code: 'bar', text: '🍸 바 매출 0 — 서버 ' + staffN('server') + '명' + (baAll.restaurants > 0 ? ' (식당·바 겸용 부족)' : ''), btn: '🐰 콩이 추가 고용 (' + num63(hireC('server')) + '원)', act: 'hire:server' });
        } else if (baAll.validBar > 0 && baAll.served === 0 && staffN('server') >= baAll.restaurants + baAll.validBar) {
          out.push({ code: 'bar', text: '🍸 바 매출 0 — 빈 좌석 ' + baAll.seatFree + '/' + baAll.seats + ' · 손님 이용 대기', btn: '🔧 점검', act: 'focus' });
        }
        /* 8-b) M6.3.2 [P1] — 프런트 예약 고착: 전 층 카운터·침대·시설 reserved 에 실제 이용 손님과 안 맞는 예약이 남아 체크인을 막는 상태 */
        try {
          var gr32 = (window.__HA_M632__ && __HA_M632__.ghostReport) ? __HA_M632__.ghostReport() : null;
          if (gr32 && gr32.total > 0) {
            var g32txt = '🚪 프런트 예약 고착 — ';
            if (gr32.front > 0) g32txt += '카운터 예약 ' + gr32.front + '개가 체크인을 막고 있어요';
            else g32txt += '유령 예약 ' + gr32.total + '개' + (gr32.floors && gr32.floors.length ? (' (' + gr32.floors.join('·') + ')') : '');
            out.push({ code: 'front_stall', text: g32txt, btn: '🧹 예약 정리', act: 'reservefix' });
          }
        } catch (eG32) {}
        /* 9) 마이너스 잔액 */
        if (G.cash < 0) out.push({ code: 'cash', text: '💸 잔액 ' + num63(G.cash) + '원 — 운영비 과다', btn: '🆘 긴급 구제', act: 'rescue' });
      } catch (e) {}
      return out;
    }
    function m63Recover(act, data) {
      try {
        data = data || {};
        stat.recoveries++;
        if (act === 'repair') { m63OpenRepairModal(data.zoneId || null); return true; }
        if (act === 'clean') {
          var n = 0;
          for (var i = 0; i < G.instances.length; i++) {
            var it = G.instances[i]; if (!it || it.state !== 'dirty') continue;
            try { enqueueJob('clean', it.uid, (zoneAt(it.x, it.y) || {}).id || null); n++; } catch (eC) {}
            if (n >= 6) break;
          }
          toast63('🧹 청소 작업 ' + n + '개를 불렀어요');
          save63(); try { updateHud(); } catch (eH) {}
          return true;
        }
        if (act === 'autodoor') {
          var fixed = 0;
          /* 복도가 있으면 문 자동 연결 */
          for (var c = 0; c < G.zones.length; c++) {
            if (G.zones[c].type !== 'corridor') continue;
            try {
              var dq = (window.__HA_M39__ && __HA_M39__.doorQuote) ? __HA_M39__.doorQuote(G.zones[c].id) : null;
              if (dq && dq.spots && dq.spots.length && G.cash >= dq.cost) { var r = __HA_M39__.autoDoors(G.zones[c].id); if (r && r.ok) fixed += r.added; }
            } catch (eD) {}
          }
          /* M6.7.15 — 복도 옆이 아닌 문 없는 구역도 모든 층에서 자동 복구 (닫힌 구역 m41 + 복도 인접 m39) */
          try { if (window.__HA_M6715__ && typeof __HA_M6715__.repairDoorlessAll === 'function') fixed += __HA_M6715__.repairDoorlessAll({ silent: true }) || 0; } catch (eM6715d) {}
          try { bumpTopology(); } catch (eB) {}
          try { retryBlockedJobs(); } catch (eRB) {}
          try { refreshZones(); } catch (eR) {}
          save63(); try { updateHud(); } catch (eH2) {}
          toast63(fixed ? ('🚪 자동 문 ' + fixed + '개 연결 — 막힌 길을 열었어요') : '🚪 문·길을 다시 점검했어요');
          return true;
        }
        if (act === 'focus') {
          var z = data.zoneId ? zoneById(data.zoneId) : null;
          if (z) { try { selected = { kind: 'zone', id: z.id }; inspectorOpen = true; inspectPanel.classList.add('show'); updateInspector(); } catch (eF) {} try { if (view3d && view3d.focusTile) view3d.focusTile((z.x1 + z.x2 + 1) / 2, (z.y1 + z.y2 + 1) / 2, Math.max(z.x2 - z.x1 + 1, z.y2 - z.y1 + 1) / 2 + 1); } catch (eF2) {} }
          return true;
        }
        if (act === 'reservefix') {
          var sv32 = null, rr32 = null;
          try { if (window.__HA_M632__ && __HA_M632__.salvage) sv32 = __HA_M632__.salvage(); } catch (eS32) {}
          try { if (window.__HA_M632__ && __HA_M632__.reconcile) rr32 = __HA_M632__.reconcile({ reason: 'manual' }); } catch (eR32) { rr32 = null; }
          var n32 = ((rr32 && rr32.total) || 0) + ((sv32 && ((sv32.assigned || 0) + (sv32.adopted || 0))) || 0);
          toast63(n32 > 0 ? ('🧹 고착된 예약 ' + n32 + '개를 정리했어요 — 체크인 재개') : '🧹 고착된 예약이 없어요');
          save63(); try { updateHud(); } catch (eH32) {}
          return true;
        }
        if (act === 'rescue') { m63ApplyRescue(); return true; }
        if (act && act.indexOf('hire:') === 0) {
          var role = act.slice(5);
          var hc = hireC(role);
          if (G.cash < hc) { toast63('💰 코인이 부족해요 — ' + role + ' ' + num63(hc) + '원'); return false; }
          var s = null; try { s = hireStaff(role); } catch (eH3) { s = null; }
          if (s) { toast63('👷 ' + (s.name || role) + ' 고용 완료! (' + num63(hc) + '원)'); try { bumpTopology(); } catch (eB2) {} try { retryBlockedJobs(); } catch (eRB2) {} save63(); try { updateHud(); } catch (eH4) {} }
          return !!s;
        }
      } catch (e) {}
      return false;
    }
    function m63EnhanceInspector() {
      try {
        var body = document.getElementById('inspectBody'); if (!body) return;
        var diag = m63Diagnose();
        var oldDiag = body.querySelector('#m63Diag'); if (oldDiag && oldDiag.parentNode) oldDiag.parentNode.removeChild(oldDiag);
        var okEl = body.querySelector('.ip-ok');
        if (diag.length) {
          if (okEl) okEl.parentNode.removeChild(okEl);
          var html = '<div id="m63Diag"><h4>🔍 정확 진단 · 원클릭 복구</h4>';
          for (var i = 0; i < diag.length; i++) {
            var d = diag[i];
            html += '<div class="m63-drow"><span>' + esc63(d.text) + '</span>' + (d.btn ? ('<button type="button" class="m63-dbtn" data-m63fix="' + esc63((d.act || '') + '|' + (d.zoneId || '') + '|' + (d.instUid || '')) + '">' + esc63(d.btn) + '</button>') : '') + '</div>';
          }
          html += '</div>';
          try { body.insertAdjacentHTML('afterbegin', html); } catch (eI) { body.innerHTML = html + body.innerHTML; }
          /* 원클릭 복구 버튼 바인딩 (이벤트 위임: document) */
        } else {
          if (!okEl) {
            try { body.insertAdjacentHTML('afterbegin', '<div class="ip-sec"><div class="ip-ok">✅ 구역·작업·가구 모두 정상</div></div>'); } catch (eI2) {}
          }
        }
      } catch (e) {}
    }

    /* ---------------- 8) 뮤즈 #512 — 마이너스 잔액 긴급 구제 · 바 점검 · 평점 가이드 ---------------- */
    var M63_RESCUE_NEG_SEC = 12;        /* 게임시간 12초 이상 연속 마이너스 */
    var M63_RESCUE_AMOUNT = 500;
    function m63RescueState() {
      return { cash: G ? (G.cash || 0) : 0, negSince: stat.negSince, negFor: stat.negSince ? Math.max(0, (G.gameTime || 0) - stat.negSince) : 0, rescueCount: (G.m63 && G.m63.rescueCount) || 0, amount: M63_RESCUE_AMOUNT };
    }
    function m63MaybeRescue() {
      try {
        if (!G || !G.gameTime) return;
        var now = G.gameTime || 0;
        if (G.cash < 0) { if (!stat.negSince) stat.negSince = now; }
        else { stat.negSince = 0; return; }
        if (M63.rescueModalOpen) return;
        if (now - stat.negSince < M63_RESCUE_NEG_SEC) return;
        if (M63.lastRescueAt && now - M63.lastRescueAt < 40) return;
        if (modalOpen()) return;
        /* 모달이 이미 열려 있으면 다음 틱 */
        m63OpenRescueModal();
      } catch (e) {}
    }
    function m63OpenRescueModal() {
      try {
        M63.rescueModalOpen = true; stat.rescueShown++;
        var last = G.lastReport || null;
        var rep = repStars();
        var html = '<div class="m63-rescue">' +
          '<p class="m63-fc-lead">💸 잔액이 <b>' + num63(G.cash) + '원</b>이에요. 인건비·유지비가 수입보다 커서 이대로 두면 운영이 멈출 수 있어요.</p>' +
          '<div class="m63-row"><span>지금 잔액</span><b class="m63-short">' + num63(G.cash) + '원</b></div>' +
          (last ? ('<div class="m63-row"><span>어제 정산</span><b>수입 ' + num63(last.revTotal) + '원 · 지출 ' + num63(last.expTotal) + '원 · 순 ' + num63(last.net) + '원</b></div>') : '') +
          '<div class="m63-row"><span>해결 방법</span><b>① 긴급 지원금 +' + num63(M63_RESCUE_AMOUNT) + '원 ② 잠시 멈추기 ③ 운영 조정</b></div>' +
          '<div class="m63-acts">' +
          '<button type="button" class="m63-ok" data-m63rescue="grant">🆘 긴급 지원금 +' + num63(M63_RESCUE_AMOUNT) + '원 받기</button>' +
          '<button type="button" class="m63-ok" data-m63rescue="pause" style="background:#7a8aa0">⏸ 운영 잠시 멈추기</button>' +
          '<button type="button" class="m63-no" data-m63rescue="adjust">📊 운영 조정</button>' +
          '<button type="button" class="m63-no" data-m63rescue="later">닫기</button></div></div>';
        openModal('💸 잔액 마이너스 — 호텔을 지킬 방법', html, function (body) {
          try {
            var g = body.querySelector('[data-m63rescue="grant"]');
            if (g) g.addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {} m63ApplyRescue(); try { closeModal(); } catch (e1) {} });
            var p = body.querySelector('[data-m63rescue="pause"]');
            if (p) p.addEventListener('click', function (ev) {
              try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {}
              try { var b0 = document.querySelector('.spd-btn[data-spd="0"]'); if (b0) b0.click(); } catch (e1) {}
              toast63('⏸ 운영을 잠시 멈췄어요 — 준비되면 1x를 누르세요'); try { closeModal(); } catch (e2) {}
            });
            var ad = body.querySelector('[data-m63rescue="adjust"]');
            if (ad) ad.addEventListener('click', function (ev) {
              try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {}
              try { closeModal(); } catch (e1) {}
              try { inspectorOpen = true; inspectPanel.classList.add('show'); updateInspector(); } catch (e2) {}
              toast63('📊 점검 패널에서 직원·시설·수리 상태를 확인하세요');
            });
            var la = body.querySelector('[data-m63rescue="later"]');
            if (la) la.addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {} try { closeModal(); } catch (e1) {} });
          } catch (eB) {}
        });
        M63.lastRescueAt = G.gameTime || 0;
        return true;
      } catch (e) { return false; }
    }
    function m63ApplyRescue() {
      try {
        if (!G || G.cash >= 0) { return { ok: false, reason: 'positive' }; }
        if (!G.m63) G.m63 = {};
        G.m63.rescueCount = (G.m63.rescueCount || 0) + 1;
        G.cash = Math.round((G.cash + M63_RESCUE_AMOUNT) * 100) / 100;
        try { if (G.daily && G.daily.rev) G.daily.rev.other = (G.daily.rev.other || 0) + M63_RESCUE_AMOUNT; } catch (e0) {}
        stat.rescues++;
        stat.negSince = 0;
        try { save63(); } catch (e1) {}
        try { updateHud(); } catch (e2) {}
        toast63('🆘 긴급 지원금 +' + num63(M63_RESCUE_AMOUNT) + '원 — 잔액 ' + num63(G.cash) + '원');
        return { ok: true, cash: G.cash, count: G.m63.rescueCount };
      } catch (e) { return { ok: false }; }
    }
    function m63BarAudit() {
      var out = { barZones: 0, validBar: 0, served: (G && G.stats && G.stats.barServed) || 0, servers: staffN('server'), chefs: staffN('chef'), restaurants: 0, seats: 0, seatFree: 0, needServer: false, status: 'none' };
      try {
        /* M6.3 — 전 층 합산(바가 3F 등 위층에 있어도 정확히 진단) */
        var flsB = (window.__HA_M61__ && __HA_M61__.__M && __HA_M61__.__M.floors) || null;
        if (flsB && flsB.length) {
          for (var fi = 0; fi < flsB.length; fi++) {
            var flz = flsB[fi]; if (!flz) continue;
            var barsOfFloor = [];
            for (var zi = 0; zi < flz.zones.length; zi++) { var z = flz.zones[zi]; if (z.type === 'bar') { out.barZones++; barsOfFloor.push(z); if (z.status === 'valid') out.validBar++; } if (z.type === 'restaurant' && z.status === 'valid') out.restaurants++; }
            for (var k = 0; k < flz.instances.length; k++) {
              var it = flz.instances[k]; var d = ITEM_BY_ID[it.itemId]; if (!d || d.zoneTags.indexOf('seat') === -1) continue;
              var inBar = false; for (var b2 = 0; b2 < barsOfFloor.length; b2++) { var bz = barsOfFloor[b2]; if (it.x >= bz.x1 && it.x <= bz.x2 && it.y >= bz.y1 && it.y <= bz.y2) { inBar = true; break; } }
              if (!inBar) continue;
              out.seats++;
              if ((it.state === 'ready' || it.state === 'in_use') && (it.reserved || []).length < Math.max(1, d.capacity)) out.seatFree++;
            }
          }
        } else {
          for (var i = 0; i < G.zones.length; i++) { var z0 = G.zones[i]; if (z0.type === 'bar') { out.barZones++; if (z0.status === 'valid') out.validBar++; } if (z0.type === 'restaurant' && z0.status === 'valid') out.restaurants++; }
          for (var k0 = 0; k0 < G.instances.length; k0++) {
            var it0 = G.instances[k0]; var d0 = ITEM_BY_ID[it0.itemId]; if (!d0 || d0.zoneTags.indexOf('seat') === -1) continue;
            var z20 = zoneAt(it0.x, it0.y); if (!z20 || z20.type !== 'bar') continue;
            out.seats++;
            if ((it0.state === 'ready' || it0.state === 'in_use') && (it0.reserved || []).length < Math.max(1, d0.capacity)) out.seatFree++;
          }
        }
        if (out.validBar < 1) out.status = 'none';
        else if (out.served > 0) out.status = 'ok';
        else if (out.seatFree < 1) out.status = 'no_seat';
        else if (out.servers < (out.restaurants > 0 ? 2 : 1)) { out.status = 'need_server'; out.needServer = true; }
        else out.status = 'waiting';
      } catch (e) {}
      return out;
    }
    function m63RatingInfo() {
      var info = { stars: 0, target: 4.5, gap: 0, factors: [], weakest: '', tips: [] };
      try {
        info.stars = Math.round(repStars() * 100) / 100;
        var r = G.rep || {};
        var defs = [
          { k: 'clean', name: '청결', w: 25, v: Math.round(r.clean || 0), tip: '객실 청결 70 이상 유지 — 청소 직원 고용·침대 청소 대기 줄이기', act: 'clean' },
          { k: 'wait', name: '대기시간', w: 15, v: Math.round(r.wait || 0), tip: '프런트 직원 고용으로 체크인 대기↓ · 빠른 체크아웃', act: 'hire:reception' },
          { k: 'grade', name: '시설등급', w: 25, v: Math.round(r.grade || 0), tip: '청결·가구·시설 추가 — 침대 업그레이드(★) · 넓은 객실(4×4) · 편의 가구', act: 'upgrade' },
          { k: 'kind', name: '직원친절', w: 15, v: Math.round(r.kind || 0), tip: '직원 숙련도↑ + 식당·바 서비스 이용(조리사·콩이)으로 친절 점수↑', act: 'staff' },
          { k: 'price', name: '가격만족', w: 20, v: Math.round(r.price || 0), tip: '손님 예산보다 결제가 낮을수록↑ — 등급에 맞게 적정 가격 유지', act: '' }
        ];
        info.factors = defs;
        var v0 = 0, weakest = null;
        for (var i = 0; i < defs.length; i++) { v0 += defs[i].v * defs[i].w / 100; if (!weakest || defs[i].v < weakest.v) weakest = defs[i]; }
        info.weakest = weakest ? weakest.name : '';
        info.weakestKey = weakest ? weakest.k : '';
        info.gap = Math.max(0, Math.round((87.5 - v0) * 10) / 10);   /* repStars 4.5 = 목표 평균 87.5 */
        info.weighted = Math.round(v0 * 10) / 10;
      } catch (e) {}
      return info;
    }
    function m63OpenRatingGuide() {
      try {
        stat.ratingOpens++;
        var inf = m63RatingInfo();
        /* M6.6 [동명님 #14960·#14972] — 수학·공식 설명 제거: 지금→목표 한 줄 + 아이콘/점수/한 줄 + 알약 버튼 */
        var RG = {
          clean: { ico: '🧹', nm: '청결', desc: '방이 깨끗하면 올라가요', btn: '직원', act: 'clean' },
          wait: { ico: '🛎️', nm: '대기시간', desc: '체크인이 빠르면 올라가요', btn: '직원', act: 'hire:reception' },
          grade: { ico: '🛏️', nm: '시설등급', desc: '가구·시설을 높이면 올라가요', btn: '업그레이드', act: 'upgrade' },
          kind: { ico: '😊', nm: '직원친절', desc: '식당·바 직원이 도우면 올라가요', btn: '직원', act: 'staff' },
          price: { ico: '💰', nm: '가격만족', desc: '적정 가격을 유지하면 올라가요', btn: '', act: '' }
        };
        var html = '<div class="m63-rg">' +
          '<div class="m63-rg-top"><span class="m63-rg-now">지금 <b>' + inf.stars.toFixed(2) + '★</b> → 목표 <b>4.5★</b></span>' +
          '<span class="m63-rg-weak">가장 급한 곳: <b>' + esc63(inf.weakest) + '</b></span></div>';
        for (var i = 0; i < inf.factors.length; i++) {
          var f = inf.factors[i]; var d = RG[f.k] || { ico: '⭐', nm: f.name, desc: '', btn: '', act: f.act || '' };
          var weak = (f.k === inf.weakestKey);
          html += '<div class="m63-rg-card' + (weak ? ' weak' : '') + '" data-m63ratekey="' + esc63(f.k) + '">' +
            '<div class="m63-rg-l"><span class="m63-rg-ico">' + d.ico + '</span>' +
            '<span class="m63-rg-mid"><span class="m63-rg-nm">' + esc63(d.nm) + (weak ? ' <em class="m63-rg-tag">★급해요</em>' : '') + '</span>' +
            '<span class="m63-rg-desc">' + esc63(d.desc) + '</span></span></div>' +
            '<div class="m63-rg-r"><b class="m63-rg-v">' + f.v + '점</b>' +
            (d.act && d.btn ? '<button type="button" class="m63-rg-btn" data-m63rateact="' + esc63(d.act) + '">' + esc63(d.btn) + '</button>' : '') + '</div></div>';
        }
        html += '<div class="m63-acts"><button type="button" class="m63-no" data-m63rateclose="1">닫기</button></div></div>';
        openModal('⭐ 평점 올리기', html, function (body) {
          try {
            var bs = body.querySelectorAll('[data-m63rateact]');
            for (var bi = 0; bi < bs.length; bi++) bs[bi].addEventListener('click', function (ev) {
              try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {}
              var act = this.getAttribute('data-m63rateact');
              try { closeModal(); } catch (e1) {}
              if (act === 'upgrade') { try { if (window.__HA_M62__ && __HA_M62__.upgradeConfirm) __HA_M62__.upgradeConfirm(); } catch (e2) {} }
              else if (act === 'staff' || act === 'clean') { try { if (window.__HA_M40__ && __HA_M40__.openStaff) __HA_M40__.openStaff(); } catch (e3) {} }
              else m63Recover(act, {});
            });
            var cl = body.querySelector('[data-m63rateclose]');
            if (cl) cl.addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {} try { closeModal(); } catch (e1) {} });
          } catch (eB) {}
        });
        return true;
      } catch (e) { return false; }
    }
    function m63OpenInspectPanel() {
      try { inspectorOpen = true; inspectPanel.classList.add('show'); M63.inspectOpenedAt = Date.now(); updateInspector(); m63HideReviewCard(); return true; } catch (e) { return false; }
    }

    /* ---------------- 9) 이벤트 위임 (클릭) ---------------- */
    document.addEventListener('click', function (ev) {
      try {
        var t = ev && ev.target; if (!t || !t.closest) return;
        /* ⋯ 메뉴 */
        if (t.closest('#m601MoreBtn')) { setTimeout(function () { try { m63ToggleMore(); } catch (e) {} }, 0); return; }
        var mmItem = t.closest('#m63MoreMenu [data-m63]');
        if (mmItem) {
          ev.preventDefault(); ev.stopPropagation();
          var act = mmItem.getAttribute('data-m63');
          m63CloseMore();
          if (act === 'uxmode') { m63SetUxMode(isSimple() ? 'advanced' : 'simple'); return; }
          if (act === 'upgrade') { try { if (window.__HA_M62__ && __HA_M62__.upgradeConfirm) __HA_M62__.upgradeConfirm(); } catch (eU) {} return; }
          if (act === 'rating') { m63OpenRatingGuide(); return; }
          if (act === 'inspect') { m63OpenInspectPanel(); return; }
        }
        if (t.closest('#m63MoreMenu [data-m40]')) { m63CloseMore(); return; }
        if (M63.moreOpen && !t.closest('#m63MoreMenu') && !t.closest('#m601MoreBtn')) m63CloseMore();
        /* 슬롯 바 */
        var cf = t.closest('#m63SlotBar [data-m63confirm]');
        if (cf) { ev.preventDefault(); ev.stopPropagation(); m63ConfirmPreview(); return; }
        var cn = t.closest('#m63SlotBar [data-m63cancel]');
        if (cn) { ev.preventDefault(); ev.stopPropagation(); m63CancelPreview(); return; }
        /* [시설] → m62 새 시설 모달의 '짓기'(data-m40zone) → 확정 모달 (간단 모드) */
        var zb = t.closest('[data-m40zone]');
        if (zb && isSimple()) {
          ev.preventDefault(); ev.stopPropagation(); if (ev.stopImmediatePropagation) ev.stopImmediatePropagation();
          try { closeModal(); } catch (e0) {}
          m63OpenFacilityConfirm(zb.getAttribute('data-m40zone'));
          return;
        }
        /* 식당 바로 짓기 안내의 '세트 놓기'(data-m62fgset) → 확정 모달 (간단 모드) */
        var fg = t.closest('[data-m62fgset]');
        if (fg && isSimple()) {
          ev.preventDefault(); ev.stopPropagation(); if (ev.stopImmediatePropagation) ev.stopImmediatePropagation();
          try { closeModal(); } catch (e0) {}
          m63OpenFacilityConfirm('restaurant');
          return;
        }
        /* 점검 패널 원클릭 복구 */
        var fx = t.closest('[data-m63fix]');
        if (fx) {
          ev.preventDefault(); ev.stopPropagation();
          var parts = String(fx.getAttribute('data-m63fix') || '').split('|');
          m63Recover(parts[0], { zoneId: parts[1] || null, instUid: parts[2] || null });
          setTimeout(function () { try { if (inspectorOpen) updateInspector(); } catch (e) {} }, 60);
          return;
        }
        /* 고장 알림 배지 → 수리 단일 모달 */
        var ab = t.closest('.alert-badge');
        if (ab && /고장/.test(ab.textContent || '')) {
          ev.preventDefault(); if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); ev.stopPropagation();
          var inf = m63RepairInfo(null);
          m63OpenRepairModal(inf.zoneId);
          return;
        }
        /* m50 압축 알림 팝업의 고장 행 */
        var ar = t.closest('#m50AlertPop [data-ax]');
        if (ar && /고장/.test(ar.textContent || '')) {
          ev.preventDefault(); if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); ev.stopPropagation();
          var inf2 = m63RepairInfo(null);
          m63OpenRepairModal(inf2.zoneId);
          return;
        }
        /* 별점 알약 탭 → 평점 가이드 */
        if (t.closest('#starPill')) { m63OpenRatingGuide(); return; }
        /* M6.3.1 [P2] — 고장 목표 칩을 탭하면 (어느 층에서든) 수리 단일 모달 */
        var gcTap = t.closest('#m62GoalChip');
        if (gcTap && isSimple() && /고장/.test(gcTap.textContent || '')) {
          ev.preventDefault(); ev.stopPropagation();
          var infG = m63RepairInfo(null);
          if (infG && infG.broken) m63OpenRepairModal(infG.zoneId);
          return;
        }
        /* [Muse #518 P2] 직원 고용 행 전체(설명 영역) 탭 가능 — 고용 버튼으로 위임 */
        var sqrow = t.closest('.m40-sq-row');
        if (sqrow && !t.closest('[data-m40hire]')) {
          var hbtn = sqrow.querySelector('[data-m40hire]');
          if (hbtn) { ev.preventDefault(); ev.stopPropagation(); hbtn.click(); return; }
        }
      } catch (e) {}
    }, true);
    /* m50 알림 팝업 클릭은 자체 리스너(포커스)가 먼저 돈다 — 캡처에서 막지 않도록 위 캡처는 #m50AlertPop 고장 행을 최우선 처리 */

    /* ---------------- 10) 훅 연결 ---------------- */
    /* 10-1) m40SetEasy ↔ ha_ux_mode 동기화 */
    try {
      var __m63PrevSetEasy = m40SetEasy;
      m40SetEasy = function (on, silent) {
        var r = __m63PrevSetEasy.apply(this, arguments);
        try {
          M63.uxMode = on ? 'simple' : 'advanced';
          M63.ready = true;
          m63SaveMode(); m63ApplyBodyClass(); m63SyncDock(true);
        } catch (e) {}
        return r;
      };
    } catch (eSE) {}
    /* 10-2) m40SyncEasyBar → 간단 모드에서는 3버튼 도크 */
    try {
      var __m63PrevSyncEasyBar = m40SyncEasyBar;
      m40SyncEasyBar = function () {
        if (!isSimple()) { try { __m63PrevSyncEasyBar(); } catch (e1) {} return; }
        try { m63SyncDock(); } catch (e2) {}
      };
    } catch (eSEB) {}
    /* 10-3) updateInspector — 정확 진단 + 원클릭 복구 */
    try {
      var __m63PrevUpdateInspector = updateInspector;
      updateInspector = function () {
        __m63PrevUpdateInspector.apply(this, arguments);
        try { m63EnhanceInspector(); } catch (e1) {}
      };
    } catch (eUI) {}
    /* 10-4) updateHud — 도크 갱신 */
    try {
      var __m63PrevUpdateHud = updateHud;
      updateHud = function () {
        var r = __m63PrevUpdateHud.apply(this, arguments);
        try { if (isSimple()) m63SyncDock(); } catch (e1) {}
        try { m63EnhanceTopAlerts(); } catch (e2) {}
        return r;
      };
    } catch (eUH) {}
    /* M6.3.1 [P2] — 다른 층(예: 2F에서 본 1F)의 고장도 상단 알림 배지로 보여주고 탭하면 수리 모달(층 무관) */
    function m63EnhanceTopAlerts() {
      try {
        if (!isSimple()) return;
        var strip = document.getElementById('alertStrip'); if (!strip) return;
        var curBroken = 0;
        for (var i = 0; i < G.instances.length; i++) if (G.instances[i] && G.instances[i].state === 'broken') curBroken++;
        var all = m63BrokenAll(null);
        var other = all.length - curBroken;
        var exist = strip.querySelector('.m63-otherfloor-broken');
        if (other > 0 && !exist) {
          var sp = document.createElement('span');
          sp.className = 'alert-badge warn m63-otherfloor-broken';
          sp.setAttribute('role', 'button'); sp.setAttribute('tabindex', '0');
          sp.textContent = '🔧 다른 층 고장 ' + other + '개 · 수리';
          strip.appendChild(sp);
        } else if (other <= 0 && exist) {
          if (exist.parentNode) exist.parentNode.removeChild(exist);
        } else if (other > 0 && exist) {
          var tx = '🔧 다른 층 고장 ' + other + '개 · 수리';
          if (exist.textContent !== tx) exist.textContent = tx;
        }
      } catch (e) {}
    }
    /* 10-5) zone inspector — 바 영업/객실 상태 한 줄 추가 */
    try {
      var H63 = window.__HA_M34_H__;
      if (H63 && typeof H63.zoneInspectorHtml === 'function') {
        var __m63PrevZoneHtml = H63.zoneInspectorHtml;
        H63.zoneInspectorHtml = function (z) {
          var h = ''; try { h = __m63PrevZoneHtml.apply(this, arguments) || ''; } catch (e1) {}
          try {
            if (z && z.type === 'bar') {
              var ba = m63BarAudit();
              var add = '<div class="m63-row"><span>🍸 바 영업</span><b>' + (ba.served > 0 ? ('운영 중 · ' + ba.served + '건') : ('매출 0 · 서버 ' + ba.servers + '명 · 빈 좌석 ' + ba.seatFree + '/' + ba.seats)) + '</b></div>';
              if (ba.served === 0 && ba.needServer) add += '<button type="button" class="m63-dbtn" data-m63fix="hire:server||">🐰 콩이(서버) 추가 고용 (' + num63(hireC('server')) + '원)</button>';
              h += add;
            }
            if (z && z.type === 'room') {
              var st = null; try { st = window.__HA_M602__ && __HA_M602__.roomStatus ? __HA_M602__.roomStatus(z) : null; } catch (e2) {}
              if (st) h += '<div class="m63-row"><span>🛏️ 객실 상태</span><b>' + esc63(st.statusLabel || st.label || '') + ' · 청결 ' + Math.round(z.clean || 0) + '</b></div>';
            }
          } catch (e3) {}
          return h;
        };
      }
    } catch (eZH) {}
    /* 10-5b) waitForCleaning — 고장(REPAIRING)뿐이고 수리공도 없고 코인도 없으면 무한 waitClean 대신 정직하게 '빈 방 없음' 처리 */
    try {
      var H63w = window.__HA_M34_H__;
      if (H63w && typeof H63w.waitForCleaning === 'function') {
        var __m63PrevWFC = H63w.waitForCleaning;
        H63w.waitForCleaning = function (g) {
          var r = false; try { r = __m63PrevWFC.apply(this, arguments); } catch (e0) {}
          if (!r) return r;
          try {
            var hasRepairStaff = staffN('repair') >= 1;
            var canHire = G.cash >= (hireC('repair') || 180);
            if (hasRepairStaff || canHire) return r;
            /* 객실 상태 재계산 후 CLEANING 이 하나라도 있으면 정상 대기, 전부 REPAIRING 이면 대기 무의미 */
            var anyCleaning = false, anyRepairing = false;
            for (var i = 0; i < G.zones.length; i++) {
              var z = G.zones[i]; if (z.type !== 'room' || z.status !== 'valid') continue;
              if (z.m34Status === 'CLEANING') anyCleaning = true;
              if (z.m34Status === 'REPAIRING') anyRepairing = true;
            }
            if (!anyCleaning && anyRepairing) return false;
          } catch (e1) {}
          return r;
        };
      }
    } catch (eWFC) {}
    /* 10-5c) guestCheckin — '문이 막혔어요' 실패를 정확히 기록(점검 패널 원인 표시용) */
    try {
      var __m63PrevGuestCheckin = guestCheckin;
      guestCheckin = function (g) {
        var r = __m63PrevGuestCheckin.apply(this, arguments);
        try {
          if (g && g.bubble && /문이 막혔어요|길 막힘/.test(String(g.bubble))) {
            var zz = null; try { zz = zoneAt(Math.round(g.x), Math.round(g.y)); } catch (eZ) {}
            M63.lastBlock = { at: G.gameTime || 0, day: G.day || 1, gid: g.id, x: Math.round(g.x), y: Math.round(g.y), floor: g.floor | 0, zoneId: zz ? zz.id : null, msg: String(g.bubble) };
            stat.checkinBlocked = (stat.checkinBlocked || 0) + 1;
          }
        } catch (e0) {}
        return r;
      };
    } catch (eGC) {}
    /* 10-6) 시뮬레이션 틱 — 마이너스 잔액 감시 */
    try {
      var __m63PrevSimulate = simulate;
      simulate = function (dt) {
        __m63PrevSimulate.apply(this, arguments);
        try { if (!HEADLESS) m63Tick(); } catch (e1) {}
      };
    } catch (eSIM) {}
    function m63Tick() {
      try {
        if (!G) return;
        if (G.cash < 0) { stat.negTicks++; m63MaybeRescue(); }
        else { stat.negSince = 0; }
        m63BrokenGuard();
        try { m63SyncGymUnlock(); } catch (eG) {}
        try { m63RatingMilestone(); } catch (eRm) {}
      } catch (e) {}
    }
    /* M6.3.1 [P2] — 평점 3.5★ 이상 경로 체감 강화: 3.0 / 3.5 / 4.0 / 4.5★ 돌파 순간을 토스트로 알려 주고,
       3.5★ 미만이 오래 정체하면 가장 약한 항목 + 한 줄 해법을 가끔(45게임초 쿨다운) 보여준다. */
    function m63RatingMilestone() {
      try {
        if (!G || window.__HA_HEADLESS__) return;
        var st = Math.round(repStars() * 100) / 100;
        var marks = [3.0, 3.5, 4.0, 4.5];
        if (M63._repLastStar === undefined) M63._repLastStar = st;
        if (st > (M63._repLastStar || 0) + 1e-9) {
          for (var i = marks.length - 1; i >= 0; i--) {
            var mk = marks[i];
            if (st >= mk && (M63._repLastStar || 0) < mk) {
              var inf0 = m63RatingInfo();
              toast63('⭐ 평점 ' + mk.toFixed(1) + '★ 돌파! ' + (mk < 4.5 ? ('4.5★까지 가중 ' + num63(Math.max(0, 87.5 - inf0.weighted)) + '점') : '최고 등급 경로 완주'));
              break;
            }
          }
        }
        M63._repLastStar = st;
        if (st < 3.5 && (G.stats && G.stats.reviewsTotal || 0) >= 3) {
          var now = G.gameTime || 0;
          if (!M63._repTipAt || now - M63._repTipAt > 45) {
            if (!M63._repTipAt) M63._repTipAt = now;
            else {
              M63._repTipAt = now;
              var inf = m63RatingInfo();
              var wk = ''; for (var k = 0; k < inf.factors.length; k++) if (inf.factors[k].name === inf.weakest) wk = inf.factors[k];
              /* M6.6.1 [뮤즈 #547 P2] 미완공 시설이 있을 때만 안내 — 전 시설 완공 후엔 토스트 숨김 */
              var fsNow = null; try { fsNow = (window.__HA_M65__ && __HA_M65__.facilityState) ? __HA_M65__.facilityState() : null; } catch (eFs) {}
              var allFacBuilt = !!(fsNow && (fsNow.facCount || 0) >= 5);
              if (wk && !allFacBuilt) toast63('⭐ ' + st.toFixed(1) + '★ — 새 시설을 열면 별점이 쑥 올라가요!');
            }
          }
        }
      } catch (e) {}
    }
    function mjGap(mk) { return Math.round((mk - 1) / 4 * 100 * 10) / 10; }
    /* M6.3 [Muse #518 P1] 고장 가구 방치 → 체크인 영구 정지(소프트락) 방지 안전망.
       · 수리공이 없으면 8초 후 1회 안내 토스트, 25초 이상 방치 & 코인 충분하면 수리공을 자동 긴급 고용한다. */
    function m63BrokenGuard() {
      try {
        var brokenN = 0, first = null;
        for (var i = 0; i < G.instances.length; i++) { var it = G.instances[i]; if (it && it.state === 'broken') { brokenN++; if (!first) first = it; } }
        if (!brokenN) { M63.brokenSince = 0; M63._brokenToast = false; return; }
        var now = G.gameTime || 0;
        if (staffN('repair') >= 1) { M63.brokenSince = now; return; }
        if (!M63.brokenSince) M63.brokenSince = now;
        var forT = now - M63.brokenSince;
        if (!M63._brokenToast && forT >= 8) {
          M63._brokenToast = true;
          toast63('🔧 고장 가구 ' + brokenN + '개 — ⚠ 고장 알림을 눌러 수리해 주세요 (수리공 없음)');
        }
        if (forT >= 25) {
          var cost = hireC('repair') || 180;
          if (G.cash >= cost) {
            var hs = null; try { hs = hireStaff('repair'); } catch (eH) { hs = null; }
            if (hs) {
              stat.autoRepairHires = (stat.autoRepairHires || 0) + 1;
              toast63('🔧 고장 방치 방지 — 수리공 긴급 고용 (' + num63(cost) + '원)');
              try { bumpTopology(); } catch (eB) {}
              try { retryBlockedJobs(); } catch (eRB) {}
              try { save63(); } catch (eS) {}
            }
          }
          M63.brokenSince = now;
        }
      } catch (e) {}
    }

    /* [P0] 벽 교차 검사·이동 안전 가드 ---------------------------------- */
    function m63TileIsWall(tx, ty) {
      try { var t = G.tiles[ty] && G.tiles[ty][tx]; return !!(t && t.wall && !t.door); } catch (e) { return false; }
    }
    function m63SegWallCross(ax, ay, bx, by) {
      try {
        var dx = bx - ax, dy = by - ay; var d = Math.hypot(dx, dy);
        if (d < 1e-6) return false;
        var n = Math.max(2, Math.ceil(d / 0.08));
        for (var i = 1; i <= n; i++) {
          var t = i / n; var px = ax + dx * t + 1e-6, py = ay + dy * t + 1e-6;
          var tx = Math.floor(px), ty = Math.floor(py);
          if (m63TileIsWall(tx, ty)) return true;
        }
      } catch (e) {}
      return false;
    }
    window.__HA_M63_VIS_BLOCK__ = function (ax, ay, bx, by) {
      try { return m63SegWallCross(ax, ay, bx, by); } catch (e) { return false; }
    };
    /* pathToEntry: 퇴실 시 g.zoneId=null 이어도 '지금 있는 방' 안에서는 걸어 나올 수 있게(벽 순간이동 방지) */
    try {
      var __m63PrevPathToEntry = pathToEntry;
      pathToEntry = function (g) {
        try {
          if (!g || !G) return __m63PrevPathToEntry.apply(this, arguments);
          var gf = (typeof g.floor === 'number') ? g.floor | 0 : 0;
          var actor = g;
          if (g.isGuest && !g.zoneId) {
            var zz = (typeof zoneAt === 'function') ? zoneAt(Math.round(g.x), Math.round(g.y)) : null;
            if (zz && zz.type === 'room') actor = { isGuest: true, zoneId: zz.id, floor: gf };
          }
          if (window.__HA_M61__ && __HA_M61__.ready && __HA_M61__.ready()) {
            var st = __HA_M61__.walkableNearAt(gf, Math.round(g.x), Math.round(g.y), actor);
            if (!st) return [];
            var p = __HA_M61__.path(gf, st.x, st.y, 0, G.entry.x, G.entry.y, actor);
            return p || [];
          }
          var st0 = walkableNear(Math.round(g.x), Math.round(g.y), actor);
          if (!st0) return [];
          return bfsPath(st0.x, st0.y, G.entry.x, G.entry.y, actor) || [];
        } catch (e) { try { return __m63PrevPathToEntry.apply(this, arguments); } catch (e2) { return []; } }
      };
    } catch (ePE) {}
    /* moveEntity: 다음 칸이 벽/막힘이거나 이동 선분이 벽을 가로지르면 진행하지 않고 경로 재계산 */
    try {
      var __m63PrevMoveEntity = moveEntity;
      moveEntity = function (e, dt, spd) {
        stat.moveWrapCalls = (stat.moveWrapCalls || 0) + 1;
        try {
          if (e && e.path && e.path.length) {
            var f = (typeof e.floor === 'number') ? e.floor | 0 : 0;
            var nxt = e.path[0];
            var nf = (nxt && typeof nxt.f === 'number') ? nxt.f | 0 : f;
            if (nf === f) {
              var ctxF = 0; try { ctxF = (window.__HA_M61__ && __HA_M61__.ctx) ? (__HA_M61__.ctx() | 0) : 0; } catch (eC) {}
              if (ctxF !== f && window.__HA_M61__ && __HA_M61__.useFloor) { try { __HA_M61__.useFloor(f); } catch (eU) {} }
              stat.guardChecks = (stat.guardChecks || 0) + 1;
              var wallNext = false;
              try { wallNext = m63TileIsWall(nxt.x, nxt.y); } catch (eW) { stat._meErrW = String(eW && eW.message || eW); }
              if (wallNext || m63SegWallCross(e.x, e.y, nxt.x, nxt.y)) {
                stat.wallBlocks++; stat.segCrossHits = (stat.segCrossHits || 0) + 1;
                /* 현재 자리에서 같은 목적지(마지막 경로 노드)로 경로 재계산 — 벽을 뚫지 않는다 */
                var dest = e.path[e.path.length - 1];
                var actor2 = (e.isGuest && e.zoneId) ? e : null;
                var st2 = walkableNear(Math.round(e.x), Math.round(e.y), actor2);
                var np = (st2 && dest) ? bfsPath(st2.x, st2.y, dest.x, dest.y, actor2) : null;
                if (np && np.length) { e.path = np; return false; }
                e._m63stuck = (e._m63stuck || 0) + 1;
                if (e._m63stuck > 30) {
                  e._m63stuck = 0;
                  if (e.isGuest) { try { e.path = []; if (typeof startExit === 'function') startExit(e); } catch (eG) {} return false; }
                  try { e.jobId = null; e.state = 'idle'; e.path = []; } catch (eJ) {}
                  return false;
                }
                return false;
              }
              e._m63stuck = 0;
            }
          }
        } catch (e0) { stat._meErr = String(e0 && e0.message || e0); }
        return __m63PrevMoveEntity.apply(this, arguments);
      };
    } catch (eME) { stat._meInstallErr = String(eME && eME.message || eME); }

    /* 10-7) ⋯ 메뉴 열기 훅 (테스트·외부) */
    window.__HA_M63_MORE_OPEN__ = function () {};

    /* ---------------- 11) 초기화 · 주기 동기화 ---------------- */
    /* [Muse #518 P2] 상단 토스트가 다음 목표 칩(#m62GoalChip)을 덮으면 토스트를 칩 아래로 내림(겹침 0).
       목표 칩 자체는 절대 움직이지 않음(HUD 흔들림 0px 유지). 하단 스택 토스트·칩이 숨은 상태는 건드리지 않음. */
    function m63FixChipForToast() {
      try {
        var t = document.getElementById('toast');
        if (!t) return;
        var applied = parseFloat(t.getAttribute('data-m63mt')) || 0;
        var shown = !t.hidden && t.classList.contains('show') && getComputedStyle(t).display !== 'none';
        /* M6.3.1 [동명님 #13443] — 상단 검은 토스트가 좌상단 HUD(✨ 단골·사진첩·만족도 · 🎯 목표 칩)를 덮지 않도록
           겹치면 HUD 바로 아래로 내린다. HUD 자체는 절대 움직이지 않음(흔들림 0px). */
        var hud = document.getElementById('m62Hud');
        var c = document.getElementById('m62GoalChip');
        var chipShown = c && getComputedStyle(c).display !== 'none' && c.getBoundingClientRect().height > 1;
        var hudShown = hud && getComputedStyle(hud).display !== 'none' && hud.getBoundingClientRect().height > 1;
        if (shown && isSimple() && (chipShown || hudShown)) {
          var tr = t.getBoundingClientRect();
          var cr = c ? c.getBoundingClientRect() : null;
          var hr = hud ? hud.getBoundingClientRect() : null;
          var blockBottom = -1e9, bLeft = 1e9, bRight = -1e9, bTop = 1e9;
          if (chipShown) { blockBottom = Math.max(blockBottom, cr.bottom); bLeft = Math.min(bLeft, cr.left); bRight = Math.max(bRight, cr.right); bTop = Math.min(bTop, cr.top); }
          if (hudShown) { blockBottom = Math.max(blockBottom, hr.bottom); bLeft = Math.min(bLeft, hr.left); bRight = Math.max(bRight, hr.right); bTop = Math.min(bTop, hr.top); }
          var natTop = tr.top - applied;
          var ovW = Math.min(tr.right, bRight) - Math.max(tr.left, bLeft);
          var ovH = Math.min(natTop + tr.height, blockBottom) - Math.max(natTop, bTop);
          if (tr.height > 1 && ovW > 0.5 && ovH > 0.5) {
            var shift = Math.max(0, Math.ceil(blockBottom + 6 - natTop));
            if (shift > 0 && Math.abs(shift - applied) > 0.5) { t.style.marginTop = shift + 'px'; t.setAttribute('data-m63mt', String(shift)); }
            return;
          }
        }
        if (applied) { t.style.marginTop = ''; t.removeAttribute('data-m63mt'); }
      } catch (e) {}
    }
    function m63WatchToast() {
      try {
        if (M63._toastObs || M63._toastObsT) return;
        var t = document.getElementById('toast');
        if (!t) { if (!M63._toastObsT) M63._toastObsT = setInterval(function () { if (document.getElementById('toast')) { clearInterval(M63._toastObsT); M63._toastObsT = null; m63WatchToast(); } }, 300); return; }
        var cb = function () { try { setTimeout(m63FixChipForToast, 0); } catch (e) {} };
        var mo = new MutationObserver(cb);
        mo.observe(t, { attributes: true, attributeFilter: ['class', 'style', 'hidden'], childList: true, subtree: true, characterData: true });
        M63._toastObs = mo;
        try { window.addEventListener('resize', cb); } catch (e2) {}
        cb();
      } catch (e) {}
    }
    function m63Init() {
      try {
        m63InjectCss();
        m63LoadMode();
        M63.ready = true;
        m63ApplyBodyClass();
        /* 부트 시 간단 모드면 m40 easy 상태도 맞춘다 (저장된 ha_m40_mode='free' 무시 — 기본 OFF 원칙) */
        if (isSimple()) { try { m40SetEasy(true, true); } catch (e1) {} }
        else { try { m40SetEasy(false, true); } catch (e2) {} }
        /* ha_ux_mode 키는 'simple'/'advanced' 로 저장 */
        m63SyncDock(true);
        var mm0 = m63EnsureMoreMenu();
        if (mm0) { mm0.innerHTML = m63MoreMenuHtml(); mm0.hidden = true; }
        m63WatchToast();
      } catch (e) {}
    }
    try {
      if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', m63Init); else m63Init();
      setTimeout(function () { try { m63Init(); } catch (e) {} }, 160);
      setInterval(function () {
        try {
          if (!isSimple()) return;
          m63SyncDock();
          try { m63HideReviewCard(); } catch (eRc) {}
          try { m63SyncGymUnlock(); } catch (eGu) {}
          try { var gcEl = document.getElementById('m62GoalChip'); if (gcEl) { if (/고장/.test(gcEl.textContent || '')) gcEl.setAttribute('data-m63goalrepair', '1'); else gcEl.removeAttribute('data-m63goalrepair'); } } catch (eGc) {}
          /* 간단 모드: 철거 버튼만 있는 컨텍스트 바는 숨김 */
          var cb = document.getElementById('m34CtxBar');
          if (cb && !cb.hidden) {
            var anyVis = false;
            var kids = cb.querySelectorAll('button');
            for (var i = 0; i < kids.length; i++) { if (!kids[i].classList.contains('m44-del-btn')) { anyVis = true; break; } }
            if (!anyVis) cb.hidden = true;
          }
        } catch (e) {}
      }, 140);
    } catch (eInit) {}

    /* ---------------- 12) 공개 API __HA_M63__ ---------------- */
    window.__HA_M63__ = {
      build: M63_BUILD,
      uxMode: function () { return M63.uxMode; },
      setUxMode: m63SetUxMode,
      isSimple: isSimple,
      dockInfo: function () {
        var bar = document.getElementById('m40Easy');
        if (!bar) return { exists: false };
        var btns = bar.querySelectorAll('.m63-btn');
        var out = [];
        for (var i = 0; i < btns.length; i++) out.push({ label: btns[i].querySelector('b') ? btns[i].querySelector('b').textContent : '', act: btns[i].getAttribute('data-m40'), visible: !!(bar.offsetWidth && bar.offsetHeight) && !bar.hidden, rect: (function () { var r = btns[i].getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)]; })() });
        var tabs = document.querySelectorAll('.mode-tabs .mode-btn');
        var tabsVis = 0; for (var t = 0; t < tabs.length; t++) { var cs = getComputedStyle(tabs[t]); if (cs.display !== 'none' && cs.visibility !== 'hidden' && tabs[t].getBoundingClientRect().width > 1) tabsVis++; }
        var strip = document.getElementById('toolStrip'); var stripVis = !!(strip && getComputedStyle(strip).display !== 'none' && strip.getBoundingClientRect().height > 1);
        return { exists: true, hidden: !!bar.hidden, buttons: out, count: btns.length, modeTabsVisible: tabsVis, toolStripVisible: stripVis, text: (bar.innerText || '').replace(/\s+/g, ' ').trim() };
      },
      moreMenu: function () {
        var mm = document.getElementById('m63MoreMenu');
        if (!mm) return { exists: false };
        var items = []; var its = mm.querySelectorAll('.m63-mm-item');
        for (var i = 0; i < its.length; i++) items.push({ text: (its[i].textContent || '').replace(/\s+/g, ' ').trim(), act: its[i].getAttribute('data-m63') || ('m40:' + (its[i].getAttribute('data-m40') || '')) });
        return { exists: true, open: !mm.hidden, items: items, rect: (function () { var r = mm.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)]; })() };
      },
      openMore: m63OpenMore, closeMore: m63CloseMore,
      blueprint: function (f) { return JSON.parse(JSON.stringify(M63_BLUEPRINTS[f === undefined ? floorNow() : f] || [])); },
      blueprints: function () { return JSON.parse(JSON.stringify(M63_BLUEPRINTS)); },
      slots: function (force) { return m63ActiveSlots(!!force).map(function (s) { return JSON.parse(JSON.stringify(s)); }); },
      slotCount: function () { return m63ActiveSlots().length; },
      slotAt: function (tx, ty) { var s = m63SlotByTile(tx, ty); return s ? JSON.parse(JSON.stringify(s)) : null; },
      pillRects: function () { return JSON.parse(JSON.stringify(M63.pillRects || [])); },
      openSlotCard: m63OpenSlotCard,
      previewSlot: m63PreviewSlot,
      confirmPreview: m63ConfirmPreview,
      cancelPreview: m63CancelPreview,
      flushPreview: m63FlushPreview,
      tapGuard: function () { return JSON.parse(JSON.stringify(m661TapGuard)); },
      tapGuardArm: m661GuardArm,
      previewState: function () { return M63.preview ? JSON.parse(JSON.stringify(M63.preview)) : null; },
      quoteKindAt: function (kind, rect) { return JSON.parse(JSON.stringify(m63QuoteKindAt(kind, rect) || { ok: false })); },
      buildKindAt: m63BuildKindAt,
      buildCorridorAt: m63BuildCorridorAt,
      openFacilityChooser: m63OpenFacilityChooser,
      openFacilityConfirm: m63OpenFacilityConfirm,
      openRepairModal: m63OpenRepairModal,
      repairInfo: m63RepairInfo,
      instantRepair: m63InstantRepair,
      hireThenRepair: m63HireThenRepair,
      brokenAll: function (zoneId) { return m63BrokenAll(zoneId || null).map(function (it) { return { uid: it.uid, itemId: it.itemId, x: it.x, y: it.y, floorId: (it.floorId | 0) || 0, state: it.state }; }); },
      needsCorridorFirst: m63NeedsCorridorFirst,
      corridorFirstQuote: function () { var cf = m63CorridorFirstQuote(); return cf ? JSON.parse(JSON.stringify({ rect: cf.rect, total: cf.q.total, floorCost: cf.q.floorCost, wallCost: cf.q.wallCost, doorCost: cf.q.doorCost, label: cf.label })) : null; },
      openCorridorFirst: m63OpenCorridorFirst,
      onRoomButton: m63OnRoomButton,
      reviewCardBlocked: m63ReviewCardBlocked,
      hideReviewCard: m63HideReviewCard,
      syncGymUnlock: m63SyncGymUnlock,
      gymOpen: m63GymOpen,
      corridorExtList: function () { return JSON.parse(JSON.stringify(m63CorridorExtList())); },
      diagnose: m63Diagnose,
      recover: m63Recover,
      rescueState: m63RescueState,
      checkRescue: m63MaybeRescue,
      openRescue: m63OpenRescueModal,
      applyRescue: m63ApplyRescue,
      barAudit: m63BarAudit,
      ratingInfo: m63RatingInfo,
      openRatingGuide: m63OpenRatingGuide,
      openInspect: m63OpenInspectPanel,
      tidyBars: m63TidyBars,
      visualBlock: window.__HA_M63_VIS_BLOCK__,
      toast: toast63,
      lastBlock: function () { return M63.lastBlock ? JSON.parse(JSON.stringify(M63.lastBlock)) : null; },
      brokenGuardState: function () { return { brokenSince: M63.brokenSince || 0, autoRepairHires: stat.autoRepairHires || 0 }; },
      segWallCross: m63SegWallCross,
      stats: function () { return JSON.parse(JSON.stringify(stat)); },
      _setStat: function (k, v) { stat[k] = v; }
    };
    try { window.__HA_M63_DRAW__ = { overlay: m63DrawOverlay }; } catch (eD) {}
    try { window.__HA_M63_FLUSH__ = m63FlushPreview; } catch (eFl) {}
    /* M6.6.1 [GPT #573 P1-2] — 호텔 전환(불러오기·새 호텔) 시에도 미리보기·고스트 즉시 취소 */
    (function () {
      try {
        if (typeof loadState === 'function') { var __m661LS = loadState; loadState = function () { try { m63FlushPreview('hotel'); } catch (e0) {} var r = __m661LS.apply(this, arguments); try { m63FlushPreview('hotel'); } catch (e1) {} return r; }; }
      } catch (eLS) {}
      try {
        if (typeof newGoshiwonGame === 'function') { var __m661NG = newGoshiwonGame; newGoshiwonGame = function () { try { m63FlushPreview('hotel'); } catch (e0) {} var r = __m661NG.apply(this, arguments); try { m63FlushPreview('hotel'); } catch (e1) {} return r; }; }
      } catch (eNG) {}
      try {
        if (typeof newEmptyGame === 'function') { var __m661NE = newEmptyGame; newEmptyGame = function () { try { m63FlushPreview('hotel'); } catch (e0) {} var r = __m661NE.apply(this, arguments); try { m63FlushPreview('hotel'); } catch (e1) {} return r; }; }
      } catch (eNE) {}
    })();
    try { window.__HA_M63_TAP__ = m63OnCanvasTap; } catch (eT) {}
    /* m62 패키지 카드 클릭(신규 모드) → 청사진 방 슬롯에 짓기 */
    window.__HA_M63_CHOOSE_PKG__ = function (key) {
      try {
        if (!isSimple()) return false;
        var slots = m63ActiveSlots();
        for (var i = 0; i < slots.length; i++) {
          var s = slots[i];
          if (s.kind === 'room' && s.state === 'ready' && !s.planned) {
            var q = (window.__HA_M62__ && __HA_M62__.quotePackageAt) ? __HA_M62__.quotePackageAt(key, s.rect) : null;
            if (!q || !q.ok) continue;
            var res = __HA_M62__.buildPackageAt(key, s.rect);
            if (res && res.zone) { toast63('✅ ' + s.label + ' 완성!'); m63AfterSuccess('room', res.zone); return true; }
            return false;
          }
        }
      } catch (e) {}
      return false;
    };
    /* m62 시설 안내 '세트 놓기' 외에 m46 startPreset 으로 바로 짓는 경로도 우리 확정 모달로 통일 */
    try { if (window.__HA_M62__ && __HA_M62__.openSlotCard) { /* noop */ } } catch (eX) {}
  })();
