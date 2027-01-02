
  /* ==================================================================
   * M3.3 · 슬라이드 없는 원터치 툴바 + '전체 가구' 세로 시트 + 터치 가드
   *  - 동명님(2026-12-26 08:26): "지금 게임 메뉴나 아이콘을 누르기위해서 슬라이드를 하면
   *    자꾸 피클 메인메뉴가 나와"
   *  - 하단 툴스트립: 가로 스크롤 0 · 2줄 컴팩트 그리드 (건설 5열×2 = 10개, 구역 4열×2 = 8개,
   *    가구 3열×2 = 인기 4~5개 + 전체 가구, 직원 5열×1, 운영 4열×2)
   *  - 가구 108종: '전체 가구' 카드 → 세로 스크롤 시트(#itemSheetBg) · 카테고리 칩 줄바꿈
   *  - 터치/오버스크롤 이벤트가 호스트(WebView·피클 앱)로 새지 않도록 stopPropagation +
   *    가로 스와이프 기본동작 차단 (세로 스크롤 패널 안에서만 세로 이동 허용)
   * ================================================================== */
  const M33_POPULAR_ITEMS = ['bed_001', 'bed_007', 'LOB01', 'LOB06', 'room_009'];
  const M33_STAFF_SHORT = { reception: '프런트', cleaner: '청소', builder: '인부', repair: '수리공', server: '서버' };
  let m33SheetOpenFlag = false;

  function m33SheetCats() {
    return [['all', '전체'], ['bed', '침대'], ['room', '객실'], ['lobby', '로비'], ['restaurant', '레스토랑'], ['bar', '바'], ['spa', '스파'], ['gym', '헬스장'], ['pool', '수영장'], ['dance', '댄스'], ['common', '공용'], ['monthly', '월간']];
  }
  function m33RenderSheet() {
    const chips = document.getElementById('itemSheetChips');
    const grid = document.getElementById('itemSheetGrid');
    if (chips) {
      chips.innerHTML = m33SheetCats().map(function (c) {
        return '<button class="chip' + (itemFilter === c[0] ? ' active' : '') + '" data-filter="' + c[0] + '" type="button">' + esc(c[1]) + '</button>';
      }).join('');
    }
    const items = CATALOG.filter(function (d) { return itemFilter === 'all' || d.categoryId === itemFilter; });
    if (grid) {
      grid.innerHTML = items.map(function (d) {
        const locked = (d.unlockStage > cityStage()) || (typeof m34ItemLocked === 'function' && m34ItemLocked(d));
        const sel = tool === 'item:' + d.id;
        const costTxt = (typeof m34SheetCost === 'function') ? m34SheetCost(d) : (d.price.toLocaleString() + '원 · ★' + d.tier);
        const metaTxt = (typeof m34SheetMeta === 'function') ? m34SheetMeta(d, locked) : (locked ? '🔒 ' + d.unlockStage + '단계 해금' : fpSizeLabel(d) + ' · ' + d.unlockStage + '단계');
        return '<button class="sheet-card' + (sel ? ' active' : '') + (locked ? ' locked' : '') + '" data-tool="item:' + esc(d.id) + '" type="button">' +
          '<span class="sc-emoji">' + d.emoji + '</span>' +
          '<span class="sc-name">' + esc(d.name) + '</span>' +
          '<span class="sc-cost">' + costTxt + '</span>' +
          '<span class="sc-meta">' + metaTxt + '</span></button>';
      }).join('');
    }
    const title = document.getElementById('itemSheetTitle');
    if (title) title.textContent = '🛋️ 전체 가구 ' + items.length + '종';
  }
  function m33OpenSheet() {
    const bg = document.getElementById('itemSheetBg');
    if (!bg) return;
    m33RenderSheet();
    bg.hidden = false;
    if (bg.classList) bg.classList.add('show');
    m33SheetOpenFlag = true;
    const g = document.getElementById('itemSheetGrid');
    if (g) { try { g.scrollTop = 0; } catch (eS33) {} }
    try { AudioFX.play('tap'); } catch (eA33) {}
  }
  function m33CloseSheet() {
    const bg = document.getElementById('itemSheetBg');
    m33SheetOpenFlag = false;
    if (bg) { if (bg.classList) bg.classList.remove('show'); bg.hidden = true; }
  }
  function m33SheetIsOpen() { return m33SheetOpenFlag; }

  (function m33BindSheet() {
    const bg = document.getElementById('itemSheetBg');
    if (!bg || !bg.addEventListener) return;
    bg.addEventListener('click', function (e) {
      const t = e && e.target;
      if (!t || !t.closest) return;
      if (t.closest('#itemSheetClose')) { m33CloseSheet(); return; }
      const chip = t.closest('.chip');
      if (chip && chip.dataset && chip.dataset.filter) { itemFilter = chip.dataset.filter; m33RenderSheet(); return; }
      const card = t.closest('.sheet-card');
      if (card && card.dataset && card.dataset.tool) {
        const id = card.dataset.tool;
        handleToolClick(id);
        if (tool === id) m33CloseSheet();
        return;
      }
      if (t === bg) m33CloseSheet();
    });
  })();

  /* ---------------- M3.3 · 터치 가드 ----------------
   * 1) 도크·캔버스·상단바·시트·모달에서 시작된 touch 이벤트는 호스트(WebView JS)로 전파하지 않는다.
   * 2) 페이지 기본 스크롤/핀치/풀투리프레시를 document 단계에서 막고,
   *    세로 스크롤 패널(.sheet-grid · .modal-body · .inspect-panel · 진단카드) 안에서만
   *    세로 이동을 허용한다 (패널 안 가로 스와이프도 차단).
   * 3) 캔버스 팬/핀치/구역 칠하기는 pointer 이벤트(touch-action: none)라 영향 없음. */
  (function m33InstallTouchGuard() {
    try {
      if (typeof document === 'undefined' || !document.addEventListener) return;
      const stop = function (e) { try { if (e && e.stopPropagation) e.stopPropagation(); } catch (e0) {} };
      const types = ['touchstart', 'touchmove', 'touchend', 'touchcancel'];
      let nodes = [];
      try {
        if (document.querySelectorAll) {
          nodes = Array.prototype.slice.call(document.querySelectorAll('.topbar, #viewport, .dock, .side-tools, #inspectPanel, #modalBg, #itemSheetBg, #guidePill, #hireHint, #haDiagBadge, #haDiagModal'));
        }
      } catch (eQ) {}
      for (let i = 0; i < nodes.length; i++) {
        for (let k = 0; k < types.length; k++) nodes[i].addEventListener(types[k], stop, { passive: true });
      }
      let t0 = null;
      document.addEventListener('touchstart', function (e) {
        stop(e);
        try { t0 = (e && e.touches && e.touches.length === 1) ? { x: e.touches[0].clientX, y: e.touches[0].clientY } : null; } catch (e1) {}
      }, { passive: true, capture: true });
      document.addEventListener('touchmove', function (e) {
        stop(e);
        try {
          if (!e) return;
          if (e.touches && e.touches.length > 1) { if (e.cancelable) e.preventDefault(); return; }
          const tg = e.target;
          /* M6.7.9 — 타이틀 카드(.m34-intro-card) · 호텔 목록(.m34-slot-list) · 월간 선물 · 업데이트 소식 · 출석/랭킹 모달 본문도 세로 스크롤 허용 · M6.7.13 아이콘·화면 설명서(.m6713-body) */
          const scrollable = (tg && tg.closest) ? tg.closest('.sheet-grid, .modal-body, .inspect-panel, .ha-diag-card, #haDiagText, .m34-intro-card, .m34-slot-list, .m34-monthly-body, .m673-list, .m674a-body, .m674-body, .m6713-body') : null;
          if (!scrollable) { if (e.cancelable) e.preventDefault(); return; }
          if (t0 && e.touches && e.touches.length === 1) {
            const dx = Math.abs(e.touches[0].clientX - t0.x);
            const dy = Math.abs(e.touches[0].clientY - t0.y);
            if (dx > dy * 1.15 && dx > 6) { if (e.cancelable) e.preventDefault(); }
          }
        } catch (e2) {}
      }, { passive: false, capture: true });
      document.addEventListener('touchend', function (e) { stop(e); t0 = null; }, { passive: true, capture: true });
      document.addEventListener('touchcancel', function (e) { stop(e); t0 = null; }, { passive: true, capture: true });
    } catch (eG) {}
  })();

  try {
    window.__HA_M33__ = {
      popular: M33_POPULAR_ITEMS.slice(),
      staffShort: M33_STAFF_SHORT,
      openSheet: m33OpenSheet,
      closeSheet: m33CloseSheet,
      sheetOpen: m33SheetIsOpen,
      renderSheet: m33RenderSheet
    };
  } catch (e33) {}
