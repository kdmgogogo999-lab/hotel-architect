
  /* ==================================================================
   * M6.0 — 2인 숙박 시스템 (퀸/더블 · 트윈 침대 + 연인·친구 동반 손님)
   *   GPT #453: 침대 정원(single 1 / queen·double 2 / twin 2) · partyId 원자 예약
   *             RESERVING→RESERVED→CHECKIN→STAY→CHECKOUT→CLEANING→READY
   *             1인 80% / 2인 20%(커플 60%·친구 40%) · 요금 ×1.5 · 전력 ×1.25 · 팁 ×1.3 상한
   *   뮤즈 #454: 퀸 공유 이불(가운데 능선)·포즈 3종·하트 1회·A→B 교대 💤·0.5초 시차 기상
   *             트윈 각자 베개·이불·힐끗 보기(하트 없음)·먼저 일어난 쪽 손 흔들기
   *             커플/친구 대사 · HUD/객실 카드 베개 아이콘 · 같은 partyId 말풍선 색 동일
   *   M6.0 A: 서빙 토끼 「콩이」 3D 아틀라스(kong:<dir> / kongs:<dir>) 헬퍼 + 말풍선 귀 끝 앵커
   * ================================================================== */
  /*__M60_KONG_META__*/

  var M60_TWIN_BEDS = { bed_016: 1 };   /* 트윈 연결 침대(2레인 · 각자 이불) */
  var M60_LINES = {
    couple: ['퀸 침대라 둘이 딱 붙어 잘 수 있겠다!', '잘 자, 내일 조식도 같이 먹자.'],
    friend: ['트윈이라 다행이다, 너 코 골잖아.', '각자 침대인데 왜 네 이불이 내 쪽에 와 있어?']
  };
  var M60_STATE = {
    RESERVING: 'RESERVING', RESERVED: 'RESERVED', CHECKIN: 'CHECKIN', STAY: 'STAY',
    CHECKOUT: 'CHECKOUT', CLEANING: 'CLEANING', READY: 'READY', CANCELLED: 'CANCELLED', FAILED: 'FAILED'
  };

  var M60 = {
    Gref: null, seq: 0,
    parties: {}, bookings: {},
    poseState: {},          /* bookingId → { stayAt, pose, lastPose, heartUntil, heartShows, said2, staggered } */
    waveFx: [],
    events: [],
    stats: {
      spawnedSingle: 0, spawnedParty: 0, spawnedCouple: 0, spawnedFriend: 0, noRoomDrops: 0,
      bookings: 0, bookingFails: 0, rollbacks: 0, overbookBlocked: 0, strangerBlocked: 0,
      feeTotal: 0, lastFee: null, hearts: 0, lastHeartAt: 0, linesSaid: 0, waves: 0,
      tips: 0, lastTip: null, cleanJobs: 0, checkouts: 0, powerMultTicks: 0,
      lastPose: null, lastEvent: null
    }
  };
  function m60Now() { try { if (typeof G !== 'undefined' && G && typeof G.gameTime === 'number') return G.gameTime; } catch (e) {} return 0; }   /* M6.0 — 게임 시계(gameTime) 기준: 일시정지/배속과 연동·테스트 결정적 */
  function m60Round1(v) { return Math.round((v || 0) * 10) / 10; }
  function m60Evt(txt, data) {
    try {
      M60.stats.lastEvent = { t: Math.round(m60Now() * 100) / 100, txt: txt, data: data || null };
      M60.events.push(txt + (data ? ':' + JSON.stringify(data) : ''));
      if (M60.events.length > 240) M60.events.shift();
    } catch (e) {}
  }
  function m60Reset() {
    M60.parties = {}; M60.bookings = {}; M60.poseState = {}; M60.waveFx = []; M60.seq = 0; M60.Gref = (typeof G !== 'undefined') ? G : null;
  }
  function m60Ensure() { if (typeof G === 'undefined' || !G) return false; if (M60.Gref !== G) m60Reset(); return true; }
  function m60InstByUid(uid) { try { var i = instByUid(uid); if (i) return i; for (var k = 0; k < G.instances.length; k++) if (G.instances[k] && G.instances[k].uid === uid) return G.instances[k]; } catch (e) {} return null; }
  function m60Def(inst) { try { return inst ? ITEM_BY_ID[inst.itemId] : null; } catch (e) { return null; } }
  function m60BaseId(itemId) { try { var d = ITEM_BY_ID[itemId]; return (d && d.baseItemId) ? d.baseItemId : itemId; } catch (e) { return itemId; } }

  /* ---------------- 1) 침대 정원 · 종류 ---------------- */
  function m60BedKind(instOrId) {
    var inst = (typeof instOrId === 'string') ? { itemId: instOrId } : instOrId;
    var d = m60Def(inst); if (!d) return null;
    if (!(d.zoneTags && d.zoneTags.indexOf('bed') !== -1)) return null;
    var cap = d.capacity || 1;
    if (cap <= 1) return 'single';
    var base = d.baseItemId || d.id;
    if (M60_TWIN_BEDS[base]) return 'twin';
    return 'queen';   /* queen / double / king / bunk(2층 침대) 등 2인용 큰 침대 */
  }
  function m60BedInfo(inst) {
    var kind = m60BedKind(inst); if (!kind) return null;
    var d = m60Def(inst); var cap = d.capacity || 1;
    var label = kind === 'single' ? '싱글 · 1인' : kind === 'twin' ? '트윈 · 2인' : '퀸 · 2인';
    var icon = kind === 'twin' ? '🛌' : '🛏️';
    var occupied = (inst && inst.reserved) ? inst.reserved.length : 0;
    var glyphs = '';
    for (var i = 0; i < cap; i++) glyphs += (i < occupied ? '●' : '○');
    return { uid: inst ? inst.uid : null, kind: kind, capacity: cap, pillows: cap, icon: icon, label: label, text: icon + ' ' + label,
      occupied: occupied, free: Math.max(0, cap - occupied), glyphs: glyphs, state: inst ? inst.state : null };
  }
  function m60ZoneOf(inst) { try { return zoneAt(inst.x, inst.y); } catch (e) { return null; } }
  function m60GuestById(id) { try { for (var i = 0; i < G.guests.length; i++) if (G.guests[i] && G.guests[i].id === id) return G.guests[i]; } catch (e) {} return null; }
  function m60PartyOf(g) { try { return (g && g.m60 && g.m60.partyId && M60.parties[g.m60.partyId]) || null; } catch (e) { return null; } }
  function m60MemberOf(party, idx) {
    if (!party || !party.memberIds) return null;
    for (var i = 0; i < party.memberIds.length; i++) {
      var g = m60GuestById(party.memberIds[i]);
      if (g && g.m60 && g.m60.role === idx) return g;
    }
    return m60GuestById(party.memberIds[idx]);
  }
  function m60BookingOfGuest(g) {
    var party = m60PartyOf(g); if (!party || !party.bookingId) return null;
    return M60.bookings[party.bookingId] || null;
  }

  /* 후보 2인실: 방(유효·청결) 안의 빈 2인 슬롯 조합
   *   couple → 퀸/더블 (cap 2 침대 1개 · 좌/우 레인 2개 · 공유 이불)
   *   friend → 트윈 연결 침대(2레인) 또는 같은 방의 싱글 침대 2개(실제 슬롯 2개) */
  function m60FindCandidates(type) {
    var out = [];
    if (!m60Ensure() || !G.zones) return out;
    for (var zi = 0; zi < G.zones.length; zi++) {
      var z = G.zones[zi];
      if (!z || z.type !== 'room' || z.status !== 'valid' || z.clean < 70) continue;
      var beds = [];
      for (var ii = 0; ii < G.instances.length; ii++) {
        var inst = G.instances[ii];
        if (!inst) continue;
        if (inst.x < z.x1 || inst.x > z.x2 || inst.y < z.y1 || inst.y > z.y2) continue;
        var kind = m60BedKind(inst); if (!kind) continue;
        if (inst.state !== 'ready' && inst.state !== 'in_use') continue;
        if (!inst.reserved) inst.reserved = [];
        if (inst.reserved.length !== 0) continue;   /* 다른 손님이/파티가 잡은 침대는 절대 후보에 올리지 않는다 (모르는 손님 합방 금지) */
        beds.push({ inst: inst, kind: kind, tier: (m60Def(inst).tier || 1) });
      }
      if (type === 'couple') {
        for (var b = 0; b < beds.length; b++) {
          if (beds[b].kind !== 'queen') continue;
          out.push({ zone: z, family: 'queen', beds: [beds[b].inst], slots: [beds[b].inst.uid + '#0', beds[b].inst.uid + '#1'], tier: beds[b].tier });
        }
      } else { /* friend */
        for (var t = 0; t < beds.length; t++) {
          if (beds[t].kind !== 'twin') continue;
          out.push({ zone: z, family: 'twinBed', beds: [beds[t].inst], slots: [beds[t].inst.uid + '#0', beds[t].inst.uid + '#1'], tier: beds[t].tier });
        }
        var singles = [];
        for (var s = 0; s < beds.length; s++) if (beds[s].kind === 'single') singles.push(beds[s]);
        for (var i1 = 0; i1 < singles.length; i1++) {
          for (var i2 = i1 + 1; i2 < singles.length; i2++) {
            out.push({ zone: z, family: 'twinPair', beds: [singles[i1].inst, singles[i2].inst], slots: [singles[i1].inst.uid + '#0', singles[i2].inst.uid + '#0'], tier: Math.min(singles[i1].tier, singles[i2].tier) });
          }
        }
      }
    }
    /* base guestCheckin 과 같은 정렬: 손님 등급에 가까운 침대 티어 − 방 등급 */
    out.sort(function (a, b) { return (a.tier * 10 - a.zone.grade) - (b.tier * 10 - b.zone.grade); });
    return out;
  }

  /* 접근 BFS: 손님이 그 방·그 침대로 갈 수 있는가 (actor = isGuest + zoneId) */
  function m60BFSPath(gx, gy, zoneId, bedInst) {
    try {
      var st = walkableNear(Math.round(gx), Math.round(gy), null);
      if (!st) return null;
      var actor = { isGuest: true, zoneId: zoneId };
      var acc = instAccess(bedInst);
      for (var i = 0; i < acc.length; i++) {
        var c = acc[i];
        if (!canWalk(c[0], c[1], actor)) continue;
        var p = bfsPath(st.x, st.y, c[0], c[1], actor);
        if (p) return { path: p, stand: { x: c[0], y: c[1] } };
      }
    } catch (e) {}
    return null;
  }

  /* ---------------- 2) 원자 예약 ---------------- */
  function m60BedForMember(cand, mi) { return cand.beds.length === 1 ? cand.beds[0] : cand.beds[mi]; }

  function m60BindMember(g, bk, mi, pathInfo) {
    var zone = zoneById(bk.zoneId); if (!zone) return false;
    var inst = m60InstByUid(bk.bedUids.length === 1 ? bk.bedUids[0] : bk.bedUids[mi]);
    if (!inst) return false;
    var def = m60Def(inst) || { tier: 1 };
    var bidx = bk.bedUids.length === 1 ? bk.bedUids[0] : bk.bedUids[mi];
    /* 프런트 체크인 중이던 멤버를 원자 예약으로 바로 들이면 프런트 좌석을 반드시 반납 */
    try { if (g.state === 'checkin' && g.frontUid) { var fdR = m60InstByUid(g.frontUid); if (fdR) releaseSeat(fdR, g.id); } } catch (eFD) {}
    g.zoneId = zone.id; g.stayZoneId = zone.id; g.roomUid = bidx; g.roomTier = zone.grade; g.comfort = zone.comfort; g.hadRoom = true;
    g.path = (pathInfo && pathInfo.path) ? pathInfo.path : [];
    g.state = 'toRoom';
    g.timer = 18 + def.tier * 2 + (mi === 1 ? 0.5 : 0); g.timerMax = g.timer;
    g.bubble = '💳 ' + zone.name + ' ' + zone.grade + '★'; g.bubbleT = 2;
    return true;
  }

  function m60TryBook(party, initiator) {
    if (!m60Ensure()) return { ok: false, reason: 'noG' };
    if (party.bookingId && M60.bookings[party.bookingId]) {
      var eb = M60.bookings[party.bookingId];
      if (eb.state !== M60_STATE.CANCELLED && eb.state !== M60_STATE.FAILED) return { ok: true, booking: eb, already: true };
    }
    var ga = m60MemberOf(party, 0), gb = m60MemberOf(party, 1);
    if (!ga || !gb) return { ok: false, reason: 'missing' };
    if (ga.state === 'toExit' || gb.state === 'toExit' || ga.state === 'resume' || gb.state === 'resume') return { ok: false, reason: 'exiting' };
    var cands = m60FindCandidates(party.type);
    for (var ci = 0; ci < cands.length; ci++) {
      var cand = cands[ci];
      /* 가구 상태·예약 재검증 (그 사이 다른 파티가 잡았으면 즉시 탈락) */
      var freeOk = true;
      for (var bi = 0; bi < cand.beds.length; bi++) {
        var inst = cand.beds[bi];
        if (!inst || inst.reserved.length !== 0) { freeOk = false; break; }
        if (inst.state !== 'ready' && inst.state !== 'in_use') { freeOk = false; break; }
        var d = m60Def(inst); if (!d || (d.capacity || 1) < (cand.beds.length === 1 ? 2 : 1)) { freeOk = false; break; }
      }
      if (!freeOk) { M60.stats.overbookBlocked++; continue; }
      /* 멤버별 접근 BFS — 한 명이라도 실패하면 그 후보는 탈락(분리 배정 금지) */
      var pa = m60BFSPath(ga.x, ga.y, cand.zone.id, m60BedForMember(cand, 0)); if (!pa) continue;
      var pb = m60BFSPath(gb.x, gb.y, cand.zone.id, m60BedForMember(cand, 1)); if (!pb) continue;

      /* === RESERVING === */
      var booking = {
        id: 'bk_' + (++M60.seq), partyId: party.id, type: party.type, family: cand.family,
        zoneId: cand.zone.id, roomUid: cand.beds[0].uid, bedUids: cand.beds.map(function (b) { return b.uid; }),
        slotIds: cand.slots.slice(), bedKind: (cand.family === 'queen' ? 'queen' : 'twin'),
        memberIds: [ga.id, gb.id], state: M60_STATE.RESERVING, history: [M60_STATE.RESERVING],
        createdAt: Date.now(), day: G.day + (G.gameTime ? Math.round(G.gameTime / DAY_SECONDS * 10) / 10 : 0),
        fee: 0, baseRate: 0, paid: 0, payCount: 0, checkoutIds: {}, checkoutCount: 0, roomCheckouts: 0, cleanJobs: 0, cleanJobIds: {},
        stayAt: null, doneAt: null, hearts: 0, lines: [], waves: 0, wave: null, tipGiven: false, powerMult: 1.25
      };
      var snapshot = cand.beds.map(function (b) { return { b: b, res: b.reserved.slice(), state: b.state }; });
      try {
        /* 원자 커밋: 두 멤버 id 를 슬롯에 한 번에 넣는다 */
        if (cand.beds.length === 1) {
          var b0 = cand.beds[0];
          b0.reserved = [ga.id, gb.id];
          b0.state = 'in_use';
        } else {
          cand.beds[0].reserved.push(ga.id); cand.beds[0].state = 'in_use';
          cand.beds[1].reserved.push(gb.id); cand.beds[1].state = 'in_use';
        }
        /* 불변식 재검증 — 위반 시 전체 롤백 */
        var bad = false;
        for (var vi = 0; vi < cand.beds.length; vi++) {
          var vb = cand.beds[vi];
          var vdef = m60Def(vb);
          if (vb.reserved.length > (vdef.capacity || 1)) { bad = true; break; }
          for (var ri = 0; ri < vb.reserved.length; ri++) {
            var rid = vb.reserved[ri];
            if (rid !== ga.id && rid !== gb.id) { bad = true; break; }   /* 모르는 손님 합방 금지 */
          }
          if (bad) break;
        }
        if (bad) throw new Error('invariant');
        /* 요금: 객실당 1회 · 2인 파티 ×1.5 (150→225원) */
        var base = roomRate(cand.zone);
        var fee = Math.round(base * 1.5);
        booking.baseRate = base; booking.fee = fee;
        addRevenue('room', fee);
        booking.paid = fee; booking.payCount = 1;
        ga.paid += fee;
        M60.stats.feeTotal += fee;
        M60.stats.lastFee = { base: base, fee: fee, mult: 1.5, zoneId: cand.zone.id, family: cand.family };
        try { addFloat((ga.x + 0.5) * TILE, ga.y * TILE, '+' + fee + '원', '#d9931c'); } catch (eF) {}
        /* 두 멤버 바인딩 */
        m60BindMember(ga, booking, 0, pa);
        m60BindMember(gb, booking, 1, pb);
        booking.state = M60_STATE.RESERVED; booking.history.push(M60_STATE.RESERVED);
        booking.state = M60_STATE.CHECKIN; booking.history.push(M60_STATE.CHECKIN);
        M60.bookings[booking.id] = booking; party.bookingId = booking.id; party.state = 'BOOKED';
        M60.stats.bookings++;
        try { G.stats.checkins++; if (G.stats.uniqueKinds[ga.kindId]) G.stats.returnGuests++; else G.stats.uniqueKinds[ga.kindId] = 1; } catch (eS) {}
        try { checkGoals(); } catch (eG) {}
        m60Evt('book', { id: booking.id, party: party.id, zone: cand.zone.id, family: cand.family, fee: fee });
        return { ok: true, booking: booking };
      } catch (err) {
        /* 롤백: 변경 전 스냅샷 복원 */
        for (var si = 0; si < snapshot.length; si++) { snapshot[si].b.reserved = snapshot[si].res; snapshot[si].b.state = snapshot[si].state; }
        M60.stats.rollbacks++;
        m60Evt('rollback', { cand: cand.family, err: String(err && err.message || err) });
        return { ok: false, reason: 'rollback' };
      }
    }
    return { ok: false, reason: 'noroom' };
  }

  function m60JoinBooking(g, party, bk) {
    /* 두 번째 멤버: 이미 원자 예약된 자기 슬롯에 합류 (결제 0 · 재예약 0) */
    if (g.roomUid) return true;
    var mi = (g.m60 && g.m60.role === 1) ? 1 : 0;
    var zone = zoneById(bk.zoneId);
    var bedUid = bk.bedUids.length === 1 ? bk.bedUids[0] : bk.bedUids[mi];
    var inst = m60InstByUid(bedUid);
    if (!zone || zone.status !== 'valid' || !inst || !inst.reserved || inst.reserved.indexOf(g.id) === -1) {
      m60FailParty(party, 'booking broken');
      return false;
    }
    var pa = m60BFSPath(g.x, g.y, zone.id, inst);
    if (!pa) { m60FailParty(party, 'no path join'); return false; }
    m60BindMember(g, bk, mi, pa);
    try { G.stats.checkins++; if (G.stats.uniqueKinds[g.kindId]) G.stats.returnGuests++; else G.stats.uniqueKinds[g.kindId] = 1; } catch (eS) {}
    try { checkGoals(); } catch (eG) {}
    bk.history.push('JOIN:' + g.id);
    m60Evt('join', { id: bk.id, gid: g.id });
    return true;
  }

  function m60FailParty(party, reason) {
    if (!party) return;
    party.state = 'FAILED';
    var bk = party.bookingId ? M60.bookings[party.bookingId] : null;
    if (bk) {
      /* 예약돼 있던 슬롯 전부 해제 */
      for (var bi = 0; bi < bk.bedUids.length; bi++) {
        var inst = m60InstByUid(bk.bedUids[bi]); if (!inst) continue;
        for (var j = inst.reserved.length - 1; j >= 0; j--) {
          if (party.memberIds.indexOf(inst.reserved[j]) !== -1) inst.reserved.splice(j, 1);
        }
        if (inst.reserved.length === 0 && inst.state === 'in_use') inst.state = 'ready';
      }
      bk.state = M60_STATE.CANCELLED; bk.history.push(M60_STATE.CANCELLED);
    }
    for (var i = 0; i < party.memberIds.length; i++) {
      var m = m60GuestById(party.memberIds[i]); if (!m) continue;
      m.satisfaction = 40;
      m.bubble = '😢 2인실이 없어요'; m.bubbleT = 2.5;
      try { if (m.state === 'checkin' && m.frontUid) { var fd = m60InstByUid(m.frontUid); if (fd) releaseSeat(fd, m.id); } } catch (e0) {}
      try { if (m.state !== 'toExit') startExit(m); } catch (e1) {}
    }
    m60Evt('fail', { party: party.id, reason: reason || '' });
  }

  /* ---------------- 3) guestCheckin / spawnGuest / freeRooms 래핑 ---------------- */
  var __m60OrigGuestCheckin = guestCheckin;
  guestCheckin = function (g) {
    try {
      if (g && g.m60 && g.m60.partyId && M60.parties[g.m60.partyId]) {
        m60Ensure();
        var party = M60.parties[g.m60.partyId];
        var bk = party.bookingId ? M60.bookings[party.bookingId] : null;
        if (bk && (bk.state === M60_STATE.RESERVED || bk.state === M60_STATE.CHECKIN || bk.state === M60_STATE.STAY)) {
          return m60JoinBooking(g, party, bk);
        }
        var res = m60TryBook(party, g);
        if (res.ok) return true;
        M60.stats.bookingFails++;
        m60FailParty(party, res.reason);
        return false;
      }
    } catch (ePC) { m60Evt('checkinErr', { e: String(ePC && ePC.message || ePC) }); }
    return __m60OrigGuestCheckin.apply(this, arguments);
  };

  /* freeRooms: 이미 예약/숙박 중인 침대는 다른 손님에게 절대 내주지 않는다 (모르는 손님 합방 금지) */
  var __m60OrigFreeRooms = freeRooms;
  freeRooms = function () {
    var list = __m60OrigFreeRooms.apply(this, arguments) || [];
    var out = [];
    for (var i = 0; i < list.length; i++) {
      var r = list[i];
      if (!r || !r.inst) continue;
      if (r.inst.reserved && r.inst.reserved.length !== 0) { M60.stats.strangerBlocked++; continue; }
      out.push(r);
    }
    return out;
  };

  function m60SpawnParty(type) {
    if (!m60Ensure()) return null;
    if (!G || !G.guests) return null;
    var cap = 99; try { cap = guestCap(); } catch (e0) {}
    if (G.guests.length + 2 > cap) return null;
    var ga = __m60OrigSpawnGuest(); if (!ga) return null;
    var gb = __m60OrigSpawnGuest();
    if (!gb) { var ix = G.guests.indexOf(ga); if (ix >= 0) G.guests.splice(ix, 1); return null; }
    var pid = 'pt_' + (++M60.seq);
    var party = { id: pid, type: type, size: 2, memberIds: [ga.id, gb.id], createdDay: G.day, bookingId: null, state: 'INCOMING', tipGiven: false, color: m60PartyColor(type) };
    M60.parties[pid] = party;
    ga.m60 = { partyId: pid, role: 0, size: 2, type: type };
    gb.m60 = { partyId: pid, role: 1, size: 2, type: type };
    /* 커플은 같은 계열(등급)로 맞춰 어울리게 · 친구도 비슷한 등급 */
    try { if (ga.kind && gb.kind) { /* base 무작위 유지 */ } } catch (e1) {}
    var greetA = type === 'couple' ? '💕 둘이서 같이 묵을게요' : '🧑‍🤝‍🧑 친구랑 같이 왔어요';
    ga.bubble = greetA; ga.bubbleT = 2.4;
    gb.bubble = type === 'couple' ? '💕 커플이에요' : '🧑‍🤝‍🧑 우리 찰떡 친구'; gb.bubbleT = 2.4;
    M60.stats.spawnedParty++;
    if (type === 'couple') M60.stats.spawnedCouple++; else M60.stats.spawnedFriend++;
    m60Evt('spawnParty', { id: pid, type: type, a: ga.id, b: gb.id });
    return [ga, gb];
  }

  var __m60OrigSpawnGuest = spawnGuest;
  spawnGuest = function () {
    try {
      m60Ensure();
      if (G && G.guests) {
        /* 1인 80% / 2인 20% (커플 60% · 친구 40%) — 유효한 2인실 후보가 있을 때만 */
        if (rng() < 0.20) {
          var type = rng() < 0.60 ? 'couple' : 'friend';
          var cands = m60FindCandidates(type);
          if (cands.length) {
            var pr = m60SpawnParty(type);
            return pr ? pr[0] : null;
          }
          /* 유효 2인실 없음 → 2인 파티를 임의로 1인 분리하지 않고, 일반 1인 손님으로 대체 */
          M60.stats.noRoomDrops++;
        }
      }
    } catch (eSP) {}
    var g = __m60OrigSpawnGuest.apply(this, arguments);
    if (g) M60.stats.spawnedSingle++;
    return g;
  };

  /* ---------------- 4) 체크인 팁 ×1.3 (party 단위 1회 · 계절 배수와 중복 곱 금지) ---------------- */
  try {
    var m60H = (typeof window !== 'undefined') ? window.__HA_M34_H__ : null;
    if (m60H && typeof m60H.checkinDone === 'function') {
      var __m60OrigCheckinDone = m60H.checkinDone;
      m60H.checkinDone = function (g) {
        try {
          if (g && g.m60 && g.m60.partyId && M60.parties[g.m60.partyId]) {
            var party = M60.parties[g.m60.partyId];
            if (g.state !== 'toRoom') return;
            if (party.tipGiven) return;   /* party 단위 1회 */
            party.tipGiven = true;
            var seasonTip = 1; try { if (window.__HA_M59__ && window.__HA_M59__.tipMult) seasonTip = window.__HA_M59__.tipMult(); } catch (eT0) {}
            /* ×1.3 상한 · 계절 배수와 중복 곱 금지 → 1.3 하나만 적용 */
            var tip = Math.round(1 * 1.3 * 100) / 100;
            var s = null;
            for (var i = 0; i < G.staff.length; i++) if (G.staff[i].role === 'reception') { s = G.staff[i]; break; }
            if (!s) return;
            try { __m60OrigCheckinDone(g); } catch (eOrg) {}   /* 기본 팁(계절 1.0~1.05) + XP 지급 */
            /* 기본 팁을 party 팁 1.3 으로 치환(중복 곱 0) */
            var adj = Math.round((tip - seasonTip) * 100) / 100;
            if (s.tips === undefined) s.tips = 0;
            s.tips += adj; G.cash += adj; G.daily.rev.other = (G.daily.rev.other || 0) + adj;
            M60.stats.tips += tip;
            M60.stats.lastTip = { partyId: party.id, tip: tip, seasonTip: seasonTip, adjusted: adj, staffId: s.id };
            m60Evt('tip', { party: party.id, tip: tip });
            return;
          }
        } catch (eT1) {}
        return __m60OrigCheckinDone.apply(this, arguments);
      };
    }
  } catch (eT2) {}

  /* ---------------- 5) 1틱 전처리/후처리: 상태기계·0.5초 시차·청소 1회·연출 ---------------- */
  function m60PreTick(dt) {
    if (!m60Ensure() || !G.guests) return;
    var dts = (typeof dt === 'number' && dt > 0) ? dt : 0;
    if (dts <= 0) return;
    /* 2인 파티 체크아웃 시 객실 청결 감소(-25)는 객실당 1회만 — 두 번째 멤버 체크아웃 직전에 +25 상쇄 */
    var preOut = {};
    for (var i = 0; i < G.guests.length; i++) {
      var g = G.guests[i]; if (!g || !g.m60 || g.state !== 'inRoom') continue;
      if ((g.timer - dts) > 0) continue;
      var bk = m60BookingOfGuest(g); if (!bk) continue;
      if (bk.checkoutIds && bk.checkoutIds[g.id]) continue;
      if (!preOut[bk.id]) preOut[bk.id] = 0;
      var already = 0; for (var k in bk.checkoutIds) if (Object.prototype.hasOwnProperty.call(bk.checkoutIds, k)) already++;
      if (already + preOut[bk.id] >= 1) {
        var z = g.zoneId ? zoneById(g.zoneId) : null;
        if (z) z.clean = z.clean + 25;   /* 같은 틱 동시 퇴실이어도 상쇄되도록 상한 없이 더한다(직후 base -25) */
      }
      preOut[bk.id]++;
    }
  }

  function m60PoseOf(bk, now) {
    /* 퀸/더블 3포즈 로테이션: 0 나란히 → 1 마주보기(+하트) → 2 등 돌리기, 4.5초 간격 */
    var ps = M60.poseState[bk.id]; if (!ps) return null;
    var span = 4.5;
    var idx = Math.floor(Math.max(0, now - ps.stayAt) / span) % 3;
    if (idx !== ps.pose) {
      ps.lastPose = ps.pose; ps.pose = idx; ps.poseAt = now;
      if (idx === 1) { ps.heartUntil = now + 1.4; ps.heartShows++; bk.hearts++; M60.stats.hearts++; M60.stats.lastHeartAt = now; }
      M60.stats.lastPose = { bookingId: bk.id, pose: idx, at: Math.round(now * 100) / 100 };
    }
    return ps;
  }

  function m60Tick(dt) {
    if (!m60Ensure() || !G.guests) return;
    var now = m60Now();
    var i, bk, id;
    for (id in M60.bookings) {
      if (!Object.prototype.hasOwnProperty.call(M60.bookings, id)) continue;
      bk = M60.bookings[id];
      if (bk.state === M60_STATE.CANCELLED || bk.state === M60_STATE.READY) continue;
      /* 멤버 존재 확인 */
      var ga = m60GuestById(bk.memberIds[0]), gb = m60GuestById(bk.memberIds[1]);
      var missing = (!ga || !gb);
      if (missing && bk.state !== M60_STATE.CLEANING && bk.state !== M60_STATE.CHECKOUT) {
        /* 저장 복구·해고 등으로 멤버가 사라짐 → 예약 해제(청소 1회) 후 취소 */
        for (var bi = 0; bi < bk.bedUids.length; bi++) {
          var instC = m60InstByUid(bk.bedUids[bi]); if (!instC) continue;
          for (var j = instC.reserved.length - 1; j >= 0; j--) if (bk.memberIds.indexOf(instC.reserved[j]) !== -1) instC.reserved.splice(j, 1);
          if (instC.reserved.length === 0 && instC.state === 'in_use') instC.state = 'ready';
        }
        bk.state = M60_STATE.CANCELLED; bk.history.push(M60_STATE.CANCELLED);
        continue;
      }
      /* 상태기계: RESERVED/CHECKIN → STAY */
      if (bk.state === M60_STATE.RESERVED || bk.state === M60_STATE.CHECKIN) {
        var aIn = ga && ga.state === 'inRoom', bIn = gb && gb.state === 'inRoom';
        if (aIn && bIn) {
          bk.state = M60_STATE.STAY; bk.history.push(M60_STATE.STAY);
          bk.stayAt = now;
          var ps = M60.poseState[bk.id] = { stayAt: now, pose: -1, lastPose: -1, poseAt: now, heartUntil: 0, heartShows: 0, said2: false, staggered: false, lastW: 0 };
          if (bk.family === 'queen') {
            /* 하트는 퀸/더블만 — 입실 직후 1회 */
            ps.heartUntil = now + 1.5; ps.heartShows = 1;
            bk.hearts++; M60.stats.hearts++; M60.stats.lastHeartAt = now;
            m60PoseOf(bk, now);
          }
          /* 0.5초 시차 기상: 두 번째 멤버 타이머 = 첫 멤버 + 0.5초 */
          if (Math.abs((gb.timer || 0) - ((ga.timer || 0) + 0.5)) > 0.01) {
            var baseT = Math.min(ga.timer || 0, gb.timer || 0);
            ga.timer = baseT; gb.timer = baseT + 0.5; ps.staggered = true;
          }
          /* 대사 1: 입실 직후 — 첫 번째 멤버 */
          var lines = M60_LINES[bk.type] || M60_LINES.couple;
          ga.bubble = lines[0]; ga.bubbleT = 3.6;
          bk.lines.push({ who: ga.id, text: lines[0], at: Math.round(now * 100) / 100 });
          M60.stats.linesSaid++; m60Evt('stay', { id: bk.id, type: bk.type, zone: bk.zoneId });
          continue;
        }
      }
      if (bk.state === M60_STATE.STAY || bk.state === M60_STATE.CHECKIN || bk.state === M60_STATE.CHECKOUT) {
        /* 체크아웃 감지 */
        var members = [ga, gb];
        for (var mi = 0; mi < 2; mi++) {
          var m = members[mi]; if (!m) continue;
          if (m._m60WasInRoom && m.state !== 'inRoom') {
            if (!bk.checkoutIds[m.id]) {
              bk.checkoutIds[m.id] = 1; bk.checkoutCount++; M60.stats.checkouts++;
              bk.history.push('CHECKOUT:' + m.id);
              if (bk.roomCheckouts === 0) { bk.roomCheckouts = 1; bk.state = M60_STATE.CHECKOUT; bk.history.push(M60_STATE.CHECKOUT); }
              /* 트윈: 먼저 일어난 쪽이 남은 친구에게 손 흔들기 */
              if (bk.family !== 'queen' && bk.type === 'friend' && bk.checkoutCount === 1) {
                bk.waves++; bk.wave = { by: m.id, at: now, x: m.x, z: m.y };
                M60.stats.waves++;
                m.waveT = 1.4;
                M60.waveFx.push({ x: m.x, z: m.y, at: now });
                if (M60.waveFx.length > 12) M60.waveFx.shift();
                m60Evt('wave', { booking: bk.id, by: m.id });
              }
            }
          }
        }
        /* STAY 유지 중 연출: 포즈·하트·2번째 대사 */
        if (bk.state === M60_STATE.STAY && bk.stayAt) {
          if (bk.family === 'queen') m60PoseOf(bk, now);
          var ps2 = M60.poseState[bk.id];
          if (ps2 && !ps2.said2 && (now - bk.stayAt) > 5.2) {
            ps2.said2 = true;
            var lines2 = M60_LINES[bk.type] || M60_LINES.couple;
            var gSecond = members[1] || members[0];
            if (gSecond && gSecond.state === 'inRoom') {
              gSecond.bubble = lines2[1]; gSecond.bubbleT = 3.8;
              bk.lines.push({ who: gSecond.id, text: lines2[1], at: Math.round(now * 100) / 100 });
              M60.stats.linesSaid++;
            }
          }
        }
        /* 두 멤버 모두 방에서 나왔는가 → CLEANING */
        if (bk.checkoutCount >= 2 || (!ga && !gb)) {
          if (bk.state !== M60_STATE.CLEANING) {
            bk.state = M60_STATE.CLEANING; bk.history.push(M60_STATE.CLEANING);
            M60.stats.lastEvent = { t: Math.round(now * 100) / 100, txt: 'cleaning', data: { id: bk.id } };
          }
        }
      }
      /* CLEANING: 청소 작업 1회 계수 + 침대가 ready 로 돌아오면 READY */
      if (bk.state === M60_STATE.CLEANING) {
        try {
          for (var ji = 0; ji < G.jobs.length; ji++) {
            var job = G.jobs[ji]; if (!job) continue;
            if (job.kind !== 'clean') continue;
            if (bk.bedUids.indexOf(job.targetUid) === -1) continue;
            if (bk.cleanJobIds[job.id]) continue;
            bk.cleanJobIds[job.id] = 1; bk.cleanJobs++; M60.stats.cleanJobs++;
          }
        } catch (eJ) {}
        var allReady = true;
        for (var ci = 0; ci < bk.bedUids.length; ci++) {
          var bi2 = m60InstByUid(bk.bedUids[ci]);
          if (!bi2) continue;
          if (bi2.reserved.length !== 0 || bi2.state !== 'ready') { allReady = false; break; }
        }
        if (allReady) { bk.state = M60_STATE.READY; bk.doneAt = now; bk.history.push(M60_STATE.READY); m60Evt('ready', { id: bk.id, cleanJobs: bk.cleanJobs }); }
      }
      /* 현재 inRoom 기억(체크아웃 감지용) */
      if (ga) ga._m60WasInRoom = (ga.state === 'inRoom');
      if (gb) gb._m60WasInRoom = (gb.state === 'inRoom');
    }
    /* 웨이브 FX 만료 */
    for (var wi = M60.waveFx.length - 1; wi >= 0; wi--) if (now - M60.waveFx[wi].at > 1.6) M60.waveFx.splice(wi, 1);
    /* party.dialogue first line fallback for entry? (entry lines handled at STAY) */
  }

  try {
    if (typeof updateGuests === 'function') {
      var __m60PrevUpdateGuests = updateGuests;
      updateGuests = function (dt) {
        try { m60PreTick(dt); } catch (e0) {}
        var r = __m60PrevUpdateGuests.apply(this, arguments);
        try { m60Tick(dt); } catch (e1) {}
        return r;
      };
    }
  } catch (eUG60) {}

  /* ---------------- 6) 2인 침대 드로잉 훅 (m52DrawPose → m60DrawBedScene) ---------------- */
  var m60BedFrame = { t: -1, drawn: {} };
  function m60DrawBedGuestPose(a, sp, geo, opt) {
    /* m54DrawBedGuest 와 같은 배치 + 좌우 반전(마주보기/등 돌리기 포즈) */
    var ctx = a.ctx, ppu = a.cam.ppu, sc = ppu / 96;
    var fr = m52GuestFrame(sp.g, 2); if (!m52Has(fr)) return null;
    var im = fr.im, f = fr.f;
    var ek = m52Clamp((sp.phaseT || 0) / 0.38, 0, 1); ek = 1 - Math.pow(1 - ek, 2);
    var k = ((opt && opt.scale) || 1.12) * (0.88 + 0.12 * ek);
    var sc2 = sc * k;
    var dw = f[3] * sc2, dh = f[4] * sc2;
    var breath = (opt && opt.breath) || 0;
    var pHd = m54BedPt(a, geo, geo.aHead, geo.bLane, geo.pl.t + 0.02);
    var pFt = m54BedPt(a, geo, geo.aF, geo.bLane, geo.yd);
    var vx = pFt.x - pHd.x, vy = pFt.y - pHd.y; var vl = Math.hypot(vx, vy) || 1; vx /= vl; vy /= vl;
    var off = (0.48 - 0.48) * dh;
    var mid = { x: pHd.x + vx * off, y: pHd.y + vy * off };
    var theta = Math.atan2(-vx, vy);
    var bobPx = breath * ppu * 0.9;
    var flip = (opt && opt.flip) ? opt.flip : 1;
    ctx.save();
    ctx.translate(mid.x, mid.y + (1 - ek) * 3); ctx.rotate(theta);
    if (flip !== 1) ctx.scale(flip, 1);
    ctx.scale(1 + breath * 0.012, 1 + breath * 0.022);
    ctx.drawImage(im, f[1], f[2], f[3], f[4], -dw / 2, -dh * 0.48 - bobPx * 0.2, dw, dh);
    ctx.restore();
    return { theta: theta, dw: dw, dh: dh, mid: mid };
  }

  function m60BlanketClone(geo, b0, b1) {
    return { inst: geo.inst, w0: geo.w0, h0: geo.h0, alongZ: geo.alongZ, L: geo.L, W: geo.W, aH: geo.aH, aF: geo.aF, bLane: geo.bLane,
      base: geo.base, tier: geo.tier, T: geo.T, ys: geo.ys, yd: geo.yd, sa0: geo.sa0, sa1: geo.sa1, sb0: geo.sb0, sb1: geo.sb1,
      a1: geo.a1, b0: b0, b1: b1, a0: geo.a0, aHead: geo.aHead, pl: geo.pl, pls: geo.pls, sh: geo.sh, rad: geo.rad, curve: geo.curve,
      dhw: geo.dhw, pal: geo.pal, breathe: geo.breathe };
  }

  /* 퀸 공유 이불 가운데 능선(두 사람 사이 솟은 이불 결) */
  function m60DrawSharedRidge(a, geo, col, breathe) {
    var ctx = a.ctx, ppu = a.cam.ppu;
    var midB = (geo.b0 + geo.b1) / 2;
    var yT = geo.yd + (breathe || 0) * 0.004 + 0.012;
    var a0 = geo.a0 + 0.02, a1 = geo.a1 - 0.05;
    var N = 10, pts = [];
    for (var i = 0; i <= N; i++) {
      var k = i / N; var al = a0 + (a1 - a0) * k;
      var wob = Math.sin(k * Math.PI) * 0.040;   /* 가운데가 도톰하게 솟은 능선 */
      pts.push(m54BedPt(a, geo, al, midB, yT + wob * 0.06));
    }
    ctx.save();
    /* 그림자 */
    ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    ctx.strokeStyle = col.fold; ctx.globalAlpha = 0.55; ctx.lineWidth = Math.max(3, ppu * 0.075);
    ctx.beginPath(); ctx.moveTo(pts[0].x, pts[0].y + ppu * 0.02);
    for (var j = 1; j <= N; j++) ctx.lineTo(pts[j].x, pts[j].y + ppu * 0.02);
    ctx.stroke();
    /* 밝은 능선 */
    ctx.strokeStyle = col.hi; ctx.globalAlpha = 0.85; ctx.lineWidth = Math.max(2, ppu * 0.040);
    ctx.beginPath(); ctx.moveTo(pts[0].x, pts[0].y);
    for (var j2 = 1; j2 <= N; j2++) ctx.lineTo(pts[j2].x, pts[j2].y);
    ctx.stroke();
    ctx.restore();
  }

  function m60DrawBedScene(a, sp, breathe) {
    try {
      if (!a || !sp || !sp.inst || !sp.g || !sp.g.m60) return false;
      var party = m60PartyOf(sp.g); if (!party) return false;
      var bk = party.bookingId ? M60.bookings[party.bookingId] : null;
      if (!bk) return false;
      /* 트윈 쌍(서로 다른 싱글 침대 2개): 각 침대는 기존 단독 씬 그대로(m54) — 오버레이/대사만 m60 */
      if (bk.family === 'twinPair') return false;
      var inst = sp.inst;
      if (bk.bedUids.length !== 1 || bk.bedUids[0] !== inst.uid) return false;
      var ga = m60GuestById(bk.memberIds[0]), gb = m60GuestById(bk.memberIds[1]);
      if (!ga || !gb) return false;
      if (ga.state !== 'inRoom' && gb.state !== 'inRoom' && ga.state !== 'toService' && gb.state !== 'toService') return false;
      /* 같은 프레임에 이미 그렸으면 스킵 (두 멤버 spec 이 각각 호출됨) */
      if (m60BedFrame.t !== a.t) { m60BedFrame.t = a.t; m60BedFrame.drawn = {}; }
      if (m60BedFrame.drawn[inst.uid]) return true;
      m60BedFrame.drawn[inst.uid] = 1;

      var sa = m52SpecBed(ga, inst), sb = m52SpecBed(gb, inst);
      sa.g = ga; sb.g = gb; sa.gid = ga.id; sb.gid = gb.id;
      var phA = (sp.g && sp.g.id === ga.id) ? (sp.phaseT || 0) : 0.4;
      sa.phaseT = Math.max(0.4, phA); sb.phaseT = Math.max(0.4, phA);
      var geo0 = m54BedGeo(sa), geo1 = m54BedGeo(sb);
      var col = geo0.pal;
      var now = m60Now();
      var ps = M60.poseState[bk.id] || { pose: 0, stayAt: now, heartUntil: 0 };
      var pose = (bk.family === 'queen') ? ps.pose : 0;
      if (pose < 0) pose = 0;

      /* 시트·드레이프·베개(좌/우 고정 2개) */
      if (geo0.sh !== 2 && geo0.sh !== 3) m54DrawBedDrape(a, geo0, col);
      m54DrawBedSheet(a, geo0, col);
      var brA = Math.sin(now * (Math.PI * 2 / 1.8) + m52NumId(ga) * 0.37);
      var brB = Math.sin(now * (Math.PI * 2 / 1.8) + m52NumId(gb) * 0.37 + 1.3);
      m54DrawBedPillow(a, geo0, geo0.pl, geo0.aHead, geo0.bLane, brA);
      if (geo1.pl && geo1.pl !== geo0.pl) m54DrawBedPillow(a, geo1, geo1.pl, geo1.aHead, geo1.bLane, brB);
      else if (geo1.pl === geo0.pl) {
        /* 한 베개 폭에 두 레인이 매핑된 경우 — 눌림만 두 곳 */
        m54DrawBedPillow(a, geo1, geo1.pl, geo1.aHead, geo1.bLane, brB);
      }

      /* 손님 2명: 퀸은 포즈(나란히/마주보기/등 돌리기)에 따라 좌우 반전 */
      var flipA = 1, flipB = 1;
      if (bk.family === 'queen' && pose === 1) { flipA = -1; flipB = 1; }        /* 마주보기: 가운데로 바라봄 */
      else if (bk.family === 'queen' && pose === 2) { flipA = 1; flipB = -1; }   /* 등 돌리기: 바깥으로 */
      handleGuestDraw(a, sa, geo0, brA, flipA);
      handleGuestDraw(a, sb, geo1, brB, flipB);

      /* 이불 */
      if (geo0.sh !== 3) {
        if (bk.family === 'queen') {
          /* 공유 이불 1장(가운데 능선) */
          var gShared = m60BlanketClone(geo0, geo0.b0, geo0.b1);
          m54DrawBedBlanket(a, gShared, col, brA);
          m60DrawSharedRidge(a, geo0, col, brA);
        } else {
          /* 트윈(연결 침대): 각자 이불 2장 — 가운데를 나눠 절대 공유하지 않는다 */
          var midB = (geo0.b0 + geo0.b1) / 2;
          var gap = 0.030;
          var gL = m60BlanketClone(geo0, geo0.b0, midB - gap), gR = m60BlanketClone(geo0, midB + gap, geo0.b1);
          gL.rad = Math.min(geo0.rad || 0.05, 0.05); gR.rad = gL.rad;
          gL.aHead = geo0.aHead; gL.bLane = geo0.bLane;
          gR.aHead = geo0.aHead; gR.bLane = geo0.bLane;
          m54DrawBedBlanket(a, gL, col, brA);
          m54DrawBedBlanket(a, gR, col, brB);
        }
      }
      /* 기록(테스트/QA) */
      window.__HA_M60_LASTBED__ = { t: a.t, bookingId: bk.id, family: bk.family, pose: pose, sharedBlanket: bk.family === 'queen', twinSplitBlanket: bk.family === 'twinBed', hearts: bk.hearts, shared: bk.family === 'queen' };
      return true;
    } catch (eBD) {
      try { window.__HA_M60_BEDERR__ = String(eBD && eBD.stack || eBD); } catch (e2) {}
      return false;
    }
  }
  function handleGuestDraw(a, sp, geo, breath, flip) {
    /* m54DrawBedGuest 와 같은 규칙: 머리 중심을 베개 눌림 중앙에 */
    var ctx = a.ctx, ppu = a.cam.ppu, sc = ppu / 96;
    var fr = m52GuestFrame(sp.g, 2); if (!m52Has(fr)) return;
    var im = fr.im, f = fr.f;
    var ek = m52Clamp((sp.phaseT || 0) / 0.38, 0, 1); ek = 1 - Math.pow(1 - ek, 2);
    var k = 1.12 * (0.88 + 0.12 * ek);
    var sc2 = sc * k;
    var dw = f[3] * sc2, dh = f[4] * sc2;
    var pHd = m54BedPt(a, geo, geo.aHead, geo.bLane, geo.pl.t + 0.02);
    var pFt = m54BedPt(a, geo, geo.aF, geo.bLane, geo.yd);
    var vx = pFt.x - pHd.x, vy = pFt.y - pHd.y; var vl = Math.hypot(vx, vy) || 1; vx /= vl; vy /= vl;
    var mid = { x: pHd.x, y: pHd.y };
    var theta = Math.atan2(-vx, vy);
    var bobPx = breath * ppu * 0.9;
    ctx.save();
    ctx.translate(mid.x, mid.y + (1 - ek) * 3); ctx.rotate(theta);
    if (flip === -1) ctx.scale(-1, 1);
    ctx.scale(1 + breath * 0.012, 1 + breath * 0.022);
    ctx.drawImage(im, f[1], f[2], f[3], f[4], -dw / 2, -dh * 0.48 - bobPx * 0.2, dw, dh);
    ctx.restore();
  }

  /* ---------------- 7) 오버레이 훅: A→B 교대 💤 · 하트 1회 · 손 흔들기 ---------------- */
  var m60OverlayStat = { frames: 0, heartsDrawn: 0, zzDrawn: 0, waveDrawn: 0, lastHeartAt: 0, last: null };
  function m60BedOverlay(a, sp, t, ctx) {
    try {
      if (!sp || sp.kind !== 'bed' || !sp.g || !sp.g.m60) return false;
      var party = m60PartyOf(sp.g); if (!party) return false;
      var bk = party.bookingId ? M60.bookings[party.bookingId] : null;
      if (!bk) return false;
      var g = sp.g; var ppu = a.cam.ppu;
      var now = m60Now();
      var ps = M60.poseState[bk.id];
      var stayAt = (ps && ps.stayAt) || now;
      m60OverlayStat.frames++;
      /* 💤 A→B 교대: 3초씩 번갈아 한 명씩만 (퀸·트윈 공통) */
      var activeIdx = (Math.floor((now - stayAt) / 3) % 2 === 0) ? 0 : 1;
      var myIdx = (g.m60.role === 1) ? 1 : 0;
      if (myIdx === activeIdx) {
        var hp = a.project(sp.anchor.x, sp.anchor.wy + 0.05, sp.anchor.z);
        for (var k = 0; k < 3; k++) {
          var phq = ((now / 2.9 + k / 3 + m52Hash(m52NumId(g))) % 1 + 1) % 1;
          ctx.save();
          ctx.globalAlpha = Math.sin(phq * Math.PI) * 0.9;
          ctx.font = Math.round((11 + phq * 7) * 1.05) + 'px sans-serif';
          ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
          ctx.fillText('💤', hp.x + 10 + phq * 16 + Math.sin(phq * 6 + k) * 5, hp.y - 2 - phq * 30);
          ctx.restore();
          m60OverlayStat.zzDrawn++;
        }
      }
      /* 하트: 퀸/더블만 · 입실 직후 1회 + 마주보기 전환 시만 (상시 아님) */
      if (bk.family === 'queen' && ps && now < (ps.heartUntil || 0)) {
        var hx = a.project(sp.anchor.x, sp.anchor.wy + 0.20, sp.anchor.z);
        var life = Math.max(0, Math.min(1, (ps.heartUntil - now) / 0.5));
        ctx.save();
        ctx.globalAlpha = 0.95 * life;
        ctx.font = Math.round(13 * ppu / 48) + 'px sans-serif';
        ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillText('💕', hx.x, hx.y - (1.5 - (ps.heartUntil - now)) * 8);
        ctx.restore();
        m60OverlayStat.heartsDrawn++; m60OverlayStat.lastHeartAt = now;
      }
      m60OverlayStat.last = { bookingId: bk.id, family: bk.family, pose: ps ? ps.pose : -1, heartActive: !!(bk.family === 'queen' && ps && now < (ps.heartUntil || 0)), activeZz: activeIdx, twin: bk.family !== 'queen' };
      /* 트윈: 먼저 일어난 쪽 손 흔들기 */
      for (var wi = 0; wi < M60.waveFx.length; wi++) {
        var w = M60.waveFx[wi];
        var age = now - w.at; if (age < 0 || age > 1.5) continue;
        var wp = a.project(w.x + 0.5, 0.9 + age * 0.25, w.z + 0.5);
        ctx.save();
        ctx.globalAlpha = Math.max(0, 1 - age / 1.5);
        ctx.font = Math.round(15 * ppu / 48) + 'px sans-serif';
        ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillText('👋', wp.x + Math.sin(age * 14) * 4, wp.y);
        ctx.restore();
        m60OverlayStat.waveDrawn++;
      }
      return true;
    } catch (eOV) { return false; }
  }
  function m60SayPose(g, spec, ps) {
    /* 2인 파티 침대 포즈 대사는 위 커플/친구 대사로만 (m52 기본 침대 대사 억제) */
    if (g && g.m60 && spec && spec.kind === 'bed') return true;
    return false;
  }

  /* ---------------- 8) HUD · 객실 카드 · 말풍선 색 ---------------- */
  function m60PartyColor(type) { return type === 'friend' ? '#4fa3e0' : '#ff7fa8'; }
  function m60PartyColorOf(partyId) {
    var p = M60.parties[partyId]; return m60PartyColor(p ? p.type : 'couple');
  }
  function m60BubbleStyle(g) {
    if (!g || !g.m60 || !g.m60.partyId) return null;
    var c = m60PartyColorOf(g.m60.partyId);
    return g.m60.type === 'friend'
      ? { border: c, bg: 'rgba(236,247,255,0.97)', color: c, partyId: g.m60.partyId }
      : { border: c, bg: 'rgba(255,239,245,0.97)', color: c, partyId: g.m60.partyId };
  }
  function m60HudInfo() {
    var op = 0, rooms = 0, pax = 0, waitTeams = {}, waitGuests = 0, eat = 0, leaving = 0;
    var roomSet = {};
    try {
      var i;
      for (i = 0; i < G.zones.length; i++) { var z = G.zones[i]; if (z && z.type === 'room' && z.status === 'valid') op++; }
      for (i = 0; i < G.guests.length; i++) {
        var g = G.guests[i]; if (!g) continue;
        if (g.m53cut || String(g.id).indexOf('c53_') === 0) continue;
        var st = g.state;
        if (st === 'toExit' || st === 'resume') { leaving++; continue; }
        if (st === 'toRoom' || st === 'inRoom') {
          var okRes = false, rid = null;
          if (g.roomUid) {
            var inst = m60InstByUid(g.roomUid);
            if (inst && inst.reserved && inst.reserved.indexOf(g.id) !== -1) { okRes = true; rid = String(inst.uid); }
          }
          if (okRes) {
            if (!roomSet[rid]) { roomSet[rid] = 1; }
            pax++;
          }
          continue;
        }
        if (st === 'm51' || st === 'waitServe' || st === 'using' || st === 'toService') { eat++; continue; }
        var key = (g.m60 && g.m60.partyId) ? ('p:' + g.m60.partyId) : ('g:' + g.id);
        if (!waitTeams[key]) waitTeams[key] = 0;
        waitTeams[key]++; waitGuests++;
      }
      rooms = Object.keys(roomSet).length;
      if (rooms > op) rooms = op;
    } catch (e) {}
    var teams = Object.keys(waitTeams).length;
    var text = '🏨' + rooms + '/' + op + (pax > 0 ? ('·👥' + pax + '명') : '') + (teams > 0 ? ('·⏳' + teams + '팀') : '');
    var title = '객실 ' + rooms + '/' + op + ' · 투숙 ' + pax + '명 · 대기 ' + teams + '팀' + (waitGuests > 0 ? ('(' + waitGuests + '명)') : '');
    return { op: op, rooms: rooms, inRoom: rooms, pax: pax, wait: waitGuests, teams: teams, waitGuests: waitGuests, eat: eat, leaving: leaving,
      roomIds: Object.keys(roomSet), text: text, title: title, m58: (typeof window !== 'undefined' && window.__HA_M58__) ? window.__HA_M58__.hud() : null };
  }
  function m60ApplyHud() {
    try {
      if (typeof document === 'undefined') return;
      var el = document.getElementById('guestPill'); if (!el) return;
      var h = m60HudInfo();
      if (el.textContent !== h.text) el.textContent = h.text;
      if (el.title !== h.title) el.title = h.title;
      if (el.setAttribute) {
        el.setAttribute('data-m60', h.rooms + '/' + h.op + '/' + h.pax + '/' + h.teams + '/' + h.waitGuests);
        el.setAttribute('data-m58', h.rooms + '/' + h.op + '/' + h.teams);
      }
    } catch (e) {}
  }
  try {
    if (typeof updateHud === 'function') {
      var __m60PrevHud = updateHud;
      updateHud = function () {
        var r = __m60PrevHud.apply(this, arguments);
        try { m60ApplyHud(); } catch (e0) {}
        return r;
      };
    }
  } catch (eH60) {}

  function m60RoomCardHtml(z) {
    var out = '';
    try {
      var rows = [];
      var beds = [];
      for (var i = 0; i < G.instances.length; i++) {
        var inst = G.instances[i];
        if (!inst || inst.x < z.x1 || inst.x > z.x2 || inst.y < z.y1 || inst.y > z.y2) continue;
        var kind = m60BedKind(inst); if (!kind) continue;
        beds.push({ inst: inst, kind: kind });
        var info = m60BedInfo(inst);
        var partyTag = '';
        if (inst.reserved && inst.reserved.length) {
          var g0 = m60GuestById(inst.reserved[0]);
          var pr = m60PartyOf(g0);
          if (pr) partyTag = pr.type === 'couple' ? ' · 💕 커플' : ' · 🤝 친구';
        }
        rows.push('<div class="m60-roomcard" data-m60bed="' + esc(inst.uid) + '" data-m60kind="' + kind + '" style="margin-top:3px">' +
          info.icon + ' <b>' + info.label + '</b> · 베개 ×' + info.pillows + ' · ' + info.glyphs + ' (' + info.occupied + '/' + info.capacity + ')' + partyTag + '</div>');
      }
      /* 싱글 2개 → 트윈 2인실 가능 표시 */
      var singles = 0; for (var b = 0; b < beds.length; b++) if (beds[b].kind === 'single') singles++;
      var twinNote = '';
      if (singles >= 2) twinNote = '<div class="m60-roomcard-note" style="margin-top:2px">🛌 트윈 · 2인 가능 (싱글 침대 2개 · 각자 이불)</div>';
      var queenNote = '';
      for (var q = 0; q < beds.length; q++) if (beds[q].kind === 'queen') { queenNote = '<div class="m60-roomcard-note" style="margin-top:2px">💕 퀸 · 2인 가능 (공유 이불 · 커플)</div>'; break; }
      out = '<div class="m60-roomcard-wrap" style="margin-top:5px;font-size:11px">' + (rows.join('') || '<div>🛏️ 침대 없음</div>') + twinNote + queenNote + '</div>';
    } catch (e) {}
    return out;
  }
  try {
    var m60H2 = (typeof window !== 'undefined') ? window.__HA_M34_H__ : null;
    if (m60H2 && typeof m60H2.zoneInspectorHtml === 'function') {
      var __m60OrigZoneHtml = m60H2.zoneInspectorHtml;
      m60H2.zoneInspectorHtml = function (z) {
        var base = '';
        try { base = __m60OrigZoneHtml.apply(this, arguments) || ''; } catch (e0) {}
        try { if (z && z.type === 'room') base += m60RoomCardHtml(z); } catch (e1) {}
        return base;
      };
    }
  } catch (eZH) {}

  /* ---------------- 9) 전력 ×1.25 훅 (m59InstRates 가 호출) ---------------- */
  function m60PowerMultForInst(inst) {
    try {
      if (!m60Ensure() || !inst) return 1;
      var z = m60ZoneOf(inst); if (!z || z.type !== 'room') return 1;
      for (var id in M60.bookings) {
        if (!Object.prototype.hasOwnProperty.call(M60.bookings, id)) continue;
        var bk = M60.bookings[id];
        if (bk.zoneId !== z.id) continue;
        if (bk.state === M60_STATE.STAY || bk.state === M60_STATE.CHECKOUT) { M60.stats.powerMultTicks++; return 1.25; }
      }
    } catch (e) {}
    return 1;
  }

  /* ---------------- 10) 콩이 3D 스프라이트 헬퍼 ---------------- */
  var m60KongServeUntil = 0;
  function m60Real() { try { return (typeof performance !== 'undefined' && performance.now) ? performance.now() / 1000 : Date.now() / 1000; } catch (e) { return Date.now() / 1000; } }
  function m60KongBase(s) {
    try {
      /* 서빙 순간(돔 뚜껑 열림) ~0.9초간 kongs:<dir> 프레임 (실시간) */
      var nowR = m60Real();
      if (m60KongServeUntil && nowR < m60KongServeUntil) return 'kongs';
      if (s && s.m60serveUntil && nowR < s.m60serveUntil) return 'kongs';
    } catch (e) {}
    return 'kong';
  }
  function m60KongAnchorTop(dir) {
    try {
      var pm = (typeof M60_KONG_META !== 'undefined' && M60_KONG_META && M60_KONG_META.anchors) ? M60_KONG_META.anchors : null;
      if (!pm) return null;
      var base = m60KongBase(null);
      var a = pm[base + ':' + (dir | 0)] || pm['kong:' + (dir | 0)] || pm['kong:0'];
      return a || null;   /* [u px, 귀 끝 높이 px] — 아틀라스 S=96 기준 */
    } catch (e) { return null; }
  }
  function m60KongDrawStat(o, ppu, syTop) {
    try {
      var met = (typeof M60_KONG_META !== 'undefined' && M60_KONG_META && M60_KONG_META.metrics) ? M60_KONG_META.metrics : null;
      var bv = met ? met.bodyV : 0.93, ev = met ? met.earsV : 1.022;
      var s = (typeof staffById === 'function' && o && o.id) ? staffById(o.id) : null;
      return {
        id: o ? o.id : null, dir: o ? (o.dir | 0) : 0, view: '3d-atlas', source: '3d-atlas', frameKey: o ? o.key : null,
        carrying: !!(s && s.m58carry), domeOpen: m60KongBase(s) === 'kongs' ? 1 : 0,
        x: o ? Math.round(o.sx) : 0, y: Math.round(syTop || 0), ppu: Math.round((ppu || 0) * 10) / 10,
        bodyV: bv, earsV: ev, bodyPx: Math.round(bv * (ppu || 0) * 10) / 10, earsPx: Math.round(ev * (ppu || 0) * 10) / 10,
        footShadow: true, atlas: 'm60_kong_atlas.webp', scale3d: met ? met.scale : 0.74
      };
    } catch (e) { return null; }
  }
  try {
    if (typeof window !== 'undefined' && window.__HA_M58__) {
      var __m60OrigKongEvent = window.__HA_M58__.kongEvent;
      if (typeof __m60OrigKongEvent === 'function') {
        window.__HA_M58__.kongEvent = function (staffId, kind) {
          var r = __m60OrigKongEvent.apply(this, arguments);
          try {
            if (kind === 'serve') {
              m60KongServeUntil = m60Real() + 0.9;
              var s = (typeof staffById === 'function') ? staffById(staffId) : null;
              if (s) s.m60serveUntil = m60KongServeUntil;
            }
          } catch (e) {}
          return r;
        };
      }
    }
  } catch (eKE) {}

  /* ---------------- 11) 공개 API ---------------- */
  try {
    window.__HA_M60__ = {
      build: 'M6.6.5',
      bedKind: m60BedKind,
      bedInfo: m60BedInfo,
      findCandidates: function (type) { return m60FindCandidates(type).map(function (c) { return { zoneId: c.zone.id, family: c.family, bedUids: c.beds.map(function (b) { return b.uid; }), slots: c.slots.slice(), tier: c.tier }; }); },
      spawnParty: function (type) { var r = m60SpawnParty(type || 'couple'); return r ? r.map(function (g) { return g.id; }) : null; },
      partyOf: function (g) { var p = m60PartyOf(g); return p ? JSON.parse(JSON.stringify(p)) : null; },
      bookings: function () { return JSON.parse(JSON.stringify(M60.bookings)); },
      parties: function () { return JSON.parse(JSON.stringify(M60.parties)); },
      bookingOfGuest: function (g) { var bk = m60BookingOfGuest(g); return bk ? JSON.parse(JSON.stringify(bk)) : null; },
      stats: function () { return JSON.parse(JSON.stringify(M60.stats)); },
      events: function () { return M60.events.slice(); },
      reset: function () { m60Reset(); return true; },
      hud: m60HudInfo,
      applyHud: m60ApplyHud,
      powerMultForInst: m60PowerMultForInst,
      partyColor: m60PartyColorOf,
      bubbleStyle: m60BubbleStyle,
      roomCardHtml: function (zoneId) { var z = zoneId ? zoneById(zoneId) : null; return z ? m60RoomCardHtml(z) : ''; },
      lines: function () { return JSON.parse(JSON.stringify(M60_LINES)); },
      overlayStat: function () { return JSON.parse(JSON.stringify(m60OverlayStat)); },
      lastBed: function () { return (typeof window !== 'undefined' && window.__HA_M60_LASTBED__) ? JSON.parse(JSON.stringify(window.__HA_M60_LASTBED__)) : null; },
      bedErr: function () { return (typeof window !== 'undefined' && window.__HA_M60_BEDERR__) ? window.__HA_M60_BEDERR__ : null; },
      kongBase: m60KongBase,
      kongAnchorTop: m60KongAnchorTop,
      kongDrawStat: m60KongDrawStat,
      kongMeta: function () { return (typeof M60_KONG_META !== 'undefined') ? JSON.parse(JSON.stringify(M60_KONG_META)) : null; },
      bookParty: function (pid) { try { var pr = M60.parties[pid]; if (!pr) return { ok: false, reason: 'noparty' }; var r = m60TryBook(pr, null); return { ok: !!r.ok, reason: r.reason || null, bookingId: r.booking ? r.booking.id : null }; } catch (e) { return { ok: false, reason: 'err' }; } },
      freeRooms: function () { try { return freeRooms().map(function (r) { return { uid: r.inst.uid, zoneId: r.zone.id, kind: m60BedKind(r.inst) }; }); } catch (e) { return []; } },
      pathCheck: function (guestId, bedUid, zoneId) { try { var g = m60GuestById(guestId); var b = m60InstByUid(bedUid); if (!g || !b) return false; return !!m60BFSPath(g.x, g.y, zoneId, b); } catch (e) { return false; } },
      forceStayPose: function (bookingId, pose) {
        var ps = M60.poseState[bookingId]; if (!ps) return null;
        ps.pose = pose; ps.heartUntil = (pose === 1 ? m60Now() + 1.4 : 0);
        return { pose: ps.pose, heartUntil: ps.heartUntil };
      },
      poseState: function (bookingId) { return M60.poseState[bookingId] ? JSON.parse(JSON.stringify(M60.poseState[bookingId])) : null; },
      addFloatAt: function (tx, ty, text) { try { addFloat((tx + 0.5) * TILE, ty * TILE, text || '+3원', '#d9931c'); return true; } catch (e) { return false; } },
      /* QA: 두 파티 동시 경합 시도용 — 임의 두 손님을 파티로 묶어 즉시 원자 예약 시도 */
      testTryBook: function (type, gA, gB) {
        m60Ensure();
        var pid = 'pt_t' + (++M60.seq);
        var party = { id: pid, type: type, size: 2, memberIds: [gA.id, gB.id], createdDay: G.day, bookingId: null, state: 'INCOMING' };
        M60.parties[pid] = party;
        gA.m60 = { partyId: pid, role: 0, size: 2, type: type };
        gB.m60 = { partyId: pid, role: 1, size: 2, type: type };
        var res = m60TryBook(party, gA);
        return { ok: !!res.ok, reason: res.reason || null, bookingId: res.booking ? res.booking.id : null };
      }
    };
  } catch (eAPI60) {}
