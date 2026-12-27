
  // 첫 사용자 제스처에서 오디오 언락 (브라우저 정책)
  (function () {
    const unlock = function () { try { AudioFX.unlock(); } catch (e) {} };
    try {
      if (typeof document !== 'undefined' && document.addEventListener) {
        document.addEventListener('pointerdown', unlock, true);
        document.addEventListener('touchstart', unlock, true);
      }
    } catch (e) {}
  })();

  /* ------------------------------------------------------------------
   * 11-H. 모달
   * ------------------------------------------------------------------ */
  function openModal(title, html, bind) {
    modalTitle.textContent = title;
    modalBody.innerHTML = html;
    modalBg.classList.add('show');
    if (bind) bind(modalBody);
    try { AudioFX.play('tap'); } catch (e) {}
  }
  function closeModal() { modalBg.classList.remove('show'); }
  document.getElementById('modalClose').addEventListener('click', closeModal);
  modalBg.addEventListener('click', function (e) { if (e.target === modalBg) closeModal(); });

  window.addEventListener('pagehide', function () { saveState(true); });
  document.addEventListener('visibilitychange', function () { if (document.visibilityState === 'hidden') saveState(true); });

  hookGoal = function (i) {
    const c = GOAL_COPY[i];
    const nextStage = cityStage();
    const unlocks = [];
    for (const t of ZONE_ORDER) if (ZONE_TYPES[t].unlockStage === nextStage) unlocks.push(ZONE_TYPES[t].emoji + ' ' + ZONE_TYPES[t].name + ' 구역');
    const nItems = CATALOG.filter(function (d) { return d.unlockStage === nextStage; }).length;
    if (nItems) unlocks.push('🛋️ 새 아이템 ' + nItems + '종 해금');
    if (nextStage === 5) unlocks.push('🏆 최종 단계 — 시그니처 아이템 해금');
    let html = '<div class="goal-card done"><div class="g-title">' + (i + 1) + '단계 ' + c.title + ' 달성!</div><div class="g-copy">“' + esc(c.done) + '”</div></div>';
    if (unlocks.length) html += '<div class="section-title">🔓 해금</div><div>' + unlocks.join('<br>') + '</div>';
    html += '<div class="section-title">다음 목표</div><div>' + (i + 1 < 5 ? GOAL_COPY[i + 1].title + ' — ' + esc(GOAL_COPY[i + 1].cond) : '모든 목표 달성!') + '</div><div class="g-copy">“' + esc(c.next) + '”</div>';
    html += '<div style="margin-top:10px;text-align:right"><button class="primary-btn" id="goalOkBtn">확인</button></div>';
    openModal('🎉 목표 달성!', html, function (body) {
      const b = body.querySelector('#goalOkBtn');
      if (b) b.addEventListener('click', closeModal);
    });
    try { AudioFX.play('goal'); } catch (e) {}
    burst('star', (G.entry.x + 0.5) * TILE, (G.entry.y - 0.6) * TILE);
    renderStrip();
    updateGuidePill();
  };

  /* ------------------------------------------------------------------
   * 11-I. HUD
   * ------------------------------------------------------------------ */
  function timeStr() {
    const frac = (G.gameTime % DAY_SECONDS) / DAY_SECONDS;
    const hh = Math.floor(frac * 24), mm = Math.floor((frac * 24 - hh) * 60);
    return (hh < 10 ? '0' : '') + hh + ':' + (mm < 10 ? '0' : '') + mm;
  }
  function updateHud() {
    document.getElementById('dayPill').textContent = '📅 ' + G.day + '일차 ' + timeStr();
    document.getElementById('moneyPill').textContent = '💰 ' + Math.floor(G.cash).toLocaleString();
    document.getElementById('starPill').innerHTML = '⭐ ' + repStars().toFixed(1) + ' <small>(' + G.stats.reviewsTotal + ')</small>';
    const beds = G.instances.filter(function (i) { return ITEM_BY_ID[i.itemId].zoneTags.indexOf('bed') !== -1; }).length;
    document.getElementById('guestPill').textContent = '🧳 ' + G.guests.length + '/' + beds;
    const gi = G.goals.completed < 4 ? G.goals.completed : 4;
    document.getElementById('goalChip').innerHTML = '<b>' + cityStage() + '단계</b> ' + GOAL_COPY[gi].title + (G.goals.completed >= 5 ? ' 🏆' : '');
    const alerts = [];
    const inv = G.zones.filter(function (z) { return z.status !== 'valid'; }).length;
    const blocked = G.jobs.filter(function (j) { return j.state === 'blocked'; }).length;
    const broken = G.instances.filter(function (i) { return i.state === 'broken'; }).length;
    const dirty = G.instances.filter(function (i) { return i.state === 'dirty'; }).length;
    if (inv) alerts.push({ msg: '⚠ 미완성 구역 ' + inv + '개', warn: true });
    if (blocked) alerts.push({ msg: '🚫 막힌 작업 ' + blocked + '개', warn: true });
    if (broken) alerts.push({ msg: '🔧 고장 ' + broken + '개' + (staffCount('repair') ? '' : ' · 수리공 없음'), warn: true });
    if (dirty) alerts.push({ msg: '🧹 청소 대기 ' + dirty + '개', warn: false });
    document.getElementById('alertStrip').innerHTML = alerts.slice(0, 4).map(function (a) { return '<div class="alert-badge' + (a.warn ? ' warn' : '') + '">' + esc(a.msg) + '</div>'; }).join('');
    updateGuidePill();
    if (inspectorOpen) updateInspector();
  }

  /* ------------------------------------------------------------------
   * 11-J. 점검 패널
   * ------------------------------------------------------------------ */
  function stateLabel(s) {
    return { pending_build: '공사 대기', building: '공사 중', ready: '완성', in_use: '사용 중', dirty: '청소 필요', broken: '수리 필요' }[s] || s;
  }
  function updateInspector() {
    const parts = [];
    const inv = G.zones.filter(function (z) { return z.status !== 'valid'; });
    const blocked = G.jobs.filter(function (j) { return j.state === 'blocked'; });
    const building = G.instances.filter(function (i) { return i.state === 'pending_build' || i.state === 'building'; });
    const broken = G.instances.filter(function (i) { return i.state === 'broken'; });
    const dirty = G.instances.filter(function (i) { return i.state === 'dirty'; });
    parts.push('<div class="ip-sec"><h4>점검</h4>');
    if (!inv.length && !blocked.length && !broken.length && !dirty.length && !building.length) parts.push('<div class="ip-ok">✅ 구역·작업·가구 모두 정상</div>');
    if (inv.length) parts.push('<div class="ip-warn">⚠ 미완성 구역 ' + inv.length + '개</div>' + inv.slice(0, 6).map(function (z) { return '<div>· ' + esc(z.name) + ' — ' + z.reasonCodes.map(function (r) { return REASON_LABEL[r]; }).join(', ') + '</div>'; }).join(''));
    if (building.length) parts.push('<div>🚧 공사 중 ' + building.length + '개</div>');
    if (blocked.length) parts.push('<div class="ip-warn">🚫 BLOCKED 작업 ' + blocked.length + '개 (길·문이 열리면 자동 재개)</div>');
    if (dirty.length) parts.push('<div>🧹 청소 대기 ' + dirty.length + '개</div>');
    if (broken.length) parts.push('<div class="ip-warn">🔧 고장 ' + broken.length + '개' + (staffCount('repair') === 0 ? ' (수리공 없음)' : '') + '</div>');
    parts.push('</div>');

    if (selected) {
      parts.push('<div class="ip-sec"><h4>선택 정보</h4>');
      if (selected.kind === 'zone') {
        const z = zoneById(selected.id);
        if (z) {
          const zt = ZONE_TYPES[z.type];
          parts.push('<div><b>' + zt.emoji + ' ' + esc(z.name) + '</b> · ' + z.area + '칸 · ' + (z.status === 'valid' ? '<span class="ip-ok">유효</span>' : '<span class="ip-warn">무효: ' + z.reasonCodes.map(function (r) { return REASON_LABEL[r]; }).join(', ') + '</span>') + '</div>');
          if (z.type === 'room') {
            parts.push('<div>등급: ' + '★'.repeat(z.grade) + ' (침대 ' + (z.bestBedTier || 0) + '★ · 면적 ' + (z.areaTier || 1) + '★ · 편의 ' + (z.amenityTier || 1) + '★)</div>');
            parts.push('<div>숙박료: <b>' + roomRate(z) + '원</b> · 편의 태그 ' + z.amenityTags.length + '종 · 컨디션 ' + z.comfort + '</div>');
          } else {
            parts.push('<div>구역 등급 ' + z.grade + '★ · 필수: ' + (zt.requiredTags.length ? zt.requiredTags.join(', ') : '없음') + '</div>');
          }
          parts.push('<div class="bar-row">청결 <div class="bar-track"><div class="bar-fill" style="width:' + Math.round(z.clean) + '%"></div></div> ' + Math.round(z.clean) + '</div>');
          parts.push('<button class="sub-btn" id="ipEraseZone" style="margin-top:6px" data-zone="' + z.id + '">이 구역 지우기</button>');
        }
      } else if (selected.kind === 'inst') {
        const inst = instByUid(selected.id);
        if (inst) {
          const d = ITEM_BY_ID[inst.itemId];
          parts.push('<div><b>' + d.emoji + ' ' + esc(d.name) + '</b> · ' + d.tier + '★</div>');
          parts.push('<div>상태: <b>' + stateLabel(inst.state) + '</b> · 크기 ' + d.footprint.length + '칸 · ' + (d.placement === 'floor' ? '바닥' : d.placement === 'wall' ? '벽' : '천장') + '</div>');
          parts.push('<div>구매가 ' + d.price.toLocaleString() + '원 · 유지 ' + d.maint + '/일 · 전력 ' + d.power + '</div>');
          parts.push('<div>컨디션 ' + d.comfort + ' · 수용 ' + d.capacity + '명 · ' + d.description + '</div>');
          if (inst.paidTxId) parts.push('<div><small>결제 1회 기록: ' + esc(inst.paidTxId) + '</small></div>');
        }
      } else if (selected.kind === 'guest') {
        const g = G.guests.find(function (x) { return x.id === selected.id; });
        if (g) {
          parts.push('<div><b>' + esc(g.kind.code + ' ' + g.kind.name) + '</b> · ' + esc(g.kind.label) + '</div>');
          parts.push('<div>' + esc(g.kind.ar.note) + '</div>');
          parts.push('<div>상태: <b>' + esc(g.bubble || g.state) + '</b> · 지불 누계 ' + Math.round(g.paid) + '원</div>');
          parts.push('<div class="bar-row">만족도 <div class="bar-track"><div class="bar-fill" style="width:' + Math.round(g.satisfaction) + '%"></div></div> ' + Math.round(g.satisfaction) + '</div>');
          parts.push('<div>대기 ' + g.waitSec.toFixed(1) + '초 / 인내심 ' + g.patience.toFixed(1) + '초</div>');
        }
      } else if (selected.kind === 'staff') {
        const s = staffById(selected.id);
        if (s) {
          const info = ROLE_INFO[s.role];
          parts.push('<div><b>' + info.emoji + ' ' + esc(s.name) + '</b> · ' + info.name + '</div>');
          parts.push('<div>숙련도 ' + s.skill + ' · 일당 ' + s.wagePerDay + '원 · ' + esc(s.profile.trait) + '</div>');
          parts.push('<div>유니폼: ' + UNIFORM_INFO[s.role] + '</div>');
          const j = s.jobId ? jobById(s.jobId) : null;
          parts.push('<div>상태: <b>' + (j ? stateLabel(j.kind === 'build' ? 'building' : 'ready') + ' (' + ({ build: '공사', clean: '청소', repair: '수리', serve: '서빙' }[j.kind]) + ')' : '대기 중') + '</b></div>');
          parts.push('<button class="sub-btn" id="ipFireStaff" style="margin-top:6px" data-staff="' + s.id + '">내보내기</button>');
        }
      }
      parts.push('</div>');
    }
    inspectBody.innerHTML = parts.join('');
    const ez = inspectBody.querySelector('#ipEraseZone');
    if (ez) ez.addEventListener('click', function () { eraseZone(ez.dataset.zone); selected = null; renderStrip(); updateHud(); });
    const fs = inspectBody.querySelector('#ipFireStaff');
    if (fs) fs.addEventListener('click', function () { fireStaff(fs.dataset.staff); selected = null; renderStrip(); updateHud(); });
  }

  /* ------------------------------------------------------------------
   * 11-K. 툴 스트립 · 모드
   * ------------------------------------------------------------------ */
  function fpSizeLabel(d) {
    const xs = d.footprint.map(function (c) { return c[0]; }), ys = d.footprint.map(function (c) { return c[1]; });
    return (Math.max.apply(null, xs) + 1) + '×' + (Math.max.apply(null, ys) + 1);
  }
  function cardHtml(id, emoji, name, cost, meta, cls) {
    return '<button class="tool-card ' + (cls || '') + '" data-tool="' + esc(id) + '">' +
      '<span class="tool-emoji">' + emoji + '</span>' +
      '<span class="tool-name">' + esc(name) + '</span>' +
      '<span class="tool-cost">' + esc(cost) + '</span>' +
      '<span class="tool-meta">' + esc(meta || '') + '</span></button>';
  }
  function renderFilterBar() {
    const bar = document.getElementById('filterBar');
    if (mode !== 'item') { bar.classList.add('hidden'); return; }
    bar.classList.remove('hidden');
    const cats = [['all', '전체']].concat(ZONE_CATS.map(function (c) { return [c, CAT_LABEL[c]]; }));
    bar.innerHTML = cats.map(function (c) { return '<button class="chip' + (itemFilter === c[0] ? ' active' : '') + '" data-filter="' + c[0] + '">' + c[1] + '</button>'; }).join('');
  }
  function renderStrip() {
    const strip = document.getElementById('toolStrip');
    renderFilterBar();
    let html = '';
    if (mode === 'build') {
      html = BUILD_TOOLS.map(function (t) {
        let cost = t.cost;
        if (t.id === 'autowall') cost = '구역 둘레 ' + (G.autoWall ? 'ON' : 'OFF');
        const active = tool === t.id && !panOverride;
        return cardHtml(t.id, t.emoji, t.name, cost, '', active ? 'active' : '');
      }).join('');
    } else if (mode === 'zone') {
      html = ZONE_ORDER.map(function (zt) {
        const z = ZONE_TYPES[zt];
        const locked = z.unlockStage > cityStage();
        return cardHtml('zone:' + zt, z.emoji, z.name, locked ? '🔒 ' + z.unlockStage + '단계 해금' : ('최소 ' + z.minCells + '칸'), locked ? '' : z.hint, tool === 'zone:' + zt && !panOverride ? 'active' : '');
      }).join('') + cardHtml('zoneerase', '🧽', '구역 지우기', '탭한 구역 삭제', '', tool === 'zoneerase' && !panOverride ? 'active' : '');
    } else if (mode === 'item') {
      const items = CATALOG.filter(function (d) { return itemFilter === 'all' || d.categoryId === itemFilter; });
      html = items.map(function (d) {
        const locked = d.unlockStage > cityStage();
        const meta = '★' + d.tier + ' · ' + fpSizeLabel(d) + ' · ' + (locked ? '🔒' : '') + d.unlockStage + '단계';
        return cardHtml('item:' + d.id, d.emoji, d.name, d.price.toLocaleString() + '원', meta, (tool === 'item:' + d.id ? 'active ' : '') + (locked ? 'locked' : ''));
      }).join('');
    } else if (mode === 'staff') {
      html = STAFF_ROLES.map(function (r) {
        const info = ROLE_INFO[r];
        const cnt = staffCount(r);
        const cost = hireCost(r);
        return cardHtml('hire:' + r, info.emoji, info.name + ' (' + cnt + '명)', cost.toLocaleString() + '원', '일당 ' + info.wage + '원~', '');
      }).join('');
    } else if (mode === 'ops') {
      html = [
        cardHtml('ops:daily', '📊', '일일 정산', '수입·지출 내역', ''),
        cardHtml('ops:reviews', '⭐', '리뷰', (G.stats.reviewsTotal || 0) + '개', ''),
        cardHtml('ops:goals', '🎯', '목표 5단계', '몽글시티', ''),
        cardHtml('ops:rep', '🧾', '평판 5요소', repStars().toFixed(1) + '★', ''),
        cardHtml('ops:stafflist', '👥', '직원 목록', staffCount('reception') + '+' + staffCount('cleaner') + '+' + staffCount('builder'), ''),
        cardHtml('ops:guide', '🧭', '가이드 필', guideEnabled ? 'ON' : 'OFF', ''),
        cardHtml('ops:save', '💾', '지금 저장', 'A/B 슬롯', ''),
        cardHtml('ops:reset', '🔄', '새 게임', '초기화', '')
      ].join('');
    }
    strip.innerHTML = html;
    const rotBtn = document.getElementById('rotBtn');
    if (tool.indexOf('item:') === 0) { rotBtn.classList.remove('hidden'); rotBtn.textContent = '🔄' + itemRot; }
    else rotBtn.classList.add('hidden');
    refreshPanBtn();
  }
  function setMode(m) {
    mode = m;
    panOverride = false;
    document.querySelectorAll('.mode-btn').forEach(function (b) { b.classList.toggle('active', b.dataset.mode === m); });
    if (m === 'build') tool = 'pan';
    else if (m === 'zone') {
      tool = 'zoneerase';
      for (const zt of ZONE_ORDER) if (ZONE_TYPES[zt].unlockStage <= cityStage()) { tool = 'zone:' + zt; break; }
    } else if (m === 'item') { tool = 'pan'; itemFilter = 'all'; }
    else tool = 'pan';
    dragStartTile = null; dragCurTile = null;
    camVX = 0; camVY = 0;
    renderStrip();
    showGestureTip(gestureTipForCurrent());
  }
  document.querySelectorAll('.mode-btn').forEach(function (btn) { btn.addEventListener('click', function () { setMode(btn.dataset.mode); }); });

  function handleToolClick(id) {
    if (id.indexOf('hire:') === 0) {
      const role = id.slice(5);
      hireStaff(role);
      renderStrip(); updateHud();
      return;
    }
    if (id.indexOf('ops:') === 0) {
      const op = id.slice(4);
      if (op === 'daily') openDailyModal();
      else if (op === 'reviews') openReviewsModal();
      else if (op === 'goals') openGoalsModal();
      else if (op === 'rep') openRepModal();
      else if (op === 'stafflist') openStaffListModal();
      else if (op === 'guide') {
        guideEnabled = !guideEnabled;
        try { storageSet(GUIDE_KEY, guideEnabled ? '1' : '0'); } catch (e) {}
        showToast(guideEnabled ? '🧭 가이드 필 ON' : '🧭 가이드 필 OFF');
        renderStrip(); updateGuidePill();
      }
      else if (op === 'save') { saveState(true); showToast('💾 저장했어요 (A/B 슬롯)'); }
      else if (op === 'reset') openResetModal();
      return;
    }
    if (id === 'autowall') { G.autoWall = !G.autoWall; showToast('자동벽 ' + (G.autoWall ? 'ON — 구역을 칠하면 둘레에 벽이 세워져요' : 'OFF')); renderStrip(); return; }
    if (id.indexOf('item:') === 0) {
      const d = ITEM_BY_ID[id.slice(5)];
      if (d && d.unlockStage > cityStage()) { showToast('🔒 ' + d.name + '은(는) ' + d.unlockStage + '단계에 해금됩니다'); AudioFX.play('error'); return; }
    }
    tool = id;
    panOverride = false;
    dragStartTile = null;
    try { AudioFX.play('tap'); } catch (e) {}
    renderStrip();
    showGestureTip(gestureTipForCurrent());
  }
  document.getElementById('toolStrip').addEventListener('click', function (e) {
    const btn = e.target.closest('.tool-card');
    if (!btn) return;
    handleToolClick(btn.dataset.tool);
  });
  document.getElementById('filterBar').addEventListener('click', function (e) {
    const c = e.target.closest('.chip');
    if (!c) return;
    itemFilter = c.dataset.filter;
    try { AudioFX.play('tap'); } catch (e2) {}
    renderStrip();
  });

  /* ------------------------------------------------------------------
   * 11-L. 모달들
   * ------------------------------------------------------------------ */
  function openExpandModal() {
    const cost = expandCost(G.expandCount);
    let html = '<p style="margin:0 0 8px;font-size:11.5px;color:var(--muted)">현재 부지 ' + G.cols + ' × ' + G.rows + ' · 누적 확장 ' + G.expandCount + '회 · 다음 확장 +6칸 = ' + cost.toLocaleString() + '원</p>';
    const dirs = [['east', '➡️', '동쪽 (+6칸)'], ['west', '⬅️', '서쪽 (+6칸)'], ['north', '⬆️', '북쪽 (+6칸)']];
    html += dirs.map(function (d) { return '<div class="list-row"><div class="grow"><strong>' + d[1] + ' ' + d[2] + '</strong><br><small>서·북 확장 시 가구·구역·입구가 함께 이동해요</small></div><button class="hire-btn" data-expand="' + d[0] + '"' + (G.cash < cost ? ' disabled' : '') + '>' + cost.toLocaleString() + '원</button></div>'; }).join('');
    openModal('🗺️ 부지 확장', html, function (body) {
      body.querySelectorAll('[data-expand]').forEach(function (b) {
        b.addEventListener('click', function () {
          expandLand(b.dataset.expand); updateHud(); renderStrip(); openExpandModal();
        });
      });
    });
  }
  function openDailyModal() {
    const r = G.lastReport;
    let html = '';
    if (!r) html += '<p style="margin:0 0 8px">아직 정산 전이에요. 첫 정산은 1일차 종료(' + DAY_SECONDS + '초 후)에 나뉩니다.</p>';
    else {
      const row = function (k, v, neg) { return '<div class="kv"><span>' + k + '</span><b' + (neg ? ' style="color:#a94438"' : '') + '>' + (neg ? '-' : '') + Math.abs(v).toLocaleString() + '원</b></div>'; };
      html += '<div class="section-title">' + r.day + '일차 손익 (수입원별)</div>';
      html += row('객실', r.rev.room || 0) + row('레스토랑', r.rev.restaurant || 0) + row('바', r.rev.bar || 0) + row('스파', r.rev.spa || 0) + row('헬스장', r.rev.gym || 0) + row('기타', r.rev.other || 0);
      html += '<div class="kv"><span><b>수입 합계</b></span><b style="color:#1f7a5f">' + r.revTotal.toLocaleString() + '원</b></div>';
      html += '<div class="section-title">지출</div>';
      html += row('인건비', r.wages, true) + row('유지비', r.maint, true) + row('전력', r.power, true);
      html += '<div class="kv"><span><b>지출 합계</b></span><b style="color:#a94438">-' + r.expTotal.toLocaleString() + '원</b></div>';
      html += '<div class="kv"><span><b>순이익</b></span><b style="color:' + (r.net >= 0 ? '#1f7a5f' : '#b23c3a') + '">' + r.net.toLocaleString() + '원</b></div>';
      html += '<div class="section-title">건설 투자 (별도 집계 · 손익에 중복 반영 안 함)</div>';
      html += '<div class="kv"><span>건설·확장·채용 지출 (주문 시 1회 차감)</span><b>' + (r.capex + r.recruit).toLocaleString() + '원</b></div>';
      html += '<div class="kv"><span>철거 환급</span><b>+' + r.refunds.toLocaleString() + '원</b></div>';
    }
    if (G.history.length > 1) {
      html += '<div class="section-title">최근 정산 기록</div>';
      html += G.history.slice().reverse().slice(1, 8).map(function (h) { return '<div class="kv"><span>' + h.day + '일차 · 수입 ' + h.revTotal.toLocaleString() + ' / 지출 ' + h.expTotal.toLocaleString() + '</span><b>' + h.net.toLocaleString() + '원</b></div>'; }).join('');
    }
    openModal('📊 일일 정산', html);
  }
  function openReviewsModal() {
    const list = G.reviews.slice().reverse().slice(0, 30);
    let html = '';
    if (!list.length) html = '<p>아직 리뷰가 없어요. 손님이 체크아웃하면 리뷰가 쌓입니다.</p>';
    else html = list.map(function (rv) {
      return '<div class="list-row rev-row" data-zone="' + esc(rv.zoneId || '') + '"><div class="grow"><strong>' + '★'.repeat(rv.stars) + ' ' + esc(rv.guest) + '</strong> <small>· ' + rv.day + '일차 · ' + esc(rv.zoneName) + '</small><br><small>' + esc(rv.text) + '</small><br><small>청결 ' + rv.factors.clean + ' · 대기 ' + rv.factors.wait + ' · 등급 ' + rv.factors.grade + ' · 친절 ' + rv.factors.kind + ' · 가격 ' + rv.factors.price + '</small></div><span style="font-size:10px;color:var(--muted)">→ 이동</span></div>';
    }).join('');
    openModal('⭐ 체크아웃 리뷰 (' + G.stats.reviewsTotal + ')', html, function (body) {
      body.querySelectorAll('.rev-row').forEach(function (rw) {
        rw.addEventListener('click', function () {
          const z = zoneById(rw.dataset.zone);
          if (z) { centerOnTile((z.x1 + z.x2) / 2, (z.y1 + z.y2) / 2); showToast('📍 ' + z.name + '(으)로 이동'); }
          closeModal();
        });
      });
    });
  }
  function openGoalsModal() {
    let html = '';
    for (let i = 0; i < 5; i++) {
      const done = i < G.goals.completed;
      const gp = goalProgress(i);
      const copy = GOAL_COPY[i];
      html += '<div class="goal-card ' + (done ? 'done' : '') + '"><div class="g-title">' + (i + 1) + '단계 ' + copy.title + (done ? ' <span class="met">✓ 달성</span>' : (i === G.goals.completed ? ' <span class="unmet">진행 중</span>' : ' <small>🔒</small>')) + '</div>';
      html += '<div class="g-cond"><b>조건</b> ' + esc(copy.cond) + '</div>';
      if (i <= G.goals.completed) html += '<div class="g-cond">' + gp.items.map(function (it) { return '<span class="' + (it.ok ? 'met' : 'unmet') + '">' + (it.ok ? '✓' : '○') + ' ' + esc(it.label) + ' ' + it.cur + '/' + it.need + '</span>'; }).join(' &nbsp; ') + '</div>';
      if (done) html += '<div class="g-copy">달성: “' + esc(copy.done) + '”<br>예고: “' + esc(copy.next) + '”</div>';
      html += '</div>';
    }
    openModal('🎯 몽글시티 목표 5단계', html);
  }
  function openRepModal() {
    const r = G.rep;
    const rows = [['청결', 'clean', '0.25'], ['대기시간', 'wait', '0.15'], ['시설등급', 'grade', '0.25'], ['직원친절', 'kind', '0.15'], ['가격만족', 'price', '0.20']];
    let html = '<div class="section-title">평판 ' + repStars().toFixed(2) + '★ · 체크아웃 리뷰 ' + G.stats.reviewsTotal + '개</div>';
    for (const row of rows) {
      html += '<div class="factor-row"><div class="ip-row"><span>' + row[0] + ' <small>(가중치 ' + row[2] + ')</small></span><b>' + Math.round(r[row[1]]) + '</b></div><div class="bar-track"><div class="bar-fill" style="width:' + Math.round(r[row[1]]) + '%"></div></div></div>';
    }
    html += '<p style="font-size:11px;color:var(--muted);margin-top:8px">평판은 체크아웃 리뷰로만 갱신됩니다. 리뷰를 누르면 해당 구역으로 이동해요.</p>';
    openModal('🧾 평판 5요소', html);
  }
  function openStaffListModal() {
    let html = '';
    if (!G.staff.length) html = '<p>직원이 없어요. [직원] 탭에서 고용하세요.</p>';
    else html = G.staff.map(function (s) { return '<div class="list-row"><div class="grow"><strong>' + ROLE_INFO[s.role].emoji + ' ' + esc(s.name) + '</strong> · ' + ROLE_INFO[s.role].name + '<br><small>숙련도 ' + s.skill + ' · 일당 ' + s.wagePerDay + '원 · ' + esc(s.profile.trait) + '</small></div><button class="sub-btn" data-fire="' + s.id + '">내보내기</button></div>'; }).join('');
    openModal('👥 직원 목록', html, function (body) {
      body.querySelectorAll('[data-fire]').forEach(function (b) { b.addEventListener('click', function () { fireStaff(b.dataset.fire); renderStrip(); openStaffListModal(); }); });
    });
  }
  function openResetModal() {
    openModal('🔄 새 게임', '<p>모든 건설·돈·손님 기록이 사라지고 시작 상태로 돌아갑니다.</p><div style="margin-top:10px;text-align:right;display:flex;gap:8px;justify-content:flex-end"><button class="sub-btn" id="resetNo">취소</button><button class="primary-btn" id="resetYes">초기화</button></div>', function (body) {
      body.querySelector('#resetNo').addEventListener('click', closeModal);
      body.querySelector('#resetYes').addEventListener('click', function () {
        newGame(); saveState(true); selected = null; centerCamera(); renderStrip(); updateHud(); closeModal(); showToast('새 게임을 시작했어요');
        doorAnim.clear(); particles.length = 0; emitT.clear();
      });
    });
  }

  /* ------------------------------------------------------------------
   * 11-M. HUD 버튼 · 줌 · 확장
   * ------------------------------------------------------------------ */
  document.getElementById('expandBtn').addEventListener('click', openExpandModal);
  document.getElementById('zoomInBtn').addEventListener('click', function () { zoomAt((viewport.clientWidth || 390) / 2, (viewport.clientHeight || 560) / 2, zoom + 0.14); });
  document.getElementById('zoomOutBtn').addEventListener('click', function () { zoomAt((viewport.clientWidth || 390) / 2, (viewport.clientHeight || 560) / 2, zoom - 0.14); });
  document.getElementById('centerBtn').addEventListener('click', function () { centerCamera(); showToast('⌖ 호텔로 이동'); });
  document.getElementById('inspectToggle').addEventListener('click', function () {
    inspectorOpen = !inspectorOpen;
    inspectPanel.classList.toggle('show', inspectorOpen);
    if (inspectorOpen) updateInspector();
    try { AudioFX.play('tap'); } catch (e) {}
  });
  document.getElementById('inspectClose').addEventListener('click', function () { inspectorOpen = false; inspectPanel.classList.remove('show'); });
  document.getElementById('rotBtn').addEventListener('click', function () { itemRot = (itemRot + 1) % 4; renderStrip(); });
  document.querySelectorAll('.spd-btn').forEach(function (btn) {
    btn.addEventListener('click', function () {
      document.querySelectorAll('.spd-btn').forEach(function (b) { b.classList.remove('active'); });
      btn.classList.add('active');
      speed = Number(btn.dataset.spd);
      try { AudioFX.play('tap'); } catch (e) {}
    });
  });
  const muteBtnEl = document.getElementById('muteBtn');
  if (muteBtnEl) muteBtnEl.addEventListener('click', function () {
    const m = AudioFX.toggle();
    refreshMuteBtn();
    showToast(m ? '🔇 소리 꺼짐' : '🔊 소리 켜짐');
    if (!m) AudioFX.play('tap');
  });
  const panBtnEl = document.getElementById('panModeBtn');
  if (panBtnEl) panBtnEl.addEventListener('click', function () {
    panOverride = !panOverride;
    if (panOverride) { camVX = 0; camVY = 0; showGestureTip('✋ 이동 모드 — 한 손가락으로 화면을 움직여요'); }
    else { tool = 'pan'; showGestureTip('✋ 선택 모드'); }
    renderStrip();
    try { AudioFX.play('tap'); } catch (e) {}
  });
  const guideGoEl = document.getElementById('guideGo');
  if (guideGoEl) guideGoEl.addEventListener('click', function () {
    if (G.goals.completed === 0) {
      const lz = G.zones.filter(function (z) { return z.type === 'lobby'; })[0];
      if (lz) { centerOnTile((lz.x1 + lz.x2) / 2, (lz.y1 + lz.y2) / 2); showToast('🛎️ 로비 프런트로 손님이 체크인하러 와요'); }
      else openGoalsModal();
    } else openGoalsModal();
    try { AudioFX.play('tap'); } catch (e) {}
  });
  const guideCloseEl = document.getElementById('guideClose');
  if (guideCloseEl) guideCloseEl.addEventListener('click', function () {
    guideEnabled = false;
    try { storageSet(GUIDE_KEY, '0'); } catch (e) {}
    updateGuidePill();
    showToast('🧭 가이드 필을 숨겼어요 (운영 탭에서 다시 켤 수 있어요)');
  });

  // 데스크톱 휠 줌 (터치 기기에서는 미사용)
  try {
    viewport.addEventListener('wheel', function (e) {
      e.preventDefault();
      const r = viewport.getBoundingClientRect();
      const sx = e.clientX - r.left, sy = e.clientY - r.top;
      zoomAt(sx, sy, zoom * (e.deltaY < 0 ? 1.1 : 0.9));
    }, { passive: false });
  } catch (e) {}
