
  /* ==================================================================
   * M4.9 — 몽실 지배인 스토리 튜토리얼 (여성 타깃 · 아기자기 에피소드)
   *   · 오프닝 스토리 카드: 새 호텔 시작 시 최초 1회 (인트로 더블탭/시작하기 모두)
   *     — 기존 저장 호텔을 불러올 때는 자동으로 뜨지 않는다 (불편 방지)
   *     — 운영 탭 [🌸 스토리 튜토리얼 다시 보기] 로 언제든 다시 볼 수 있다
   *   · 지배인 '몽실' 인라인 SVG 초상화 3표정 (환영 / 깜짝 / 축하) — 외부 에셋 0
   *   · 1/5 ~ 5/5 에피소드 대사 (뮤즈 #363 대본 그대로) + 단계 완료 반응/축하
   *   · 5/5 1층 완성 피날레 축하 카드 (반짝이/콘페티 CSS)
   *   · 기존 M4.6 가이드(👇 여기! · 링 · 접기/건너뛰기 · 실제 클릭 E2E) 구조 유지
   * ================================================================== */
  (function () {
    'use strict';

    /* ---------------- 0) 대본 (data/muse_m49_story_script.md #363 그대로) ---------------- */
    var M49_LINES = [
      '안녕하세요, 여기 몽실 지배인이에요, 사장님!',
      '지금부터 이 작은 고시원은 사장님의 호텔이에요.',
      '포근하고 반짝이는 최고의 호텔로 만들어 볼까요?'
    ];
    var M49_LINE_MOODS = ['welcome', 'surprise', 'celebrate'];
    var M49_STORY = {
      1: {
        n: 1, key: 'welcome', mood: 'welcome',
        start: ['첫 단골손님이 오늘 밤 방을 꼭 예약하고 싶대요!', '객실 세트부터 차근차근 지어 손님을 맞이해요.'],
        emoji: '🛏️', who: '손님',
        reaction: '와, 침대가 구름처럼 포근하고 예뻐 보여요!',
        cheer: '첫 객실 완성! 사장님의 다정한 손길이 빛나네요.'
      },
      2: {
        n: 2, key: 'room', mood: 'surprise',
        start: ['손님이 조금 더 예쁘고 포근한 방을 원하신대요.', '파스텔 소품으로 방 분위기를 살짝 바꿔 볼까요?'],
        emoji: '📸', who: '손님',
        reaction: '사진 찍고 싶을 만큼 아기자기하고 예뻐요!',
        cheer: '업그레이드 성공! 방이 한층 더 사랑스러워졌어요.'
      },
      3: {
        n: 3, key: 'corridor', mood: 'welcome',
        start: ['예약이 늘어나 로비가 북적북적해지고 있어요.', '복도를 넓혀 손님들이 편하게 오가게 해 주세요.'],
        emoji: '🧳', who: '직원',
        reaction: '이제 짐을 들고 지나가기 훨씬 편해졌어요!',
        cheer: '복도 확장 완료! 호텔다운 여유와 품격이 생겼어요.'
      },
      4: {
        n: 4, key: 'restaurant', mood: 'surprise',
        start: ['조식 냄새를 맡은 손님들이 배고파하고 있어요.', '레스토랑을 지어 달콤한 디저트도 준비해 볼까요?'],
        emoji: '🥐', who: '요리사',
        reaction: '갓 구운 빵 냄새가 복도까지 솔솔 나요!',
        cheer: '레스토랑 완성! 맛있고 달콤한 행복이 가득해요.'
      },
      5: {
        n: 5, key: 'upgrade', mood: 'celebrate',
        start: ['첫날밤, 호텔 창마다 따뜻한 불빛이 반짝이고 있어요.', '사장님 덕분에 작은 고시원이 멋진 호텔이 됐어요.'],
        emoji: '🌙', who: '손님',
        reaction: '오늘 밤은 꿈속처럼 포근하게 잘 것 같아요!',
        cheer: '1층 완성 축하해요! 최고의 시작이에요, 사장님.'
      }
    };

    /* ---------------- 1) 몽실 초상화 (아기 구름양 지배인 · WebP 3표정 · data URI 인라인) ---------------- */
    /* 동명님 확정(2026-12-27): assets/mongsil_welcome/surprised/celebrate.webp (~7KB) 를 base64 data URI 로 주입 (외부 파일 0) */
    var M49_PORTRAIT = {
      welcome: 'data:image/webp;base64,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',
      surprise: 'data:image/webp;base64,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',
      celebrate: 'data:image/webp;base64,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'
    };
    function m49PortraitSvg(mood, px) {
      mood = (mood === 'surprise' || mood === 'celebrate') ? mood : 'welcome';
      var size = px ? (' width="' + px + '" height="' + px + '"') : '';
      return '<img class="m49-img" data-mood="' + mood + '"' + size + ' src="' + M49_PORTRAIT[mood] + '" alt="" draggable="false">';
    }

    /* ---------------- 2) 상태 (호텔 저장 스냅샷에 G.m49 로 포함) ---------------- */
    function m49State() {
      if (typeof G === 'undefined' || !G) return { opened: false };
      if (!G.m49 || typeof G.m49 !== 'object') G.m49 = {};
      return G.m49;
    }
    var m49PendingNew = false;
    var m49Open = { open: false, mode: null, shown: 0, line: 0, typing: false, timer: null, onDone: null };
    var m49Reactions = [];
    var m49LastReaction = null;
    var m49ReactTimer = null;

    /* ---------------- 3) 오프닝 스토리 카드 (DOM · 순차 대사 · 시작/건너뛰기) ---------------- */
    function m49BuildOpeningDom() {
      try {
        if (document.getElementById('m49Opening')) return;
        var ov = document.createElement('div');
        ov.id = 'm49Opening'; ov.className = 'm49-open'; ov.hidden = true;
        ov.setAttribute('role', 'dialog'); ov.setAttribute('aria-modal', 'true'); ov.setAttribute('aria-label', '몽실 지배인의 첫 인사');
        ov.innerHTML =
          '<div class="m49-open-card" id="m49OpenCard">' +
            '<div class="m49-sparkles" aria-hidden="true">' +
              '<span class="m49-sp m49-sp1">✦</span><span class="m49-sp m49-sp2">✧</span><span class="m49-sp m49-sp3">✦</span><span class="m49-sp m49-sp4">✧</span>' +
              '<span class="m49-petal m49-p1"></span><span class="m49-petal m49-p2"></span><span class="m49-petal m49-p3"></span><span class="m49-petal m49-p4"></span>' +
            '</div>' +
            '<div class="m49-ribbon"><span>🎀 몽실 지배인의 첫 인사</span></div>' +
            '<div class="m49-open-stage">' +
              '<div class="m49-open-portrait" id="m49OpenPortrait">' + m49PortraitSvg('welcome') + '</div>' +
              '<div class="m49-open-name"><b>몽실</b><small>호텔 지배인</small></div>' +
            '</div>' +
            '<div class="m49-dialog" id="m49Dialog" aria-live="polite">' +
              '<p class="m49-line" id="m49Line0"></p>' +
              '<p class="m49-line" id="m49Line1"></p>' +
              '<p class="m49-line" id="m49Line2"></p>' +
            '</div>' +
            '<div class="m49-dots" aria-hidden="true"><i id="m49Dot0"></i><i id="m49Dot1"></i><i id="m49Dot2"></i></div>' +
            '<div class="m49-open-acts">' +
              '<button type="button" class="m49-start" id="m49StartBtn">✨ 좋아요, 시작해요!</button>' +
              '<button type="button" class="m49-skip" id="m49SkipBtn">건너뛰기</button>' +
            '</div>' +
            '<div class="m49-tap-hint" id="m49TapHint">화면을 탭하면 다음 대사로 넘어가요 ▸</div>' +
          '</div>';
        document.body.appendChild(ov);
        ov.addEventListener('click', function (e) {
          try {
            var t = e && e.target;
            if (!t || !t.closest) return;
            if (t.closest('#m49StartBtn')) { e.preventDefault(); m49StartNext(); return; }
            if (t.closest('#m49SkipBtn')) { e.preventDefault(); m49OpeningFinish('skip'); return; }
            m49OpeningTap();
          } catch (ex) {}
        });
      } catch (e) {}
    }

    /* M6.0.1 — 오프닝 3컷 고정 훅: 신규 호텔 첫 진입에 한해 m601 이 3컷 대사를 제공한다(다시 보기는 기존 대본 유지) */
    function m49OpeningLines() {
      try {
        if (typeof window !== 'undefined' && window.__HA_M601__ && typeof window.__HA_M601__.openingLines === 'function') {
          var L = window.__HA_M601__.openingLines();
          if (L && L.length === 3) return L;
        }
      } catch (e0) {}
      return M49_LINES;
    }
    function m49SetOpenMood(mood) {
      try {
        var p = document.getElementById('m49OpenPortrait');
        if (p) p.innerHTML = m49PortraitSvg(mood);
      } catch (e) {}
    }
    function m49OpenLineDone(idx) {
      try {
        for (var i = 0; i < 3; i++) {
          var le = document.getElementById('m49Line' + i);
          /* M6.0.2 — 현재 컷 대사만 표시(이전 컷 대사 중복 노출 0) */
          if (le) le.className = (i === idx) ? 'm49-line is-on is-cur' : 'm49-line';
          var dt = document.getElementById('m49Dot' + i);
          if (dt) dt.className = (i <= idx) ? 'on' : '';
        }
        var btn = document.getElementById('m49StartBtn');
        if (btn) btn.textContent = (idx < 2) ? '✦ 다음 대사 보기 ▸' : '✨ 좋아요, 시작해요!';
        var hint = document.getElementById('m49TapHint');
        if (hint) hint.textContent = (idx < 2) ? '버튼 또는 화면을 누르면 다음 대사로 넘어가요 ▸' : '준비됐어요! [좋아요, 시작해요!]를 눌러 주세요';
        /* M6.1 — 컷 3에서는 건너뛰기 제거 */
        var sk = document.getElementById('m49SkipBtn');
        if (sk) { sk.hidden = (idx >= 2); if (idx >= 2) sk.setAttribute('aria-hidden', 'true'); else sk.removeAttribute('aria-hidden'); }
      } catch (e) {}
    }
    function m49TypeLine(idx) {
      try {
        var full = m49OpeningLines()[idx] || '';
        try { if (typeof window !== 'undefined' && window.__HA_M601__ && typeof window.__HA_M601__.onOpeningCut === 'function') window.__HA_M601__.onOpeningCut(idx); } catch (eOC) {}
        var el = document.getElementById('m49Line' + idx);
        if (!el) return;
        m49Open.line = idx; m49Open.typing = true;
        for (var j = 0; j < 3; j++) {
          var lj = document.getElementById('m49Line' + j);
          if (lj && j !== idx) lj.className = 'm49-line';
          var dj = document.getElementById('m49Dot' + j);
          if (dj) dj.className = (j <= idx) ? 'on' : '';
        }
        var btnEarly = document.getElementById('m49StartBtn');
        if (btnEarly) btnEarly.textContent = (idx < 2) ? '✦ 다음 대사 보기 ▸' : '✨ 좋아요, 시작해요!';
        var skE = document.getElementById('m49SkipBtn');
        if (skE) { skE.hidden = (idx >= 2); if (idx >= 2) skE.setAttribute('aria-hidden', 'true'); else skE.removeAttribute('aria-hidden'); }
        el.className = 'm49-line is-on is-cur is-typing';
        el.textContent = '';
        var t0 = Date.now();
        var msPer = 16;
        var step = function () {
          try {
            if (!m49Open.open || m49Open.line !== idx) return;
            var n = Math.floor((Date.now() - t0) / msPer);
            if (n < 1) n = 1;
            if (n >= full.length) {
              el.textContent = full;
              m49Open.typing = false; m49Open.timer = null;
              m49OpenLineDone(idx);
              return;
            }
            el.textContent = full.slice(0, n);
            m49Open.timer = setTimeout(step, 24);
          } catch (e2) {}
        };
        m49Open.timer = setTimeout(step, 30);
      } catch (e) {}
    }
    function m49OpeningTap() {
      if (!m49Open.open) return false;
      try {
        if (m49Open.typing) {
          try { if (m49Open.timer) { clearTimeout(m49Open.timer); m49Open.timer = null; } } catch (e0) {}
          var idx = m49Open.line;
          var el = document.getElementById('m49Line' + idx);
          if (el) { el.textContent = m49OpeningLines()[idx] || ''; el.className = 'm49-line is-on is-cur'; }
          m49Open.typing = false;
          m49OpenLineDone(idx);
          return 'complete';
        }
        if (m49Open.shown < 3) {
          m49Open.shown++;
          var ni = m49Open.shown - 1;
          m49SetOpenMood(M49_LINE_MOODS[ni]);
          m49TypeLine(ni);
          return 'next';
        }
      } catch (e) {}
      return 'done';
    }
    /* M6.0.2 — 첫 버튼도 컷 1→2→3 연속 감상: 마지막 컷 전에는 다음 컷으로(건너뛰기는 별도) */
    function m49StartNext() {
      try {
        if (!m49Open.open) return false;
        if (m49Open.shown < 3) return m49OpeningTap();
        return m49OpeningFinish('start');
      } catch (e) { return false; }
    }
    function m49OpeningState() {
      return {
        visible: !!m49Open.open, mode: m49Open.mode || null, shown: m49Open.shown || 0, line: m49Open.line || 0,
        typing: !!m49Open.typing, total: 3, complete: !!(m49Open.open && m49Open.shown === 3 && !m49Open.typing),
        lines: m49OpeningLines().slice(), opened: !!m49State().opened
      };
    }
    function m49ShowOpening(opts) {
      try {
        opts = opts || {};
        m49BuildOpeningDom();
        var ov = document.getElementById('m49Opening');
        if (!ov) return false;
        if (m49Open.timer) { try { clearTimeout(m49Open.timer); } catch (e0) {} m49Open.timer = null; }
        m49Open.open = true; m49Open.mode = opts.mode || 'new';
        m49Open.onDone = (typeof opts.onDone === 'function') ? opts.onDone : null;
        m49Open.shown = 1; m49Open.line = 0; m49Open.typing = false;
        for (var i = 0; i < 3; i++) {
          var le = document.getElementById('m49Line' + i);
          if (le) { le.textContent = ''; le.className = 'm49-line'; }
          var dt = document.getElementById('m49Dot' + i);
          if (dt) dt.className = (i === 0) ? 'on' : '';
        }
        m49SetOpenMood(M49_LINE_MOODS[0]);
        ov.hidden = false;
        var btn0 = document.getElementById('m49StartBtn');
        if (btn0) btn0.textContent = '✦ 다음 대사 보기 ▸';
        var sk0 = document.getElementById('m49SkipBtn'); if (sk0) { sk0.hidden = false; sk0.removeAttribute('aria-hidden'); }
        var hint0 = document.getElementById('m49TapHint');
        if (hint0) hint0.textContent = '버튼 또는 화면을 누르면 다음 대사로 넘어가요 ▸';
        m49TypeLine(0);
        try { AudioFX.play('ding'); } catch (e1) {}
        return true;
      } catch (e) { return false; }
    }
    function m49OpeningFinish(result) {
      if (!m49Open.open) return false;
      var cb = m49Open.onDone, mode = m49Open.mode;
      try { if (m49Open.timer) clearTimeout(m49Open.timer); } catch (e0) {}
      m49Open.timer = null;
      m49Open.open = false; m49Open.typing = false; m49Open.onDone = null;
      try { var ov = document.getElementById('m49Opening'); if (ov) ov.hidden = true; } catch (e1) {}
      try {
        var st = m49State();
        st.opened = true;
        if (!st.openedAt) st.openedAt = Date.now();
        st.openedCount = (st.openedCount || 0) + 1;
        st.lastResult = result;
        if (result === 'skip') st.skippedOpen = true;
        try { if (typeof saveState === 'function') saveState(true); } catch (e2) {}
      } catch (e3) {}
      try { if (result === 'start') AudioFX.play('tap'); } catch (e4) {}
      try { if (typeof window !== 'undefined' && window.__HA_M601__ && typeof window.__HA_M601__.onOpeningFinish === 'function') window.__HA_M601__.onOpeningFinish(result, mode); } catch (eO6) {}
      try { if (typeof cb === 'function') cb(result, mode); } catch (e5) {}
      try { if (window.__HA_M46__ && __HA_M46__.guide && __HA_M46__.guide.refresh) __HA_M46__.guide.refresh(); } catch (e6) {}
      return true;
    }

    /* ---------------- 4) 운영 탭 [🌸 스토리 튜토리얼 다시 보기] ---------------- */
    function m49ReplayFromOps() {
      try {
        try { if (window.__HA_M34__ && __HA_M34__.isIntroOpen && __HA_M34__.isIntroOpen()) __HA_M34__.enterGame(); } catch (e0) {}
        return m49ShowOpening({ mode: 'replay', onDone: function () {
          try {
            var active = !!(typeof G !== 'undefined' && G && G.startMode === 'goshiwon' && !G.tutDone);
            if (active) {
              if (window.__HA_M46__ && __HA_M46__.resetTutorial) __HA_M46__.resetTutorial();
              try { showToast('🌸 스토리 튜토리얼을 다시 시작했어요!'); } catch (e1) {}
            } else if (window.__HA_M46__ && __HA_M46__.guide && __HA_M46__.guide.replay) {
              __HA_M46__.guide.replay();
            }
          } catch (e2) {}
        } });
      } catch (e) { return false; }
    }

    /* ---------------- 5) 가이드 말풍선 연동 (에피소드 3단 리듬) ---------------- */
    function m49TipFor(model) {
      if (!model || model.mode !== 'tutorial') return '';
      var sel = model.targetSel || '';
      var k = model.key;
      if (k === 'welcome') {
        if (sel === '.spd-btn[data-spd="2"]') return '💡 [2x]를 누르면 손님이 더 빨리 와요!';
        if (sel === '.spd-btn[data-spd="3"]') return '💡 [3x]로 조금 더 빨리 볼까요?';
        return '💡 첫 손님이 로비로 오고 있어요.';
      }
      if (k === 'room') {
        if (sel === '#m43BuildBtn') return '👉 [✅ 확정]를 누르면 객실 완성! 다른 빈 칸을 탭하면 자리를 옮겨요.';
        if (sel === '#m40Easy [data-m40="room"]') return '👉 [＋ 방 붙이기]를 누르면 객실 3×3이 한 번에 지어져요.';
        if (sel === '#toolStrip [data-m43preset="room1"]') return '👉 [객실 1★ 세트] 카드를 눌러요.';
        if (sel === '.mode-btn[data-mode="zone"]') return '👉 [구역] 탭에서 객실 세트를 골라요.';
        return '👉 아래 [객실 세트 놓기]를 눌러요.';
      }
      if (k === 'corridor') {
        if (sel === '#m40Easy [data-m40="cor"]') return '👉 [＋ 복도 확장]으로 복도를 5칸 늘려요.';
        return '👉 [🚪 복도 확장]을 눌러요.';
      }
      if (k === 'restaurant') {
        if (sel === '#modalBody [data-m40zone="restaurant"]') return '👉 [🍽️ 레스토랑]의 [🛠️ 짓기]를 눌러요.';
        if (sel === '#m43BuildBtn') return '👉 [✅ 확정]로 식당 완성! [↻ 회전]도 돼요.';
        if (sel === '#m40Easy [data-m40="fac"]') return '👉 [✨ 새 시설]을 눌러 레스토랑을 골라요.';
        if (sel === '#toolStrip [data-m43preset="restaurant"]') return '👉 [레스토랑 세트] 카드를 눌러요.';
        if (sel === '.mode-btn[data-mode="zone"]') return '👉 [구역] 탭에서 식당 세트를 골라요.';
        return '👉 아래 [🍽️ 식당 세트 놓기]를 눌러요.';
      }
      if (k === 'upgrade') {
        if (sel === '#m40Easy [data-m40="up"]') return '👉 [⬆ 객실 업그레이드]를 누르면 원목 침대로 변해요.';
        return '👉 [⬆️ 업그레이드]를 눌러요.';
      }
      return '';
    }

    var M49_OBS_ORDER = { welcome: 1, room: 2, corridor: 3, restaurant: 4, upgrade: 5, done: 6 };
    var m49LastObsKey = null;
    function m49ObserveModel(model) {
      var k = null;
      if (model && model.mode === 'tutorial') k = model.key;
      else if (model && model.mode === 'celebrate') k = 'done';
      if (k === m49LastObsKey) return;
      var prev = m49LastObsKey;
      m49LastObsKey = k;
      if (!prev || !k) return;
      var a = M49_OBS_ORDER[prev], b = M49_OBS_ORDER[k];
      if (!a || !b || b <= a) return;
      if (a >= 1 && a <= 4) m49ShowReaction(a);
      else if (a === 5 && k === 'done') m49RecordFinale();
    }
    function m49CopyModel(m) {
      var o = {};
      for (var k in m) if (Object.prototype.hasOwnProperty.call(m, k)) o[k] = m[k];
      return o;
    }
    function m49DecorateModel(model) {
      try { m49ObserveModel(model); } catch (e0) {}
      if (!model) return model;
      var m = model;
      if (m.mode === 'celebrate') {
        var s5 = M49_STORY[5];
        var out = m49CopyModel(m);
        out.head = '🎉 1층 완성!';
        out.text = s5.reaction + '\n' + s5.cheer;
        out.tip = '';
        out.mood = 'celebrate';
        out.finale = true;
        out.selfActLabel = '🎉 확인';
        return out;
      }
      if (m.mode === 'replay') {
        var n = Math.max(1, Math.min(5, Number(m.step) || 1));
        var sr = M49_STORY[n];
        var o2 = m49CopyModel(m);
        o2.text = sr.start[0];
        o2.tip = '';
        o2.mood = sr.mood;
        return o2;
      }
      if (m.mode === 'tutorial') {
        var n3 = Math.max(1, Math.min(5, Number(m.step) || 1));
        var s3 = M49_STORY[n3];
        var o3 = m49CopyModel(m);
        o3.text = s3.start.join('\n');
        o3.tip = m49TipFor(m);
        o3.mood = s3.mood;
        return o3;
      }
      return m;
    }
    function m49ApplyBubble(model, bubble) {
      try {
        if (!bubble || !model) return;
        var ava = document.getElementById('m46Ava');
        if (ava) ava.innerHTML = m49PortraitSvg(model.mood || 'welcome');
        var role = document.getElementById('m46Role');
        if (role) role.textContent = '몽실 지배인';
        var tip = document.getElementById('m49Tip');
        if (tip) {
          if (model.tip) { tip.hidden = false; tip.textContent = model.tip; }
          else { tip.hidden = true; tip.textContent = ''; }
        }
        var isFinale = !!model.finale;
        if (bubble.classList) {
          if (isFinale) bubble.classList.add('m49-finale');
          else bubble.classList.remove('m49-finale');
        }
        var fold = document.getElementById('m46FoldBtn'), skip = document.getElementById('m46SkipBtn');
        if (fold) fold.hidden = isFinale;
        if (skip) skip.hidden = isFinale;
        var conf = document.getElementById('m49Confetti');
        if (isFinale) {
          if (!conf) {
            conf = document.createElement('div');
            conf.id = 'm49Confetti'; conf.className = 'm49-confetti'; conf.setAttribute('aria-hidden', 'true');
            var cols = ['#F2C14E', '#F4B8A8', '#CFE4D6', '#FFD873', '#F7A8B8', '#A8D5BA'];
            var html = '';
            for (var i = 0; i < 14; i++) {
              html += '<i style="left:' + Math.round(4 + ((i * 6.8) % 90)) + '%;background:' + cols[i % cols.length] + ';animation-delay:' + ((i % 7) * 0.22) + 's;animation-duration:' + (1.9 + (i % 4) * 0.35) + 's"></i>';
            }
            conf.innerHTML = html;
            bubble.insertBefore(conf, bubble.firstChild);
          }
          conf.hidden = false;
        } else if (conf) {
          conf.hidden = true;
        }
      } catch (e) {}
    }
    function m49AfterApply(model, bubble) {
      try {
        var isFinale = !!(model && model.finale);
        var ring = document.getElementById('m46Ring'), here = document.getElementById('m46Here');
        if (isFinale) {
          if (ring) ring.hidden = true;
          if (here) here.hidden = true;
          return;
        }
        if (!bubble || bubble.hidden) return;
        if (model && model.targetSel === '#m46ActBtn') return;
        var vh = window.innerHeight;
        var tryAvoid = function (el) {
          if (!el || el.hidden) return;
          var er = el.getBoundingClientRect();
          if (er.width < 2 || er.height < 2) return;
          var br = bubble.getBoundingClientRect();
          var ow = Math.min(br.right, er.right) - Math.max(br.left, er.left);
          var oh = Math.min(br.bottom, er.bottom) - Math.max(br.top, er.top);
          if (ow > 0.5 && oh > 0.5) {
            var topUp = Math.round(er.top - br.height - 3);
            var topDown = Math.round(er.bottom + 3);
            if (topUp >= 2) bubble.style.top = topUp + 'px';
            else if (topDown + br.height <= vh - 2) bubble.style.top = topDown + 'px';
          }
        };
        for (var pass = 0; pass < 2; pass++) {
          tryAvoid(here);
          tryAvoid(ring);
        }
      } catch (e) {}
    }
    function m49PlaceBubble(bubble) {
      try {
        if (!bubble || !bubble.classList || !bubble.classList.contains('m49-finale')) return;
        var bw = bubble.offsetWidth, bh = bubble.offsetHeight;
        var vw = window.innerWidth, vh = window.innerHeight;
        var top = Math.round((vh - bh) / 2 - 26);
        var floor = vh;
        try { var dock = document.querySelector('.dock'); if (dock) { var dr = dock.getBoundingClientRect(); if (dr && dr.height > 0) floor = dr.top; } } catch (e0) {}
        var ceil = 8;
        try { var tb = document.querySelector('.topbar'); if (tb) { var tr = tb.getBoundingClientRect(); if (tr && tr.height > 0) ceil = tr.bottom + 6; } } catch (e1) {}
        if (top + bh > floor - 6) top = floor - 6 - bh;
        if (top < ceil) top = ceil;
        bubble.style.left = Math.round(Math.max(6, (vw - bw) / 2)) + 'px';
        bubble.style.top = Math.round(Math.max(4, top)) + 'px';
      } catch (e) {}
    }

    /* ---------------- 6) 단계 완료 반응 (손님/직원/요리사 1줄 + 몽실 축하 1줄) ---------------- */
    function m49BuildReactionDom() {
      try {
        if (document.getElementById('m49Reaction')) return;
        var d = document.createElement('div');
        d.id = 'm49Reaction'; d.className = 'm49-react'; d.hidden = true;
        d.setAttribute('role', 'status');
        d.innerHTML =
          '<div class="m49-react-row m49-react-who">' +
            '<span class="m49-react-emoji" id="m49ReactEmoji">🛏️</span>' +
            '<span class="m49-react-lbl" id="m49ReactWho">손님</span>' +
            '<span class="m49-react-txt" id="m49ReactTxt"></span>' +
          '</div>' +
          '<div class="m49-react-row m49-react-cheer">' +
            '<span class="m49-react-ava" id="m49ReactAva">' + m49PortraitSvg('celebrate') + '</span>' +
            '<span class="m49-react-lbl">몽실</span>' +
            '<span class="m49-react-txt" id="m49ReactCheer"></span>' +
          '</div>';
        document.body.appendChild(d);
      } catch (e) {}
    }
    function m49PositionReaction() {
      try {
        var el = document.getElementById('m49Reaction'); if (!el) return;
        var top = 84;
        var tb = document.querySelector('.topbar');
        if (tb) { var r = tb.getBoundingClientRect(); if (r && r.height > 0) top = Math.round(r.bottom + 6); }
        el.style.top = Math.max(4, top) + 'px';
      } catch (e) {}
    }
    function m49ShowReaction(step) {
      var st = M49_STORY[step];
      if (!st) return false;
      var rec = { step: step, emoji: st.emoji, who: st.who, reaction: st.reaction, cheer: st.cheer, at: Date.now() };
      m49Reactions.push(rec); if (m49Reactions.length > 20) m49Reactions.shift();
      m49LastReaction = rec;
      try {
        m49BuildReactionDom();
        var el = document.getElementById('m49Reaction');
        var em = document.getElementById('m49ReactEmoji'); if (em) em.textContent = st.emoji;
        var wh = document.getElementById('m49ReactWho'); if (wh) wh.textContent = st.who;
        var tx = document.getElementById('m49ReactTxt'); if (tx) tx.textContent = st.reaction;
        var ch = document.getElementById('m49ReactCheer'); if (ch) ch.textContent = st.cheer;
        var av = document.getElementById('m49ReactAva'); if (av) av.innerHTML = m49PortraitSvg('celebrate');
        m49PositionReaction();
        el.hidden = false;
        el.classList.remove('m49-react-pop');
        try { void el.offsetWidth; } catch (e1) {}
        el.classList.add('m49-react-pop');
        if (m49ReactTimer) { try { clearTimeout(m49ReactTimer); } catch (e2) {} m49ReactTimer = null; }
        m49ReactTimer = setTimeout(function () {
          m49ReactTimer = null;
          try { var e3 = document.getElementById('m49Reaction'); if (e3) { e3.hidden = true; e3.classList.remove('m49-react-pop'); } } catch (e4) {}
        }, 4800);
      } catch (e) {}
      return true;
    }
    function m49RecordFinale() {
      var s5 = M49_STORY[5];
      var rec = { step: 5, emoji: s5.emoji, who: s5.who, reaction: s5.reaction, cheer: s5.cheer, at: Date.now(), finale: true };
      m49Reactions.push(rec); if (m49Reactions.length > 20) m49Reactions.shift();
      m49LastReaction = rec;
    }

    /* ---------------- 7) 새 호텔 시작 감지 (기존 저장 호텔 로드는 자동 팝업 없음) ---------------- */
    function m49Poll() {
      if (m49Open.open) return;
      if (!m49PendingNew) return;
      if (typeof G === 'undefined' || !G) return;
      if (G.startMode !== 'goshiwon' || G.tutDone) { m49PendingNew = false; return; }
      try {
        var intro = document.getElementById('m34Intro');
        if (intro && !intro.hidden) return;
      } catch (e0) {}
      try { if (window.__HA_M34__ && __HA_M34__.isIntroOpen && __HA_M34__.isIntroOpen()) return; } catch (e1) {}
      var st = m49State();
      if (st.opened) { m49PendingNew = false; return; }
      m49PendingNew = false;
      m49ShowOpening({ mode: 'new' });
    }

    /* ---------------- 8) 훅 연결 ---------------- */
    (function m49InstallHooks() {
      try {
        if (typeof newGoshiwonGame === 'function') {
          var prevNewG = newGoshiwonGame;
          newGoshiwonGame = function () {
            var r = prevNewG.apply(this, arguments);
            try { m49PendingNew = true; } catch (e0) {}
            return r;
          };
        }
      } catch (eN) {}
      try {
        if (typeof snapshot === 'function') {
          var prevSnap = snapshot;
          snapshot = function () {
            var s = prevSnap();
            try { if (typeof G !== 'undefined' && G && s) s.m49 = G.m49 ? JSON.parse(JSON.stringify(G.m49)) : null; } catch (e0) {}
            return s;
          };
        }
      } catch (eS) {}
      try {
        if (typeof restoreSnap === 'function') {
          var prevRestore = restoreSnap;
          restoreSnap = function (snap) {
            var ok = prevRestore(snap);
            if (ok) { try { G.m49 = (snap && snap.m49 && typeof snap.m49 === 'object') ? snap.m49 : {}; } catch (e1) {} }
            return ok;
          };
        }
      } catch (eR) {}
      try {
        document.addEventListener('click', function (e) {
          var tg = e && e.target;
          if (!tg || !tg.closest) return;
          try {
            if (tg.closest('.tool-card[data-tool="ops:m49replay"]')) {
              e.preventDefault(); e.stopPropagation();
              m49ReplayFromOps();
            }
          } catch (ex) {}
        }, true);
      } catch (eC) {}
    })();

    /* ---------------- 9) 부트 · rAF 폴 · API ---------------- */
    (function m49BootInit() {
      try { m49BuildOpeningDom(); } catch (e0) {}
      try { m49BuildReactionDom(); } catch (e1) {}
    })();
    try {
      if (typeof requestAnimationFrame === 'function') {
        var m49Loop = function () {
          try { m49Poll(); } catch (e0) {}
          try { requestAnimationFrame(m49Loop); } catch (e1) {}
        };
        requestAnimationFrame(m49Loop);
      }
    } catch (eRAF) {}

    try {
      window.__HA_M49__ = {
        build: 'M6.1.1',
        lines: function () { return M49_LINES.slice(); },
        moods: function () { return M49_LINE_MOODS.slice(); },
        story: function () { return JSON.parse(JSON.stringify(M49_STORY)); },
        openingState: m49OpeningState,
        openingTap: m49OpeningTap,
        openingStart: function () { return m49OpeningFinish('start'); },
        openingSkip: function () { return m49OpeningFinish('skip'); },
        replay: m49ReplayFromOps,
        openReplay: function () { return m49ShowOpening({ mode: 'replay' }); },
        suppressPending: function () {
          m49PendingNew = false;
          try { var st = m49State(); st.opened = true; } catch (e) {}
          if (m49Open.open) m49OpeningFinish('skip');
          return true;
        },
        state: function () { return JSON.parse(JSON.stringify(m49State())); },
        reactions: function () { return JSON.parse(JSON.stringify(m49Reactions)); },
        lastReaction: function () { return m49LastReaction ? JSON.parse(JSON.stringify(m49LastReaction)) : null; },
        clearReactions: function () { m49Reactions.length = 0; m49LastReaction = null; return true; },
        clearReactionDom: function () {
          try { var el = document.getElementById('m49Reaction'); if (el) { el.hidden = true; el.classList.remove('m49-react-pop'); } } catch (e) {}
          if (m49ReactTimer) { try { clearTimeout(m49ReactTimer); } catch (e2) {} m49ReactTimer = null; }
          return true;
        },
        portraitSvg: m49PortraitSvg,
        decorateModel: m49DecorateModel,
        applyBubble: m49ApplyBubble,
        afterApply: m49AfterApply,
        placeBubble: m49PlaceBubble,
        showReaction: m49ShowReaction,
        resetGuideObserver: function () { m49LastObsKey = null; return true; },
        pending: function () { return !!m49PendingNew; }
      };
      try { if (window.__HA_M46__) window.__HA_M46__.copyVersion = 'M6.1.1'; } catch (eV) {}
    } catch (eAPI) {}
  })();
