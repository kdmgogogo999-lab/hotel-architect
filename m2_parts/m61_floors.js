
  /* ==================================================================
   * M6.1 — 1~5층 다층 호텔 + Round 4 P1 마무리 (#476 뮤즈 · #477 GPT)
   *   A. P1: 오프닝 3컷 중 시계/영업 정지(m58 simPaused) · 오프닝 컴팩트/컷3 건너뛰기 제거/안내 글자 ↑
   *          384px HUD 2행 컴팩트(⏳ 대기 팀 포함 잘림 0px) · 3★ 교체 슬롯 연동 + 즉시 Undo
   *   B. 다층: floors[0..4] (1F~5F) · 무손실 마이그레이션(floorId 0) ·
   *          해금 2F 3,000 / 3F 5,000 / 4F 8,000 / 5F 12,000 · 뷰 프리미엄 0/3/6/9/12%
   *          우측 48px 층 전환 레일(44×44 · 0.25s 전환 · 잠긴 층 🔒 + 확인 카드 · 알림 점)
   *          (floor,x,y) BFS/Dijkstra · 계단(3초/층) · 엘리베이터(정원 4 · FIFO · 딩동♪ ▲NF ≤2초)
   *          1F 로비 → 5F 입실 → 결제 → 퇴실 → 청소 job(floorId+zoneId) → 1F 복귀 전체 사이클
   *          전 층 clean<70 자동 청소 job · 5층 도달 축하 카드(계속 플레이)
   * ================================================================== */
  var m61Win = (typeof window !== 'undefined');
  var m61Dom = m61Win && (typeof document !== 'undefined');
  var M61 = {
    ready: false, active: 0, ctx: 0, tgtF: null,
    floors: [], zMap: [], iMap: [], transits: [[], [], [], [], []],
    zoneAll: new Map(), instAll: new Map(),
    unlockCost: [0, 3000, 5000, 8000, 12000],
    viewBonus: [0, 0.03, 0.06, 0.09, 0.12],
    names: ['1F', '2F', '3F', '4F', '5F'],
    unlockLines: [
      '', '짜잔! 2층 문이 열렸어요. 이제 손님을 더 모실 수 있어요 🏨', '벌써 3층이라니, 몽글 호텔이 쑥쑥 크고 있어요!',
      '4층 오픈! 높은 곳에서 보는 노을이 제일 예쁘대요 🌇', '드디어 5층까지! 꼭대기 층 손님은 특별 대우 부탁해요 ✨'],
    unlockBtns: ['', '2층에 방 만들기', '3층 둘러보기', '4층에 방 만들기', '5층 둘러보기'],
    seen5F: false,
    stats: { unlocks: 0, switches: 0, stairRides: 0, elevRides: 0, elevTrips: 0, swapsUndone: 0, autoCleanAll: 0,
      openingFrozen: 0, undoCalls: 0, crossPaths: 0, premiumCharged: 0, unlockBlocked: 0, lastPremium: null },
    elev: { floor: 0, state: 'idle', timer: 0, doorT: 0, target: 0, riders: [], wait: [], display: null, lastDing: null, trips: 0, maxRiders: 0 },
    lastSwapUndo: null, lastUnlock: null, lastUnlockBlock: null, modalFloor: null, modalMode: null,
    railBuilt: false, lastToastAt: 0, toastTimer: null, swapUndoBar: null,
    restoring: false, combined: false,
    integrity: { repairs: 0, lastRepair: null, lastCheck: null, deduped: 0, migrations: 0, lastMigration: null, audits: 0, corruptions: 0, health: null, lastAudit: null, priorGood: null, lastScan: null, lastRestore: null, lastPreRestore: null, lastPreRestoreFail: null, backupKey: 'ha_m651_corrupt_backup', diagKey: null, pinKey: null, pinVerified: false, pinError: null, autosaveBlocked: 0, lastAutosaveBlocked: null }, m654: { pinWrites: 0, pinPreserved: 0, pinFailures: 0, lastPin: null, blockedSaves: 0 },
    test: {}
  };

  /* ---------------- 1-b) M6.51 [P0] 층별 가구 무결성 — UID 중복 0 · floorId 불변식 · 소속 보존 복구 ---------------- */
  var M651_BACKUP_KEY = 'ha_m651_corrupt_backup';
  var M651_BACKUP_META_KEY = 'ha_m651_corrupt_backup_meta';
  /* M6.6.1 [P1 · GPT #554] 슬롯별 immutable 최초 백업 + 슬롯별 최신 진단 — 구 단일 키는 하위 호환 읽기만 */
  var M653_FIRST_PREFIX = 'ha_m653_first_backup_';
  var M653_DIAG_PREFIX = 'ha_m653_latest_diag_';
  var M653_PRE_PREFIX = 'ha_m653_pre_restore_';
  /* M6.6.1 [P0 · 뮤즈 #556 · GPT #557] 복원 후보 핀 고정 + 자동저장 보호 + pre_restore fail-closed */
  var M654_PIN_PREFIX = 'ha_m654_restore_candidate_';
  var M653_LAST_WRITE = null;
  function m654PinKey(sid) { return M654_PIN_PREFIX + (sid || 'legacy'); }
  function m654ReadPin(sid) { return m653ReadJson(m654PinKey(sid)); }
  function m653Index() { try { return JSON.parse(localStorage.getItem('ha_v4_index') || 'null'); } catch (e) { return null; } }
  function m653ActiveSlot() {
    try {
      var idx = m653Index();
      if (!idx || !Array.isArray(idx.slots)) return null;
      var alive = [];
      for (var i = 0; i < idx.slots.length; i++) if (idx.slots[i] && !idx.slots[i].deletedAt) alive.push(idx.slots[i]);
      if (!alive.length) return null;
      for (var k = 0; k < alive.length; k++) if (alive[k].id === idx.activeId) return alive[k];
      return alive[0];
    } catch (e) { return null; }
  }
  function m653KeyNow() { return (M653_LAST_WRITE && M653_LAST_WRITE.key) ? M653_LAST_WRITE.key : M651_BACKUP_KEY; }
  function m653DiagKeyNow() { return (M653_LAST_WRITE && M653_LAST_WRITE.diagKey) ? M653_LAST_WRITE.diagKey : null; }
  function m653Slug() { var s = m653ActiveSlot(); return s ? String(s.id) : 'legacy'; }
  function m653FirstKey(sid) { return M653_FIRST_PREFIX + (sid || 'legacy'); }
  function m653DiagKey(sid) { return M653_DIAG_PREFIX + (sid || 'legacy'); }
  function m653PreKey(sid) { return M653_PRE_PREFIX + (sid || 'legacy'); }
  function m653ReadJson(key) { try { var r = localStorage.getItem(key); return r ? JSON.parse(r) : null; } catch (e) { return null; } }
  function m653WriteJson(key, obj) { try { localStorage.setItem(key, JSON.stringify(obj)); return true; } catch (e) { return false; } }
  /* [P2 · GPT #554] 점검 카드 아이템 내부 코드(SK01 등) → 카탈로그 한글 가구 이름 (없을 때만 코드 폴백) */
  function m653ItemName(id) {
    try { var d = (typeof ITEM_BY_ID !== 'undefined' && id) ? ITEM_BY_ID[id] : null; if (d && d.name) return d.name; } catch (e) {}
    return id ? String(id) : '가구';
  }
  function m653Humanize(text) {
    try {
      return String(text == null ? '' : text).replace(/\b[A-Za-z]{1,4}\d{2,4}\b|bed_\d{3}/g, function (m) {
        try { var d = (typeof ITEM_BY_ID !== 'undefined' && ITEM_BY_ID[m]) ? ITEM_BY_ID[m] : null; return (d && d.name) ? d.name : m; } catch (e) { return m; }
      });
    } catch (e) { return String(text == null ? '' : text); }
  }
  function m653LegacyUsable(leg, sid) {
    if (!leg) return false;
    if (leg.slotId === undefined || leg.slotId === null) return true;   /* 구버전 단일 키 하위 호환 */
    return String(leg.slotId) === String(sid);
  }
  function m61ItemDef(it) { try { return (typeof ITEM_BY_ID !== 'undefined' && it) ? ITEM_BY_ID[it.itemId] : null; } catch (e) { return null; } }
  function m61HintFloorFromRaw(raw, f) {
    try {
      if (!raw) return null;
      var ks = ['ownedFloor', 'ownerFloor', 'homeFloor', 'origFloor', 'srcFloor', 'floorIdx', 'floorIndex', 'floorId', 'floor', 'f'];
      for (var i = 0; i < ks.length; i++) {
        var v = raw[ks[i]];
        if (typeof v === 'number' && isFinite(v) && v >= 0 && v <= 4 && Math.floor(v) === v) return v | 0;
      }
    } catch (e) {}
    return null;
  }
  function m61ZoneAtFor(fl, it) {
    try {
      if (!fl || !fl.zones || !it) return null;
      var def = m61ItemDef(it);
      var allowed = (def && def.allowedZones && def.allowedZones.length) ? def.allowedZones : ['*'];
      var any = (allowed.indexOf('*') !== -1);
      for (var i = 0; i < fl.zones.length; i++) {
        var z = fl.zones[i]; if (!z) continue;
        if (it.x < z.x1 || it.x > z.x2 || it.y < z.y1 || it.y > z.y2) continue;
        if (z.type === 'corridor') { if (any || allowed.indexOf('corridor') !== -1) return z; continue; }
        if (any || allowed.indexOf(z.type) !== -1) return z;
      }
      return null;
    } catch (e) { return null; }
  }
  function m61InstInZone(fl, it) { return !!m61ZoneAtFor(fl, it); }
  function m61ZoneTagCount(fl, z, skipUid, tag) {
    var n = 0;
    try {
      for (var i = 0; i < fl.instances.length; i++) {
        var it = fl.instances[i]; if (!it || it.uid === skipUid) continue;
        if (it.x < z.x1 || it.x > z.x2 || it.y < z.y1 || it.y > z.y2) continue;
        var d = m61ItemDef(it); if (d && d.zoneTags && d.zoneTags.indexOf(tag) !== -1) n++;
      }
    } catch (e) {}
    return n;
  }
  function m61ZoneItemCount(fl, z, skipUid, itemId) {
    var n = 0;
    try {
      for (var i = 0; i < fl.instances.length; i++) {
        var it = fl.instances[i]; if (!it || it.uid === skipUid) continue;
        if (it.itemId !== itemId) continue;
        if (it.x < z.x1 || it.x > z.x2 || it.y < z.y1 || it.y > z.y2) continue;
        n++;
      }
    } catch (e) {}
    return n;
  }
  function m61ZoneSharedTagCount(fl, z, skipUid, tags) {
    var n = 0;
    try {
      for (var i = 0; i < fl.instances.length; i++) {
        var it = fl.instances[i]; if (!it || it.uid === skipUid) continue;
        if (it.x < z.x1 || it.x > z.x2 || it.y < z.y1 || it.y > z.y2) continue;
        var d = m61ItemDef(it); if (!d || !d.zoneTags) continue;
        for (var k = 0; k < tags.length; k++) if (d.zoneTags.indexOf(tags[k]) !== -1) { n++; break; }
      }
    } catch (e) {}
    return n;
  }
  /* 후보 (층, 사본) 별 소속 점수 — 신뢰 소속 정보(힌트) · 구역/시설 유효성 · 필수 가구 결손/중복 · 층 비대화 */
  function m61ScoreOwner(uid, fIdx, it, floors, totals) {
    var fl = floors[fIdx], def = m61ItemDef(it);
    var s = 0, flags = [];
    if (!fl) return { score: -9999, flags: ['no-floor'], zoneValid: false, hint: null };
    var z = m61ZoneAtFor(fl, it);
    var zoneValid = !!z;
    /* 1) 신뢰 소속 힌트: 원본 저장본의 floorId/floor/f/floorIdx · 사본이 지닌 원래 층 속성 */
    var hint = null;
    if (typeof it.hintFloor === 'number' && isFinite(it.hintFloor)) hint = it.hintFloor | 0;
    else if (typeof it.floorId === 'number' && (it.floorId | 0) !== fIdx && (it.floorId | 0) >= 0 && (it.floorId | 0) <= 4) hint = it.floorId | 0;
    if (hint !== null && hint >= 0 && hint < floors.length) {
      if (hint === fIdx) { if (zoneValid) { s += 16; flags.push('hint-match'); } else { s += 8; flags.push('hint-match-invalid'); } }
      else { if (zoneValid) { s -= 14; flags.push('hint-away'); } else { s -= 6; flags.push('hint-away-invalid'); } }
    }
    if (it.hintZoneId) {
      var hz = null;
      try { for (var zi = 0; zi < fl.zones.length; zi++) if (fl.zones[zi] && fl.zones[zi].id === it.hintZoneId) { hz = fl.zones[zi]; break; } } catch (eZ) {}
      if (hz) { if (hz === z) { s += 18; flags.push('hint-zone'); } else { s -= 8; flags.push('hint-zone-away'); } }
    }
    /* 2) 구역 유효성 — 허용 구역(allowedZones)과 일치하는 층인가 */
    if (zoneValid) s += 30; else { s -= 22; flags.push('zone-invalid'); }
    /* 3) 필수 가구 결손/중복 — 객실 침대·프런트·테이블+조리 등 requiredTags 를 이 층이 필요로 하는가 */
    if (zoneValid && def) {
      var zt = null; try { zt = (typeof ZONE_TYPES !== 'undefined' && ZONE_TYPES[z.type]) ? ZONE_TYPES[z.type] : null; } catch (eZT) {}
      var req = (zt && zt.requiredTags) || [];
      var tags = def.zoneTags || [];
      var providedCore = 0;
      for (var ti = 0; ti < req.length; ti++) {
        var tag = req[ti];
        if (tags.indexOf(tag) === -1) continue;
        providedCore++;
        var prov = m61ZoneTagCount(fl, z, uid, tag);
        if (prov === 0) { s += 50; flags.push('core-need:' + tag); }
        else { s -= 42; flags.push('core-dup:' + tag); }
      }
      if (!providedCore) {
        var same = m61ZoneItemCount(fl, z, uid, it.itemId);
        if (same > 0) { s -= 34; flags.push('zone-dup-item'); }
        else {
          var shared = m61ZoneSharedTagCount(fl, z, uid, tags);
          if (shared > 0) { s -= 10; flags.push('zone-tag-shared'); }
          else { s += 8; flags.push('zone-unique-item'); }
        }
      }
    }
    /* 4) 층 전체 크기 이상(오염으로 불어난 층 가중 감점) */
    var tot = 0; try { tot = totals ? totals[fIdx] : (fl.instances ? fl.instances.length : 0); } catch (e4) {}
    s -= Math.min(18, tot * 0.12);
    return { score: Math.round(s * 10) / 10, flags: flags, zoneValid: zoneValid, hint: hint };
  }
  function m61StrongSignal(flags) {
    if (!flags) return false;
    for (var i = 0; i < flags.length; i++) {
      var f = flags[i];
      if (f === 'hint-match' || f === 'hint-match-invalid' || f === 'hint-zone' || f === 'zone-invalid' || f === 'zone-dup-item' || f === 'zone-unique-item') return true;
      if (f.indexOf('core-need') === 0 || f.indexOf('core-dup') === 0) return true;
    }
    return false;
  }
  function m61CopyFullness(it) {
    var n = 0;
    try {
      if (it.state && it.state !== 'free') n += 2;
      if (it.paidPrice) n += 1;
      if (it.paidCost !== undefined) n += 1;
      if (it.reserved && it.reserved.length) n += 2;
      if (it.progress) n += 1;
      if (it.broken) n += 1;
      if (typeof it.floorId === 'number') n += 1;
      if (typeof it.hintFloor === 'number') n += 1;
    } catch (e) {}
    return n;
  }
  function m61CountCrossDup(floors) {
    var seen = {}, dup = 0;
    try {
      for (var f = 0; f < floors.length; f++) {
        var fl = floors[f]; if (!fl || !fl.instances) continue;
        for (var i = 0; i < fl.instances.length; i++) {
          var it = fl.instances[i]; if (!it || !it.uid) continue;
          if (seen[it.uid] !== undefined && seen[it.uid] !== f) dup++;
          else seen[it.uid] = f;
        }
      }
    } catch (e) {}
    return dup;
  }
  function m61CloneFloorsForBackup(floors) {
    try {
      return (floors || []).map(function (fl) {
        if (!fl) return null;
        return { floorId: fl.floorId, level: fl.level, unlocked: !!fl.unlocked,
          zones: (fl.zones || []).slice(), instances: (fl.instances || []).slice() };
      });
    } catch (e) { return null; }
  }
  function m61DedupeFloors(floors, opts) {
    var log = { removed: 0, dedupedSame: 0, floorFix: 0, details: [], counts: [], dupUids: 0, crossRemoved: 0, ambiguous: [], resolved: [], hintMismatch: [], backupNeeded: false, signature: null };
    try {
      if (!floors || !floors.length) return log;
      /* 1) 같은 층 내부 UID 중복 정리 — 정보가 더 온전한 사본 하나만 유지 */
      for (var f = 0; f < floors.length; f++) {
        var fl = floors[f]; if (!fl || !fl.instances) continue;
        var bestIdx = {};
        for (var i = fl.instances.length - 1; i >= 0; i--) {
          var it = fl.instances[i];
          if (!it || !it.uid) { fl.instances.splice(i, 1); log.removed++; continue; }
          var sc = m61CopyFullness(it);
          if (bestIdx[it.uid] === undefined || sc >= bestIdx[it.uid].sc) bestIdx[it.uid] = { sc: sc, idx: i };
        }
        for (var j = fl.instances.length - 1; j >= 0; j--) {
          var itj = fl.instances[j]; if (!itj || !itj.uid) continue;
          if (bestIdx[itj.uid].idx !== j) { fl.instances.splice(j, 1); log.dedupedSame++; }
        }
      }
      /* where[uid] = [{f, it}] */
      var where = {};
      for (var f1 = 0; f1 < floors.length; f1++) {
        var fl1 = floors[f1]; if (!fl1 || !fl1.instances) continue;
        for (var j1 = 0; j1 < fl1.instances.length; j1++) { var u = fl1.instances[j1].uid; (where[u] = where[u] || []).push({ f: f1, it: fl1.instances[j1] }); }
      }
      var totals = floors.map(function (x) { return x && x.instances ? x.instances.length : 0; });
      var owner = {};
      for (var uid in where) {
        if (!Object.prototype.hasOwnProperty.call(where, uid)) continue;
        var cands = where[uid];
        if (cands.length < 2) { owner[uid] = cands[0].f; continue; }
        log.dupUids++;
        var scored = [];
        for (var k = 0; k < cands.length; k++) {
          var c = cands[k];
          var r = m61ScoreOwner(uid, c.f, c.it, floors, totals);
          scored.push({ f: c.f, score: r.score, flags: r.flags, zoneValid: r.zoneValid, hint: r.hint });
        }
        scored.sort(function (a, b) { if (b.score !== a.score) return b.score - a.score; if (totals[a.f] !== totals[b.f]) return totals[a.f] - totals[b.f]; return a.f - b.f; });
        var best = scored[0], second = scored[1] || { score: -9999, flags: [], zoneValid: false };
        var margin = Math.round((best.score - second.score) * 10) / 10;
        var strong = m61StrongSignal(best.flags) || (best.zoneValid && !second.zoneValid);
        var ambiguous = !(margin >= 8 && strong);
        owner[uid] = best.f;
        var rec = { uid: uid, itemId: cands[0].it.itemId, floor: best.f, score: best.score, second: second.score, margin: margin, flags: best.flags, ambiguous: ambiguous, candidates: scored.map(function (x2) { return { f: x2.f, score: x2.score }; }) };
        if (ambiguous) { log.ambiguous.push(rec); log.backupNeeded = true; }
        if (log.resolved.length < 200) log.resolved.push(rec);
      }
      /* 2) 중복 사본 제거 — 판정된 소속 층의 원본만 유지, 다른 층 사본만 제거 */
      for (var f2 = floors.length - 1; f2 >= 0; f2--) {
        var fl2 = floors[f2]; if (!fl2 || !fl2.instances) continue;
        for (var i2 = fl2.instances.length - 1; i2 >= 0; i2--) {
          var it2 = fl2.instances[i2]; if (!it2) continue;
          if (owner[it2.uid] !== f2) {
            fl2.instances.splice(i2, 1); log.removed++; log.crossRemoved++;
            if (log.details.length < 12) log.details.push({ uid: it2.uid, itemId: it2.itemId, from: f2, to: owner[it2.uid] });
          }
        }
      }
      /* 3) floorId 불변식 강제 + 임시 소속 힌트 정리 */
      for (var f3 = 0; f3 < floors.length; f3++) {
        var fl3 = floors[f3]; if (!fl3 || !fl3.instances) continue;
        for (var i3 = 0; i3 < fl3.instances.length; i3++) {
          var it3 = fl3.instances[i3];
          if (it3.floorId !== f3) {
            /* M6.6.1 [P0] 유일 UID(중복 0)인데 소속 floorId 가 실제 배열 층과 다르면 보정 전에 원본 힌트로 기록 — 억지 이동 금지, 감사·백업·안내 대상 */
            if (typeof it3.floorId === 'number' && it3.floorId >= 0 && it3.floorId <= 4 && log.hintMismatch.length < 200) log.hintMismatch.push({ uid: it3.uid, itemId: it3.itemId, floor: f3, hint: it3.floorId | 0, x: it3.x, y: it3.y, src: 'floorId' });
            it3.floorId = f3; log.floorFix++;
          }
          if (typeof it3.hintFloor === 'number' && (it3.hintFloor | 0) !== f3) {
            if (log.hintMismatch.length < 200) log.hintMismatch.push({ uid: it3.uid, itemId: it3.itemId, floor: f3, hint: it3.hintFloor | 0, x: it3.x, y: it3.y, src: 'hint' });
          }
          try { if (it3.hintFloor !== undefined) delete it3.hintFloor; if (it3.hintZoneId !== undefined) delete it3.hintZoneId; } catch (eD) {}
        }
        log.counts.push(fl3.instances.length);
      }
      log.signature = log.dupUids + ':' + log.crossRemoved + ':' + log.ambiguous.length + ':' + log.dedupedSame + ':' + log.floorFix + ':' + log.hintMismatch.length;
      if (log.ambiguous.length) log.backupNeeded = true;
    } catch (e) {}
    return log;
  }
  function m61MigrationRecord(rep, from) {
    return { at: Date.now(), build: 'M6.6.5', from: from || 'unknown', dupUids: rep.dupUids || 0, removed: rep.removed || 0,
      crossRemoved: rep.crossRemoved || 0, dedupedSame: rep.dedupedSame || 0, floorFix: rep.floorFix || 0,
      ambiguous: (rep.ambiguous || []).slice(0, 50).map(function (a) { return { uid: a.uid, itemId: a.itemId, picked: a.floor, candidates: a.candidates, margin: a.margin }; }),
      ambiguousCount: (rep.ambiguous || []).length,
      resolved: (rep.resolved || []).map(function (a) { return { uid: a.uid, itemId: a.itemId, floor: a.floor, score: a.score, second: a.second, ambiguous: a.ambiguous, flags: a.flags }; }),
      details: (rep.details || []).slice(), counts: (rep.counts || []).slice(),
      hintMismatch: (rep.hintMismatch || []).slice(0, 40), hintMismatchCount: (rep.hintMismatch || []).length, backupKey: null };
  }
  function m61WriteCorruptBackup(snap, mig, extra) {
    try {
      if (typeof localStorage === 'undefined') return false;
      mig = mig || {};
      var slot = m653ActiveSlot();
      var slotId = slot ? String(slot.id) : null;
      var skey = slotId || 'legacy';
      var now = mig.at || Date.now();
      var summary = { at: now, from: mig.from || 'restore', dupUids: mig.dupUids || 0, removed: mig.removed || 0, crossRemoved: mig.crossRemoved || 0,
        dedupedSame: mig.dedupedSame || 0, floorFix: mig.floorFix || 0, ambiguousCount: mig.ambiguousCount || (mig.ambiguous ? mig.ambiguous.length : 0), ambiguous: mig.ambiguous || [], counts: mig.counts || [] };
      var firstKey = m653FirstKey(skey);
      var diagKey = m653DiagKey(skey);
      var rec = { version: 1, key: firstKey, slotId: slotId, slotName: slot ? (slot.name || null) : null, build: 'M6.6.5', at: now, source: summary.from, summary: summary };
      if (extra && extra.reason) { rec.reason = extra.reason; summary.reason = extra.reason; }
      if (extra && extra.audit) {
        rec.audit = { summary: extra.audit.summary, issueCount: (extra.audit.issues || []).length, issues: (extra.audit.issues || []).slice(0, 60), signature: extra.audit.signature };
        summary.audit = rec.audit.summary; summary.issueCount = rec.audit.issueCount;
      }
      if (extra && extra.migration) rec.migration = extra.migration;
      if (extra && extra.guidance) rec.guidance = extra.guidance;
      if (snap) rec.snapshot = snap;
      else if (extra && extra.floors) rec.floors = extra.floors;
      /* ① 슬롯별 immutable 최초 백업 — 이미 있으면 절대 덮어쓰지 않는다(firstBackupAt 보존) */
      var existingFirst = m653ReadJson(firstKey);
      var firstWritten = false;
      if (!existingFirst) {
        rec.firstBackupAt = now;
        rec.firstBackupSlotId = slotId;
        var firstBody = null;
        try { firstBody = JSON.stringify(rec); } catch (eS) { firstBody = null; }
        if (firstBody === null || firstBody.length > 900 * 1024) {
          /* 용량 한도 대비 — 원본 전체 대신 m61 층 데이터(원본 가구·구역)만 보존 */
          rec.snapshot = null;
          if (snap && snap.m61) rec.m61Snapshot = snap.m61;
          if (extra && extra.floors) rec.floors = extra.floors;
          try { firstBody = JSON.stringify(rec); } catch (eS2) { firstBody = null; }
        }
        if (firstBody !== null) {
          try { localStorage.setItem(firstKey, firstBody); firstWritten = true; } catch (eW) { firstWritten = false; }
        }
        /* 하위 호환: 구 단일 키 ha_m651_corrupt_backup 은 '아직 없을 때만' 1회 기록 — 매번 덮어쓰지 않음 */
        try {
          if (firstWritten && !localStorage.getItem(M651_BACKUP_KEY)) {
            localStorage.setItem(M651_BACKUP_KEY, firstBody);
            if (!localStorage.getItem(M651_BACKUP_META_KEY)) {
              localStorage.setItem(M651_BACKUP_META_KEY, JSON.stringify({ version: 1, at: now, source: summary.from, reason: rec.reason || null, slotId: slotId, slotName: slot ? (slot.name || null) : null, firstBackupAt: now, audit: rec.audit ? { summary: rec.audit.summary, issueCount: rec.audit.issueCount, signature: rec.audit.signature } : null, summary: summary }));
            }
          }
        } catch (eLeg) {}
      }
      /* ② 슬롯별 최신 진단/메타 — 매 오염 로드 갱신 (다른 슬롯 키는 건드리지 않음) */
      var prevDiag = m653ReadJson(diagKey) || {};
      var firstAt = existingFirst ? (existingFirst.firstBackupAt || existingFirst.at || null) : (firstWritten ? now : null);
      var diag = { version: 1, build: 'M6.6.5', key: diagKey, slotId: slotId, slotName: slot ? (slot.name || null) : null,
        at: now, source: summary.from, reason: rec.reason || (existingFirst && existingFirst.reason) || null,
        firstBackupKey: firstKey, firstBackupAt: firstAt,
        diagCount: (typeof prevDiag.diagCount === 'number' ? prevDiag.diagCount : 0) + 1,
        counts: summary.counts || [], summary: summary,
        audit: rec.audit ? { summary: rec.audit.summary, issueCount: rec.audit.issueCount, signature: rec.audit.signature, issues: (rec.audit.issues || []).slice(0, 8) } : (prevDiag.audit || null),
        lastRestoreAt: prevDiag.lastRestoreAt || null, lastRestoreFrom: prevDiag.lastRestoreFrom || null };
      var okDiag = m653WriteJson(diagKey, diag);
      M653_LAST_WRITE = { at: now, slotId: slotId, key: firstKey, diagKey: diagKey, firstWritten: firstWritten, preservedFirst: !!existingFirst, diagCount: diag.diagCount, diagWritten: okDiag };
      try { M61.integrity.backupKey = firstKey; M61.integrity.diagKey = diagKey; } catch (eI) {}
      return firstWritten || !!existingFirst || okDiag;
    } catch (e) { return false; }
  }
  function m653UpdateCleanDiag(audit) {
    /* 정상 로드 시 — 이미 진단 기록이 있는 슬롯이면 최신 상태만 갱신(최초 백업·진단 횟수는 불변) */
    try {
      var slot = m653ActiveSlot(); var skey = slot ? String(slot.id) : 'legacy';
      var key = m653DiagKey(skey);
      var prev = m653ReadJson(key); if (!prev) return;
      prev.lastCleanAt = Date.now();
      prev.lastCleanAudit = audit ? { signature: audit.signature, counts: audit.counts || [] } : null;
      m653WriteJson(key, prev);
    } catch (e) {}
  }
  function m61ReadBackupMeta() {
    try {
      if (typeof localStorage === 'undefined') return null;
      var slot = m653ActiveSlot(); var sid = slot ? String(slot.id) : 'legacy';
      var first = m653ReadJson(m653FirstKey(sid));
      var diag = m653ReadJson(m653DiagKey(sid));
      if (first) {
        return { version: 1, build: 'M6.6.5', slotId: sid, slotName: slot ? (slot.name || null) : null, legacy: false,
          firstBackupKey: m653FirstKey(sid), firstBackupAt: first.firstBackupAt || first.at || null,
          diagKey: m653DiagKey(sid), diagCount: diag ? (diag.diagCount || 0) : 0,
          at: (diag && diag.at) || first.at || null, source: (diag && diag.source) || first.source || null,
          reason: first.reason || (first.summary && first.summary.reason) || null,
          audit: first.audit ? { summary: first.audit.summary, issueCount: first.audit.issueCount, signature: first.audit.signature } : null,
          summary: first.summary || null,
          latestDiag: diag ? { at: diag.at, source: diag.source, reason: diag.reason || null, diagCount: diag.diagCount || 0, counts: diag.counts || [], lastCleanAt: diag.lastCleanAt || null, lastRestoreAt: diag.lastRestoreAt || null, audit: diag.audit ? { summary: diag.audit.summary, issueCount: diag.audit.issueCount, signature: diag.audit.signature, issues: (diag.audit.issues || []).slice(0, 4) } : null } : null };
      }
      /* 하위 호환: 슬롯별 백업이 없으면 구 단일 키(같은 슬롯이거나 slotId 없는 구버전)만 읽는다 */
      var legRec = m653ReadJson(M651_BACKUP_KEY);
      var legMeta = m653ReadJson(M651_BACKUP_META_KEY);
      if (legRec && m653LegacyUsable(legRec, sid)) {
        var lm = legMeta || {};
        return { version: 1, build: 'M6.6.5', slotId: lm.slotId !== undefined ? lm.slotId : (legRec.slotId !== undefined ? legRec.slotId : null), slotName: slot ? (slot.name || null) : null, legacy: true, legacyKey: M651_BACKUP_KEY,
          firstBackupKey: M651_BACKUP_KEY, firstBackupAt: lm.firstBackupAt || (lm.summary && lm.summary.at) || legRec.at || lm.at || null,
          diagKey: M651_BACKUP_META_KEY, diagCount: 1, at: lm.at || legRec.at || null, source: lm.source || legRec.source || null,
          reason: lm.reason || legRec.reason || null, audit: lm.audit || (legRec.audit ? { summary: legRec.audit.summary, issueCount: legRec.audit.issueCount, signature: legRec.audit.signature } : null),
          summary: lm.summary || legRec.summary || null, latestDiag: null };
      }
      if (legMeta && m653LegacyUsable(legMeta, sid)) {
        return { version: 1, build: 'M6.6.5', slotId: legMeta.slotId !== undefined ? legMeta.slotId : null, slotName: slot ? (slot.name || null) : null, legacy: true, legacyKey: M651_BACKUP_KEY,
          firstBackupKey: M651_BACKUP_KEY, firstBackupAt: legMeta.firstBackupAt || legMeta.at || null, diagKey: M651_BACKUP_META_KEY, diagCount: 1, at: legMeta.at || null,
          source: legMeta.source || null, reason: legMeta.reason || null, audit: legMeta.audit || null, summary: legMeta.summary || null, latestDiag: null };
      }
      return null;
    } catch (e) { return null; }
  }
  function m653ReadFirstBackup() {
    try {
      if (typeof localStorage === 'undefined') return null;
      var slot = m653ActiveSlot(); var sid = slot ? String(slot.id) : 'legacy';
      var first = m653ReadJson(m653FirstKey(sid));
      if (first) return first;
      var leg = m653ReadJson(M651_BACKUP_KEY);
      if (leg && m653LegacyUsable(leg, sid)) return leg;
      return null;
    } catch (e) { return null; }
  }

  /* ==================================================================
   * 1-c) M6.6.1 [P0 · GPT #551] 독립 무결성 감사 m61AuditFloorHealth
   *   중복 UID가 0건이어도 전 층을 검사한다:
   *    ① 층별 가구 소속 불일치 — 신뢰 힌트(원본 floorId/floor/floorIdx) ↔ 실제 배열 층
   *    ② 완성 구역(객실·프런트·식당·바·헬스·댄스·라운지)의 ZONE_TYPES.requiredTags 결손
   *    ③ 저장상 valid 인데 필수 구성 결손·도달 불가인 유령 구역
   *    ④ allowedZones 위반 / 소속 힌트 없는(floorId 없는) 떠돌이 가구
   *   억지 추정 복구(가구 이동·삭제)는 절대 하지 않는다. 오염이면 원본 보존 + 복구 안내만.
   * ================================================================== */
  function m61AuditCoreTags() {
    var out = {};
    try {
      for (var k in ZONE_TYPES) {
        if (!Object.prototype.hasOwnProperty.call(ZONE_TYPES, k)) continue;
        var req = (ZONE_TYPES[k] && ZONE_TYPES[k].requiredTags) || [];
        for (var i = 0; i < req.length; i++) out[req[i]] = k;
      }
    } catch (e) {}
    return out;
  }
  function m61AuditTagCount(fl, z, tag) {
    var n = 0;
    try {
      for (var i = 0; i < fl.instances.length; i++) {
        var it = fl.instances[i]; if (!it) continue;
        if (it.x < z.x1 || it.x > z.x2 || it.y < z.y1 || it.y > z.y2) continue;
        var d = m61ItemDef(it); if (d && d.zoneTags && d.zoneTags.indexOf(tag) !== -1) n++;
      }
    } catch (e) {}
    return n;
  }
  function m61AuditFirstTagUid(fl, z, tag) {
    try {
      for (var i = 0; i < fl.instances.length; i++) {
        var it = fl.instances[i]; if (!it) continue;
        if (it.x < z.x1 || it.x > z.x2 || it.y < z.y1 || it.y > z.y2) continue;
        var d = m61ItemDef(it); if (d && d.zoneTags && d.zoneTags.indexOf(tag) !== -1) return it.uid;
      }
    } catch (e) {}
    return null;
  }
  function m61AuditZoneAtAny(fl, x, y) {
    try {
      if (!fl || !fl.zones) return null;
      for (var i = 0; i < fl.zones.length; i++) {
        var z = fl.zones[i]; if (!z) continue;
        if (x >= z.x1 && x <= z.x2 && y >= z.y1 && y <= z.y2) return z;
      }
    } catch (e) {}
    return null;
  }
  function m61HintMapOf(floors) {
    var m = {};
    try {
      for (var f = 0; f < floors.length; f++) {
        var fl = floors[f]; if (!fl || !fl.instances) continue;
        for (var i = 0; i < fl.instances.length; i++) {
          var it = fl.instances[i]; if (!it || !it.uid) continue;
          m[it.uid] = (typeof it.hintFloor === 'number') ? (it.hintFloor | 0) : null;
        }
      }
    } catch (e) {}
    return m;
  }
  function m61AuditFloorHealth(floors, opts) {
    opts = opts || {};
    var out = { version: 1, build: 'M6.6.5', at: Date.now(), ok: true, corrupt: false, issues: [],
      summary: { floorMismatch: 0, missingRequired: 0, ghostZone: 0, zoneViolation: 0, orphanNoHint: 0, dupUid: 0, misplacedRequired: 0, surplusRequired: 0 },
      counts: [], signature: '' };
    try {
      if (!floors || !floors.length) return out;
      var core = m61AuditCoreTags();
      var hintMap = opts.hintMap || null;
      var hmLog = opts.hintMismatch || [];
      var hmSeen = {};
      var push = function (o) { if (out.issues.length < 80) out.issues.push(o); };
      for (var f0 = 0; f0 < floors.length; f0++) out.counts.push(floors[f0] && floors[f0].instances ? floors[f0].instances.length : 0);
      /* ① 중복 UID(전층) — 있으면 그것도 감사 항목 */
      var seenUid = {};
      for (var f1 = 0; f1 < floors.length; f1++) {
        var fl1 = floors[f1]; if (!fl1 || !fl1.instances) continue;
        for (var i1 = 0; i1 < fl1.instances.length; i1++) {
          var it1 = fl1.instances[i1]; if (!it1 || !it1.uid) continue;
          if (seenUid[it1.uid] !== undefined) {
            out.summary.dupUid++;
            push({ type: 'dup_uid', floor: f1, uid: it1.uid, itemId: it1.itemId, otherFloor: seenUid[it1.uid],
              text: (f1 + 1) + 'F와 ' + ((seenUid[it1.uid] | 0) + 1) + 'F에 같은 가구(' + m653ItemName(it1.itemId) + ')가 중복돼 있어요' });
          } else seenUid[it1.uid] = f1;
        }
      }
      /* ② 신뢰 소속 힌트 불일치 — dedupe 로그 + 아직 남은 hintFloor */
      var addHintIssue = function (e) {
        var k = (e.uid || '') + '|' + e.hint;
        if (hmSeen[k]) return; hmSeen[k] = 1;
        out.summary.floorMismatch++;
        push({ type: 'floor_mismatch', floor: e.floor | 0, hintFloor: e.hint | 0, uid: e.uid, itemId: e.itemId, x: e.x, y: e.y, src: e.src || 'hint',
          itemName: m653ItemName(e.itemId),
          text: ((e.floor | 0) + 1) + 'F에 있는 ' + m653ItemName(e.itemId) + '가 원래 ' + ((e.hint | 0) + 1) + 'F 소속으로 기록돼 있어요' });
      };
      for (var h1 = 0; h1 < hmLog.length; h1++) addHintIssue(hmLog[h1]);
      for (var f2 = 0; f2 < floors.length; f2++) {
        var fl2 = floors[f2]; if (!fl2 || !fl2.instances) continue;
        for (var i2 = 0; i2 < fl2.instances.length; i2++) {
          var it2 = fl2.instances[i2]; if (!it2) continue;
          if (typeof it2.hintFloor === 'number' && (it2.hintFloor | 0) !== f2) addHintIssue({ floor: f2, hint: it2.hintFloor | 0, uid: it2.uid, itemId: it2.itemId, x: it2.x, y: it2.y, src: 'hint' });
        }
      }
      /* ③ allowedZones 위반 · 소속 힌트 없는 떠돌이 가구 */
      for (var f3 = 0; f3 < floors.length; f3++) {
        var fl3 = floors[f3]; if (!fl3 || !fl3.instances) continue;
        for (var i3 = 0; i3 < fl3.instances.length; i3++) {
          var it3 = fl3.instances[i3]; if (!it3) continue;
          var def3 = m61ItemDef(it3); if (!def3) continue;
          var allowed3 = (def3.allowedZones && def3.allowedZones.length) ? def3.allowedZones : ['*'];
          if (allowed3.indexOf('*') !== -1) continue;
          if (m61ZoneAtFor(fl3, it3)) continue;
          var zAny = m61AuditZoneAtAny(fl3, it3.x, it3.y);
          var tags3 = def3.zoneTags || [];
          var isCore3 = false; for (var t3 = 0; t3 < tags3.length; t3++) if (core[tags3[t3]]) { isCore3 = true; break; }
          var hadHint3 = false;
          if (hintMap && hintMap[it3.uid] !== undefined && hintMap[it3.uid] !== null) hadHint3 = true;
          else if (typeof it3.hintFloor === 'number') hadHint3 = true;
          var iss3 = { type: 'zone_violation', floor: f3, uid: it3.uid, itemId: it3.itemId, x: it3.x, y: it3.y, zoneId: zAny ? zAny.id : null, zoneType: zAny ? zAny.type : null, allowed: allowed3.slice(), core: isCore3, noHint: !hadHint3,
            itemName: m653ItemName(it3.itemId),
            text: (f3 + 1) + 'F의 ' + (def3.emoji ? (def3.emoji + ' ') : '') + (def3.name || m653ItemName(it3.itemId)) + '이 ' + (zAny ? ('허용되지 않은 구역(' + zAny.type + ')') : '구역 밖') + '에 있어요' };
          out.summary.zoneViolation++;
          if (!hadHint3 && it3.source !== 'landing') { iss3.orphanNoHint = true; out.summary.orphanNoHint++; }
          push(iss3);
        }
      }
      /* ④ 완성 구역 필수 구성 결손 / 유령 구역 */
      var zoneList = [];
      for (var f4 = 0; f4 < floors.length; f4++) {
        var fl4 = floors[f4]; if (!fl4 || !fl4.zones) continue;
        for (var z4i = 0; z4i < fl4.zones.length; z4i++) if (fl4.zones[z4i]) zoneList.push({ f: f4, z: fl4.zones[z4i], fl: fl4 });
      }
      var findDisplaced = function (tag, z, f) {
        var ev = [];
        for (var q = 0; q < zoneList.length; q++) {
          var e = zoneList[q]; if (e.z === z) continue;
          var zt2 = null; try { zt2 = ZONE_TYPES[e.z.type] || null; } catch (eZT) {}
          var req2 = (zt2 && zt2.requiredTags) || [];
          var cnt2 = m61AuditTagCount(e.fl, e.z, tag);
          if (cnt2 <= 0) continue;
          if (e.z.type === z.type && cnt2 >= 2) {
            ev.push({ kind: 'surplus', floor: e.f, zoneId: e.z.id, zoneType: e.z.type, count: cnt2, uid: m61AuditFirstTagUid(e.fl, e.z, tag) });
          } else if (e.z.type !== z.type && req2.indexOf(tag) === -1) {
            ev.push({ kind: 'misplaced', floor: e.f, zoneId: e.z.id, zoneType: e.z.type, count: cnt2, uid: m61AuditFirstTagUid(e.fl, e.z, tag) });
          } else if (e.f !== f && e.z.type === z.type && e.z.x1 === z.x1 && e.z.y1 === z.y1 && e.z.x2 === z.x2 && e.z.y2 === z.y2) {
            ev.push({ kind: 'coord-match', floor: e.f, zoneId: e.z.id, zoneType: e.z.type, count: cnt2, uid: m61AuditFirstTagUid(e.fl, e.z, tag) });
          }
        }
        for (var ff = 0; ff < floors.length; ff++) {
          var flf = floors[ff]; if (!flf || !flf.instances) continue;
          for (var ii = 0; ii < flf.instances.length; ii++) {
            var itf = flf.instances[ii]; if (!itf) continue;
            var df = m61ItemDef(itf); if (!df || !df.zoneTags || df.zoneTags.indexOf(tag) === -1) continue;
            if (m61AuditZoneAtAny(flf, itf.x, itf.y)) continue;
            ev.push({ kind: 'loose', floor: ff, uid: itf.uid, itemId: itf.itemId, x: itf.x, y: itf.y });
          }
        }
        return ev;
      };
      for (var q1 = 0; q1 < zoneList.length; q1++) {
        var E = zoneList[q1], z = E.z, fl = E.fl, f = E.f;
        var zt1 = null; try { zt1 = ZONE_TYPES[z.type] || null; } catch (eZT1) {}
        if (!zt1) continue;
        var req1 = zt1.requiredTags || [];
        if (!req1.length) continue;
        var missing = [];
        for (var r1 = 0; r1 < req1.length; r1++) if (m61AuditTagCount(fl, z, req1[r1]) === 0) missing.push(req1[r1]);
        var ghost1 = (z.savedStatus === 'valid' || z.savedStatus === 'built' || z.status === 'valid' || z.status === 'built');
        if (!missing.length) {
          if (z.savedStatus === 'valid' && z.status && z.status !== 'valid') {
            out.summary.ghostZone++;
            push({ type: 'ghost_zone', floor: f, zoneId: z.id, zoneType: z.type, reasons: (z.reasonCodes || []).slice(),
              text: (f + 1) + 'F ' + (zt1.name || z.type) + ' 구역이 완성으로 표시돼 있으나 지금은 영업할 수 없어요 (' + ((z.reasonCodes || []).join(', ') || '연결/문 확인') + ')' });
          }
          continue;
        }
        var ev1 = [], evSeen = {};
        for (var m1 = 0; m1 < missing.length; m1++) {
          var ds = findDisplaced(missing[m1], z, f);
          for (var d1 = 0; d1 < ds.length; d1++) {
            var kd = ds[d1].kind + '|' + (ds[d1].zoneId || ds[d1].uid || '');
            if (evSeen[kd]) continue; evSeen[kd] = 1; ev1.push(ds[d1]);
          }
        }
        if (!ghost1 && !ev1.length) continue;   /* 건설 중이거나 사용자가 철거한 경우 — 오탐 금지 */
        out.summary.missingRequired++;
        if (ghost1) out.summary.ghostZone++;
        for (var e1 = 0; e1 < ev1.length; e1++) {
          if (ev1[e1].kind === 'surplus') out.summary.surplusRequired++;
          if (ev1[e1].kind === 'misplaced' || ev1[e1].kind === 'loose') out.summary.misplacedRequired++;
        }
        var tagLabel = missing.map(function (tg) { var lbl = { bed: '침대', front: '프런트', table: '테이블', cook: '조리 설비', barcounter: '바 카운터', spa_core: '스파 시설', gym_equip: '운동 기구', dancehall_core: '무대·플로어', skylounge_core: '전망창·소파' }; return lbl[tg] || tg; }).join('·');
        var zname = z.name || zt1.name || z.type;
        var evTxt = '';
        if (ev1.length) {
          var e0 = ev1[0];
          evTxt = ' — ' + ((e0.floor | 0) + 1) + 'F에 같은 가구가 ' + (e0.kind === 'surplus' ? '여분으로 있어요' : (e0.kind === 'loose' ? '구역 밖에 있어요' : '놓여 있어요'));
        }
        push({ type: 'missing_required', floor: f, zoneId: z.id, zoneType: z.type, zoneName: zname, missing: missing, tagsLabel: tagLabel, ghost: ghost1, evidence: ev1.slice(0, 8),
          text: (f + 1) + 'F ' + zname + '에 필수 가구(' + tagLabel + ')가 없어요' + evTxt });
      }
      out.ok = out.issues.length === 0;
      out.corrupt = !out.ok;
      out.signature = out.summary.floorMismatch + ':' + out.summary.missingRequired + ':' + out.summary.ghostZone + ':' + out.summary.zoneViolation + ':' + out.summary.dupUid + ':' + out.summary.orphanNoHint;
    } catch (eAud) { out.error = String((eAud && eAud.message) || eAud); }
    return out;
  }
  function m61AuditGuidance(audit) {
    var out = [];
    try {
      var iss = (audit && audit.issues) || [];
      for (var i = 0; i < iss.length && out.length < 6; i++) out.push(iss[i].text || '');
      out.push('자동으로 가구를 옮기거나 지우지 않았어요 — 원본 저장본은 ha_m651_corrupt_backup에 안전 보존했어요.');
      out.push('복구 안내: 필수 가구가 빈 구역에는 해당 가구를 직접 다시 놓거나, 구역을 철거 후 다시 지어 주세요. 소속이 어긋난 가구는 원래 층으로 옮겨 주세요.');
    } catch (e) {}
    return out;
  }
  function m61AuditRecord(audit, from, mig) {
    return { at: Date.now(), build: 'M6.6.5', from: from || 'restore', reason: 'unique_uid_corruption', corrupt: !!(audit && audit.corrupt),
      summary: audit ? audit.summary : null, issues: (audit && audit.issues ? audit.issues.slice(0, 60) : []), signature: audit ? audit.signature : '',
      migration: mig ? { dupUids: mig.dupUids || 0, removed: mig.removed || 0, crossRemoved: mig.crossRemoved || 0, ambiguousCount: mig.ambiguousCount || 0 } : null, backupKey: null };
  }
  /* 이전 정상 스냅샷 탐색 — M6.6.1 [P0 · GPT #554] 활성 slotId 의 A/B 버퍼만 · checksum·record.slotId·스키마·이전 시각·감사 전수 검증 */
  function m61ParseSnapState(raw) {
    try {
      if (!raw) return null;
      var o = JSON.parse(raw);
      if (o && typeof o === 'string') o = JSON.parse(o);
      if (o && o.state && typeof o.state === 'string') { o = JSON.parse(o.state); }
      else if (o && o.body && typeof o.body === 'string' && !o.m61) { o = JSON.parse(o.body); }
      return (o && typeof o === 'object' && (o.m61 || o.tiles || o.guests)) ? o : null;
    } catch (e) { return null; }
  }
  function m61SnapshotAuditClean(snap) {
    try {
      if (!snap || !snap.m61 || !snap.m61.floors || !snap.m61.floors.length) return null;
      var cols = (snap.tiles && snap.tiles.w) || 36, rows = (snap.tiles && snap.tiles.h) || 22;
      var dec = m61DecodeFloors(snap.m61, cols, rows);
      var hm = m61HintMapOf(dec.floors);
      var dup = 0, seen = {};
      for (var f = 0; f < dec.floors.length; f++) for (var i = 0; i < dec.floors[f].instances.length; i++) { var u = dec.floors[f].instances[i].uid; if (seen[u] !== undefined) dup++; else seen[u] = 1; }
      if (dup) return null;
      var a = m61AuditFloorHealth(dec.floors, { hintMap: hm, hintMismatch: null });
      if (!a || a.corrupt) return null;
      return { snap: snap, audit: a, counts: dec.floors.map(function (x) { return x.instances.length; }), zones: dec.floors.reduce(function (s, x) { return s + x.zones.length; }, 0) };
    } catch (e) { return null; }
  }
  function m653SnapshotProgress(snap) {
    var out = { day: 0, cash: 0, rooms: 0, zones: 0, unlocked: 0, unlockedFloors: [], counts: [] };
    try {
      out.day = Math.round(Number(snap && snap.day) || 0);
      out.cash = Math.round(Number(snap && snap.cash) || 0);
      var fls = (snap && snap.m61 && snap.m61.floors) || [];
      for (var f = 0; f < fls.length; f++) {
        var fl = fls[f]; if (!fl) continue;
        var insts = fl.instances || [], zs = fl.zones || [];
        out.counts.push(insts.length); out.zones += zs.length;
        for (var i = 0; i < zs.length; i++) if (zs[i] && zs[i].type === 'room') out.rooms++;
        var un = !!fl.unlocked;
        if (snap && snap.m61 && Array.isArray(snap.m61.unlocked)) un = !!snap.m61.unlocked[f];
        if (un) { out.unlocked++; out.unlockedFloors.push((f + 1) + 'F'); }
      }
    } catch (e) {}
    return out;
  }
  /* v4 슬롯 '레코드' 1건 전수 검증 (버퍼 객체·핀 고정 레코드 공통) — 반환: {ok:true, rec, snap, clean, progress} 또는 {ok:false, reason} */
  function m653VerifyV4Record(slot, rec, buf, opts) {
    try {
      if (typeof localStorage === 'undefined') return { ok: false, reason: 'no_storage' };
      if (!slot || !slot.id) return { ok: false, reason: 'no_slot' };
      if (!rec || typeof rec !== 'object') return { ok: false, reason: 'shape' };
      if (rec.schema !== 4) return { ok: false, reason: 'schema' };
      /* 레코드 내부 slotId 는 활성 slotId 와 정확히 일치해야 한다 (불일치·부재 즉시 탈락) */
      if (typeof rec.slotId !== 'string' || rec.slotId !== String(slot.id)) return { ok: false, reason: 'slot_mismatch' };
      if (typeof rec.state !== 'string' || !rec.state.length) return { ok: false, reason: 'state' };
      /* checksum 필수 — 프로젝트 v4 저장본 체크섬 함수(hashStr) 재사용 */
      if (typeof rec.checksum !== 'string' || !rec.checksum.length) return { ok: false, reason: 'checksum_missing' };
      if (typeof hashStr !== 'function' || hashStr(rec.state) !== rec.checksum) return { ok: false, reason: 'checksum_fail' };
      if (typeof rec.revision !== 'number' || !isFinite(rec.revision) || rec.revision < 1 || Math.floor(rec.revision) !== rec.revision) return { ok: false, reason: 'revision_invalid' };
      if (typeof rec.savedAt !== 'number' || !isFinite(rec.savedAt) || rec.savedAt <= 0) return { ok: false, reason: 'saved_at_unknown' };
      var nowMs = (opts && typeof opts.now === 'number') ? opts.now : Date.now();
      if (rec.savedAt > nowMs) return { ok: false, reason: 'saved_at_future' };
      if (typeof slot.revision === 'number' && rec.revision > slot.revision) return { ok: false, reason: 'revision_future' };
      if (typeof slot.updatedAt === 'number' && slot.updatedAt > 0 && rec.savedAt > slot.updatedAt) return { ok: false, reason: 'saved_at_after_index' };
      /* 스키마 버전·기본 구조 검증 */
      var snap = m61ParseSnapState(rec.state);
      if (!snap) return { ok: false, reason: 'snap_parse' };
      if (typeof SCHEMA_VERSION !== 'undefined' && snap.schemaVersion !== SCHEMA_VERSION) return { ok: false, reason: 'schema_version' };
      if (typeof CATALOG_VERSION !== 'undefined' && snap.catalogVersion !== CATALOG_VERSION) return { ok: false, reason: 'catalog_version' };
      if (!snap.tiles || typeof snap.tiles.w !== 'number' || typeof snap.day !== 'number' || typeof snap.cash !== 'number') return { ok: false, reason: 'snap_fields' };
      if (!snap.m61 || snap.m61.version !== 1 || !Array.isArray(snap.m61.floors) || snap.m61.floors.length !== 5) return { ok: false, reason: 'm61_schema' };
      for (var f = 0; f < 5; f++) {
        var fl = snap.m61.floors[f];
        if (!fl || !Array.isArray(fl.instances) || !Array.isArray(fl.zones) || !fl.tiles) return { ok: false, reason: 'floor_fields' };
      }
      /* 감사 통과(corrupt:false) 필수 + 중복 UID 0 */
      var clean = m61SnapshotAuditClean(snap);
      if (!clean || !clean.zones) return { ok: false, reason: 'audit_corrupt' };
      clean.progress = m653SnapshotProgress(snap);
      return { ok: true, rec: rec, snap: snap, clean: clean, progress: clean.progress, buf: (buf || rec.buf || null) };
    } catch (e) { return { ok: false, reason: 'error' }; }
  }
  /* v4 슬롯 버퍼 레코드 1건 전수 검증 — 반환: {ok:true, rec, snap, clean, progress} 또는 {ok:false, reason} */
  function m653VerifyV4SlotRecord(slot, buf, opts) {
    try {
      if (typeof localStorage === 'undefined') return { ok: false, reason: 'no_storage' };
      if (!slot || !slot.id) return { ok: false, reason: 'no_slot' };
      var raw = localStorage.getItem('ha_v4_slot_' + slot.id + '_' + buf);
      if (!raw) return { ok: false, reason: 'missing' };
      var rec; try { rec = JSON.parse(raw); } catch (eJ) { return { ok: false, reason: 'json' }; }
      if (!rec || typeof rec !== 'object') return { ok: false, reason: 'shape' };
      if (rec.schema !== 4) return { ok: false, reason: 'schema' };
      /* 레코드 내부 slotId 는 활성 slotId 와 정확히 일치해야 한다 (불일치·부재 즉시 탈락) */
      if (typeof rec.slotId !== 'string' || rec.slotId !== String(slot.id)) return { ok: false, reason: 'slot_mismatch' };
      if (typeof rec.state !== 'string' || !rec.state.length) return { ok: false, reason: 'state' };
      /* checksum 필수 — 프로젝트 v4 저장본 체크섬 함수(hashStr) 재사용 */
      if (typeof rec.checksum !== 'string' || !rec.checksum.length) return { ok: false, reason: 'checksum_missing' };
      if (typeof hashStr !== 'function' || hashStr(rec.state) !== rec.checksum) return { ok: false, reason: 'checksum_fail' };
      if (typeof rec.revision !== 'number' || !isFinite(rec.revision) || rec.revision < 1 || Math.floor(rec.revision) !== rec.revision) return { ok: false, reason: 'revision_invalid' };
      if (typeof rec.savedAt !== 'number' || !isFinite(rec.savedAt) || rec.savedAt <= 0) return { ok: false, reason: 'saved_at_unknown' };
      var nowMs = (opts && typeof opts.now === 'number') ? opts.now : Date.now();
      if (rec.savedAt > nowMs) return { ok: false, reason: 'saved_at_future' };
      if (typeof slot.revision === 'number' && rec.revision > slot.revision) return { ok: false, reason: 'revision_future' };
      if (typeof slot.updatedAt === 'number' && slot.updatedAt > 0 && rec.savedAt > slot.updatedAt) return { ok: false, reason: 'saved_at_after_index' };
      /* 스키마 버전·기본 구조 검증 */
      var snap = m61ParseSnapState(rec.state);
      if (!snap) return { ok: false, reason: 'snap_parse' };
      if (typeof SCHEMA_VERSION !== 'undefined' && snap.schemaVersion !== SCHEMA_VERSION) return { ok: false, reason: 'schema_version' };
      if (typeof CATALOG_VERSION !== 'undefined' && snap.catalogVersion !== CATALOG_VERSION) return { ok: false, reason: 'catalog_version' };
      if (!snap.tiles || typeof snap.tiles.w !== 'number' || typeof snap.day !== 'number' || typeof snap.cash !== 'number') return { ok: false, reason: 'snap_fields' };
      if (!snap.m61 || snap.m61.version !== 1 || !Array.isArray(snap.m61.floors) || snap.m61.floors.length !== 5) return { ok: false, reason: 'm61_schema' };
      for (var f = 0; f < 5; f++) {
        var fl = snap.m61.floors[f];
        if (!fl || !Array.isArray(fl.instances) || !Array.isArray(fl.zones) || !fl.tiles) return { ok: false, reason: 'floor_fields' };
      }
      /* 감사 통과(corrupt:false) 필수 + 중복 UID 0 */
      var clean = m61SnapshotAuditClean(snap);
      if (!clean || !clean.zones) return { ok: false, reason: 'audit_corrupt' };
      clean.progress = m653SnapshotProgress(snap);
      return { ok: true, rec: rec, snap: snap, clean: clean, progress: clean.progress, buf: buf };
    } catch (e) { return { ok: false, reason: 'error' }; }
  }
  /* M6.6.1 [P0 · GPT #557] 복원 후보 핀 고정 — 검증 통과한 레코드 전체(checksum·slotId·revision·savedAt·state)를 슬롯별 키에 영속 저장
   *  · 이미 검증된 같은/더 높은 유효 revision 핀이 있으면 보존(오염본으로 덮어쓰지 않음)
   *  · 저장 후 재읽기(read-back) + 전수 재검증이 통과해야만 ok:true (fail-closed) */
  function m654PinCandidate(slot, buf, rec, progress) {
    var out = { ok: false, pinned: false, preserved: false, reason: null, key: null, pin: null, meta: null };
    try {
      if (typeof localStorage === 'undefined') { out.reason = 'no_storage'; return out; }
      if (!slot || !slot.id) { out.reason = 'no_slot'; return out; }
      if (!rec || typeof rec.state !== 'string' || typeof rec.checksum !== 'string') { out.reason = 'bad_rec'; return out; }
      var sid = String(slot.id);
      var key = m654PinKey(sid); out.key = key;
      var nowMs = Date.now();
      /* ① 기존 핀 확인 — 검증 통과 + 같거나 더 높은 유효 revision 이면 보존 */
      var existing = null; try { var er = localStorage.getItem(key); existing = er ? JSON.parse(er) : null; } catch (eE) { existing = null; }
      if (existing) {
        var ev = m653VerifyV4Record(slot, existing, existing.buf || buf, { now: nowMs });
        if (ev.ok) {
          var sameNewer = (existing.revision | 0) > (rec.revision | 0) || (((existing.revision | 0) === (rec.revision | 0)) && ((existing.savedAt || 0) >= (rec.savedAt || 0)));
          if (sameNewer) {
            out.ok = true; out.pinned = false; out.preserved = true; out.pin = existing; out.meta = m654MetaOf(sid, existing.buf || buf, existing, ev);
            try { M61.m654.pinPreserved = (M61.m654.pinPreserved || 0) + 1; } catch (eS1) {}
            return out;
          }
        }
      }
      var pin = { version: 1, build: 'M6.6.5', kind: 'restore_candidate', key: key,
        schema: 4, slotId: sid, slotName: slot.name || null, buf: buf,
        revision: rec.revision, savedAt: rec.savedAt, checksum: rec.checksum, state: rec.state,
        pinnedAt: nowMs,
        meta: progress ? { day: progress.day, cash: progress.cash, rooms: progress.rooms, unlocked: progress.unlocked, unlockedFloors: (progress.unlockedFloors || []).slice(), zones: progress.zones, counts: (progress.counts || []).slice() } : null };
      var body = null; try { body = JSON.stringify(pin); } catch (eS) { out.reason = 'pin_json_fail'; return out; }
      try {
        if (typeof localStorage.setItem !== 'function') { out.reason = 'pin_write_fail'; return out; }
        localStorage.setItem(key, body);
      } catch (eW) { out.reason = 'pin_write_fail'; return out; }
      /* ② 저장 후 재읽기(read-back) 검증 — 실패 시 fail-closed */
      var backRaw = null; try { backRaw = localStorage.getItem(key); } catch (eR) { backRaw = null; }
      var back = null; try { back = backRaw ? JSON.parse(backRaw) : null; } catch (eP) { back = null; }
      if (!back || typeof back !== 'object' || back.slotId !== sid || back.revision !== pin.revision || back.savedAt !== pin.savedAt || back.checksum !== pin.checksum || back.state !== pin.state) { out.reason = 'pin_readback_mismatch'; return out; }
      var bv = m653VerifyV4Record(slot, back, back.buf || buf, { now: nowMs });
      if (!bv.ok) { out.reason = 'pin_readback_' + bv.reason; return out; }
      out.ok = true; out.pinned = true; out.pin = back; out.meta = m654MetaOf(sid, back.buf || buf, back, bv);
      try { M61.m654.pinWrites = (M61.m654.pinWrites || 0) + 1; M61.m654.lastPin = { at: nowMs, key: key, buf: buf, revision: pin.revision, savedAt: pin.savedAt, checksum: pin.checksum, readBack: true }; } catch (eS2) {}
      return out;
    } catch (e) { out.reason = 'error'; return out; }
  }
  function m654MetaOf(sid, buf, rec, v) {
    var p = (v && v.progress) || { day: 0, cash: 0, rooms: 0, unlocked: 0, unlockedFloors: [], zones: 0, counts: [] };
    var slot = null; try { slot = m653ActiveSlot(); } catch (eS) {}
    return { source: 'v4', slotId: String(sid), slotName: (slot && String(slot.id) === String(sid) && slot.name) || rec.slotName || null, buf: buf,
      revision: rec.revision, savedAt: rec.savedAt, checksum: rec.checksum || null,
      day: p.day, cash: p.cash, rooms: p.rooms, unlocked: p.unlocked, unlockedFloors: (p.unlockedFloors || []).slice(), zones: p.zones, counts: (p.counts || []).slice(),
      pinned: true, pinKey: m654PinKey(String(sid)) };
  }
  /* M6.6.1 [P0 · GPT #557] 오염 상태 + 복원 후보 존재 중 자동저장(강제 저장 포함) 보호 — 정상 버퍼를 덮어쓰지 않는다 */
  function m654AutosaveGuard() {
    try {
      var h = m654HealthScoped();
      if (!(h && h.corrupt)) return { block: false, reason: null };
      var slot = m653ActiveSlot();
      if (!slot || !slot.id) return { block: true, reason: 'corrupt_no_slot' };
      var sid = String(slot.id);
      var nowMs = Date.now();
      /* ① 핀 고정 후보(검증 통과) */
      var pin = m654ReadPin(sid);
      if (pin) {
        var pv = m653VerifyV4Record(slot, pin, pin.buf, { now: nowMs });
        if (pv.ok) return { block: true, reason: 'corrupt_candidate_protected', candidate: { kind: 'pin', buf: pin.buf, revision: pin.revision, savedAt: pin.savedAt }, pinKey: m654PinKey(sid) };
      }
      /* ② 메모리 후보 */
      if (M61.integrity.priorGood && M61._priorGoodMeta && String(M61._priorGoodMeta.slotId) === sid) {
        return { block: true, reason: 'corrupt_candidate_protected', candidate: { kind: 'priorGood', buf: M61._priorGoodMeta.buf, revision: M61._priorGoodMeta.revision, savedAt: M61._priorGoodMeta.savedAt }, pinKey: m654PinKey(sid) };
      }
      /* ③ 핀 저장 실패 시에도 검증 통과한 정상 버퍼가 있으면 보호(덮어쓰기 금지) */
      for (var b = 0; b < 2; b++) {
        var buf = b === 0 ? 'A' : 'B';
        var v = m653VerifyV4SlotRecord(slot, buf, { now: nowMs });
        if (v.ok) return { block: true, reason: 'corrupt_buffer_protected', candidate: { kind: 'buffer', buf: buf, revision: v.rec.revision, savedAt: v.rec.savedAt }, pinKey: m654PinKey(sid) };
      }
      return { block: false, reason: 'no_candidate' };
    } catch (e) { return { block: false, reason: 'error' }; }
  }
  /* M6.6.1 [P0 · GPT #560] 복원 커밋 read-back 검증 — 실제 저장된 슬롯 버퍼와 ha_v4_index 쌍을 전수 확인
   *  · dump: slotId 일치 · checksum 일치 · revision <= idx.slots[slotId].revision · savedAt <= idx.slots[slotId].updatedAt · audit.corrupt === false
   *  · 어느 하나라도 실패하면 ok:false → restorePriorGood 이 핀·기존 상태를 보존(fail-closed) */
  function m655VerifyCommittedSlot(sid, minRev) {
    try {
      var idx = m653Index();
      if (!idx || !Array.isArray(idx.slots)) return { ok: false, reason: 'index_missing' };
      var slot = null;
      for (var i = 0; i < idx.slots.length; i++) if (idx.slots[i] && String(idx.slots[i].id) === String(sid)) { slot = idx.slots[i]; break; }
      if (!slot) return { ok: false, reason: 'index_slot_missing' };
      if (slot.deletedAt) return { ok: false, reason: 'index_slot_deleted' };
      if (typeof slot.revision !== 'number' || !isFinite(slot.revision) || typeof slot.updatedAt !== 'number' || !(slot.updatedAt > 0)) return { ok: false, reason: 'index_fields' };
      if (typeof minRev === 'number' && slot.revision < minRev) return { ok: false, reason: 'index_revision_stale', idxRevision: slot.revision, minRev: minRev };
      var buf = (slot.buf === 'A' || slot.buf === 'B') ? slot.buf : null;
      if (!buf) return { ok: false, reason: 'index_buf_invalid' };
      var raw = null; try { raw = localStorage.getItem('ha_v4_slot_' + sid + '_' + buf); } catch (eR) { raw = null; }
      if (!raw) return { ok: false, reason: 'buffer_missing', buf: buf };
      var rec = null; try { rec = JSON.parse(raw); } catch (eP) { return { ok: false, reason: 'buffer_json', buf: buf }; }
      /* 전수 검증(slotId·checksum·revision<=idx·savedAt<=idx.updatedAt·스키마·감사 corrupt:false·중복 UID 0) */
      var v = m653VerifyV4Record(slot, rec, buf, { now: Date.now() });
      if (!v.ok) return { ok: false, reason: 'verify_' + v.reason, buf: buf, recRevision: (rec && rec.revision) || null, idxRevision: slot.revision };
      if (!v.clean || !v.clean.audit || v.clean.audit.corrupt !== false) return { ok: false, reason: 'audit_corrupt', buf: buf };
      if (!(typeof rec.revision === 'number' && rec.revision <= slot.revision)) return { ok: false, reason: 'revision_pair', buf: buf };
      if (!(typeof rec.savedAt === 'number' && rec.savedAt <= slot.updatedAt)) return { ok: false, reason: 'saved_at_pair', buf: buf };
      return { ok: true, buf: buf, revision: rec.revision, savedAt: rec.savedAt, checksum: rec.checksum, idxRevision: slot.revision, idxUpdatedAt: slot.updatedAt, counts: v.clean.counts };
    } catch (e) { return { ok: false, reason: 'error' }; }
  }
  function m61SetPriorGood(pg) {
    if (pg && pg.snap && pg.meta) {
      M61._priorGoodSnap = pg.snap;
      M61._priorGoodMeta = pg.meta;
      M61.integrity.priorGood = { source: pg.meta.source, slotId: pg.meta.slotId, slotName: pg.meta.slotName || null, buf: pg.meta.buf, revision: pg.meta.revision, savedAt: pg.meta.savedAt, checksum: pg.meta.checksum || null, counts: pg.counts, zones: pg.zones, day: pg.meta.day, cash: pg.meta.cash, rooms: pg.meta.rooms, unlocked: pg.meta.unlocked, unlockedFloors: pg.meta.unlockedFloors || [], pinned: !!pg.meta.pinned, pinKey: pg.meta.pinKey || null };
      return true;
    }
    M61._priorGoodSnap = null; M61._priorGoodMeta = null; M61.integrity.priorGood = null;
    return false;
  }
  function m61ScanPriorGoodSnapshots(opts) {
    var best = null;
    var log = { slotId: null, checked: 0, rejected: [], reasons: [], pin: null, pinned: null };
    try {
      if (typeof localStorage === 'undefined') { M61.integrity.lastScan = log; return null; }
      var slot = m653ActiveSlot();
      if (!slot || !slot.id) { log.reasons.push('no_active_slot'); M61.integrity.lastScan = log; return null; }
      var sid = String(slot.id);
      log.slotId = sid;
      var nowMs = (opts && typeof opts.now === 'number') ? opts.now : Date.now();
      var pinKeyNow = m654PinKey(sid);
      /* ① 핀 고정 후보 검증(버퍼가 이미 덮어써졌어도 살아남는 후보) */
      var existingPin = null; try { existingPin = m654ReadPin(sid); } catch (ePin) { existingPin = null; }
      if (existingPin) {
        var pinV = m653VerifyV4Record(slot, existingPin, existingPin.buf, { now: nowMs });
        if (pinV.ok) {
          best = { snap: pinV.snap, clean: pinV.clean, rec: existingPin, buf: existingPin.buf, pinned: true, pinKey: pinKeyNow, counts: pinV.clean.counts, zones: pinV.clean.zones, progress: pinV.progress, meta: m654MetaOf(sid, existingPin.buf, existingPin, pinV) };
          log.pin = { key: pinKeyNow, ok: true, revision: existingPin.revision, savedAt: existingPin.savedAt, buf: existingPin.buf, state: 'valid' };
        } else {
          log.pin = { key: pinKeyNow, ok: false, reason: pinV.reason, revision: existingPin.revision || 0, savedAt: existingPin.savedAt || 0, buf: existingPin.buf || null, state: 'invalid' };
        }
      }
      /* ② 활성 슬롯의 A/B 버퍼만 — 타 호텔·타 슬롯 키는 조회조차 하지 않는다 */
      var bestBufV = null, bestBufBuf = null;
      for (var b = 0; b < 2; b++) {
        var buf = b === 0 ? 'A' : 'B';
        var v = m653VerifyV4SlotRecord(slot, buf, { now: nowMs });
        if (!v.ok) { log.rejected.push({ buf: buf, reason: v.reason }); continue; }
        log.checked++;
        var meta = { source: 'v4', slotId: sid, slotName: slot.name || null, buf: buf, revision: v.rec.revision, savedAt: v.rec.savedAt, checksum: v.rec.checksum,
          day: v.progress.day, cash: v.progress.cash, rooms: v.progress.rooms, unlocked: v.progress.unlocked, unlockedFloors: v.progress.unlockedFloors.slice(), zones: v.progress.zones, counts: v.progress.counts.slice() };
        v.clean.meta = meta;
        if (!bestBufV || (meta.savedAt || 0) > (bestBufV.meta.savedAt || 0) || ((meta.savedAt || 0) === (bestBufV.meta.savedAt || 0) && (meta.revision || 0) > (bestBufV.meta.revision || 0))) { bestBufV = v; bestBufBuf = buf; }
      }
      /* ③ 버퍼 후보가 핀보다 새로우면 핀 고정(재읽기 검증 통과 시에만 후보로 인정 · 실패 시 fail-closed) */
      var bufNewer = !!bestBufV && (!best || (bestBufV.clean.meta.savedAt || 0) > (best.meta.savedAt || 0) || ((bestBufV.clean.meta.savedAt || 0) === (best.meta.savedAt || 0) && (bestBufV.clean.meta.revision || 0) > (best.meta.revision || 0)));
      if (bufNewer) {
        var out = m654PinCandidate(slot, bestBufBuf, bestBufV.rec, bestBufV.progress);
        if (out.ok && out.pin) {
          var pv2 = m653VerifyV4Record(slot, out.pin, out.pin.buf || bestBufBuf, { now: nowMs });
          if (pv2.ok) {
            best = { snap: pv2.snap, clean: pv2.clean, rec: out.pin, buf: out.pin.buf || bestBufBuf, pinned: true, pinKey: out.key, counts: pv2.clean.counts, zones: pv2.clean.zones, progress: pv2.progress, meta: out.meta || m654MetaOf(sid, out.pin.buf || bestBufBuf, out.pin, pv2) };
            log.pinned = out.preserved ? 'preserved' : 'written';
            log.pin = { key: out.key, ok: true, revision: out.pin.revision, savedAt: out.pin.savedAt, buf: out.pin.buf || bestBufBuf, state: out.preserved ? 'valid_preserved' : 'written_verified' };
            M61.integrity.pinKey = out.key; M61.integrity.pinVerified = true; M61.integrity.pinError = null;
          } else {
            best = null; log.pinned = 'readback_failed'; log.pin = { key: out.key, ok: false, reason: 'readback_' + pv2.reason }; M61.integrity.pinVerified = false; M61.integrity.pinError = { at: nowMs, reason: 'pin_readback_' + pv2.reason, key: out.key, buf: bestBufBuf, revision: bestBufV.rec.revision }; try { M61.m654.pinFailures = (M61.m654.pinFailures || 0) + 1; } catch (ePF) {}
          }
        } else {
          /* 핀 저장·재읽기 실패 → fail-closed(복원 버튼 비활성) + 안전 안내용 오류 기록, 정상 버퍼는 자동저장 가드가 보호 */
          best = null; log.pinned = 'failed'; log.pin = { key: out.key, ok: false, reason: out.reason };
          M61.integrity.pinVerified = false;
          M61.integrity.pinError = { at: nowMs, reason: out.reason || 'pin_fail', key: out.key, buf: bestBufBuf, revision: bestBufV.rec.revision, savedAt: bestBufV.rec.savedAt };
          try { M61.m654.pinFailures = (M61.m654.pinFailures || 0) + 1; } catch (ePF2) {}
        }
      } else if (best) {
        /* 핀 보존(기존 유효 핀 유지) */
        M61.integrity.pinKey = pinKeyNow; M61.integrity.pinVerified = true; M61.integrity.pinError = null;
        log.pinned = 'preserved';
      } else {
        M61.integrity.pinVerified = false;
      }
      /* 레거시 저장(ha_m1_saveA/B)은 슬롯 귀속을 확인할 수 없으므로 후보에서 제외 (타 호텔 오염 방지) */
    } catch (e) { log.reasons.push('error'); }
    M61.integrity.lastScan = log;
    return best;
  }

  function m61Num(n) { try { return Math.round(Number(n) || 0).toLocaleString(); } catch (e) { return String(Math.round(Number(n) || 0)); } }
  function m61Esc(v) { try { return (typeof esc === 'function') ? esc(v) : String(v == null ? '' : v); } catch (e) { return String(v == null ? '' : v); } }
  function m61Toast(msg) { try { if (typeof showToast === 'function') showToast(msg); } catch (e) {} }
  function m61Cent(v) { return Math.round((Number(v) || 0) * 100) / 100; }
  function m61Now() { try { return (typeof G !== 'undefined' && G && typeof G.gameTime === 'number') ? G.gameTime : 0; } catch (e) { return 0; } }

  /* ---------------- 1) 층 데이터 · 무손실 마이그레이션 ---------------- */
  function m61EmptyTiles(cols, rows) {
    var t = [];
    for (var y = 0; y < rows; y++) { var row = []; for (var x = 0; x < cols; x++) row.push({ floor: 'grass', wall: false, door: false, pf: false, pw: false, pd: false }); t.push(row); }
    return t;
  }
  function m61MakeFloor(floorId, tiles, zones, instances, unlocked) {
    /* M6.2.2 — landed: 이 층에 자동 랜딩(연결 복도·계단 코어)을 이미 보장했는지 */
    return { floorId: floorId, level: floorId + 1, unlocked: !!unlocked, tiles: tiles || [], zones: zones || [], instances: instances || [], camera: null, landed: floorId === 0 };
  }
  function m61EnsureFloorCells(z) {
    if (!z) return;
    if (!z.cells || !z.cells.length || z.cells.length !== ((z.x2 - z.x1 + 1) * (z.y2 - z.y1 + 1))) {
      z.cells = [];
      for (var y = z.y1; y <= z.y2; y++) for (var x = z.x1; x <= z.x2; x++) z.cells.push([x, y]);
    }
    if (!z.area) z.area = z.cells.length;
  }

  /* 모든 층의 좌표 맵 · 전역 조회 맵 · 수직 이동(계단/엘리베이터) 접근칸 재계산 */
  function m61RebuildMaps() {
    M61.zoneAll = new Map(); M61.instAll = new Map();
    M61.zMap = [new Map(), new Map(), new Map(), new Map(), new Map()];
    M61.iMap = [new Map(), new Map(), new Map(), new Map(), new Map()];
    M61.transits = [[], [], [], [], []];
    for (var f = 0; f < 5; f++) {
      var fl = M61.floors[f]; if (!fl) continue;
      var zm = M61.zMap[f], im = M61.iMap[f];
      for (var i = 0; i < fl.zones.length; i++) {
        var z = fl.zones[i]; if (!z) continue;
        z.floorId = f; m61EnsureFloorCells(z);
        for (var c = 0; c < z.cells.length; c++) zm.set(key2(z.cells[c][0], z.cells[c][1]), z.id);
        M61.zoneAll.set(z.id, z);
      }
      for (var k = 0; k < fl.instances.length; k++) {
        var inst = fl.instances[k]; if (!inst) continue;
        if (!ITEM_BY_ID[inst.itemId]) continue;
        inst.floorId = f;
        var cs = instCells(inst);
        for (var ci = 0; ci < cs.length; ci++) im.set(key2(cs[ci][0], cs[ci][1]), inst.uid);
        M61.instAll.set(inst.uid, inst);
        if (inst.itemId === 'COM01' || inst.itemId === 'COM02') {
          var acc = neighborCells(cs);
          /* 건설 중(비계) 계단·엘리베이터도 수직 연결로 인정 — 인부가 올라가 시공할 수 있어야 하므로 (고장만 차단)
           * M6.1.1 — ready: 완공(ready) 전에는 고객 경로·탑승 금지(시공 인력만 임시 허용) */
          M61.transits[f].push({ kind: inst.itemId === 'COM01' ? 'elevator' : 'stairs', inst: inst, uid: inst.uid,
            access: acc, ok: inst.state !== 'broken', ready: inst.state === 'ready' });
        }
      }
    }
    var c = M61.ctx | 0;
    if (M61.floors[c]) m61BindCtxMaps(c);
  }
  function m61BindCtxMaps(f) {
    var fl = M61.floors[f]; if (!fl) return;
    if (typeof G === 'undefined' || !G) return;
    G.tiles = fl.tiles; G.zones = fl.zones; G.instances = fl.instances;
    ZONE_AT = M61.zMap[f]; ZONE_BY_ID = M61.zoneAll;
    INST_AT = M61.iMap[f]; INST_BY_UID = M61.instAll;
  }
  function m61UseFloor(f) {
    f = Math.max(0, Math.min(4, f | 0));
    M61.ctx = f;
    if (!M61.ready || !M61.floors[f]) return;
    m61BindCtxMaps(f);
  }

  /* 현재 단일 층 G → floors[0] 무손실 승격 + 빈 상층 4개 */
  function m61FromG() {
    if (typeof G === 'undefined' || !G) return false;
    var cols = G.cols || 20, rows = G.rows || 16;
    var f0 = m61MakeFloor(0, G.tiles, G.zones, G.instances, true);
    var floors = [f0];
    for (var f = 1; f < 5; f++) floors.push(m61MakeFloor(f, m61EmptyTiles(cols, rows), [], [], false));
    floors[0].landed = true; for (var lf = 1; lf < 5; lf++) floors[lf].landed = false;
    M61.floors = floors;
    M61.active = 0; M61.ctx = 0; M61.ready = true;
    M61.seen5F = false;
    M61.elev = { floor: 0, state: 'idle', timer: 0, doorT: 0, target: 0, riders: [], wait: [], display: null, lastDing: null, trips: 0, maxRiders: 0 };
    M61.elevWait = [];
    G.m61 = { version: 1, active: 0, unlocked: [true, false, false, false, false], seen5F: false };
    m61RebuildMaps(); m61UseFloor(0);
    return true;
  }
  function m61AfterNewGame() {
    try {
      M61.ready = false; M61.floors = []; M61.stats.lastNewAt = Date.now();
      /* M6.6.1 — 새 호텔(새 게임·슬롯 전환)에서는 이전 슬롯의 감사/복원 후보 상태를 승계하지 않는다 */
      M61.integrity.health = null; M61.integrity.healthSlotId = null;
      M61.integrity.lastAudit = null; M61.integrity.pinVerified = false; M61.integrity.pinError = null; M61.integrity.pinKey = null;
      M61._priorGoodSnap = null; M61._priorGoodMeta = null; M61.integrity.priorGood = null;
      M61.integrity.lastAutosaveBlocked = null;
      m61FromG();
      m61RefreshAll();
      m61RailSync();
    } catch (e) {}
  }
  /* M6.6.1 — 감사 결과는 슬롯 종속: 다른 슬롯에서 계산된 감사 결과는 현재 슬롯에 적용하지 않는다 */
  function m654HealthScoped() {
    try {
      var h = M61.integrity.health; if (!h) return null;
      var sid = m653Slug(); var hs = M61.integrity.healthSlotId;
      if (hs && sid && String(hs) !== String(sid)) return null;
      return h;
    } catch (e) { return M61.integrity.health || null; }
  }
  function m61Ensure() {
    if (M61.ready) return true;
    if (typeof G === 'undefined' || !G || !G.tiles) return false;
    return m61FromG();
  }

  /* ---------------- 2) 공간 함수 (층 컨텍스트) ---------------- */
  function m61CanWalk(f, x, y, actor, ignoreGuests) {
    var fl = M61.floors[f]; if (!fl) return false;
    if (x < 0 || y < 0 || x >= G.cols || y >= G.rows) return false;
    var t = fl.tiles[y] && fl.tiles[y][x]; if (!t) return false;
    if (t.wall && !t.door) return false;
    if (M61.iMap[f].has(key2(x, y))) return false;
    if (actor && actor.isGuest) {
      var zid = M61.zMap[f].get(key2(x, y));
      if (zid) {
        var z = M61.zoneAll.get(zid);
        if (z && z.type === 'room' && z.id !== actor.zoneId) {
          /* M6.3 [P0] 체크아웃 직후 g.zoneId=null 이지만 아직 자기 방 안에 서 있는 손님은
             그 방 안에서만 걸어 나올 수 있게 허용한다 (다른 방은 계속 차단 · 벽 교차 0). */
          if (!actor.zoneId && typeof actor.x === 'number' && typeof actor.y === 'number') {
            var oz = M61.zMap[f].get(key2(Math.round(actor.x), Math.round(actor.y)));
            if (oz && oz === zid) return true;
          }
          return false;
        }
      }
    }
    return true;
  }
  /* M6.3 [P0] 벽 뚫기 방지 — 반경 링 탐색은 벽 건너편 칸을 집어 '벽을 통과해 순간이동'할 수 있었다.
     이제 걸어갈 수 있는 칸(canWalk)만 통과하는 BFS로 가장 가까운 도달 가능 칸을 찾는다(벽 교차 0). */
  function m61WalkableNearF(f, x, y, actor) {
    if (m61CanWalk(f, x, y, actor)) return { x: x, y: y };
    if (!M61.floors[f]) return null;
    if (x < 0 || y < 0 || x >= G.cols || y >= G.rows) return null;
    var dirs = [[1, 0], [-1, 0], [0, 1], [0, -1]];
    var seen = {}; var q = [];
    for (var d0 = 0; d0 < 4; d0++) {
      var nx0 = x + dirs[d0][0], ny0 = y + dirs[d0][1];
      if (nx0 < 0 || ny0 < 0 || nx0 >= G.cols || ny0 >= G.rows) continue;
      if (!m61CanWalk(f, nx0, ny0, actor)) continue;
      var k0 = nx0 + ',' + ny0; if (seen[k0]) continue;
      seen[k0] = 1; q.push({ x: nx0, y: ny0, dist: 1 });
    }
    if (!q.length) return null;
    var best = null, bestD = 1e9, qi = 0;
    while (qi < q.length) {
      var c = q[qi++];
      var dd = Math.abs(c.x - x) + Math.abs(c.y - y);
      if (dd < bestD) { bestD = dd; best = c; }
      if (bestD <= 1) break;
      if (c.dist >= 6) continue;
      for (var d2 = 0; d2 < 4; d2++) {
        var ax = c.x + dirs[d2][0], ay = c.y + dirs[d2][1];
        if (ax < 0 || ay < 0 || ax >= G.cols || ay >= G.rows) continue;
        var kk = ax + ',' + ay; if (seen[kk]) continue;
        if (!m61CanWalk(f, ax, ay, actor)) continue;
        seen[kk] = 1; q.push({ x: ax, y: ay, dist: c.dist + 1 });
      }
    }
    return best ? { x: best.x, y: best.y } : null;
  }
  function m61TileCost(f, x, y) {
    var zid = M61.zMap[f].get(key2(x, y));
    if (zid) { var z = M61.zoneAll.get(zid); if (z) { if (z.type === 'corridor') return 1; if (z.type === 'room') return 4; return 2; } }
    return 2;
  }

  /* 같은 층 Dijkstra (복도 우선 · 방 관통 회피) — ctx/대상 층 지정 */
  /* M6.3 [P0] 목표 타일 예외는 '벽 타일'만 금지 — 가구·존 규칙으로 canWalk 가 막힌 목표는 기존처럼 허용 */
  function m61GoalOk(f, x, y) {
    if (x < 0 || y < 0 || x >= G.cols || y >= G.rows) return false;
    var fl = M61.floors[f]; if (!fl) return false;
    var t = fl.tiles[y] && fl.tiles[y][x]; if (!t) return false;
    if (t.wall && !t.door) return false;
    return true;
  }
  function m61DijkstraFloor(f, sx, sy, tx, ty, actor) {
    if (sx === tx && sy === ty) return [];
    var W = G.cols, H = G.rows, N = W * H;
    var start = sy * W + sx, goal = ty * W + tx;
    var dist = new Float64Array(N); dist.fill(Infinity);
    var prev = new Int32Array(N); prev.fill(-1);
    var hD = [], hN = [];
    function hpush(d, n) { var i = hD.length; hD.push(d); hN.push(n); while (i > 0) { var p = (i - 1) >> 1; if (hD[p] <= hD[i]) break; var td = hD[p]; hD[p] = hD[i]; hD[i] = td; var tn = hN[p]; hN[p] = hN[i]; hN[i] = tn; i = p; } }
    function hpop() { var d0 = hD[0], n0 = hN[0]; var ld = hD.pop(), ln = hN.pop(); if (hD.length) { hD[0] = ld; hN[0] = ln; var i = 0; for (;;) { var l = i * 2 + 1, r = l + 1, m = i; if (l < hD.length && hD[l] < hD[m]) m = l; if (r < hD.length && hD[r] < hD[m]) m = r; if (m === i) break; var td = hD[m]; hD[m] = hD[i]; hD[i] = td; var tn = hN[m]; hN[m] = hN[i]; hN[i] = tn; i = m; } } return [d0, n0]; }
    dist[start] = 0; prev[start] = start; hpush(0, start);
    while (hD.length) {
      var top = hpop(); var cur = top[1]; if (top[0] > dist[cur]) continue; if (cur === goal) break;
      var cx = cur % W, cy = (cur - cx) / W;
      for (var di = 0; di < 4; di++) {
        var nx = cx + DIRS[di][0], ny = cy + DIRS[di][1];
        if (nx < 0 || ny < 0 || nx >= W || ny >= H) continue;
        var nk = ny * W + nx; if (!m61CanWalk(f, nx, ny, actor) && !(nk === goal && m61GoalOk(f, nx, ny))) continue;
        var nd = dist[cur] + m61TileCost(f, nx, ny);
        if (nd < dist[nk]) { dist[nk] = nd; prev[nk] = cur; hpush(nd, nk); }
      }
    }
    if (dist[goal] === Infinity) return null;
    var path = []; var k = goal;
    while (k !== start) { var kx = k % W, ky = (k - kx) / W; path.push({ x: kx, y: ky }); k = prev[k]; }
    path.reverse();
    return path;
  }

  /* (floor,x,y) 다층 Dijkstra — 수직 이동은 계단(비용 8)·엘리베이터(비용 4) */
  function m61DijkstraMulti(fromF, sx, sy, toF, tx, ty, actor) {
    var W = G.cols, H = G.rows, N = W * H, NF = 5;
    var start = fromF * N + sy * W + sx, goal = toF * N + ty * W + tx;
    if (start === goal) return [];
    var dist = new Float64Array(NF * N); dist.fill(Infinity);
    var prev = new Int32Array(NF * N); prev.fill(-1);
    var pKind = new Array(NF * N);
    var hD = [], hN = [];
    function hpush(d, n) { var i = hD.length; hD.push(d); hN.push(n); while (i > 0) { var p = (i - 1) >> 1; if (hD[p] <= hD[i]) break; var td = hD[p]; hD[p] = hD[i]; hD[i] = td; var tn = hN[p]; hN[p] = hN[i]; hN[i] = tn; i = p; } }
    function hpop() { var d0 = hD[0], n0 = hN[0]; var ld = hD.pop(), ln = hN.pop(); if (hD.length) { hD[0] = ld; hN[0] = ln; var i = 0; for (;;) { var l = i * 2 + 1, r = l + 1, m = i; if (l < hD.length && hD[l] < hD[m]) m = l; if (r < hD.length && hD[r] < hD[m]) m = r; if (m === i) break; var td = hD[m]; hD[m] = hD[i]; hD[i] = td; var tn = hN[m]; hN[m] = hN[i]; hN[i] = tn; i = m; } } return [d0, n0]; }
    dist[start] = 0; prev[start] = start; hpush(0, start);
    while (hD.length) {
      var top = hpop(); var cur = top[1]; if (top[0] > dist[cur]) continue; if (cur === goal) break;
      var f = Math.floor(cur / N), rem = cur - f * N, cx = rem % W, cy = (rem - cx) / W;
      for (var di = 0; di < 4; di++) {
        var nx = cx + DIRS[di][0], ny = cy + DIRS[di][1];
        if (nx < 0 || ny < 0 || nx >= W || ny >= H) continue;
        var nk = f * N + ny * W + nx; if (!m61CanWalk(f, nx, ny, actor) && !(nk === goal && m61GoalOk(f, nx, ny))) continue;
        var nd = dist[cur] + m61TileCost(f, nx, ny);
        if (nd < dist[nk]) { dist[nk] = nd; prev[nk] = cur; pKind[nk] = null; hpush(nd, nk); }
      }
      /* 수직 이동: 이 칸이 계단/엘리베이터 접근칸이면 위·아래 층의 접근칸으로 */
      var trs = M61.transits[f];
      for (var ti = 0; ti < trs.length; ti++) {
        var tr = trs[ti]; if (!m61CanUseTransit(tr, actor)) continue;
        var isAcc = false;
        for (var ai = 0; ai < tr.access.length; ai++) if (tr.access[ai][0] === cx && tr.access[ai][1] === cy) { isAcc = true; break; }
        if (!isAcc) continue;
        var vcost = tr.kind === 'elevator' ? 4 : 8;
        for (var dv = -1; dv <= 1; dv += 2) {
          var f2 = f + dv; if (f2 < 0 || f2 > 4) continue;
          if (!M61.floors[f2] || !M61.floors[f2].unlocked) continue;
          var trs2 = M61.transits[f2];
          for (var tj = 0; tj < trs2.length; tj++) {
            var tr2 = trs2[tj]; if (!m61CanUseTransit(tr2, actor)) continue;
            for (var aj = 0; aj < tr2.access.length; aj++) {
              var ax = tr2.access[aj][0], ay = tr2.access[aj][1];
              if (!m61CanWalk(f2, ax, ay, actor) && !(f2 === toF && ax === tx && ay === ty && m61GoalOk(f2, ax, ay))) continue;
              var nk2 = f2 * N + ay * W + ax;
              var nd2 = dist[cur] + vcost;
              if (nd2 < dist[nk2]) { dist[nk2] = nd2; prev[nk2] = cur; pKind[nk2] = tr.kind; hpush(nd2, nk2); }
            }
          }
        }
      }
    }
    if (dist[goal] === Infinity) return null;
    /* 경로 복원: 층이 바뀌는 스텝에 link 종류를 단다 */
    var nodes = []; var k = goal;
    while (k !== start) { nodes.push({ k: k, kind: pKind[k] || null }); k = prev[k]; }
    nodes.reverse();
    var out = [];
    var curF = fromF;
    for (var i = 0; i < nodes.length; i++) {
      var nd = nodes[i], nf = Math.floor(nd.k / N), nr = nd.k - nf * N, nx2 = nr % W, ny2 = (nr - nx2) / W;
      if (nf !== curF) { out.push({ x: nx2, y: ny2, f: nf, link: nd.kind === 'elevator' ? 'elevator' : 'stairs', fromF: curF }); curF = nf; }
      else out.push({ x: nx2, y: ny2 });
    }
    M61.stats.crossPaths++;
    return out;
  }

  function m61FindPath(fromF, sx, sy, toF, tx, ty, actor) {
    if (!M61.ready) return null;
    if (!inBounds(sx, sy) || !inBounds(tx, ty)) return null;
    if (fromF === toF) return m61DijkstraFloor(fromF, sx, sy, tx, ty, actor);
    return m61DijkstraMulti(fromF, sx, sy, toF, tx, ty, actor);
  }

  /* 접근칸들 중 경로가 있는 첫 칸 → {path, stand} */
  function m61FindPathToInst(fromF, gx, gy, inst, actor) {
    if (!inst) return null;
    var toF = inst.floorId | 0;
    var st = m61WalkableNearF(fromF, Math.round(gx), Math.round(gy), actor);
    if (!st) return null;
    var acc = instAccess(inst);
    var best = null;
    for (var i = 0; i < acc.length; i++) {
      var c = acc[i];
      if (!m61CanWalk(toF, c[0], c[1], actor)) continue;
      var p = m61FindPath(fromF, st.x, st.y, toF, c[0], c[1], actor);
      if (p) { if (!best || p.length < best.path.length) best = { path: p, stand: { x: c[0], y: c[1] } }; }
    }
    return best;
  }

  /* ---------------- 3) 코어 공간 함수 오버라이드 ---------------- */
  var __m61BaseReindexZones = reindexZones, __m61BaseReindexInstances = reindexInstances;
  reindexZones = function () {
    if (!M61.ready || !M61.floors || !M61.floors.length) return __m61BaseReindexZones.apply(this, arguments);
    /* M6.5 [P0] 복원 중 · 자정 합산(전 층 통합 배열) 중에는 G.instances 채택 금지 — 다른 층 가구가 섞여 영구 저장되는 경로 차단 */
    if (M61.restoring) return;
    var fl = M61.floors[M61.ctx | 0];
    if (fl && !M61.combined) {
      /* 외부 코드가 G.zones/instances/tiles 배열을 교체(filter 등)한 경우 그 배열을 층 데이터로 채택 */
      if (G && G.zones && G.zones !== fl.zones) fl.zones = G.zones;
      if (G && G.instances && G.instances !== fl.instances) fl.instances = G.instances;
      if (G && G.tiles && G.tiles !== fl.tiles) fl.tiles = G.tiles;
    }
    m61RebuildMaps();
  };
  reindexInstances = function () {
    if (!M61.ready || !M61.floors || !M61.floors.length) return __m61BaseReindexInstances.apply(this, arguments);
    if (M61.restoring) return;
    var fl = M61.floors[M61.ctx | 0];
    if (fl && !M61.combined) {
      if (G && G.zones && G.zones !== fl.zones) fl.zones = G.zones;
      if (G && G.instances && G.instances !== fl.instances) fl.instances = G.instances;
      if (G && G.tiles && G.tiles !== fl.tiles) fl.tiles = G.tiles;
    }
    m61RebuildMaps();
  };

  zoneAt = function (x, y) {
    if (!M61.ready) { var id0 = ZONE_AT.get(key2(x, y)); return id0 ? ZONE_BY_ID.get(id0) : null; }
    var m = M61.zMap[M61.ctx | 0]; var id = m ? m.get(key2(x, y)) : null;
    return id ? (M61.zoneAll.get(id) || null) : null;
  };
  itemAt = function (x, y) {
    if (!M61.ready) { var u0 = INST_AT.get(key2(x, y)); return u0 ? INST_BY_UID.get(u0) : null; }
    var m = M61.iMap[M61.ctx | 0]; var u = m ? m.get(key2(x, y)) : null;
    return u ? (M61.instAll.get(u) || null) : null;
  };
  zoneById = function (id) {
    if (M61.ready) { var z = M61.zoneAll.get(id); if (z) return z; }
    return ZONE_BY_ID.get(id) || null;
  };
  instByUid = function (uid) {
    if (M61.ready) { var i = M61.instAll.get(uid); if (i) return i; }
    return INST_BY_UID.get(uid) || null;
  };
  canWalk = function (x, y, actor) {
    if (!M61.ready) return false;
    var f = M61.ctx | 0;
    if (actor && actor.isGuest && actor.zoneId) {
      var z = M61.zoneAll.get(actor.zoneId);
      if (z && (z.floorId | 0) !== f) f = z.floorId | 0;
    } else if (M61.tgtF != null) f = M61.tgtF | 0;
    return m61CanWalk(f, x, y, actor);
  };
  walkableNear = function (x, y, actor) {
    if (!M61.ready) return null;
    return m61WalkableNearF(M61.ctx | 0, x, y, actor);
  };
  var __m61PrevBfs = bfsPath;
  bfsPath = function (sx, sy, tx, ty, actor) {
    if (!M61.ready) return __m61PrevBfs.apply(this, arguments);
    if (!inBounds(sx, sy) || !inBounds(tx, ty)) return null;
    var fromF = M61.ctx | 0;
    var toF = fromF;
    if (M61.tgtF != null) toF = M61.tgtF | 0;
    else if (actor && actor.isGuest && actor.zoneId) { var az = M61.zoneAll.get(actor.zoneId); if (az) toF = az.floorId | 0; }
    if (sx === tx && sy === ty) return (toF === fromF) ? [] : m61DijkstraMulti(fromF, sx, sy, toF, tx, ty, actor);
    if (toF === fromF) {
      if (M61.floors[fromF] && !M61.floors[fromF].unlocked) return null;
      return m61DijkstraFloor(fromF, sx, sy, tx, ty, actor);
    }
    return m61DijkstraMulti(fromF, sx, sy, toF, tx, ty, actor);
  };
  var __m61PrevComputeReach = computeReach;
  computeReach = function (actor) {
    if (!M61.ready) return __m61PrevComputeReach.apply(this, arguments);
    var W = G.cols, H = G.rows, N = W * H;
    var useF = M61.ctx | 0;
    var out = new Uint8Array(N);
    var st = m61WalkableNearF(0, G.entry.x, G.entry.y, actor);
    if (!st) return out;
    var seen = new Uint8Array(5 * N);
    var q = [st.y * W + st.x]; seen[q[0]] = 1;
    for (var qi = 0; qi < q.length; qi++) {
      var cur = q[qi], f = Math.floor(cur / N), rem = cur - f * N, cx = rem % W, cy = (rem - cx) / W;
      for (var di = 0; di < 4; di++) {
        var nx = cx + DIRS[di][0], ny = cy + DIRS[di][1];
        if (nx < 0 || ny < 0 || nx >= W || ny >= H) continue;
        var nk = f * N + ny * W + nx; if (seen[nk]) continue;
        if (!m61CanWalk(f, nx, ny, actor)) continue;
        seen[nk] = 1; q.push(nk);
      }
      var trs = M61.transits[f];
      for (var ti = 0; ti < trs.length; ti++) {
        var tr = trs[ti]; if (!m61CanUseTransit(tr, actor)) continue;
        var isAcc = false;
        for (var ai = 0; ai < tr.access.length; ai++) if (tr.access[ai][0] === cx && tr.access[ai][1] === cy) { isAcc = true; break; }
        if (!isAcc) continue;
        for (var dv = -1; dv <= 1; dv += 2) {
          var f2 = f + dv; if (f2 < 0 || f2 > 4) continue;
          if (!M61.floors[f2] || !M61.floors[f2].unlocked) continue;
          var trs2 = M61.transits[f2];
          for (var tj = 0; tj < trs2.length; tj++) {
            var tr2 = trs2[tj]; if (!m61CanUseTransit(tr2, actor)) continue;
            for (var aj = 0; aj < tr2.access.length; aj++) {
              var ax = tr2.access[aj][0], ay = tr2.access[aj][1];
              if (!m61CanWalk(f2, ax, ay, actor)) continue;
              var nk2 = f2 * N + ay * W + ax; if (seen[nk2]) continue;
              seen[nk2] = 1; q.push(nk2);
            }
          }
        }
      }
    }
    for (var i = 0; i < N; i++) out[i] = seen[useF * N + i];
    return out;
  };

  /* zoneInstances · zoneHasTag 는 층 일치만 */
  var __m61PrevZoneInstances = zoneInstances;
  zoneInstances = function (z) {
    if (!M61.ready || !z) return __m61PrevZoneInstances.apply(this, arguments);
    var out = []; var fl = M61.floors[z.floorId | 0];
    if (!fl) return __m61PrevZoneInstances.apply(this, arguments);
    for (var i = 0; i < fl.instances.length; i++) {
      var inst = fl.instances[i];
      if (inst.x >= z.x1 && inst.x <= z.x2 && inst.y >= z.y1 && inst.y <= z.y2) out.push(inst);
    }
    return out;
  };

  /* 전 층 refresh */
  function m61RefreshFloor(f) {
    if (!M61.ready) return;
    var cur = M61.ctx | 0;
    m61UseFloor(f);
    try { refreshZones(); } catch (e) {}
    m61UseFloor(cur);
  }
  function m61RefreshAll() {
    if (!M61.ready) return;
    var cur = M61.ctx | 0;
    for (var f = 0; f < 5; f++) { m61UseFloor(f); try { refreshZones(); } catch (e) {} }
    /* m602 상태 동기화 (전 층) */
    try { for (var f2 = 0; f2 < 5; f2++) { m61UseFloor(f2); if (typeof m602SyncRoomStatuses === 'function') m602SyncRoomStatuses(); } } catch (e2) {}
    m61UseFloor(cur);
  }

  /* ---------------- 4) 손님 · 직원 · 작업 (층 인식) ---------------- */
  function m61FloorOfZone(zid) { var z = M61.zoneAll.get(zid); return z ? (z.floorId | 0) : null; }
  function m61InstFloor(inst) { return (inst && typeof inst.floorId === 'number') ? (inst.floorId | 0) : 0; }
  function m61JobFloor(j) {
    if (!j) return 0;
    if (typeof j.floorId === 'number') return j.floorId | 0;
    if (j.zoneId) { var z = M61.zoneAll.get(j.zoneId); if (z) return z.floorId | 0; }
    if (j.targetUid) { var i = M61.instAll.get(j.targetUid); if (i) return i.floorId | 0; }
    return 0;
  }
  function m61EntityById(id) {
    try {
      for (var i = 0; i < G.guests.length; i++) if (G.guests[i] && G.guests[i].id === id) return G.guests[i];
      for (var k = 0; k < G.staff.length; k++) if (G.staff[k] && G.staff[k].id === id) return G.staff[k];
    } catch (e) {}
    return null;
  }
  function m61FloorHasTransit(f) {
    if (f === 0) return true;
    var trs = M61.transits[f] || [];
    for (var i = 0; i < trs.length; i++) if (trs[i].ok && trs[i].ready) return true;
    return false;
  }
  /* M6.1.1 — 수직 이동 사용 자격: 완공 전에는 시공·직원만 임시 허용, 고객·검증(null)은 완공 후에만 */
  function m61CanUseTransit(tr, actor) {
    if (!tr || !tr.ok) return false;
    if (tr.ready) return true;
    return !!(actor && !actor.isGuest && (actor.role || actor.isStaff || actor.m611Staff));
  }
  function m61ElevReadyAt(f) {
    var trs = M61.transits[f | 0] || [];
    for (var i = 0; i < trs.length; i++) if (trs[i].kind === 'elevator' && trs[i].ok && trs[i].ready) return true;
    return false;
  }

  /* guestTick 훅: 손님별 층 컨텍스트 설정 */
  if (m61Win && window.__HA_M34_H__ && typeof window.__HA_M34_H__.guestTick === 'function') {
    var __m61PrevGuestTick = window.__HA_M34_H__.guestTick;
    window.__HA_M34_H__.guestTick = function (g, dt) {
      try {
        if (M61.ready && g) {
          var gf = g.floor | 0;
          if ((g.floor | 0) !== gf) g.floor = gf;
          if (gf !== M61.ctx) m61UseFloor(gf);
        }
      } catch (e0) {}
      return __m61PrevGuestTick.apply(this, arguments);
    };
  }

  /* spawnGuest: 신규 손님은 1F 입구(floor 0) */
  var __m61PrevSpawnGuest = spawnGuest;
  spawnGuest = function () {
    var g = __m61PrevSpawnGuest.apply(this, arguments);
    try { if (g && typeof g.floor !== 'number') g.floor = 0; } catch (e0) {}
    return g;
  };

  /* freeRooms: 전 층 합산 (미해금·수직 연결 없는 층 제외) */
  var __m61PrevFreeRooms = freeRooms;
  freeRooms = function () {
    if (!M61.ready) return __m61PrevFreeRooms.apply(this, arguments);
    var cur = M61.ctx | 0;
    var out = [];
    for (var f = 0; f < 5; f++) {
      var fl = M61.floors[f]; if (!fl || !fl.unlocked) continue;
      if (f > 0 && !m61FloorHasTransit(f)) continue;
      m61UseFloor(f);
      try { var list = __m61PrevFreeRooms.apply(this, arguments) || []; for (var i = 0; i < list.length; i++) out.push(list[i]); } catch (e) {}
    }
    m61UseFloor(cur);
    return out;
  };
  var __m61PrevGuestCap = guestCap;
  guestCap = function () {
    if (!M61.ready) return __m61PrevGuestCap.apply(this, arguments);
    var beds = 0;
    for (var f = 0; f < 5; f++) {
      var fl = M61.floors[f]; if (!fl || (!fl.unlocked && f > 0)) continue;
      for (var i = 0; i < fl.instances.length; i++) { var it = fl.instances[i]; var d = ITEM_BY_ID[it.itemId]; if (d && d.zoneTags && d.zoneTags.indexOf('bed') !== -1) beds++; }
    }
    return Math.max(4, beds * 2 + 2);
  };

  /* 뷰 프리미엄: roomRate 에 층별 +0/3/6/9/12% */
  var __m61PrevRoomRate = roomRate;
  roomRate = function (zone) {
    var base = __m61PrevRoomRate.apply(this, arguments);
    try {
      if (M61.ready && zone) {
        var f = (typeof zone.floorId === 'number') ? zone.floorId | 0 : 0;
        var b = M61.viewBonus[f] || 0;
        if (b > 0) {
          var out = Math.round(base * (1 + b));
          M61.stats.lastPremium = { floor: f, base: base, rate: out, bonus: b, extra: out - base, at: m61Now() };
          return out;
        }
      }
    } catch (e) {}
    return base;
  };
  function m61ViewPremiumPct(f) { return Math.round((M61.viewBonus[f | 0] || 0) * 100); }

  /* 1F 로비 프런트데스크: 전 층 탐색 (손님 층 우선 · 없으면 0F) */
  var __m61PrevFindFrontDesk = findFrontDesk;
  findFrontDesk = function () {
    if (!M61.ready) return __m61PrevFindFrontDesk.apply(this, arguments);
    var order = [M61.ctx | 0, 0, 1, 2, 3, 4];
    for (var oi = 0; oi < order.length; oi++) {
      var f = order[oi]; var fl = M61.floors[f]; if (!fl || !fl.unlocked) continue;
      for (var zi = 0; zi < fl.zones.length; zi++) {
        var z = fl.zones[zi]; if (!z || z.type !== 'lobby' || z.status !== 'valid') continue;
        for (var ii = 0; ii < fl.instances.length; ii++) {
          var inst = fl.instances[ii];
          if (inst.itemId !== 'LOB01') continue;
          if (inst.x < z.x1 || inst.x > z.x2 || inst.y < z.y1 || inst.y > z.y2) continue;
          if (inst.state !== 'ready' && inst.state !== 'in_use') continue;
          return inst;
        }
      }
    }
    return null;
  };

  /* guestGoFront: 대상 프런트가 다른 층이면 tgtF 힌트로 경로 탐색 */
  var __m61PrevGuestGoFront = guestGoFront;
  guestGoFront = function (g) {
    if (!M61.ready) return __m61PrevGuestGoFront.apply(this, arguments);
    var gf = (g && typeof g.floor === 'number') ? g.floor | 0 : 0;
    if (M61.ctx !== gf) m61UseFloor(gf);
    var fd = findFrontDesk();
    if (!fd) return __m61PrevGuestGoFront.apply(this, arguments);
    var savedTgt = M61.tgtF;
    M61.tgtF = fd.floorId | 0;
    try { return __m61PrevGuestGoFront.apply(this, arguments); }
    finally { M61.tgtF = savedTgt; }
  };

  /* pathToEntry: 손님 현재 층 → 1F 입구(floor 0 entry) */
  var __m61PrevPathToEntry = pathToEntry;
  pathToEntry = function (g) {
    if (!M61.ready) return __m61PrevPathToEntry.apply(this, arguments);
    var gf = (g && typeof g.floor === 'number') ? g.floor | 0 : 0;
    if (gf === 0) return __m61PrevPathToEntry.apply(this, arguments);
    var st = m61WalkableNearF(gf, Math.round(g.x), Math.round(g.y), g);
    if (!st) return [];
    var p = m61FindPath(gf, st.x, st.y, 0, G.entry.x, G.entry.y, g);
    return p || [];
  };

  /* m60FindCandidates: 2인실 후보 전 층 합산 */
  var __m61PrevM60FindCandidates = (typeof m60FindCandidates === 'function') ? m60FindCandidates : null;
  if (__m61PrevM60FindCandidates) {
    m60FindCandidates = function (type) {
      if (!M61.ready) return __m61PrevM60FindCandidates.apply(this, arguments);
      var cur = M61.ctx | 0; var out = [];
      for (var f = 0; f < 5; f++) {
        var fl = M61.floors[f]; if (!fl || !fl.unlocked) continue;
        if (f > 0 && !m61FloorHasTransit(f)) continue;
        m61UseFloor(f);
        try { var list = __m61PrevM60FindCandidates.apply(this, arguments) || []; for (var i = 0; i < list.length; i++) out.push(list[i]); } catch (e) {}
      }
      m61UseFloor(cur);
      try { out.sort(function (a, b) { return (a.tier * 10 - a.zone.grade) - (b.tier * 10 - b.zone.grade); }); } catch (e2) {}
      return out;
    };
  }

  /* chooseService: 전 층 시설 후보 (층간 이동 경로) */
  var __m61PrevChooseService = chooseService;
  chooseService = function (g) {
    if (!M61.ready) return __m61PrevChooseService.apply(this, arguments);
    var dbg = { id: g && g.id, gf: (g && typeof g.floor === 'number') ? g.floor | 0 : 0, reason: '', at: m61Now() };
    try {
      if (g.servicesCount >= 2) { dbg.reason = 'svcMax'; M61.lastChoose = dbg; return null; }
      var gf = (g && typeof g.floor === 'number') ? g.floor | 0 : 0;
      if (M61.ctx !== gf) m61UseFloor(gf);
      /* M6.3 [P0] 체크아웃 직후 g.zoneId=null 이지만 아직 방 안에 서 있다 — 자기 방 안에서는 걸어 나올 수 있어야 한다(안전 BFS 대비) */
      var _m63gz = g.zoneId || null, _m63stActor = g;
      if (!_m63gz) {
        try { var _m63zz = zoneAt(Math.round(g.x), Math.round(g.y)); if (_m63zz && _m63zz.type === 'room') { _m63gz = _m63zz.id; _m63stActor = { isGuest: true, zoneId: _m63gz, floor: gf }; } } catch (eGZ) {}
      }
      var st = m61WalkableNearF(gf, Math.round(g.x), Math.round(g.y), _m63stActor);
      dbg.st = st; dbg.gx = Math.round(g.x); dbg.gy = Math.round(g.y); dbg.zoneId = g.zoneId || null;
      if (!st) { dbg.reason = 'noSt'; M61.lastChoose = dbg; return null; }
      var zones = [];
      for (var f = 0; f < 5; f++) {
        var fl = M61.floors[f]; if (!fl || !fl.unlocked) continue;
        if (f > 0 && !m61FloorHasTransit(f)) continue;
        for (var zi = 0; zi < fl.zones.length; zi++) {
          var z = fl.zones[zi];
          if (!z || z.status !== 'valid') continue;
          if (['restaurant', 'bar', 'spa', 'gym', 'dancehall', 'skylounge'].indexOf(z.type) === -1) continue;
          if (g.triedZones.indexOf(z.id) !== -1) continue;
          if (ZONE_TYPES[z.type].unlockStage > cityStage()) continue;
          zones.push(z);
        }
      }
      /* M6.1.1 — 위층 식당·바가 있으면 같은 층 우선 */
      zones.sort(function (a, b) {
        var af = ((a.floorId | 0) === gf) ? 0 : 1, bf = ((b.floorId | 0) === gf) ? 0 : 1;
        if (af !== bf) return af - bf;
        return serviceChance(g, b) - serviceChance(g, a);
      });
      var actor = { isGuest: true, zoneId: _m63gz, floor: gf };
      dbg.zones = zones.map(function (z) { return z.id + ':' + z.type + ':f' + (z.floorId | 0); });
      for (var zj = 0; zj < zones.length; zj++) {
        var zc = zones[zj];
        var roll = rng(), ch = serviceChance(g, zc);
        dbg.roll = Math.round(roll * 1000) / 1000; dbg.chance = ch;
        if (roll > ch) { dbg.reason = 'rng'; continue; }
        var tag = serviceSeatTag(zc.type);
        var fl2 = M61.floors[zc.floorId | 0];
        for (var ii = 0; ii < fl2.instances.length; ii++) {
          var inst = fl2.instances[ii];
          if (inst.x < zc.x1 || inst.x > zc.x2 || inst.y < zc.y1 || inst.y > zc.y2) continue;
          var d = ITEM_BY_ID[inst.itemId]; if (!d) continue;
          if (d.zoneTags.indexOf(tag) === -1) continue;
          if (inst.state !== 'ready' && inst.state !== 'in_use') continue;
          if (inst.reserved.length >= Math.max(1, d.capacity)) continue;
          var r = m61FindPathToInst(gf, g.x, g.y, inst, actor);
          if (r) { dbg.reason = 'ok'; dbg.zone = zc.id; dbg.inst = inst.uid; M61.lastChoose = dbg; return { zone: zc, inst: inst, path: r.path }; }
          dbg.reason = 'nopath';
        }
      }
    } catch (e) { dbg.reason = 'err:' + (e && e.message); }
    M61.lastChoose = dbg;
    return null;
  };

  /* moveEntity: 층간 스텝(link) 처리 + 계단/엘리베이터 */
  var __m61PrevMoveEntity = moveEntity;
  function m61VerticalStep(e, dt, nxt) {
    if (nxt.link === 'elevator') {
      if (!e.m61Elev) {
        e.m61Elev = { state: 'waiting', target: nxt.f | 0, since: m61Now(), said: 0 };
        M61.elev.wait.push(e.id);
      }
      /* 대기 말풍선: '…' → '엘리베이터 언제 오지?' 1회 */
      try {
        var waited = m61Now() - e.m61Elev.since;
        if (e.m61Elev.said === 0 && waited > 0.8) { e.m61Elev.said = 1; e.bubble = '…'; e.bubbleT = 1.2; }
        else if (e.m61Elev.said === 1 && waited > 2.2) { e.m61Elev.said = 2; e.bubble = '엘리베이터 언제 오지?'; e.bubbleT = 2.0; }
      } catch (eB) {}
      return false;
    }
    /* 계단: 3초/층 */
    e.m61Wait = (e.m61Wait || 0) + dt;
    if (e.m61Wait >= 3.0) {
      e.m61Wait = 0;
      e.floor = nxt.f | 0; e.x = nxt.x; e.y = nxt.y;
      e.path.shift();
      M61.stats.stairRides++;
      try { if (e.isGuest) { e.bubble = '🪜 ' + (e.floor + 1) + 'F 도착'; e.bubbleT = 1.4; } } catch (eB2) {}
      return e.path.length === 0;
    }
    return false;
  }
  moveEntity = function (e, dt, spd) {
    if (!M61.ready || !e || !e.path) return __m61PrevMoveEntity.apply(this, arguments);
    var f = (typeof e.floor === 'number') ? e.floor | 0 : 0;
    if (f !== M61.ctx) m61UseFloor(f);
    if (!e.path.length) return true;
    var nxt = e.path[0];
    if (nxt && typeof nxt.f === 'number' && nxt.f !== f) return m61VerticalStep(e, dt, nxt);
    return __m61PrevMoveEntity.apply(this, arguments);
  };

  /* 엘리베이터 상태기계 (정원 4 · FIFO) */
  function m61ElevDing(floor, kind) {
    var E = M61.elev;
    E.lastDing = { floor: floor, kind: kind, at: m61Now() };
    E.display = { text: (kind === 'open' ? '' : '▲') + (floor + 1) + 'F', floor: floor, kind: kind, at: m61Now(), until: m61Now() + 2.0 };
    try { if (typeof AudioFX !== 'undefined' && AudioFX.play) AudioFX.play('ding'); } catch (e) {}
    try { m61UpdateElevBadge(); } catch (e2) {}
  }
  function m61ElevTick(dt) {
    if (!M61.ready) return;
    var E = M61.elev;
    if (!E) return;
    if (E.display && m61Now() > E.display.until) E.display = null;
    /* 사라진 대기자 정리 */
    E.wait = E.wait.filter(function (id) {
      var e = m61EntityById(id);
      if (!e || !e.m61Elev || e.m61Elev.state !== 'waiting') return false;
      if (typeof e.floor !== 'number') e.floor = 0;
      return true;
    });
    /* 탑승자 정리 */
    E.riders = E.riders.filter(function (id) {
      var e = m61EntityById(id);
      return !!(e && e.m61Elev && e.m61Elev.state === 'riding');
    });
    if (E.state === 'moving') {
      E.timer -= dt;
      if (E.timer <= 0) {
        E.floor = E.target; E.state = 'door'; E.doorT = 1.0; E.boardedThisDoor = false;
        /* M6.1.1 — 실제 도착(운행 완료) 1회당 trips/elevTrips 정확히 +1 (중복 카운트 0) */
        E.trips = (E.trips || 0) + 1;
        M61.stats.elevTrips = (M61.stats.elevTrips || 0) + 1;
        M61.stats.lastElevTrip = { from: E.lastFrom != null ? E.lastFrom : null, to: E.floor, at: m61Now() };
        m61ElevDing(E.floor, 'arrive');
        m61ElevUnload();
      }
      return;
    }
    if (E.state === 'door') {
      if (!E.boardedThisDoor) { E.boardedThisDoor = true; m61ElevUnload(); m61ElevBoard(); }
      E.doorT -= dt;
      if (E.doorT <= 0) {
        var nextT = null;
        for (var i = 0; i < E.riders.length; i++) {
          var er = m61EntityById(E.riders[i]); if (!er || !er.m61Elev) continue;
          if ((er.m61Elev.target | 0) !== E.floor) { if (nextT == null || Math.abs(er.m61Elev.target - E.floor) < Math.abs(nextT - E.floor)) nextT = er.m61Elev.target | 0; }
        }
        if (nextT != null) { m61ElevGo(nextT); return; }
        /* 여기 대기자 남았으면 문 다시 열기 */
        var hereWait = E.wait.some(function (id) { var e = m61EntityById(id); return e && (e.floor | 0) === E.floor; });
        if (hereWait && E.riders.length < 4) { E.doorT = 1.0; E.boardedThisDoor = false; return; }
        if (E.wait.length) {
          var tgt = null;
          for (var wi = 0; wi < E.wait.length; wi++) {
            var we = m61EntityById(E.wait[wi]); if (!we) continue;
            var wf = we.floor | 0;
            if (tgt == null || Math.abs(wf - E.floor) < Math.abs(tgt - E.floor)) tgt = wf;
          }
          if (tgt != null && tgt !== E.floor) { m61ElevGo(tgt); return; }
        }
        E.state = 'idle';
      }
      return;
    }
    /* idle */
    if (!E.wait.length && !E.riders.length) return;
    var here = false;
    for (var h = 0; h < E.wait.length; h++) { var he = m61EntityById(E.wait[h]); if (he && (he.floor | 0) === E.floor) { here = true; break; } }
    if (here) { E.state = 'door'; E.doorT = 1.0; E.boardedThisDoor = false; m61ElevDing(E.floor, 'open'); m61ElevUnload(); m61ElevBoard(); return; }
    var tgt2 = null;
    for (var w2 = 0; w2 < E.wait.length; w2++) {
      var we2 = m61EntityById(E.wait[w2]); if (!we2) continue;
      var wf2 = we2.floor | 0;
      if (tgt2 == null || Math.abs(wf2 - E.floor) < Math.abs(tgt2 - E.floor)) tgt2 = wf2;
    }
    if (tgt2 != null && tgt2 !== E.floor) m61ElevGo(tgt2);
  }
  function m61ElevGo(target) {
    var E = M61.elev;
    E.lastFrom = E.floor | 0;
    E.target = target | 0; E.state = 'moving';
    E.timer = 0.8 * Math.abs(E.target - E.floor);
    E.display = { text: (E.target > E.floor ? '▲' : '▼') + (E.target + 1) + 'F', floor: E.target, kind: 'move', at: m61Now(), until: m61Now() + 2.0 };
    if (E.timer <= 0.05) E.timer = 0.05;
    try { m61UpdateElevBadge(); } catch (e) {}
  }
  function m61ElevUnload() {
    var E = M61.elev;
    for (var i = E.riders.length - 1; i >= 0; i--) {
      var id = E.riders[i];
      var e = m61EntityById(id); if (!e || !e.m61Elev) { E.riders.splice(i, 1); continue; }
      if ((e.m61Elev.target | 0) !== E.floor) continue;
      var nxt = e.path && e.path[0];
      if (nxt && typeof nxt.f === 'number' && nxt.f !== e.floor) {
        e.floor = nxt.f | 0; e.x = nxt.x; e.y = nxt.y; e.path.shift();
      }
      e.m61Elev = null;
      E.riders.splice(i, 1);
      M61.stats.elevRides++;
      try { if (e.isGuest) { e.bubble = '🛗 ' + (E.floor + 1) + 'F 도착!'; e.bubbleT = 1.6; } } catch (eB) {}
    }
  }
  function m61ElevBoard() {
    var E = M61.elev;
    var cap = 4;
    for (var wi = 0; wi < E.wait.length && E.riders.length < cap; ) {
      var id = E.wait[wi];
      var e = m61EntityById(id);
      if (!e || !e.m61Elev || e.m61Elev.state !== 'waiting') { E.wait.splice(wi, 1); continue; }
      if ((e.floor | 0) !== E.floor) { wi++; continue; }
      /* M6.1.1 — 미완공 엘리베이터는 고객 탑승 금지(시공·직원만) */
      if (e.isGuest && !m61ElevReadyAt(E.floor)) { wi++; continue; }
      e.m61Elev.state = 'riding';
      E.riders.push(id);
      E.wait.splice(wi, 1);
      try { if (e.isGuest) { e.bubble = '🛗 탔어요!'; e.bubbleT = 1.2; } } catch (eB) {}
    }
    if (E.riders.length > E.maxRiders) E.maxRiders = E.riders.length;
  }

  /* enqueueJob: floorId 부여 */
  var __m61PrevEnqueueJob = enqueueJob;
  enqueueJob = function (kind, targetUid, zoneId, extra) {
    var j = __m61PrevEnqueueJob.apply(this, arguments);
    try {
      if (j && M61.ready) {
        var f = null;
        if (zoneId && M61.zoneAll.get(zoneId)) f = M61.zoneAll.get(zoneId).floorId | 0;
        if (f == null && targetUid && M61.instAll.get(targetUid)) f = M61.instAll.get(targetUid).floorId | 0;
        if (f == null) f = M61.ctx | 0;
        j.floorId = f;
        if (j.m61FloorSet !== f) j.m61FloorSet = f;
      }
    } catch (e) {}
    return j;
  };

  /* jobApproach: 직원 층 → 작업 대상 층 경로 */
  var __m61PrevJobApproach = jobApproach;
  jobApproach = function (job, staff) {
    if (!M61.ready) return __m61PrevJobApproach.apply(this, arguments);
    try {
      var sf = (staff && typeof staff.floor === 'number') ? staff.floor | 0 : 0;
      var inst = instByUid(job.targetUid); if (!inst) return null;
      var toF = m61JobFloor(job);
      var cur = M61.ctx | 0;
      if (cur !== sf) m61UseFloor(sf);
      if (toF === sf) {
        var r = __m61PrevJobApproach.apply(this, arguments);
        if (r) return r;
        /* 내부(요리사/픽업) 실패 시 일반 경로 폴백 */
        var r2 = m61FindPathToInst(sf, staff.x, staff.y, inst, staff || null);
        return r2 || null;
      }
      /* M6.1.1 — 시공·직원은 미완공 계단·엘리베이터도 임시 이용 가능하도록 staff 를 actor 로 전달 */
      var res = m61FindPathToInst(sf, staff.x, staff.y, inst, staff || null);
      return res || null;
    } catch (e) { return null; }
  };

  /* completeJob: 작업 층 컨텍스트로 */
  var __m61PrevCompleteJob = completeJob;
  completeJob = function (j) {
    if (!M61.ready || !j) return __m61PrevCompleteJob.apply(this, arguments);
    var cur = M61.ctx | 0;
    var jf = m61JobFloor(j);
    try { if (jf !== cur) m61UseFloor(jf); } catch (e0) {}
    try { return __m61PrevCompleteJob.apply(this, arguments); }
    finally { try { m61UseFloor(cur); } catch (e1) {} }
  };

  /* retryBlockedJobs: 작업별 층 컨텍스트 */
  retryBlockedJobs = function () {
    if (!M61.ready) return 0;
    var requeued = 0; var cur = M61.ctx | 0;
    try {
      for (var i = 0; i < G.jobs.length; i++) {
        var j = G.jobs[i]; if (j.state !== 'blocked') continue;
        m61UseFloor(m61JobFloor(j));
        var inst = instByUid(j.targetUid);
        if (!inst) { j.state = 'done'; continue; }
        var workers = G.staff.filter(function (s) { return s.role === j.requiredRole && !s.jobId; });
        var ok = false;
        var probe = workers.length ? workers[0] : { x: G.entry.x, y: G.entry.y, floor: 0, isStaff: true };
        if (jobApproach(j, probe)) ok = true;
        else {
          var reach = computeReach(null);
          var acc = instAccess(inst);
          for (var c = 0; c < acc.length; c++) { if (m61CanWalk(m61JobFloor(j), acc[c][0], acc[c][1], null) && reach[acc[c][1] * G.cols + acc[c][0]]) { ok = true; break; } }
        }
        if (ok) { j.state = 'queued'; j.reason = ''; j.blockedAt = 0; requeued++; }
      }
    } catch (e) {}
    m61UseFloor(cur);
    return requeued;
  };

  /* countValidType · validZonesOfType: 전 층 */
  var __m61PrevCountValidType = countValidType;
  countValidType = function (type) {
    if (!M61.ready) return __m61PrevCountValidType.apply(this, arguments);
    var n = 0;
    for (var f = 0; f < 5; f++) { var fl = M61.floors[f]; if (!fl || (!fl.unlocked && f > 0)) continue; for (var i = 0; i < fl.zones.length; i++) if (fl.zones[i].type === type && fl.zones[i].status === 'valid') n++; }
    return n;
  };
  validZonesOfType = function (type) {
    if (!M61.ready) return [];
    var out = [];
    for (var f = 0; f < 5; f++) { var fl = M61.floors[f]; if (!fl || (!fl.unlocked && f > 0)) continue; for (var i = 0; i < fl.zones.length; i++) if (fl.zones[i].type === type && fl.zones[i].status === 'valid') out.push(fl.zones[i]); }
    return out;
  };

  /* ---------------- 5) 루프 래핑: ctx 복원 · 엘리베이터 · 전 층 자동청소 ---------------- */
  var __m61PrevSimulate = simulate;
  simulate = function (dt) {
    var r = __m61PrevSimulate.apply(this, arguments);
    if (M61.ready) {
      try { m61ElevTick(dt); } catch (e0) {}
      try { if (M61.ctx !== M61.active) m61UseFloor(M61.active); } catch (e1) {}
    }
    return r;
  };
  var __m61PrevUpdateGuests = updateGuests;
  updateGuests = function (dt) {
    var r = __m61PrevUpdateGuests.apply(this, arguments);
    if (M61.ready) { try { if (M61.ctx !== M61.active) m61UseFloor(M61.active); } catch (e) {} }
    return r;
  };
  var __m61PrevUpdateJobs = updateJobsAndStaff;
  updateJobsAndStaff = function (dt) {
    var r = __m61PrevUpdateJobs.apply(this, arguments);
    if (M61.ready) {
      /* 전 층 clean<70 자동 청소 job (m602AutoCleanTick 은 ctx 층만 순회) */
      try {
        if (typeof m602AutoCleanTick === 'function') {
          var cur = M61.ctx | 0;
          for (var f = 0; f < 5; f++) {
            var fl = M61.floors[f]; if (!fl || !fl.unlocked) continue;
            m61UseFloor(f);
            var c = m602AutoCleanTick();
            if (c > 0) M61.stats.autoCleanAll += c;
          }
          m61UseFloor(cur);
        }
      } catch (e0) {}
      try { if (M61.ctx !== M61.active) m61UseFloor(M61.active); } catch (e1) {}
    }
    return r;
  };

  /* rollDay: 전 층 가구 유지/전력 합산 (이중 청구 금지 — M5.9 계절 배수 1회) */
  var __m61PrevRollDay = rollDay;
  rollDay = function () {
    if (!M61.ready) return __m61PrevRollDay.apply(this, arguments);
    var cur = M61.ctx | 0;
    m61UseFloor(cur);
    var savedInst = G.instances;
    var all = [];
    for (var f = 0; f < 5; f++) { var fl = M61.floors[f]; if (!fl || (!fl.unlocked && f > 0)) continue; for (var i = 0; i < fl.instances.length; i++) all.push(fl.instances[i]); }
    G.instances = all;
    /* M6.5 [P0] 합산 배열 상태 표시 — 이 순간의 reindex·snapshot 이 합산 배열을 층 데이터로 채택/저장하지 않게 */
    M61.combined = true;
    var rep = null;
    try { rep = __m61PrevRollDay.apply(this, arguments); }
    finally { M61.combined = false; G.instances = savedInst; m61UseFloor(cur); }
    return rep;
  };

  /* ---------------- 6) 저장/복원 (floors[0..4] · 기존 1층 무손실) ---------------- */
  var FLOOR_ENC61 = { grass: 'g', road: 'r', wood: 'w', carpet: 'c', marble: 'm', spa: 's' };
  var FLOOR_DEC61 = { g: 'grass', r: 'road', w: 'wood', c: 'carpet', m: 'marble', s: 'spa' };
  function m61EncodeTiles(tiles, cols, rows) {
    var fl = [], wl = [], dl = [], pm = [];
    for (var y = 0; y < rows; y++) {
      var a = '', b = '', c = '', d = '';
      for (var x = 0; x < cols; x++) {
        var t = (tiles[y] && tiles[y][x]) || { floor: 'grass' };
        a += FLOOR_ENC61[t.floor] || 'g'; b += t.wall ? '1' : '0'; c += t.door ? '1' : '0';
        d += String((t.pf ? 1 : 0) | (t.pw ? 2 : 0) | (t.pd ? 4 : 0));
      }
      fl.push(a); wl.push(b); dl.push(c); pm.push(d);
    }
    return { w: cols, h: rows, fl: fl, wl: wl, dl: dl, pm: pm };
  }
  function m61DecodeTiles(e) {
    var out = [];
    for (var y = 0; y < e.h; y++) {
      var row = [];
      for (var x = 0; x < e.w; x++) {
        var m = (e.pm && e.pm[y] && e.pm[y][x]) ? parseInt(e.pm[y][x], 10) : 0;
        row.push({ floor: FLOOR_DEC61[e.fl[y][x]] || 'grass', wall: e.wl[y][x] === '1', door: e.dl[y][x] === '1', pf: !!(m & 1), pw: !!(m & 2), pd: !!(m & 4) });
      }
      out.push(row);
    }
    return out;
  }
  function m61NormZones(list, f) {
    return (list || []).map(function (z) {
      var o = { id: z.id, type: z.type, name: z.name, x1: z.x1, y1: z.y1, x2: z.x2, y2: z.y2, clean: z.clean, floorId: f, status: 'invalid', savedStatus: (z.status === 'valid' || z.status === 'built') ? z.status : null, reasonCodes: [], grade: 1, comfort: 0, area: 0, amenityTags: [], cells: [] };
      for (var y = z.y1; y <= z.y2; y++) for (var x = z.x1; x <= z.x2; x++) o.cells.push([x, y]);
      o.area = o.cells.length;
      return o;
    });
  }
  function m61NormInsts(list, f) {
    return (list || []).map(function (i) {
      var tx = String(i.paidTxId || '');
      var starter = tx.indexOf('tx_starter_') === 0 || tx.indexOf('tx_gift_') === 0;
      var o = { uid: i.uid, itemId: i.itemId, x: i.x, y: i.y, rot: i.rot || 0, state: i.state, paidPrice: i.paidPrice, paidTxId: i.paidTxId, reserved: i.reserved || [], progress: i.progress || 0, broken: !!i.broken, paidCost: (i.paidCost !== undefined ? i.paidCost : (starter ? 0 : (i.paidPrice || 0))), source: i.source || (starter ? 'starter' : 'paid'), floorId: f };
      /* M6.51 [P0] 원본 저장본의 신뢰 소속 정보(floorId/floor/f/floorIdx · zoneId/roomId)를 힌트로 보존 —
         배열 인덱스 f 로 덮어쓰기 전에 캡처해 중복 UID 소속 판정에 사용한다 */
      try {
        var hf = m61HintFloorFromRaw(i, f);
        if (hf !== null) o.hintFloor = hf;
        var hz = (typeof i.zoneId === 'string' && i.zoneId) || (typeof i.roomId === 'string' && i.roomId) || null;
        if (hz) o.hintZoneId = hz;
        if (typeof i.floorIdx === 'number') o.hintFloorIdx = i.floorIdx | 0;
      } catch (eH) {}
      return o;
    }).filter(function (i) { return !!ITEM_BY_ID[i.itemId]; });
  }
  function m61DecodeFloors(sm, cols, rows) {
    var floors = [];
    var meta = { w: cols, h: rows };
    for (var f = 0; f < 5; f++) {
      var sf = (sm.floors && sm.floors[f]) || null;
      if (!sf) { floors.push(m61MakeFloor(f, m61EmptyTiles(cols, rows), [], [], f === 0)); continue; }
      var tw = (sf.tiles && sf.tiles.w) || cols, th = (sf.tiles && sf.tiles.h) || rows;
      meta.w = tw; meta.h = th;
      var nf = m61MakeFloor(f, m61DecodeTiles(sf.tiles), m61NormZones(sf.zones, f), m61NormInsts(sf.instances, f), sf.unlocked === undefined ? (f === 0) : !!sf.unlocked);
      /* M6.2.2 — 구 세이브(landed 없음)는 아직 랜딩 전으로 두고, 방문 시 빈 층이면 자동 보장한다 */
      nf.landed = (sf.landed === undefined) ? (f === 0) : !!sf.landed;
      floors.push(nf);
    }
    return { floors: floors, meta: meta, active: sm.active | 0, seen5F: !!sm.seen5F };
  }
  function m61SerializeAll() {
    var G2 = G;
    var out = { version: 1, active: M61.active | 0, seen5F: !!M61.seen5F,
      unlocked: M61.floors.map(function (f) { return !!f.unlocked; }),
      floors: M61.floors.map(function (f) {
        return { floorId: f.floorId, level: f.level, unlocked: !!f.unlocked, landed: !!f.landed,
          tiles: m61EncodeTiles(f.tiles, G2.cols, G2.rows),
          zones: f.zones.map(function (z) { return { id: z.id, type: z.type, name: z.name, x1: z.x1, y1: z.y1, x2: z.x2, y2: z.y2, clean: z.clean }; }),
          instances: f.instances.map(function (i) { return { uid: i.uid, itemId: i.itemId, x: i.x, y: i.y, rot: i.rot, state: i.state, paidPrice: i.paidPrice, paidTxId: i.paidTxId, paidCost: (i.paidCost !== undefined ? i.paidCost : i.paidPrice), source: i.source || 'paid', reserved: (i.reserved || []).slice(), progress: i.progress || 0, broken: i.broken ? 1 : 0, floorId: (typeof i.floorId === 'number' ? i.floorId : (f.floorId | 0)) }; }),
          camera: f.camera || null };
      }),
      guestFloors: {}, staffFloors: {}, jobFloors: {},
      elev: { floor: M61.elev.floor | 0 } };
    try { for (var i = 0; i < G.guests.length; i++) { var g = G.guests[i]; if (g) out.guestFloors[g.id] = g.floor | 0; } } catch (e0) {}
    try { for (var k = 0; k < G.staff.length; k++) { var s = G.staff[k]; if (s) out.staffFloors[s.id] = s.floor | 0; } } catch (e1) {}
    try { for (var j = 0; j < G.jobs.length; j++) { var jo = G.jobs[j]; if (jo) out.jobFloors[jo.id] = m61JobFloor(jo); } } catch (e2) {}
    return out;
  }
  var __m61PrevSnapshot = snapshot;
  snapshot = function () {
    if (!M61.ready) return __m61PrevSnapshot.apply(this, arguments);
    var sv = M61.ctx | 0;
    /* M6.5 [P0] 저장 전 층별 가구 무결성(UID 중복 제거·floorId) 보정 + 최상위 instances 는 활성 층만 */
    var rep0 = null;
    try {
      var preBackup0 = null;
      try { if (m61CountCrossDup(M61.floors) > 0) preBackup0 = m61CloneFloorsForBackup(M61.floors); } catch (ePB0) {}
      rep0 = m61DedupeFloors(M61.floors);
      if (rep0.removed || rep0.dedupedSame || rep0.floorFix || rep0.dupUids) {
        M61.integrity.repairs += rep0.removed;
        M61.integrity.deduped += rep0.dedupedSame;
        var mig0 = m61MigrationRecord(rep0, 'snapshot');
        if (rep0.crossRemoved || rep0.ambiguous.length || rep0.dedupedSame) {
          if (m61WriteCorruptBackup(null, mig0, { floors: preBackup0 })) mig0.backupKey = m653KeyNow();
          try { M61.integrity.migrations++; M61.integrity.lastMigration = mig0; } catch (eM0) {}
        }
        M61.integrity.lastRepair = { at: Date.now(), from: 'snapshot', removed: rep0.removed, dedupedSame: rep0.dedupedSame, floorFix: rep0.floorFix, details: rep0.details, counts: rep0.counts, dupUids: rep0.dupUids, ambiguous: rep0.ambiguous.length, backupKey: mig0.backupKey };
      }
    } catch (eR0) {}
    var prevInst = G.instances, prevTiles = G.tiles, prevZones = G.zones;
    var flAct = M61.floors[M61.active] || M61.floors[sv];
    var bound = false;
    if (flAct && (prevInst !== flAct.instances || prevTiles !== flAct.tiles || prevZones !== flAct.zones)) {
      M61.ctx = M61.active;
      m61BindCtxMaps(M61.active);
      bound = true;
    }
    var snap = null;
    try { snap = __m61PrevSnapshot.apply(this, arguments); }
    finally {
      if (bound) {
        M61.ctx = sv;
        m61BindCtxMaps(sv);
        G.instances = prevInst; G.tiles = prevTiles; G.zones = prevZones;
      }
    }
    try { snap.m61 = m61SerializeAll(); } catch (e) {}
    try { M61.integrity.lastCheck = { at: m61Now(), active: M61.active, counts: snap && snap.m61 && snap.m61.floors ? snap.m61.floors.map(function (fl) { return fl.instances.length; }) : null, repairs: M61.integrity.repairs, deduped: M61.integrity.deduped }; } catch (eI) {}
    return snap;
  };
  var __m61PrevRestoreSnap = restoreSnap;
  restoreSnap = function (snap) {
    if (!snap) return __m61PrevRestoreSnap.apply(this, arguments);
    var sm = (snap.m61 && snap.m61.version === 1 && snap.m61.floors && snap.m61.floors.length) ? snap.m61 : null;
    var pre = null; var rawHintMap = null; var repR0 = null;
    if (sm) {
      try {
        var cols = (snap.tiles && snap.tiles.w) || 20, rows = (snap.tiles && snap.tiles.h) || 16;
        pre = m61DecodeFloors(sm, cols, rows);
        try { rawHintMap = m61HintMapOf(pre.floors); } catch (eHM0) {}
        /* M6.5 [P0] 이미 오염된 저장본(다른 층 가구가 섞여 중복) 자동 복구 — 원래 소속 층 기준 중복 제거 */
        try {
          var repR = m61DedupeFloors(pre.floors); repR0 = repR;
          if (repR.removed || repR.dedupedSame || repR.floorFix || repR.dupUids) {
            M61.integrity.repairs += repR.removed;
            M61.integrity.deduped += repR.dedupedSame;
            var migR = m61MigrationRecord(repR, 'restore');
            /* M6.51 [P0] 기존 오염 저장 마이그레이션 원본 스냅샷을 별도 백업 키에 안전 보존 */
            if (repR.crossRemoved || repR.ambiguous.length || repR.dedupedSame) {
              try { if (m61WriteCorruptBackup(snap, migR, null)) migR.backupKey = m653KeyNow(); } catch (eBK) {}
              try { M61.integrity.migrations++; M61.integrity.lastMigration = migR; } catch (eM1) {}
            }
            M61.integrity.lastRepair = { at: Date.now(), from: 'restore', removed: repR.removed, dedupedSame: repR.dedupedSame, floorFix: repR.floorFix, details: repR.details, counts: repR.counts, dupUids: repR.dupUids, addedBackup: migR.backupKey, ambiguous: repR.ambiguous.length, backupKey: migR.backupKey };
          }
        } catch (eRepR) {}
        M61.floors = pre.floors;
        M61.active = pre.active | 0; M61.ctx = pre.active | 0;
        M61.seen5F = !!pre.seen5F;
        M61.ready = true;
        M61.elev = { floor: 0, state: 'idle', timer: 0, doorT: 0, target: 0, riders: [], wait: [], display: null, lastDing: null, trips: 0, maxRiders: 0 };
        m61RebuildMaps();
        m61UseFloor(M61.active);
      } catch (ePre) { pre = null; M61.ready = false; }
    } else {
      M61.ready = false;
    }
    var ok;
    M61.restoring = true;
    try { ok = __m61PrevRestoreSnap.apply(this, arguments); }
    catch (e) { M61.restoring = false; if (!pre) M61.ready = false; throw e; }
    M61.restoring = false;
    if (!ok) { M61.ready = false; return ok; }
    if (pre) {
      /* base restore 가 만든 G 의 active 층 배열을 preloaded 층 객체로 재결속 */
      M61.active = pre.active | 0; M61.ctx = pre.active | 0;
      G.m61 = { version: 1, active: M61.active, unlocked: pre.floors.map(function (f) { return !!f.unlocked; }), seen5F: !!pre.seen5F };
      m61RebuildMaps(); m61UseFloor(M61.active);
      try {
        var gf = sm.guestFloors || {}, sf = sm.staffFloors || {}, jf = sm.jobFloors || {};
        for (var i = 0; i < G.guests.length; i++) { var g = G.guests[i]; if (g) g.floor = (gf[g.id] !== undefined) ? (gf[g.id] | 0) : 0; }
        for (var k = 0; k < G.staff.length; k++) { var s = G.staff[k]; if (s) s.floor = (sf[s.id] !== undefined) ? (sf[s.id] | 0) : 0; }
        for (var j = 0; j < G.jobs.length; j++) { var jo = G.jobs[j]; if (jo) jo.floorId = (jf[jo.id] !== undefined) ? (jf[jo.id] | 0) : 0; }
        if (sm.elev) M61.elev.floor = sm.elev.floor | 0;
      } catch (eF) {}
      m61RefreshAll();
      try { if (typeof m602SyncRoomStatuses === 'function') { for (var ff = 0; ff < 5; ff++) { m61UseFloor(ff); m602SyncRoomStatuses(); } } } catch (eS) {}
      m61UseFloor(M61.active);
      /* M6.2.2 — 저장된 상태가 빈 상층이면 로드 직후에도 최소 랜딩 보장 */
      try { if (M61.active >= 1) m61EnsureLanding(M61.active, { noSave: true }); } catch (eLand2) {}
      /* M6.6.1 [P0] 독립 무결성 감사 — 중복 0건이어도 유일 UID 오염(층 소속 뒤틀림·필수 가구 결손·유령 구역) 검출 */
      try {
        var audR = m61AuditFloorHealth(M61.floors, { hintMap: rawHintMap, hintMismatch: repR0 ? repR0.hintMismatch : null, from: 'restore' });
        M61.integrity.audits = (M61.integrity.audits || 0) + 1;
        M61.integrity.health = audR; M61.integrity.healthSlotId = m653Slug();
        M61.integrity.lastCheck = { at: m61Now(), active: M61.active, counts: audR.counts, repairs: M61.integrity.repairs, deduped: M61.integrity.deduped };
        if (audR.corrupt) {
          M61.integrity.corruptions = (M61.integrity.corruptions || 0) + 1;
          var recA = m61AuditRecord(audR, 'restore', M61.integrity.lastMigration);
          var wroteA = false;
          try { wroteA = m61WriteCorruptBackup(snap, { at: recA.at, from: 'restore', counts: audR.counts }, { reason: 'unique_uid_corruption', audit: audR, migration: recA.migration, guidance: m61AuditGuidance(audR) }); } catch (eBKA) {}
          if (wroteA) recA.backupKey = m653KeyNow();
          var pg = null; try { pg = m61ScanPriorGoodSnapshots(); } catch (ePG) {}
          /* M6.6.1 [P0] 핀 고정 성공(read-back 검증) 후보만 priorGood 으로 노출(fail-closed) */
          try { m61SetPriorGood(pg); } catch (ePGS) {}
          M61.integrity.lastAudit = recA;
        } else {
          M61.integrity.lastAudit = null; try { m61SetPriorGood(null); } catch (ePG1) {}
          M61.integrity.pinVerified = false; M61.integrity.pinError = null;
          try { m653UpdateCleanDiag(audR); } catch (eCD) {}
        }
      } catch (eAudR) {}
    } else {
      /* 레거시 1층 저장 → floorId 0 무손실 */
      M61.ready = false;
      m61FromG();
      m61RefreshAll();
      try { if (typeof m602AutoCleanTick === 'function') { m61UseFloor(0); m602AutoCleanTick(); } } catch (eL) {}
      m61UseFloor(0);
      try {
        var audL = m61AuditFloorHealth(M61.floors, { hintMap: null, hintMismatch: null, from: 'restore-legacy' });
        M61.integrity.audits = (M61.integrity.audits || 0) + 1;
        M61.integrity.health = audL; M61.integrity.healthSlotId = m653Slug();
        if (!audL.corrupt) { M61.integrity.lastAudit = null; M61.integrity.priorGood = null; M61._priorGoodSnap = null; }
      } catch (eAudL) {}
    }
    try { m61RailSync(); } catch (eR) {}
    return ok;
  };

  /* 새 게임들 */
  try {
    var __m61NewGame = newGame;
    newGame = function () { var r = __m61NewGame.apply(this, arguments); try { m61AfterNewGame(); } catch (e) {} return r; };
    var __m61NewEmpty = newEmptyGame;
    newEmptyGame = function () { var r = __m61NewEmpty.apply(this, arguments); try { m61AfterNewGame(); } catch (e) {} return r; };
    var __m61NewGosh = newGoshiwonGame;
    newGoshiwonGame = function () { var r = __m61NewGosh.apply(this, arguments); try { m61AfterNewGame(); } catch (e) {} return r; };
  } catch (eNew61) {}

  /* ---------------- 7) 해금 · 층 전환 · 레일 UI ---------------- */
  function m61Unlocked(f) { return !!(M61.floors[f] && M61.floors[f].unlocked); }
  function m61UnlockCost(f) { return M61.unlockCost[f | 0] || 0; }
  /* M6.2.3 — 상층 해금 사전 가드(소프트락 차단): 1F 객실 ≥1 · 해금 후 잔고 ≥ 400원(최소 방 개설비) */
  var M61_UNLOCK_RESERVE = 400;
  var M61_UNLOCK_GUARD_MSG = '1층 객실 1개 이상이고 해금 후 400원 이상 필요';
  function m61FloorRoomCount(f) {
    try { var fl = M61.floors[f | 0]; if (!fl) return 0; var n = 0; for (var i = 0; i < fl.zones.length; i++) if (fl.zones[i] && fl.zones[i].type === 'room') n++; return n; } catch (e) { return 0; }
  }
  function m61UnlockGuard(f) {
    f = f | 0;
    var cost = m61UnlockCost(f);
    var room1 = m61FloorRoomCount(0);
    var reserve = M61_UNLOCK_RESERVE;
    var after = G ? Math.round((G.cash - cost) * 100) / 100 : 0;
    var out = { ok: false, reason: '', msg: M61_UNLOCK_GUARD_MSG, cost: cost, room1: room1, reserve: reserve, after: after };
    if (room1 < 1) { out.reason = 'need_room1'; return out; }
    if (!G || G.cash < cost + reserve) { out.reason = (G && G.cash < cost) ? 'cash' : 'need_reserve'; return out; }
    out.ok = true; return out;
  }
  function m61Unlock(f, opts) {
    opts = opts || {};
    f = f | 0;
    if (f < 1 || f > 4) return { ok: false, reason: 'range' };
    if (!M61.floors[f]) return { ok: false, reason: 'nofloor' };
    if (M61.floors[f].unlocked) return { ok: true, already: true, floor: f };
    if (!M61.floors[f - 1].unlocked) return { ok: false, reason: 'prev' };
    var guard = m61UnlockGuard(f);
    if (!guard.ok && !opts.force) {
      try {
        M61.stats.unlockBlocked = (M61.stats.unlockBlocked || 0) + 1;
        M61.lastUnlockBlock = { floor: f, reason: guard.reason, msg: guard.msg, room1: guard.room1, reserve: guard.reserve, cost: guard.cost, cash: G.cash, after: guard.after, at: Date.now() };
      } catch (eG) {}
      return { ok: false, reason: guard.reason, msg: guard.msg, cost: guard.cost, room1: guard.room1, reserve: guard.reserve, after: guard.after, guard: true };
    }
    var cost = m61UnlockCost(f);
    if (G.cash < cost) return { ok: false, reason: 'cash', cost: cost };
    G.cash = m61Cent(G.cash - cost);
    G.daily.capex = m61Cent((G.daily.capex || 0) + cost);
    M61.floors[f].unlocked = true;
    if (G.m61) G.m61.unlocked = M61.floors.map(function (x) { return !!x.unlocked; });
    M61.stats.unlocks++;
    M61.lastUnlock = { floor: f, cost: cost, at: Date.now(), day: G.day, cash: G.cash };
    if (f === 4) M61.seen5F = true;
    /* M6.2.2 — 빈 상층 자동 랜딩: 최소 연결 복도 + 계단 코어(무료) — 해금 직후 '자리 없음' 막힘 해소 */
    try { m61EnsureLanding(f); } catch (eLand0) {}
    /* M6.2.3 — 빈 1F(구역 0) 상태에서도 위층과 실제로 이어지도록 1F 연결 코어 100% 보장 */
    try { m61EnsureTransitPair(f); } catch (eLandPair) {}
    try { m61RefreshFloor(f); } catch (e0) {}
    try { if (typeof saveState === 'function') saveState(true); } catch (e1) {}
    try { m61RailSync(); } catch (e2) {}
    return { ok: true, floor: f, cost: cost, line: M61.unlockLines[f], btn: M61.unlockBtns[f] };
  }

  /* ---------------- 7-b) M6.2.2 — 빈 상층 자동 랜딩(최소 연결 복도 + 계단 코어) ----------------
   * 상층(2F~5F) 해금 시(및 이미 열려 있으나 구역·슬롯이 없는 빈 층 감지 시) 엘리베이터/계단 도착 셀 앞에
   * 최소 연결 복도(5×2)를 무료로 자동 보장하고, 층에 수직 이동 코어가 없으면 계단(COM02, ready·무료)을 놓는다.
   * 아래 층에 코어가 없으면 그 층 허브 옆에도 계단 코어를 놓아 1F↔상층이 실제로 이어지게 한다.
   * 되돌리기 환급 악용 방지: 자동 랜딩은 source='landing' · paidCost 0 · landed 플래그(층당 1회)로 고정. */
  var m61LandingLog = [];
  function m61InstCells(inst) {
    try {
      var d = ITEM_BY_ID[inst.itemId]; if (!d) return [[inst.x, inst.y]];
      if (typeof footprintWorld === 'function') return footprintWorld(d, inst.rot || 0, inst.x, inst.y);
    } catch (e) {}
    return [[inst.x, inst.y]];
  }
  function m61FloorMaps(fl) {
    var zs = {}, is = {};
    for (var i = 0; i < fl.zones.length; i++) {
      var z = fl.zones[i];
      var x1 = Math.min(z.x1, z.x2), x2 = Math.max(z.x1, z.x2), y1 = Math.min(z.y1, z.y2), y2 = Math.max(z.y1, z.y2);
      for (var y = y1; y <= y2; y++) for (var x = x1; x <= x2; x++) zs[x + ',' + y] = 1;
    }
    for (var j = 0; j < fl.instances.length; j++) {
      var ic = m61InstCells(fl.instances[j]);
      for (var k = 0; k < ic.length; k++) is[ic[k][0] + ',' + ic[k][1]] = 1;
    }
    return { zs: zs, is: is };
  }
  function m61FloorFreeCell(fl, x, y, fm) {
    if (x < 0 || y < 0) return false;
    if (y >= fl.tiles.length) return false;
    var row = fl.tiles[y]; if (!row || x >= row.length) return false;
    var t = row[x]; if (!t) return false;
    if (t.wall || t.door || t.floor === 'road') return false;
    if (fm && fm.zs[x + ',' + y]) return false;
    if (fm && fm.is[x + ',' + y]) return false;
    return true;
  }
  function m61FloorHasReadyTransit(f) {
    var trs = M61.transits[f] || [];
    for (var i = 0; i < trs.length; i++) if (trs[i].ok && trs[i].ready) return true;
    return false;
  }
  function m61FloorNeedsLanding(f) {
    var fl = M61.floors[f]; if (!fl || !fl.unlocked) return false;
    if (f < 1) return false;
    if (fl.landed) return false;
    return !(fl.zones && fl.zones.length);   /* 구역이 하나도 없는 빈 층만 */
  }
  function m61AddLandingCorridor(f) {
    var fl = M61.floors[f]; if (!fl) return null;
    var rows = fl.tiles.length;
    var cols = (fl.tiles[0] && fl.tiles[0].length) || G.cols;
    var fm = m61FloorMaps(fl);
    var free = function (x, y) { return m61FloorFreeCell(fl, x, y, fm); };
    var needCore = !m61FloorHasReadyTransit(f);
    var best = null;
    for (var cy = 2; cy <= rows - 5; cy++) {
      for (var cx = 3; cx <= cols - 4; cx++) {
        var ok = true;
        for (var yy = cy - 1; yy <= cy + 2 && ok; yy++) for (var xx = cx - 3; xx <= cx + 3 && ok; xx++) {
          if (yy >= cy && yy <= cy + 1 && xx >= cx - 2 && xx <= cx + 2) continue;
          if (!free(xx, yy)) ok = false;
        }
        if (!ok) continue;
        for (var yy2 = cy; yy2 <= cy + 1 && ok; yy2++) for (var xx2 = cx - 2; xx2 <= cx + 2; xx2++) { if (!free(xx2, yy2)) { ok = false; break; } }
        if (!ok) continue;
        if (needCore && !free(cx, cy + 3)) continue;
        /* M6.3.1 — 부지 확장(36×22) 뒤에도 2~5F 고정 청사진(랜딩 복도 x10..14,y7..8 · 문 (12,9) · 코어 (12,10))과 좌표가 맞도록
           중앙 정렬 대신 청사진 기준점 (cx=12, cy=7)을 고정 앵커로 쓴다 (기존 26×16 에서도 같은 자리였음). */
        var sc = Math.abs(cx - 12) + Math.abs(cy - 7) * 1.1 + (cy > rows / 2 ? 1.5 : 0);
        if (!best || sc < best.sc) best = { cx: cx, cy: cy, sc: sc };
      }
    }
    if (!best) return null;
    var bx = best.cx, by = best.cy;
    var nCorr = 0; for (var zi = 0; zi < fl.zones.length; zi++) if (fl.zones[zi].type === 'corridor') nCorr++;
    var z = { id: 'z_' + (++G.seq), type: 'corridor', name: '복도 ' + (nCorr + 1), x1: bx - 2, y1: by, x2: bx + 2, y2: by + 1,
      clean: 100, status: 'invalid', reasonCodes: [], grade: 1, comfort: 0, area: 10, amenityTags: [], cells: [], m62landing: true };
    for (var y = by; y <= by + 1; y++) for (var x = bx - 2; x <= bx + 2; x++) {
      z.cells.push([x, y]); var t = fl.tiles[y][x]; t.floor = 'carpet'; t.pf = false; t.wall = false; t.door = false; t.pw = false; t.pd = false;
    }
    for (var ry = by - 1; ry <= by + 2; ry++) for (var rx = bx - 3; rx <= bx + 3; rx++) {
      if (ry >= by && ry <= by + 1 && rx >= bx - 2 && rx <= bx + 2) continue;
      var rt = fl.tiles[ry][rx];
      /* M6.7.15 — 랜딩 둘레에 이미 있는 문/구역 경계는 덮지 않는다 */
      if (rt.door && !(rx === bx && ry === by + 2)) continue;
      if (rx === bx && ry === by + 2) { rt.wall = false; rt.door = true; rt.pw = false; rt.pd = false; continue; }
      rt.wall = true; rt.door = false; rt.pw = false; rt.pd = false;
    }
    fl.zones.push(z);
    var coreInst = null;
    if (needCore) {
      var kt = fl.tiles[by + 3][bx]; kt.floor = 'wood'; kt.pf = false; kt.wall = false; kt.door = false; kt.pw = false; kt.pd = false;
      var def = ITEM_BY_ID['COM02'];
      coreInst = { uid: 'i_' + (++G.seq), itemId: 'COM02', x: bx, y: by + 3, rot: 0, state: 'ready', paidPrice: def ? def.price : 0,
        paidTxId: 'tx_landing_' + f + '_' + G.seq, paidCost: 0, source: 'landing', reserved: [], progress: 1, broken: false, floorId: f };
      try { if (G.paidTxIds) G.paidTxIds.push(coreInst.paidTxId); } catch (eP) {}
      fl.instances.push(coreInst);
    }
    m61RebuildMaps();
    return { zone: z, core: coreInst, cx: bx, cy: by, door: [bx, by + 2], coreCell: needCore ? [bx, by + 3] : null };
  }
  function m61AddLandingTransitNearHub(f) {
    if (f < 0 || f > 4 || !M61.floors[f]) return null;
    if (f > 0 && !M61.floors[f].unlocked) return null;
    if (m61FloorHasReadyTransit(f)) return null;
    var fl = M61.floors[f];
    var rows = fl.tiles.length;
    var cols = (fl.tiles[0] && fl.tiles[0].length) || G.cols;
    var fm = m61FloorMaps(fl);
    var free = function (x, y) { return m61FloorFreeCell(fl, x, y, fm); };
    var hubs = [];
    var pass;
    var order = ['corridor', 'lobby', 'room', 'restaurant', 'bar', 'spa', 'gym'];
    for (pass = 0; pass < order.length && !hubs.length; pass++) {
      for (var h = 0; h < fl.zones.length; h++) if (fl.zones[h].type === order[pass]) hubs.push(fl.zones[h]);
    }
    if (!hubs.length) for (var h0 = 0; h0 < fl.zones.length; h0++) hubs.push(fl.zones[h0]);
    /* M6.2.3 — 구역이 하나도 없는 빈 층(예: 강제 빈 1F·구 세이브)도 계단 코어를 100% 보장 */
    if (!hubs.length) { try { return m61AddLandingTransitFree(f); } catch (eFree) { return null; } }
    var dirs = [[1, 0], [-1, 0], [0, 1], [0, -1]];
    var best = null;
    for (var hi = 0; hi < hubs.length; hi++) {
      var hz = hubs[hi];
      var hcx = (hz.x1 + hz.x2 + 1) / 2, hcy = (hz.y1 + hz.y2 + 1) / 2;
      for (var y = hz.y1; y <= hz.y2; y++) for (var x = hz.x1; x <= hz.x2; x++) {
        for (var di = 0; di < 4; di++) {
          var rx = x + dirs[di][0], ry = y + dirs[di][1], ox = rx + dirs[di][0], oy = ry + dirs[di][1];
          if (ox < 0 || oy < 0 || ox >= cols || oy >= rows) continue;
          var tR = fl.tiles[ry] && fl.tiles[ry][rx]; if (!tR) continue;
          if (!tR.wall || tR.door) continue;   /* 벽만 문으로 열어 계단을 붙인다(기존 문 앞길은 막지 않음) */
          if (!free(ox, oy)) continue;
          var tO = fl.tiles[oy][ox]; if (tO.floor === 'road') continue;
          if (f === 0 && G.entry && ox === G.entry.x && oy === G.entry.y) continue;
          var sc = Math.abs(ox - hcx) + Math.abs(oy - hcy);
          if (!best || sc < best.sc) best = { rx: rx, ry: ry, ox: ox, oy: oy, sc: sc };
        }
      }
    }
    if (!best) return null;
    var dR = fl.tiles[best.ry][best.rx]; dR.wall = false; dR.door = true; dR.pw = false; dR.pd = false;
    var dO = fl.tiles[best.oy][best.ox]; dO.floor = 'wood'; dO.pf = false; dO.wall = false; dO.door = false; dO.pw = false; dO.pd = false;
    var def2 = ITEM_BY_ID['COM02'];
    var inst = { uid: 'i_' + (++G.seq), itemId: 'COM02', x: best.ox, y: best.oy, rot: 0, state: 'ready', paidPrice: def2 ? def2.price : 0,
      paidTxId: 'tx_landing_' + f + '_' + G.seq, paidCost: 0, source: 'landing', reserved: [], progress: 1, broken: false, floorId: f };
    try { if (G.paidTxIds) G.paidTxIds.push(inst.paidTxId); } catch (eP2) {}
    fl.instances.push(inst);
    m61RebuildMaps();
    return { core: inst, door: [best.rx, best.ry], coreCell: [best.ox, best.oy] };
  }
  /* M6.2.3 — 구역·허브가 없는 빈 층에도 무료 계단 코어를 자유 배치(입구 근처)
   * 강제 호출·구 세이브로 빈 1F 에 상층이 열려 있어도 1F↔상층 실제 연결을 100% 보장한다. */
  function m61AddLandingTransitFree(f) {
    if (f < 0 || f > 4 || !M61.floors[f]) return null;
    var fl = M61.floors[f];
    if (f > 0 && !fl.unlocked) return null;
    if (m61FloorHasReadyTransit(f)) return null;
    var rows = fl.tiles.length;
    var cols = (fl.tiles[0] && fl.tiles[0].length) || G.cols;
    var fm = m61FloorMaps(fl);
    var ex = (G.entry && G.entry.x) || Math.floor(cols / 2), ey = (G.entry && G.entry.y) || (rows - 1);
    var dirs = [[1, 0], [-1, 0], [0, 1], [0, -1]];
    var cands = [];
    for (var y = 0; y < rows; y++) for (var x = 0; x < cols; x++) {
      if (!m61FloorFreeCell(fl, x, y, fm)) continue;
      var t = fl.tiles[y][x]; if (!t || t.floor === 'road') continue;
      var hasNb = false;
      for (var d = 0; d < 4; d++) {
        var nx = x + dirs[d][0], ny = y + dirs[d][1];
        if (nx < 0 || ny < 0 || nx >= cols || ny >= rows) continue;
        var nt = fl.tiles[ny][nx];
        if (nt && !nt.wall && !nt.door && nt.floor !== 'road' && !fm.is[nx + ',' + ny]) { hasNb = true; break; }
      }
      if (!hasNb) continue;
      cands.push({ x: x, y: y, dist: Math.abs(x - ex) + Math.abs(y - ey) + (y >= rows - 1 ? 50 : 0) });
    }
    if (!cands.length) return null;
    cands.sort(function (a, b) { return a.dist - b.dist; });
    var c = cands[0];
    var tc = fl.tiles[c.y][c.x]; tc.floor = 'wood'; tc.wall = false; tc.door = false; tc.pw = false; tc.pd = false; tc.pf = false;
    var def = ITEM_BY_ID['COM02'];
    var inst = { uid: 'i_' + (++G.seq), itemId: 'COM02', x: c.x, y: c.y, rot: 0, state: 'ready', paidPrice: def ? def.price : 0,
      paidTxId: 'tx_landing_' + f + '_' + G.seq, paidCost: 0, source: 'landing', reserved: [], progress: 1, broken: false, floorId: f, freeStanding: true };
    try { if (G.paidTxIds) G.paidTxIds.push(inst.paidTxId); } catch (eP2) {}
    fl.instances.push(inst);
    m61RebuildMaps();
    return { core: inst, coreCell: [c.x, c.y], door: null, free: true };
  }
  /* M6.2.3 — 위층에 ready 코어가 있는데 아래층(또는 1F)에 코어가 없으면 연결 코어를 함께 보장 */
  function m61EnsureTransitPair(f) {
    try {
      f = f | 0;
      if (!M61.ready || f < 1 || f > 4) return null;
      var fl = M61.floors[f]; if (!fl || !fl.unlocked) return null;
      /* M6.2.3 — 캐시(transits) 대신 실제 인스턴스에서 다시 계산(코어를 직접 지운 레거시·테스트 상태 오판 방지) */
      try { m61RebuildMaps(); } catch (eRb) {}
      if (!m61FloorHasReadyTransit(f)) return null;
      if (m61FloorHasReadyTransit(f - 1)) return null;
      var r = m61AddLandingTransitNearHub(f - 1);
      if (r) { try { m61RebuildMaps(); } catch (eR) {} try { m61RefreshFloor(f - 1); } catch (eR2) {} }
      return r;
    } catch (e) { return null; }
  }
  /* M6.2.3 — 빈 1F(객실 0·구역 0)에 상층이 열려 있는 레거시/강제 상태 감지 → 상층 랜딩 + 1F 연결 코어 보장 */
  function m61EnsureEmptyFirstFloorLanding() {
    try {
      if (!M61.ready) return null;
      var fl0 = M61.floors[0]; if (!fl0) return null;
      try { m61RebuildMaps(); } catch (eRb0) {}
      if (m61FloorRoomCount(0) > 0) return null;
      var out = null;
      for (var f = 1; f < 5; f++) {
        var fl = M61.floors[f]; if (!fl || !fl.unlocked) continue;
        if (m61FloorNeedsLanding(f)) { var r = m61EnsureLanding(f); if (r) out = r; }
        if (!m61FloorHasReadyTransit(0)) {
          var fb = null;
          try { fb = m61FloorHasReadyTransit(f) ? m61AddLandingTransitNearHub(0) : m61AddLandingTransitFree(0); } catch (eF) { fb = null; }
          if (fb) { out = out || fb; try { m61RebuildMaps(); } catch (eR) {} try { m61RefreshFloor(0); } catch (eR2) {} }
        }
      }
      return out;
    } catch (e) { return null; }
  }
  function m61EnsureLanding(f, opts) {
    f = f | 0; opts = opts || {};
    if (!M61.ready || f < 1 || f > 4) return null;
    if (!m61FloorNeedsLanding(f)) return null;
    var fl = M61.floors[f];
    var prevCtx = M61.ctx | 0;
    var res = null;
    try {
      m61UseFloor(f);
      res = m61AddLandingCorridor(f);
      if (!res) { m61UseFloor(prevCtx); return null; }
      var below = null;
      try { below = m61AddLandingTransitNearHub(f - 1); } catch (eB) {}
      fl.landed = true;
      m61RebuildMaps();
      try { m61RefreshAll(); } catch (eR) {}
      res.below = below ? { coreCell: below.coreCell, door: below.door } : null;
      if (!below) { try { m61EnsureTransitPair(f); } catch (eTP) {} }
      res.floor = f;
      m61LandingLog.push({ f: f, zoneId: res.zone.id, coreUid: res.core ? res.core.uid : null, cx: res.cx, cy: res.cy, hasCore: !!res.core, at: Date.now() });
      if (m61LandingLog.length > 40) m61LandingLog.shift();
      try { if (typeof saveState === 'function' && !opts.noSave) saveState(true); } catch (eS) {}
    } catch (e) { res = null; }
    if ((M61.ctx | 0) !== prevCtx) m61UseFloor(prevCtx);
    return res;
  }
  function m61SwitchFloor(f, opts) {
    f = f | 0; opts = opts || {};
    if (f < 0 || f > 4 || !M61.floors[f]) return false;
    if (!M61.floors[f].unlocked) { m61ShowFloorCard(f); return false; }
    if (f === M61.active && !opts.force) { m61RailSync(); return true; }
    /* M6.6.1 [GPT #573 P1-2] — 층 전환 시 미리보기·고스트 즉시 취소(다른 층에서 확정되는 유료 건설 차단) */
    try { if (typeof window !== 'undefined' && typeof window.__HA_M63_FLUSH__ === 'function') window.__HA_M63_FLUSH__('floor'); } catch (eFl) {}
    try { if (view3d && typeof view3d.camState === 'function' && M61.floors[M61.active]) M61.floors[M61.active].camera = view3d.camState(); } catch (eCam) {}
    M61.active = f;
    if (G.m61) G.m61.active = f;
    m61UseFloor(f);
    /* M6.2.2 — 이미 열려 있으나 복도·슬롯이 없는 빈 층 감지 시 최소 랜딩 자동 보장 */
    try { if (f >= 1) m61EnsureLanding(f); } catch (eLand1) {}
    /* M6.2.3 — 상층 이동 시 1F↔상층 연결 코어 / 빈 1F 레거시 랜딩 보장 */
    try { if (f >= 1) m61EnsureTransitPair(f); } catch (eLandPair1) {}
    try { m61EnsureEmptyFirstFloorLanding(); } catch (eLandPair2) {}
    try { selected = null; } catch (eS) {}
    try { if (typeof inspectorOpen !== 'undefined') { inspectorOpen = false; if (inspectPanel && inspectPanel.classList) inspectPanel.classList.remove('show'); } } catch (eI) {}
    try { M61.lastSwapUndo = null; } catch (eU) {}
    try { if (typeof window !== 'undefined' && window.__HA_M602__ && window.__HA_M602__.hideBar) window.__HA_M602__.hideBar(); } catch (eB) {}
    try { m61RefreshFloor(f); } catch (eR) {}
    try { if (typeof centerCamera === 'function') centerCamera(); } catch (eC) {}
    try { if (typeof updateHud === 'function') updateHud(); } catch (eH2) {}
    try { if (typeof updateInspector === 'function' && typeof inspectorOpen !== 'undefined' && inspectorOpen) updateInspector(); } catch (eI2) {}
    M61.stats.switches++;
    /* 0.25s 부드러운 전환 */
    try {
      var cv = document.getElementById('m3Canvas') || document.getElementById('mapCanvas');
      if (cv && cv.classList) { cv.classList.remove('m61-floorfade'); void cv.offsetWidth; cv.classList.add('m61-floorfade'); }
    } catch (eF) {}
    /* 층 이름 토스트 1초 (연속 탭은 마지막만) */
    try {
      if (M61.toastTimer) { clearTimeout(M61.toastTimer); M61.toastTimer = null; }
      var el = document.getElementById('toast');
      if (el) {
        el.textContent = '🏢 ' + (f + 1) + 'F' + (f === 0 ? ' 로비' : '');
        el.classList.add('show');
        M61.toastTimer = setTimeout(function () { try { el.classList.remove('show'); } catch (eT) {} M61.toastTimer = null; }, 1000);
      }
    } catch (eT2) {}
    try { m61RailSync(); } catch (eRS) {}
    try { if (typeof saveState === 'function') saveState(true); } catch (eSV) {}
    return true;
  }

  /* 층 확인/해금 카드 */
  function m61EnsureFloorModal() {
    if (!m61Dom) return null;
    var el = document.getElementById('m61FloorModal');
    if (el) return el;
    el = document.createElement('div');
    el.id = 'm61FloorModal'; el.className = 'm61-fmodal'; el.hidden = true;
    el.setAttribute('role', 'dialog'); el.setAttribute('aria-modal', 'true');
    document.body.appendChild(el);
    el.addEventListener('click', function (ev) {
      try {
        var t = ev && ev.target; if (!t || !t.closest) return;
        if (t.closest('[data-m61cancel]') || t === el) { ev.preventDefault(); ev.stopPropagation(); m61CloseFloorModal(); return; }
        if (t.closest('[data-m61confirm]')) { ev.preventDefault(); ev.stopPropagation(); m61ConfirmUnlock(); return; }
        if (t.closest('[data-m61go]')) { ev.preventDefault(); ev.stopPropagation(); var f = M61.modalFloor | 0; m61CloseFloorModal(); m61SwitchFloor(f, { force: true }); return; }
        var pk = t.closest('[data-m61pick]');
        if (pk) { ev.preventDefault(); ev.stopPropagation(); var pf = parseInt(pk.getAttribute('data-m61pick'), 10) | 0; m61CloseFloorModal(); if (M61.floors[pf] && M61.floors[pf].unlocked) m61SwitchFloor(pf); else { M61.modalFloor = pf; m61ShowFloorCard(pf); } return; }
      } catch (e) {}
    });
    return el;
  }
  function m61CloseFloorModal() {
    try { var el = document.getElementById('m61FloorModal'); if (el) el.hidden = true; } catch (e) {}
    M61.modalMode = null;
  }
  function m61ShowFloorCard(f) {
    f = f | 0;
    if (f < 0 || f > 4) return false;
    var el = m61EnsureFloorModal(); if (!el) return false;
    var fl = M61.floors[f]; if (!fl) return false;
    if (fl.unlocked) { m61SwitchFloor(f); return true; }
    var cost = m61UnlockCost(f);
    var prevOk = f > 0 && M61.floors[f - 1].unlocked;
    var afford = G.cash >= cost;
    var transitOk = true;   /* 해금 후 계단·엘리베이터를 설치하면 객실·시설 오픈 가능 (없으면 ⚠ 경고) */
    /* M6.2.3 — 해금 사전 가드: 1F 객실 ≥1 + 해금 후 잔고 ≥ 400원(최소 방 개설비) */
    var guard = m61UnlockGuard(f);
    if (prevOk && afford && transitOk && !guard.ok) { try { m61Toast(M61_UNLOCK_GUARD_MSG); } catch (eTg) {} }
    M61.modalFloor = f;
    var html = '';
    if (prevOk && afford && transitOk && guard.ok) {
      M61.modalMode = 'confirm';
      html = '<div class="m61-fm-card">' +
        '<div class="m61-fm-ribbon">🏢 ' + (f + 1) + '층 공사 현장</div>' +
        '<div class="m61-fm-ava">' + (m61Win && window.__HA_M49__ && window.__HA_M49__.portraitSvg ? (function(){ try { return window.__HA_M49__.portraitSvg('welcome'); } catch(e){ return '🏗️'; } })() : '🏗️') + '</div>' +
        '<div class="m61-fm-say">여기는 아직 공사 중이에요. <b>' + m61Num(cost) + '원</b> 모으면 문을 열 수 있어요!</div>' +
        '<div class="m61-fm-cost">' + (f + 1) + '층 여는 비용 <b>' + m61Num(cost) + '원</b> · 보유 ' + m61Num(G.cash) + '원</div>' +
        (f === 2 ? '<div class="m61-fm-need" data-m631-gymnote="1">🏋️ 3층을 열면 헬스장도 함께 해금돼요 — 3F 청사진(헬스장 + 방 2)을 바로 지을 수 있어요.</div>' : '') +
        '<div class="m61-fm-acts"><button type="button" class="m61-fm-ok" data-m61confirm="' + f + '">🔓 문 열기 (' + m61Num(cost) + '원)</button>' +
        '<button type="button" class="m61-fm-no" data-m61cancel="1">취소</button></div></div>';
    } else {
      M61.modalMode = 'deny';
      var msg = !prevOk ? ('먼저 ' + f + '층을 열어야 해요!') : (!transitOk ? '⚠ 계단·엘리베이터가 없으면 이 층의 객실·시설을 열 수 없어요!' : (!guard.ok ? M61_UNLOCK_GUARD_MSG : '조금만 더 모으면 열려요. 손님 몇 분만 더 모셔볼까요?'));
      var guardLine = (!guard.ok && prevOk && afford && transitOk)
        ? '<div class="m61-fm-need">🔒 1층 객실 ' + guard.room1 + '개 · 해금 후 잔고 ' + m61Num(guard.after) + '원 → 1층 객실 1개 이상이고 해금 후 400원 이상 필요</div>'
        : '';
      html = '<div class="m61-fm-card">' +
        '<div class="m61-fm-ribbon">🏢 ' + (f + 1) + '층 공사 현장</div>' +
        '<div class="m61-fm-ava">🏗️</div>' +
        '<div class="m61-fm-say">' + m61Esc(msg) + '</div>' + guardLine +
        '<div class="m61-fm-cost">' + (f + 1) + '층 여는 비용 <b>' + m61Num(cost) + '원</b> · 보유 ' + m61Num(G.cash) + '원' + (afford ? '' : (' · 부족 ' + m61Num(cost - G.cash) + '원')) + '</div>' +
        '<div class="m61-fm-acts"><button type="button" class="m61-fm-no" data-m61cancel="1">닫기</button></div></div>';
    }
    el.innerHTML = html;
    el.setAttribute('data-floor', f); el.setAttribute('data-mode', M61.modalMode);
    el.hidden = false;
    return true;
  }
  function m61ConfirmUnlock() {
    var f = M61.modalFloor | 0;
    var res = m61Unlock(f);
    if (!res.ok) { if (res.msg) { try { m61Toast(res.msg); } catch (ePm) {} } m61ShowFloorCard(f); return res; }
    m61ShowCelebration(f, res);
    return res;
  }
  function m61ShowCelebration(f, res) {
    var el = m61EnsureFloorModal(); if (!el) return null;
    M61.modalMode = 'celebrate';
    var extra = (f === 4) ? '<div class="m61-fm-5f">🏆 5층 달성! 꼭대기 층까지 올라온 몽글 호텔 — 계속 플레이할 수 있어요!</div>' : '';
    if (f === 2) extra += '<div class="m61-fm-need" data-m631-gymnote="1">🏋️ 3층 해금과 함께 헬스장도 열렸어요 — 3F 청사진(헬스장 + 방 2)을 지어 보세요.</div>';
    var html = '<div class="m61-fm-card celebrate" data-celebrate="' + f + '">' +
      '<div class="m61-fm-ribbon">🎉 ' + (f + 1) + '층 해금!</div>' +
      '<div class="m61-fm-ava">🎊</div>' +
      '<div class="m61-fm-say">' + m61Esc(M61.unlockLines[f]) + '</div>' + extra +
      '<div class="m61-fm-cost small">' + (f + 1) + '층 연 비용 ' + m61Num(res && res.cost || m61UnlockCost(f)) + '원 · 보유 ' + m61Num(G.cash) + '원</div>' +
      '<div class="m61-fm-acts"><button type="button" class="m61-fm-ok" data-m61go="' + f + '">' + m61Esc(M61.unlockBtns[f]) + '</button></div></div>';
    el.innerHTML = html;
    el.setAttribute('data-floor', f); el.setAttribute('data-mode', 'celebrate');
    el.hidden = false;
    try { if (typeof AudioFX !== 'undefined' && AudioFX.play) AudioFX.play('fanfare'); } catch (e0) {}
    try { if (typeof updateHud === 'function') updateHud(); } catch (e1) {}
    return M61.unlockLines[f];
  }

  /* 층 선택 목록 (짧은 화면 축소 레일용 · c3) */
  function m61ShowFloorList() {
    var el = m61EnsureFloorModal(); if (!el) return false;
    M61.modalMode = 'list';
    var rows = '';
    for (var f = 4; f >= 0; f--) {
      var fl = M61.floors[f]; if (!fl) continue;
      var un = !!fl.unlocked;
      rows += '<button type="button" class="m61-fl-row' + (f === M61.active ? ' on' : '') + (un ? '' : ' locked') + '" data-m61pick="' + f + '">' +
        '<b>' + (f + 1) + 'F</b><span>' + (un ? (f === M61.active ? '보는 중' : '이동') : ('🔒 해금 ' + m61Num(m61UnlockCost(f)) + '원')) + '</span></button>';
    }
    el.innerHTML = '<div class="m61-fm-card"><div class="m61-fm-ribbon">🏢 층 선택</div><div class="m61-fl-list">' + rows + '</div>' +
      '<div class="m61-fm-acts"><button type="button" class="m61-fm-no" data-m61cancel="1">닫기</button></div></div>';
    el.setAttribute('data-floor', M61.active); el.setAttribute('data-mode', 'list');
    el.hidden = false;
    return true;
  }

  /* 우측 48px 층 전환 레일 */
  function m61EnsureRail() {
    if (!m61Dom) return null;
    var el = document.getElementById('m61FloorRail');
    if (el) { M61.railBuilt = true; return el; }
    var host = document.getElementById('viewport') || document.body;
    el = document.createElement('div');
    el.id = 'm61FloorRail'; el.className = 'm61-rail'; el.setAttribute('role', 'navigation'); el.setAttribute('aria-label', '층 전환');
    var h = '';
    for (var f = 4; f >= 0; f--) {
      h += '<button type="button" class="m61-rail-btn" data-m61floor="' + f + '" aria-label="' + (f + 1) + '층">' +
        '<b>' + (f + 1) + 'F</b><small class="m61-rail-sub"></small><i class="m61-dot" hidden></i></button>';
    }
    el.innerHTML = h;
    host.appendChild(el);
    el.addEventListener('click', function (ev) {
      try {
        var t = ev && ev.target; if (!t || !t.closest) return;
        var b = t.closest('[data-m61floor]'); if (!b) return;
        ev.preventDefault(); ev.stopPropagation();
        var f = parseInt(b.getAttribute('data-m61floor'), 10) | 0;
        M61.stats.railClicks = (M61.stats.railClicks || 0) + 1;
        if (el.classList.contains('c3')) { m61ShowFloorList(); return; }
        if (!M61.floors[f] || !M61.floors[f].unlocked) { m61ShowFloorCard(f); return; }
        m61SwitchFloor(f);
      } catch (e) {}
    });
    M61.railBuilt = true;
    return el;
  }
  function m61FloorAttention(f) {
    var fl = M61.floors[f]; if (!fl) return false;
    if (f === 0 || fl.unlocked) {
      for (var i = 0; i < fl.zones.length; i++) { var z = fl.zones[i]; if (z && z.type === 'room' && ((Number(z.clean) || 0) < 70 || (z.reasonCodes && z.reasonCodes.length))) return true; }
      for (var k = 0; k < G.jobs.length; k++) { var j = G.jobs[k]; if (j && j.kind === 'clean' && j.state !== 'done' && m61JobFloor(j) === f) return true; }
      for (var g = 0; g < G.guests.length; g++) { var gu = G.guests[g]; if (!gu) continue; if ((gu.floor | 0) !== f) continue; if (gu.state === 'waitFront' || gu.state === 'enter' || gu.state === 'toFront' || gu.state === 'checkin' || gu.state === 'waitClean') return true; }
      if (M61.elev && M61.elev.wait && M61.elev.wait.length) { for (var we = 0; we < M61.elev.wait.length; we++) { var e = m61EntityById(M61.elev.wait[we]); if (e && (e.floor | 0) === f) return true; } }
    }
    return false;
  }
  /* 레일이 사이드 툴 아래 · 뷰포트 안에 들어오도록 크기 단계(c1→c2→c3→숨김)와 top 을 맞춘다 */
  function m61RailFit(rail) {
    if (!rail) return;
    var vp = document.getElementById('viewport'); if (!vp) return;
    var vr = vp.getBoundingClientRect();
    var st = document.querySelector('.side-tools'); var sr = st ? st.getBoundingClientRect() : null;
    var topBase = (sr && sr.height > 1) ? Math.round(sr.bottom - vr.top + 6) : 8;
    if (topBase < 8) topBase = 8;
    var bottomLimit = Math.round(vr.height - 6);
    /* 하단 스왑바·가이드 알약이 보이면 그 위까지 */
    var sb = document.getElementById('m602SwapBar');
    if (sb && !sb.hidden) { var sbr = sb.getBoundingClientRect(); if (sbr.height > 1) bottomLimit = Math.min(bottomLimit, Math.round(sbr.top - vr.top - 4)); }
    /* 가이드 알약 · 컨텍스트 바 · 고용 힌트가 보이면 그 위까지 */
    ['guidePill', 'm34CtxBar', 'hireHint'].forEach(function (id) {
      try {
        var el = document.getElementById(id); if (!el) return;
        if (el.hidden) return;
        var cs = getComputedStyle(el);
        if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity || '1') < 0.05) return;
        var r = el.getBoundingClientRect(); if (r.height < 1 || r.width < 1) return;
        if (r.right < vr.left + 332) return;   /* 레일 x-band(우측 50px: x≥332, 우측 끝 6px 여백)를 침범하지 않으면 무시 */
        bottomLimit = Math.min(bottomLimit, Math.round(r.top - vr.top - 4));
      } catch (e0) {}
    });
    var avail = bottomLimit - topBase;
    /* M6.1.1 — 버튼 44px 최소 유지: 풀(5버튼 44px) → 안 들어가면 현재 층 1버튼(c3 · 탭 시 층 목록) → 그래도 없으면 숨김 */
    rail.classList.remove('c1', 'c2', 'c3', 'm61-rail-hide');
    var h = rail.offsetHeight || 236;
    if (h > avail) {
      rail.classList.add('c3');
      h = rail.offsetHeight || 44;
      if (h > avail) { rail.classList.add('m61-rail-hide'); return; }
    }
    var topPx = topBase;
    if (topPx + h > bottomLimit) topPx = Math.max(2, bottomLimit - h);
    if (rail.style.top !== topPx + 'px') rail.style.top = topPx + 'px';
  }
  function m61RailSync() {
    if (!m61Dom) return;
    try {
      if (!M61.ready) return;
      var rail = m61EnsureRail(); if (!rail) return;
      var btns = rail.querySelectorAll('[data-m61floor]');
      for (var i = 0; i < btns.length; i++) {
        var b = btns[i]; var f = parseInt(b.getAttribute('data-m61floor'), 10) | 0;
        var fl = M61.floors[f]; var un = !!(fl && fl.unlocked);
        var on = (f === M61.active);
        var cls = 'm61-rail-btn' + (on ? ' on' : '') + (un ? '' : ' locked') + ((!un && M61.floors[f - 1] && M61.floors[f - 1].unlocked) ? ' next' : '');
        if (b.className !== cls) b.className = cls;
        var sub = b.querySelector('.m61-rail-sub');
        var subTxt = un ? (on ? '보는 중' : '') : ('🔒' + (m61UnlockCost(f) >= 1000 ? (m61UnlockCost(f) / 1000) + '천' : m61Num(m61UnlockCost(f))));
        if (sub && sub.textContent !== subTxt) sub.textContent = subTxt;
        var tip = un ? ((f + 1) + 'F로 이동') : ('🔒 ' + (f + 1) + '층 — 해금 ' + m61Num(m61UnlockCost(f)) + '원');
        if (b.title !== tip) b.title = tip;
        var dot = b.querySelector('.m61-dot');
        if (dot) { var att = !on && m61FloorAttention(f); if (dot.hidden === att) dot.hidden = !att; }
      }
      /* 위치·크기: 사이드 툴 아래 · 뷰포트 안에 딱 맞게 (겹침·잘림 0px) */
      try { m61RailFit(rail); } catch (ePos) {}
    } catch (e) {}
  }

  /* ---------------- 8) HUD 컴팩트(384px 2행) + 전 층 HUD 정보 ---------------- */
  var __m61PrevM60HudInfo = (typeof m60HudInfo === 'function') ? m60HudInfo : null;
  if (__m61PrevM60HudInfo) {
    m60HudInfo = function () {
      var h = __m61PrevM60HudInfo.apply(this, arguments);
      try {
        if (M61.ready && h) {
          var op = 0, roomZones = {};
          for (var f = 0; f < 5; f++) { var fl = M61.floors[f]; if (!fl || (!fl.unlocked && f > 0)) continue; for (var i = 0; i < fl.zones.length; i++) { var z = fl.zones[i]; if (z && z.type === 'room' && z.status === 'valid') { op++; roomZones[z.id] = 1; } } }
          var roomSet = {}, pax = 0;
          for (var j = 0; j < G.guests.length; j++) {
            var g = G.guests[j]; if (!g) continue;
            if (g.m53cut || String(g.id).indexOf('c53_') === 0) continue;
            var st = g.state;
            if (st === 'toExit' || st === 'resume') continue;
            if (st === 'toRoom' || st === 'inRoom') {
              var zid = g.zoneId || g.stayZoneId || null;
              if (!zid && g.roomUid) { try { var it2 = instByUid(g.roomUid); if (it2) { var zz2 = zoneById(g.stayZoneId) || zoneFromInstFloor(it2); if (zz2) zid = zz2.id; } } catch (eZ2) {} }
              if (!zid || !roomZones[zid]) continue;
              roomSet[zid] = 1; pax++;
            }
          }
          var rooms = Object.keys(roomSet).length; if (rooms > op) rooms = op;
          h.op = op; h.rooms = rooms; h.inRoom = rooms; h.pax = pax; h.roomIds = Object.keys(roomSet);
          h.text = '🏨' + rooms + '/' + op + (pax > 0 ? ('·👥' + pax + '명') : '') + (h.teams > 0 ? ('·⏳' + h.teams + '팀') : '');
          h.title = '객실 ' + rooms + '/' + op + ' · 투숙 ' + pax + '명 · 대기 ' + h.teams + '팀' + (h.waitGuests > 0 ? ('(' + h.waitGuests + '명)') : '');
        }
      } catch (e) {}
      return h;
    };
  }
  function zoneFromInstFloor(it) {
    try {
      var fl = M61.floors[it.floorId | 0]; if (!fl) return null;
      for (var i = 0; i < fl.zones.length; i++) { var z = fl.zones[i]; if (it.x >= z.x1 && it.x <= z.x2 && it.y >= z.y1 && it.y <= z.y2) return z; }
    } catch (e) {}
    return null;
  }
  function m61HudFix() {
    if (!m61Dom) return;
    try {
      var pill = document.getElementById('guestPill'); if (!pill) return;
      var eb = document.getElementById('expandBtn');
      var stats = document.querySelector('.toprow .stats');
      var toprow = document.querySelector('.toprow');
      if (!stats || !toprow) return;
      /* M6.7.14 [#20616/#20649] — 한 줄에 모자라면 단계별 컴팩트(hud1c → hud1d → hud1e)로 잘림 0px 유지 */
      var changed = false, tiers = ['m61-hud1c', 'm61-hud1d', 'm61-hud1e'];
      for (var ti = 0; ti < tiers.length; ti++) {
        var nx = stats.scrollWidth > stats.clientWidth + 1;
        if (!nx && eb) { var prT = pill.getBoundingClientRect(), erT = eb.getBoundingClientRect(); if (prT.right > erT.left - 1) nx = true; }
        if (!nx) break;
        if (!toprow.classList.contains(tiers[ti])) { toprow.classList.add(tiers[ti]); changed = true; }
      }
      if (changed) { try { if (window.__HA_M42__ && typeof __HA_M42__.layout === 'function') __HA_M42__.layout(); } catch (eL) {} }
    } catch (e) {}
  }
  var __m61PrevUpdateHud = updateHud;
  updateHud = function () {
    var r = __m61PrevUpdateHud.apply(this, arguments);
    if (M61.ready) {
      try { m61HudFix(); } catch (e0) {}
      try { m61RailSync(); } catch (e1) {}
      try { m61UpdateElevBadge(); } catch (e2) {}
      try { m61SwapUndoBar(); } catch (e3) {}
    }
    return r;
  };

  /* 엘리베이터 표시 배지 (딩동♪ ▲2F ≤2초) */
  function m61UpdateElevBadge() {
    if (!m61Dom) return;
    try {
      var b = document.getElementById('m61ElevBadge');
      var E = M61.elev; var disp = E && E.display && m61Now() <= E.display.until ? E.display : null;
      if (!disp) { if (b) b.hidden = true; return; }
      if (!b) {
        b = document.createElement('div'); b.id = 'm61ElevBadge'; b.className = 'm61-elev-badge'; b.hidden = true;
        (document.getElementById('viewport') || document.body).appendChild(b);
      }
      var txt = '🛗 ' + (disp.kind === 'open' ? '딩동♪ ' : '') + disp.text;
      if (b.textContent !== txt) b.textContent = txt;
      if (b.hidden) b.hidden = false;
    } catch (e) {}
  }

  /* ---------------- 9) 3★ 교체 슬롯 연동 + 즉시 Undo ---------------- */
  var __m61PrevBedSwap = m601BedSwap;
  m601BedSwap = function (zid, kind, dryRun) {
    if (dryRun) return __m61PrevBedSwap.apply(this, arguments);
    var z = zoneById(zid);
    var oldInst = null, oldIdx = -1;
    try { if (z) { oldInst = m601FindRoomBed(z); if (oldInst) oldIdx = G.instances.indexOf(oldInst); } } catch (e0) {}
    var snapOld = oldInst ? { uid: oldInst.uid, itemId: oldInst.itemId, x: oldInst.x, y: oldInst.y, rot: oldInst.rot, state: oldInst.state, paidPrice: oldInst.paidPrice, paidTxId: oldInst.paidTxId, paidCost: oldInst.paidCost, source: oldInst.source, reserved: (oldInst.reserved || []).slice(), progress: oldInst.progress || 0, broken: !!oldInst.broken, obj: oldInst } : null;
    var jobsSnap = [];
    try { for (var i = 0; i < G.jobs.length; i++) { var j = G.jobs[i]; if (oldInst && j.targetUid === oldInst.uid) jobsSnap.push(j); } } catch (e1) {}
    var seqBefore = (typeof G !== 'undefined' && G) ? G.seq : 0;
    var cashBefore = G.cash, refBefore = G.daily.refunds || 0, capBefore = G.daily.capex || 0;
    var res = __m61PrevBedSwap.apply(this, arguments);
    try {
      if (res && res.ok && snapOld) {
        var newInst = instByUid(res.uid);
        var newSnap = newInst ? { uid: newInst.uid, itemId: newInst.itemId, x: newInst.x, y: newInst.y, rot: newInst.rot, state: newInst.state, paidPrice: newInst.paidPrice, paidTxId: newInst.paidTxId, paidCost: newInst.paidCost, source: newInst.source, reserved: [], progress: newInst.progress || 1, broken: false, obj: newInst } : null;
        M61.lastSwapUndo = { zoneId: zid, at: Date.now(), old: snapOld, added: newSnap, oldIdx: oldIdx, jobs: jobsSnap, seqBefore: seqBefore,
          cashBefore: cashBefore, refBefore: refBefore, capBefore: capBefore, diff: res.diff, refund: res.refund, price: res.price, fromKind: (res.kind === 'single' ? 'queen' : res.kind), kind: res.kind };
        M61.stats.lastSwapUndoAt = Date.now();
        m61SwapUndoBar(true);
      }
    } catch (e2) {}
    return res;
  };
  function m61UndoSwap() {
    var U = M61.lastSwapUndo;
    if (!U) return { ok: false, reason: 'nou' };
    try {
      var z = zoneById(U.zoneId);
      if (!z) return { ok: false, reason: 'nozone' };
      /* 새 침대 제거 */
      if (U.added && U.added.obj) { var ni = G.instances.indexOf(U.added.obj); if (ni >= 0) G.instances.splice(ni, 1); }
      /* 기존 침대 완전 복원 (uid·paidCost·paidTxId·위치·상태 그대로) */
      var o = U.old.obj;
      o.itemId = U.old.itemId; o.x = U.old.x; o.y = U.old.y; o.rot = U.old.rot; o.state = U.old.state;
      o.paidPrice = U.old.paidPrice; o.paidTxId = U.old.paidTxId; o.paidCost = U.old.paidCost; o.source = U.old.source;
      o.reserved = (U.old.reserved || []).slice(); o.progress = U.old.progress; o.broken = U.old.broken;
      if (G.instances.indexOf(o) === -1) G.instances.splice(Math.max(0, Math.min(G.instances.length, U.oldIdx)), 0, o);
      /* 재정 정확 복구 */
      G.cash = m61Cent(U.cashBefore);
      G.daily.refunds = m61Cent(U.refBefore);
      G.daily.capex = m61Cent(U.capBefore);
      /* 교체 때 제거된 작업 복원 */
      for (var i = 0; i < U.jobs.length; i++) { if (G.jobs.indexOf(U.jobs[i]) === -1) G.jobs.push(U.jobs[i]); }
      reindexInstances(); bumpTopology();
      M61.stats.swapsUndone++;
      M61.lastSwapUndo = null;
      try { updateHud(); } catch (eH) {}
      try { saveState(true); } catch (eS) {}
      try { if (typeof m601Toast === 'function') m601Toast('↩ 침대 교체를 되돌렸어요 — 원래 침대·결제 내역 그대로'); } catch (eT) {}
      try { m61SwapUndoBar(true); } catch (eU) {}
      return { ok: true, zoneId: U.zoneId, itemId: o.itemId, paidCost: o.paidCost, cash: G.cash };
    } catch (e) { return { ok: false, reason: String(e && e.message || e) }; }
  }
  function m61EnsureUndoBar() {
    if (!m61Dom) return null;
    var el = document.getElementById('m61UndoBar');
    if (el) return el;
    el = document.createElement('div');
    el.id = 'm61UndoBar'; el.className = 'm61-undobar'; el.hidden = true;
    (document.getElementById('viewport') || document.body).appendChild(el);
    el.addEventListener('click', function (ev) {
      try {
        var t = ev && ev.target; if (!t || !t.closest) return;
        if (t.closest('[data-m61undo]')) { ev.preventDefault(); ev.stopPropagation(); m61UndoSwap(); }
        else if (t.closest('[data-m61undox]')) { ev.preventDefault(); ev.stopPropagation(); M61.lastSwapUndo = null; m61SwapUndoBar(true); }
      } catch (e) {}
    });
    return el;
  }
  function m61SwapUndoBar(force) {
    if (!m61Dom) return;
    try {
      var U = M61.lastSwapUndo;
      var bar = document.getElementById('m602SwapBar');
      var barVisible = !!(bar && !bar.hidden);
      var el = document.getElementById('m61UndoBar');
      if (!U || (!barVisible && !force)) { if (el) el.hidden = true; return; }
      if (!U || !barVisible) { if (el) el.hidden = true; return; }
      el = m61EnsureUndoBar(); if (!el) return;
      var z = zoneById(U.zoneId);
      if (!z || (typeof selected !== 'undefined' && selected && selected.kind === 'zone' && selected.id !== U.zoneId)) { el.hidden = true; return; }
      var oldName = (ITEM_BY_ID[U.old.itemId] || {}).name || U.old.itemId;
      var h = '<button type="button" class="m61-undo-btn" data-m61undo="1">↩ 되돌리기 · ' + m61Esc(oldName) + ' 복원</button>' +
        '<button type="button" class="m61-undo-x" data-m61undox="1" aria-label="되돌리기 닫기">✕</button>';
      if (el.innerHTML !== h) el.innerHTML = h;
      var br = bar.getBoundingClientRect(), vr = (document.getElementById('viewport') || document.body).getBoundingClientRect();
      var uh = el.offsetHeight || 42;
      var top = Math.max(4, Math.round(br.top - vr.top - uh - 5));
      el.style.top = top + 'px';
      el.setAttribute('data-zone', U.zoneId);
      if (el.hidden) el.hidden = false;
    } catch (e) {}
  }

  /* m34 방 가구 슬롯: 교체된 퀸/트윈도 침대 슬롯에 표시 ('＋ 침대' 오표시 0) */
  if (m61Win && window.__HA_M34_H__ && typeof window.__HA_M34_H__.zoneInspectorHtml === 'function') {
    var __m61PrevZoneInspectorHtml = window.__HA_M34_H__.zoneInspectorHtml;
    window.__HA_M34_H__.zoneInspectorHtml = function (z) {
      var html = '';
      try { html = __m61PrevZoneInspectorHtml.apply(this, arguments) || ''; } catch (e0) {}
      var hh = '';
      try {
        if (M61.ready && z && z.type === 'room') {
          var zf = z.floorId | 0;
          if (zf > 0) {
            if (!m61FloorHasTransit(zf)) hh = '<div class="m61-floorhint warn">⚠ 계단·엘리베이터 필요 — 수직 이동 시설을 설치해야 이 층 객실을 열 수 있어요</div>';
            else hh = '<div class="m61-floorhint">🏢 ' + (zf + 1) + 'F · 🌇 뷰 프리미엄 +' + m61ViewPremiumPct(zf) + '%</div>';
          }
        }
        if (M61.ready && z && z.type === 'room' && html.indexOf('data-m34slot="bed"') !== -1 && html.indexOf('data-m34slot="bed" title') === -1) {
          /* 이 방에 침대(퀸/트윈 포함)가 있는데 '＋ 침대' 로 보이면 실제 침대로 교체 */
          var fl = M61.floors[z.floorId | 0]; var bed = null; var bd = null;
          if (fl) for (var i = 0; i < fl.instances.length; i++) { var it = fl.instances[i]; if (it.x < z.x1 || it.x > z.x2 || it.y < z.y1 || it.y > z.y2) continue; var d = ITEM_BY_ID[it.itemId]; if (d && d.zoneTags && d.zoneTags.indexOf('bed') !== -1) { bed = it; bd = d; break; } }
          if (bed && bd) {
            var re = /<button class="m34-slot-chip" type="button" data-m34slot="bed" data-zone="[^"]*">＋ 침대<\/button>/;
            if (re.test(html)) html = html.replace(re, '<button class="m34-slot-chip filled" type="button" data-m34slot="bed" data-zone="' + m61Esc(z.id) + '">🛏️ ' + m61Esc(bd.name) + '<small>★' + (bd.tier || 1) + '</small></button>');
          }
        }
        if (hh) html = hh + html;
      } catch (e1) {}
      return html;
    };
  }

  /* ---------------- 10) 오프닝 중 시계/영업 정지 보강 (m58 simPaused 훅) ---------------- */
  if (m61Win && window.__HA_M58__ && typeof window.__HA_M58__.simPaused === 'function') {
    var __m61PrevSimPaused = window.__HA_M58__.simPaused;
    window.__HA_M58__.simPaused = function () {
      var p = false;
      try { p = __m61PrevSimPaused.apply(this, arguments); } catch (e0) {}
      try {
        if (!p && typeof document !== 'undefined') {
          var ov = document.getElementById('m49Opening');
          if (ov && !ov.hidden) p = true;
        }
      } catch (e1) {}
      if (p) M61.stats.openingFrozen++;
      return p;
    };
  }

  /* ---------------- 11) 5층 해금/공개 API ---------------- */
  function m61OnActive(e) { try { if (!M61.ready) return true; return ((e && typeof e.floor === 'number' ? e.floor : 0) | 0) === (M61.active | 0); } catch (x) { return true; } }
  function m61FloorInfo(f) {
    var fl = M61.floors[f]; if (!fl) return null;
    return { floorId: f, level: f + 1, unlocked: !!fl.unlocked, zones: fl.zones.length, instances: fl.instances.length,
      rooms: fl.zones.filter(function (z) { return z.type === 'room'; }).length, validRooms: fl.zones.filter(function (z) { return z.type === 'room' && z.status === 'valid'; }).length,
      transits: (M61.transits[f] || []).filter(function (t) { return t.ok; }).length, cost: M61.unlockCost[f], viewPct: m61ViewPremiumPct(f) };
  }
  function m61RailInfo() {
    if (!m61Dom) return null;
    var rail = document.getElementById('m61FloorRail');
    if (!rail) return null;
    var rr = rail.getBoundingClientRect();
    var vp = document.getElementById('viewport'); var vr = vp.getBoundingClientRect();
    var btns = [];
    var bs = rail.querySelectorAll('[data-m61floor]');
    for (var i = 0; i < bs.length; i++) {
      var b = bs[i]; var r = b.getBoundingClientRect();
      btns.push({ f: parseInt(b.getAttribute('data-m61floor'), 10) | 0, text: (b.textContent || '').replace(/\s+/g, ' ').trim(), cls: b.className, title: b.title,
        x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height), right: Math.round(r.right), dotHidden: b.querySelector('.m61-dot') ? b.querySelector('.m61-dot').hidden : null });
    }
    return { rect: { x: Math.round(rr.left), y: Math.round(rr.top), w: Math.round(rr.width), h: Math.round(rr.height), right: Math.round(rr.right), bottom: Math.round(rr.bottom) },
      vpRight: Math.round(vr.right), vpRightGap: Math.round(vr.right - Math.max.apply(null, btns.map(function (x) { return x.right; }).concat([rr.right]))),
      buttons: btns };
  }
  function m61HudMetrics() {
    try {
      var pill = document.getElementById('guestPill'); var eb = document.getElementById('expandBtn'); var stats = document.querySelector('.toprow .stats'); var toprow = document.querySelector('.toprow');
      if (!pill) return null;
      var pr = pill.getBoundingClientRect(); var er = eb.getBoundingClientRect(); var sr = stats.getBoundingClientRect();
      var pills = stats.querySelectorAll('.pill'); var cut = 0;
      for (var i = 0; i < pills.length; i++) { var p = pills[i]; if (p.scrollWidth > p.clientWidth + 1) cut++; }
      return { text: pill.textContent, cls: toprow.className, pillRight: Math.round(pr.right), expandLeft: Math.round(er.left), gapPx: Math.round(er.left - pr.right),
        statsScroll: stats.scrollWidth, statsClient: stats.clientWidth, pillsCut: cut, toprowH: Math.round(toprow.getBoundingClientRect().height),
        pillW: Math.round(pr.width), pillH: Math.round(pr.height) };
    } catch (e) { return null; }
  }
  function m61PathInfo(fromF, sx, sy, toF, tx, ty, actor) {
    var p = m61FindPath(fromF, sx, sy, toF, tx, ty, actor || null);
    if (!p) return null;
    return p.map(function (st) { return { x: st.x, y: st.y, f: st.f, link: st.link || null }; });
  }

  try {
    if (m61Win) {
      window.__HA_M61__ = {
        build: 'M6.6.5',
        ready: function () { return M61.ready; },
        active: function () { return M61.active; },
        activeFloor: function () { return M61.active; },
        ctx: function () { return M61.ctx; },
        isOnActive: m61OnActive,
        floors: function () { var o = []; for (var f = 0; f < 5; f++) o.push(m61FloorInfo(f)); return o; },
        floor: m61FloorInfo,
        unlockCost: m61UnlockCost,
        viewBonus: function (f) { return M61.viewBonus[f | 0] || 0; },
        viewPremiumPct: m61ViewPremiumPct,
        stats: function () { return JSON.parse(JSON.stringify(M61.stats)); },
        rail: m61RailInfo, railSync: m61RailSync, hudFix: m61HudFix,
        switchFloor: m61SwitchFloor,
        showFloorCard: m61ShowFloorCard,
        confirmUnlock: m61ConfirmUnlock,
        unlock: m61Unlock,
        unlockGuard: m61UnlockGuard,
        floorRoomCount: m61FloorRoomCount,
        unlockReserve: function () { return M61_UNLOCK_RESERVE; },
        unlockGuardMsg: function () { return M61_UNLOCK_GUARD_MSG; },
        lastUnlockBlock: function () { return M61.lastUnlockBlock ? JSON.parse(JSON.stringify(M61.lastUnlockBlock)) : null; },
        ensureLanding: m61EnsureLanding,
        ensureTransitPair: m61EnsureTransitPair,
        ensureEmptyFirstFloorLanding: m61EnsureEmptyFirstFloorLanding,
        addLandingTransitFree: m61AddLandingTransitFree,
        lastChoose: function () { return M61.lastChoose ? JSON.parse(JSON.stringify(M61.lastChoose)) : null; },
        landingLog: function () { return JSON.parse(JSON.stringify(m61LandingLog)); },
        landingInfo: function (f) {
          f = f | 0; var fl = M61.floors[f]; if (!fl) return null;
          var zs = fl.zones.map(function (z) { return { id: z.id, type: z.type, status: z.status, x1: z.x1, y1: z.y1, x2: z.x2, y2: z.y2, landing: !!z.m62landing }; });
          var cs = []; for (var i = 0; i < fl.instances.length; i++) { var it = fl.instances[i]; if (it.source === 'landing') cs.push({ uid: it.uid, itemId: it.itemId, x: it.x, y: it.y, state: it.state }); }
          return { floor: f, landed: !!fl.landed, zones: zs, landingCores: cs, transits: (M61.transits[f] || []).filter(function (t) { return t.ok && t.ready; }).length };
        },
        closeModal: m61CloseFloorModal,
        showFloorList: m61ShowFloorList,
        seen5F: function () { return !!M61.seen5F; },
        modalState: function () {
          var el = m61Dom ? document.getElementById('m61FloorModal') : null;
          if (!el) return { exists: false };
          var r = el.getBoundingClientRect();
          var card = el.querySelector('.m61-fm-card');
          return { exists: true, hidden: !!el.hidden, floor: el.getAttribute('data-floor'), mode: el.getAttribute('data-mode') || M61.modalMode,
            text: (el.textContent || '').replace(/\s+/g, ' ').trim(), rect: { x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height) },
            confirmBtn: el.querySelector('[data-m61confirm]') ? true : false, goBtn: el.querySelector('[data-m61go]') ? true : false };
        },
        path: m61PathInfo,
        useFloor: m61UseFloor,
        findPathToInst: m61FindPathToInst,
        canWalkAt: m61CanWalk,
        walkableNearAt: m61WalkableNearF,
        floorOfInst: function (inst) { return (inst && typeof inst.floorId === 'number') ? (inst.floorId | 0) : 0; },
        elevatorReadyAt: m61ElevReadyAt,
        allInstances: function () { var o = []; for (var f = 0; f < 5; f++) { var fl = M61.floors[f]; if (!fl) continue; for (var i = 0; i < fl.instances.length; i++) o.push(fl.instances[i]); } return o; },
        elevator: function () { var E = M61.elev; return { floor: E.floor, state: E.state, target: E.target, cap: 4, riders: E.riders.slice(), wait: E.wait.slice(), trips: E.trips, elevTrips: M61.stats.elevTrips || 0, lastTrip: M61.stats.lastElevTrip || null, maxRiders: E.maxRiders, display: E.display ? JSON.parse(JSON.stringify(E.display)) : null, lastDing: E.lastDing ? JSON.parse(JSON.stringify(E.lastDing)) : null }; },
        elevBadge: function () { var b = m61Dom ? document.getElementById('m61ElevBadge') : null; return b ? { hidden: !!b.hidden, text: b.textContent } : null; },
        lastSwapUndo: function () { return M61.lastSwapUndo ? { zoneId: M61.lastSwapUndo.zoneId, oldItemId: M61.lastSwapUndo.old.itemId, oldPaidCost: M61.lastSwapUndo.old.paidCost, kind: M61.lastSwapUndo.kind } : null; },
        undoSwap: m61UndoSwap,
        undoBar: function () { var el = m61Dom ? document.getElementById('m61UndoBar') : null; return el ? { hidden: !!el.hidden, text: (el.textContent || '').replace(/\s+/g, ' ').trim() } : { hidden: true, text: '' }; },
        hud: m61HudMetrics,
        serialize: function () { return m61SerializeAll(); },
        refreshAll: m61RefreshAll,
        integrity: function () {
          var dup = 0, where = {};
          try {
            for (var f = 0; f < 5; f++) { var fl = M61.floors[f]; if (!fl) continue; for (var i = 0; i < fl.instances.length; i++) { var u = fl.instances[i].uid; if (where[u] !== undefined) dup++; else where[u] = f; } }
          } catch (e) {}
          var hSc = m654HealthScoped();
          var hf = hSc ? { ok: hSc.ok, corrupt: hSc.corrupt, summary: hSc.summary, signature: hSc.signature, issueCount: (hSc.issues || []).length } : null;
          return JSON.parse(JSON.stringify({ repairs: M61.integrity.repairs, deduped: M61.integrity.deduped, migrations: M61.integrity.migrations || 0, lastRepair: M61.integrity.lastRepair, lastMigration: M61.integrity.lastMigration, lastCheck: M61.integrity.lastCheck, audits: M61.integrity.audits || 0, corruptions: M61.integrity.corruptions || 0, health: hf, lastAudit: M61.integrity.lastAudit, priorGood: M61.integrity.priorGood, lastScan: M61.integrity.lastScan, lastRestore: M61.integrity.lastRestore, lastRestoreFail: M61.integrity.lastRestoreFail || null, lastPreRestore: M61.integrity.lastPreRestore, lastPreRestoreFail: M61.integrity.lastPreRestoreFail, pinKey: m654PinKey(m653Slug()), pinVerified: !!M61.integrity.pinVerified, pinError: M61.integrity.pinError || null, autosaveBlocked: M61.integrity.autosaveBlocked || 0, lastAutosaveBlocked: M61.integrity.lastAutosaveBlocked || null, m654: M61.m654, backupKey: m653FirstKey(m653Slug()), diagKey: m653DiagKey(m653Slug()), legacyBackupKey: M651_BACKUP_KEY, dupAcrossFloors: dup, counts: M61.floors.map(function (fl) { return fl ? fl.instances.length : 0; }) }));
        },
        migrationInfo: function () {
          var mig = M61.integrity.lastMigration ? JSON.parse(JSON.stringify(M61.integrity.lastMigration)) : null;
          return { migrations: M61.integrity.migrations || 0, lastMigration: mig, backupKey: m653KeyNow(), diagKey: m653DiagKey(m653Slug()), legacyBackupKey: M651_BACKUP_KEY, backupMeta: m61ReadBackupMeta() };
        },
        audit: function () { var h = m654HealthScoped(); return h ? JSON.parse(JSON.stringify(h)) : null; },
        auditNow: function () {
          var hm = null; try { hm = m61HintMapOf(M61.floors); } catch (eHM) {}
          var a = m61AuditFloorHealth(M61.floors, { hintMap: hm, hintMismatch: null, from: 'manual' });
          M61.integrity.audits = (M61.integrity.audits || 0) + 1; M61.integrity.health = a; M61.integrity.healthSlotId = m653Slug();
          if (a.corrupt) { M61.integrity.corruptions = (M61.integrity.corruptions || 0) + 1; M61.integrity.lastAudit = m61AuditRecord(a, 'manual', null); }
          return JSON.parse(JSON.stringify(a));
        },
        lastAuditInfo: function () { return M61.integrity.lastAudit ? JSON.parse(JSON.stringify(M61.integrity.lastAudit)) : null; },
        corruptionInfo: function () { var bm = m61ReadBackupMeta(); var hNow = m654HealthScoped(); return JSON.parse(JSON.stringify({ corrupt: !!(hNow && hNow.corrupt), audits: M61.integrity.audits || 0, corruptions: M61.integrity.corruptions || 0, lastAudit: M61.integrity.lastAudit, priorGood: M61.integrity.priorGood, lastScan: M61.integrity.lastScan, lastRestore: M61.integrity.lastRestore, lastRestoreFail: M61.integrity.lastRestoreFail || null, lastPreRestore: M61.integrity.lastPreRestore, lastPreRestoreFail: M61.integrity.lastPreRestoreFail || null, pinKey: m654PinKey(m653Slug()), pinVerified: !!M61.integrity.pinVerified, pinError: M61.integrity.pinError || null, autosaveBlocked: M61.integrity.autosaveBlocked || 0, lastAutosaveBlocked: M61.integrity.lastAutosaveBlocked || null, slotId: m653Slug(), slotName: (m653ActiveSlot() || {}).name || null, backupMeta: bm, firstBackupKey: m653FirstKey(m653Slug()), firstBackupAt: bm ? bm.firstBackupAt : null, diagKey: m653DiagKey(m653Slug()), diagCount: bm ? bm.diagCount : 0 })); },
        /* M6.6.1 [P0] 모달을 열기 직전 재스캔/핀 확인 — 후보가 바뀌었거나 사라졌으면 priorGood 을 갱신 */
        rescanPriorGood: function () {
          try {
            var hNow = m654HealthScoped();
            if (!hNow || !hNow.corrupt) {
              try { m61SetPriorGood(null); } catch (e0) {}
              return JSON.parse(JSON.stringify({ corrupt: false, priorGood: null, pinError: M61.integrity.pinError || null }));
            }
            var pg = null; try { pg = m61ScanPriorGoodSnapshots(); } catch (ePG) {}
            m61SetPriorGood(pg);
            return JSON.parse(JSON.stringify({ corrupt: true, priorGood: M61.integrity.priorGood, pinError: M61.integrity.pinError || null, pinVerified: !!M61.integrity.pinVerified, lastScan: M61.integrity.lastScan }));
          } catch (e) { return { corrupt: false, priorGood: null, error: String(e) }; }
        },
        restoreCandidate: function () { try { return m654ReadPin(m653Slug()); } catch (e) { return null; } },
        pinKey: function () { return m654PinKey(m653Slug()); },
        autosaveGuard: m654AutosaveGuard,
        restorePriorGood: function () {
          var rollbackSnap = null, rollbackStage = null;
          try {
            var active = m653ActiveSlot();
            if (!active || !active.id) return { ok: false, reason: 'no_slot' };
            var sid = String(active.id);
            var pinKey = m654PinKey(sid);
            var pin = null; try { pin = m654ReadPin(sid); } catch (ePin) { pin = null; }
            var candSnap = null, candBuf = null, candRev = null, candSavedAt = null, candChecksum = null, fromPin = false;
            if (pin) {
              /* M6.6.1 [P0] 핀 고정 레코드 자체를 전수 재검증(slotId 일치·checksum 일치·스키마·audit.corrupt:false) */
              var vp = m653VerifyV4Record(active, pin, pin.buf, { now: Date.now() });
              if (!vp.ok) return { ok: false, reason: 'reverify_' + vp.reason };
              candSnap = vp.snap; candBuf = pin.buf; candRev = pin.revision; candSavedAt = pin.savedAt; candChecksum = pin.checksum; fromPin = true;
            } else {
              /* 핀 없는 호환 경로 — 메모리 후보의 버퍼를 직전 재검증 */
              var snap = M61._priorGoodSnap, meta = M61._priorGoodMeta;
              if (!snap || !meta) return { ok: false, reason: 'no_prior_good' };
              if (String(meta.slotId) !== sid) return { ok: false, reason: 'slot_changed' };
              var v = m653VerifyV4SlotRecord(active, meta.buf, { now: Date.now() });
              if (!v.ok) return { ok: false, reason: 'reverify_' + v.reason };
              if (v.rec.revision !== meta.revision || v.rec.checksum !== meta.checksum) return { ok: false, reason: 'reverify_changed' };
              candSnap = v.snap; candBuf = meta.buf; candRev = meta.revision; candSavedAt = meta.savedAt; candChecksum = meta.checksum;
            }
            /* 현재 상태는 별도 백업 후 복원 — M6.6.1 fail-closed: 쓰기 또는 재읽기 검증 실패 시 복원 즉시 중단 */
            var preAt = Date.now();
            var preKey = m653PreKey(sid);
            try {
              var curSnap = snapshot();
              var curBody = JSON.stringify(curSnap);
              var pre = { version: 1, build: 'M6.6.5', slotId: sid, slotName: active.name || null, at: preAt, reason: 'pre_restore',
                checksum: (typeof hashStr === 'function') ? hashStr(curBody) : null, state: curBody,
                audit: M61.integrity.lastAudit ? { summary: M61.integrity.lastAudit.summary, signature: M61.integrity.lastAudit.signature, issueCount: (M61.integrity.lastAudit.issues || []).length } : null };
              localStorage.setItem(preKey, JSON.stringify(pre));
              var preBack = null; try { var preBackRaw = localStorage.getItem(preKey); preBack = preBackRaw ? JSON.parse(preBackRaw) : null; } catch (ePB) { preBack = null; }
              if (!preBack || typeof preBack.state !== 'string' || preBack.state !== curBody || preBack.checksum !== pre.checksum || String(preBack.slotId) !== sid) throw new Error('pre_restore_verify_fail');
              M61.integrity.lastPreRestore = { at: preAt, key: preKey, slotId: sid };
              M61.integrity.lastPreRestoreFail = null;
            } catch (ePre) {
              var failInfo = { at: Date.now(), key: preKey, slotId: sid, reason: String((ePre && ePre.message) || ePre) };
              M61.integrity.lastPreRestoreFail = failInfo;
              return { ok: false, reason: 'pre_restore_failed', detail: failInfo.reason, preRestoreKey: preKey };
            }
            var ok = restoreSnap(candSnap);
            if (!ok) return { ok: false, reason: 'restore_failed' };
            /* M6.6.1 [P0 · GPT #560] Two-phase commit — 복원 후 실제 지속 저장(슬롯 버퍼 + 인덱스) read-back 전수 검증이
               통과한 경우에만 핀 제거·성공 반환. 실패하면 핀·저장본·백업을 보존하고 복원 대기 상태로 롤백한다 */
            rollbackSnap = JSON.parse(curBody);
            rollbackStage = { idx: null, A: null, B: null };
            try { rollbackStage.idx = localStorage.getItem('ha_v4_index'); } catch (eRS0) {}
            try { rollbackStage.A = localStorage.getItem('ha_v4_slot_' + sid + '_A'); } catch (eRS1) {}
            try { rollbackStage.B = localStorage.getItem('ha_v4_slot_' + sid + '_B'); } catch (eRS2) {}
            var revBefore = 0;
            try {
              var idxBefore = m653Index();
              if (idxBefore && Array.isArray(idxBefore.slots)) for (var ib = 0; ib < idxBefore.slots.length; ib++) if (idxBefore.slots[ib] && String(idxBefore.slots[ib].id) === sid) revBefore = Math.max(revBefore, idxBefore.slots[ib].revision | 0);
              var memIdx = (window.__HA_M34__ && typeof window.__HA_M34__.index === 'function') ? window.__HA_M34__.index() : null;
              if (memIdx && Array.isArray(memIdx.slots)) for (var im = 0; im < memIdx.slots.length; im++) if (memIdx.slots[im] && String(memIdx.slots[im].id) === sid) revBefore = Math.max(revBefore, memIdx.slots[im].revision | 0);
            } catch (eRB) {}
            var savedOk = false, saveThrew = null;
            try { savedOk = (saveState(true) === true); } catch (eS) { savedOk = false; saveThrew = String((eS && eS.message) || eS); }
            var commit = savedOk ? m655VerifyCommittedSlot(sid, revBefore + 1) : { ok: false, reason: 'not_saved' };
            if (savedOk && commit && commit.ok) {
              try {
                var dkey = m653DiagKey(sid); var dg = m653ReadJson(dkey) || {};
                dg.lastRestoreAt = Date.now(); dg.lastRestoreFrom = { buf: candBuf, revision: candRev, savedAt: candSavedAt, checksum: candChecksum, fromPin: !!fromPin, commitBuf: commit.buf, commitRevision: commit.revision };
                dg.preRestoreKey = preKey; m653WriteJson(dkey, dg);
              } catch (eD) {}
              M61.integrity.lastRestore = { at: Date.now(), slotId: sid, buf: candBuf, revision: candRev, savedAt: candSavedAt, preRestoreKey: preKey, fromPin: !!fromPin, commit: { buf: commit.buf, revision: commit.revision, checksum: commit.checksum, verified: true } };
              M61.integrity.lastRestoreFail = null;
              /* ② 커밋 검증 통과 후에만 핀 고정 키 정리 + 자동저장 재개 */
              try { if (fromPin) localStorage.removeItem(pinKey); } catch (eC) {}
              M61.integrity.pinKey = null; M61.integrity.pinVerified = false; M61.integrity.pinError = null;
              try { m61SetPriorGood(null); } catch (ePG2) {}
              return { ok: true, slotId: sid, buf: candBuf, revision: candRev, savedAt: candSavedAt, preRestoreAt: preAt, fromPin: !!fromPin, pinCleared: !!fromPin, commit: { buf: commit.buf, revision: commit.revision, checksum: commit.checksum, verified: true } };
            }
            /* ① 커밋 실패 — 핀 키 절대 삭제 금지 · 저장 시도 전 버퍼/인덱스 원상 복구 · 메모리도 복원 전(오염) 상태로 되돌려
               자동저장 보호·복원 대기 상태 유지(fail-closed) */
            var sd = null; try { sd = (window.__HA_M34__ && typeof window.__HA_M34__.lastSaveFail === 'function') ? window.__HA_M34__.lastSaveFail() : null; } catch (eSD) {}
            var failStage = (sd && sd.stage) ? String(sd.stage) : null;
            var reason = 'commit_save_failed';
            if (savedOk) reason = 'commit_readback_failed';
            else if (failStage === 'index_write' || failStage === 'index_readback') reason = 'commit_index_failed';
            try {
              if (typeof localStorage !== 'undefined' && rollbackStage) {
                  if (rollbackStage.A !== null && rollbackStage.A !== undefined) localStorage.setItem('ha_v4_slot_' + sid + '_A', rollbackStage.A); else if (typeof localStorage.removeItem === 'function') localStorage.removeItem('ha_v4_slot_' + sid + '_A');
                  if (rollbackStage.B !== null && rollbackStage.B !== undefined) localStorage.setItem('ha_v4_slot_' + sid + '_B', rollbackStage.B); else if (typeof localStorage.removeItem === 'function') localStorage.removeItem('ha_v4_slot_' + sid + '_B');
                  if (rollbackStage.idx !== null && rollbackStage.idx !== undefined) localStorage.setItem('ha_v4_index', rollbackStage.idx);
              }
            } catch (eRollback) {}
            try { if (rollbackSnap) restoreSnap(JSON.parse(JSON.stringify(rollbackSnap))); } catch (eMem) {}
            var failRec = { at: Date.now(), slotId: sid, reason: reason, detail: (commit && commit.reason) || saveThrew || (sd && sd.detail) || null, saveStage: failStage, pinPreserved: true, buf: candBuf, revision: candRev, preRestoreKey: preKey };
            M61.integrity.lastRestoreFail = failRec;
            return { ok: false, reason: reason, detail: failRec.detail, saveStage: failStage, slotId: sid, pinPreserved: true, pinKey: pinKey, preRestoreKey: preKey };
          } catch (e) {
            try { if (rollbackSnap) restoreSnap(JSON.parse(JSON.stringify(rollbackSnap))); } catch (eM2) {}
            return { ok: false, reason: String((e && e.message) || e) };
          }
        },
        backupMeta: function () { return m61ReadBackupMeta(); },
        verifySlotRecord: function (slotId, buf) {
          try {
            var idx = m653Index(); var slot = null;
            if (idx && Array.isArray(idx.slots)) for (var i = 0; i < idx.slots.length; i++) if (idx.slots[i] && String(idx.slots[i].id) === String(slotId)) slot = idx.slots[i];
            if (!slot) return { ok: false, reason: 'no_slot' };
            var v = m653VerifyV4SlotRecord(slot, buf, {});
            if (!v.ok) return { ok: false, reason: v.reason };
            return { ok: true, reason: null, revision: v.rec.revision, savedAt: v.rec.savedAt, day: v.progress.day, cash: v.progress.cash, rooms: v.progress.rooms, unlocked: v.progress.unlocked, counts: v.progress.counts };
          } catch (e) { return { ok: false, reason: 'error' }; }
        },
        readBackup: function () { return m653ReadFirstBackup(); },
        readDiag: function () { try { return m653ReadJson(m653DiagKey(m653Slug())); } catch (e) { return null; } },
        preRestore: function () { try { return m653ReadJson(m653PreKey(m653Slug())); } catch (e) { return null; } },
        exportBackupJson: function () {
          try {
            var slot = m653ActiveSlot(); var sid = slot ? String(slot.id) : 'legacy';
            var first = m653ReadFirstBackup();
            var out = { exportedAt: Date.now(), build: 'M6.6.5', slotId: slot ? String(slot.id) : null, slotName: slot ? (slot.name || null) : null,
              firstBackupKey: m653FirstKey(sid), firstBackupAt: first ? (first.firstBackupAt || first.at || null) : null,
              firstBackup: first, latestDiag: m653ReadJson(m653DiagKey(sid)), preRestoreAt: (m653ReadJson(m653PreKey(sid)) || {}).at || null, legacyCompatibleKey: M651_BACKUP_KEY };
            return JSON.stringify(out);
          } catch (e) { return null; }
        },
        clearBackup: function () { try { var sid = m653Slug(); localStorage.removeItem(m653FirstKey(sid)); localStorage.removeItem(m653DiagKey(sid)); localStorage.removeItem(M651_BACKUP_KEY); localStorage.removeItem(M651_BACKUP_META_KEY); return true; } catch (e) { return false; } },
        dedupeNow: function () {
          var preB = null; try { if (m61CountCrossDup(M61.floors) > 0) preB = m61CloneFloorsForBackup(M61.floors); } catch (ePB) {}
          var rep = m61DedupeFloors(M61.floors);
          if (rep.removed || rep.dedupedSame || rep.floorFix || rep.dupUids) {
            M61.integrity.repairs += rep.removed; M61.integrity.deduped += rep.dedupedSame;
            var mig = m61MigrationRecord(rep, 'manual');
            if (rep.crossRemoved || rep.ambiguous.length || rep.dedupedSame) {
              try { if (m61WriteCorruptBackup(null, mig, { floors: preB })) mig.backupKey = m653KeyNow(); } catch (eB) {}
              try { M61.integrity.migrations++; M61.integrity.lastMigration = mig; } catch (eM2) {}
            }
            M61.integrity.lastRepair = { at: Date.now(), from: 'manual', removed: rep.removed, dedupedSame: rep.dedupedSame, floorFix: rep.floorFix, details: rep.details, counts: rep.counts, dupUids: rep.dupUids, ambiguous: rep.ambiguous.length, backupKey: mig.backupKey };
          }
          m61RebuildMaps(); return rep;
        },
        zoneById: function (id) { var z = M61.zoneAll.get(id); return z ? { id: z.id, type: z.type, name: z.name, floorId: z.floorId | 0, status: z.status, clean: z.clean } : null; },
        instByUid: function (uid) { var i = M61.instAll.get(uid); return i ? { uid: i.uid, itemId: i.itemId, floorId: i.floorId | 0, x: i.x, y: i.y, state: i.state, paidCost: i.paidCost } : null; },
        guest: function (id) { for (var i = 0; i < G.guests.length; i++) if (G.guests[i] && G.guests[i].id === id) { var g = G.guests[i]; return { id: g.id, state: g.state, floor: g.floor | 0, x: Math.round(g.x * 100) / 100, y: Math.round(g.y * 100) / 100, roomUid: g.roomUid, zoneId: g.zoneId, stayZoneId: g.stayZoneId, pathLen: g.path ? g.path.length : 0, paid: g.paid, timer: g.timer, m61Elev: g.m61Elev || null }; } return null; },
        guests: function () { var o = []; for (var i = 0; i < G.guests.length; i++) { var g = G.guests[i]; o.push({ id: g.id, state: g.state, floor: g.floor | 0, x: Math.round(g.x * 100) / 100, y: Math.round(g.y * 100) / 100, zoneId: g.zoneId, roomUid: g.roomUid, pathLen: g.path ? g.path.length : 0, paid: g.paid }); } return o; },
        staff: function () { var o = []; for (var i = 0; i < G.staff.length; i++) { var s = G.staff[i]; o.push({ id: s.id, role: s.role, floor: s.floor | 0, state: s.state, x: Math.round(s.x * 100) / 100, y: Math.round(s.y * 100) / 100, jobId: s.jobId }); } return o; },
        jobs: function () { return G.jobs.map(function (j) { return { id: j.id, kind: j.kind, targetUid: j.targetUid, zoneId: j.zoneId, floorId: m61JobFloor(j), state: j.state }; }); },
        test: M61.test,
        __M: M61
      };
    }
  } catch (eAPI61) {}

  /* DOM 초기화 */
  if (m61Dom) {
    try {
      var m61InitDom = function () {
        try { m61EnsureRail(); } catch (e0) {}
        try {
          var __vp61 = document.getElementById('viewport');
          if (__vp61 && window.ResizeObserver) new ResizeObserver(function () { try { if (M61.ready) m61RailSync(); } catch (eR) {} }).observe(__vp61);
          var __st61 = document.querySelector('.side-tools');
          if (__st61 && window.MutationObserver) new MutationObserver(function () { try { if (M61.ready) m61RailSync(); } catch (eM) {} }).observe(__st61, { attributes: true, childList: true, subtree: true, attributeFilter: ['class', 'style', 'hidden'] });
          ['guidePill', 'm34CtxBar', 'hireHint', 'alertStrip', 'm602SwapBar'].forEach(function (id) {
            try {
              var el = document.getElementById(id);
              if (el && window.MutationObserver) new MutationObserver(function () { try { if (M61.ready) m61RailSync(); } catch (eM2) {} }).observe(el, { attributes: true, childList: true, subtree: true, attributeFilter: ['class', 'style', 'hidden'] });
            } catch (e1) {}
          });
        } catch (eObs) {}
        try { m61EnsureFloorModal(); } catch (e1) {}
        try { m61EnsureUndoBar(); } catch (e2) {}
        try { if (M61.ready) { m61RailSync(); m61HudFix(); } } catch (e3) {}
      };
      if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', m61InitDom); else m61InitDom();
      try { setTimeout(m61InitDom, 120); } catch (eT) {}
      try { setInterval(function () { try { if (M61.ready) { m61RailSync(); m61HudFix(); m61UpdateElevBadge(); m61SwapUndoBar(); } } catch (eI) {} }, 150); } catch (eI2) {}
    } catch (eInit) {}
  }
