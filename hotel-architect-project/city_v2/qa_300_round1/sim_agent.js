/* =====================================================================
 * qa_300_round1/sim_agent.js — 300회 모의플레이 런타임 주입 스크립트 (QA 전용)
 *  - 브라우저 Playwright 페이지 안에서만 실행되며 dist/index.html / 배포에는 포함되지 않는다.
 *  - 모든 플레이는 실제 게임 코드(__CITY680__ = city_m680.js 그 자체)의 tick/액션/DOM 클릭을 구동한다.
 *  - 런타임 주입(허용 범위): 시드(Math.random), 자금 부스트(debugSetCash), 시간 배속(C.tick 반복).
 *  - UI 경로: 가능한 한 실제 DOM 버튼(#buildBtn, #sheetBody [data-act], #hireBtn, #zoneRail …)을 .click() 한다.
 * ===================================================================== */
(function () {
  'use strict';
  if (window.__QA300__) return;

  function makeEnv(seed) {
    var C = window.__CITY680__;
    var $ = function (s) { return document.querySelector(s); };
    var st = function () { return C.state(); };
    var P = performance;
    var rngState = ((seed >>> 0) || 1) >>> 0;
    function rnd() {
      rngState = (rngState + 0x6D2B79F5) | 0;
      var t = Math.imul(rngState ^ (rngState >>> 15), 1 | rngState);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    }
    function rint(a, b) { return a + Math.floor(rnd() * (b - a + 1)); }
    function pick(a) { return a[Math.floor(rnd() * a.length)]; }

    var lastToast = '';
    var log = {
      seed: seed, actions: {}, fails: [], toasts: [], toastCount: 0, maxToastLen: 0, longToasts: 0,
      zonesUnlocked: [], zonesVisited: [], builds: [], buildDefs: [], upgrades: 0, maxLv: 1, tiersSwitched: 0, projTiers: 0,
      hires: [], drafts: [], rerolls: 0, rerollPaid: 0, fires: 0, corridors: 0, bugsTapped: 0, bnOpened: 0, bnActs: 0,
      projTier: [], projects: [], events: [], costCheck: { checked: 0, mismatch: 0, samples: [] },
      negativeCash: false, simSeconds: 0, tickMs: 0, tickCount: 0, earnedByZone: [0, 0, 0, 0, 0], spend: 0, income: 0, skips: 0,
      cold: { firstBuildAt: null, firstIncomeAt: null, firstUnlockAt: null },
      maxToastAtStart: 0
    };
    var env = {
      C: C, $: $, st: st, P: P, rnd: rnd, rint: rint, pick: pick, log: log,
      earned: [0, 0, 0, 0, 0],
      pj: { done: 0, salesId: null, curProj: null },
      readToast: function () {
        var t = document.getElementById('toast');
        if (!t || t.hidden) return '';
        var s = (t.textContent || '').trim();
        if (!s) return '';
        if (s !== lastToast) {
          lastToast = s;
          log.toastCount++;
          if (s.length > log.maxToastLen) log.maxToastLen = s.length;
          if (s.length > 60) log.longToasts++;
          if (log.toasts.indexOf(s) < 0 && log.toasts.length < 180) log.toasts.push(s);
        }
        return s;
      }
    };
    return env;
  }

  /* ---------- 공통 액션 (DOM 클릭 · 비용 검증) ---------- */
  function click(env, sel) {
    var e = env.$(sel);
    if (!e) return { ok: false, why: 'no-el' };
    if (e.disabled) return { ok: false, why: 'disabled' };
    e.click(); env.readToast();
    return { ok: true, el: e };
  }

  function closeSheet(env) {
    var bg = document.getElementById('sheetBg');
    if (bg && !bg.hidden) { var b = document.getElementById('sheetClose'); if (b) b.click(); }
  }

  function act(env, name, ok, cashBefore, expectedCost) {
    var log = env.log;
    var cashAfter = env.st().cash;
    var dc = cashAfter - cashBefore;
    if (ok) {
      log.actions[name] = (log.actions[name] || 0) + 1;
      if (dc < 0) log.spend += -dc;
      if (expectedCost !== undefined) {
        log.costCheck.checked++;
        if (dc !== -expectedCost) {
          log.costCheck.mismatch++;
          if (log.costCheck.samples.length < 8) log.costCheck.samples.push({ name: name, expected: expectedCost, dc: dc });
        }
      }
    } else {
      log.fails.push({ name: name, why: 'fail' });
    }
    return { ok: ok, dc: dc };
  }

  function zoneRailClick(env, zi) {
    var c0 = env.st().cash;
    var r = click(env, '#zoneRail [data-zone="' + zi + '"]');
    if (!r.ok) return false;
    var st = env.st();
    env.log.actions.rail = (env.log.actions.rail || 0) + 1;
    if (env.log.zonesVisited.indexOf(zi) < 0) env.log.zonesVisited.push(zi);
    return st.cur === zi;
  }

  function unlockZoneByUI(env, zi) {
    var c0 = env.st().cash;
    var z = env.st().zones[zi];
    if (z.unlocked) return true;
    var btnSel = '#zoneLock [data-act="unlock"]';
    var e = env.$(btnSel);
    if (!e) { env.log.fails.push({ name: 'unlock_btn', why: 'no-lock-card', zi: zi }); return false; }
    var costTxt = (document.querySelector('#zoneLock .zl-cost') || {}).textContent || '';
    var m = costTxt.replace(/,/g, '').match(/(\d+)/);
    var cost = m ? Number(m[1]) : undefined;
    if (cost !== undefined && env.st().cash < cost) {
      env.log.skips = (env.log.skips || 0) + 1;
      return false;
    }
    e.click(); env.readToast();
    var ok = !!env.st().zones[zi].unlocked;
    act(env, 'unlock', ok, c0, cost);
    if (ok) {
      if (env.log.zonesUnlocked.indexOf(zi) < 0) env.log.zonesUnlocked.push(zi);
      if (env.log.cold.firstUnlockAt === null) env.log.cold.firstUnlockAt = +env.log.simSeconds.toFixed(2);
    }
    return ok;
  }

  function buildDef(env, zi, defId, cost) {
    if (env.st().cur !== zi) zoneRailClick(env, zi);
    if (env.st().cash < cost) { env.log.skips = (env.log.skips || 0) + 1; return false; }
    var c0 = env.st().cash;
    var n0 = env.st().zones[zi].rooms.length;
    var ob = click(env, '#buildBtn');
    if (!ob.ok) { act(env, 'build', false, c0, cost); return false; }
    var el = env.$('#sheetBody [data-act="build"][data-def="' + defId + '"]');
    if (!el) { closeSheet(env); act(env, 'build', false, c0, cost); return false; }
    if (el.disabled) { closeSheet(env); act(env, 'build', false, c0, cost); return false; }
    el.click(); env.readToast();
    var ok = env.st().zones[zi].rooms.length === n0 + 1;
    if (!ok) closeSheet(env);
    act(env, 'build', ok, c0, ok ? cost : undefined);
    if (ok) {
      env.log.builds.push({ zi: zi, defId: defId });
      if (env.log.buildDefs.indexOf(zi + ':' + defId) < 0) env.log.buildDefs.push(zi + ':' + defId);
      if (env.log.cold.firstBuildAt === null) env.log.cold.firstBuildAt = +env.log.simSeconds.toFixed(2);
    }
    return ok;
  }

  function extendCorridor(env, zi) {
    if (env.st().cur !== zi) zoneRailClick(env, zi);
    var c0 = env.st().cash;
    var sl = env.C.slotList().corridor[0];
    if (!sl) return false;
    var ok = env.C.extendCorridor(sl.x, sl.y);
    act(env, 'corridor', ok, c0, ok ? 300 : undefined);
    if (ok) env.log.corridors++;
    return ok;
  }

  function upgradeRoom(env, zi, uid) {
    if (env.st().cur !== zi) zoneRailClick(env, zi);
    var z = env.st().zones[zi];
    var r = null; for (var i = 0; i < z.rooms.length; i++) if (z.rooms[i].uid === uid) r = z.rooms[i];
    if (!r || r.lv >= 5) return false;
    var lv0 = r.lv, c0 = env.st().cash;
    env.C.openRoomModal(uid);
    var res = click(env, '#sheetBody [data-act="upgrade"]');
    if (!res.ok) { closeSheet(env); act(env, 'upgrade', false, c0, undefined); return false; }
    var ok = r.lv === lv0 + 1;
    closeSheet(env);
    act(env, 'upgrade', ok, c0, undefined);
    if (ok) { env.log.upgrades++; if (r.lv > env.log.maxLv) env.log.maxLv = r.lv; }
    return ok;
  }

  function switchTier(env, zi, uid, k) {
    if (env.st().cur !== zi) zoneRailClick(env, zi);
    var z = env.st().zones[zi]; var r = null; for (var i = 0; i < z.rooms.length; i++) if (z.rooms[i].uid === uid) r = z.rooms[i];
    if (!r) return false;
    var c0 = env.st().cash;
    var T = env.C.tiers(zi);
    if (!T[k]) return false;
    env.C.openRoomModal(uid);
    var res = click(env, '#sheetBody [data-act="tier"][data-tier="' + k + '"]');
    if (!res.ok) { closeSheet(env); act(env, 'tier', false, c0, undefined); return false; }
    var ok = (r.tier === k);
    closeSheet(env);
    act(env, 'tier', ok, c0, ok ? T[k].cost : undefined);
    if (ok) env.log.tiersSwitched++;
    return ok;
  }

  function hireKind(env, zi, kind, cost) {
    if (env.st().cur !== zi) zoneRailClick(env, zi);
    if (env.st().cash < cost) { env.log.skips = (env.log.skips || 0) + 1; return false; }
    var c0 = env.st().cash;
    var z = env.st().zones[zi];
    var n0 = z.staff.length + (z.crew ? z.crew.length : 0);
    var ob = click(env, '#hireBtn');
    if (!ob.ok) { act(env, 'hire', false, c0, cost); return false; }
    var el = env.$('#sheetBody [data-act="hire"][data-kind="' + kind + '"]');
    if (!el || el.disabled) { closeSheet(env); act(env, 'hire', false, c0, cost); return false; }
    el.click(); env.readToast();
    closeSheet(env);
    var n1 = z.staff.length + (z.crew ? z.crew.length : 0);
    var ok = n1 > n0;
    act(env, 'hire', ok, c0, ok ? cost : undefined);
    if (ok) env.log.hires.push({ zi: zi, kind: kind });
    return ok;
  }

  function whUp(env, zi) {
    if (env.st().cur !== zi) zoneRailClick(env, zi);
    var z = env.st().zones[zi];
    var lv0 = z.wh.lv, c0 = env.st().cash;
    if (lv0 >= 5) return false;
    if (c0 < 30000) { env.log.skips = (env.log.skips || 0) + 1; return false; }
    var ob = click(env, '#whInfo');
    if (!ob.ok) { act(env, 'whUp', false, c0, undefined); return false; }
    var el = env.$('#sheetBody [data-act="whUp"]');
    if (!el || el.disabled) { closeSheet(env); act(env, 'whUp', false, c0, undefined); return false; }
    var costM = (el.textContent || '').replace(/,/g, '').match(/(\d[\d]*)\s*원/);
    el.click(); env.readToast();
    var ok = z.wh.lv === lv0 + 1;
    closeSheet(env);
    act(env, 'whUp', ok, c0, ok && costM ? Number(costM[1]) : undefined);
    return ok;
  }

  function projectTier(env, k) {
    if (env.st().cur !== 1) zoneRailClick(env, 1);
    var c0 = env.st().cash;
    var p0 = env.C.projInfo();
    if (env.st().zones[1].proj.tier === k) return false;
    var T = env.C.tiers(1);
    if (T[k] && T[k].cost > c0) { env.log.skips = (env.log.skips || 0) + 1; return false; }
    var ob = click(env, '#pjCard');
    if (!ob.ok) { act(env, 'projTier', false, c0, undefined); return false; }
    var el = env.$('#sheetBody [data-act="projTier"][data-tier="' + k + '"]');
    if (!el || el.disabled) { closeSheet(env); act(env, 'projTier', false, c0, undefined); return false; }
    el.click(); env.readToast();
    closeSheet(env);
    var ok = env.st().zones[1].proj.tier === k;
    act(env, 'projTier', ok, c0, ok && T[k] ? T[k].cost : undefined);
    if (ok) { env.log.projTiers++; env.log.projTier.push(k); }
    return ok;
  }

  function setProjectTier(env, k) {
    if (env.st().cur !== 1) zoneRailClick(env, 1);
    var c0 = env.st().cash;
    var ob = click(env, '#pjCard');
    if (!ob.ok) return false;
    var el = env.$('#sheetBody [data-act="projTier"][data-tier="' + k + '"]');
    if (!el || el.disabled) { closeSheet(env); return false; }
    el.click(); closeSheet(env);
    return true;
  }

  /* 직원 드래프트 — dom click 경로 */
  function openDraft(env) {
    if (env.st().cur !== 1) zoneRailClick(env, 1);
    var ob = click(env, '#hireBtn');
    if (!ob.ok) return false;
    return !!env.$('#sheetBody .draft-list');
  }

  function draftInfo(env) { return env.C.draftInfo(); }

  function draftReroll(env) {
    var d0 = draftInfo(env); if (!d0) return false;
    var wasFree = !!d0.freeReroll;
    var c0 = env.st().cash;
    var res = click(env, '#sheetBody [data-act="draftReroll"]');
    if (!res.ok) { act(env, 'draftReroll', false, c0, undefined); return false; }
    var d1 = draftInfo(env);
    var ok = !!d1 && (d1.gen !== d0.gen);
    act(env, 'draftReroll', ok, c0, ok && !wasFree ? 1000 : undefined);
    if (ok) { env.log.rerolls++; if (!wasFree) env.log.rerollPaid++; }
    return ok;
  }

  function draftPickIndex(env, policy, roleSeen) {
    var d = draftInfo(env); if (!d || d.full || !d.cands) return -1;
    var idxs = [];
    for (var i = 0; i < d.cands.length; i++) {
      var c = d.cands[i];
      if (c.poor) continue;
      idxs.push({ i: i, c: c });
    }
    if (!idxs.length) return -1;
    if (policy === 'flavor') {
      // 스토리형: 추천 태그(✨)나 처음 보는 역할/닉네임 우선
      for (var a = 0; a < idxs.length; a++) if (idxs[a].c.tag && roleSeen.indexOf(idxs[a].c.role) < 0) return idxs[a].i;
      for (var b = 0; b < idxs.length; b++) if (roleSeen.indexOf(idxs[b].c.role) < 0) return idxs[b].i;
      return idxs[Math.floor(env.rnd() * idxs.length)].i;
    }
    if (policy === 'balance') {
      // 평론가형: 가장 부족한 스탯을 채우는 후보 + 고등급 가중
      var best = idxs[0], bestScore = -1;
      var q = draftInfo(env);
      for (var k = 0; k < idxs.length; k++) {
        var c2 = idxs[k].c;
        var sc = (c2.grade === 'ace' ? 1.5 : (c2.grade === 'skilled' ? 1.2 : 1.0)) + (c2.tag ? 1.0 : 0);
        if (sc > bestScore) { bestScore = sc; best = idxs[k]; }
      }
      return best.i;
    }
    // quality / any: 아무나(가장 저렴 우선)
    idxs.sort(function (x, y) { return x.c.cost - y.c.cost; });
    return idxs[0].i;
  }

  function draftHire(env, i) {
    var d0 = draftInfo(env); if (!d0 || !d0.cands[i]) return false;
    var c0 = env.st().cash;
    var cand = d0.cands[i];
    var z = env.st().zones[1];
    var n0 = z.staff.length;
    var res = click(env, '#sheetBody [data-act="draftHire"][data-i="' + i + '"]');
    if (!res.ok) { act(env, 'draftHire', false, c0, undefined); return false; }
    var ok = env.st().zones[1].staff.length === n0 + 1;
    act(env, 'draftHire', ok, c0, ok ? cand.cost : undefined);
    if (ok) {
      env.log.drafts.push({
        role: cand.role, roleName: cand.roleName, grade: cand.grade, cost: cand.cost, name: cand.name, emoji: cand.emoji,
        stats: cand.stats, tag: cand.tag || '', special: cand.special || '', at: +env.log.simSeconds.toFixed(1)
      });
    }
    return ok;
  }

  function seatFire(env, roomUid, idx) {
    if (env.st().cur !== 1) zoneRailClick(env, 1);
    var z = env.st().zones[1];
    env.C.openSeatModal(roomUid, idx);
    var res = click(env, '#sheetBody [data-act="seatFire"]');
    closeSheet(env);
    if (res.ok) env.log.fires++;
    return res.ok;
  }

  /* ---------- 시간 진행(가속) + 샘플링 ---------- */
  function sample(env) {
    var C = env.C, log = env.log, s = C.state();
    for (var i = 0; i < 5; i++) {
      var e = s.zones[i].earned || 0;
      if (e > env.earned[i]) { log.earnedByZone[i] += e - env.earned[i]; env.earned[i] = e; }
    }
    var total = 0; for (var q = 0; q < 5; q++) total += log.earnedByZone[q];
    if (total > 0 && log.cold.firstIncomeAt === null) log.cold.firstIncomeAt = +log.simSeconds.toFixed(2);
    if (s.cash < 0) log.negativeCash = true;
    var z1 = s.zones[1];
    if (z1 && z1.unlocked && z1.proj) {
      var pr = z1.proj, c = pr.cur;
      if (pr.done > env.pj.done) {
        var n = pr.done - env.pj.done;
        for (var d = 0; d < n; d++) {
          var rec = env.pj.curProj ? JSON.parse(JSON.stringify(env.pj.curProj)) : { uncaptured: true };
          rec.done = env.pj.done + d + 1; rec.at = +(log.simSeconds.toFixed(1));
          log.projects.push(rec);
        }
        env.pj.done = pr.done; env.pj.curProj = null;
        log.events.push({ t: +log.simSeconds.toFixed(1), e: 'project_done', n: pr.done, best: pr.best, hits: pr.hits, toast: env.readToast() });
      }
      if (c.phase === 'sales') {
        var sid = pr.done + ':' + c.id;
        if (env.pj.salesId !== sid) {
          env.pj.salesId = sid;
          env.pj.curProj = {
            tier: c.tier, avg: c.avg, stars: c.stars, hit: !!c.hit, balance: c.balance,
            scores: c.scores ? JSON.parse(JSON.stringify(c.scores)) : null,
            bugTotal: c.bugTotal, bugTaps: c.bugTaps, autoFixed: c.autoFixed,
            demand: c.sales.demand, cap: c.sales.cap, maxTicks: c.sales.maxTicks,
            interval: +c.sales.interval.toFixed(3), dur: +c.sales.dur.toFixed(2), earnedLast: c.sales.earned
          };
          log.events.push({ t: +log.simSeconds.toFixed(1), e: 'review', stars: c.stars, hit: !!c.hit, avg: c.avg, toast: env.readToast() });
        } else if (env.pj.curProj) {
          env.pj.curProj.earnedLast = c.sales.earned;
          env.pj.curProj.bugTaps = c.bugTaps; env.pj.curProj.autoFixed = c.autoFixed;
        }
      }
    } else if (s.cur === 1) { /* soft locked: nothing */ }
  }

  function advance(env, sec, hooks) {
    var C = env.C, log = env.log;
    var dt = 0.05, steps = Math.max(1, Math.round(sec / dt)), done = 0;
    var t0 = env.P.now();
    while (done < steps) {
      var n = Math.min(10, steps - done);
      for (var i = 0; i < n; i++) C.tick(dt);
      done += n; log.simSeconds += n * dt; log.tickCount += n;
      env.readToast(); sample(env);
      if (hooks) hooks();
      if (C.state().cash < 0) log.negativeCash = true;
    }
    log.tickMs += env.P.now() - t0;
  }

  /* 병목 가이드 열기 + 원터치 액션 (DOM 클릭) */
  function tryBottleneck(env) {
    var C = env.C, log = env.log;
    var bn = C.bottlenecks();
    if (!bn.length) return false;
    var chip = document.getElementById('bnChip');
    if (!chip || chip.hidden) return false;
    chip.click(); env.readToast();
    var g = C.bnGuideState();
    if (!g.open) return false;
    log.bnOpened++;
    var acted = false;
    for (var i = 0; i < g.acts.length; i++) {
      var a = g.acts[i];
      if (a.disabled) continue;
      if (a.act === 'close' || a.act === 'next' || a.act === 'whMax') continue;
      var c0 = C.state().cash;
      var el = document.querySelector('#bnCard [data-bnact="' + a.act + '"]' + (a.kind ? '[data-kind="' + a.kind + '"]' : ''));
      if (!el || el.disabled) continue;
      el.click(); env.readToast();
      log.bnActs++; acted = true;
      break;
    }
    if (!g.solved) { try { C.closeBnGuide(); } catch (e) {} }
    return acted;
  }

  function tapBugs(env, maxTap) {
    var C = env.C, log = env.log;
    var p = C.projInfo();
    if (!p.soft || p.phase !== 'bug') return 0;
    var k = 0;
    for (var i = 0; i < (maxTap || 5); i++) {
      var pi = C.projInfo();
      if (pi.phase !== 'bug' || pi.bugsLeft <= 0) break;
      if (!C.tapBug(0)) break;
      env.readToast(); k++; log.bugsTapped++;
    }
    return k;
  }

  /* ---------- 구역별 플레이 ---------- */
  var ZONE_DEFS = [
    [['line', 20000], ['arm', 45000], ['inspect', 90000], ['auto', 180000]],
    [['app', 30000], ['server', 60000], ['ailab', 120000]],
    [['cargo', 35000], ['yard', 70000], ['customs', 140000]],
    [['studio', 40000], ['arcade', 80000], ['esports', 160000]],
    [['window', 50000], ['vault', 120000], ['invest', 250000]]
  ];
  var HIRE_COST = { worker: 8000, robot: 15000, engineer: 30000, courier: 10000, cleaner: 7000 };
  var HIRE_KINDS = ['worker', 'robot', 'engineer', 'courier', 'cleaner'];

  function staffCount(env, zi) {
    var z = env.st().zones[zi];
    return z.staff.length + (z.crew ? z.crew.length : 0);
  }

  /* ---------- 타입별 플랜 ---------- */
  function makePlan(env, params) {
    var r = env.rnd, ri = env.rint;
    var p = { type: params.type, cold: !!params.cold, taps: 0.5, useBn: 0.5, policyTag: '' };
    if (params.type === 'story') {
      p.zones = [1, 2, 3, 4];
      p.rooms = { 1: ri(1, 3), 2: ri(1, 3), 3: ri(1, 3), 4: ri(1, 3) };
      p.roomPick = 'random';
      p.upgrades = { 1: ri(0, 2), 2: ri(0, 1), 3: ri(0, 2), 4: ri(0, 2) };
      p.hires = { 1: ri(0, 2), 2: ri(0, 2), 3: ri(0, 2), 4: ri(0, 2) };
      p.softSeats = ri(1, 4); p.rerolls = ri(0, 3); p.draftPolicy = 'flavor';
      p.tiers = r() < 0.85; p.projTierK = r() < 0.5 ? 1 : 2; p.projTierGo = r() < 0.6;
      p.corridors = ri(0, 2); p.taps = 0.55; p.useBn = 0.55; p.budget = ri(90, 260);
      p.whUps = r() < 0.4 ? 1 : 0;
      p.policyTag = 'narrative-' + (p.softSeats >= 3 ? 'team' : 'solo') + '-taps' + (p.taps > 0.5 ? 'on' : 'low');
    } else if (params.type === 'quality') {
      p.zones = [1, 2, 3, 4];
      p.allDefs = true;
      p.upgrades = { 1: ri(2, 4), 2: ri(1, 3), 3: ri(1, 4), 4: ri(1, 4) };
      p.hires = { 1: ri(1, 3), 2: ri(1, 3), 3: ri(1, 3), 4: ri(1, 3) };
      p.softSeats = ri(3, 7); p.rerolls = ri(1, 3); p.draftPolicy = 'any';
      p.tiers = true; p.maxTier = true; p.projTierK = 2; p.projTierGo = true;
      p.corridors = ri(1, 3); p.taps = 1.0; p.useBn = 1.0; p.budget = ri(110, 220);
      p.whUps = 2; p.fireTest = r() < 0.5; p.hireAllKinds = true;
      p.policyTag = 'full-unlock-' + (p.fireTest ? 'fire' : 'nofire');
    } else { /* critic */
      if (params.cold) {
        p.zones = []; p.rooms = {}; p.upgrades = {}; p.hires = { 0: 1 };
        p.softSeats = 0; p.rerolls = 0; p.budget = ri(30, 45);
        p.corridors = 0; p.taps = 0; p.useBn = 0; p.tiers = false; p.projTierGo = false;
        p.policyTag = 'coldstart-first30s';
      } else {
        var span = r();
        p.zones = span < 0.3 ? [1] : (span < 0.65 ? [1, 2] : [1, 2, 3, 4]);
        p.rooms = {}; p.upgrades = {}; p.hires = {};
        for (var i = 0; i < p.zones.length; i++) {
          var z = p.zones[i];
          p.rooms[z] = ri(1, 3); p.upgrades[z] = ri(0, 3); p.hires[z] = ri(0, 2);
        }
        p.roomPick = 'random';
        p.softSeats = ri(1, 5); p.rerolls = ri(1, 3); p.draftPolicy = r() < 0.75 ? 'balance' : 'any';
        p.tiers = r() < 0.9; p.projTierGo = r() < 0.8; p.projTierK = r() < 0.5 ? 1 : 2; p.maxTier = r() < 0.4;
        p.corridors = ri(0, 2); p.taps = 1.0; p.useBn = 0.8; p.budget = ri(100, 240);
        p.whUps = r() < 0.5 ? 1 : 0;
        p.policyTag = 'depth-' + (p.zones.length >= 4 ? 'all' : (p.zones.length + 'zones')) + '-' + p.draftPolicy;
      }
    }
    return p;
  }

  /* 스토리형에서 처음 보는 드래프트 닉네임/역할 기록용 */
  function playStoryZone(env, plan, zi, roleSeen) {
    var log = env.log;
    zoneRailClick(env, zi);
    if (!unlockZoneByUI(env, zi)) return;
    // 복도 연장(슬롯 확보)
    var corrLeft = plan.corridors;
    var defs = ZONE_DEFS[zi];
    var want = plan.rooms[zi] || 0;
    var built = 0, tries = 0;
    while (built < want && tries < want + 8) {
      tries++;
      if (env.st().zones[zi].rooms.length > 0 && env.C.slotList().room.length === 0) {
        if (corrLeft > 0) corrLeft--;
        extendCorridor(env, zi);
        if (env.C.slotList().room.length === 0) continue;
      }
      var d = defs[env.rint(0, defs.length - 1)];
      if (env.st().cash < d[1]) break;
      if (buildDef(env, zi, d[0], d[1])) { built++; continue; }
      if (corrLeft > 0) { corrLeft--; extendCorridor(env, zi); }
      else if (env.C.slotList().room.length === 0) extendCorridor(env, zi);
      else break;
    }
    // 업그레이드
    var ups = plan.upgrades[zi] || 0;
    var rooms = env.st().zones[zi].rooms;
    for (var u = 0; u < ups && rooms.length; u++) upgradeRoom(env, zi, rooms[env.rint(0, rooms.length - 1)].uid);
    // 티어 전환(비소프트): 가장 수익 높은 방 1개를 한 단계 위로
    if (plan.tiers && zi !== 1 && rooms.length) {
      var T = env.C.tiers(zi);
      var tk = Math.min(T.length - 1, 1 + env.rint(0, 1));
      switchTier(env, zi, rooms[0].uid, tk);
    }
    // 고용 / 드래프트
    if (zi === 1) {
      var seats = plan.softSeats || 0;
      var triesD = 0;
      while (seats > 0 && triesD < seats + 6) {
        triesD++;
        if (!openDraft(env)) { break; }
        var dInfo = draftInfo(env);
        if (!dInfo || dInfo.full) { closeSheet(env); break; }
        // 리롤(처음 n회)
        if (plan.rerolls > 0 && env.rnd() < 0.6) { plan.rerolls--; draftReroll(env); dInfo = draftInfo(env); }
        var idx = draftPickIndex(env, plan.draftPolicy, roleSeen);
        if (idx < 0) { closeSheet(env); break; }
        for (var ci = 0; ci < draftInfo(env).cands.length; ci++) if (roleSeen.indexOf(draftInfo(env).cands[ci].role) < 0) roleSeen.push(draftInfo(env).cands[ci].role);
        var c = draftInfo(env).cands[idx];
        if (draftHire(env, idx)) { seats--; } else { closeSheet(env); break; }
      }
      // 프로젝트 등급
      if (plan.projTierGo) {
        var k = plan.projTierK;
        var T2 = env.C.tiers(1);
        if (T2[k]) {
          var p0 = env.C.projInfo(); var cur0 = p0.tier;
          if (cur0 !== k) {
            if (env.st().zones[1].rooms.length && setProjectTier(env, k)) { env.log.projTiers++; env.log.projTier.push(k); }
          }
        }
      }
    } else {
      var hires = plan.hires[zi] || 0;
      var kinds = HIRE_KINDS.slice();
      for (var h = 0; h < hires; h++) {
        var kd = kinds[env.rint(0, kinds.length - 1)];
        hireKind(env, zi, kd, HIRE_COST[kd]);
      }
      if (plan.whUps && zi === 0) { for (var w = 0; w < plan.whUps; w++) whUp(env, 0); }
    }
    // 잠깐 진행
    advance(env, 18 + env.rint(0, 14));
  }

  function playCriticCold(env, plan, variant) {
    var log = env.log;
    // 신규 유저: 시작 100,000원 · 구역1(로봇공장)에 조립 라인 1개 + 작업자/로봇 각 1명
    advance(env, 3, null);   // 첫 화면을 살펴보는 3초
    if (variant === 0) {
      // 로봇 암실(45,000) 증설 + 라인 업그레이드 + 작업자 고용
      buildDef(env, 0, 'arm', 45000);
      upgradeRoom(env, 0, env.st().zones[0].rooms[0].uid);
      hireKind(env, 0, 'worker', 8000);
    } else if (variant === 1) {
      // 2구역 소프트 해금(50,000)을 먼저 시도 → 자금 모자라면 앱 개발룸은 나중에
      zoneRailClick(env, 1);
      unlockZoneByUI(env, 1);
      advance(env, 3, null);
      buildDef(env, 1, 'app', 30000);
    } else {
      // 아무것도 안 하고 30초 관찰 (기본 생산/수익 속도 측정)
    }
    advance(env, Math.max(5, plan.budget - log.simSeconds), null);
  }

  /* M6.9.1 strict user-requested exhaustive phase. It follows a persona's natural path;
     QA-only funds deliberately separate from the opening experience. All visible buttons use original actions. */
  function sweepAll(env) {
    var C=env.C, log=env.log, required=[], upgraded=[], built=[], startEarn=env.st().zones.map(function(z){return z.earned||0;});
    C.debugSetCash(Math.max(C.state().cash,25000000));
    for(var zi=0;zi<5;zi++){
      zoneRailClick(env,zi);
      if(!env.st().zones[zi].unlocked)unlockZoneByUI(env,zi);
      if(!env.st().zones[zi].unlocked)continue;
      for(var di=0;di<ZONE_DEFS[zi].length;di++){
        var d=ZONE_DEFS[zi][di], k=zi+':'+d[0];required.push(k);
        if(log.buildDefs.indexOf(k)<0){
          var ok=false;
          for(var j=0;j<5&&!ok;j++){
            if(C.slotList().room.length===0 && !extendCorridor(env,zi))break;
            ok=buildDef(env,zi,d[0],d[1]);
            if(!ok && !extendCorridor(env,zi))break;
          }
        }
        if(log.buildDefs.indexOf(k)>=0)built.push(k);
      }
      var room=env.st().zones[zi].rooms.find(function(r){return r.lv<5;});
      if(room&&upgradeRoom(env,zi,room.uid))upgraded.push(zi);
      if(zi!==1){
        // Each zone needs a visible staffing and capacity action.
        if(!env.st().zones[zi].staff.some(function(q){return q.kind==='worker'}))hireKind(env,zi,'worker',HIRE_COST.worker);
        else hireKind(env,zi,'worker',HIRE_COST.worker);
        if(env.st().zones[zi].wh.lv<5)whUp(env,zi);
        var tiers=C.tiers(zi), r=env.st().zones[zi].rooms[0];
        if(r&&tiers.length>1&&r.tier!==tiers.length-1)switchTier(env,zi,r.uid,tiers.length-1);
      }
      advance(env,12);
    }
    zoneRailClick(env,1);
    if(openDraft(env)){
      var d0=draftInfo(env);if(d0&&!d0.full){draftReroll(env);draftReroll(env);var ix=draftPickIndex(env,'balance',[]);if(ix>=0)draftHire(env,ix);else closeSheet(env);}else closeSheet(env);
    }
    for(var rs=0;rs<3;rs++){
      if(!openDraft(env))break;var ds=draftInfo(env);
      if(!ds||ds.full){closeSheet(env);break;}var jx=draftPickIndex(env,'balance',[]);if(jx<0||!draftHire(env,jx)){closeSheet(env);break;}
    }
    if(C.state().zones[1].proj.tier!==2)projectTier(env,2);
    // Let all five zones finish transactions, then solve a real bottleneck if one appears.
    for(var step=0;step<100;step++){
      advance(env,3);
      zoneRailClick(env,1);if(C.projInfo().phase==='bug')tapBugs(env,5);
      if(!log.bnOpened){for(var zq=0;zq<5;zq++){zoneRailClick(env,zq);if(tryBottleneck(env))break;}}
      var now=env.st();if(now.zones.every(function(z,index){return z.unlocked&&(index===1?z.proj&&z.proj.done>=1:z.shipped>0);})&&log.bnOpened>0&&step>12&&(!C.networkInfo||C.networkInfo().fulfilled>0))break;
    }
    var ss=env.st();log.strict={required:required,built:built,upgraded:upgraded,unlocked:ss.zones.map(function(z){return !!z.unlocked;}),
      settled:ss.zones.map(function(z,i){return i===1?(z.proj?z.proj.done:0):(z.shipped||0);}),
      earned:ss.zones.map(function(z){return z.earned||0;}),startedEarn:startEarn, draft:log.drafts.length,rerolls:log.rerolls,bn:log.bnOpened,bnActs:log.bnActs,
      news:(ss.news||[]).map(function(n){return n.id;}),
      gradeRoles:ss.zones[1].staff.map(function(st){return st.role||'';}),
      economic:ss.zones.map(function(z,i){var t=z.truck||{};return {zi:i,gross:t.lastGross||t.lastPay||0,cost:t.lastCost||0,net:t.lastPay||0,mode:t.mode||null};})};
    if(C.networkInfo)log.strict.network=C.networkInfo();
    log.strict.ok=log.strict.unlocked.every(Boolean)&&required.length===16&&built.length===16&&upgraded.length===5&&log.strict.settled.every(function(n){return n>0;})&&log.strict.draft>0&&log.strict.rerolls>0&&log.strict.bn>0&&(!log.strict.network||(log.strict.network.balanced&&log.strict.network.fulfilled>0&&log.strict.network.feeNet<=log.strict.earned[2]));
  }

  /* ---------- 전체 세션(스토리·평론가·콜드스타트) ---------- */
  window.__QA300__ = {
    full: function (params) {
      var env = makeEnv(params.seed);
      var C = env.C, log = env.log;
      C.debugFreeze(true);
      if (params.boost && params.boost > 0) C.debugSetCash(params.boost);
      log.startCash = C.state().cash;
      var plan = makePlan(env, params);
      log.policy = plan.policyTag;
      if (params.type === 'critic' && params.cold) {
        playCriticCold(env, plan, params.coldVariant || 0);
      } else {
        var roleSeen = [];
        for (var i = 0; i < plan.zones.length; i++) {
          playStoryZone(env, plan, plan.zones[i], roleSeen);
        }
        // 메인 관찰 루프: 소프트 구역 프로젝트 루프 + 병목 + 버그
        var roleSeen2 = roleSeen;
        advance(env, plan.budget, function () {
          var s = C.state();
          if (s.zones[1].unlocked && s.zones[1].proj) {
            var c = s.zones[1].proj.cur;
            if (c.phase === 'bug' && env.rnd() < plan.taps) {
              if (s.cur !== 1) zoneRailClick(env, 1);
              tapBugs(env, 5);
            }
          }
          if (env.rnd() < plan.useBn * 0.12) tryBottleneck(env);
        });
        if (params.type === 'quality') {
          // 만석 해고 테스트 등은 qA/qB 경로에서 수행
        }
      }
      log.personaPhase={cash:C.state().cash, cold:JSON.parse(JSON.stringify(log.cold)), unlocked:C.state().zones.map(function(z){return !!z.unlocked;}), simSeconds:log.simSeconds, boost:params.boost||0};
      sweepAll(env);
      // 마무리: HUD 갱신 + 아틀라스/시각 정보
      try { C.debugTick(0.001, 1); } catch (e) {}
      log.final = {
        cash: C.state().cash, cur: C.state().cur,
        unlocked: C.state().zones.map(function (z) { return !!z.unlocked; }),
        rooms: C.state().zones.map(function (z) { return z.rooms.length; }),
        staff: C.state().zones.map(function (z) { return z.staff.length; }),
        earnedByZone: log.earnedByZone.slice(),
        pjDone: C.state().zones[1].proj ? C.state().zones[1].proj.done : 0,
        pjHits: C.state().zones[1].proj ? C.state().zones[1].proj.hits : 0,
        pjBest: C.state().zones[1].proj ? C.state().zones[1].proj.best : 0, pjTotal: C.state().zones[1].proj ? C.state().zones[1].proj.total : 0
      };
      log.ticksPerSec = log.tickMs > 0 ? Math.round(log.tickCount / (log.tickMs / 1000)) : 0;
      log.diagErrors = (C.diag.errors || []).slice(0, 10);
      return log;
    },

    /* ---------- 품질(QA) 세션 A: 저장/복원 P0 체크포인트까지 ---------- */
    qA: function (params) {
      var env = makeEnv(params.seed);
      var C = env.C, log = env.log;
      C.debugFreeze(true);
      if (params.boost && params.boost > 0) C.debugSetCash(params.boost);
      log.startCash = C.state().cash;
      var plan = makePlan(env, params);
      log.policy = plan.policyTag;
      // 1구역(로봇공장) 기본 플레이
      zoneRailClick(env, 0);
      if (plan.corridors > 0) { extendCorridor(env, 0); }
      buildDef(env, 0, 'arm', 45000);
      upgradeRoom(env, 0, C.state().zones[0].rooms[0].uid);
      hireKind(env, 0, 'worker', 8000);
      // 2구역(소프트) 해금 + 앱 개발룸 2개
      zoneRailClick(env, 1);
      unlockZoneByUI(env, 1);
      buildDef(env, 1, 'app', 30000);
      buildDef(env, 1, 'server', 60000);
      // 드래프트: 영입 2명 + 유료 리롤 1회 남겨둠 (reload 재추첨/과금 검증용)
      var hired = 0;
      for (var k = 0; k < 12 && hired < 2; k++) {
        if (!openDraft(env)) break;
        var d = draftInfo(env);
        if (!d || d.full) { closeSheet(env); break; }
        var idx = draftPickIndex(env, 'any', []);
        if (idx < 0) { closeSheet(env); break; }
        if (draftHire(env, idx)) hired++;
        else { closeSheet(env); break; }
      }
      // 유료 리롤 1회(무료 1회 먼저 소진) 후 모달 열어둔 상태로 남김
      openDraft(env);
      draftReroll(env);              // 무료
      var cashBeforePaid = C.state().cash;
      draftReroll(env);              // 유료 1,000원
      var afterPaid = draftInfo(env);
      log.checkpoint = {
        cash: C.state().cash, paidRerollCharged: cashBeforePaid - C.state().cash,
        cands: afterPaid && afterPaid.cands ? afterPaid.cands.map(function (c) { return c.role + '|' + c.name + '|' + c.grade; }) : [],
        freeReroll: afterPaid ? !!afterPaid.freeReroll : null, gen: afterPaid ? afterPaid.gen : null,
        staff: C.state().zones[1].staff.length, rooms: C.state().zones[1].rooms.length,
        unlocked: C.state().zones.map(function (z) { return !!z.unlocked; }),
        seats: C.slotList ? null : null
      };
      closeSheet(env);
      // 프로젝트 진행 → 판매 중간(틱 3회 이상)에서 정지
      var guard = 0;
      while (guard < 400) {
        guard++;
        var p = C.projInfo();
        if (p.phase === 'sales' && p.sales.paidTicks >= 3) break;
        if (p.phase === 'bug') tapBugs(env, 5);
        advance(env, 0.5, null);
      }
      var p2 = C.projInfo();
      log.checkpoint.sales = {
        phase: p2.phase, paidTicks: p2.sales.paidTicks, earned: p2.sales.earned, maxTicks: p2.sales.maxTicks,
        cash: C.state().cash, done: p2.done, total: p2.total, projectId: p2.seq, curId: C.state().zones[1].proj.cur.id
      };
      // 저장 강제
      C.saveNow();
      log.final = { cash: C.state().cash, rooms: C.state().zones.map(function (z) { return z.rooms.length; }) };
      return log;
    },

    /* ---------- 품질(QA) 세션 B: reload 후 검증 + 나머지 전수 플레이 ---------- */
    qB: function (params) {
      var env = makeEnv(params.seed);
      var C = env.C, log = env.log;
      C.debugFreeze(true);
      var A = params.partA;
      var rl = { cashEqual: null, candsSame: null, freeReroll: null, salesEqual: null, staffEqual: null, roomsEqual: null, unlockedEqual: null, doubleCharge: null, duplicatePayout: null, detail: {} };
      var s = C.state();
      rl.cashEqual = (s.cash === A.sales.cash);
      rl.unlockedEqual = JSON.stringify(s.zones.map(function (z) { return !!z.unlocked; })) === JSON.stringify(A.unlocked);
      rl.staffEqual = (s.zones[1].staff.length === A.staff);
      rl.roomsEqual = (s.zones[1].rooms.length === A.rooms);
      var p = C.projInfo();
      rl.detail.phaseAfter = p.phase;
      rl.detail.paidTicksAfter = p.sales ? p.sales.paidTicks : null;
      rl.detail.earnedAfter = p.sales ? p.sales.earned : null;
      rl.detail.doneAfter = p.done;
      rl.salesEqual = (p.phase === 'sales' && p.sales.paidTicks === A.sales.paidTicks && Math.abs(p.sales.earned - A.sales.earned) < 1);
      rl.doubleCharge = !(s.cash === A.sales.cash);
      // 드래프트 재추첨/무료 리롤 초기화 검증
      zoneRailClick(env, 1);
      openDraft(env);
      var d = draftInfo(env);
      if (d && d.cands) {
        var nowC = d.cands.map(function (c) { return c.role + '|' + c.name + '|' + c.grade; });
        rl.candsSame = JSON.stringify(nowC) === JSON.stringify(A.cands);
        rl.freeReroll = !!d.freeReroll;
        rl.detail.candsBefore = A.cands; rl.detail.candsAfter = nowC;
        rl.detail.freeRerollBefore = A.freeReroll;
        rl.paidRerollLost = (A.freeReroll === false) ? !rl.candsSame : null;
        rl.freeRerollReset = (A.freeReroll === false) ? (rl.freeReroll === true) : null;
      }
      closeSheet(env);
      // 판매 재개 → 완료까지: 이중 지급 0 검증
      var cashStart = s.cash, totalStart = p.total, earnedStart = p.sales ? p.sales.earned : 0;
      var guard = 0, beforeDone = p.done;
      var paidSeen = p.sales ? p.sales.paidTicks : 0, paidReset = false, paidExceed = false;
      while (guard < 220) {
        guard++;
        var pi = C.projInfo();
        if (pi.sales && pi.phase === 'sales') {
          if (pi.sales.paidTicks < paidSeen) paidReset = true;
          if (pi.sales.paidTicks > paidSeen) paidSeen = pi.sales.paidTicks;
          if (pi.sales.maxTicks && paidSeen > pi.sales.maxTicks) paidExceed = true;
        }
        if (pi.done > beforeDone) break;
        advance(env, 0.5, null);
      }
      var pAfter = C.projInfo();
      var cashEnd = C.state().cash;
      var projEarned = pAfter.total - totalStart;
      // 기대 판매 총액(설계식 그대로)과 실제 입금 총액 비교 — 초과 지급(이중 입금) 검출
      var lastProj = log.projects.length ? log.projects[log.projects.length - 1] : null;
      var expected = null;
      if (lastProj && lastProj.demand && lastProj.maxTicks) {
        expected = 0;
        // 실제 지급 틱 수 = min(maxTicks, floor(dur/interval)) (t>=dur에서 종료되기 전까지 interval마다 1틱)
        var nTicks = Math.min(lastProj.maxTicks, Math.floor(lastProj.dur / lastProj.interval + 1e-9));
        for (var ti = 0; ti < nTicks; ti++) {
          var curve = 0.65 + 0.55 * (ti / Math.max(1, lastProj.maxTicks - 1));
          expected += Math.min(lastProj.cap, Math.max(1, Math.round(lastProj.demand * curve)));
        }
      }
      rl.duplicatePayout = (expected !== null && Math.abs(projEarned - expected) > 2) || paidReset || paidExceed;
      rl.detail.cashGainedAfterReload = cashEnd - cashStart;
      rl.detail.projectEarnedTotal = projEarned;
      rl.detail.expectedSalesTotal = expected;
      rl.detail.paidTicksMaxSeen = paidSeen; rl.detail.paidReset = paidReset; rl.detail.paidExceed = paidExceed;
      rl.detail.maxTicks = lastProj ? lastProj.maxTicks : null;
      rl.ok = rl.cashEqual && rl.salesEqual && rl.staffEqual && rl.roomsEqual && rl.unlockedEqual && !rl.duplicatePayout && rl.candsSame===true && !rl.freeRerollReset && !rl.paidRerollLost;
      log.reloadCheck = rl;

      // ---- 나머지 전수 플레이 (품질형) ----
      C.debugSetCash(12000000 + env.rint(0, 3000000));
      // 1구역 모든 설비 + 업그레이드 + 티어 + 창고
      var allDefs = ZONE_DEFS;
      for (var zi = 0; zi < 5; zi++) {
        zoneRailClick(env, zi);
        if (!C.state().zones[zi].unlocked) unlockZoneByUI(env, zi);
        var defs = allDefs[zi];
        for (var di = 0; di < defs.length; di++) {
          var d2 = defs[di];
          // 이미 해당 defId가 있으면 스킵하지 않고 다른 슬롯에 하나 더 지어 본다
          var okB = buildDef(env, zi, d2[0], d2[1]);
          if (!okB) { extendCorridor(env, zi); buildDef(env, zi, d2[0], d2[1]); }
        }
        var zz = C.state().zones[zi];
        // 업그레이드 2~3회
        for (var ur = 0; ur < (plan_up(zi, params.seed)) && zz.rooms.length; ur++) {
          upgradeRoom(env, zi, zz.rooms[ur % zz.rooms.length].uid);
        }
        // 티어 최대까지
        if (zi !== 1 && zz.rooms.length) {
          var T = C.tiers(zi);
          for (var tk = 1; tk < T.length; tk++) switchTier(env, zi, zz.rooms[0].uid, tk);
        }
        // 고용 5종 전부
        for (var hk = 0; hk < HIRE_KINDS.length; hk++) {
          if (zi === 1) break;
          var kind = HIRE_KINDS[hk];
          hireKind(env, zi, kind, HIRE_COST[kind]);
        }
        // 창고 확장 2회 + 운송직원 버튼
        if (zi !== 1) {
          whUp(env, zi); whUp(env, zi);
          if (zi === 0) {
            var ob = click(env, '#whInfo');
            if (ob.ok) { var cb = env.$('#sheetBody [data-act="whHireCourier"]'); if (cb && !cb.disabled) { cb.click(); env.readToast(); } closeSheet(env); }
          }
        }
        advance(env, 10 + env.rint(0, 8));
      }
      // 소프트: 서버 확장 + 드래프트 추가 + 리롤 + 해고 + 만석 + 프로젝트 완주
      zoneRailClick(env, 1);
      var s1 = C.state().zones[1];
      for (var h2 = 0; h2 < 6; h2++) {
        if (!openDraft(env)) break;
        var d3 = draftInfo(env);
        if (!d3 || d3.full) { closeSheet(env); break; }
        var idx2 = draftPickIndex(env, 'any', []);
        if (idx2 < 0) { closeSheet(env); break; }
        if (!draftHire(env, idx2)) { closeSheet(env); break; }
      }
      // 리롤 2회(무료→유료)
      if (openDraft(env)) { draftReroll(env); draftReroll(env); closeSheet(env); }
      // 서버 확장 (pjCard → whUp, whInfo → 서버 모달 whUp)
      projectTier(env, 2);
      try { C.upgradeWh(false); closeSheet(env); } catch (e) {}
      // 해고 테스트
      var sList = C.seatList(1);
      if (sList.length) {
        var roomUid = sList[0].uid;
        var seatIdx = -1;
        for (var si = 0; si < sList[0].seats.length; si++) if (sList[0].seats[si].st === 'seated') { seatIdx = si; break; }
        if (seatIdx >= 0) { seatFire(env, roomUid, seatIdx); if (openDraft(env)) { var dd = draftInfo(env); if (dd && !dd.full) { var ii = draftPickIndex(env, 'any', []); if (ii >= 0) draftHire(env, ii); else closeSheet(env); } else closeSheet(env); } }
      }
      // 프로젝트 2~4개 완주(버그 탭 + 병목)
      var budget = 120 + env.rint(0, 70), spent = 0;
      while (spent < budget) {
        advance(env, 2, null); spent += 2;
        var pj = C.projInfo();
        if (pj.soft && pj.phase === 'bug') tapBugs(env, 5);
        if (pj.soft && pj.phase === 'plan' && pj.done >= 2) break;
        if (env.rnd() < 0.08) tryBottleneck(env);
      }
      sweepAll(env);
      // 최종 저장 후 재로드 없음
      log.final = {
        cash: C.state().cash, unlocked: C.state().zones.map(function (z) { return !!z.unlocked; }),
        rooms: C.state().zones.map(function (z) { return z.rooms.length; }), staff: C.state().zones.map(function (z) { return z.staff.length; }),
        builds: env.log.buildDefs.slice(), pjDone: C.projInfo().done, pjHits: C.projInfo().hits, pjBest: C.projInfo().best, pjTotal: C.projInfo().total
      };
      log.ticksPerSec = log.tickMs > 0 ? Math.round(log.tickCount / (log.tickMs / 1000)) : 0;
      log.diagErrors = (C.diag.errors || []).slice(0, 10);
      return log;
    }
  };

  function plan_up(zi, seed) { return 2 + (seed % 2); }
})();
