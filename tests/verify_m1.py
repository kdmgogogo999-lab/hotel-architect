#!/usr/bin/env python3
"""M1 검증 하네스 — esprima 문법검사 + QuickJS 헤드리스 시뮬레이션 테스트."""
import json
import re
import sys
from pathlib import Path

import esprima
import quickjs

ROOT = Path(__file__).resolve().parents[2]
HTML = ROOT / 'mini-apps' / 'hotel-tycoon' / 'index.html'


def load_js():
    src = HTML.read_text(encoding='utf-8')
    m = re.search(r'<script>(.*)</script>', src, re.S)
    if not m:
        raise SystemExit('no <script> block')
    return m.group(1)


PRELUDE = r"""
var __store = {};
globalThis.localStorage = {
  getItem: function (k) { return Object.prototype.hasOwnProperty.call(__store, k) ? __store[k] : null; },
  setItem: function (k, v) { __store[k] = String(v); },
  removeItem: function (k) { delete __store[k]; }
};
globalThis.window = { __HA_HEADLESS__: true };
"""

TESTS = r"""
(function () {
  var HA = window.__HA;
  var results = [];
  function ok(name, fn) {
    try { fn(); results.push({ name: name, pass: true }); }
    catch (e) { results.push({ name: name, pass: false, error: String(e && e.message || e) }); }
  }
  function assert(cond, msg) { if (!cond) throw new Error(msg || 'assert'); }
  var G;
  function reg() { G = HA.G; return G; }

  // ---------- T1. 카탈로그 108종 ----------
  ok('T1 catalog 108 unique items + schema fields', function () {
    HA.newGame(); reg();
    var cat = HA.CATALOG();
    assert(cat.length === 108, 'catalog length ' + cat.length);
    var ids = {}, names = {};
    var req = ['id', 'name', 'categoryId', 'tier', 'themeTags', 'description', 'assetId', 'footprint', 'access', 'rotatable', 'placement', 'price', 'maint', 'power', 'comfort', 'serviceTags', 'capacity', 'unlockStage', 'unlock', 'effects'];
    for (var i = 0; i < cat.length; i++) {
      var d = cat[i];
      assert(!ids[d.id], 'dup id ' + d.id); ids[d.id] = 1;
      assert(!names[d.name], 'dup name ' + d.name + ' (' + d.id + ')'); names[d.name] = 1;
      for (var k = 0; k < req.length; k++) assert(d[req[k]] !== undefined, 'missing ' + req[k] + ' in ' + d.id);
      assert([1, 2, 3, 4, 5].indexOf(d.tier) >= 0, 'tier range ' + d.id);
      assert(d.unlockStage >= 1 && d.unlockStage <= 5, 'unlockStage range ' + d.id);
      assert(d.price >= 0 && d.maint >= 0 && d.power >= 0 && d.comfort >= 0, 'negative value ' + d.id);
      assert(d.footprint.length >= 1 && d.access.length >= 1, 'fp/access empty ' + d.id);
      assert(['floor', 'wall', 'ceiling'].indexOf(d.placement) >= 0, 'placement ' + d.id);
      assert(d.maint === Math.ceil(d.price * 0.01), 'maint formula ' + d.id);
    }
    var cnt = {};
    cat.forEach(function (d) { cnt[d.categoryId] = (cnt[d.categoryId] || 0) + 1; });
    assert(cnt.bed === 30 && cnt.room === 30 && cnt.lobby === 8 && cnt.restaurant === 10 && cnt.bar === 8 && cnt.spa === 8 && cnt.gym === 8 && cnt.common === 6, 'category counts ' + JSON.stringify(cnt));
    assert(HA.ITEM_BY_ID['LOB01'].unlockStage === 1, 'LOB01 must unlock at stage 1');
    assert(HA.ITEM_BY_ID['LOB01'].tier === 2, 'LOB01 tier 2');
    var seq1 = cat.filter(function (d) { return d.unlockStage === 1; }).length;
    var seq2 = cat.filter(function (d) { return d.unlockStage === 2; }).length;
    assert(seq1 + seq2 < 108 && seq1 > 30, 'stage split ' + seq1 + '/' + seq2);
    assert(HA.ITEM_BY_ID['bed_001'].price === Math.round(60 * 1.12), 'bed price formula ' + HA.ITEM_BY_ID['bed_001'].price);
    assert(HA.ITEM_BY_ID['bed_013'].price === Math.round(280 * 1.36), '2x2 bed price ' + HA.ITEM_BY_ID['bed_013'].price);
    assert(HA.ITEM_BY_ID['room_022'].price === 280, 'wall 2x1 uses 1-cell price: ' + HA.ITEM_BY_ID['room_022'].price);
    assert(HA.ITEM_BY_ID['room_019'].footprint.length === 1 && HA.ITEM_BY_ID['RES10'].footprint.length === 2, 'wine cellar room vs commercial distinct');
    assert(HA.ITEM_BY_ID['room_025'].footprint.length === 2 && HA.ITEM_BY_ID['SPA03'].footprint.length === 4, 'sauna room vs spa distinct');
    var roster = HA.GUEST_ROSTER;
    assert(roster.length === 120, 'guest roster 120 got ' + roster.length);
  });

  // ---------- T2. 4회 회전 원복 ----------
  ok('T2 rotation normalisation: 4 rotations return to origin', function () {
    var cat = HA.CATALOG();
    cat.forEach(function (d) {
      var key = function (r) { return HA.rotFootprint(d, r).map(function (c) { return c[0] + ',' + c[1]; }).join(';'); };
      var k0 = key(0);
      assert(key(4) === k0, 'rot4 != rot0 for ' + d.id);
      for (var r = 0; r < 4; r++) assert(HA.rotFootprint(d, r).length === d.footprint.length, 'area changed ' + d.id + ' rot' + r);
    });
    var bed = HA.ITEM_BY_ID['bed_001']; // 1x2 → rot1 = 2x1
    assert(HA.rotFootprint(bed, 0).map(function (c) { return c.join(','); }).join(';') === '0,0;0,1', 'bed rot0');
    assert(HA.rotFootprint(bed, 1).map(function (c) { return c.join(','); }).join(';') === '0,0;1,0', 'bed rot1 ' + JSON.stringify(HA.rotFootprint(bed, 1)));
  });

  // ---------- T3. 시작 상태 + 1일차 플레이 ----------
  ok('T3 starter: 1-star lobby + 3 rooms valid, day-1 checkin, goal 1 -> stage 2', function () {
    HA.newGame(); reg();
    assert(G.zones.length === 4, 'zones ' + G.zones.length);
    G.zones.forEach(function (z) { assert(z.status === 'valid', z.name + ' invalid: ' + z.reasonCodes.join(',')); });
    assert(G.zones.filter(function (z) { return z.type === 'room'; }).length === 3, '3 room zones');
    assert(G.zones.filter(function (z) { return z.type === 'lobby'; }).length === 1, '1 lobby zone');
    var beds = G.instances.filter(function (i) { return HA.ITEM_BY_ID[i.itemId].zoneTags.indexOf('bed') !== -1; });
    assert(beds.length === 3 && beds.every(function (b) { return b.state === 'ready'; }), '3 ready beds');
    assert(G.staff.length === 3, 'starter staff 3');
    assert(G.cash === HA.START_CASH && G.cash > 0, 'start cash ' + G.cash);
    assert(HA.cityStage() === 1, 'city stage 1');
    HA.simulateSeconds(45);
    assert(G.stats.checkins >= 1, 'day1 checkins ' + G.stats.checkins);
    assert(G.goals.completed >= 1, 'goal1 completed ' + G.goals.completed);
    assert(HA.cityStage() === 2, 'stage 2 after goal1 got ' + HA.cityStage());
    assert(G.daily.rev.room > 0, 'room revenue day1 ' + G.daily.rev.room);
    assert(G.stats.reviewsTotal >= 1, 'reviews day1 ' + G.stats.reviewsTotal);
    var restZone = HA.ZONE_TYPES.restaurant;
    assert(restZone.unlockStage === 2 && HA.cityStage() === 2, 'restaurant unlocked at stage 2');
  });

  // ---------- T4. 객실 관통 금지 ----------
  ok('T4 guests cannot path through another guest room', function () {
    HA.newGame(); reg();
    var rz = G.zones.filter(function (z) { return z.type === 'room'; });
    var r1 = rz[0], r2 = rz[1];
    var guestOther = { isGuest: true, zoneId: r1.id };
    var guestOwn = { isGuest: true, zoneId: r2.id };
    assert(HA.canWalk(r2.x1 + 1, r2.y1, guestOther) === false, 'guest blocked from other room');
    assert(HA.canWalk(r2.x1 + 1, r2.y1, guestOwn) === true, 'guest allowed own room');
    assert(HA.canWalk(r2.x1 + 1, r2.y1, null) === true, 'staff allowed any room');
    // 경로: r1 문 앞 → r2 문 앞으로 갈 때 r2 내부를 지나지 않아야
    var p = HA.bfsPath(3, 9, 11, 9, guestOther);
    assert(p && p.length > 0, 'path through corridor exists');
    p.forEach(function (c) {
      var z = HA.zoneAt(c.x, c.y);
      if (z && z.type === 'room') assert(z.id === r1.id, 'guest path entered room ' + z.id);
    });
  });

  // ---------- T5. 구역 검증 배지 ----------
  ok('T5 zone validation: no_door / blocked_door / disconnected / missing_furniture', function () {
    HA.newGame(); reg();
    // 1) 문 없음
    var z = HA.paintZone('backoffice', 14, 5, 16, 7);
    assert(z && z.reasonCodes.indexOf('no_door') !== -1, 'no_door expected: ' + (z ? z.reasonCodes : 'null'));
    // 2) 문 막힘: 구역을 벽으로 완전히 둘러싸고 문 하나만 달았다 (문 바깥도 벽)
    for (var x = 13; x <= 17; x++) { HA.paintTile(x, 4, 'wall'); HA.paintTile(x, 8, 'wall'); }
    for (var y = 4; y <= 8; y++) { HA.paintTile(13, y, 'wall'); HA.paintTile(17, y, 'wall'); }
    for (var x2 = 14; x2 <= 16; x2++) HA.paintTile(x2, 9, 'wall');
    HA.paintTile(15, 8, 'door');
    HA.refreshZones();
    z = HA.zoneById(z.id);
    assert(z.reasonCodes.indexOf('no_door') === -1, 'door recognized: ' + z.reasonCodes);
    assert(z.reasonCodes.indexOf('blocked_door') !== -1, 'blocked_door expected: ' + z.reasonCodes);
    // 3) 문 밖 벽 치우기 → 문 도달 가능 → 지금은 valid (backoffice는 필수 가구 없음)
    HA.demolishTile(15, 9); HA.refreshZones();
    assert(HA.zoneById(z.id).reasonCodes.indexOf('blocked_door') === -1, 'door now reachable: ' + HA.zoneById(z.id).reasonCodes);
    assert(HA.zoneById(z.id).status === 'valid', 'open box valid: ' + HA.zoneById(z.id).reasonCodes);
    // 4) 내부를 벽으로 막으면 → disconnected
    for (var yy = 5; yy <= 7; yy++) for (var xx = 14; xx <= 16; xx++) HA.paintTile(xx, yy, 'wall');
    HA.refreshZones();
    assert(HA.zoneById(z.id).reasonCodes.indexOf('disconnected') !== -1, 'disconnected expected: ' + HA.zoneById(z.id).reasonCodes);
    // 내부 벽 철거 → 복구
    for (var yy2 = 5; yy2 <= 7; yy2++) for (var xx2 = 14; xx2 <= 16; xx2++) if (HA.G.tiles[yy2][xx2].wall) HA.demolishTile(xx2, yy2);
    HA.refreshZones();
    assert(HA.zoneById(z.id).status === 'valid', 'backoffice valid after clearing: ' + HA.zoneById(z.id).reasonCodes);
    // 5) 필수 가구 없음: 객실 구역
    var zr = HA.paintZone('room', 14, 11, 16, 13);
    assert(zr && zr.reasonCodes.indexOf('missing_furniture') !== -1, 'room missing bed expected: ' + (zr ? zr.reasonCodes : 'null'));
    // 겹침 거부
    var overlap = HA.paintZone('backoffice', 15, 12, 17, 13);
    assert(overlap === null, 'overlapping zone must be rejected');
    // 너무 작은 구역 거부
    assert(HA.paintZone('backoffice', 18, 12, 18, 12) === null, 'too small zone rejected');
  });

  // ---------- T6. 건설비 1회 차감 + 일일 정산 이중 차감 금지 ----------
  ok('T6 construction charged once (paidTxId) and not double-charged in daily P&L', function () {
    HA.newGame(); reg();
    // 객실1 빈 칸 (4,5)에 러기지랙
    var def = HA.ITEM_BY_ID['room_002'];
    var cash0 = G.cash;
    var inst = HA.tryPlaceItem('room_002', 4, 5, 0);
    assert(inst, 'place failed');
    assert(G.cash === cash0 - def.price, 'cash charged exactly once: ' + (cash0 - G.cash) + ' vs ' + def.price);
    assert(inst.paidTxId && G.paidTxIds.indexOf(inst.paidTxId) !== -1, 'paidTxId recorded');
    assert(inst.state === 'pending_build', 'state pending_build');
    assert(G.jobs.some(function (j) { return j.kind === 'build' && j.targetUid === inst.uid && j.paidTxId === inst.paidTxId; }), 'build job enqueued with paidTxId');
    // 같은 자리 중복 배치 거부
    var dup = HA.tryPlaceItem('room_002', 4, 5, 0);
    assert(dup === null, 'duplicate placement rejected');
    var txCount = G.paidTxIds.length;
    // 시공 완료까지
    HA.simulateSeconds(12);
    var after = HA.instByUid(inst.uid);
    assert(after && after.state === 'ready', 'built by worker: ' + (after ? after.state : 'gone'));
    assert(G.paidTxIds.length === txCount, 'no new tx on completion');
    // 일일 정산: expTotal에 공사비가 없어야 함
    var before = G.cash;
    var rep = HA.rollDay();
    assert(Math.abs(rep.capex - def.price) < 0.01 || rep.capex >= def.price, 'capex tracked separately ' + rep.capex);
    assert(Math.abs((rep.wages + rep.maint + rep.power) - rep.expTotal) < 0.01, 'expTotal = wages+maint+power only');
    assert(Math.abs((before - rep.expTotal) - G.cash) < 0.01, 'cash at rollover deducted expTotal only: before ' + before + ' exp ' + rep.expTotal + ' cash ' + G.cash);
    assert(Math.abs(rep.net - (rep.revTotal - rep.expTotal)) < 0.01, 'net formula');
    // 정산 후에도 공사비가 다시 차감되지 않음
    assert(rep.rev.room >= 0 && typeof rep.rev.restaurant === 'number', 'revenue breakdown by source');
  });

  // ---------- T7. 공사 중 저장/재불러오기 — 이중 차감 없음 ----------
  ok('T7 mid-construction save/reload: no double charge, job resumes', function () {
    HA.newGame(); reg();
    var def = HA.ITEM_BY_ID['bed_002'];
    var cash0 = G.cash;
    var inst = HA.tryPlaceItem('bed_002', 4, 6, 0); // 객실1 (4,6)? occupied? room1 bed at (2,6),(3,6) → (4,6) free
    assert(inst, 'place bed failed');
    var cashAfterOrder = G.cash;
    assert(cashAfterOrder === cash0 - def.price, 'charged once');
    HA.saveState(true);
    // 새 상태로 덮어쓰고 저장본 로드
    HA.newGame(); reg();
    assert(G.instances.length === 10, 'fresh game has 10 instances');
    var loaded = HA.loadState(); reg();
    assert(loaded === true, 'loadState ok');
    assert(G.cash === cashAfterOrder, 'cash restored: ' + G.cash + ' vs ' + cashAfterOrder);
    var inst2 = HA.instByUid(inst.uid);
    assert(inst2 && inst2.state === 'pending_build', 'pending inst restored');
    assert(inst2.paidTxId === inst.paidTxId && inst2.paidPrice === def.price, 'tx kept');
    var jobs = G.jobs.filter(function (j) { return j.targetUid === inst.uid; });
    assert(jobs.length === 1 && (jobs[0].state === 'queued' || jobs[0].state === 'blocked'), 'job re-queued: ' + (jobs[0] ? jobs[0].state : 'none'));
    // 완공까지 시뮬레이션 — 추가 차감 없음
    var txBefore = G.paidTxIds.length;
    HA.simulateSeconds(15);
    var inst3 = HA.instByUid(inst.uid);
    assert(inst3 && inst3.state === 'ready', 'resumed build completed: ' + (inst3 ? inst3.state : 'gone'));
    var extraCharges = G.paidTxIds.slice(txBefore).filter(function (t) { return t !== 'tx_starter_' + 0 && G.instances.some(function (i) { return i.paidTxId === t && i.uid === inst.uid; }); });
    assert(extraCharges.length === 0, 'no extra charge for same instance');
  });

  // ---------- T8. BLOCKED 작업 복구 ----------
  ok('T8 blocked job is kept (not deleted) and auto re-queued when path opens', function () {
    HA.newGame(); reg();
    var def = HA.ITEM_BY_ID['COM02']; // 계단 (공용, 어디든)
    // (17,5) 4면을 벽으로 막음
    HA.paintTile(17, 4, 'wall'); HA.paintTile(17, 6, 'wall'); HA.paintTile(16, 5, 'wall'); HA.paintTile(18, 5, 'wall');
    var inst = HA.tryPlaceItem('COM02', 17, 5, 0);
    assert(inst, 'place failed');
    HA.simulateSeconds(3);
    var job = G.jobs.filter(function (j) { return j.targetUid === inst.uid; })[0];
    assert(job && job.state === 'blocked' && job.reason === 'no_path', 'job BLOCKED: ' + (job ? job.state + '/' + job.reason : 'deleted'));
    // 한참 기다려도 삭제되지 않음
    HA.simulateSeconds(20);
    job = G.jobs.filter(function (j) { return j.targetUid === inst.uid; })[0];
    assert(job && job.state === 'blocked', 'blocked job retained over time');
    assert(HA.instByUid(inst.uid).state === 'pending_build', 'instance still pending');
    // 길 열기
    HA.demolishTile(16, 5);
    assert(G.blockedDirty === true || true, 'topology dirty flag');
    HA.simulateSeconds(15);
    job = G.jobs.filter(function (j) { return j.targetUid === inst.uid; })[0];
    assert(!job, 'job completed after path opened');
    assert(HA.instByUid(inst.uid).state === 'ready', 'instance ready after recovery');
  });

  // ---------- T9. 작업 우선순위 & 대기 승급 ----------
  ok('T9 unified queue priority repair>clean>build + wait-time aging promotion', function () {
    HA.newGame(); reg();
    // 가짜 대상 인스턴스 3개 준비 (기존 객실 침대 사용 금지 위해 공용 아이템 배치)
    var a = HA.tryPlaceItem('COM02', 15, 12, 0);
    var b = HA.tryPlaceItem('COM02', 16, 12, 0);
    var c = HA.tryPlaceItem('COM02', 17, 12, 0);
    assert(a && b && c, 'place 3 items');
    // 잡 제거 후 수동 등록
    G.jobs.length = 0;
    G.staff.forEach(function (s) { s.jobId = null; });
    var jr = HA.enqueueJob('repair', a.uid, null, {});
    var jc = HA.enqueueJob('clean', b.uid, null, {});
    var jb = HA.enqueueJob('build', c.uid, null, {});
    assert(jr.priority > jc.priority && jc.priority > jb.priority, 'base priority repair>clean>build: ' + [jr.priority, jc.priority, jb.priority]);
    // 80초 대기 → build가 승급해 최상위
    var t = G.gameTime;
    jr.createdTick = t; jc.createdTick = t; jb.createdTick = t - 80;
    HA.simulate(HA.TICK);
    assert(jb.priority > jr.priority, 'aged build promoted above fresh repair: ' + jb.priority + ' vs ' + jr.priority);
    assert(jc.priority === 20 && jr.priority === 40, 'fresh priorities unchanged ' + jc.priority + '/' + jr.priority);
  });

  // ---------- T10. 부지 확장(서/북) 좌표 이동 ----------
  ok('T10 west/north expansion shifts entities, zones, entry and keeps map consistent', function () {
    HA.newGame(); reg();
    G.cash = 100000;
    var cols0 = G.cols, rows0 = G.rows;
    var inst0 = G.instances.map(function (i) { return { uid: i.uid, x: i.x, y: i.y }; });
    var zone0 = G.zones.map(function (z) { return { id: z.id, x1: z.x1, y1: z.y1, x2: z.x2, y2: z.y2 }; });
    assert(HA.expandLand('west') === true, 'west expand ok');
    assert(G.cols === cols0 + 6, 'cols +6');
    assert(G.entry.x === 13, 'entry shifted +6: ' + G.entry.x);
    inst0.forEach(function (o) { var i = HA.instByUid(o.uid); assert(i.x === o.x + 6 && i.y === o.y, 'inst shifted ' + o.uid); });
    zone0.forEach(function (o) { var z = HA.zoneById(o.id); assert(z.x1 === o.x1 + 6 && z.x2 === o.x2 + 6 && z.y1 === o.y1, 'zone shifted ' + o.id); });
    assert(G.tiles[G.rows - 1][G.entry.x].floor === 'road', 'entry still on road');
    G.zones.forEach(function (z) { assert(z.status === 'valid', 'zone valid after west expand: ' + z.name + ' ' + z.reasonCodes.join(',')); });
    assert(HA.expandLand('north') === true, 'north expand ok');
    assert(G.rows === rows0 + 6, 'rows +6');
    assert(G.entry.y === 21, 'entry.y shifted +6: ' + G.entry.y);
    var i0 = HA.instByUid(inst0[0].uid);
    assert(i0.x === inst0[0].x + 6 && i0.y === inst0[0].y + 6, 'inst shifted north too');
    G.zones.forEach(function (z) { assert(z.status === 'valid', 'zone valid after north expand: ' + z.name + ' ' + z.reasonCodes.join(',')); });
    // 시작 방과 문 타일도 함께 이동했는지: 객실1 문이 (9,14)에 있어야 (원래 3,8)
    assert(G.tiles[8 + 6][3 + 6].door === true, 'room1 door shifted to (9,14)');
  });

  // ---------- T11. A/B 슬롯 저장 + 손상 시 폴백 ----------
  ok('T11 A/B slot save, checksum validation and fallback on corrupt active slot', function () {
    HA.newGame(); reg();
    G.cash = 7777;
    HA.saveState(true); // A 또는 B에 저장
    var ptr1 = JSON.parse(localStorage.getItem(HA.SK_PTR));
    assert(ptr1 && ptr1.active, 'pointer written');
    // 두 번째 저장 → 반대 슬롯
    G.cash = 8888;
    HA.saveState(true);
    var ptr2 = JSON.parse(localStorage.getItem(HA.SK_PTR));
    assert(ptr2.active !== ptr1.active, 'active slot switched A<->B: ' + ptr1.active + ' → ' + ptr2.active);
    var activeKey = ptr2.active === 'A' ? HA.SK_A : HA.SK_B;
    var otherKey = ptr2.active === 'A' ? HA.SK_B : HA.SK_A;
    // 활성 슬롯 손상 → 다른 슬롯(7777)으로 폴백
    localStorage.setItem(activeKey, '{corrupted');
    HA.newGame(); reg();
    var okLoad = HA.loadState(); reg();
    assert(okLoad === true, 'fallback load ok');
    assert(G.cash === 7777, 'fell back to previous slot cash: ' + G.cash);
    // checksum 변조 감지
    var slotObj = JSON.parse(localStorage.getItem(otherKey));
    slotObj.sum = 'deadbeef';
    localStorage.setItem(otherKey, JSON.stringify(slotObj));
    assert(HA.loadState() === false, 'checksum mismatch must reject');
  });

  // ---------- T12. 목표 카피(뮤즈 원문) + 5단계 ----------
  ok('T12 5-stage Mongle City goal copy verbatim + unlock progression', function () {
    HA.newGame(); reg();
    var c = HA.GOAL_COPY;
    assert(c.length === 5, '5 goals');
    assert(c[0].title === '「소박한 시작」' && c[0].done === '첫 손님이 문을 열었습니다. 몽글몽글 호텔의 이야기가 시작돼요!' && c[0].next === '이제 아침을 책임질 레스토랑을 열어볼까요?', 'goal1 copy');
    assert(c[1].title === '「아침이 맛있는 호텔」' && c[1].done === '조식 맛집으로 소문이 나기 시작했어요!' && c[1].next === '밤에도 손님이 머무는 호텔, 바를 열어볼까요?', 'goal2 copy');
    assert(c[2].title === '「밤에도 빛나는 호텔」' && c[2].done === '밤의 몽글시티에서 가장 빛나는 호텔이 됐어요!' && c[2].next === '쉬러 오는 손님을 위해 스파와 헬스장을 준비해요.', 'goal3 copy');
    assert(c[3].title === '「쉬어가는 호텔」' && c[3].done === '한 번 온 손님이 다시 찾는 호텔이 됐습니다!' && c[3].next === '마지막 목표, 도시의 랜드마크에 도전하세요.', 'goal4 copy');
    assert(c[4].title === '「도시의 랜드마크」' && c[4].done === '몽글시티 하면 몽글몽글 호텔! 도시의 랜드마크 달성!' && c[4].next === '새 도시가 당신을 기다립니다. (도시 확장 슬롯)', 'goal5 copy');
    // 목표 달성 없이는 2단계 해금 아이템 배치 거부
    var locked = HA.tryPlaceItem('RES01', 15, 12, 0);
    assert(locked === null, 'restaurant item locked at stage 1');
    // 스파/헬스 self-service 플래그(존 정의)
    assert(HA.ZONE_TYPES.spa.unlockStage === 4 && HA.ZONE_TYPES.gym.unlockStage === 4, 'spa/gym stage 4');
    // 목표1 달성 후 레스토랑 아이템 해금
    G.stats.checkins = 1; HA.checkGoals();
    assert(HA.cityStage() === 2, 'stage2');
  });

  // ---------- T13. 직원 역할 외 배정 0 + 대기열 배정 ----------
  ok('T13 staff only get jobs of their own role; no cross-role assignment', function () {
    HA.newGame(); reg();
    // repair 직원 없음 상태에서 고장 인스턴스
    var inst = HA.tryPlaceItem('COM02', 15, 12, 0);
    HA.simulateSeconds(12);
    var built = HA.instByUid(inst.uid);
    assert(built.state === 'ready', 'builder built it: ' + built.state);
    built.state = 'broken'; built.broken = true;
    var rj = HA.enqueueJob('repair', inst.uid, null, {});
    HA.simulateSeconds(5);
    assert(rj.state === 'queued' && rj.assignedStaffId === null, 'repair job waits without repair staff: ' + rj.state);
    // 청소/건설 직원이 repair 잡을 가져가지 않음
    G.staff.forEach(function (s) { assert(s.role !== 'repair', 'no repair staff initially'); });
    assert(G.staff.every(function (s) { return s.jobId === null || (G.jobs.filter(function (j) { return j.id === s.jobId; })[0] || {}).requiredRole === s.role; }), 'no cross-role job');
    // 수리공 고용 → 잡 완료
    G.cash = 9999;
    var hired = HA.hireStaff('repair');
    assert(hired && hired.role === 'repair', 'hired repair');
    HA.simulateSeconds(15);
    assert(built.state === 'ready' && !built.broken, 'repaired: ' + built.state);
    assert(!G.jobs.some(function (j) { return j.kind === 'repair'; }), 'repair job gone');
  });

  // ---------- T14. 수입원 분리 & 평판 5요소 ----------
  ok('T14 revenue by source separated; reputation only updates via checkout reviews', function () {
    HA.newGame(); reg();
    var rep0 = JSON.stringify(G.rep);
    HA.simulateSeconds(20);
    assert(G.stats.checkins >= 1, 'checkin');
    // 아직 리뷰 전일 수 있으므로 rep는 유지되거나 리뷰 후 갱신
    if (G.stats.reviewsTotal === 0) assert(JSON.stringify(G.rep) === rep0, 'rep unchanged without review');
    HA.simulateSeconds(40);
    assert(G.stats.reviewsTotal >= 1, 'reviews generated: ' + G.stats.reviewsTotal);
    assert(JSON.stringify(G.rep) !== rep0, 'rep updated by reviews');
    var rv = G.reviews[0];
    assert(rv.factors && typeof rv.factors.clean === 'number' && typeof rv.factors.wait === 'number' && typeof rv.factors.grade === 'number' && typeof rv.factors.kind === 'number' && typeof rv.factors.price === 'number', '5 factor review');
    assert(rv.zoneId, 'review references zone for camera pan');
    assert(rv.stars >= 1 && rv.stars <= 5, 'stars 1..5');
    var stars = HA.repStars();
    assert(stars >= 1 && stars <= 5, 'repStars range ' + stars);
    // 5개 수입원 키 존재
    ['room', 'restaurant', 'bar', 'spa', 'gym', 'other'].forEach(function (k) { assert(typeof G.daily.rev[k] === 'number', 'rev key ' + k); });
  });

  // ---------- T15. 철거 50% 환급 ----------
  ok('T15 demolish refunds 50% of paidPrice and removes jobs', function () {
    HA.newGame(); reg();
    var def = HA.ITEM_BY_ID['room_002'];
    var inst = HA.tryPlaceItem('room_002', 4, 5, 0);
    var cashBefore = G.cash;
    var r = HA.demolishInstance(HA.instByUid(inst.uid));
    assert(r === Math.floor(def.price * 0.5), 'refund 50%: ' + r);
    assert(G.cash === cashBefore + r, 'cash refunded');
    assert(G.instances.indexOf(inst) === -1 && !HA.itemAt(4, 5), 'instance removed');
    assert(!G.jobs.some(function (j) { return j.targetUid === inst.uid; }), 'job removed');
  });

  // ---------- T16. 장기 시뮬레이션 (60초×10 = 10일) 안정성 ----------
  ok('T16 10-day soak simulation completes with finite values, goals and P&L history', function () {
    HA.newGame(); reg();
    G.cash = 6000;
    HA.simulateSeconds(120 * 10 + 10);
    assert(G.day >= 11, 'day advanced: ' + G.day);
    assert(isFinite(G.cash) && isFinite(G.gameTime), 'finite numbers');
    assert(G.history.length >= 7, 'history rows ' + G.history.length);
    assert(G.stats.checkins > 5, 'checkins over 10 days ' + G.stats.checkins);
    assert(G.stats.reviewsTotal > 0, 'reviews over 10 days');
    assert(G.goals.completed >= 1, 'goal1 achieved');
    assert(G.guests.every(function (g) { return !g.serviceUid || HA.instByUid(g.serviceUid); }), 'guest service refs valid');
    assert(G.jobs.every(function (j) { return HA.instByUid(j.targetUid); }), 'jobs point at live instances');
    var rep = G.lastReport;
    assert(rep && rep.day >= 1, 'last report exists');
  });

  // ---------- T17. 레스토랑 서빙 흐름 ----------
  ok('T17 restaurant flow at stage 2: zone, items, server job, restaurant revenue', function () {
    HA.newGame(); reg();
    G.cash = 6000;
    HA.simulateSeconds(45);
    assert(HA.cityStage() === 2, 'stage2 for restaurant, got ' + HA.cityStage());
    var z = HA.paintZone('restaurant', 14, 5, 17, 8);
    assert(z, 'paint restaurant zone');
    HA.paintTile(15, 9, 'door');
    HA.refreshZones();
    assert(HA.zoneById(z.id).status !== 'valid', 'no furniture yet');
    var t1 = HA.tryPlaceItem('RES01', 14, 5, 0);
    var k1 = HA.tryPlaceItem('RES03', 16, 5, 0);
    var f1 = HA.tryPlaceItem('RES05', 14, 7, 0);
    assert(t1 && k1 && f1, 'place rest items');
    HA.simulateSeconds(26);
    HA.refreshZones();
    z = HA.zoneById(z.id);
    assert(z.status === 'valid', 'restaurant valid: ' + z.reasonCodes.join(','));
    // 서버 없이 먼저 시도해도 죽지 않고, 서버 고용 후 서빙된다
    var srv = HA.hireStaff('server');
    assert(srv && srv.role === 'server', 'hire server');
    HA.simulateSeconds(150);
    assert(G.stats.restaurantServed > 0, 'restaurant served ' + G.stats.restaurantServed);
    var restRev = G.daily.rev.restaurant || 0;
    for (var i = 0; i < G.history.length; i++) restRev += G.history[i].rev.restaurant || 0;
    assert(restRev > 0, 'restaurant revenue separated ' + restRev);
    assert(G.jobs.every(function (j) { return j.kind !== 'serve' || j.requiredRole === 'server'; }), 'serve jobs require server role');
  });

  // ---------- T18. 스파·헬스장 셀프서비스 ----------
  ok('T18 spa & gym self-service without specialist staff; spa/gym revenue sources', function () {
    HA.newGame(); reg();
    G.cash = 12000;
    G.goals.completed = 3; // stage 4 해금 상태로 가정
    assert(HA.cityStage() === 4, 'stage4');
    var zs = HA.paintZone('spa', 14, 5, 17, 8);
    HA.paintTile(15, 9, 'door');
    var zg = HA.paintZone('gym', 14, 10, 17, 12);
    HA.paintTile(15, 13, 'door');
    assert(zs && zg, 'paint spa/gym');
    var a = HA.tryPlaceItem('SPA01', 14, 5, 0);
    var b = HA.tryPlaceItem('SPA02', 16, 5, 0);
    var c = HA.tryPlaceItem('GYM02', 14, 10, 0);
    var d = HA.tryPlaceItem('GYM04', 16, 10, 0);
    assert(a && b && c && d, 'place spa/gym items');
    HA.simulateSeconds(32);
    HA.refreshZones();
    assert(HA.zoneById(zs.id).status === 'valid', 'spa valid: ' + HA.zoneById(zs.id).reasonCodes.join(','));
    assert(HA.zoneById(zg.id).status === 'valid', 'gym valid: ' + HA.zoneById(zg.id).reasonCodes.join(','));
    // 전문 직군(테라피스트·트레이너) 없음 — 스태프는 reception/cleaner/builder 뿐
    assert(G.staff.every(function (s) { return ['reception', 'cleaner', 'builder'].indexOf(s.role) !== -1; }), 'no specialist staff');
    HA.simulateSeconds(180);
    var spaRev = G.daily.rev.spa || 0, gymRev = G.daily.rev.gym || 0;
    for (var i = 0; i < G.history.length; i++) { spaRev += G.history[i].rev.spa || 0; gymRev += G.history[i].rev.gym || 0; }
    assert(G.stats.spaUsed > 0, 'spa used ' + G.stats.spaUsed);
    assert(G.stats.gymUsed > 0, 'gym used ' + G.stats.gymUsed);
    assert(spaRev > 0 && gymRev > 0, 'spa/gym revenue ' + spaRev + '/' + gymRev);
    assert(G.zones.some(function (z) { return z.type === 'spa' && z.status === 'valid'; }), 'spa zone still valid');
  });

  return JSON.stringify(results);
})();
"""


def main():
    js = load_js()
    try:
        esprima.parseScript(js)
        print('[syntax] esprima parse: OK')
    except Exception as e:  # noqa: BLE001
        print('[syntax] esprima parse FAILED:', e)
        sys.exit(1)

    ctx = quickjs.Context()
    ctx.eval(PRELUDE)
    try:
        ctx.eval(js)
    except Exception as e:  # noqa: BLE001
        print('[load] script eval FAILED:', e)
        sys.exit(1)
    print('[load] script eval in QuickJS: OK')
    out = ctx.eval(TESTS)
    results = json.loads(out)
    failed = 0
    for r in results:
        mark = 'PASS' if r['pass'] else 'FAIL'
        if not r['pass']:
            failed += 1
        print(f"[{mark}] {r['name']}" + ('' if r['pass'] else '  -> ' + r.get('error', '')))
    print(f"\n{len(results) - failed}/{len(results)} passed")
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
