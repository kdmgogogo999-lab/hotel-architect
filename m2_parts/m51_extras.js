
  /* ==================================================================
   * M5.1 — 튜토리얼 설치 감상 타임(설치 임팩트) · 빈 테이블 실시간 서빙 루프 ·
   *        54종 접시 세팅 요리 메뉴판 · 주방 미니 대시보드 · 자동 식자재 예산
   *   · 신규 저장값은 전부 별도 경량 키 ha_m51_week / ha_m51_budget / ha_m51_state
   *     (기존 호텔 저장값 오염 0)
   *   · 아틀라스/WebP 무수정 — 테이블보·접시·임팩트는 Canvas 2D / 경량 CSS
   * ================================================================== */
  (function () {
    'use strict';
    if (typeof window === 'undefined' || typeof document === 'undefined') return;
    if (typeof G === 'undefined' && typeof window.__HA === 'undefined') return;

    /* ---------------- 0) 저장 키 (ha_m51_* 분리) ---------------- */
    var K_WEEK = 'ha_m51_week';
    var K_BUDGET = 'ha_m51_budget';
    var K_STATE = 'ha_m51_state';
    var M51_KEYS = [K_WEEK, K_BUDGET, K_STATE];

    function m51LsGet(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
    function m51LsSet(k, v) { try { localStorage.setItem(k, v); return true; } catch (e) { return false; } }
    function m51JsonRead(k, def) { try { var raw = m51LsGet(k); if (!raw) return def; var o = JSON.parse(raw); return (o && typeof o === 'object') ? o : def; } catch (e) { return def; } }
    function m51JsonWrite(k, o) { return m51LsSet(k, JSON.stringify(o)); }
    function m51Ms() { try { return (typeof performance !== 'undefined' && performance.now) ? performance.now() : Date.now(); } catch (e) { return Date.now(); } }

    /* ---------------- 0-2) M6.1.2 — 주문 영속화 · 멱등성 저장소 (G.m51, 세이브에 저장) ----------------
     *   paidOrderIds[orderId]     : 이미 결제한 주문(재결제 0)
     *   deductedOrderIds[orderId] : 이미 식자재(재고)를 차감한 주문(이중 차감 0)
     *   rewardedZones[fac:key]    : 시설 최초 완공 보상 1회 마커(층 왕복 재보상 0)
     *   stockBuyDay[day]          : M6.1.3 — 어느 층에서 날짜가 바뀌어도 식자재 일일 구매는 날짜당 1회 */
    function m51Store() {
      if (typeof G === 'undefined' || !G) return null;
      if (!G.m51 || typeof G.m51 !== 'object') G.m51 = {};
      var s = G.m51;
      if (!s.paidOrderIds || typeof s.paidOrderIds !== 'object') s.paidOrderIds = {};
      if (!s.deductedOrderIds || typeof s.deductedOrderIds !== 'object') s.deductedOrderIds = {};
      if (!s.rewardedZones || typeof s.rewardedZones !== 'object') s.rewardedZones = {};
      if (!s.stockBuyDay || typeof s.stockBuyDay !== 'object') s.stockBuyDay = {};
      return s;
    }
    function m51PaidMarked(orderId) { var s = m51Store(); return !!(s && orderId && s.paidOrderIds[orderId]); }
    function m51DeductMarked(orderId) { var s = m51Store(); return !!(s && orderId && s.deductedOrderIds[orderId]); }
    /* M6.1.3 [뮤즈 #489 P1 ②] — paidOrderIds/deductedOrderIds 상한(400건) · 오래된 것부터 정리 · 진행 중 주문 ID는 항상 보존 */
    var M51_ORDER_MARK_CAP = 400;
    function m51ActiveOrderIds() {
      var out = {};
      try {
        if (typeof G !== 'undefined' && G && G.guests) {
          for (var i = 0; i < G.guests.length; i++) {
            var g = G.guests[i], o = g && g.m51;
            if (o && o.orderId) out[String(o.orderId)] = 1;
          }
        }
      } catch (e) {}
      return out;
    }
    function m51CapMarkMap(map, keep, cap) {
      if (!map || typeof map !== 'object') return 0;
      var keys = Object.keys(map);
      cap = Math.max(1, cap | 0);
      if (keys.length <= cap) return 0;
      var protectedIds = {};
      var k;
      for (k in keep) if (Object.prototype.hasOwnProperty.call(keep, k)) protectedIds[String(k)] = 1;
      var active = m51ActiveOrderIds();
      for (k in active) if (Object.prototype.hasOwnProperty.call(active, k)) protectedIds[String(k)] = 1;
      /* 오래된 것부터: day → at → 같은 시각이면 키 순서(FIFO) */
      var order = keys.slice();
      var pos = {};
      for (var pi = 0; pi < keys.length; pi++) pos[keys[pi]] = pi;
      order.sort(function (a, b) {
        var ma = map[a] || {}, mb = map[b] || {};
        var da = Number(ma.day) || 0, db = Number(mb.day) || 0;
        if (da !== db) return da - db;
        var aa = Number(ma.at) || 0, ab = Number(mb.at) || 0;
        if (aa !== ab) return aa - ab;
        return (pos[a] || 0) - (pos[b] || 0);
      });
      var dropNeed = keys.length - cap, removed = 0;
      for (var i = 0; i < order.length && removed < dropNeed; i++) {
        var key = order[i];
        if (protectedIds[key]) continue;   /* 진행 중 주문 ID 보존 */
        if (Object.prototype.hasOwnProperty.call(map, key)) { delete map[key]; removed++; }
      }
      return removed;
    }
    function m51CapMarks(keep) {
      var s = m51Store(); if (!s) return { paid: 0, deducted: 0 };
      var paid = m51CapMarkMap(s.paidOrderIds, keep, M51_ORDER_MARK_CAP);
      var ded = m51CapMarkMap(s.deductedOrderIds, keep, M51_ORDER_MARK_CAP);
      if (paid || ded) m51Stat612('marksPruned', { paid: paid, deducted: ded });
      return { paid: paid, deducted: ded };
    }
    function m51MarkPaid(orderId, g, fee) {
      var s = m51Store(); if (!s || !orderId) return;
      s.paidOrderIds[orderId] = { gid: g ? g.id : null, fee: fee || 0, day: (G && G.day) || 1, at: Math.round(((G && G.gameTime) || 0) * 100) / 100 };
      if (Object.keys(s.paidOrderIds).length > M51_ORDER_MARK_CAP) m51CapMarks();
    }
    function m51MarkDeducted(orderId, g, dishId) {
      var s = m51Store(); if (!s || !orderId) return;
      s.deductedOrderIds[orderId] = { gid: g ? g.id : null, dishId: dishId || null, day: (G && G.day) || 1, at: Math.round(((G && G.gameTime) || 0) * 100) / 100 };
      if (Object.keys(s.deductedOrderIds).length > M51_ORDER_MARK_CAP) m51CapMarks();
    }
    function m51Stat612(k, extra) { try { if (typeof window !== 'undefined' && window.__HA_M612__ && typeof window.__HA_M612__.bump === 'function') window.__HA_M612__.bump(k, extra); } catch (e) {} }

    /* ---------------- 1) 54종 요리 메뉴판 (6카테고리 × 9종) ----------------
     *  요리사 요리 스탯 해금: 1★(1~29) 12 · 2★(30~49) 12 · 3★(50~69) 12 · 4★(70~84) 9 · 5★(85+) 9 */
    var M51_CATS = [
      { key: 'brunch', name: '조식/브런치', emoji: '🍳' },
      { key: 'korean', name: '한식/덮밥', emoji: '🍚' },
      { key: 'pasta', name: '파스타/양식', emoji: '🍝' },
      { key: 'grill', name: '그릴/스테이크', emoji: '🥩' },
      { key: 'soup', name: '샐러드/수프', emoji: '🥗' },
      { key: 'dessert', name: '디저트/음료', emoji: '🍰' }
    ];
    var M51_STAR_MIN = [1, 30, 50, 70, 85];      // ★1..5 최소 요리 스탯
    var M51_STAR_PRICE = [18, 25, 33, 44, 60];   // ★별 기본 단가
    /* [id, cat, name, star, form, c1(메인), c2(포인트), c3(가니시)] */
    var M51_RAW = [
      ['d01', 0, '토스트', 1, 'bread', '#e8b56a', '#fff1c9', '#8bc34a'],
      ['d02', 0, '오믈렛', 1, 'plate', '#ffd45e', '#fff2b0', '#6cc06b'],
      ['d03', 0, '미니팬케이크', 2, 'cake', '#f2c879', '#a86a3c', '#ff9db5'],
      ['d04', 0, '클럽샌드위치', 2, 'bread', '#f5deb0', '#7cc47a', '#e88b6a'],
      ['d05', 0, '프렌치토스트', 3, 'bread', '#e9b45f', '#fff3d1', '#c85a72'],
      ['d06', 0, '에그베네딕트', 3, 'plate', '#ffcf5c', '#f5a3a3', '#ffe9a8'],
      ['d07', 0, '트러플스크램블', 4, 'plate', '#ffe27a', '#6b4a3a', '#f2c14e'],
      ['d08', 0, '골든와플스택', 5, 'cake', '#f2c34e', '#fff1c9', '#e05a6a'],
      ['d09', 0, '캐비어 카나페', 5, 'bread', '#f7d774', '#3a3a4a', '#f28fb0'],

      ['d10', 1, '김치볶음밥', 1, 'plate', '#e8573a', '#ffe4a8', '#5a9a4a'],
      ['d11', 1, '떡국', 1, 'bowl', '#fff4dc', '#f2c14e', '#7cc06b'],
      ['d12', 1, '돌솥비빔밥', 2, 'bowl', '#c9773a', '#e8573a', '#6cc06b'],
      ['d13', 1, '수제돈까스', 2, 'plate', '#d99a52', '#f2c14e', '#7a4f2e'],
      ['d14', 1, '갈비덮밥', 3, 'plate', '#8a4a2e', '#e8b04e', '#6aa85a'],
      ['d15', 1, '제육쌈밥', 3, 'plate', '#d96a3a', '#7cc06b', '#ffe9c0'],
      ['d16', 1, '한우불고기덮밥', 4, 'plate', '#9a5a3a', '#f2c14e', '#ffe6b8'],
      ['d17', 1, '한우갈비찜정식', 5, 'steak', '#7a3f2a', '#f2c14e', '#e8573a'],
      ['d18', 1, '궁중한상차림', 5, 'tower', '#f2c14e', '#e8573a', '#7cc06b'],

      ['d19', 2, '토마토스파게티', 1, 'bowl', '#e8573a', '#ffe9a8', '#6cc06b'],
      ['d20', 2, '버터리조또', 1, 'plate', '#fff1c4', '#f2c14e', '#7cc06b'],
      ['d21', 2, '크림파스타', 2, 'bowl', '#fff3d6', '#f2c879', '#8a6a4a'],
      ['d22', 2, '연어포케', 2, 'bowl', '#ff8a6a', '#7cc06b', '#fff3d6'],
      ['d23', 2, '봉골레파스타', 3, 'bowl', '#f7e6b8', '#6a7a8a', '#6cc06b'],
      ['d24', 2, '함박스테이크', 3, 'plate', '#9a5a3a', '#e8573a', '#f2c14e'],
      ['d25', 2, '라자냐', 4, 'plate', '#e8573a', '#fff0c0', '#f2c14e'],
      ['d26', 2, '트러플리조또', 4, 'plate', '#f5e7c0', '#5a3f2e', '#f2c14e'],
      ['d27', 2, '랍스터파스타', 5, 'plate', '#f28a5a', '#fff1c9', '#f2c14e'],

      ['d28', 3, '그릴소시지', 1, 'steak', '#c9673a', '#f2c14e', '#7cc06b'],
      ['d29', 3, '치즈버거', 1, 'bread', '#e8b56a', '#f2c14e', '#6cc06b'],
      ['d30', 3, '바비큐폭립', 2, 'steak', '#8a3f2a', '#e8974e', '#ffe9b8'],
      ['d31', 3, '치킨스테이크', 2, 'plate', '#e8a85a', '#ffe9c0', '#7cc06b'],
      ['d32', 3, '등심스테이크', 3, 'steak', '#b35a3a', '#f2c14e', '#6cc06b'],
      ['d33', 3, '연어그릴', 3, 'plate', '#ff8a6a', '#ffe6c0', '#8bc34a'],
      ['d34', 3, '채끝스테이크', 4, 'steak', '#a84f36', '#f2c14e', '#8bc34a'],
      ['d35', 3, '한우웰링턴', 5, 'steak', '#c98052', '#f2c14e', '#8a5a3a'],
      ['d36', 3, '토마호크스테이크', 5, 'steak', '#8f4630', '#f2c14e', '#e8573a'],

      ['d37', 4, '가든샐러드', 1, 'salad', '#7cc06b', '#f26a6a', '#fff3d6'],
      ['d38', 4, '옥수수수프', 1, 'bowl', '#f7d45e', '#fff0b8', '#e8974e'],
      ['d39', 4, '시저샐러드', 2, 'salad', '#8bc34a', '#f2c14e', '#fff3d6'],
      ['d40', 4, '토마토미네스트로네', 2, 'bowl', '#e8573a', '#ffe4a8', '#6cc06b'],
      ['d41', 4, '카프레제샐러드', 3, 'salad', '#f26a6a', '#fff6e0', '#6cc06b'],
      ['d42', 4, '양송이크림스프', 3, 'bowl', '#e8d8b8', '#8a6a4a', '#fff3d6'],
      ['d43', 4, '아보카도퀴노아샐러드', 4, 'salad', '#9ccf6a', '#f2c14e', '#f26a6a'],
      ['d44', 4, '부야베스', 4, 'bowl', '#f28a4e', '#fff0c0', '#6cc06b'],
      ['d45', 4, '트러플버섯수프', 5, 'bowl', '#d8c09a', '#6b4a3a', '#f2c14e'],

      ['d46', 5, '미니푸딩', 1, 'cake', '#f7d774', '#e8a04e', '#e8573a'],
      ['d47', 5, '딸기우유', 1, 'glass', '#ff9db5', '#fff3f6', '#e85a7a'],
      ['d48', 5, '티라미수', 2, 'cake', '#c9a37a', '#6b4a3a', '#fff3d6'],
      ['d49', 5, '레몬에이드', 2, 'glass', '#f7e26a', '#fff8c9', '#8bc34a'],
      ['d50', 5, '딸기쇼트케이크', 3, 'cake', '#fff3d6', '#f26a8a', '#f2c14e'],
      ['d51', 5, '카페라떼', 3, 'glass', '#c9a37a', '#fff6e6', '#8a5a3a'],
      ['d52', 5, '초코브라우니', 4, 'cake', '#5a3a2e', '#8a5a3a', '#f2c14e'],
      ['d53', 5, '망고빙수', 4, 'bowl', '#f7c14e', '#fff6e0', '#f28a5a'],
      ['d54', 5, '애프터눈티 3단세트', 5, 'tower', '#f2c14e', '#f28fb0', '#8bc34a']
    ];
    var M51_DISHES = [];
    (function () {
      for (var i = 0; i < M51_RAW.length; i++) {
        var r = M51_RAW[i], star = r[3];
        M51_DISHES.push({
          id: r[0], no: i + 1, cat: r[1], name: r[2], star: star, min: M51_STAR_MIN[star - 1],
          price: M51_STAR_PRICE[star - 1] + ((i * 7) % 5) - 2,
          form: r[4], c1: r[5], c2: r[6], c3: r[7]
        });
      }
    })();
    var M51_DISH_BY_ID = {};
    (function () { for (var i = 0; i < M51_DISHES.length; i++) M51_DISH_BY_ID[M51_DISHES[i].id] = M51_DISHES[i]; })();
    function m51DishById(id) { return M51_DISH_BY_ID[id] || null; }
    function m51StarStr(n) { var s = ''; for (var i = 1; i <= 5; i++) s += (i <= n ? '★' : '☆'); return s; }

    /* 인라인 SVG 미니 접시+음식 아이콘 (외부 에셋 0 · 경량) */
    function m51DishArt(d) {
      var c1 = d.c1, c2 = d.c2, c3 = d.c3;
      var rim = '#e6d8c2', plate = '#fffdf8';
      var plateBase = '<ellipse cx="32" cy="41" rx="26" ry="14" fill="' + plate + '" stroke="' + rim + '" stroke-width="2"/>' +
        '<ellipse cx="32" cy="40" rx="18" ry="9" fill="none" stroke="#efe4d2" stroke-width="1.3"/>';
      var f = d.form;
      if (f === 'plate') {
        return plateBase +
          '<ellipse cx="32" cy="35" rx="15" ry="8" fill="' + c1 + '"/>' +
          '<ellipse cx="32" cy="33" rx="10" ry="5" fill="' + c2 + '" opacity=".85"/>' +
          '<circle cx="25" cy="33" r="2.2" fill="' + c3 + '"/><circle cx="38" cy="36" r="2" fill="' + c3 + '"/>' +
          '<circle cx="34" cy="30" r="1.7" fill="' + c3 + '"/><ellipse cx="38" cy="31" rx="4" ry="2" fill="' + c2 + '" opacity=".7"/>';
      }
      if (f === 'steak') {
        return plateBase +
          '<rect x="17" y="28" width="30" height="16" rx="8" fill="' + c1 + '"/>' +
          '<path d="M22 32 L42 32 M22 36 L42 36 M23 40 L41 40" stroke="' + c2 + '" stroke-width="2" stroke-linecap="round" opacity=".85"/>' +
          '<circle cx="18" cy="44" r="2.4" fill="' + c3 + '"/><circle cx="46" cy="43" r="2.2" fill="' + c3 + '"/>' +
          '<circle cx="45" cy="29" r="1.8" fill="' + c2 + '"/>';
      }
      if (f === 'bowl') {
        return '<path d="M7 30 Q32 66 57 30 Z" fill="' + plate + '" stroke="' + rim + '" stroke-width="2"/>' +
          '<ellipse cx="32" cy="30" rx="24" ry="8" fill="' + c1 + '" stroke="' + rim + '" stroke-width="1.5"/>' +
          '<path d="M18 30 Q26 24 32 30 Q38 36 46 30" stroke="' + c2 + '" stroke-width="2.6" fill="none" stroke-linecap="round"/>' +
          '<circle cx="24" cy="29" r="2" fill="' + c3 + '"/><circle cx="40" cy="31" r="1.8" fill="' + c3 + '"/>' +
          '<path d="M22 16 Q20 11 24 8 M32 14 Q30 9 34 6 M42 16 Q40 11 44 8" stroke="rgba(255,255,255,.85)" stroke-width="2" fill="none" stroke-linecap="round"/>';
      }
      if (f === 'salad') {
        return '<path d="M8 32 Q32 62 56 32 Z" fill="' + plate + '" stroke="' + rim + '" stroke-width="2"/>' +
          '<circle cx="22" cy="28" r="7" fill="' + c1 + '"/><circle cx="33" cy="24" r="8" fill="' + c2 + '"/>' +
          '<circle cx="43" cy="29" r="7" fill="' + c1 + '"/><circle cx="28" cy="31" r="6" fill="' + c3 + '"/>' +
          '<circle cx="38" cy="32" r="6" fill="' + c2 + '" opacity=".9"/>' +
          '<circle cx="26" cy="22" r="2" fill="' + c3 + '"/><circle cx="40" cy="23" r="2" fill="' + c3 + '"/>';
      }
      if (f === 'bread') {
        return plateBase +
          '<path d="M15 36 Q16 24 32 24 Q48 24 49 36 Z" fill="' + c1 + '"/>' +
          '<rect x="15" y="35" width="34" height="6" rx="3" fill="' + c2 + '"/>' +
          '<path d="M15 41 Q16 46 32 46 Q48 46 49 41 Z" fill="' + c1 + '"/>' +
          '<circle cx="26" cy="27" r="2" fill="' + c3 + '"/><circle cx="35" cy="25" r="1.8" fill="' + c3 + '"/>' +
          '<circle cx="41" cy="29" r="1.6" fill="' + c3 + '"/>';
      }
      if (f === 'cake') {
        return plateBase +
          '<rect x="18" y="26" width="28" height="15" rx="4" fill="' + c1 + '"/>' +
          '<path d="M18 31 Q25 35 32 31 Q39 27 46 31 L46 27 L18 27 Z" fill="' + c2 + '"/>' +
          '<circle cx="32" cy="22" r="4" fill="' + c3 + '"/>' +
          '<path d="M32 18 Q33 14 36 13" stroke="' + c3 + '" stroke-width="2" fill="none" stroke-linecap="round"/>' +
          '<rect x="20" y="37" width="24" height="2.4" rx="1.2" fill="' + c2 + '" opacity=".7"/>';
      }
      if (f === 'glass') {
        return '<path d="M22 9 L42 9 L38 54 Q32 58 26 54 Z" fill="rgba(255,255,255,.78)" stroke="' + rim + '" stroke-width="2"/>' +
          '<path d="M23.5 20 L40.5 20 L37.5 52 Q32 55.5 26.5 52 Z" fill="' + c1 + '"/>' +
          '<rect x="25" y="24" width="4" height="20" rx="2" fill="' + c2 + '" opacity=".7"/>' +
          '<path d="M34 9 L38 2" stroke="' + c3 + '" stroke-width="2.4" stroke-linecap="round"/>' +
          '<circle cx="35" cy="40" r="2.2" fill="' + c3 + '"/>';
      }
      /* tower — 3단 세트 */
      return '<rect x="30" y="10" width="4" height="34" fill="#d9b98a"/>' +
        '<ellipse cx="32" cy="47" rx="22" ry="8" fill="' + plate + '" stroke="' + rim + '" stroke-width="2"/>' +
        '<ellipse cx="32" cy="17" rx="12" ry="5" fill="' + plate + '" stroke="' + rim + '" stroke-width="1.4"/>' +
        '<ellipse cx="32" cy="27" rx="17" ry="6.5" fill="' + plate + '" stroke="' + rim + '" stroke-width="1.4"/>' +
        '<ellipse cx="32" cy="38" rx="22" ry="8" fill="' + plate + '" stroke="' + rim + '" stroke-width="1.4"/>' +
        '<circle cx="32" cy="15" r="4" fill="' + c1 + '"/><circle cx="27" cy="26" r="3.6" fill="' + c2 + '"/>' +
        '<circle cx="37" cy="27" r="3.4" fill="' + c3 + '"/><circle cx="22" cy="37" r="4" fill="' + c1 + '"/>' +
        '<circle cx="32" cy="39" r="4" fill="' + c2 + '"/><circle cx="42" cy="37" r="4" fill="' + c3 + '"/>';
    }
    function m51DishSvg(d, size, opt) {
      opt = opt || {};
      var s = size || 44;
      var inner = m51DishArt(d);
      if (opt.lock) inner = '<g opacity="0.42">' + inner + '</g>';
      return '<svg xmlns="http://www.w3.org/2000/svg" class="m51-dish-svg" width="' + s + '" height="' + s + '" viewBox="0 0 64 64" aria-hidden="true">' + inner + '</svg>';
    }
    var m51ImgCache = {};
    function m51DishImg(id) {
      if (m51ImgCache[id]) return m51ImgCache[id];
      var d = m51DishById(id); if (!d) return null;
      try {
        var img = new Image();
        img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(m51DishSvg(d, 64));
        m51ImgCache[id] = img;
        return img;
      } catch (e) { return null; }
    }

    /* ---------------- 2) 요리사 스탯 해금 ---------------- */
    function m51CookStat(s) {
      if (!s) return 0;
      try { if (typeof m34EnsureStaff === 'function') m34EnsureStaff(s); } catch (e) {}
      return (s.stats && typeof s.stats.cook === 'number') ? s.stats.cook : 0;
    }
    function m51BestCookStaff() {
      var best = null, bv = -1;
      if (!G || !G.staff) return null;
      for (var i = 0; i < G.staff.length; i++) {
        var s = G.staff[i], v = m51CookStat(s);
        if (v > bv) { bv = v; best = s; }
      }
      return best;
    }
    function m51BestCookStat() { var s = m51BestCookStaff(); return s ? m51CookStat(s) : 0; }
    function m51StarOfStat(stat) {
      stat = stat | 0;
      if (stat >= 85) return 5;
      if (stat >= 70) return 4;
      if (stat >= 50) return 3;
      if (stat >= 30) return 2;
      if (stat >= 1) return 1;
      return 0;
    }
    function m51UnlockInfo() {
      var stat = m51BestCookStat();
      var star = m51StarOfStat(stat);
      var unlocked = [], locked = [];
      for (var i = 0; i < M51_DISHES.length; i++) {
        var d = M51_DISHES[i];
        if (d.min <= stat) unlocked.push(d.id); else locked.push(d.id);
      }
      return { chefStat: stat, chefStar: star, unlocked: unlocked, locked: locked, count: unlocked.length, total: M51_DISHES.length };
    }

    /* ---------------- 3) 타이밍 · 품질 · 확률 규칙 ---------------- */
    function m51CookSeconds(stat) {
      stat = stat | 0;
      if (stat >= 60) return 4;   // 고스탯 4초
      if (stat < 30) return 8;    // 저스탯 8초
      return 6;                   // 기본 6초
    }
    function m51Quality(cookStat, minStat) {
      cookStat = cookStat | 0; minStat = minStat | 0;
      if (cookStat >= minStat + 20) return 'super';   // 진짜 맛있음
      if (cookStat >= minStat + 8) return 'tasty';    // 맛있음
      return 'normal';                                // 보통
    }
    function m51EatSeconds(q) { return q === 'super' ? 1 : q === 'tasty' ? 3 : 5; }
    function m51ExtraChance(q, queueWaitSec) {
      var p = q === 'super' ? 0.50 : q === 'tasty' ? 0.30 : 0.15;
      if ((queueWaitSec || 0) >= 20) p = p / 2;
      return p;
    }
    function m51DeliverSeconds(walkEst) { return clamp(2.2 + (walkEst || 0) * 1.4, 3, 5); }
    function m51RoleEff(role) {
      if (role === 'chef') return 1.15;
      if (role === 'server') return 1;
      if (role === 'reception') return 0.7;
      if (role === 'cleaner') return 0.55;
      return 0.5;   // builder / repair — 만능 멀티 포지션(효율 차등)
    }
    function m51DishRevenue(d, q, zone) {
      var mult = q === 'super' ? 1.35 : q === 'tasty' ? 1.15 : 1;
      var gradeBonus = zone ? Math.max(0, (zone.grade || 1) - 1) * 4 : 0;
      return Math.round(d.price * mult) + gradeBonus;
    }

    /* ---------------- 4) 주간 통계 · 호텔 명성 · 자동 식자재 예산 ---------------- */
    function m51CurrentWeek() { return Math.floor(((G && G.day ? G.day : 1) - 1) / 7) + 1; }
    function m51WeekState() {
      var w = m51JsonRead(K_WEEK, null) || {};
      if (!w.dishes || typeof w.dishes !== 'object') w.dishes = {};
      if (typeof w.week !== 'number') w.week = m51CurrentWeek();
      if (typeof w.served !== 'number') w.served = 0;
      if (typeof w.rev !== 'number') w.rev = 0;
      return w;
    }
    function m51WeekSave(w) { m51JsonWrite(K_WEEK, w); }
    function m51EnsureWeek() {
      var w = m51WeekState();
      var cur = m51CurrentWeek();
      if (w.week !== cur) {
        w = { week: cur, dishes: {}, served: 0, rev: 0 };
        m51WeekSave(w);
      }
      return w;
    }
    function m51RecordWeek(dish, fee) {
      if (!dish) return;
      var w = m51EnsureWeek();
      var e = w.dishes[dish.id] || (w.dishes[dish.id] = { n: 0, rev: 0 });
      e.n += 1; e.rev += fee;
      w.served += 1; w.rev += fee;
      m51WeekSave(w);
    }
    function m51WeekTop() {
      var w = m51WeekState();
      var arr = [];
      for (var id in w.dishes) {
        if (!Object.prototype.hasOwnProperty.call(w.dishes, id)) continue;
        var d = m51DishById(id); if (!d) continue;
        arr.push({ id: id, name: d.name, star: d.star, cat: d.cat, n: w.dishes[id].n, rev: w.dishes[id].rev });
      }
      var byN = arr.slice().sort(function (a, b) { return (b.n - a.n) || (b.rev - a.rev); }).slice(0, 3);
      var byRev = arr.slice().sort(function (a, b) { return (b.rev - a.rev) || (b.n - a.n); }).slice(0, 3);
      return { week: w.week, served: w.served, rev: w.rev, topCount: byN, topRev: byRev };
    }

    /* 호텔 명성 0~100 (M5.1 전용 ha_m51_state) */
    function m51StateObj() {
      var s = m51JsonRead(K_STATE, null) || {};
      if (typeof s.fame !== 'number' || !isFinite(s.fame)) s.fame = 50;
      s.fame = clamp(Math.round(s.fame), 0, 100);
      return s;
    }
    function m51StateSave(s) { m51JsonWrite(K_STATE, s); }
    function m51Fame() { return m51StateObj().fame; }
    function m51FameDelta(d) {
      var s = m51StateObj();
      s.fame = clamp(Math.round(s.fame + d), 0, 100);
      m51StateSave(s);
      return s.fame;
    }

    /* 자동 식자재 구매 예산 3단계 */
    var M51_BUDGET_LEVELS = {
      save:    { key: 'save', label: '절약', emoji: '🌱', cost: 20, restock: 6, cap: 24 },
      basic:   { key: 'basic', label: '기본', emoji: '🥬', cost: 40, restock: 12, cap: 36 },
      premium: { key: 'premium', label: '프리미엄', emoji: '🍣', cost: 70, restock: 20, cap: 60 }
    };
    var M51_BUDGET_ORDER = ['save', 'basic', 'premium'];
    function m51BudgetState() {
      var b = m51JsonRead(K_BUDGET, null) || {};
      if (!M51_BUDGET_LEVELS[b.level]) b.level = 'basic';
      if (typeof b.stock !== 'number' || !isFinite(b.stock)) b.stock = 12;
      if (typeof b.totalSpent !== 'number') b.totalSpent = 0;
      if (typeof b.lastCost !== 'number') b.lastCost = 0;
      if (typeof b.lastDay !== 'number') b.lastDay = 0;
      b.stock = Math.max(0, Math.round(b.stock));
      return b;
    }
    function m51BudgetSave(b) { m51JsonWrite(K_BUDGET, b); }
    function m51SetBudgetLevel(lv) {
      if (!M51_BUDGET_LEVELS[lv]) return m51BudgetState().level;
      var b = m51BudgetState();
      b.level = lv; m51BudgetSave(b);
      try { showToast('🥬 식자재 예산: ' + M51_BUDGET_LEVELS[lv].emoji + ' ' + M51_BUDGET_LEVELS[lv].label + ' · 매일 ' + M51_BUDGET_LEVELS[lv].cost + '원 자동 구매'); } catch (e) {}
      return lv;
    }
    /* M6.1.3 [GPT #490 P1] — 식당 완공 판정은 표시층(activeFloor)이 아니라 호텔 전체 M61.floors[0..4] 기준 */
    function m51AnyRestaurantBuilt() {
      try {
        if (typeof window !== 'undefined' && window.__HA_M61__ && window.__HA_M61__.ready && window.__HA_M61__.ready() && window.__HA_M61__.__M && window.__HA_M61__.__M.floors) {
          var floors = window.__HA_M61__.__M.floors;
          for (var f = 0; f < floors.length; f++) {
            var fl = floors[f]; if (!fl) continue;
            var zs = fl.zones || [];
            for (var i = 0; i < zs.length; i++) if (zs[i] && zs[i].type === 'restaurant' && zs[i].status === 'valid') return true;
          }
          return false;
        }
      } catch (e0) {}
      var gz = (G && G.zones) || [];
      for (var j = 0; j < gz.length; j++) if (gz[j] && gz[j].type === 'restaurant' && gz[j].status === 'valid') return true;
      return false;
    }
    var M51_STOCK_BUY_DAY_KEEP = 30;
    function m51StockBuyDays() {
      var s = m51Store();
      if (!s) return {};
      if (!s.stockBuyDay || typeof s.stockBuyDay !== 'object') s.stockBuyDay = {};
      return s.stockBuyDay;
    }
    function m51StockBuyDayGet(day) {
      var d = m51StockBuyDays();
      return d[String(day)] || null;
    }
    function m51StockBuyDaySet(day, rec) {
      var d = m51StockBuyDays();
      var key = String(day);
      d[key] = rec;
      var keys = Object.keys(d);
      if (keys.length > M51_STOCK_BUY_DAY_KEEP) {
        keys.sort(function (a, b) { return (Number(a) || 0) - (Number(b) || 0); });
        while (keys.length > M51_STOCK_BUY_DAY_KEEP) delete d[keys.shift()];
      }
      return rec;
    }
    /* 하루 경계: 매일 자동 차감 & 재고 충원 (반복 클릭 0! · 어느 층에서 날짜가 바뀌어도 날짜당 정확히 1회) */
    function m51OnNewDay() {
      if (!G) return null;
      var hasRest = m51AnyRestaurantBuilt();
      var b = m51BudgetState();
      if (!hasRest) { m51EnsureWeek(); return null; }
      var dayKey = String(G.day);
      var buyDay = m51StockBuyDays();
      if (buyDay[dayKey]) return null;                     /* 이 날짜에 이미 구매·충원 완료 (층 무관 1회) */
      if (b.lastDay === G.day) {                           /* 구버전 b.lastDay 마커 호환 — 중복 차감 0 */
        if (!buyDay[dayKey]) m51StockBuyDaySet(G.day, { day: G.day, cost: 0, restock: 0, stock: b.stock, level: b.level, legacy: true, at: Math.round((G.gameTime || 0) * 100) / 100 });
        return null;
      }
      var lv = M51_BUDGET_LEVELS[b.level] || M51_BUDGET_LEVELS.basic;
      b.lastDay = G.day;
      G.cash -= lv.cost;
      b.totalSpent += lv.cost;
      b.lastCost = lv.cost;
      b.stock = Math.min(lv.cap, b.stock + lv.restock);
      m51BudgetSave(b);
      m51StockBuyDaySet(G.day, { day: G.day, cost: lv.cost, restock: lv.restock, stock: b.stock, level: b.level, at: Math.round((G.gameTime || 0) * 100) / 100 });
      m51EnsureWeek();
      try { addFloat((G.entry.x + 0.5) * TILE, G.entry.y * TILE, '🥬 식자재 -' + lv.cost + '원 (+' + lv.restock + ')', '#3f8f5e'); } catch (e) {}
      return { cost: lv.cost, restock: lv.restock, stock: b.stock, level: b.level, day: G.day };
    }

    /* ---------------- 5) 주간/예산 UI 데이터 (전 시설 공용 구조) ---------------- */
    var M51_FACILITIES = {
      restaurant: { key: 'restaurant', name: '레스토랑', emoji: '🍽️', title: '주방 대시보드', budgetName: '식자재', menuName: '요리 메뉴판' },
      bar:        { key: 'bar', name: '바', emoji: '🍸', title: '바 대시보드', budgetName: '주류/시럽', menuName: '칵테일 메뉴판' },
      spa:        { key: 'spa', name: '스파', emoji: '♨️', title: '스파 대시보드', budgetName: '아로마/타월', menuName: '스파 메뉴판' },
      gym:        { key: 'gym', name: '헬스장', emoji: '🏋️', title: '헬스장 대시보드', budgetName: '음료/수건', menuName: '운동 프로그램' }
    };
    function m51FacilityDashboard(kind) {
      kind = (kind && M51_FACILITIES[kind]) ? kind : 'restaurant';
      var fac = M51_FACILITIES[kind];
      var top = m51WeekTop();
      var ub = m51UnlockInfo();
      var b = m51BudgetState();
      var lv = M51_BUDGET_LEVELS[b.level] || M51_BUDGET_LEVELS.basic;
      return {
        key: kind, title: fac.title, emoji: fac.emoji, name: fac.name, available: kind === 'restaurant',
        fame: m51Fame(), week: top.week, served: top.served, rev: top.rev,
        topCount: top.topCount, topRev: top.topRev,
        menu: { label: fac.menuName, unlocked: kind === 'restaurant' ? ub.count : 0, total: kind === 'restaurant' ? ub.total : 0, chefStat: ub.chefStat, chefStar: ub.chefStar },
        budget: {
          name: fac.budgetName, level: b.level, label: lv.label, emoji: lv.emoji, cost: lv.cost, restock: lv.restock,
          stock: b.stock, cap: lv.cap, lastCost: b.lastCost, totalSpent: b.totalSpent, lastDay: b.lastDay,
          outOfStock: b.stock <= 0,
          levels: M51_BUDGET_ORDER.map(function (k) { var l = M51_BUDGET_LEVELS[k]; return { key: k, label: l.label, emoji: l.emoji, cost: l.cost, restock: l.restock, cap: l.cap }; })
        }
      };
    }

    /* ---------------- 6) 실시간 레스토랑 서빙 루프 (게임 초 · 1x/2x/3x 일관) ---------------- */
    var M51_QUOTES = {
      imp:    ['배꼽시계가 먼저 울려요…', '조금만요, 거의 다 됐어요!'],
      fail:   ['아쉬워요, 다음에 올게요…', '죄송해요, 꼭 만회할게요!'],
      super:  ['어? 벌써 다 먹었어요!', '순삭! 주방장님 최고예요!'],
      extra:  ['이 맛, 한 번 더요!', '두 번째도 정성껏요!']
    };
    var m51Quote = null;               // { text, who, x, z, until(ms) } — 최신 대사
    var m51Quotes = [];                // M5.9 — 동시 표시 가능한 대사 말풍선 목록(화자 머리 고정 앵커 + 꼬리 + 세로 쌓기)
    var m51QuoteCdUntil = 0;           // 게임초 쿨다운
    var m51QuoteLog = [];
    /* M6.0.1 — 전 화자 중복 말풍선 병합: 같은 화자(직원 id / 손님 id / 이름) + 같은 문장이 이미 노출 중이면
     * 새 말풍선을 만들지 않고 기존 말풍선의 타이머만 갱신한다 (요리사·콩이·손님 전부 공통 경로). */
    var m51QuoteMergeStat = { merged: 0, added: 0, last: null };
    function m51QuoteSpeakerKey(q) {
      if (!q) return 'who:';
      if (q.staffId) return 'staff:' + q.staffId;
      if (q.guestId) return 'guest:' + q.guestId;
      return 'who:' + (q.speaker || q.who || '');
    }
    function m51QuotePrune(now) {
      for (var i = m51Quotes.length - 1; i >= 0; i--) if (now > m51Quotes[i].until) m51Quotes.splice(i, 1);
    }
    function m51QuotePush(qrec) {
      var now = m51Ms();
      /* M6.4 [동명님 #13824] — 일상 대사 말풍선(요리·주문·서빙·손님 한마디)은 기본 숨김 → 머리 위 감정 아이콘(💖💥🌧️💢😄)으로 대체.
         중요 경고·이벤트·첫 인사는 m3_view speech 경로(essential)로만 표시한다.
         옛 말풍선 꼬리/앵커 기하 계측용 레거시 스위치: window.__HA_M64_LEGACY_QUOTES__ = true */
      try {
        if (typeof window !== 'undefined' && !window.__HA_M64_LEGACY_QUOTES__ && !qrec.essential) {
          if (window.__HA_M64__ && typeof window.__HA_M64__.onDailyQuote === 'function') { try { window.__HA_M64__.onDailyQuote(qrec); } catch (e0) {} }
          m51QuoteMergeStat.muted = (m51QuoteMergeStat.muted || 0) + 1;
          return 'muted';
        }
      } catch (eM64q) {}
      m51QuotePrune(now);
      var key = m51QuoteSpeakerKey(qrec);
      for (var i = 0; i < m51Quotes.length; i++) {
        var e = m51Quotes[i];
        if (e.text === qrec.text && m51QuoteSpeakerKey(e) === key && now <= e.until) {
          e.until = Math.max(e.until, qrec.until);
          if (typeof qrec.x === 'number') e.x = qrec.x;
          if (typeof qrec.z === 'number') e.z = qrec.z;
          if (qrec.staffId) e.staffId = qrec.staffId;
          if (qrec.guestId) e.guestId = qrec.guestId;
          e.merged = (e.merged || 0) + 1;
          m51Quote = e;
          m51QuoteMergeStat.merged++;
          m51QuoteMergeStat.last = { key: key, text: qrec.text, merged: e.merged, at: Math.round(now) };
          return 'merged';
        }
      }
      m51Quotes.push(qrec);
      if (m51Quotes.length > 5) m51Quotes.shift();
      m51Quote = qrec;
      m51QuoteMergeStat.added++;
      return 'added';
    }
    function m51QuoteActiveFor(kind, id, text) {
      var now = m51Ms();
      m51QuotePrune(now);
      for (var i = 0; i < m51Quotes.length; i++) {
        var q = m51Quotes[i];
        if (q.text !== text || now > q.until) continue;
        if (kind === 'guest' && q.guestId === id) return true;
        if (kind === 'staff' && q.staffId === id) return true;
      }
      return false;
    }
    function m51TryQuote(kind, g) {
      if (!g) return false;
      var gm = (typeof G !== 'undefined' && G) ? G.gameTime : 0;
      if (m51Quote && m51Ms() < m51Quote.until) return false;       // 동시 최대 1개
      if (gm < m51QuoteCdUntil) return false;
      var lines = M51_QUOTES[kind]; if (!lines) return false;
      var idx = (m51QuoteLog.filter(function (q) { return q.kind === kind; }).length) % 2;
      var who = idx === 0 ? 'guest' : 'staff';
      var _qr = { kind: kind, who: 'guest', speaker: 'guest', text: lines[idx], x: g.x, z: g.y, guestId: g.id, until: m51Ms() + 2400 };
      m51QuotePush(_qr);
      m51QuoteCdUntil = gm + 7;
      m51QuoteLog.push({ kind: kind, who: who, text: lines[idx], at: gm });
      if (m51QuoteLog.length > 40) m51QuoteLog.shift();
      return true;
    }

    var M51_PHASE = { WALK: 'walk', ORDER: 'order', COOK: 'cook', READY: 'ready', DELIVER: 'deliver', EAT: 'eat' };

    /* ==================================================================
     * M5.8 — orderId 상태기계 · 요리사(chef) 조리대 안쪽 상주 · 서빙 콩이(server) 분리
     *   ORDERED → COOKING → READY → CLAIMED → SERVED → PAID / CANCELLED
     *   · 요리사는 READY까지만 (픽업대 핸드오프) · 콩이(server)만 주문 접수 → 픽업 → 서빙
     *   · 원자적 claim/해제 · 취소/해고/철거/저장복원 재배정 · orderId 결제 1회/원재료 1회
     *   · 구형 저장 호환: 기존 server 직원은 요리사로 1회 승계(m58CompatMigrate) + 없으면 chef 부재 시 server가 조리 폴백
     * ================================================================== */
    var M58_LINES = {
      kong: { order: '주문 접수 완료! 금방 가져올게요!', move: '뜨끈할 때 배달 중이에요~', served: '짜잔! 맛있게 드세요!' },
      chef: { cook: '지글지글, 오늘도 맛있게!', done: '조리 완료!', handoff: '주문 나왔어요! 픽업 부탁해요!' }
    };
    var m51OrderLog = {}, m51ClaimLog = [], m51SayLog = [], m51HoldLog = [], m51OrdSeq = 0;
    var m51SayLast = {}, m51HoldWarnAt = {}, m51PlanCache = { key: '', map: {} }, m51ReachCache = { key: '', map: null }, m51CacheG = null;
    function m51CacheGuard() { if (m51CacheG !== G) { m51CacheG = G; m51PlanCache.key = ''; m51PlanCache.map = {}; m51ReachCache.key = ''; m51ReachCache.map = null; } }

    function m51HasRole(role) {
      var n = 0;
      if (G && G.staff) for (var i = 0; i < G.staff.length; i++) if (G.staff[i] && G.staff[i].role === role) n++;
      return n;
    }
    function m51AllInstances() {
      try { if (typeof window !== 'undefined' && window.__HA_M61__ && __HA_M61__.ready && __HA_M61__.ready() && typeof __HA_M61__.allInstances === 'function') return __HA_M61__.allInstances(); } catch (e0) {}
      return (G && G.instances) || [];
    }
    function m51ChefStations() {
      var out = [];
      if (!G) return out;
      var allI = m51AllInstances();
      for (var i = 0; i < allI.length; i++) {
        var inst = allI[i];
        if (!inst || (inst.itemId !== 'RES03' && inst.itemId !== 'RES04')) continue;
        if (inst.state !== 'ready' && inst.state !== 'in_use') continue;
        out.push(inst);
      }
      out.sort(function (a, b) {
        var sa = (a.itemId === 'RES03' ? 10 : 7), sb = (b.itemId === 'RES03' ? 10 : 7);
        return sb - sa;
      });
      return out;
    }
    function m51FrontVec(rot) {
      try { if (typeof m45FrontVec === 'function') return m45FrontVec(rot | 0); } catch (e) {}
      return [[0, 1], [-1, 0], [0, -1], [1, 0]][(((rot | 0) % 4) + 4) % 4];
    }
    function m51ReachAt(x, y, f) {
      try {
        /* M6.1.1 — 층 인식 도달성(완공된 계단·엘리베이터만) */
        if (typeof window !== 'undefined' && window.__HA_M61__ && __HA_M61__.ready && __HA_M61__.ready() && typeof __HA_M61__.reachAt === 'function') {
          return __HA_M61__.reachAt((typeof f === 'number') ? (f | 0) : 0, x, y);
        }
        m51CacheGuard();
        var key = (G.repRev || 0) + '|' + G.cols + 'x' + G.rows + '|' + G.instances.length + '|' + G.zones.length;
        if (m51ReachCache.key !== key) {
          m51ReachCache.key = key;
          try { m51ReachCache.map = computeReach(null); } catch (e0) { m51ReachCache.map = null; }
        }
        if (!inBounds(x, y)) return false;
        if (!m51ReachCache.map) return !!walkableNear(x, y, null);
        return !!m51ReachCache.map[y * G.cols + x];
      } catch (e) { return false; }
    }
    /* 조리대 계획: 안쪽 작업 셀(또는 벽 밀착 가상 슬롯) + 바깥 픽업 셀 — 4방향 회전 변환 · 보행/BFS 사전 검증 */
    function m51StationPlan(inst) {
      var out = { uid: inst ? inst.uid : null, itemId: inst ? inst.itemId : null, rot: inst ? (inst.rot | 0) : 0,
        ok: false, insideMode: 'none', insideCell: null, insideOk: false, pickupCell: null, pickupOk: false, wx: 0, wz: 0, cx: 0, cz: 0, front: [0, 1] };
      try {
        if (!inst) return out;
        var cells = instCells(inst);
        if (!cells || !cells.length) return out;
        var inf = (typeof inst.floorId === 'number') ? (inst.floorId | 0) : 0;
        var m61Ready = (typeof window !== 'undefined' && window.__HA_M61__ && __HA_M61__.ready && __HA_M61__.ready() && typeof __HA_M61__.canWalkAt === 'function');
        var walkAt = function (wx, wy) { return m61Ready ? __HA_M61__.canWalkAt(inf, wx, wy, null) : canWalk(wx, wy, null); };
        var f = m51FrontVec(inst.rot | 0);
        out.front = [f[0], f[1]];
        var cx = 0, cz = 0, i;
        for (i = 0; i < cells.length; i++) { cx += cells[i][0] + 0.5; cz += cells[i][1] + 0.5; }
        cx /= cells.length; cz /= cells.length;
        out.cx = cx; out.cz = cz;
        /* 안쪽 작업 셀 후보: 조리대 셀에서 뒤(-f) 방향, 중앙에 가까운 순 */
        var ins = [];
        for (i = 0; i < cells.length; i++) {
          var bx = cells[i][0] - f[0], by = cells[i][1] - f[1];
          ins.push([bx, by, Math.abs(bx + 0.5 - cx) + Math.abs(by + 0.5 - cz)]);
        }
        ins.sort(function (a, b) { return a[2] - b[2]; });
        for (i = 0; i < ins.length; i++) {
          if (walkAt(ins[i][0], ins[i][1]) && m51ReachAt(ins[i][0], ins[i][1], inf)) {
            out.insideMode = 'cell'; out.insideCell = [ins[i][0], ins[i][1]]; out.insideOk = true;
            break;
          }
        }
        if (out.insideMode !== 'cell') {
          out.insideMode = 'vslot';
          out.wx = cx - f[0] * 0.50; out.wz = cz - f[1] * 0.50;
          out.insideOk = true;   /* 벽 밀착형: 벽과 조리대 상판 사이 가상 슬롯 (M5.4 프런트와 같은 원리) */
        } else {
          out.wx = out.insideCell[0] + 0.5; out.wz = out.insideCell[1] + 0.5;
        }
        /* 바깥 픽업 셀: 앞(+f) 방향 보행 가능·BFS 도달 셀. 없으면 가장 가까운 인접 보행 셀 */
        var pk = [];
        for (i = 0; i < cells.length; i++) {
          var fx = cells[i][0] + f[0], fy = cells[i][1] + f[1];
          pk.push([fx, fy, Math.abs(fx + 0.5 - cx) + Math.abs(fy + 0.5 - cz)]);
        }
        pk.sort(function (a, b) { return a[2] - b[2]; });
        var okCell = null;
        for (i = 0; i < pk.length; i++) { if (walkAt(pk[i][0], pk[i][1]) && m51ReachAt(pk[i][0], pk[i][1], inf)) { okCell = [pk[i][0], pk[i][1]]; break; } }
        if (!okCell) {
          var acc = instAccess(inst), bestD = 99;
          for (i = 0; i < acc.length; i++) {
            if (!walkAt(acc[i][0], acc[i][1]) || !m51ReachAt(acc[i][0], acc[i][1], inf)) continue;
            var dd = Math.abs(acc[i][0] + 0.5 - cx) + Math.abs(acc[i][1] + 0.5 - cz);
            if (dd < bestD) { bestD = dd; okCell = [acc[i][0], acc[i][1]]; }
          }
        }
        if (okCell) { out.pickupCell = okCell; out.pickupOk = true; }
        out.ok = out.insideOk && out.pickupOk;
      } catch (e) {}
      return out;
    }
    function m51StationPlanCached(inst) {
      if (!inst) return null;
      m51CacheGuard();
      var key = (G.repRev || 0) + '|' + G.instances.length + '|' + G.zones.length + '|' + inst.uid + ':' + inst.x + ',' + inst.y + ',' + (inst.rot | 0);
      if (m51PlanCache.key !== key) { m51PlanCache.key = key; m51PlanCache.map = {}; }
      var p = m51PlanCache.map[inst.uid];
      if (!p) p = m51PlanCache.map[inst.uid] = m51StationPlan(inst);
      return p;
    }
    function m51OrderRec(o, g) {
      var id = o.orderId || (o.orderId = g.id + '#' + o.orders);
      if (!m51OrderLog[id]) {
        m51OrderLog[id] = { orderId: id, gid: g.id, dishId: null, state: '', states: [], claims: 0, payments: 0, stockDeduct: 0, createdAt: G ? G.gameTime : 0 };
      }
      return m51OrderLog[id];
    }
    function m51PushState(o, g, st) {
      if (o.state === st) return;
      o.state = st;
      var r = m51OrderRec(o, g);
      r.state = st;
      if (r.states[r.states.length - 1] !== st) r.states.push(st);
      if (o.dishId && !r.dishId) r.dishId = o.dishId;
    }
    function m51ClaimPush(o, g, action, jobKind, staffId) {
      m51ClaimLog.push({ at: Math.round(G.gameTime * 100) / 100, orderId: o.orderId, gid: g ? g.id : null, action: action, jobKind: jobKind, staffId: staffId || null });
      if (m51ClaimLog.length > 120) m51ClaimLog.shift();
    }
    /* 원자적 claim/해제: 작업의 assignedStaffId 변화만 신뢰한다 (해고·취소 시 자동 해제) */
    function m51SyncClaim(o, g, job, kind) {
      var asg = (job && job.assignedStaffId) ? job.assignedStaffId : null;
      if (asg) {
        if (!o.claim || o.claim.jobId !== job.id || o.claim.staffId !== asg) {
          if (o.claim) m51ClaimPush(o, g, 'release', o.claim.jobKind, o.claim.staffId);
          o.claim = { jobId: job.id, jobKind: kind, staffId: asg, orderId: o.orderId, at: G.gameTime };
          m51ClaimPush(o, g, 'claim', kind, asg);
          var rec = m51OrderRec(o, g); rec.claims++;
          if (kind === 'take') o.serverId = o.serverId || asg;
        }
      } else if (o.claim && o.claim.jobId === job.id) {
        m51ClaimPush(o, g, 'release', o.claim.jobKind, o.claim.staffId);
        o.claim = null;
      }
    }
    function m51Say(who, kind, x, z, staffId) {
      var lines = M58_LINES[who]; if (!lines || !lines[kind]) return false;
      var text = lines[kind];
      var gm = (G && G.gameTime) ? G.gameTime : 0;
      /* 진행 중인 다른 말풍선(손님 반응 등)은 덮지 않음 */
      if (m51Quote && m51Ms() < m51Quote.until && m51Quote.who !== 'kong' && m51Quote.who !== 'chef') return false;
      /* M6.0.1 — 같은 화자 + 같은 문장이 이미 노출 중이면 중복 생성하지 않고 기존 타이머만 갱신 */
      var _skey = (staffId ? ('staff:' + staffId) : ('who:' + (who === 'kong' ? 'kong' : 'chef')));
      for (var _qi = 0; _qi < m51Quotes.length; _qi++) {
        var _qe = m51Quotes[_qi];
        if (_qe && _qe.text === text && m51QuoteSpeakerKey(_qe) === _skey && m51Ms() <= _qe.until) {
          m51QuotePush({ kind: 'm58', who: (who === 'kong' ? 'kong' : 'chef'), speaker: who, lineKind: kind, text: text, x: x, z: z, staffId: staffId || null, until: m51Ms() + 2600 });
          m51SayLog.push({ at: Math.round(gm * 100) / 100, who: who, kind: kind, text: text, merged: true });
          if (m51SayLog.length > 80) m51SayLog.shift();
          return true;
        }
      }
      var last = m51SayLast[who];
      if (last && last.text === text && (gm - last.at) < 9) return false;   /* 같은 줄 연속 출력 방지 */
      var key = who + ':' + kind + '_at';
      if (m51SayLast[key] !== undefined && (gm - m51SayLast[key]) < 2.5) return false;
      m51SayLast[who] = { text: text, at: gm };
      m51SayLast[key] = gm;
      var qrec = { kind: 'm58', who: (who === 'kong' ? 'kong' : 'chef'), speaker: who, lineKind: kind, text: text, x: x, z: z, staffId: staffId || null, until: m51Ms() + 2600 };
      m51QuotePush(qrec);
      m51SayLog.push({ at: Math.round(gm * 100) / 100, who: who, kind: kind, text: text });
      if (m51SayLog.length > 80) m51SayLog.shift();
      return true;
    }
    /* 서버/요리사 부재 → 안내 경고 + 주문 유예 (waitT 동결) */
    function m51Hold(o, g, reason, msg, bubble) {
      if (o.hold !== reason) {
        o.hold = reason;
        m51HoldLog.push({ at: Math.round(G.gameTime * 100) / 100, gid: g.id, orderId: o.orderId, reason: reason });
        if (m51HoldLog.length > 60) m51HoldLog.shift();
      }
      var k = reason;
      if (m51HoldWarnAt[k] === undefined || (G.gameTime - m51HoldWarnAt[k]) > 8) {
        m51HoldWarnAt[k] = G.gameTime;
        try { showToast(msg); } catch (e) {}
      }
      if ((g.bubbleT || 0) <= 0) { g.bubble = bubble || msg; g.bubbleT = 2.2; }
    }
    var m51Debug = { serves: 0, cancels: 0, extras: 0, lastServe: null, lastCancel: null, lastExtra: null, lastQuote: null, lastBudget: null };

    function m51TableCap(inst) {
      try { var d = ITEM_BY_ID[inst.itemId]; return Math.max(1, (d && d.capacity) || 1); } catch (e) { return 1; }
    }
    function m51TableGuests(tableUid) {
      var out = [];
      if (!G || !G.guests) return out;
      for (var i = 0; i < G.guests.length; i++) if (G.guests[i].m51 && G.guests[i].m51.tableUid === tableUid) out.push(G.guests[i]);
      return out;
    }
    function m51DropGuestJobs(g) {
      if (!g || !G.jobs) return 0;
      var n = 0;
      for (var ji = G.jobs.length - 1; ji >= 0; ji--) {
        var j = G.jobs[ji];
        if (!j || j.guestId !== g.id) continue;
        if (j.kind !== 'serve') continue;
        var isM51 = !!j.m51;
        if (!isM51) {
          /* 저장 복원 등으로 m51 표시가 사라진 주방/배달 작업도 정리 (target 이 레스토랑 설비인 경우) */
          try {
            var it = instByUid(j.targetUid);
            if (it && (m51TableAt(it) || m51CookStationAt(it))) isM51 = true;
          } catch (e0) {}
        }
        if (!isM51) continue;
        var w = j.assignedStaffId ? staffById(j.assignedStaffId) : null;
        if (w) { w.jobId = null; w.state = 'idle'; w.path = []; w.bubble = ''; w.bubbleT = 0; }
        G.jobs.splice(ji, 1); n++;
      }
      return n;
    }
    function m51QueueWaitSec() {
      // 주방(조리 대기)에 쌓인 주문 대기 추정(초): 대기/조리 중 주문 수 × 기본 6초
      if (!G || !G.guests) return 0;
      var n = 0;
      for (var i = 0; i < G.guests.length; i++) {
        var o = G.guests[i].m51;
        if (o && (o.phase === M51_PHASE.ORDER || o.phase === M51_PHASE.COOK)) n++;
      }
      return n * 6;
    }
    function m51PickDish(stat) {
      var pool = [];
      for (var i = 0; i < M51_DISHES.length; i++) if (M51_DISHES[i].min <= stat) pool.push(M51_DISHES[i]);
      if (!pool.length) return null;
      var maxStar = 0;
      for (var k = 0; k < pool.length; k++) if (pool[k].star > maxStar) maxStar = pool[k].star;
      var top = pool.filter(function (d) { return d.star === maxStar; });
      var r = rng();
      if (r < 0.6) return top[Math.floor(rng() * top.length) % top.length];
      return pool[Math.floor(rng() * pool.length) % pool.length];
    }
    function m51PickCookStation(zoneId) {
      var z = zoneId ? zoneById(zoneId) : null;
      var best = null, bestScore = -1;
      var allC = m51AllInstances();
      for (var i = 0; i < allC.length; i++) {
        var inst = allC[i];
        if (z && ((typeof inst.floorId === 'number' && (inst.floorId | 0) !== m51ZoneFloor(z)) || inst.x < z.x1 || inst.x > z.x2 || inst.y < z.y1 || inst.y > z.y2)) continue;
        var d = ITEM_BY_ID[inst.itemId]; if (!d) continue;
        if (d.zoneTags.indexOf('cook') === -1) continue;
        if (inst.state !== 'ready' && inst.state !== 'in_use') continue;
        var score = (inst.itemId === 'RES03' ? 10 : inst.itemId === 'RES04' ? 8 : 4) - (inst.state === 'in_use' ? 2 : 0);
        if (score > bestScore) { bestScore = score; best = inst; }
      }
      return best;
    }
    function m51TableAt(inst) {
      try { var d = ITEM_BY_ID[inst.itemId]; return !!(d && d.zoneTags && d.zoneTags.indexOf('table') !== -1); } catch (e) { return false; }
    }
    function m51CookStationAt(inst) {
      try { var d = ITEM_BY_ID[inst.itemId]; return !!(d && d.zoneTags && d.zoneTags.indexOf('cook') !== -1); } catch (e) { return false; }
    }

    /* M6.1.1 — 층간 식당 유령 서비스 차단: floorId+zoneId+instUid 강제 도우미 */
    function m51Stat611(k, extra) { try { if (typeof window !== 'undefined' && window.__HA_M611__ && typeof window.__HA_M611__.bump === 'function') window.__HA_M611__.bump(k, extra); } catch (e) {} }
    function m51FloorOf(inst) { return (inst && typeof inst.floorId === 'number') ? (inst.floorId | 0) : 0; }
    function m51GuestFloorOf(g) { return (g && typeof g.floor === 'number') ? (g.floor | 0) : 0; }
    function m51ZoneFloor(z) { return (z && typeof z.floorId === 'number') ? (z.floorId | 0) : 0; }
    /* 테이블·구역·층 정합성: instUid-zoneId-같은 층 */
    function m51TargetOk(g, tbl, zoneId) {
      try {
        if (!g || !tbl || !m51TableAt(tbl)) return false;
        var z = zoneId ? zoneById(zoneId) : null;
        if (!z || z.type !== 'restaurant') return false;
        if (m51FloorOf(tbl) !== m51ZoneFloor(z)) return false;
        if (g.serviceUid !== tbl.uid) return false;
        if (zoneId && g.serviceZoneId !== zoneId) return false;
        return true;
      } catch (e) { return false; }
    }
    /* 같은 층·층간 이동 포함 좌석 경로 (M6.1 API seatPath 우선 · 1층 폴백) */
    function m51SeatPath(g, tbl, seat) {
      try {
        if (!tbl || !m51TableAt(tbl)) return null;
        var gf = m51GuestFloorOf(g);
        if (typeof window !== 'undefined' && window.__HA_M61__ && typeof __HA_M61__.seatPath === 'function') {
          var r = __HA_M61__.seatPath(gf, g.x, g.y, tbl, seat || 0, g);
          if (r && r.path) return r.path;
          return null;
        }
        var acc = instAccess(tbl).filter(function (c) { return canWalk(c[0], c[1], g); });
        var st = walkableNear(Math.round(g.x), Math.round(g.y), g);
        if (st && acc.length) {
          for (var k = 0; k < acc.length; k++) {
            var c = acc[(seat + k) % acc.length];
            var p = bfsPath(st.x, st.y, c[0], c[1], g);
            if (p) return p;
          }
        }
      } catch (e) {}
      return null;
    }
    function m51Abort(g) {
      g.m51 = null;
      try { finishServiceUse(g); } catch (e0) {}
      try { startExit(g); } catch (e1) {}
      return false;
    }
    // 손님을 M5.1 레스토랑 루프로 편입 (toService → 상태 'm51')
    function m51Begin(g, phase) {
      var tbl = g.serviceUid ? instByUid(g.serviceUid) : null;
      if (!tbl || !m51TableAt(tbl)) {
        // 테이블이 사라졌으면 원래 흐름으로 복귀
        g.m51 = null;
        try { finishServiceUse(g); } catch (e0) {}
        try { startExit(g); } catch (e1) {}
        return false;
      }
      var cap = m51TableCap(tbl);
      var used = {};
      var mates = m51TableGuests(tbl.uid);
      for (var i = 0; i < mates.length; i++) used[mates[i].m51.seat] = 1;
      var seat = 0; while (used[seat] && seat < cap) seat++;
      if (seat >= cap) seat = 0;
      var o = {
        tableUid: tbl.uid, seat: seat, cap: cap, zoneId: g.serviceZoneId || null,
        phase: phase || M51_PHASE.WALK, waitT: 0, orders: 1,
        imp20: false, down25: false, orderStartAt: G.gameTime,
        dishId: null, dishStar: 0, substitute: false, quality: null,
        cookJobId: null, cookStationUid: null, cookTuned: false, chefId: null, cookSeconds: null,
        deliverJobId: null, deliverTuned: false, serverId: null, deliverSeconds: null,
        eatT: 0, eatMax: 0, servedAt: 0,
        orderId: g.id + '#' + (phase === M51_PHASE.ORDER || phase === M51_PHASE.WALK ? 1 : 1),
        state: '', hold: null, claim: null, orderJobId: null, pickupJobId: null, carriedBy: null, paidOrderId: null,
        paid: false, inventoryDeducted: false, paidAt: 0
      };
      if (phase !== M51_PHASE.WALK && phase !== M51_PHASE.ORDER) { o.phase = M51_PHASE.ORDER; }
      /* M6.1.1 — 손님이 테이블 층에 실제로 있을 때만 주문/착석 상태 진입 */
      var gfB = m51GuestFloorOf(g), tfB = m51FloorOf(tbl);
      if (o.phase === M51_PHASE.ORDER && gfB !== tfB) { o.phase = M51_PHASE.WALK; m51Stat611('reroutes', { where: 'begin', gid: g.id, gf: gfB, tf: tfB }); }
      g.state = 'm51';
      g.timer = 0; g.timerMax = 0; g.path = g.path || [];
      g.m51 = o;
      if (o.phase === M51_PHASE.WALK) {
        // 좌석 슬롯에 맞는 자리 타일로 경로 재설정 (같은 층 · 층간 이동 포함) — 도달 불가면 취소(유령 착석 0)
        var pB = m51SeatPath(g, tbl, seat);
        if (!pB) { return m51Abort(g); }
        g.path = pB;
      } else {
        if (o.phase === M51_PHASE.ORDER) { try { m51PushState(o, g, 'ORDERED'); } catch (eS0) {} }
        g.path = [];
      }
      return true;
    }
    // 매 틱: base updateGuests 전에 restaurant toService / 이전 저장의 restaurant 상태 편입
    function m51AdoptGuests() {
      if (!G || !G.guests || !G.guests.length) return;
      for (var i = 0; i < G.guests.length; i++) {
        var g = G.guests[i];
        if (!g || g.m51) continue;
        if (g.state === 'm51') {
          /* M6.1.2 — 주문 상태(g.m51)가 없는 유령 m51 손님은 새 주문을 만들지 않고 정리(좌석 반납 → 퇴장) */
          m51DropGuestJobs(g);
          g.state = 'resume';
          m51Stat612('ghostAdoptCleaned', { gid: g.id });
          continue;
        }
        if (g.serviceType === 'restaurant' && g.state === 'toService') {
          m51Begin(g, M51_PHASE.WALK);
        } else if (g.serviceType === 'restaurant' && g.state === 'waitServe') {
          // M5.0 저장의 레스토랑 대기 손님 호환 편입 (결제 전 → 새 주문 1회)
          m51DropGuestJobs(g);
          m51Begin(g, M51_PHASE.ORDER);
        }
        /* M6.1.2 — state==='using' 이고 g.m51 이 없는 식사 중 손님은 base 'using' 분기가 잔여 식사 시간만 소비하고
         * 정상 종료한다(이미 결제됐으면 재결제 0 · 재조리 0 · 재고 차감 0). 새 주문으로 편입하지 않는다. */
      }
    }

    /* M6.1.2 — 로드 후 m51 주문 상태 검증 · 복구 (영속화된 PAID 식사 이어하기 + 유령 상태 정리)
     *   · 이미 PAID/SERVED/paid===true 인 손님은 어떤 단계로 저장됐든 재조리·재결제·재고 이중 차감 없이
     *     남은 식사 시간만 소비하고 정상 퇴실한다.
     *   · 테이블/구역/층이 안 맞는 유령 m51 상태는 좌석 반납 후 퇴장(결제 0). */
    function m51ResumeAfterLoad() {
      var out = { ok: false, resumed: 0, eating: 0, paidRestored: 0, walkRepathed: 0, ghostCleaned: 0, ghosts: [] };
      try {
        if (!G || !G.guests) return out;
        m51Store();
        for (var i = G.guests.length - 1; i >= 0; i--) {
          var g = G.guests[i]; if (!g) continue;
          var o = g.m51;
          if (!o) continue;
          o.orders = Math.max(1, Math.round(Number(o.orders) || 1));
          if (!o.orderId) o.orderId = g.id + '#' + o.orders;
          o.seat = o.seat | 0; o.cap = Math.max(1, (o.cap | 0) || 1);
          o.phase = o.phase || M51_PHASE.WALK;
          o.waitT = Number(o.waitT) || 0;
          o.eatT = Number(o.eatT) || 0; o.eatMax = Number(o.eatMax) || 0;
          if (!o.tableUid) o.tableUid = g.serviceUid || null;
          if (!o.zoneId) o.zoneId = g.serviceZoneId || null;
          var markedPaid = m51PaidMarked(o.orderId);
          if (markedPaid) o.paid = true;
          if (o.paidOrderId && o.paidOrderId !== o.orderId) o.paidOrderId = o.orderId;
          if (o.paid && !o.paidOrderId) o.paidOrderId = o.orderId;
          if (m51DeductMarked(o.orderId)) o.inventoryDeducted = true;
          var tbl = o.tableUid ? instByUid(o.tableUid) : null;
          var z = o.zoneId ? zoneById(o.zoneId) : null;
          var bad = false, why = '';
          if (!tbl || !m51TableAt(tbl)) { bad = true; why = 'no_table'; }
          else if (!z || z.type !== 'restaurant') { bad = true; why = 'no_zone'; }
          else if (m51FloorOf(tbl) !== m51ZoneFloor(z)) { bad = true; why = 'floor_mismatch'; }
          else if (g.serviceUid !== tbl.uid || g.serviceZoneId !== o.zoneId) { bad = true; why = 'service_mismatch'; }
          else if (o.phase !== M51_PHASE.WALK && m51GuestFloorOf(g) !== m51FloorOf(tbl)) { bad = true; why = 'guest_floor_mismatch'; }
          if (bad) {
            out.ghostCleaned++;
            out.ghosts.push({ gid: g.id, why: why, phase: o.phase, orderId: o.orderId, gf: m51GuestFloorOf(g), tf: tbl ? m51FloorOf(tbl) : -1 });
            try { if (o.claim) m51ClaimPush(o, g, 'release', o.claim.jobKind, o.claim.staffId); } catch (e0) {}
            o.claim = null; g.m51 = null; g.timer = 0;
            try { m51DropGuestJobs(g); } catch (e1) {}
            try { finishServiceUse(g); } catch (e2) {}
            try { startExit(g); } catch (e3) {}
            m51Stat612('ghostLoadCleaned', { gid: g.id, why: why });
            continue;
          }
          out.resumed++;
          /* 이미 결제·서빙 완료(paid) — 어떤 단계에서 저장됐든 재조리·재결제 0, 남은 식사만 진행 */
          var paid = !!(o.paid || markedPaid || g.svcPaid);
          if (paid && o.phase !== M51_PHASE.EAT) {
            o.phase = M51_PHASE.EAT;
            o.eatT = Math.max(0.5, Number(o.eatT) || Number(o.eatMax) || 3);
            o.eatMax = o.eatMax || Math.ceil(o.eatT);
            o.paid = true; o.paidOrderId = o.orderId; o.state = 'PAID';
            o.claim = null; o.orderJobId = null; o.cookJobId = null; o.pickupJobId = null; o.deliverJobId = null;
            try { m51DropGuestJobs(g); } catch (eP) {}
            out.paidRestored++;
            m51Stat612('paidRestored', { gid: g.id, orderId: o.orderId });
          }
          if (o.phase === M51_PHASE.EAT) {
            if (o.eatT <= 0) o.eatT = Math.max(0.5, o.eatMax || 1);
            o.paid = true;
            if (o.state !== 'PAID') o.state = 'PAID';
            g.timer = o.eatT; g.timerMax = o.eatMax || o.eatT;
            g.state = 'using'; g.serviceType = 'restaurant';
            g.path = [];
            out.eating++;
          } else if (o.phase === M51_PHASE.WALK) {
            var p = m51SeatPath(g, tbl, o.seat);
            if (p) { g.path = p; g.state = 'm51'; out.walkRepathed++; }
            else {
              out.ghostCleaned++;
              out.ghosts.push({ gid: g.id, why: 'no_path', phase: o.phase, orderId: o.orderId });
              g.m51 = null; g.timer = 0;
              try { m51DropGuestJobs(g); } catch (e5) {}
              try { finishServiceUse(g); } catch (e6) {}
              try { startExit(g); } catch (e7) {}
              m51Stat612('ghostLoadCleaned', { gid: g.id, why: 'no_path' });
              continue;
            }
          } else {
            g.path = []; g.state = 'm51';
          }
          try {
            var rec = m51OrderRec(o, g);
            if (o.dishId) rec.dishId = o.dishId;
            if (o.paid) rec.payments = Math.max(rec.payments, 1);
            if (o.inventoryDeducted) rec.stockDeduct = Math.max(rec.stockDeduct, 1);
            if (o.state) { rec.state = o.state; if (rec.states.indexOf(o.state) === -1) rec.states.push(o.state); }
          } catch (eR) {}
        }
        out.ok = true;
      } catch (e) { out.err = String(e); }
      return out;
    }

    function m51TuneCookJob(j, s, g) {
      var o = g.m51; if (!o || o.cookTuned) return;
      o.cookTuned = true; o.chefId = s.id;
      var cs = m51CookStat(s);
      var sec = m51CookSeconds(cs);
      var eff = m51RoleEff(s.role);
      o.cookSeconds = sec;
      o.chefRole = s.role;
      j.totalTicks = Math.max(1, sec / eff);
      j.progress = 0;
    }
    function m51TuneDeliverJob(j, s, g) {
      var o = g.m51; if (!o || o.deliverTuned) return;
      o.deliverTuned = true; o.serverId = s.id;
      var eff = m51RoleEff(s.role);
      var est = 0;
      try {
        var inst = instByUid(j.targetUid);
        if (inst) {
          var acc = instAccess(inst), st = walkableNear(Math.round(s.x), Math.round(s.y), null), bestLen = 99;
          for (var i = 0; i < acc.length; i++) {
            if (!canWalk(acc[i][0], acc[i][1], null)) continue;
            var p = bfsPath(st.x, st.y, acc[i][0], acc[i][1], null);
            if (p && p.length < bestLen) bestLen = p.length;
          }
          if (bestLen < 99) est = bestLen / 2.8;
        }
      } catch (e) {}
      var target = m51DeliverSeconds(est);
      o.deliverSeconds = target;
      j.totalTicks = Math.max(0.5, (target - est) / eff);
      j.progress = 0;
    }
    /* M5.8 — 멀티 포지션 폐지: 요리사(chef)=조리 전담 · 콩이(server)=주문접수/픽업/서빙 전담
       (단, 구형 저장·셰프 미고용 상태에선 조리 작업의 requiredRole 을 'server' 로 두어 폴백 조리) */
    function m51MultiAssign() { /* no-op (M5.8) */ }
    function m51ServeNow(g, o) {
      /* M6.1.1 — 결제·서빙 전 floorId+zoneId+instUid+유효 주문 검증 (유령 결제 0) */
      var tblS = o && o.tableUid ? instByUid(o.tableUid) : null;
      if (!o || !tblS || !m51TableAt(tblS) || !m51TargetOk(g, tblS, o.zoneId) || m51GuestFloorOf(g) !== m51FloorOf(tblS) || g.serviceZoneId !== o.zoneId || !o.dishId || !o.orderId) {
        m51Stat611('ghostServeBlocked', { where: 'serveNow', gid: g.id, gf: m51GuestFloorOf(g), tf: tblS ? m51FloorOf(tblS) : -1, su: g.serviceUid, tu: o && o.tableUid, sz: g.serviceZoneId, oz: o && o.zoneId });
        try { m51Cancel(g, o); } catch (eSg) {}
        return;
      }
      var dish = m51DishById(o.dishId);
      if (!dish) { m51Finish(g); return; }
      var rec = m51OrderRec(o, g);
      if (!o.paidOrderId) o.paidOrderId = g.id + '#' + o.orders;
      var q = o.substitute ? 'normal' : m51Quality(o.chefId ? m51CookStat(staffById(o.chefId)) : 0, dish.min);
      o.quality = q;
      var z = o.zoneId ? zoneById(o.zoneId) : null;
      var fee = m51DishRevenue(dish, q, z);
      /* orderId 기준 결제 1회 보장 (중복 호출/중복 완료/재로드에도 2중 결제 0) — M6.1.2 영속 멱등 가드 */
      var alreadyPaid = !!(o.paid || m51PaidMarked(rec.orderId));
      if (!alreadyPaid && o.paidOrderId === rec.orderId && rec.payments < 1) {
        rec.payments++;
        o.paid = true; o.paidAt = G.gameTime;
        m51MarkPaid(rec.orderId, g, fee);
        m51Stat612('payments', { orderId: rec.orderId, gid: g.id, fee: fee });
        m51Debug.payments = (m51Debug.payments || 0) + 1;
        g.svcPaid = true;
        try { addRevenue('restaurant', fee); } catch (e) { G.cash += fee; G.daily.rev.restaurant = (G.daily.rev.restaurant || 0) + fee; }
        g.paid += fee;
        if (g.svcOk.indexOf('restaurant') === -1) g.svcOk.push('restaurant');
        G.stats.restaurantServed = (G.stats.restaurantServed || 0) + 1;
        m51RecordWeek(dish, fee);
        try { addFloat((g.x + 0.5) * TILE, g.y * TILE, '+' + fee + '원', '#2f9e7f'); } catch (e2) {}
      } else if (alreadyPaid) {
        o.paid = true;
        m51Stat612('payGuarded', { orderId: rec.orderId, gid: g.id });
      }
      var bonusSat = q === 'super' ? 12 : q === 'tasty' ? 8 : 5;
      g.satisfaction = Math.min(100, g.satisfaction + bonusSat);
      /* M6.2.2 — svcOk 완료 시점의 체감 만족도를 즉시 기록(틱 스캔 지연·손님 조기 퇴장 누락 방지) */
      try { if (typeof window.__m62SvcDone === 'function') window.__m62SvcDone(g, 'restaurant', g.satisfaction); } catch (e62svc) {}
      var eatSec = m51EatSeconds(q);
      m51PushState(o, g, 'SERVED');
      m51PushState(o, g, 'PAID');
      o.phase = M51_PHASE.EAT; o.eatMax = eatSec; o.eatT = eatSec; o.servedAt = G.gameTime;
      o.claim = null; o.carriedBy = null;
      g.state = 'using'; g.serviceType = 'restaurant'; g.timer = eatSec; g.timerMax = eatSec;
      g.bubble = q === 'super' ? '😋 진짜 맛있어요!' : q === 'tasty' ? '😋 맛있어요!' : '🙂 잘 먹을게요!';
      g.bubbleT = 2;
      try { if (typeof AudioFX !== 'undefined') AudioFX.play('ding'); } catch (e3) {}
      try { if (o.serverId && window.__HA_M58__ && window.__HA_M58__.kongEvent) window.__HA_M58__.kongEvent(o.serverId, 'serve'); } catch (e4) {}
      m51Say('kong', 'served', g.x, g.y, o.serverId || null);
      m51Debug.serves++; m51Debug.lastServe = { at: G.gameTime, gid: g.id, orderId: o.orderId, dishId: dish.id, dishName: dish.name, star: dish.star, dishStar: dish.star, quality: q, fee: fee, substitute: !!o.substitute, orders: o.orders };
    }
    function m51Finish(g) {
      var o = g.m51;
      g.m51 = null;
      g.timer = 0;
      try { finishServiceUse(g); } catch (e0) {}
      try { guestAfterService(g); } catch (e1) { try { startExit(g); } catch (e2) {} }
    }
    function m51Cancel(g, o) {
      if (o) {
        try { m51PushState(o, g, 'CANCELLED'); } catch (eSC) {}
        if (o.claim) { try { m51ClaimPush(o, g, 'release', o.claim.jobKind, o.claim.staffId); } catch (eCL) {} o.claim = null; }
        o.carriedBy = null; o.hold = null;
      }
      g.satisfaction = Math.max(0, g.satisfaction - 15);
      var fame = m51FameDelta(-1);
      m51TryQuote('fail', g);
      g.bubble = '😠 주문 취소!'; g.bubbleT = 2.4;
      m51DropGuestJobs(g);
      m51Debug.cancels++; m51Debug.lastCancel = { at: G.gameTime, gid: g.id, waitT: Math.round(o.waitT * 10) / 10, satisfaction: g.satisfaction, fame: fame, dishId: o.dishId };
      g.m51 = null; g.timer = 0;
      try { finishServiceUse(g); } catch (e0) {}
      try { startExit(g); } catch (e1) {}
    }
    function m51AfterEat(g, o) {
      if (o.quality === 'super') {
        m51FameDelta(+1);                     // 진짜 맛있음 → 명성 ↑
        m51TryQuote('super', g);
      }
      if (o.orders < 2) {
        var p = m51ExtraChance(o.quality, m51QueueWaitSec());
        if (rng() < p) {
          o.orders += 1; o.phase = M51_PHASE.ORDER; o.waitT = 0; o.imp20 = false; o.down25 = false;
          o.dishId = null; o.dishStar = 0; o.substitute = false; o.quality = null;
          o.cookJobId = null; o.cookStationUid = null; o.cookTuned = false; o.chefId = null; o.cookSeconds = null;
          o.deliverJobId = null; o.deliverTuned = false; o.serverId = null; o.deliverSeconds = null;
          o.eatT = 0; o.eatMax = 0; o.orderStartAt = G.gameTime;
          o.orderId = g.id + '#' + o.orders; o.state = ''; o.hold = null; o.claim = null;
          o.orderJobId = null; o.pickupJobId = null; o.carriedBy = null; o.paidOrderId = null;
          o.paid = false; o.inventoryDeducted = false; o.paidAt = 0;
          m51PushState(o, g, 'ORDERED');
          g.state = 'm51'; g.timer = 0; g.timerMax = 0;
          g.bubble = '🍽️ 이 맛, 한 번 더요!'; g.bubbleT = 2.4;
          m51TryQuote('extra', g);
          m51Debug.extras++; m51Debug.lastExtra = { at: G.gameTime, gid: g.id, orders: o.orders };
          return;
        }
      }
      m51Finish(g);
    }

    function m51ChefTick(dt) {
      if (!G || !G.staff || !G.staff.length) return;
      var i;
      for (i = 0; i < G.staff.length; i++) {
        var sq = G.staff[i];
        if (sq && sq.role !== 'chef' && sq.m58Chef) sq.m58Chef = null;
        if (sq && sq.role !== 'server' && sq.m58carry) sq.m58carry = false;
      }
      var chefs = [];
      for (i = 0; i < G.staff.length; i++) if (G.staff[i] && G.staff[i].role === 'chef') chefs.push(G.staff[i]);
      if (!chefs.length) return;
      var stns = m51ChefStations();
      for (i = 0; i < chefs.length; i++) {
        var s = chefs[i];
        /* M6.1.1 — 요리사 층 컨텍스트 고정(층별 주방) */
        try { if (typeof window !== 'undefined' && window.__HA_M61__ && __HA_M61__.ready && __HA_M61__.ready() && __HA_M61__.useFloor && typeof s.floor === 'number' && (__HA_M61__.ctx() | 0) !== (s.floor | 0)) __HA_M61__.useFloor(s.floor | 0); } catch (eC) {}
        var stnUid = null;
        if (s.jobId) {
          var j = jobById(s.jobId);
          if (j && j.m51 === 'cook') stnUid = j.targetUid;
        }
        if (!stnUid && stns.length) {
          var used = {};
          for (var q = 0; q < chefs.length; q++) {
            if (q === i) continue;
            if (chefs[q].m58Chef && chefs[q].m58Chef.stationUid) used[chefs[q].m58Chef.stationUid] = 1;
          }
          var pickS = null;
          var chF = (typeof s.floor === 'number') ? (s.floor | 0) : 0;
          for (var k = 0; k < stns.length; k++) { if ((typeof stns[k].floorId === 'number' && (stns[k].floorId | 0) !== chF)) continue; if (!used[stns[k].uid]) { pickS = stns[k]; break; } }
          if (!pickS) { for (var k2 = 0; k2 < stns.length; k2++) if ((typeof stns[k2].floorId !== 'number' ? 0 : (stns[k2].floorId | 0)) === chF) { pickS = stns[k2]; break; } }
          if (pickS) stnUid = pickS.uid;
        }
        if (!stnUid) { s.m58Chef = null; continue; }
        var inst = instByUid(stnUid);
        if (!inst) { s.m58Chef = null; continue; }
        var pl = m51StationPlanCached(inst);
        if (!pl) { s.m58Chef = null; continue; }
        var f = m51FrontVec(inst.rot || 0);
        s.m58Chef = { stationUid: stnUid, wx: pl.wx, wz: pl.wz, vslot: pl.insideMode !== 'cell', insideCell: pl.insideCell || null };
        s.facing = { x: f[0], y: f[1] };
        /* 안쪽 셀이 실제 보행 칸(오픈 주방)이면 그 칸으로 걸어가 상주. 벽 밀착이면 가상 슬롯 상주(이동 없음) */
        if (pl.insideMode === 'cell' && pl.insideCell && !s.jobId) {
          var tx = pl.insideCell[0], ty = pl.insideCell[1];
          var nearC = Math.abs(s.x - tx) <= 0.5 && Math.abs(s.y - ty) <= 0.5;
          if (!nearC) {
            if (!s.path || !s.path.length) {
              var st0 = walkableNear(Math.round(s.x), Math.round(s.y), null);
              var p0 = st0 ? bfsPath(st0.x, st0.y, tx, ty, null) : null;
              if (p0 && p0.length) s.path = p0;
              else if (p0 && p0.length === 0) { s.x = tx; s.y = ty; s.path = []; }
            }
            if (s.path && s.path.length) moveEntity(s, dt, 2.7);
            if (Math.abs(s.x - tx) <= 0.12 && Math.abs(s.y - ty) <= 0.12) { s.x = tx; s.y = ty; s.path = []; }
          } else if (s.path && s.path.length) { s.path = []; }
        }
      }
    }
    function m51SyncKongCarry() {
      if (!G || !G.staff) return;
      for (var i = 0; i < G.staff.length; i++) { var s = G.staff[i]; if (s && s.role === 'server' && s.m58carry) s.m58carry = false; }
      for (var gi = 0; gi < G.guests.length; gi++) {
        var o = G.guests[gi] && G.guests[gi].m51; if (!o) continue;
        if (o.phase !== M51_PHASE.DELIVER) continue;
        var sid = o.serverId || o.carriedBy || null;
        if (sid) { var st = staffById(sid); if (st && st.role === 'server') st.m58carry = true; }
      }
    }

    function m51Tick(dt) {
      if (!G || !G.guests) return;
      m51EnsureWeek();
      if (dt === undefined || dt === null) dt = 0;
      var i, g, o;
      for (i = 0; i < G.guests.length; i++) {
        g = G.guests[i]; o = g.m51;
        if (!o) continue;
        /* M5.9 — 컷신 연출 손님(렌더 전용)은 실제 주문/정산/명성에 영향을 주지 않는다 */
        if (g.m53cut || String(g.id).indexOf('c53_') === 0) continue;
        /* M6.1.1 — 손님 층 컨텍스트 고정 */
        try { if (window.__HA_M61__ && __HA_M61__.ready && __HA_M61__.ready() && __HA_M61__.useFloor && (__HA_M61__.ctx() | 0) !== m51GuestFloorOf(g)) __HA_M61__.useFloor(m51GuestFloorOf(g)); } catch (eCtx) {}
        if (!o.orderId) o.orderId = g.id + '#' + o.orders;
        if (o.phase === M51_PHASE.WALK) {
          var arrived = moveEntity(g, dt, 2.3);
          if (arrived) {
            /* M6.1.1 — 도착층·대상·예약 검증 전에는 착석·주문 말풍선·결제 금지 */
            var tblW = instByUid(o.tableUid);
            var tfW = tblW ? m51FloorOf(tblW) : -1;
            var okW = !!tblW && m51TargetOk(g, tblW, o.zoneId) && m51GuestFloorOf(g) === tfW && g.serviceZoneId === o.zoneId;
            if (!okW) {
              m51Stat611('reroutes', { where: 'walkArrive', gid: g.id, gf: m51GuestFloorOf(g), tf: tfW, su: g.serviceUid, tu: o.tableUid, sz: g.serviceZoneId, oz: o.zoneId, okTarget: tblW ? m51TargetOk(g, tblW, o.zoneId) : false });
              var pW = (tblW && m51TargetOk(g, tblW, o.zoneId)) ? m51SeatPath(g, tblW, o.seat) : null;
              if (pW && (pW.length > 0 || (tblW && m51GuestFloorOf(g) === tfW))) { g.path = pW; continue; }
              m51Stat611('cancelGuard', { where: 'walkArrive', gid: g.id, gf: m51GuestFloorOf(g), tf: tfW, su: g.serviceUid, tu: o.tableUid, sz: g.serviceZoneId, oz: o.zoneId });
              m51Cancel(g, o); continue;
            }
            o.phase = M51_PHASE.ORDER; o.waitT = 0; o.orderStartAt = G.gameTime; o.hold = null;
            g.path = []; g.state = 'm51';
            g.bubble = '🍽️ 주문할게요!'; g.bubbleT = 2;
            m51PushState(o, g, 'ORDERED');
          }
          continue;
        }
        /* M6.1.1 — 주문 이후(ORDER·COOK·READY·DELIVER)도 테이블 층·대상 검증: 불일치 시 서빙 job·결제 없이 재경로/취소 */
        if (o.phase !== M51_PHASE.EAT) {
          var tblG = instByUid(o.tableUid);
          var okG = !!tblG && m51TargetOk(g, tblG, o.zoneId) && m51GuestFloorOf(g) === m51FloorOf(tblG) && g.serviceZoneId === o.zoneId;
          if (!okG) {
            m51Stat611('ghostBlocked');
            try { m51DropGuestJobs(g); } catch (eDG) {}
            if (o.claim) { try { m51ClaimPush(o, g, 'release', o.claim.jobKind, o.claim.staffId); } catch (eCl) {} o.claim = null; }
            o.phase = M51_PHASE.WALK; o.hold = null; o.orderJobId = null; o.pickupJobId = null; o.deliverJobId = null; o.cookJobId = null;
            var pG = (tblG && m51TargetOk(g, tblG, o.zoneId)) ? m51SeatPath(g, tblG, o.seat) : null;
            if (pG) { g.path = pG; g.state = 'm51'; g.timer = 0; continue; }
            m51Stat611('cancelGuard', { where: 'phase', gid: g.id, phase: o.phase, gf: m51GuestFloorOf(g), tf: tblG ? m51FloorOf(tblG) : -1, su: g.serviceUid, tu: o.tableUid, sz: g.serviceZoneId, oz: o.zoneId, zt: tblG ? m51TargetOk(g, tblG, o.zoneId) : false });
            m51Cancel(g, o); continue;
          }
        }
        if (o.phase !== M51_PHASE.EAT) {
          if (!o.hold) {
            o.waitT += dt;
            if (o.waitT >= 20 && !o.imp20) { o.imp20 = true; m51TryQuote('imp', g); }
            if (o.waitT >= 25 && !o.down25) {
              o.down25 = true;
              g.satisfaction = Math.max(0, g.satisfaction - 5);
              g.bubble = '⏳ 오래 기다렸어요'; g.bubbleT = 2;
            }
            if (o.waitT > 30) { m51Cancel(g, o); continue; }
          }
        }
        if (o.phase === M51_PHASE.ORDER) {
          /* ORDERED — 콩이(서버)만 주문 접수 */
          if (m51HasRole('server') < 1) {
            m51Hold(o, g, 'no_server', '🐰 서빙 담당 콩이가 없어요 — 주문을 잠시 기다려요! [콩이 부르기]를 눌러 주세요', '🐰 콩이 없어요');
            continue;
          }
          var tj = o.orderJobId ? jobById(o.orderJobId) : null;
          var ordSid = o.claim ? o.claim.staffId : null;
          if (o.orderJobId && !tj) {
            /* 주문 접수 완료 → COOKING */
            if (o.claim) { m51ClaimPush(o, g, 'release', o.claim.jobKind, o.claim.staffId); o.claim = null; }
            o.orderJobId = null; o.hold = null;
            o.phase = M51_PHASE.COOK;
            m51PushState(o, g, 'COOKING');
            m51Say('kong', 'order', g.x, g.y, ordSid);
            continue;
          }
          if (tj) {
            m51SyncClaim(o, g, tj, 'take');
            o.hold = null;
            continue;
          }
          var tbl0 = instByUid(o.tableUid);
          if (!tbl0) { m51Finish(g); continue; }
          var jt = enqueueJob('serve', tbl0.uid, o.zoneId, { guestId: g.id });
          if (jt.m51) { o.orderJobId = jt.id; continue; }
          jt.m51 = 'take'; jt.requiredRole = 'server'; jt.totalTicks = 0.45; jt.progress = 0;
          o.orderJobId = jt.id; o.claim = null; o.hold = null;
          continue;
        }
        if (o.phase === M51_PHASE.COOK) {
          var cj = o.cookJobId ? jobById(o.cookJobId) : null;
          if (o.cookJobId && !cj) {
            var stnNow = o.cookStationUid ? instByUid(o.cookStationUid) : null;
            o.cookJobId = null;
            if (o.claim) { m51ClaimPush(o, g, 'release', o.claim.jobKind, o.claim.staffId); o.claim = null; }
            if (!stnNow) {
              /* 조리대 철거 → 다른 조리대로 재배정 */
              o.cookStationUid = null; o.cookTuned = false; o.chefId = null;
            } else {
              /* 조리 완료 → READY (요리사는 READY까지만 · 픽업대 핸드오프) */
              o.phase = M51_PHASE.READY;
              o.hold = null;
              m51PushState(o, g, 'READY');
              var sszH = instSize(stnNow);
              /* M5.9 — 「조리 완료!」 말풍선은 요리사 머리 위 고정 앵커(꼬리)로 */
              var chefDoneId = o.chefId || (cj && cj.assignedStaffId) || null;
              var saidDone = m51Say('chef', 'done', stnNow.x + sszH.w / 2, stnNow.y + sszH.h / 2, chefDoneId);
              if (!saidDone) { g.bubble = '🧑‍🍳 조리 완료!'; g.bubbleT = 1.6; }
              m51Say('chef', 'handoff', stnNow.x + sszH.w / 2, stnNow.y + sszH.h / 2, chefDoneId);
              continue;
            }
          }
          if (!o.dishId) {
            var stat = m51BestCookStat();
            var dish = m51PickDish(stat);
            if (!dish) { o.hold = null; continue; }   /* 요리 스탯 없음 → 대기 (30초 후 취소) */
            var b = m51BudgetState();
            var sub = false;
            var dedAlready = m51DeductMarked(o.orderId);
            if (b.stock <= 0) {
              var low = [];
              for (var k = 0; k < M51_DISHES.length; k++) if (M51_DISHES[k].star === 1 && M51_DISHES[k].min <= stat) low.push(M51_DISHES[k]);
              if (low.length) { dish = low[Math.floor(rng() * low.length) % low.length]; sub = true; }
            } else if (!dedAlready) { b.stock -= 1; m51BudgetSave(b); m51MarkDeducted(o.orderId, g, dish.id); }
            o.dishId = dish.id; o.dishStar = dish.star; o.substitute = sub;
            o.inventoryDeducted = !sub && (dedAlready || m51DeductMarked(o.orderId));
            var rec0 = m51OrderRec(o, g); rec0.dishId = dish.id; if (o.inventoryDeducted) rec0.stockDeduct = Math.max(1, rec0.stockDeduct);
            if (!dedAlready && o.inventoryDeducted) {
              m51Debug.stockDeducts = (m51Debug.stockDeducts || 0) + 1;
              m51Stat612('stockDeducts', { orderId: o.orderId, gid: g.id, dishId: dish.id });
            } else if (dedAlready) {
              m51Stat612('stockGuarded', { orderId: o.orderId, gid: g.id });
            }
          }
          if (!o.cookJobId) {
            var useChef = m51HasRole('chef') > 0 && m51ChefStations().length > 0;
            if (!useChef && m51HasRole('server') < 1) {
              m51Hold(o, g, 'no_chef', '🧑‍🍳 요리사가 없어요 — 주문을 잠시 기다려요! [요리사 고용]을 눌러 주세요', '🧑‍🍳 요리사 없음');
              continue;
            }
            var stn = null;
            if (useChef) {
              var cands = m51ChefStations();
              var cz = o.zoneId ? zoneById(o.zoneId) : null;
              for (var ci = 0; ci < cands.length; ci++) {
                var c0 = cands[ci];
                if (cz && ((typeof c0.floorId === 'number' && (c0.floorId | 0) !== m51ZoneFloor(cz)) || c0.x < cz.x1 || c0.x + 1 > cz.x2 + 1 || c0.y < cz.y1 || c0.y > cz.y2)) continue;
                var pl0 = m51StationPlanCached(c0);
                if (pl0 && pl0.pickupCell) { stn = c0; break; }
              }
              if (!stn) { o.hold = null; continue; }
            } else {
              stn = m51PickCookStation(o.zoneId);
              if (!stn) { o.hold = null; continue; }
            }
            var j = enqueueJob('serve', stn.uid, o.zoneId, { guestId: g.id });
            j.m51 = 'cook';
            j.requiredRole = useChef ? 'chef' : 'server';
            j.totalTicks = 6; j.progress = 0;
            o.cookJobId = j.id; o.cookStationUid = stn.uid; o.cookTuned = false; o.chefId = null; o.claim = null;
            o.hold = null;
            continue;
          }
          if (cj) {
            m51SyncClaim(o, g, cj, 'cook');
            o.hold = null;
            if (cj.assignedStaffId && !o.cookTuned) {
              var chef = staffById(cj.assignedStaffId);
              if (chef) {
                m51TuneCookJob(cj, chef, g);
                var stnPx = instByUid(o.cookStationUid);
                if (stnPx) { var ssz = instSize(stnPx); m51Say('chef', 'cook', stnPx.x + ssz.w / 2, stnPx.y + ssz.h / 2, chef.id); }
              }
            }
          }
          continue;
        }
        if (o.phase === M51_PHASE.READY) {
          var pj = o.pickupJobId ? jobById(o.pickupJobId) : null;
          if (o.pickupJobId && !pj) {
            /* 픽업 완료 → DELIVER (콩이가 접시를 들고 이동) */
            if (o.claim) { m51ClaimPush(o, g, 'release', o.claim.jobKind, o.claim.staffId); o.claim = null; }
            o.pickupJobId = null;
            o.deliverJobId = null; o.deliverTuned = false;
            o.phase = M51_PHASE.DELIVER;
            o.hold = null;
            var stnK = o.cookStationUid ? instByUid(o.cookStationUid) : null;
            m51Say('kong', 'move', stnK ? stnK.x + 0.5 : g.x, stnK ? stnK.y + 0.5 : g.y, o.serverId || o.carriedBy || null);
            try { if (o.serverId && window.__HA_M58__ && window.__HA_M58__.kongEvent) window.__HA_M58__.kongEvent(o.serverId, 'pickup'); } catch (eK0) {}
            continue;
          }
          if (pj) {
            m51SyncClaim(o, g, pj, 'pickup');
            if (pj.assignedStaffId) {
              if (!o.carriedBy) {
                o.carriedBy = pj.assignedStaffId; o.serverId = pj.assignedStaffId;
                m51PushState(o, g, 'CLAIMED');
              }
              o.hold = null;
            } else {
              o.carriedBy = null;
              if (m51HasRole('server') < 1) m51Hold(o, g, 'no_server', '🐰 서빙 담당 콩이가 없어요 — 주문을 잠시 기다려요! [콩이 부르기]를 눌러 주세요', '🐰 콩이 없어요');
            }
            continue;
          }
          if (m51HasRole('server') < 1) {
            m51Hold(o, g, 'no_server', '🐰 서빙 담당 콩이가 없어요 — 주문을 잠시 기다려요! [콩이 부르기]를 눌러 주세요', '🐰 콩이 없어요');
            continue;
          }
          var stnP2 = o.cookStationUid ? instByUid(o.cookStationUid) : null;
          if (!stnP2) {
            var cl2 = m51ChefStations();
            var cz2 = o.zoneId ? zoneById(o.zoneId) : null;
            for (var c2 = 0; c2 < cl2.length; c2++) {
              if (cz2 && ((typeof cl2[c2].floorId === 'number' && (cl2[c2].floorId | 0) !== m51ZoneFloor(cz2)) || cl2[c2].x < cz2.x1 || cl2[c2].x > cz2.x2 || cl2[c2].y < cz2.y1 || cl2[c2].y > cz2.y2)) continue;
              var pl2 = m51StationPlanCached(cl2[c2]);
              if (pl2 && pl2.pickupCell) { stnP2 = cl2[c2]; break; }
            }
            if (!stnP2) stnP2 = m51PickCookStation(o.zoneId);
            if (stnP2) o.cookStationUid = stnP2.uid;
          }
          if (!stnP2) { o.hold = null; continue; }
          var jp = enqueueJob('serve', stnP2.uid, o.zoneId, { guestId: g.id });
          if (jp.m51) { o.pickupJobId = jp.id; continue; }
          jp.m51 = 'pickup'; jp.requiredRole = 'server'; jp.totalTicks = 0.4; jp.progress = 0;
          o.pickupJobId = jp.id; o.claim = null; o.hold = null;
          continue;
        }
        if (o.phase === M51_PHASE.DELIVER) {
          var dj2 = o.deliverJobId ? jobById(o.deliverJobId) : null;
          if (o.deliverJobId && !dj2) {
            if (o.claim) { m51ClaimPush(o, g, 'release', o.claim.jobKind, o.claim.staffId); o.claim = null; }
            o.deliverJobId = null;
            m51ServeNow(g, o);
            continue;
          }
          if (dj2) {
            m51SyncClaim(o, g, dj2, 'deliver');
            if (dj2.assignedStaffId) {
              if (!o.serverId) o.serverId = dj2.assignedStaffId;
              if (!o.deliverTuned) {
                var srv = staffById(dj2.assignedStaffId);
                if (srv) m51TuneDeliverJob(dj2, srv, g);
              }
            }
            o.hold = null;
            continue;
          }
          var tbl2 = instByUid(o.tableUid);
          if (!tbl2) { m51Finish(g); continue; }
          if (m51HasRole('server') < 1) {
            m51Hold(o, g, 'no_server', '🐰 서빙 담당 콩이가 없어요 — 주문을 잠시 기다려요! [콩이 부르기]를 눌러 주세요', '🐰 콩이 없어요');
            continue;
          }
          var jd = enqueueJob('serve', tbl2.uid, o.zoneId, { guestId: g.id });
          if (jd.m51) { o.deliverJobId = jd.id; continue; }
          jd.m51 = 'deliver'; jd.requiredRole = 'server'; jd.totalTicks = 3; jd.progress = 0;
          o.deliverJobId = jd.id; o.deliverTuned = false; o.claim = null; o.hold = null;
          continue;
        }
        if (o.phase === M51_PHASE.EAT) {
          o.eatT -= dt; g.timer = Math.max(0, o.eatT);
          if (o.eatT <= 0) m51AfterEat(g, o);
        }
      }
      try { m51ChefTick(dt); } catch (eCT) {}
      try { m51SyncKongCarry(); } catch (eKC) {}
    }

    /* base updateGuests / rollDay 래핑 */
    try {
      if (typeof updateGuests === 'function') {
        var __m51UpdateGuests = updateGuests;
        updateGuests = function (dt) {
          try { m51AdoptGuests(); } catch (e0) {}
          /* M6.1.1 — m51 식사 중(g.state='using') 손님을 base 'using' 결제/종료 분기가 이중 처리하지 않게 이번 틱만 'm51' 로 */
          var m51Flipped = [];
          try { for (var fi = 0; fi < G.guests.length; fi++) { var fg = G.guests[fi]; if (fg && fg.m51 && fg.state === 'using') { fg.state = 'm51'; m51Flipped.push(fg); } } } catch (eFl) {}
          try { __m51UpdateGuests(dt); } catch (eUGx) { try { for (var fr0 = 0; fr0 < m51Flipped.length; fr0++) if (m51Flipped[fr0].m51 && m51Flipped[fr0].state === 'm51') m51Flipped[fr0].state = 'using'; } catch (eF0) {} throw eUGx; }
          try { for (var fr = 0; fr < m51Flipped.length; fr++) { var fg2 = m51Flipped[fr]; if (fg2.m51 && fg2.state === 'm51') fg2.state = 'using'; } } catch (eFr) {}
          try { m51Tick(dt); } catch (e1) {}
        };
      }
    } catch (eUG) {}
    /* M5.8 — jobApproach 확장: 요리사(chef)=조리대 안쪽 셀/가상 슬롯 · 콩이 픽업=바깥 픽업 셀 */
    try {
      if (typeof jobApproach === 'function') {
        var __m51JobApproach0 = jobApproach;
        jobApproach = function (job, staff) {
          try {
            if (job && job.m51 && staff) {
              if (job.m51 === 'cook' && staff.role === 'chef') {
                var stnC = instByUid(job.targetUid);
                if (!stnC) return null;
                var pc = m51StationPlanCached(stnC);
                if (!pc) return null;
                if (pc.insideMode === 'cell' && pc.insideCell) {
                  var stC = walkableNear(Math.round(staff.x), Math.round(staff.y), null);
                  if (!stC) return null;
                  var pathC = bfsPath(stC.x, stC.y, pc.insideCell[0], pc.insideCell[1], null);
                  if (pathC) return { path: pathC, stand: { x: pc.insideCell[0], y: pc.insideCell[1] } };
                  return null;
                }
                /* 벽 밀착 가상 슬롯: 이미 조리대 안쪽 상주 → 이동 없이 바로 조리 시작 */
                return { path: [], stand: null };
              }
              if (job.m51 === 'pickup') {
                var stnP = instByUid(job.targetUid);
                if (!stnP) return null;
                var pp = m51StationPlanCached(stnP);
                if (!pp || !pp.pickupCell) return null;
                var stP = walkableNear(Math.round(staff.x), Math.round(staff.y), null);
                if (!stP) return null;
                var pathP = bfsPath(stP.x, stP.y, pp.pickupCell[0], pp.pickupCell[1], null);
                if (!pathP) return null;
                return { path: pathP, stand: { x: pp.pickupCell[0], y: pp.pickupCell[1] } };
              }
            }
          } catch (eJA) {}
          return __m51JobApproach0.apply(this, arguments);
        };
      }
    } catch (eJA0) {}
    try {
      if (typeof rollDay === 'function') {
        var __m51RollDay = rollDay;
        rollDay = function () {
          var rep = __m51RollDay.apply(this, arguments);
          try { m51Debug.lastBudget = m51OnNewDay(); } catch (e0) {}
          return rep;
        };
      }
    } catch (eRD) {}
    try {
      if (typeof hireStaff === 'function') {
        var __m51HireStaff = hireStaff;
        hireStaff = function () {
          var s = __m51HireStaff.apply(this, arguments);
          if (s) { try { m51WorldBurst(s.x, s.y, m51RarityOfStaff(s)); } catch (e0) {} }
          return s;
        };
      }
    } catch (eHS) {}
    function m51RarityOfStaff(s) {
      try {
        if (s && s.m50Sp && window.__HA_M50__ && window.__HA_M50__.species) {
          var arr = window.__HA_M50__.species();
          for (var i = 0; i < arr.length; i++) if (arr[i].id === s.m50Sp) return arr[i].star;
        }
      } catch (e) {}
      return s ? clamp(Math.round(s.skill || 1), 1, 5) : 1;
    }
    // 세트/방 설치 공통 임팩트 (수동 세트 설치에도 같은 타격감 — 튜토리얼 바로 설치는 감상 타임이 이어받음)
    try {
      if (typeof m43ApplyPreset === 'function') {
        var __m51ApplyPreset = m43ApplyPreset;
        m43ApplyPreset = function (p, rect) {
          var res = __m51ApplyPreset.apply(this, arguments);
          try {
            if (res && res.zone && p && p.zone && !m51Show.active) {
              var z = res.zone, cx = (z.x1 + z.x2 + 1) / 2, cz = (z.y1 + z.y2 + 1) / 2;
              var rr = Math.max(z.x2 - z.x1 + 1, z.y2 - z.y1 + 1) / 2 + 0.55;
              if (!(m51LastImpact && Date.now() - m51LastImpact.at < 900 && Math.abs(m51LastImpact.cx - cx) < 0.2 && Math.abs(m51LastImpact.cz - cz) < 0.2)) {
                m51AddImpact(cx, cz, rr, 'install', (p.emoji || '✨') + ' ' + p.name + ' 완성!');
                m51PlayChime();
              }
            }
          } catch (e0) {}
          return res;
        };
      }
    } catch (eAP) {}

    /* ---------------- 7) Canvas 2D 오버레이 (빈 테이블 · 접시 · 운반 · 대기 아이콘 · 임팩트) ---------------- */
    function m51BaseItemId(id) { try { var d = ITEM_BY_ID[id]; return (d && d.baseItemId) ? d.baseItemId : id; } catch (e) { return id; } }
    function m51TableGeo(inst) {
      var base = m51BaseItemId(inst.itemId);
      if (base === 'RES02') return { w: 0.66, h: 0.44, cy: -0.375, vslots: [[-0.24, -0.14], [0.24, -0.14], [-0.24, 0.13], [0.24, 0.13]], dish: 0.44 };
      return { w: 0.36, h: 0.27, cy: -0.344, vslots: [[-0.155, -0.05], [0.155, 0.055]], dish: 0.34 };
    }
    var m51DrawDebug = { tables: [], stations: [], carries: 0, quotes: 0, impacts: 0, frame: 0 };
    var m51Frame = { tables: [], stations: [], carries: 0 };

    function m51DrawTable(a) {
      var ctx = a.ctx, inst = a.inst, ppu = a.cam.ppu, sx = a.sx, sy = a.sy;
      if (!m51TableAt(inst)) return;
      var geo = m51TableGeo(inst);
      var cx = sx, cy = sy + geo.cy * ppu;
      var rx = geo.w * ppu, ry = geo.h * ppu;
      if (cx + rx < -30 || cx - rx > a.W + 30 || cy + ry < -30 || cy - ry > a.H + 30) return;
      ctx.save();
      // 깨끗한 크림 식탁보 (빈 테이블 원칙 — 아틀라스에 그려진 접시/컵을 가린다)
      ctx.beginPath(); ctx.ellipse(cx, cy, rx, ry, 0, 0, Math.PI * 2);
      ctx.fillStyle = '#fff7e8'; ctx.fill();
      ctx.lineWidth = Math.max(1, ppu * 0.022); ctx.strokeStyle = 'rgba(208,170,112,0.9)'; ctx.stroke();
      ctx.beginPath(); ctx.ellipse(cx, cy, rx * 0.82, ry * 0.8, 0, 0, Math.PI * 2);
      ctx.lineWidth = Math.max(0.8, ppu * 0.012); ctx.strokeStyle = 'rgba(226,185,85,0.42)'; ctx.stroke();
      // 작은 레이스 점 장식
      ctx.fillStyle = 'rgba(226,185,85,0.55)';
      for (var q = 0; q < 10; q++) {
        var ang = (q / 10) * Math.PI * 2;
        ctx.beginPath(); ctx.arc(cx + Math.cos(ang) * rx * 0.9, cy + Math.sin(ang) * ry * 0.9, Math.max(0.8, ppu * 0.016), 0, Math.PI * 2); ctx.fill();
      }
      // 식탁 위 접시(식사 중인 손님)
      var mates = m51TableGuests(inst.uid), shown = [];
      for (var i = 0; i < mates.length; i++) {
        var g = mates[i], o = g.m51;
        if (o.phase !== M51_PHASE.EAT || !o.dishId) continue;
        var slot = geo.vslots[o.seat % geo.vslots.length];
        var px = cx + slot[0] * ppu, py = cy + slot[1] * ppu;
        var img = m51DishImg(o.dishId);
        var sz = geo.dish * ppu;
        if (img && img.complete && img.naturalWidth) { try { ctx.drawImage(img, px - sz / 2, py - sz * 0.62, sz, sz * 0.78); } catch (eD) {} }
        // 먹는 중 진행 링 + 반짝이
        var frac = o.eatMax > 0 ? clamp(1 - o.eatT / o.eatMax, 0, 1) : 0;
        ctx.beginPath(); ctx.arc(px, py, Math.max(6, sz * 0.36), -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * frac);
        ctx.strokeStyle = o.quality === 'super' ? '#f2b03e' : o.quality === 'tasty' ? '#ef8b4a' : '#7fbf8a';
        ctx.lineWidth = Math.max(1.6, ppu * 0.03); ctx.lineCap = 'round'; ctx.stroke();
        if (o.quality === 'super' || o.quality === 'tasty') {
          var tw = (Math.sin(a.t * 6 + i) + 1) / 2;
          ctx.globalAlpha = 0.55 + 0.45 * tw; ctx.font = Math.round(Math.max(9, ppu * 0.16)) + 'px sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
          ctx.fillText('✨', px + sz * 0.42, py - sz * 0.4);
          ctx.globalAlpha = 1;
        }
        shown.push(o.dishId);
      }
      // 조리 패스에 놓인 완성 접시 (준비 완료 주문)
      ctx.restore();
      m51Frame.tables.push({ uid: inst.uid, base: m51BaseItemId(inst.itemId), cloth: true, dishes: shown });
    }
    function m51DrawStation(a) {
      var ctx = a.ctx, inst = a.inst, ppu = a.cam.ppu;
      if (!m51CookStationAt(inst)) return;
      if (inst.itemId === 'RES05') return;
      // 이 주방 설비에서 조리 중이거나 패스에 올려진 접시
      var readyDish = null, cooking = null;
      for (var i = 0; i < G.guests.length; i++) {
        var g = G.guests[i], o = g.m51; if (!o) continue;
        if (o.cookStationUid === inst.uid && (o.phase === M51_PHASE.COOK || o.phase === M51_PHASE.READY)) {
          if (o.phase === M51_PHASE.READY && !readyDish) readyDish = o;
          if (o.phase === M51_PHASE.COOK && !cooking) cooking = o;
        }
      }
      if (!readyDish && !cooking) return;
      var px = a.sx, py = a.sy - 0.72 * ppu;
      var img = readyDish ? m51DishImg(readyDish.dishId) : m51DishImg(cooking.dishId);
      var sz = 0.42 * ppu;
      if (readyDish && img && img.complete && img.naturalWidth) {
        ctx.save(); ctx.drawImage(img, px - sz / 2, py - sz / 2, sz, sz);
        var tw = (Math.sin(a.t * 6) + 1) / 2;
        ctx.globalAlpha = 0.5 + 0.5 * tw; ctx.font = Math.round(Math.max(9, ppu * 0.15)) + 'px sans-serif'; ctx.textAlign = 'center';
        ctx.fillText('✨', px + sz * 0.5, py - sz * 0.35); ctx.restore();
      }
      m51Frame.stations.push({ uid: inst.uid, ready: readyDish ? readyDish.dishId : null, cooking: cooking ? cooking.dishId : null });
    }
    function m51DrawChar(a) {
      var ctx = a.ctx, ppu = a.cam.ppu, o0 = a.o;
      if (!o0 || o0.kind !== 'staff') return;
      var s = staffById(o0.id); if (!s) return;
      var px = a.sx, py = a.sy;
      for (var i = 0; i < G.guests.length; i++) {
        var g = G.guests[i], o = g.m51; if (!o) continue;
        // 서빙 직원이 접시를 들고 식탁으로 배달 중 (M5.8: server 역할=콩이 트레이·돔으로 직접 그림 · 여기선 카운트만)
        if (o.phase === M51_PHASE.DELIVER && o.serverId === s.id && o.dishId) {
          if (s.role !== 'server') {
            var img = m51DishImg(o.dishId), sz = 0.42 * ppu;
            if (img && img.complete && img.naturalWidth) {
              ctx.save(); ctx.translate(px + 0.3 * ppu, py - 0.56 * ppu); ctx.rotate(-0.08);
              ctx.drawImage(img, -sz / 2, -sz / 2, sz, sz); ctx.restore();
            }
          }
          m51Frame.carries++;
        }
        // 조리 중인 요리사 머리 위 진행 링 + 후라이팬
        if (o.phase === M51_PHASE.COOK && o.chefId === s.id) {
          var cj = o.cookJobId ? jobById(o.cookJobId) : null;
          var frac = cj ? clamp(cj.progress / Math.max(0.01, cj.totalTicks), 0, 1) : 0;
          var hx = px, hy = py - 1.06 * ppu, rr = Math.max(9, ppu * 0.16);
          ctx.save();
          ctx.beginPath(); ctx.arc(hx, hy, rr, 0, Math.PI * 2); ctx.fillStyle = 'rgba(255,251,242,0.92)'; ctx.fill();
          ctx.strokeStyle = 'rgba(224,170,80,0.45)'; ctx.lineWidth = 2; ctx.stroke();
          ctx.beginPath(); ctx.arc(hx, hy, rr - 1.5, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * frac); ctx.strokeStyle = '#f08a2e'; ctx.lineWidth = 3; ctx.lineCap = 'round'; ctx.stroke();
          ctx.font = Math.round(rr * 1.25) + 'px sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('🍳', hx, hy + 1);
          ctx.restore();
        }
      }
    }
    function m51DrawGuestBadges(a) {
      var ctx = a.ctx, ppu = a.cam.ppu;
      for (var i = 0; i < G.guests.length; i++) {
        var g = G.guests[i], o = g.m51; if (!o) continue;
        if (o.phase === M51_PHASE.EAT) continue;
        if (o.waitT < 15) continue;
        var p = a.project(g.x + 0.5, 1.12, g.y + 0.5);
        var frac = clamp(o.waitT / 30, 0, 1);
        var col = o.waitT >= 25 ? '#e0523c' : o.waitT >= 20 ? '#e89a2e' : '#7fbf8a';
        ctx.save();
        // 대기 타이머 링
        ctx.beginPath(); ctx.arc(p.x, p.y, 11, 0, Math.PI * 2); ctx.fillStyle = 'rgba(255,251,242,0.92)'; ctx.fill();
        ctx.strokeStyle = 'rgba(120,90,60,0.18)'; ctx.lineWidth = 2.4; ctx.stroke();
        ctx.beginPath(); ctx.arc(p.x, p.y, 11, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * frac);
        ctx.strokeStyle = col; ctx.lineWidth = 3; ctx.lineCap = 'round'; ctx.stroke();
        var pulse = o.waitT >= 20 ? (1 + 0.14 * Math.sin(a.t * 8)) : 1;
        ctx.font = Math.round(13 * pulse) + 'px sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillText(o.waitT >= 25 ? '⏰' : '⏳', p.x, p.y + 1);
        ctx.restore();
      }
    }
    /* M5.9 — 대사 말풍선 렌더: 화자 머리 위 고정 앵커 + 꼬리(tail) + 안전 영역 클램프 + 동시 노출 시 세로 쌓기
     *  · 우측 UI 버튼 영역(약 52px)·하단 플로팅 팁 영역과 겹치지 않게 클램프
     *  · 측정용 로그: m51LastQuoteRects (quoteState API) */
    var m51LastQuoteRects = [];
    function m51QuoteSpeakerPos(a, q) {
      try {
        var ppu = (a.cam && a.cam.ppu) ? a.cam.ppu : 48;
        var staffId = q.staffId || null;
        var s = null;
        if (staffId && typeof staffById === 'function') s = staffById(staffId);
        if (!s && q.who === 'chef') {
          for (var i = 0; i < G.staff.length; i++) if (G.staff[i] && (G.staff[i].role === 'chef' || G.staff[i].role === 'server')) { s = G.staff[i]; break; }
        }
        if (!s && q.who === 'kong') {
          for (var j = 0; j < G.staff.length; j++) if (G.staff[j] && G.staff[j].role === 'server') { s = G.staff[j]; break; }
        }
        if (s) {
          var wx = s.x + 0.5, wz = s.y + 0.5, liftPx = 0, anchorDx = 0;
          /* 스프라이트 머리 높이(px) — iso 투영의 세로 계수(CEL)와 별개로 스프라이트는 ppu 픽셀 높이 */
          var hpx = 1.0 * ppu;
          try {
            if (s.role === 'chef' && s.m58Chef && s.m58Chef.vslot && typeof s.m58Chef.wx === 'number') { wx = s.m58Chef.wx; wz = s.m58Chef.wz; liftPx = 0.58 * 0.743 * ppu; }
            else if (s.m45Desk && s.m45Desk.inside && s.m45AtDesk && typeof s.m45Desk.wx === 'number') { wx = s.m45Desk.wx; wz = s.m45Desk.wz; liftPx = 0.26 * 0.743 * ppu; }
          } catch (eS) {}
          if (s.role === 'server') {
            /* M6.0 — 3D 콩이: 현재 방향의 아틀라스 프레임 실제 귀 끝 정점 좌표에 꼬리 앵커 */
            try {
              var V0 = (typeof window !== 'undefined') ? window.__HA_VIEW3D__ : null;
              var md = (V0 && V0.charMeta) ? V0.charMeta(s.id, 'kong') : null;
              var an = (window.__HA_M60__ && window.__HA_M60__.kongAnchorTop) ? window.__HA_M60__.kongAnchorTop(md ? md.dir : 0) : null;
              if (an) { hpx = an[1] * ppu / 96; anchorDx = an[0] * ppu / 96; }
              else hpx = 1.0 * ppu;
            } catch (eKA) { hpx = 1.0 * ppu; }
          } else if (s.role === 'chef') {
            /* M6.0 — 뮤즈 #462: '조리 완료!' 꼬리는 요리사 머리 중앙을 정확히 가리킨다 (머리 중심 y=0.468 world) */
            hpx = 0.468 * 0.743 * ppu;
          } else {
            hpx = 1.0 * ppu;
          }
          var feetP = a.project(wx, 0, wz);
          return { x: feetP.x + anchorDx, y: feetP.y - hpx - liftPx, id: s.id, role: s.role, wx: wx, wz: wz };
        }
        if (q.who === 'guest') {
          var gg = null;
          for (var k = 0; k < G.guests.length; k++) {
            var g0 = G.guests[k];
            if (!g0) continue;
            if ((q.guestId && g0.id === q.guestId) || (!q.guestId && Math.abs(g0.x - q.x) < 0.6 && Math.abs(g0.y - q.z) < 0.6)) { gg = g0; break; }
          }
          var gx = (gg ? gg.x : q.x) + 0.5, gz = (gg ? gg.y : q.z) + 0.5;
          var gfeet = a.project(gx, 0, gz);
          return { x: gfeet.x, y: gfeet.y - 0.92 * ppu, id: gg ? gg.id : null, role: 'guest', wx: gx, wz: gz };
        }
      } catch (e) {}
      var p0 = a.project((q.x || 0) + 0.5, 0, (q.z || 0) + 0.5);
      return { x: p0.x, y: p0.y - (a.cam && a.cam.ppu ? a.cam.ppu : 48), id: null, role: null };
    }
    function m51DrawQuote(a) {
      var now = m51Ms();
      for (var i = m51Quotes.length - 1; i >= 0; i--) if (now > m51Quotes[i].until) m51Quotes.splice(i, 1);
      m51LastQuoteRects = [];
      if (!m51Quotes.length) { m51Quote = null; return; }
      var ctx = a.ctx, W = a.W, H = a.H;
      var SAFE_L = 6, SAFE_R = W - 56, SAFE_TOP = 38, SAFE_BOT = H - 74;
      var list = m51Quotes.slice().sort(function (p, q) { return q.until - p.until; }).slice(0, 3);
      var placed = [];
      for (var qi = 0; qi < list.length; qi++) {
        var q = list[qi];
        var sp = m51QuoteSpeakerPos(a, q);
        var wq = q.who;
        var txt = (wq === 'guest' ? '🗨️ ' : wq === 'kong' ? '🐰 ' : '🧑‍🍳 ') + q.text;
        ctx.save();
        ctx.font = 'bold 10.5px Pretendard, sans-serif';
        var tw = Math.min(W - 24, ctx.measureText(txt).width + 18), th = 22;
        var cx = clamp(sp.x, SAFE_L + tw / 2, SAFE_R - tw / 2);
        var by = sp.y - 14 - th / 2;
        by = clamp(by, SAFE_TOP + th / 2, SAFE_BOT - th / 2);
        /* M6.0 (뮤즈 #462) — '+3원' 같은 플로팅 팁 글자와 겹치면 말풍선을 한 칸 위로 밀어 올린다 */
        var floatsObs = [];
        try {
          var ff0 = (typeof window !== 'undefined') ? window.__HA_M52_FLOATS__ : null;
          if (ff0 && ff0.length) for (var fi0 = 0; fi0 < ff0.length; fi0++) { var fr0 = ff0[fi0]; if (fr0 && fr0.text) floatsObs.push({ x0: fr0.x0, x1: fr0.x1, y0: fr0.y0, y1: fr0.y1, float: true }); }
        } catch (eFO) {}
        var tries = 0, pushedUp = 0;
        while (tries < 6) {
          var rect0 = { x0: cx - tw / 2, y0: by - th / 2, x1: cx + tw / 2, y1: by + th / 2 };
          var hit = null;
          for (var pi2 = 0; pi2 < placed.length; pi2++) {
            var b2 = placed[pi2];
            if (rect0.x0 < b2.x1 + 2 && rect0.x1 > b2.x0 - 2 && rect0.y0 < b2.y1 + 2 && rect0.y1 > b2.y0 - 2) { hit = b2; break; }
          }
          if (!hit) {
            for (var fi2 = 0; fi2 < floatsObs.length; fi2++) {
              var fb2 = floatsObs[fi2];
              if (rect0.x0 < fb2.x1 + 2 && rect0.x1 > fb2.x0 - 2 && rect0.y0 < fb2.y1 + 2 && rect0.y1 > fb2.y0 - 2) { hit = fb2; break; }
            }
          }
          if (!hit) break;
          var ny = Math.min(hit.y0 - th / 2 - 4, by - (th + 4));
          if (hit.float) pushedUp++;
          if (ny - th / 2 < SAFE_TOP) { by = hit.y1 + th / 2 + 4; break; }
          by = ny; tries++;
        }
        by = clamp(by, SAFE_TOP + th / 2, SAFE_BOT - th / 2);
        var x0 = cx - tw / 2, y0 = by - th / 2, x1 = cx + tw / 2, y1 = by + th / 2;
        var alpha = Math.max(0, Math.min(1, (q.until - now) / 300));
        ctx.globalAlpha = alpha;
        var bg = wq === 'guest' ? 'rgba(255,250,240,0.97)' : wq === 'kong' ? 'rgba(235,250,243,0.98)' : 'rgba(255,248,236,0.98)';
        var bd = wq === 'guest' ? '#e0b678' : wq === 'kong' ? '#8fd6c0' : '#e6b57a';
        var tailX = clamp(sp.x, x0 + 10, x1 - 10);
        var tailTipY = Math.min(y1 + 12, Math.max(y1 + 5, sp.y - 1));
        /* 꼬리: 말풍선 아래에서 화자 머리(앵커)를 가리킨다 */
        var tipX = clamp(sp.x, x0 + 3, x1 - 3);
        ctx.fillStyle = bg; ctx.strokeStyle = bd; ctx.lineWidth = 1.3;
        ctx.beginPath();
        ctx.moveTo(tailX - 4.5, y1 - 0.5); ctx.lineTo(tailX + 4.5, y1 - 0.5); ctx.lineTo(tipX, tailTipY); ctx.closePath(); ctx.fill(); ctx.stroke();
        ctx.beginPath(); if (ctx.roundRect) ctx.roundRect(x0, y0, tw, th, 10); else ctx.rect(x0, y0, tw, th);
        ctx.fillStyle = bg; ctx.fill(); ctx.strokeStyle = bd; ctx.lineWidth = 1.4; ctx.stroke();
        ctx.fillStyle = '#4a3528'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillText(txt, cx, by + 0.5);
        ctx.restore();
        placed.push({ x0: x0, y0: y0, x1: x1, y1: y1 });
        m51LastQuoteRects.push({ who: wq, speaker: q.speaker || wq, lineKind: q.lineKind || null, text: q.text, staffId: sp.id, role: sp.role, pushedUp: pushedUp,
          anchor: { x: Math.round(sp.x), y: Math.round(sp.y) },
          rect: { x0: Math.round(x0), y0: Math.round(y0), x1: Math.round(x1), y1: Math.round(y1) },
          tail: { x: Math.round(tailX), tipX: Math.round(tipX), tipY: Math.round(tailTipY) },
          clampedRight: x1 <= W - 54, clampedBottom: y1 <= H - 72 });
      }
      m51DrawDebug.quotes++;
    }

    /* 설치 임팩트 / 등급 버스트 파티클 */
    var m51Fx = [];
    var m51FxSeq = 0;
    var m51LastImpact = null, m51LastBurst = null;
    var M51_PARTY_COLORS = ['#ffd35a', '#ff9db5', '#9ad0f5', '#b7e39b', '#d6b6f5', '#fff1a8', '#ffb27a'];
    function m51AddImpact(cx, cz, r, kind, label) {
      m51Fx.push({ kind: kind || 'install', cx: cx, cz: cz, r: r || 1.5, born: m51Ms(), dur: 3100, seed: ++m51FxSeq });
      if (m51Fx.length > 8) m51Fx.shift();
      m51LastImpact = { kind: kind || 'install', label: label || '', cx: cx, cz: cz, r: r || 1.5, particles: 14, ring: true, at: Date.now(), seed: m51FxSeq };
      return m51LastImpact;
    }
    function m51WorldBurst(x, y, star) {
      star = clamp(star | 0, 1, 5);
      var rings = star >= 5 ? 3 : star >= 4 ? 2 : 1;
      var parts = [6, 10, 14, 24, 36][star - 1];
      m51Fx.push({ kind: 'burst', cx: x, cz: y, r: 0.5, star: star, born: m51Ms(), dur: 1200, seed: ++m51FxSeq });
      if (m51Fx.length > 8) m51Fx.shift();
      m51LastBurst = { star: star, x: x, y: y, rings: rings, particles: parts, at: Date.now(), seed: m51FxSeq };
      return m51LastBurst;
    }
    function m51DrawFx(a) {
      var ctx = a.ctx, now = m51Ms();
      for (var i = m51Fx.length - 1; i >= 0; i--) {
        var f = m51Fx[i], age = (now - f.born) / 1000;
        if (age > f.dur / 1000) { m51Fx.splice(i, 1); continue; }
        var c = a.project(f.cx, 0.06, f.cz), sc = a.cam.ppu, r = f.r * sc * 1.05;
        ctx.save();
        if (f.kind === 'install') {
          // 1) 바닥 골드 글로우 플래시 (0~1.5초)
          var gAge = age / 1.5;
          if (gAge < 1) {
            var ga = (1 - gAge);
            var gr = ctx.createRadialGradient(c.x, c.y, 0, c.x, c.y, r * 1.5);
            gr.addColorStop(0, 'rgba(255,224,120,' + (0.62 * ga).toFixed(3) + ')');
            gr.addColorStop(0.55, 'rgba(255,196,70,' + (0.30 * ga).toFixed(3) + ')');
            gr.addColorStop(1, 'rgba(255,196,70,0)');
            ctx.fillStyle = gr; ctx.beginPath(); ctx.ellipse(c.x, c.y, r * 1.5, r * 0.78, 0, 0, Math.PI * 2); ctx.fill();
          }
          // 2) 황금 충격파 링 확산 (0~0.75초 메인 + 0.12초 지연 여운 1.5초 2겹)
          for (var k = 0; k < 2; k++) {
            var a2 = (age - k * 0.12) / (k ? 2.4 : 0.75);
            if (a2 < 0 || a2 > 1) continue;
            var R = r * (0.32 + 0.95 * a2);
            ctx.beginPath();
            var N = 30, st = false;
            for (var q = 0; q <= N; q++) {
              var ang = (q / N) * Math.PI * 2;
              var p = a.project(f.cx + Math.cos(ang) * R / sc * 1.05 / 1.05, 0.07, f.cz + Math.sin(ang) * R / sc);
              if (!st) { ctx.moveTo(p.x, p.y); st = true; } else ctx.lineTo(p.x, p.y);
            }
            ctx.closePath();
            ctx.strokeStyle = 'rgba(255,211,90,' + ((k ? 0.85 : 0.95) * (1 - a2)).toFixed(3) + ')';
            ctx.lineWidth = Math.max(1, (1 - a2) * 0.22 * sc + 1.5);
            ctx.shadowColor = 'rgba(255,200,60,' + (0.7 * (1 - a2)).toFixed(3) + ')'; ctx.shadowBlur = 12;
            ctx.stroke();
            ctx.shadowBlur = 0;
          }
          // 3) 반짝이 별·파스텔 콘페티 파티클 14개 (0~2.4초)
          var age3 = age / 2.4;
          if (age3 < 1) {
            var alpha = 1 - age3 * age3;
            for (var n = 0; n < 14; n++) {
              var h1 = m3Hash2(f.seed * 13 + n, n * 7 + 3, 5);
              var h2 = m3Hash2(n * 11 + 1, f.seed * 5 + n, 9);
              var ang2 = (n / 14) * Math.PI * 2 + h1 * 0.6;
              var dist = (0.55 + h2 * 0.9) * f.r * age * (1.15 - 0.25 * age3);
              var lift = (0.35 + h1 * 0.95) * age - 0.55 * age * age;
              var pp = a.project(f.cx + Math.cos(ang2) * dist, 0.25 + lift, f.cz + Math.sin(ang2) * dist);
              ctx.globalAlpha = Math.max(0, alpha);
              ctx.fillStyle = M51_PARTY_COLORS[n % M51_PARTY_COLORS.length];
              if (n % 3 === 0) {
                // 4각 반짝이 별
                var sz2 = Math.max(3, sc * 0.085) * (1 - age3 * 0.4);
                ctx.save(); ctx.translate(pp.x, pp.y); ctx.rotate(age * 2 + n);
                ctx.beginPath(); ctx.moveTo(0, -sz2); ctx.lineTo(sz2 * 0.32, -sz2 * 0.32); ctx.lineTo(sz2, 0); ctx.lineTo(sz2 * 0.32, sz2 * 0.32); ctx.lineTo(0, sz2); ctx.lineTo(-sz2 * 0.32, sz2 * 0.32); ctx.lineTo(-sz2, 0); ctx.lineTo(-sz2 * 0.32, -sz2 * 0.32); ctx.closePath(); ctx.fill();
                ctx.restore();
              } else {
                // 파스텔 콘페티 조각
                var cw = Math.max(2.5, sc * 0.055), ch = Math.max(1.6, sc * 0.03);
                ctx.save(); ctx.translate(pp.x, pp.y); ctx.rotate(age * 5 + n * 1.3);
                ctx.fillRect(-cw / 2, -ch / 2, cw, ch); ctx.restore();
              }
              ctx.globalAlpha = 1;
            }
          }
        } else {
          // 등급 버스트 (직원 고용 스폰 지점): 링 1~3겹 + 반짝이
          var bAge = age / 1.1;
          for (var rI = 0; rI < f.star * 0 && rI < 0; rI++) {}
          var ringN = f.star >= 5 ? 3 : f.star >= 4 ? 2 : 1;
          for (var ri = 0; ri < ringN; ri++) {
            var ar = (age - ri * 0.12) / 0.7;
            if (ar < 0 || ar > 1) continue;
            var RR = f.r * sc * (0.35 + 1.4 * ar);
            ctx.beginPath(); ctx.ellipse(c.x, c.y, RR, RR * 0.55, 0, 0, Math.PI * 2);
            ctx.strokeStyle = f.star >= 4 ? 'rgba(242,166,80,' + (0.95 * (1 - ar)).toFixed(3) + ')' : (f.star === 3 ? 'rgba(255,211,90,' + (0.95 * (1 - ar)).toFixed(3) + ')' : 'rgba(210,220,232,' + (0.95 * (1 - ar)).toFixed(3) + ')');
            ctx.lineWidth = Math.max(1.4, (1 - ar) * 0.18 * sc + 1.2); ctx.stroke();
          }
          var partN = [6, 10, 14, 24, 36][f.star - 1];
          var pAge = age / 1.1;
          if (pAge < 1) {
            for (var m = 0; m < partN; m++) {
              var hh1 = m3Hash2(f.seed * 17 + m, m * 3 + 1, 3);
              var hh2 = m3Hash2(m * 5 + 2, f.seed * 3 + m, 7);
              var a3 = (m / partN) * Math.PI * 2 + hh1;
              var dd = (0.45 + hh2 * 0.7) * pAge * 2.1;
              var pp2 = a.project(f.cx + Math.cos(a3) * dd, 0.15 + (0.3 + hh1 * 0.7) * pAge * 1.3 - 0.5 * pAge * pAge, f.cz + Math.sin(a3) * dd);
              ctx.globalAlpha = Math.max(0, 1 - pAge * pAge);
              ctx.fillStyle = f.star >= 4 ? M51_PARTY_COLORS[m % M51_PARTY_COLORS.length] : (f.star === 3 ? '#ffd35a' : '#dbe5f0');
              var ss = Math.max(2, sc * (f.star >= 5 ? 0.075 : 0.055)) * (1 - pAge * 0.35);
              ctx.beginPath(); ctx.moveTo(pp2.x, pp2.y - ss); ctx.lineTo(pp2.x + ss * 0.35, pp2.y); ctx.lineTo(pp2.x, pp2.y + ss); ctx.lineTo(pp2.x - ss * 0.35, pp2.y); ctx.closePath(); ctx.fill();
              ctx.globalAlpha = 1;
            }
          }
        }
        ctx.restore();
      }
    }

    window.__HA_M51_DRAW__ = {
      item: function (a) {
        try { m51DrawTable(a); } catch (e0) {}
        try { m51DrawStation(a); } catch (e1) {}
      },
      char: function (a) { try { m51DrawChar(a); } catch (e0) {} },
      overlay: function (a) {
        try {
          m51DrawDebug.tables = m51Frame.tables.slice(); m51DrawDebug.stations = m51Frame.stations.slice(); m51DrawDebug.carries = m51Frame.carries;
          m51Frame = { tables: [], stations: [], carries: 0 };
          m51DrawDebug.quotes = 0; m51DrawDebug.impacts = 0; m51DrawDebug.frame++;
          m51DrawGuestBadges(a);
          m51DrawQuote(a);
          m51DrawFx(a);
          m51DrawDebug.impacts = m51Fx.length;
        } catch (e) {}
      }
    };

    /* ---------------- 8) 튜토리얼 감상 타임 + 설치 임팩트 ---------------- */
    var m51Show = { active: false, t0: 0, dur: 3000, kind: null, zoneId: null, cx: 0, cz: 0, r: 2, label: '', skipped: false, endedAt: 0 };
    var m51LastChimeAt = 0, m51ChimeCount = 0;
    function m51IsMuted() { try { return !!(typeof AudioFX !== 'undefined' && AudioFX.isMuted && AudioFX.isMuted()); } catch (e) { return false; } }
    var m51Actx = null;
    function m51Tone(c, freq, t0, dur, gain, type) {
      try {
        var o = c.createOscillator(), g = c.createGain();
        o.type = type || 'sine'; o.frequency.setValueAtTime(freq, t0);
        g.gain.setValueAtTime(0.0001, t0);
        g.gain.exponentialRampToValueAtTime(gain, t0 + 0.02);
        g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
        o.connect(g); g.connect(c.destination);
        o.start(t0); o.stop(t0 + dur + 0.03);
      } catch (e) {}
    }
    /* 기분 좋은 따뜻한 "착! 딩~" 설치 차임 1회 (Web Audio 합성 · 음소거 연동) */
    function m51PlayChime() {
      if (m51IsMuted()) return false;
      try {
        var AC = window.AudioContext || window.webkitAudioContext;
        if (!AC) return false;
        if (!m51Actx) m51Actx = new AC();
        var c = m51Actx;
        if (c.state === 'suspended' && c.resume) { try { c.resume(); } catch (eR) {} }
        var t0 = c.currentTime + 0.01;
        m51Tone(c, 620, t0, 0.09, 0.10, 'triangle');          // 착!
        m51Tone(c, 1047, t0 + 0.07, 0.55, 0.11, 'sine');      // 딩~
        m51Tone(c, 1568, t0 + 0.11, 0.50, 0.05, 'sine');      // 맑은 배음
        m51LastChimeAt = Date.now(); m51ChimeCount++;
        return true;
      } catch (e) { return false; }
    }
    function m51EnsureShowDom() {
      try {
        if (document.getElementById('m51Show')) return;
        var vp = document.getElementById('viewport'); if (!vp) return;
        var d = document.createElement('div');
        d.id = 'm51Show'; d.className = 'm51-show'; d.hidden = true;
        d.innerHTML =
          '<div class="m51-show-glow" id="m51ShowGlow"></div>' +
          '<div class="m51-show-sparks" id="m51ShowSparks"><i>✦</i><i>✨</i><i>✦</i><i>✨</i><i>✦</i><i>✨</i></div>' +
          '<div class="m51-show-badge" id="m51ShowBadge"></div>' +
          '<button type="button" class="m51-next-btn" id="m51NextBtn">다음 안내 ›</button>';
        vp.appendChild(d);
        var nb = d.querySelector('#m51NextBtn');
        if (nb) nb.addEventListener('click', function (ev) {
          try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {}
          m51SkipShowcase();
        });
      } catch (e) {}
    }
    function m51UpdateShowDom() {
      try {
        var el = document.getElementById('m51Show'); if (!el) return;
        if (!m51Show.active) { el.hidden = true; return; }
        el.hidden = false;
        var v = window.__HA_VIEW3D__;
        if (!v || !v.project) return;
        var cs = v.camState ? v.camState() : { ppu: 48 };
        var p0 = v.project(m51Show.cx, 0.05, m51Show.cz);
        var rx = m51Show.r * cs.ppu * 1.15, ry = rx * 0.55;
        var glow = document.getElementById('m51ShowGlow');
        if (glow) { glow.style.left = Math.round(p0.x - rx) + 'px'; glow.style.top = Math.round(p0.y - ry) + 'px'; glow.style.width = Math.round(rx * 2) + 'px'; glow.style.height = Math.round(ry * 2) + 'px'; }
        var badge = document.getElementById('m51ShowBadge');
        if (badge) {
          badge.textContent = m51Show.label;
          var bx = clamp(p0.x, 70, 300), by = Math.max(30, p0.y - ry - 26);
          badge.style.left = Math.round(bx) + 'px'; badge.style.top = Math.round(by) + 'px';
        }
        var sparks = document.getElementById('m51ShowSparks');
        if (sparks) {
          var kids = sparks.children;
          for (var i = 0; i < kids.length; i++) {
            var a = (i / kids.length) * Math.PI * 2 + 0.35;
            kids[i].style.left = Math.round(p0.x + Math.cos(a) * rx * 0.85) + 'px';
            kids[i].style.top = Math.round(p0.y + Math.sin(a) * ry * 0.85) + 'px';
            kids[i].style.animationDelay = (i * 0.13) + 's';
          }
        }
      } catch (e) {}
    }
    function m51ShowLabel(kind, zone) {
      if (kind === 'restaurant') return '🍽️ 레스토랑 OPEN!';
      if (kind === 'room') return '✨ 객실 완성!';
      if (kind === 'corridor') return '🚪 복도 확장!';
      if (kind === 'upgrade') return '⬆️ 업그레이드 완성!';
      return '✨ 완성!';
    }
    function m51StartShowcase(kind, zone) {
      if (!zone) return false;
      var cx = (zone.x1 + zone.x2 + 1) / 2, cz = (zone.y1 + zone.y2 + 1) / 2;
      var r = Math.max(zone.x2 - zone.x1 + 1, zone.y2 - zone.y1 + 1) / 2 + 0.55;
      m51Show = { active: true, t0: m51Ms(), dur: 3000, kind: kind, zoneId: zone.id, cx: cx, cz: cz, r: r, label: m51ShowLabel(kind, zone), skipped: false, endedAt: 0 };
      m51EnsureShowDom();
      // 카메라 부드럽게 줌 인
      try {
        var v = window.__HA_VIEW3D__;
        if (v && v.focusTile) { v.focusTile(cx, cz, r); if (v.clearFocusFx) v.clearFocusFx(); var cs = v.camState ? v.camState() : null; if (cs && cs.ppuT < 70 && v.setCam) v.setCam({ ppuT: 70 }); }
      } catch (e0) {}
      if (m51LastImpact && Date.now() - m51LastImpact.at < 900 && Math.abs(m51LastImpact.cx - cx) < 0.2 && Math.abs(m51LastImpact.cz - cz) < 0.2) {
        m51LastImpact.kind = 'install'; m51LastImpact.label = m51Show.label;
      } else {
        m51AddImpact(cx, cz, r, 'install', m51Show.label);
        m51PlayChime();
      }
      try { var gd = document.getElementById('m46Guide'); if (gd) gd.hidden = true; } catch (e1) {}
      try { var rx = document.getElementById('m49Reaction'); if (rx) { rx.hidden = true; rx.classList.remove('m49-react-pop'); } } catch (eR) {}
      m51UpdateShowDom();
      return true;
    }
    function m51SkipShowcase() {
      if (!m51Show.active) return false;
      m51Show.skipped = true;
      return m51EndShowcase();
    }
    function m51EndShowcase() {
      if (!m51Show.active) return false;
      m51Show.active = false; m51Show.endedAt = Date.now();
      try { var el = document.getElementById('m51Show'); if (el) el.hidden = true; } catch (e0) {}
      try { if (window.__HA_M46__ && window.__HA_M46__.guide && window.__HA_M46__.guide.refresh) window.__HA_M46__.guide.refresh(); } catch (e1) {}
      return true;
    }
    function m51ShowcaseState() {
      return {
        active: !!m51Show.active, kind: m51Show.kind, zoneId: m51Show.zoneId, label: m51Show.label,
        elapsed: m51Show.active ? Math.round(m51Ms() - m51Show.t0) : 0, duration: m51Show.dur, skipped: !!m51Show.skipped,
        guideHidden: !!(document.getElementById('m46Guide') && document.getElementById('m46Guide').hidden),
        nextBtn: (function () { var b = document.getElementById('m51NextBtn'); if (!b) return null; var r = b.getBoundingClientRect(); var cs = getComputedStyle(b); return { text: (b.textContent || '').trim(), vis: !b.hidden && cs.display !== 'none' && r.width > 4 && r.height > 4, rect: { x0: r.left, y0: r.top, x1: r.right, y1: r.bottom, w: r.width, h: r.height } }; })(),
        impact: m51LastImpact ? JSON.parse(JSON.stringify(m51LastImpact)) : null,
        chimeCount: m51ChimeCount, lastChimeAt: m51LastChimeAt,
        endedAt: m51Show.endedAt
      };
    }

    /* ---------------- 9) 주방 대시보드 · 54종 메뉴판 UI ---------------- */
    function m51DashHtml() {
      var d = m51FacilityDashboard('restaurant');
      function rows(arr, key) {
        if (!arr.length) return '<div class="m51-d-empty">아직 이번 주 판매 기록이 없어요</div>';
        var med = ['🥇', '🥈', '🥉'], h = '';
        for (var i = 0; i < arr.length; i++) {
          var it = arr[i];
          var dish = m51DishById(it.id);
          h += '<div class="m51-d-row"><span class="m51-d-med">' + med[i] + '</span>' +
            '<span class="m51-d-pic">' + (dish ? m51DishSvg(dish, 28) : '') + '</span>' +
            '<span class="m51-d-name">' + esc(it.name) + '</span>' +
            '<span class="m51-d-val">' + (key === 'n' ? (it.n + '접시') : (it.rev.toLocaleString() + '원')) + '</span></div>';
        }
        return h;
      }
      var b = d.budget;
      var lvBtns = '';
      for (var i = 0; i < b.levels.length; i++) {
        var l = b.levels[i];
        lvBtns += '<button type="button" class="m51-bud-btn' + (l.key === b.level ? ' on' : '') + '" data-m51lv="' + l.key + '">' +
          l.emoji + ' ' + l.label + '<small>' + l.cost + '원/일</small></button>';
      }
      return '<div class="m51-dash" id="m51Dash" data-kind="restaurant">' +
        '<div class="m51-d-head"><span class="m51-d-title">🍽️ 레스토랑 주방 리포트</span><span class="m51-d-fame">⭐ 호텔 명성 <b>' + d.fame + '</b> / 100</span></div>' +
        '<div class="m51-d-sub">이번 주(' + d.week + '주차) 판매 <b>' + d.served + '접시</b> · 매출 <b>' + d.rev.toLocaleString() + '원</b></div>' +
        '<div class="m51-d-sec"><div class="m51-d-h">🏆 이번 주 인기 메뉴 Top 3 <small>판매 수량</small></div>' + rows(d.topCount, 'n') + '</div>' +
        '<div class="m51-d-sec"><div class="m51-d-h">💰 이번 주 매출 효자 Top 3 <small>매출 합계</small></div>' + rows(d.topRev, 'rev') + '</div>' +
        '<button type="button" class="m51-menu-btn" id="m51MenuBtn">📜 메뉴판 보기 (' + d.menu.unlocked + ' / ' + d.menu.total + ' 해금)</button>' +
        '<div class="m51-d-sec m51-bud"><div class="m51-d-h">🥬 식자재 자동 구매 예산 <small>매일 자동 차감 · 재고 충원</small></div>' +
        '<div class="m51-bud-levels" id="m51BudLevels">' + lvBtns + '</div>' +
        '<div class="m51-bud-info" id="m51BudInfo">매일 자동 차감 <b>' + b.cost + '원</b> · 오늘 ' + (b.lastCost ? ('-' + b.lastCost + '원') : '아직') + ' · 재고 <b>' + b.stock + ' / ' + b.cap + '</b>' +
        (b.outOfStock ? ' <span class="m51-warn">⚠ 품절 — 저등급 대체 메뉴로 나가요</span>' : '') + '</div>' +
        '<div class="m51-bud-note">요리사 요리 스탯 <b>' + d.menu.chefStat + '</b> (' + (d.menu.chefStar ? d.menu.chefStar + '★' : '요리사 없음') + ') · 해금 <b>' + d.menu.unlocked + ' / ' + d.menu.total + '</b></div>' +
        '</div></div>';
    }
    function m51RenderDashboard() {
      if (typeof openModal !== 'function') return false;
      openModal('🍽️ 주방 대시보드', m51DashHtml(), function (body) {
        try {
          var mb = body.querySelector('#m51MenuBtn');
          if (mb) mb.addEventListener('click', function () { m51OpenMenu(); });
          var btns = body.querySelectorAll('[data-m51lv]');
          for (var i = 0; i < btns.length; i++) btns[i].addEventListener('click', function (ev) {
            var lv = ev.currentTarget.getAttribute('data-m51lv');
            m51SetBudgetLevel(lv);
            m51RenderDashboard();
          });
        } catch (e) {}
      });
      return true;
    }
    var m51UiStats = { dashOpens: 0, menuOpens: 0 };
    function m51OpenDashboard() { m51UiStats.dashOpens++; return m51RenderDashboard(); }
    function m51MenuHtml() {
      var ub = m51UnlockInfo();
      var stat = ub.chefStat;
      var h = '<div class="m51-menu" id="m51Menu">' +
        '<div class="m51-menu-top"><button type="button" class="m51-menu-back" id="m51MenuBack">‹ 주방 대시보드</button>' +
        '<span class="m51-menu-stat">요리사 요리 스탯 <b>' + stat + '</b> · ' + ub.count + ' / ' + ub.total + ' 해금</span></div>';
      for (var ci = 0; ci < M51_CATS.length; ci++) {
        var cat = M51_CATS[ci], cells = '', cnt = 0, tot = 0;
        for (var di = 0; di < M51_DISHES.length; di++) {
          var d = M51_DISHES[di]; if (d.cat !== ci) continue;
          tot++;
          var on = d.min <= stat; if (on) cnt++;
          cells += '<div class="m51-dish' + (on ? ' on' : ' off') + '" data-dish="' + d.id + '" data-star="' + d.star + '" data-on="' + (on ? '1' : '0') + '">' +
            '<span class="m51-dish-pic">' + m51DishSvg(d, 40, { lock: !on }) + '</span>' +
            '<span class="m51-dish-n">' + esc(d.name) + '</span>' +
            '<span class="m51-dish-m">' + (on ? (m51StarStr(d.star) + ' ' + d.price + '원') : ('🔒 요리 ' + d.star + '★ (스탯 ' + d.min + '+)')) + '</span>' +
            '</div>';
        }
        h += '<div class="m51-cat"><div class="m51-cat-h">' + cat.emoji + ' ' + cat.name + ' <small>' + cnt + ' / ' + tot + '</small></div><div class="m51-dish-grid">' + cells + '</div></div>';
      }
      h += '</div>';
      return h;
    }
    function m51OpenMenu() {
      if (typeof openModal !== 'function') return false;
      var ub = m51UnlockInfo();
      m51UiStats.menuOpens++;
      openModal('📜 요리 메뉴판 (' + ub.count + ' / ' + ub.total + ' 해금)', m51MenuHtml(), function (body) {
        try {
          var bk = body.querySelector('#m51MenuBack');
          if (bk) bk.addEventListener('click', function () { m51RenderDashboard(); });
        } catch (e) {}
      });
      return true;
    }
    // 레스토랑 구역 또는 주방 설비 탭 → 미니 리포트 카드 (실제 탭에서만 — 자동 선택/설치 중에는 안 뜸)
    function m51OnTapSelection() {
      try {
        m51UiStats.tapChecks = (m51UiStats.tapChecks || 0) + 1;
        var sel = (typeof selected !== 'undefined') ? selected : null;
        m51UiStats.lastSel = sel ? (sel.kind + ':' + sel.id) : null;
        if (!sel) return;
        if (sel.kind === 'zone') {
          var z = zoneById(sel.id);
          if (z && z.type === 'restaurant') { m51UiStats.tapOpens = (m51UiStats.tapOpens || 0) + 1; m51OpenDashboard(); }
        } else if (sel.kind === 'inst') {
          var inst = instByUid(sel.id);
          if (!inst) return;
          var z2 = zoneAt(inst.x, inst.y);
          if (z2 && z2.type === 'restaurant' && m51CookStationAt(inst)) { m51UiStats.tapOpens = (m51UiStats.tapOpens || 0) + 1; m51OpenDashboard(); }
        }
      } catch (e) {}
    }
    try {
      var m51VpEl = document.getElementById('viewport');
      if (m51VpEl) {
        var m51Ptr = null, m51PtrMoved = false;
        function m51IsWorldTarget(e) { var t = e && e.target; return !t || t === m51VpEl || t.id === 'm3Canvas' || t.id === 'mapCanvas'; }
        m51VpEl.addEventListener('pointerdown', function (e) {
          if (!m51IsWorldTarget(e)) { m51Ptr = null; return; }
          m51Ptr = { x: e.clientX, y: e.clientY }; m51PtrMoved = false; m51UiStats.ptrDown = (m51UiStats.ptrDown || 0) + 1;
        }, true);
        m51VpEl.addEventListener('pointermove', function (e) {
          if (m51Ptr && Math.hypot(e.clientX - m51Ptr.x, e.clientY - m51Ptr.y) > 8) m51PtrMoved = true;
        }, true);
        m51VpEl.addEventListener('pointerup', function (e) {
          if (!m51IsWorldTarget(e)) { m51Ptr = null; return; }
          m51UiStats.ptrUp = (m51UiStats.ptrUp || 0) + 1;
          if (!m51Ptr || m51PtrMoved) { m51UiStats.ptrSkip = (m51UiStats.ptrSkip || 0) + 1; m51Ptr = null; return; }
          m51Ptr = null;
          setTimeout(function () { m51OnTapSelection(); }, 0);
        }, false);
      }
    } catch (eTap) {}

    /* ---------------- 10) rAF 루프 (감상 타임 종료 · DOM 위치 동기화) ---------------- */
    try {
      if (typeof requestAnimationFrame === 'function') {
        var m51Loop = function () {
          try {
            if (m51Show.active) {
              if (m51Ms() - m51Show.t0 >= m51Show.dur) m51EndShowcase();
              else { m51UpdateShowDom(); var rx2 = document.getElementById('m49Reaction'); if (rx2 && !rx2.hidden) { rx2.hidden = true; rx2.classList.remove('m49-react-pop'); } }
            }
          } catch (e0) {}
          try { requestAnimationFrame(m51Loop); } catch (e1) {}
        };
        requestAnimationFrame(m51Loop);
      }
    } catch (eRAF) {}

    try {
      if (typeof window.__HA_M34_H__ === 'object' && window.__HA_M34_H__) { /* guestTick 훅 미사용 (updateGuests 래핑) */ }
    } catch (eH) {}

    /* ---------------- 11) 공개 API ---------------- */
    window.__HA_M51__ = {
      build: 'M6.6.2',
      keys: M51_KEYS.slice(),
      dishes: function () { return M51_DISHES.map(function (d) { return { id: d.id, no: d.no, cat: d.cat, name: d.name, star: d.star, min: d.min, price: d.price, form: d.form }; }); },
      categories: function () { return M51_CATS.map(function (c) { return { key: c.key, name: c.name, emoji: c.emoji }; }); },
      dishSvg: function (id, size) { var d = m51DishById(id); return d ? m51DishSvg(d, size || 44) : ''; },
      starMin: function () { return M51_STAR_MIN.slice(); },
      unlocks: m51UnlockInfo,
      bestCookStat: m51BestCookStat,
      cookSeconds: m51CookSeconds,
      quality: m51Quality,
      eatSeconds: m51EatSeconds,
      extraChance: m51ExtraChance,
      deliverSeconds: m51DeliverSeconds,
      roleEff: m51RoleEff,
      fame: m51Fame,
      setFame: function (n) { var s = m51StateObj(); s.fame = clamp(Math.round(n), 0, 100); m51StateSave(s); return s.fame; },
      weekStats: function () { return JSON.parse(JSON.stringify(m51WeekTop())); },
      resetWeek: function () { try { localStorage.removeItem(K_WEEK); } catch (e) {} return m51WeekTop(); },
      budget: function () { return JSON.parse(JSON.stringify(m51BudgetState())); },
      setBudgetLevel: m51SetBudgetLevel,
      budgetLevels: function () { return JSON.parse(JSON.stringify(M51_BUDGET_LEVELS)); },
      setStock: function (n) { var b = m51BudgetState(); b.stock = Math.max(0, Math.round(n)); m51BudgetSave(b); return b.stock; },
      facilityDashboard: m51FacilityDashboard,
      openDashboard: m51OpenDashboard,
      openMenu: m51OpenMenu,
      dashHtml: m51DashHtml,
      menuHtml: m51MenuHtml,
      uiStats: function () { return JSON.parse(JSON.stringify(m51UiStats)); },
      showcaseAfterAuto: function (kind, zone) { return m51StartShowcase(kind, zone); },
      showcaseState: m51ShowcaseState,
      skipShowcase: m51SkipShowcase,
      isShowcasing: function () { return !!m51Show.active; },
      playChime: m51PlayChime,
      worldBurst: m51WorldBurst,
      lastBurst: function () { return m51LastBurst ? JSON.parse(JSON.stringify(m51LastBurst)) : null; },
      lastImpact: function () { return m51LastImpact ? JSON.parse(JSON.stringify(m51LastImpact)) : null; },
      fxActive: function () { return m51Fx.length; },
      quote: function () { return m51Quote ? JSON.parse(JSON.stringify(m51Quote)) : null; },
      quoteLog: function () { return JSON.parse(JSON.stringify(m51QuoteLog)); },
      /* M5.9 — 대사 말풍선 앵커/꼬리/클램프/쌓기 상태 */
      quoteState: function () { return JSON.parse(JSON.stringify({ rects: m51LastQuoteRects, active: m51Quotes.length, debug: m51DrawDebug.quotes })); },
      /* M5.9 QA·스크린샷용 대사 트리거(실제 흐름과 같은 m51Say 경로) */
      say: function (who, kind, x, z, staffId) { return m51Say(who, kind, x, z, staffId); },
      resetSayCooldown: function () { m51SayLast = {}; return true; },
      /* M6.0.1 — 중복 말풍선 병합 상태/조회 */
      quoteMerge: function () { return JSON.parse(JSON.stringify(m51QuoteMergeStat)); },
      isQuoteActive: function (kind, id, text) { return m51QuoteActiveFor(kind, id, text); },
      resetQuoteMerge: function () { m51QuoteMergeStat.merged = 0; m51QuoteMergeStat.added = 0; m51QuoteMergeStat.last = null; return true; },
      /* M5.9 — 되돌리기 취소 시 감상 타임·완성 임팩트 즉시 제거 */
      clearCelebration: function () {
        try { if (m51Show.active) m51EndShowcase(); } catch (e0) {}
        try { m51Fx.length = 0; } catch (e1) {}
        try { m51LastImpact = null; } catch (e2) {}
        try { m51Quote = null; m51Quotes.length = 0; } catch (e3) {}
        try { var el = document.getElementById('m51Show'); if (el) el.hidden = true; } catch (e4) {}
        return true;
      },
      queueWaitSec: m51QueueWaitSec,
      resumeAfterLoad: m51ResumeAfterLoad,
      /* M6.5 [P1] 식당 이동 stall guard 용 */
      seatPath: m51SeatPath,
      cancelOrder: m51Cancel,
      tableAt: m51TableAt,
      dropGuestJobs: m51DropGuestJobs,
      floorOf: m51FloorOf,
      guestFloorOf: m51GuestFloorOf,
      targetOk: m51TargetOk,
      store: function () { var s = m51Store(); return s ? JSON.parse(JSON.stringify(s)) : {}; },
      paidMarked: m51PaidMarked, deductMarked: m51DeductMarked,
      /* M6.1.3 — 전층 식당 판정 · 날짜별 1회 식자재 구매 마커 · 멱등 마커 상한 정리 */
      onNewDay: m51OnNewDay,
      anyRestaurantBuilt: m51AnyRestaurantBuilt,
      stockBuyDay: function () { return JSON.parse(JSON.stringify(m51StockBuyDays())); },
      capMarks: m51CapMarks,
      orderMarkCap: M51_ORDER_MARK_CAP,
      // 진행 중 주문 요약 (테스트/디버그)
      orders: function () {
        var out = [];
        if (!G || !G.guests) return out;
        for (var i = 0; i < G.guests.length; i++) {
          var g = G.guests[i], o = g.m51; if (!o) continue;
          out.push({ gid: g.id, orderId: o.orderId || null, gptState: o.state || null, hold: o.hold || null, claim: o.claim ? { jobId: o.claim.jobId, jobKind: o.claim.jobKind, staffId: o.claim.staffId } : null,
            phase: o.phase, waitT: Math.round(o.waitT * 100) / 100, orders: o.orders, seat: o.seat, cap: o.cap,
            tableUid: o.tableUid, dishId: o.dishId, dishStar: o.dishStar, quality: o.quality, substitute: !!o.substitute,
            chefId: o.chefId, chefRole: o.chefRole || null, serverId: o.serverId, cookSeconds: o.cookSeconds, deliverSeconds: o.deliverSeconds,
            eatT: Math.round(o.eatT * 100) / 100, eatMax: o.eatMax, cookJobId: o.cookJobId, deliverJobId: o.deliverJobId,
            orderJobId: o.orderJobId || null, pickupJobId: o.pickupJobId || null, cookStationUid: o.cookStationUid || null,
            paid: !!o.paid, inventoryDeducted: !!o.inventoryDeducted, paidOrderId: o.paidOrderId || null,
            satisfaction: g.satisfaction, state: g.state });
        }
        return out;
      },
      debug: function () { return JSON.parse(JSON.stringify(m51Debug)); },
      drawDebug: function () { return JSON.parse(JSON.stringify(m51DrawDebug)); },
      /* M5.8 — orderId 로그 · claim 로그 · 대사 로그 · 유예 로그 · 조리대 계획 · 요리사 상주 상태 */
      orderLog: function () { return JSON.parse(JSON.stringify(m51OrderLog)); },
      claimLog: function () { return JSON.parse(JSON.stringify(m51ClaimLog)); },
      sayLog: function () { return JSON.parse(JSON.stringify(m51SayLog)); },
      holdLog: function () { return JSON.parse(JSON.stringify(m51HoldLog)); },
      lines: function () { return JSON.parse(JSON.stringify(M58_LINES)); },
      stationPlans: function () {
        var out = [];
        try {
          for (var i = 0; i < G.instances.length; i++) {
            var inst = G.instances[i];
            if (inst.itemId === 'RES03' || inst.itemId === 'RES04' || inst.itemId === 'RES05') out.push(m51StationPlan(inst));
          }
        } catch (e0) {}
        return JSON.parse(JSON.stringify(out));
      },
      chefPosts: function () {
        var out = [];
        try {
          for (var i = 0; i < G.staff.length; i++) {
            var s = G.staff[i];
            if (s.role !== 'chef') continue;
            var pcf = s.m58Chef || null;
            var inst = pcf && pcf.stationUid ? instByUid(pcf.stationUid) : null;
            out.push({ id: s.id, name: s.name, x: Math.round(s.x * 100) / 100, y: Math.round(s.y * 100) / 100, jobId: s.jobId || null,
              post: pcf, stationItemId: inst ? inst.itemId : null, stationRot: inst ? (inst.rot | 0) : null });
          }
        } catch (e1) {}
        return JSON.parse(JSON.stringify(out));
      },
      serverStaff: function () {
        var out = [];
        try { for (var i = 0; i < G.staff.length; i++) { var s = G.staff[i]; if (s.role === 'server') out.push({ id: s.id, name: s.name, nick: s.nick || '', x: Math.round(s.x * 100) / 100, y: Math.round(s.y * 100) / 100, jobId: s.jobId || null, carry: !!s.m58carry }); } } catch (e2) {}
        return out;
      },
      resetAll: function () {
        for (var i = 0; i < M51_KEYS.length; i++) { try { localStorage.removeItem(M51_KEYS[i]); } catch (e) {} }
        m51Fx = []; m51Quote = null; m51QuoteCdUntil = 0; m51QuoteLog = [];
        m51Debug = { serves: 0, cancels: 0, extras: 0, lastServe: null, lastCancel: null, lastExtra: null, lastQuote: null, lastBudget: null, stockDeducts: 0, payments: 0 };
        m51OrderLog = {}; m51ClaimLog = []; m51SayLog = []; m51HoldLog = []; m51SayLast = {}; m51HoldWarnAt = {}; m51Quotes = []; m51LastQuoteRects = []; m51QuoteMergeStat = { merged: 0, added: 0, last: null };
        m51LastImpact = null; m51LastBurst = null; m51UiStats = { dashOpens: 0, menuOpens: 0 };
        if (m51Show.active) m51EndShowcase();
        return true;
      }
    };
  })();
