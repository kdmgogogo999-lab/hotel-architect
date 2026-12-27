
  /* ==================================================================
   * M2.1/M2.2 · 3D boot: harden init + honest diagnostic pill + M2.2 stepwise diag
   * (renderer → first render() → canvas.getBoundingClientRect, each recorded in __HA_DIAG__)
   * ================================================================== */
  function h3InitBoot() {
    if (view3d) return;
    h3DiagSet('build', 'M2.2');
    if (typeof THREE === 'undefined') {
      H3_LAST_ERR = 'THREE 미로드';
      h3DiagSet('gl', 'null'); h3DiagSet('render', '—'); h3DiagSet('rect', '—');
      h3DiagSet('error', 'THREE 미로드');
      h3ShowDiag('3D 비활성: THREE 미로드 · 2D로 표시 중');
      return;
    }
    try {
      view3d = h3CreateView();
    } catch (e) {
      view3d = null;
      H3_LAST_ERR = (e && e.message) ? e.message : String(e);
      h3DiagSet('error', 'init: ' + H3_LAST_ERR);
      try { console.error('[HA3D] init failed', e); } catch (e2) {}
      h3Teardown3D();
    }
    if (view3d) {
      // step 1: first render() — records RENDER=OK / RENDER=ERR:…
      try {
        view3d.render(0.016);
        h3DiagSet('render', 'OK');
      } catch (eR) {
        H3_LAST_ERR = (eR && eR.message) ? eR.message : String(eR);
        h3DiagSet('render', 'ERR:' + H3_LAST_ERR);
        h3DiagSet('error', 'first render: ' + H3_LAST_ERR);
        try { console.error('[HA3D] first render failed', eR); } catch (e2) {}
        view3d = null; try { window.__HA_VIEW3D__ = null; } catch (e3) {}
        h3Teardown3D();
      }
    }
    if (view3d) {
      // step 2: canvas.getBoundingClientRect() — records RECT=390x644 / 0x0 / ERR:…
      try {
        const cv = document.getElementById('ha3dCanvas');
        const rr = (cv && cv.getBoundingClientRect) ? cv.getBoundingClientRect() : null;
        const rw = rr ? Math.round(rr.width) : 0, rh = rr ? Math.round(rr.height) : 0;
        h3DiagSet('rect', rw + 'x' + rh);
        if (!(rw > 0 && rh > 0)) h3DiagSet('error', 'canvas rect 0x0 (measured zero on first frame)');
      } catch (eB) {
        h3DiagSet('rect', 'ERR:' + ((eB && eB.message) ? eB.message : String(eB)));
      }
      try { window.__HA_VIEW3D__ = view3d; } catch (e) {}
      h3DiagSet('mode', '3D');
      h3HideDiag();
      return;
    }
    h3DiagSet('mode', '2D');
    h3ShowDiag('3D 비활성 · WebGL 오류: ' + (H3_LAST_ERR || '알 수 없음') + ' · 2D로 표시 중');
  }

  // M2.1: HUD clock shows the same morning offset as the 3D lighting (new game opens ~08:30).
  // The simulation clock (G.gameTime / day roll) is untouched.
  (function () {
    timeStr = function () {
      const frac = (G.gameTime % DAY_SECONDS) / DAY_SECONDS;
      const h24 = (frac * 24 + H3_START_HOUR) % 24;
      const hh = Math.floor(h24), mm = Math.floor((h24 - hh) * 60);
      return (hh < 10 ? '0' : '') + hh + ':' + (mm < 10 ? '0' : '') + mm;
    };
  })();

  /* ==================================================================
   * M2 · UI EXTRAS — mute, camera buttons, starter guide pill (Muse copy),
   * HUD/sound wrappers
   * ================================================================== */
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

  // first gesture unlocks audio (browser policy)
  try {
    document.addEventListener('pointerdown', function () { AudioFX.unlock(); }, true);
    document.addEventListener('touchstart', function () { AudioFX.unlock(); }, true);
    document.addEventListener('pointerdown', function (e) {
      const t = e.target;
      if (t && t.closest && t.closest('button, .tool-card, .mode-btn, .chip')) AudioFX.play('tap');
    }, true);
  } catch (e) {}

  // desktop wheel zoom
  try {
    viewport.addEventListener('wheel', function (e) { if (view3d) view3d.wheel(e); }, { passive: false });
  } catch (e) {}

  // ---- starter guide pill (Muse #294 30-second cozy copy) ----
  const GUIDE_KEY2 = 'ha_m2_guide';
  let guideOff = false;
  try { guideOff = localStorage.getItem(GUIDE_KEY2) === '0'; } catch (e) {}
  function updateGuidePill() {
    const pill = document.getElementById('guidePill');
    if (!pill) return;
    const done = G.goals.completed >= 1;
    if (done || guideOff) { pill.classList.remove('show'); return; }
    const t = G.gameTime;
    let msg;
    if (t < 5) msg = '어서 오세요, 몽글몽글 호텔입니다';
    else if (t < 12) msg = '먼저, 손님이 쉬어갈 방을 만들어볼까요?';
    else if (t < 20) msg = '침대 하나만 놓아도, 방이 포근해져요';
    else if (t < 30) msg = '첫 손님이 오고 있어요. 문을 열어볼까요?';
    else {
      const gp = goalProgress(0);
      let next = null;
      for (let i = 0; i < gp.items.length; i++) if (!gp.items[i].ok) { next = gp.items[i]; break; }
      msg = '🎯 ' + (next ? next.label + ' ' + next.cur + '/' + next.need : '목표 1 달성 직전!');
    }
    const txt = document.getElementById('guideText');
    if (txt) txt.textContent = msg;
    pill.classList.add('show');
  }
  const guideGoEl = document.getElementById('guideGo');
  if (guideGoEl) guideGoEl.addEventListener('click', function () {
    const lz = G.zones.filter(function (z) { return z.type === 'lobby'; })[0];
    if (lz) { centerOnTile((lz.x1 + lz.x2 + 1) / 2, (lz.y1 + lz.y2 + 1) / 2); showToast('🛎️ 로비 프론트로 손님이 체크인하러 와요'); }
    else openGoalsModal();
    AudioFX.play('tap');
  });
  const guideCloseEl = document.getElementById('guideClose');
  if (guideCloseEl) guideCloseEl.addEventListener('click', function () {
    guideOff = true;
    try { localStorage.setItem(GUIDE_KEY2, '0'); } catch (e) {}
    updateGuidePill();
    showToast('🧭 가이드를 숨겼어요 (새 게임에서 다시 보여요)');
    AudioFX.play('tap');
  });

  // wrap HUD updater → keep guide pill fresh
  (function () {
    const origHud = updateHud;
    updateHud = function () { origHud(); try { updateGuidePill(); } catch (e) {} };
  })();
  // wrap goal hook → fanfare
  (function () {
    const og = hookGoal;
    hookGoal = function (i) { try { AudioFX.play('fanfare'); } catch (e) {} if (og) og(i); };
  })();

  // GPT #295 contract: renderer.info stats (draw calls / triangles / geometries / textures / pixelRatio / fps)
  try {
    window.__HA_DEBUG__ = function () {
      const d = (view3d && view3d.debug) ? view3d.debug() : { mode: '2d-fallback', error: H3_LAST_ERR || (typeof THREE === 'undefined' ? 'THREE 미로드' : '') };
      try {
        const dd = (typeof window !== 'undefined' && window.__HA_DIAG__) ? window.__HA_DIAG__ : null;
        if (dd) {
          d.build = dd.build || 'M2.2';
          if (!d.gl && dd.gl) d.gl = dd.gl;
          d.diag = { build: dd.build, s1: dd.s1, three: dd.three, gl: dd.gl, render: dd.render, rect: dd.rect, mode: dd.mode, errors: (dd.errors || []).slice(), glProbes: dd.glProbes || [], glAttempts: dd.glAttempts || [] };
        }
      } catch (e0) {}
      try { if (G) { d.day = G.day; d.gameTime = Math.round(G.gameTime * 10) / 10; d.guests = G.guests.length; d.staff = G.staff.length; d.instances = G.instances.length; } } catch (e) {}
      return d;
    };
  } catch (e) {}

  /* ==================================================================
   * M2.2 (Muse #298 item 3) · alert chip tap → jump camera to the problem + ring highlight
   * The alert strip is rebuilt every HUD tick, so listen on the persistent container (delegation).
   * Badges carry data-ax / data-ay (world-tile centre) / data-ar (highlight radius) from updateHud.
   * ================================================================== */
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
