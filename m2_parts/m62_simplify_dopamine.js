
  /* ==================================================================
   * M6.2 — 조작 단순화(패키지 3탭) · 미구현 시설 완전 숨김 · 도파민(몽글타임·단골·폴라로이드) · 카운터만 시작
   *   A. #491 방 만들기 3탭 끝내기 — 테마 패키지 3종(포근 내추럴 / 허니 우드 / 클라우드 화이트)
   *      · 빈 방 자리(+방 붙이기 / 구역 객실 카드) → 패키지 카드 3종 → 1탭 선택 → 바닥·벽·문·필수 가구 일괄 + 즉시 영업
   *      · 개별 가구·바닥은 '직접 꾸미기'(선택형)로 격리 · 기존 방 검사창 '패키지 교체' 1탭
   *   B. #494 미구현 시설 완전 숨김 — 단일 화이트리스트 M62_VERIFIED_FACILITIES
   *      · 수영장(pool)·댄스 스테이지(dance)는 탭·목록·목표·알림·툴팁·토스트·리뷰·구인광고·계절패널 전수 숨김
   *   C. #497 도파민 — ✨ 몽글타임(만족 5연속 → 20초 팁 ×2.0) · 👑 단골(최대 8명, 재방문 +25% 팁 1회)
   *      · 📸 몽글 폴라로이드(6종 순간, n/6 앨범) · 30초 첫 보상 루프(칭찬 리뷰 카드 + 다음 목표 딱 1개)
   *   D. 카운터만 시작(신규 게임 전용) — 카운터(프런트)만 있는 아담한 시작 → 첫 방 패키지 개설
   *      → active 60~120초(기본 90초) 휴식 뒤 첫 계절 미션 등장 · 첫 방 완성 전 손님 도착·영업 손실 차단
   *   · 기존 저장 호텔은 무변경(신규 전용은 G.m62.counterStart 뿐) · 배포 131/131 저장값은 바이트 동일 보존
   * ================================================================== */
  (function () {
    'use strict';
    if (typeof window === 'undefined' || typeof document === 'undefined') return;

    var M62_BUILD = 'M6.2.0';

    /* ---------------- 0) 상수 ---------------- */
    /* B. 실제 설치·이용·결제·재로드가 검증된 시설만 노출(화이트리스트) */
    var M62_VERIFIED_FACILITIES = ['room', 'lobby', 'corridor', 'restaurant', 'bar', 'spa', 'gym', 'backoffice'];
    var M62_HIDDEN_FACILITIES = ['pool', 'dance'];
    var M62_HIDDEN_ZONE_LABEL = { pool: '수영장', dance: '댄스 스테이지' };

    var M62_PACKAGES = {
      natural: { key: 'natural', emoji: '🌿', name: '포근 내추럴', tag: '기본·가성비 · 추천', badge: '추천', price: 400, floor: 'wood',
        items: ['bed_001', 'room_009', 'room_011', 'room_005', 'room_002', 'room_004'],
        comp: '바닥 원목 마루 + 벽·문 + 침대·협탁·조명 등 6종', rate: 150, rateMult: 1.0, tipMult: 1.0, incomeTxt: '약 150원/박' },
      honey: { key: 'honey', emoji: '🍯', name: '허니 우드', tag: '아늑함 · 팁 소폭 ↑', badge: '아늑', price: 800, floor: 'wood',
        items: ['bed_001', 'room_007', 'room_010', 'room_011', 'room_017', 'room_005'],
        comp: '바닥 원목 마루 + 벽·문 + 원목 옷장·무드등 포함 6종', rate: 150, rateMult: 1.0, tipMult: 1.15, incomeTxt: '약 150원/박 · 팁 +15%' },
      cloud: { key: 'cloud', emoji: '☁️', name: '클라우드 화이트', tag: '프리미엄 · 객실료 소폭 ↑', badge: '프리미엄', price: 1400, floor: 'marble',
        items: ['bed_001', 'room_010', 'room_014', 'room_015', 'room_011', 'room_005'],
        comp: '바닥 대리석 + 벽·문 + 화장대·미니냉장고 포함 6종', rate: 190, rateMult: 1.25, tipMult: 1.0, incomeTxt: '약 190원/박' }
    };
    var M62_PKG_ORDER = ['natural', 'honey', 'cloud'];

    var M62_FEVER_STREAK = 5;
    var M62_FEVER_SEC = 20;
    var M62_FEVER_MULT = 2.0;
    var M62_REG_MAX = 8;
    var M62_REG_BONUS_PCT = 0.25;
    var M62_REG_CHANCE = 0.5;
    var M62_REST_MIN = 60;
    var M62_REST_MAX = 120;
    var M62_REST_DEFAULT = 90;
    var M62_MISSION_TARGET = 3;
    var M62_MISSION_REWARD = 50;

    var M62_POLAROIDS = [
      { key: 'firstCheckin', emoji: '🏨', title: '첫 손님 체크인', hint: '첫 손님을 맞이하면' },
      { key: 'firstCouple', emoji: '💕', title: '첫 커플 숙박', hint: '퀸·트윈 침대에 커플이 묵으면' },
      { key: 'firstBar', emoji: '🍸', title: '첫 바 손님', hint: '바에서 첫 한 잔을 대접하면' },
      { key: 'firstMongleTime', emoji: '✨', title: '첫 몽글타임', hint: '만족 5연속으로 몽글타임이 터지면' },
      { key: 'floor2', emoji: '🏢', title: '2층 해금', hint: '2층을 열면' },
      { key: 'firstRegular', emoji: '👑', title: '첫 단골 재방문', hint: '단골 손님이 다시 오면' }
    ];

    var m62Stat = { feverStarts: 0, regularSeeds: 0, polaroidSnaps: 0, packagesOpened: 0 };

    function m62Json(v) { try { return JSON.parse(JSON.stringify(v)); } catch (e) { return null; } }
    function m62Num(n) { try { return Math.round(Number(n) || 0).toLocaleString(); } catch (e) { return String(Math.round(Number(n) || 0)); } }
    function m62Toast(msg) { try { showToast(msg); } catch (e) {} }
    function m62Float(tx, ty, text, color) { try { addFloat((tx + 0.5) * TILE, ty * TILE, text, color || '#d9931c'); } catch (e) {} }
    function m62Sound(kind) { try { if (typeof AudioFX !== 'undefined' && AudioFX.play) AudioFX.play(kind); } catch (e) {} }
    function m62Now() { try { return (typeof G !== 'undefined' && G && typeof G.gameTime === 'number') ? G.gameTime : 0; } catch (e) { return 0; } }
    function m62Day() { try { return (typeof G !== 'undefined' && G) ? (G.day || 1) : 1; } catch (e) { return 1; } }
    function m62SaveSoon() { try { saveState(true); } catch (e) {} }

    /* ---------------- 1) 상태 ---------------- */
    function m62DefaultState() {
      return {
        v: 1, counterStart: false, firstRoomDone: false, firstRoomDoneAt: 0, restUntil: 0, firstRoomZoneId: null,
        missionShown: false, missionShownAt: 0, missionDone: false, missionBaseCheckins: 0, missionRewardPaid: false, missionSeason: null,
        streak: 0, maxStreak: 0, feverUntil: 0, feverCount: 0, feverWasOn: false, feverEnds: 0,
        pkg: {}, regulars: [], regularNow: {}, regularTipPaid: {},
        polaroids: [],
        stats: { satisfied: 0, feverTips: 0, regularTips: 0, packagesBuilt: 0, swaps: 0, missionsDone: 0, regularVisits: 0 }
      };
    }
    function m62Normalize(src) {
      var d = m62DefaultState();
      if (!src || typeof src !== 'object') return d;
      var o = d;
      var keys = ['counterStart', 'firstRoomDone', 'firstRoomDoneAt', 'restUntil', 'firstRoomZoneId', 'missionShown', 'missionShownAt', 'missionDone', 'missionBaseCheckins', 'missionRewardPaid', 'missionSeason', 'streak', 'maxStreak', 'feverUntil', 'feverCount', 'feverWasOn', 'feverEnds'];
      for (var i = 0; i < keys.length; i++) { var k = keys[i]; if (src[k] !== undefined && src[k] !== null) o[k] = src[k]; }
      if (src.pkg && typeof src.pkg === 'object') o.pkg = m62Json(src.pkg) || {};
      if (Array.isArray(src.regulars)) o.regulars = m62Json(src.regulars).slice(0, M62_REG_MAX);
      if (src.regularNow && typeof src.regularNow === 'object') o.regularNow = m62Json(src.regularNow) || {};
      if (src.regularTipPaid && typeof src.regularTipPaid === 'object') o.regularTipPaid = m62Json(src.regularTipPaid) || {};
      if (Array.isArray(src.polaroids)) o.polaroids = src.polaroids.filter(function (k) { return m62PolaroidDef(k); });
      if (src.stats && typeof src.stats === 'object') { for (var sk in d.stats) if (src.stats[sk] !== undefined) o.stats[sk] = src.stats[sk]; }
      return o;
    }
    function m62Ensure() {
      if (typeof G === 'undefined' || !G) return null;
      if (!G.m62 || typeof G.m62 !== 'object') { G.m62 = m62DefaultState(); return G.m62; }
      var s = G.m62;
      if (!s.pkg || typeof s.pkg !== 'object') s.pkg = {};
      if (!Array.isArray(s.regulars)) s.regulars = [];
      if (!s.regularNow || typeof s.regularNow !== 'object') s.regularNow = {};
      if (!s.regularTipPaid || typeof s.regularTipPaid !== 'object') s.regularTipPaid = {};
      if (!Array.isArray(s.polaroids)) s.polaroids = [];
      if (!s.stats || typeof s.stats !== 'object') s.stats = m62DefaultState().stats;
      return s;
    }
    function m62PolaroidDef(key) { for (var i = 0; i < M62_POLAROIDS.length; i++) if (M62_POLAROIDS[i].key === key) return M62_POLAROIDS[i]; return null; }

    /* 스냅샷 저장/복원 — 기존 저장 호텔(snap.m62 없음)은 counterStart=false 로 무변경 */
    try {
      var __m62PrevSnapshot = snapshot;
      snapshot = function () {
        var s = __m62PrevSnapshot.apply(this, arguments);
        try { if (G) { m62Ensure(); s.m62 = m62Json(G.m62); } } catch (e0) {}
        return s;
      };
      var __m62PrevRestore = restoreSnap;
      restoreSnap = function (snapArg) {
        var ok = __m62PrevRestore.apply(this, arguments);
        try {
          if (ok && typeof G !== 'undefined' && G) {
            G.m62 = m62Normalize(snapArg && snapArg.m62);
          }
        } catch (e1) {}
        return ok;
      };
    } catch (eSnap62) {}

    /* ---------------- 2) 시설 화이트리스트(B. #494) ---------------- */
    function m62FacilityVerified(t) { return M62_VERIFIED_FACILITIES.indexOf(t) !== -1; }
    function m62ItemVisible(d) {
      if (!d) return false;
      if (d.categoryId && d.categoryId !== 'bed' && d.categoryId !== 'room' && d.categoryId !== 'lobby' && d.categoryId !== 'restaurant' && d.categoryId !== 'bar' && d.categoryId !== 'spa' && d.categoryId !== 'gym' && d.categoryId !== 'common' && d.categoryId !== 'monthly') {
        if (M62_HIDDEN_FACILITIES.indexOf(d.categoryId) !== -1) return false;
      }
      if (M62_HIDDEN_FACILITIES.indexOf(d.categoryId) !== -1) return false;
      if (d.m37Facility && M62_HIDDEN_FACILITIES.indexOf(d.m37Facility) !== -1) return false;
      if (d.allowedZones && d.allowedZones.length && d.allowedZones[0] !== '*' && !m62FacilityVerified(d.allowedZones[0])) return false;
      if (d.zoneTags) { for (var i = 0; i < d.zoneTags.length; i++) { if (d.zoneTags[i] === 'pool_core' || d.zoneTags[i] === 'dance_core') return false; } }
      return true;
    }
    function m62ScrubText(txt) {
      if (!txt) return txt;
      var out = String(txt);
      out = out.replace(/수영장(?:\s*[×x]\s*1\.15)?(?:\s*·\s*)?/g, '');
      out = out.replace(/댄스 스테이지(?:\s*[×x]\s*1\.15)?(?:\s*·\s*)?/g, '');
      out = out.replace(/→\s*·/g, '→').replace(/·\s*·/g, '·').replace(/^\s*·\s*|\s*·\s*$/g, '');
      return out;
    }

    /* 2-1) 구역 탭 순서: 화이트리스트만 */
    try { m37ZoneOrder = function () { return M62_VERIFIED_FACILITIES.slice(); }; } catch (eZO62) {}

    /* 2-2) 완성형 세트 프리셋 목록에서 미구현 시설(pool/dance) 제거 */
    try {
      if (typeof M43_PRESETS !== 'undefined' && M43_PRESETS) {
        for (var pi = M43_PRESETS.length - 1; pi >= 0; pi--) {
          if (!m62FacilityVerified(M43_PRESETS[pi].zone)) { try { delete M43_PRESET_BY_KEY[M43_PRESETS[pi].key]; } catch (eP0) {} M43_PRESETS.splice(pi, 1); }
        }
      }
      if (typeof M46_BY_KEY !== 'undefined' && M46_BY_KEY) {
        for (var mk in M46_BY_KEY) { if (!m62FacilityVerified(M46_BY_KEY[mk].zone)) { try { delete M46_BY_KEY[mk]; } catch (eP1) {} } }
      }
      if (typeof M46_PRESETS !== 'undefined' && M46_PRESETS) {
        for (var mi = M46_PRESETS.length - 1; mi >= 0; mi--) {
          if (!m62FacilityVerified(M46_PRESETS[mi].zone)) M46_PRESETS.splice(mi, 1);
        }
      }
    } catch (ePr62) {}

    /* 2-3) 전체 가구 시트: 카테고리 칩·아이템 목록에서 미구현 시설 숨김 */
    try {
      if (typeof ZONE_CATS !== 'undefined' && ZONE_CATS && ZONE_CATS.splice) {
        for (var ci = ZONE_CATS.length - 1; ci >= 0; ci--) { if (M62_HIDDEN_FACILITIES.indexOf(ZONE_CATS[ci]) !== -1) ZONE_CATS.splice(ci, 1); }
      }
    } catch (eZC62) {}
    try {
      m33SheetCats = function () {
        return [['all', '전체'], ['bed', '침대'], ['room', '객실'], ['lobby', '로비'], ['restaurant', '레스토랑'], ['bar', '바'], ['spa', '스파'], ['gym', '헬스장'], ['common', '공용'], ['monthly', '월간']];
      };
      m33RenderSheet = function () {
        var chips = document.getElementById('itemSheetChips');
        var grid = document.getElementById('itemSheetGrid');
        if (itemFilter && M62_HIDDEN_FACILITIES.indexOf(itemFilter) !== -1) { try { itemFilter = 'all'; } catch (eF0) {} }
        if (chips) {
          chips.innerHTML = m33SheetCats().map(function (c) {
            return '<button class="chip' + (itemFilter === c[0] ? ' active' : '') + '" data-filter="' + c[0] + '" type="button">' + esc(c[1]) + '</button>';
          }).join('');
        }
        var items = CATALOG.filter(function (d) { return (itemFilter === 'all' || d.categoryId === itemFilter) && m62ItemVisible(d); });
        if (grid) {
          grid.innerHTML = items.map(function (d) {
            var locked = (d.unlockStage > cityStage()) || (typeof m34ItemLocked === 'function' && m34ItemLocked(d));
            var sel = tool === 'item:' + d.id;
            var costTxt = (typeof m34SheetCost === 'function') ? m34SheetCost(d) : (d.price.toLocaleString() + '원 · ★' + d.tier);
            var metaTxt = (typeof m34SheetMeta === 'function') ? m34SheetMeta(d, locked) : (locked ? '🔒 ' + d.unlockStage + '단계 해금' : fpSizeLabel(d) + ' · ' + d.unlockStage + '단계');
            return '<button class="sheet-card' + (sel ? ' active' : '') + (locked ? ' locked' : '') + '" data-tool="item:' + esc(d.id) + '" type="button">' +
              '<span class="sc-emoji">' + d.emoji + '</span>' +
              '<span class="sc-name">' + esc(d.name) + '</span>' +
              '<span class="sc-cost">' + costTxt + '</span>' +
              '<span class="sc-meta">' + metaTxt + '</span></button>';
          }).join('');
        }
        var title = document.getElementById('itemSheetTitle');
        if (title) title.textContent = '🛋️ 전체 가구 ' + items.length + '종';
      };
    } catch (eM33f) {}

    /* 2-4) ✨ 새 시설 모달: 미구현 시설 제외 */
    try {
      m40OpenFacilities = function () {
        var stage = cityStage();
        var types = ['restaurant', 'bar', 'spa', 'gym'];
        var html = '<p class="m40-fac-lead">단계가 오르면 새 시설이 열려요 · 지금 <b>' + stage + '단계</b></p><div class="m40-fac-list">';
        for (var i = 0; i < types.length; i++) {
          var t = types[i]; var zt = ZONE_TYPES[t];
          if (!zt || !m62FacilityVerified(t)) continue;
          var locked = zt.unlockStage > stage;
          html += '<div class="m40-fac-row' + (locked ? ' locked' : '') + '">' +
            '<span class="m40-fac-ico">' + zt.emoji + '</span>' +
            '<span class="m40-fac-main"><b>' + esc(zt.name) + '</b>' + (locked ? ' <span class="m40-fac-lock">🔒 ' + zt.unlockStage + '단계</span>' : '') + '<small>' + esc(zt.hint || '') + '</small></span>' +
            (locked ? '<button type="button" class="m40-fac-btn locked" disabled>' + zt.unlockStage + '단계</button>' : '<button type="button" class="m40-fac-btn" data-m40zone="' + esc(t) + '">🛠️ 짓기</button>') +
            '</div>';
        }
        html += '</div>';
        html += '<p class="m40-sq-note">⭐ 리뷰 확장: 손님이 시설의 불만·칭찬을 리뷰로 남겨요. <b>⭐ 리뷰</b> 버튼에서 확인할 수 있어요.</p>';
        html += '<div class="m40-sq-extra"><button type="button" class="m40-sq-extra-btn" data-m40="edit">🛠️ 직접 꾸미기로 전체 보기</button></div>';
        openModal('✨ 새 시설 — 단계별 해금', html);
      };
    } catch (eM40f) {}

    /* 2-5) 시설 리뷰 계산/모달/다음 목표: 미구현 시설 제외 (내부 시설 완공 보상 로직은 유지) */
    try {
      var __m62PrevReviewAfter = (window.__HA_M34_H__ && window.__HA_M34_H__.reviewAfter) || null;
      window.__HA_M34_H__.reviewAfter = function (review, g) {
        var beforeLen = (G && G.reviews) ? G.reviews.length : 0;
        var beforeTotal = (G && G.stats) ? (G.stats.reviewsTotal || 0) : 0;
        var repBefore = (G && G.rep) ? m62Json(G.rep) : null;
        var ret;
        try { ret = __m62PrevReviewAfter ? __m62PrevReviewAfter.apply(this, arguments) : undefined; } catch (e0) {}
        try {
          if (G && G.reviews && G.reviews.length > beforeLen) {
            var added = G.reviews.slice(beforeLen);
            var hiddenAdded = false;
            for (var i = 0; i < added.length; i++) { if (added[i] && added[i].kind === 'facility' && M62_HIDDEN_FACILITIES.indexOf(added[i].facility) !== -1) { hiddenAdded = true; break; } }
            if (hiddenAdded) {
              G.reviews.length = beforeLen;
              if (G.stats) G.stats.reviewsTotal = beforeTotal;
              if (repBefore) G.rep = repBefore;
            }
          }
          if (review && !review.kind && (review.stars || 0) >= 4) {
            m62OnSatisfiedCheckout(review, g);
          }
        } catch (e1) {}
        return ret;
      };
    } catch (eRA62) {}

    try {
      m37ReviewsModalHtml = function () {
        var facs = [];
        for (var i = 0; i < M37_FACS.length; i++) { if (M62_HIDDEN_FACILITIES.indexOf(M37_FACS[i].key) === -1 && m62FacilityVerified(M37_FACS[i].zone)) facs.push(M37_FACS[i]); }
        var builtN = 0;
        for (var bi = 0; bi < facs.length; bi++) if (m37FacBuilt(facs[bi].key)) builtN++;
        var html = '';
        html += '<div class="m37-rv-summary">🏆 시설 보너스: 방문 속도 +' + (builtN * 10) + '% · 수용 인원 +' + Math.min(2, Math.floor(builtN / 2)) + ' · 지은 시설 ' + builtN + '/' + facs.length + '</div>';
        html += '<div class="m37-fac-list">';
        for (var fi = 0; fi < facs.length; fi++) {
          var f = facs[fi];
          var built = m37FacBuilt(f.key);
          var unlocked = m37FacUnlocked(f);
          if (built) {
            html += '<div class="m37-fac-row good" data-fac="' + f.key + '"><span class="m37-fac-emoji">' + f.emoji + '</span>' +
              '<div class="m37-fac-main"><b>' + esc(f.name) + ' <span class="m37-fac-ok">✓ 운영 중 · 방문 +10%</span></b>' +
              '<small>“' + esc(f.praise[fi % f.praise.length]) + '”</small></div></div>';
          } else if (unlocked) {
            var bad = m37FacComplainCount(f.key);
            html += '<div class="m37-fac-row bad" data-fac="' + f.key + '"><span class="m37-fac-emoji">' + f.emoji + '</span>' +
              '<div class="m37-fac-main"><b>' + esc(f.name) + ' <span class="m37-fac-miss">부족 · 손님 불만' + (bad ? ' ' + bad + '건' : '') + '</span></b>' +
              '<small>“' + esc(f.complain[fi % f.complain.length]) + '”</small>' +
              '<small class="m37-fac-hint">필요: ' + esc(f.hint) + '</small></div>' +
              '<button class="m37-build-btn" type="button" data-build="' + f.key + '">🔨 바로 짓기</button></div>';
          } else {
            var zt = ZONE_TYPES[f.zone];
            html += '<div class="m37-fac-row locked" data-fac="' + f.key + '"><span class="m37-fac-emoji">' + f.emoji + '</span>' +
              '<div class="m37-fac-main"><b>' + esc(f.name) + ' <span class="m37-fac-miss">🔒 ' + (zt ? zt.unlockStage : '?') + '단계 해금</span></b>' +
              '<small>단계를 올리면 이 시설을 지어 손님 리뷰를 바꿀 수 있어요.</small></div></div>';
          }
        }
        html += '</div>';
        var list = (G.reviews || []).slice().reverse().filter(function (rv) { return !(rv && rv.kind === 'facility' && M62_HIDDEN_FACILITIES.indexOf(rv.facility) !== -1); }).slice(0, 30);
        html += '<div class="section-title" style="margin-top:8px">체크아웃 리뷰 ' + (G.stats.reviewsTotal || 0) + '개</div>';
        if (!list.length) html += '<p>아직 리뷰가 없어요. 손님이 체크아웃하면 리뷰가 쌓입니다.</p>';
        else {
          html += list.map(function (rv) {
            var badge = '';
            if (rv.kind === 'facility') {
              var cls = rv.mood === 'good' ? 'good' : 'bad';
              badge = '<span class="m37-rev-fac ' + cls + '">' + (rv.facilityEmoji || '🏨') + ' ' + esc(rv.facilityName || '시설') + ' ' + (rv.mood === 'good' ? (rv.converted ? '✓ 칭찬 전환' : '칭찬') : '불만') + '</span>';
            }
            var buildBtn = '';
            if (rv.kind === 'facility' && rv.mood === 'bad' && !rv.converted) {
              var ff = m37FacByKey(rv.facility);
              if (ff && M62_HIDDEN_FACILITIES.indexOf(ff.key) === -1 && !m37FacBuilt(ff.key) && m37FacUnlocked(ff)) buildBtn = '<button class="m37-build-btn sm" type="button" data-build="' + ff.key + '">🔨 바로 짓기</button>';
            }
            var zid = rv.zoneId || '';
            return '<div class="list-row rev-row" data-zone="' + esc(zid) + '"><div class="grow"><strong>' + '★'.repeat(rv.stars) + ' ' + esc(rv.guest) + '</strong>' + badge +
              ' <small>· ' + rv.day + '일차 · ' + esc(rv.zoneName) + '</small><br><small>' + esc(rv.text) + '</small><br>' +
              '<small>청결 ' + rv.factors.clean + ' · 대기 ' + rv.factors.wait + ' · 등급 ' + rv.factors.grade + ' · 친절 ' + rv.factors.kind + ' · 가격 ' + rv.factors.price + '</small></div>' +
              buildBtn + '<span style="font-size:10px;color:var(--muted)">→ 이동</span></div>';
          }).join('');
        }
        return html;
      };
    } catch (eRM62) {}

    try {
      m37ReviewCardSub = function () {
        try {
          var total = (G.stats && G.stats.reviewsTotal) || 0;
          var bad = 0;
          for (var i = 0; i < G.reviews.length; i++) { var r = G.reviews[i]; if (r.kind === 'facility' && r.mood === 'bad' && !r.converted && M62_HIDDEN_FACILITIES.indexOf(r.facility) === -1) bad++; }
          return total + '개' + (bad ? ' · 불만 ' + bad : '');
        } catch (e) { return ((G && G.stats && G.stats.reviewsTotal) || 0) + '개'; }
      };
    } catch (eRC62) {}
    try {
      m37NextReviewGoal = function () {
        try {
          var latest = null;
          for (var i = G.reviews.length - 1; i >= 0; i--) {
            var r = G.reviews[i];
            if (r.kind === 'facility' && r.mood === 'bad' && !r.converted) {
              if (M62_HIDDEN_FACILITIES.indexOf(r.facility) !== -1) continue;
              latest = r; break;
            }
          }
          if (!latest) return null;
          var f = m37FacByKey(latest.facility);
          if (!f || M62_HIDDEN_FACILITIES.indexOf(f.key) !== -1 || m37FacBuilt(f.key) || !m37FacUnlocked(f)) return null;
          return { key: 'm37review:' + f.key + ':' + G.reviews.length, msg: '⭐ 리뷰 해결: ' + f.name + ' 짓기', btn: f.emoji + ' 바로 짓기', run: function () { m37JumpFacility(f.key); } };
        } catch (e) { return null; }
      };
    } catch (eNG62) {}

    /* 2-6) 구인광고에서 '수영장 안전요원' 광고 제거 (수영장 시설 미구현) */
    try {
      if (typeof M37_ADS !== 'undefined' && M37_ADS && M37_ADS.length) {
        for (var ai = M37_ADS.length - 1; ai >= 0; ai--) {
          if (M37_ADS[ai] && /수영장/.test(String(M37_ADS[ai].job || ''))) M37_ADS.splice(ai, 1);
        }
      }
    } catch (eAds62) {}

    /* 2-7) 4계절 패널의 테마 시설 문구에서 미구현 시설 문구 제거 */
    try {
      if (window.__HA_M59__ && typeof window.__HA_M59__.panelHtml === 'function') {
        var __m62PrevPanelHtml = window.__HA_M59__.panelHtml;
        window.__HA_M59__.panelHtml = function () { try { return m62ScrubText(__m62PrevPanelHtml.apply(this, arguments)); } catch (e) { return ''; } };
      }
      if (window.__HA_M59__ && typeof window.__HA_M59__.openPanel === 'function') {
        var __m62PrevOpenPanel = window.__HA_M59__.openPanel;
        window.__HA_M59__.openPanel = function () {
          var r = __m62PrevOpenPanel.apply(this, arguments);
          try {
            var body = document.getElementById('modalBody');
            if (body) {
              var w = document.createTreeWalker(body, NodeFilter.SHOW_TEXT, null);
              var list = []; while (w.nextNode()) list.push(w.currentNode);
              for (var i = 0; i < list.length; i++) {
                var t = list[i].nodeValue;
                if (t && (t.indexOf('수영장') !== -1 || t.indexOf('댄스') !== -1)) list[i].nodeValue = m62ScrubText(t);
              }
            }
          } catch (e0) {}
          return r;
        };
      }
    } catch (eM5962) {}

    /* ---------------- 3) A. 방 만들기 3탭 — 테마 패키지 ---------------- */
    function m62PkgPreset(key) {
      var P = M62_PACKAGES[key];
      if (!P) return null;
      return { key: 'pkg_' + key, m62pkg: key, zone: 'room', name: P.emoji + ' ' + P.name, short: P.name, emoji: P.emoji,
        w: 4, h: 4, floor: P.floor, items: P.items.slice(), sub: P.tag };
    }
    function m62PkgRate(zone) {
      try {
        if (!zone || zone.type !== 'room') return null;
        var s = m62Ensure();
        var key = s && s.pkg ? s.pkg[zone.id] : null;
        if (!key || !M62_PACKAGES[key]) return null;
        return M62_PACKAGES[key].rate;
      } catch (e) { return null; }
    }
    try {
      var __m62PrevRoomRate = roomRate;
      roomRate = function (zone) {
        try {
          var pr = m62PkgRate(zone);
          if (pr !== null) return pr;
        } catch (e0) {}
        return __m62PrevRoomRate.apply(this, arguments);
      };
    } catch (eRR62) {}

    /* 견적: 패키지는 고정 패키지 가격 */
    try {
      var __m62PrevPresetQuote = m43PresetQuote;
      m43PresetQuote = function (p, rect) {
        var q = __m62PrevPresetQuote.apply(this, arguments);
        try {
          if (q && p && p.m62pkg && q.ok && M62_PACKAGES[p.m62pkg]) q.total = M62_PACKAGES[p.m62pkg].price;
        } catch (e0) {}
        return q;
      };
    } catch (eQ62) {}

    /* 패키지 적용 직후: 고정가 정산 + paidCost 분배 + 세트/테마 기록 */
    function m62AfterApplyPreset(z, q, p, rect) {
      try {
        var P = M62_PACKAGES[p.m62pkg]; if (!P || !z || !q) return;
        var s = m62Ensure(); if (!s) return;
        var T = P.price;
        var m41Add = 0;
        try {
          var m41L = window.__HA_M41_LAST__ || [];
          for (var mi = 0; mi < m41L.length; mi++) {
            if (m41L[mi] && m41L[mi].zoneId === z.id) {
              m41Add += (m41L[mi].cost || 0);
              var dd = G.tiles[m41L[mi].y] && G.tiles[m41L[mi].y][m41L[mi].x];
              if (dd && dd.door) { dd.pd = false; dd.pw = false; }
            }
          }
        } catch (eM41) {}
        var preCharged = (q.floorCost || 0) + (q.wallCost || 0) + (q.furnCost || 0) + m41Add;
        var fixDelta = preCharged - T;
        if (fixDelta !== 0) { G.cash += fixDelta; G.daily.capex = Math.max(0, (G.daily.capex || 0) - fixDelta); }
        var txId = G.paidTxIds && G.paidTxIds.length ? G.paidTxIds[G.paidTxIds.length - 1] : '';
        var insts = [];
        for (var i = 0; i < G.instances.length; i++) { if (G.instances[i].paidTxId === txId) insts.push(G.instances[i]); }
        for (var fc = 0; fc < (q.floorCells || []).length; fc++) { var c = q.floorCells[fc]; var tt = G.tiles[c[1]][c[0]]; if (tt) tt.pf = false; }
        for (var wc = 0; wc < (q.newWalls || []).length; wc++) { var c2 = q.newWalls[wc]; var tw = G.tiles[c2[1]][c2[0]]; if (tw) { tw.pw = false; tw.pd = false; } }
        if (q.door) { var dt = G.tiles[q.door.y] && G.tiles[q.door.y][q.door.x]; if (dt && dt.door) { dt.pd = false; dt.pw = false; } }
        var wsum = 0;
        for (var j = 0; j < insts.length; j++) { var def = ITEM_BY_ID[insts[j].itemId]; wsum += (def && def.price) || 0; }
        var left = T, uids = [];
        for (var k = 0; k < insts.length; k++) {
          var def2 = ITEM_BY_ID[insts[k].itemId];
          var share = (k === insts.length - 1) ? Math.max(0, left) : Math.floor(T * ((def2 && def2.price) || 0) / Math.max(1, wsum));
          insts[k].paidCost = share;
          insts[k].m62pkg = p.m62pkg;
          insts[k].m52set = 'pkg_' + p.m62pkg;
          left -= share; uids.push(insts[k].uid);
        }
        s.pkg[z.id] = p.m62pkg;
        s.stats.packagesBuilt = (s.stats.packagesBuilt || 0) + 1;
        try {
          if (!G.m52sets) G.m52sets = {};
          G.m52sets[z.id] = { key: 'pkg_' + p.m62pkg, name: P.name, emoji: P.emoji, total: T, natural: q.total || T,
            itemUids: uids, rect: { x1: rect.x1, y1: rect.y1, x2: rect.x2, y2: rect.y2 },
            floorCells: (q.floorCells || []).map(function (c) { return [c[0], c[1]]; }),
            ringCells: (q.newWalls || []).map(function (c) { return [c[0], c[1]]; }),
            doorCell: q.door ? [q.door.x, q.door.y] : null, at: (G.day || 1) };
          var ks = Object.keys(G.m52sets);
          if (ks.length > 60) { ks.sort(function (a, b) { return (G.m52sets[a].at || 0) - (G.m52sets[b].at || 0); }); for (var d = 0; d < ks.length - 60; d++) delete G.m52sets[ks[d]]; }
        } catch (eM52) {}
      } catch (e0) {}
    }
    try {
      var __m62PrevAfterApply = window.__HA_M52_AFTER_APPLY__ || null;
      window.__HA_M52_AFTER_APPLY__ = function (z, q, p, rect) {
        try {
          if (p && p.m62pkg) { m62AfterApplyPreset(z, q, p, rect); return; }
          if (__m62PrevAfterApply) __m62PrevAfterApply.apply(this, arguments);
        } catch (e) {}
      };
    } catch (eAA62) {}

    function m62BuildPackage(key) {
      var P = M62_PACKAGES[key]; if (!P) return null;
      var s = m62Ensure(); if (!s || !G) return null;
      var p = m62PkgPreset(key); if (!p) return null;
      var best = null;
      try { best = m43PresetBestSpot(p); } catch (e) { best = null; }
      if (!best || !best.rect) { m62Toast('🛏️ 방을 지을 자리가 없어요 — 🛠️ 직접 꾸미기로 자리를 비워 주세요'); return null; }
      var rect = best.rect;
      var q = null;
      try { q = m43PresetQuote(p, rect); } catch (e2) { q = null; }
      if (!q || !q.ok) { m62Toast('❌ ' + ((q && q.reason) || '여기엔 지을 수 없어요')); return null; }
      if (G.cash < P.price) { m62Toast('💰 코인이 부족해요 — ' + P.emoji + ' ' + P.name + ' ' + m62Num(P.price) + '원 (지금 ' + m62Num(G.cash) + '원)'); return null; }
      var res = null;
      try { res = m43ApplyPreset(p, rect); } catch (e3) { res = null; }
      if (!res || !res.zone) return null;
      try { if (s.pkg[res.zone.id] !== key) s.pkg[res.zone.id] = key; } catch (e4) {}
      try {
        if (s.counterStart && !s.firstRoomDone) m62CompleteFirstRoom(res.zone);
      } catch (e5) {}
      try { if (typeof m43Preset !== 'undefined' && m43Preset) m43CancelPreset(true); } catch (e6b) {}
      try { if (window.__HA_M61__ && __HA_M61__.refreshAll) __HA_M61__.refreshAll(); } catch (e6) {}
      try { saveState(true); } catch (e7) {}
      try { m62SyncUi(); } catch (e8) {}
      return res;
    }

    function m62SwapPackage(zoneId, newKey) {
      var P = M62_PACKAGES[newKey]; if (!P) return null;
      var s = m62Ensure(); if (!s || !G) return null;
      var z = null; try { z = zoneById(zoneId); } catch (e) { z = null; }
      if (!z || z.type !== 'room') return null;
      /* 손님이 묵거나 가구가 사용 중이면 교체 불가 */
      try {
        for (var gi = 0; gi < G.guests.length; gi++) {
          var g = G.guests[gi];
          if (g && (g.stayZoneId === z.id || (g.zoneId === z.id && g.hadRoom)) && g.state !== 'toExit' && g.state !== 'exit') { m62Toast('🛏️ 손님이 묵고 있는 방은 체크아웃 후 교체할 수 있어요'); return null; }
        }
        for (var ii = 0; ii < G.instances.length; ii++) {
          var it0 = G.instances[ii];
          if (it0.x >= z.x1 && it0.x <= z.x2 && it0.y >= z.y1 && it0.y <= z.y2 && (it0.state === 'in_use' || (it0.reserved && it0.reserved.length))) { m62Toast('🛏️ 사용 중인 방은 체크아웃 후 교체할 수 있어요'); return null; }
        }
      } catch (e0) {}
      var oldKey = s.pkg[z.id] || null;
      var oldPrice = oldKey && M62_PACKAGES[oldKey] ? M62_PACKAGES[oldKey].price : 0;
      var diff = Math.max(0, P.price - oldPrice);
      if (G.cash < diff) { m62Toast('💰 코인이 부족해요 — 교체 차액 ' + m62Num(diff) + '원 (지금 ' + m62Num(G.cash) + '원)'); return null; }
      var rect = { x1: z.x1, y1: z.y1, x2: z.x2, y2: z.y2 };
      var p = m62PkgPreset(newKey);
      p.w = rect.x2 - rect.x1 + 1; p.h = rect.y2 - rect.y1 + 1;
      var layout = null;
      try { layout = m43PresetLayout(p, rect); } catch (e1) { layout = null; }
      if (!layout || !layout.ok) { m62Toast('❌ 이 방 크기에는 ' + P.name + ' 배치가 어려워요'); return null; }
      /* 기존 가구·작업 제거 */
      try {
        var oldUids = {};
        for (var i = G.instances.length - 1; i >= 0; i--) {
          var it = G.instances[i];
          if (it.x >= z.x1 && it.x <= z.x2 && it.y >= z.y1 && it.y <= z.y2) { oldUids[it.uid] = 1; G.instances.splice(i, 1); }
        }
        for (var ji = G.jobs.length - 1; ji >= 0; ji--) {
          var j = G.jobs[ji];
          if (j && (oldUids[j.targetUid] || j.zoneId === z.id)) {
            G.jobs.splice(ji, 1);
            for (var si = 0; si < G.staff.length; si++) if (G.staff[si].jobId === j.id) { G.staff[si].jobId = null; G.staff[si].state = 'idle'; G.staff[si].path = []; }
          }
        }
        /* 바닥 교체 */
        for (var y = z.y1; y <= z.y2; y++) for (var x = z.x1; x <= z.x2; x++) { var t = G.tiles[y][x]; if (t && t.floor !== 'road') { t.floor = P.floor; t.pf = false; } }
        /* 새 가구 준비 완료 상태로 배치 */
        var txId = 'tx_m62swap_' + (++G.seq);
        G.paidTxIds.push(txId);
        var uids = [];
        for (var li = 0; li < layout.items.length; li++) {
          var li0 = layout.items[li]; var def = ITEM_BY_ID[li0.id];
          var inst = { uid: 'i_' + (++G.seq), itemId: li0.id, x: li0.x, y: li0.y, rot: li0.rot, state: 'ready',
            paidPrice: def.price, paidTxId: txId, paidCost: def.price, source: 'paid', reserved: [], progress: 1, broken: false, m62pkg: newKey };
          G.instances.push(inst); uids.push(inst.uid);
        }
        if (diff > 0) { G.cash -= diff; G.daily.capex += diff; }
        s.pkg[z.id] = newKey;
        s.stats.swaps = (s.stats.swaps || 0) + 1;
        if (!G.m52sets) G.m52sets = {};
        var total = (oldPrice > 0 ? oldPrice : 0) + diff;
        if (total < P.price) total = P.price;
        var fc2 = []; for (var fy = z.y1; fy <= z.y2; fy++) for (var fx = z.x1; fx <= z.x2; fx++) fc2.push([fx, fy]);
        G.m52sets[z.id] = { key: 'pkg_' + newKey, name: P.name, emoji: P.emoji, total: total, natural: total, itemUids: uids,
          rect: { x1: z.x1, y1: z.y1, x2: z.x2, y2: z.y2 }, floorCells: fc2, ringCells: [], doorCell: null, at: (G.day || 1) };
        reindexInstances();
        try { refreshZones(); } catch (eR) {}
        /* 테마 가구 배치가 기존 문 위치와 안 맞아 끊기면 문을 통로가 열린 벽면으로 옮긴다 */
        try {
          if (z.status !== 'valid') {
            var occM = {};
            for (var li2 = 0; li2 < layout.items.length; li2++) {
              var cs2 = layout.items[li2].cells || [];
              for (var ci2 = 0; ci2 < cs2.length; ci2++) occM[cs2[ci2][0] + ',' + cs2[ci2][1]] = 1;
            }
            var freeM = [];
            for (var fy2 = z.y1; fy2 <= z.y2; fy2++) for (var fx2 = z.x1; fx2 <= z.x2; fx2++) if (!occM[fx2 + ',' + fy2]) freeM.push([fx2, fy2]);
            var candsM = [], oldDoorsM = [];
            for (var py = z.y1 - 1; py <= z.y2 + 1; py++) for (var px = z.x1 - 1; px <= z.x2 + 1; px++) {
              if (px >= z.x1 && px <= z.x2 && py >= z.y1 && py <= z.y2) continue;
              if (!inBounds(px, py)) continue;
              var tt2 = G.tiles[py][px];
              if (!tt2 || (!tt2.wall && !tt2.door)) continue;
              if (tt2.door) oldDoorsM.push([px, py]); else candsM.push([px, py]);
            }
            var tryCands = oldDoorsM.concat(candsM);
            var works = function (c) {
              var adj = [];
              for (var dy = -1; dy <= 1; dy++) for (var dx = -1; dx <= 1; dx++) {
                if (Math.abs(dx) + Math.abs(dy) !== 1) continue;
                var nx = c[0] + dx, ny = c[1] + dy;
                if (nx < z.x1 || nx > z.x2 || ny < z.y1 || ny > z.y2) continue;
                if (!occM[nx + ',' + ny]) adj.push([nx, ny]);
              }
              if (!adj.length) return false;
              var seen = {}, q = adj.slice(), cnt = 0;
              while (q.length) {
                var cur = q.pop(); var kk = cur[0] + ',' + cur[1];
                if (seen[kk]) continue; seen[kk] = 1; cnt++;
                var nb = [[1, 0], [-1, 0], [0, 1], [0, -1]];
                for (var ni = 0; ni < 4; ni++) {
                  var ax = cur[0] + nb[ni][0], ay = cur[1] + nb[ni][1];
                  if (ax < z.x1 || ax > z.x2 || ay < z.y1 || ay > z.y2) continue;
                  if (occM[ax + ',' + ay] || seen[ax + ',' + ay]) continue;
                  q.push([ax, ay]);
                }
              }
              return cnt === freeM.length;
            };
            var pickM = null;
            for (var ti = 0; ti < tryCands.length; ti++) { if (works(tryCands[ti])) { pickM = tryCands[ti]; break; } }
            if (pickM) {
              for (var oi = 0; oi < oldDoorsM.length; oi++) { var ot = G.tiles[oldDoorsM[oi][1]][oldDoorsM[oi][0]]; ot.door = false; ot.wall = true; }
              var nt = G.tiles[pickM[1]][pickM[0]]; nt.wall = false; nt.door = true;
              refreshZones();
            }
          }
        } catch (eDoor) {}
        try { if (window.__HA_M61__ && __HA_M61__.refreshAll) __HA_M61__.refreshAll(); } catch (eR2) {}
        try { updateInspector(); } catch (eI) {}
        try { updateHud(); } catch (eH) {}
        saveState(true);
        m62Toast('🔄 ' + P.emoji + ' ' + P.name + ' 테마로 교체 완료!' + (diff > 0 ? (' (' + m62Num(diff) + '원)') : ''));
        try { m62Float((z.x1 + z.x2) / 2, z.y1, '🔄 ' + P.name + ' 완성!', '#3d7fd0'); } catch (eF) {}
        m62Sound('place');
        m62SyncUi();
        return { zone: z, key: newKey, diff: diff };
      } catch (e2) { return null; }
    }

    /* 패키지 모달 */
    var m62PkgModalCtx = null;
    function m62OpenPackageModal(mode, zoneId) {
      if (typeof openModal !== 'function') return false;
      var s = m62Ensure(); if (!s) return false;
      m62Stat.packagesOpened++;
      try { if (typeof m43Preset !== 'undefined' && m43Preset) m43CancelPreset(true); } catch (eP) {}
      m62PkgModalCtx = { mode: mode || 'new', zoneId: zoneId || null };
      var isSwap = m62PkgModalCtx.mode === 'swap';
      var curKey = isSwap && s.pkg[zoneId] ? s.pkg[zoneId] : null;
      var html = '<div class="m62-pm">';
      html += '<p class="m62-pm-lead">' + (isSwap ? '🔄 테마 하나만 누르면 바닥·벽·가구가 한 번에 새 단장! (1탭)' : '🌿 테마 하나만 고르면 바닥·벽·가구가 한 번에 완성! (2탭)') + '</p>';
      html += '<div class="m62-pm-list">';
      for (var i = 0; i < M62_PKG_ORDER.length; i++) {
        var k = M62_PKG_ORDER[i]; var P = M62_PACKAGES[k];
        var cur = curKey === k;
        var diff = 0;
        if (isSwap && curKey && M62_PACKAGES[curKey]) diff = Math.max(0, P.price - M62_PACKAGES[curKey].price);
        html += '<button type="button" class="m62-pm-card' + (cur ? ' cur' : '') + '" data-m62pkg="' + k + '">' +
          '<span class="m62-pm-emoji">' + P.emoji + '</span>' +
          '<span class="m62-pm-main">' +
            '<span class="m62-pm-name">' + esc(P.name) + ' <span class="m62-pm-badge">' + esc(P.badge) + '</span></span>' +
            '<span class="m62-pm-tag">' + esc(P.tag) + '</span>' +
            '<span class="m62-pm-line">' + (cur ? '지금 테마' : '<b>' + m62Num(P.price) + '원</b>' + (isSwap && diff > 0 ? ' · 차액 ' + m62Num(diff) + '원' : '')) + '</span>' +
            '<span class="m62-pm-comp">구성: ' + esc(P.comp) + '</span>' +
            '<span class="m62-pm-inc">예상 1박 수익: <b>' + esc(P.incomeTxt) + '</b></span>' +
          '</span>' +
          '<span class="m62-pm-go">' + (cur ? '✓' : '고르기 ›') + '</span>' +
        '</button>';
      }
      html += '</div>';
      html += '<div class="m62-pm-foot"><button type="button" class="m62-pm-direct" data-m62direct="1">🛠️ 직접 꾸미기 — 바닥·가구 하나씩 놓기</button></div>';
      html += '</div>';
      var title = isSwap ? '🔄 패키지 교체' : '🛏️ 방 만들기 — 테마 3종';
      openModal(title, html, function (body) {
        try {
          var cards = body.querySelectorAll('[data-m62pkg]');
          for (var ci = 0; ci < cards.length; ci++) {
            cards[ci].addEventListener('click', function (ev) {
              try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {}
              var key = this.getAttribute('data-m62pkg');
              var ctx = m62PkgModalCtx || { mode: 'new' };
              var ok = false;
              if (ctx.mode === 'swap' && ctx.zoneId) ok = !!m62SwapPackage(ctx.zoneId, key);
              else ok = !!m62BuildPackage(key);
              if (ok) { try { closeModal(); } catch (e1) {} }
            });
          }
          var db = body.querySelector('[data-m62direct]');
          if (db) db.addEventListener('click', function (ev) {
            try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {}
            var ctx = m62PkgModalCtx || { mode: 'new' };
            try { closeModal(); } catch (e1) {}
            if (ctx.mode === 'swap') { m62Toast('🛠️ 직접 꾸미기에서 가구를 하나씩 바꿔 보세요'); return; }
            try { m40SetEasy(false, true); } catch (e2) {}
            try { setMode('zone'); tool = 'zone:room'; renderStrip(); updateHud(); } catch (e3) {}
            m62Toast('🛠️ 직접 꾸미기 — 바닥·벽·가구를 하나씩 놓아요');
          });
        } catch (eB) {}
      });
      m62Sound('tap');
      return true;
    }

    /* 빈 방 자리(+방 붙이기 / 구역 객실 카드) 클릭 가로채기 → 패키지 3종 카드 */
    try {
      window.addEventListener('click', function (e) {
        try {
          var t = e && e.target;
          if (!t || !t.closest) return;
          if (t.closest('#m62PkgModal') || t.closest('.modal-bg')) return;
          var roomBtn = t.closest('#m40Easy [data-m40="room"]');
          if (roomBtn) {
            e.preventDefault(); e.stopPropagation(); if (e.stopImmediatePropagation) e.stopImmediatePropagation();
            m62OpenPackageModal('new', null); return;
          }
          var zr = t.closest('.tool-card[data-tool="zone:room"]');
          if (zr) {
            e.preventDefault(); e.stopPropagation(); if (e.stopImmediatePropagation) e.stopImmediatePropagation();
            m62OpenPackageModal('new', null); return;
          }
        } catch (e0) {}
      }, true);
    } catch (eCap62) {}

    /* 검사창: 패키지 교체 1탭 버튼을 헤더(.ip-head)에 컴팩트 삽입 — 패널 높이 변화 0(레이아웃 겹침 0) */
    try {
      var __m62PrevUpdateInspector = updateInspector;
      updateInspector = function () {
        __m62PrevUpdateInspector.apply(this, arguments);
        try {
          var head = document.querySelector('#inspectPanel .ip-head');
          if (!head) return;
          var old = head.querySelector('#m62SwapBtn');
          if (old) old.parentNode.removeChild(old);
          if (!selected || selected.kind !== 'zone') return;
          var z = zoneById(selected.id);
          if (!z || z.type !== 'room') return;
          var s = m62Ensure();
          var pkKey = s && s.pkg ? s.pkg[z.id] : null;
          var pk = pkKey && M62_PACKAGES[pkKey] ? M62_PACKAGES[pkKey] : null;
          var btn = document.createElement('button');
          btn.type = 'button'; btn.id = 'm62SwapBtn'; btn.className = 'm62-hd-swap';
          btn.textContent = '🔄 패키지 교체';
          btn.title = '테마: ' + (pk ? pk.emoji + ' ' + pk.name : '직접 꾸민 방') + ' · 눌러서 1탭 교체';
          btn.setAttribute('aria-label', '패키지 교체 — 현재 테마 ' + (pk ? pk.name : '직접 꾸민 방'));
          btn.addEventListener('click', function (ev) {
            try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) {}
            m62OpenPackageModal('swap', z.id);
          });
          var closeBtn = head.querySelector('#inspectClose');
          if (closeBtn) head.insertBefore(btn, closeBtn); else head.appendChild(btn);
        } catch (e0) {}
      };
    } catch (eUI62) {}

    /* ---------------- 4) D. 카운터만 시작 (신규 게임 전용) ---------------- */
    function m62IsCounterHold() {
      try { var s = m62Ensure(); return !!(s && s.counterStart && !s.firstRoomDone); } catch (e) { return false; }
    }

    function m62BuildCounterStart() {
      if (typeof G === 'undefined' || !G) return false;
      var cols = 26, rows = 16;
      G.cols = cols; G.rows = rows; G.entry = { x: 7, y: 15 }; G.expandCount = 0;
      G.seq = 0; G.zones.length = 0; G.instances.length = 0; G.jobs.length = 0; G.guests.length = 0; G.staff.length = 0; G.reviews.length = 0;
      G.hireCounts = { reception: 0, cleaner: 0, builder: 0, repair: 0, server: 0, chef: 0 };
      G.stats = initialStats();
      G.daily = emptyDaily(1); G.lastReport = null; G.history = [];
      G.paidTxIds = [];
      G.gameTime = 0; G.day = 1;
      /* 타일(배열 객체 유지 — m61 floors[0] 참조 공유) */
      G.tiles.length = 0;
      for (var y = 0; y < rows; y++) {
        var row = [];
        for (var x = 0; x < cols; x++) row.push({ floor: y === rows - 1 ? 'road' : 'grass', wall: false, door: false });
        G.tiles.push(row);
      }
      var putFloor = function (x1, y1, x2, y2, f) { for (var yy = y1; yy <= y2; yy++) for (var xx = x1; xx <= x2; xx++) if (inBounds(xx, yy)) G.tiles[yy][xx].floor = f; };
      var putWall = function (x, y) { if (inBounds(x, y)) { var t = G.tiles[y][x]; t.wall = true; t.door = false; } };
      var putDoor = function (x, y) { if (inBounds(x, y)) { var t = G.tiles[y][x]; t.wall = false; t.door = true; } };
      /* 아담한 로비(대리석 4×3) + 카운터(프런트)만 — 위쪽 3공간·왼쪽 완성 공간 없음 */
      putFloor(6, 10, 9, 12, 'marble');
      for (var wx = 5; wx <= 10; wx++) { putWall(wx, 9); putWall(wx, 13); }
      for (var wy = 10; wy <= 12; wy++) { putWall(5, wy); putWall(10, wy); }
      putDoor(7, 13);
      var z = { id: 'z_' + (++G.seq), type: 'lobby', name: '로비 1', x1: 6, y1: 10, x2: 9, y2: 12, clean: 100, status: 'invalid', reasonCodes: [], grade: 1, comfort: 0, area: 0, amenityTags: [], cells: [] };
      for (var zy = 10; zy <= 12; zy++) for (var zx = 6; zx <= 9; zx++) z.cells.push([zx, zy]);
      z.area = z.cells.length;
      G.zones.push(z);
      /* 카운터(프런트데스크) 하나만 */
      var def = ITEM_BY_ID['LOB01'];
      var uid = 'i_' + (++G.seq);
      var txId = 'tx_starter_c_' + G.seq;
      G.paidTxIds.push(txId);
      G.instances.push({ uid: uid, itemId: 'LOB01', x: 8, y: 11, rot: 0, state: 'ready', paidPrice: def.price, paidTxId: txId, paidCost: 0, source: 'starter', reserved: [], progress: 1, broken: false });
      /* 기본 직원: 접수 1 + 청소 1 */
      var roles = ['reception', 'cleaner'];
      for (var ri = 0; ri < roles.length; ri++) {
        var role = roles[ri];
        var st = createStaff(role, { skill: 3, silent: true });
        if (st) {
          if (role === 'reception') { st.x = 8; st.y = 10; } else { st.x = 7; st.y = 12; }
          G.hireCounts[role] = 1;
        }
      }
      /* 시작 상태: 카운터만 시작 · 첫 방 완성 전 */
      G.startMode = 'goshiwon'; G.tutDone = false;
      G.m52econ = true; G.m52sets = {};
      G.m46 = { skipped: false, folded: false, upgraded: false, serverGift: false, done: false, celebrated: false };
      G.m62 = m62DefaultState();
      G.m62.counterStart = true; G.m62.firstRoomDone = false; G.m62.firstRoomDoneAt = 0; G.m62.restUntil = 0;
      G.spawnT = 60; G.blockedDirty = true; G.nextBlockedRetry = 0;
      G.cash = 3000; try { START_CASH = 3000; } catch (eSC) {}
      reindexZones(); reindexInstances();
      try { refreshZones(); } catch (eRZ) {}
      try { if (window.__HA_M61__ && __HA_M61__.refreshAll) __HA_M61__.refreshAll(); } catch (eR61) {}
      try { if (window.__HA_M61__ && __HA_M61__.railSync) __HA_M61__.railSync(); } catch (eR61b) {}
      try { updateHud(); } catch (eH) {}
      return true;
    }
    try {
      var __m62PrevNewGosh = newGoshiwonGame;
      newGoshiwonGame = function () {
        var r = __m62PrevNewGosh.apply(this, arguments);
        try { m62BuildCounterStart(); } catch (e) {}
        return (typeof G !== 'undefined' && G) ? G : r;
      };
    } catch (eNG62) {}

    function m62CompleteFirstRoom(z) {
      var s = m62Ensure(); if (!s) return;
      if (s.firstRoomDone) return;
      s.firstRoomDone = true;
      s.firstRoomDoneAt = G.gameTime || 0;
      s.restUntil = (G.gameTime || 0) + M62_REST_DEFAULT;
      s.firstRoomZoneId = z ? z.id : null;
      try { G.tutDone = true; } catch (e0) {}
      try { if (G.m46) { G.m46.skipped = true; G.m46.done = true; G.m46.celebrated = true; } } catch (e1) {}
      try { G.spawnT = Math.min(G.spawnT === undefined ? 1.6 : G.spawnT, 1.6); if (G.spawnT > 1.6) G.spawnT = 1.6; } catch (e2) {}
      m62Toast('🛏️ 첫 방 완성! 잠깐 숨을 고르고 있어요 — 곧 첫 계절 미션이 도착해요');
      m62Sound('fanfare');
      try { if (G && G.m62) m62SaveSoon(); } catch (e3) {}
      m62SyncUi();
    }

    /* 첫 방 완성 전: 손님 도착 차단 */
    try {
      var __m62PrevSpawnGuest = spawnGuest;
      spawnGuest = function () {
        try { if (m62IsCounterHold()) { if (G && G.spawnT > 0) G.spawnT = Math.max(G.spawnT, 5); return null; } } catch (e0) {}
        var g = __m62PrevSpawnGuest.apply(this, arguments);
        try { if (g) m62MaybeRegular(g); } catch (e1) {}
        return g;
      };
    } catch (eSG62) {}

    /* 첫 방 완성 전: 일일 정산 영업 손실(인건비·유지비·전력) 차감 0 */
    try {
      var __m62PrevRollDay = rollDay;
      rollDay = function () {
        var rep = __m62PrevRollDay.apply(this, arguments);
        try {
          if (m62IsCounterHold() && rep) {
            var back = (rep.wages || 0) + (rep.maint || 0) + (rep.power || 0);
            if (back > 0) {
              G.cash += back;
              rep.expTotal = 0; rep.wages = 0; rep.maint = 0; rep.power = 0;
              rep.net = Math.round(((rep.revTotal || 0) - 0) * 10) / 10;
              rep.cash = Math.round(G.cash);
              rep.m62Free = true;
              if (G.lastReport !== rep) G.lastReport = rep;
              if (G.history && G.history.length && G.history[G.history.length - 1] !== rep) G.history[G.history.length - 1] = rep;
              m62SaveSoon();
            }
          }
        } catch (e0) {}
        return rep;
      };
    } catch (eRD62) {}

    /* 첫 계절 미션 (카운터만 시작 호텔 전용 · 첫 방 완성 후 active 60~120초 휴식 뒤 등장) */
    function m62SeasonInfo() {
      try { if (window.__HA_M59__ && __HA_M59__.current) { var c = __HA_M59__.current(); if (c) return c; } } catch (e) {}
      return { key: 'spring', name: '봄', emoji: '🌸' };
    }
    function m62MissionTitle(sn) {
      sn = sn || m62SeasonInfo();
      return (sn.emoji || '🌸') + ' ' + (sn.name || '봄') + ' 미션 · 손님 ' + M62_MISSION_TARGET + '명 맞이하기';
    }
    function m62MissionProgress() {
      var s = m62Ensure(); if (!s) return 0;
      return Math.max(0, ((G.stats && G.stats.checkins) || 0) - (s.missionBaseCheckins || 0));
    }
    function m62MissionTick() {
      var s = m62Ensure(); if (!s) return;
      if (!s.counterStart || !s.firstRoomDone) return;
      if (!s.missionShown) {
        if ((G.gameTime || 0) >= (s.restUntil || 0)) {
          s.missionShown = true; s.missionShownAt = G.gameTime || 0; s.missionDone = false;
          s.missionBaseCheckins = (G.stats && G.stats.checkins) || 0;
          var sn = m62SeasonInfo(); s.missionSeason = sn ? sn.key : null;
          m62Toast('🎯 첫 계절 미션이 도착했어요! ' + m62MissionTitle(sn));
          m62Sound('fanfare');
          m62SaveSoon(); m62SyncUi();
        }
        return;
      }
      if (!s.missionDone && m62MissionProgress() >= M62_MISSION_TARGET) m62CompleteMission();
    }
    function m62CompleteMission() {
      var s = m62Ensure(); if (!s || s.missionDone) return;
      s.missionDone = true; s.stats.missionsDone = (s.stats.missionsDone || 0) + 1;
      if (!s.missionRewardPaid) {
        s.missionRewardPaid = true;
        try { G.cash += M62_MISSION_REWARD; G.daily.rev.other = (G.daily.rev.other || 0) + M62_MISSION_REWARD; } catch (e) {}
      }
      var sn = m62SeasonInfo();
      m62Toast('🎉 ' + ((sn.emoji || '🌸')) + ' ' + ((sn.name || '봄')) + ' 미션 완료! 보너스 +' + M62_MISSION_REWARD + '원');
      m62Sound('fanfare');
      m62SaveSoon(); m62SyncUi();
    }

    /* m46/몽실 튜토리얼: 카운터만 시작 호텔은 '첫 방 패키지' 1단계만 안내 */
    try {
      var __m62PrevM46StepInfo = m46StepInfo;
      m46StepInfo = function () {
        try {
          var s = m62Ensure();
          if (s && s.counterStart && !s.firstRoomDone) {
            if (G && !G.tutDone) return { n: 1, key: 'm62room' };
            return null;
          }
        } catch (e0) {}
        return __m62PrevM46StepInfo.apply(this, arguments);
      };
      var __m62PrevM46SolveTarget = m46SolveTarget;
      m46SolveTarget = function (info) {
        try {
          if (info && info.key === 'm62room') {
            var easyOn = (typeof m40EasyOn !== 'undefined') ? m40EasyOn : false;
            if (easyOn && m46FindVisible('#m40Easy [data-m40="room"]')) return { sel: '#m40Easy [data-m40="room"]', label: '' };
            if (m46FindVisible('.mode-btn[data-mode="zone"]')) return { sel: '.mode-btn[data-mode="zone"]', label: '' };
            return { sel: null, label: '' };
          }
        } catch (e0) {}
        return __m62PrevM46SolveTarget.apply(this, arguments);
      };
      var __m62PrevM46StepText = m46StepText;
      m46StepText = function (info) {
        try {
          if (info && info.key === 'm62room') {
            return '1/1 · [＋ 방 붙이기] → 마음에 드는 테마를 고르면 첫 방이 뚝딱 완성돼요! 🛏️';
          }
        } catch (e0) {}
        return __m62PrevM46StepText.apply(this, arguments);
      };
    } catch (eM4662) {}
    try {
      if (window.__HA_M49__ && typeof window.__HA_M49__.decorateModel === 'function') {
        var __m62PrevDecorate = window.__HA_M49__.decorateModel;
        window.__HA_M49__.decorateModel = function (model) {
          var m = __m62PrevDecorate.apply(this, arguments);
          try {
            if (m && m.mode === 'tutorial' && m.key === 'm62room') {
              m.text = '첫 단골손님이 오늘 밤 방을 꼭 예약하고 싶대요!\n[＋ 방 붙이기]에서 테마를 고르면 첫 방이 완성돼요.';
              m.tip = '👉 [＋ 방 붙이기] → 테마 하나만 고르면 2탭 만에 첫 방 완성!';
              m.mood = 'welcome';
            }
          } catch (e0) {}
          return m;
        };
      }
    } catch (eM4962) {}
    /* m32 빛나는 자리 튜토리얼은 카운터만 시작 호텔에서 사용하지 않음 */
    try {
      var __m62PrevG32Step = g32TutorialStep;
      g32TutorialStep = function () {
        try { var s = m62Ensure(); if (s && s.counterStart) return null; } catch (e0) {}
        return __m62PrevG32Step.apply(this, arguments);
      };
      var __m62PrevUpdGoshi = updateGoshiwonTutorial;
      updateGoshiwonTutorial = function () {
        try {
          var s = m62Ensure();
          if (s && s.counterStart) {
            var pill = document.getElementById('guidePill');
            if (pill) pill.classList.remove('show');
            return;
          }
        } catch (e0) {}
        return __m62PrevUpdGoshi.apply(this, arguments);
      };
    } catch (eG3262) {}

    /* ---------------- 5) C. 몽글타임(피버) ---------------- */
    function m62FeverActive() {
      try { var s = m62Ensure(); return !!(s && G && (G.gameTime || 0) < (s.feverUntil || 0) && (s.feverUntil || 0) > 0); } catch (e) { return false; }
    }
    function m62FeverRemain() {
      try { var s = m62Ensure(); if (!s || !G) return 0; var r = (s.feverUntil || 0) - (G.gameTime || 0); return r > 0 ? Math.round(r * 10) / 10 : 0; } catch (e) { return 0; }
    }
    function m62NoteSatisfied(kind) {
      var s = m62Ensure(); if (!s || !G) return;
      if (m62FeverActive()) return; /* 피버 중 연속 카운트는 잠금(중복 발동 0) */
      s.stats.satisfied = (s.stats.satisfied || 0) + 1;
      s.streak = Math.min(99, (s.streak || 0) + 1);
      if (s.streak > (s.maxStreak || 0)) s.maxStreak = s.streak;
      if (s.streak >= M62_FEVER_STREAK) m62StartFever(kind);
      m62SyncUi();
    }
    function m62StartFever(kind) {
      var s = m62Ensure(); if (!s || !G) return;
      s.streak = 0;
      s.feverUntil = (G.gameTime || 0) + M62_FEVER_SEC;
      s.feverWasOn = true;
      s.feverCount = (s.feverCount || 0) + 1;
      m62Stat.feverStarts++;
      m62Polaroid('firstMongleTime');
      m62Toast('✨ 몽글타임! ' + M62_FEVER_SEC + '초 동안 모든 팁 ×' + M62_FEVER_MULT.toFixed(1) + ' ✨');
      m62Sound('fanfare');
      try {
        for (var i = 0; i < G.staff.length; i++) {
          var st = G.staff[i];
          if (st && (st.role === 'server' || st.nick === '콩이')) { st.bubble = '✨ 몽글몽글 신나요! ♪'; st.bubbleT = 3.2; }
        }
      } catch (e0) {}
      try { m62ShowFeverFx(); } catch (e1) {}
      try { m62SaveSoon(); } catch (e2) {}
      m62SyncUi();
    }
    function m62EndFeverIfNeeded() {
      var s = m62Ensure(); if (!s || !G) return;
      if (s.feverWasOn && (G.gameTime || 0) >= (s.feverUntil || 0)) {
        s.feverWasOn = false; s.feverEnds = (s.feverEnds || 0) + 1;
        m62Toast('✨ 몽글타임 종료 — 평소 팁으로 돌아왔어요');
        m62SaveSoon();
        try { m62SyncUi(); } catch (eS) {}
      }
    }

    /* 만족 체크아웃: 4★+ → 몽글타임 카운트 + 단골 등록 + 칭찬 리뷰 카드 */
    function m62OnSatisfiedCheckout(review, g) {
      try {
        m62NoteSatisfied('checkout');
        m62ShowReviewCard(review);
        if (g && (review.stars || 0) >= 4) m62AddRegular(g);
      } catch (e) {}
    }
    /* 식사·바 결제 = 만족 이벤트 */
    try {
      var __m62PrevAddRevenue = addRevenue;
      addRevenue = function (src, amt) {
        var ret = __m62PrevAddRevenue.apply(this, arguments);
        try {
          if ((src === 'restaurant' || src === 'bar') && amt > 0) {
            m62NoteSatisfied('meal');
            if (src === 'bar') m62Polaroid('firstBar');
          }
        } catch (e0) {}
        return ret;
      };
    } catch (eAR62) {}

    /* 팁 ×2.0 — 직원 성공 팁(서빙·청소·수리) */
    try {
      if (window.__HA_M34_H__ && window.__HA_M34_H__.staffWorkReward) {
        var __m62PrevWorkReward = window.__HA_M34_H__.staffWorkReward;
        window.__HA_M34_H__.staffWorkReward = function (worker, j) {
          if (!worker || !j || !m62FeverActive()) return __m62PrevWorkReward.apply(this, arguments);
          var bTips = worker.tips || 0;
          var ret = __m62PrevWorkReward.apply(this, arguments);
          try {
            var delta = (worker.tips || 0) - bTips;
            if (delta > 0) m62FeverTipExtra(worker, delta);
          } catch (e0) {}
          return ret;
        };
      }
    } catch (eWR62) {}
    try {
      if (window.__HA_M34_H__ && window.__HA_M34_H__.checkinDone) {
        var __m62PrevCheckinDone = window.__HA_M34_H__.checkinDone;
        window.__HA_M34_H__.checkinDone = function (g) {
          var fever = m62FeverActive();
          var bMap = {};
          if (fever) { try { for (var i = 0; i < G.staff.length; i++) { var st = G.staff[i]; if (st) bMap[st.id] = st.tips || 0; } } catch (e0) {} }
          var ret = __m62PrevCheckinDone.apply(this, arguments);
          try {
            if (fever) {
              for (var j = 0; j < G.staff.length; j++) {
                var s2 = G.staff[j]; if (!s2) continue;
                var delta = (s2.tips || 0) - (bMap[s2.id] || 0);
                if (delta > 0) m62FeverTipExtra(s2, delta);
              }
            }
          } catch (e1) {}
          try {
            if (g) {
              m62Polaroid('firstCheckin');
              if (m62IsRegularGuest(g)) m62RegularCheckin(g);
            }
          } catch (e2) {}
          return ret;
        };
      }
    } catch (eCD62) {}
    function m62FeverTipExtra(worker, delta) {
      var extra = Math.round(delta * (M62_FEVER_MULT - 1) * 100) / 100;
      if (extra <= 0) return;
      var s = m62Ensure();
      worker.tips = (worker.tips || 0) + extra;
      G.cash += extra; G.daily.rev.other = (G.daily.rev.other || 0) + extra;
      if (s) s.stats.feverTips = Math.round(((s.stats.feverTips || 0) + extra) * 100) / 100;
      try { addFloat((worker.x + 0.5) * TILE, worker.y * TILE - 12, '✨ 몽글타임 ×2 · 팁 +' + extra + '원', '#e8a13a'); } catch (e0) {}
    }

    /* ---------------- 6) 단골 손님 ---------------- */
    function m62AddRegular(g) {
      var s = m62Ensure(); if (!s || !g) return;
      var kindId = g.kindId;
      if (kindId === undefined || kindId === null || (g.kind && g.kind.isCritic)) return;
      var found = null;
      for (var i = 0; i < s.regulars.length; i++) if (s.regulars[i].kindId === kindId) { found = s.regulars[i]; break; }
      if (found) { found.day = G.day || 1; found.at = G.gameTime || 0; return; }
      s.regulars.push({ kindId: kindId, name: (g.kind ? (g.kind.code + ' ' + g.kind.name) : String(kindId)), day: G.day || 1, at: G.gameTime || 0 });
      if (s.regulars.length > M62_REG_MAX) s.regulars.shift();
    }
    function m62MaybeRegular(g) {
      var s = m62Ensure(); if (!s || !g || !s.regulars.length) return;
      try {
        if (g.kind && g.kind.isCritic) return;
        if (rng() > M62_REG_CHANCE) return;
        var reg = s.regulars[Math.floor(Math.random() * s.regulars.length) % s.regulars.length];
        if (!reg) return;
        var kind = null;
        for (var i = 0; i < GUEST_ROSTER.length; i++) if (GUEST_ROSTER[i].id === reg.kindId) { kind = GUEST_ROSTER[i]; break; }
        if (!kind || kind.isCritic) return;
        g.kindId = kind.id; g.kind = kind;
        g.patience = 7 + kind.tier * 2 + rnd(0, 3);
        g.bubble = '👑 단골 손님이에요! 또 왔어요 ♥'; g.bubbleT = 2.8;
        s.regularNow[g.id] = kind.id;
        s.stat = s.stat || {};
      } catch (e) {}
    }
    function m62IsRegularGuest(g) {
      try { var s = m62Ensure(); return !!(s && g && s.regularNow && s.regularNow[g.id] !== undefined); } catch (e) { return false; }
    }
    var m62LastRegularTip = null;
    function m62RegularCheckin(g) {
      var s = m62Ensure(); if (!s || !g) return;
      if (s.regularTipPaid[g.id]) return;
      var z = null; try { z = zoneById(g.stayZoneId || g.zoneId); } catch (e0) {}
      var base = z ? (roomRate(z) || 0) : 0;
      var bonus = Math.max(1, Math.round(base * M62_REG_BONUS_PCT * 100) / 100);
      s.regularTipPaid[g.id] = true;
      s.stats.regularTips = Math.round(((s.stats.regularTips || 0) + bonus) * 100) / 100;
      s.stats.regularVisits = (s.stats.regularVisits || 0) + 1;
      try {
        G.cash += bonus; G.daily.rev.other = (G.daily.rev.other || 0) + bonus;
        addFloat((g.x + 0.5) * TILE, g.y * TILE, '👑 단골 보너스 팁 +' + bonus + '원', '#d9931c');
      } catch (e1) {}
      m62LastRegularTip = { guestId: g.id, kindId: g.kindId, base: base, bonus: bonus, pct: M62_REG_BONUS_PCT, day: G.day || 1, at: G.gameTime || 0 };
      try { g.bubble = '👑 단골이라니! 또 와줘서 고마워요 ♥'; g.bubbleT = 3; } catch (e2) {}
      m62Polaroid('firstRegular');
      m62Toast('👑 단골 손님 재방문! 보너스 팁 +' + bonus + '원 (+25%)');
      m62Sound('fanfare');
      m62SaveSoon(); m62SyncUi();
    }

    /* ---------------- 7) 몽글 폴라로이드 ---------------- */
    function m62Polaroid(key) {
      var s = m62Ensure(); if (!s) return false;
      var def = m62PolaroidDef(key); if (!def) return false;
      if (s.polaroids.indexOf(key) !== -1) return false;
      s.polaroids.push(key);
      m62Stat.polaroidSnaps++;
      m62Toast('📸 폴라로이드 ' + s.polaroids.length + '/6 — ' + def.title + ' 저장!');
      m62Sound('ding');
      m62SaveSoon(); m62SyncUi();
      return true;
    }
    function m62Floor2Unlocked() {
      try {
        if (window.__HA_M61__ && __HA_M61__.floors) { var fl = __HA_M61__.floors(); if (fl && fl[1] && fl[1].unlocked) return true; }
      } catch (e) {}
      try { if (G.m61 && G.m61.unlocked && G.m61.unlocked[1]) return true; } catch (e2) {}
      return false;
    }
    function m62AlbumHtml() {
      var s = m62Ensure(); var got = s ? s.polaroids.slice() : [];
      var html = '<div class="m62-album"><p class="m62-album-lead">📸 몽글 폴라로이드 앨범 <b>' + got.length + '/6</b> — 특별한 순간을 한 장씩 모아요!</p><div class="m62-album-grid">';
      for (var i = 0; i < M62_POLAROIDS.length; i++) {
        var d = M62_POLAROIDS[i]; var has = got.indexOf(d.key) !== -1;
        html += '<div class="m62-pol' + (has ? ' has' : '') + '">' +
          '<div class="m62-pol-photo">' + (has ? d.emoji : '❔') + '</div>' +
          '<div class="m62-pol-title">' + (has ? esc(d.title) : '???') + '</div>' +
          '<div class="m62-pol-hint">' + (has ? ('📅 ' + m62Day() + '일차 무렵 저장') : esc(d.hint)) + '</div>' +
          '</div>';
      }
      html += '</div><p class="m62-album-foot">모은 사진은 저장·재로드해도 그대로 남아 있어요 ✨</p></div>';
      return html;
    }
    function m62OpenAlbum() { try { openModal('📸 몽글 폴라로이드 앨범', m62AlbumHtml()); } catch (e) { m62Toast('📸 앨범을 열 수 없어요'); } }

    /* ---------------- 8) 리뷰 카드 + 다음 목표 1개 ---------------- */
    var m62ReviewCardTimer = null;
    function m62ShowReviewCard(review) {
      try {
        var el = document.getElementById('m62ReviewCard');
        if (!el) return;
        var stars = Math.max(1, Math.min(5, review.stars || 5));
        el.innerHTML = '<span class="m62-rc-emoji">💬</span><span class="m62-rc-main"><b>' + '★'.repeat(stars) + '</b> “' + esc(review.text || '최고였어요!') + '”<small> — ' + esc(review.guest || '손님') + '</small></span>';
        el.hidden = false;
        if (el.classList) el.classList.add('show');
        if (m62ReviewCardTimer) clearTimeout(m62ReviewCardTimer);
        m62ReviewCardTimer = setTimeout(function () { try { var e2 = document.getElementById('m62ReviewCard'); if (e2) { e2.hidden = true; e2.classList.remove('show'); } } catch (e) {} }, 3800);
      } catch (e) {}
    }
    function m62NextGoal() {
      try {
        var s = m62Ensure();
        if (s && s.counterStart && !s.firstRoomDone) return '🛏️ 첫 방 만들기 — [＋ 방 붙이기]';
        if (s && s.counterStart && s.firstRoomDone && !s.missionShown) return '🌿 잠시 쉬어가요 — 곧 첫 계절 미션이 도착해요';
        if (s && s.counterStart && s.missionShown && !s.missionDone) return m62MissionTitle(m62SeasonInfo());
        var rooms = 0; for (var i = 0; i < G.zones.length; i++) if (G.zones[i].type === 'room' && G.zones[i].status === 'valid') rooms++;
        if (rooms < 1) return '🛏️ 방 만들기 — [＋ 방 붙이기]';
        if (rooms < 2) return '🛏️ 방 2개 만들기 — [＋ 방 붙이기]';
        if (((G.stats && G.stats.checkins) || 0) < 3) return '🧳 손님 3명 맞이하기 (' + ((G.stats && G.stats.checkins) || 0) + '/3)';
        var rest = 0; for (var j = 0; j < G.zones.length; j++) if (G.zones[j].type === 'restaurant' && G.zones[j].status === 'valid') rest++;
        if (rest < 1) return '🍽️ 레스토랑 만들기 — [✨ 새 시설]';
        if (!m62Floor2Unlocked()) return '🏢 2층 열기';
        return '⭐ 손님 만족 리뷰 모으기';
      } catch (e) { return '🛏️ 방 만들기'; }
    }

    /* ---------------- 9) UI (HUD · 미션 · 피버 FX · 리뷰 카드) ---------------- */
    function m62InjectCss() {
      try {
        if (document.getElementById('m62Style')) return;
        var st = document.createElement('style');
        st.id = 'm62Style';
        st.textContent = `
#m62Hud { position:absolute; left:6px; top:6px; z-index:22; display:flex; flex-wrap:wrap; gap:4px; max-width:246px; pointer-events:none; }
#m62Hud .m62-chip { pointer-events:auto; display:inline-flex; align-items:center; gap:3px; min-height:26px; padding:2px 8px; border-radius:999px; border:1.4px solid #e6c48a; background:rgba(255,252,244,.95); color:#5a3d18; font-size:10.5px; font-weight:800; box-shadow:0 3px 8px rgba(90,60,20,.16); cursor:pointer; white-space:nowrap; }
#m62Hud .m62-chip.m62-on { background:linear-gradient(180deg,#fff3c4,#ffd9e6); border-color:#f0a53a; animation:m62Pulse .7s ease-in-out infinite alternate; }
#m62Hud .m62-dots { display:inline-flex; gap:1.5px; }
#m62Hud .m62-dots i { width:5px; height:5px; border-radius:50%; background:#e6d2b0; display:inline-block; }
#m62Hud .m62-dots i.on { background:#f0a53a; }
#m62Hud .m62-goal { pointer-events:none; display:block; width:100%; font-size:10px; font-weight:800; color:#6b4a20; background:rgba(255,250,236,.92); border:1px solid #ecd6a8; border-radius:10px; padding:2px 7px; box-shadow:0 2px 6px rgba(90,60,20,.10); white-space:nowrap; overflow:hidden; text-overflow:ellipsis; max-width:246px; }
#m62Mission { position:absolute; left:50%; bottom:44px; transform:translateX(-50%); z-index:21; display:flex; align-items:center; gap:6px; max-width:calc(100% - 24px); padding:5px 11px; border-radius:999px; background:linear-gradient(135deg,#fff8ea,#ffe9f2); border:1.6px solid #e8a94a; box-shadow:0 5px 14px rgba(90,60,20,.22); font-size:10.5px; font-weight:800; color:#5a3d18; white-space:nowrap; }
#m62Mission[hidden] { display:none; }
#m62Mission .m62-m-prog { background:#fff; border:1px solid #e6c48a; border-radius:999px; padding:0 6px; font-size:10px; }
#m62Mission.m62-done { border-color:#63b36b; background:linear-gradient(135deg,#eefceb,#e6fbf2); }
#m62ReviewCard { position:absolute; left:50%; top:60px; transform:translateX(-50%); z-index:26; display:flex; align-items:center; gap:6px; max-width:300px; padding:6px 11px; border-radius:14px; background:rgba(255,255,255,.97); border:1.6px solid #f0b76a; box-shadow:0 6px 16px rgba(90,60,20,.22); color:#4a3320; font-size:11px; font-weight:800; pointer-events:none; }
#m62ReviewCard[hidden] { display:none; }
#m62ReviewCard .m62-rc-emoji { font-size:16px; }
#m62ReviewCard .m62-rc-main { min-width:0; overflow-wrap:anywhere; line-height:1.3; }
#m62ReviewCard .m62-rc-main b { color:#d98a1c; }
#m62ReviewCard small { color:#7a6048; font-weight:700; }
#m62FeverFx { position:absolute; inset:0; z-index:23; pointer-events:none; overflow:hidden; border-radius:14px; }
#m62FeverFx[hidden] { display:none; }
#m62FeverFx .m62-fx-glow { position:absolute; inset:0; box-shadow:inset 0 0 46px 12px rgba(255,196,110,.62), inset 0 0 96px 30px rgba(255,150,190,.34); animation:m62Glow .85s ease-in-out infinite alternate; border-radius:14px; }
#m62FeverFx .m62-fx-banner { position:absolute; top:92px; left:50%; transform:translateX(-50%); background:linear-gradient(135deg,#fff6d8,#ffe3ef); border:2px solid #f0a53a; border-radius:999px; padding:6px 14px; font-weight:900; color:#8a4b12; font-size:13px; box-shadow:0 6px 18px rgba(180,110,40,.3); white-space:nowrap; }
#m62FeverFx .m62-fx-particle { position:absolute; bottom:-12px; font-size:17px; opacity:0; animation:m62Rise linear infinite; }
@keyframes m62Rise { 0% { transform:translateY(0) scale(.8) rotate(-8deg); opacity:0; } 12% { opacity:.95; } 100% { transform:translateY(-680px) scale(1.18) rotate(10deg); opacity:0; } }
@keyframes m62Glow { from { opacity:.62; } to { opacity:1; } }
@keyframes m62Pulse { from { box-shadow:0 0 0 0 rgba(240,165,58,.45); } to { box-shadow:0 0 0 5px rgba(240,165,58,.12); } }
.m62-pm-lead { margin:0 0 8px; font-size:11.5px; font-weight:800; color:#6b4a20; line-height:1.35; }
.m62-pm-list { display:flex; flex-direction:column; gap:7px; }
.m62-pm-card { display:flex; align-items:center; gap:8px; width:100%; text-align:left; border:1.6px solid #ecd2a4; background:#fffaf0; border-radius:14px; padding:7px 9px; cursor:pointer; color:#4a3320; }
.m62-pm-card.cur { border-color:#f0a53a; background:#fff4d9; }
.m62-pm-emoji { font-size:24px; flex-shrink:0; }
.m62-pm-main { flex:1; min-width:0; display:flex; flex-direction:column; gap:1px; }
.m62-pm-name { font-size:13px; font-weight:900; color:#4a2f14; }
.m62-pm-badge { font-size:9.5px; font-weight:800; background:#ffe0ec; color:#a04468; border-radius:999px; padding:1px 6px; margin-left:3px; }
.m62-pm-tag { font-size:10px; font-weight:800; color:#8a5a20; }
.m62-pm-line { font-size:11px; font-weight:800; color:#2f7d4f; }
.m62-pm-comp { font-size:10px; font-weight:700; color:#6b5540; line-height:1.3; }
.m62-pm-inc { font-size:10.5px; font-weight:800; color:#a05a10; }
.m62-pm-go { flex-shrink:0; font-size:11px; font-weight:900; color:#a6761f; }
.m62-pm-foot { margin-top:9px; display:flex; justify-content:center; }
.m62-pm-direct { border:1.4px solid #d9c39a; background:#fbf5e8; color:#6b4a20; font-size:10.5px; font-weight:800; border-radius:999px; padding:5px 12px; cursor:pointer; }
.m62-hd-swap { margin-left:auto; margin-right:2px; border:1.2px solid #e6c48a; background:#fffaf0; border-radius:999px; font-size:10px; font-weight:800; color:#5a3d18; padding:2px 8px; min-height:24px; cursor:pointer; white-space:nowrap; }
.m62-ip-extra { margin-top:5px; }
.m62-ip-pkg { font-size:11px; font-weight:800; color:#6b4a20; margin-bottom:3px; }
.m62-swap-btn { width:100%; }
.m62-album-lead { margin:0 0 8px; font-size:12px; font-weight:800; color:#6b4a20; }
.m62-album-grid { display:grid; grid-template-columns:repeat(2, 1fr); gap:8px; }
.m62-pol { background:#fffdf8; border:1.5px solid #e6d5b8; border-radius:10px; padding:6px; text-align:center; box-shadow:0 3px 8px rgba(90,60,20,.10); }
.m62-pol.has { border-color:#f0b76a; background:#fffaf0; }
.m62-pol-photo { font-size:26px; line-height:1.25; }
.m62-pol-title { font-size:11px; font-weight:900; color:#4a3320; }
.m62-pol-hint { font-size:9.5px; font-weight:700; color:#7a6048; line-height:1.25; }
.m62-album-foot { margin:8px 0 0; font-size:10px; font-weight:700; color:#7a6048; text-align:center; }
`;
        (document.head || document.documentElement).appendChild(st);
      } catch (e) {}
    }
    function m62InitDom() {
      m62InjectCss();
      try {
        var vp = document.getElementById('viewport');
        if (!vp) return;
        if (!document.getElementById('m62Hud')) {
          var hud = document.createElement('div');
          hud.id = 'm62Hud';
          hud.innerHTML =
            '<button type="button" class="m62-chip" id="m62FeverChip" title="몽글타임 게이지 — 만족 5연속이면 20초 동안 팁 ×2.0!"><span>✨</span><span class="m62-dots" id="m62FeverDots"><i></i><i></i><i></i><i></i><i></i></span><span id="m62FeverTxt">0/5</span></button>' +
            '<button type="button" class="m62-chip" id="m62AlbumBtn" title="몽글 폴라로이드 앨범"><span>📸</span><span id="m62AlbumN">0/6</span></button>' +
            '<button type="button" class="m62-chip" id="m62RegChip" title="단골 손님 명단"><span>👑</span><span id="m62RegN">0</span></button>' +
            '<span class="m62-goal" id="m62GoalChip">🎯 다음 목표</span>';
          vp.appendChild(hud);
          var fb = hud.querySelector('#m62FeverChip');
          if (fb) fb.addEventListener('click', function (e) { try { e.preventDefault(); e.stopPropagation(); } catch (e0) {} var s = m62Ensure(); if (m62FeverActive()) m62Toast('✨ 몽글타임 진행 중! 남은 시간 ' + Math.ceil(m62FeverRemain()) + '초 · 모든 팁 ×2.0'); else m62Toast('✨ 몽글타임 ' + ((s && s.streak) || 0) + '/' + M62_FEVER_STREAK + ' — 만족 체크아웃·식사 5연속이면 발동!'); });
          var ab = hud.querySelector('#m62AlbumBtn');
          if (ab) ab.addEventListener('click', function (e) { try { e.preventDefault(); e.stopPropagation(); } catch (e0) {} m62OpenAlbum(); });
          var rb = hud.querySelector('#m62RegChip');
          if (rb) rb.addEventListener('click', function (e) {
            try { e.preventDefault(); e.stopPropagation(); } catch (e0) {}
            var s = m62Ensure(); var names = [];
            if (s && s.regulars) for (var i = 0; i < s.regulars.length; i++) names.push('👑 ' + s.regulars[i].name);
            m62Toast(s && s.regulars.length ? ('👑 단골 ' + s.regulars.length + '/' + M62_REG_MAX + '명 · ' + names.slice(0, 3).join(' · ')) : ('👑 아직 단골이 없어요 — 만족(4★ 이상) 체크아웃 손님이 단골이 돼요!'));
          });
        }
        if (!document.getElementById('m62FeverFx')) {
          var fx = document.createElement('div');
          fx.id = 'm62FeverFx'; fx.hidden = true;
          var parts = '';
          var glyphs = ['♥', '♪', '✨', '💛', '♡', '🎵', '✨', '💗', '♪', '♥', '🎶', '✨', '💛', '♡'];
          for (var i = 0; i < glyphs.length; i++) {
            var left = Math.round((i * 7.3 + 3) % 96);
            var dur = (2.6 + (i % 5) * 0.45).toFixed(2);
            var delay = ((i % 7) * 0.35).toFixed(2);
            parts += '<span class="m62-fx-particle" style="left:' + left + '%;animation-duration:' + dur + 's;animation-delay:' + delay + 's;color:' + (i % 2 ? '#ff9dbb' : '#f2b23c') + ';">' + glyphs[i] + '</span>';
          }
          fx.innerHTML = '<div class="m62-fx-glow"></div>' + parts + '<div class="m62-fx-banner">✨ 몽글타임! 모든 팁 ×2.0 ✨</div>';
          vp.appendChild(fx);
        }
        if (!document.getElementById('m62Mission')) {
          var ms = document.createElement('div');
          ms.id = 'm62Mission'; ms.hidden = true;
          ms.innerHTML = '<span class="m62-m-emoji" id="m62MissionEmoji">🌸</span><span class="m62-m-text" id="m62MissionText"></span><span class="m62-m-prog" id="m62MissionProg">0/3</span>';
          vp.appendChild(ms);
        }
        if (!document.getElementById('m62ReviewCard')) {
          var rc = document.createElement('div');
          rc.id = 'm62ReviewCard'; rc.hidden = true;
          vp.appendChild(rc);
        }
      } catch (e) {}
    }
    function m62FitHud() {
      try {
        var hud = document.getElementById('m62Hud'); if (!hud) return;
        var vp = document.getElementById('viewport'); if (!vp) return;
        var vpr = vp.getBoundingClientRect();
        var top = 6;
        var al = document.getElementById('alertStrip');
        if (al && al.children && al.children.length) { var ar = al.getBoundingClientRect(); if (ar.height > 1) top = Math.max(top, ar.bottom - vpr.top + 5); }
        var sb = document.getElementById('m59SeasonBanner');
        if (sb && !sb.hidden) { var sr = sb.getBoundingClientRect(); if (sr.height > 2 && sr.left < 260) top = Math.max(top, sr.bottom - vpr.top + 5); }
        hud.style.top = Math.round(top) + 'px';
      } catch (e) {}
    }
    function m62SyncUi() {
      try {
        m62InitDom();
        var s = m62Ensure(); if (!s) return;
        var active = m62FeverActive();
        var fc = document.getElementById('m62FeverChip');
        if (fc) { if (fc.classList) fc.classList.toggle('m62-on', active); }
        var dots = document.getElementById('m62FeverDots');
        if (dots) {
          var n = active ? M62_FEVER_STREAK : Math.min(M62_FEVER_STREAK, s.streak || 0);
          var ch = dots.children;
          for (var i = 0; i < ch.length; i++) { if (ch[i].classList) ch[i].classList.toggle('on', i < n); }
        }
        var ft = document.getElementById('m62FeverTxt');
        if (ft) ft.textContent = active ? ('×2.0 · ' + Math.max(1, Math.ceil(m62FeverRemain())) + 's') : ((s.streak || 0) + '/' + M62_FEVER_STREAK);
        var an = document.getElementById('m62AlbumN');
        if (an) an.textContent = (s.polaroids ? s.polaroids.length : 0) + '/6';
        var rn = document.getElementById('m62RegN');
        if (rn) rn.textContent = String((s.regulars || []).length);
        var gc = document.getElementById('m62GoalChip');
        if (gc) {
          var gpEl = document.getElementById('guidePill');
          var gpShow = !!(gpEl && gpEl.classList && gpEl.classList.contains('show'));
          var missionFocus = !!(s.counterStart && s.firstRoomDone && s.missionShown && !s.missionDone);
          gc.textContent = '🎯 ' + m62NextGoal();
          gc.style.display = (gpShow || missionFocus) ? 'none' : 'block';
        }
        var fx = document.getElementById('m62FeverFx');
        if (fx) fx.hidden = !active;
        var ms = document.getElementById('m62Mission');
        if (ms) {
          var show = !!(s.counterStart && s.firstRoomDone && s.missionShown && (!s.missionDone || (s.missionDone && (G.gameTime - (s.missionShownAt || 0)) < 999999)));
          if (s.missionDone) show = false;
          ms.hidden = !show;
          if (show) {
            var sn = m62SeasonInfo();
            var em = document.getElementById('m62MissionEmoji'); if (em) em.textContent = '';
            var tx = document.getElementById('m62MissionText'); if (tx) tx.textContent = m62MissionTitle(sn);
            var pg = document.getElementById('m62MissionProg'); if (pg) pg.textContent = Math.min(M62_MISSION_TARGET, m62MissionProgress()) + '/' + M62_MISSION_TARGET;
          }
        }
        m62FitHud();
        /* 토스트가 알림 스트립과 겹치면(짧은 화면·늦게 뜬 알림) 바로 아래로 내려 겹침 0 */
        try {
          var tEl = document.getElementById('toast'), aEl = document.getElementById('alertStrip');
          if (tEl && tEl.classList && tEl.classList.contains('show') && aEl && aEl.children && aEl.children.length) {
            var tr = tEl.getBoundingClientRect(), ar = aEl.getBoundingClientRect();
            if (ar.height > 1 && tr.height > 1 && tr.top < ar.bottom - 1 && tr.bottom > ar.top + 1) {
              var vr2 = (document.getElementById('viewport') || document.body).getBoundingClientRect();
              tEl.style.top = Math.round(ar.bottom - vr2.top + 4) + 'px';
            }
          }
        } catch (eTg) {}
      } catch (e) {}
    }
    try {
      var __m62PrevUpdateHud = updateHud;
      updateHud = function () { var r = __m62PrevUpdateHud.apply(this, arguments); try { m62SyncUi(); } catch (e) {} return r; };
    } catch (eUH62) {}

    /* ---------------- 10) 시뮬레이션 틱 훅 ---------------- */
    function m62Tick(dt) {
      try {
        var s = m62Ensure(); if (!s || !G || HEADLESS) return;
        if (s.counterStart && !s.firstRoomDone) {
          var vr = null;
          for (var i = 0; i < G.zones.length; i++) { if (G.zones[i] && G.zones[i].type === 'room' && G.zones[i].status === 'valid') { vr = G.zones[i]; break; } }
          if (vr) m62CompleteFirstRoom(vr);
          else if ((G.spawnT || 0) > 0 && (G.spawnT || 0) < 5 && !G.guests.length) G.spawnT = 5;
        }
        m62EndFeverIfNeeded();
        m62MissionTick();
        if (((G.stats && G.stats.barServed) || 0) > 0) m62Polaroid('firstBar');
        if (m62Floor2Unlocked()) m62Polaroid('floor2');
        try {
          if (window.__HA_M60__) {
            if (window.__HA_M60__.lastBed && __HA_M60__.lastBed()) m62Polaroid('firstCouple');
            else if (window.__HA_M60__.bookings) {
              var bks = __HA_M60__.bookings();
              for (var k in bks) { if (bks[k] && (bks[k].state === 'STAY' || bks[k].state === 'CHECKOUT' || bks[k].state === 'READY')) { m62Polaroid('firstCouple'); break; } }
            }
          }
        } catch (eMc) {}
        /* 화면 밖으로 나간 손님의 단골 임시 표시 정리 */
        for (var gid in s.regularNow) {
          var found = false;
          for (var gi = 0; gi < G.guests.length; gi++) if (G.guests[gi] && G.guests[gi].id === gid) { found = true; break; }
          if (!found) { delete s.regularNow[gid]; delete s.regularTipPaid[gid]; }
        }
      } catch (e0) {}
    }
    try {
      var __m62PrevSimulate = simulate;
      simulate = function (dt) { __m62PrevSimulate.apply(this, arguments); try { m62Tick(dt); } catch (e0) {} };
    } catch (eSim62) {}

    /* 단골 이름표 (캔버스 오버레이 훅) — 왕관/하트 이름표 */
    try {
      var __m62PrevM51Draw = (typeof window !== 'undefined') ? window.__HA_M51_DRAW__ : null;
      if (__m62PrevM51Draw && !__m62PrevM51Draw.__m62wrapped) {
        var __m62DrawWrap = {
          item: function (a) { try { if (__m62PrevM51Draw.item) __m62PrevM51Draw.item(a); } catch (e0) {} },
          char: function (a) { try { if (__m62PrevM51Draw.char) __m62PrevM51Draw.char(a); } catch (e0) {} },
          overlay: function (a) {
            try { if (__m62PrevM51Draw.overlay) __m62PrevM51Draw.overlay(a); } catch (e0) {}
            try { m62DrawRegularPlates(a); } catch (e1) {}
          }
        };
        __m62DrawWrap.__m62wrapped = true;
        window.__HA_M51_DRAW__ = __m62DrawWrap;
      }
    } catch (eDr62) {}
    function m62DrawRegularPlates(a) {
      try {
        var s = m62Ensure(); if (!s || !s.regularNow) return;
        var keys = Object.keys(s.regularNow); if (!keys.length) return;
        var ctx = a.ctx, project = a.project, cam = a.cam;
        var actF = 0; try { if (window.__HA_M61__ && __HA_M61__.active) actF = __HA_M61__.active() | 0; } catch (e0) {}
        for (var i = 0; i < G.guests.length; i++) {
          var g = G.guests[i];
          if (!g || s.regularNow[g.id] === undefined) continue;
          if (((g.floor | 0) || 0) !== actF) continue;
          if (g.state === 'toExit' || g.state === 'exit') continue;
          var p = project(g.x + 0.5, 1.18, g.y + 0.5);
          if (!p || p.x < -40 || p.x > a.W + 40 || p.y < -30 || p.y > a.H + 30) continue;
          var txt = '👑 단골 ♥';
          var fs = Math.max(9.5, Math.min(12, 11 * (cam.ppu / 44)));
          ctx.save();
          ctx.font = '800 ' + fs.toFixed(1) + 'px sans-serif';
          ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
          var tw = ctx.measureText(txt).width + 10, th = fs + 7;
          var x = Math.round(p.x - tw / 2), y = Math.round(p.y - th - 2);
          ctx.fillStyle = 'rgba(255,246,214,0.96)';
          ctx.strokeStyle = '#e8a13a'; ctx.lineWidth = 1.4;
          if (ctx.roundRect) { ctx.beginPath(); ctx.roundRect(x, y, tw, th, th / 2); ctx.fill(); ctx.stroke(); } else { ctx.fillRect(x, y, tw, th); ctx.strokeRect(x, y, tw, th); }
          ctx.fillStyle = '#8a4b12';
          ctx.fillText(txt, Math.round(p.x), Math.round(y + th / 2 + 0.5));
          ctx.restore();
        }
      } catch (e) {}
    }

    /* 카운터만 시작: 첫 방 전 튜토리얼 · 휴식 · 첫 계절 미션 동안에는 기존 '다음 목표' 알약 숨김 (단일 초점) */
    try {
      if (typeof updateGuidePill === 'function') {
        var __m62PrevUpdateGuidePill = updateGuidePill;
        updateGuidePill = function () {
          var r = __m62PrevUpdateGuidePill.apply(this, arguments);
          try {
            var s = m62Ensure(); var pill = document.getElementById('guidePill');
            if (pill && s && s.counterStart) {
              if (!s.firstRoomDone) pill.classList.remove('show');
              else if (!s.missionShown || (s.missionShown && !s.missionDone)) pill.classList.remove('show');
            }
          } catch (e0) {}
          return r;
        };
      }
    } catch (eGP62) {}

    /* ---------------- 11) 호환: 회귀 테스트용 즉시 방 시드(무료 · 옛 1방 스타터와 같은 4×3 최소 객실) ---------------- */
    function m62CompatSeedRoom() {
      try {
        var s = m62Ensure(); if (!s || !G) return null;
        var cash0 = G.cash;
        var capex0 = (G.daily && G.daily.capex) || 0;
        var refunds0 = (G.daily && G.daily.refunds) || 0;
        var tx0 = G.paidTxIds ? G.paidTxIds.length : 0;
        var z = paintZone('room', 2, 3, 5, 5);
        if (!z) return null;
        for (var wx = 1; wx <= 6; wx++) { paintTile(wx, 2, 'wall'); paintTile(wx, 6, 'wall'); }
        for (var wy = 3; wy <= 5; wy++) { paintTile(1, wy, 'wall'); paintTile(6, wy, 'wall'); }
        paintTile(4, 6, 'door');
        var bed = tryPlaceItem('bed_001', 2, 3, 0);
        if (bed) { bed.state = 'ready'; bed.progress = 1; }
        for (var i = G.jobs.length - 1; i >= 0; i--) if (G.jobs[i] && G.jobs[i].kind === 'build') G.jobs.splice(i, 1);
        G.cash = cash0;
        if (G.daily) { G.daily.capex = capex0; G.daily.refunds = refunds0; }
        if (G.paidTxIds && G.paidTxIds.length > tx0) G.paidTxIds.length = tx0;
        try { refreshZones(); } catch (eR) {}
        s.firstRoomDone = true; s.firstRoomDoneAt = G.gameTime || 0;
        if (!s.restUntil) s.restUntil = (G.gameTime || 0) + M62_REST_DEFAULT;
        try { G.tutDone = true; } catch (e0) {}
        return { zone: z };
      } catch (e) { return m62CompatSeedRoomPkg(); }
    }
    function m62CompatSeedRoomPkg() {
      try {
        var s = m62Ensure(); if (!s || !G) return null;
        var p = m62PkgPreset('natural');
        var best = null; try { best = m43PresetBestSpot(p); } catch (e) { best = null; }
        if (!best || !best.rect) return null;
        var q = m43PresetQuote(p, best.rect);
        if (!q || !q.ok) return null;
        var cashKeep = G.cash;
        var res = m43ApplyPreset(p, best.rect);
        G.cash = cashKeep;
        if (!res || !res.zone) return null;
        s.firstRoomDone = true; s.firstRoomDoneAt = (G.gameTime || 0);
        if (!s.restUntil) s.restUntil = (G.gameTime || 0) + M62_REST_DEFAULT;
        try { G.tutDone = true; } catch (e0) {}
        return res;
      } catch (e) { return null; }
    }

    /* ---------------- 12) 공개 API ---------------- */
    function m62MissionInfo() {
      var s = m62Ensure();
      var sn = m62SeasonInfo();
      return {
        counterStart: !!(s && s.counterStart),
        firstRoomDone: !!(s && s.firstRoomDone),
        firstRoomDoneAt: s ? (s.firstRoomDoneAt || 0) : 0,
        restUntil: s ? (s.restUntil || 0) : 0,
        restMin: M62_REST_MIN, restMax: M62_REST_MAX, restDefault: M62_REST_DEFAULT,
        restRemain: s && s.firstRoomDone && !s.missionShown ? Math.max(0, Math.round(((s.restUntil || 0) - (m62Now())) * 10) / 10) : 0,
        shown: !!(s && s.missionShown), done: !!(s && s.missionDone),
        visible: !!(s && s.counterStart && s.firstRoomDone && s.missionShown && !s.missionDone),
        title: s && s.counterStart ? m62MissionTitle(sn) : '',
        season: sn ? sn.key : null, target: M62_MISSION_TARGET,
        progress: s && s.missionShown ? Math.min(M62_MISSION_TARGET, m62MissionProgress()) : 0,
        reward: M62_MISSION_REWARD
      };
    }

    try {
      window.__HA_M62__ = {
        build: 'M6.2.0',
        verifiedFacilities: M62_VERIFIED_FACILITIES.slice(),
        hiddenFacilities: M62_HIDDEN_FACILITIES.slice(),
        packages: function () { return m62Json(M62_PACKAGES); },
        packageOrder: M62_PKG_ORDER.slice(),
        polaroidDefs: function () { return m62Json(M62_POLAROIDS); },
        state: function () { return m62Json(m62Ensure()) || {}; },
        openPackages: function (mode, zoneId) { return m62OpenPackageModal(mode || 'new', zoneId || null); },
        choosePackage: function (key) { return m62BuildPackage(key); },
        swapPackage: function (zoneId, key) { return m62SwapPackage(zoneId, key); },
        packageOf: function (zoneId) { var s = m62Ensure(); var k = s && s.pkg ? s.pkg[zoneId] : null; return k && M62_PACKAGES[k] ? { key: k, name: M62_PACKAGES[k].name, emoji: M62_PACKAGES[k].emoji, price: M62_PACKAGES[k].price } : null; },
        compatSeedRoom: m62CompatSeedRoom,
        noteSatisfied: function (kind) { m62NoteSatisfied(kind || 'debug'); return true; },
        fever: function () { var s = m62Ensure(); return { active: m62FeverActive(), until: s ? s.feverUntil : 0, remain: m62FeverRemain(), count: s ? s.feverCount : 0, streak: s ? s.streak : 0, maxStreak: s ? s.maxStreak : 0, wasOn: s ? !!s.feverWasOn : false, streakNeed: M62_FEVER_STREAK, sec: M62_FEVER_SEC, mult: M62_FEVER_MULT }; },
        regulars: function () { var s = m62Ensure(); return s ? m62Json(s.regulars) : []; },
        regularNow: function () { var s = m62Ensure(); return s ? m62Json(s.regularNow) : {}; },
        lastRegularTip: function () { return m62LastRegularTip ? m62Json(m62LastRegularTip) : null; },
        polaroids: function () { var s = m62Ensure(); return s ? s.polaroids.slice() : []; },
        openAlbum: m62OpenAlbum,
        albumHtml: m62AlbumHtml,
        mission: m62MissionInfo,
        nextGoal: m62NextGoal,
        stats: function () { return m62Json(m62Stat) || {}; },
        _debug: function () { return { active: m62FeverActive(), now: m62Now(), pkgModal: m62PkgModalCtx, stat: m62Stat }; }
      };
      try { if (window.__HA_M613__) window.__HA_M613__.build = M62_BUILD; } catch (eB613) {}
      try { if (window.__HA_M612__) window.__HA_M612__.build = M62_BUILD; } catch (eB612) {}
      try { if (window.__HA_M611__) window.__HA_M611__.build = M62_BUILD; } catch (eB611) {}
      try { if (window.__HA_M61__) window.__HA_M61__.build = M62_BUILD; } catch (eB61) {}
      try { if (window.__HA_M60__) window.__HA_M60__.build = M62_BUILD; } catch (eB60) {}
      try { if (window.__HA_M59__) window.__HA_M59__.build = M62_BUILD; } catch (eB59) {}
      try { if (window.__HA_M51__) window.__HA_M51__.build = M62_BUILD; } catch (eB51) {}
    } catch (eAPI62) {}

    /* 초기화 */
    try {
      if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', m62InitDom); else m62InitDom();
      setTimeout(function () { try { m62InitDom(); m62SyncUi(); } catch (e) {} }, 150);
      setInterval(function () { try { m62SyncUi(); } catch (e) {} }, 120);
    } catch (eInit62) {}
  })();
