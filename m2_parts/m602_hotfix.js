
  /* ==================================================================
   * M6.0.2 — 핫픽스 (GPT #474 P0/P1 + 뮤즈 #473 오프닝)
   *   ① 청결 <70 빈 객실 자동 청소 job 1개(중복 0·즉시 복구·1회 청소로 ≥70 회복)
   *      → clean≥70 && 점유 해제 && 청소 완료일 때만 READY/영업중
   *   ② 3★ 객실 침대 교체: 검사창 scrollTop 보존 + 하단 고정 교체 바(z-index/hit-test 안전)
   *      + 차액 환급 근거(유료 배분/카탈로그/차액) 명확 표시
   *   ③ 객실 상태 문구 분리: 청소 중 · 청결 부족(<70) · 고장 · 필수 가구 누락 · 예약 불가
   *      + 1팀 정책 정원 표기('정원 2명(1팀)') + 겨울 '첫눈 커플' 실제 2인 커플 전용(m601 패치)
   *   ④ 오프닝: 컷2 중복 줄 제거 · 첫 손님 '하늘' 얼굴 초상 · 카드 세로 빈 공간 축소 +
   *      안내 글자 대비 보강 · 첫 버튼으로 컷 1→2→3 연속 감상(건너뛰기 분리)
   * ================================================================== */
  var m602Win = (typeof window !== 'undefined');
  var m602Dom = m602Win && (typeof document !== 'undefined');
  var M602 = {
    stats: { autoCleanJobs: 0, cleanDone: 0, cleanBoost: 0, bedSwaps: 0, openingCuts: 0, barShows: 0 },
    barZone: null, barHiddenZone: null, lastBarHit: null, inspScroll: 0, lastSelKey: ''
  };

  function m602Num(n) { try { return Math.round(Number(n) || 0).toLocaleString(); } catch (e) { return String(Math.round(Number(n) || 0)); } }
  function m602Esc(v) { try { return (typeof esc === 'function') ? esc(v) : String(v == null ? '' : v); } catch (e) { return String(v == null ? '' : v); } }
  function m602InstById(uid) {
    try { var i = (typeof instByUid === 'function') ? instByUid(uid) : null; if (i) return i; for (var k = 0; k < G.instances.length; k++) if (G.instances[k] && G.instances[k].uid === uid) return G.instances[k]; } catch (e) {}
    return null;
  }
  function m602AllInstances() {
    try { if (typeof window !== 'undefined' && window.__HA_M61__ && __HA_M61__.ready && __HA_M61__.ready() && typeof __HA_M61__.allInstances === 'function') return __HA_M61__.allInstances(); } catch (e0) {}
    try { return (typeof G !== 'undefined' && G && G.instances) ? G.instances : []; } catch (e1) {}
    return [];
  }
  function m602ZoneBeds(z) {
    var out = [];
    try {
      if (!z || typeof G === 'undefined' || !G) return out;
      /* M6.1.1 — 전 층 인스턴스 + floorId 일치 (ctx 층과 무관하게 정확) */
      var zf = (typeof z.floorId === 'number') ? (z.floorId | 0) : 0;
      var list = m602AllInstances();
      for (var i = 0; i < list.length; i++) {
        var it = list[i]; if (!it) continue;
        if (typeof it.floorId === 'number' && (it.floorId | 0) !== zf) continue;
        if (it.x < z.x1 || it.x > z.x2 || it.y < z.y1 || it.y > z.y2) continue;
        var d = (typeof ITEM_BY_ID !== 'undefined') ? ITEM_BY_ID[it.itemId] : null;
        if (!d || !d.zoneTags || d.zoneTags.indexOf('bed') === -1) continue;
        out.push(it);
      }
    } catch (e) {}
    return out;
  }
  function m602ZoneCleanJobs(z) {
    var out = [];
    try {
      if (!z || typeof G === 'undefined' || !G || !G.jobs) return out;
      var zf = (typeof z.floorId === 'number') ? (z.floorId | 0) : 0;
      for (var i = 0; i < G.jobs.length; i++) {
        var j = G.jobs[i]; if (!j || j.kind !== 'clean' || j.state === 'done') continue;
        if (j.zoneId === z.id) { out.push(j); continue; }
        var it = m602InstById(j.targetUid);
        if (it && (typeof it.floorId !== 'number' || (it.floorId | 0) === zf) && it.x >= z.x1 && it.x <= z.x2 && it.y >= z.y1 && it.y <= z.y2) out.push(j);
      }
    } catch (e) {}
    return out;
  }
  function m602ZoneCleaning(z) {
    try {
      if (m602ZoneCleanJobs(z).length > 0) return true;
      var beds = m602ZoneBeds(z);
      for (var i = 0; i < beds.length; i++) if (beds[i].state === 'dirty') return true;
    } catch (e) {}
    return false;
  }
  function m602ZoneEmpty(z) {
    try {
      if (typeof G === 'undefined' || !G) return true;
      for (var i = 0; i < G.guests.length; i++) {
        var g = G.guests[i]; if (!g) continue;
        if (g.state === 'toExit' || g.state === 'resume') continue;
        if (g.zoneId === z.id || g.stayZoneId === z.id) return false;
      }
      var beds = m602ZoneBeds(z);
      for (var b = 0; b < beds.length; b++) if (beds[b].reserved && beds[b].reserved.length) return false;
      // 진행 중 2인 예약(파티)이 이 방을 잡고 있으면 점유로 간주
      try {
        if (typeof M60 !== 'undefined' && M60 && M60.bookings) {
          for (var bid in M60.bookings) if (Object.prototype.hasOwnProperty.call(M60.bookings, bid)) {
            var bk = M60.bookings[bid]; if (!bk || bk.zoneId !== z.id) continue;
            if (bk.state === 'CANCELLED' || bk.state === 'FAILED' || bk.state === 'READY') continue;
            var live = false;
            for (var mi = 0; mi < (bk.memberIds || []).length; mi++) {
              var mg = null; for (var gi = 0; gi < G.guests.length; gi++) if (G.guests[gi] && G.guests[gi].id === bk.memberIds[mi]) { mg = G.guests[gi]; break; }
              if (mg && mg.state !== 'toExit' && mg.state !== 'resume') { live = true; break; }
            }
            if (live) return false;
          }
        }
      } catch (eP) {}
    } catch (e) {}
    return true;
  }

  /* ---- 청결<70 빈 객실 자동 청소 job (중복 0 · dirty 고아 복구 포함) ---- */
  function m602AutoCleanTick() {
    var created = 0;
    try {
      if (typeof G === 'undefined' || !G || !G.zones || typeof enqueueJob !== 'function') return 0;
      for (var zi = 0; zi < G.zones.length; zi++) {
        var z = G.zones[zi]; if (!z || z.type !== 'room') continue;
        try {
          if (m602ZoneCleanJobs(z).length > 0) continue;
          if (!m602ZoneEmpty(z)) continue;
          var beds = m602ZoneBeds(z);
          var target = null;
          for (var b = 0; b < beds.length; b++) if (beds[b].state === 'dirty') { target = beds[b]; break; }
          if (!target && (Number(z.clean) || 0) < 70) {
            for (var b2 = 0; b2 < beds.length; b2++) {
              var it = beds[b2];
              if (it.state === 'ready' || it.state === 'in_use') { if (it.reserved && it.reserved.length) continue; target = it; break; }
            }
            if (!target) for (var b3 = 0; b3 < beds.length; b3++) if (beds[b3].state !== 'broken') { target = beds[b3]; break; }
          }
          if (!target) continue;
          var j = enqueueJob('clean', target.uid, z.id);
          if (j) {
            created++; M602.stats.autoCleanJobs++;
            try { if (typeof retryBlockedJobs === 'function') retryBlockedJobs(); } catch (eRB) {}
          }
        } catch (eZ) {}
      }
    } catch (e) {}
    return created;
  }

  /* ---- 1회 청소로 ≥70 회복: completeJob 직전에 부족분 보정(+25 후 최소 70) ---- */
  var __m602PrevCompleteJob = (typeof completeJob === 'function') ? completeJob : null;
  if (__m602PrevCompleteJob) {
    completeJob = function (j) {
      try {
        if (j && j.kind === 'clean') {
          var inst = m602InstById(j.targetUid);
          if (inst) {
            var z = (typeof zoneAt === 'function') ? zoneAt(inst.x, inst.y) : null;
            if (z && z.type === 'room' && (Number(z.clean) || 0) < 45) { z.clean = 45; M602.stats.cleanBoost++; }
          }
        }
      } catch (e0) {}
      var r = __m602PrevCompleteJob.apply(this, arguments);
      try {
        if (j && j.kind === 'clean') {
          M602.stats.cleanDone++;
          var inst2 = m602InstById(j.targetUid);
          if (inst2) {
            var z2 = (typeof zoneAt === 'function') ? zoneAt(inst2.x, inst2.y) : null;
            if (z2 && z2.type === 'room' && (Number(z2.clean) || 0) < 70) { z2.clean = 70; }
          }
          if (typeof m602SyncRoomStatuses === 'function') m602SyncRoomStatuses();
        }
      } catch (e1) {}
      return r;
    };
  }

  /* ---- refreshZones: 침대가 dirty(청소 중)여서 생긴 missing_furniture 는 '필수 가구 누락'이 아니다 ---- */
  var __m602PrevRefreshZones = (typeof refreshZones === 'function') ? refreshZones : null;
  if (__m602PrevRefreshZones) {
    refreshZones = function () {
      var r = __m602PrevRefreshZones.apply(this, arguments);
      try {
        if (typeof G !== 'undefined' && G && G.zones) {
          for (var i = 0; i < G.zones.length; i++) {
            var z = G.zones[i]; if (!z || z.type !== 'room') continue;
            if (z.status === 'valid') continue;
            var rcs = z.reasonCodes || [];
            if (!rcs.length || !rcs.every(function (rc) { return rc === 'missing_furniture'; })) continue;
            /* M6.1.1 — 이전 호출의 soft 플래그로 건너뛰면 다음 refreshZones 마다 invalid 로 깜빡임 → 매번 재판정 */
            var beds = m602ZoneBeds(z);
            var hasDirty = false, hasUsable = false, broken = 0;
            for (var b = 0; b < beds.length; b++) {
              if (beds[b].state === 'dirty') hasDirty = true;
              if (beds[b].state === 'ready' || beds[b].state === 'in_use') hasUsable = true;
              if (beds[b].state === 'broken') broken++;
            }
            if (hasDirty && !hasUsable && broken === 0) { z.status = 'valid'; z.reasonCodes = []; z.m602SoftCleaning = true; }
          }
        }
      } catch (e) {}
      return r;
    };
  }

  /* ---- 대기열/예약 후보: 청소 작업 중인 객실은 제외 (clean≥70 && 청소 완료일 때만 예약 가능) ---- */
  var __m602PrevFreeRooms = (typeof freeRooms === 'function') ? freeRooms : null;
  if (__m602PrevFreeRooms) {
    freeRooms = function () {
      var list = __m602PrevFreeRooms.apply(this, arguments) || [];
      var out = [];
      for (var i = 0; i < list.length; i++) {
        var r = list[i]; if (!r || !r.zone) continue;
        try { if (m602ZoneCleaning(r.zone)) continue; } catch (e) {}
        out.push(r);
      }
      return out;
    };
  }
  if (typeof m60FindCandidates === 'function') {
    var __m602PrevFindCandidates = m60FindCandidates;
    m60FindCandidates = function () {
      var out = __m602PrevFindCandidates.apply(this, arguments) || [];
      var res = [];
      for (var i = 0; i < out.length; i++) {
        var c = out[i]; if (!c || !c.zone) continue;
        try { if (m602ZoneCleaning(c.zone)) continue; } catch (e) {}
        res.push(c);
      }
      return res;
    };
  }

  /* ---- 시뮬 틱마다 자동 청소 점검 ---- */
  if (typeof updateJobsAndStaff === 'function') {
    var __m602PrevUpdateJobsAndStaff = updateJobsAndStaff;
    updateJobsAndStaff = function () {
      try { m602AutoCleanTick(); } catch (e0) {}
      return __m602PrevUpdateJobsAndStaff.apply(this, arguments);
    };
  }
  if (typeof restoreSnap === 'function') {
    var __m602PrevRestoreSnap = restoreSnap;
    restoreSnap = function () {
      var r = __m602PrevRestoreSnap.apply(this, arguments);
      if (r) {
        try { m602AutoCleanTick(); } catch (e0) {}
        try { m602SyncRoomStatuses(); } catch (e1) {}
      }
      return r;
    };
  }

  /* ==================================================================
   * 객실 상태 분리 (CLEANING · 청결 부족 · 고장 · 필수 가구 누락 · 예약 불가 · 영업중)
   * ================================================================== */
  function m602RoomStatus(z) {
    if (typeof z === 'string') z = (typeof zoneById === 'function') ? zoneById(z) : null;
    var out = { zoneId: z ? z.id : null, open: false, ready: false, status: 'closed', statusLabel: '🔴 영업중지',
      capacity: 0, capacityText: '정원 0명', occupied: 0, broken: 0, clean: z ? Math.round(Number(z.clean) || 0) : 0,
      beds: 0, usable: 0, dirty: 0, jobClean: 0, brokenBed: false, missing: false, blocked: false,
      cleaning: false, lowClean: false, occupiedZone: false, reason: '', label: '' };
    if (!z) return out;
    try {
      var beds = m602ZoneBeds(z);
      out.beds = beds.length;
      var capSum = 0;
      for (var i = 0; i < beds.length; i++) {
        var it = beds[i]; var d = (typeof ITEM_BY_ID !== 'undefined') ? ITEM_BY_ID[it.itemId] : null;
        if (it.state === 'broken') out.broken++;
        else if (it.state === 'dirty') { out.dirty++; capSum += (d && d.capacity) || 1; }
        else if (it.state === 'ready' || it.state === 'in_use') { out.usable++; capSum += (d && d.capacity) || 1; }
        if (it.reserved && it.reserved.length) out.occupied += it.reserved.length;
      }
      out.jobClean = m602ZoneCleanJobs(z).length;
      try {
        if (typeof G !== 'undefined' && G && G.guests) {
          var gz = 0; for (var gi = 0; gi < G.guests.length; gi++) {
            var g = G.guests[gi]; if (!g) continue;
            if (g.state === 'toExit' || g.state === 'resume') continue;
            if (g.zoneId === z.id || g.stayZoneId === z.id) gz++;
          }
          out.occupiedZone = gz > 0 || out.occupied > 0;
        }
      } catch (eG) {}
      out.capacity = Math.min(2, capSum);
      out.capacityText = out.capacity >= 2 ? '정원 2명(1팀)' : ('정원 ' + out.capacity + '명');
      var rcs = z.reasonCodes || [];
      out.cleaning = out.jobClean > 0 || out.dirty > 0;
      out.lowClean = out.clean < 70 && !out.cleaning;
      /* 상태 판정은 refreshZones 호출 시점에 의존하지 않는다: 침대 상태에서 직접 판정 */
      out.brokenBed = !!(out.beds > 0 && out.broken > 0 && out.usable === 0 && out.dirty === 0);
      out.missing = !!(out.beds === 0 && !out.cleaning);
      out.blocked = !!(z.status !== 'valid' && !out.brokenBed && !out.missing && !out.cleaning);
      if (out.brokenBed) {
        out.status = 'broken'; out.statusLabel = '🔴 영업중지 · 🔧 침대 고장';
        out.reason = '침대 고장 · 수리공 180원 부르기'; out.label = out.reason;
      } else if (out.cleaning) {
        out.status = 'cleaning'; out.statusLabel = '🧹 청소 중'; out.reason = '청소 중'; out.label = '🧹 청소 중';
      } else if (out.missing) {
        out.status = 'missing'; out.statusLabel = '⚠ 필수 가구 누락'; out.reason = '필수 가구 누락'; out.label = '⚠ 필수 가구 누락';
      } else if (out.blocked) {
        out.status = 'blocked'; out.statusLabel = '⚠ 예약 불가 · 통로/구조'; out.reason = '통로·구조 확인 필요'; out.label = '⚠ 예약 불가';
      } else if (out.lowClean) {
        out.status = 'lowclean'; out.statusLabel = '🧹 청결 부족 ' + out.clean + '%'; out.reason = '청결 부족'; out.label = '🧹 청결 부족 ' + out.clean + '%';
      } else if (out.clean >= 70 && out.occupiedZone) {
        out.status = 'occupied'; out.statusLabel = '🟢 영업중 · 투숙/예약 중'; out.reason = '투숙/예약 중'; out.label = '영업중'; out.open = true;
      } else if (out.clean >= 70) {
        out.status = 'ready'; out.statusLabel = '🟢 영업중 · 예약 가능'; out.reason = ''; out.label = '영업중'; out.open = true; out.ready = true;
      } else {
        out.status = 'closed'; out.statusLabel = '🔴 영업중지'; out.label = '영업중지';
      }
    } catch (e) {}
    return out;
  }
  function m602ReasonLabel(z, r) {
    try {
      if (typeof z === 'string') z = (typeof zoneById === 'function') ? zoneById(z) : null;
      if (!z || r !== 'missing_furniture') return null;
      var st = m602RoomStatus(z);
      if (st.brokenBed) return '침대 고장 · 수리공 180원 부르기';
      if (st.cleaning) return '🧹 청소 중';
      if (st.missing) return '⚠ 필수 가구 누락';
    } catch (e) {}
    return null;
  }
  function m602SyncRoomStatuses() {
    try {
      if (typeof G === 'undefined' || !G || !G.zones) return;
      /* M6.1.1 — 전 층 객실 상태 동기화(현재 층만이 아니라 모든 층) */
      var zlist = G.zones;
      try { if (window.__HA_M61__ && __HA_M61__.ready && __HA_M61__.ready() && __HA_M61__.__M && __HA_M61__.__M.zoneAll && __HA_M61__.__M.zoneAll.forEach) { zlist = []; __HA_M61__.__M.zoneAll.forEach(function (zz) { if (zz.type === 'room') zlist.push(zz); }); } } catch (eZ0) {}
      for (var i = 0; i < zlist.length; i++) {
        var z = zlist[i]; if (!z || z.type !== 'room') continue;
        var st = m602RoomStatus(z);
        if (st.beds === 0) z.m34Status = '';
        else if (st.status === 'broken') z.m34Status = 'REPAIRING';
        else if (st.status === 'cleaning' || st.status === 'lowclean') z.m34Status = 'CLEANING';
        else if (st.status === 'ready' || st.status === 'occupied') z.m34Status = 'READY';
        else if (st.status === 'missing' || st.status === 'blocked') z.m34Status = '';
        else z.m34Status = '';
      }
    } catch (e) {}
  }

  /* ==================================================================
   * 3★ 침대 교체: 차액 환급 근거 + 하단 고정 교체 바 + scrollTop 보존
   * ================================================================== */
  function m602EnrichBedOptions(z) {
    var opts = (typeof m601BedSwapOptions === 'function') ? (m601BedSwapOptions(z) || []) : [];
    try {
      var oldInst = (typeof m601FindRoomBed === 'function') ? m601FindRoomBed(z) : null;
      var oldDef = (oldInst && typeof ITEM_BY_ID !== 'undefined') ? ITEM_BY_ID[oldInst.itemId] : null;
      var basis = oldInst ? ((oldInst.paidCost !== undefined && oldInst.paidCost !== null) ? oldInst.paidCost : (oldInst.paidPrice || 0)) : 0;
      var txb = oldInst ? String(oldInst.paidTxId || '') : '';
      var starter = !!(txb.indexOf('tx_starter_') === 0 || txb.indexOf('tx_gift_') === 0 || (oldInst && oldInst.source && oldInst.source !== 'paid'));
      if (starter) basis = 0;
      for (var i = 0; i < opts.length; i++) {
        var o = opts[i];
        o.basis = basis; o.catalog = oldDef ? (oldDef.price || 0) : 0;
        o.starter = starter; o.newPrice = o.price;
        if (o.cur) o.fundingText = '현재 사용 중인 침대예요';
        else if (o.can) {
          if (o.diff > 0) o.fundingText = m602Num(o.diff) + '원 지불 = 새 ' + o.label + ' ' + m602Num(o.price) + '원 − 기존 환급 ' + m602Num(o.refund) + '원';
          else if (o.diff === 0) o.fundingText = '차액 0원 = 새 ' + o.label + ' ' + m602Num(o.price) + '원 − 기존 환급 ' + m602Num(o.refund) + '원';
          else o.fundingText = m602Num(-o.diff) + '원 환급 = 기존 환급 ' + m602Num(o.refund) + '원 − 새 ' + o.label + ' ' + m602Num(o.price) + '원';
        } else o.fundingText = o.reason || '교체 불가';
      }
    } catch (e) {}
    return opts;
  }
  function m602BasisText(opts) {
    try {
      if (!opts || !opts.length) return '';
      var o = opts[0];
      if (!o.basis) return '환급 근거: 기존 침대는 스타터/선물 지급이라 환급 0원 · 새 침대는 카탈로그 가격 기준';
      return '환급 근거: 기존 침대 유료 구매 배분 ' + m602Num(o.basis) + '원(카탈로그 ' + m602Num(o.catalog) + '원) 전액 환급 · 새 침대는 카탈로그 가격 기준';
    } catch (e) { return ''; }
  }
  function m602RoomInspectorHtml(z) {
    var h = '';
    var st = m602RoomStatus(z);
    var cls = (st.status === 'ready' || st.status === 'occupied') ? 'on' : ((st.status === 'cleaning' || st.status === 'lowclean') ? 'clean' : 'off');
    h += '<div class="m601-roomstat m602-roomstat" data-zone="' + m602Esc(z.id) + '" data-status="' + st.status + '">' +
      '<div class="m601-rs-row">' +
        '<span class="m601-rs m602-status ' + cls + '">' + st.statusLabel + '</span>' +
        '<span class="m601-rs">👥 ' + st.capacityText + ' · 투숙 ' + st.occupied + '명</span>' +
        '<span class="m601-rs ' + (st.broken ? 'warn' : '') + '">🔧 고장 ' + st.broken + '</span>' +
        '<span class="m601-rs">🧹 청소 ' + st.clean + '%</span>' +
      '</div>';
    if (st.cleaning) h += '<div class="m602-hint cleaning">🧹 청소 작업 진행 중 — 끝나면 예약을 받아요</div>';
    else if (st.lowClean) h += '<div class="m602-hint cleaning">🧹 청결 부족(' + st.clean + '%) — 청소 후 예약을 받아요</div>';
    if (st.brokenBed) h += '<button type="button" class="sub-btn m601-repair-btn" data-m601repair="' + m602Esc(z.id) + '">🔧 침대 고장 · 수리공 180원 부르기</button>';
    h += '</div>';
    var oldBed = (typeof m601FindRoomBed === 'function') ? m601FindRoomBed(z) : null;
    var tier3 = false;
    try { if (oldBed) { var dd = ITEM_BY_ID[oldBed.itemId]; tier3 = !!(dd && (dd.tier || 1) >= 3); } } catch (e) {}
    if (z.grade >= 3 || tier3) {
      var opts = m602EnrichBedOptions(z);
      var curKind = opts.length ? opts[0].curKind : null;
      h += '<div class="m601-bedswap m602-bedswap" data-zone="' + m602Esc(z.id) + '">' +
        '<div class="m601-bs-title">🛏️ 3★ 침대 종류 <small>(동일 등급 직접 교체)</small></div><div class="m601-bs-row">';
      for (var i = 0; i < opts.length; i++) {
        var o = opts[i];
        var bcls = 'm601-bs-btn' + (o.cur ? ' on' : '') + (o.can ? '' : ' blocked');
        var tip = o.cur ? '현재 침대예요' : (o.can ? ('교체 · ' + o.diffText + ' · ' + o.fundingText) : o.reason);
        h += '<button type="button" class="' + bcls + '" data-m601bed="' + o.kind + '" data-zone="' + m602Esc(z.id) + '" title="' + m602Esc(tip) + '">' +
          '<b>' + o.label + '</b> <small>' + o.size + '</small><em>' + (o.cur ? '사용 중' : m602Esc(o.can ? o.diffText : '교체 불가')) + '</em></button>';
      }
      h += '</div>';
      if (curKind) h += '<div class="m601-bs-note">현재: ' + m602Esc(m601BedKindsLabel(curKind)) + ' · 빈 객실·접근 경로 사전 검증 후 교체</div>';
      h += '<div class="m602-bs-basis">' + m602Esc(m602BasisText(opts)) + '</div>';
      h += '</div>';
    }
    return h;
  }
  function m601BedKindsLabel(k) { try { return (M601_BED_KINDS && M601_BED_KINDS[k]) ? M601_BED_KINDS[k].label : k; } catch (e) { return k; } }

  function m602EnsureSwapBar() {
    if (!m602Dom) return null;
    try {
      var el = document.getElementById('m602SwapBar');
      if (el) return el;
      el = document.createElement('div');
      el.id = 'm602SwapBar'; el.className = 'm602-swapbar'; el.hidden = true;
      el.setAttribute('role', 'dialog'); el.setAttribute('aria-label', '3★ 침대 교체');
      var host = document.getElementById('viewport') || document.body;
      host.appendChild(el);
      el.addEventListener('click', function (ev) {
        try {
          var t = ev && ev.target; if (!t || !t.closest) return;
          if (t.closest('#m602SwapClose')) { ev.preventDefault(); ev.stopPropagation(); M602.barHiddenZone = M602.barZone; el.hidden = true; return; }
          var b = t.closest('[data-m602barbed]');
          if (b) {
            ev.preventDefault(); ev.stopPropagation();
            var zi = b.getAttribute('data-zone'); var kind = b.getAttribute('data-m602barbed');
            M602.lastBarHit = { kind: kind, zoneId: zi, at: Date.now(), target: (b.tagName || '') };
            m602DoSwap(zi, kind);
          }
        } catch (e) {}
      });
      return el;
    } catch (e) { return null; }
  }
  function m602DoSwap(zoneId, kind) {
    var res = (typeof m601BedSwap === 'function') ? m601BedSwap(zoneId, kind) : { ok: false, reason: 'noFn' };
    try { if (res && res.ok) M602.stats.bedSwaps++; } catch (e) {}
    try { refreshZones(); } catch (e1) {}
    try { if (typeof updateHud === 'function') updateHud(); } catch (e2) {}
    try { m602SyncBedBar(); } catch (e3) {}
    return res;
  }
  function m602SelectedRoom() {
    try {
      if (typeof selected === 'undefined' || !selected || selected.kind !== 'zone') return null;
      var z = (typeof zoneById === 'function') ? zoneById(selected.id) : null;
      if (!z || z.type !== 'room') return null;
      return z;
    } catch (e) { return null; }
  }
  function m602RoomIsThreeStar(z) {
    try {
      if (!z || z.type !== 'room') return false;
      if (z.grade >= 3) return true;
      var b = (typeof m601FindRoomBed === 'function') ? m601FindRoomBed(z) : null;
      if (!b) return false;
      var d = ITEM_BY_ID[b.itemId]; return !!(d && (d.tier || 1) >= 3);
    } catch (e) { return false; }
  }
  function m602BlockedByOverlay() {
    try {
      if (typeof window !== 'undefined' && window.__HA_M601__ && typeof window.__HA_M601__.blockReason === 'function') {
        var br = window.__HA_M601__.blockReason();
        if (br) return br;
      }
    } catch (e) {}
    try {
      if (typeof window !== 'undefined' && window.__HA_M58__ && typeof window.__HA_M58__.simPaused === 'function' && window.__HA_M58__.simPaused()) return 'paused';
    } catch (e) {}
    return '';
  }
  function m602SyncBedBar() {
    if (!m602Dom) return;
    try {
      var el = m602EnsureSwapBar(); if (!el) return;
      var z = m602SelectedRoom();
      if (!z || !m602RoomIsThreeStar(z) || M602.barHiddenZone === z.id || m602BlockedByOverlay()) {
        if (!el.hidden) el.hidden = true;
        M602.barZone = null;
        return;
      }
      if (M602.barHiddenZone && M602.barHiddenZone !== z.id) M602.barHiddenZone = null;
      var opts = m602EnrichBedOptions(z);
      if (!opts.length) { el.hidden = true; return; }
      var h = '<div class="m602-sb-head"><span class="m602-sb-title">🛏️ 3★ 침대 교체 <small>' + m602Esc(z.name || '객실') + '</small></span>' +
        '<button type="button" id="m602SwapClose" class="m602-sb-close" aria-label="침대 교체 바 닫기">✕</button></div><div class="m602-sb-row">';
      for (var i = 0; i < opts.length; i++) {
        var o = opts[i];
        var cls = 'm602-sb-btn' + (o.cur ? ' on' : '') + (o.can ? '' : ' blocked');
        var line2 = o.cur ? '사용 중' : (o.can ? o.diffText : '교체 불가');
        var line3 = o.cur ? '' : (o.can ? o.fundingText : (o.reason || ''));
        h += '<button type="button" class="' + cls + '" data-m601bed="' + o.kind + '" data-m602barbed="' + o.kind + '" data-zone="' + m602Esc(z.id) + '">' +
          '<b>' + o.label + ' <small>' + o.size + '</small></b>' +
          '<em>' + m602Esc(line2) + '</em>' +
          '<span>' + m602Esc(line3) + '</span></button>';
      }
      h += '</div><div class="m602-sb-basis">' + m602Esc(m602BasisText(opts)) + '</div>';
      if (el.innerHTML !== h) el.innerHTML = h;
      el.setAttribute('data-zone', z.id);
      if (el.hidden) { el.hidden = false; M602.stats.barShows++; }
      M602.barZone = z.id;
    } catch (e) {}
  }

  /* ---- updateInspector: scrollTop 보존 + 하단 바 동기화 ----
     m42 레이아웃이 인라인 maxHeight 를 잠시 '' 로 되돌리는 프레임에 scrollTop 이 잘리는 것까지 복구 */
  if (typeof updateInspector === 'function') {
    var __m602PrevUpdateInspector = updateInspector;
    updateInspector = function () {
      var pst = 0, bst = 0, pe = null, be = null;
      try {
        pe = document.getElementById('inspectPanel'); if (pe) pst = pe.scrollTop; be = document.getElementById('inspectBody'); if (be) bst = be.scrollTop;
        var selKey = (typeof selected !== 'undefined' && selected) ? (selected.kind + ':' + selected.id) : '';
        if (selKey !== M602.lastSelKey) { M602.lastSelKey = selKey; M602.inspScroll = 0; }
        if (M602.inspScroll > pst) pst = M602.inspScroll;
      } catch (e0) {}
      var r = __m602PrevUpdateInspector.apply(this, arguments);
      try { if (pe) pe.scrollTop = pst; if (be) be.scrollTop = bst; if (pst > 0) M602.inspScroll = pst; } catch (e1) {}
      try {
        if (pe && pst > 0) {
          var m602RestoreScroll = function () { try { if (pe.style.maxHeight && pe.scrollTop !== pst) pe.scrollTop = pst; } catch (eR) {} };
          if (typeof requestAnimationFrame === 'function') requestAnimationFrame(m602RestoreScroll);
          setTimeout(m602RestoreScroll, 40);
        }
      } catch (eRAF) {}
      try { M602.stats.inspCalls = (M602.stats.inspCalls || 0) + 1; M602.stats.lastInsp = { pst: pst, after: pe ? pe.scrollTop : null, sh: pe ? pe.scrollHeight : 0, ch: pe ? pe.clientHeight : 0 }; } catch (eD) {}
      try { m602SyncBedBar(); } catch (e2) {}
      return r;
    };
  }
  function m602BindInspectorScroll() {
    if (!m602Dom) return;
    try {
      var pe = document.getElementById('inspectPanel'); if (!pe || pe.__m602Bound) return; pe.__m602Bound = true;
      pe.addEventListener('scroll', function () {
        try { if (pe.style.maxHeight) M602.inspScroll = pe.scrollTop; } catch (e) {}
      }, { passive: true });
      try {
        new MutationObserver(function () {
          try { if (M602.inspScroll > 0 && pe.style.maxHeight && pe.scrollTop !== M602.inspScroll) pe.scrollTop = M602.inspScroll; } catch (e) {}
        }).observe(pe, { attributes: true, attributeFilter: ['style'] });
      } catch (eMO) {}
    } catch (e) {}
  }
  if (typeof updateHud === 'function') {
    var __m602PrevUpdateHud = updateHud;
    updateHud = function () {
      try { m602AutoCleanTick(); } catch (e0) {}
      var r = __m602PrevUpdateHud.apply(this, arguments);
      try { m602SyncRoomStatuses(); } catch (e1) {}
      try { m602SyncBedBar(); } catch (e2) {}
      return r;
    };
  }

  /* m601 내부 참조 + 공개 API 갱신 */
  try {
    if (typeof m601RoomStatus === 'function') m601RoomStatus = m602RoomStatus;
    if (typeof m601ReasonLabel === 'function') m601ReasonLabel = m602ReasonLabel;
    if (typeof m601RoomInspectorHtml === 'function') m601RoomInspectorHtml = m602RoomInspectorHtml;
  } catch (eBind) {}
  try {
    if (m602Win && window.__HA_M601__) {
      window.__HA_M601__.roomStatus = m602RoomStatus;
      window.__HA_M601__.reasonLabel = m602ReasonLabel;
      window.__HA_M601__.bedSwapOptions = function (zid) { var z = (typeof zoneById === 'function') ? zoneById(zid) : null; return z ? m602EnrichBedOptions(z) : []; };
    }
  } catch (eAPI) {}

  /* ==================================================================
   * 오프닝 3컷: 하늘 얼굴 초상 · 첫 버튼으로 컷 1→2→3 연속 · 중복 줄 제거(단일 컷 표시)
   * ================================================================== */
  function m602HaneulPortrait() {
    return '<div class="m602-guestportrait" data-guest="하늘" role="img" aria-label="첫 손님 하늘">' +
      '<svg viewBox="0 0 120 120" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">' +
        '<defs><linearGradient id="m602sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e3f4ff"/><stop offset="1" stop-color="#fff4e6"/></linearGradient></defs>' +
        '<rect width="120" height="120" fill="url(#m602sky)"/>' +
        '<g fill="#ffffff" opacity="0.9"><ellipse cx="24" cy="26" rx="14" ry="8"/><ellipse cx="38" cy="24" rx="10" ry="7"/><ellipse cx="98" cy="36" rx="13" ry="7"/><ellipse cx="86" cy="34" rx="9" ry="6"/></g>' +
        '<path d="M16 120 C18 97 42 88 60 88 C78 88 102 97 104 120 Z" fill="#b9e6d2"/>' +
        '<path d="M49 88 L60 102 L71 88 Z" fill="#fff8f0"/>' +
        '<rect x="53" y="77" width="14" height="14" rx="6" fill="#f6d3ba"/>' +
        '<path d="M24 58 C22 28 42 15 60 15 C78 15 98 28 96 58 C96 71 92 81 86 87 L34 87 C28 81 24 71 24 58 Z" fill="#6b4a3a"/>' +
        '<ellipse cx="60" cy="58" rx="27" ry="28" fill="#ffe4cd"/>' +
        '<path d="M32 50 C36 30 48 23 60 23 C74 23 84 32 88 50 C80 41 72 38 64 42 C56 36 42 40 32 50 Z" fill="#6b4a3a"/>' +
        '<path d="M28 52 C26 67 30 79 36 85 L42 82 C36 72 34 62 36 54 Z" fill="#6b4a3a"/>' +
        '<path d="M92 52 C94 67 90 79 84 85 L78 82 C84 72 86 62 84 54 Z" fill="#6b4a3a"/>' +
        '<path d="M82 31 l3.2 6.4 7 1 -5 4.9 1.2 7 -6.4 -3.4 -6.4 3.4 1.2 -7 -5 -4.9 7 -1 z" fill="#ffd166" stroke="#e0a82e" stroke-width="1.2"/>' +
        '<path d="M43 51 q6 -3 12 0" stroke="#6b4a3a" stroke-width="2.2" fill="none" stroke-linecap="round"/>' +
        '<path d="M65 51 q6 -3 12 0" stroke="#6b4a3a" stroke-width="2.2" fill="none" stroke-linecap="round"/>' +
        '<ellipse cx="49" cy="61" rx="4.3" ry="5.4" fill="#4a3528"/><ellipse cx="71" cy="61" rx="4.3" ry="5.4" fill="#4a3528"/>' +
        '<circle cx="50.5" cy="59" r="1.6" fill="#ffffff"/><circle cx="72.5" cy="59" r="1.6" fill="#ffffff"/>' +
        '<ellipse cx="39" cy="71" rx="6.2" ry="3.6" fill="#ffb3b8" opacity="0.7"/><ellipse cx="81" cy="71" rx="6.2" ry="3.6" fill="#ffb3b8" opacity="0.7"/>' +
        '<path d="M54 73 q6 5.5 12 0" stroke="#b4564a" stroke-width="2.5" fill="none" stroke-linecap="round"/>' +
      '</svg></div>';
  }
  function m602SyncOpeningCut(idx) {
    if (!m602Dom) return;
    try {
      var btn = document.getElementById('m49StartBtn');
      if (btn) btn.textContent = (idx < 2) ? '✨ 다음 대사 보기 ▸' : '✨ 좋아요, 시작해요!';
      var hint = document.getElementById('m49TapHint');
      if (hint) hint.textContent = (idx < 2) ? '버튼을 누르거나 화면을 탭하면 다음 대사로 넘어가요 ▸' : '준비됐어요! [좋아요, 시작해요!]를 눌러 주세요';
      M602.stats.openingCuts++;
    } catch (e) {}
  }
  try {
    if (m602Win && window.__HA_M601__ && typeof window.__HA_M601__.onOpeningCut === 'function') {
      var __m602OrigOnOpeningCut = window.__HA_M601__.onOpeningCut;
      window.__HA_M601__.onOpeningCut = function (idx) {
        try { __m602OrigOnOpeningCut.apply(this, arguments); } catch (e0) {}
        try {
          if (idx === 1) {
            var pt = document.getElementById('m49OpenPortrait');
            if (pt) pt.innerHTML = m602HaneulPortrait();
          }
        } catch (e1) {}
        try { m602SyncOpeningCut(idx); } catch (e2) {}
      };
    }
  } catch (eOC) {}

  /* DOM 초기화 */
  if (m602Dom) {
    try {
      var m602Init = function () {
        try { m602EnsureSwapBar(); } catch (e0) {}
        try { m602BindInspectorScroll(); } catch (e0b) {}
        try { m602AutoCleanTick(); } catch (e1) {}
        try { m602SyncRoomStatuses(); } catch (e2) {}
        try { m602SyncBedBar(); } catch (e3) {}
      };
      if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', m602Init); else m602Init();
      try { setTimeout(m602Init, 80); } catch (eT) {}
    } catch (eInit) {}
  }

  /* ---------------- 공개 API ---------------- */
  try {
    if (m602Win) {
      window.__HA_M602__ = {
        build: 'M6.2.2',
        cleanThreshold: 70,
        stats: function () { return JSON.parse(JSON.stringify(M602.stats)); },
        roomStatus: m602RoomStatus,
        reasonLabel: m602ReasonLabel,
        autoCleanTick: m602AutoCleanTick,
        zoneCleanJobs: function (zid) { var z = (typeof zoneById === 'function') ? zoneById(zid) : null; return z ? m602ZoneCleanJobs(z).map(function (j) { return { id: j.id, targetUid: j.targetUid, zoneId: j.zoneId, state: j.state }; }) : []; },
        zoneCleaning: function (zid) { var z = (typeof zoneById === 'function') ? zoneById(zid) : null; return z ? m602ZoneCleaning(z) : false; },
        zoneEmpty: function (zid) { var z = (typeof zoneById === 'function') ? zoneById(zid) : null; return z ? m602ZoneEmpty(z) : true; },
        bedSwapOptions: function (zid) { var z = (typeof zoneById === 'function') ? zoneById(zid) : null; return z ? m602EnrichBedOptions(z) : []; },
        syncRoomStatuses: m602SyncRoomStatuses,
        freeRoomsLen: function () { try { return freeRooms().length; } catch (e) { return -1; } },
        candidates: function (type) { try { return m60FindCandidates(type || 'couple').length; } catch (e) { return -1; } },
        jobs: function () { try { return G.jobs.map(function (j) { return { id: j.id, kind: j.kind, targetUid: j.targetUid, zoneId: j.zoneId, state: j.state }; }); } catch (e) { return []; } },
        haneulPortrait: function () { return m602HaneulPortrait(); },
        openingCut: m602SyncOpeningCut,
        swapBar: function () {
          var el = m602Dom ? document.getElementById('m602SwapBar') : null;
          if (!el) return { exists: false };
          var btns = [];
          var bs = el.querySelectorAll('[data-m602barbed]');
          for (var i = 0; i < bs.length; i++) { var r = bs[i].getBoundingClientRect(); btns.push({ kind: bs[i].getAttribute('data-m602barbed'), x: Math.round(r.left + r.width / 2), y: Math.round(r.top + r.height / 2), w: Math.round(r.width), h: Math.round(r.height), text: (bs[i].textContent || '').replace(/\s+/g, ' ').trim() }); }
          var r0 = el.getBoundingClientRect();
          return { exists: true, hidden: !!el.hidden, zone: M602.barZone, rect: { x: Math.round(r0.left), y: Math.round(r0.top), w: Math.round(r0.width), h: Math.round(r0.height) }, html: el.innerHTML, text: (el.textContent || '').replace(/\s+/g, ' ').trim(), buttons: btns };
        },
        hideBar: function () { var el = m602Dom ? document.getElementById('m602SwapBar') : null; if (el) el.hidden = true; M602.barZone = null; M602.barHiddenZone = null; return true; },
        lastBarHit: function () { return M602.lastBarHit ? JSON.parse(JSON.stringify(M602.lastBarHit)) : null; },
        syncBedBar: m602SyncBedBar,
        selectZone: function (zid) {
          try {
            var z = (typeof zoneById === 'function') ? zoneById(zid) : null; if (!z) return false;
            M602.inspScroll = 0; selected = { kind: 'zone', id: z.id }; inspectorOpen = true; inspectPanel.classList.add('show');
            updateInspector(); m602SyncBedBar(); return true;
          } catch (e) { return false; }
        },
        inspectorMetrics: function () {
          try {
            var pe = document.getElementById('inspectPanel'); var be = document.getElementById('inspectBody');
            if (!pe) return null;
            var r = pe.getBoundingClientRect();
            return { open: pe.classList.contains('show'), rect: { x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height), bottom: Math.round(r.bottom) }, scrollTop: pe.scrollTop, scrollHeight: pe.scrollHeight, clientHeight: pe.clientHeight, bodyH: be ? be.scrollHeight : 0 };
          } catch (e) { return null; }
        }
      };
    }
  } catch (eAPI602) {}
