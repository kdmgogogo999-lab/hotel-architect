
  /* =========================================================================
   * M6.7.10 — 「나홀로 호텔 키우기」
   *   ① P0 · 1F~5F 전 층 땅 확장 안전화 — expandLand 를 층 인식(전 층 동시 확장·동시 이동)으로 교체
   *      (기존 M1 expandLand 는 보고 있는 층 타일 1개만 바꾸고 G.cols/G.rows 전역을 바꿔
   *       나머지 층 타일 길이와 어긋나 저장이 깨지고 → m64 자동 복도가 옛 좌표로 복도를 되돌려 놓았다)
   *   ② 🔎 정보 카드(m6710Info) — 눌러도 아무 정보가 없던 곳에 짧고 결론형인 크림/우드 톤 카드
   *      · 상단 HUD 칩(📅 날짜 · 💰 코인 · 🏨 투숙객) 탭 → 지금 수치 + 출처 한 줄
   *      · 출석판의 지난/다음 날 칸 탭 → 그 날 보상·가능 시점 안내
   *      · ⚠ 경고 구역 탭 → 왜 경고인지 + 어떻게 고치는지(원클릭 복구 버튼)
   *      · 빈 잔디 탭 → 여기가 비어 있다는 안내 + 다음 행동 한 줄
   *      · 타이틀 로고 · 호텔 카드 탭 → 버전/호텔 요약
   *   · 카드는 탭했을 때만 열리고 ✕ · 바깥 탭 · 8초 뒤 자동으로 닫힌다(화면에 잔류 금지)
   *   · 기존 기능·밸런스·경제·출석/랭킹/투표 흐름 무변경 · 새 저장 키 0
   * ========================================================================= */
  (function () {
    'use strict';
    if (typeof window === 'undefined' || typeof document === 'undefined') return;
    var B = 'M6.7.14';
    var M = window.__HA_M6710__ = window.__HA_M6710__ || {};
    M.build = B;
    M.stats = M.stats || { expands: 0, shiftAll: 0, normFix: 0, cards: 0, closedX: 0, closedDim: 0, closedAuto: 0, taps: { day: 0, money: 0, guest: 0, att: 0, warn: 0, grass: 0, slot: 0, logo: 0 }, errors: 0 };
    var ST = M.stats;

    function nowMs() { try { return performance.now(); } catch (e) { return Date.now(); } }
    function num(n) { try { return Math.round(Number(n) || 0).toLocaleString(); } catch (e) { return String(Math.round(Number(n) || 0)); } }
    function esc71(v) { try { return (typeof esc === 'function') ? esc(v) : String(v === null || v === undefined ? '' : v); } catch (e) { return String(v); } }

    /* ======================================================================
     * 1) 전 층 땅 확장 (M1 expandLand 교체)
     * ==================================================================== */
    function m6710Grass() { return { floor: 'grass', wall: false, door: false, pf: false, pw: false, pd: false }; }
    function m6710Road() { return { floor: 'road', wall: false, door: false, pf: false, pw: false, pd: false }; }
    function m6710Floors() {
      try {
        var A = window.__HA_M61__;
        if (A && typeof A.ready === 'function' && A.ready() && A.__M && A.__M.floors && A.__M.floors.length) return A.__M;
      } catch (e) {}
      return null;
    }
    function m6710Ctx() { try { var A = window.__HA_M61__; return (A && typeof A.ctx === 'function') ? (A.ctx() | 0) : 0; } catch (e) { return 0; } }

    /* 구버전(v6.7.9-) 위층 단독 확장으로 층마다 타일 크기가 어긋난 세이브 복구 — 가장 큰 크기에 맞춰 빈 잔디로 채운다(기존 타일·구역·가구 보존) */
    function m6710NormalizeFloors() {
      var MM = m6710Floors(); if (!MM) return { fixed: false };
      var maxC = G.cols | 0, maxR = G.rows | 0, f, y;
      for (f = 0; f < MM.floors.length; f++) {
        var fl = MM.floors[f]; if (!fl || !fl.tiles || !fl.tiles.length) continue;
        if (fl.tiles.length > maxR) maxR = fl.tiles.length;
        for (y = 0; y < fl.tiles.length; y++) { var rw = fl.tiles[y]; if (rw && rw.length > maxC) maxC = rw.length; }
      }
      if (maxC === (G.cols | 0) && maxR === (G.rows | 0)) {
        var okAll = true;
        for (f = 0; f < MM.floors.length && okAll; f++) {
          var fl0 = MM.floors[f]; if (!fl0 || !fl0.tiles) continue;
          if (fl0.tiles.length !== maxR) { okAll = false; break; }
          for (y = 0; y < fl0.tiles.length; y++) { if (!fl0.tiles[y] || fl0.tiles[y].length !== maxC) { okAll = false; break; } }
        }
        if (okAll) return { fixed: false };
      }
      var padded = 0;
      for (f = 0; f < MM.floors.length; f++) {
        var fl2 = MM.floors[f]; if (!fl2 || !fl2.tiles) continue;
        for (y = 0; y < maxR; y++) {
          if (!fl2.tiles[y]) { fl2.tiles[y] = []; }
          var row = fl2.tiles[y];
          while (row.length < maxC) { row.push(m6710Grass()); padded++; }
        }
      }
      G.cols = maxC; G.rows = maxR;
      try { window.__HA_M61__.useFloor(m6710Ctx()); } catch (e1) {}
      try { reindexZones(); } catch (e2) {}
      try { reindexInstances(); } catch (e3) {}
      try { bumpTopology(); } catch (e4) {}
      ST.normFix++;
      return { fixed: true, cols: maxC, rows: maxR, padded: padded };
    }

    /* 서·북 확장: 모든 층의 구역·가구 + 모든 손님·직원(+경로) + 입구를 같은 만큼 민다 */
    function m6710ShiftAll(dx, dy) {
      var MM = m6710Floors(); if (!MM) return false;
      var f, i;
      for (f = 0; f < MM.floors.length; f++) {
        var fl = MM.floors[f]; if (!fl) continue;
        var insts = fl.instances || [];
        for (i = 0; i < insts.length; i++) { var it = insts[i]; if (!it) continue; it.x += dx; it.y += dy; }
        var zs = fl.zones || [];
        for (i = 0; i < zs.length; i++) {
          var z = zs[i]; if (!z) continue;
          z.x1 += dx; z.x2 += dx; z.y1 += dy; z.y2 += dy;
          z.cells = [];
          for (var yy = z.y1; yy <= z.y2; yy++) for (var xx = z.x1; xx <= z.x2; xx++) z.cells.push([xx, yy]);
        }
      }
      try { for (i = 0; i < G.guests.length; i++) { var g = G.guests[i]; if (!g) continue; g.x += dx; g.y += dy; if (g.path) for (var p = 0; p < g.path.length; p++) { g.path[p].x += dx; g.path[p].y += dy; } } } catch (e1) {}
      try { for (i = 0; i < G.staff.length; i++) { var s = G.staff[i]; if (!s) continue; s.x += dx; s.y += dy; if (s.path) for (var p2 = 0; p2 < s.path.length; p2++) { s.path[p2].x += dx; s.path[p2].y += dy; } } } catch (e2) {}
      try { G.entry.x += dx; G.entry.y += dy; } catch (e3) {}
      ST.shiftAll++;
      return true;
    }

    function m6710Expand(dir) {
      var step = 6;
      var cost = expandCost(G.expandCount);
      if (G.cash < cost) { toast('코인이 부족해요 (' + cost.toLocaleString() + '원)'); return false; }
      var MM = m6710Floors();
      if (!MM) { if (typeof __m6710PrevExpandLand === 'function') return __m6710PrevExpandLand.apply(this, arguments); return false; }
      try { m6710NormalizeFloors(); } catch (e0) {}
      var cols = G.cols | 0, rows = G.rows | 0;
      var floors = MM.floors, f, y, x, i;
      for (f = 0; f < floors.length; f++) {
        var fl = floors[f]; if (!fl || !fl.tiles) continue;
        for (y = 0; y < rows; y++) { var rw = fl.tiles[y]; if (!rw) rw = fl.tiles[y] = []; while (rw.length < cols) rw.push(m6710Grass()); }
      }
      if (dir === 'east') {
        for (f = 0; f < floors.length; f++) {
          var flE = floors[f]; if (!flE || !flE.tiles) continue;
          for (y = 0; y < rows; y++) for (i = 0; i < step; i++) flE.tiles[y].push((f === 0 && y === rows - 1) ? m6710Road() : m6710Grass());
        }
        G.cols = cols + step;
      } else if (dir === 'west') {
        for (f = 0; f < floors.length; f++) {
          var flW = floors[f]; if (!flW || !flW.tiles) continue;
          for (y = 0; y < rows; y++) {
            var addW = []; for (i = 0; i < step; i++) addW.push((f === 0 && y === rows - 1) ? m6710Road() : m6710Grass());
            flW.tiles[y] = addW.concat(flW.tiles[y]);
          }
        }
        G.cols = cols + step;
        m6710ShiftAll(step, 0);
      } else if (dir === 'north') {
        for (f = 0; f < floors.length; f++) {
          var flN = floors[f]; if (!flN || !flN.tiles) continue;
          var addRows = [];
          for (var k = 0; k < step; k++) { var rowN = []; for (x = 0; x < cols; x++) rowN.push(m6710Grass()); addRows.push(rowN); }
          flN.tiles = addRows.concat(flN.tiles);
        }
        G.rows = rows + step;
        m6710ShiftAll(0, step);
      } else return false;
      G.cash -= cost; G.expandCount++; G.daily.capex += cost;
      try { window.__HA_M61__.useFloor(m6710Ctx()); } catch (eF) {}      /* G.tiles/zones/instances 별칭 재연결 (북쪽 확장은 배열 교체) */
      try { reindexZones(); } catch (e1) {}
      try { reindexInstances(); } catch (e2) {}
      try { bumpTopology(); } catch (e3) {}
      try { if (window.__HA_M61__ && window.__HA_M61__.refreshAll) window.__HA_M61__.refreshAll(); } catch (e4) {}
      try { if (window.__HA_M63__ && window.__HA_M63__.slots) window.__HA_M63__.slots(true); } catch (e5) {}
      try { if (window.__HA_M64__ && window.__HA_M64__.ensureTopCorridors) window.__HA_M64__.ensureTopCorridors(); } catch (e6) {}
      try { saveState(true); } catch (e7) {}
      try { updateHud(); } catch (e8) {}
      ST.expands++;
      return true;
    }
    var __m6710PrevExpandLand = (typeof expandLand === 'function') ? expandLand : null;
    try { expandLand = function (dir) { return m6710Expand(dir); }; } catch (eEX) {}

    /* ======================================================================
     * 2) 정보 카드 (크림/우드 톤 · 결론형 한 줄)
     * ==================================================================== */
    var CARD = { open: false, id: null, title: '', lines: [], acts: [], openedAt: 0, timer: null };
    var WRAP_ID = 'm6710InfoWrap', CARD_ID = 'm6710InfoCard', STYLE_ID = 'm6710Style';

    function injectStyle71() {
      try {
        if (document.getElementById(STYLE_ID)) return;
        var st = document.createElement('style'); st.id = STYLE_ID;
        st.textContent =
          '#m6710InfoWrap{position:fixed;left:0;right:0;top:0;bottom:0;z-index:9000;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;padding:0 10px 88px;box-sizing:border-box;pointer-events:none;}' +
          '#m6710InfoWrap[hidden]{display:none!important;}' +
          '#m6710InfoDim{position:absolute;left:0;right:0;top:0;bottom:0;background:transparent;pointer-events:auto;}' +
          '#m6710InfoCard{position:relative;width:100%;max-width:366px;background:linear-gradient(180deg,#fffdf6,#fff4dd);border:1.6px solid #e6c48a;border-radius:18px;box-shadow:0 10px 26px rgba(90,60,20,.32), inset 0 1px 0 #fff;padding:10px 12px 11px;box-sizing:border-box;pointer-events:auto;animation:m6710Pop .16s ease-out both;font-family:Pretendard,"Noto Sans KR",sans-serif;}' +
          '@keyframes m6710Pop{from{opacity:0;transform:translateY(8px) scale(.985);}to{opacity:1;transform:none;}}' +
          '#m6710InfoCard .m6710i-head{display:flex;align-items:center;gap:7px;margin-bottom:5px;}' +
          '#m6710InfoCard .m6710i-ico{font-size:20px;line-height:1;flex:0 0 auto;}' +
          '#m6710InfoCard .m6710i-ttl{flex:1;min-width:0;font-size:14px;font-weight:900;color:#4a3218;line-height:1.25;}' +
          '#m6710InfoCard .m6710i-x{flex:0 0 auto;width:32px;height:32px;border:1.4px solid #e4cfa4;border-radius:999px;background:#fffaf0;color:#8a6a40;font-size:14px;font-weight:900;cursor:pointer;line-height:1;}' +
          '#m6710InfoCard .m6710i-line{display:flex;gap:6px;font-size:12px;font-weight:700;color:#5a4326;line-height:1.4;padding:2px 0;word-break:keep-all;}' +
          '#m6710InfoCard .m6710i-line b{color:#3a2410;font-weight:900;}' +
          '#m6710InfoCard .m6710i-line .m6710i-dot{flex:0 0 auto;color:#c98a2a;font-weight:900;}' +
          '#m6710InfoCard .m6710i-acts{display:flex;gap:6px;margin-top:8px;flex-wrap:wrap;}' +
          '#m6710InfoCard .m6710i-act{flex:1 1 40%;min-height:40px;border:1.4px solid #e0a23c;border-radius:12px;background:#fff4d9;color:#6b4713;font-size:12.5px;font-weight:900;cursor:pointer;padding:6px 8px;}' +
          '#m6710InfoCard .m6710i-act.pri{background:linear-gradient(180deg,#ffd889,#ffbe52);border-color:#e0a23c;color:#5a3a10;box-shadow:0 2px 0 #d59a33;}' +
          '@media (max-height:520px){#m6710InfoWrap{padding-bottom:74px;}#m6710InfoCard .m6710i-line{font-size:11px;}}';
        (document.head || document.documentElement).appendChild(st);
      } catch (e) {}
    }
    function ensureCardDom() {
      injectStyle71();
      var w = document.getElementById(WRAP_ID);
      if (w) return w;
      w = document.createElement('div'); w.id = WRAP_ID; w.hidden = true;
      w.innerHTML = '<div id="m6710InfoDim"></div><div id="' + CARD_ID + '" role="dialog" aria-label="정보 카드">' +
        '<div class="m6710i-head"><span class="m6710i-ico" id="m6710InfoIco"></span><span class="m6710i-ttl" id="m6710InfoTtl"></span><button type="button" class="m6710i-x" id="m6710InfoX" aria-label="정보 카드 닫기">✕</button></div>' +
        '<div id="m6710InfoLines"></div><div class="m6710i-acts" id="m6710InfoActs"></div></div>';
      (document.body || document.documentElement).appendChild(w);
      var x = document.getElementById('m6710InfoX'); if (x) x.addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {} closeInfo('x'); });
      var d = document.getElementById('m6710InfoDim'); if (d) d.addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {} closeInfo('dim'); });
      var acts = document.getElementById('m6710InfoActs');
      if (acts) acts.addEventListener('click', function (ev) {
        var t = ev && ev.target; if (!t || !t.closest) return;
        var b = t.closest('[data-m6710act]'); if (!b) return;
        try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {}
        var a = b.getAttribute('data-m6710act'); var zid = b.getAttribute('data-m6710zone') || null;
        closeInfo('act');
        runAct(a, zid);
      });
      return w;
    }
    function runAct(a, zid) {
      try {
        if (a === 'autodoor' || a === 'repair' || a === 'focus' || a === 'clean') { if (window.__HA_M63__ && window.__HA_M63__.recover) window.__HA_M63__.recover(a, { zoneId: zid || null }); return true; }
        if (a === 'openRoom') { try { var rb = document.querySelector('#m63Dock .m63-b-room') || document.querySelector('#m40Easy [data-m40="room"]'); if (rb) rb.click(); } catch (e1) {} return true; }
        if (a === 'openFac') { try { var fb = document.querySelector('#m63Dock .m63-b-fac') || document.querySelector('#m40Easy [data-m40="fac"]'); if (fb) fb.click(); } catch (e2) {} return true; }
        if (a === 'openStaff') { try { var sb = document.querySelector('#m63Dock .m63-b-staff') || document.querySelector('#m40Easy [data-m40="staff"]'); if (sb) sb.click(); } catch (e3) {} return true; }
        if (a === 'openInspect') { try { if (window.__HA_M63__ && window.__HA_M63__.openInspect) window.__HA_M63__.openInspect(); } catch (e4) {} return true; }
        if (a === 'rating') { try { if (window.__HA_M63__ && window.__HA_M63__.openRatingGuide) window.__HA_M63__.openRatingGuide(); } catch (e5) {} return true; }
        if (a === 'openCell' && zid) { try { if (window.__HA_M674_ATT__ && window.__HA_M674_ATT__.open) window.__HA_M674_ATT__.open('card'); } catch (e6) {} return true; }
      } catch (e) { ST.errors++; }
      return false;
    }
    function closeInfo(by) {
      try {
        if (CARD.timer) { clearTimeout(CARD.timer); CARD.timer = null; }
        var w = document.getElementById(WRAP_ID); if (w) w.hidden = true;
        if (CARD.open) { if (by === 'x') ST.closedX++; else if (by === 'dim') ST.closedDim++; else if (by === 'auto') ST.closedAuto++; }
        CARD.open = false; CARD.id = null;
      } catch (e) { ST.errors++; }
      return true;
    }
    function showInfo(id, spec) {
      try {
        spec = spec || {};
        var w = ensureCardDom();
        var ico = document.getElementById('m6710InfoIco'), ttl = document.getElementById('m6710InfoTtl'), lines = document.getElementById('m6710InfoLines'), acts = document.getElementById('m6710InfoActs');
        if (!w || !ttl || !lines) return false;
        ico.textContent = spec.icon || 'ℹ️';
        ttl.textContent = spec.title || '';
        var lh = '';
        var arr = spec.lines || [];
        for (var i = 0; i < arr.length; i++) lh += '<div class="m6710i-line"><span class="m6710i-dot">·</span><span>' + arr[i] + '</span></div>';
        lines.innerHTML = lh;
        var ah = '';
        var ac = spec.acts || [];
        for (var j = 0; j < ac.length; j++) ah += '<button type="button" class="m6710i-act' + (ac[j].pri ? ' pri' : '') + '" data-m6710act="' + esc71(ac[j].act || '') + '"' + (ac[j].zone ? ' data-m6710zone="' + esc71(ac[j].zone) + '"' : '') + '>' + esc71(ac[j].label || '') + '</button>';
        acts.innerHTML = ah;
        acts.style.display = ah ? 'flex' : 'none';
        w.hidden = false;
        CARD.open = true; CARD.id = id || ''; CARD.title = spec.title || ''; CARD.lines = (spec.lines || []).slice(); CARD.acts = (spec.acts || []).slice(); CARD.openedAt = nowMs();
        if (CARD.timer) clearTimeout(CARD.timer);
        CARD.timer = setTimeout(function () { try { closeInfo('auto'); } catch (e) {} }, spec.stay || 8000);
        ST.cards++;
        return true;
      } catch (e) { ST.errors++; return false; }
    }
    function cardState() {
      var w = document.getElementById(WRAP_ID);
      var c = document.getElementById(CARD_ID);
      var r = c ? c.getBoundingClientRect() : null;
      return { open: !!(CARD.open && w && !w.hidden), id: CARD.id, title: CARD.title, lines: CARD.lines.slice(), acts: CARD.acts.map(function (a) { return a.label; }), rect: r ? [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)] : null, vw: innerWidth, vh: innerHeight };
    }

    /* ======================================================================
     * 3) HUD 칩 정보 (📅 날짜 · 💰 코인 · 🏨 투숙객)
     * ==================================================================== */
    function timeStr71() {
      try { var frac = (G.gameTime % DAY_SECONDS) / DAY_SECONDS; var h24 = (frac * 24 + 8.5) % 24; var hh = Math.floor(h24), mm = Math.floor((h24 - hh) * 60); return (hh < 10 ? '0' : '') + hh + ':' + (mm < 10 ? '0' : '') + mm; } catch (e) { return '--:--'; }
    }
    function chipDay() {
      ST.taps.day++;
      var frac = (G.gameTime % DAY_SECONDS) / DAY_SECONDS; var h24 = (frac * 24 + 8.5) % 24;
      var left = Math.max(0, Math.ceil((1 - frac) * DAY_SECONDS));
      showInfo('day', { icon: '📅', title: G.day + '일차 · ' + timeStr71(),
        lines: [
          '게임 시계는 <b>' + Math.floor(h24) + '시 ' + Math.floor((h24 % 1) * 60) + '분</b> — 하루는 <b>120초</b>(1배속 2분)예요.',
          '자정이 지나면 오늘 매출·지출 정산이 열려요. <b>다음 정산까지 ' + left + '초</b>.',
          '밤에는 손님이 줄어요. 지금은 ' + (h24 >= 6 && h24 < 18 ? '낮' : (h24 >= 18 && h24 < 21 ? '저녁' : '밤')) + ' 시간대예요.'
        ] });
    }
    function chipMoney() {
      ST.taps.money++;
      var d = G.daily || {}; var rev = d.rev || {};
      var revToday = 0; for (var k in rev) revToday += (rev[k] || 0);
      /* M6.7.11 [뮤즈 #676 P2] — 오늘 매출 합계와 세부 항목 합이 딱 맞도록 차액을 '기타 시설/보너스'로 표기 */
      var totalShown = Math.round(revToday);
      var pRoom = Math.round(rev.room || 0), pRest = Math.round(rev.restaurant || 0), pBar = Math.round(rev.bar || 0), pSpa = Math.round(rev.spa || 0), pGym = Math.round(rev.gym || 0);
      var pEtc = totalShown - (pRoom + pRest + pBar + pSpa + pGym);
      var revParts = '객실 ' + num(pRoom) + ' · 식당 ' + num(pRest) + ' · 바 ' + num(pBar) + ' · 스파 ' + num(pSpa) + ' · 헬스 ' + num(pGym) + (pEtc !== 0 ? ' · 기타 시설/보너스 ' + num(pEtc) : '');
      var lines = [];
      lines.push('지금 <b>' + num(G.cash) + '원</b> — 오늘 매출 <b>' + num(totalShown) + '원</b> (' + revParts + ').');
      lines.push('오늘 공사·확장 지출 <b>' + num(d.capex) + '원</b>' + (d.refunds ? (' · 환급 ' + num(d.refunds) + '원') : '') + '.');
      var lr = G.lastReport;
      if (lr && lr.day) lines.push('어제(' + lr.day + '일차) 정산: 매출 ' + num(lr.revTotal) + '원 − 인건비·유지비 ' + num(lr.expTotal) + '원 = <b>순이익 ' + num(lr.net) + '원</b>.');
      else lines.push('아직 정산 전이에요 — 첫 자정이 지나면 정산이 열려요.');
      showInfo('money', { icon: '💰', title: '보유 코인 ' + num(G.cash) + '원', lines: lines });
    }
    function chipGuest() {
      ST.taps.guest++;
      var validRooms = 0, inRoom = 0, toRoom = 0, svc = 0, wait = 0;
      try {
        for (var i = 0; i < G.zones.length; i++) if (G.zones[i] && G.zones[i].type === 'room' && G.zones[i].status === 'valid') validRooms++;
        for (var j = 0; j < G.guests.length; j++) {
          var g = G.guests[j]; if (!g) continue;
          if (g.m53cut || String(g.id).indexOf('c53_') === 0) continue;
          if (g.state === 'inRoom') inRoom++;
          else if (g.state === 'toRoom') toRoom++;
          else if (g.state === 'toService' || g.state === 'using' || g.state === 'waitServe' || g.state === 'm51') svc++;
          else if (g.state === 'toFront' || g.state === 'checkin' || g.state === 'idle') wait++;
        }
      } catch (e) {}
      var pill = document.getElementById('guestPill');
      var hh = null;
      try { if (window.__HA_M65__ && typeof __HA_M65__.hud === 'function') hh = __HA_M65__.hud(); } catch (eH1) {}
      try { if (!hh && window.__HA_M60__ && typeof __HA_M60__.hud === 'function') hh = __HA_M60__.hud(); } catch (eH2) {}
      var roomsN = hh ? (hh.rooms || 0) : 0, opN = hh ? (hh.op || 0) : validRooms;
      var curN = hh ? (typeof hh.totalGuests === 'number' ? hh.totalGuests : (hh.pax || 0)) : inRoom;
      var teamsN = hh ? (hh.teams || 0) : 0;
      var chk = 0; try { chk = Math.max(0, Math.round(Number((G.stats && G.stats.checkins) || 0))); } catch (eCk) {}
      showInfo('guest', { icon: '🏨', title: '객실 ' + roomsN + '/' + opN + ' · 현재 투숙 ' + curN + '명',
        lines: [
          '객실 <b>' + roomsN + '/' + opN + '</b> · 현재 투숙 <b>' + curN + '명</b> / 누적 <b>' + num(chk) + '명</b> · 대기 <b>' + teamsN + '팀</b>.',
          '방으로 가는 중 ' + toRoom + '명 · 시설 이용 ' + svc + '명 · 프런트 대기 ' + wait + '명 · 누적 리뷰 ' + num((G.stats && G.stats.reviewsTotal) || 0) + '개.',
          (opN === 0 ? '아직 객실이 없어요 — [＋ 방]으로 첫 방을 지어 보세요.' : '빈 방이 없으면 손님이 그냥 돌아가요 — 방을 하나 더 지어 보세요.')
        ] });
    }
    document.addEventListener('click', function (ev) {
      try {
        var t = ev && ev.target; if (!t || !t.closest) return;
        var h = t.closest('#dayPill, #moneyPill, #guestPill'); if (!h) return;
        ev.preventDefault(); ev.stopPropagation();
        if (h.id === 'dayPill') chipDay(); else if (h.id === 'moneyPill') chipMoney(); else chipGuest();
      } catch (e) { ST.errors++; }
    }, true);

    /* ======================================================================
     * 4) 출석판 지난/다음 날 칸 탭 → 그 날 보상 안내 (지금 찍을 수 있는 칸은 기존 확인 모달 그대로)
     * ==================================================================== */
    document.addEventListener('click', function (ev) {
      try {
        var t = ev && ev.target; if (!t || !t.closest) return;
        var cell = t.closest('#m674AttInline .m674a-cell[data-m674day], #m674AttModal .m674a-cell[data-m674day]');
        if (!cell) return;
        var A = window.__HA_M674_ATT__; if (!A || typeof A.state !== 'function') return;
        ev.preventDefault(); ev.stopPropagation();
        ST.taps.att++;
        var d = parseInt(cell.getAttribute('data-m674day'), 10) || 0;
        var st = A.state(); var today = (typeof A.today === 'function') ? A.today() : '';
        var done = st.day >= d;
        var lines = [];
        var title = d + '일차 출석 도장';
        if (done) {
          if (d === 7) { lines.push(st.drawReady ? '7일 완주! <b>🎰 랜덤 직원 뽑기</b>가 열려 있어요.' : '7일 완주 보상 — <b>🎰 랜덤 직원 1명</b>을 받았어요.'); }
          else lines.push('<b>+1,000원</b> 보상을 이미 받았어요. ✅');
          lines.push('이번 주 ' + st.week + '주차 · ' + st.day + '/7일 진행 중이에요.');
        } else if (d === st.day + 1 && st.lastStampDate !== today && !st.drawReady) {
          title = d + '일차 · 오늘 찍을 수 있어요';
          lines.push('오늘 도장을 찍으면 <b>' + (d === 7 ? '🎰 랜덤 직원 1명' : '+1,000원') + '</b>을 받아요.');
          lines.push('위의 주황색 칸을 탭하면 확인 창이 열려요.');
        } else if (d === st.day + 1) {
          title = d + '일차 · 내일 열려요';
          lines.push('오늘 도장은 이미 찍었어요. <b>내일</b>부터 ' + d + '일차 도장을 찍을 수 있어요.');
          lines.push('보상: ' + (d === 7 ? '🎰 랜덤 직원 1명 (7일 완주)' : '+1,000원') + '.');
        } else {
          /* M6.7.11 [뮤즈 #676 P2] — 0/7일에서 2일차 칸이 '2일 뒤'로 표시되던 off-by-one 수정 */
          var daysLeft = d - st.day - 1;
          if (daysLeft < 1) daysLeft = 1;
          title = d + '일차 · ' + (daysLeft === 1 ? '내일 열려요' : daysLeft + '일 뒤에 열려요');
          lines.push('하루에 한 칸씩 열려요 — 지금은 ' + st.day + '/7일. ' + (daysLeft === 1 ? '내일' : daysLeft + '일 뒤') + ' 열려요.');
          lines.push('보상: ' + (d === 7 ? '🎰 랜덤 직원 1명 (7일 완주)' : '+1,000원') + ' · 매일 자정 갱신.');
        }
        showInfo('att' + d, { icon: '🎁', title: title, lines: lines });
      } catch (e) { ST.errors++; }
    }, true);

    /* ======================================================================
     * 5) 캔버스 탭 — ⚠ 경고 구역(왜 경고인지 + 어떻게 고치는지) · 빈 잔디 안내
     * ==================================================================== */
    function warnLineFor(code) {
      var m = { no_door: '복도와 이어지는 <b>문</b>이 없어요.', blocked_door: '문 앞이 가구로 <b>막혀</b> 있어요.', missing_furniture: '<b>필수 가구</b>(침대 등)가 없어요.', disconnected: '복도에서 이 구역으로 가는 <b>길이 끊겼어요</b>.' };
      return m[code] || (REASON_LABEL && REASON_LABEL[code]) || code;
    }
    function showWarnCard(z) {
      ST.taps.warn++;
      var rc = z.reasonCodes || [];
      var lines = [];
      for (var i = 0; i < rc.length && i < 3; i++) lines.push(warnLineFor(rc[i]));
      var acts = [];
      var needDoor = rc.indexOf('no_door') !== -1 || rc.indexOf('blocked_door') !== -1 || rc.indexOf('disconnected') !== -1;
      if (needDoor) acts.push({ label: '🚪 문 자동 달기', act: 'autodoor', pri: true });
      acts.push({ label: '📋 점검 패널', act: 'openInspect' });
      lines.push(needDoor ? '고치면: [🚪 문 자동 달기]를 누르면 복도와 이어지는 문을 바로 연결해요.' : '고치면: [📋 점검 패널]에서 빠진 가구를 놓아 주세요.');
      showInfo('warn', { icon: '⚠️', title: '「' + z.name + '」 — 왜 경고가 떴나요?', lines: lines, acts: acts, stay: 12000 });
    }
    function showGrassCard(tt) {
      ST.taps.grass++;
      var hasCorridor = false;
      try { for (var i = 0; i < G.zones.length; i++) if (G.zones[i].type === 'corridor') hasCorridor = true; } catch (e) {}
      var lines = [];
      if (!hasCorridor) lines.push('아직 복도가 없어요 — [＋ 방]을 누르면 <b>중앙 복도</b>부터 놓아요.');
      else lines.push('복도 옆 빈 자리에 [＋ 방]을 누르면 2탭 만에 방이 완성돼요.');
      lines.push('빈 잔디 칸이에요 — 🗺️ [확장]으로 더 넓힐 수도 있어요.');
      showInfo('grass', { icon: '🌱', title: '빈 잔디 (' + tt.x + ', ' + tt.y + ')', lines: lines, acts: [{ label: '🛏️ ＋ 방', act: 'openRoom', pri: true }, { label: '🍽️ 시설', act: 'openFac' }] });
    }
    /* tapSelectM3 → __HA_M63_TAP__(sx,sy,tt) 다음에 불린다. m63 이 슬롯을 처리했으면(return true) 여기까지 오지 않는다. */
    function m6710AfterTap(sx, sy, tt) {
      try {
        if (typeof tool !== 'undefined' && tool !== 'pan') return false;
        if (!tt || !G || !G.tiles) return false;
        var z = null; try { z = zoneAt(tt.x, tt.y); } catch (e0) {}
        if (z) {
          if (z.status !== 'valid') { try { selected = { kind: 'zone', id: z.id }; } catch (e1) {} showWarnCard(z); return true; }
          return false;  /* 정상 구역은 기존 점검 패널 그대로 */
        }
        var t = G.tiles[tt.y] && G.tiles[tt.y][tt.x];
        if (!t) return false;
        if (t.floor === 'grass' && !t.wall && !t.door && !INST_AT.has(key2(tt.x, tt.y))) { try { selected = null; } catch (e2) {} showGrassCard(tt); return true; }
        return false;
      } catch (e) { ST.errors++; return false; }
    }
    try {
      var __m6710PrevTap = window.__HA_M63_TAP__;
      window.__HA_M63_TAP__ = function (sx, sy, tt) {
        var handled = false;
        try { if (typeof __m6710PrevTap === 'function') handled = !!__m6710PrevTap(sx, sy, tt); } catch (e0) {}
        if (handled) return true;
        return m6710AfterTap(sx, sy, tt);
      };
    } catch (eWrapTap) {}

    /* ======================================================================
     * 6) 타이틀 — 로고(버전/저작권) · 호텔 카드 요약 정보 (탭했을 때만)
     * ==================================================================== */
    document.addEventListener('click', function (ev) {
      try {
        var t = ev && ev.target; if (!t || !t.closest) return;
        var intro = document.getElementById('m34Intro'); if (!intro || intro.hidden) return;
        if (t.closest('.m34-studio')) {
          ST.taps.logo++;
          showInfo('logo', { icon: '🏨', title: '나홀로 호텔 키우기 · v6.7.10',
            lines: ['© 2026 DM소프트 · K.D.M', '작은 고시원에서 시작해 1F~5F 호텔을 키우는 방치형 경영 게임이에요.', '궁금한 점은 [🆕 업데이트 소식]에서 최신 소식을 확인하세요.'] });
          return;
        }
        var sl = t.closest('.m34-slot');
        if (sl && !t.closest('button')) {
          ST.taps.slot++;
          var sm = (sl.querySelector('.m34-slot-main small') || sl.querySelector('small') || {});
          var nm = (sl.querySelector('.m34-slot-main b') || sl.querySelector('b') || {});
          showInfo('slot', { icon: '🏩', title: (nm.textContent || '내 호텔').trim(),
            lines: [(sm.textContent || '').replace(/\s+/g, ' ').trim() || '저장된 호텔이에요.', '이 카드를 탭하면 그 호텔을 선택해요 · [시작하기]로 바로 들어가요.'] });
        }
      } catch (e) { ST.errors++; }
    }, true);

    /* ======================================================================
     * 7) 부팅 — 구버전 확장 흔적(층별 타일 크기 불일치) 1회 자동 정리
     * ==================================================================== */
    function m6710Boot() {
      try {
        var r = m6710NormalizeFloors();
        if (r && r.fixed) { try { saveState(true); } catch (eS) {} }
      } catch (e) { ST.errors++; }
    }
    try { setTimeout(m6710Boot, 900); } catch (eB) {}
    try { setTimeout(m6710Boot, 2600); } catch (eB2) {}

    M.info = showInfo;
    M.closeInfo = closeInfo;
    M.cardState = cardState;
    M.expand = m6710Expand;
    M.normalizeFloors = m6710NormalizeFloors;
    M.shiftAll = m6710ShiftAll;
    M.afterTap = m6710AfterTap;
    M.chipDay = chipDay; M.chipMoney = chipMoney; M.chipGuest = chipGuest;
  })();
