
  /* ==================================================================
   * M3 · WebGL ZERO — Pre-rendered Three.js r160 3D isometric sprite engine (Canvas 2D)
   * Sprites are baked by hotel-architect-project/bake_m3.py with an Orthographic camera
   * (az 45° · el 42°) into transparent WebP atlases (m3/atlas_*.webp) + M3_META.
   * Pure Canvas 2D on the phone (Android WebView blocks WebGL): painter's-algorithm depth
   * sorting, depth-correct hit testing, pinch/pan, day-night tint, overlays.
   * ================================================================== */

  /* M6.1 — 다층: 현재 보고 있는 층(active)의 손님·직원만 그린다 */
  function m61ViewSameFloor(e) {
    try { if (typeof window !== 'undefined' && window.__HA_M61__ && window.__HA_M61__.isOnActive) return window.__HA_M61__.isOnActive(e); } catch (e0) {}
    return true;
  }
  const M3_START_HOUR = 8.5;
  const M3_LIGHT_KEYS = [
    { h: 0.0,  skyTop: 0x24315e, skyBot: 0x44578a, hemiSky: 0xa9b8e8, hemiGnd: 0x55637a, hemi: 0.88, sunCol: 0xbccaff, sunI: 1.02, night: 1.00 },
    { h: 4.8,  skyTop: 0x24315e, skyBot: 0x44578a, hemiSky: 0xa9b8e8, hemiGnd: 0x55637a, hemi: 0.88, sunCol: 0xbccaff, sunI: 1.02, night: 1.00 },
    { h: 6.0,  skyTop: 0x515b9a, skyBot: 0xf2a480, hemiSky: 0xd9b9c9, hemiGnd: 0x6d6552, hemi: 0.86, sunCol: 0xffc08e, sunI: 1.35, night: 0.55 },
    { h: 7.8,  skyTop: 0x84b6e2, skyBot: 0xfbe6c2, hemiSky: 0xd8ecff, hemiGnd: 0x9db87d, hemi: 0.95, sunCol: 0xffe2b4, sunI: 2.05, night: 0.12 },
    { h: 12.0, skyTop: 0x77b7ef, skyBot: 0xe8f5ea, hemiSky: 0xe4f3ff, hemiGnd: 0xa9c98a, hemi: 1.02, sunCol: 0xfff4dc, sunI: 2.45, night: 0.00 },
    { h: 15.6, skyTop: 0x7fb4e8, skyBot: 0xf6edd6, hemiSky: 0xe0efff, hemiGnd: 0xa8c48a, hemi: 0.96, sunCol: 0xffe6bc, sunI: 2.15, night: 0.04 },
    { h: 17.6, skyTop: 0x8a7fc4, skyBot: 0xffb074, hemiSky: 0xffd9b8, hemiGnd: 0x8f8163, hemi: 0.86, sunCol: 0xffa25c, sunI: 1.85, night: 0.42 },
    { h: 19.2, skyTop: 0x4a4c8f, skyBot: 0xef8f7a, hemiSky: 0xc9a9cc, hemiGnd: 0x5c5a5c, hemi: 0.80, sunCol: 0xff8e6a, sunI: 1.05, night: 0.78 },
    { h: 20.6, skyTop: 0x24315e, skyBot: 0x44578a, hemiSky: 0xa9b8e8, hemiGnd: 0x55637a, hemi: 0.88, sunCol: 0xbccaff, sunI: 1.02, night: 1.00 },
    { h: 24.0, skyTop: 0x24315e, skyBot: 0x44578a, hemiSky: 0xa9b8e8, hemiGnd: 0x55637a, hemi: 0.88, sunCol: 0xbccaff, sunI: 1.02, night: 1.00 }
  ];

  /*__M3_META__*/

  function m3Hash2(x, y, seed) {
    let h = (Math.imul(x | 0, 374761393) + Math.imul(y | 0, 668265263) + Math.imul(seed | 0, 144665)) | 0;
    h = Math.imul(h ^ (h >>> 13), 1274126177) | 0;
    return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
  }

  function m3CreateView() {
    const meta = (typeof M3_META !== 'undefined') ? M3_META : null;
    if (!meta || typeof Image === 'undefined' || typeof document === 'undefined' || !document.createElement) return null;
    if (typeof viewport === 'undefined' || !viewport || !viewport.insertBefore) return null;
    const SQ = 0.70710678, SEL = Math.sin(meta.el), CEL = Math.cos(meta.el), S = meta.S;
    const FR = meta.frames, ITEM_META = meta.items || {};
    // M3.4 — 월간 선물 아이템은 기본 가구의 3D 스프라이트를 빌려 쓴다
    function m34BaseId(itemId) { const d = ITEM_BY_ID[itemId]; return (d && d.baseItemId) ? d.baseItemId : itemId; }
    function itemFrameKey(itemId, rot) { return 'item:' + m34BaseId(itemId) + ':' + rot; }

    // ---- canvas layer ----
    let cv = document.getElementById('m3Canvas');
    if (!cv) {
      cv = document.createElement('canvas');
      cv.id = 'm3Canvas';
      cv.style.cssText = 'position:absolute;left:0;top:0;width:100%;height:100%;display:block;outline:none;';
      viewport.insertBefore(cv, canvas);
    }
    canvas.style.display = 'none';
    const ctx = cv.getContext('2d');
    if (!ctx) return null;

    // ---- atlases (load async, same folder) ----
    const imgs = [];
    let imgLoaded = 0, imgFailed = 0;
    for (let i = 0; i < meta.atlases.length; i++) {
      const im = new Image();
      im.onload = function () { imgLoaded++; };
      im.onerror = function () { imgFailed++; try { if (typeof h3DiagSet === 'function') h3DiagSet('error', 'atlas load fail ' + (meta.atlases[i] ? meta.atlases[i].file : i)); } catch (e) {} };
      im.src = meta.atlases[i].file;
      imgs.push(im);
    }

    let W = Math.max(1, viewport.clientWidth || 390), H = Math.max(1, viewport.clientHeight || 560);
    let dpr = Math.min(2, (typeof window !== 'undefined' && window.devicePixelRatio) || 1);
    let octx = ctx;
    const cam = { tx: 10, tz: 8, gx: 10, gz: 8, ppu: 48, ppuT: 48 };
    const PPU_MIN = 22, PPU_MAX = 150, PPU_BASE = 48;

    function project(wx, wy, wz) {
      const dx = wx - cam.tx, dz = wz - cam.tz;
      return {
        x: W / 2 + (dx - dz) * SQ * cam.ppu,
        y: H / 2 + ((dx + dz) * SQ * SEL - wy * CEL) * cam.ppu
      };
    }
    const tmpP = { x: 0, y: 0 };
    function unproject(sx, sy) {
      const u = (sx - W / 2) / (cam.ppu * SQ);
      const v = (sy - H / 2) / (cam.ppu * SQ * SEL);
      return { x: cam.tx + (v + u) / 2, z: cam.tz + (v - u) / 2 };
    }
    function screenToTile(sx, sy) {
      const p = unproject(sx, sy);
      const tx = Math.floor(p.x), ty = Math.floor(p.z);
      if (tx < 0 || ty < 0 || tx >= G.cols || ty >= G.rows) return null;
      return { x: tx, y: ty };
    }

    let lastHour = 8.5, hourOverride = -1;
    let lastG = null, lastDims = '', lastTileSig = '', lastZoneSig = '';
    let pendingGround = false, sigAt = 0, tileCache = null;
    let wallScaleY = 1;
    let focusFx = null;
    let lastPpuForDecor = 0;
    // M3.1 — overlay label bounds, gold selection glow, viewport culling telemetry
    let lastLabels = [], labelClampCount = 0, selGlowFrames = 0;
    // M5.0 — 바닥재/러그 오버레이 기록 · 라벨 ON/OFF 조회
    let lastFloorDecor = [];
    function m50Lbl() { try { const M = (typeof window !== 'undefined') ? window.__HA_M50__ : null; return !!(M && M.labelsOn && M.labelsOn()); } catch (e) { return false; } }
    let lastGauges = [], lastThoughts = [], lastRoomBadges = [], lastStaffTags = [];
    let lastCull = { objects: 0, culled: 0, tiles: 0, drawn: 0 };
    let lastDrawOrder = [];
    /* M6.6 [동명님 #14925] — 캐릭터 스프라이트 실제 드로우 카운트(QA: 투명 직원 0 검증) */
    const M3_CHAR_DRAW = {}, M3_CHAR_OK = {}, M3_CHAR_MISS = {};
    const SAFE_X = 6, SAFE_Y = 6;
    // M3.7 — 라벨/말풍선 겹침 정리용 상태
    let lastBubbles = [], lastDrops = 0, lastOverlaps = 0, lastEmotions = [];
    let m37EnvCache = null;
    function inViewRect(x0, y0, w, h, m) {
      const mm = m === undefined ? 140 : m;
      return !(x0 + w < -mm || x0 > W + mm || y0 + h < -mm || y0 > H + mm);
    }

    // ---- frame blit helpers ----
    function fr(key) { return FR[key]; }
    function blit(f, sx, sy, sc, opt) {
      const im = imgs[f[0]];
      if (!im || !im.complete || !im.naturalWidth) return;
      const flip = opt && opt.flip;
      const rot = opt && opt.rot;
      const alpha = (opt && opt.alpha !== undefined) ? opt.alpha : 1;
      const syScale = (opt && opt.syScale !== undefined) ? opt.syScale : 1;
      const dw = f[3] * sc, dh = f[4] * sc * syScale;
      const dx = sx - f[5] * sc, dy = sy - f[6] * sc * syScale;
      if (alpha < 1) ctx.globalAlpha = alpha;
      if (flip || rot) {
        ctx.save();
        ctx.translate(sx, sy);
        if (rot) ctx.rotate(rot);
        if (flip) ctx.scale(-1, 1);
        ctx.drawImage(im, f[1], f[2], f[3], f[4], -f[5] * sc, -f[6] * sc * syScale, dw, dh);
        ctx.restore();
      } else {
        ctx.drawImage(im, f[1], f[2], f[3], f[4], dx, dy, dw, dh);
      }
      if (alpha < 1) ctx.globalAlpha = 1;
    }
    function blitKey(key, sx, sy, sc, opt) {
      let f = FR[key];
      /* M6.6 [동명님 #14925] — 아틀라스에 없는 staff:* 키는 안전 폴백(투명 직원 0) */
      if (!f && typeof key === 'string' && key.indexOf('staff:') === 0) {
        f = FR['staff:reception:0:0'] || FR['staff:reception:0'];
        if (!f) { for (const _fk in FR) { if (_fk.indexOf('staff:reception:') === 0) { f = FR[_fk]; break; } } }
      }
      if (!f) return false;
      blit(f, sx, sy, sc, opt);
      return true;
    }
    function drawShadow(sx, sy, worldW, alpha) {
      const f = FR['shadow'];
      if (!f) return;
      const im = imgs[f[0]];
      if (!im || !im.complete || !im.naturalWidth) return;
      const dw = worldW * cam.ppu, dh = dw * (f[4] / f[3]);
      const a0 = ctx.globalAlpha;
      ctx.globalAlpha = alpha;
      ctx.drawImage(im, 0, 0, f[3], f[4], sx - dw / 2, sy - dh / 2 + 2, dw, dh);
      ctx.globalAlpha = a0;
    }

    // ---- tile cache ----
    const FL_NAMES = ['grass', 'road', 'wood', 'carpet', 'marble', 'spa'];
    const INDOOR_FT = { wood: 1, carpet: 1, marble: 1, spa: 1 };
    function computeTileSig() {
      let h = (G.cols * 73856093) ^ (G.rows * 19349663) ^ ((G.entry.x + 3) * 83492791) ^ ((G.entry.y + 5) * 297121507);
      for (let y = 0; y < G.rows; y++) {
        const row = G.tiles[y];
        for (let x = 0; x < G.cols; x++) {
          const t = row[x];
          h = (Math.imul(h, 31) + t.floor.charCodeAt(0) + (t.wall ? 7 : 0) + (t.door ? 13 : 0)) | 0;
        }
      }
      return G.cols + 'x' + G.rows + '|' + h + '|' + G.entry.x + ',' + G.entry.y;
    }
    function computeZoneSig() {
      let s = '';
      for (let i = 0; i < G.zones.length; i++) { const z = G.zones[i]; s += z.id + ':' + z.type + ':' + z.x1 + ',' + z.y1 + ',' + z.x2 + ',' + z.y2 + ':' + z.status + ';'; }
      return s;
    }
    function buildTileCache() {
      const cols = G.cols, rows = G.rows;
      const tiles = G.tiles;
      const n = cols * rows;
      const floorIdx = new Uint8Array(n);
      const wallMask = new Uint8Array(n);
      const winState = new Uint8Array(n);
      const isDoor = new Uint8Array(n);
      const doorHoriz = new Uint8Array(n);
      const walls = [], doors = [];
      const indoorNear = function (x0, y0) {
        let frontier = [[x0, y0, 0]];
        const seen = {}; seen[x0 + ',' + y0] = 1;
        while (frontier.length) {
          const next = [];
          for (let i = 0; i < frontier.length; i++) {
            const fx = frontier[i][0], fy = frontier[i][1], d = frontier[i][2];
            if (d > 0) {
              const tt = tiles[fy] && tiles[fy][fx];
              if (tt && INDOOR_FT[tt.floor] && !tt.wall && !tt.door) return tt.floor;
            }
            if (d >= 4) continue;
            const dirs = [[0, -1], [0, 1], [-1, 0], [1, 0]];
            for (let k = 0; k < 4; k++) {
              const nx = fx + dirs[k][0], ny = fy + dirs[k][1];
              if (nx < 0 || ny < 0 || nx >= cols || ny >= rows) continue;
              const kk = nx + ',' + ny;
              if (seen[kk]) continue;
              seen[kk] = 1; next.push([nx, ny, d + 1]);
            }
          }
          frontier = next;
        }
        return '';
      };
      for (let y = 0; y < rows; y++) for (let x = 0; x < cols; x++) {
        const t = tiles[y][x];
        let ft = t.floor || 'grass';
        if ((t.wall || t.door) && !INDOOR_FT[ft]) { const inh = indoorNear(x, y); if (inh) ft = inh; }
        let fi = FL_NAMES.indexOf(ft); if (fi < 0) fi = 0;
        floorIdx[y * cols + x] = fi;
      }
      const wallLink = function (ax, ay) { return ax >= 0 && ay >= 0 && ax < cols && ay < rows && !!(tiles[ay][ax] && (tiles[ay][ax].wall || tiles[ay][ax].door)); };
      for (let y = 0; y < rows; y++) for (let x = 0; x < cols; x++) {
        const t = tiles[y][x];
        if (t.door) {
          const leftW = x > 0 && tiles[y][x - 1].wall, rightW = x < cols - 1 && tiles[y][x + 1].wall;
          const upW = y > 0 && tiles[y - 1][x].wall, dnW = y < rows - 1 && tiles[y + 1][x].wall;
          const horiz = (leftW || rightW) && !(upW && dnW) ? true : ((upW || dnW) && !(leftW && rightW) ? false : true);
          isDoor[y * cols + x] = 1; doorHoriz[y * cols + x] = horiz ? 1 : 0;
          doors.push([x, y, horiz]);
          continue;
        }
        if (!t.wall) continue;
        const lN = wallLink(x, y - 1), lS = wallLink(x, y + 1), lW = wallLink(x - 1, y), lE = wallLink(x + 1, y);
        const mask = (lN ? 1 : 0) | (lE ? 2 : 0) | (lS ? 4 : 0) | (lW ? 8 : 0);
        const nb = y + 1 < rows ? tiles[y + 1][x] : null;
        const nb2 = y - 1 >= 0 ? tiles[y - 1][x] : null;
        const openS = (!nb || (!nb.wall && !nb.door));
        const openN = (!nb2 || (!nb2.wall && !nb2.door));
        const nearDoor = (x > 0 && tiles[y][x - 1].door) || (x + 1 < cols && tiles[y][x + 1].door);
        let win = 0;
        if ((openS || openN) && !nearDoor && ((x + y * 2) % 3 === 0)) win = (openS ? 1 : 0) | (openN ? 2 : 0);
        wallMask[y * cols + x] = mask; winState[y * cols + x] = win;
        walls.push([x, y, mask, win]);
      }
      tileCache = { cols: cols, rows: rows, floorIdx: floorIdx, wallMask: wallMask, winState: winState, isDoor: isDoor, doorHoriz: doorHoriz, walls: walls, doors: doors };
    }

    // ---- decor around the lot (deterministic ring, fixed seed) ----
    let decor = null, decorKey = '';
    function buildDecor() {
      const cols = G.cols, rows = G.rows, entry = G.entry;
      const key = cols + 'x' + rows + ':' + entry.x + ',' + entry.y;
      if (decor && decorKey === key) return;
      decorKey = key;
      let sd = 20261225;
      const rnd = function () { sd = (Math.imul(sd, 1664525) + 1013904223) | 0; return ((sd >>> 0) / 4294967296); };
      const trees = [], bushes = [], flowers = [], fence = [], stones = [];
      const fx0 = -0.42, fx1 = cols + 0.42, fz0 = -0.42, fz1 = rows + 0.42;
      const gapL = entry.x - 1.55, gapR = entry.x + 2.55;
      // trees/bushes/flowers rings (matches M2 buildMeadowDecor placement rules)
      for (let x = -1.6; x <= cols + 1.6; x += 2.0 + rnd() * 0.9) {
        if (rnd() < 0.82) trees.push([x + (rnd() - 0.5) * 0.6, -1.7 - rnd() * 1.8, rnd() < 0.22 ? 'treeB:0' : (rnd() < 0.5 ? 'tree:0' : 'tree:1')]);
        if (rnd() < 0.7) bushes.push([x + (rnd() - 0.5) * 0.8, -1.05 - rnd() * 0.4, rnd() < 0.5 ? 'bush:0' : 'bush:1']);
        if (rnd() < 0.75) flowers.push([x + (rnd() - 0.5) * 1.2, -1.05 - rnd() * 0.5, rnd() < 0.5 ? 'flowers:0' : 'flowers:1']);
      }
      for (let z = -0.6; z <= rows + 0.6; z += 2.1 + rnd() * 0.9) {
        if (rnd() < 0.8) trees.push([-1.7 - rnd() * 1.8, z + (rnd() - 0.5) * 0.6, rnd() < 0.22 ? 'treeB:0' : (rnd() < 0.5 ? 'tree:0' : 'tree:1')]);
        if (rnd() < 0.8) trees.push([cols + 1.7 + rnd() * 1.8, z + (rnd() - 0.5) * 0.6, rnd() < 0.22 ? 'treeB:0' : (rnd() < 0.5 ? 'tree:0' : 'tree:1')]);
        if (rnd() < 0.65) bushes.push([-1.0 - rnd() * 0.4, z + (rnd() - 0.5) * 0.7, rnd() < 0.5 ? 'bush:0' : 'bush:1']);
        if (rnd() < 0.65) bushes.push([cols + 1.0 + rnd() * 0.4, z + (rnd() - 0.5) * 0.7, rnd() < 0.5 ? 'bush:0' : 'bush:1']);
        if (rnd() < 0.7) flowers.push([-1.0 - rnd() * 0.5, z + (rnd() - 0.5) * 0.9, rnd() < 0.5 ? 'flowers:0' : 'flowers:1']);
        if (rnd() < 0.7) flowers.push([cols + 1.0 + rnd() * 0.5, z + (rnd() - 0.5) * 0.9, rnd() < 0.5 ? 'flowers:0' : 'flowers:1']);
      }
      for (let x = -1.4; x <= cols + 1.4; x += 2.1 + rnd() * 0.9) {
        if (x > gapL - 1.2 && x < gapR + 1.2) { if (rnd() < 0.5) flowers.push([x, rows + 1.1, rnd() < 0.5 ? 'flowers:0' : 'flowers:1']); continue; }
        if (rnd() < 0.78) trees.push([x + (rnd() - 0.5) * 0.6, rows + 1.7 + rnd() * 1.8, rnd() < 0.22 ? 'treeB:0' : (rnd() < 0.5 ? 'tree:0' : 'tree:1')]);
        if (rnd() < 0.7) bushes.push([x + (rnd() - 0.5) * 0.8, rows + 1.05 + rnd() * 0.4, rnd() < 0.5 ? 'bush:0' : 'bush:1']);
        if (rnd() < 0.7) flowers.push([x + (rnd() - 0.5) * 1.2, rows + 1.1 + rnd() * 0.5, rnd() < 0.5 ? 'flowers:0' : 'flowers:1']);
      }
      // fence segments (2 units each) along lot boundary, gap at entry
      const addFenceLine = function (x0, z0, x1, z1, horiz) {
        const len = horiz ? (x1 - x0) : (z1 - z0);
        const nseg = Math.max(1, Math.round(len / 2));
        for (let i = 0; i < nseg; i++) {
          const t0 = i / nseg, t1 = (i + 1) / nseg;
          const cx = x0 + (x1 - x0) * (t0 + t1) / 2, cz = z0 + (z1 - z0) * (t0 + t1) / 2;
          const segLen = len / nseg;
          if (segLen < 1.2) continue;
          fence.push([cx, cz, horiz, segLen / 2]);
        }
      };
      addFenceLine(fx0, fz0, fx1, fz0, true);
      addFenceLine(fx0, fz0, fx0, fz1, false);
      addFenceLine(fx1, fz0, fx1, fz1, false);
      if (gapL > fx0) addFenceLine(fx0, fz1, gapL, fz1, true);
      if (fx1 > gapR) addFenceLine(gapR, fz1, fx1, fz1, true);
      for (let i = 0; i < 5; i++) stones.push([entry.x + 0.5 + (i % 2 ? 0.1 : -0.12), rows + 0.72 + i * 0.62]);
      decor = { trees: trees, bushes: bushes, flowers: flowers, fence: fence, stones: stones };
    }

    function clampTarget() { cam.gx = clamp(cam.gx, -2, G.cols + 2); cam.gz = clamp(cam.gz, -2, G.rows + 2); }
    function centerCamera() {
      if (!G.zones.length && !G.instances.length) {
        // empty lot: frame the stone entrance road + gate arch so the starter staff are in view
        cam.gx = G.entry.x - 0.2; cam.gz = G.entry.y - 4.2; cam.ppuT = 44;
      } else if (G.startMode === 'goshiwon') {
        // M3.2 — 작은 고시원 스타터: 건물 전체(벽·입구 길·아치까지)가 한 화면에 담기게 프레이밍
        let x1 = 99, z1 = 99, x2 = -1, z2 = -1;
        for (let i = 0; i < G.zones.length; i++) { const z = G.zones[i]; if (z.x1 < x1) x1 = z.x1; if (z.y1 < z1) z1 = z.y1; if (z.x2 > x2) x2 = z.x2; if (z.y2 > z2) z2 = z.y2; }
        for (let y = 0; y < G.rows; y++) for (let x = 0; x < G.cols; x++) if (G.tiles[y][x].wall || G.tiles[y][x].door) { if (x < x1) x1 = x; if (y < z1) z1 = y; if (x > x2) x2 = x; if (y > z2) z2 = y; }
        if (x2 < 0) { x1 = 0; z1 = 0; x2 = G.cols - 1; z2 = G.rows - 1; }
        const bx = x2 - x1 + 1, bz = z2 - z1 + 1;
        const fitW = (W - 10) / ((bx + bz + 1.4) * SQ);
        const fitH = (H - 120) / ((bx + bz + 2.0) * SQ * SEL + 2.6 * CEL);
        cam.gx = (x1 + x2 + 1) / 2;
        cam.gz = (z1 + z2 + 1) / 2 + 0.75;
        cam.ppuT = clamp(Math.min(fitW, fitH, 64), PPU_MIN, PPU_MAX);
      } else {
        cam.gx = G.cols / 2 - 1.6; cam.gz = G.rows / 2 + 1.2;
        cam.ppuT = clamp(PPU_BASE * 20 / Math.max(20, Math.max(G.cols, G.rows)), 32, 48);
      }
    }
    function centerOnTile(tx, ty) { cam.gx = tx; cam.gz = ty; clampTarget(); }
    function zoomStep(f) { if (f > 0) cam.ppuT = clamp(cam.ppuT / f, PPU_MIN, PPU_MAX); }
    /* M5.4 — 전체 풀샷(fitView) 목표값: 카메라 상태를 바꾸지 않고 목표만 계산 */
    function fitTarget() {
      const sv = { gx: cam.gx, gz: cam.gz, ppuT: cam.ppuT };
      centerCamera();
      const out = { gx: cam.gx, gz: cam.gz, ppuT: cam.ppuT };
      cam.gx = sv.gx; cam.gz = sv.gz; cam.ppuT = sv.ppuT;
      return out;
    }
    function focusTile(cx, cz, r) {
      cam.gx = cx; cam.gz = cz; clampTarget();
      if (cam.ppuT < 62) cam.ppuT = 62;
      focusFx = { x: cx, z: cz, r: (r > 0 ? r : 1), born: performance.now() / 1000 };
    }
    function rotateCam(dir) { void dir; /* pre-rendered isometric view is fixed azimuth */ }

    function resize() {
      const cw = viewport.clientWidth, ch = viewport.clientHeight;
      W = Math.max(1, cw > 0 ? cw : 390); H = Math.max(1, ch > 0 ? ch : 560);
      dpr = Math.min(2, (typeof window !== 'undefined' && window.devicePixelRatio) || 1);
      cv.width = Math.max(1, Math.floor(W * dpr)); cv.height = Math.max(1, Math.floor(H * dpr));
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }

    // ---- lighting / tint ----
    function lightAt(hour) {
      let a = M3_LIGHT_KEYS[0], b = M3_LIGHT_KEYS[M3_LIGHT_KEYS.length - 1];
      for (let i = 0; i < M3_LIGHT_KEYS.length - 1; i++) {
        if (hour >= M3_LIGHT_KEYS[i].h && hour <= M3_LIGHT_KEYS[i + 1].h) { a = M3_LIGHT_KEYS[i]; b = M3_LIGHT_KEYS[i + 1]; break; }
      }
      const t = b.h === a.h ? 0 : (hour - a.h) / (b.h - a.h);
      return { night: a.night + (b.night - a.night) * t };
    }
    function mix(a, b, t) { return a + (b - a) * t; }
    function tintLayer(op, r, g, b, a) {
      if (!(a > 0.004)) return;
      ctx.globalCompositeOperation = op;
      ctx.fillStyle = 'rgba(' + Math.round(r) + ',' + Math.round(g) + ',' + Math.round(b) + ',' + Math.min(1, a).toFixed(3) + ')';
      ctx.fillRect(0, 0, W, H);
      ctx.globalCompositeOperation = 'source-over';
    }

    // ---- world draw ----
    let doorAng = {};
    function instPose(inst) {
      const def = ITEM_BY_ID[inst.itemId];
      const sz = instSize(inst);
      let rOpt = inst.rot || 0, offX = 0, offZ = 0;
      if (def && def.placement === 'wall') {
        const cols = G.cols, rows = G.rows;
        const wN = inst.y > 0 && G.tiles[inst.y - 1][inst.x] && G.tiles[inst.y - 1][inst.x].wall;
        const wE = inst.x + sz.w < cols && G.tiles[inst.y][inst.x + sz.w] && G.tiles[inst.y][inst.x + sz.w].wall;
        const wS = inst.y + sz.h < rows && G.tiles[inst.y + sz.h][inst.x] && G.tiles[inst.y + sz.h][inst.x].wall;
        const wW = inst.x > 0 && G.tiles[inst.y][inst.x - 1] && G.tiles[inst.y][inst.x - 1].wall;
        if (wN) offZ -= 0.42;
        else if (wE) { offX += 0.42; rOpt += 1; }
        else if (wS) { offZ += 0.42; rOpt += 2; }
        else if (wW) { offX -= 0.42; rOpt += 3; }
        rOpt = ((rOpt % 4) + 4) % 4;
      }
      return { rOpt: rOpt, ax: inst.x + sz.w / 2 + offX, az: inst.y + sz.h / 2 + offZ, sz: sz };
    }
    function instHitAt(sx, sy) {
      const sc = cam.ppu / S;
      let best = null, bestD = -1e9;
      for (let i = 0; i < G.instances.length; i++) {
        const inst = G.instances[i];
        if (inst.state === 'pending_build' || inst.state === 'building') continue;
        const pose = instPose(inst);
        const p = project(pose.ax, 0, pose.az);
        const f = FR[itemFrameKey(inst.itemId, pose.rOpt)]; if (!f) continue;
        const x0 = p.x - f[5] * sc, y0 = p.y - f[6] * sc, x1 = x0 + f[3] * sc, y1 = y0 + f[4] * sc;
        if (sx >= x0 && sx <= x1 && sy >= y0 && sy <= y1) {
          const dd = pose.ax + pose.az;
          if (dd > bestD) { bestD = dd; best = inst; }
        }
      }
      return best;
    }
    // M3.1 — soft ground feathering so lawn tiles and the baked entrance arch melt into the terrain
    function drawSoftGround() {
      const a0 = project(-0.42, 0, -0.42), b0 = project(G.cols + 0.42, 0, -0.42);
      const c0 = project(G.cols + 0.42, 0, G.rows + 0.42), d0 = project(-0.42, 0, G.rows + 0.42);
      ctx.save();
      ctx.lineJoin = 'round';
      const passes = [[12, 0.05], [7, 0.07], [3.5, 0.10]];
      for (let k = 0; k < passes.length; k++) {
        ctx.strokeStyle = 'rgba(70,100,58,' + passes[k][1] + ')';
        ctx.lineWidth = passes[k][0];
        ctx.beginPath(); ctx.moveTo(a0.x, a0.y); ctx.lineTo(b0.x, b0.y); ctx.lineTo(c0.x, c0.y); ctx.lineTo(d0.x, d0.y); ctx.closePath(); ctx.stroke();
      }
      const ep = project(G.entry.x + 0.5, 0, G.entry.y + 0.5);
      const rx = Math.max(26, 1.5 * cam.ppu), ry = Math.max(10, 0.5 * cam.ppu);
      const gg = ctx.createRadialGradient(ep.x, ep.y + 1, 0, ep.x, ep.y + 1, rx);
      gg.addColorStop(0, 'rgba(32,52,30,0.34)');
      gg.addColorStop(0.5, 'rgba(32,52,30,0.16)');
      gg.addColorStop(1, 'rgba(32,52,30,0)');
      ctx.fillStyle = gg;
      ctx.beginPath(); ctx.ellipse(ep.x, ep.y + 2, rx, ry, 0, 0, Math.PI * 2); ctx.fill();
      // grass-coloured feather over the arch foot seam (hides pixel stair-stepping)
      const fg = ctx.createRadialGradient(ep.x, ep.y + ry * 0.2, rx * 0.55, ep.x, ep.y + ry * 0.2, rx * 1.08);
      fg.addColorStop(0, 'rgba(166,204,148,0)');
      fg.addColorStop(0.72, 'rgba(166,204,148,0.10)');
      fg.addColorStop(1, 'rgba(166,204,148,0)');
      ctx.fillStyle = fg;
      ctx.beginPath(); ctx.ellipse(ep.x, ep.y + ry * 0.2, rx * 1.08, ry * 1.05, 0, 0, Math.PI * 2); ctx.fill();
      ctx.restore();
    }
    // M5.0 — 바닥재/러그 공간 식별 오버레이 (Canvas 2D · 기존 아틀라스 무수정 · 용량 0KB)
    function m50Quad(x0, z0, x1, z1, y) {
      const yy = (y === undefined) ? 0.032 : y;
      return [project(x0, yy, z0), project(x1, yy, z0), project(x1, yy, z1), project(x0, yy, z1)];
    }
    function m50Trace(pts) { ctx.beginPath(); ctx.moveTo(pts[0].x, pts[0].y); for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i].x, pts[i].y); ctx.closePath(); }
    function m50FillRect(x0, z0, x1, z1, fill, alpha, stroke, lw, y) {
      const q = m50Quad(x0, z0, x1, z1, y);
      const xs = [q[0].x, q[1].x, q[2].x, q[3].x], ys = [q[0].y, q[1].y, q[2].y, q[3].y];
      if (Math.max.apply(null, xs) < -40 || Math.min.apply(null, xs) > W + 40 || Math.max.apply(null, ys) < -40 || Math.min.apply(null, ys) > H + 40) return;
      m50Trace(q);
      if (fill) { ctx.globalAlpha = (alpha === undefined ? 1 : alpha); ctx.fillStyle = fill; ctx.fill(); }
      if (stroke) { ctx.globalAlpha = 1; ctx.strokeStyle = stroke; ctx.lineWidth = lw || 1.4; ctx.stroke(); }
      ctx.globalAlpha = 1;
    }
    function drawZoneFloorDecor() {
      lastFloorDecor = [];
      if (!G || !G.zones || !G.zones.length) return;
      for (let i = 0; i < G.zones.length; i++) {
        const z = G.zones[i];
        const x0 = z.x1 + 0.03, x1 = z.x2 + 0.97, z0 = z.y1 + 0.03, z1 = z.y2 + 0.97;
        const w = x1 - x0, h = z1 - z0;
        if (z.type === 'corridor') {
          const alongX = w >= h;
          const t0 = alongX ? z0 + 0.13 : x0 + 0.13, t1 = alongX ? z1 - 0.13 : x1 - 0.13;
          if (alongX) {
            m50FillRect(x0 + 0.04, t0, x1 - 0.04, t1, '#d9b6a6', 0.62, '#c19684', 1.4);
            m50FillRect(x0 + 0.10, t0 + (t1 - t0) * 0.24, x1 - 0.10, t0 + (t1 - t0) * 0.36, '#f6e7da', 0.72);
            m50FillRect(x0 + 0.10, t0 + (t1 - t0) * 0.64, x1 - 0.10, t0 + (t1 - t0) * 0.76, '#f6e7da', 0.72);
          } else {
            m50FillRect(t0, z0 + 0.04, t1, z1 - 0.04, '#d9b6a6', 0.62, '#c19684', 1.4);
            m50FillRect(t0 + (t1 - t0) * 0.24, z0 + 0.10, t0 + (t1 - t0) * 0.36, z1 - 0.10, '#f6e7da', 0.72);
            m50FillRect(t0 + (t1 - t0) * 0.64, z0 + 0.10, t0 + (t1 - t0) * 0.76, z1 - 0.10, '#f6e7da', 0.72);
          }
          lastFloorDecor.push({ zone: z.id, type: 'corridor', kind: 'runner', color: '#d9b6a6' });
        } else if (z.type === 'room') {
          const gr = Math.max(1, Math.min(3, z.grade || 1));
          const col = gr === 1 ? '#CFE8F5' : (gr === 2 ? '#FBD8C7' : '#E2D4F4');
          const edge = gr === 1 ? '#9ccbe4' : (gr === 2 ? '#e9b39b' : '#c2a9e6');
          m50FillRect(x0, z0, x1, z1, null, 0, col, 2.2);
          m50FillRect(x0 + 0.42, z0 + 0.42, x1 - 0.42, z1 - 0.42, col, 0.55, edge, 1.2);
          m50FillRect(x0 + 0.56, z0 + 0.56, x1 - 0.56, z1 - 0.56, null, 0, 'rgba(255,255,255,0.85)', 1);
          lastFloorDecor.push({ zone: z.id, type: 'room', grade: gr, kind: 'rug', color: col });
        } else if (z.type === 'restaurant') {
          const half = 0.5;
          for (let c2 = 0; c2 < 2; c2++) {
            ctx.beginPath();
            for (let sz = z0; sz < z1 - 0.001; sz += half) {
              for (let sx = x0; sx < x1 - 0.001; sx += half) {
                const par = (Math.round(sx * 2) + Math.round(sz * 2)) % 2;
                if (par !== c2) continue;
                const q = m50Quad(sx, sz, Math.min(x1, sx + half), Math.min(z1, sz + half), 0.03);
                ctx.moveTo(q[0].x, q[0].y); ctx.lineTo(q[1].x, q[1].y); ctx.lineTo(q[2].x, q[2].y); ctx.lineTo(q[3].x, q[3].y); ctx.closePath();
              }
            }
            ctx.globalAlpha = c2 === 0 ? 0.42 : 0.34; ctx.fillStyle = c2 === 0 ? '#f3d9b6' : '#e8bf92'; ctx.fill();
          }
          ctx.globalAlpha = 1;
          m50FillRect(x0, z0, x1, z1, null, 0, '#e2b98a', 1.2);
          lastFloorDecor.push({ zone: z.id, type: 'restaurant', kind: 'check', color: '#f3d9b6' });
        } else if (z.type === 'lobby') {
          m50FillRect(x0 + 0.30, z0 + 0.30, x1 - 0.30, z1 - 0.30, '#fff6e4', 0.68, '#e2b955', 2);
          m50FillRect(x0 + 0.46, z0 + 0.46, x1 - 0.46, z1 - 0.46, null, 0, 'rgba(226,185,85,0.75)', 1);
          lastFloorDecor.push({ zone: z.id, type: 'lobby', kind: 'welcome', color: '#fff6e4' });
        }
      }
    }

    function drawGroundAndObjects(t, dt) {
      const cols = G.cols, rows = G.rows;
      const tc = tileCache;
      const sc = cam.ppu / S;
      const ring = 5;
      /* M6.6.1 — 5F 스카이 모드: 구름 바다·노을/별밤 배경 + 잔디·나무·울타리 제거 + 스카이라운지 통유리/난간 */
      const _sky = !!(typeof window !== 'undefined' && window.__HA_M661__ && typeof window.__HA_M661__.skyOn === 'function' && window.__HA_M661__.skyOn());
      // visible world bounds from screen corners
      const c0 = unproject(0, 0), c1 = unproject(W, 0), c2 = unproject(0, H), c3 = unproject(W, H);
      const minX = Math.floor(Math.min(c0.x, c1.x, c2.x, c3.x)) - 1, maxX = Math.ceil(Math.max(c0.x, c1.x, c2.x, c3.x)) + 1;
      const minZ = Math.floor(Math.min(c0.z, c1.z, c2.z, c3.z)) - 1, maxZ = Math.ceil(Math.max(c0.z, c1.z, c2.z, c3.z)) + 1;
      const gx0 = Math.max(-ring, minX), gx1 = Math.min(cols + ring, maxX);
      const gz0 = Math.max(-ring, minZ), gz1 = Math.min(rows + ring, maxZ);

      // outer meadow backdrop (M5.9 — 계절별 하늘·잔디 배경색 / M6.6.1 — 5F 스카이 배경)
      let _skyDrawn = false;
      if (_sky) { try { _skyDrawn = !!(window.__HA_M661__.skyBackdrop && window.__HA_M661__.skyBackdrop({ ctx: ctx, project: project, W: W, H: H, t: t, cam: cam, cols: cols, rows: rows })); } catch (eSkyB) {} }
      if (!_skyDrawn) {
        const _m59bd = (typeof window !== 'undefined' && window.__HA_M59_DRAW__ && window.__HA_M59_DRAW__.backdrop) ? window.__HA_M59_DRAW__.backdrop() : null;
        const fillDark = ctx.createLinearGradient(0, 0, 0, H);
        fillDark.addColorStop(0, _m59bd ? _m59bd[0] : '#b9dcae'); fillDark.addColorStop(1, _m59bd ? _m59bd[1] : '#a9d29f');
        ctx.fillStyle = fillDark; ctx.fillRect(0, 0, W, H);
      }

      // floors: ring grass first, then lot tiles
      if (!_sky) {
        for (let gy = gz0; gy <= gz1; gy++) {
          for (let gx = gx0; gx <= gx1; gx++) {
            if (gx >= 0 && gy >= 0 && gx < cols && gy < rows) continue;
            const p = project(gx + 0.5, 0, gy + 0.5);
            if (p.x < -90 || p.x > W + 90 || p.y < -70 || p.y > H + 70) continue;
            const r = Math.floor(m3Hash2(gx, gy, 7) * 4);
            blitKey('fl:grass:' + r, p.x, p.y, sc);
          }
        }
      }
      for (let gy = Math.max(0, gz0); gy <= Math.min(rows - 1, gz1); gy++) {
        for (let gx = Math.max(0, gx0); gx <= Math.min(cols - 1, gx1); gx++) {
          const p = project(gx + 0.5, 0, gy + 0.5);
          if (p.x < -90 || p.x > W + 90 || p.y < -70 || p.y > H + 70) continue;
          const ft = FL_NAMES[tc.floorIdx[gy * cols + gx]];
          if (_sky && ft === 'grass') { try { if (window.__HA_M661__.noteGrassSkip) window.__HA_M661__.noteGrassSkip(); } catch (eGS) {} continue; }
          const r = Math.floor(m3Hash2(gx, gy, 7) * 4);
          blitKey('fl:' + ft + ':' + r, p.x, p.y, sc);
        }
      }

      // M5.9 — 4계절 잔디 오버레이 + 바닥 디테일 (꽃·낙엽 더미·발자국) — 객체보다 아래
      if (!_sky) {
        try { if (typeof window !== 'undefined' && window.__HA_M59_DRAW__ && window.__HA_M59_DRAW__.ground) window.__HA_M59_DRAW__.ground({ ctx: ctx, project: project, cam: cam, sc: sc, W: W, H: H, cols: cols, rows: rows, tc: tc, FL_NAMES: FL_NAMES, gx0: gx0, gx1: gx1, gz0: gz0, gz1: gz1 }); } catch (eM59g) {}
      } else {
        try { if (window.__HA_M661__.skyGround) window.__HA_M661__.skyGround({ ctx: ctx, project: project, cam: cam, sc: sc, W: W, H: H, t: t, cols: cols, rows: rows }); } catch (eSkyG) {}
      }

      // M3.1 — soft feathered lot rim + contact shadow / feather under the entrance arch
      if (!_sky) drawSoftGround();
      drawZoneFloorDecor();

      // zones: translucent fills + borders (ground level, under objects)
      for (let zi = 0; zi < G.zones.length; zi++) {
        const z = G.zones[zi]; const zt = ZONE_TYPES[z.type];
        const valid = z.status === 'valid';
        const col = valid ? zt.color : '#c94c38';
        const a = project(z.x1, 0.02, z.y1), b = project(z.x2 + 1, 0.02, z.y1), c = project(z.x2 + 1, 0.02, z.y2 + 1), d = project(z.x1, 0.02, z.y2 + 1);
        if (Math.max(a.x, b.x, c.x, d.x) < -60 || Math.min(a.x, b.x, c.x, d.x) > W + 60) continue;
        if (Math.max(a.y, b.y, c.y, d.y) < -60 || Math.min(a.y, b.y, c.y, d.y) > H + 60) continue;
        ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.lineTo(c.x, c.y); ctx.lineTo(d.x, d.y); ctx.closePath();
        ctx.fillStyle = col; ctx.globalAlpha = valid ? 0.13 : 0.07; ctx.fill(); ctx.globalAlpha = 1;
        ctx.strokeStyle = col; ctx.globalAlpha = valid ? 0.85 : 0.8; ctx.lineWidth = 2;
        ctx.stroke(); ctx.globalAlpha = 1;
        // corner posts
        const cs = [[z.x1, z.y1], [z.x2 + 1, z.y1], [z.x1, z.y2 + 1], [z.x2 + 1, z.y2 + 1]];
        ctx.fillStyle = col;
        for (let k = 0; k < 4; k++) { const p = project(cs[k][0], 0.06, cs[k][1]); ctx.beginPath(); ctx.arc(p.x, p.y, 2.4, 0, Math.PI * 2); ctx.fill(); }
      }

      // grid lines in build/zone modes (under objects)
      /* M6.6.1 — 5F 스카이라운지 바닥 무드 조명·벨벳 라운지 러그·화분·스탠드 조명 (가구 아래 레이어) */
      if (_sky) { try { if (window.__HA_M661__.floorDecor) window.__HA_M661__.floorDecor({ ctx: ctx, project: project, cam: cam, sc: sc, W: W, H: H, t: t }); } catch (eSkyF) {} }
      const showGrid = (mode === 'build' || mode === 'zone') && cam.ppu < 110;
      if (showGrid) {
        ctx.strokeStyle = 'rgba(70,52,34,0.16)'; ctx.lineWidth = 1;
        ctx.beginPath();
        const x0 = Math.max(0, gx0), x1 = Math.min(cols, gx1 + 1), z0 = Math.max(0, gz0), z1 = Math.min(rows, gz1 + 1);
        for (let x = x0; x <= x1; x++) { const p1 = project(x, 0.01, z0), p2 = project(x, 0.01, z1); ctx.moveTo(p1.x, p1.y); ctx.lineTo(p2.x, p2.y); }
        for (let y = z0; y <= z1; y++) { const p1 = project(x0, 0.01, y), p2 = project(x1, 0.01, y); ctx.moveTo(p1.x, p1.y); ctx.lineTo(p2.x, p2.y); }
        ctx.stroke();
      }

      // collect depth-sorted drawables (M3.1: viewport-culled + deterministic uid tie-breaker)
      const list = [];
      let culledN = 0;
      // walls & doors
      for (let i = 0; i < tc.walls.length; i++) {
        const w = tc.walls[i]; const x = w[0], y = w[1];
        if (x < gx0 - 1 || x > gx1 + 1 || y < gz0 - 1 || y > gz1 + 1) { culledN++; continue; }
        const p = project(x + 0.5, 0, y + 0.5);
        if (!inViewRect(p.x - 70, p.y - 140, 140, 190, 110)) { culledN++; continue; }
        list.push({ d: x + y + 1, t: 0, u: 'w:' + x + ',' + y, k: 'wall', sx: p.x, sy: p.y, key: 'wall:' + w[2] + ':' + w[3], wx: x, wy: y, wdoor: 0 });
      }
      for (let i = 0; i < tc.doors.length; i++) {
        const d = tc.doors[i]; const x = d[0], y = d[1], horiz = d[2];
        if (x < gx0 - 1 || x > gx1 + 1 || y < gz0 - 1 || y > gz1 + 1) { culledN++; continue; }
        const p = project(x + 0.5, 0, y + 0.5);
        if (!inViewRect(p.x - 70, p.y - 140, 140, 190, 110)) { culledN++; continue; }
        // door swing smoothing
        const dk = x + ',' + y;
        let da = doorAng[dk]; if (!da) da = doorAng[dk] = { ang: 0 };
        let near = false;
        for (let gi = 0; gi < G.guests.length; gi++) { const g = G.guests[gi]; if (m61ViewSameFloor(g) && Math.abs(g.x - x) < 1.1 && Math.abs(g.y - y) < 1.1) { near = true; break; } }
        if (!near) for (let si = 0; si < G.staff.length; si++) { const s = G.staff[si]; if (m61ViewSameFloor(s) && Math.abs(s.x - x) < 1.1 && Math.abs(s.y - y) < 1.1) { near = true; break; } }
        const target = near ? -1.35 : 0;
        da.ang += (target - da.ang) * Math.min(1, dt * 9);
        const st = clamp(Math.round(-da.ang / 0.3375), 0, 4);
        list.push({ d: x + y + 1, t: 0, u: 'd:' + x + ',' + y, k: 'wall', sx: p.x, sy: p.y, key: 'door:' + (horiz ? 'h' : 'v') + ':' + st, wx: x, wy: y, wdoor: 1 });
      }
      // fence
      buildDecor();
      if (!_sky) {
        for (let i = 0; i < decor.fence.length; i++) {
          const f = decor.fence[i];
          const p = project(f[0], 0, f[1]);
          if (!inViewRect(p.x - 90, p.y - 90, 180, 140, 100)) { culledN++; continue; }
          list.push({ d: f[0] + f[1], t: 0, u: 'f:' + i, k: 'decor', sx: p.x, sy: p.y, key: 'fence', flip: !f[2], fxScale: f[3] });
        }
        // trees, bushes, flowers
        const decoKinds = [['bushes', 1], ['flowers', 1], ['trees', 1]];
        for (let dk = 0; dk < decoKinds.length; dk++) {
          const arr = decor[decoKinds[dk][0]];
          for (let i = 0; i < arr.length; i++) {
            const a = arr[i];
            const p = project(a[0], 0, a[1]);
            if (!inViewRect(p.x - 110, p.y - 150, 220, 220, 100)) { culledN++; continue; }
            list.push({ d: a[0] + a[1], t: 0, u: 't:' + decoKinds[dk][0] + ':' + i, k: 'decor', sx: p.x, sy: p.y, key: a[2] });
          }
        }
        // stepping stones near entry
        for (let i = 0; i < decor.stones.length; i++) {
          const s = decor.stones[i];
          const p = project(s[0], 0, s[1]);
          if (!inViewRect(p.x - 60, p.y - 50, 120, 100, 80)) { culledN++; continue; }
          list.push({ d: s[0] + s[1] - 0.5, t: 0, u: 'st:' + i, k: 'decor', sx: p.x, sy: p.y, key: 'stone' });
        }
      } else {
        try { if (window.__HA_M661__.noteDecorSkip) window.__HA_M661__.noteDecorSkip(decor.fence.length + decor.trees.length + decor.bushes.length + decor.flowers.length + decor.stones.length); } catch (eDS) {}
      }
      // instances (furniture)
      for (let i = 0; i < G.instances.length; i++) {
        const inst = G.instances[i];
        const def = ITEM_BY_ID[inst.itemId]; if (!def) continue;
        const pose = instPose(inst);
        const ax = pose.ax, az = pose.az, rOpt = pose.rOpt, sz = pose.sz;
        const p = project(ax, 0, az);
        const ff = FR[itemFrameKey(inst.itemId, rOpt)];
        const bw = ff ? ff[3] * sc : 160, bh = ff ? ff[4] * sc : 200;
        const bx = p.x - (ff ? ff[5] * sc : 80), by = p.y - (ff ? ff[6] * sc : 120);
        if (!inViewRect(bx, by, bw, bh, 120)) { culledN++; continue; }
        list.push({ d: ax + az, t: 1, u: inst.uid, k: 'item', inst: inst, sx: p.x, sy: p.y, key: itemFrameKey(inst.itemId, rOpt), sz: sz, fpW: sz.w, fpH: sz.h, phase: (inst.uid.length * 7 + i) % 6 });
      }
      // characters
      const cdraw = [];
      for (let i = 0; i < G.guests.length; i++) {
        const g = G.guests[i];
        if (!m61ViewSameFloor(g)) continue;
        const st = charState(g.id, g.x, g.y, dt);
        const ax = st.vx + 0.5, az = st.vz + 0.5;
        const p = project(ax, 0, az);
        cdraw.push({ d: ax + az + 0.32, t: 2, u: 'c:' + g.id, k: 'char', sx: p.x, sy: p.y, key: charFrameKey('guest:' + g.kindId, st.dir), baseKey: 'guest:' + g.kindId, dir: st.dir, bob: st.bob, tilt: st.tilt, moving: st.moving, speed: st.speed, working: false, kind: 'guest', id: g.id, phase: st.phase, amp: st.amp });
      }
      for (let i = 0; i < G.staff.length; i++) {
        const s = G.staff[i];
        if (!m61ViewSameFloor(s)) continue;
        /* M5.4 — 프런트 직원은 데스크 안쪽 슬롯(벽과 상판 사이)에 서서 상반신만 내민다: 시각 위치·깊이 덮어쓰기 */
        let sx0 = s.x, sy0 = s.y, dOver = null, m58chefSlot = false;
        try {
          if (s.m45Desk && s.m45Desk.inside && typeof s.m45Desk.wx === 'number' && s.m45AtDesk) {
            sx0 = s.m45Desk.wx - 0.5; sy0 = s.m45Desk.wz - 0.5;
            if (typeof findFrontDesk === 'function') {
              const fd0 = findFrontDesk();
              if (fd0) { const pp0 = instPose(fd0); dOver = (pp0.ax + pp0.az) - 0.03; }
            }
          }
          /* M5.8 — 요리사(chef)는 조리대 안쪽 가상 슬롯(벽/조리대 뒤 → 요리사 → 조리대 상판 순서)에 상주 */
          if (s.m58Chef && s.m58Chef.vslot && typeof s.m58Chef.wx === 'number' && typeof s.m58Chef.wz === 'number' && s.m58Chef.stationUid) {
            const stn0 = (typeof instByUid === 'function') ? instByUid(s.m58Chef.stationUid) : null;
            if (stn0) {
              sx0 = s.m58Chef.wx - 0.5; sy0 = s.m58Chef.wz - 0.5;
              const pcs = instPose(stn0); dOver = (pcs.ax + pcs.az) - 0.03; m58chefSlot = true;
            }
          }
        } catch (eM54sv) {}
        const st = charState(s.id, sx0, sy0, dt, s.facing);
        const ax = st.vx + 0.5, az = st.vz + 0.5;
        const p = project(ax, 0, az);
        let si = 0;
        try { si = Math.max(0, (typeof HAIR_STYLES !== 'undefined' ? HAIR_STYLES : ['short', 'bun', 'bob', 'spiky']).indexOf(s.profile && s.profile.style)); } catch (e) {}
        /* M6.0 — 요리사는 기존 흰 조리복·조리모 스프라이트(staff:server) · 서빙(server) 「콩이」는 전용 3D 아틀라스(kong:<dir> / kongs:<dir> 서빙)
           M6.6.2 [동명님 #15339] — 전 직종 수인(사람 모양 동물) 3D 아틀라스(anthro:<role>:<dir>)로 통일. 서빙(server)만 콩이 유지 */
        const roleKey = staffSpriteRole(s.role);
        const isKong = (s.role === 'server');
        let kongBase = 'kong';
        try { if (isKong && typeof window !== 'undefined' && window.__HA_M60__ && window.__HA_M60__.kongBase) kongBase = window.__HA_M60__.kongBase(s) || 'kong'; } catch (eKBase) {}
        const anthroRole = staffAnthroRole(s.role);
        const baseKey = isKong ? kongBase : staffBaseKey(s.role);
        cdraw.push({ d: (dOver !== null ? dOver : (ax + az + 0.32)), t: 2, u: 'c:' + s.id, k: 'char', sx: p.x, sy: p.y, key: charFrameKey(baseKey, st.dir), baseKey: baseKey, dir: st.dir, bob: st.bob, tilt: st.tilt, moving: st.moving, speed: st.speed, working: s.state === 'working', kind: 'staff', id: s.id, role: s.role, kong: isKong, anthro: !isKong, m58chefSlot: m58chefSlot, m54inside: (dOver !== null && !m58chefSlot), yLift: (dOver !== null ? (m58chefSlot ? 0.58 : 0.26) : 0), phase: st.phase, amp: st.amp });
      }
      for (let i = 0; i < cdraw.length; i++) {
        const c = cdraw[i];
        if (!inViewRect(c.sx - 80, c.sy - 150, 160, 190, 100)) { culledN++; continue; }
        list.push(c);
      }

      // M3.1 — depth key: (x+z) → layer → stable uid tie-breaker (GPT #312-2)
      list.sort(function (a, b) {
        const dd = a.d - b.d; if (dd) return dd;
        const tt = a.t - b.t; if (tt) return tt;
        const au = a.u || '', bu = b.u || '';
        return au < bu ? -1 : (au > bu ? 1 : 0);
      });
      lastCull = { objects: list.length, culled: culledN, tiles: (gx1 - gx0 + 1) * (gz1 - gz0 + 1), drawn: 0 };

      // draw sorted
      const yOff = 0;
      lastDrawOrder = [];
      for (let i = 0; i < list.length; i++) {
        const o = list[i];
        if (lastDrawOrder.length < 220) lastDrawOrder.push({ k: o.k, u: o.u, d: Math.round(o.d * 1000) / 1000, id: o.id || null });
        if (o.k === 'wall') {
          let _m661w = false;
          if (_sky) { try { _m661w = !!(window.__HA_M661__.drawWall && window.__HA_M661__.drawWall({ ctx: ctx, project: project, cam: cam, t: t, sc: sc, W: W, H: H, x: o.wx, y: o.wy, door: !!o.wdoor, sx: o.sx, sy: o.sy, syScale: wallScaleY })); } catch (eM661w) {} }
          /* M6.7.14 4성급 1F 회전문 훅(문 타일 depth 자리) */
          let _m6714d = false;
          if (!_sky && o.wdoor === 1 && typeof window !== 'undefined' && window.__HA_M6712_DOOR_DRAW__) {
            try { _m6714d = !!window.__HA_M6712_DOOR_DRAW__({ ctx: ctx, project: project, cam: cam, t: t, sc: sc, W: W, H: H, x: o.wx, y: o.wy, sx: o.sx, sy: o.sy, syScale: wallScaleY }); } catch (eM6714d) {}
          }
          if (!_m661w && !_m6714d) blitKey(o.key, o.sx, o.sy, sc, { syScale: wallScaleY });
        } else if (o.k === 'decor') {
          let _m59dec = false;
          try { if (typeof window !== 'undefined' && window.__HA_M59_DRAW__ && window.__HA_M59_DRAW__.decor) _m59dec = !!window.__HA_M59_DRAW__.decor({ ctx: ctx, o: o, sc: sc, t: t }); } catch (eM59d) {}
          if (!_m59dec) {
            if (o.key === 'fence') blitKey('fence', o.sx, o.sy, sc, { flip: o.flip, sxScale: o.fxScale });
            else blitKey(o.key, o.sx, o.sy, sc);
          }
        } else if (o.k === 'item') {
          drawInstance(o, t, dt, sc);
          if (typeof window !== 'undefined' && window.__HA_M51_DRAW__) { try { window.__HA_M51_DRAW__.item({ ctx: ctx, project: project, cam: cam, t: t, sc: sc, inst: o.inst, sx: o.sx, sy: o.sy, W: W, H: H }); } catch (eM51i) {} }
        } else if (o.k === 'char') {
          // M5.2 — 착좌·와상 포즈 중인 손님은 서 있는 스프라이트를 숨기고 가구 훅에서 포즈로 그린다
          let m52Posed = false;
          try { if (o.kind === 'guest' && typeof window !== 'undefined' && window.__HA_M52__ && window.__HA_M52__.charSkip) m52Posed = !!window.__HA_M52__.charSkip(o, t); } catch (eM52s) {}
          if (!m52Posed) {
          // M3.5 — 발 디딤 높이에 따른 그림자 크기 연동 + 걷기 바운스/방향 기울기 + 작업 중 몸 리듬
          const shW = 0.58 * (o.moving ? Math.max(0.72, 1 - Math.abs(o.bob) * 2.6) : 1);
          drawShadow(o.sx, o.sy + 0.02 * cam.ppu, shW, (o.m58chefSlot ? 0.45 : 0.85));
          /* M6.5 [#13778] 걷기 프레임(절차적 2~4포즈) — 좌/우 발 교차 셰도우 + 상체 좌우 스웨이(팔 흔들) + 스쿼시 */
          const _ph = (typeof o.phase === 'number') ? o.phase : 0;
          const _wAmp = (o.moving && typeof o.amp === 'number') ? Math.min(1, o.amp) : 0;
          const _sw = Math.sin(_ph), _sw2 = Math.sin(_ph * 2);
          if (_wAmp > 0.08) {
            try {
              const _fo = _sw * 0.115 * cam.ppu * _wAmp;
              ctx.save();
              ctx.fillStyle = 'rgba(70,48,26,0.26)';
              ctx.beginPath(); ctx.ellipse(o.sx + _fo, o.sy + 0.015 * cam.ppu, 0.075 * cam.ppu, 0.03 * cam.ppu, 0, 0, Math.PI * 2); ctx.fill();
              ctx.globalAlpha = 0.65;
              ctx.beginPath(); ctx.ellipse(o.sx - _fo, o.sy + 0.015 * cam.ppu, 0.065 * cam.ppu, 0.026 * cam.ppu, 0, 0, Math.PI * 2); ctx.fill();
              ctx.restore();
            } catch (eWf) {}
          }
          let bobPx = o.bob * cam.ppu;
          if (o.working) bobPx += Math.abs(Math.sin(t * 6.5 + o.sx * 0.03)) * 0.022 * cam.ppu;
          const _swayPx = _wAmp ? (_sw * 0.032 * cam.ppu * _wAmp) : 0;
          const _walkSq = _wAmp ? (1 - Math.abs(_sw2) * 0.05 * _wAmp) : 1;
          const _walkTilt = o.tilt + (_wAmp ? _sw * 0.045 * _wAmp : 0);
          /* M6.0 — 콩이도 다른 손님·직원과 같은 3D 베이크 아틀라스 스프라이트(kong:<dir> / kongs:<dir>)를 그대로 블릿 */
          /* M6.7.15 — 스파 테라피스트 전용 프레임(걷기 w0/w1 · 케어 c0..c5) 선택 훅 */
          if (o.kind === 'staff' && o.role === 'spatherapist' && typeof window !== 'undefined' && window.__HA_M6715_FRAME__) { try { var _m6715k = window.__HA_M6715_FRAME__(o, t); if (_m6715k) o.key = _m6715k; } catch (eM6715f) {} }
          const _blitOk = blitKey(o.key, o.sx + _swayPx, o.sy - bobPx + yOff - (o.yLift || 0) * CEL * cam.ppu, sc, { rot: _walkTilt, syScale: _walkSq });
          try {
            const _who = (o.kind === 'staff') ? String(o.role || 'staff') : 'guest';
            M3_CHAR_DRAW[_who] = (M3_CHAR_DRAW[_who] || 0) + 1;
            if (_blitOk) M3_CHAR_OK[_who] = (M3_CHAR_OK[_who] || 0) + 1;
            else M3_CHAR_MISS[_who] = (M3_CHAR_MISS[_who] || 0) + 1;
          } catch (eCD) {}
          drawCharWork(o, t, dt);
          if (o.kong) {
            try {
              if (typeof window !== 'undefined' && window.__HA_M60__ && window.__HA_M60__.kongDrawStat && window.__HA_M58__ && window.__HA_M58__.kongDrawStat) {
                var _ksInfo = window.__HA_M60__.kongDrawStat(o, cam.ppu, o.sy - bobPx + yOff - (o.yLift || 0) * CEL * cam.ppu);
                if (_ksInfo) window.__HA_M58__.kongDrawStat(_ksInfo);
              }
            } catch (eKStat) {}
          }
          if (typeof window !== 'undefined' && window.__HA_M51_DRAW__) { try { window.__HA_M51_DRAW__.char({ ctx: ctx, project: project, cam: cam, t: t, sc: sc, o: o, sx: o.sx, sy: o.sy - bobPx + yOff - (o.yLift || 0) * CEL * cam.ppu, W: W, H: H }); } catch (eM51c) {} }
          // M3.5 — 걷는 동안 진행 방향을 가리키는 작은 발끝 먼지(속도 비례)
          if (o.moving && o.speed > 0.6) {
            const v = CHAR_DIR_VEC[o.dir];
            const dust = (o.speed - 0.6) / 2.2;
            ctx.save();
            ctx.globalAlpha = 0.16 * Math.min(1, dust) * (0.5 + 0.5 * Math.abs(Math.sin((o.bob || 0) * 90 + 1)));
            ctx.fillStyle = '#fff8e6';
            ctx.beginPath(); ctx.ellipse(o.sx - v.x * 0.12 * cam.ppu, o.sy - 2 - v.y * 0.03 * cam.ppu, 0.09 * cam.ppu, 0.045 * cam.ppu, 0, 0, Math.PI * 2); ctx.fill();
            ctx.restore();
          }
          }
        }
        lastCull.drawn++;
      }

      // M3.1 — entrance arch/sign drawn on the topmost world layer so nothing hides behind it (Pickle #1 / Muse #311-1)
      if (!_sky) {
        const ap = project(G.entry.x + 0.5, 0, G.entry.y + 0.5);
        if (inViewRect(ap.x - 110, ap.y - 170, 220, 220, 80)) {
          let _m59arch = false;
          try { if (typeof window !== 'undefined' && window.__HA_M59_DRAW__ && window.__HA_M59_DRAW__.decor) _m59arch = !!window.__HA_M59_DRAW__.decor({ ctx: ctx, o: { key: 'arch', sx: ap.x, sy: ap.y, u: 'arch' }, sc: sc, t: t }); } catch (eM59a) {}
          if (!_m59arch) blitKey('arch', ap.x, ap.y, sc);
        }
      }
    }

    // ==================================================================
    // M3.5 — 캐릭터 8방향 시선 + 부드러운 이동(보간) + 속도 연동 걸음 리듬
    //  - 동명님: "지금 애들또 가는방향과 케릭방향 다르고 움직임 부자연스럽고"
    //  - 스프라이트는 베이킹 시 방향 d(0..7) = Y축 d*45° 회전(정면=+z)으로 8종이 구워져 있다.
    //  - 월드 이동 (dx,dz) → 화면 이동은 x' = dx - dz, y' = (dx + dz) * SEL.
    //    같은 식으로 각 방향 d의 화면 시선 벡터를 만들어, 이동 벡터와 가장 잘 맞는 방향을 고른다.
    //    (반전 flip은 이제 쓰지 않는다 — 8방향 스프라이트가 실제로 그 방향을 바라본다)
    // ==================================================================
    const charStates = {};
    const CHAR_DIRS_N = 8;
    const CHAR_DIR_VEC = [];
    for (let cd = 0; cd < CHAR_DIRS_N; cd++) {
      const ca = cd * Math.PI / 4;
      const vx0 = Math.sin(ca) - Math.cos(ca), vy0 = (Math.sin(ca) + Math.cos(ca)) * SEL;
      const vl = Math.hypot(vx0, vy0) || 1;
      CHAR_DIR_VEC.push({ x: vx0 / vl, y: vy0 / vl });
    }
    /* M6.6 [동명님 #14925] — 전담 직원 4종(bartender·gymkeeper·dj·loungemgr)은 전용 아틀라스가 없어
       기존 스프라이트를 역할별로 매핑한다(chef → server). 매핑이 없으면 reception 폴백. */
    const STAFF_SPRITE_ROLE = { chef: 'server', bartender: 'reception', gymkeeper: 'cleaner', dj: 'builder', loungemgr: 'reception' };
    function staffSpriteRole(role) { return STAFF_SPRITE_ROLE[role] || role; }
    /* M6.6.2 [동명님 #15339] — 게임 직종(role) → 수인 3D 아틀라스 키. 10직종 매핑 누락 0(투명인간 0) */
    const STAFF_ANTHRO_ROLE = { reception: 'front', cleaner: 'clean', chef: 'chef', repair: 'repair', builder: 'build', bartender: 'bartender', gymkeeper: 'gymkeeper', dj: 'dj', loungemgr: 'loungemgr', server: 'serve' };
    function staffAnthroRole(role) { return STAFF_ANTHRO_ROLE[role] || 'front'; }
    /* M6.7.15 — 스파 테라피스트는 전용 아틀라스(spt:<dir> · 걷기/케어 포즈)를 쓴다 */
    function staffBaseKey(role) { return role === 'spatherapist' ? 'spt' : ('anthro:' + staffAnthroRole(role)); }
    function charFrameKey(baseKey, dir) {
      const k = baseKey + ':' + (dir | 0);
      if (FR[k]) return k;
      if (FR[baseKey + ':0']) return baseKey + ':0';
      if (FR[baseKey]) return baseKey;
      /* M6.6.2 — 알 수 없는 anthro:* 키는 anthro:front(롭이어 토끼) 로 안전 폴백 */
      if (typeof baseKey === 'string' && baseKey.indexOf('anthro:') === 0) {
        const fb = 'anthro:front';
        if (FR[fb + ':' + (dir | 0)]) return fb + ':' + (dir | 0);
        if (FR[fb + ':0']) return fb + ':0';
        if (FR[fb]) return fb;
      }
      /* M6.6 [동명님 #14925] — 알 수 없는 staff:* 키는 staff:reception:0 으로 안전 폴백 */
      if (typeof baseKey === 'string' && baseKey.indexOf('staff:') === 0) {
        const fb = 'staff:reception:0';
        if (FR[fb + ':' + (dir | 0)]) return fb + ':' + (dir | 0);
        if (FR[fb + ':0']) return fb + ':0';
        if (FR[fb]) return fb;
        if (FR['staff:reception:0:0']) return 'staff:reception:0:0';
      }
      return baseKey;
    }
    function charDirScore(dir, ux, uy) { const v = CHAR_DIR_VEC[dir]; return v.x * ux + v.y * uy; }
    const M3_DIR_STAT = { samples: 0, switches: 0, maxGap: 0, hist: [0, 0, 0, 0, 0, 0, 0, 0] };
    function charHashPhase(id) {
      const s = String(id); let h = 0;
      for (let i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) | 0;
      return ((h >>> 0) % 628) / 100;   // 0..6.28 — 캐릭터마다 다른 발걸음 위상(동시에 통통 뛰지 않게)
    }
    const M34_WORK_ACCENT = { reception: 'front', cleaner: 'clean', builder: 'build', repair: 'repair', server: 'serve', chef: 'cook', bartender: 'bartender', gymkeeper: 'gym', dj: 'dj', loungemgr: 'lounge' };
    const M65_MOTION_ROLES = { bartender: 1, gymkeeper: 1, dj: 1, loungemgr: 1 };
    function charState(id, x, y, dt, facing) {
      let st = charStates[id];
      if (!st) st = charStates[id] = { vx: x, vz: y, pvx: x, pvz: y, dir: 1, phase: charHashPhase(id), amp: 0, speed: 0, bob: 0, moving: false, tilt: 0 };
      const step = Math.min(0.06, Math.max(0.001, dt || 0.016));
      // 순간이동(새 게임·슬롯 전환·리로드)은 보간하지 않고 바로 붙인다
      if (Math.hypot(x - st.vx, y - st.vz) > 1.8) { st.vx = x; st.vz = y; st.pvx = x; st.pvz = y; st.speed = 0; st.amp = 0; }
      // M6.3 [P0] 보간(코너 둥글게)이 벽 모서리를 시각적으로 뚫지 않도록 — 벽 타일을 가로지르면 즉시 스냅
      try {
        if (typeof window !== 'undefined' && window.__HA_M63_VIS_BLOCK__ && (Math.abs(x - st.vx) + Math.abs(y - st.vz)) > 0.02) {
          if (window.__HA_M63_VIS_BLOCK__(st.vx, st.vz, x, y)) { st.vx = x; st.vz = y; }
        }
      } catch (eVG) {}
      // 부드러운 추적(코너를 둥글게 돈다) — 13/s 시정수 ≈ 0.08초
      const kk = 1 - Math.exp(-step * 13);
      st.vx += (x - st.vx) * kk;
      st.vz += (y - st.vz) * kk;
      if (Math.abs(x - st.vx) < 0.0015) st.vx = x;
      if (Math.abs(y - st.vz) < 0.0015) st.vz = y;
      const mx = st.vx - st.pvx, mz = st.vz - st.pvz;
      let sp = Math.hypot(mx, mz) / step;             // tiles / s
      if (sp < 0.12) sp = 0;
      st.speed += (sp - st.speed) * Math.min(1, step * 12);
      if (st.speed < 0.05) st.speed = 0;
      st.moving = st.speed > 0.25;
      // 이동의 화면 투영 방향 → 8방향 중 가장 잘 맞는 시선(히스테리시스로 미세 진동 시 안 뒤집힘)
      if (sp > 0.12) {
        const sxv = mx - mz, syv = (mx + mz) * SEL;
        const sl = Math.hypot(sxv, syv);
        if (sl > 1e-7) {
          const ux = sxv / sl, uy = syv / sl;
          let bestD = st.dir, bestS = -2;
          for (let d = 0; d < CHAR_DIRS_N; d++) { const sc = charDirScore(d, ux, uy); if (sc > bestS) { bestS = sc; bestD = d; } }
          const curS = charDirScore(st.dir, ux, uy);
          // 히스테리시스 0.09 — 미세 진동으로 좌우가 깜빡이지 않게
          if (bestD !== st.dir && bestS > curS + 0.09) { st.dir = bestD; M3_DIR_STAT.switches++; }
          const nowS = charDirScore(st.dir, ux, uy);
          M3_DIR_STAT.samples++;
          M3_DIR_STAT.hist[st.dir] = (M3_DIR_STAT.hist[st.dir] || 0) + 1;
          if (bestS - nowS > M3_DIR_STAT.maxGap) M3_DIR_STAT.maxGap = bestS - nowS;
        }
      }
      // M4.6 — 서 있는 동안 지정된 시선(프런트 직원 → 데스크 손님 방향)을 바라보게
      if (sp <= 0.12 && facing && typeof facing.x === 'number' && typeof facing.y === 'number') {
        const fsx = facing.x - facing.y, fsy = (facing.x + facing.y) * SEL;
        const fl = Math.hypot(fsx, fsy);
        if (fl > 1e-7) {
          const fux = fsx / fl, fuy = fsy / fl;
          let fd = st.dir, fb = -2;
          for (let d = 0; d < CHAR_DIRS_N; d++) { const sc = charDirScore(d, fux, fuy); if (sc > fb) { fb = sc; fd = d; } }
          if (fd !== st.dir) { st.dir = fd; M3_DIR_STAT.switches++; }
        }
      }
      if (st.moving) {
        st.phase += step * Math.max(5.5, Math.min(17, st.speed * 5.2));
        st.amp += (Math.min(1, st.speed / 2.3) - st.amp) * Math.min(1, step * 12);
        st.bob = Math.abs(Math.sin(st.phase)) * 0.06 * st.amp;
        st.tilt = Math.sin(st.phase) * 0.05 * st.amp + CHAR_DIR_VEC[st.dir].x * 0.028 * st.amp;   // 좌우 흔들림 + 진행 방향 약한 기울기
      } else {
        st.phase += step * 2.1;
        st.amp += (0 - st.amp) * Math.min(1, step * 8);
        st.bob = 0.012 + Math.sin(st.phase) * 0.009;          // 잔잔한 호흡
        st.tilt = Math.sin(st.phase * 0.8) * 0.012;
      }
      st.pvx = st.vx; st.pvz = st.vz;
      return st;
    }
    // 그려지는 위치(보간된 위치) — 이름표·게이지·말풍선·탭 판정도 캐릭터가 실제 그려진 자리에 맞춘다
    function charVis(id, x, y) { const st = charStates[id]; return st ? { x: st.vx, z: st.vz } : { x: x, z: y }; }

    // M3.4 — 직업별 행동 애니메이션 (작업 중에만: 프라이팬 들썩·스패너 회전·빗자루 스윙·망치 바운스·종 흔들)
    function drawCharWork(o, t, dt) {
      if (o.kind !== 'staff') return;
      let s = null;
      try { s = staffById(o.id); } catch (e0) { return; }
      if (!s) return;
      const j = s.jobId ? jobById(s.jobId) : null;
      const working = s.state === 'working' && !!j;
      const frontBusy = s.role === 'reception' && !working && (typeof m34GuestAtCheckin === 'function' && m34GuestAtCheckin());
      /* M6.5 [#13778/GPT #545] 헬스·DJ·라운지·바텐더 직원은 idle 이어도 작업 모션(스트레칭/DJ 스크래치/서빙 바운스) 상시 */
      const roleMotion = !!M65_MOTION_ROLES[s.role];
      if (!working && !frontBusy && !roleMotion) return;
      const ppu = cam.ppu;
      const acc = M34_WORK_ACCENT[s.role] || 'front';
      const sx = o.sx, sy = o.sy;
      const hx = sx + 0.34 * ppu, hy = sy - 0.40 * ppu;
      ctx.save();
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      if (acc === 'dj') {
        /* M6.5 — DJ 스크래치: 💿 좌우 회전 + 음표 상승 */
        const sc1 = Math.sin(t * 10.5);
        ctx.font = Math.round(0.30 * ppu) + 'px serif';
        ctx.save(); ctx.translate(hx, hy + 0.02 * ppu); ctx.rotate(sc1 * 0.55); ctx.fillText('💿', 0, 0); ctx.restore();
        for (let k = 0; k < 2; k++) {
          const ph = (t * 0.8 + k * 0.5) % 1;
          ctx.globalAlpha = (1 - ph) * 0.8;
          ctx.font = Math.round(0.17 * ppu) + 'px serif';
          ctx.fillText(k ? '♫' : '♪', hx + Math.sin(t * 4 + k * 2) * 0.12 * ppu, hy - 0.14 * ppu - ph * 0.30 * ppu);
        }
        ctx.globalAlpha = 1;
      } else if (acc === 'gym') {
        /* M6.5 — 헬스장 관리 직원 스트레칭: 몸 좌우 기울기 + 발끝 닿기 바운스 */
        const st1 = Math.sin(t * 3.4);
        ctx.font = Math.round(0.28 * ppu) + 'px serif';
        ctx.save(); ctx.translate(hx, hy - 0.02 * ppu + Math.abs(st1) * 0.05 * ppu); ctx.rotate(st1 * 0.5); ctx.fillText('🤸', 0, 0); ctx.restore();
        ctx.globalAlpha = 0.75;
        ctx.font = Math.round(0.14 * ppu) + 'px serif';
        ctx.fillText('✨', hx - 0.16 * ppu, hy - 0.10 * ppu + (1 - Math.abs(st1)) * 0.12 * ppu);
        ctx.globalAlpha = 1;
      } else if (acc === 'lounge') {
        /* M6.5 — 라운지 매니저 서빙 바운스: 트레이 통통 + 잔 반짝 */
        const b = Math.abs(Math.sin(t * 5.6));
        ctx.font = Math.round(0.28 * ppu) + 'px serif';
        ctx.save(); ctx.translate(hx, hy + 0.04 * ppu - b * 0.07 * ppu); ctx.rotate(Math.sin(t * 5.6) * 0.18); ctx.fillText('🥂', 0, 0); ctx.restore();
        ctx.globalAlpha = 0.4 + 0.5 * b;
        ctx.font = Math.round(0.14 * ppu) + 'px serif';
        ctx.fillText('⭐', hx + 0.15 * ppu, hy - 0.09 * ppu);
        ctx.globalAlpha = 1;
      } else if (acc === 'bartender') {
        /* M6.5 — 바텐더 셰이킹: 🍸 흔들기 */
        const shk = Math.sin(t * 11);
        ctx.font = Math.round(0.28 * ppu) + 'px serif';
        ctx.save(); ctx.translate(hx, hy + 0.03 * ppu - Math.abs(shk) * 0.04 * ppu); ctx.rotate(shk * 0.38); ctx.fillText('🍸', 0, 0); ctx.restore();
        ctx.globalAlpha = 0.55 + 0.4 * Math.abs(Math.cos(t * 9));
        ctx.font = Math.round(0.14 * ppu) + 'px serif';
        ctx.fillText('✨', hx - 0.15 * ppu, hy - 0.10 * ppu);
        ctx.globalAlpha = 1;
      } else if (acc === 'cook') {
        const wob = Math.sin(t * 9 + o.sx * 0.01);
        ctx.font = Math.round(0.30 * ppu) + 'px serif';
        ctx.save(); ctx.translate(hx, hy + wob * 0.05 * ppu); ctx.rotate(-0.2 + wob * 0.22);
        ctx.fillText('🍳', 0, 0); ctx.restore();
        for (let k = 0; k < 3; k++) {
          const ph = (t * 0.9 + k * 0.33) % 1;
          const px = hx - 0.06 * ppu + Math.sin((t + k) * 3) * 0.04 * ppu, py = hy - 0.16 * ppu - ph * 0.30 * ppu;
          ctx.globalAlpha = (1 - ph) * 0.75;
          ctx.fillStyle = '#ffffff';
          ctx.beginPath(); ctx.arc(px, py, (0.035 + 0.04 * ph) * ppu, 0, Math.PI * 2); ctx.fill();
        }
        ctx.globalAlpha = 1;
      } else if (acc === 'serve') {
        /* M5.8 — 콩이는 트레이·돔·김을 직접 그리므로 별도 작업 이모지 없음 */
      } else if (acc === 'repair') {
        const a = Math.sin(t * 7.5) * 0.9;
        ctx.font = Math.round(0.28 * ppu) + 'px serif';
        ctx.save(); ctx.translate(hx, hy); ctx.rotate(a); ctx.fillText('🔧', 0, 0); ctx.restore();
        const sp = 0.5 + 0.5 * Math.sin(t * 16);
        ctx.globalAlpha = 0.55 + 0.45 * sp; ctx.fillStyle = '#ffe45c';
        for (let k = 0; k < 3; k++) {
          const ang = t * 5 + k * 2.1;
          ctx.beginPath(); ctx.arc(hx + Math.cos(ang) * 0.16 * ppu, hy + Math.sin(ang) * 0.12 * ppu, 0.028 * ppu, 0, Math.PI * 2); ctx.fill();
        }
        ctx.globalAlpha = 1;
      } else if (acc === 'clean') {
        const sw = Math.sin(t * 5.2);
        ctx.font = Math.round(0.30 * ppu) + 'px serif';
        ctx.save(); ctx.translate(hx, hy + 0.05 * ppu); ctx.rotate(sw * 0.6); ctx.fillText('🧹', 0, 0); ctx.restore();
        const tw = (Math.sin(t * 8 + 1) + 1) / 2;
        ctx.globalAlpha = 0.35 + 0.6 * tw; ctx.font = Math.round(0.16 * ppu) + 'px serif';
        ctx.fillText('✨', hx + (sw > 0 ? 0.18 : -0.18) * ppu, hy - 0.06 * ppu);
        ctx.globalAlpha = 1;
      } else if (acc === 'build') {
        const b = Math.abs(Math.sin(t * 6.5));
        ctx.font = Math.round(0.28 * ppu) + 'px serif';
        ctx.save(); ctx.translate(hx, hy - 0.14 * ppu + (1 - b) * 0.10 * ppu); ctx.rotate(-0.6 + b * 1.15); ctx.fillText('🔨', 0, 0); ctx.restore();
      } else {
        const sw = Math.sin(t * 6) * 0.35;
        ctx.font = Math.round(0.24 * ppu) + 'px serif';
        ctx.save(); ctx.translate(sx - 0.30 * ppu, sy - 0.52 * ppu); ctx.rotate(sw); ctx.fillText('🔔', 0, 0); ctx.restore();
        const tw = (Math.sin(t * 7) + 1) / 2;
        ctx.globalAlpha = 0.35 + 0.55 * tw; ctx.font = Math.round(0.15 * ppu) + 'px serif';
        ctx.fillText('✨', sx - 0.30 * ppu + 0.15 * ppu, sy - 0.62 * ppu);
        ctx.globalAlpha = 1;
      }
      ctx.restore();
    }

    // M3.4 — 작고 둥근 진행률 게이지바 (0~100%) — 아이콘 + 흰 테두리 필
    function drawGauge(x, y, frac, color, icon) {
      const w = 34, h = 7;
      const bx = x - w / 2, by = y - h / 2;
      ctx.save();
      ctx.font = '10px sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText(icon, bx - 8, y + 0.5);
      ctx.shadowColor = 'rgba(50,32,16,0.30)'; ctx.shadowBlur = 4; ctx.shadowOffsetY = 1;
      ctx.fillStyle = 'rgba(255,253,247,0.97)';
      ctx.beginPath(); if (ctx.roundRect) ctx.roundRect(bx - 2.5, by - 2.5, w + 5, h + 5, (h + 5) / 2); else ctx.rect(bx - 2.5, by - 2.5, w + 5, h + 5); ctx.fill();
      ctx.shadowColor = 'transparent'; ctx.shadowBlur = 0; ctx.shadowOffsetY = 0;
      ctx.fillStyle = 'rgba(110,88,66,0.16)';
      ctx.beginPath(); if (ctx.roundRect) ctx.roundRect(bx, by, w, h, h / 2); else ctx.rect(bx, by, w, h); ctx.fill();
      const fw = Math.max(h, w * clamp(frac, 0, 1));
      ctx.fillStyle = color || '#4fb5a6';
      ctx.beginPath(); if (ctx.roundRect) ctx.roundRect(bx, by, fw, h, h / 2); else ctx.rect(bx, by, fw, h); ctx.fill();
      ctx.fillStyle = 'rgba(255,255,255,0.35)';
      ctx.beginPath(); if (ctx.roundRect) ctx.roundRect(bx + 2, by + 1, Math.max(2, fw - 4), h * 0.34, h * 0.17); else ctx.rect(bx + 2, by + 1, Math.max(2, fw - 4), h * 0.34); ctx.fill();
      ctx.strokeStyle = 'rgba(255,255,255,0.92)'; ctx.lineWidth = 1.2;
      ctx.beginPath(); if (ctx.roundRect) ctx.roundRect(bx - 2.5, by - 2.5, w + 5, h + 5, (h + 5) / 2); else ctx.rect(bx - 2.5, by - 2.5, w + 5, h + 5); ctx.stroke();
      ctx.restore();
    }
    function staffGauge(s) {
      if (s.state === 'working' && s.jobId) {
        const j = jobById(s.jobId);
        if (j) {
          const frac = clamp(j.progress / Math.max(0.001, j.totalTicks), 0, 1);
          if (j.kind === 'serve') return (s.role === 'server') ? { frac: frac, color: '#4fb5a6', icon: '🍽️', job: 'serve' } : { frac: frac, color: '#f08a2e', icon: '🍳', job: 'serve' };
          if (j.kind === 'clean') return { frac: frac, color: '#4fb5a6', icon: '🧹', job: 'clean' };
          if (j.kind === 'repair') return { frac: frac, color: '#f2c14e', icon: '🔧', job: 'repair' };
          return { frac: frac, color: '#b07a4f', icon: '🔨', job: 'build' };
        }
      }
      if (s.role === 'reception' && typeof m34GuestAtCheckin === 'function' && m34GuestAtCheckin()) {
        let gchk = null;
        for (let i = 0; i < G.guests.length; i++) if (G.guests[i].state === 'checkin' && m61ViewSameFloor(G.guests[i])) { gchk = G.guests[i]; break; }
        const mx = (gchk && gchk.timerMax > 0) ? gchk.timerMax : 2.4;
        const frac = gchk ? clamp(1 - (gchk.timer || 0) / mx, 0, 1) : 0.5;
        return { frac: frac, color: '#4a90d9', icon: '🛎️', job: 'front' };
      }
      return null;
    }
    function guestGauge(g) {
      if (g.m672Visitor) return null; /* M6.7.2 — 방문객(구경꾼)은 게이지를 그리지 않아 조용히 걷고 이용한다 */
      const tm = g.timerMax || 0;
      const fracOf = function (defMax) { const mx = tm > 0 ? tm : defMax; return clamp(1 - (g.timer || 0) / mx, 0, 1); };
      if (g.state === 'checkin') return { frac: fracOf(2.4), color: '#4a90d9', icon: '🛎️' };
      if (g.state === 'inRoom') return { frac: fracOf(20), color: '#8a7fd6', icon: '🛏️' };
      if (g.state === 'waitServe') return { frac: fracOf(9), color: '#f08a2e', icon: '🍽️' };
      if (g.state === 'using') {
        if (g.serviceType === 'spa') return { frac: fracOf(8), color: '#3fa8c9', icon: '♨️' };
        if (g.serviceType === 'gym') return { frac: fracOf(6), color: '#3f9a6c', icon: '🏋️' };
        /* M6.7.16 — 댄스홀·스카이라운지도 제 시설 아이콘 게이지로 (🍽️ 로 보이던 것) */
        if (g.serviceType === 'dancehall') return { frac: fracOf(6), color: '#a05ad0', icon: '🪩' };
        if (g.serviceType === 'skylounge') return { frac: fracOf(6), color: '#e08a5a', icon: '🌇' };
        return { frac: fracOf(6), color: '#f08a2e', icon: '🍽️' };
      }
      return null;
    }
    function drawInstance(o, t, dt, sc) {
      const inst = o.inst;
      const def = ITEM_BY_ID[inst.itemId];
      const f = FR[o.key];
      const fpW = o.fpW, fpH = o.fpH;
      const shadowW = Math.min(4.2, (fpW + fpH) * 0.5 * 0.86 + 0.5);
      if (inst.state === 'pending_build') {
        drawShadow(o.sx, o.sy, shadowW, 0.35);
        if (f) blit(f, o.sx, o.sy, sc, { alpha: 0.34 });
        return;
      }
      if (inst.state === 'building') {
        const fSc = FR['scaf:' + fpW + 'x' + fpH] || FR['scaf:1x1'];
        if (f) blit(f, o.sx, o.sy, sc, { alpha: 0.24 });
        if (fSc) blit(fSc, o.sx, o.sy, sc, { alpha: 0.95 });
        return;
      }
      drawShadow(o.sx, o.sy, shadowW, 0.9);
      let dx = 0;
      if (inst.state === 'broken') dx = Math.sin(t * 30 + o.phase) * 0.035 * cam.ppu;
      if (inst.state === 'in_use' || inst.state === 'ready') {
        if (inst.state === 'in_use') {
          const a = project(inst.x + 0.02, 0.03, inst.y + 0.02), b = project(inst.x + fpW - 0.02, 0.03, inst.y + 0.02), c = project(inst.x + fpW - 0.02, 0.03, inst.y + fpH - 0.02), d = project(inst.x + 0.02, 0.03, inst.y + fpH - 0.02);
          ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.lineTo(c.x, c.y); ctx.lineTo(d.x, d.y); ctx.closePath();
          ctx.strokeStyle = 'rgba(95,208,168,' + (0.5 + 0.25 * Math.sin(t * 3 + o.phase)) + ')'; ctx.lineWidth = 3; ctx.stroke();
        }
      }
      const isSel = selected && selected.kind === 'inst' && selected.id === inst.uid;
      if (f) {
        if (isSel) {
          // M3.1 — warm gold outer glow on the selected furniture (Gemini #310-3)
          const pulse = 0.78 + 0.22 * Math.sin(t * 5.5);
          ctx.save();
          ctx.shadowColor = 'rgba(255,194,58,' + (0.96 * pulse).toFixed(3) + ')';
          ctx.shadowBlur = 22; ctx.shadowOffsetX = 0; ctx.shadowOffsetY = 0;
          blit(f, o.sx + dx, o.sy, sc);
          ctx.shadowBlur = 8;
          blit(f, o.sx + dx, o.sy, sc);
          ctx.restore();
          selGlowFrames++;
        } else {
          blit(f, o.sx + dx, o.sy, sc);
        }
      }
      if (inst.state === 'dirty') {
        // grime blotches
        ctx.fillStyle = 'rgba(122,90,52,0.34)';
        for (let k = 0; k < 3; k++) {
          const q = project(inst.x + fpW * (0.3 + 0.2 * k), 0.34 + 0.06 * k, inst.y + fpH * (0.65 - 0.18 * k));
          ctx.beginPath(); ctx.ellipse(q.x, q.y, 0.16 * cam.ppu, 0.09 * cam.ppu, 0, 0, Math.PI * 2); ctx.fill();
        }
      }
    }

    // ---- overlay (labels, bubbles, badges, previews) ----
    function pill(text, x, y, opts) {
      opts = opts || {};
      const size = opts.size || 10.5;
      ctx.font = 'bold ' + size + 'px Pretendard, sans-serif';
      const tw = ctx.measureText(text).width + (opts.pad === undefined ? 12 : opts.pad);
      const hh = size + 7;
      /* M6.3.2 [P2] — 화면 가장자리(좌·우)에서 라벨이 잘리지 않도록 안전 여백(3px) 안으로 클램프
       * M6.3.3 [뮤즈 #527 P2] — 세로 구간이 겹치면 우측 툴바(.side-tools)·층 레일(#m61FloorRail) 왼쪽
       *   안전 여백까지 우측 한계를 당겨 라벨이 버튼 뒤에 가려지지 않게 한다 (pillRightLimit) */
      const m632Mg = 3;
      let px = x - tw / 2;
      let m633SafeR = (typeof W === 'number') ? (W - m632Mg) : 0;
      try { if (typeof window !== 'undefined' && window.__HA_M633__ && typeof window.__HA_M633__.pillRightLimit === 'function') { var _m633lim = window.__HA_M633__.pillRightLimit(y, hh, W); if (typeof _m633lim === 'number' && _m633lim < m633SafeR) m633SafeR = _m633lim; } } catch (eP633) {}
      const maxPx = (typeof W === 'number' && m633SafeR > tw + m632Mg) ? (m633SafeR - tw) : px;
      if (px < m632Mg) px = m632Mg;
      if (px > maxPx) px = maxPx;
      if (px < m632Mg) px = m632Mg;
      const pcx = px + tw / 2;
      const py = y - hh / 2;
      try { if (typeof window !== 'undefined') window.__HA_LAST_PILL_RECT__ = { x0: px, y0: py, x1: px + tw, y1: py + hh, cx: pcx, cy: y, text: String(text) }; } catch (eLPR) {}
      ctx.fillStyle = opts.bg || 'rgba(255,253,247,0.94)';
      ctx.beginPath();
      if (ctx.roundRect) ctx.roundRect(px, py, tw, hh, hh / 2); else ctx.rect(px, py, tw, hh);
      ctx.fill();
      if (opts.border) { ctx.strokeStyle = opts.border; ctx.lineWidth = 1.2; ctx.stroke(); }
      ctx.fillStyle = opts.fg || '#3a2a20';
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText(text, pcx, y + 0.5);
      try {
        if (typeof window !== 'undefined' && window.__HA_PILL_LOG_ON__) {
          var lgP = window.__HA_PILL_LOG__ = window.__HA_PILL_LOG__ || [];
          lgP.push({ text: String(text).slice(0, 48), x0: Math.round(px * 10) / 10, x1: Math.round((px + tw) * 10) / 10, raw0: Math.round((x - tw / 2) * 10) / 10, y: Math.round(y), w: Math.round(tw), W: (typeof W === 'number') ? W : 0, clamped: Math.abs(pcx - x) > 0.01 });
          if (lgP.length > 80) lgP.shift();
          var stP = window.__HA_PILL_STATS__ = window.__HA_PILL_STATS__ || { total: 0, clipped: 0, minX: 9999, maxX: -1 };
          stP.total++; if (px < 0 || (px + tw) > (typeof W === 'number' ? W : 9999)) stP.clipped++;
          if (px < stP.minX) stP.minX = Math.round(px * 10) / 10;
          if (px + tw > stP.maxX) stP.maxX = Math.round((px + tw) * 10) / 10;
        }
      } catch (ePL) {}
      return tw;
    }
    function measureW(text, size, pad) { ctx.font = 'bold ' + (size || 10.5) + 'px Pretendard, sans-serif'; return ctx.measureText(text).width + (pad === undefined ? 12 : pad); }
    function diamond(x0, z0, w, h, y, fill, stroke, lw) {
      const a = project(x0, y, z0), b = project(x0 + w, y, z0), c = project(x0 + w, y, z0 + h), d = project(x0, y, z0 + h);
      ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.lineTo(c.x, c.y); ctx.lineTo(d.x, d.y); ctx.closePath();
      if (fill) { ctx.fillStyle = fill; ctx.fill(); }
      if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = lw || 1.5; ctx.stroke(); }
    }

    function overlayEnv() {
      // M3.7 — 오버레이 safe-area/장애물 캐시 (150ms): 우측 사이드 툴 폭·가이드 카드·토스트·컨텍스트 바·고용 힌트
      const now = (typeof performance !== 'undefined' && performance.now) ? performance.now() : Date.now();
      if (m37EnvCache && m37EnvCache.W === W && m37EnvCache.H === H && now - m37EnvCache.t < 150) return m37EnvCache.env;
      const env = { l: SAFE_X, t: SAFE_Y, r: W - SAFE_X, b: H - SAFE_Y, obs: [], sideLeft: W };
      try {
        const vr = viewport.getBoundingClientRect();
        const addObs = function (el, pad) {
          if (!el || !el.getBoundingClientRect) return null;
          const er = el.getBoundingClientRect();
          if (er.width < 2 || er.height < 2) return null;
          const o = { x0: er.left - vr.left - pad, y0: er.top - vr.top - pad, x1: er.right - vr.left + pad, y1: er.bottom - vr.top + pad };
          if (o.x1 <= 0 || o.x0 >= W || o.y1 <= 0 || o.y0 >= H) return null;
          env.obs.push(o); return o;
        };
        const stEl = (document.querySelector) ? document.querySelector('.side-tools') : null;
        if (stEl && stEl.getBoundingClientRect) {
          const sr = stEl.getBoundingClientRect();
          if (sr.width > 2 && sr.height > 2) {
            const sl = sr.left - vr.left;
            if (sl > W * 0.5 && sl < W) { env.sideLeft = Math.round(sl); env.r = Math.min(env.r, Math.round(sl - 4)); }
          }
        }
        addObs(document.getElementById('guidePill'), 2);
        const al = document.getElementById('alertStrip'); if (al && al.children && al.children.length) addObs(al, 2);
        const cb = document.getElementById('m34CtxBar'); if (cb && !cb.hidden) addObs(cb, 2);
        const hh = document.getElementById('hireHint'); if (hh && hh.classList && hh.classList.contains && hh.classList.contains('show')) addObs(hh, 2);
        const ts = document.getElementById('toast'); if (ts && ts.classList && ts.classList.contains && ts.classList.contains('show')) addObs(ts, 2);
      } catch (e) {}
      m37EnvCache = { t: now, W: W, H: H, env: env };
      return env;
    }

    function drawOverlays(t, dt) {
      const sc = cam.ppu / S;
      lastLabels = []; labelClampCount = 0;
      lastGauges = []; lastThoughts = []; lastRoomBadges = []; lastStaffTags = []; lastBubbles = []; lastEmotions = []; lastDrops = 0; lastOverlaps = 0;
      let thShown = 0;
      // M3.7 — 라벨·말풍선 겹침 전면 정리
      //  ① safe-area 가 우측 사이드 툴 폭·가이드 카드·토스트·컨텍스트 바를 피한다 (끝 글자 잘림 0)
      //  ② 모든 텍스트 필은 2D 박스 충돌 검사 → 겹치면 위(공간 없으면 아래)로 밀고, 자리가 없으면 낮은 우선순위부터 생략
      //  ③ 말풍선(손님+직원) 동시 최대 2개 · AI 생각 말풍선 최대 2개
      const env = overlayEnv();
      const placed = [];
      const GAP = 2;
      function ovHit(a, b) { return !(a.x1 <= b.x0 || a.x0 >= b.x1 || a.y1 <= b.y0 || a.y0 >= b.y1); }
      function placeLabel(text, cx, cy, w, opt) {
        opt = opt || {};
        const size = opt.size || 10.5;
        const hh = size + 7;
        const optional = !!opt.optional;
        const cap = Math.max(0, Math.round(((opt.maxShift === undefined) ? 10 : opt.maxShift) * 19));
        let x = cx, y = cy, cl = false;
        const minY = env.t + hh / 2, maxY = Math.max(minY, env.b - hh / 2);
        const minX = env.l + w / 2, maxX = Math.max(minX, env.r - w / 2);
        function bx2(px, py) { return { x0: px - w / 2, y0: py - hh / 2, x1: px + w / 2, y1: py + hh / 2 }; }
        function freeAt(px, py) {
          const b = bx2(px, py);
          if (b.x0 < env.l - 0.01 || b.x1 > env.r + 0.01 || b.y0 < env.t - 0.01 || b.y1 > env.b + 0.01) return false;
          for (let oi = 0; oi < env.obs.length; oi++) if (ovHit(b, env.obs[oi])) return false;
          for (let pi = 0; pi < placed.length; pi++) if (ovHit(b, placed[pi])) return false;
          return true;
        }
        // 1) safe-area clamp
        if (x < minX) { x = minX; cl = true; }
        if (x > maxX) { x = maxX; cl = true; }
        if (y < minY) { y = minY; cl = true; }
        if (y > maxY) { y = maxY; cl = true; }
        // 2) 겹치면 가장 가까운 빈자리로: 위로 부드럽게 밀고(3px 단위), 위가 막히면 아래로
        if (!freeAt(x, y)) {
          let best = null;
          const STEP = 3;
          for (let d = STEP; d <= cap; d += STEP) {
            if (y - d < minY) break;
            if (freeAt(x, y - d)) { best = { x: x, y: y - d }; break; }
          }
          if (!best) {
            for (let d = STEP; d <= cap; d += STEP) {
              if (y + d > maxY) break;
              if (freeAt(x, y + d)) { best = { x: x, y: y + d }; break; }
            }
          }
          if (best) { x = best.x; y = best.y; cl = true; }
          else if (optional) { lastDrops++; return null; }
          else { lastOverlaps++; }
        }
        const fb = bx2(x, y);
        placed.push(fb);
        lastLabels.push({ text: text, x0: fb.x0, y0: fb.y0, x1: fb.x1, y1: fb.y1, clamped: cl });
        if (cl) labelClampCount++;
        return { x: x, y: y };
      }
      // M3.7 — 캐릭터 앵커 선계산 + 진행률 게이지 먼저 그리기 (게이지 박스도 라벨 충돌 대상으로 예약)
      const guestOv = [];
      for (let i = 0; i < G.guests.length; i++) {
        const g = G.guests[i];
        if (!m61ViewSameFloor(g)) continue;
        const gv = charVis(g.id, g.x, g.y);
        let m52A = null;
        try { if (typeof window !== 'undefined' && window.__HA_M52__ && window.__HA_M52__.anchor) m52A = window.__HA_M52__.anchor(g, t); } catch (eM52a) {}
        const headP = m52A ? m52A.head : project(gv.x + 0.5, 0.98, gv.z + 0.5);
        const gs = guestGauge(g);
        const gp2 = gs ? (m52A ? m52A.gauge : project(gv.x + 0.5, 1.24, gv.z + 0.5)) : null;
        const gx = gp2 ? clamp(gp2.x, env.l + 31, env.r - 21) : 0;
        const gy = gp2 ? Math.max(env.t + 9, gp2.y) : 0;
        guestOv.push({ g: g, gv: gv, headP: headP, gs: gs, gp2: gp2, gx: gx, gy: gy });
      }
      const staffOv = [];
      for (let i = 0; i < G.staff.length; i++) {
        const s = G.staff[i];
        if (!m61ViewSameFloor(s)) continue;
        let sv;
        /* M5.8 — 조리대 안쪽 슬롯(가상)에 있는 요리사는 이름표·게이지·말풍선도 그 자리에 */
        let m58dir = false;
        try { if (s.m58Chef && s.m58Chef.vslot && typeof s.m58Chef.wx === 'number' && s.m58Chef.stationUid && typeof instByUid === 'function' && instByUid(s.m58Chef.stationUid)) m58dir = true; } catch (eM58ov) {}
        if (m58dir) sv = { x: s.m58Chef.wx - 0.5, z: s.m58Chef.wz - 0.5 };
        else sv = charVis(s.id, s.x, s.y);
        const pf = project(sv.x + 0.5, 0.02, sv.z + 0.5);
        const headP = project(sv.x + 0.5, 1.0, sv.z + 0.5);
        const sg = staffGauge(s);
        const gp2 = sg ? project(sv.x + 0.5, 1.26, sv.z + 0.5) : null;
        const gx = gp2 ? clamp(gp2.x, env.l + 31, env.r - 21) : 0;
        const gy = gp2 ? Math.max(env.t + 9, gp2.y) : 0;
        staffOv.push({ s: s, sv: sv, pf: pf, headP: headP, sg: sg, gp2: gp2, gx: gx, gy: gy });
      }
      for (let i = 0; i < guestOv.length; i++) {
        const o = guestOv[i], g = o.g;
        if (!o.gs) continue;
        drawGauge(o.gx, o.gy, o.gs.frac, o.gs.color, o.gs.icon);
        placed.push({ x0: o.gx - 31, y0: o.gy - 7, x1: o.gx + 21, y1: o.gy + 7 });
        lastGauges.push({ kind: 'guest', id: g.id, state: g.state, frac: Math.round(o.gs.frac * 100), color: o.gs.color, icon: o.gs.icon });
      }
      for (let i = 0; i < staffOv.length; i++) {
        const o = staffOv[i], st = o.s;
        if (!o.sg) continue;
        drawGauge(o.gx, o.gy, o.sg.frac, o.sg.color, o.sg.icon);
        placed.push({ x0: o.gx - 31, y0: o.gy - 7, x1: o.gx + 21, y1: o.gy + 7 });
        lastGauges.push({ kind: 'staff', id: st.id, role: st.role, state: st.state, job: o.sg.job, frac: Math.round(o.sg.frac * 100), color: o.sg.color, icon: o.sg.icon });
      }
      // M3.1 — empty-lot onboarding: soft pulse highlight over the recommended first lobby spot (Muse #311-1)
      // M6.1.1 — 빈 2F~5F 에서는 '여기에 로비 자리를 그려요' 대신 상층 안내('N층 객실/복도를 지어 보세요')
      // M6.2.2 — 상층은 자동 랜딩(연결 복도·계단)이 생겨도 객실이 없으면 상층 안내를 계속 보여준다
      const _m611fEarly = (typeof window !== 'undefined' && window.__HA_M61__ && __HA_M61__.ready && __HA_M61__.ready()) ? (__HA_M61__.active() | 0) : 0;
      /* M6.6 [동명님 #15081] — 상층(2F~5F)은 복도·시설·방 등 구역/가구가 하나라도 있으면 구버전 노란 힌트 박스를 숨긴다(청사진 슬롯이 안내) */
      const _m611ShowHint = (!G.zones.length && !G.instances.length);
      if (_m611ShowHint) {
        const _m611f = _m611fEarly;
        const px1 = clamp(G.entry.x - 1, 0, Math.max(0, G.cols - 4));
        const py2 = Math.max(0, G.rows - 2), py1 = Math.max(0, py2 - 1);
        const pw = Math.min(4, G.cols - px1), ph = py2 - py1 + 1;
        const pl = 0.5 + 0.5 * Math.sin(t * 2.8);
        diamond(px1, py1, pw, ph, 0.04, 'rgba(255,214,110,' + (0.14 + 0.12 * pl).toFixed(3) + ')', 'rgba(232,164,34,' + (0.62 + 0.32 * pl).toFixed(3) + ')', 2 + pl * 1.6);
        diamond(px1 + 0.12, py1 + 0.12, pw - 0.24, ph - 0.24, 0.05, null, 'rgba(255,255,255,' + (0.35 + 0.35 * pl).toFixed(3) + ')', 1.2);
        const cp = project(px1 + pw / 2, 0.35, py1 + ph / 2);
        const hintTxt = _m611f > 0 ? ('🛏️ ' + (_m611f + 1) + '층 객실/복도를 지어 보세요') : '🟩 여기에 로비 자리를 그려요';
        try { window.__HA_M611_HINT__ = { floor: _m611f, text: hintTxt, at: Date.now() }; } catch (eHint611) {}
        const hw = measureW(hintTxt, 10, 14);
        const hp = placeLabel(hintTxt, cp.x, cp.y - 30, hw, { size: 10 });
        pill(hintTxt, hp.x, hp.y, { bg: 'rgba(255,248,224,0.95)', border: '#e2a93a', fg: '#6a4a12', size: 10 });
      }
      // M3.2 — 고시원 스타터 튜토리얼 2/5: 펄스 추천 방 자리 / 벽 자리 / 문 자리 (m3_ui_extra 가 상태를 넘긴다)
      {
        const st32 = (typeof window !== 'undefined') ? window.__HA_M32_STATE__ : null;
        if (G.startMode === 'goshiwon' && st32) {
          const pl = 0.5 + 0.5 * Math.sin(t * 2.8);
          if (st32.pulseRoom && st32.rec) {
            const r = st32.rec;
            const pw = r.x2 - r.x1 + 1, ph = r.y2 - r.y1 + 1;
            diamond(r.x1, r.y1, pw, ph, 0.04, 'rgba(255,214,110,' + (0.13 + 0.11 * pl).toFixed(3) + ')', 'rgba(232,164,34,' + (0.60 + 0.32 * pl).toFixed(3) + ')', 2 + pl * 1.6);
            diamond(r.x1 + 0.12, r.y1 + 0.12, pw - 0.24, ph - 0.24, 0.05, null, 'rgba(255,255,255,' + (0.35 + 0.35 * pl).toFixed(3) + ')', 1.2);
            const cp = project(r.x1 + pw / 2, 0.45, r.y1 + ph / 2);
            const hintTxt = st32.label || '🟩 여기에 고시원 방을 그려요';
            const hw = measureW(hintTxt, 10, 14);
            const hp = placeLabel(hintTxt, cp.x, cp.y - 26, hw, { size: 10 });
            pill(hintTxt, hp.x, hp.y, { bg: 'rgba(255,248,224,0.95)', border: '#e2a93a', fg: '#6a4a12', size: 10 });
          } else if (st32.pulseWall && st32.pulseWall.length) {
            let ax = 0, az = 0, an = 0, top = null;
            for (let i = 0; i < st32.pulseWall.length; i++) {
              const c = st32.pulseWall[i];
              diamond(c[0], c[1], 1, 1, 0.055, 'rgba(255,214,110,' + (0.16 + 0.14 * pl).toFixed(3) + ')', 'rgba(232,164,34,' + (0.66 + 0.30 * pl).toFixed(3) + ')', 2 + pl * 1.3);
              ax += c[0] + 0.5; az += c[1] + 0.5; an++;
              const p = project(c[0] + 0.5, 0.25, c[1] + 0.5);
              if (!top || p.y < top.y) top = p;
            }
            const cxw = ax / an, czw = az / an;
            const cp = project(cxw, 0.55, czw);
            const hintTxt = '🧱 빛나는 칸에 벽을 둘러요';
            const hw = measureW(hintTxt, 10, 14);
            const hp = placeLabel(hintTxt, cp.x, (top ? top.y - 26 : cp.y - 26), hw, { size: 10 });
            pill(hintTxt, hp.x, hp.y, { bg: 'rgba(255,248,224,0.95)', border: '#e2a93a', fg: '#6a4a12', size: 10 });
          } else if (st32.pulseDoor) {
            const dr = st32.doorCell || (st32.rec && st32.rec.door) || { x: 7, y: 10 };
            diamond(dr.x, dr.y, 1, 1, 0.06, 'rgba(255,214,110,' + (0.20 + 0.16 * pl).toFixed(3) + ')', 'rgba(232,164,34,' + (0.66 + 0.30 * pl).toFixed(3) + ')', 2.2 + pl * 1.4);
            const cp = project(dr.x + 0.5, 0.55, dr.y + 0.5);
            const hintTxt = '🚪 여기에 문을 달아요';
            const hw = measureW(hintTxt, 10, 14);
            const hp = placeLabel(hintTxt, cp.x, cp.y - 24, hw, { size: 10 });
            pill(hintTxt, hp.x, hp.y, { bg: 'rgba(255,248,224,0.95)', border: '#e2a93a', fg: '#6a4a12', size: 10 });
          }
        }
      }
      // zone labels — M5.0 클린 뷰: 기본 OFF (라벨 ON 이거나 탭한 구역만 이름표 · 문제는 아이콘만)
      const m50lblOn = m50Lbl();
      for (let i = 0; i < G.zones.length; i++) {
        const z = G.zones[i]; const zt = ZONE_TYPES[z.type];
        const p = project(z.x1 + 0.12, 0.08, z.y1 + 0.12);
        if (p.x < -140 || p.x > W + 140 || p.y < -80 || p.y > H + 80) continue;
        const isSel = selected && selected.kind === 'zone' && selected.id === z.id;
        const showName = m50lblOn || isSel;
        let lp = null;
        if (showName) {
          const label = zt.emoji + ' ' + z.name + (z.type === 'room' && z.status === 'valid' ? ' ' + '★'.repeat(z.grade) : '');
          const lw = measureW(label, 11.5, 12);
          lp = placeLabel(label, p.x + 2 + lw / 2, p.y - 2, lw, { size: 11.5, maxShift: 8 });
          pill(label, lp.x, lp.y, { bg: z.status === 'valid' ? 'rgba(255,253,247,0.93)' : 'rgba(255,240,236,0.95)', border: isSel ? '#e86b58' : (z.status === 'valid' ? zt.color : '#c94c38'), fg: '#3a2a20', size: 11.5 });
        }
        // M3.4 — 청소/수리 중 출입 통제 표지 (문 앞) — 클린 뷰에서는 아이콘만
        if (z.type === 'room' && (z.m34Status === 'CLEANING' || z.m34Status === 'REPAIRING')) {
          let door = null;
          for (let k = 0; k < z.cells.length && !door; k++) {
            const c = z.cells[k];
            for (let dd = 0; dd < DIRS.length; dd++) {
              const nx = c[0] + DIRS[dd][0], ny = c[1] + DIRS[dd][1];
              if (!inBounds(nx, ny)) continue;
              if (ZONE_AT.get(key2(nx, ny)) === z.id) continue;
              if (G.tiles[ny][nx].door) { door = { x: nx, y: ny }; break; }
            }
          }
          const dp = door ? project(door.x + 0.5, 1.05, door.y + 0.5) : project((z.x1 + z.x2 + 1) / 2, 1.0, z.y2 + 0.6);
          const txt = m50lblOn ? (z.m34Status === 'CLEANING' ? '🧹 청소 중' : '🔧 수리 중') : (z.m34Status === 'CLEANING' ? '🧹' : '🔧');
          const bw = measureW(txt, 11, 12);
          const bp = placeLabel(txt, dp.x, dp.y - 10, bw, { size: 11, optional: true, maxShift: 6 });
          if (bp) {
            pill(txt, bp.x, bp.y, { bg: z.m34Status === 'CLEANING' ? 'rgba(255,246,225,0.97)' : 'rgba(255,236,232,0.97)', border: z.m34Status === 'CLEANING' ? '#c98a2a' : '#c94c38', fg: '#5a3d18', size: 11, pad: m50lblOn ? undefined : 8 });
            lastRoomBadges.push({ zone: z.id, status: z.m34Status, text: txt, icon: !m50lblOn, x: Math.round(bp.x), y: Math.round(bp.y) });
          }
        }
        if (z.status !== 'valid' && z.m34Status !== 'CLEANING') {
          if (m50lblOn && lp) {
            const txt = '⚠ ' + z.reasonCodes.map(function (r) {
              try { if (typeof window !== 'undefined' && window.__HA_M601__ && window.__HA_M601__.reasonLabel) { const mr = window.__HA_M601__.reasonLabel(z, r); if (mr) return mr; } } catch (eRL601) {}
              return REASON_LABEL[r];
            }).join(' · ');
            const tw2 = measureW(txt, 10.5, 12);
            const rp = placeLabel(txt, lp.x, lp.y + 20, tw2, { size: 10.5, optional: true, maxShift: 6 });
            if (rp) pill(txt, rp.x, rp.y, { bg: '#c94c38', fg: '#fff', size: 10.5 });
          } else {
            const pc = project((z.x1 + z.x2 + 1) / 2, 0.5, (z.y1 + z.y2 + 1) / 2);
            const tw2 = measureW('⚠', 10, 12);
            const rp = placeLabel('⚠', pc.x, pc.y - 8, tw2, { size: 10, optional: true, maxShift: 6 });
            if (rp) pill('⚠', rp.x, rp.y, { bg: '#c94c38', fg: '#fff', size: 10, pad: 8 });
          }
        }
      }
      // entry sign label — M5.0 클린 뷰에서는 숨김 (라벨 ON일 때만)
      if (m50lblOn) {
        const pe = project(G.entry.x + 0.5, 1.42, G.entry.y + 0.5);
        if (pe.x > -80 && pe.x < W + 80 && pe.y > -60 && pe.y < H + 60) {
          const ew = measureW('입구', 11, 12);
          const ep2 = placeLabel('입구', pe.x, pe.y, ew, { size: 11, maxShift: 8 });
          pill('입구', ep2.x, ep2.y, { bg: 'rgba(232,107,88,0.94)', fg: '#fff', size: 11 });
        }
      }
      // 말풍선(손님·직원 말풍선 + 💭 생각 말풍선) 총합 상한 — 라벨 ON 최대 2개 / 클린 뷰 최대 1개 (M5.7.1: 총합 기준)
      const M57_BUBBLE_MIN = 11;
      const M57_BUBBLE_CAP = 2;
      const m571BubbleTotalCap = m50lblOn ? M57_BUBBLE_CAP : 1;
      const speech = [];
      /* M6.0.1 — 전 화자 중복 말풍선 병합: 같은 화자(id) + 같은 문장은 한 번만 그리고,
       * 이미 대사 말풍선(m51Quotes)으로 노출 중인 같은 화자·같은 문장은 건너뛴다. */
      const m601SpeechSeen = {};
      const m601QuoteActive = (typeof window !== 'undefined' && window.__HA_M51__ && window.__HA_M51__.isQuoteActive) ? window.__HA_M51__.isQuoteActive : null;
      for (let i = 0; i < guestOv.length; i++) {
        const o = guestOv[i], g = o.g;
        if (g.m672Visitor) continue; /* M6.7.2 — 방문객(구경꾼)은 말풍선·아이콘 없이 조용히 걷고 이용한다 */
        if (g.bubbleT > 0 && g.bubble) {
          const _sk = 'guest|' + g.id + '|' + g.bubble;
          if (m601SpeechSeen[_sk] || (m601QuoteActive && m601QuoteActive('guest', g.id, g.bubble))) continue;
          m601SpeechSeen[_sk] = 1;
          let gBorder = g.kind.isCritic ? '#8865d6' : 'rgba(232,107,88,0.55)';
          let gBg = 'rgba(255,255,255,0.96)';
          try { if (typeof window !== 'undefined' && window.__HA_M60__ && window.__HA_M60__.bubbleStyle) { const bs = window.__HA_M60__.bubbleStyle(g); if (bs) { if (bs.border) gBorder = bs.border; if (bs.bg) gBg = bs.bg; } } } catch (eM60bs) {}
          speech.push({ kind: 'guest', id: g.id, obj: g, text: g.bubble, x: o.headP.x, y: (o.gp2 ? o.gy - 16 : o.headP.y - 8), t: g.bubbleT, size: 12, bg: gBg, border: gBorder, fg: '#3a2a20' });
        }
      }
      for (let i = 0; i < staffOv.length; i++) {
        const o = staffOv[i], s = o.s;
        if (s.bubble && s.bubbleT > 0 && s.bubble !== '작업 중') {
          const _sk = 'staff|' + s.id + '|' + s.bubble;
          if (m601SpeechSeen[_sk] || (m601QuoteActive && m601QuoteActive('staff', s.id, s.bubble))) continue;
          m601SpeechSeen[_sk] = 1;
          speech.push({ kind: 'staff', id: s.id, obj: s, text: s.bubble, x: o.headP.x, y: (o.gp2 ? o.gy - 16 : o.headP.y - 8), t: s.bubbleT, size: 11.5, bg: 'rgba(235,250,246,0.96)', border: 'rgba(47,158,127,0.5)', fg: '#1f5a4a' });
        }
      }
      /* M6.4 [동명님 #13824] — 일상 텍스트 대사는 기본 숨김 · 머리 위 감정 아이콘 배지(💖💥🌧️💢😄)로 대체.
         텍스트는 이벤트·미션/퀘스트·직원 합류 첫 인사·중요 경고만 허용하고 동시 1줄로 제한한다. */
      let m64Active = false;
      const m64iconList = [];
      try {
        if (typeof window !== 'undefined' && !window.__HA_M64_LEGACY_QUOTES__ && window.__HA_M64__ && typeof window.__HA_M64__.classifyBubble === 'function') {
          m64Active = true;
          const ess = [];
          for (let si = 0; si < speech.length; si++) {
            const c = speech[si];
            let v = null;
            try { v = window.__HA_M64__.classifyBubble(c.kind, c.id, c.text, c.obj); } catch (eCB) { v = { keep: true }; }
            if (!v) { ess.push(c); continue; }
            if (v.keep) ess.push(c);
            if (v.icon) m64iconList.push({ kind: c.kind, id: c.id, icon: v.icon, x: c.x, y: c.y, t: c.t });
          }
          speech.length = 0;
          for (let sj = 0; sj < ess.length; sj++) speech.push(ess[sj]);
        }
      } catch (eM64f) {}
      speech.sort(function (a, b) { return b.t - a.t; });
      const m64Cap = m64Active ? 1 : m571BubbleTotalCap;
      const speechCap = Math.min(m64Cap, speech.length);
      for (let i = 0; i < speechCap; i++) {
        const c = speech[i];
        const w = measureW(c.text, c.size, 12);
        const lp = placeLabel(c.text, c.x, c.y, w, { size: c.size, optional: true, maxShift: 6 });
        if (!lp) continue;
        pill(c.text, lp.x, lp.y, { bg: c.bg, border: c.border, fg: c.fg, size: c.size });
        lastBubbles.push({ kind: c.kind, id: c.id, text: c.text, x: Math.round(lp.x), y: Math.round(lp.y), size: c.size });
      }
      /* M6.4 — 머리 위 감정 아이콘 배지 (작은 원형 배지 + 살짝 둥실 애니메이션 · 최대 5개) */
      try {
        if (m64Active && m64iconList.length) {
          m64iconList.sort(function (a, b) { return b.t - a.t; });
          const seenIc = {};
          let drawnIc = 0;
          for (let ii = 0; ii < m64iconList.length && drawnIc < 5; ii++) {
            const ic = m64iconList[ii];
            const kI = ic.kind + '|' + ic.id; if (seenIc[kI]) continue; seenIc[kI] = 1;
            const bob = Math.sin(t * 5.2 + ii * 1.7) * 2.0;
            const bx = clamp(ic.x, 14, W - 14), by = clamp(ic.y - 4 + bob, 16, H - 14);
            const bgI = ic.icon === '💖' ? 'rgba(255,226,238,0.97)' : ic.icon === '💥' ? 'rgba(255,232,214,0.97)' : ic.icon === '🌧️' ? 'rgba(226,238,252,0.97)' : ic.icon === '💢' ? 'rgba(255,238,224,0.97)' : 'rgba(255,248,214,0.97)';
            const bdI = ic.icon === '💖' ? '#f08bb0' : ic.icon === '💥' ? '#e2703a' : ic.icon === '🌧️' ? '#7d9fd0' : ic.icon === '💢' ? '#d9603a' : '#e6b43c';
            ctx.save();
            ctx.beginPath(); ctx.arc(bx, by, 11, 0, Math.PI * 2);
            ctx.fillStyle = bgI; ctx.fill();
            ctx.lineWidth = 1.6; ctx.strokeStyle = bdI; ctx.stroke();
            ctx.font = '13px sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
            ctx.fillText(ic.icon, bx, by + 0.5);
            ctx.restore();
            lastEmotions.push({ kind: ic.kind, id: ic.id, icon: ic.icon, x: Math.round(bx), y: Math.round(by) });
            drawnIc++;
          }
        }
      } catch (eM64ic) {}
      // 객실 AI 생각 말풍선 (M5.0 — 말풍선 총합 상한의 남은 슬롯 안에서만 · 낮은 우선순위)
      const m571ThoughtCap = Math.max(0, m571BubbleTotalCap - lastBubbles.length);
      const m64HideThoughts = m64Active;
      for (let i = 0; i < guestOv.length; i++) {
        const o = guestOv[i], g = o.g;
        if ((g.m34ThoughtT || 0) > 0 && g.m34Thought && thShown < m571ThoughtCap) {
          if (m64HideThoughts) { lastThoughts.push({ id: g.id, text: g.m34Thought, hidden: true }); thShown++; continue; }
          const txt = '💭 ' + g.m34Thought;
          const tw = measureW(txt, 11, 12);
          const tp = project(o.gv.x + 0.5, 1.12, o.gv.z + 0.5);
          const lp = placeLabel(txt, tp.x, tp.y - 12, tw, { size: 11, optional: true, maxShift: 6 });
          if (!lp) continue;
          pill(txt, lp.x, lp.y, { bg: 'rgba(244,246,255,0.96)', border: 'rgba(122,134,217,0.6)', fg: '#33395e', size: 11 });
          thShown++;
          lastThoughts.push({ id: g.id, text: g.m34Thought });
        }
      }
      // 직원 역할 이름표 — M5.0 클린 뷰: 기본 OFF (라벨 ON 이거나 탭한 직원만)
      for (let i = 0; i < staffOv.length; i++) {
        const o = staffOv[i], s = o.s, pf = o.pf;
        if (!(pf.x > -60 && pf.x < W + 60 && pf.y > -40 && pf.y < H + 40)) continue;
        const sLabel = (typeof m34StaffLabel === 'function') ? m34StaffLabel(s) : s.name;
        const showTag = m50lblOn || !!(selected && selected.kind === 'staff' && selected.id === s.id);
        if (!showTag) { lastStaffTags.push({ id: s.id, text: sLabel, x: Math.round(pf.x), y: Math.round(pf.y + 14), shown: false }); continue; }
        const sw = measureW(sLabel, 10.5, 10);
        const lp = placeLabel(sLabel, pf.x, pf.y + 14, sw, { size: 10.5, optional: true, maxShift: 5 });
        if (lp) pill(sLabel, lp.x, lp.y, { bg: 'rgba(255,253,247,0.9)', border: 'rgba(160,120,80,0.35)', fg: '#4a3a2e', size: 10.5, pad: 10 });
        lastStaffTags.push({ id: s.id, text: sLabel, x: Math.round(lp ? lp.x : pf.x), y: Math.round(lp ? lp.y : pf.y + 14), shown: !!lp });
      }
      // item badges
      const blocked = {};
      for (let j = 0; j < G.jobs.length; j++) if (G.jobs[j].state === 'blocked') blocked[G.jobs[j].targetUid] = 1;
      for (let i = 0; i < G.instances.length; i++) {
        const inst = G.instances[i];
        const sz = instSize(inst);
        const im = ITEM_META[m34BaseId(inst.itemId)] || {};
        const def = ITEM_BY_ID[inst.itemId];
        const topY = Math.min(1.5, Math.max(0.55, (im.maxY || 0.6) + 0.16));
        const p = project(inst.x + sz.w / 2, topY, inst.y + sz.h / 2);
        if (p.x < -80 || p.x > W + 80 || p.y < -60 || p.y > H + 60) continue;
        if (inst.state === 'pending_build') pill('📐', p.x, p.y - 4, { pad: 8, size: 11, border: 'rgba(61,127,208,0.6)' });
        else if (inst.state === 'building') {
          pill('🚧', p.x, p.y - 6, { pad: 8, size: 11, border: 'rgba(61,127,208,0.6)' });
          let j = null;
          for (let k = 0; k < G.jobs.length; k++) if (G.jobs[k].targetUid === inst.uid && G.jobs[k].kind === 'build') { j = G.jobs[k]; break; }
          const pr = j ? clamp(j.progress / j.totalTicks, 0, 1) : 0;
          const bw = 42;
          ctx.fillStyle = 'rgba(255,255,255,0.88)'; ctx.beginPath(); ctx.roundRect(p.x - bw / 2, p.y + 4, bw, 7, 3.5); ctx.fill();
          ctx.fillStyle = '#3d7fd0'; ctx.beginPath(); ctx.roundRect(p.x - bw / 2 + 1, p.y + 5, Math.max(0.1, (bw - 2) * pr), 5, 2.5); ctx.fill();
        }
        else if (inst.state === 'dirty') pill('🧹', p.x, p.y - 4, { pad: 8, size: 11, bg: 'rgba(255,246,225,0.96)', border: '#c98a2a' });
        else if (inst.state === 'broken') pill('🔧', p.x, p.y - 4, { pad: 8, size: 11, bg: 'rgba(255,236,232,0.96)', border: '#c94c38' });
        if (blocked[inst.uid]) pill('🚫 막힘', p.x, p.y + 14, { bg: '#c94c38', fg: '#fff', size: 10.5 });
        if (selected && selected.kind === 'inst' && selected.id === inst.uid) {
          const nm = def ? def.name : '';
          const nw = measureW(nm, 11, 12);
          const np = placeLabel(nm, p.x, p.y - 24, nw, { size: 11, optional: true, maxShift: 6 });
          if (np) pill(nm, np.x, np.y, { border: '#e0a12a', bg: 'rgba(255,249,226,0.96)', size: 11 });
        }
      }
      // 선택 링 (게이지는 상단에서 먼저 그림)
      for (let i = 0; i < guestOv.length; i++) {
        const o = guestOv[i], g = o.g, gv = o.gv;
        if (selected && selected.kind === 'guest' && selected.id === g.id) {
          const gp = project(gv.x + 0.5, 0.02, gv.z + 0.5), gr = project(gv.x + 0.5 + 0.32, 0.02, gv.z + 0.5);
          const rx = Math.abs(gr.x - gp.x) * 1.15, ry = Math.max(4, rx * 0.42);
          ctx.strokeStyle = '#e86b58'; ctx.lineWidth = 2.4;
          ctx.beginPath(); ctx.ellipse(gp.x, gp.y, rx, ry, 0, 0, Math.PI * 2); ctx.stroke();
        }
      }
      for (let i = 0; i < staffOv.length; i++) {
        const o = staffOv[i], s = o.s, sv = o.sv;
        if (selected && selected.kind === 'staff' && selected.id === s.id) {
          const gp = project(sv.x + 0.5, 0.02, sv.z + 0.5), gr = project(sv.x + 0.5 + 0.34, 0.02, sv.z + 0.5);
          const rx = Math.abs(gr.x - gp.x) * 1.15, ry = Math.max(4, rx * 0.42);
          ctx.strokeStyle = '#e86b58'; ctx.lineWidth = 2.4;
          ctx.beginPath(); ctx.ellipse(gp.x, gp.y, rx, ry, 0, 0, Math.PI * 2); ctx.stroke();
        }
      }
      // M4.3 — 실시간 반투명 고스트 미리보기 (벽·문·바닥·철거·구역·가구·원샷 프리셋)
      const m43On = (typeof window !== 'undefined' && !!window.__M43_ACTIVE__);
      if (m43On && typeof window !== 'undefined' && window.__M43_GHOST__ && window.__M43_GHOST__.show) {
        const g = window.__M43_GHOST__;
        const gcol = g.kind === 'demolish' ? (g.ok ? '214,120,40' : '200,80,60') : (g.ok ? '58,132,214' : '200,80,60');
        if (g.cells && g.cells.length) {
          for (let gi = 0; gi < g.cells.length; gi++) {
            const gc = g.cells[gi];
            diamond(gc[0], gc[1], 1, 1, 0.058, 'rgba(' + gcol + ',0.30)', 'rgba(' + gcol + ',0.92)', 1.6);
          }
        }
        /* M5.5 — 복도↔복도 자동 개방될 벽 구간: 반투명 점선 하이라이트 */
        if (g.openCells && g.openCells.length) {
          try {
            ctx.save();
            try { ctx.setLineDash([4, 3]); } catch (dashErr) {}
            for (let oi = 0; oi < g.openCells.length; oi++) {
              const oc = g.openCells[oi];
              diamond(oc[0], oc[1], 1, 1, 0.082, 'rgba(255,196,46,0.36)', 'rgba(232,140,18,0.98)', 2.4);
              diamond(oc[0] + 0.18, oc[1] + 0.18, 0.64, 0.64, 0.088, null, 'rgba(255,244,180,0.95)', 1.5);
            }
            ctx.restore();
          } catch (ocErr) { try { ctx.restore(); } catch (eR) {} }
        }
        if (g.item && g.item.id && ITEM_BY_ID[g.item.id]) {
          const ifp = footprintWorld(ITEM_BY_ID[g.item.id], g.item.rot, g.item.x, g.item.y);
          let ix0 = 99, iz0 = 99, ix1 = -99, iz1 = -99;
          for (let gi = 0; gi < ifp.length; gi++) { const cc = ifp[gi]; if (cc[0] < ix0) ix0 = cc[0]; if (cc[0] > ix1) ix1 = cc[0]; if (cc[1] < iz0) iz0 = cc[1]; if (cc[1] > iz1) iz1 = cc[1]; }
          const ip = project((ix0 + ix1 + 1) / 2, 0, (iz0 + iz1 + 1) / 2);
          const ifr = FR[itemFrameKey(g.item.id, g.item.rot || 0)];
          if (ifr) blit(ifr, ip.x, ip.y, sc, { alpha: 0.62 });
        }
        if (g.label) {
          let lx = cam.tx, lz = cam.tz;
          if (g.cells && g.cells.length) {
            lx = 0; lz = 0;
            for (let gi = 0; gi < g.cells.length; gi++) { lx += g.cells[gi][0]; lz += g.cells[gi][1]; }
            lx = lx / g.cells.length + 0.5; lz = lz / g.cells.length + 0.5;
          }
          const lp = project(lx, 0.7, lz);
          pill(g.label, lp.x, lp.y - 10, { bg: g.ok ? 'rgba(38,74,124,0.92)' : 'rgba(150,44,32,0.92)', fg: '#fff', size: 10, border: g.ok ? 'rgba(140,196,255,0.9)' : 'rgba(255,170,150,0.9)' });
        }
      }
      // zone drag preview
      if (!m43On && dragStartTile && dragCurTile && tool.indexOf('zone:') === 0) {
        const x1 = Math.min(dragStartTile.x, dragCurTile.x), y1 = Math.min(dragStartTile.y, dragCurTile.y);
        const x2 = Math.max(dragStartTile.x, dragCurTile.x), y2 = Math.max(dragStartTile.y, dragCurTile.y);
        const w = x2 - x1 + 1, h = y2 - y1 + 1;
        const zt = ZONE_TYPES[tool.slice(5)];
        diamond(x1, y1, w, h, 0.055, hexA(zt.color, 0.32), hexA(zt.color, 0.9), 2);
        const p = project(x1 + 0.5, 0.6, y1 + 0.5);
        pill(w + '×' + h + ' · ' + (w * h) + '칸', p.x, p.y - 10, { bg: 'rgba(58,42,32,0.86)', fg: '#fff', size: 10 });
      }
      // single hover cell for paint tools
      if (!m43On && hoverTile && isPaintTool() && tool !== 'demolish') {
        diamond(hoverTile.x, hoverTile.y, 1, 1, 0.05, 'rgba(63,160,129,0.30)', 'rgba(46,143,114,0.9)', 1.5);
      }
      // item placement ghost
      if (tool === 'roomtpl' && hoverTile) {
        const rx1 = Math.max(1, Math.min(G.cols - 4, hoverTile.x - 1)), ry1 = Math.max(1, Math.min(G.rows - 5, hoverTile.y - 1));
        diamond(rx1, ry1, 3, 3, 0.05, 'rgba(181,196,214,0.30)', 'rgba(92,110,140,0.9)', 2);
        const rp = project(rx1 + 1.5, 0.5, ry1 - 0.1);
        pill('🏠 3×3 고시원 방', rp.x, rp.y - 12, { bg: 'rgba(58,42,32,0.86)', fg: '#fff', size: 10 });
      }
      // M3.9 — 복도 1줄 / 복도 옆 방 미리보기 (window.__M39_PREVIEW__)
      if (typeof window !== 'undefined' && window.__M39_PREVIEW__ && window.__M39_PREVIEW__.show) {
        const pv = window.__M39_PREVIEW__;
        const pcol = pv.ok ? '86,132,196' : '190,72,56';
        diamond(pv.x1, pv.y1, pv.x2 - pv.x1 + 1, pv.y2 - pv.y1 + 1, 0.05, 'rgba(' + pcol + ',0.28)', 'rgba(' + pcol + ',0.9)', 2);
        const pp = project((pv.x1 + pv.x2 + 1) / 2, 0.65, pv.y1);
        pill(pv.label || '', pp.x, pp.y - 12, { bg: 'rgba(58,42,32,0.86)', fg: '#fff', size: 10 });
      }
      if (!m43On && tool.indexOf('item:') === 0 && hoverTile && ITEM_BY_ID[tool.slice(5)]) {
        const id = tool.slice(5);
        const def = ITEM_BY_ID[id];
        const fp = footprintWorld(def, itemRot, hoverTile.x, hoverTile.y);
        let ok = true;
        for (let i = 0; i < fp.length; i++) {
          const c = fp[i];
          if (!inBounds(c[0], c[1])) { ok = false; break; }
          const st = G.tiles[c[1]][c[0]];
          if (st.wall || st.door || st.floor === 'road' || INST_AT.has(key2(c[0], c[1]))) { ok = false; break; }
        }
        if (ok && def.allowedZones[0] !== '*') { const zz = zoneAt(hoverTile.x, hoverTile.y); if (!zz || def.allowedZones.indexOf(zz.type) === -1) ok = false; }
        // M5.3 — 배치 전 동선 막힘 · 객실 등급 검사: 빨간 고스트 + 🚫/🔒 라벨 (색약 배려 아이콘+문구)
        let m53Label = '';
        if (ok && typeof window !== 'undefined' && window.__HA_M53__ && window.__HA_M53__.ghostCheck) {
          try {
            const gc = window.__HA_M53__.ghostCheck(id, itemRot || 0, hoverTile.x, hoverTile.y);
            if (gc && !gc.ok) { ok = false; m53Label = gc.label || ''; }
          } catch (eM53g) {}
        }
        for (let i = 0; i < fp.length; i++) {
          const c = fp[i];
          if (inBounds(c[0], c[1])) diamond(c[0], c[1], 1, 1, 0.045, ok ? 'rgba(61,159,214,0.26)' : 'rgba(214,85,69,0.28)', ok ? 'rgba(42,111,176,0.8)' : 'rgba(160,50,37,0.8)', 1.4);
        }
        const sz = instSize({ itemId: id, rot: itemRot, x: hoverTile.x, y: hoverTile.y });
        const p = project(hoverTile.x + sz.w / 2, 0, hoverTile.y + sz.h / 2);
        const f = FR[itemFrameKey(id, itemRot || 0)];
        if (f) blit(f, p.x, p.y, sc, { alpha: 0.58 });
        if (m53Label) {
          const lp = project(hoverTile.x + sz.w / 2, 0.75, hoverTile.y + sz.h / 2);
          pill(m53Label, lp.x, lp.y - 10, { bg: 'rgba(150,44,32,0.94)', fg: '#fff', size: 10, border: 'rgba(255,170,150,0.95)' });
        }
      }
      // floats from core (legacy 2D pixel space → tile coords)
      // M5.2 — 플로팅 수익 글자 Y 스태거: 겹치면 위로 한 줄씩 쌓아 비겹침
      {
        const placedF = [];
        /* M6.2.3 [뮤즈 #508 P2⑤] — 허니 우드 ×1.15 팁 등 플로팅 텍스트가 우측 층 레일/아이콘 영역과 겹치거나 잘리지 않도록
           안전 우측 여백(rect.right 클램프)을 적용한다. */
        let floatSafeR = W - 5;
        let floatSafeL = 5;
        try {
          const vpEl = (typeof viewport !== 'undefined' && viewport) ? viewport : document.getElementById('viewport');
          const vpr = vpEl && vpEl.getBoundingClientRect ? vpEl.getBoundingClientRect() : { left: 0, right: W };
          const rlEl = document.getElementById('m61FloorRail');
          if (rlEl && rlEl.getBoundingClientRect) { const rr = rlEl.getBoundingClientRect(); if (rr.width > 0 && rr.left > vpr.left + 20 && rr.left < vpr.right) floatSafeR = Math.min(floatSafeR, rr.left - vpr.left - 5); }
          const stEl = document.querySelector('.side-tools');
          if (stEl && stEl.getBoundingClientRect) { const sr = stEl.getBoundingClientRect(); if (sr.width > 0 && sr.left > vpr.left + 20 && sr.left < vpr.right) floatSafeR = Math.min(floatSafeR, sr.left - vpr.left - 5); }
        } catch (eFR) {}
        /* M5.4 — 라벨·게이지(placed)를 장애물로 시드: 플로팅 텍스트가 '프런트데스크' 같은 이름표와 겹치지 않고 위로 쌓인다 */
        for (let pj = 0; pj < placed.length; pj++) { const r0 = placed[pj]; placedF.push({ x0: r0.x0 - 2, x1: r0.x1 + 2, y0: r0.y0 - 2, y1: r0.y1 + 2, seed: true }); }
        /* M6.6.2 P2-3 — +원 플로팅 동시 상한/합산 (m662_fixes.js prepareFloats) */
        let fview = floats;
        try { if (typeof window !== 'undefined' && window.__HA_M662__ && typeof window.__HA_M662__.prepareFloats === 'function') fview = window.__HA_M662__.prepareFloats(floats); } catch (eFP66) {}
        for (let i = 0; i < fview.length; i++) {
          const f = fview[i];
          const p = project(f.x / TILE, 0.95, f.y / TILE);
          ctx.font = 'bold 13px Pretendard, sans-serif';
          const tw = ctx.measureText(f.text).width;
          /* 좌우 클램프 — 텍스트 오른쪽 끝이 우측 레일/아이콘 왼쪽을 넘지 않게, 왼쪽 끝도 화면 밖으로 나가지 않게 */
          let fx = p.x;
          if (fx + tw / 2 + 4 > floatSafeR) fx = floatSafeR - tw / 2 - 4;
          if (fx - tw / 2 - 4 < floatSafeL) fx = floatSafeL + tw / 2 + 4;
          let py = p.y;
          for (let tries = 0; tries < 10; tries++) {
            let hit = false;
            for (let j = 0; j < placedF.length; j++) {
              const r = placedF[j];
              if (fx - tw / 2 - 4 < r.x1 && fx + tw / 2 + 4 > r.x0 && py - 15 < r.y1 && py + 4 > r.y0) { hit = true; break; }
            }
            if (!hit) break;
            py -= 20;
          }
          placedF.push({ x0: fx - tw / 2 - 4, x1: fx + tw / 2 + 4, y0: py - 15, y1: py + 4, x: fx, y: py, text: f.text, clampedX: fx !== p.x, amt: f.amt || 0, merged: f.merged || 0 });
          ctx.globalAlpha = Math.max(0, Math.min(1, f.life));
          ctx.textAlign = 'center'; ctx.textBaseline = 'alphabetic';
          ctx.lineWidth = 3; ctx.strokeStyle = 'rgba(255,255,255,0.94)';
          ctx.strokeText(f.text, fx, py);
          ctx.fillStyle = f.color || '#d9931c';
          ctx.fillText(f.text, fx, py);
          ctx.globalAlpha = 1;
        }
        try { if (typeof window !== 'undefined') { window.__HA_M52_FLOATS__ = placedF; window.__HA_FLOAT_SAFE_R__ = floatSafeR; } } catch (eM52f) {}
      }
      // selection box (item) — M3.1 gold glow halo + pulsing gold box (Gemini #310-3)
      if (selected && selected.kind === 'inst') {
        const inst = instByUid(selected.id);
        if (inst) {
          const sz = instSize(inst);
          const im = ITEM_META[m34BaseId(inst.itemId)] || {};
          const hh = Math.max(0.45, Math.min(1.7, (im.maxY || 0.6) + 0.08));
          const x0 = inst.x - 0.02, x1 = inst.x + sz.w + 0.02, z0 = inst.y - 0.02, z1 = inst.y + sz.h + 0.02;
          const pulse = 0.75 + 0.25 * Math.sin(t * 5.5);
          // warm ground halo under the selected piece
          const gp = project(inst.x + sz.w / 2, 0.03, inst.y + sz.h / 2);
          const grx = Math.max(18, (sz.w + sz.h) * 0.5 * SQ * cam.ppu * 1.05);
          const gry = Math.max(8, grx * 0.5);
          const hg = ctx.createRadialGradient(gp.x, gp.y, 0, gp.x, gp.y, grx);
          hg.addColorStop(0, 'rgba(255,214,96,' + (0.42 * pulse).toFixed(3) + ')');
          hg.addColorStop(0.55, 'rgba(255,196,58,' + (0.20 * pulse).toFixed(3) + ')');
          hg.addColorStop(1, 'rgba(255,196,58,0)');
          ctx.fillStyle = hg; ctx.beginPath(); ctx.ellipse(gp.x, gp.y, grx, gry, 0, 0, Math.PI * 2); ctx.fill();
          const C = [];
          for (let k = 0; k < 8; k++) C.push(project((k & 1) ? x1 : x0, (k & 2) ? hh : 0, (k & 4) ? z1 : z0));
          ctx.save();
          ctx.shadowColor = 'rgba(255,196,60,' + (0.95 * pulse).toFixed(3) + ')';
          ctx.shadowBlur = 14;
          ctx.strokeStyle = 'rgba(255,211,86,' + (0.82 + 0.18 * pulse).toFixed(3) + ')'; ctx.lineWidth = 2.4;
          ctx.beginPath();
          const edges = [[0, 1], [1, 3], [3, 2], [2, 0], [4, 5], [5, 7], [7, 6], [6, 4], [0, 4], [1, 5], [2, 6], [3, 7]];
          for (let e = 0; e < edges.length; e++) { ctx.moveTo(C[edges[e][0]].x, C[edges[e][0]].y); ctx.lineTo(C[edges[e][1]].x, C[edges[e][1]].y); }
          ctx.stroke();
          ctx.restore();
        }
      }
      // selected zone corner dashes (M5.0 — 그랜드 오픈 컷신 중에는 숨김)
      if (selected && selected.kind === 'zone' && !(function () { try { var M = (typeof window !== 'undefined') ? window.__HA_M50__ : null; return !!(M && M.cutActive && M.cutActive()); } catch (e) { return false; } })()) {
        const z = zoneById(selected.id);
        if (z) {
          const pts = [[z.x1, z.y1], [z.x2 + 1, z.y1], [z.x2 + 1, z.y2 + 1], [z.x1, z.y2 + 1]];
          ctx.strokeStyle = 'rgba(255,255,255,0.95)'; ctx.lineWidth = 2; ctx.setLineDash([5, 4]);
          ctx.beginPath();
          for (let i = 0; i < 4; i++) { const p = project(pts[i][0], 0.12, pts[i][1]); if (i === 0) ctx.moveTo(p.x, p.y); else ctx.lineTo(p.x, p.y); }
          ctx.closePath(); ctx.stroke(); ctx.setLineDash([]);
        }
      }
      // M4.4 — 선택한 벽·문·바닥 타일 강조 (탭 → 바로 철거 / 취소)
      if (selected && selected.kind === 'tile') {
        const _stl = (G.tiles[selected.y] && G.tiles[selected.y][selected.x]) ? G.tiles[selected.y][selected.x] : null;
        if (_stl) diamond(selected.x, selected.y, 1, 1, 0.06, 'rgba(255,196,60,0.32)', 'rgba(255,196,60,0.95)', 2.2);
      }
      // focus ring from alert chip jump
      if (focusFx) {
        const age = t - focusFx.born;
        if (age < -1 || age > 4.4) focusFx = null;
        else {
          const fade = age < 0.2 ? Math.max(0, age / 0.2) : (age > 3.6 ? Math.max(0, 1 - (age - 3.6) / 0.8) : 1);
          const R = focusFx.r * (1 + 0.08 * Math.sin(t * 6.5));
          const N = 28;
          ctx.beginPath();
          let st = false;
          for (let i = 0; i <= N; i++) {
            const a = (i / N) * Math.PI * 2;
            const p = project(focusFx.x + Math.cos(a) * R, 0.08, focusFx.z + Math.sin(a) * R);
            if (!st) { ctx.moveTo(p.x, p.y); st = true; } else ctx.lineTo(p.x, p.y);
          }
          ctx.closePath();
          ctx.fillStyle = 'rgba(232,107,88,' + (0.13 * fade) + ')'; ctx.fill();
          ctx.strokeStyle = 'rgba(232,107,88,' + (0.95 * fade) + ')'; ctx.lineWidth = 3; ctx.stroke();
        }
      }
      // M5.1 — 레스토랑 접시/대기 타이머/명대사 말풍선/설치 임팩트 (Canvas 2D 오버레이)
      if (typeof window !== 'undefined' && window.__HA_M51_DRAW__) { try { window.__HA_M51_DRAW__.overlay({ ctx: ctx, project: project, cam: cam, t: t, dt: dt, sc: sc, W: W, H: H }); } catch (eM51o) {} }
      // M6.3 — 반짝이는 빈 슬롯(층별 청사진) · 1탭 미리보기 강조 (Canvas 2D 오버레이)
      if (typeof window !== 'undefined' && window.__HA_M63_DRAW__) { try { window.__HA_M63_DRAW__.overlay({ ctx: ctx, project: project, cam: cam, t: t, dt: dt, sc: sc, W: W, H: H, pill: pill, diamond: diamond }); } catch (eM63d) {} }
    }

    // ---- tint & night glows ----
    function applyTint(hour, t) {
      const ls = lightAt(hour);
      const night = ls.night;
      const sunsetGate = (hour >= 15.2 || hour <= 6.4) ? 1 : 0;
      const sunset = clamp(1 - Math.abs(night - 0.42) / 0.42, 0, 1) * sunsetGate;
      const deep = clamp((night - 0.45) / 0.55, 0, 1);
      const morning = clamp(1 - Math.abs(night - 0.12) / 0.14, 0, 1) * (1 - deep) * (1 - sunsetGate);
      // M3.1 — time-of-day colour temperature, strengthened (Gemini #310-2)
      // morning 08:30: soft warm wash
      if (morning > 0.03) tintLayer('overlay', 255, 222, 174, 0.13 * morning);
      // golden hour: multiply warms the shadows, overlay lifts warm highlights, lighter adds glow
      // M3.6 — 동명님 "가로등 불 때문에 잘안보여": 노을·밤 글로우/틴트 대폭 완화
      if (sunset > 0.02) {
        tintLayer('multiply', 255, 255 - 46 * sunset, 255 - 96 * sunset, 0.34 * sunset);
        tintLayer('overlay', 255, 150 - 18 * sunset, 78, 0.20 * sunset);
        tintLayer('lighter', 255, 136, 50, 0.06 * sunset);
      }
      // deep night: indigo multiply + cool overlay (M3.6 — 호텔 내부·손님·가구가 읽히도록 부드럽게)
      if (deep > 0.02) {
        tintLayer('multiply', mix(255, 106, deep), mix(255, 124, deep), mix(255, 212, deep), 0.76 * deep);
        tintLayer('overlay', 56, 74, 170, 0.16 * deep);
      }
      // plain daylight: only a whisper of warmth so sprites keep their baked morning sun
      if (deep < 0.05 && sunset < 0.05 && morning < 0.05) tintLayer('multiply', 255, 251, 244, 0.05);
      if (deep > 0.05) {
        ctx.globalCompositeOperation = 'lighter';
        // warm glows at lamp anchors (item lights)
        let drawn = 0;
        for (let i = 0; i < G.instances.length && drawn < 22; i++) {
          const inst = G.instances[i];
          const im = ITEM_META[m34BaseId(inst.itemId)];
          if (!im || !im.lights || !im.lights.length) continue;
          const sz = instSize(inst);
          const ang = -(inst.rot || 0) * Math.PI / 2, ca = Math.cos(ang), sa = Math.sin(ang);
          for (let k = 0; k < im.lights.length && drawn < 22; k++) {
            const L = im.lights[k];
            const wx = inst.x + sz.w / 2 + L.x * ca + L.z * sa;
            const wz = inst.y + sz.h / 2 - L.x * sa + L.z * ca;
            const p = project(wx, L.y, wz);
            if (p.x < -60 || p.x > W + 60 || p.y < -60 || p.y > H + 60) continue;
            // M3.6 — 번짐(bloom blowout) 제거: 반경 약 45%, 중심 알파 0.08~0.14 이하의 은은한 불빛
            const rad = Math.max(14, (L.d || 3) * cam.ppu * 0.42);
            const g = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, rad);
            const li = clamp((L.i || 1) / 1.2, 0.55, 1.4);
            const a = Math.min(0.14, 0.085 * deep * li * (0.85 + 0.15 * Math.sin(t * 4 + i + k)));
            const col = (L.c !== undefined && L.c !== null) ? '#' + ('000000' + Number(L.c).toString(16)).slice(-6) : '#ffc070';
            g.addColorStop(0, hexA(col, a));
            g.addColorStop(0.5, hexA(col, a * 0.42));
            g.addColorStop(1, hexA(col, 0));
            ctx.fillStyle = g; ctx.beginPath(); ctx.arc(p.x, p.y, rad, 0, Math.PI * 2); ctx.fill();
            drawn++;
          }
        }
        // warm window glows on wall tiles that carry a window (M5.9 — 계절별 창문 불빛 색)
        const _m59wc = (typeof window !== 'undefined' && window.__HA_M59_DRAW__ && window.__HA_M59_DRAW__.windowCol) ? window.__HA_M59_DRAW__.windowCol() : null;
        const _wr = _m59wc ? _m59wc.rgb[0] : 255, _wg = _m59wc ? _m59wc.rgb[1] : 205, _wb = _m59wc ? _m59wc.rgb[2] : 120, _wm = _m59wc ? (_m59wc.mul || 1) : 1;
        if (tileCache) {
          const th = tileCache;
          for (let i = 0; i < th.walls.length && drawn < 48; i++) {
            const w = th.walls[i];
            if (!w[3]) continue;
            const x = w[0], y = w[1];
            if (x < cam.tx - 14 || x > cam.tx + 14 || y < cam.tz - 14 || y > cam.tz + 14) continue;
            const p = project(x + 0.5, 0.4, y + 0.5 + (w[3] & 1 ? 0.2 : -0.2));
            if (p.x < -30 || p.x > W + 30 || p.y < -30 || p.y > H + 30) continue;
            const rad = Math.max(10, 0.85 * cam.ppu * (0.9 + 0.1 * _wm));
            const g = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, rad);
            g.addColorStop(0, 'rgba(' + _wr + ',' + _wg + ',' + _wb + ',' + (0.10 * deep * _wm).toFixed(3) + ')');
            g.addColorStop(0.5, 'rgba(' + _wr + ',' + _wg + ',' + _wb + ',' + (0.042 * deep * _wm).toFixed(3) + ')');
            g.addColorStop(1, 'rgba(' + _wr + ',' + _wg + ',' + _wb + ',0)');
            ctx.fillStyle = g; ctx.beginPath(); ctx.arc(p.x, p.y, rad, 0, Math.PI * 2); ctx.fill();
            drawn++;
          }
        }
        // entry lanterns glow
        for (let i = 0; i < 2; i++) {
          const lx = G.entry.x + (i === 0 ? -0.55 : 1.55) + 0.5, lz = G.entry.y + 0.32 + 0.5;
          const p = project(lx, 0.86, lz);
          const rad = Math.max(12, 3.0 * cam.ppu * 0.30);
          const g = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, rad);
          g.addColorStop(0, 'rgba(255,200,120,' + (0.12 * deep).toFixed(3) + ')');
          g.addColorStop(0.5, 'rgba(255,200,120,' + (0.05 * deep).toFixed(3) + ')');
          g.addColorStop(1, 'rgba(255,200,120,0)');
          ctx.fillStyle = g; ctx.beginPath(); ctx.arc(p.x, p.y, rad, 0, Math.PI * 2); ctx.fill();
        }
        ctx.globalCompositeOperation = 'source-over';
        // fireflies
        if (night > 0.5) {
          const fa = clamp((night - 0.5) * 2, 0, 1);
          for (let i = 0; i < 18; i++) {
            const fx = cam.tx + Math.sin(t * 0.22 + i * 1.7) * (6 + (i % 3) * 2) + Math.cos(t * 0.13 + i * 2.3) * 2;
            const fz = cam.tz + Math.cos(t * 0.19 + i * 1.3) * (5 + (i % 4) * 2) + Math.sin(t * 0.11 + i * 1.9) * 2;
            const fy = 0.4 + 0.5 * (0.5 + 0.5 * Math.sin(t * 0.9 + i * 2.1));
            const p = project(fx, fy, fz);
            if (p.x < 0 || p.x > W || p.y < 0 || p.y > H) continue;
            ctx.fillStyle = 'rgba(255,236,150,' + (fa * (0.45 + 0.4 * Math.sin(t * 2.2 + i))).toFixed(3) + ')';
            ctx.beginPath(); ctx.arc(p.x, p.y, 1.8, 0, Math.PI * 2); ctx.fill();
          }
        }
      }
      /* M6.6.2 P2-1 — 5F 밤 따뜻한 실내 조명 보강 (라운지 바닥·테이블·가구·캐릭터 웜 글로우) */
      try {
        if (deep > 0.05 && typeof window !== 'undefined' && window.__HA_M661__ && typeof window.__HA_M661__.nightWarm === 'function') {
          window.__HA_M661__.nightWarm({ ctx: ctx, project: project, cam: cam, W: W, H: H, t: t, deep: deep, hour: hour });
        }
      } catch (eNW66) {}
    }

    // ---- main render ----
    let lastCash = null, lastGuestsN = 0, lastCoinAt = 0, frameCount = 0, lastFps = 0, fpsAcc = 0, fpsN = 0;
    function render(dt) {
      if (!dt || dt <= 0) dt = 0.016;
      const cwNow = viewport.clientWidth || 0, chNow = viewport.clientHeight || 0;
      if (cwNow > 0 && chNow > 0 && (cwNow !== W || chNow !== H)) resize();
      const t = performance.now() / 1000;
      frameCount++;
      fpsAcc += dt; fpsN++;
      if (fpsN >= 30) { lastFps = fpsN / fpsAcc; fpsAcc = 0; fpsN = 0; }

      const frac = (G.gameTime % DAY_SECONDS) / DAY_SECONDS;
      const hour = hourOverride >= 0 ? hourOverride : ((frac * 24) + M3_START_HOUR) % 24;
      lastHour = hour;

      // camera smoothing
      const k = Math.min(1, dt * 9), kz = Math.min(1, dt * 7);
      cam.tx += (cam.gx - cam.tx) * k; cam.tz += (cam.gz - cam.tz) * k;
      cam.ppu += (cam.ppuT - cam.ppu) * kz;

      // world change detect
      if (G !== lastG || (G.cols + 'x' + G.rows) !== lastDims) {
        lastG = G; lastDims = G.cols + 'x' + G.rows; lastTileSig = ''; lastZoneSig = '';
        doorAng = {}; tileCache = null; decorKey = '';
        centerCamera(); cam.tx = cam.gx; cam.tz = cam.gz; cam.ppu = cam.ppuT;
      }
      const sig = computeTileSig();
      const nowMs = performance.now();
      if (sig !== lastTileSig) { lastTileSig = sig; pendingGround = true; sigAt = nowMs; }
      if (!tileCache || (pendingGround && nowMs - sigAt > 70)) { buildTileCache(); pendingGround = false; }
      const zs = computeZoneSig();
      if (zs !== lastZoneSig) lastZoneSig = zs;

      // walls lower gently when zoomed in (close-up readability)
      const wallTargetY = cam.ppu > 74 ? 0.72 : 1;
      wallScaleY += (wallTargetY - wallScaleY) * Math.min(1, dt * 6);

      // sound hooks (same as M2)
      if (lastCash === null) lastCash = G.cash;
      if (G.cash < lastCash - 0.5 && t - lastCoinAt > 0.25) { lastCoinAt = t; if (typeof AudioFX !== 'undefined') AudioFX.play('place'); }
      lastCash = G.cash;
      if (G.guests.length > lastGuestsN && typeof AudioFX !== 'undefined') AudioFX.play('ding');
      lastGuestsN = G.guests.length;

      // ---- draw ----
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.imageSmoothingEnabled = true;
      ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
      drawGroundAndObjects(t, dt);
      applyTint(hour, t);
      // M5.9 — 4계절 앰비언트 틴트(크로스페이드) + 날씨 입자 (라벨·버튼 오버레이보다 먼저 → UI 틴트 제외)
      const _skyW = !!(typeof window !== 'undefined' && window.__HA_M661__ && typeof window.__HA_M661__.skyOn === 'function' && window.__HA_M661__.skyOn());
      if (_skyW) {
        try { if (window.__HA_M661__.skyWeather) window.__HA_M661__.skyWeather({ ctx: ctx, project: project, cam: cam, t: t, dt: dt, W: W, H: H, hour: hour }); } catch (eM661w2) {}
      } else {
        try { if (typeof window !== 'undefined' && window.__HA_M59_DRAW__ && window.__HA_M59_DRAW__.weather) window.__HA_M59_DRAW__.weather({ ctx: ctx, project: project, cam: cam, t: t, dt: dt, W: W, H: H, hour: hour }); } catch (eM59w) {}
      }
      drawOverlays(t, dt);
    }

    // ---- gestures ----
    const ptrs = new Map();
    let drag = null, pinch = null;
    function ignorePointerTarget(e) {
      const tg = e && e.target;
      if (!tg || tg === viewport || tg === cv || tg === canvas) return false;
      try { if (tg.closest) return !!tg.closest('button, .inspect-panel, .alert-strip, .guide-pill, .hire-hint, .toast, .ha3d-diag, #haDiagBadge, #m50AlertPop, #m50Cut'); } catch (er) {}
      return false;
    }
    function localXY(e) { const r = viewport.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top }; }
    function panByPixels(dx, dy) {
      const A = dx / (cam.ppu * SQ), B = dy / (cam.ppu * SQ * SEL);
      cam.gx -= (A + B) / 2; cam.gz -= (B - A) / 2;
      cam.gx = clamp(cam.gx, -2, G.cols + 2); cam.gz = clamp(cam.gz, -2, G.rows + 2);
      cam.tx += (cam.gx - cam.tx) * 0.6; cam.tz += (cam.gz - cam.tz) * 0.6;
    }
    function tapSelectM3(sx, sy) {
      // M3.5 — 입구 아치(성문) 탭 → 호텔 대시보드 (오늘 입장 손님 · 오늘 매출 · 호텔 이름 변경)
      {
        const af = FR['arch'];
        if (af) {
          const ap = project(G.entry.x + 0.5, 0, G.entry.y + 0.5);
          const asc = cam.ppu / S;
          const ax0 = ap.x - af[5] * asc, ay0 = ap.y - af[6] * asc, aw = af[3] * asc, ah = af[4] * asc;
          if (sx >= ax0 && sx <= ax0 + aw && sy >= ay0 && sy <= ay0 + ah && typeof m35OpenArchDashboard === 'function') {
            m35OpenArchDashboard();
            try { if (typeof AudioFX !== 'undefined') AudioFX.play('tap'); } catch (eA) {}
            return;
          }
        }
      }
      if (typeof window !== 'undefined' && window.__HA_M63_TAP__) {
        try { const tt0 = screenToTile(sx, sy); if (window.__HA_M63_TAP__(sx, sy, tt0)) return; } catch (eM63t) {}
      }
      let hit = null, best = 30;
      for (let i = 0; i < G.guests.length; i++) {
        const g = G.guests[i];
        if (!m61ViewSameFloor(g)) continue;
        const gv = charVis(g.id, g.x, g.y);
        const p = project(gv.x + 0.5, 0.45, gv.z + 0.5);
        const d = Math.hypot(p.x - sx, p.y - sy);
        if (d < best) { best = d; hit = { kind: 'guest', id: g.id }; }
      }
      for (let i = 0; i < G.staff.length; i++) {
        const s = G.staff[i];
        if (!m61ViewSameFloor(s)) continue;
        const sv = charVis(s.id, s.x, s.y);
        const p = project(sv.x + 0.5, 0.5, sv.z + 0.5);
        const d = Math.hypot(p.x - sx, p.y - sy);
        if (d < best) { best = d; hit = { kind: 'staff', id: s.id }; }
      }
      const tt = screenToTile(sx, sy);
      if (!hit) {
        const instH = instHitAt(sx, sy);
        if (instH) hit = { kind: 'inst', id: instH.uid };
        else if (tt) {
          const inst = itemAt(tt.x, tt.y);
          const z = zoneAt(tt.x, tt.y);
          if (inst) hit = { kind: 'inst', id: inst.uid };
          else if (z) hit = { kind: 'zone', id: z.id };
        }
      }
      selected = hit;
      if (selected && !inspectorOpen) { inspectorOpen = true; inspectPanel.classList.add('show'); }
      updateInspector();
      if (hit && hit.kind === 'staff' && typeof m34OpenStaffCard === 'function') { const st = staffById(hit.id); if (st) m34OpenStaffCard(st); }
      if (typeof AudioFX !== 'undefined') AudioFX.play('tap');
    }
    function pointerDown(e) {
      if (ignorePointerTarget(e)) return;
      const p = localXY(e);
      ptrs.set(e.pointerId, { x: p.x, y: p.y, id: e.pointerId });
      try { if (viewport.setPointerCapture) viewport.setPointerCapture(e.pointerId); } catch (er) {}
      if (ptrs.size === 2) {
        const arr = Array.from(ptrs.values());
        const mx = (arr[0].x + arr[1].x) / 2, my = (arr[0].y + arr[1].y) / 2;
        pinch = { d: Math.max(24, Math.hypot(arr[0].x - arr[1].x, arr[0].y - arr[1].y)), ppu: cam.ppuT, ground: unproject(mx, my) };
        drag = null; dragStartTile = null; dragCurTile = null;
        return;
      }
      if (ptrs.size > 2) return;
      hoverTile = screenToTile(p.x, p.y);
      lastPaintKey = '';
      drag = { sx: p.x, sy: p.y, lx: p.x, ly: p.y, dist: 0, moved: false, action: 'none', startTile: hoverTile };
      if (tool === 'pan') drag.action = 'pan';
      else if (isPaintTool()) { drag.action = 'paint'; if (hoverTile) paintAt(hoverTile.x, hoverTile.y); }
      else if (tool.indexOf('zone:') === 0 || tool === 'zoneerase') { drag.action = 'zone'; dragStartTile = hoverTile; dragCurTile = hoverTile; }
      else if (tool.indexOf('item:') === 0) drag.action = 'place';
      else if (tool === 'roomtpl') drag.action = 'roomtpl';
    }
    function pointerMove(e) {
      const p = localXY(e);
      const cur = ptrs.get(e.pointerId);
      if (!cur) {
        if (e.pointerType === 'mouse') hoverTile = screenToTile(p.x, p.y);
        return;
      }
      const dx = p.x - cur.x, dy = p.y - cur.y;
      cur.x = p.x; cur.y = p.y;
      if (ptrs.size === 2 && pinch) {
        const arr = Array.from(ptrs.values());
        const d = Math.max(1, Math.hypot(arr[0].x - arr[1].x, arr[0].y - arr[1].y));
        cam.ppuT = clamp(pinch.ppu * (d / pinch.d), PPU_MIN, PPU_MAX);
        cam.ppu += (cam.ppuT - cam.ppu) * 0.5;
        const mx = (arr[0].x + arr[1].x) / 2, my = (arr[0].y + arr[1].y) / 2;
        const gnow = unproject(mx, my);
        if (gnow && pinch.ground) {
          cam.gx = clamp(cam.gx + (pinch.ground.x - gnow.x), -2, G.cols + 2);
          cam.gz = clamp(cam.gz + (pinch.ground.z - gnow.z), -2, G.rows + 2);
          cam.tx = cam.gx; cam.tz = cam.gz;
        }
        return;
      }
      if (!drag) return;
      drag.dist += Math.hypot(dx, dy);
      if (drag.dist > 7) drag.moved = true;
      hoverTile = screenToTile(p.x, p.y);
      if (drag.action === 'pan') {
        panByPixels(dx, dy);
      } else if (drag.action === 'paint') {
        if (hoverTile) paintAt(hoverTile.x, hoverTile.y);
      } else if (drag.action === 'zone') {
        if (hoverTile) dragCurTile = hoverTile;
      }
    }
    function pointerUp(e) {
      const p = localXY(e);
      ptrs.delete(e.pointerId);
      if (ptrs.size < 2) pinch = null;
      if (!drag) return;
      const d = drag; drag = null;
      const tt = screenToTile(p.x, p.y);
      if (d.action === 'pan' && !d.moved) { tapSelectM3(p.x, p.y); }
      else if (d.action === 'zone') {
        if (tool.indexOf('zone:') === 0 && dragStartTile && tt) {
          const z = paintZone(tool.slice(5), dragStartTile.x, dragStartTile.y, tt.x, tt.y);
          if (z) showToast('🟩 ' + z.name + ' 구역 지정');
          renderStrip();
        } else if (tool === 'zoneerase' && !d.moved && tt) {
          const z = zoneAt(tt.x, tt.y);
          if (z) { const zr = eraseZone(z.id); if (zr !== false) showToast('🧽 ' + z.name + ' 구역 삭제'); selected = null; }
        }
        dragStartTile = null; dragCurTile = null;
      } else if (d.action === 'place' && tt) {
        const inst = tryPlaceItem(tool.slice(5), tt.x, tt.y, itemRot);
        if (inst) addFloat((tt.x + 0.5) * TILE, tt.y * TILE, '📐 주문!', '#3d7fd0');
      } else if (d.action === 'roomtpl' && !d.moved && tt) {
        if (typeof m34PlaceRoomTemplate === 'function') m34PlaceRoomTemplate(tt.x, tt.y);
      }
      hoverTile = tt;
      updateHud();
    }
    function pointerCancel(e) { ptrs.delete(e.pointerId); if (ptrs.size < 2) pinch = null; drag = null; dragStartTile = null; dragCurTile = null; }
    function pointerLeave(e) { if (e && e.pointerType === 'mouse' && !ptrs.size) hoverTile = null; }
    function wheel(e) { if (e && e.preventDefault) e.preventDefault(); cam.ppuT = clamp(cam.ppuT * Math.exp(-(e.deltaY || 0) * 0.0012), PPU_MIN, PPU_MAX); }

    resize();
    centerCamera();
    cam.tx = cam.gx; cam.tz = cam.gz; cam.ppu = cam.ppuT;

    return {
      is3D: true, engine: 'M3-ISO',
      resize: resize, centerCamera: centerCamera, centerOnTile: centerOnTile, focusTile: focusTile, screenToTile: screenToTile,
      clearFocusFx: function () { focusFx = null; },
      fitTarget: fitTarget,
      drawOrder: function () { return lastDrawOrder.slice(); },
      allLabels: function () { return lastLabels.slice(); },
      /* M5.2 — 포즈 드로잉용 프레임 조회 */
      frame: function (key) { const f = FR[key]; if (!f) return null; const im = imgs[f[0]]; if (!im || !im.complete || !im.naturalWidth) return null; return { im: im, f: f }; },
      frameMeta: function (key) { return FR[key] || null; },
      /* M6.6 — 캐릭터 스프라이트 드로우 카운트(역할별) · 리셋 · charFrameKey 조회 */
      charDrawStats: function () { return { draw: Object.assign({}, M3_CHAR_DRAW), ok: Object.assign({}, M3_CHAR_OK), miss: Object.assign({}, M3_CHAR_MISS) }; },
      resetCharDraw: function () { for (const k in M3_CHAR_DRAW) delete M3_CHAR_DRAW[k]; for (const k in M3_CHAR_OK) delete M3_CHAR_OK[k]; for (const k in M3_CHAR_MISS) delete M3_CHAR_MISS[k]; return true; },
      staffSpriteRole: staffSpriteRole,
      staffAnthroRole: staffAnthroRole,
      charKey: function (base, dir) { return charFrameKey(base, dir); },
      /* M6.0 — 말풍선 앵커용: 캐릭터 현재 방향·프레임 메타 */
      charMeta: function (id, base) {
        const st = charStates[id]; const dir = st ? (st.dir | 0) : 0;
        const key = charFrameKey(base, dir); const f = FR[key] || null;
        return f ? { dir: dir, key: key, f: f } : { dir: dir, key: key, f: null };
      },
      /* M5.2 — 월드 좌표 → 뷰포트(캔버스) 픽셀 (QA 탭 좌표용) */
      projectToScreen: function (wx, wy, wz) { const p = project(wx, wy, wz); return { x: p.x, y: p.y }; },
      zoomStep: zoomStep, rotateCam: rotateCam, project: project,
      pointerDown: pointerDown, pointerMove: pointerMove, pointerUp: pointerUp, pointerCancel: pointerCancel, pointerLeave: pointerLeave, wheel: wheel,
      /* M4.3 — 2손가락 핀치/이동(카메라) · 스냅샷용 */
      camState: function () { return { gx: cam.gx, gz: cam.gz, tx: cam.tx, tz: cam.tz, ppu: cam.ppu, ppuT: cam.ppuT }; },
      setCam: function (o) {
        if (!o) return;
        if (o.ppuT !== undefined) cam.ppuT = clamp(o.ppuT, PPU_MIN, PPU_MAX);
        if (o.gx !== undefined) cam.gx = o.gx;
        if (o.gz !== undefined) cam.gz = o.gz;
        clampTarget();
        if (o.snap) { cam.tx = cam.gx; cam.tz = cam.gz; if (o.ppuT !== undefined) cam.ppu = cam.ppuT; }
      },
      unproject: unproject, panByPixels: panByPixels,
      render: render,
      setHourOverride: function (h) { hourOverride = h; },
      hour: function () { return lastHour; },
      debug: function () {
        let selUid = null;
        try { if (selected && selected.kind === 'inst' && instByUid(selected.id)) selUid = selected.id; } catch (eSel) {}
        const aInfo = [];
        for (let i = 0; i < meta.atlases.length; i++) {
          const im = imgs[i];
          const aw = (im && im.naturalWidth) || meta.atlases[i].w || 0, ah = (im && im.naturalHeight) || meta.atlases[i].h || 0;
          aInfo.push({ file: meta.atlases[i].file, w: aw, h: ah, bytes: aw * ah * 4 });
        }
        return {
          mode: '3d-iso', build: 'M6.7.16', engine: 'M3-ISO', frames: Object.keys(FR).length, atlases: meta.atlases.length, m50: { labelsOn: m50Lbl(), thoughtCap: m50Lbl() ? 2 : 1, bubbleCap: 2, bubbleTotalCap: m50Lbl() ? 2 : 1, bubbleMinPx: 11 }, floorDecor: lastFloorDecor.slice(0, 16),
          imgLoaded: imgLoaded, imgFailed: imgFailed, ppu: Math.round(cam.ppu * 10) / 10, tx: Math.round(cam.tx * 10) / 10, tz: Math.round(cam.tz * 10) / 10,
          viewW: W, viewH: H, dpr: dpr, hour: Math.round(lastHour * 100) / 100, fps: Math.round(lastFps), frameCount: frameCount,
          instances: G.instances.length, zones: G.zones.length, guests: G.guests.length, staff: G.staff.length,
          labels: lastLabels.slice(0, 24), labelClamped: labelClampCount, safeX: SAFE_X, safeY: SAFE_Y,
          bubbles: lastBubbles.slice(0, 8), emotions: lastEmotions.slice(0, 8), bubbleCap: 2, bubbleTotalCap: m50Lbl() ? 2 : 1, bubbleTotal: lastBubbles.length + lastThoughts.length, bubbleMinPx: 11, labelDrops: lastDrops, labelOverlaps: lastOverlaps,
          safeRight: (m37EnvCache && m37EnvCache.env) ? Math.round(m37EnvCache.env.r) : (W - SAFE_X),
          obstacles: (m37EnvCache && m37EnvCache.env) ? m37EnvCache.env.obs.map(function (o) { return { x0: Math.round(o.x0), y0: Math.round(o.y0), x1: Math.round(o.x1), y1: Math.round(o.y1) }; }) : [],
          glow: selUid, glowFrames: selGlowFrames, cull: lastCull,
          gauges: lastGauges.slice(0, 14), thoughts: lastThoughts.slice(0, 6), roomBadges: lastRoomBadges.slice(0, 8), staffTags: lastStaffTags.slice(0, 12),
          emptyHint: (!G.zones.length && !G.instances.length), atlasesInfo: aInfo,
          charDirs: (function () {
            const out = [];
            for (let i = 0; i < G.guests.length; i++) { const g = G.guests[i]; const st = charStates[g.id]; if (st) out.push({ kind: 'guest', id: g.id, dir: st.dir, tile: [Math.round(g.x * 100) / 100, Math.round(g.y * 100) / 100], vis: [Math.round(st.vx * 100) / 100, Math.round(st.vz * 100) / 100], moving: st.moving, speed: Math.round(st.speed * 100) / 100, key: charFrameKey('guest:' + g.kindId, st.dir) }); }
            for (let i = 0; i < G.staff.length; i++) { const s = G.staff[i]; const st = charStates[s.id]; if (st && m61ViewSameFloor(s)) out.push({ kind: 'staff', id: s.id, role: s.role, dir: st.dir, tile: [Math.round(s.x * 100) / 100, Math.round(s.y * 100) / 100], vis: [Math.round(st.vx * 100) / 100, Math.round(st.vz * 100) / 100], moving: st.moving, speed: Math.round(st.speed * 100) / 100, key: charFrameKey(s.role === 'server' ? 'kong' : staffBaseKey(s.role), st.dir) }); }
            return out;
          })(),
          charDirVec: CHAR_DIR_VEC.map(function (v) { return [Math.round(v.x * 1000) / 1000, Math.round(v.y * 1000) / 1000]; }),
          dirStat: { samples: M3_DIR_STAT.samples, switches: M3_DIR_STAT.switches, maxGap: Math.round(M3_DIR_STAT.maxGap * 1000) / 1000, hist: M3_DIR_STAT.hist.slice() },
          initError: H3_LAST_ERR || ''
        };
      }
    };
  }
