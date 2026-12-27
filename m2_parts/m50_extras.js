
  /* ==================================================================
   * M5.0 — 클린 뷰(라벨 제로) · 창작 동물 직원 도감 · 황금 벨 돔 스카우트 · 그랜드 오픈 컷신
   *   · 라벨 ON/OFF 토글(기본 OFF) — 구역/직원 이름표는 탭한 대상만 표시
   *   · 상단 경고는 ⚠ N 배지 1개로 압축(탭 → 상세 목록)
   *   · 오리지널 창작 동물 14종 인라인 SVG 초상화 도감(외부 에셋 0) + 마일스톤 보상
   *   · 황금 벨 스카우트: 확률표/천장(10회 4★+ · 30회 5★) 공개 · 현금 0 · 코인 전용 · 패스 무료
   *   · 그랜드 오픈 실시간 컷신: 레스토랑·바·스파·헬스장·수영장·댄스 스테이지 최초 완공 시 자동
   *   · 신규 저장값은 전부 별도 경량 키 ha_m50_* (기존 호텔 저장값 오염 0)
   * ================================================================== */
  (function () {
    'use strict';
    if (typeof window === 'undefined' || typeof document === 'undefined') return;
    if (typeof G === 'undefined' && typeof window.__HA === 'undefined' && !document.getElementById) return;

    var K_DEX = 'ha_m50_dex';
    var K_BELL = 'ha_m50_bell';
    var K_CUT = 'ha_m50_cut';
    var K_LABELS = 'ha_m50_labels';

    function m50LsGet(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
    function m50LsSet(k, v) { try { localStorage.setItem(k, v); return true; } catch (e) { return false; } }
    function m50JsonRead(k, def) { try { var raw = m50LsGet(k); if (!raw) return def; var o = JSON.parse(raw); return (o && typeof o === 'object') ? o : def; } catch (e) { return def; } }
    function m50JsonWrite(k, o) { return m50LsSet(k, JSON.stringify(o)); }

    /* ---------------- 0) 라벨 ON/OFF (기본 OFF · 클린 뷰) ---------------- */
    var m50LabelsState = (m50LsGet(K_LABELS) === '1');
    function m50LabelsOn() { return !!m50LabelsState; }
    function m50SetLabels(on) {
      m50LabelsState = !!on;
      m50LsSet(K_LABELS, m50LabelsState ? '1' : '0');
      m50SyncLabelBtn();
      return m50LabelsState;
    }

    /* ---------------- 1) 창작 동물 14종 (data/muse_m50_animal_dex.md #366) ---------------- */
    var M50_CHIPS = [
      { key: 'all', label: '전체' }, { key: 'front', label: '프런트' }, { key: 'clean', label: '청소' },
      { key: 'cook', label: '요리' }, { key: 'repair', label: '수리' }, { key: 'bar', label: '바' }, { key: 'manager', label: '경영' }
    ];
    var M50_GROUP_LABEL = { front: '프런트', clean: '청소', cook: '요리', repair: '수리', bar: '바', manager: '경영', rare: '★희귀' };
    var M50_SP = [
      { id: 'ddallang', no: 1, name: '딸랑토끼', group: 'front', role: 'reception', rec: '프런트', star: 2, c1: '#FFD6E8', c2: '#FFF3C4',
        hint: '긴 귀에서 딸랑 소리가 나요', line: '체크인은 제가 맡을게요!' },
      { id: 'pocket_otter', no: 2, name: '포켓수달', group: 'front', role: 'reception', rec: '프런트', star: 4, c1: '#C8F2DC', c2: '#FFE5B4',
        hint: '조끼 주머니에 열쇠가 가득해요', line: '잃어버린 물건, 찾아드릴게요!' },
      { id: 'soltheol_yang', no: 3, name: '솜털양', group: 'clean', role: 'cleaner', rec: '청소', star: 1, c1: '#FFF1F2', c2: '#DCEEFF',
        hint: '솜털 꼬리로 먼지를 쓸어요', line: '반짝반짝, 새 방처럼 만들게요!' },
      { id: 'bongsong_frog', no: 4, name: '뽀송개구리', group: 'clean', role: 'cleaner', rec: '청소', star: 3, c1: '#CFF7E3', c2: '#E3F2FF',
        hint: '볼에서 비눗방울이 몽글몽글', line: '포근한 수건 준비했어요!' },
      { id: 'juggeok_gom', no: 5, name: '주걱곰', group: 'cook', role: 'server', rec: '요리사', star: 3, c1: '#FFE0BD', c2: '#FFF6D8',
        hint: '등 뒤에 큰 주걱을 멨어요', line: '오늘 수프, 자신 있어요!' },
      { id: 'ttalgi_fox', no: 6, name: '딸기여우', group: 'cook', role: 'server', rec: '요리사', star: 2, c1: '#FFD1DC', c2: '#E8F7D4',
        hint: '꼬리 끝이 생크림처럼 말렸어요', line: '달콤한 디저트 나갑니다!' },
      { id: 'nasa_mole', no: 7, name: '나사두더지', group: 'repair', role: 'repair', rec: '수리공', star: 1, c1: '#D9E8FF', c2: '#FFE8CC',
        hint: '코끝이 별 모양으로 빛나요', line: '고장 난 곳, 바로 고칠게요!' },
      { id: 'jeongu_owl', no: 8, name: '전구부엉이', group: 'repair', role: 'repair', rec: '수리공', star: 3, c1: '#FFF3B0', c2: '#DCCBFF',
        hint: '머리 위 전구가 깜빡여요', line: '어두운 복도도 환하게요!' },
      { id: 'geopum_cat', no: 9, name: '거품고양이', group: 'bar', role: 'server', rec: '바텐더', star: 2, c1: '#E6D7FF', c2: '#FFD6E8',
        hint: '귀 끝 거품이 톡톡 터져요', line: '오늘 기분에 맞는 한 잔요!' },
      { id: 'lemon_raccoon', no: 10, name: '레몬너구리', group: 'bar', role: 'server', rec: '바텐더', star: 4, c1: '#FFF0A6', c2: '#CDEAC0',
        hint: '귀에 레몬 조각을 꽂았어요', line: '상큼하게 만들어 드릴게요!' },
      { id: 'jangbu_panda', no: 11, name: '장부판다', group: 'manager', role: 'reception', rec: '경영', star: 4, c1: '#E8E3FF', c2: '#FFE5EC',
        hint: '품에 큰 장부를 안고 다녀요', line: '오늘도 호텔은 순항 중이에요!' },
      { id: 'yeolsoe_deer', no: 12, name: '열쇠사슴', group: 'manager', role: 'reception', rec: '경영', star: 2, c1: '#DFF3FF', c2: '#FFE8D6',
        hint: '뿔마다 작은 열쇠가 달렸어요', line: '우리 호텔, 더 포근하게요!' },
      { id: 'byeol_giraffe', no: 13, name: '별솜기린', group: 'rare', role: 'reception', rec: '만능', star: 5, c1: '#E6E0FF', c2: '#FFDFF2',
        hint: '목에 구름 목도리를 둘렀어요', line: '별빛 아래서 푹 쉬세요!' },
      { id: 'kkum_whale', no: 14, name: '꿈결고래', group: 'rare', role: 'server', rec: '만능', star: 5, c1: '#CDEFFF', c2: '#E6D7FF',
        hint: '등에서 꿈결 거품이 떠올라요', line: '좋은 꿈 꾸는 밤 되세요!' }
    ];
    var M50_BY_ID = {};
    (function () { for (var i = 0; i < M50_SP.length; i++) M50_BY_ID[M50_SP[i].id] = M50_SP[i]; })();
    function m50SpById(id) { return M50_BY_ID[id] || null; }
    function m50StarStr(n) { var s = ''; for (var i = 1; i <= 5; i++) s += (i <= n ? '★' : '☆'); return s; }

    /* ---------------- 2) 인라인 SVG 동물 초상화 (외부 에셋 0) ---------------- */
    function m50Face(c, sil, opt) {
      opt = opt || {};
      var out = '';
      if (!opt.noEyes) out += '<circle cx="26.5" cy="29" r="2.1" fill="' + c('#4a3a2e') + '"/><circle cx="37.5" cy="29" r="2.1" fill="' + c('#4a3a2e') + '"/>';
      if (!sil) out += '<circle cx="25.8" cy="28.2" r="0.8" fill="#fff"/><circle cx="36.8" cy="28.2" r="0.8" fill="#fff"/>';
      out += '<ellipse cx="21.5" cy="33.5" rx="2.8" ry="1.7" fill="' + c('#ffb3c1') + '" opacity="' + (sil ? '0.35' : '0.8') + '"/>' +
             '<ellipse cx="42.5" cy="33.5" rx="2.8" ry="1.7" fill="' + c('#ffb3c1') + '" opacity="' + (sil ? '0.35' : '0.8') + '"/>';
      if (!opt.noMouth) out += '<path d="M29 35 Q32 38 35 35" stroke="' + c('#c96f5a') + '" stroke-width="1.6" fill="none" stroke-linecap="round"/>';
      return out;
    }
    function m50Body(c, sp) {
      return '<ellipse cx="32" cy="58" rx="15" ry="3.2" fill="' + c('#e6d6c0') + '"/>' +
        '<ellipse cx="32" cy="49" rx="14" ry="10" fill="' + c(sp.c1) + '" stroke="rgba(90,60,40,.14)" stroke-width="1"/>' +
        '<ellipse cx="32" cy="51.5" rx="8" ry="6" fill="' + c(sp.c2) + '" opacity=".85"/>';
    }
    function m50Head(c, sp, r) {
      return '<circle cx="32" cy="29" r="' + (r || 14.5) + '" fill="' + c(sp.c1) + '" stroke="rgba(90,60,40,.14)" stroke-width="1"/>';
    }
    function m50Sparkle(c, x, y, s) {
      return '<path d="M' + x + ' ' + (y - s) + ' l' + (s * 0.35) + ' ' + (s * 0.65) + ' l' + (s * 0.65) + ' ' + (s * 0.35) + ' l-' + (s * 0.65) + ' ' + (s * 0.35) + ' l-' + (s * 0.35) + ' ' + (s * 0.65) + ' l-' + (s * 0.35) + ' -' + (s * 0.65) + ' l-' + (s * 0.65) + ' -' + (s * 0.35) + ' l' + (s * 0.65) + ' -' + (s * 0.35) + ' z" fill="' + c('#ffe08a') + '"/>';
    }
    function m50Art(sp, c, sil) {
      var s = '';
      var e = 'rgba(90,60,40,.14)';
      if (sp.id === 'ddallang') {
        s += '<ellipse cx="23" cy="13" rx="4.6" ry="11" fill="' + c(sp.c1) + '" stroke="' + e + '" transform="rotate(-10 23 20)"/>' +
             '<ellipse cx="23" cy="14" rx="2.2" ry="7" fill="' + c(sp.c2) + '" transform="rotate(-10 23 20)"/>' +
             '<ellipse cx="41" cy="13" rx="4.6" ry="11" fill="' + c(sp.c1) + '" stroke="' + e + '" transform="rotate(10 41 20)"/>' +
             '<ellipse cx="41" cy="14" rx="2.2" ry="7" fill="' + c(sp.c2) + '" transform="rotate(10 41 20)"/>';
        s += m50Body(c, sp) + '<circle cx="47" cy="50" r="5.5" fill="' + c(sp.c2) + '" stroke="' + e + '"/>' +
             '<rect x="44.5" y="48" width="5" height="5" rx="1.5" fill="' + c(sp.c1) + '" stroke="' + e + '"/>' +
             '<circle cx="46" cy="50.5" r="1" fill="' + c('#f2c14e') + '"/>' + m50Head(c, sp);
        s += '<circle cx="41.5" cy="16.5" r="2.6" fill="' + c('#f2c14e') + '" stroke="' + c('#d9a12a') + '"/>' +
             '<path d="M39.5 14.5 L41.5 11.5 L43.5 14.5 Z" fill="' + c(sp.c2) + '"/>';
        s += m50Face(c, sil);
      } else if (sp.id === 'pocket_otter') {
        s += '<circle cx="21" cy="18" r="4.2" fill="' + c(sp.c1) + '" stroke="' + e + '"/><circle cx="43" cy="18" r="4.2" fill="' + c(sp.c1) + '" stroke="' + e + '"/>' +
             '<circle cx="21" cy="18" r="2" fill="' + c(sp.c2) + '"/><circle cx="43" cy="18" r="2" fill="' + c(sp.c2) + '"/>';
        s += '<ellipse cx="51" cy="55" rx="8" ry="3.4" fill="' + c(sp.c1) + '" stroke="' + e + '" transform="rotate(16 51 55)"/>';
        s += m50Body(c, sp) + m50Head(c, sp);
        s += '<path d="M20 43 Q32 38 44 43 L44 56 Q32 60 20 56 Z" fill="' + c(sp.c2) + '" stroke="' + e + '"/>' +
             '<rect x="23" y="46" width="7" height="5" rx="1.3" fill="' + c(sp.c1) + '" stroke="' + e + '"/>' +
             '<rect x="34" y="46" width="7" height="5" rx="1.3" fill="' + c(sp.c1) + '" stroke="' + e + '"/>' +
             '<circle cx="26.5" cy="42.5" r="1" fill="' + c('#f2c14e') + '"/><circle cx="32" cy="41" r="1" fill="' + c('#f2c14e') + '"/><circle cx="37.5" cy="42.5" r="1" fill="' + c('#f2c14e') + '"/>' +
             '<rect x="38" y="36" width="7" height="4" rx="1.2" fill="' + c('#ffffff') + '" stroke="' + e + '"/>';
        s += '<path d="M17 30 L12 28 M17 32 L12 33 M47 30 L52 28 M47 32 L52 33" stroke="' + c('#c9a37a') + '" stroke-width="1" stroke-linecap="round"/>';
        s += m50Face(c, sil) + '<ellipse cx="32" cy="34" rx="4" ry="3" fill="' + c(sp.c2) + '"/>' + '<circle cx="32" cy="32.5" r="1.4" fill="' + c('#4a3a2e') + '"/>';
      } else if (sp.id === 'soltheol_yang') {
        s += '<circle cx="21" cy="20" r="6" fill="' + c(sp.c1) + '" stroke="' + e + '"/><circle cx="32" cy="14" r="7" fill="' + c(sp.c1) + '" stroke="' + e + '"/>' +
             '<circle cx="43" cy="20" r="6" fill="' + c(sp.c1) + '" stroke="' + e + '"/><circle cx="16" cy="28" r="4.5" fill="' + c(sp.c1) + '"/><circle cx="48" cy="28" r="4.5" fill="' + c(sp.c1) + '"/>';
        s += m50Body(c, sp) + m50Head(c, sp);
        s += '<path d="M23 42 L41 42 L42 57 L22 57 Z" fill="' + c(sp.c2) + '" stroke="' + e + '"/>' +
             '<path d="M25 42 L27 37 M39 42 L37 37" stroke="' + c(sp.c2) + '" stroke-width="2" stroke-linecap="round"/>' +
             '<rect x="28" y="48" width="8" height="5" rx="1.3" fill="' + c(sp.c1) + '" stroke="' + e + '"/>';
        s += '<line x1="47" y1="52" x2="56" y2="42" stroke="' + c('#c9a37a') + '" stroke-width="2" stroke-linecap="round"/>' +
             '<path d="M54 41 L59 37 L58 44 Z" fill="' + c(sp.c2) + '" stroke="' + e + '"/>';
        s += m50Face(c, sil);
      } else if (sp.id === 'bongsong_frog') {
        s += '<circle cx="24" cy="18" r="6.5" fill="' + c(sp.c1) + '" stroke="' + e + '"/><circle cx="40" cy="18" r="6.5" fill="' + c(sp.c1) + '" stroke="' + e + '"/>' +
             '<circle cx="24" cy="18" r="2.2" fill="' + c('#4a3a2e') + '"/><circle cx="40" cy="18" r="2.2" fill="' + c('#4a3a2e') + '"/>';
        s += m50Body(c, sp) + m50Head(c, sp);
        s += '<path d="M19 22 Q32 8 45 22 Q32 18 19 22 Z" fill="' + c(sp.c2) + '" stroke="' + e + '"/>' +
             '<circle cx="32" cy="12" r="3.6" fill="' + c(sp.c2) + '" stroke="' + e + '"/>';
        s += '<circle cx="18" cy="34" r="2" fill="none" stroke="' + c(sp.c2) + '" stroke-width="1.2"/><circle cx="15" cy="31" r="1.3" fill="none" stroke="' + c(sp.c2) + '" stroke-width="1.1"/>' +
             '<circle cx="46" cy="34" r="2" fill="none" stroke="' + c(sp.c2) + '" stroke-width="1.2"/><circle cx="49" cy="31" r="1.3" fill="none" stroke="' + c(sp.c2) + '" stroke-width="1.1"/>';
        s += '<path d="M49 47 q5 6 0 10 q-5 -4 0 -10z" fill="' + c('#bfe3f5') + '" stroke="' + e + '"/>';
        s += m50Face(c, sil, { noMouth: false });
      } else if (sp.id === 'juggeok_gom') {
        s += '<rect x="45" y="14" width="6" height="13" rx="2" fill="' + c('#e8c9a0') + '" stroke="' + e + '" transform="rotate(18 48 20)"/>' +
             '<rect x="48" y="28" width="3" height="20" rx="1.5" fill="' + c('#d9b382') + '" transform="rotate(18 48 38)"/>';
        s += '<circle cx="20" cy="17" r="5" fill="' + c(sp.c1) + '" stroke="' + e + '"/><circle cx="44" cy="17" r="5" fill="' + c(sp.c1) + '" stroke="' + e + '"/>';
        s += m50Body(c, sp) + m50Head(c, sp);
        s += '<rect x="22" y="9" width="20" height="7" rx="2" fill="' + c('#ffffff') + '" stroke="' + e + '"/>' +
             '<circle cx="25" cy="8" r="4.4" fill="' + c('#ffffff') + '" stroke="' + e + '"/><circle cx="32" cy="6" r="5" fill="' + c('#ffffff') + '" stroke="' + e + '"/>' +
             '<circle cx="39" cy="8" r="4.4" fill="' + c('#ffffff') + '" stroke="' + e + '"/>';
        s += m50Face(c, sil, { noMouth: true }) + '<ellipse cx="32" cy="35" rx="5.5" ry="4" fill="' + c(sp.c2) + '"/>' +
             '<ellipse cx="32" cy="33" rx="1.8" ry="1.3" fill="' + c('#4a3a2e') + '"/>' +
             '<path d="M29 37 Q32 39.5 35 37" stroke="' + c('#c96f5a') + '" stroke-width="1.4" fill="none" stroke-linecap="round"/>';
      } else if (sp.id === 'ttalgi_fox') {
        s += '<path d="M19 22 L21 8 L31 17 Z" fill="' + c(sp.c1) + '" stroke="' + e + '"/><path d="M45 22 L43 8 L33 17 Z" fill="' + c(sp.c1) + '" stroke="' + e + '"/>' +
             '<path d="M22 19 L23 12 L28 17 Z" fill="' + c(sp.c2) + '"/><path d="M42 19 L41 12 L36 17 Z" fill="' + c(sp.c2) + '"/>';
        s += '<circle cx="48" cy="50" r="6" fill="' + c('#fff6ea') + '" stroke="' + e + '"/>' +
             '<path d="M44 50 a4 4 0 1 0 4 -4" stroke="' + c(sp.c2) + '" stroke-width="1.4" fill="none" stroke-linecap="round"/>';
        s += m50Body(c, sp) + m50Head(c, sp);
        s += '<path d="M23 13 Q32 4 41 13 Q32 17 23 13 Z" fill="' + c('#f28b9b') + '" stroke="' + e + '"/>' +
             '<path d="M30 9 L32 5 L34 9 Z" fill="' + c('#8fd08a') + '"/>' +
             '<circle cx="28" cy="12" r="0.8" fill="' + c('#fff3c4') + '"/><circle cx="32" cy="13" r="0.8" fill="' + c('#fff3c4') + '"/><circle cx="36" cy="12" r="0.8" fill="' + c('#fff3c4') + '"/>';
        s += m50Face(c, sil, { noMouth: true }) + '<ellipse cx="32" cy="35" rx="4.6" ry="3.4" fill="' + c(sp.c2) + '"/>' +
             '<ellipse cx="32" cy="33.5" rx="1.5" ry="1.1" fill="' + c('#4a3a2e') + '"/>';
      } else if (sp.id === 'nasa_mole') {
        s += '<rect x="46" y="30" width="2.6" height="15" rx="1" fill="' + c('#b9c4d4') + '" stroke="' + e + '" transform="rotate(20 47 37)"/>' +
             '<circle cx="52" cy="30" r="3.2" fill="none" stroke="' + c('#b9c4d4') + '" stroke-width="2.2"/>';
        s += m50Body(c, sp) + m50Head(c, sp);
        s += '<path d="M17 22 Q32 4 47 22 Z" fill="' + c(sp.c2) + '" stroke="' + e + '"/>' +
             '<rect x="14.5" y="21" width="35" height="3.6" rx="1.8" fill="' + c(sp.c2) + '" stroke="' + e + '"/>' +
             '<path d="M24 21 Q32 7 40 21" stroke="' + c(sp.c1) + '" stroke-width="1.4" fill="none" opacity=".8"/>';
        s += m50Face(c, sil, { noMouth: true });
        s += '<ellipse cx="32" cy="35.5" rx="5" ry="4" fill="' + c(sp.c2) + '" stroke="' + e + '"/>' +
             '<path d="M32 30.5 l1.4 2.8 l3.1 .4 l-2.3 2 l.7 3.1 l-2.9 -1.7 l-2.9 1.7 l.7 -3.1 l-2.3 -2 l3.1 -.4 z" fill="' + c('#fff3b0') + '" stroke="' + c('#d9a12a') + '" stroke-width="0.8"/>';
      } else if (sp.id === 'jeongu_owl') {
        s += '<path d="M20 18 L17.5 8 L27 14 Z" fill="' + c(sp.c1) + '" stroke="' + e + '"/><path d="M44 18 L46.5 8 L37 14 Z" fill="' + c(sp.c1) + '" stroke="' + e + '"/>';
        s += m50Body(c, sp) + m50Head(c, sp);
        s += '<circle cx="32" cy="8" r="4.2" fill="' + c('#FFF3B0') + '" stroke="' + c('#d9a12a') + '"/><rect x="30.5" y="11.6" width="3" height="2.4" rx="1" fill="' + c('#b9a37a') + '"/>' +
             '<path d="M32 1.5 L32 3.5 M25 3.5 L26.5 5 M39 3.5 L37.5 5" stroke="' + c('#ffe08a') + '" stroke-width="1.3" stroke-linecap="round"/>';
        s += '<circle cx="26.5" cy="29" r="5" fill="none" stroke="' + c('#5a4a3a') + '" stroke-width="1.2"/><circle cx="37.5" cy="29" r="5" fill="none" stroke="' + c('#5a4a3a') + '" stroke-width="1.2"/>' +
             '<path d="M31.5 29 L32.5 29" stroke="' + c('#5a4a3a') + '" stroke-width="1.2"/>';
        s += '<rect x="19" y="49" width="26" height="4" rx="1.6" fill="' + c(sp.c2) + '" stroke="' + e + '"/>' +
             '<rect x="29.5" y="48.4" width="5" height="5.2" rx="1" fill="' + c('#f2c14e') + '"/>';
        s += m50Face(c, sil);
      } else if (sp.id === 'geopum_cat') {
        s += '<path d="M19 22 L21 8 L31 17 Z" fill="' + c(sp.c1) + '" stroke="' + e + '"/><path d="M45 22 L43 8 L33 17 Z" fill="' + c(sp.c1) + '" stroke="' + e + '"/>' +
             '<circle cx="20" cy="10" r="3.4" fill="' + c('#ffffff') + '" opacity=".95" stroke="' + e + '"/><circle cx="23.5" cy="7.5" r="2.2" fill="' + c('#ffffff') + '" opacity=".95"/><circle cx="16.5" cy="7" r="1.6" fill="' + c('#ffffff') + '" opacity=".9"/>' +
             '<circle cx="44" cy="10" r="3.4" fill="' + c('#ffffff') + '" opacity=".95" stroke="' + e + '"/><circle cx="40.5" cy="7.5" r="2.2" fill="' + c('#ffffff') + '" opacity=".95"/><circle cx="47.5" cy="7" r="1.6" fill="' + c('#ffffff') + '" opacity=".9"/>';
        s += m50Body(c, sp) + m50Head(c, sp);
        s += '<path d="M23 44 L30 44 L31 58 L22 58 Z" fill="' + c('#d9c9f0') + '" stroke="' + e + '"/>' +
             '<rect x="24.5" y="39.5" width="4" height="4.5" rx="1" fill="' + c('#bfa7e0') + '" stroke="' + e + '"/>' +
             '<circle cx="23" cy="47" r="2.4" fill="' + c(sp.c1) + '" stroke="' + e + '"/><circle cx="30.5" cy="47" r="2.4" fill="' + c(sp.c1) + '" stroke="' + e + '"/>';
        s += m50Face(c, sil);
      } else if (sp.id === 'lemon_raccoon') {
        s += '<circle cx="21" cy="18" r="4.2" fill="' + c(sp.c1) + '" stroke="' + e + '"/><circle cx="43" cy="18" r="4.2" fill="' + c(sp.c1) + '" stroke="' + e + '"/>';
        s += '<ellipse cx="49" cy="52" rx="5" ry="3" fill="' + c(sp.c1) + '" stroke="' + e + '" transform="rotate(20 49 52)"/>' +
             '<path d="M46 51 L52 53.5 M45 54 L51 56" stroke="' + c('#7a6a8a') + '" stroke-width="1.4" stroke-linecap="round"/>';
        s += m50Body(c, sp) + m50Head(c, sp);
        s += '<ellipse cx="25" cy="29.5" rx="5.5" ry="4.5" fill="' + c('#7a6a8a') + '" opacity=".5"/><ellipse cx="39" cy="29.5" rx="5.5" ry="4.5" fill="' + c('#7a6a8a') + '" opacity=".5"/>';
        s += '<circle cx="42.5" cy="14" r="4.6" fill="' + c('#FFF0A6') + '" stroke="' + c('#e2c24e') + '"/>' +
             '<path d="M42.5 14 L42.5 10 M42.5 14 L46 14 M42.5 14 L40 17" stroke="' + c('#e2c24e') + '" stroke-width="1"/>';
        s += '<path d="M27 41 L32 43.5 L27 46 Z" fill="' + c('#e88a9a') + '"/><path d="M37 41 L32 43.5 L37 46 Z" fill="' + c('#e88a9a') + '"/><circle cx="32" cy="43.5" r="1.6" fill="' + c('#c96f7a') + '"/>';
        s += m50Face(c, sil, { noMouth: true }) + '<ellipse cx="32" cy="35" rx="4.4" ry="3.2" fill="' + c(sp.c2) + '"/><ellipse cx="32" cy="33.5" rx="1.5" ry="1.1" fill="' + c('#4a3a2e') + '"/>';
      } else if (sp.id === 'jangbu_panda') {
        s += '<circle cx="20" cy="17" r="5" fill="' + c('#4a4a55') + '"/><circle cx="44" cy="17" r="5" fill="' + c('#4a4a55') + '"/>';
        s += m50Body(c, sp) + m50Head(c, sp);
        s += '<ellipse cx="26.5" cy="29.5" rx="5" ry="4.2" fill="' + c('#4a4a55') + '" opacity=".85"/><ellipse cx="37.5" cy="29.5" rx="5" ry="4.2" fill="' + c('#4a4a55') + '" opacity=".85"/>';
        s += '<circle cx="26.5" cy="29" r="4.6" fill="none" stroke="' + c('#5a4a3a') + '" stroke-width="1"/><circle cx="37.5" cy="29" r="4.6" fill="none" stroke="' + c('#5a4a3a') + '" stroke-width="1"/>' +
             '<path d="M31 29 L33 29" stroke="' + c('#5a4a3a') + '" stroke-width="1"/>';
        s += '<rect x="20" y="42" width="24" height="15" rx="2.2" fill="' + c('#ffd9a0') + '" stroke="' + c('#b58a4a') + '"/>' +
             '<line x1="32" y1="42" x2="32" y2="57" stroke="' + c('#b58a4a') + '" stroke-width="1.2"/>' +
             '<path d="M23 46 H29 M23 49 H29 M23 52 H28 M35 46 H41 M35 49 H41 M35 52 H40" stroke="' + c('#b58a4a') + '" stroke-width="1" stroke-linecap="round"/>';
        s += '<circle cx="49" cy="55" r="4.2" fill="' + c('#f2c14e') + '" stroke="' + c('#d9a12a') + '"/>' +
             '<path d="M47 51.5 L49 53 L51 51.5" stroke="' + c('#d9a12a') + '" stroke-width="1.2" fill="none"/>';
        s += m50Face(c, sil);
      } else if (sp.id === 'yeolsoe_deer') {
        s += '<path d="M20 42 Q32 38 44 42 L47 58 L17 58 Z" fill="' + c(sp.c2) + '" stroke="' + e + '"/>';
        s += '<path d="M22 17 Q18 8 12 9 M22 15 Q17 12 16 6 M42 17 Q46 8 52 9 M42 15 Q47 12 48 6" stroke="' + c('#c9a37a') + '" stroke-width="2" fill="none" stroke-linecap="round"/>' +
             '<circle cx="12" cy="11" r="2.4" fill="' + c('#f2c14e') + '" stroke="' + c('#d9a12a') + '"/><circle cx="16" cy="7" r="2" fill="' + c('#f2c14e') + '" stroke="' + c('#d9a12a') + '"/>' +
             '<circle cx="52" cy="11" r="2.4" fill="' + c('#f2c14e') + '" stroke="' + c('#d9a12a') + '"/><circle cx="48" cy="7" r="2" fill="' + c('#f2c14e') + '" stroke="' + c('#d9a12a') + '"/>';
        s += m50Body(c, sp) + m50Head(c, sp);
        s += '<ellipse cx="18" cy="24" rx="4" ry="6" fill="' + c(sp.c1) + '" stroke="' + e + '" transform="rotate(-30 18 24)"/>' +
             '<ellipse cx="46" cy="24" rx="4" ry="6" fill="' + c(sp.c1) + '" stroke="' + e + '" transform="rotate(30 46 24)"/>';
        s += m50Face(c, sil, { noMouth: true }) + '<ellipse cx="32" cy="35" rx="4.4" ry="3.2" fill="' + c(sp.c2) + '"/><ellipse cx="32" cy="33.6" rx="1.5" ry="1.1" fill="' + c('#4a3a2e') + '"/>';
      } else if (sp.id === 'byeol_giraffe') {
        s += '<line x1="26" y1="15" x2="26" y2="8" stroke="' + c('#e0b87a') + '" stroke-width="2.2" stroke-linecap="round"/><circle cx="26" cy="7" r="2.3" fill="' + c('#e0b87a') + '"/>' +
             '<line x1="38" y1="15" x2="38" y2="8" stroke="' + c('#e0b87a') + '" stroke-width="2.2" stroke-linecap="round"/><circle cx="38" cy="7" r="2.3" fill="' + c('#e0b87a') + '"/>';
        s += m50Body(c, sp) + m50Head(c, sp);
        s += '<ellipse cx="24" cy="22" rx="3.4" ry="2.6" fill="' + c(sp.c2) + '"/><ellipse cx="40" cy="22" rx="3.4" ry="2.6" fill="' + c(sp.c2) + '"/><ellipse cx="33" cy="16" rx="3" ry="2.2" fill="' + c(sp.c2) + '"/>' +
             '<ellipse cx="25" cy="50" rx="3.4" ry="2.6" fill="' + c(sp.c2) + '"/><ellipse cx="40" cy="50" rx="3.4" ry="2.6" fill="' + c(sp.c2) + '"/>';
        s += '<path d="M17 40 Q21 36 25 40 Q29 36 33 40 Q37 36 41 40 Q46 37 48 43 Q40 47 32 45 Q24 47 16 43 Z" fill="' + c('#ffffff') + '" stroke="' + e + '"/>';
        s += '<circle cx="32" cy="53" r="3.2" fill="' + c('#FFF3B0') + '" stroke="' + c('#d9a12a') + '"/><path d="M34 51.5 a2.4 2.4 0 1 0 0 3.2 a1.8 1.8 0 1 1 0 -3.2z" fill="' + c('#e6d7ff') + '"/>';
        s += m50Sparkle(c, 12, 34, 2.6) + m50Sparkle(c, 52, 26, 2.4) + m50Sparkle(c, 50, 40, 1.8);
        s += m50Face(c, sil, { noMouth: true }) + '<ellipse cx="32" cy="35" rx="4.6" ry="3.2" fill="' + c(sp.c2) + '"/>';
      } else if (sp.id === 'kkum_whale') {
        s += '<ellipse cx="32" cy="35" rx="18" ry="13" fill="' + c(sp.c1) + '" stroke="' + e + '"/>' +
             '<ellipse cx="32" cy="42" rx="14" ry="6" fill="' + c(sp.c2) + '" opacity=".9"/>' +
             '<path d="M49 31 L59 23 L56 36 Z" fill="' + c(sp.c2) + '" stroke="' + e + '"/>' +
             '<circle cx="56" cy="24" r="1.6" fill="' + c('#ffe08a') + '"/><path d="M57 36 l1 2 l2 .8 l-2 .8 l-1 2 l-1 -2 l-2 -.8 l2 -.8 z" fill="' + c('#ffe08a') + '"/>';
        s += '<ellipse cx="21" cy="47" rx="6.5" ry="4" fill="' + c('#fff6ea') + '" stroke="' + e + '" transform="rotate(-20 21 47)"/>' +
             '<ellipse cx="40" cy="47" rx="5.5" ry="3.4" fill="' + c('#fff6ea') + '" stroke="' + e + '" transform="rotate(16 40 47)"/>';
        s += '<circle cx="24" cy="33" r="2.2" fill="' + c('#4a3a2e') + '"/><circle cx="38" cy="33" r="2.2" fill="' + c('#4a3a2e') + '"/>' +
             '<circle cx="23.2" cy="32.2" r="0.8" fill="#fff"/><circle cx="37.2" cy="32.2" r="0.8" fill="#fff"/>' +
             '<path d="M28 38 Q32 41 36 38" stroke="' + c('#c96f5a') + '" stroke-width="1.6" fill="none" stroke-linecap="round"/>' +
             '<ellipse cx="20" cy="37" rx="2.8" ry="1.7" fill="' + c('#ffb3c1') + '" opacity="' + (sil ? '0.35' : '0.8') + '"/><ellipse cx="42" cy="37" rx="2.8" ry="1.7" fill="' + c('#ffb3c1') + '" opacity="' + (sil ? '0.35' : '0.8') + '"/>';
        s += '<circle cx="45" cy="15" r="3.2" fill="none" stroke="' + c('#bfe3f5') + '" stroke-width="1.4"/><circle cx="50" cy="9" r="2" fill="none" stroke="' + c('#bfe3f5') + '" stroke-width="1.2"/>' +
             '<path d="M27 22 Q26 15 23 13 M27 22 Q29 15 32 14" stroke="' + c('#bfe3f5') + '" stroke-width="1.5" fill="none" stroke-linecap="round"/>';
        s += m50Sparkle(c, 10, 22, 2.6) + m50Sparkle(c, 16, 30, 1.8);
      }
      return s;
    }
    function m50Svg(sp, opt) {
      opt = opt || {};
      var sil = !!opt.sil;
      function c(hex) { return sil ? '#cbb8a2' : hex; }
      var size = opt.size || 64;
      return '<svg class="m50-svg' + (sil ? ' m50-svg-sil' : '') + '" viewBox="0 0 64 64" width="' + size + '" height="' + size +
        '" aria-hidden="true" data-sp="' + sp.id + '" data-sil="' + (sil ? '1' : '0') + '">' + m50Art(sp, c, sil) + '</svg>';
    }

    /* ---------------- 3) 도감 상태 (ha_m50_dex) ---------------- */
    function m50DexState() {
      var d = m50JsonRead(K_DEX, null) || {};
      if (!d.owned || typeof d.owned !== 'object') d.owned = {};
      if (!d.staff || typeof d.staff !== 'object') d.staff = {};
      if (!d.miles || typeof d.miles !== 'object') d.miles = {};
      return d;
    }
    function m50DexCount(d) {
      d = d || m50DexState();
      var n = 0;
      for (var i = 0; i < M50_SP.length; i++) if (d.owned[M50_SP[i].id]) n++;
      return n;
    }
    var M50_MILES = [
      { n: 3, coin: 300, rep: 8 },
      { n: 7, coin: 700, rep: 12 },
      { n: 14, coin: 1500, rep: 20 }
    ];
    function m50CheckMilestones(d) {
      d = d || m50DexState();
      var out = [], cnt = m50DexCount(d);
      for (var i = 0; i < M50_MILES.length; i++) {
        var m = M50_MILES[i];
        if (cnt >= m.n && !d.miles[m.n]) {
          d.miles[m.n] = Date.now();
          out.push(m);
          try {
            if (typeof G !== 'undefined' && G) {
              G.cash += m.coin;
              if (G.rep) G.rep.kind = Math.min(100, (G.rep.kind || 50) + m.rep);
              if (G.stats) G.stats.m50DexReward = (G.stats.m50DexReward || 0) + m.coin;
              if (typeof saveState === 'function') saveState(true);
              if (typeof updateHud === 'function') updateHud();
            }
          } catch (e) {}
        }
      }
      if (out.length) {
        m50JsonWrite(K_DEX, d);
        for (var k = 0; k < out.length; k++) {
          try { showToast('🎉 동물 도감 ' + out[k].n + '종 달성! 💰' + out[k].coin + '코인 · ⭐명성 UP'); } catch (e2) {}
        }
      }
      return out;
    }
    function m50RegisterSpecies(spId, via, staffId, noMile) {
      var sp = m50SpById(spId);
      if (!sp) return null;
      var d = m50DexState();
      if (staffId && d.staff[staffId]) return { isNew: false, sp: sp, count: m50DexCount(d), rewards: [], dup: true };
      var isNew = !d.owned[spId];
      if (isNew) d.owned[spId] = { firstAt: Date.now(), count: 1, via: via || 'hire' };
      else d.owned[spId].count = (d.owned[spId].count || 1) + 1;
      if (staffId) d.staff[staffId] = spId;
      m50JsonWrite(K_DEX, d);
      var rewards = noMile ? [] : m50CheckMilestones(d);
      return { isNew: isNew, sp: sp, count: m50DexCount(d), rewards: rewards };
    }
    function m50PickSpeciesForRole(role, seed) {
      var pool = [];
      for (var i = 0; i < M50_SP.length; i++) {
        var s = M50_SP[i];
        if (s.star >= 5) continue;
        if (role === 'server') { if (s.group === 'cook' || s.group === 'bar') pool.push(s); }
        else if (role === 'reception') { if (s.group === 'front' || s.group === 'manager') pool.push(s); }
        else if (role === 'cleaner') { if (s.group === 'clean') pool.push(s); }
        else if (role === 'repair' || role === 'builder') { if (s.group === 'repair') pool.push(s); }
      }
      if (!pool.length) pool = M50_SP.filter(function (s) { return s.star < 5; });
      var h = 2166136261;
      var str = String(seed || 'x');
      for (var k = 0; k < str.length; k++) { h ^= str.charCodeAt(k); h = (h * 16777619) >>> 0; }
      return pool[h % pool.length];
    }
    function m50SyncDexFromStaff() {
      if (typeof G === 'undefined' || !G || !G.staff) return 0;
      var d = m50DexState(), added = 0, changed = false;
      for (var i = 0; i < G.staff.length; i++) {
        var s = G.staff[i];
        if (!s || !s.id) continue;
        if (d.staff[s.id]) continue;
        var sp = m50PickSpeciesForRole(s.role, s.id);
        d.staff[s.id] = sp.id;
        if (!d.owned[sp.id]) { d.owned[sp.id] = { firstAt: Date.now(), count: 1, via: 'staff' }; added++; }
        else d.owned[sp.id].count = (d.owned[sp.id].count || 1) + 1;
        changed = true;
      }
      if (changed) m50JsonWrite(K_DEX, d);
      return added;
    }
    function m50SpPrimary(sp) {
      if (sp.group === 'front') return 'kind';
      if (sp.group === 'clean') return 'clean';
      if (sp.group === 'cook') return 'cook';
      if (sp.group === 'repair') return 'repair';
      if (sp.group === 'bar') return 'kind';
      if (sp.group === 'manager') return 'manage';
      return sp.role === 'server' ? 'cook' : 'kind';
    }
    function m50SpStats(sp, star) {
      var base = M34_ROLE_STAT_BASE[sp.role] || M34_ROLE_STAT_BASE.reception;
      var out = {};
      var seed = hashStr(sp.id + ':' + star);
      var prim = m50SpPrimary(sp);
      for (var i = 0; i < M34_STAT_KEYS.length; i++) {
        var k = M34_STAT_KEYS[i];
        var isP = (k === prim) || (k === M34_ROLE_PRIMARY[sp.role]);
        var jit = (parseInt(seed.charAt(i % seed.length) || '0', 16) % 7) - 3;
        out[k] = clamp(Math.round(base[k] + (star - 2) * (isP ? 11 : 4) + jit), 1, 100);
      }
      if (prim && out[prim] !== undefined) out[prim] = clamp(out[prim] + 6, 1, 100);
      return out;
    }
    function m50SpCost(sp, star) {
      return Math.round(ROLE_INFO[sp.role].hire * (0.7 + 0.45 * star) / 10) * 10;
    }

    /* ---------------- 4) 황금 벨 스카우트 상태 (ha_m50_bell) ---------------- */
    function m50BellState() {
      var b = m50JsonRead(K_BELL, null) || {};
      b.pulls = b.pulls | 0;
      b.since4 = b.since4 | 0;
      b.since5 = b.since5 | 0;
      b.total5 = b.total5 | 0;
      return b;
    }
    function m50BellSave(b) { m50JsonWrite(K_BELL, b); }
    var M50_ODDS = [0.40, 0.30, 0.18, 0.09, 0.03];
    function m50RollStar(st) {
      st = st || { since4: 0, since5: 0 };
      if ((st.since5 | 0) >= 30) return 5;
      if ((st.since4 | 0) >= 10) return Math.random() < 0.25 ? 5 : 4;
      var r = Math.random();
      var acc = 0;
      for (var i = 0; i < 5; i++) { acc += M50_ODDS[i]; if (r < acc) return i + 1; }
      return 5;
    }
    function m50PickSpecies(star) {
      var pool = M50_SP.filter(function (s) { return s.star === star; });
      if (!pool.length) pool = M50_SP.slice();
      var dex = m50DexState();
      var fresh = pool.filter(function (s) { return !dex.owned[s.id]; });
      var arr = fresh.length ? fresh : pool;
      return arr[Math.floor(Math.random() * arr.length) % arr.length];
    }
    var m50Bell = { phase: 'idle', spId: null, star: 0, stats: null, cost: 0, timer: null, lastHire: null, lastRoll: null };

    /* Web Audio — 귀여운 황금 벨 '딩' (음소거 연동) */
    var m50Actx = null;
    function m50IsMuted() { try { return !!(typeof AudioFX !== 'undefined' && AudioFX.isMuted && AudioFX.isMuted()); } catch (e) { return false; } }
    function m50Ding() {
      try {
        if (m50IsMuted()) return false;
        var AC = window.AudioContext || window.webkitAudioContext;
        if (!AC) return false;
        if (!m50Actx) m50Actx = new AC();
        var cc = m50Actx;
        try { if (cc.state === 'suspended' && cc.resume) cc.resume(); } catch (e0) {}
        var t0 = cc.currentTime;
        var freqs = [1568, 2093, 2637];
        for (var i = 0; i < freqs.length; i++) {
          var o = cc.createOscillator(), g = cc.createGain();
          o.type = i === 0 ? 'sine' : 'triangle';
          o.frequency.setValueAtTime(freqs[i], t0);
          g.gain.setValueAtTime(0.0001, t0);
          g.gain.exponentialRampToValueAtTime(i === 0 ? 0.16 : 0.07, t0 + 0.008);
          g.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.55 + i * 0.08);
          o.connect(g); g.connect(cc.destination);
          o.start(t0); o.stop(t0 + 0.9);
        }
        m50Bell.lastDingAt = Date.now();
        return true;
      } catch (e) { return false; }
    }

    function m50BellOddsHtml(st) {
      var c4 = Math.max(0, 10 - (st.since4 | 0));
      var c5 = Math.max(0, 30 - (st.since5 | 0));
      return '<div class="m50-odds" id="m50BellOdds">' +
        '<div class="m50-odds-t">🎲 등급 확률 <small>(조회 전 공개)</small></div>' +
        '<div class="m50-odds-row" id="m50OddsRow">' +
          '<span class="m50-odds-1">1★ <b>40%</b></span><span class="m50-odds-2">2★ <b>30%</b></span><span class="m50-odds-3">3★ <b>18%</b></span><span class="m50-odds-4">4★ <b>9%</b></span><span class="m50-odds-5">5★ <b>3%</b></span>' +
        '</div>' +
        '<div class="m50-ceil" id="m50CeilText">🛡️ 천장: 10회 연속 4★ 미만 → 다음 4★ 이상 보장 · 30회 5★ 미등장 → 다음 5★ 보장<br>' +
          '지금까지 <b>' + st.pulls + '</b>회 · 다음 4★까지 <b id="m50Ceil4">' + c4 + '</b>회 · 다음 5★까지 <b id="m50Ceil5">' + c5 + '</b>회</div>' +
        '<div class="m50-free">💛 현금 결제 0원 · 호텔 코인 전용 · ‘다음에 만나기’는 무료</div>' +
      '</div>';
    }

    function m50OpenBell() {
      if (typeof G === 'undefined' || !G) return;
      m50SyncDexFromStaff();
      m50Bell.timer && (clearTimeout(m50Bell.timer), m50Bell.timer = null);
      m50Bell.phase = 'idle'; m50Bell.spId = null; m50Bell.star = 0; m50Bell.stats = null; m50Bell.cost = 0;
      m50RenderBell();
    }
    function m50RenderBell() {
      var st = m50BellState();
      var sp = m50Bell.spId ? m50SpById(m50Bell.spId) : null;
      var phase = m50Bell.phase;
      var html = '<div class="m50-bell" id="m50BellRoot" data-phase="' + phase + '">' + m50BellOddsHtml(st);
      var domeCand = '';
      if (sp && phase !== 'idle') domeCand = m50Svg(sp, { sil: phase === 'revealing', size: 60 });
      html += '<div class="m50-dome-stage" id="m50DomeStage" data-open="' + (phase === 'revealing' || phase === 'revealed' ? '1' : '0') + '">' +
        '<div class="m50-dome" id="m50Dome">' +
          '<div class="m50-dome-glow"></div>' +
          '<div class="m50-dome-cand" id="m50DomeCand">' + domeCand + '</div>' +
          '<div class="m50-dome-lid" id="m50DomeLid"><span class="m50-dome-knob"></span></div>' +
          '<div class="m50-dome-base" id="m50DomeBase"></div>' +
          '<div class="m50-dome-glint" id="m50DomeGlint">✦</div>' +
        '</div>' +
      '</div>';
      if (phase === 'idle') {
        html += '<button class="m50-bell-btn" id="m50BellBtn" type="button">🔔 딩! 황금 벨 울리기 <small>무료 조회</small></button>' +
          '<div class="m50-bell-hint">벨을 울리면 룸서비스 돔이 반짝이며 열리고 동물 후보 1명이 등장해요 (탭하면 바로 열려요)</div>';
      } else if (phase === 'revealing') {
        html += '<div class="m50-bell-hint" id="m50RevealHint">✨ 돔이 반짝이며 열리는 중… <b>탭하면 건너뛰기</b></div>';
      } else if (phase === 'revealed' && sp) {
        html += m50CandHtml(sp, m50Bell.star, m50Bell.stats, m50Bell.cost);
      } else if (phase === 'hired' && sp) {
        html += m50UnlockHtml(sp, m50Bell.star, m50Bell.obj || null);
      } else if (phase === 'passed') {
        html += '<div class="m50-passed" id="m50Passed">👋 다음에 또 불러주세요!</div>';
      }
      html += '</div>';
      openModal('🔔 황금 벨 스카우트', html, function (body) { m50BindBell(body); });
      if (phase === 'revealing') {
        m50Bell.timer = setTimeout(function () { try { m50BellFinishReveal(); } catch (e) {} }, 1150);
      }
    }
    function m50CandHtml(sp, star, stats, cost) {
      var can = (typeof G !== 'undefined' && G) ? (G.cash >= cost) : false;
      var rows = '';
      for (var i = 0; i < M34_STAT_KEYS.length; i++) {
        var k = M34_STAT_KEYS[i], v = stats[k];
        rows += '<div class="m34-stat-row"><span class="m34-stat-l">' + M34_STAT_EMOJI[k] + ' ' + M34_STAT_LABEL[k] + '</span>' +
          '<span class="m34-stat-track"><span class="m34-stat-fill" style="width:' + v + '%"></span></span><b class="m34-stat-v">' + v + '</b></div>';
      }
      var rb = ROLE_INFO[sp.role] || { emoji: '👤' };
      return '<div class="m50-cand" id="m50Cand" data-sp="' + sp.id + '" data-star="' + star + '">' +
        '<div class="m50-cand-top">' +
          '<span class="m50-cand-name">' + esc(sp.name) + '</span>' +
          '<span class="m50-cand-stars">' + m50StarStr(star) + '</span>' +
        '</div>' +
        '<div class="m50-cand-badges">' +
          '<span class="m50-role-badge" id="m50RecBadge">추천 역할: ' + (rb.emoji || '') + ' ' + esc(sp.rec || '') + '</span>' +
          '<span class="m50-multi-badge">✨ 만능 멀티 포지션</span>' +
        '</div>' +
        '<div class="m50-cand-quote">“저, 여기서 일하고 싶어요!”</div>' +
        '<div class="m50-cand-line">' + esc(sp.line) + '</div>' +
        '<div class="m50-cand-stats">' + rows + '</div>' +
        '<div class="m50-cand-hire">확정 고용가 <b id="m50HireCost">' + cost.toLocaleString() + '원</b> <small>보유 ' + Math.round(G.cash).toLocaleString() + '원</small></div>' +
        '<div class="m50-cand-btns">' +
          '<button class="m50-hire-btn" id="m50HireBtn" type="button"' + (can ? '' : ' disabled') + '>영입하기</button>' +
          '<button class="m50-pass-btn" id="m50PassBtn" type="button">다음에 만나기 <small>무료</small></button>' +
        '</div>' +
        '<div class="m50-multi-note">추천 역할에 배치하면 효율이 더 좋아요. 어떤 업무든 자유롭게 배치할 수 있어요.</div>' +
      '</div>';
    }
    function m50UnlockHtml(sp, star, obj) {
      var d = m50DexState();
      var rewards = (obj && obj.rewards) || [];
      var rw = '';
      for (var i = 0; i < rewards.length; i++) {
        rw += '<div class="m50-unlock-reward">🎁 도감 ' + rewards[i].n + '종 달성 보상 · 💰' + rewards[i].coin + '코인 · ⭐명성 UP</div>';
      }
      return '<div class="m50-unlock" id="m50Unlock" data-sp="' + sp.id + '">' +
        '<div class="m50-unlock-badge">NEW!</div>' +
        '<div class="m50-unlock-portrait">' + m50Svg(sp, { size: 96 }) + '</div>' +
        '<div class="m50-unlock-name">' + esc(sp.name) + ' <span>' + m50StarStr(star) + '</span></div>' +
        '<div class="m50-unlock-sub">📖 도감 등록 완료! 수집 ' + m50DexCount(d) + ' / ' + M50_SP.length + '</div>' +
        '<div class="m50-unlock-line">“' + esc(sp.line) + '”</div>' + rw +
        '<div class="m50-unlock-joined">🎉 우리 호텔 식구가 됐어요!</div>' +
        '<button class="m34-start-btn m50-unlock-ok" id="m50UnlockOk" type="button">확인</button>' +
      '</div>';
    }
    function m50BindBell(body) {
      if (!body || !body.querySelector) return;
      var q = function (s) { return body.querySelector(s); };
      var bellBtn = q('#m50BellBtn');
      if (bellBtn) bellBtn.addEventListener('click', function () { try { m50Ring(); } catch (e) {} });
      var stage = q('#m50DomeStage');
      if (stage) stage.addEventListener('click', function () {
        try { if (m50Bell.phase === 'revealing') m50BellFinishReveal(); } catch (e) {}
      });
      var hire = q('#m50HireBtn');
      if (hire) hire.addEventListener('click', function () { try { m50HireCandidate(); } catch (e) {} });
      var pass = q('#m50PassBtn');
      if (pass) pass.addEventListener('click', function () { try { m50PassCandidate(); } catch (e) {} });
      var ok = q('#m50UnlockOk');
      if (ok) ok.addEventListener('click', function () { try { closeModal(); } catch (e) {} });
    }
    function m50Ring() {
      if (typeof G === 'undefined' || !G) return null;
      if (m50Bell.phase === 'revealing' || m50Bell.phase === 'revealed') return null;
      var st = m50BellState();
      var star = m50RollStar(st);
      st.pulls++;
      if (star >= 4) st.since4 = 0; else st.since4++;
      if (star === 5) { st.since5 = 0; st.total5++; } else st.since5++;
      m50BellSave(st);
      var sp = m50PickSpecies(star);
      m50Bell.star = star; m50Bell.spId = sp.id;
      m50Bell.stats = m50SpStats(sp, star);
      m50Bell.cost = m50SpCost(sp, star);
      m50Bell.phase = 'revealing';
      m50Bell.obj = null;
      m50Bell.lastRoll = { star: star, spId: sp.id, cost: m50Bell.cost, pulls: st.pulls };
      m50Ding();
      try { if (typeof AudioFX !== 'undefined') AudioFX.play('fanfare'); } catch (e0) {}
      m50RenderBell();
      return { star: star, spId: sp.id, cost: m50Bell.cost };
    }
    function m50BellFinishReveal() {
      if (m50Bell.phase !== 'revealing') return false;
      if (m50Bell.timer) { try { clearTimeout(m50Bell.timer); } catch (e) {} m50Bell.timer = null; }
      m50Bell.phase = 'revealed';
      m50RenderBell();
      // M5.1 — 등급별 차등 임팩트 (은빛·골드·로즈골드·무지개 LEGENDARY)
      try { if (m50Bell.star) m50RarityFx(m50Bell.star, { noChime: false }); } catch (eRf) {}
      return true;
    }
    function m50HireCandidate() {
      if (m50Bell.phase !== 'revealed' || !m50Bell.spId) return null;
      var sp = m50SpById(m50Bell.spId); if (!sp) return null;
      var cost = m50Bell.cost, star = m50Bell.star;
      if (typeof G === 'undefined' || !G) return null;
      if (G.cash < cost) { try { showToast('코인이 부족해요 (' + cost.toLocaleString() + '원)'); } catch (e) {} return null; }
      G.cash -= cost;
      G.daily.recruit = (G.daily.recruit || 0) + cost;
      G.hireCounts[sp.role] = (G.hireCounts[sp.role] || 0) + 1;
      m50NextSp = sp; m50NextVia = 'bell';
      var s = null;
      try { s = createStaff(sp.role, { skill: star, silent: true }); } finally { m50NextSp = null; m50NextVia = null; }
      if (!s) return null;
      if (typeof m34EnsureStaff === 'function') m34EnsureStaff(s);
      s.skill = star;
      s.stats = m50SpStats(sp, star);
      s.wagePerDay = Math.round(ROLE_INFO[sp.role].wage * (0.8 + 0.08 * star));
      s.nick = sp.name;
      s.m50Sp = sp.id;
      var rewards = [];
      try { rewards = m50CheckMilestones(m50DexState()) || []; } catch (eM) {}
      try { saveState(true); } catch (eS) {}
      m50Bell.lastHire = { staffId: s.id, spId: sp.id, star: star, cost: cost, role: sp.role };
      m50Bell.obj = { rewards: rewards, staffId: s.id };
      m50Bell.phase = 'hired';
      try { if (typeof AudioFX !== 'undefined') AudioFX.play('fanfare'); } catch (e0) {}
      m50RenderBell();
      try { updateHud(); renderStrip(); } catch (eU) {}
      // M5.1 — 실제 고용 완료: 호텔 화면의 직원 스폰 자리에 등급별 짧은 링/반짝이 1회
      try { if (window.__HA_M51__ && window.__HA_M51__.worldBurst) window.__HA_M51__.worldBurst(s.x, s.y, star); } catch (eWB) {}
      try { m50RarityFx(star, { noChime: false }); } catch (eRf2) {}
      return s;
    }
    function m50PassCandidate() {
      if (m50Bell.phase !== 'revealed') return false;
      m50Bell.phase = 'passed';
      try { closeModal(); } catch (e) {}
      try { showToast('👋 다음에 또 불러주세요! (무료 패스 · 페널티 없음)'); } catch (e2) {}
      try { if (typeof AudioFX !== 'undefined') AudioFX.play('tap'); } catch (e3) {}
      return true;
    }

    /* ---------------- 5) 창작 동물 도감 UI ---------------- */
    var m50DexFilter = 'all', m50DexSel = null;
    function m50OpenDex() {
      if (typeof G === 'undefined' || !G) return;
      m50SyncDexFromStaff();
      m50CheckMilestones(m50DexState());
      if (!m50DexSel) m50DexSel = null;
      m50RenderDex();
    }
    function m50DexCardHtml(sp, d) {
      var own = !!d.owned[sp.id];
      var sub = own ? ('“' + esc(sp.line) + '”') : esc(sp.hint);
      return '<button type="button" class="m50-dex-card' + (own ? ' owned' : ' unowned') + (m50DexSel === sp.id ? ' sel' : '') + '" data-m50sp="' + sp.id + '" data-owned="' + (own ? '1' : '0') + '">' +
        '<span class="m50-dex-pic">' + m50Svg(sp, { sil: !own, size: 56 }) + '</span>' +
        '<span class="m50-dex-name">' + (own ? esc(sp.name) : '???') + '</span>' +
        '<span class="m50-dex-stars">' + (own ? m50StarStr(sp.star) : ('<em class="m50-dex-gr">' + esc(M50_GROUP_LABEL[sp.group] || '') + '</em>')) + '</span>' +
        '<span class="m50-dex-sub">' + sub + '</span>' +
      '</button>';
    }
    function m50DexDetailHtml(d) {
      var sp = m50DexSel ? m50SpById(m50DexSel) : null;
      if (!sp) {
        return '<div class="m50-dex-detail-empty">카드를 탭하면 자세히 볼 수 있어요.</div>';
      }
      var own = !!d.owned[sp.id];
      if (!own) {
        return '<div class="m50-dex-detail" id="m50DexDetail" data-sp="' + sp.id + '">' +
          '<div class="m50-dex-detail-pic">' + m50Svg(sp, { sil: true, size: 72 }) + '</div>' +
          '<div class="m50-dex-detail-main"><div class="m50-dex-detail-name">??? <span>' + m50StarStr(sp.star) + '</span></div>' +
          '<div class="m50-dex-detail-hint">💡 ' + esc(sp.hint) + '</div>' +
          '<div class="m50-dex-detail-note">아직 만나지 못했어요 — 황금 벨 스카우트나 채용으로 만나면 도감에 등록돼요.</div></div>' +
        '</div>';
      }
      var o = d.owned[sp.id] || {};
      var rb = ROLE_INFO[sp.role] || { emoji: '👤' };
      return '<div class="m50-dex-detail" id="m50DexDetail" data-sp="' + sp.id + '">' +
        '<div class="m50-dex-detail-pic">' + m50Svg(sp, { sil: false, size: 72 }) + '</div>' +
        '<div class="m50-dex-detail-main"><div class="m50-dex-detail-name">' + esc(sp.name) + ' <span>' + m50StarStr(sp.star) + '</span></div>' +
        '<div class="m50-dex-detail-line">“' + esc(sp.line) + '”</div>' +
        '<div class="m50-dex-detail-badges"><span class="m50-role-badge">추천 역할: ' + (rb.emoji || '') + ' ' + esc(sp.rec || '') + '</span>' +
        '<span class="m50-multi-badge">✨ 만능 멀티 포지션</span></div>' +
        '<div class="m50-dex-detail-multi">어떤 업무든 자유롭게 배치할 수 있어요. 추천 역할에 배치하면 효율이 더 좋아요.</div>' +
        '<div class="m50-dex-detail-meta">수집 ' + (o.count || 1) + '명 · ' + esc(M50_GROUP_LABEL[sp.group] || '') + ' · ' + (o.via === 'bell' ? '황금 벨' : '채용') + '</div>' +
        '</div></div>';
    }
    function m50RenderDex(announce) {
      var d = m50DexState();
      var cnt = m50DexCount(d);
      var pct = Math.round(cnt / M50_SP.length * 100);
      var chips = '';
      for (var i = 0; i < M50_CHIPS.length; i++) {
        var c = M50_CHIPS[i];
        chips += '<button type="button" class="chip m50-chip' + (m50DexFilter === c.key ? ' active' : '') + '" data-m50chip="' + c.key + '">' + esc(c.label) + '</button>';
      }
      var list = M50_SP.filter(function (s) { return m50DexFilter === 'all' || s.group === m50DexFilter; });
      var cards = '';
      for (var k = 0; k < list.length; k++) cards += m50DexCardHtml(list[k], d);
      var miles = '';
      for (var m = 0; m < M50_MILES.length; m++) {
        var mi = M50_MILES[m];
        miles += '<span class="m50-mile' + (d.miles[mi.n] ? ' done' : '') + '">' + (d.miles[mi.n] ? '✓' : '🎁') + ' ' + mi.n + '종 💰' + mi.coin + '</span>';
      }
      var html = '<div class="m50-dex" id="m50Dex" data-filter="' + m50DexFilter + '">' +
        '<div class="m50-dex-head">' +
          '<div class="m50-dex-prog-top"><span class="m50-dex-prog-t">📖 수집 <b id="m50DexCount">' + cnt + '</b> / ' + M50_SP.length + '</span><span class="m50-dex-pct" id="m50DexPct">' + pct + '%</span></div>' +
          '<div class="m50-dex-bar"><i style="width:' + pct + '%"></i></div>' +
          '<div class="m50-miles" id="m50DexMiles">' + miles + '</div>' +
        '</div>' +
        '<div class="m50-chips" id="m50DexChips">' + chips + '</div>' +
        '<div class="m50-dex-grid" id="m50DexGrid">' + cards + '</div>' +
        '<div class="m50-dex-detail-wrap" id="m50DexDetailWrap">' + m50DexDetailHtml(d) + '</div>' +
        '<div class="m50-dex-note">✨ 모든 창작 동물 직원은 만능 멀티 포지션 — 어떤 업무든 자유롭게 배치할 수 있어요.</div>' +
      '</div>';
      openModal('📖 창작 동물 직원 도감 (' + cnt + ' / ' + M50_SP.length + ')', html, function (body) { m50BindDex(body); });
      if (announce && announce.length) {
        for (var r = 0; r < announce.length; r++) {
          try { showToast('🎉 동물 도감 ' + announce[r].n + '종 달성! 💰' + announce[r].coin + '코인 · ⭐명성 UP'); } catch (e) {}
        }
      }
    }
    function m50BindDex(body) {
      if (!body || !body.querySelector) return;
      if (body.__m50DexBound) return;
      body.__m50DexBound = true;
      body.addEventListener('click', function (e) {
        var t = e && e.target;
        if (!t || !t.closest) return;
        var chip = t.closest('[data-m50chip]');
        if (chip) {
          m50DexFilter = chip.getAttribute('data-m50chip') || 'all';
          m50RenderDex();
          try { if (typeof AudioFX !== 'undefined') AudioFX.play('tap'); } catch (e0) {}
          return;
        }
        var card = t.closest('[data-m50sp]');
        if (card && card.classList && card.classList.contains('m50-dex-card')) {
          m50DexSel = card.getAttribute('data-m50sp');
          var d = m50DexState();
          var wrap = document.getElementById('m50DexDetailWrap');
          if (wrap) wrap.innerHTML = m50DexDetailHtml(d);
          var cards = body.querySelectorAll('.m50-dex-card');
          for (var i = 0; i < cards.length; i++) {
            if (cards[i].getAttribute('data-m50sp') === m50DexSel) cards[i].classList.add('sel'); else cards[i].classList.remove('sel');
          }
          try { if (typeof AudioFX !== 'undefined') AudioFX.play('tap'); } catch (e1) {}
        }
      });
    }

    /* ---------------- 6) 그랜드 오픈 컷신 (실시간 카메라) ---------------- */
    var M50_CUT_FACS = ['restaurant', 'bar', 'spa', 'gym', 'pool', 'dance'];
    var m50Cut = { active: false, key: null, zid: null, t0: 0, dur: 5000, savedCam: null, skipped: false, last: null, emojis: [], fxAt: 0 };
    function m50CutSeen() { var c = m50JsonRead(K_CUT, null) || {}; if (!c.seen || typeof c.seen !== 'object') c.seen = {}; return c; }
    function m50MarkCutSeen(key) { var c = m50CutSeen(); c.seen[key] = Date.now(); m50JsonWrite(K_CUT, c); }
    function m50CutSeenAll() { return m50CutSeen().seen; }

    function m50EnsureCutDom() {
      var vp = document.getElementById('viewport');
      if (!vp) return null;
      var el = document.getElementById('m50Cut');
      if (!el) {
        el = document.createElement('div');
        el.id = 'm50Cut';
        el.className = 'm50-cut';
        el.hidden = true;
        el.innerHTML =
          '<div class="m50-cut-lb m50-cut-top"></div>' +
          '<div class="m50-cut-lb m50-cut-bot"></div>' +
          '<div class="m50-cut-banner" id="m50CutBanner"><span id="m50CutTitle">🎉 그랜드 오픈!</span></div>' +
          '<div class="m50-cut-fx" id="m50CutFx"></div>' +
          '<button class="m50-cut-skip" id="m50CutSkip" type="button">건너뛰기 ▸</button>';
        vp.appendChild(el);
        var sk = el.querySelector('#m50CutSkip');
        if (sk) sk.addEventListener('click', function (e) { try { e.stopPropagation(); } catch (e0) {} m50EndCut(true); });
        el.addEventListener('pointerdown', function (e) {
          var t = e && e.target;
          if (t && t.closest && t.closest('#m50CutSkip')) return;
          try { e.stopPropagation(); } catch (e1) {}
          m50EndCut(true);
        });
      }
      return el;
    }
    function m50FindFacZone(type) {
      if (typeof G === 'undefined' || !G || !G.zones) return null;
      for (var i = 0; i < G.zones.length; i++) {
        var z = G.zones[i];
        if (z.type === type && z.status === 'valid') return z;
      }
      return null;
    }
    function m50PlayCut(type, opts) {
      opts = opts || {};
      if (m50Cut.active) return false;
      var z = opts.zoneId ? (typeof zoneById === 'function' ? zoneById(opts.zoneId) : null) : m50FindFacZone(type);
      if (!z) return false;
      var zt = ZONE_TYPES[type] || { name: type };
      var el = m50EnsureCutDom();
      if (!el) return false;
      var v = (typeof view3d !== 'undefined' && view3d) ? view3d : null;
      m50Cut.savedCam = v && v.camState ? v.camState() : null;
      m50Cut.active = true; m50Cut.key = type; m50Cut.zid = z.id; m50Cut.skipped = false;
      m50Cut.t0 = performance.now(); m50Cut.dur = opts.dur || 5000;
      m50Cut.reason = opts.reason || 'auto';
      m50Cut.cx = (z.x1 + z.x2 + 1) / 2; m50Cut.cz = (z.y1 + z.y2 + 1) / 2;
      m50Cut.spanX = Math.max(0.7, (z.x2 - z.x1 + 1) * 0.34);
      m50Cut.spanZ = Math.max(0.45, (z.y2 - z.y1 + 1) * 0.22);
      var titleEl = document.getElementById('m50CutTitle');
      if (titleEl) titleEl.textContent = '🎉 ' + (zt.name || type) + ' 그랜드 오픈!';
      var fx = document.getElementById('m50CutFx');
      if (fx) {
        var fh = '';
        var colors = ['#F4B8A8', '#CFE4D6', '#F2C14E', '#9BC4F0', '#E2D4F4', '#FFD6E8'];
        for (var i = 0; i < 26; i++) {
          fh += '<i class="m50-conf" style="left:' + (4 + (i * 37) % 92) + '%;background:' + colors[i % colors.length] +
            ';animation-delay:' + ((i * 0.13) % 1.6).toFixed(2) + 's;animation-duration:' + (1.6 + (i % 5) * 0.25).toFixed(2) + 's"></i>';
        }
        fx.innerHTML = fh;
      }
      // 주변 직원 축하 이모지 앵커 (시설 근처 직원 우선 · 없으면 시설 주변 스팟)
      m50Cut.emojis = [];
      try {
        var anchors = [];
        if (G && G.staff) {
          var near = [];
          for (var si = 0; si < G.staff.length; si++) {
            var s = G.staff[si];
            if (s.x >= z.x1 - 3 && s.x <= z.x2 + 3 && s.y >= z.y1 - 3 && s.y <= z.y2 + 3) {
              near.push({ wx: s.x + 0.5, wz: s.y + 0.5, who: 'staff' });
            }
          }
          for (var k = 0; k < near.length && anchors.length < 5; k++) anchors.push(near[k]);
        }
        var spots = [
          { wx: z.x1 + 0.6, wz: z.y1 + 0.6 }, { wx: z.x2 + 0.4, wz: z.y1 + 0.6 },
          { wx: m50Cut.cx, wz: m50Cut.cz }, { wx: z.x1 + 0.6, wz: z.y2 + 0.4 }, { wx: z.x2 + 0.4, wz: z.y2 + 0.4 }
        ];
        for (var sp2 = 0; anchors.length < 4 && sp2 < spots.length; sp2++) anchors.push({ wx: spots[sp2].wx, wz: spots[sp2].wz, who: 'spot' });
        if (fx) {
          var eh = '';
          for (var a = 0; a < anchors.length; a++) {
            eh += '<span class="m50-emj" data-i="' + a + '">' + ((a % 2 === 0) ? '👏' : '🎉') + '</span>';
          }
          fx.innerHTML += eh;
        }
        m50Cut.emojis = anchors;
      } catch (eE) {}
      el.hidden = false;
      try { el.classList.add('show'); } catch (eC) {}
      try { var vpEl = document.getElementById('viewport'); if (vpEl) vpEl.classList.add('m50-cutting'); } catch (eVC) {}
      try { if (typeof AudioFX !== 'undefined') { AudioFX.play('fanfare'); } } catch (eA) {}
      m50Cut.last = { key: type, zid: z.id, reason: m50Cut.reason, at: Date.now(), skipped: false, ended: false };
      return true;
    }
    function m50EndCut(skipped) {
      if (!m50Cut.active) return false;
      var el = document.getElementById('m50Cut');
      if (el) { el.classList.remove('show'); el.hidden = true; }
      try { var vpEl2 = document.getElementById('viewport'); if (vpEl2) vpEl2.classList.remove('m50-cutting'); } catch (eVC2) {}
      var v = (typeof view3d !== 'undefined' && view3d) ? view3d : null;
      if (v && v.setCam && m50Cut.savedCam) {
        try { v.setCam({ gx: m50Cut.savedCam.gx, gz: m50Cut.savedCam.gz, ppuT: m50Cut.savedCam.ppuT }); } catch (e) {}
      }
      m50Cut.active = false;
      m50Cut.skipped = !!skipped;
      if (m50Cut.last) { m50Cut.last.skipped = !!skipped; m50Cut.last.ended = true; m50Cut.last.endedAt = Date.now(); m50Cut.last.duration = Math.round(performance.now() - m50Cut.t0); }
      return true;
    }
    function m50CutTick(now) {
      var p = Math.max(0, Math.min(1, (now - m50Cut.t0) / m50Cut.dur));
      var v = (typeof view3d !== 'undefined' && view3d) ? view3d : null;
      if (v && v.setCam && m50Cut.savedCam) {
        var ease = function (x) { return x < 0.5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2; };
        var zk = p < 0.16 ? ease(p / 0.16) : (p > 0.9 ? 1 - ease((p - 0.9) / 0.1) : 1);
        var basePpu = m50Cut.savedCam.ppuT || 48;
        var targetPpu = Math.max(62, Math.min(112, basePpu * 1.9));
        var ppuT = basePpu + (targetPpu - basePpu) * zk;
        var pan = Math.sin(p * Math.PI * 2) * m50Cut.spanX;
        var gx = m50Cut.cx + pan;
        var gz = m50Cut.cz + Math.cos(p * Math.PI) * m50Cut.spanZ;
        v.setCam({ gx: gx, gz: gz, ppuT: ppuT });
      }
      // 직원 위치 추적 이모지
      try {
        var el = document.getElementById('m50Cut');
        if (el && m50Cut.emojis.length) {
          var vpEl = document.getElementById('viewport');
          var vr = vpEl ? vpEl.getBoundingClientRect() : null;
          var spans = el.querySelectorAll('.m50-emj');
          for (var i = 0; i < spans.length && i < m50Cut.emojis.length; i++) {
            var a = m50Cut.emojis[i];
            if (v && v.project && vr) {
              var pr = v.project(a.wx, 0.35, a.wz);
              spans[i].style.left = Math.round(pr.x) + 'px';
              spans[i].style.top = Math.round(pr.y - 30) + 'px';
            }
          }
        }
      } catch (eT) {}
      if (p >= 1) m50EndCut(false);
    }
    function m50OpenCutList() {
      var zs = (typeof G !== 'undefined' && G && G.zones) ? G.zones : [];
      var rows = '';
      for (var i = 0; i < M50_CUT_FACS.length; i++) {
        var k = M50_CUT_FACS[i];
        var zt = ZONE_TYPES[k] || { name: k, emoji: '🎬' };
        var z = m50FindFacZone(k);
        if (z) {
          rows += '<div class="m50-cut-row" data-fac="' + k + '"><span class="m50-cut-row-name">' + (zt.emoji || '🎬') + ' ' + esc(zt.name || k) + '</span>' +
            '<button type="button" class="m50-cut-play" data-m50play="' + k + '">▶ 컷신 보기</button></div>';
        } else {
          rows += '<div class="m50-cut-row off"><span class="m50-cut-row-name">' + (zt.emoji || '🎬') + ' ' + esc(zt.name || k) + '</span><span class="m50-cut-row-off">아직 완공 전</span></div>';
        }
      }
      var html = '<div class="m50-cutlist" id="m50CutList"><div class="m50-cutlist-head">🎬 시설을 완성한 뒤 언제든 다시 볼 수 있어요 — 볼 때마다 지금 내 호텔의 실제 모습을 촬영해요!</div>' + rows + '</div>';
      openModal('🎬 그랜드 오픈 컷신', html, function (body) {
        if (body.__m50CutListBound) return;
        body.__m50CutListBound = true;
        body.addEventListener('click', function (e) {
          var t = e && e.target;
          if (!t || !t.closest) return;
          var b = t.closest('[data-m50play]');
          if (!b) return;
          var fac = b.getAttribute('data-m50play');
          closeModal();
          setTimeout(function () { try { m50PlayCut(fac, { reason: 'replay' }); } catch (e2) {} }, 60);
        });
      });
    }
    function m50TutBusy() {
      try {
        if (typeof G === 'undefined' || !G) return true;
        if (G.startMode === 'goshiwon') {
          var st = (G.m46 && typeof G.m46 === 'object') ? G.m46 : null;
          var done = !!(st && st.done), skipped = !!(st && st.skipped);
          if (!G.tutDone) return true;
          if (G.tutDone && !done && !skipped) return true;
        }
        var b = document.getElementById('m46Bubble');
        if (b && !b.hidden && b.offsetParent !== null) return true;
        var g = document.getElementById('m46Guide');
        if (g && !g.hidden && b && getComputedStyle(b).display !== 'none' && b.getBoundingClientRect().width > 4) return true;
        if (window.__HA_M49__ && window.__HA_M49__.openingState) {
          var os = window.__HA_M49__.openingState();
          if (os && os.visible) return true;
        }
        var intro = document.getElementById('m34Intro');
        if (intro && !intro.hidden && getComputedStyle(intro).display !== 'none') return true;
      } catch (e) {}
      return false;
    }
    var m50LastG = null, m50AutoOff = false;
    function m50MarkValidSeen() {
      if (typeof G === 'undefined' || !G || !G.zones) return;
      var c = m50CutSeen(), ch = false;
      for (var i = 0; i < M50_CUT_FACS.length; i++) {
        var k = M50_CUT_FACS[i];
        if (!c.seen[k] && m50FindFacZone(k)) { c.seen[k] = Date.now(); ch = true; }
      }
      if (ch) m50JsonWrite(K_CUT, c);
    }
    function m50AutoCheck() {
      if (typeof G === 'undefined' || !G || !G.zones) return;
      if (G !== m50LastG) { m50LastG = G; m50MarkValidSeen(); }
      if (m50Cut.active || m50AutoOff) return;
      var c = m50CutSeen();
      for (var i = 0; i < M50_CUT_FACS.length; i++) {
        var k = M50_CUT_FACS[i];
        if (c.seen[k]) continue;
        var z = m50FindFacZone(k);
        if (!z) continue;
        if (m50TutBusy()) { m50MarkCutSeen(k); c = m50CutSeen(); continue; }
        m50MarkCutSeen(k);
        m50PlayCut(k, { zoneId: z.id, reason: 'auto' });
        break;
      }
    }

    /* ---------------- 7) 상단 경고 ⚠ N 압축 배지 + 상세 목록 ---------------- */
    var m50AlertOpen = false;
    var m50AlertPopHtml = '';
    function m50EnsureAlertPop() {
      var vp = document.getElementById('viewport');
      if (!vp) return null;
      var pop = document.getElementById('m50AlertPop');
      if (!pop) {
        pop = document.createElement('div');
        pop.id = 'm50AlertPop';
        pop.className = 'm50-alert-pop';
        pop.hidden = true;
        vp.appendChild(pop);
        pop.addEventListener('click', function (e) {
          var t = e && e.target;
          if (!t || !t.closest) return;
          var row = t.closest('[data-ax]');
          if (!row) return;
          var ax = parseFloat(row.getAttribute('data-ax')), ay = parseFloat(row.getAttribute('data-ay')), ar = parseFloat(row.getAttribute('data-ar'));
          if (!isNaN(ax) && !isNaN(ay)) {
            var rr = isNaN(ar) || ar <= 0 ? 1 : ar;
            try {
              if (view3d && view3d.focusTile) view3d.focusTile(ax, ay, rr);
              else if (typeof centerOnTile === 'function') centerOnTile(ax, ay);
            } catch (e0) {}
          }
          m50AlertOpen = false; m50RenderAlertPop();
          try { if (typeof AudioFX !== 'undefined') AudioFX.play('tap'); } catch (e1) {}
        });
      }
      return pop;
    }
    function m50RenderAlertPop() {
      var pop = m50EnsureAlertPop();
      if (!pop) return;
      var alerts = (window.__HA_M50_ALERTS__ || []);
      if (!m50AlertOpen || !alerts.length) { pop.hidden = true; m50AlertPopHtml = ''; return; }
      var html = '<div class="m50-alert-pop-t">⚠ 확인할 일 ' + alerts.length + '개</div>';
      for (var i = 0; i < alerts.length; i++) {
        var a = alerts[i];
        var jump = (a.tx !== null && a.tx !== undefined) ? ' data-ax="' + a.tx + '" data-ay="' + a.ty + '" data-ar="' + (a.r || 1) + '"' : '';
        html += '<div class="m50-alert-row' + (a.warn ? ' warn' : '') + (jump ? ' jump' : '') + '"' + jump + '>' + esc(a.msg) + (jump ? ' ›' : '') + '</div>';
      }
      if (html !== m50AlertPopHtml) pop.innerHTML = html;
      pop.hidden = false;
      m50AlertPopHtml = html;
    }
    function m50OnHud() {
      var el = document.getElementById('alertStrip');
      if (!el) return;
      var alerts = window.__HA_M50_ALERTS__ || [];
      var MARK = '<!--m43h-->';
      var html = el.innerHTML || '';
      var mi = html.indexOf(MARK);
      var tail = mi >= 0 ? html.slice(mi) : '';
      var next;
      if (!alerts.length) next = tail;
      else next = '<button type="button" class="alert-badge warn m50-alert-pill" id="m50AlertPill" data-n="' + alerts.length + '" aria-expanded="' + (m50AlertOpen ? 'true' : 'false') + '">⚠ ' + alerts.length + '</button>' + tail;
      if (next !== html) el.innerHTML = next;
      if (!alerts.length && m50AlertOpen) m50AlertOpen = false;
      m50RenderAlertPop();
    }
    function m50BindAlertClick() {
      var stripEl = document.getElementById('alertStrip');
      if (!stripEl || !stripEl.addEventListener) return;
      stripEl.addEventListener('click', function (e) {
        var t = e && e.target;
        if (!t || !t.closest) return;
        var pill = t.closest('#m50AlertPill');
        if (!pill) return;
        m50AlertOpen = !m50AlertOpen;
        try { if (pill.setAttribute) pill.setAttribute('aria-expanded', m50AlertOpen ? 'true' : 'false'); } catch (e0) {}
        m50RenderAlertPop();
        try { if (typeof AudioFX !== 'undefined') AudioFX.play('tap'); } catch (e1) {}
      });
    }

    /* ---------------- 8) 직원 탭 카드 (도감 · 황금 벨) + 라벨 토글 버튼 ---------------- */
    function m50InjectStaffCards() {
      try {
        if (typeof mode === 'undefined' || mode !== 'staff') return;
        var strip = document.getElementById('toolStrip');
        if (!strip) return;
        if (strip.querySelector('[data-tool="staff:dex"]')) return;
        var cnt = m50DexCount();
        var extra = '<button type="button" class="tool-card m50-dex-entry" data-tool="staff:dex"><span class="tool-emoji">📖</span><span class="tool-name">동물 도감</span><span class="tool-cost">수집 ' + cnt + ' / ' + M50_SP.length + '</span></button>' +
          '<button type="button" class="tool-card m50-bell-card" data-tool="staff:bell"><span class="tool-emoji">🔔</span><span class="tool-name">황금 벨 스카우트</span><span class="tool-cost">무료 조회</span></button>';
        strip.innerHTML = extra + strip.innerHTML;
      } catch (e) {}
    }
    function m50SyncLabelBtn() {
      var b = document.getElementById('m50LabelBtn');
      if (!b) return;
      var on = m50LabelsOn();
      b.setAttribute('data-on', on ? '1' : '0');
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
      if (on) b.classList.add('active'); else b.classList.remove('active');
      b.title = '라벨 ON/OFF (현재 ' + (on ? 'ON' : 'OFF') + ')';
    }
    function m50EnsureLabelBtn() {
      try {
        var st = document.querySelector('.side-tools');
        if (!st) return;
        var b = document.getElementById('m50LabelBtn');
        if (!b) {
          b = document.createElement('button');
          b.type = 'button'; b.id = 'm50LabelBtn'; b.className = 'icon-btn cam m50-lbl-btn';
          b.setAttribute('aria-label', '라벨 ON/OFF');
          b.innerHTML = '🏷️';
          st.appendChild(b);
          b.addEventListener('click', function () {
            var on = m50SetLabels(!m50LabelsOn());
            try { showToast(on ? '🏷️ 이름표 라벨 ON' : '🏷️ 이름표 라벨 OFF — 깔끔한 화면'); } catch (e0) {}
            try { if (typeof AudioFX !== 'undefined') AudioFX.play('tap'); } catch (e1) {}
          });
        }
        m50SyncLabelBtn();
      } catch (e) {}
    }

    /* ---------------- 8-b) M5.1 — 고용/황금 벨 등급별 차등 임팩트 ----------------
     *  1~2★: 은빛 돔 · 반짝이 6 · 맑은 단음 벨
     *  3★  : 골드 돔 · 따뜻한 빛줄기 + 반짝이 14 · 2화음 차임
     *  4★  : 로즈골드 돔 · 파스텔 콘페티 샤워 24 + 카드 골드 테두리 쉬머 · 3화음 차임
     *  5★  : 파스텔 무지개 오라 + 회전 황금 빛줄기 + 별·꽃잎 40 + 0.5초 팡파르 · ✨ LEGENDARY! */
    var M50_RF = {
      1: { tier: 'silver', cls: 'silver', dome: '은빛', particles: 6, beams: 0, aura: false, badge: false, shimmer: false, notes: [880] },
      2: { tier: 'silver', cls: 'silver', dome: '은빛', particles: 6, beams: 0, aura: false, badge: false, shimmer: false, notes: [880] },
      3: { tier: 'gold', cls: 'gold', dome: '골드', particles: 14, beams: 3, aura: false, badge: false, shimmer: false, notes: [660, 990] },
      4: { tier: 'rosegold', cls: 'rosegold', dome: '로즈골드', particles: 24, beams: 0, aura: false, badge: false, shimmer: true, notes: [523, 659, 784] },
      5: { tier: 'legendary', cls: 'legendary', dome: '무지개', particles: 40, beams: 6, aura: true, badge: true, shimmer: true, notes: [523, 659, 784, 1047, 1319] }
    };
    var M50_RF_COLORS = ['#ffe08a', '#ffd35a', '#ffb3d0', '#a9d8ff', '#c8b6ff', '#b7e39b', '#ffc79a'];
    var m50RfState = { star: 0, tier: null, particles: 0, beams: 0, aura: false, badge: false, shimmer: false, notes: 0, lastAt: 0, chimeCount: 0 };
    var m50RfTimer = null, m50RfActx = null, m50RfChimeAt = 0;
    function m50RfIsMuted() { try { return !!(typeof AudioFX !== 'undefined' && AudioFX.isMuted && AudioFX.isMuted()); } catch (e) { return false; } }
    function m50RfTone(c, freq, t0, dur, gain, type) {
      try {
        var o = c.createOscillator(), g = c.createGain();
        o.type = type || 'sine'; o.frequency.setValueAtTime(freq, t0);
        g.gain.setValueAtTime(0.0001, t0); g.gain.exponentialRampToValueAtTime(gain, t0 + 0.02);
        g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
        o.connect(g); g.connect(c.destination); o.start(t0); o.stop(t0 + dur + 0.03);
      } catch (e) {}
    }
    function m50RfChime(star) {
      if (m50RfIsMuted()) return false;
      var cfg = M50_RF[star] || M50_RF[1];
      try {
        var AC = window.AudioContext || window.webkitAudioContext; if (!AC) return false;
        if (!m50RfActx) m50RfActx = new AC();
        var c = m50RfActx; if (c.state === 'suspended' && c.resume) { try { c.resume(); } catch (eR) {} }
        var t0 = c.currentTime + 0.01;
        if (star <= 2) { m50RfTone(c, cfg.notes[0], t0, 0.55, 0.09, 'sine'); m50RfTone(c, cfg.notes[0] * 2, t0 + 0.01, 0.35, 0.025, 'sine'); }
        else if (star === 3) { for (var i = 0; i < 2; i++) m50RfTone(c, cfg.notes[i], t0 + i * 0.13, 0.6, 0.085, 'sine'); }
        else if (star === 4) { for (var j = 0; j < 3; j++) m50RfTone(c, cfg.notes[j], t0 + j * 0.1, 0.62, 0.085, 'triangle'); }
        else { for (var k = 0; k < 5; k++) m50RfTone(c, cfg.notes[k], t0 + k * 0.095, 0.55, 0.08, k % 2 ? 'triangle' : 'sine'); m50RfTone(c, 2093, t0 + 0.48, 0.5, 0.045, 'sine'); }
        m50RfChimeAt = Date.now(); m50RfState.chimeCount++;
        return true;
      } catch (e) { return false; }
    }
    function m50EnsureRfDom() {
      try {
        if (document.getElementById('m50RarFx')) return document.getElementById('m50RarFx');
        var d = document.createElement('div'); d.id = 'm50RarFx'; d.className = 'm50-rf'; d.hidden = true; d.setAttribute('aria-hidden', 'true');
        document.body.appendChild(d);
        return d;
      } catch (e) { return null; }
    }
    function m50RarityFx(star, opt) {
      star = Math.max(1, Math.min(5, star | 0 || 1));
      var cfg = M50_RF[star];
      var dom = m50EnsureRfDom(); if (!dom) return null;
      var parts = '', beams = '', colors = M50_RF_COLORS;
      for (var i = 0; i < cfg.particles; i++) {
        var ang = (i / cfg.particles) * Math.PI * 2 + (i % 3) * 0.35;
        var dist = 70 + ((i * 37) % 90);
        var dx = Math.round(Math.cos(ang) * dist), dy = Math.round(Math.sin(ang) * dist * 0.8 - 30 - ((i * 13) % 40));
        var col = colors[i % colors.length];
        var shape = star >= 5 ? (i % 2 ? 'petal' : 'star') : star === 4 ? 'confetti' : 'spark';
        parts += '<i class="m50-rf-p ' + shape + '" style="--dx:' + dx + 'px;--dy:' + dy + 'px;--rz:' + ((i * 47) % 360) + 'deg;--c:' + col + ';animation-delay:' + ((i % 8) * 0.03).toFixed(2) + 's"></i>';
      }
      for (var b = 0; b < cfg.beams; b++) beams += '<i class="m50-rf-beam" style="transform:rotate(' + Math.round(b * (360 / cfg.beams)) + 'deg)"></i>';
      dom.className = 'm50-rf on tier-' + cfg.cls + ' star-' + star;
      dom.setAttribute('data-tier', cfg.cls); dom.setAttribute('data-star', String(star)); dom.setAttribute('data-particles', String(cfg.particles));
      dom.innerHTML =
        (cfg.aura ? '<div class="m50-rf-aura"></div>' : '') +
        (cfg.beams ? '<div class="m50-rf-beams">' + beams + '</div>' : '') +
        '<div class="m50-rf-dome"><i class="m50-rf-lid"></i><i class="m50-rf-knob"></i></div>' +
        '<div class="m50-rf-parts">' + parts + '</div>' +
        (cfg.badge ? '<div class="m50-rf-badge">✨ LEGENDARY!</div>' : '');
      dom.hidden = false;
      // 카드 골드 테두리 쉬머 (4★+)
      try {
        var cand = document.getElementById('m50Cand');
        if (cand) cand.classList.toggle('m50-shimmer', !!cfg.shimmer);
        var root = document.getElementById('m50BellRoot');
        if (root) root.setAttribute('data-rarity', cfg.tier);
      } catch (e0) {}
      var chime = false; if (!(opt && opt.noChime)) chime = m50RfChime(star);
      m50RfState = { star: star, tier: cfg.tier, cls: cfg.cls, dome: cfg.dome, particles: dom.querySelectorAll('.m50-rf-p').length,
        beams: dom.querySelectorAll('.m50-rf-beam').length, aura: dom.querySelectorAll('.m50-rf-aura').length, badge: dom.querySelectorAll('.m50-rf-badge').length,
        shimmer: !!cfg.shimmer, notes: cfg.notes.length, chime: chime, chimeAt: m50RfChimeAt, lastAt: Date.now(), chimeCount: m50RfState.chimeCount };
      if (m50RfTimer) { try { clearTimeout(m50RfTimer); } catch (e1) {} }
      m50RfTimer = setTimeout(function () { try { dom.classList.remove('on'); dom.hidden = true; } catch (e2) {} m50RfTimer = null; }, 2400);
      return JSON.parse(JSON.stringify(m50RfState));
    }

    /* ---------------- 9) 훅 연결 ---------------- */
    var m50NextSp = null, m50NextVia = null;
    try {
      if (typeof createStaff === 'function') {
        var __m50CreateStaff = createStaff;
        createStaff = function (role, opts) {
          var sp = m50NextSp, via = m50NextVia || 'hire';
          m50NextSp = null; m50NextVia = null;
          var s = __m50CreateStaff.apply(this, arguments);
          try {
            if (s && s.id) {
              var useSp = sp || m50PickSpeciesForRole(s.role || role, s.id);
              if (useSp) m50RegisterSpecies(useSp.id, via, s.id, true);
            }
          } catch (eR) {}
          return s;
        };
      }
    } catch (eCS) {}
    try {
      if (typeof updateHud === 'function') {
        var __m50PrevHud = updateHud;
        updateHud = function () {
          __m50PrevHud();
          try { m50OnHud(); } catch (e0) {}
          try { m50SyncLabelBtn(); } catch (e1) {}
        };
      }
    } catch (eH) {}
    try {
      if (typeof renderStrip === 'function') {
        var __m50PrevStrip = renderStrip;
        renderStrip = function () {
          __m50PrevStrip();
          try { m50InjectStaffCards(); } catch (e0) {}
        };
      }
    } catch (eS) {}
    try {
      document.addEventListener('click', function (e) {
        var tg = e && e.target;
        if (!tg || !tg.closest) return;
        try {
          var card = tg.closest('.tool-card[data-tool="staff:dex"], .tool-card[data-tool="staff:bell"], .tool-card[data-tool="ops:m50cut"]');
          if (!card) return;
          e.preventDefault(); e.stopPropagation();
          var t = card.getAttribute('data-tool');
          if (t === 'staff:dex') m50OpenDex();
          else if (t === 'staff:bell') m50OpenBell();
          else if (t === 'ops:m50cut') m50OpenCutList();
        } catch (ex) {}
      }, true);
    } catch (eC) {}
    try { m50BindAlertClick(); } catch (eA) {}

    /* ---------------- 10) 부트 · rAF 루프 · API ---------------- */
    (function m50Boot() {
      try { m50EnsureLabelBtn(); } catch (e0) {}
      try { m50EnsureCutDom(); } catch (e1) {}
      try { m50EnsureAlertPop(); } catch (e2) {}
      var prevBoot = (window.__HA_M34_H__ && window.__HA_M34_H__.bootAfter) ? window.__HA_M34_H__.bootAfter : null;
      if (window.__HA_M34_H__) {
        window.__HA_M34_H__.bootAfter = function () {
          try { if (prevBoot) prevBoot(); } catch (e3) {}
          try { m50EnsureLabelBtn(); } catch (e4) {}
          try { m50EnsureCutDom(); } catch (e5) {}
        };
      }
    })();
    try {
      if (typeof requestAnimationFrame === 'function') {
        var m50Loop = function () {
          try {
            var now = performance.now();
            if (m50Cut.active) m50CutTick(now);
            m50AutoCheck();
          } catch (e0) {}
          try { requestAnimationFrame(m50Loop); } catch (e1) {}
        };
        requestAnimationFrame(m50Loop);
      }
    } catch (eRAF) {}

    try {
      window.__HA_M50__ = {
        build: 'M5.0',
        species: function () { return JSON.parse(JSON.stringify(M50_SP)); },
        chips: function () { return JSON.parse(JSON.stringify(M50_CHIPS)); },
        svg: function (id, opt) { var sp = m50SpById(id); return sp ? m50Svg(sp, opt || {}) : ''; },
        labelsOn: m50LabelsOn,
        setLabels: m50SetLabels,
        dexState: function () { return JSON.parse(JSON.stringify(m50DexState())); },
        dexCount: function () { return m50DexCount(); },
        resetDex: function () { try { localStorage.removeItem(K_DEX); } catch (e) {} return true; },
        clearDex: function () { return this.resetDex(); },
        grantSpecies: function (spId, via) { return m50RegisterSpecies(spId, via || 'test', null, false); },
        syncStaff: function () { var n = m50SyncDexFromStaff(); m50CheckMilestones(m50DexState()); return n; },
        statsOf: function (spId, star) { var sp = m50SpById(spId); return sp ? m50SpStats(sp, star || sp.star) : null; },
        costOf: function (spId, star) { var sp = m50SpById(spId); return sp ? m50SpCost(sp, star || sp.star) : null; },
        milestones: function () { return JSON.parse(JSON.stringify(M50_MILES)); },
        bellState: function () {
          var st = m50BellState();
          var sp = m50Bell.spId ? m50SpById(m50Bell.spId) : null;
          return { phase: m50Bell.phase, star: m50Bell.star, spId: m50Bell.spId, spName: sp ? sp.name : null,
            cost: m50Bell.cost, stats: m50Bell.stats ? JSON.parse(JSON.stringify(m50Bell.stats)) : null,
            pulls: st.pulls, since4: st.since4, since5: st.since5, total5: st.total5,
            ceil4: Math.max(0, 10 - st.since4), ceil5: Math.max(0, 30 - st.since5),
            lastDingAt: m50Bell.lastDingAt || 0, lastHire: m50Bell.lastHire ? JSON.parse(JSON.stringify(m50Bell.lastHire)) : null,
            lastRoll: m50Bell.lastRoll ? JSON.parse(JSON.stringify(m50Bell.lastRoll)) : null,
            modalOpen: !!(document.getElementById('m50BellRoot') && document.getElementById('modalBg').classList.contains('show')) };
        },
        resetBell: function () { try { localStorage.removeItem(K_BELL); } catch (e) {} m50Bell.phase = 'idle'; m50Bell.spId = null; return true; },
        setBellCounters: function (o) { var st = m50BellState(); if (o) { if (o.pulls !== undefined) st.pulls = o.pulls | 0; if (o.since4 !== undefined) st.since4 = o.since4 | 0; if (o.since5 !== undefined) st.since5 = o.since5 | 0; if (o.total5 !== undefined) st.total5 = o.total5 | 0; } m50BellSave(st); return st; },
        rollStar: m50RollStar,
        odds: function () { return M50_ODDS.slice(); },
        openBell: m50OpenBell,
        ring: m50Ring,
        finishReveal: m50BellFinishReveal,
        hire: m50HireCandidate,
        pass: m50PassCandidate,
        openDex: m50OpenDex,
        dexFilter: function (k) { m50DexFilter = k || 'all'; m50RenderDex(); return m50DexFilter; },
        cutSeen: m50CutSeenAll,
        markCutSeen: m50MarkCutSeen,
        resetCutSeen: function () { try { localStorage.removeItem(K_CUT); } catch (e) {} return true; },
        facs: function () { return M50_CUT_FACS.slice(); },
        playCut: function (fac, opt) { return m50PlayCut(fac, opt || {}); },
        skipCut: function () { return m50EndCut(true); },
        cutActive: function () { return !!m50Cut.active; },
        cutscene: function () {
          var v = (typeof view3d !== 'undefined' && view3d) ? view3d : null;
          var el = document.getElementById('m50Cut');
          return { active: !!m50Cut.active, key: m50Cut.key, zid: m50Cut.zid, elapsed: m50Cut.active ? Math.round(performance.now() - m50Cut.t0) : 0,
            duration: m50Cut.dur, skipped: !!m50Cut.skipped, reason: m50Cut.reason || null,
            domVisible: !!(el && !el.hidden), banner: (document.getElementById('m50CutTitle') || {}).textContent || '',
            emojis: (el ? el.querySelectorAll('.m50-emj').length : 0), confetti: (el ? el.querySelectorAll('.m50-conf').length : 0),
            skipHit: (function () { var b = document.getElementById('m50CutSkip'); if (!b || !el || el.hidden) return false; var r = b.getBoundingClientRect(); if (r.width < 2) return false; var h = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return !!(h && (h === b || b.contains(h))); })(),
            cam: v && v.camState ? v.camState() : null, savedCam: m50Cut.savedCam ? JSON.parse(JSON.stringify(m50Cut.savedCam)) : null,
            last: m50Cut.last ? JSON.parse(JSON.stringify(m50Cut.last)) : null };
        },
        autoCutOff: function (on) { m50AutoOff = !!on; return m50AutoOff; },
        openCutList: m50OpenCutList,
        alerts: function () { return JSON.parse(JSON.stringify(window.__HA_M50_ALERTS__ || [])); },
        alertPopOpen: function () { return !!m50AlertOpen; },
        // M5.1 — 등급별 차등 임팩트
        rarityTiers: function () { return JSON.parse(JSON.stringify(M50_RF)); },
        rarityFx: function (star, opt) { return m50RarityFx(star || 5, opt || {}); },
        rarityState: function () { return JSON.parse(JSON.stringify(m50RfState)); },
        rarityHide: function () { var d = document.getElementById('m50RarFx'); if (d) { d.hidden = true; d.classList.remove('on'); } try { var c = document.getElementById('m50Cand'); if (c) c.classList.remove('m50-shimmer'); } catch (e0) {} return true; }
      };
    } catch (eAPI) {}
  })();
