
  /* ------------------------------------------------------------------
   * 11-N. 가구 프로시저럴 2.5D 클레이 아트 (오프스크린 스프라이트 캐시)
   * ------------------------------------------------------------------ */
  function artShadow(c, W, H, wf, hf) {
    ell(c, W / 2, H - 6, W * (wf || 0.42), Math.max(4.5, H * (hf || 0.12)), 'rgba(35,24,16,0.20)');
    ell(c, W / 2 + 1, H - 4.5, W * (wf || 0.42) * 0.78, Math.max(3, H * (hf || 0.12) * 0.6), 'rgba(35,24,16,0.14)');
  }
  function artBox(c, x, y, w, h, base, r) {
    const rad = r === undefined ? Math.min(9, Math.min(w, h) * 0.22) : r;
    fillRR(c, x, y, w, h, rad, lg(c, 0, y, 0, y + h, [[0, tint(base, 38)], [0.45, base], [1, tint(base, -30)]]));
    fillRR(c, x + 2, y + 1.6, w - 4, Math.max(2.5, h * 0.17), Math.max(1.5, rad * 0.55), 'rgba(255,255,255,0.34)');
    strokeRR(c, x + 0.5, y + 0.5, w - 1, h - 1, rad, 'rgba(60,40,26,0.28)', 1);
  }
  function artPanel(c, x, y, w, h, base, r) {
    const rad = r === undefined ? 4 : r;
    fillRR(c, x, y, w, h, rad, lg(c, 0, y, 0, y + h, [[0, tint(base, 18)], [1, tint(base, -14)]]));
    strokeRR(c, x + 0.5, y + 0.5, w - 1, h - 1, rad, 'rgba(70,45,25,0.32)', 0.9);
  }
  function artKnob(c, x, y, r, col) {
    circ(c, x, y, r, col || '#d9b05a');
    circ(c, x - r * 0.3, y - r * 0.3, r * 0.38, 'rgba(255,255,255,0.6)');
  }
  function artWoodGrain(c, x, y, w, h, n) {
    c.strokeStyle = 'rgba(90,60,30,0.20)'; c.lineWidth = 0.8;
    for (let i = 0; i < (n || 3); i++) {
      const gy = y + (h * (i + 0.5)) / (n || 3);
      c.beginPath(); c.moveTo(x + 2, gy); c.quadraticCurveTo(x + w / 2, gy + 1.5, x + w - 2, gy); c.stroke();
    }
  }
  function bottleMini(c, x, y, w, h, col) {
    fillRR(c, x, y + h * 0.32, w, h * 0.68, Math.min(2.5, w * 0.3), col);
    fillRR(c, x + w * 0.28, y, w * 0.44, h * 0.36, 1.2, tint(col, -35));
    fillRR(c, x + w * 0.16, y + h * 0.42, w * 0.34, h * 0.4, 1, 'rgba(255,255,255,0.38)');
  }
  function artLeaf(c, x, y, rx, ry, rot, col) {
    c.save(); c.translate(x, y); c.rotate(rot || 0);
    ell(c, 0, 0, rx, ry, col);
    c.strokeStyle = 'rgba(255,255,255,0.28)'; c.lineWidth = 0.8;
    c.beginPath(); c.moveTo(-rx * 0.8, 0); c.lineTo(rx * 0.8, 0); c.stroke();
    c.restore();
  }
  function artFlame(c, x, y, s, outer, inner) {
    c.beginPath();
    c.moveTo(x, y - s * 1.5);
    c.bezierCurveTo(x + s * 0.9, y - s * 0.5, x + s * 0.6, y + s * 0.3, x, y + s * 0.3);
    c.bezierCurveTo(x - s * 0.6, y + s * 0.3, x - s * 0.9, y - s * 0.5, x, y - s * 1.5);
    c.fillStyle = outer || '#f08a3c'; c.fill();
    c.beginPath();
    c.moveTo(x, y - s * 0.85);
    c.bezierCurveTo(x + s * 0.45, y - s * 0.2, x + s * 0.35, y + s * 0.25, x, y + s * 0.25);
    c.bezierCurveTo(x - s * 0.35, y + s * 0.25, x - s * 0.45, y - s * 0.2, x, y - s * 0.85);
    c.fillStyle = inner || '#ffe08a'; c.fill();
  }
  function artDome(c, cx, cy, r, col) {
    c.beginPath(); c.arc(cx, cy, r, Math.PI, 0); c.closePath();
    c.fillStyle = lg(c, cx - r, cy - r, cx + r, cy, [[0, tint(col, 45)], [0.5, col], [1, tint(col, -30)]]); c.fill();
    fillRR(c, cx - r * 1.08, cy - 1.2, r * 2.16, 2.8, 1.4, tint(col, -22));
    circ(c, cx, cy - r - 1.5, Math.max(1.2, r * 0.16), tint(col, 30));
  }
  function artChair(c, x, y, s, col) {
    fillRR(c, x, y, s, s * 0.9, s * 0.28, lg(c, 0, y, 0, y + s * 0.9, [[0, tint(col, 26)], [1, tint(col, -24)]]));
    fillRR(c, x + s * 0.12, y + s * 0.12, s * 0.76, s * 0.4, s * 0.18, 'rgba(255,255,255,0.22)');
    strokeRR(c, x + 0.5, y + 0.5, s - 1, s * 0.9 - 1, s * 0.28, 'rgba(60,40,26,0.28)', 0.9);
  }
  function artGlass(c, cx, cy, rx, ry, fillA) {
    ell(c, cx, cy, rx, ry, 'rgba(230,246,250,' + (fillA || 0.75) + ')');
    ellStroke(c, cx, cy, rx, ry, 'rgba(110,150,165,0.65)', 1);
    c.strokeStyle = 'rgba(255,255,255,0.85)'; c.lineWidth = 1;
    c.beginPath(); c.moveTo(cx - rx * 0.45, cy + ry * 0.1); c.lineTo(cx + rx * 0.1, cy - ry * 0.6); c.stroke();
  }
  function artPlantPot(c, cx, baseY, w, h, col) {
    c.beginPath();
    c.moveTo(cx - w / 2, baseY - h); c.lineTo(cx + w / 2, baseY - h); c.lineTo(cx + w * 0.38, baseY); c.lineTo(cx - w * 0.38, baseY); c.closePath();
    c.fillStyle = lg(c, cx - w / 2, 0, cx + w / 2, 0, [[0, tint(col, 30)], [0.5, col], [1, tint(col, -30)]]); c.fill();
    fillRR(c, cx - w * 0.56, baseY - h - 2.5, w * 1.12, 4, 2, tint(col, -16));
  }

  function sizeOf(def, rot) {
    const fp = rotFootprint(def, rot || 0);
    let w = 0, h = 0;
    for (let i = 0; i < fp.length; i++) { if (fp[i][0] + 1 > w) w = fp[i][0] + 1; if (fp[i][1] + 1 > h) h = fp[i][1] + 1; }
    return { w: w, h: h };
  }

  /* ---------- 침대 30종 ---------- */
  function artBed(c, def, W, H, t, id) {
    const col = def.color;
    const horiz = W >= H;
    const headCol = t >= 4 ? '#c3943a' : (t >= 3 ? '#a87a4f' : '#bd9873');
    const two = (def.capacity || 1) >= 2;
    artShadow(c, W, H, 0.45, 0.13);
    const bx = 4, by = horiz ? 8 : 5, bw = W - 8, bh = H - 16;
    // 프레임
    fillRR(c, bx - 2, by - 2, bw + 4, bh + 4, 11, lg(c, 0, by, 0, by + bh, [[0, tint(headCol, 30)], [1, tint(headCol, -28)]]));
    strokeRR(c, bx - 2, by - 2, bw + 4, bh + 4, 11, 'rgba(60,40,26,0.36)', 1);
    // 매트리스
    fillRR(c, bx + 2, by + 2, bw - 4, bh - 4, 8, lg(c, 0, by, 0, by + bh, [[0, '#fffbf2'], [1, '#eadcc4']]));
    const duvetCol = (id === 'bed_026') ? '#7ec7de' : col;
    if (horiz) {
      // 헤드보드 (왼쪽)
      fillRR(c, bx - 1, by - 5, 9, bh + 10, 4, lg(c, 0, by - 5, 0, by + bh + 5, [[0, tint(headCol, 40)], [1, tint(headCol, -24)]]));
      // 베개
      if (two) {
        fillRR(c, bx + 11, by + 3, 17, bh / 2 - 5, 5, lg(c, 0, by + 3, 0, by + bh / 2, [[0, '#ffffff'], [1, '#e9dfd0']]));
        fillRR(c, bx + 11, by + bh / 2 + 2, 17, bh / 2 - 5, 5, lg(c, 0, by + bh / 2, 0, by + bh, [[0, '#ffffff'], [1, '#e9dfd0']]));
        strokeRR(c, bx + 11.5, by + 3.5, 16, bh / 2 - 6, 5, 'rgba(160,140,120,0.35)', 0.8);
        strokeRR(c, bx + 11.5, by + bh / 2 + 2.5, 16, bh / 2 - 6, 5, 'rgba(160,140,120,0.35)', 0.8);
      } else {
        fillRR(c, bx + 12, by + 4, 20, bh - 8, 6, lg(c, 0, by + 4, 0, by + bh - 4, [[0, '#ffffff'], [1, '#e9dfd0']]));
        strokeRR(c, bx + 12.5, by + 4.5, 19, bh - 9, 6, 'rgba(160,140,120,0.35)', 0.8);
      }
      // 이불
      const dx0 = bx + (two ? 31 : 35), dw = bx + bw - dx0 - 1;
      fillRR(c, dx0, by + 3, dw, bh - 6, 6, lg(c, 0, by + 3, 0, by + bh - 3, [[0, tint(duvetCol, 26)], [1, tint(duvetCol, -30)]]));
      fillRR(c, dx0, by + 3, 6, bh - 6, 3, 'rgba(255,255,255,0.55)');
      c.strokeStyle = 'rgba(255,255,255,0.30)'; c.lineWidth = 1;
      c.beginPath(); c.moveTo(dx0 + 10, by + 9); c.quadraticCurveTo(dx0 + dw * 0.5, by + 5, dx0 + dw - 5, by + 10); c.stroke();
      c.beginPath(); c.moveTo(dx0 + 10, by + bh - 12); c.quadraticCurveTo(dx0 + dw * 0.55, by + bh - 8, dx0 + dw - 5, by + bh - 13); c.stroke();
      c.strokeStyle = 'rgba(60,40,26,0.16)';
      c.beginPath(); c.moveTo(dx0 + 12, by + bh * 0.52); c.quadraticCurveTo(dx0 + dw * 0.5, by + bh * 0.56, dx0 + dw - 6, by + bh * 0.50); c.stroke();
      if (t >= 4) fillRR(c, dx0 + dw - 22, by + 3, 9, bh - 6, 2, 'rgba(214,170,80,0.85)');
    } else {
      // 헤드보드 (위)
      fillRR(c, bx - 1, by - 1, bw + 2, 9, 4, lg(c, 0, by - 1, 0, by + 8, [[0, tint(headCol, 40)], [1, tint(headCol, -24)]]));
      if (two) {
        fillRR(c, bx + 3, by + 11, bw / 2 - 5, 18, 5, lg(c, 0, by + 11, 0, by + 29, [[0, '#ffffff'], [1, '#e9dfd0']]));
        fillRR(c, bx + bw / 2 + 2, by + 11, bw / 2 - 5, 18, 5, lg(c, 0, by + 11, 0, by + 29, [[0, '#ffffff'], [1, '#e9dfd0']]));
      } else {
        fillRR(c, bx + 5, by + 11, bw - 10, 19, 6, lg(c, 0, by + 11, 0, by + 30, [[0, '#ffffff'], [1, '#e9dfd0']]));
        strokeRR(c, bx + 5.5, by + 11.5, bw - 11, 18, 6, 'rgba(160,140,120,0.35)', 0.8);
      }
      const dy0 = by + 34, dh = by + bh - dy0 - 1;
      fillRR(c, bx + 3, dy0, bw - 6, dh, 6, lg(c, 0, dy0, 0, dy0 + dh, [[0, tint(duvetCol, 26)], [1, tint(duvetCol, -30)]]));
      fillRR(c, bx + 3, dy0, bw - 6, 5, 2.5, 'rgba(255,255,255,0.55)');
      c.strokeStyle = 'rgba(255,255,255,0.30)'; c.lineWidth = 1;
      c.beginPath(); c.moveTo(bx + 8, dy0 + 12); c.quadraticCurveTo(W / 2, dy0 + 7, bx + bw - 8, dy0 + 13); c.stroke();
      c.beginPath(); c.moveTo(bx + 8, dy0 + dh - 7); c.quadraticCurveTo(W / 2, dy0 + dh - 12, bx + bw - 8, dy0 + dh - 6); c.stroke();
      if (t >= 4) fillRR(c, bx + 3, dy0 + dh - 10, bw - 6, 8, 2, 'rgba(214,170,80,0.85)');
    }
    // 등급 장식
    if (t >= 4) {
      artKnob(c, bx + 1, by + bh / 2, 3.2, '#e5bd5c');
      if (horiz) artKnob(c, bx + bw - 2, by + 3, 2.6, '#e5bd5c'); else artKnob(c, bx + 3, by + bh - 2, 2.6, '#e5bd5c');
    }
    if (t >= 5) {
      // 캐노피 기둥 + 드레이프
      const pc = '#dcb357';
      const px1 = bx + 1, px2 = bx + bw - 1, py1 = by - 9, py2 = by + bh - 1;
      [[px1, py1], [px2, py1], [px1, py2], [px2, py2]].forEach(function (p) { circ(c, p[0], p[1], 3.2, pc); circ(c, p[0] - 0.8, p[1] - 0.8, 1.2, 'rgba(255,255,255,0.7)'); });
      c.strokeStyle = 'rgba(255,236,180,0.75)'; c.lineWidth = 2;
      c.beginPath(); c.moveTo(px1, py1); c.quadraticCurveTo(W / 2, py1 - 12, px2, py1); c.stroke();
      c.strokeStyle = 'rgba(255,255,255,0.55)'; c.lineWidth = 1.2;
      for (let i = 1; i <= 3; i++) {
        const tx = px1 + (px2 - px1) * (i / 4);
        c.beginPath(); c.moveTo(tx, py1 - 4); c.quadraticCurveTo(tx + 3, py1 + 8, tx, py1 + 16 + i); c.stroke();
      }
    }
    if (id === 'bed_020') {
      ell(c, W / 2, H / 2 + 1, W * 0.38, H * 0.36, tint(col, 14));
      ellStroke(c, W / 2, H / 2 + 1, W * 0.38, H * 0.36, 'rgba(255,255,255,0.55)', 1.4);
      ell(c, W / 2, H / 2 + 1, W * 0.2, H * 0.2, 'rgba(255,255,255,0.64)');
    } else if (id === 'bed_003') {
      c.strokeStyle = 'rgba(120,90,50,0.45)'; c.lineWidth = 1;
      for (let i = 1; i <= 5; i++) { c.beginPath(); c.moveTo(bx + bw * i / 6, by + 4); c.lineTo(bx + bw * i / 6 - 4, by + bh - 4); c.stroke(); }
    } else if (id === 'bed_026') {
      c.strokeStyle = 'rgba(255,255,255,0.55)'; c.lineWidth = 1.4;
      for (let i = 0; i < 3; i++) { c.beginPath(); c.moveTo(bx + 14, by + 9 + i * 7); c.quadraticCurveTo(W / 2, by + 5 + i * 7, W - 8, by + 9 + i * 7); c.stroke(); }
    } else if (id === 'bed_030') {
      // 구름 인형 포인트
      const cx = W * 0.66, cy = H * 0.42;
      circ(c, cx - 6, cy, 5.2, '#ffffff'); circ(c, cx + 5, cy - 1, 6, '#ffffff'); circ(c, cx, cy - 4, 5.4, '#fffdf6');
      circ(c, cx - 2, cy, 0.9, '#5a4a3a'); circ(c, cx + 2, cy, 0.9, '#5a4a3a');
    }
  }

  /* ---------- 객실 수납·소품 30종 ---------- */
  function artRoom(c, def, W, H, t, id) {
    const col = def.color;
    artShadow(c, W, H, 0.4, 0.12);
    if (id === 'room_001') {
      // 벽걸이 옷걸이
      fillRR(c, 6, 9, W - 12, 13, 5, lg(c, 0, 9, 0, 22, [[0, tint(col, 26)], [1, tint(col, -24)]]));
      strokeRR(c, 6.5, 9.5, W - 13, 12, 5, 'rgba(70,45,25,0.3)', 1);
      artKnob(c, W / 2, 15.5, 2.4, '#d9b05a');
      for (let i = 0; i < 2; i++) {
        const hx = W * (0.28 + i * 0.44);
        c.strokeStyle = '#b8862b'; c.lineWidth = 2.2;
        c.beginPath(); c.moveTo(hx, 22); c.quadraticCurveTo(hx, 30, hx + 4, 31); c.stroke();
      }
      fillRR(c, W * 0.28 - 6, 26, 12, 15, 4, lg(c, 0, 26, 0, 41, [[0, '#ffffff'], [1, '#e4d6c4']]));
      fillRR(c, W * 0.72 - 4, 24, 8, 12, 3, tint(col, -30));
    } else if (id === 'room_002') {
      // 접이식 러기지랙 + 캐리어
      c.strokeStyle = '#8a6545'; c.lineWidth = 2.4;
      c.beginPath(); c.moveTo(9, 40); c.lineTo(W - 9, 16); c.stroke();
      c.beginPath(); c.moveTo(9, 16); c.lineTo(W - 9, 40); c.stroke();
      fillRR(c, 6, 11, W - 12, 6, 3, '#a5774c');
      artBox(c, 11, 14, W - 22, 22, col, 5);
      fillRR(c, W / 2 - 6, 9, 12, 5, 2, 'rgba(90,60,40,0.7)');
      fillRR(c, 14, 21, W - 28, 2.2, 1, 'rgba(255,255,255,0.45)');
      circ(c, 15, 37, 2.6, '#4a3a30'); circ(c, W - 15, 37, 2.6, '#4a3a30');
    } else if (id === 'room_003') {
      // 플라스틱 수납박스
      fillRR(c, 8, 13, W - 16, H - 22, 5, 'rgba(150,200,230,0.88)');
      fillRR(c, 6, 10, W - 12, 7, 3, '#9fc8e2');
      circ(c, 15, 20, 3.2, '#f0a6b5'); circ(c, 22, 21, 2.6, '#f2cb6a');
      fillRR(c, 9, 20, 8, 12, 2, 'rgba(255,255,255,0.4)');
      strokeRR(c, 8.5, 13.5, W - 17, H - 23, 5, 'rgba(70,110,140,0.4)', 1);
    } else if (id === 'room_004' || id === 'room_010') {
      // 스탠드 거울 / 전신 거울
      const tall = id === 'room_010';
      const ry = tall ? 22 : 16, cy = tall ? 23 : 24, rx = tall ? 12 : 13;
      ell(c, W / 2, cy, rx + 2, ry + 2, lg(c, 0, cy - ry, 0, cy + ry, [[0, '#d9b05a'], [1, tint(col, -30)]]));
      ell(c, W / 2, cy, rx, ry, lg(c, W / 2 - rx, cy - ry, W / 2 + rx, cy + ry, [[0, '#f4fbff'], [0.5, '#cfe6f0'], [1, '#a9cfdf']]));
      c.strokeStyle = 'rgba(255,255,255,0.85)'; c.lineWidth = 1.6;
      c.beginPath(); c.moveTo(W / 2 - rx * 0.5, cy - ry * 0.2); c.lineTo(W / 2 + rx * 0.1, cy - ry * 0.7); c.stroke();
      c.beginPath(); c.moveTo(W / 2 - rx * 0.1, cy + ry * 0.4); c.lineTo(W / 2 + rx * 0.5, cy - ry * 0.05); c.stroke();
      if (!tall) { line(c, W / 2, 40, W / 2 - 8, 45, '#8a6545', 2); line(c, W / 2, 40, W / 2 + 8, 45, '#8a6545', 2); }
      else { fillRR(c, W / 2 - 13, 43, 26, 4, 2, '#8a6545'); }
    } else if (id === 'room_005') {
      // 탁상시계
      circ(c, W / 2, 25, 13.5, lg(c, 0, 11, 0, 39, [[0, tint(col, 30)], [1, tint(col, -30)]]));
      circ(c, W / 2, 25, 11, '#fffaf0');
      circ(c, W / 2, 25, 11.4, 'rgba(90,60,40,0.25)');
      line(c, W / 2, 25, W / 2, 17, '#3a2a20', 1.6);
      line(c, W / 2, 25, W / 2 + 6, 28, '#3a2a20', 1.4);
      circ(c, W / 2, 25, 1.6, '#c9583f');
      circ(c, W / 2 - 8, 41, 2.2, '#8a6545'); circ(c, W / 2 + 8, 41, 2.2, '#8a6545');
    } else if (id === 'room_006') {
      // 미니 쓰레기통
      c.beginPath(); c.moveTo(13, 18); c.lineTo(W - 13, 18); c.lineTo(W - 16, 41); c.lineTo(16, 41); c.closePath();
      c.fillStyle = lg(c, 13, 0, W - 13, 0, [[0, tint(col, 30)], [0.5, col], [1, tint(col, -32)]]); c.fill();
      fillRR(c, 11, 15, W - 22, 5, 2.5, tint(col, 24));
      for (let i = 0; i < 3; i++) line(c, 19 + i * 5, 21, 20 + i * 5, 39, 'rgba(60,70,80,0.25)', 1);
      fillRR(c, 15, 40, W - 30, 2.5, 1, '#5a6570');
    } else if (id === 'room_007' || id === 'room_008' || id === 'room_009') {
      // 옷장 / 서랍장 / 협탁
      const wardrobe = id === 'room_007', night = id === 'room_009';
      const x = night ? 8 : 6, w = W - x * 2, y = night ? 14 : 7, h = night ? 28 : H - 14;
      if (night) { artBox(c, x - 2, y - 3, w + 4, 6, tint(col, 12), 3); }
      artBox(c, x, y, w, h, col, 5);
      if (wardrobe) {
        artPanel(c, x + 3, y + 4, w / 2 - 4.5, h - 9, tint(col, 8), 3);
        artPanel(c, x + w / 2 + 1.5, y + 4, w / 2 - 4.5, h - 9, tint(col, 8), 3);
        artKnob(c, x + w / 2 - 2.5, y + h / 2, 1.9); artKnob(c, x + w / 2 + 2.5, y + h / 2, 1.9);
        fillRR(c, x - 1, y - 1, w + 2, 4, 2, tint(col, 30));
      } else if (night) {
        fillRR(c, x + 3, y + 5, w - 6, h - 9, 3, tint(col, 14));
        artKnob(c, W / 2, y + h * 0.55, 2.2);
        fillRR(c, x + 8, y - 7, 10, 4, 1.5, '#e8dccb');
        fillRR(c, x + w - 15, y - 8, 8, 5, 1.5, '#c9a37b');
        artKnob(c, x + w - 11, y - 11, 2.2, '#f2c14e');
      } else {
        for (let i = 0; i < 3; i++) {
          const dy = y + 4 + i * ((h - 8) / 3);
          artPanel(c, x + 3, dy, w - 6, (h - 8) / 3 - 2.5, tint(col, 10), 3);
          artKnob(c, W / 2, dy + (h - 8) / 6 - 1, 2.1);
        }
      }
      artWoodGrain(c, x + 4, y + 5, w - 8, h - 10, 3);
    } else if (id === 'room_011') {
      // 스탠드 조명
      ell(c, W / 2, 42, 10, 3.4, 'rgba(60,40,26,0.3)');
      fillRR(c, W / 2 - 9, 38, 18, 5, 2.5, '#b8862b');
      line(c, W / 2, 38, W / 2, 20, '#9a7a4a', 2.4);
      c.beginPath(); c.moveTo(W / 2 - 8, 8); c.lineTo(W / 2 + 8, 8); c.lineTo(W / 2 + 13, 23); c.lineTo(W / 2 - 13, 23); c.closePath();
      c.fillStyle = lg(c, W / 2 - 13, 8, W / 2 + 13, 23, [[0, '#fff2c2'], [0.5, col], [1, tint(col, -26)]]); c.fill();
      strokeRR(c, W / 2 - 8, 7.5, 16, 3, 1.5, '#b8862b', 1.6);
      ell(c, W / 2, 24, 12, 3, 'rgba(255,240,180,0.5)');
    } else if (id === 'room_012') {
      // 실내화 거치대
      artBox(c, 7, 24, W - 14, 14, col, 4);
      artPanel(c, 9, 26, W - 18, 5, tint(col, 16), 2);
      fillRR(c, 12, 35, 9, 5, 2.5, '#fff6ea'); fillRR(c, 25, 35, 9, 5, 2.5, '#fff6ea');
      fillRR(c, 12, 36, 9, 1.6, 1, '#e86b58'); fillRR(c, 25, 36, 9, 1.6, 1, '#e86b58');
    } else if (id === 'room_013') {
      // 드레스룸 행거 (2x1)
      line(c, 6, 12, W - 6, 12, '#9a7a4a', 3);
      line(c, 8, 12, 8, 42, '#9a7a4a', 2.4); line(c, W - 8, 12, W - 8, 42, '#9a7a4a', 2.4);
      line(c, 4, 42, W - 4, 42, '#8a6545', 2.4);
      const cols = ['#e08a7a', '#8ab0d6', '#e7c27a', '#9a8cc4', '#8ab6a0', '#f0a6b5'];
      for (let i = 0; i < 6; i++) {
        const cx = 17 + i * ((W - 34) / 5);
        c.strokeStyle = '#b8862b'; c.lineWidth = 1.4;
        c.beginPath(); c.moveTo(cx, 13); c.lineTo(cx, 17); c.stroke();
        fillRR(c, cx - 6, 17, 12, 21, 4, lg(c, 0, 17, 0, 38, [[0, tint(cols[i], 26)], [1, tint(cols[i], -26)]]));
        fillRR(c, cx - 3, 19, 2.2, 16, 1, 'rgba(255,255,255,0.4)');
      }
    } else if (id === 'room_014') {
      // 화장대
      artBox(c, 7, 26, W - 14, 16, col, 4);
      artPanel(c, 10, 30, W - 20, 6, tint(col, 16), 2);
      artKnob(c, W / 2, 38, 2);
      ell(c, W / 2, 16, 12, 11, '#d9b05a');
      ell(c, W / 2, 16, 9.6, 8.8, lg(c, W / 2 - 9, 8, W / 2 + 9, 24, [[0, '#f4fbff'], [1, '#a9cfdf']]));
      line(c, W / 2 - 4, 17, W / 2 + 3, 10, 'rgba(255,255,255,0.8)', 1.4);
      fillRR(c, W / 2 - 5, 22, 10, 4, 2, '#b8862b');
      bottleMini(c, 11, 19, 5, 9, '#f0a6b5'); bottleMini(c, W - 17, 20, 5, 8, '#e7c27a');
    } else if (id === 'room_015') {
      // 미니 냉장고
      artBox(c, 8, 8, W - 16, H - 16, col, 6);
      line(c, W / 2 - 9, 15, W / 2 + 9, 15, 'rgba(70,110,140,0.4)', 1.2);
      fillRR(c, 11, 17, W - 22, 22, 4, 'rgba(255,255,255,0.35)');
      fillRR(c, W - 16, 20, 3, 14, 1.5, '#5a6b7a');
      circ(c, 15, 12, 1.6, '#e86b58'); circ(c, 20, 13, 1.3, '#f2c14e');
      fillRR(c, 11, 10, W - 22, 2, 1, 'rgba(255,255,255,0.55)');
    } else if (id === 'room_016') {
      // 커피머신 세트
      artBox(c, 8, 8, W - 16, 28, col, 5);
      fillRR(c, 12, 12, W - 24, 8, 2, '#dfe6ea');
      circ(c, W / 2 - 6, 16, 1.6, '#c9583f'); circ(c, W / 2 + 1, 16, 1.6, '#2e8f72');
      fillRR(c, W / 2 - 4, 22, 8, 6, 1.5, '#5a4a3a');
      fillRR(c, W / 2 - 7, 29, 14, 8, 3, '#fffaf0');
      fillRR(c, W / 2 - 7, 30.5, 14, 2, 1, '#8a5a3c');
      c.strokeStyle = 'rgba(255,255,255,0.7)'; c.lineWidth = 1.4;
      c.beginPath(); c.moveTo(W / 2 - 2, 28); c.quadraticCurveTo(W / 2 - 5, 23, W / 2 - 1, 20); c.stroke();
      fillRR(c, 9, 37, W - 18, 4, 2, '#8a6545');
      ell(c, W / 2, 41, 13, 2.6, 'rgba(60,40,26,0.25)');
    } else if (id === 'room_017') {
      // 공기청정기
      artBox(c, 12, 6, W - 24, H - 14, col, 8);
      for (let i = 0; i < 4; i++) fillRR(c, 15, 26 + i * 3.4, W - 30, 1.4, 0.7, 'rgba(60,90,80,0.35)');
      circ(c, W / 2, 16, 6, 'rgba(255,255,255,0.55)');
      circ(c, W / 2, 16, 2.2, '#3f9a6c');
      fillRR(c, W / 2 - 9, 9, 18, 2, 1, 'rgba(255,255,255,0.5)');
    } else if (id === 'room_018') {
      // 벽난로 무드등 (wall)
      fillRR(c, 6, 12, W - 12, 30, 6, '#6b5b52');
      fillRR(c, 5, 9, W - 10, 6, 3, '#a5774c');
      fillRR(c, 11, 17, W - 22, 21, 4, lg(c, 0, 17, 0, 38, [[0, '#3a2018'], [1, '#5a2c18']]));
      artFlame(c, W / 2, 35, 8, '#f08a3c', '#ffe08a');
      artFlame(c, W / 2 - 7, 36, 5, '#e87830', '#ffd877');
      artFlame(c, W / 2 + 7, 36, 5, '#e87830', '#ffd877');
      line(c, 10, 41, W - 10, 41, 'rgba(255,180,90,0.5)', 1.5);
    } else if (id === 'room_019' || id === 'RES10') {
      // 와인 셀러 (객실 1x1 / 레스토랑 2x1 / RES10)
      const wide = W > H + 8;
      artBox(c, 6, 6, W - 12, H - 12, col, 6);
      const wx = 9, wy = 9, ww = W - 18, wh = H - 18;
      fillRR(c, wx, wy, ww, wh, 4, 'rgba(40,20,34,0.72)');
      const cols2 = ['#7fae67', '#e8c04a', '#c9583f', '#8a5aa8', '#60a8c9'];
      const n = wide ? 6 : 3, rows = 3;
      for (let r = 0; r < rows; r++) {
        for (let i = 0; i < n; i++) {
          const bx2 = wx + 4 + i * ((ww - 8) / (n - 0.4));
          bottleMini(c, bx2, wy + 4 + r * (wh - 6) / rows, wide ? 5.5 : 5, (wh - 8) / rows - 2, cols2[(i + r * 2) % cols2.length]);
        }
      }
      line(c, wx, wy + wh / 3 + 1.5, wx + ww, wy + wh / 3 + 1.5, '#8a6545', 1.6);
      line(c, wx, wy + wh * 2 / 3 + 1.5, wx + ww, wy + wh * 2 / 3 + 1.5, '#8a6545', 1.6);
      strokeRR(c, 6.5, 6.5, W - 13, H - 13, 6, '#d9b05a', 1.4);
    } else if (id === 'room_020') {
      // 마사지 체어 (2x1)
      fillRR(c, 10, 30, W - 20, 10, 4, '#8a6545');
      artBox(c, W - 42, 8, 30, 32, col, 9);
      artBox(c, W - 38, 34, 28, 8, tint(col, -14), 4);
      artBox(c, 12, 18, 38, 20, col, 8);
      fillRR(c, 16, 22, 14, 12, 4, 'rgba(255,255,255,0.35)');
      fillRR(c, W - 12, 18, 7, 22, 3, tint(col, -24));
      fillRR(c, W - 36, 10, 18, 12, 5, 'rgba(255,255,255,0.4)');
    } else if (id === 'room_021') {
      // 욕실 어메니티 세트
      artBox(c, 8, 32, W - 16, 9, '#e7dccb', 3);
      bottleMini(c, 13, 18, 6, 15, '#f0a6b5');
      bottleMini(c, 22, 16, 6, 17, '#8fc7e8');
      bottleMini(c, 31, 20, 6, 13, '#c9f0d8');
      fillRR(c, 11, 27, 7, 6, 2, '#fffaf0'); fillRR(c, 21, 27, 8, 6, 2, '#fffaf0');
    } else if (id === 'room_022') {
      // 스마트 TV 월 (2x1 wall)
      fillRR(c, 5, 10, W - 10, 30, 4, 'rgba(30,25,20,0.35)');
      fillRR(c, 4, 6, W - 8, 30, 5, '#2b3140');
      fillRR(c, 8, 10, W - 16, 22, 3, lg(c, 8, 10, W - 8, 32, [[0, '#5a7fb5'], [0.5, '#2f3f63'], [1, '#1a2238']]));
      c.fillStyle = 'rgba(255,255,255,0.18)';
      c.beginPath(); c.moveTo(20, 10); c.lineTo(44, 10); c.lineTo(30, 32); c.lineTo(16, 32); c.closePath(); c.fill();
      circ(c, W - 14, 34, 1.3, '#7fd0a0');
      line(c, W / 2 - 10, 6, W / 2 + 10, 6, 'rgba(255,255,255,0.2)', 1);
    } else if (id === 'room_023') {
      // 레코드 플레이어
      artBox(c, 7, 20, W - 14, 22, col, 5);
      circ(c, W / 2 - 4, 30, 9.5, '#2b2522');
      circ(c, W / 2 - 4, 30, 7.6, '#3b3330');
      circ(c, W / 2 - 4, 30, 2.2, '#e86b58');
      c.strokeStyle = 'rgba(255,255,255,0.2)'; c.lineWidth = 0.7;
      c.beginPath(); c.arc(W / 2 - 4, 30, 5.4, 0, Math.PI * 2); c.stroke();
      line(c, W - 15, 22, W / 2 + 4, 29, '#d9b05a', 1.8);
      circ(c, W - 15, 22, 2, '#d9b05a');
      fillRR(c, W - 15, 33, 6, 6, 1.5, 'rgba(255,255,255,0.5)');
    } else if (id === 'room_024' || id === 'SPA06') {
      // 향기 디퓨저
      ell(c, W / 2, 40, 11, 3, 'rgba(60,40,26,0.22)');
      fillRR(c, W / 2 - 7, 25, 14, 15, 4, 'rgba(240,214,230,0.9)');
      fillRR(c, W / 2 - 5, 30, 10, 8, 2, tint(col, -18));
      fillRR(c, W / 2 - 2.5, 23, 5, 4, 1.5, '#8a6545');
      c.strokeStyle = '#8a6545'; c.lineWidth = 1.4;
      [[-9, 10], [-2, 7], [6, 9]].forEach(function (r) { c.beginPath(); c.moveTo(W / 2, 24); c.lineTo(W / 2 + r[0], r[1]); c.stroke(); });
      fillRR(c, W / 2 - 4, 32, 8, 5, 1, 'rgba(255,255,255,0.7)');
    } else if (id === 'room_025') {
      // 프라이빗 사우나 부스 (1x2)
      artBox(c, 6, 8, W - 12, H - 16, col, 8);
      fillRR(c, 10, 12, W - 20, H - 24, 5, 'rgba(90,50,25,0.55)');
      for (let i = 0; i < 5; i++) fillRR(c, 12, 15 + i * ((H - 30) / 5), W - 24, 4, 2, lg(c, 0, 15 + i * 4.4, 0, 20 + i * 4.4, [[0, tint(col, 34)], [1, tint(col, -18)]]));
      fillRR(c, 10, 12, W - 20, 3, 1.5, 'rgba(255,220,170,0.55)');
      circ(c, W / 2, H - 16, 3.2, '#f2c14e');
      c.strokeStyle = 'rgba(255,255,255,0.45)'; c.lineWidth = 1.4;
      c.beginPath(); c.moveTo(W / 2 - 6, 12); c.quadraticCurveTo(W / 2 - 10, 6, W / 2 - 4, 1); c.stroke();
      c.beginPath(); c.moveTo(W / 2 + 5, 12); c.quadraticCurveTo(W / 2 + 9, 5, W / 2 + 4, -2); c.stroke();
    } else if (id === 'room_026' || id === 'LOB07') {
      // 천장 별빛 프로젝터 / 샹들리에
      if (id === 'room_026') {
        ell(c, W / 2, 28, 14, 11, '#3c4470');
        ell(c, W / 2, 26, 11, 8, lg(c, W / 2 - 11, 18, W / 2 + 11, 34, [[0, '#7f8ce0'], [1, '#2b315e']]));
        circ(c, W / 2, 26, 3.4, '#e8f0ff');
        circ(c, W / 2, 26, 1.6, '#5b63b7');
        for (let i = 0; i < 5; i++) { const a = i * 1.256; circ(c, W / 2 + Math.cos(a) * 16, 27 + Math.sin(a) * 11, 1.3, '#ffe9a8'); }
      } else {
        // 샹들리에 (ceiling) — 위에서 매달린 모습
        line(c, W / 2, -8, W / 2, 10, '#b8862b', 2);
        ell(c, W / 2, 22, 20, 12, '#c89a3f');
        ell(c, W / 2, 20, 17, 9, lg(c, W / 2 - 17, 11, W / 2 + 17, 29, [[0, '#ffe6a3'], [1, '#b8862b']]));
        for (let i = 0; i < 7; i++) {
          const a = (Math.PI * 2 / 7) * i;
          const dx = W / 2 + Math.cos(a) * 18, dy = 22 + Math.sin(a) * 10;
          c.beginPath(); c.moveTo(dx, dy - 2); c.lineTo(dx + 2.4, dy + 3); c.lineTo(dx, dy + 8); c.lineTo(dx - 2.4, dy + 3); c.closePath();
          c.fillStyle = 'rgba(255,248,220,0.95)'; c.fill();
          circ(c, dx, dy + 3, 1.2, '#fff3c4');
        }
        for (let i = 0; i < 4; i++) { const a = (Math.PI * 2 / 4) * i + 0.6; circ(c, W / 2 + Math.cos(a) * 7, 20 + Math.sin(a) * 4, 2.2, '#fff6d0'); }
      }
    } else if (id === 'room_027') {
      // 자동 커튼 (wall)
      line(c, 6, 9, W - 6, 9, '#b8862b', 2.6);
      const sw = W - 22;
      fillRR(c, 8, 11, sw, 29, 4, lg(c, 0, 11, 0, 40, [[0, tint(col, 26)], [1, tint(col, -26)]]));
      for (let i = 0; i < 4; i++) line(c, 12 + i * (sw / 4), 12, 12 + i * (sw / 4), 39, 'rgba(70,90,120,0.25)', 1.2);
      fillRR(c, W - 15, 11, 7, 29, 3, 'rgba(255,244,200,0.55)');
      circ(c, 5, 9, 2.4, '#d9b05a'); circ(c, W - 5, 9, 2.4, '#d9b05a');
    } else if (id === 'room_028') {
      // 샴페인 타워
      fillRR(c, 9, 36, W - 18, 7, 3, '#d9b05a');
      const rows = [[22, 29, 36], [27, 34], [31]];
      for (let r = 0; r < rows.length; r++) {
        for (let i = 0; i < rows[r].length; i++) {
          const gx = rows[r][i], gy = 34 - r * 9;
          c.beginPath(); c.moveTo(gx - 3.6, gy - 8); c.lineTo(gx + 3.6, gy - 8); c.lineTo(gx + 2.2, gy - 2); c.lineTo(gx - 2.2, gy - 2); c.closePath();
          c.fillStyle = 'rgba(255,236,170,0.92)'; c.fill();
          line(c, gx, gy - 2, gx, gy + 1, '#d9b05a', 1.2);
          fillRR(c, gx - 2.6, gy + 1, 5.2, 1.4, 0.7, '#d9b05a');
        }
      }
      circ(c, 21, 19, 1.6, '#fff6c8'); circ(c, 30, 12, 1.3, '#fff6c8');
    } else if (id === 'room_029') {
      // 금고
      artBox(c, 9, 12, W - 18, 28, col, 6);
      fillRR(c, 12, 15, W - 24, 22, 4, lg(c, 0, 15, 0, 37, [[0, '#b7b9c4'], [1, '#6e707c']]));
      circ(c, W / 2 - 5, 26, 5, '#d9b05a');
      circ(c, W / 2 - 5, 26, 2.6, '#8a7a4a');
      fillRR(c, W / 2 + 4, 23, 3, 7, 1.5, '#4a4a55');
      circ(c, 14, 18, 1.3, '#2e8f72');
    } else if (id === 'room_030') {
      // 시그니처 소품 세트: 구름 인형 + 향초
      ell(c, W / 2 - 4, 32, 15, 9, '#ffffff');
      ell(c, W / 2 - 12, 27, 8, 7, '#fffdf6');
      ell(c, W / 2 + 4, 25, 9, 8, '#fffdf6');
      ell(c, W / 2 - 1, 22, 7.5, 6.5, '#ffffff');
      circ(c, W / 2 - 6, 27, 1.2, '#5a4a3a'); circ(c, W / 2 + 1, 27, 1.2, '#5a4a3a');
      c.strokeStyle = '#5a4a3a'; c.lineWidth = 1; c.beginPath(); c.arc(W / 2 - 2.5, 28, 2.2, 0.2, Math.PI - 0.2); c.stroke();
      fillRR(c, W - 16, 30, 9, 11, 3, '#fff1d6');
      fillRR(c, W - 16, 30, 9, 3, 1.5, '#e8d8bd');
      artFlame(c, W - 11.5, 27, 3, '#f2c14e', '#fff3b8');
      line(c, W / 2 - 10, 43, W / 2 + 12, 43, '#d9b05a', 2);
    } else {
      // fallback: 스타일리시 클레이 박스 + 이모지
      artBox(c, 7, 10, W - 14, H - 20, col, 9);
      c.font = 'bold ' + Math.round(Math.min(22, Math.min(W, H) * 0.42)) + 'px serif';
      c.textAlign = 'center'; c.textBaseline = 'middle';
      c.fillText(def.emoji, W / 2, H / 2 - 1);
    }
  }
