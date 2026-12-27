
  /* ---------- 로비 / 레스토랑 / 바 / 스파 / 헬스장 / 공용 48종 ---------- */
  function artZone(c, def, W, H, t, id) {
    const col = def.color;
    const cx = W / 2;
    if (id === 'LOB07' || id === 'room_026') { return artRoom(c, def, W, H, t, id); }
    if (id === 'RES10') { return artRoom(c, def, W, H, t, id); }
    if (id === 'SPA06') { return artRoom(c, def, W, H, t, id); }
    artShadow(c, W, H, 0.44, 0.12);

    if (id === 'LOB01') {
      // 프런트데스크 (2x1): 곡선 패널 카운터 + 벨 + 모니터
      fillRR(c, 5, 16, W - 10, 27, 7, lg(c, 0, 16, 0, 43, [[0, tint(col, 28)], [0.5, col], [1, tint(col, -30)]]));
      artPanel(c, 9, 21, 23, 16, tint(col, 8), 3);
      artPanel(c, 36, 21, 24, 16, tint(col, 8), 3);
      artPanel(c, 64, 21, 23, 16, tint(col, 8), 3);
      fillRR(c, 5, 39, W - 10, 4.5, 2, '#c89a3f');
      fillRR(c, 3, 8, W - 6, 11, 4, lg(c, 0, 8, 0, 19, [[0, '#f6e6ca'], [1, '#c9a274']]));
      strokeRR(c, 3.5, 8.5, W - 7, 10, 4, 'rgba(70,45,25,0.35)', 1);
      // 모니터
      fillRR(c, W - 33, 0, 22, 12, 2.5, '#2b3140');
      fillRR(c, W - 31, 1.5, 18, 8, 1.5, lg(c, 0, 1, 0, 10, [[0, '#a9c9f0'], [1, '#5a86c0']]));
      line(c, W - 22, 12, W - 22, 14, '#5a5f6e', 2);
      // 벨
      artDome(c, 22, 13, 5.5, '#e0b24f');
      fillRR(c, 12, 12, 20, 3, 1.5, '#8a6545');
      // 키박스
      fillRR(c, 44, 10, 16, 8, 2, '#8a6545');
      fillRR(c, 46, 12, 3, 4, 1, '#d9b05a'); fillRR(c, 51, 12, 3, 4, 1, '#d9b05a'); fillRR(c, 56, 12, 2, 4, 1, '#d9b05a');
    } else if (id === 'LOB02') {
      // 벨카트
      c.strokeStyle = '#b8862b'; c.lineWidth = 2.4;
      c.beginPath(); c.moveTo(12, 42); c.lineTo(12, 18); c.quadraticCurveTo(12, 8, 24, 8); c.stroke();
      artBox(c, 14, 26, 26, 15, '#5a94c9', 4);
      fillRR(c, 18, 29, 18, 2.2, 1, 'rgba(255,255,255,0.5)');
      artBox(c, 18, 13, 18, 13, col, 3);
      fillRR(c, 22, 10, 10, 4, 2, 'rgba(90,60,40,0.7)');
      circ(c, 15, 43, 2.8, '#4a3a30'); circ(c, W - 15, 43, 2.8, '#4a3a30');
      line(c, 14, 39, W - 14, 39, '#b8862b', 2);
    } else if (id === 'LOB03') {
      // 대기소파 (2x1) 벨벳
      fillRR(c, 4, 9, W - 8, 13, 6, lg(c, 0, 9, 0, 22, [[0, tint(col, 34)], [1, tint(col, -12)]]));
      fillRR(c, 6, 20, W - 12, 18, 6, lg(c, 0, 20, 0, 38, [[0, tint(col, 22)], [1, tint(col, -26)]]));
      line(c, W / 2, 21, W / 2, 37, 'rgba(70,40,30,0.28)', 1.4);
      artBox(c, 2, 17, 9, 22, tint(col, -10), 4);
      artBox(c, W - 11, 17, 9, 22, tint(col, -10), 4);
      artKnob(c, W * 0.28, 28, 1.8, tint(col, -42)); artKnob(c, W * 0.72, 28, 1.8, tint(col, -42));
      fillRR(c, 8, 36, W - 16, 4, 2, '#8a6545');
      circ(c, 12, 42, 2.2, '#5a4030'); circ(c, W - 12, 42, 2.2, '#5a4030');
    } else if (id === 'LOB04') {
      // 체크인 키오스크
      artBox(c, 12, 4, W - 24, 38, '#5a6b8c', 6);
      fillRR(c, 15, 8, W - 30, 20, 3, lg(c, 0, 8, 0, 28, [[0, '#bfe0ff'], [1, '#4f86c9']]));
      line(c, 18, 14, W - 18, 14, 'rgba(255,255,255,0.75)', 1.4);
      line(c, 18, 19, W - 21, 19, 'rgba(255,255,255,0.55)', 1.2);
      fillRR(c, 16, 31, 7, 4, 1.5, '#d9b05a'); fillRR(c, 25, 31, 7, 4, 1.5, '#e8e2d8');
      fillRR(c, 16, 37, W - 32, 2.4, 1, 'rgba(0,0,0,0.25)');
      fillRR(c, 10, 34, 4, 10, 1.5, '#465472');
    } else if (id === 'LOB05') {
      // 안내판 (wall)
      fillRR(c, 8, 8, W - 16, 32, 4, lg(c, 0, 8, 0, 40, [[0, tint(col, 26)], [1, tint(col, -26)]]));
      fillRR(c, 11, 11, W - 22, 24, 2.5, '#fff6e6');
      line(c, 14, 16, W - 16, 16, 'rgba(90,60,40,0.65)', 1.6);
      line(c, 14, 21, W - 20, 21, 'rgba(90,60,40,0.45)', 1.3);
      line(c, 14, 26, W - 22, 26, 'rgba(90,60,40,0.45)', 1.3);
      c.fillStyle = '#c9583f'; c.beginPath(); c.moveTo(W - 20, 28); c.lineTo(W - 13, 32); c.lineTo(W - 20, 36); c.closePath(); c.fill();
      circ(c, 11, 11, 1.6, '#d9b05a'); circ(c, W - 11, 11, 1.6, '#d9b05a');
      circ(c, 11, 36, 1.6, '#d9b05a'); circ(c, W - 11, 36, 1.6, '#d9b05a');
    } else if (id === 'LOB06') {
      // 대형화분
      artPlantPot(c, cx, 43, 24, 15, '#c97b5a');
      artLeaf(c, cx - 10, 22, 8, 13, -0.75, '#3f8a5a');
      artLeaf(c, cx + 10, 22, 8, 13, 0.75, '#3f8a5a');
      artLeaf(c, cx - 5, 14, 7, 13, -0.3, '#4f9a66');
      artLeaf(c, cx + 6, 13, 6.5, 12, 0.35, '#57a36e');
      artLeaf(c, cx, 8, 6, 13, 0, '#63b07a');
      artLeaf(c, cx - 13, 30, 6, 9, -1.1, '#4a9662');
      artLeaf(c, cx + 13, 30, 6, 9, 1.1, '#4a9662');
      fillRR(c, cx - 12, 26, 24, 3, 1.5, 'rgba(255,255,255,0.22)');
    } else if (id === 'LOB08') {
      // 포토월 (2x1 wall)
      fillRR(c, 5, 6, W - 10, 34, 5, lg(c, 0, 6, 0, 40, [[0, '#f6e6f0'], [1, '#d8b6d0']]));
      const pcols = ['#e08a7a', '#8ab0d6', '#e7c27a', '#9a8cc4', '#8ab6a0', '#f0a6b5', '#a8cfe0', '#d9b05a'];
      for (let r = 0; r < 2; r++) for (let i = 0; i < 4; i++) {
        const fx = 10 + i * ((W - 20) / 4), fy = 10 + r * 14;
        fillRR(c, fx, fy, (W - 20) / 4 - 4, 11, 2, '#fffaf0');
        fillRR(c, fx + 1.6, fy + 1.6, (W - 20) / 4 - 7.2, 7.8, 1.4, pcols[(i + r * 3) % pcols.length]);
      }
      for (let i = 0; i < 5; i++) artLeaf(c, 12 + i * ((W - 24) / 4), 6, 5, 3.4, i % 2 ? 0.4 : -0.4, '#5a9a6c');
      strokeRR(c, 5.5, 6.5, W - 11, 33, 5, '#b8862b', 1.6);
    } else if (id === 'RES01') {
      // 2인 테이블
      artChair(c, 2, 16, 11, '#b8875a');
      artChair(c, W - 13, 16, 11, '#b8875a');
      circ(c, cx, 25, 15.5, 'rgba(60,40,26,0.18)');
      circ(c, cx, 24, 15, lg(c, 0, 9, 0, 39, [[0, '#ffffff'], [1, '#e7dccb']]));
      circ(c, cx, 24, 12, 'rgba(255,255,255,0.75)');
      ellStroke(c, cx, 24, 12, 12, 'rgba(170,150,130,0.45)', 1);
      circ(c, cx - 6, 20, 3.6, '#f8f4ec'); ellStroke(c, cx - 6, 20, 3.6, 3.6, 'rgba(150,130,110,0.5)', 0.8);
      circ(c, cx + 6, 29, 3.6, '#f8f4ec'); ellStroke(c, cx + 6, 29, 3.6, 3.6, 'rgba(150,130,110,0.5)', 0.8);
      fillRR(c, cx - 2, 21, 4, 6, 1.5, '#c9583f'); artFlame(c, cx, 20, 2.4, '#f2c14e', '#fff3b8');
    } else if (id === 'RES02') {
      // 4인 테이블 (2x2)
      artChair(c, cx - 8, 2, 16, '#b8875a');
      artChair(c, cx - 8, H - 18, 16, '#b8875a');
      artChair(c, 2, 40, 16, '#b8875a');
      artChair(c, W - 18, 40, 16, '#b8875a');
      circ(c, cx, 48, 33, 'rgba(60,40,26,0.18)');
      circ(c, cx, 46, 31, lg(c, 0, 15, 0, 77, [[0, '#ffffff'], [1, '#e3d7c4']]));
      circ(c, cx, 46, 26, 'rgba(255,255,255,0.78)');
      ellStroke(c, cx, 46, 26, 26, 'rgba(170,150,130,0.45)', 1.2);
      [[-15, -10], [15, -10], [-15, 12], [15, 12]].forEach(function (p) {
        circ(c, cx + p[0], 46 + p[1], 5.4, '#f8f4ec'); ellStroke(c, cx + p[0], 46 + p[1], 5.4, 5.4, 'rgba(150,130,110,0.5)', 1);
        circ(c, cx + p[0], 46 + p[1], 2.6, 'rgba(230,220,205,0.8)');
      });
      circ(c, cx, 46, 5, '#e8dcc8');
      artLeaf(c, cx - 2, 44, 3, 5, -0.5, '#4f9a66'); artLeaf(c, cx + 2, 43, 3, 5, 0.5, '#63b07a');
      circ(c, cx, 42, 2.2, '#f0a6b5');
    } else if (id === 'RES03') {
      // 주방카운터 (2x1)
      fillRR(c, 4, 20, W - 8, 23, 5, lg(c, 0, 20, 0, 43, [[0, tint(col, 30)], [0.5, col], [1, tint(col, -32)]]));
      fillRR(c, 4, 38, W - 8, 3.5, 1.5, 'rgba(255,255,255,0.25)');
      for (let i = 0; i < 4; i++) circ(c, 12 + i * ((W - 24) / 3), 36, 1.2, 'rgba(60,70,90,0.45)');
      fillRR(c, 2, 11, W - 4, 11, 4, lg(c, 0, 11, 0, 22, [[0, '#f2f5f8'], [1, '#b9c2cf']]));
      strokeRR(c, 2.5, 11.5, W - 5, 10, 4, 'rgba(60,70,90,0.3)', 1);
      // 냄비
      fillRR(c, 12, 4, 18, 11, 4, lg(c, 0, 4, 0, 15, [[0, '#e8edf2'], [1, '#8f99a8']]));
      fillRR(c, 10, 3, 22, 3, 1.5, '#6f7a8a'); circ(c, 21, 2, 2, '#4a5565');
      // 도마 + 채소
      fillRR(c, 36, 9, 22, 7, 2, '#e7c79d');
      circ(c, 42, 11, 2.4, '#e86b58'); circ(c, 47, 12, 2, '#5aa86c'); circ(c, 52, 10, 2.2, '#f2c14e');
      // 접시 스택
      for (let i = 0; i < 3; i++) ell(c, W - 15, 9 - i * 1.6, 8, 2.4, i % 2 ? '#ffffff' : '#f0ebe2');
      c.fillStyle = 'rgba(255,255,255,0.55)'; c.beginPath(); c.ellipse(21, 0, 4, 3, 0, 0, Math.PI * 2); c.fill();
      c.beginPath(); c.ellipse(28, -3, 4.5, 3.2, 0, 0, Math.PI * 2); c.fill();
    } else if (id === 'RES04') {
      // 화구
      artBox(c, 7, 10, W - 14, 30, '#6a707c', 5);
      fillRR(c, 10, 13, W - 20, 13, 3, '#3b3f48');
      circ(c, 18, 19.5, 5.6, '#22252b'); circ(c, 18, 19.5, 3.6, '#3a3e47');
      circ(c, 31, 19.5, 5.6, '#22252b'); circ(c, 31, 19.5, 3.6, '#3a3e47');
      artFlame(c, 18, 20, 4.2, '#f08a3c', '#ffd66b');
      artFlame(c, 15.5, 21, 2.6, '#e86b58', '#ffe08a');
      c.beginPath(); c.arc(31, 19, 5, Math.PI, 0); c.fillStyle = '#b7bfca'; c.fill();
      fillRR(c, 26, 16.5, 10, 2, 1, '#8f99a8');
      circ(c, 15, 34, 2, '#e86b58'); circ(c, 24, 34, 2, '#e8e2d8'); circ(c, 33, 34, 2, '#e8e2d8');
      fillRR(c, 9, 38, W - 18, 3, 1.5, 'rgba(0,0,0,0.25)');
    } else if (id === 'RES05' || id === 'SPA05' || id === 'GYM06') {
      // 냉장고 / 스파라커 / 헬스장라커
      if (id === 'RES05') {
        artBox(c, 11, 4, W - 22, H - 10, col, 6);
        line(c, W / 2 - 8, 12, W / 2 + 8, 12, 'rgba(70,110,140,0.35)', 1.2);
        fillRR(c, W - 17, 15, 3, 16, 1.5, '#5a6b7a');
        fillRR(c, 13, 8, 5, 28, 2, 'rgba(255,255,255,0.35)');
        for (let i = 0; i < 3; i++) line(c, 15, 34 + i * 3, W - 15, 34 + i * 3, 'rgba(60,90,110,0.35)', 1);
        fillRR(c, 14, 14, 8, 9, 1.6, '#fff6c2'); line(c, 16, 17, 20, 17, '#c9583f', 1);
      } else {
        const c2 = id === 'SPA05' ? '#b48a63' : col;
        artBox(c, 11, 4, W - 22, H - 10, c2, 5);
        if (id === 'SPA05') {
          line(c, W / 2, 6, W / 2, H - 8, 'rgba(70,45,25,0.4)', 1.3);
          artKnob(c, W / 2 - 4, 24, 1.8); artKnob(c, W / 2 + 4, 24, 1.8);
          fillRR(c, 14, 9, 7, 4, 1, '#fff6e6'); fillRR(c, W - 21, 9, 7, 4, 1, '#fff6e6');
          for (let i = 0; i < 3; i++) { line(c, 14, 32 + i * 3, 20, 32 + i * 3, 'rgba(60,40,25,0.4)', 1); line(c, W - 20, 32 + i * 3, W - 14, 32 + i * 3, 'rgba(60,40,25,0.4)', 1); }
          circ(c, W / 2 - 4, 38, 1.6, '#d9b05a'); line(c, W / 2 - 4, 38, W / 2 - 4, 33, '#d9b05a', 1.4);
        } else {
          line(c, W / 2, 6, W / 2, H - 8, 'rgba(70,45,25,0.4)', 1.3);
          fillRR(c, 15, 9, 12, 6, 1.5, 'rgba(255,255,255,0.5)'); fillRR(c, W - 27, 9, 12, 6, 1.5, 'rgba(255,255,255,0.5)');
          artKnob(c, W / 2 - 4, 25, 1.8); artKnob(c, W / 2 + 4, 25, 1.8);
          fillRR(c, 15, 33, W - 30, 5, 1.5, 'rgba(60,40,25,0.25)');
        }
      }
    } else if (id === 'RES06') {
      // 뷔페대 (2x1)
      artBox(c, 4, 18, W - 8, 24, col, 6);
      for (let i = 0; i < 3; i++) artPanel(c, 9 + i * ((W - 18) / 3), 23, (W - 18) / 3 - 4, 14, tint(col, 10), 3);
      fillRR(c, 3, 9, W - 6, 10, 4, lg(c, 0, 9, 0, 19, [[0, '#f5f7fa'], [1, '#c3cbd6']]));
      [20, 48, 76].forEach(function (dx) {
        fillRR(c, dx - 10, 10, 20, 3, 1.5, '#8f99a8');
        artDome(c, dx, 10, 8.4, '#d9b05a');
        circ(c, dx, 1, 1.4, '#ffffff');
      });
      c.fillStyle = 'rgba(255,255,255,0.6)';
      c.beginPath(); c.ellipse(11, 0, 4, 3, 0, 0, Math.PI * 2); c.fill();
      c.beginPath(); c.ellipse(40, -3, 4.5, 3, 0, 0, Math.PI * 2); c.fill();
    } else if (id === 'RES07') {
      // 식기선반
      artBox(c, 8, 6, W - 16, H - 12, col, 4);
      fillRR(c, 11, 9, W - 22, 13, 2, 'rgba(60,70,85,0.25)');
      fillRR(c, 11, 26, W - 22, 14, 2, 'rgba(60,70,85,0.25)');
      for (let i = 0; i < 4; i++) { ell(c, 19, 18 - i * 1.6, 6, 2.2, i % 2 ? '#ffffff' : '#efe9de'); ellStroke(c, 19, 18 - i * 1.6, 6, 2.2, 'rgba(140,120,100,0.35)', 0.7); }
      for (let i = 0; i < 4; i++) ell(c, 32, 37 - i * 1.6, 6, 2.2, i % 2 ? '#ffffff' : '#efe9de');
      fillRR(c, 25, 11, 6, 9, 2, '#ffffff'); fillRR(c, 33, 12, 6, 8, 2, '#f0e8da');
    } else if (id === 'RES08') {
      // 메뉴판 (wall)
      fillRR(c, 7, 7, W - 14, 34, 4, lg(c, 0, 7, 0, 41, [[0, tint(col, 26)], [1, tint(col, -26)]]));
      fillRR(c, 10, 10, W - 20, 28, 2.5, '#2f4238');
      c.font = 'bold 7px Jua, sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle';
      c.fillStyle = '#f6ead0'; c.fillText('MENU', cx, 15);
      for (let i = 0; i < 3; i++) { line(c, 13, 20 + i * 5, W - 21, 20 + i * 5, 'rgba(246,234,208,0.55)', 1.3); circ(c, W - 15, 20 + i * 5, 1.2, '#f2c14e'); }
      circ(c, 8.5, 8.5, 1.4, '#d9b05a'); circ(c, W - 8.5, 8.5, 1.4, '#d9b05a'); circ(c, 8.5, 38.5, 1.4, '#d9b05a'); circ(c, W - 8.5, 38.5, 1.4, '#d9b05a');
    } else if (id === 'RES09') {
      // 테라스파라솔 (2x1)
      circ(c, cx, 27, 15, 'rgba(60,40,26,0.16)');
      circ(c, cx, 27, 13, '#fffaf0'); ellStroke(c, cx, 27, 13, 13, 'rgba(150,130,110,0.5)', 1);
      circ(c, cx - 5, 24, 3, '#f0ebe2'); circ(c, cx + 5, 30, 3, '#f0ebe2');
      for (let i = 0; i < 8; i++) {
        const a0 = (Math.PI * 2 / 8) * i, a1 = a0 + Math.PI / 8 + 0.06;
        c.beginPath(); c.moveTo(cx, 24); c.arc(cx, 24, 21, a0, a0 + Math.PI / 4); c.closePath();
        c.fillStyle = i % 2 ? '#f6ead2' : col; c.fill();
      }
      circ(c, cx, 24, 3, '#d9b05a');
      c.strokeStyle = 'rgba(90,60,40,0.4)'; c.lineWidth = 1;
      for (let i = 0; i < 8; i++) { const a = (Math.PI * 2 / 8) * i; c.beginPath(); c.moveTo(cx, 24); c.lineTo(cx + Math.cos(a) * 21, 24 + Math.sin(a) * 21); c.stroke(); }
      ellStroke(c, cx, 24, 21.5, 21.5, 'rgba(160,120,70,0.5)', 1.4);
      line(c, cx, 45, cx, 26, 'rgba(160,120,70,0.55)', 2);
    } else if (id === 'BAR01') {
      // 바카운터 (2x1)
      fillRR(c, 4, 17, W - 8, 26, 6, lg(c, 0, 17, 0, 43, [[0, tint(col, 30)], [0.5, col], [1, tint(col, -34)]]));
      for (let i = 0; i < 5; i++) line(c, 12 + i * ((W - 24) / 4), 21, 12 + i * ((W - 24) / 4), 37, 'rgba(255,255,255,0.12)', 2);
      line(c, 6, 37, W - 6, 37, '#d9b05a', 2.4);
      fillRR(c, 2, 9, W - 4, 11, 4, lg(c, 0, 9, 0, 20, [[0, '#f6e6ca'], [1, '#b9905f']]));
      strokeRR(c, 2.5, 9.5, W - 5, 10, 4, 'rgba(70,45,25,0.35)', 1);
      // 글라스 + 셰이커
      c.beginPath(); c.moveTo(16, 3); c.lineTo(24, 3); c.lineTo(21.5, 10); c.lineTo(18.5, 10); c.closePath(); c.fillStyle = 'rgba(230,246,250,0.85)'; c.fill();
      line(c, 20, 10, 20, 12, 'rgba(150,170,180,0.8)', 1.2); fillRR(c, 17, 11.5, 6, 1.6, 0.8, 'rgba(180,200,210,0.8)');
      fillRR(c, 30, 2, 7, 9, 2.5, lg(c, 0, 2, 0, 11, [[0, '#ffffff'], [1, '#98a3b0']]));
      c.beginPath(); c.moveTo(32, 1); c.lineTo(35, 1); c.lineTo(34, 3.4); c.lineTo(33, 3.4); c.closePath(); c.fillStyle = '#6f7a8a'; c.fill();
      fillRR(c, W - 26, 4, 6, 8, 2, 'rgba(240,176,200,0.85)'); fillRR(c, W - 18, 5, 5, 7, 2, 'rgba(242,196,90,0.85)');
      // 병 장식
      bottleMini(c, W - 39, 2, 5, 9, '#7fae67'); bottleMini(c, W - 33, 3, 4.5, 8, '#c9583f');
    } else if (id === 'BAR02') {
      // 스툴
      ell(c, cx, 42, 11, 3, 'rgba(50,35,25,0.28)');
      line(c, cx - 7, 30, cx - 9, 42, '#8a6545', 2.2); line(c, cx + 7, 30, cx + 9, 42, '#8a6545', 2.2); line(c, cx, 31, cx, 43, '#8a6545', 2);
      ellStroke(c, cx, 36, 8, 2.6, '#b8862b', 1.6);
      ell(c, cx, 22, 14, 10, lg(c, 0, 12, 0, 32, [[0, tint(col, 36)], [1, tint(col, -28)]]));
      ell(c, cx - 3, 19, 7, 4, 'rgba(255,255,255,0.28)');
      ellStroke(c, cx, 22, 14, 10, 'rgba(60,40,26,0.35)', 1);
      ell(c, cx, 27, 13, 4, 'rgba(0,0,0,0.12)');
    } else if (id === 'BAR03') {
      // 술선반 (wall)
      fillRR(c, 6, 8, W - 12, 32, 4, 'rgba(60,40,30,0.30)');
      [20, 34].forEach(function (sy, r) {
        fillRR(c, 5, sy, W - 10, 4, 2, lg(c, 0, sy, 0, sy + 4, [[0, '#e6c79d'], [1, tint(col, -20)]]));
        const bcols = ['#7fae67', '#e8c04a', '#c9583f', '#8a5aa8', '#60a8c9', '#f0a6b5'];
        for (let i = 0; i < 4; i++) bottleMini(c, 10 + i * 8, sy - 11 - (i % 2) * 2, 5, 11 + (i % 2) * 2, bcols[(i + r * 3) % bcols.length]);
      });
      c.strokeStyle = '#b8862b'; c.lineWidth = 1.4; c.beginPath(); c.moveTo(8, 10); c.lineTo(8, 38); c.stroke();
    } else if (id === 'BAR04') {
      // 칵테일스테이션 (2x1)
      fillRR(c, 4, 18, W - 8, 24, 6, lg(c, 0, 18, 0, 42, [[0, tint(col, 30)], [1, tint(col, -32)]]));
      fillRR(c, 3, 10, W - 6, 10, 4, lg(c, 0, 10, 0, 20, [[0, '#fbf0f6'], [1, '#b98aa4']]));
      strokeRR(c, 3.5, 10.5, W - 7, 9, 4, 'rgba(70,40,55,0.35)', 1);
      // 셰이커
      c.beginPath(); c.moveTo(19, 2); c.lineTo(26, 2); c.lineTo(24, 10); c.lineTo(21, 10); c.closePath(); c.fillStyle = lg(c, 19, 0, 26, 0, [[0, '#ffffff'], [1, '#98a3b0']]); c.fill();
      fillRR(c, 21, 0, 3, 2.5, 1, '#7a8592');
      // 칵테일 글라스들
      [[38, 'rgba(255,140,180,0.85)'], [50, 'rgba(120,220,210,0.85)'], [62, 'rgba(255,210,110,0.85)']].forEach(function (g) {
        c.beginPath(); c.moveTo(g[0] - 5.5, 3); c.lineTo(g[0] + 5.5, 3); c.lineTo(g[0] + 1.2, 9.5); c.lineTo(g[0] - 1.2, 9.5); c.closePath(); c.fillStyle = 'rgba(240,250,252,0.6)'; c.fill();
        c.beginPath(); c.moveTo(g[0] - 4, 4); c.lineTo(g[0] + 4, 4); c.lineTo(g[0] + 1, 9); c.lineTo(g[0] - 1, 9); c.closePath(); c.fillStyle = g[1]; c.fill();
        line(c, g[0], 9.5, g[0], 12, 'rgba(170,190,200,0.8)', 1.2);
      });
      // 가니시 접시
      fillRR(c, W - 22, 7, 16, 5, 2.4, '#fffdf7');
      circ(c, W - 18, 9.5, 1.6, '#e86b58'); circ(c, W - 13, 9.5, 1.4, '#5aa86c');
      // 네온 스트립
      fillRR(c, 6, 21, W - 12, 2.4, 1.2, 'rgba(255,120,200,0.85)');
      for (let i = 0; i < 3; i++) { fillRR(c, 10 + i * 24, 27, 16, 9, 2, 'rgba(255,255,255,0.16)'); }
    } else if (id === 'BAR05') {
      // 네온사인 (wall)
      fillRR(c, 6, 7, W - 12, 34, 6, 'rgba(40,24,52,0.88)');
      strokeRR(c, 6, 7, W - 12, 34, 6, 'rgba(255,110,190,0.35)', 1.2);
      c.strokeStyle = 'rgba(255,120,200,0.95)'; c.lineWidth = 2.4;
      // 칵테일 글라스 네온
      c.beginPath(); c.moveTo(cx - 10, 16); c.lineTo(cx + 10, 16); c.lineTo(cx + 1.5, 27); c.lineTo(cx - 1.5, 27); c.closePath(); c.stroke();
      line(c, cx, 27, cx, 34, 'rgba(255,120,200,0.95)', 2.4); line(c, cx - 6, 34, cx + 6, 34, 'rgba(255,120,200,0.95)', 2.4);
      line(c, cx + 1, 13, cx + 7, 9, 'rgba(120,230,240,0.95)', 2);
      c.strokeStyle = 'rgba(120,230,240,0.9)'; c.lineWidth = 2;
      c.beginPath(); c.arc(cx - 11, 22, 3, 0.4, Math.PI * 1.6); c.stroke();
      circ(c, cx + 2, 22, 1.6, 'rgba(255,240,150,0.95)');
    } else if (id === 'BAR06') {
      // 다트판 (wall)
      circ(c, cx, 24, 18, '#2b2522');
      for (let i = 0; i < 16; i++) {
        const a0 = (Math.PI * 2 / 16) * i, a1 = a0 + Math.PI / 16 + 0.02;
        c.beginPath(); c.moveTo(cx, 24); c.arc(cx, 24, 16.5, a0, a1); c.closePath();
        c.fillStyle = i % 2 ? '#f3e6cc' : '#c9583f'; c.fill();
      }
      circ(c, cx, 24, 10, '#2b2522'); circ(c, cx, 24, 9, '#f3e6cc');
      circ(c, cx, 24, 5.4, '#c9583f'); circ(c, cx, 24, 3.6, '#f3e6cc'); circ(c, cx, 24, 1.8, '#e86b58');
      ellStroke(c, cx, 24, 16.5, 16.5, '#8a6545', 2);
      // 다트 3개
      [[cx + 3, 21], [cx - 4, 26], [cx + 6, 28]].forEach(function (d) {
        line(c, d[0], d[1], d[0] + 4, d[1] - 4, '#3a2a20', 1.4);
        c.fillStyle = '#d9b05a'; c.beginPath(); c.moveTo(d[0] + 4, d[1] - 4); c.lineTo(d[0] + 7, d[1] - 7); c.lineTo(d[0] + 7, d[1] - 3); c.closePath(); c.fill();
      });
    } else if (id === 'BAR07') {
      // 소파부스 (2x2)
      const vc = col;
      fillRR(c, 4, 6, W - 8, 18, 7, lg(c, 0, 6, 0, 24, [[0, tint(vc, 34)], [1, tint(vc, -14)]]));
      fillRR(c, 4, 24, 14, H - 28, 6, lg(c, 0, 24, 0, H - 4, [[0, tint(vc, 22)], [1, tint(vc, -26)]]));
      fillRR(c, W - 18, 24, 14, H - 28, 6, lg(c, 0, 24, 0, H - 4, [[0, tint(vc, 22)], [1, tint(vc, -26)]]));
      fillRR(c, 18, 22, W - 36, 14, 5, lg(c, 0, 22, 0, 36, [[0, tint(vc, 16)], [1, tint(vc, -22)]]));
      line(c, W / 2, 23, W / 2, 35, 'rgba(50,30,45,0.3)', 1.2);
      // 테이블
      circ(c, cx, H - 22, 15, 'rgba(40,25,35,0.25)');
      circ(c, cx, H - 24, 14, lg(c, 0, H - 38, 0, H - 10, [[0, '#f6e6ca'], [1, '#a5774c']]));
      circ(c, cx - 4, H - 27, 3, 'rgba(240,246,250,0.85)'); circ(c, cx + 4, H - 22, 3, 'rgba(255,200,220,0.85)');
      for (let i = 0; i < 3; i++) { artKnob(c, 22 + i * ((W - 44) / 2), 13, 1.8, tint(vc, -44)); }
    } else if (id === 'BAR08') {
      // 무대 (2x2)
      fillRR(c, 4, 12, W - 8, H - 16, 8, lg(c, 0, 12, 0, H - 4, [[0, '#6a4a8a'], [0.4, '#4a3270'], [1, '#2f2148']]));
      strokeRR(c, 4.5, 12.5, W - 9, H - 17, 8, 'rgba(30,15,45,0.5)', 1);
      // 커튼
      for (let i = 0; i < 6; i++) fillRR(c, 8 + i * ((W - 16) / 6), 8, (W - 16) / 6 - 2, 12, 4, i % 2 ? '#7a4aa8' : '#8a58b8');
      // 스포트라이트
      [22, cx, W - 22].forEach(function (lx, i) {
        circ(c, lx, 30, 5, 'rgba(255,230,160,0.28)');
        circ(c, lx, 30, 2.6, i === 1 ? '#ffe08a' : (i === 0 ? '#ffb3d9' : '#b8e0ff'));
      });
      // 마이크 스탠드
      line(c, cx, 44, cx, 66, '#d9d3e8', 2.2);
      circ(c, cx, 43, 4, '#e8e2f0'); line(c, cx, 66, cx - 12, 76, '#d9d3e8', 2); line(c, cx, 66, cx + 12, 76, '#d9d3e8', 2);
      // 스피커
      artBox(c, 8, 62, 18, 24, '#2b2238', 4); circ(c, 17, 70, 4.6, '#4a3f5e'); circ(c, 17, 80, 4, '#4a3f5e');
      artBox(c, W - 26, 62, 18, 24, '#2b2238', 4); circ(c, W - 17, 70, 4.6, '#4a3f5e'); circ(c, W - 17, 80, 4, '#4a3f5e');
    } else if (id === 'SPA01') {
      // 마사지베드 (1x2)
      artBox(c, 12, 10, W - 24, H - 22, '#7fc1c9', 10);
      fillRR(c, 15, 13, W - 30, H - 28, 8, lg(c, 0, 13, 0, H - 15, [[0, '#ffffff'], [0.4, '#f2fafb'], [1, '#cfeaee']]));
      ell(c, 24, 24, 7, 5, '#e7d9c6'); ell(c, 24, 24, 4.4, 3, '#c9b79f');
      fillRR(c, 15, 46, W - 30, 9, 4, '#ffffff');
      fillRR(c, 15, 49, W - 30, 2, 1, '#dfe8ea');
      fillRR(c, 14, 64, W - 28, 14, 4, lg(c, 0, 64, 0, 78, [[0, tint(col, 30)], [1, tint(col, -22)]]));
      line(c, 24, 72, W - 24, 72, 'rgba(255,255,255,0.5)', 1.2);
      circ(c, 24, 86, 4.5, '#f0a6b5'); circ(c, 24, 86, 1.6, '#f2c14e');
      fillRR(c, 10, 88, 8, 4, 2, '#8a6545'); fillRR(c, W - 18, 88, 8, 4, 2, '#8a6545');
    } else if (id === 'SPA02') {
      // 족욕탕 (2x1)
      fillRR(c, 8, 12, W - 16, 32, 12, lg(c, 0, 12, 0, 44, [[0, '#d9b382'], [0.5, '#b9875a'], [1, '#8a5d3a']]));
      fillRR(c, 13, 15, W - 26, 24, 10, lg(c, 0, 15, 0, 39, [[0, '#c9f0f7'], [0.5, '#7fcbe6'], [1, '#4aa3cc']]));
      c.strokeStyle = 'rgba(255,255,255,0.65)'; c.lineWidth = 1.4;
      for (let i = 0; i < 2; i++) { c.beginPath(); c.moveTo(22 + i * 22, 22); c.quadraticCurveTo(34 + i * 20, 18, 46 + i * 18, 23); c.stroke(); }
      circ(c, 30, 31, 2, 'rgba(255,255,255,0.6)'); circ(c, 54, 28, 1.6, 'rgba(255,255,255,0.55)');
      fillRR(c, 8, 12, W - 16, 4, 2, 'rgba(255,235,205,0.55)');
      // 국자
      line(c, W - 24, 10, W - 12, 18, '#c9a06a', 2);
      ell(c, W - 25, 9, 4, 2.4, '#e7c79d');
      // 스팀
      c.fillStyle = 'rgba(255,255,255,0.55)'; c.beginPath(); c.ellipse(24, 9, 4, 3, 0, 0, Math.PI * 2); c.fill(); c.beginPath(); c.ellipse(40, 6, 5, 3.4, 0, 0, Math.PI * 2); c.fill();
    } else if (id === 'SPA03') {
      // 사우나부스 (2x2)
      artBox(c, 6, 8, W - 12, H - 16, col, 10);
      fillRR(c, 12, 14, W - 24, H - 28, 6, 'rgba(80,45,22,0.55)');
      for (let i = 0; i < 7; i++) fillRR(c, 15, 18 + i * ((H - 36) / 7), W - 30, 5.5, 2.5, lg(c, 0, 18 + i * 4, 0, 24 + i * 4, [[0, tint(col, 36)], [1, tint(col, -20)]]));
      fillRR(c, 16, 17, W - 32, 5, 2, 'rgba(255,225,175,0.55)');
      circ(c, W / 2 - 16, H - 22, 6, '#4a4f58'); circ(c, W / 2 - 5, H - 20, 5, '#5a5f68'); circ(c, W / 2 + 7, H - 22, 5.5, '#4a4f58');
      artFlame(c, W / 2 - 5, H - 24, 4, '#f08a3c', '#ffe08a');
      c.strokeStyle = 'rgba(255,255,255,0.5)'; c.lineWidth = 1.6;
      c.beginPath(); c.moveTo(22, 16); c.quadraticCurveTo(16, 8, 24, 2); c.stroke();
      c.beginPath(); c.moveTo(W - 22, 16); c.quadraticCurveTo(W - 30, 7, W - 20, 0); c.stroke();
      line(c, 10, 12, W - 10, 12, 'rgba(255,230,180,0.55)', 2);
    } else if (id === 'SPA04') {
      // 샤워부스
      fillRR(c, 8, 6, W - 16, H - 12, 5, 'rgba(190,230,240,0.45)');
      strokeRR(c, 8, 6, W - 16, H - 12, 5, 'rgba(90,130,145,0.7)', 1.8);
      fillRR(c, W / 2 - 1, 8, 2, H - 18, 1, 'rgba(90,130,145,0.45)');
      fillRR(c, cx - 8, 11, 16, 4, 2, '#98a3b0');
      for (let i = 0; i < 3; i++) { line(c, cx - 6 + i * 6, 16, cx - 8 + i * 8, 24, 'rgba(120,200,230,0.8)', 1.2); circ(c, cx - 8 + i * 8, 26 + (i % 2) * 3, 1.2, 'rgba(120,200,230,0.85)'); }
      fillRR(c, 11, H - 14, W - 22, 6, 3, '#c9d4da');
      fillRR(c, 9, 8, 5, 22, 2, 'rgba(255,255,255,0.55)');
    } else if (id === 'SPA07') {
      // 휴식체어
      fillRR(c, 10, 34, W - 20, 7, 3, '#8a6545');
      artBox(c, W - 26, 10, 18, 30, col, 8);
      artBox(c, 8, 20, 22, 16, col, 7);
      fillRR(c, 11, 23, 12, 9, 4, 'rgba(255,255,255,0.4)');
      fillRR(c, W - 23, 13, 8, 10, 4, 'rgba(255,255,255,0.32)');
      fillRR(c, 12, 12, 8, 7, 3, '#ffffff');
    } else if (id === 'SPA08') {
      // 수건선반 (wall)
      fillRR(c, 5, 10, W - 10, 28, 4, lg(c, 0, 10, 0, 38, [[0, tint(col, 22)], [1, tint(col, -20)]]));
      [22, 34].forEach(function (sy, r) {
        fillRR(c, 7, sy, W - 14, 3.4, 1.6, '#b8862b');
        for (let i = 0; i < 3; i++) {
          fillRR(c, 11 + i * 10, sy - 9, 8, 9, 3, '#ffffff');
          ellStroke(c, 15 + i * 10, sy - 5, 2.6, 2.6, 'rgba(170,150,130,0.55)', 0.8);
        }
      });
    } else if (id === 'GYM01') {
      // 러닝머신 (1x2)
      artBox(c, 13, 20, W - 26, H - 26, '#4a5565', 7);
      fillRR(c, 17, 26, W - 34, H - 40, 4, lg(c, 0, 26, 0, H - 14, [[0, '#2b303a'], [0.5, '#3a414e'], [1, '#2b303a']]));
      for (let i = 0; i < 5; i++) line(c, 19, 34 + i * 10, W - 19, 34 + i * 10, 'rgba(255,255,255,0.10)', 2);
      artBox(c, 10, 4, W - 20, 14, '#5a6575', 4);
      fillRR(c, 14, 6, W - 28, 8, 2, lg(c, 0, 6, 0, 14, [[0, '#9fd0e8'], [1, '#4a86b0']]));
      c.strokeStyle = '#8a95a5'; c.lineWidth = 2.4;
      c.beginPath(); c.moveTo(10, 18); c.lineTo(6, 26); c.stroke(); c.beginPath(); c.moveTo(W - 10, 18); c.lineTo(W - 6, 26); c.stroke();
      fillRR(c, 8, 34, 4, 16, 2, '#8a95a5'); fillRR(c, W - 12, 34, 4, 16, 2, '#8a95a5');
    } else if (id === 'GYM02') {
      // 사이클
      artShadow(c, W, H, 0.4, 0.12);
      line(c, 10, 40, W - 10, 40, '#5a6575', 3);
      circ(c, 16, 32, 9, '#3a414e'); circ(c, 16, 32, 5.5, '#8a95a5'); circ(c, 16, 32, 2, '#3a414e');
      line(c, 16, 32, 28, 20, col, 3.4); line(c, 28, 20, 30, 40, col, 3.4); line(c, 26, 18, 26, 12, '#5a6575', 2.4);
      fillRR(c, 18, 8, 18, 3.4, 1.7, '#5a6575');
      fillRR(c, 32, 14, 13, 6, 3, '#2b303a');
      circ(c, 30, 10, 2, '#e86b58');
    } else if (id === 'GYM03') {
      // 웨이트랙 (2x1)
      line(c, 8, 6, 8, 42, '#5a6575', 3); line(c, W - 8, 6, W - 8, 42, '#5a6575', 3);
      line(c, 8, 40, W - 8, 40, '#5a6575', 3);
      line(c, 8, 20, W - 8, 20, '#b7bfca', 3);
      circ(c, 12, 20, 9, lg(c, 0, 11, 0, 29, [[0, '#6f7a8a'], [1, '#3b4452']])); circ(c, 12, 20, 3, '#2b303a');
      circ(c, W - 12, 20, 9, lg(c, 0, 11, 0, 29, [[0, '#6f7a8a'], [1, '#3b4452']])); circ(c, W - 12, 20, 3, '#2b303a');
      fillRR(c, 22, 15, 6, 10, 2, '#d9b05a'); fillRR(c, 32, 15, 6, 10, 2, '#d9b05a');
      for (let i = 0; i < 3; i++) { fillRR(c, 20 + i * 18, 33, 13, 5, 2.5, '#3b4452'); circ(c, 22 + i * 18, 35.5, 3.4, '#6f7a8a'); circ(c, 30 + i * 18, 35.5, 3.4, '#6f7a8a'); }
    } else if (id === 'GYM04') {
      // 요가매트 (1x2)
      fillRR(c, 13, 12, W - 26, H - 22, 6, lg(c, 0, 12, 0, H - 10, [[0, tint(col, 26)], [1, tint(col, -24)]]));
      ellStroke(c, 24, H - 13, 10, 3.4, 'rgba(60,90,70,0.35)', 1.2);
      line(c, 24, 16, 24, H - 16, 'rgba(255,255,255,0.35)', 1.4);
      circ(c, 24, 12, 9.5, tint(col, -26));
      ellStroke(c, 24, 12, 6.5, 6.5, 'rgba(255,255,255,0.5)', 1);
      ellStroke(c, 24, 12, 3, 3, 'rgba(255,255,255,0.5)', 1);
      fillRR(c, 6, 40, 8, 8, 2, '#e7c27a');
    } else if (id === 'GYM05') {
      // 거울벽 (2x1 wall)
      fillRR(c, 5, 8, W - 10, 32, 4, '#8a95a5');
      fillRR(c, 8, 11, W / 2 - 10, 26, 2.5, lg(c, 8, 11, 8 + W / 2, 37, [[0, '#f4fbff'], [0.5, '#cfe6f0'], [1, '#a9cfdf']]));
      fillRR(c, W / 2 + 2, 11, W / 2 - 10, 26, 2.5, lg(c, W / 2 + 2, 11, W, 37, [[0, '#f4fbff'], [0.5, '#cfe6f0'], [1, '#a9cfdf']]));
      c.strokeStyle = 'rgba(255,255,255,0.85)'; c.lineWidth = 1.6;
      c.beginPath(); c.moveTo(18, 34); c.lineTo(30, 13); c.stroke();
      c.beginPath(); c.moveTo(W / 2 + 12, 34); c.lineTo(W / 2 + 24, 13); c.stroke();
      circ(c, W / 2, 10, 1.6, '#d9b05a');
    } else if (id === 'GYM07') {
      // 음수대
      artBox(c, 17, 22, W - 34, H - 26, '#7fb8d9', 5);
      fillRR(c, 10, 16, W - 20, 8, 4, '#e8eef2');
      fillRR(c, 14, 17.5, W - 28, 4, 2, '#5ab0d9');
      c.strokeStyle = 'rgba(120,200,235,0.9)'; c.lineWidth = 1.6;
      c.beginPath(); c.moveTo(cx, 16); c.quadraticCurveTo(cx + 2, 8, cx + 7, 9); c.stroke();
      circ(c, cx + 7, 11, 1.2, 'rgba(120,200,235,0.9)'); circ(c, cx + 8, 15, 1, 'rgba(120,200,235,0.8)');
      fillRR(c, 19, 28, W - 38, 3, 1.5, 'rgba(255,255,255,0.5)');
    } else if (id === 'GYM08') {
      // 스트레칭바 (2x1 wall)
      fillRR(c, 6, 8, 6, 32, 3, '#c9a37b'); fillRR(c, W - 12, 8, 6, 32, 3, '#c9a37b');
      [14, 22, 30].forEach(function (by) { fillRR(c, 10, by, W - 20, 3.6, 1.8, lg(c, 0, by, 0, by + 3.6, [[0, tint(col, 30)], [1, tint(col, -24)]])); });
      circ(c, 9, 10, 1.4, '#8a6545'); circ(c, W - 9, 10, 1.4, '#8a6545');
    } else if (id === 'COM01') {
      // 엘리베이터 (2x2)
      fillRR(c, 4, 8, W - 8, H - 12, 8, lg(c, 0, 8, 0, H - 4, [[0, '#b7bcc9'], [0.5, '#8a90a3'], [1, '#5f6678']]));
      fillRR(c, 10, 20, W - 20, H - 28, 4, 'rgba(30,35,48,0.75)');
      fillRR(c, 100 - 46, 22, 43, H - 32, 3, lg(c, 0, 22, 0, H - 10, [[0, '#e6ecf2'], [0.5, '#b4c0cf'], [1, '#7f8da0']]));
      fillRR(c, 3 + 46, 22, 43, H - 32, 3, lg(c, 0, 22, 0, H - 10, [[0, '#e6ecf2'], [0.5, '#b4c0cf'], [1, '#7f8da0']]));
      line(c, W / 2, 22, W / 2, H - 10, 'rgba(40,48,64,0.8)', 2);
      fillRR(c, 27, 2, W - 54, 12, 4, '#2b3140');
      c.font = 'bold 8px Pretendard, sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle';
      c.fillStyle = '#ffd66b'; c.fillText('▲ 2F', W / 2, 8.5);
      fillRR(c, W - 10, 34, 7, 16, 3, '#2b3140'); circ(c, W - 6.5, 39, 1.6, '#7fd0a0'); circ(c, W - 6.5, 45, 1.6, '#e86b58');
      fillRR(c, 6, 26, 4, 34, 2, 'rgba(255,255,255,0.35)');
    } else if (id === 'COM02') {
      // 계단
      for (let i = 0; i < 4; i++) {
        const sy = 12 + i * 8;
        fillRR(c, 8 + i * 2, sy, W - 16 - i * 4, 9, 2, lg(c, 0, sy, 0, sy + 9, [[0, tint(col, 34)], [1, tint(col, -22)]]));
        line(c, 10 + i * 2, sy + 1.2, W - 10 - i * 2, sy + 1.2, 'rgba(255,255,255,0.5)', 1.2);
      }
      c.strokeStyle = '#b8862b'; c.lineWidth = 2.2;
      c.beginPath(); c.moveTo(11, 36); c.lineTo(11, 15); c.stroke(); c.beginPath(); c.moveTo(11, 15); c.lineTo(W - 12, 11); c.stroke();
    } else if (id === 'COM03') {
      // 자동문 (wall)
      fillRR(c, 5, 6, W - 10, 36, 4, '#8a90a3');
      fillRR(c, 8, 9, W / 2 - 9, 30, 2, 'rgba(200,232,244,0.62)');
      fillRR(c, W / 2 + 1, 9, W / 2 - 9, 30, 2, 'rgba(200,232,244,0.62)');
      line(c, W / 2, 9, W / 2, 39, 'rgba(90,110,130,0.8)', 1.6);
      fillRR(c, 8, 9, 4, 30, 2, 'rgba(255,255,255,0.5)');
      fillRR(c, cx - 8, 2, 16, 5, 2.5, '#2b3140'); circ(c, cx + 4, 4.5, 1.3, '#7fd0a0');
      c.strokeStyle = '#2e8f72'; c.lineWidth = 1.6;
      c.beginPath(); c.moveTo(cx - 5, 24); c.lineTo(cx - 11, 24); c.stroke(); c.beginPath(); c.moveTo(cx + 5, 24); c.lineTo(cx + 11, 24); c.stroke();
    } else if (id === 'COM04') {
      // 자판기
      artBox(c, 9, 4, W - 18, H - 10, col, 6);
      fillRR(c, 12, 8, W - 24, 20, 3, lg(c, 0, 8, 0, 28, [[0, '#fffdf0'], [1, '#e8f2f6']]));
      const cans = ['#e86b58', '#f2c14e', '#5aa86c', '#5a94c9', '#c07fd0', '#f08a3c'];
      for (let r = 0; r < 2; r++) for (let i = 0; i < 4; i++) {
        fillRR(c, 14.5 + i * 6.4, 10 + r * 9, 4.4, 7, 1.5, cans[(i + r * 2) % cans.length]);
      }
      fillRR(c, 13, 31, W - 26, 6, 1.5, 'rgba(0,0,0,0.25)');
      circ(c, 17, 34, 1.4, '#ffd66b'); circ(c, 22, 34, 1.4, '#ffd66b'); circ(c, 27, 34, 1.4, '#ffd66b');
      fillRR(c, W - 20, 31, 6, 2.4, 1, '#3a2a20'); fillRR(c, W - 20, 35, 6, 2.4, 1, '#3a2a20');
    } else if (id === 'COM05') {
      // ATM
      artBox(c, 9, 4, W - 18, H - 10, col, 6);
      fillRR(c, 12, 7, W - 24, 14, 2.5, lg(c, 0, 7, 0, 21, [[0, '#bfe8f0'], [1, '#3f88b0']]));
      line(c, 15, 12, W - 17, 12, 'rgba(255,255,255,0.8)', 1.3); line(c, 15, 16, W - 22, 16, 'rgba(255,255,255,0.6)', 1.1);
      for (let r = 0; r < 2; r++) for (let i = 0; i < 3; i++) fillRR(c, 13 + i * 6, 24 + r * 4.4, 4.4, 3, 1, '#dfe6ea');
      fillRR(c, 33, 24, 7, 7, 1.5, '#2b3140'); line(c, 34, 27.5, 39, 27.5, '#ffd66b', 1);
      fillRR(c, 13, 35, W - 26, 3, 1, 'rgba(0,0,0,0.3)');
    } else if (id === 'COM06') {
      // 안내로봇
      ell(c, cx, 42, 14, 4, 'rgba(40,30,20,0.25)');
      fillRR(c, 12, 32, W - 24, 8, 4, '#6f7a8a'); circ(c, 16, 40, 3, '#4a5565'); circ(c, W - 16, 40, 3, '#4a5565');
      artBox(c, 11, 12, W - 22, 24, col, 10);
      fillRR(c, 15, 16, W - 30, 11, 5, '#2b3140');
      circ(c, 20, 21.5, 2.2, '#7fe0ff'); circ(c, 28, 21.5, 2.2, '#7fe0ff');
      circ(c, 20, 21.5, 1, '#ffffff'); circ(c, 28, 21.5, 1, '#ffffff');
      c.strokeStyle = '#2b3140'; c.lineWidth = 1.4; c.beginPath(); c.arc(cx, 26, 3, 0.2, Math.PI - 0.2); c.stroke();
      line(c, cx, 12, cx, 6, '#8a95a5', 2); circ(c, cx, 5, 2.6, '#ffd66b');
      fillRR(c, 9, 28, 4, 8, 2, '#8a95a5'); fillRR(c, W - 13, 28, 4, 8, 2, '#8a95a5');
      fillRR(c, cx - 7, 9, 14, 3, 1.5, '#b8e8ff');
    } else {
      // fallback
      artBox(c, 7, 10, W - 14, H - 20, col, 9);
      c.font = 'bold ' + Math.round(Math.min(22, Math.min(W, H) * 0.42)) + 'px serif';
      c.textAlign = 'center'; c.textBaseline = 'middle';
      c.fillText(def.emoji, W / 2, H / 2 - 1);
    }
  }

  function drawItemArt(c, def, W, H, rot) {
    const t = def.tier || 1;
    const id = def.id;
    try {
      if (def.categoryId === 'bed') artBed(c, def, W, H, t, id);
      else if (def.categoryId === 'room') artRoom(c, def, W, H, t, id);
      else artZone(c, def, W, H, t, id);
    } catch (e) {
      fillRR(c, 6, 8, W - 12, H - 14, 8, def.color || '#d9b382');
    }
  }

  const SPR = { cache: new Map() };
  function getItemSprite(def, rot) {
    const key = def.id + ':' + rot;
    if (SPR.cache.has(key)) return SPR.cache.get(key);
    const sz = sizeOf(def, rot);
    const W = sz.w * TILE, H = sz.h * TILE;
    const cw = W + ART_PAD_SIDE * 2, ch = H + ART_PAD_TOP + ART_PAD_BOTTOM;
    const rec = { canvas: null, W: cw, H: ch };
    const cv = mkCanvas(cw * ART_SCALE, ch * ART_SCALE);
    if (cv && typeof cv.getContext === 'function') {
      let c = null;
      try { c = cv.getContext('2d'); } catch (e) { c = null; }
      if (c && typeof c.setTransform === 'function') {
        try {
          c.setTransform(ART_SCALE, 0, 0, ART_SCALE, 0, 0);
          c.translate(ART_PAD_SIDE, ART_PAD_TOP);
          drawItemArt(c, def, W, H, rot);
          rec.canvas = cv;
        } catch (e) { rec.canvas = null; }
      }
    }
    if (SPR.cache.size > 280) SPR.cache.clear();
    SPR.cache.set(key, rec);
    return rec;
  }
