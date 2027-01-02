
  /* ==================================================================
   * M3 · UI extras — boot (M3-ISO), diagnostics, mute, camera buttons,
   * empty-lot onboarding guide, HUD/sound wrappers, alert chip jump
   * ================================================================== */
  let H3_LAST_ERR = '';
  let H3_DIAG_MSG = '';
  function h3DiagObj() {
    try {
      if (typeof window === 'undefined') return null;
      if (!window.__HA_DIAG__) {
        window.__HA_DIAG__ = { build: 'M6.7.12', s1: 'JS_OK', mode: 'PENDING', errors: [] };
      }
      return window.__HA_DIAG__;
    } catch (e) { return null; }
  }
  function h3DiagRefresh() {
    try { if (typeof window !== 'undefined' && typeof window.__HA_DIAG_REFRESH__ === 'function') window.__HA_DIAG_REFRESH__(); } catch (e) {}
  }
  function h3DiagSet(k, v) {
    try {
      const d = h3DiagObj(); if (!d) return;
      if (k === 'error') { if (!d.errors) d.errors = []; if (d.errors.length < 12) d.errors.push(String(v)); }
      else d[k] = v;
      h3DiagRefresh();
    } catch (e) {}
  }
  function h3ShowDiag(msg) {
    H3_DIAG_MSG = String(msg || '');
    try { const d = h3DiagObj(); if (d) { d.mode = '2D'; d.diagMsg = H3_DIAG_MSG; } } catch (e0) {}
    h3DiagRefresh();
    try {
      if (typeof document === 'undefined' || !document.getElementById) return;
      const el = document.getElementById('ha3dDiag');
      if (el && el.style) { el.textContent = msg; el.style.display = 'block'; }
    } catch (e) {}
  }
  function h3HideDiag() {
    try {
      if (typeof document === 'undefined' || !document.getElementById) return;
      const el = document.getElementById('ha3dDiag');
      if (el && el.style) el.style.display = 'none';
    } catch (e) {}
  }
  function h3Teardown3D() {
    try {
      const mc = document.getElementById('m3Canvas');
      if (mc && mc.parentNode) mc.parentNode.removeChild(mc);
      const cv2 = document.getElementById('mapCanvas');
      if (cv2 && cv2.style) cv2.style.display = '';
    } catch (e) {}
  }

  function h3InitBoot() {
    if (view3d) return;
    h3DiagSet('build', 'M6.7.12');
    try {
      view3d = m3CreateView();
    } catch (e) {
      view3d = null;
      H3_LAST_ERR = (e && e.message) ? e.message : String(e);
      h3DiagSet('error', 'init: ' + H3_LAST_ERR);
      try { console.error('[M3] init failed', e); } catch (e2) {}
      h3Teardown3D();
    }
    if (view3d) {
      try {
        view3d.render(0.016);
        h3DiagSet('render', 'OK');
      } catch (eR) {
        H3_LAST_ERR = (eR && eR.message) ? eR.message : String(eR);
        h3DiagSet('render', 'ERR:' + H3_LAST_ERR);
        h3DiagSet('error', 'first render: ' + H3_LAST_ERR);
        try { console.error('[M3] first render failed', eR); } catch (e2) {}
        view3d = null; try { window.__HA_VIEW3D__ = null; } catch (e3) {}
        h3Teardown3D();
      }
    }
    if (view3d) {
      try {
        const cv = document.getElementById('m3Canvas');
        const rr = (cv && cv.getBoundingClientRect) ? cv.getBoundingClientRect() : null;
        const rw = rr ? Math.round(rr.width) : 0, rh = rr ? Math.round(rr.height) : 0;
        h3DiagSet('rect', rw + 'x' + rh);
        if (!(rw > 0 && rh > 0)) h3DiagSet('error', 'canvas rect 0x0 (measured zero on first frame)');
      } catch (eB) {}
      try { window.__HA_VIEW3D__ = view3d; } catch (e) {}
      h3DiagSet('iso', 'READY');
      h3DiagSet('mode', 'iso-baked');
      h3HideDiag();
      return;
    }
    h3DiagSet('iso', 'OFF');
    h3DiagSet('mode', '2D');
    h3ShowDiag('M3 엔진 초기화 실패: ' + (H3_LAST_ERR || '알 수 없음') + ' · 2D로 표시 중');
  }

  // HUD clock shows the same morning offset as the sprite lighting (new game opens ~08:30).
  (function () {
    timeStr = function () {
      const frac = (G.gameTime % DAY_SECONDS) / DAY_SECONDS;
      const h24 = (frac * 24 + M3_START_HOUR) % 24;
      const hh = Math.floor(h24), mm = Math.floor((h24 - hh) * 60);
      return (hh < 10 ? '0' : '') + hh + ':' + (mm < 10 ? '0' : '') + mm;
    };
  })();

  /* ---------------- buttons / audio / wheel ---------------- */
  function refreshMuteBtn() {
    const b = document.getElementById('muteBtn');
    if (b) b.textContent = AudioFX.isMuted() ? '🔇' : '🔊';
  }
  refreshMuteBtn();
  const muteBtnEl = document.getElementById('muteBtn');
  if (muteBtnEl) muteBtnEl.addEventListener('click', function () { AudioFX.toggle(); refreshMuteBtn(); });
  const rotLBtnEl = document.getElementById('rotLeftBtn');
  if (rotLBtnEl) rotLBtnEl.addEventListener('click', function () { if (view3d) view3d.rotateCam(-1); AudioFX.play('tap'); });
  const rotRBtnEl = document.getElementById('rotRightBtn');
  if (rotRBtnEl) rotRBtnEl.addEventListener('click', function () { if (view3d) view3d.rotateCam(1); AudioFX.play('tap'); });
  try {
    document.addEventListener('pointerdown', function () { AudioFX.unlock(); }, true);
    document.addEventListener('touchstart', function () { AudioFX.unlock(); }, true);
    document.addEventListener('pointerdown', function (e) {
      const t = e.target;
      if (t && t.closest && t.closest('button, .tool-card, .mode-btn, .chip')) AudioFX.play('tap');
    }, true);
  } catch (e) {}
  try {
    viewport.addEventListener('wheel', function (e) { if (view3d) view3d.wheel(e); }, { passive: false });
  } catch (e) {}

  /* ==================================================================
   * M3.2 · 작은 고시원 스타터 튜토리얼 (1/5 ~ 5/5)
   *  - 기본 새 게임 = newGoshiwonGame() (20×16 잔디 부지 위 작은 고시원 1채)
   *  - 1/5 첫 손님 맞기 → 2/5 방 1칸 더 만들기(펄스 추천 자리) → 3/5 원목 침대 이상
   *    → 4/5 작은 편의시설 → 5/5 인부·수리공 추가 고용 → 완료 토스트
   * ================================================================== */
  const G32_GUIDE_KEY = 'ha_m32_guide';
  let g32GuideOff = false;
  try { g32GuideOff = localStorage.getItem(G32_GUIDE_KEY) === '0'; } catch (eG32) {}
  // M3.9 — 새 고시원 스타터(중앙 복도 위)에 맞춘 '빛나는 자리': 복도 바로 위 3×3 자리, 문은 복도 쪽 (7,7)
  //       옛 저장(M3.8- 스타터 레이아웃)에는 예전 자리(로비 바로 위 6..8,7..9 · 문 7,10)를 그대로 안내한다.
  let G32_REC = { x1: 6, y1: 4, x2: 8, y2: 6, door: { x: 7, y: 7 } };
  const G32_REC_NEW = { x1: 6, y1: 4, x2: 8, y2: 6, door: { x: 7, y: 7 } };
  const G32_REC_OLD = { x1: 6, y1: 7, x2: 8, y2: 9, door: { x: 7, y: 10 } };
  function g32SyncRec() {
    if (!G || !G.zones) return;
    const oldLayout = G.zones.some(function (z) { return z.type === 'room' && z.x1 === 2 && z.y1 === 11 && z.x2 === 4 && z.y2 === 13; }) && !G.zones.some(function (z) { return z.type === 'corridor'; });
    G32_REC = oldLayout ? G32_REC_OLD : G32_REC_NEW;
  }
  let g32PrevAct = '';
  function g32IsStarter(inst) { return !!(inst && inst.paidTxId && String(inst.paidTxId).indexOf('tx_starter_') === 0); }
  function g32ExtraRoomInfo() {
    g32SyncRec();
    const rooms = (G && G.zones ? G.zones : []).filter(function (z) { return z.type === 'room'; });
    let extra = null;
    for (let i = 0; i < rooms.length; i++) {
      const z = rooms[i];
      // M3.9 새 스타터(2,4~4,6 / 10,4~12,6) + 옛 저장(M3.8-) 스타터(2,11~4,13 / 11,11~13,13) 모두 스타터 방으로 인식
      const isStarter = (z.x1 === 2 && z.y1 === 4 && z.x2 === 4 && z.y2 === 6) || (z.x1 === 10 && z.y1 === 4 && z.x2 === 12 && z.y2 === 6) || (z.x1 === 2 && z.y1 === 11 && z.x2 === 4 && z.y2 === 13) || (z.x1 === 11 && z.y1 === 11 && z.x2 === 13 && z.y2 === 13);
      if (!isStarter) { extra = z; break; }
    }
    if (!extra) return { count: rooms.length, zone: null, doorOk: false, valid: false, ringDone: false, missingRing: [], doorSpot: null };
    const rc = extra.reasonCodes || [];
    const doorOk = rc.indexOf('no_door') === -1 && rc.indexOf('blocked_door') === -1 && rc.indexOf('disconnected') === -1;
    // 2/5 방 틀: 구역 둘레 한 바퀴(벽/문) + 문 자리
    const ring = [], missing = [];
    for (let y = extra.y1 - 1; y <= extra.y2 + 1; y++) {
      for (let x = extra.x1 - 1; x <= extra.x2 + 1; x++) {
        if (x >= extra.x1 && x <= extra.x2 && y >= extra.y1 && y <= extra.y2) continue;
        if (!inBounds(x, y)) continue;
        const t = G.tiles[y][x];
        ring.push([x, y]);
        if (!(t.wall || t.door)) missing.push([x, y]);
      }
    }
    const ringDone = ring.length > 0 && missing.length === 0;
    // 문 달 자리: 둘레 중 이미 걸어 들어갈 수 있는 바닥과 맞닿은 칸 (입구 x 와 가까운 순)
    let doorSpot = null;
    if (ringDone) {
      let reach = null;
      try { reach = computeReach(null); } catch (eR) { reach = null; }
      const cands = [];
      for (let i = 0; i < ring.length; i++) {
        const rx = ring[i][0], ry = ring[i][1];
        let touch = false;
        for (let d = 0; d < DIRS.length; d++) {
          const nx = rx + DIRS[d][0], ny = ry + DIRS[d][1];
          if (!inBounds(nx, ny)) continue;
          if (!canWalk(nx, ny, null)) continue;
          if (reach && !reach[ny * G.cols + nx]) continue;
          touch = true; break;
        }
        if (touch && !G.tiles[ry][rx].door) cands.push({ x: rx, y: ry });
      }
      cands.sort(function (a, b) { return (Math.abs(a.x - G.entry.x) - Math.abs(b.x - G.entry.x)) || (Math.abs(a.y - (G.entry.y - 4)) - Math.abs(b.y - (G.entry.y - 4))); });
      if (cands.length) doorSpot = cands[0];
      else if (G.tiles[G.entry.y - 5] && G.tiles[G.entry.y - 5][G.entry.x] && (G.tiles[G.entry.y - 5][G.entry.x].wall || G.tiles[G.entry.y - 5][G.entry.x].door)) doorSpot = { x: G.entry.x, y: G.entry.y - 5 };
    }
    return { count: rooms.length, zone: extra, doorOk: doorOk, valid: extra.status === 'valid', reasons: rc.slice(), ringDone: ringDone, missingRing: missing, doorSpot: doorSpot };
  }
  function g32HasWoodBed() {
    for (let i = 0; i < G.instances.length; i++) {
      const d = ITEM_BY_ID[G.instances[i].itemId];
      if (d && d.categoryId === 'bed' && d.tier >= 2) return true;
    }
    return false;
  }
  function g32HasExtraProp() {
    for (let i = 0; i < G.instances.length; i++) {
      const it = G.instances[i];
      if (g32IsStarter(it) || it.itemId === 'LOB01') continue;
      const d = ITEM_BY_ID[it.itemId];
      if (d && d.categoryId !== 'bed') return true;
    }
    return false;
  }
  function g32HasExtraHand() {
    return staffCount('builder') >= 2 || staffCount('repair') >= 1;
  }
  function g32TutorialStep() {
    if (!G || G.startMode !== 'goshiwon' || G.tutDone) return null;
    if ((G.stats.checkins || 0) < 1) return { n: 1, msg: '1/5 · 🧳 첫 손님 맞이 — 체크인을 지켜봐요', btn: '입구 보기', act: 'entry' };
    const ex = g32ExtraRoomInfo();
    if (!ex.zone) return { n: 2, msg: '2/5 · 🛏️ 빛나는 자리에 고시원 방 칠하기', btn: '방 자리 보기', act: 'roomzone', ex: ex };
    if (!ex.ringDone) return { n: 2, msg: '2/5 · 🧱 빛나는 자리에 벽 두르기', btn: '벽 세우기', act: 'roomwall', ex: ex };
    if (!ex.doorOk) return { n: 2, msg: '2/5 · 🚪 새 방에 문 달기 (빛나는 칸)', btn: '문 달기', act: 'roomdoor', ex: ex };
    if (!g32HasWoodBed()) return { n: 3, msg: '3/5 · 🛌 원목 침대 이상 놓기', btn: '침대 고르기', act: 'bed', ex: ex };
    if (!g32HasExtraProp()) return { n: 4, msg: '4/5 · 🪴 화분·협탁 같은 편의시설 놓기', btn: '화분 고르기', act: 'prop', ex: ex };
    if (!g32HasExtraHand()) return { n: 5, msg: '5/5 · 👷 인부·수리공 한 명 더 고용', btn: '직원 보기', act: 'staff', ex: ex };
    return null;
  }
  function g32SetPulse(step) {
    const st = { rec: G32_REC, pulseRoom: false, pulseWall: null, pulseDoor: false, doorCell: null };
    if (step && step.n === 2 && G && G.startMode === 'goshiwon') {
      const ex = step.ex || g32ExtraRoomInfo();
      if (step.act === 'roomzone') {
        let overlap = false;
        for (let i = 0; i < G.zones.length; i++) {
          const z = G.zones[i];
          if (!(z.x2 < G32_REC.x1 || z.x1 > G32_REC.x2 || z.y2 < G32_REC.y1 || z.y1 > G32_REC.y2)) { overlap = true; break; }
        }
        st.pulseRoom = !overlap;
      } else if (step.act === 'roomwall') {
        st.pulseWall = (ex && ex.missingRing) ? ex.missingRing.slice() : [];
      } else if (step.act === 'roomdoor') {
        st.pulseDoor = true;
        st.doorCell = (ex && ex.doorSpot) ? ex.doorSpot : (G32_REC && G32_REC.door ? G32_REC.door : null);
      }
    }
    try { window.__HA_M32_STATE__ = st; } catch (eP32) {}
    return st;
  }
  function updateGoshiwonTutorial() {
    const pill = document.getElementById('guidePill');
    const txt = document.getElementById('guideText');
    const goBtn = document.getElementById('guideGo');
    const step = g32TutorialStep();
    if (!step) {
      g32SetPulse(null);
      if (G && !G.tutDone) {
        G.tutDone = true;
        try { saveState(true); } catch (eS) {}
        showToast('🎉 작은 고시원이 어엿한 미니 호텔로 컸어요!');
        try { AudioFX.play('fanfare'); } catch (eA) {}
      }
      if (pill) pill.classList.remove('show');
      g32PrevAct = '';
      return;
    }
    g32SetPulse(step);
    // 2/5: 방 자리 → 벽 → 문으로 이어지는 토스트
    if (g32PrevAct === 'roomzone' && step.act === 'roomwall') showToast('🧱 빛나는 칸을 따라 벽을 둘러요 (아래쪽 벽은 이미 있어요)');
    else if (g32PrevAct === 'roomwall' && step.act === 'roomdoor') showToast('🚪 이제 빛나는 칸에 문을 달면 방 틀이 완성!');
    g32PrevAct = step.act;
    if (g32GuideOff) { if (pill) pill.classList.remove('show'); return; }
    guideCurStep = step;
    if (txt) txt.textContent = step.msg;
    if (goBtn) goBtn.textContent = step.btn;
    if (pill) pill.classList.add('show');
  }
  function g32ZoomTo(target) {
    if (!view3d || !view3d.debug) return;
    try {
      const cur = view3d.debug().ppu;
      if (cur > 0 && cur < target) view3d.zoomStep(cur / target);
    } catch (eZ) {}
  }
  function g32Center(tx, ty) {
    if (view3d && view3d.centerOnTile) view3d.centerOnTile(tx, ty);
    else centerOnTile(tx, ty);
  }
  function runGoshiwonStep() {
    const cur = g32TutorialStep() || guideCurStep;
    if (!cur) return;
    const act = cur.act;
    const recCx = (G32_REC.x1 + G32_REC.x2 + 1) / 2, recCy = (G32_REC.y1 + G32_REC.y2 + 1) / 2;
    if (act === 'entry') {
      g32Center(G.entry.x + 0.5, G.entry.y - 2.2);
      g32ZoomTo(34);
      showToast('🚶 첫 손님이 입구로 걸어와 체크인해요');
    } else if (act === 'roomzone') {
      setMode('zone'); tool = 'zone:room'; renderStrip();
      g32Center(recCx, recCy); g32ZoomTo(46);
      showToast('🛏️ 빛나는 자리를 드래그해서 객실 구역을 칠해요');
    } else if (act === 'roomwall') {
      setMode('build'); tool = 'wall'; renderStrip();
      g32Center(recCx, recCy); g32ZoomTo(46);
      showToast('🧱 빛나는 칸을 따라 벽을 둘러요 (드래그로 쓱-)');
    } else if (act === 'roomdoor') {
      setMode('build'); tool = 'door'; renderStrip();
      const dc = (cur.ex && cur.ex.doorSpot) ? cur.ex.doorSpot : G32_REC.door;
      g32Center(dc.x + 0.5, dc.y - 1.5); g32ZoomTo(52);
      showToast('🚪 빛나는 칸을 탭해서 문을 달아요');
    } else if (act === 'bed') {
      setMode('item'); itemFilter = 'bed'; tool = 'item:bed_007'; renderStrip();
      const ex = g32ExtraRoomInfo().zone;
      if (ex) g32Center((ex.x1 + ex.x2 + 1) / 2, (ex.y1 + ex.y2 + 1) / 2); else g32Center(recCx, recCy);
      g32ZoomTo(50);
      showToast('🛌 원목 싱글침대 이상을 새 객실 안에 탭해 놓아요');
    } else if (act === 'prop') {
      setMode('item'); itemFilter = 'lobby'; tool = 'item:LOB06'; renderStrip();
      g32Center(7.5, 12); g32ZoomTo(46);
      showToast('🪴 로비에 화분(또는 협탁·자판기)을 하나 놓아보세요');
    } else if (act === 'staff') {
      setMode('staff'); renderStrip();
      showToast('👷 직원 탭에서 인부나 수리공을 한 명 더 고용해요');
    }
  }

  /* ---------------- onboarding guide (empty lot: 7 numbered steps · player language) ---------------- */
  const GUIDE_KEY3 = 'ha_m3_guide';
  let guideOff = false;
  try { guideOff = localStorage.getItem(GUIDE_KEY3) === '0'; } catch (e) {}
  let guideCurStep = null;
  let guideSawStep = false, readyToastDone = false;
  function guideStepInfo() {
    const zones = G.zones || [];
    let wallN = 0, doorN = 0;
    for (let y = 0; y < G.rows; y++) for (let x = 0; x < G.cols; x++) { const t = G.tiles[y][x]; if (t.wall) wallN++; if (t.door) doorN++; }
    const lobby = zones.filter(function (z) { return z.type === 'lobby'; })[0];
    const room = zones.filter(function (z) { return z.type === 'room'; })[0];
    let hasFront = false, anyBed = false;
    for (let i = 0; i < G.instances.length; i++) {
      const it = G.instances[i];
      if (it.itemId === 'LOB01') hasFront = true;
      const df = ITEM_BY_ID[it.itemId];
      if (df && df.zoneTags && df.zoneTags.indexOf('bed') !== -1) anyBed = true;
    }
    // tutorial ends once a lobby + a room are both complete
    if (lobby && lobby.status === 'valid' && room && room.status === 'valid') return null;
    if (!lobby) return { n: 1, msg: '1/7 · 🟩 로비 자리 정하기', btn: '로비 구역으로', act: 'zonelobby' };
    if (wallN + doorN < 6) return { n: 2, msg: '2/7 · 🧱 벽 세우기', btn: '벽 세우기', act: 'wall', target: lobby };
    if (doorN < 1) return { n: 3, msg: '3/7 · 🚪 문 달기', btn: '문 달기', act: 'door', target: lobby };
    if (!hasFront) return { n: 4, msg: '4/7 · 🛎️ 프런트데스크', btn: '로비 보기', act: 'front', target: lobby };
    if (!staffCount('builder')) return { n: 5, msg: '5/7 · 👷 인부 고용', btn: '인부 고용', act: 'hire' };
    if (!room) return { n: 6, msg: '6/7 · 🛏️ 객실 구역', btn: '객실 구역으로', act: 'zoneroom' };
    if (!anyBed) return { n: 7, msg: '7/7 · 🛌 침대 놓기', btn: '객실 보기', act: 'bed', target: room };
    if (room.status !== 'valid') {
      if (room.reasonCodes.indexOf('no_door') !== -1) return { n: 7, msg: '7/7 · 🚪 객실 문만 달면 완성!', btn: '객실 문 달기', act: 'door', target: room };
      return { n: 7, msg: '7/7 · 🛌 객실을 다듬는 중', btn: '객실 보기', act: 'bed', target: room };
    }
    if (lobby.status !== 'valid') return { n: 4, msg: '4/7 · 🛎️ 로비를 마무리해요', btn: '로비 보기', act: 'front', target: lobby };
    return null;
  }
  function goal1Text() {
    const gp = goalProgress(0);
    let next = null;
    for (let i = 0; i < gp.items.length; i++) if (!gp.items[i].ok) { next = gp.items[i]; break; }
    return next ? (next.label + ' ' + next.cur + '/' + next.need) : '목표 1 달성 직전!';
  }
  function updateGuidePill() {
    const pill = document.getElementById('guidePill');
    if (!pill) return;
    try { updateHireHint(); } catch (eH) {}
    // M3.2 — 작은 고시원 스타터 튜토리얼(1/5~5/5)이 끝날 때까지 최우선 표시
    if (G && G.startMode === 'goshiwon' && !G.tutDone) {
      try { updateGoshiwonTutorial(); } catch (eT32) {}
      return;
    }
    if (!G.zones.length) { readyToastDone = false; guideSawStep = false; }
    // M3.5 — 튜토리얼이 끝난 일반 화면: '다음 1개 목표 카드'만 보여 주고 탭하면 바로 이동
    if (typeof m35GoalCardTick === 'function') {
      if (guideOff) { pill.classList.remove('show'); return; }
      if (m35GoalCardTick(pill)) { pill.classList.add('show'); return; }
    }
    const done = G.goals.completed >= 1;
    if (done || guideOff) { pill.classList.remove('show'); return; }
    const txt = document.getElementById('guideText');
    const goBtn = document.getElementById('guideGo');
    const step = guideStepInfo();
    guideCurStep = step;
    if (step) {
      guideSawStep = true;
      if (txt) txt.textContent = step.msg;
      if (goBtn) goBtn.textContent = step.btn;
    } else {
      if (guideSawStep && !readyToastDone) {
        readyToastDone = true;
        const lz = G.zones.filter(function (z) { return z.type === 'lobby'; })[0];
        const rz = G.zones.filter(function (z) { return z.type === 'room'; })[0];
        const stars = Math.max(2, Math.min(5, ((rz && rz.grade) || 1) + ((lz && lz.grade) || 1)));
        showToast('🏨 호텔 문 열 준비 끝! ' + '★'.repeat(stars));
      }
      const t = G.gameTime;
      let msg;
      if (t < 5) msg = '어서 오세요, 몽글몽글 호텔입니다';
      else if (t < 12) msg = '먼저, 손님이 쉬어갈 방을 만들어볼까요?';
      else if (t < 20) msg = '침대 하나만 놓아도, 방이 포근해져요';
      else if (t < 30) msg = '첫 손님이 오고 있어요. 문을 열어볼까요?';
      else msg = '🎯 ' + goal1Text();
      if (txt) txt.textContent = msg;
      if (goBtn) goBtn.textContent = '로비 보기';
    }
    pill.classList.add('show');
  }
  function runGuideStep() {
    const step = guideCurStep || guideStepInfo();
    if (!step) {
      const lz = G.zones.filter(function (z) { return z.type === 'lobby'; })[0];
      if (lz) { centerOnTile((lz.x1 + lz.x2 + 1) / 2, (lz.y1 + lz.y2 + 1) / 2); showToast('🛎️ 로비 프런트로 손님이 체크인하러 와요'); }
      else openGoalsModal();
      return;
    }
    const act = step.act;
    if (act === 'zonelobby') { setMode('zone'); tool = 'zone:lobby'; renderStrip(); showToast('🟩 빛나는 입구 앞 네 칸을 드래그해 칠해보세요'); }
    else if (act === 'wall') { setMode('build'); tool = 'wall'; renderStrip(); centerOnTile((step.target.x1 + step.target.x2 + 1) / 2, (step.target.y1 + step.target.y2 + 1) / 2); showToast('🧱 로비 둘레를 드래그해 벽을 세우세요'); }
    else if (act === 'door') { setMode('build'); tool = 'door'; renderStrip(); centerOnTile((step.target.x1 + step.target.x2 + 1) / 2, (step.target.y1 + step.target.y2 + 1) / 2); showToast('🚪 벽에 문을 하나 달아주세요'); }
    else if (act === 'front') { setMode('item'); itemFilter = 'lobby'; tool = 'item:LOB01'; renderStrip(); centerOnTile((step.target.x1 + step.target.x2 + 1) / 2, (step.target.y1 + step.target.y2 + 1) / 2); showToast('🛎️ 로비 안을 탭해 프런트데스크를 놓으세요'); }
    else if (act === 'hire') {
      const st = hireStaff('builder');
      if (st) { renderStrip(); updateHud(); showToast('👷 ' + st.name + ' 인부를 고용했어요! 공사가 시작돼요'); }
      else { setMode('staff'); renderStrip(); showToast('👥 직원 탭에서 건설 인부를 고용하세요'); }
    }
    else if (act === 'zoneroom') { setMode('zone'); tool = 'zone:room'; renderStrip(); showToast('🛏️ 객실로 쓸 칸을 드래그해 칠해보세요 (최소 4칸)'); }
    else if (act === 'bed') { setMode('item'); itemFilter = 'bed'; tool = 'item:bed_001'; renderStrip(); centerOnTile((step.target.x1 + step.target.x2 + 1) / 2, (step.target.y1 + step.target.y2 + 1) / 2); showToast('🛏️ 객실 안을 탭해 침대를 놓으세요'); }
    else {
      const lz = G.zones.filter(function (z) { return z.type === 'lobby'; })[0];
      if (lz) centerOnTile((lz.x1 + lz.x2 + 1) / 2, (lz.y1 + lz.y2 + 1) / 2);
    }
  }
  const guideGoEl = document.getElementById('guideGo');
  if (guideGoEl) guideGoEl.addEventListener('click', function () {
    try {
      if (G && G.startMode === 'goshiwon' && !G.tutDone) runGoshiwonStep();
      else if (typeof m35RunNextGoal === 'function' && m35RunNextGoal()) { /* M3.5 일반 목표 카드 */ }
      else runGuideStep();
    } catch (e) {}
    AudioFX.play('tap');
  });
  // M3.5 — 목표 카드 본문을 탭해도 같은 동작 (건너뛰기 버튼 제외)
  (function () {
    const gp = document.getElementById('guidePill');
    if (!gp || !gp.addEventListener) return;
    gp.addEventListener('click', function (e) {
      const t = e && e.target;
      if (!t || !t.closest) return;
      if (t.closest('#guideClose') || t.closest('#guideGo')) return;
      if (guideGoEl && guideGoEl.click) guideGoEl.click();
    });
  })();
  const guideCloseEl = document.getElementById('guideClose');
  if (guideCloseEl) guideCloseEl.addEventListener('click', function () {
    if (G && G.startMode === 'goshiwon' && !G.tutDone) {
      g32GuideOff = true;
      try { localStorage.setItem(G32_GUIDE_KEY, '0'); } catch (e32) {}
      try { g32SetPulse(null); } catch (e33) {}
      const p32 = document.getElementById('guidePill'); if (p32) p32.classList.remove('show');
      showToast('🧭 튜토리얼을 숨겼어요 (운영 탭에서 고시원으로 새로 시작하면 다시 보여요)');
      AudioFX.play('tap');
      return;
    }
    guideOff = true;
    try { localStorage.setItem(GUIDE_KEY3, '0'); } catch (e) {}
    updateGuidePill();
    showToast('🧭 가이드를 숨겼어요 (새 게임에서 다시 보여요)');
    AudioFX.play('tap');
  });

  /* ---------------- "no builder" one-tap hire hint (GPT #312-1) ---------------- */
  function needsBuilderHint() {
    if (staffCount('builder') > 0) return false;
    for (let i = 0; i < G.jobs.length; i++) {
      const j = G.jobs[i];
      if (j.kind === 'build' && (j.state === 'queued' || j.state === 'blocked')) return true;
    }
    for (let i = 0; i < G.instances.length; i++) {
      const st = G.instances[i].state;
      if (st === 'pending_build' || st === 'building') return true;
    }
    return false;
  }
  function updateHireHint() {
    const el = document.getElementById('hireHint');
    if (!el) return;
    if (needsBuilderHint()) {
      const btn = document.getElementById('hireHintBtn');
      if (btn) btn.textContent = '👷 인부 고용 ' + hireCost('builder').toLocaleString() + '원';
      el.classList.add('show');
    } else {
      el.classList.remove('show');
    }
  }
  const hireHintBtnEl = document.getElementById('hireHintBtn');
  if (hireHintBtnEl) hireHintBtnEl.addEventListener('click', function () {
    const st = hireStaff('builder');
    if (st) { showToast('👷 ' + st.name + ' 인부 고용 완료!'); renderStrip(); }
    updateHud();
    try { AudioFX.play('tap'); } catch (e) {}
  });
  (function () {
    const origPlace = tryPlaceItem;
    tryPlaceItem = function (itemId, ox, oy, rot) {
      const r = origPlace(itemId, ox, oy, rot);
      if (r && !staffCount('builder')) {
        showToast('📐 주문 완료! 👷 인부를 고용하면 공사가 시작돼요');
        try { updateHireHint(); } catch (e) {}
      }
      return r;
    };
  })();

  /* ---------------- M3.2 · ops reset modals (작은 고시원 추천 / 완전 빈 부지) ---------------- */
  function openGoshiwonModal() {
    openModal('🏠 작은 고시원으로 새로 시작', '<p>잔디 부지 위 <b>아담한 1층 작은 고시원</b>(로비 + 고시원 방 2칸 + 프런트·청소·인부 3명)으로 새로 시작해요. 시작 자금 <b>6,000원</b>으로 바로 손님이 체크인하고 수익이 돌아요!</p><p style="margin-top:6px;color:#7a6a5a;font-size:11px">추천! 튜토리얼 1/5 ~ 5/5 가 함께 시작됩니다. 현재 건설·돈·손님 기록은 사라집니다.</p><div style="margin-top:10px;text-align:right;display:flex;gap:8px;justify-content:flex-end"><button class="sub-btn" id="goshiNo">취소</button><button class="primary-btn" id="goshiYes">🏠 고시원으로 시작</button></div>', function (body) {
      body.querySelector('#goshiNo').addEventListener('click', closeModal);
      body.querySelector('#goshiYes').addEventListener('click', function () {
        newGoshiwonGame(); saveState(true); selected = null; inspectorOpen = false; inspectPanel.classList.remove('show');
        g32GuideOff = false; try { localStorage.removeItem(G32_GUIDE_KEY); } catch (eR) {}
        g32PrevAct = ''; try { g32SetPulse(null); } catch (eP) {}
        if (view3d && view3d.centerCamera) view3d.centerCamera(); else centerCamera();
        setMode('build'); tool = 'pan'; renderStrip(); updateHud(); closeModal();
        try { updateGoshiwonTutorial(); } catch (eU) {}
        showToast('🏠 작은 고시원으로 새로 시작했어요!');
      });
    });
  }

  /* ---------------- empty-lot start modal ---------------- */
  function openEmptyModal() {
    openModal('🌱 새 빈 부지로 시작', '<p>지금 호텔을 모두 비우고 <b>깔끔한 빈 잔디 부지</b>(+ 입구 길·울타리)에서 하나씩 직접 배치하며 시작합니다.</p><p style="margin-top:6px;color:#7a6a5a;font-size:11px">현재 건설·돈·손님 기록은 사라집니다. 기존 저장을 지우지 않고 바로 새로 시작해요.</p><div style="margin-top:10px;text-align:right;display:flex;gap:8px;justify-content:flex-end"><button class="sub-btn" id="emptyNo">취소</button><button class="primary-btn" id="emptyYes">빈 부지로 시작</button></div>', function (body) {
      body.querySelector('#emptyNo').addEventListener('click', closeModal);
      body.querySelector('#emptyYes').addEventListener('click', function () {
        newEmptyGame(); saveState(true); selected = null; inspectorOpen = false; inspectPanel.classList.remove('show');
        try { g32SetPulse(null); } catch (eP) {}
        view3d && view3d.centerCamera(); setMode('build'); tool = 'pan'; renderStrip(); updateHud(); closeModal(); showToast('🌱 빈 부지에서 새로 시작했어요!');
      });
    });
  }

  /* ---------------- HUD wrappers ---------------- */
  (function () {
    const origHud = updateHud;
    updateHud = function () { origHud(); try { updateGuidePill(); } catch (e) {} };
  })();
  (function () {
    const og = hookGoal;
    hookGoal = function (i) { try { AudioFX.play('fanfare'); } catch (e) {} if (og) og(i); };
  })();

  try {
    window.__HA_DEBUG__ = function () {
      const d = (view3d && view3d.debug) ? view3d.debug() : { mode: '2d-fallback', error: H3_LAST_ERR || '' };
      try {
        const dd = (typeof window !== 'undefined' && window.__HA_DIAG__) ? window.__HA_DIAG__ : null;
        if (dd) {
          d.build = dd.build || 'M3';
          d.diag = { build: dd.build, s1: dd.s1, iso: dd.iso, render: dd.render, rect: dd.rect, mode: dd.mode, errors: (dd.errors || []).slice() };
        }
      } catch (e0) {}
      try { if (G) { d.day = G.day; d.gameTime = Math.round(G.gameTime * 10) / 10; d.guests = G.guests.length; d.staff = G.staff.length; d.instances = G.instances.length; } } catch (e) {}
      return d;
    };
  } catch (e) {}

  try {
    window.__HA_M31__ = {
      guideStepInfo: guideStepInfo,
      updateGuidePill: updateGuidePill,
      updateHireHint: updateHireHint,
      needsBuilderHint: needsBuilderHint
    };
  } catch (e) {}

  try {
    window.__HA_M32__ = {
      tutorialStep: g32TutorialStep,
      updateGuidePill: updateGuidePill,
      runStep: runGoshiwonStep,
      extraRoomInfo: g32ExtraRoomInfo,
      hasWoodBed: g32HasWoodBed,
      hasExtraProp: g32HasExtraProp,
      hasExtraHand: g32HasExtraHand,
      isStarter: g32IsStarter,
      get rec() { g32SyncRec(); return G32_REC; },
      isGuideOff: function () { return g32GuideOff; },
      pulse: function () { return window.__HA_M32_STATE__ || null; },
      openGoshiwonModal: openGoshiwonModal,
      openEmptyModal: openEmptyModal
    };
  } catch (e32) {}

  /* ---------------- alert chip tap → jump to problem + focus ring ---------------- */
  (function () {
    try {
      const stripEl = document.getElementById('alertStrip');
      if (!stripEl || !stripEl.addEventListener) return;
      stripEl.addEventListener('click', function (e) {
        let badge = null;
        try {
          const t = e && e.target;
          badge = (t && t.closest) ? t.closest('.alert-badge') : null;
          if (!badge) return;
          const gv = function (k) {
            const v = (badge.getAttribute ? badge.getAttribute(k) : (badge.dataset ? badge.dataset[k] : null));
            return v;
          };
          const ax = parseFloat(gv('data-ax')), ay = parseFloat(gv('data-ay')), ar = parseFloat(gv('data-ar'));
          if (isNaN(ax) || isNaN(ay)) return;
          const rr = isNaN(ar) || ar <= 0 ? 1 : ar;
          if (view3d && view3d.focusTile) view3d.focusTile(ax, ay, rr);
          else { centerOnTile(ax, ay); showToast('📍 문제 위치로 이동했어요'); }
          try { AudioFX.play('tap'); } catch (e2) {}
        } catch (e1) {}
      });
    } catch (e) {}
  })();
