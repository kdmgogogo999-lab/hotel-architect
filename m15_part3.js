
  /* ------------------------------------------------------------------
   * 11-O. 바닥 · 벽 · 문 · 조명 · 가구 렌더
   * ------------------------------------------------------------------ */
  function drawFloors() {
    const vw = viewport.clientWidth || 1, vh = viewport.clientHeight || 1;
    const left = Math.max(0, Math.floor(-camX / (TILE * zoom)) - 1);
    const top = Math.max(0, Math.floor(-camY / (TILE * zoom)) - 1);
    const right = Math.min(G.cols - 1, Math.floor((vw - camX) / (TILE * zoom)) + 1);
    const bottom = Math.min(G.rows - 1, Math.floor((vh - camY) / (TILE * zoom)) + 1);
    for (let y = top; y <= bottom; y++) {
      if (!G.tiles[y]) continue;
      let x = left;
      while (x <= right) {
        const fps = G.tiles[y][x].floor;
        let x2 = x;
        while (x2 + 1 <= right && G.tiles[y][x2 + 1].floor === fps) x2++;
        const tx = TEX[fps] || TEX.grass;
        ctx.fillStyle = (tx && tx.pattern) ? tx.pattern : (FLOOR_FALLBACK[fps] || '#a6cc86');
        ctx.fillRect(x * TILE, y * TILE, (x2 - x + 1) * TILE, TILE);
        x = x2 + 1;
      }
    }
    // 도로 디테일
    for (let y = top; y <= bottom; y++) {
      for (let x = left; x <= right; x++) {
        const t = G.tiles[y][x];
        if (t.floor !== 'road') continue;
        const px = x * TILE, py = y * TILE;
        fillRR(ctx, px, py, TILE, 6, 0, lg(ctx, 0, py, 0, py + 6, [[0, '#e3ddd1'], [1, '#b9b3a7']]));
        fillRR(ctx, px, py + 5, TILE, 2, 0, 'rgba(50,48,44,0.25)');
        if (x % 2 === 0) fillRR(ctx, px + 7, py + TILE / 2 - 3, TILE - 14, 5, 2.5, 'rgba(255,250,235,0.85)');
        if (Math.abs(x - G.entry.x) <= 1 && y === G.rows - 1) {
          for (let i = 0; i < 3; i++) fillRR(ctx, px + 6 + i * 13, py + 12, 8, TILE - 17, 2, 'rgba(255,255,255,0.7)');
        }
      }
    }
    // 타일 그리드
    if (zoom > 0.55) {
      ctx.strokeStyle = (mode === 'build' || mode === 'zone') ? 'rgba(60,48,36,0.15)' : 'rgba(60,48,36,0.06)';
      ctx.lineWidth = 1;
      ctx.beginPath();
      for (let x = left; x <= right + 1; x++) { const lx = x * TILE + 0.5; ctx.moveTo(lx, top * TILE); ctx.lineTo(lx, (bottom + 1) * TILE); }
      for (let y = top; y <= bottom + 1; y++) { const ly = y * TILE + 0.5; ctx.moveTo(left * TILE, ly); ctx.lineTo((right + 1) * TILE, ly); }
      ctx.stroke();
    }
    // 벽·문 AO 그림자
    for (let y = top; y <= bottom; y++) {
      for (let x = left; x <= right; x++) {
        const t = G.tiles[y][x];
        if (!t.wall && !t.door) continue;
        const px = x * TILE, py = y * TILE;
        if (y + 1 < G.rows && !G.tiles[y + 1][x].wall) {
          ctx.fillStyle = lg(ctx, 0, py + TILE, 0, py + TILE + 12, [[0, 'rgba(40,28,18,0.26)'], [1, 'rgba(40,28,18,0)']]);
          ctx.fillRect(px, py + TILE, TILE, 12);
        }
        if (x + 1 < G.cols && !G.tiles[y][x + 1].wall) {
          ctx.fillStyle = lg(ctx, px + TILE, 0, px + TILE + 6, 0, [[0, 'rgba(40,28,18,0.16)'], [1, 'rgba(40,28,18,0)']]);
          ctx.fillRect(px + TILE, py + 2, 6, TILE);
        }
      }
    }
  }

  function drawZones() {
    for (let zi = 0; zi < G.zones.length; zi++) {
      const z = G.zones[zi];
      const zt = ZONE_TYPES[z.type];
      const x0 = z.x1 * TILE, y0 = z.y1 * TILE, zw = (z.x2 - z.x1 + 1) * TILE, zh = (z.y2 - z.y1 + 1) * TILE;
      ctx.fillStyle = z.status === 'valid' ? hexA(zt.color, 0.12) : 'rgba(201, 76, 56, 0.10)';
      ctx.fillRect(x0, y0, zw, zh);
      if (z.status === 'valid') {
        ctx.strokeStyle = hexA(zt.color, 0.85); ctx.lineWidth = 2.5; ctx.strokeRect(x0 + 1.5, y0 + 1.5, zw - 3, zh - 3);
      } else {
        ctx.setLineDash([7, 5]); ctx.strokeStyle = '#c94c38'; ctx.lineWidth = 2.2; ctx.strokeRect(x0 + 1.5, y0 + 1.5, zw - 3, zh - 3); ctx.setLineDash([]);
      }
      if (selected && selected.kind === 'zone' && selected.id === z.id) {
        ctx.strokeStyle = '#fff'; ctx.lineWidth = 2; ctx.setLineDash([4, 4]); ctx.strokeRect(x0 + 4, y0 + 4, zw - 8, zh - 8); ctx.setLineDash([]);
      }
      overlayDraws.push((function (zz, zt2, x, y) {
        return function () {
          const label = zt2.emoji + ' ' + zz.name + (zz.type === 'room' && zz.status === 'valid' ? ' ' + '★'.repeat(zz.grade) : '');
          ctx.font = 'bold 11px Pretendard, sans-serif';
          const tw = ctx.measureText(label).width + 14;
          ctx.fillStyle = zz.status === 'valid' ? 'rgba(255,253,247,0.94)' : 'rgba(255,240,236,0.95)';
          ctx.beginPath(); ctx.roundRect(x + 4, y + 4, tw, 17, 8); ctx.fill();
          ctx.strokeStyle = zz.status === 'valid' ? zt2.color : '#c94c38'; ctx.lineWidth = 1.2; ctx.stroke();
          ctx.fillStyle = '#352922'; ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
          ctx.fillText(label, x + 11, y + 13);
          if (zz.status !== 'valid') {
            const txt = '⚠ ' + zz.reasonCodes.map(function (r) { return REASON_LABEL[r]; }).join(' · ');
            ctx.font = 'bold 10px Pretendard, sans-serif';
            const tw2 = ctx.measureText(txt).width + 10;
            ctx.fillStyle = '#c94c38';
            ctx.beginPath(); ctx.roundRect(x + 4, y + 23, tw2, 15, 7); ctx.fill();
            ctx.fillStyle = '#fff'; ctx.fillText(txt, x + 9, y + 31);
          }
        };
      })(z, zt, x0, y0));
    }
  }

  function drawWall(x, y) {
    const px = x * TILE, py = y * TILE;
    const up = y > 0 ? G.tiles[y - 1][x] : null;
    const dn = y < G.rows - 1 ? G.tiles[y + 1][x] : null;
    const lf = x > 0 ? G.tiles[y][x - 1] : null;
    const rt = x < G.cols - 1 ? G.tiles[y][x + 1] : null;
    const leftW = lf && lf.wall;
    const rightW = rt && rt.wall;
    const topY = py - 12, capH = 15, faceY = py + 3, faceH = TILE - 5;
    // 앞면
    fillRR(ctx, px + 0.5, faceY, TILE - 1, faceH, 3, lg(ctx, 0, faceY, 0, faceY + faceH, [[0, '#f3e6d2'], [0.55, '#e2ceb3'], [1, '#c3a988']]));
    // 패널 라인
    for (let i = 1; i <= 2; i++) line(ctx, px + i * TILE / 3, faceY + 4, px + i * TILE / 3, faceY + faceH - 13, 'rgba(120,90,60,0.14)', 1);
    // 우드 웨인스코트
    fillRR(ctx, px + 0.5, faceY + faceH - 11, TILE - 1, 11, 2, lg(ctx, 0, faceY + faceH - 11, 0, faceY + faceH, [[0, '#c69a6a'], [1, '#96704a']]));
    line(ctx, px + 1, faceY + faceH - 11.5, px + TILE - 1, faceY + faceH - 11.5, 'rgba(255,240,215,0.55)', 1.2);
    // 걸레받이
    fillRR(ctx, px + 0.5, faceY + faceH - 3.5, TILE - 1, 3.5, 1.5, '#8c6a48');
    // 상단 캡
    fillRR(ctx, px - 0.5, topY, TILE + 1, capH, 3.5, lg(ctx, 0, topY, 0, topY + capH, [[0, '#fffbf1'], [0.6, '#f0e2cb'], [1, '#d8c0a0']]));
    strokeRR(ctx, px - 0.2, topY + 0.5, TILE + 0.4, capH - 1, 3.5, 'rgba(130,100,70,0.5)', 1);
    line(ctx, px + 3, topY + 2, px + TILE - 3, topY + 2, 'rgba(255,255,255,0.85)', 1.2);
    // 모서리 기둥
    if (!leftW) {
      fillRR(ctx, px - 1, topY - 1.5, 5.5, capH + faceH + 6, 2, lg(ctx, 0, topY, 0, topY + capH + faceH, [[0, '#fbf1e0'], [1, '#b99a76']]));
      strokeRR(ctx, px - 1, topY - 1.5, 5.5, capH + faceH + 6, 2, 'rgba(110,80,50,0.45)', 0.9);
    }
    if (!rightW) {
      fillRR(ctx, px + TILE - 4.5, topY - 1.5, 5.5, capH + faceH + 6, 2, lg(ctx, 0, topY, 0, topY + capH + faceH, [[0, '#fbf1e0'], [1, '#b99a76']]));
      strokeRR(ctx, px + TILE - 4.5, topY - 1.5, 5.5, capH + faceH + 6, 2, 'rgba(110,80,50,0.45)', 0.9);
    }
    // 외벽 창문 (밤에 불이 켜짐)
    const exterior = (!up || (!up.wall && !up.door && (up.floor === 'grass' || up.floor === 'road'))) && dn && !dn.wall && !dn.door && dn.floor !== 'road';
    if (exterior) {
      const lit = curLight.glow > 0.12;
      const wx = px + TILE / 2 - 11, wy = faceY + 5, ww = 22, wh = 16;
      fillRR(ctx, wx - 2, wy - 2, ww + 4, wh + 4, 3, '#8a6545');
      if (lit) {
        fillRR(ctx, wx, wy, ww, wh, 2, lg(ctx, 0, wy, 0, wy + wh, [[0, '#ffe9a8'], [1, '#f2b85a']]));
        frameLights.push({ x: px + TILE / 2, y: faceY + 13, r: 34, a: 0.5 * curLight.glow, c: [255, 196, 110] });
      } else {
        fillRR(ctx, wx, wy, ww, wh, 2, lg(ctx, 0, wy, 0, wy + wh, [[0, '#d8eefb'], [1, '#9cc6e0']]));
      }
      line(ctx, px + TILE / 2, wy, px + TILE / 2, wy + wh, '#8a6545', 2);
      line(ctx, wx, wy + wh / 2, wx + ww, wy + wh / 2, '#8a6545', 1.6);
      fillRR(ctx, wx - 4, wy + wh + 2, ww + 8, 2.6, 1.3, '#c9b294');
    }
  }

  function drawDoor(x, y) {
    const px = x * TILE, py = y * TILE;
    const st = doorAnim.get(x + ',' + y);
    const open = st ? st.open : 0;
    fillRR(ctx, px + 2, py + 14, TILE - 4, TILE - 18, 4, 'rgba(60,42,28,0.22)');
    fillRR(ctx, px + 3, py + 16, TILE - 6, TILE - 22, 3, lg(ctx, 0, py + 16, 0, py + TILE - 6, [[0, '#c89b6e'], [1, '#a97b52']]));
    fillRR(ctx, px - 1, py - 6, 6, TILE + 6, 2.5, lg(ctx, 0, py - 6, 0, py + TILE, [[0, '#f2e4cf'], [1, '#b3926e']]));
    fillRR(ctx, px + TILE - 5, py - 6, 6, TILE + 6, 2.5, lg(ctx, 0, py - 6, 0, py + TILE, [[0, '#f2e4cf'], [1, '#b3926e']]));
    strokeRR(ctx, px - 0.5, py - 5.5, 5, TILE + 5, 2.5, 'rgba(100,72,45,0.45)', 0.9);
    strokeRR(ctx, px + TILE - 5.5, py - 5.5, 5, TILE + 5, 2.5, 'rgba(100,72,45,0.45)', 0.9);
    fillRR(ctx, px - 2, py - 11, TILE + 4, 8, 3, lg(ctx, 0, py - 11, 0, py - 3, [[0, '#fbf2e3'], [1, '#d8c0a0']]));
    strokeRR(ctx, px - 1.5, py - 10.5, TILE + 3, 7, 3, 'rgba(120,90,60,0.45)', 0.9);
    const ang = open * 1.15;
    const leafLen = TILE - 14;
    const hx = px + 6, hy = py + TILE / 2 - 4;
    const shrink = Math.max(0.18, Math.cos(ang));
    const yOff = -Math.sin(ang) * 9;
    const lw = leafLen * shrink;
    if (open < 0.92) {
      fillRR(ctx, hx, hy + yOff, lw, 14, 3, lg(ctx, 0, hy + yOff, 0, hy + yOff + 14, [[0, '#e6c497'], [0.5, '#c39462'], [1, '#96703f']]));
      strokeRR(ctx, hx + 0.5, hy + yOff + 0.5, Math.max(2, lw - 1), 13, 3, 'rgba(85,58,32,0.5)', 1);
      if (lw > 16) {
        fillRR(ctx, hx + lw * 0.24, hy + yOff + 3, lw * 0.5, 8, 2, 'rgba(180,225,240,0.62)');
        line(ctx, hx + lw * 0.24, hy + yOff + 7, hx + lw * 0.74, hy + yOff + 7, 'rgba(255,255,255,0.7)', 1);
        circ(ctx, hx + lw - 7, hy + yOff + 7, 1.8, '#d9b05a');
      }
    }
    circ(ctx, px + TILE - 12, py + TILE / 2, 1.8, '#d9b05a');
  }

  function drawStreetLamps() {
    const ry = G.rows - 1;
    if (ry < 0 || !G.tiles[ry]) return;
    for (let x = 2; x < G.cols - 1; x += 6) {
      if (Math.abs(x - G.entry.x) <= 1) continue;
      if (G.tiles[ry][x].floor !== 'road') continue;
      const px = x * TILE + TILE / 2, baseY = ry * TILE + 13;
      ell(ctx, px, baseY + 2, 9, 3, 'rgba(30,24,18,0.25)');
      fillRR(ctx, px - 1.8, baseY - 34, 3.6, 34, 1.8, lg(ctx, px - 1.8, 0, px + 1.8, 0, [[0, '#6f6a63'], [1, '#3f3a35']]));
      fillRR(ctx, px - 6, baseY - 42, 12, 9, 4, lg(ctx, 0, baseY - 42, 0, baseY - 33, [[0, '#fff3c4'], [1, '#d9a441']]));
      strokeRR(ctx, px - 6, baseY - 42, 12, 9, 4, 'rgba(60,45,25,0.5)', 1);
      fillRR(ctx, px - 4, baseY - 4, 8, 4, 2, '#4a443e');
      frameLights.push({ x: px, y: baseY - 38, r: 48, a: 0.8, c: [255, 200, 110] });
    }
  }

  function drawPillBadge(cx, topY, text, bg) {
    ctx.font = 'bold 9.5px Pretendard, sans-serif';
    const tw = ctx.measureText(text).width + 10;
    ctx.fillStyle = bg;
    ctx.beginPath(); ctx.roundRect(cx - tw / 2, topY, tw, 15, 7); ctx.fill();
    ctx.fillStyle = '#fff'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText(text, cx, topY + 8);
  }

  function drawInstance(inst, blockedSet) {
    const def = ITEM_BY_ID[inst.itemId];
    const sz = instSize(inst);
    const px = inst.x * TILE, py = inst.y * TILE, w = sz.w * TILE, h = sz.h * TILE;
    const tms = frameNow / 1000;
    const rec = getItemSprite(def, inst.rot || 0);
    if (inst.state === 'pending_build' || inst.state === 'building') {
      ctx.fillStyle = 'rgba(80,140,220,0.16)';
      ctx.beginPath(); ctx.roundRect(px + 3, py + 3, w - 6, h - 6, 7); ctx.fill();
      ctx.globalAlpha = inst.state === 'building' ? 0.55 : 0.30;
      if (rec.canvas) ctx.drawImage(rec.canvas, 0, 0, rec.canvas.width, rec.canvas.height, px - ART_PAD_SIDE, py - ART_PAD_TOP, rec.W, rec.H);
      else { ctx.save(); ctx.translate(px, py); drawItemArt(ctx, def, w, h, inst.rot || 0); ctx.restore(); }
      ctx.globalAlpha = 1;
      ctx.setLineDash([6, 4]); ctx.strokeStyle = '#3d7fd0'; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.roundRect(px + 3, py + 3, w - 6, h - 6, 7); ctx.stroke(); ctx.setLineDash([]);
      if (inst.state === 'building') {
        ctx.strokeStyle = 'rgba(240,180,60,0.7)'; ctx.lineWidth = 2;
        ctx.strokeRect(px + 5.5, py + 5.5, w - 11, h - 11);
        const j = G.jobs.find(function (x) { return x.targetUid === inst.uid; });
        const pr = j ? clamp(j.progress / j.totalTicks, 0, 1) : 0;
        fillRR(ctx, px + 6, py + h - 14, w - 12, 7, 3.5, 'rgba(255,255,255,0.9)');
        fillRR(ctx, px + 6, py + h - 14, Math.max(2, (w - 12) * pr), 7, 3.5, '#3a6fae');
        overlayDraws.push((function (cxp, cyp, p) { return function () { drawPillBadge(cxp, cyp, '🚧 ' + Math.round(p * 100) + '%', '#3a6fae'); }; })(px + w / 2, py - 16, pr));
      } else {
        overlayDraws.push((function (cxp, cyp) { return function () { drawPillBadge(cxp, cyp, '📐 설계도', '#5a6b8c'); }; })(px + w / 2, py - 12));
      }
      if (blockedSet && blockedSet[inst.uid]) overlayDraws.push((function (cxp, cyp) { return function () { drawPillBadge(cxp, cyp, '🚫 BLOCKED', '#c94c38'); }; })(px + w / 2, py + h + 2));
      return;
    }
    if (rec.canvas) ctx.drawImage(rec.canvas, 0, 0, rec.canvas.width, rec.canvas.height, px - ART_PAD_SIDE, py - ART_PAD_TOP, rec.W, rec.H);
    else { ctx.save(); ctx.translate(px, py); drawItemArt(ctx, def, w, h, inst.rot || 0); ctx.restore(); }

    if (inst.state === 'in_use') {
      ctx.strokeStyle = 'rgba(47,158,127,0.5)'; ctx.lineWidth = 2; ctx.setLineDash([5, 4]);
      ctx.beginPath(); ctx.roundRect(px + 3, py + 3, w - 6, h - 6, 8); ctx.stroke(); ctx.setLineDash([]);
    } else if (inst.state === 'dirty') {
      ctx.fillStyle = 'rgba(120,90,50,0.14)'; ctx.beginPath(); ctx.roundRect(px + 4, py + 4, w - 8, h - 8, 8); ctx.fill();
      for (let i = 0; i < 4; i++) { circ(ctx, px + 10 + (i * 37 + inst.y * 13) % Math.max(12, w - 20), py + 12 + (i * 23 + inst.x * 7) % Math.max(10, h - 20), 1.6, 'rgba(110,80,45,0.35)'); }
      overlayDraws.push((function (cxp, cyp) { return function () { drawPillBadge(cxp, cyp, '🧹 청소', '#c98a2a'); }; })(px + w / 2, py - 12));
    } else if (inst.state === 'broken') {
      ctx.fillStyle = 'rgba(60,40,30,0.24)'; ctx.beginPath(); ctx.roundRect(px + 4, py + 4, w - 8, h - 8, 8); ctx.fill();
      overlayDraws.push((function (cxp, cyp) { return function () { drawPillBadge(cxp, cyp, '🔧 고장', '#c94c38'); }; })(px + w / 2, py - 12));
    }
    if (blockedSet && blockedSet[inst.uid]) overlayDraws.push((function (cxp, cyp) { return function () { drawPillBadge(cxp, cyp, '🚫 BLOCKED', '#c94c38'); }; })(px + w / 2, py + h + 2));

    // 조명 소스 수집
    const li = LIGHT_ITEMS[inst.itemId];
    if (li && li[0] > 0) {
      const pulse = inst.itemId === 'BAR05' ? (0.8 + 0.2 * Math.sin(tms * 2.4)) : (0.9 + 0.1 * Math.sin(tms * 2.2 + px * 0.05));
      const dim = (inst.state === 'dirty' || inst.state === 'broken') ? 0.45 : 1;
      frameLights.push({ x: px + w / 2, y: py + h * 0.42, r: li[4], a: li[0] * pulse * dim, c: [li[1], li[2], li[3]] });
    }
    // 물결 · 불꽃 애니메이션
    if (WATER_ITEMS[inst.itemId]) {
      overlayDraws.push((function (x0, y0, ww, hh) {
        return function () {
          ctx.save();
          ctx.beginPath(); ctx.roundRect(x0 + 6, y0 + 6, ww - 12, hh - 12, 10); ctx.clip();
          ctx.strokeStyle = 'rgba(255,255,255,0.55)'; ctx.lineWidth = 1.3;
          for (let k = 0; k < 2; k++) {
            const yy = y0 + hh * 0.5 + k * 8;
            const off = Math.sin(tms * 2.2 + k * 1.7) * 4;
            ctx.beginPath();
            ctx.moveTo(x0 + 8, yy);
            ctx.quadraticCurveTo(x0 + ww / 2 + off, yy - 5, x0 + ww - 8, yy + 1);
            ctx.stroke();
          }
          ctx.restore();
        };
      })(px, py, w, h));
    }
    if (inst.itemId === 'room_018' || inst.itemId === 'RES04') {
      overlayDraws.push((function (x0, y0, ww, hh) {
        return function () {
          const fl = 0.6 + 0.4 * Math.sin(tms * 9 + x0);
          ctx.fillStyle = 'rgba(255,170,80,' + (0.16 * fl).toFixed(3) + ')';
          ctx.beginPath(); ctx.ellipse(x0 + ww / 2, y0 + hh * 0.62, ww * 0.26, hh * 0.2, 0, 0, Math.PI * 2); ctx.fill();
        };
      })(px, py, w, h));
    }
    if (selected && selected.kind === 'inst' && selected.id === inst.uid) {
      overlayDraws.push((function (x0, y0, ww, hh) {
        return function () {
          ctx.strokeStyle = '#e86b58'; ctx.lineWidth = 3; ctx.setLineDash([6, 4]);
          ctx.beginPath(); ctx.roundRect(x0 + 1, y0 + 1, ww - 2, hh - 2, 8); ctx.stroke(); ctx.setLineDash([]);
        };
      })(px, py, w, h));
    }
  }

  /* ------------------------------------------------------------------
   * 11-P. 캐릭터 렌더 (손님 · 직원)
   * ------------------------------------------------------------------ */
  function drawClaySphere(cx, cy, r, baseColor) {
    const grad = ctx.createRadialGradient(cx - r * 0.34, cy - r * 0.38, r * 0.1, cx, cy, r * 1.05);
    grad.addColorStop(0, '#ffffff');
    grad.addColorStop(0.26, baseColor);
    grad.addColorStop(0.78, baseColor);
    grad.addColorStop(1, shadeHex(baseColor, -34));
    ctx.fillStyle = grad;
    ctx.beginPath(); ctx.arc(cx, cy, r, 0, Math.PI * 2); ctx.fill();
    // 림 라이트
    ctx.strokeStyle = 'rgba(255,255,255,0.45)'; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.arc(cx, cy, r - 0.8, Math.PI * 1.08, Math.PI * 1.52); ctx.stroke();
  }

  function drawSpeechBubble(px, topY, text, accent) {
    ctx.font = 'bold 10px Pretendard, sans-serif';
    const tw = ctx.measureText(text).width + 12;
    ctx.fillStyle = 'rgba(255,253,247,0.97)';
    ctx.beginPath(); ctx.roundRect(px - tw / 2, topY - 16, tw, 16, 8); ctx.fill();
    ctx.strokeStyle = accent || 'rgba(201,88,63,0.5)'; ctx.lineWidth = 1; ctx.stroke();
    ctx.fillStyle = 'rgba(255,253,247,0.97)';
    ctx.beginPath(); ctx.moveTo(px - 3, topY - 0.5); ctx.lineTo(px + 3, topY - 0.5); ctx.lineTo(px, topY + 4); ctx.closePath(); ctx.fill();
    ctx.fillStyle = '#3a2a20'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText(text, px, topY - 8);
  }
  function drawGlyphBubble(px, topY, glyph, alpha) {
    ctx.save();
    ctx.globalAlpha = alpha === undefined ? 1 : alpha;
    ctx.beginPath(); ctx.arc(px, topY - 6, 10, 0, Math.PI * 2);
    ctx.fillStyle = 'rgba(255,253,247,0.95)'; ctx.fill();
    ctx.strokeStyle = 'rgba(184,134,43,0.55)'; ctx.lineWidth = 1; ctx.stroke();
    ctx.font = '12px serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillStyle = '#3a2a20'; ctx.fillText(glyph, px, topY - 5);
    ctx.restore();
  }

  function guestStatusGlyph(g) {
    if (g.state === 'inRoom') return '💤';
    if (g.state === 'waitServe' || g.state === 'toService') return '🍽️';
    if (g.state === 'using') return g.serviceType === 'spa' ? '♨️' : '🏋️';
    if (g.state === 'checkin' || g.state === 'waitFront') return '💳';
    if (g.state === 'toRoom') return '🛏️';
    return '';
  }

  function drawGuest(g) {
    const px = (g.x + 0.5) * TILE, py = (g.y + 0.5) * TILE;
    const sp = g.kind.sp, ar = g.kind.ar;
    const t = frameNow;
    const ph = (g.x * 7 + g.y * 13) % 10;
    const moving = g.path && g.path.length > 0;
    const bob = moving ? Math.abs(Math.sin(t / 115 + ph)) * -4.2 : Math.sin(t / 420 + ph) * 0.8;
    let fx = 0;
    if (moving) { fx = g.path[0].x - g.x; }
    if (fx > 0.05) g._look = 1; else if (fx < -0.05) g._look = -1;
    const look = g._look || 0;
    if (selected && selected.kind === 'guest' && selected.id === g.id) {
      ctx.strokeStyle = '#e86b58'; ctx.lineWidth = 2.6;
      ctx.beginPath(); ctx.ellipse(px, py + 10, 16, 7.5, 0, 0, Math.PI * 2); ctx.stroke();
    }
    // 그림자
    ctx.fillStyle = 'rgba(28, 20, 14, 0.28)';
    ctx.beginPath(); ctx.ellipse(px, py + 10, 12 - bob * 0.4, 5.2 - bob * 0.2, 0, 0, Math.PI * 2); ctx.fill();
    // 발 (걸음 셔플)
    if (moving) {
      const st = Math.sin(t / 85 + ph) * 3;
      ell(ctx, px - 4 + st, py + 9, 3.4, 2.2, tint(g.kind.outfit, -42));
      ell(ctx, px + 4 - st, py + 9, 3.4, 2.2, tint(g.kind.outfit, -42));
    }
    // 몸통
    const bodyG = ctx.createLinearGradient(px - 10, py - 8 + bob, px + 10, py + 9 + bob);
    bodyG.addColorStop(0, tint(g.kind.outfit, 30));
    bodyG.addColorStop(1, tint(g.kind.outfit, -28));
    ctx.fillStyle = bodyG;
    ctx.beginPath(); ctx.roundRect(px - 9.5, py - 5 + bob, 19, 15, 8); ctx.fill();
    ctx.strokeStyle = 'rgba(255,255,255,0.5)'; ctx.lineWidth = 1; ctx.stroke();
    ctx.fillStyle = 'rgba(255,255,255,0.22)';
    ctx.beginPath(); ctx.roundRect(px - 6.5, py - 3 + bob, 5, 9, 2.5); ctx.fill();
    if (ar.acc === 'scarf') { ctx.fillStyle = '#e86b58'; ctx.beginPath(); ctx.roundRect(px - 8, py - 5 + bob, 16, 4.5, 2.5); ctx.fill(); ctx.fillStyle = '#ff8a76'; ctx.beginPath(); ctx.roundRect(px + 4, py - 2 + bob, 4, 8, 2); ctx.fill(); }
    // 귀
    ctx.fillStyle = sp.ear;
    if (sp.ears === 'long') {
      ctx.beginPath(); ctx.ellipse(px - 5.5, py - 21 + bob, 3.2, 7.5, -0.15, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.ellipse(px + 5.5, py - 21 + bob, 3.2, 7.5, 0.15, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = 'rgba(255,255,255,0.45)';
      ctx.beginPath(); ctx.ellipse(px - 5.5, py - 21 + bob, 1.5, 4.4, -0.15, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.ellipse(px + 5.5, py - 21 + bob, 1.5, 4.4, 0.15, 0, Math.PI * 2); ctx.fill();
    } else if (sp.ears === 'pointy') {
      ctx.beginPath(); ctx.moveTo(px - 9, py - 14 + bob); ctx.lineTo(px - 6, py - 23 + bob); ctx.lineTo(px - 1, py - 15 + bob); ctx.fill();
      ctx.beginPath(); ctx.moveTo(px + 9, py - 14 + bob); ctx.lineTo(px + 6, py - 23 + bob); ctx.lineTo(px + 1, py - 15 + bob); ctx.fill();
    } else if (sp.ears === 'floppy') {
      ctx.beginPath(); ctx.ellipse(px - 10, py - 9 + bob, 3.2, 6, 0.3, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.ellipse(px + 10, py - 9 + bob, 3.2, 6, -0.3, 0, Math.PI * 2); ctx.fill();
    } else if (sp.ears === 'biground') {
      ctx.beginPath(); ctx.arc(px - 9, py - 15 + bob, 5.2, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.arc(px + 9, py - 15 + bob, 5.2, 0, Math.PI * 2); ctx.fill();
    } else if (sp.ears === 'round') {
      ctx.beginPath(); ctx.arc(px - 7.5, py - 16.5 + bob, 4.1, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.arc(px + 7.5, py - 16.5 + bob, 4.1, 0, Math.PI * 2); ctx.fill();
    } else {
      ctx.beginPath(); ctx.arc(px, py - 19 + bob, 3.3, 0, Math.PI * 2); ctx.fill();
    }
    // 머리
    drawClaySphere(px, py - 10 + bob, 10, sp.body);
    // 볼
    ctx.fillStyle = 'rgba(255, 130, 160, 0.42)';
    ctx.beginPath(); ctx.ellipse(px - 5.8 + look, py - 8 + bob, 2.2, 1.4, 0, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.ellipse(px + 5.8 + look, py - 8 + bob, 2.2, 1.4, 0, 0, Math.PI * 2); ctx.fill();
    // 눈
    const ex = look * 1.6;
    ctx.fillStyle = '#2d221c';
    if (ar.mood === 'sleepy') {
      ctx.fillRect(px - 5 + ex, py - 10.5 + bob, 3.2, 1.2);
      ctx.fillRect(px + 1.8 + ex, py - 10.5 + bob, 3.2, 1.2);
    } else if (ar.mood === 'happy') {
      ctx.strokeStyle = '#2d221c'; ctx.lineWidth = 1.4;
      ctx.beginPath(); ctx.arc(px - 3.3 + ex, py - 10 + bob, 2, Math.PI, 0); ctx.stroke();
      ctx.beginPath(); ctx.arc(px + 3.3 + ex, py - 10 + bob, 2, Math.PI, 0); ctx.stroke();
    } else {
      ctx.beginPath(); ctx.arc(px - 3.3 + ex, py - 10.5 + bob, 1.5, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.arc(px + 3.3 + ex, py - 10.5 + bob, 1.5, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = 'rgba(255,255,255,0.9)';
      ctx.beginPath(); ctx.arc(px - 3.7 + ex, py - 11 + bob, 0.6, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.arc(px + 2.9 + ex, py - 11 + bob, 0.6, 0, Math.PI * 2); ctx.fill();
    }
    if (ar.acc === 'sun') {
      ctx.fillStyle = '#23232c';
      ctx.fillRect(px - 7 + ex * 0.5, py - 12.2 + bob, 5.5, 3.6);
      ctx.fillRect(px + 1.5 + ex * 0.5, py - 12.2 + bob, 5.5, 3.6);
      ctx.fillRect(px - 1.5 + ex * 0.5, py - 11 + bob, 3, 1.1);
    } else if (ar.acc === 'glasses' || ar.acc === 'roundg') {
      ctx.strokeStyle = '#3b2e26'; ctx.lineWidth = 1.1;
      ctx.beginPath(); ctx.arc(px - 3.6 + ex, py - 10.5 + bob, 2.8, 0, Math.PI * 2); ctx.stroke();
      ctx.beginPath(); ctx.arc(px + 3.6 + ex, py - 10.5 + bob, 2.8, 0, Math.PI * 2); ctx.stroke();
    } else if (ar.acc === 'mono') {
      ctx.strokeStyle = '#d4a028'; ctx.lineWidth = 1.3;
      ctx.beginPath(); ctx.arc(px + 3.6 + ex, py - 10.5 + bob, 3, 0, Math.PI * 2); ctx.stroke();
      ctx.lineWidth = 0.9; ctx.beginPath(); ctx.moveTo(px + 0.8 + ex, py - 9 + bob); ctx.lineTo(px - 1, py - 1 + bob); ctx.stroke();
    }
    // 모자
    if (ar.hat === 'crown') {
      ctx.fillStyle = '#f5bf36';
      ctx.beginPath(); ctx.moveTo(px - 6, py - 19 + bob); ctx.lineTo(px - 6, py - 26 + bob); ctx.lineTo(px - 2, py - 22 + bob); ctx.lineTo(px, py - 27 + bob); ctx.lineTo(px + 2, py - 22 + bob); ctx.lineTo(px + 6, py - 26 + bob); ctx.lineTo(px + 6, py - 19 + bob); ctx.closePath(); ctx.fill();
      ctx.fillStyle = '#e86b58'; ctx.beginPath(); ctx.arc(px, py - 21 + bob, 1.1, 0, Math.PI * 2); ctx.fill();
    } else if (ar.hat === 'tophat') {
      ctx.fillStyle = '#2e263b';
      ctx.fillRect(px - 8, py - 20 + bob, 16, 2.5);
      ctx.fillRect(px - 5.5, py - 29 + bob, 11, 9);
      ctx.fillStyle = '#d9a429'; ctx.fillRect(px - 5.5, py - 22.5 + bob, 11, 2);
    } else if (ar.hat === 'beret') {
      ctx.fillStyle = '#b93f4c';
      ctx.beginPath(); ctx.ellipse(px - 1, py - 19.5 + bob, 8.5, 4, -0.18, 0, Math.PI * 2); ctx.fill();
    } else if (ar.hat === 'cap') {
      ctx.fillStyle = '#3d79b5';
      ctx.beginPath(); ctx.arc(px, py - 15 + bob, 8, Math.PI, 0); ctx.fill();
      ctx.fillRect(px - 2 + look * 2, py - 15.5 + bob, 11, 2.4);
    } else if (ar.hat === 'towel') {
      ctx.fillStyle = '#ffffff';
      ctx.beginPath(); ctx.roundRect(px - 7.5, py - 21 + bob, 15, 5, 2.5); ctx.fill();
    } else if (ar.hat === 'phones') {
      ctx.strokeStyle = '#e86b58'; ctx.lineWidth = 2.4;
      ctx.beginPath(); ctx.arc(px, py - 11 + bob, 10.6, Math.PI, 0); ctx.stroke();
      ctx.fillStyle = '#e86b58';
      ctx.fillRect(px - 11.5, py - 12 + bob, 3.2, 6);
      ctx.fillRect(px + 8.3, py - 12 + bob, 3.2, 6);
    } else if (ar.hat === 'bucket') {
      ctx.fillStyle = '#6f9c74';
      ctx.beginPath(); ctx.roundRect(px - 9, py - 19.5 + bob, 18, 4.5, 2); ctx.fill();
      ctx.beginPath(); ctx.roundRect(px - 6.5, py - 23 + bob, 13, 5, 2); ctx.fill();
    }
    // 말풍선 / 마이크로 상태
    if (g.bubbleT > 0 && g.bubble) {
      const bub = g.bubble, accent = g.kind.isCritic ? '#8865d6' : 'rgba(201,88,63,0.5)';
      const topY = py - 44 + bob;
      overlayDraws.push(function () { drawSpeechBubble(px, topY, bub, accent); });
    } else {
      const glyph = guestStatusGlyph(g);
      if (glyph) {
        const alpha = (g.state === 'inRoom' || g.state === 'using') ? 0.78 : 1;
        const topY = py - 34 + bob;
        overlayDraws.push(function () { drawGlyphBubble(px, topY, glyph, alpha); });
      }
    }
  }

  function drawStaff(s) {
    const px = (s.x + 0.5) * TILE, py = (s.y + 0.5) * TILE;
    const pf = s.profile || { skin: '#ffe2c6', hair: '#3b2a22', style: 'short' };
    const t = frameNow;
    const moving = s.path && s.path.length > 0;
    const bob = moving ? Math.abs(Math.sin(t / 110 + s.x)) * -3.5 : Math.sin(t / 520 + s.x * 3) * 0.5;
    const working = s.state === 'working';
    let fx = 0;
    if (moving) fx = s.path[0].x - s.x;
    if (fx > 0.05) s._look = 1; else if (fx < -0.05) s._look = -1;
    const look = s._look || 0;
    ctx.fillStyle = 'rgba(28,20,14,0.26)';
    ctx.beginPath(); ctx.ellipse(px, py + 10, 11, 4.8, 0, 0, Math.PI * 2); ctx.fill();
    const uni = { reception: '#25395c', cleaner: '#4fb5a6', builder: '#f08a2e', repair: '#3b6fb5', server: '#2c2a35' }[s.role] || '#5a6b8c';
    if (selected && selected.kind === 'staff' && selected.id === s.id) {
      ctx.strokeStyle = '#e86b58'; ctx.lineWidth = 2.4;
      ctx.beginPath(); ctx.ellipse(px, py + 10, 15, 7, 0, 0, Math.PI * 2); ctx.stroke();
    }
    if (moving) {
      const st = Math.sin(t / 85 + s.x) * 2.6;
      ell(ctx, px - 4 + st, py + 9, 3.2, 2.1, tint(uni, -42));
      ell(ctx, px + 4 - st, py + 9, 3.2, 2.1, tint(uni, -42));
    }
    const bg = ctx.createLinearGradient(px - 9, py - 5 + bob, px + 9, py + 10 + bob);
    bg.addColorStop(0, tint(uni, 32)); bg.addColorStop(1, tint(uni, -24));
    ctx.fillStyle = bg;
    ctx.beginPath(); ctx.roundRect(px - 9, py - 5 + bob, 18, 15, 7); ctx.fill();
    ctx.strokeStyle = 'rgba(255,255,255,0.5)'; ctx.lineWidth = 1; ctx.stroke();
    ctx.fillStyle = 'rgba(255,255,255,0.2)';
    ctx.beginPath(); ctx.roundRect(px - 6.4, py - 3 + bob, 4.6, 9, 2.2); ctx.fill();
    // 유니폼 디테일
    if (s.role === 'reception' || s.role === 'server') {
      ctx.fillStyle = '#ffffff';
      ctx.beginPath(); ctx.moveTo(px - 3.2, py - 5 + bob); ctx.lineTo(px + 3.2, py - 5 + bob); ctx.lineTo(px, py + 2 + bob); ctx.fill();
      ctx.fillStyle = s.role === 'reception' ? '#d94848' : '#e9b44c';
      ctx.fillRect(px - 3.5, py - 4 + bob, 7, 2.5);
      if (s.role === 'reception') { ctx.fillStyle = '#f2c14e'; ctx.fillRect(px + 2.5, py + 0.5 + bob, 4, 2); }
    } else if (s.role === 'cleaner') {
      ctx.fillStyle = '#e8fbf8';
      ctx.beginPath(); ctx.roundRect(px - 5.5, py - 2 + bob, 11, 11, 3); ctx.fill();
      ctx.fillStyle = 'rgba(79,181,166,0.5)'; ctx.fillRect(px - 5.5, py + 2 + bob, 11, 1.4);
    } else if (s.role === 'builder') {
      ctx.fillStyle = '#ffe45c';
      ctx.fillRect(px - 8, py - 2 + bob, 16, 3);
      ctx.fillRect(px - 1.2, py - 2 + bob, 2.4, 12);
    } else if (s.role === 'repair') {
      ctx.fillStyle = '#d9a429';
      ctx.fillRect(px - 8.5, py + 2 + bob, 17, 3.5);
      ctx.fillStyle = '#4a4a55'; ctx.fillRect(px - 6, py + 3 + bob, 3, 2); ctx.fillRect(px + 3, py + 3 + bob, 3, 2);
    }
    // 머리
    drawClaySphere(px, py - 10 + bob, 8.8, pf.skin);
    ctx.fillStyle = pf.hair;
    ctx.beginPath(); ctx.arc(px, py - 12 + bob, 8.7, Math.PI, 0); ctx.fill();
    if (pf.style === 'bun') { ctx.beginPath(); ctx.arc(px + 7, py - 18 + bob, 3.2, 0, Math.PI * 2); ctx.fill(); }
    if (pf.style === 'spiky') { ctx.beginPath(); ctx.moveTo(px - 5, py - 19 + bob); ctx.lineTo(px - 2, py - 26 + bob); ctx.lineTo(px + 1, py - 19 + bob); ctx.lineTo(px + 4, py - 25 + bob); ctx.lineTo(px + 6, py - 18 + bob); ctx.fill(); }
    if (pf.style === 'bob') { ctx.beginPath(); ctx.roundRect(px - 9.2, py - 15 + bob, 18.4, 9, 4); ctx.fill(); }
    // 모자/장비
    if (s.role === 'reception') {
      ctx.fillStyle = '#25395c'; ctx.beginPath(); ctx.roundRect(px - 7.5, py - 21 + bob, 15, 5, 2.5); ctx.fill();
      ctx.fillStyle = '#f2c14e'; ctx.fillRect(px - 6, py - 17 + bob, 12, 1.4);
    } else if (s.role === 'builder') {
      ctx.fillStyle = '#ffd23f'; ctx.beginPath(); ctx.arc(px, py - 14 + bob, 9.6, Math.PI, 0); ctx.fill();
      ctx.fillRect(px - 11, py - 15 + bob, 22, 2.6);
      ctx.fillStyle = 'rgba(255,255,255,0.5)'; ctx.fillRect(px - 1.4, py - 23 + bob, 2.8, 8);
    } else if (s.role === 'cleaner') {
      ctx.fillStyle = '#4fb5a6'; ctx.beginPath(); ctx.arc(px, py - 12 + bob, 8.9, Math.PI, 0); ctx.fill();
      ctx.fillStyle = '#f78fa7'; ctx.beginPath(); ctx.arc(px + 6, py - 17 + bob, 2.6, 0, Math.PI * 2); ctx.fill();
    } else if (s.role === 'repair') {
      ctx.strokeStyle = '#2f3d55'; ctx.lineWidth = 1.4;
      ctx.beginPath(); ctx.arc(px - 3.2 + look, py - 11 + bob, 3, 0, Math.PI * 2); ctx.stroke();
      ctx.beginPath(); ctx.arc(px + 3.2 + look, py - 11 + bob, 3, 0, Math.PI * 2); ctx.stroke();
      ctx.fillStyle = '#2f3d55'; ctx.beginPath(); ctx.roundRect(px - 8, py - 21 + bob, 16, 5, 2); ctx.fill();
    } else if (s.role === 'server') {
      ctx.fillStyle = '#2c2a35'; ctx.beginPath(); ctx.roundRect(px - 7, py - 20 + bob, 14, 3.5, 2); ctx.fill();
    }
    // 눈
    ctx.fillStyle = '#2d221c';
    ctx.beginPath(); ctx.arc(px - 3 + look * 1.2, py - 10 + bob, 1.3, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.arc(px + 3 + look * 1.2, py - 10 + bob, 1.3, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = 'rgba(255,255,255,0.9)';
    ctx.beginPath(); ctx.arc(px - 3.4 + look * 1.2, py - 10.4 + bob, 0.5, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.arc(px + 2.6 + look * 1.2, py - 10.4 + bob, 0.5, 0, Math.PI * 2); ctx.fill();
    // 역할 소품 + 작업 애니메이션
    const swing = working ? Math.sin(t / 70) * 0.5 : Math.sin(t / 400) * 0.08;
    const sdir = look < 0 ? -1 : 1;
    if (s.role === 'cleaner') {
      ctx.save(); ctx.translate(px + 10 * sdir, py + 1 + bob); ctx.rotate((0.25 + swing) * sdir);
      ctx.fillStyle = '#9c6844'; ctx.fillRect(-1.2, -11, 2.4, 18);
      ctx.fillStyle = '#f2cf66'; ctx.beginPath(); ctx.roundRect(-4.5, 5, 9, 6, 2); ctx.fill();
      ctx.restore();
    } else if (s.role === 'builder') {
      ctx.save(); ctx.translate(px + 10 * sdir, py + 1 + bob); ctx.rotate((-0.3 + swing * 1.4) * sdir);
      ctx.fillStyle = '#8a5a3c'; ctx.fillRect(-1.3, -10, 2.6, 16);
      ctx.fillStyle = '#9aa3b0'; ctx.fillRect(-4.5, -13, 9, 5);
      ctx.restore();
      if (working && Math.sin(t / 70) > 0.75) {
        ctx.strokeStyle = 'rgba(255,220,120,0.9)'; ctx.lineWidth = 1.3;
        const hx = px + 16 * sdir, hy = py - 12 + bob;
        ctx.beginPath(); ctx.moveTo(hx - 4, hy - 4); ctx.lineTo(hx + 4, hy + 4); ctx.moveTo(hx + 4, hy - 4); ctx.lineTo(hx - 4, hy + 4); ctx.stroke();
      }
    } else if (s.role === 'repair') {
      ctx.save(); ctx.translate(px + 10 * sdir, py + 1 + bob); ctx.rotate((working ? t / 190 : 0.2) * sdir);
      ctx.fillStyle = '#8f99a8'; ctx.fillRect(-1.3, -11, 2.6, 16);
      ctx.beginPath(); ctx.arc(0, -12, 4, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = '#4a4a55'; ctx.beginPath(); ctx.arc(0, -12, 1.6, 0, Math.PI * 2); ctx.fill();
      ctx.restore();
    } else if (s.role === 'server') {
      const wob = working ? Math.sin(t / 150) * 1.5 : 0;
      fillRR(ctx, px + 10 * sdir - 7, py - 3 + bob + wob, 14, 3, 1.5, '#e8e2d8');
      artDome(ctx, px + 10 * sdir, py - 3 + bob + wob, 4.6, '#d9b05a');
      ctx.fillStyle = '#e8e2d8'; ctx.fillRect(px + 10 * sdir - 7, py + bob + wob - 1, 14, 2);
    } else if (s.role === 'reception') {
      const tap = working ? Math.abs(Math.sin(t / 120)) * 1.6 : 0;
      circ(ctx, px - 8 * sdir, py + 2 + bob + tap, 2.2, pf.skin);
      circ(ctx, px + 8 * sdir, py + 2 + bob - tap, 2.2, pf.skin);
      if (!working && (s.state === 'idle')) {
        // 인사 손 흔들기
        const wave = Math.sin(t / 180) * 0.3;
        ctx.save(); ctx.translate(px + 11 * sdir, py - 2 + bob); ctx.rotate(wave * sdir);
        ctx.fillStyle = pf.skin; ctx.beginPath(); ctx.roundRect(-1.6, -7, 3.2, 8, 1.6); ctx.fill();
        ctx.restore();
      }
    }
    // 이름표
    ctx.font = 'bold 8.5px Pretendard, sans-serif';
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    fillRR(ctx, px - 14, py + 11, 28, 11, 5, 'rgba(255,253,247,0.88)');
    ctx.fillStyle = '#352922'; ctx.fillText(s.name, px, py + 16.5);
    // 말풍선
    const roleGlyph = { reception: '🛎️', cleaner: '🧹', builder: '🔨', repair: '🔧', server: '🍽️' }[s.role] || '✨';
    if (s.bubble && s.bubble !== '작업 중') {
      const bub = s.bubble, topY = py - 42 + bob;
      overlayDraws.push(function () { drawSpeechBubble(px, topY, bub, 'rgba(47,158,127,0.55)'); });
    } else if (working || s.bubble === '작업 중') {
      const topY = py - 36 + bob;
      overlayDraws.push(function () { drawGlyphBubble(px, topY, roleGlyph, 0.95); });
    }
  }

  function drawParticles(c) {
    for (let i = 0; i < particles.length; i++) {
      const p = particles[i];
      const a = clamp(p.life / p.max, 0, 1);
      if (p.kind === 'steam') {
        c.fillStyle = 'rgba(255,255,255,' + (a * 0.4).toFixed(3) + ')';
        c.beginPath(); c.arc(p.x, p.y, p.size, 0, Math.PI * 2); c.fill();
      } else if (p.kind === 'sparkle' || p.kind === 'spark') {
        const s = p.size * (0.6 + 0.4 * Math.sin(a * Math.PI));
        c.strokeStyle = p.kind === 'spark' ? 'rgba(255,209,102,' + a.toFixed(3) + ')' : 'rgba(255,236,170,' + (a * 0.95).toFixed(3) + ')';
        c.lineWidth = 1.4;
        c.beginPath(); c.moveTo(p.x - s, p.y); c.lineTo(p.x + s, p.y); c.moveTo(p.x, p.y - s); c.lineTo(p.x, p.y + s); c.stroke();
        c.fillStyle = 'rgba(255,255,255,' + (a * 0.9).toFixed(3) + ')';
        c.beginPath(); c.arc(p.x, p.y, 1.1, 0, Math.PI * 2); c.fill();
      } else if (p.kind === 'dust') {
        c.fillStyle = 'rgba(196,170,135,' + (a * 0.45).toFixed(3) + ')';
        c.beginPath(); c.arc(p.x, p.y, p.size, 0, Math.PI * 2); c.fill();
      } else if (p.kind === 'coin') {
        c.save(); c.translate(p.x, p.y); c.rotate(p.rot); c.globalAlpha = a;
        c.fillStyle = '#e2aa32'; c.beginPath(); c.arc(0, 0, p.size, 0, Math.PI * 2); c.fill();
        c.strokeStyle = '#fff1b8'; c.lineWidth = 1; c.beginPath(); c.arc(0, 0, p.size * 0.6, 0, Math.PI * 2); c.stroke();
        c.globalAlpha = 1; c.restore();
      } else if (p.kind === 'heart') {
        c.save(); c.translate(p.x, p.y); c.globalAlpha = a;
        const r = p.size * 0.5;
        c.fillStyle = '#ff7d93';
        c.beginPath();
        c.moveTo(0, r);
        c.bezierCurveTo(-r * 1.6, -r * 0.5, -r * 0.6, -r * 1.5, 0, -r * 0.5);
        c.bezierCurveTo(r * 0.6, -r * 1.5, r * 1.6, -r * 0.5, 0, r);
        c.fill();
        c.globalAlpha = 1; c.restore();
      } else if (p.kind === 'star') {
        c.save(); c.translate(p.x, p.y); c.rotate(p.rot); c.globalAlpha = a;
        c.fillStyle = '#f4c14a';
        starPath(c, 0, 0, p.size, p.size * 0.45, 5); c.fill();
        c.globalAlpha = 1; c.restore();
      }
    }
  }

  function drawLights() {
    if (curLight.glow <= 0.01 || !frameLights.length) return;
    ctx.save();
    ctx.globalCompositeOperation = 'lighter';
    for (let i = 0; i < frameLights.length; i++) {
      const L = frameLights[i];
      const a = L.a * curLight.glow;
      if (a <= 0.008) continue;
      const g = ctx.createRadialGradient(L.x, L.y, 0, L.x, L.y, L.r);
      g.addColorStop(0, 'rgba(' + L.c[0] + ',' + L.c[1] + ',' + L.c[2] + ',' + (a * 0.55).toFixed(3) + ')');
      g.addColorStop(0.45, 'rgba(' + L.c[0] + ',' + L.c[1] + ',' + L.c[2] + ',' + (a * 0.22).toFixed(3) + ')');
      g.addColorStop(1, 'rgba(' + L.c[0] + ',' + L.c[1] + ',' + L.c[2] + ',0)');
      ctx.fillStyle = g;
      ctx.beginPath(); ctx.arc(L.x, L.y, L.r, 0, Math.PI * 2); ctx.fill();
    }
    ctx.restore();
  }

  /* ------------------------------------------------------------------
   * 11-Q. 메인 렌더
   * ------------------------------------------------------------------ */
  function render() {
    const w = viewport.clientWidth || 390, h = viewport.clientHeight || 560;
    frameNow = (typeof performance !== 'undefined' && performance.now) ? performance.now() : 0;
    curLight = getDayLight();
    frameLights = [];
    overlayDraws = [];
    ctx.clearRect(0, 0, w, h);
    ctx.fillStyle = '#b9cfa4';
    ctx.fillRect(0, 0, w, h);
    ctx.save();
    ctx.translate(camX, camY);
    ctx.scale(zoom, zoom);

    drawFloors();
    drawZones();

    // 입구 매트 (오버레이)
    const ex = G.entry.x * TILE, ey = G.entry.y * TILE;
    overlayDraws.push(function () {
      fillRR(ctx, ex + 5, ey + 4, TILE - 10, 18, 9, 'rgba(201,88,63,0.92)');
      ctx.fillStyle = '#fff'; ctx.font = 'bold 10px Pretendard, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText('입구', ex + TILE / 2, ey + 13);
    });

    // 구역 드래그 미리보기
    if (dragStartTile && dragCurTile && tool.indexOf('zone:') === 0) {
      const x1 = Math.min(dragStartTile.x, dragCurTile.x), x2 = Math.max(dragStartTile.x, dragCurTile.x);
      const y1 = Math.min(dragStartTile.y, dragCurTile.y), y2 = Math.max(dragStartTile.y, dragCurTile.y);
      const zt = ZONE_TYPES[tool.slice(5)];
      ctx.fillStyle = hexA(zt.color, 0.26);
      ctx.fillRect(x1 * TILE, y1 * TILE, (x2 - x1 + 1) * TILE, (y2 - y1 + 1) * TILE);
      ctx.strokeStyle = zt.color; ctx.lineWidth = 2.5; ctx.setLineDash([6, 4]);
      ctx.strokeRect(x1 * TILE + 1, y1 * TILE + 1, (x2 - x1 + 1) * TILE - 2, (y2 - y1 + 1) * TILE - 2);
      ctx.setLineDash([]);
    }

    // 가구 배치 고스트
    if (hoverTile && tool.indexOf('item:') === 0) {
      const def = ITEM_BY_ID[tool.slice(5)];
      if (def) {
        const fp = footprintWorld(def, itemRot, hoverTile.x, hoverTile.y);
        let ok = true;
        for (let i = 0; i < fp.length; i++) {
          const c = fp[i];
          if (!inBounds(c[0], c[1])) { ok = false; break; }
          const st = G.tiles[c[1]][c[0]];
          if (st.wall || st.door || st.floor === 'road' || INST_AT.has(key2(c[0], c[1]))) { ok = false; break; }
        }
        if (ok && def.allowedZones[0] !== '*') { const zz = zoneAt(hoverTile.x, hoverTile.y); if (!zz || def.allowedZones.indexOf(zz.type) === -1) ok = false; }
        for (let i = 0; i < fp.length; i++) {
          const c = fp[i];
          ctx.fillStyle = ok ? 'rgba(47,158,127,0.28)' : 'rgba(201,76,56,0.28)';
          ctx.fillRect(c[0] * TILE, c[1] * TILE, TILE, TILE);
          ctx.strokeStyle = ok ? '#2f9e7f' : '#c94c38'; ctx.lineWidth = 2;
          ctx.strokeRect(c[0] * TILE + 1, c[1] * TILE + 1, TILE - 2, TILE - 2);
        }
        // 고스트 실루엣
        if (ok) {
          const rec = getItemSprite(def, itemRot);
          ctx.globalAlpha = 0.55;
          if (rec.canvas) ctx.drawImage(rec.canvas, 0, 0, rec.canvas.width, rec.canvas.height, hoverTile.x * TILE - ART_PAD_SIDE, hoverTile.y * TILE - ART_PAD_TOP, rec.W, rec.H);
          ctx.globalAlpha = 1;
        }
      }
    } else if (hoverTile && isPaintTool() && tool !== 'demolish' && !singlePointerPans()) {
      ctx.fillStyle = 'rgba(47,158,127,0.22)'; ctx.fillRect(hoverTile.x * TILE, hoverTile.y * TILE, TILE, TILE);
      ctx.strokeStyle = 'rgba(47,158,127,0.7)'; ctx.lineWidth = 1.5; ctx.strokeRect(hoverTile.x * TILE + 1, hoverTile.y * TILE + 1, TILE - 2, TILE - 2);
    } else if (hoverTile && tool === 'demolish' && !singlePointerPans()) {
      ctx.fillStyle = 'rgba(201,76,56,0.22)'; ctx.fillRect(hoverTile.x * TILE, hoverTile.y * TILE, TILE, TILE);
    }

    // Y 정렬: 벽 · 문 · 가구 · 손님 · 직원
    const blockedSet = {};
    for (let i = 0; i < G.jobs.length; i++) if (G.jobs[i].state === 'blocked') blockedSet[G.jobs[i].targetUid] = 1;
    drawStreetLamps();
    const drawList = [];
    for (let y = 0; y < G.rows; y++) {
      for (let x = 0; x < G.cols; x++) {
        const t = G.tiles[y][x];
        if (t.wall) drawList.push({ y: y + 0.5, fn: (function (xx, yy) { return function () { drawWall(xx, yy); }; })(x, y) });
        else if (t.door) drawList.push({ y: y + 0.5, fn: (function (xx, yy) { return function () { drawDoor(xx, yy); }; })(x, y) });
      }
    }
    for (let i = 0; i < G.instances.length; i++) {
      const inst = G.instances[i];
      const sz = instSize(inst);
      drawList.push({ y: inst.y + sz.h - 0.15, fn: (function (ii) { return function () { drawInstance(ii, blockedSet); }; })(inst) });
    }
    for (let i = 0; i < G.guests.length; i++) drawList.push({ y: G.guests[i].y + 0.8, fn: (function (gg) { return function () { drawGuest(gg); }; })(G.guests[i]) });
    for (let i = 0; i < G.staff.length; i++) drawList.push({ y: G.staff[i].y + 0.8, fn: (function (ss) { return function () { drawStaff(ss); }; })(G.staff[i]) });
    drawList.sort(function (a, b) { return a.y - b.y; });
    for (let i = 0; i < drawList.length; i++) drawList[i].fn();

    // 시간대 조명 틴트
    const wl = -camX / zoom - 24, wt = -camY / zoom - 24;
    const ww = w / zoom + 48, wh = h / zoom + 48;
    if (curLight.a > 0.004) {
      ctx.fillStyle = 'rgba(' + curLight.r + ',' + curLight.g + ',' + curLight.b + ',' + curLight.a.toFixed(3) + ')';
      ctx.fillRect(wl, wt, ww, wh);
    }
    // 조명 글로우
    drawLights();
    // 파티클
    drawParticles(ctx);
    // 오버레이 (라벨 · 말풍선 · 배지 · 선택)
    for (let i = 0; i < overlayDraws.length; i++) { try { overlayDraws[i](); } catch (e) {} }
    // 떠오르는 텍스트
    for (let i = floats.length - 1; i >= 0; i--) {
      const f = floats[i];
      ctx.globalAlpha = Math.max(0, Math.min(1, f.life));
      ctx.font = 'bold 13px Pretendard, sans-serif';
      ctx.textAlign = 'center'; ctx.textBaseline = 'alphabetic';
      ctx.lineWidth = 3; ctx.strokeStyle = 'rgba(255,255,255,0.92)';
      ctx.strokeText(f.text, f.x, f.y);
      ctx.fillStyle = f.color;
      ctx.fillText(f.text, f.x, f.y);
      ctx.globalAlpha = 1;
    }
    ctx.restore();
  }

  /* ------------------------------------------------------------------
   * 11-R. 입력 (제스처 분리: 한 손가락 페인트 / 두 손가락 팬·핀치 / 이동 토글)
   * ------------------------------------------------------------------ */
  function singlePointerPans() { return tool === 'pan' || panOverride; }
  function isPaintTool() { return tool === 'wall' || tool === 'door' || tool === 'demolish' || tool.indexOf('floor:') === 0; }
  function paintAt(x, y) {
    const k = key2(x, y);
    if (lastPaintKey === k + tool) return;
    lastPaintKey = k + tool;
    if (tool === 'demolish') demolishTile(x, y);
    else paintTile(x, y, tool);
  }
  function tapSelect(sx, sy) {
    const wx = (sx - camX) / zoom, wy = (sy - camY) / zoom;
    let hit = null;
    for (let i = 0; i < G.guests.length; i++) {
      const g = G.guests[i];
      if (Math.hypot(wx - (g.x + 0.5) * TILE, wy - (g.y + 0.4) * TILE) < 26) { hit = { kind: 'guest', id: g.id }; break; }
    }
    if (!hit) for (let i = 0; i < G.staff.length; i++) {
      const s = G.staff[i];
      if (Math.hypot(wx - (s.x + 0.5) * TILE, wy - (s.y + 0.4) * TILE) < 26) { hit = { kind: 'staff', id: s.id }; break; }
    }
    const t = screenToTile(sx, sy);
    if (!hit && t) {
      const z = zoneAt(t.x, t.y);
      const inst = itemAt(t.x, t.y);
      if (inst) hit = { kind: 'inst', id: inst.uid };
      else if (z) hit = { kind: 'zone', id: z.id };
    }
    selected = hit;
    if (selected && !inspectorOpen) { inspectorOpen = true; inspectPanel.classList.add('show'); }
    try { AudioFX.play('tap'); } catch (e) {}
    updateInspector();
  }
  function localXY(e) {
    const r = viewport.getBoundingClientRect();
    return { x: e.clientX - r.left, y: e.clientY - r.top };
  }
  viewport.addEventListener('pointerdown', function (e) {
    try { if (viewport.setPointerCapture) viewport.setPointerCapture(e.pointerId); } catch (err) {}
    const p = localXY(e);
    pointers.set(e.pointerId, { x: p.x, y: p.y });
    if (pointers.size === 2) {
      const arr = Array.from(pointers.values());
      pinchStart = {
        d: Math.max(20, Math.hypot(arr[0].x - arr[1].x, arr[0].y - arr[1].y)),
        zoom: zoom,
        mx: (arr[0].x + arr[1].x) / 2, my: (arr[0].y + arr[1].y) / 2,
        camX: camX, camY: camY
      };
      gestureWasPinch = true;
      panLast = null; dragStartTile = null; dragCurTile = null; camVX = 0; camVY = 0; paintStarted = false;
      return;
    }
    if (pointers.size > 2) return;
    gestureWasPinch = false;
    panLast = { x: p.x, y: p.y }; downScreen = { x: p.x, y: p.y }; movedDist = 0; paintStarted = false;
    lastPaintKey = '';
    const t = screenToTile(p.x, p.y);
    hoverTile = t;
    dragStartTile = t; dragCurTile = t;
    camVX = 0; camVY = 0;
  });
  viewport.addEventListener('pointermove', function (e) {
    const p = localXY(e);
    if (!pointers.has(e.pointerId)) {
      if (pointers.size === 0) hoverTile = screenToTile(p.x, p.y);
      return;
    }
    pointers.set(e.pointerId, { x: p.x, y: p.y });
    if (pointers.size >= 2 && pinchStart) {
      const arr = Array.from(pointers.values());
      const a = arr[0], b = arr[1];
      const d = Math.hypot(a.x - b.x, a.y - b.y);
      const mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2;
      const nz = clamp(pinchStart.zoom * (d / pinchStart.d), 0.45, 1.8);
      const wx = (pinchStart.mx - pinchStart.camX) / pinchStart.zoom;
      const wy = (pinchStart.my - pinchStart.camY) / pinchStart.zoom;
      zoom = nz;
      camX = mx - wx * nz; camY = my - wy * nz;
      clampCam();
      return;
    }
    if (!panLast) return;
    hoverTile = screenToTile(p.x, p.y);
    const dx = p.x - panLast.x, dy = p.y - panLast.y;
    if (movedDist >= 6) { camVX = camVX * 0.6 + dx * 0.4; camVY = camVY * 0.6 + dy * 0.4; }
    movedDist = Math.hypot(p.x - downScreen.x, p.y - downScreen.y);
    if (singlePointerPans()) {
      camX += dx; camY += dy; clampCam();
    } else if (isPaintTool()) {
      if (movedDist > 6) {
        if (!paintStarted) { paintStarted = true; if (dragStartTile) paintAt(dragStartTile.x, dragStartTile.y); }
        if (hoverTile) paintAt(hoverTile.x, hoverTile.y);
      }
    } else if (tool.indexOf('zone:') === 0) {
      if (hoverTile) dragCurTile = hoverTile;
    } else {
      // 아이템 배치·구역 지우기 등: 한 손가락 드래그는 카메라 이동
      camX += dx; camY += dy; clampCam();
    }
    panLast = { x: p.x, y: p.y };
  });
  function endPointer(e) {
    if (!pointers.has(e.pointerId)) return;
    pointers.delete(e.pointerId);
    if (pointers.size === 1 && pinchStart) {
      pinchStart = null;
      const rest = Array.from(pointers.values())[0];
      panLast = { x: rest.x, y: rest.y };
      downScreen = { x: rest.x, y: rest.y };
      movedDist = 99;
      gestureWasPinch = true;
      return;
    }
    if (pointers.size > 0) return;
    pinchStart = null;
    if (!panLast) { gestureWasPinch = false; dragStartTile = null; dragCurTile = null; return; }
    const p = localXY(e);
    const t = screenToTile(p.x, p.y);
    if (gestureWasPinch) {
      gestureWasPinch = false;
    } else if (singlePointerPans()) {
      if (movedDist < 8) tapSelect(p.x, p.y);
    } else if (isPaintTool()) {
      if (!paintStarted && movedDist <= 8 && t) paintAt(t.x, t.y);
    } else if (tool.indexOf('zone:') === 0) {
      if (dragStartTile && t) {
        const z = paintZone(tool.slice(5), dragStartTile.x, dragStartTile.y, t.x, t.y);
        if (z) showToast('🟩 ' + z.name + ' 구역 지정');
      }
      dragStartTile = null; dragCurTile = null;
      renderStrip();
    } else if (tool === 'zoneerase') {
      if (movedDist < 8 && t) {
        const z = zoneAt(t.x, t.y);
        if (z) { eraseZone(z.id); showToast('🧽 ' + z.name + ' 구역 삭제'); selected = null; }
      }
    } else if (tool.indexOf('item:') === 0) {
      if (movedDist < 8 && t) {
        const inst = tryPlaceItem(tool.slice(5), t.x, t.y, itemRot);
        if (inst) addFloat((t.x + 0.5) * TILE, t.y * TILE - 4, '📐 주문!', '#3a6fae');
      }
    }
    panLast = null; dragStartTile = null; dragCurTile = null; paintStarted = false; lastPaintKey = '';
    updateHud();
  }
  viewport.addEventListener('pointerup', endPointer);
  viewport.addEventListener('pointercancel', function (e) {
    pointers.delete(e.pointerId);
    panLast = null; dragStartTile = null; dragCurTile = null; pinchStart = null; paintStarted = false;
    camVX = 0; camVY = 0; gestureWasPinch = false;
  });
  viewport.addEventListener('pointerleave', function () { if (!panLast) hoverTile = null; });
  window.addEventListener('resize', resize);

  /* ------------------------------------------------------------------
   * 11-S. 메인 루프 & 부트
   * ------------------------------------------------------------------ */
  let lastTs = 0, acc = 0, hudAt = 0;
  function loop(ts) {
    const rawDt = Math.min(0.1, Math.max(0, (ts - lastTs) / 1000));
    lastTs = ts;
    if (speed > 0) {
      acc += rawDt * speed;
      let guard = 0;
      while (acc >= TICK && guard < 12) { simulate(TICK); acc -= TICK; guard++; }
      if (acc > TICK) acc = 0;
    }
    for (let i = floats.length - 1; i >= 0; i--) {
      floats[i].y -= rawDt * 24; floats[i].life -= rawDt;
      if (floats[i].life <= 0) floats.splice(i, 1);
    }
    try { updateFx(rawDt, ts); } catch (e) {}
    try { render(); } catch (e) {}
    if (ts - hudAt > 250) { hudAt = ts; updateHud(); }
    if (saveDirty && ts - lastSaveAt > 4000) saveState(false);
    requestAnimationFrame(loop);
  }

  function bootUI() {
    if (!loadState()) newGame();
    resize();
    centerCamera();
    refreshMuteBtn();
    setMode('build');
    renderStrip();
    updateHubHud();
    lastTs = performance.now();
    requestAnimationFrame(loop);
    showGestureTip(gestureTipForCurrent());
  }
  function updateHubHud() { updateHud(); }
  bootUI();
}
