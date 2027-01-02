/* =========================================================================
 * M6.6 — 「나홀로 호텔 키우기」 평판 원인 코칭 · 도파민 칭찬 루프 · 인재 시장 탭 · 리텐션
 *   [동명님 #14642 · #14663 · #14678 · #14762 · #14778 · #14722~#14754]
 *   1) 평판 원인 코칭(청소·서빙·프런트·고장) → 원터치 해결 버튼 → 개선 즉시 칭찬 토스트+SFX+반짝
 *      · 중간 성취 칭찬: 연속 고평점 리뷰 3개 / 병목 없이 하루 운영 성공 (쿨다운)
 *   2) [직원] 창 상단 탭 [빠른 고용 | 🤝 인재 시장] (3단계 전 🔒 · 클릭 안내) + 3단계 달성 [인재 시장 바로 가기]
 *   3) 전담 직원 4종 잠김 미리보기 카드 (m40/m64 렌더)
 *   4) 오늘의 미션 3개 + 연속 출석 보너스 카드 · 🗺️ 다음 이야기(DM소프트 유니버스) 티저 카드
 * ========================================================================= */
(function () {
  'use strict';
  if (typeof window === 'undefined' || typeof document === 'undefined') return;

  var B = 'M6.6.5';
  var M66 = {
    build: B,
    stats: { coachShows: 0, coachActs: 0, hires: 0, repairs: 0, praise: 0, midPraise: 0, missionOpens: 0, missionClaims: 0, attendClaims: 0, roadmapOpens: 0, talentToasts: 0, sparkles: 0, errors: 0 },
    coach: { key: null, lastShown: {}, dismissed: {} },
    pending: {},
    praiseLog: [],
    lastPraise: null,
    lastMid: null,
    seenRevIds: {},
    goodStreak: 0,
    lastMidAt: -1e9,
    _lastDayPraise: -99,
    _tickAcc: 0,
    _bootAt: Date.now()
  };

  function G66() { try { return (typeof G !== 'undefined') ? G : null; } catch (e) { return null; } }
  function M61() { try { return window.__HA_M61__ || null; } catch (e) { return null; } }
  function now66() { var g = G66(); return (g && typeof g.gameTime === 'number') ? g.gameTime : 0; }
  function esc66(v) { return String(v === null || v === undefined ? '' : v).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function clamp66(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function round2(v) { return Math.round((Number(v) || 0) * 100) / 100; }
  function toast66(msg) { try { if (typeof showToast === 'function') showToast(msg); } catch (e) {} }
  function sfx66(name) { try { if (typeof AudioFX !== 'undefined' && AudioFX.play) AudioFX.play(name); } catch (e) {} }
  function save66() { try { if (typeof saveState === 'function') saveState(true); } catch (e) {} }

  /* ======================================================================
   * 0) 스타일
   * ====================================================================== */
  function injectStyle66() {
    try {
      if (document.getElementById('m66Style')) return;
      var st = document.createElement('style'); st.id = 'm66Style';
      st.textContent = '' +
        /* --- M6.6.2 P0 [동명님 #15387] — #toast 는 절대 늘어나지 않는다: top 이 잡히면 bottom/height 자동 --- */
        '#toast{height:auto !important;max-height:110px;}' +
        '#toast[style*="top"]{bottom:auto !important;height:auto !important;}' +
        '.toast.m44-has-undo{max-height:110px;}' +
        /* --- 평판 코칭 카드 --- */
        '.m66-coach{position:absolute;left:6px;top:62px;z-index:23;width:min(262px,calc(100% - 122px));box-sizing:border-box;' +
          'background:rgba(255,252,244,.98);border:1.6px solid #e8a23a;border-radius:14px;box-shadow:0 6px 16px rgba(70,45,15,.24);' +
          'padding:5px 8px 6px 9px;text-align:left;display:none;}' +
        '.m66-coach.show{display:block;animation:m66Pop .22s ease-out;}' +
        '.m66-coach[hidden]{display:none;}' +
        '@keyframes m66Pop{0%{transform:translateY(-6px) scale(.96);opacity:0}100%{transform:none;opacity:1}}' +
        '.m66-coach-x{position:absolute;right:3px;top:3px;width:22px;height:22px;min-height:0;padding:0;border:none;border-radius:50%;' +
          'background:transparent;color:#9a7a4a;font-size:12px;font-weight:900;line-height:22px;cursor:pointer;}' +
        '.m66-coach-top{display:flex;align-items:center;gap:4px;padding-right:20px;}' +
        '.m66-coach-ico{font-size:15px;flex:0 0 auto;}' +
        '.m66-coach-msg{font-size:11px;font-weight:900;color:#5a3410;line-height:1.25;word-break:keep-all;}' +
        '.m66-coach-sub{font-size:9.5px;font-weight:700;color:#8a6a44;line-height:1.25;margin:1px 0 3px 20px;word-break:keep-all;}' +
        '.m66-coach-btns{display:flex;flex-wrap:wrap;gap:4px;}' +
        '.m66-coach-btn{border:none;border-radius:999px;min-height:26px;padding:0 9px;font-family:inherit;font-size:10.5px;font-weight:900;' +
          'background:#fff1d6;color:#7a4a12;border:1.3px solid #e6b768;cursor:pointer;white-space:nowrap;}' +
        '.m66-coach-btn.go{background:linear-gradient(180deg,#f6b34a,#e8932a);color:#fff;border-color:#cf7f1f;box-shadow:0 2px 0 #b06a14;}' +
        /* --- 반짝 연출 --- */
        '.m66-sparkfx{position:absolute;left:6px;top:54px;width:266px;height:92px;pointer-events:none;z-index:27;overflow:visible;opacity:0;}' +
        '.m66-sparkfx.go{opacity:1;}' +
        '.m66-spark{position:absolute;font-size:14px;opacity:0;}' +
        '.m66-sparkfx.go .m66-spark{animation:m66SparkUp .85s ease-out forwards;}' +
        '@keyframes m66SparkUp{0%{opacity:0;transform:translateY(8px) scale(.6) rotate(0deg)}25%{opacity:1}100%{opacity:0;transform:translateY(-20px) scale(1.15) rotate(24deg)}}' +
        /* --- 직원 창 탭 바 --- */
        '.m66-staff-tabs{display:flex;gap:4px;margin:0 0 8px;padding:3px;border-radius:12px;background:#f6ecd6;border:1.3px solid #e6d2a8;}' +
        '.m66-stab{flex:1 1 0;min-width:0;min-height:32px;border:1.3px solid transparent;border-radius:9px;background:transparent;color:#7a5a30;' +
          'font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer;white-space:nowrap;}' +
        '.m66-stab.active{background:#fffdf7;border-color:#e0a23c;color:#5a3410;box-shadow:0 2px 5px rgba(120,80,20,.14);}' +
        '.m66-stab.locked{color:#9a8a74;}' +
        '.m66-stab-lock{font-size:10px;}' +
        /* --- 전담 직원 잠김 미리보기 카드 --- */
        '.m66-lock-row{opacity:.72;background:#f7f1e4;border-style:dashed;}' +
        '.m66-lock-row .m40-sq-ico{filter:grayscale(.2);}' +
        '.m66-lock-main{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;line-height:1.25;}' +
        '.m66-lock-name{font-size:12px;font-weight:900;color:#6b5a44;word-break:keep-all;}' +
        '.m66-lock-sub{font-size:9.5px;color:#8a7a66;font-weight:700;word-break:keep-all;}' +
        '.m66-lock-tag{flex:0 0 auto;font-size:9px;font-weight:800;color:#8a7a66;background:#ece2cd;border-radius:999px;padding:3px 6px;white-space:nowrap;}' +
        '.tool-card.m66-strip-lock{opacity:.72;filter:grayscale(.25);}' +
        /* --- 미션 칩 (HUD) --- */
        '#m66MissionChip{position:absolute;right:54px;top:6px;z-index:22;display:inline-flex;align-items:center;gap:3px;min-height:26px;padding:2px 8px;' +
          'border-radius:999px;border:1.4px solid #e6c48a;background:rgba(255,252,244,.95);color:#5a3d18;font-family:inherit;font-size:10.5px;font-weight:800;' +
          'box-shadow:0 3px 8px rgba(90,60,20,.16);cursor:pointer;white-space:nowrap;}' +
        '#m66MissionChip[hidden]{display:none;}' +
        '#m66MissionChip b{font-weight:900;}' +
        '#m66MissionChip.m66-att-wait{border-color:#f0a53a;background:linear-gradient(180deg,#fff3c4,#ffe3c2);}' +
        /* --- 오늘의 미션 카드 (모달) --- */
        '.m66-ms-attend{border:1.5px solid #e8b86a;border-radius:13px;background:linear-gradient(180deg,#fff8e6,#fff1d2);padding:8px 9px;margin-bottom:8px;}' +
        '.m66-ms-at-top{display:flex;align-items:center;gap:5px;font-size:12px;color:#5a3410;word-break:keep-all;}' +
        '.m66-ms-at-top b{font-size:13px;font-weight:900;}' +
        '.m66-ms-at-top small{font-size:9.5px;color:#8a6a44;font-weight:700;margin-left:auto;white-space:nowrap;}' +
        '.m66-ms-at-go{display:flex;align-items:center;justify-content:space-between;gap:6px;margin-top:6px;font-size:10.5px;font-weight:800;color:#6b4a20;word-break:keep-all;}' +
        '.m66-ms-at-ok{margin-top:5px;font-size:11px;font-weight:900;color:#2f7d4f;}' +
        '.m66-ms-claim{border:none;border-radius:999px;min-height:32px;padding:0 11px;background:linear-gradient(180deg,#f6b34a,#e8932a);color:#fff;font-family:inherit;font-size:11px;font-weight:900;cursor:pointer;box-shadow:0 2px 0 #b06a14;white-space:nowrap;}' +
        '.m66-ms-list{display:flex;flex-direction:column;gap:5px;}' +
        '.m66-ms-row{display:flex;align-items:center;gap:7px;padding:6px 8px;border:1.3px solid #eadcc0;border-radius:12px;background:#fffdf7;}' +
        '.m66-ms-row.done{border-color:#bfe0c4;background:#f4fbf3;}' +
        '.m66-ms-ico{font-size:16px;flex:0 0 auto;width:22px;text-align:center;}' +
        '.m66-ms-main{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;line-height:1.25;}' +
        '.m66-ms-main b{font-size:12px;color:#3a2a20;word-break:keep-all;}' +
        '.m66-ms-main small{font-size:9.5px;color:#8a7a66;font-weight:700;word-break:keep-all;}' +
        '.m66-ms-cur{flex:0 0 auto;font-size:10px;font-weight:900;color:#a07a44;white-space:nowrap;}' +
        '.m66-ms-all{width:100%;margin-top:8px;min-height:38px;border:none;border-radius:11px;background:linear-gradient(180deg,#f6b34a,#e8932a);color:#fff;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer;box-shadow:0 2px 0 #b06a14;}' +
        '.m66-ms-alldone{margin-top:8px;text-align:center;font-size:11px;font-weight:900;color:#2f7d4f;}' +
        '.m66-ms-hint{margin-top:7px;text-align:center;font-size:10px;font-weight:800;color:#8a6a44;word-break:keep-all;}' +
        '.m66-ms-note{margin:7px 0 0;font-size:9.5px;color:#9a8a74;text-align:center;word-break:keep-all;}' +
        /* --- 다음 이야기(로드맵 티저) --- */
        '.m66-rm-lead{margin:0 0 8px;font-size:11px;font-weight:800;color:#6b5a44;word-break:keep-all;}' +
        '.m66-rm-row{display:flex;align-items:center;gap:7px;padding:7px 8px;border:1.3px solid #eadcc0;border-radius:12px;background:#fffdf7;margin-bottom:5px;cursor:default;}' +
        '.m66-rm-row.now{border-color:#e0a23c;background:linear-gradient(180deg,#fff8e6,#fff0cf);}' +
        '.m66-rm-row.locked{opacity:.82;background:#f8f3e8;}' +
        '.m66-rm-n{flex:0 0 auto;width:20px;height:20px;border-radius:50%;background:#f0e2c4;color:#7a5a30;font-size:10.5px;font-weight:900;display:flex;align-items:center;justify-content:center;}' +
        '.m66-rm-main{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;line-height:1.25;}' +
        '.m66-rm-main b{font-size:12px;color:#3a2a20;word-break:keep-all;}' +
        '.m66-rm-main small{font-size:9.5px;color:#8a7a66;font-weight:700;word-break:keep-all;}' +
        '.m66-rm-badge{flex:0 0 auto;font-size:9px;font-weight:900;border-radius:999px;padding:3px 6px;white-space:nowrap;background:#ece2cd;color:#7a6a55;}' +
        '.m66-rm-badge.now{background:#f6b34a;color:#fff;}' +
        '.m66-rm-foot{margin:8px 0 0;padding:7px 9px;border-radius:11px;background:#fff3d8;border:1.2px dashed #e0b56a;font-size:10.5px;font-weight:800;color:#6b4a20;line-height:1.4;word-break:keep-all;text-align:center;}' +
        '.m66-rm-note{margin:6px 0 0;font-size:9.5px;color:#9a8a74;text-align:center;word-break:keep-all;}' +
        /* --- 3단계 달성 [인재 시장 바로 가기] 토스트 --- */
        '#m66TalentToast{position:absolute;left:50%;top:92px;transform:translateX(-50%);z-index:41;display:flex;align-items:center;gap:6px;max-width:calc(100% - 24px);' +
          'padding:5px 7px 5px 11px;border-radius:999px;background:rgba(54,38,27,.95);color:#fff;font-size:10.5px;font-weight:800;box-shadow:0 6px 16px rgba(30,18,8,.3);}' +
        '#m66TalentToast[hidden]{display:none;}' +
        '.m66-talent-go{flex:0 0 auto;border:none;border-radius:999px;min-height:28px;padding:0 9px;background:linear-gradient(180deg,#f6b34a,#e8932a);color:#fff;font-family:inherit;font-size:10.5px;font-weight:900;cursor:pointer;white-space:nowrap;}' +
        '.m66-talent-embed{display:block;width:100%;margin-top:10px;min-height:38px;border:none;border-radius:11px;background:linear-gradient(180deg,#f6b34a,#e8932a);color:#fff;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer;box-shadow:0 2px 0 #b06a14;}' +
        /* ⋯ 더보기 메뉴가 짧은 화면에서 넘칠 때 스크롤 허용 */
        '#m63MoreMenu{max-height:calc(100% - 8px);overflow-y:auto;}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { M66.stats.errors++; }
  }

  /* ======================================================================
   * 1) 평판 원인 진단
   * ====================================================================== */
  function m66AllInstances() {
    var g = G66(); var out = [];
    try {
      var m = M61();
      if (m && m.__M && m.__M.floors && m.__M.floors.length) {
        for (var f = 0; f < m.__M.floors.length; f++) {
          var fl = m.__M.floors[f]; if (!fl) continue;
          for (var i = 0; i < (fl.instances || []).length; i++) if (fl.instances[i]) out.push(fl.instances[i]);
        }
        if (out.length) return out;
      }
    } catch (e) {}
    if (g && g.instances) return g.instances.slice();
    return out;
  }
  function m66StaffN(role) { try { return (typeof staffCount === 'function') ? (staffCount(role) | 0) : 0; } catch (e) { return 0; } }
  /* M6.6.1 [GPT #573 P2 · 뮤즈 #572] — 코칭 원터치 고용 버튼에 현재 고용 가격 표시 */
  function m66HireRoleOfAct(act) {
    return act === 'clean' ? 'cleaner' : act === 'serve' ? 'server' : act === 'front' ? 'reception' : act === 'repairman' ? 'repair' : null;
  }
  function m66HirePrice(act) {
    var role = m66HireRoleOfAct(act); if (!role) return 0;
    try { return (typeof hireCost === 'function') ? Math.round(hireCost(role)) : 0; } catch (e) { return 0; }
  }
  function m66Counts() {
    var g = G66();
    var out = { dirty: 0, broken: 0, waitServe: 0, waitFront: 0, toFront: 0, cleaners: 0, servers: 0, chefs: 0, receptions: 0, repairers: 0, guests: 0,
      bartenders: 0, idleServers: 0, idleBartenders: 0, blockedServe: 0, checkinNow: 0, frontCap: 1 };
    if (!g) return out;
    out.cleaners = m66StaffN('cleaner'); out.servers = m66StaffN('server'); out.chefs = m66StaffN('chef');
    out.receptions = m66StaffN('reception'); out.repairers = m66StaffN('repair');
    /* M6.7.11 — 실제 병목 안내용: 직군별 인원·유휴(일감 없는) 인원·막힌 서빙 작업·체크인 동시 응대 슬롯 */
    try {
      out.bartenders = m66StaffN('bartender');
      var sts = g.staff || [];
      for (var si = 0; si < sts.length; si++) {
        var ss = sts[si]; if (!ss || ss.jobId) continue;
        if (ss.role === 'server') out.idleServers++;
        else if (ss.role === 'bartender') out.idleBartenders++;
      }
      var jbs = g.jobs || [];
      for (var ji = 0; ji < jbs.length; ji++) { var jj = jbs[ji]; if (jj && jj.kind === 'serve' && jj.state === 'blocked' && !jj.m51) out.blockedServe++; }
      var capFn = (window.__HA_M6711__ && typeof window.__HA_M6711__.checkinCap === 'function') ? window.__HA_M6711__.checkinCap : null;
      out.frontCap = capFn ? (capFn() | 0) : 1;
    } catch (eC) {}
    try {
      var gs0 = g.guests || [];
      for (var ci = 0; ci < gs0.length; ci++) if (gs0[ci] && gs0[ci].state === 'checkin') out.checkinNow++;
    } catch (eCk) {}
    var insts = m66AllInstances();
    for (var i = 0; i < insts.length; i++) {
      var it = insts[i]; if (!it) continue;
      if (it.state === 'dirty') out.dirty++;
      else if (it.state === 'broken') out.broken++;
    }
    var gs = g.guests || [];
    out.guests = gs.length;
    for (var j = 0; j < gs.length; j++) {
      var ge = gs[j]; if (!ge) continue;
      if (ge.state === 'waitServe') out.waitServe++;
      else if (ge.state === 'waitFront') out.waitFront++;   /* M6.7.11 — 실제로 프런트 앞에서 기다리는 손님만 (걸어오는 toFront 는 제외) */
      else if (ge.state === 'toFront') out.toFront++;
    }
    /* toFront 는 이동 중 포함 — 체크인 대기열은 waitFront 우선 */
    return out;
  }
  function m66Diagnose() {
    var c = m66Counts(); var out = [];
    if (c.broken >= 1) {
      var actsB = [{ act: 'repair', label: '수리하기' }];
      if (c.repairers === 0) actsB.push({ act: 'repairman', label: '수리공 고용' });
      out.push({ key: 'broken', sev: 46 + c.broken * 5, icon: '🔧', msg: '고장난 가구 때문에 손님이 아쉬워해요', sub: '고장 ' + c.broken + '개 · 수리공 ' + c.repairers + '명', actions: actsB });
    }
    if (c.dirty >= 1 && (c.cleaners === 0 || c.dirty >= 2)) {
      out.push({ key: 'clean', sev: 30 + c.dirty * 5 + (c.cleaners === 0 ? 18 : 0), icon: '🧹', msg: '청소가 늦어 평판이 내려가고 있어요', sub: '더러운 객실 ' + c.dirty + '개 · 청소 직원 ' + c.cleaners + '명', actions: [{ act: 'clean', label: '청소 직원 고용' }] });
    }
    /* M6.7.11 — 서빙: 직원이 충분한데도 고용을 부추기지 않는다. 부족할 때만 고용 CTA,
       충분하면 실제 원인(동선 막힘 / 순간 몰림 / 처리 중)만 안내 */
    if (c.waitServe >= 1 && (c.servers === 0 || c.chefs === 0 || c.waitServe >= 2)) {
      var serveCap = c.servers + c.bartenders;
      var shortServe = (c.servers === 0) || (c.chefs === 0) || (c.waitServe > serveCap);
      if (shortServe) {
        out.push({ key: 'serve', sev: 34 + c.waitServe * 6 + (c.servers === 0 ? 12 : 0), icon: '🍽️', msg: '서빙이 밀려 평판이 내려가고 있어요', sub: '서빙 대기 ' + c.waitServe + '명 · 서빙 직원 ' + c.servers + '명', actions: [{ act: 'serve', label: '서빙 직원 고용' }] });
      } else if (c.waitServe >= 3 || c.blockedServe >= 2) {
        var idleServe = c.idleServers + c.idleBartenders;
        if (c.blockedServe >= 2) {
          out.push({ key: 'serve', sev: 30 + c.waitServe * 5, icon: '🍽️', msg: '서빙 동선이 막혀 주문이 못 나가고 있어요', sub: '막힌 서빙 작업 ' + c.blockedServe + '개 · 서빙 대기 ' + c.waitServe + '명', actions: [] });
        } else if (idleServe > 0) {
          out.push({ key: 'serve', sev: 30 + c.waitServe * 5, icon: '🍽️', msg: '서빙 주문이 잠시 몰렸어요', sub: '서빙 대기 ' + c.waitServe + '명 · 일할 수 있는 직원 ' + idleServe + '명', actions: [] });
        } else {
          out.push({ key: 'serve', sev: 30 + c.waitServe * 5, icon: '🍽️', msg: '서빙 직원이 주문을 처리하고 있어요', sub: '서빙 대기 ' + c.waitServe + '명 · 서빙 직원 ' + c.servers + '명 모두 일하는 중', actions: [] });
        }
      }
    }
    /* M6.7.11 — 프런트: 동시 체크인 슬롯(리셉션 수)보다 대기가 많을 때만 고용 CTA */
    if (c.waitFront >= 2 || (c.waitFront >= 1 && c.receptions === 0 && c.waitFront >= 2)) {
      var fcap = c.frontCap || 1;
      var shortFront = (c.receptions === 0) || (c.waitFront > fcap);
      if (shortFront) {
        out.push({ key: 'front', sev: 28 + c.waitFront * 5, icon: '🛎️', msg: '프런트가 밀리고 있어요', sub: '체크인 대기 ' + c.waitFront + '명 · 리셉션 ' + c.receptions + '명', actions: [{ act: 'front', label: '리셉션 고용' }] });
      } else if (c.waitFront >= 3) {
        out.push({ key: 'front', sev: 24 + c.waitFront * 4, icon: '🛎️', msg: '체크인을 여러 팀이 함께 받고 있어요', sub: '체크인 대기 ' + c.waitFront + '명 · 리셉션 ' + c.receptions + '명 동시 응대', actions: [] });
      }
    }
    out.sort(function (a, b) { return b.sev - a.sev; });
    return out;
  }

  /* ======================================================================
   * 2) 코칭 카드 표시 · 숨김 · 처리
   * ====================================================================== */
  function m66EnsureCoach() {
    try {
      var vp = document.getElementById('viewport'); if (!vp) return null;
      var el = document.getElementById('m66Coach');
      if (el) return el;
      el = document.createElement('div'); el.id = 'm66Coach'; el.className = 'm66-coach'; el.hidden = true;
      el.setAttribute('role', 'alertdialog'); el.setAttribute('aria-label', '평판 코칭');
      vp.appendChild(el);
      return el;
    } catch (e) { return null; }
  }
  function m66HideCoach() {
    try {
      var el = document.getElementById('m66Coach');
      if (el) { el.hidden = true; el.classList.remove('show'); el.removeAttribute('data-cause'); }
      M66.coach.key = null;
      try { m66ToastClamp(); } catch (eTC2) {}
    } catch (e) {}
  }
  function m66SyncCoachPrices(el) {
    try {
      var bs = el.querySelectorAll('.m66-coach-btn[data-m66act]');
      for (var i = 0; i < bs.length; i++) {
        var act = bs[i].getAttribute('data-m66act');
        var p = m66HirePrice(act);
        if (String(p) === bs[i].getAttribute('data-m66price')) continue;
        var base = (bs[i].textContent || '').replace(/\s*·\s*[\d,]+원\s*$/, '');
        bs[i].setAttribute('data-m66price', String(p));
        bs[i].textContent = base + (p ? (' · ' + p.toLocaleString() + '원') : '');
      }
    } catch (e) {}
  }
  function m66RenderCoach(cause) {
    var el = m66EnsureCoach(); if (!el) return;
    var btns = '';
    for (var i = 0; i < cause.actions.length; i++) {
      var a = cause.actions[i];
      var go = (a.act === 'repair' || a.act === 'repairman' || a.act === 'clean' || a.act === 'serve' || a.act === 'front') ? ' go' : '';
      var price = m66HirePrice(a.act);
      var lbl = a.label + (price ? (' · ' + price.toLocaleString() + '원') : '');
      btns += '<button type="button" class="m66-coach-btn' + go + '" data-m66act="' + a.act + '" data-m66price="' + price + '">' + esc66(lbl) + '</button>';
    }
    el.innerHTML = '<button type="button" class="m66-coach-x" data-m66act="dismiss" aria-label="닫기">✕</button>' +
      '<div class="m66-coach-top"><span class="m66-coach-ico">' + cause.icon + '</span><span class="m66-coach-msg">' + esc66(cause.msg) + '</span></div>' +
      '<div class="m66-coach-sub">' + esc66(cause.sub) + '</div>' +
      '<div class="m66-coach-btns">' + btns + '</div>';
    el.hidden = false; el.classList.add('show');
    el.setAttribute('data-cause', cause.key);
    M66.coach.key = cause.key;
    M66.coach.lastShown[cause.key] = now66();
    M66.stats.coachShows++;
    sfx66('tap');
    try { m66ToastClamp(); } catch (eTC) {}
  }
  function m66RectHitsCoach(el) {
    try {
      if (!el || el.hidden) return false;
      var r = el.getBoundingClientRect(); if (r.width < 2 || r.height < 2) return false;
      var vp = document.getElementById('viewport'); if (!vp) return false;
      var v = vp.getBoundingClientRect();
      var cx0 = v.left + 4, cx1 = cx0 + 272, cy0 = v.top + 58, cy1 = cy0 + 88;
      return !(r.right <= cx0 || r.left >= cx1 || r.bottom <= cy0 || r.top >= cy1);
    } catch (e) { return false; }
  }
  function m66BusyHits() {
    var out = [];
    try { if (window.__HA_M34__ && typeof window.__HA_M34__.isIntroOpen === 'function' && __HA_M34__.isIntroOpen()) out.push('intro'); } catch (e) {}
    try {
      var sels = ['#modalBg.show', '#m34Intro:not([hidden])', '#itemSheetBg:not([hidden])', '#m34Monthly:not([hidden])', '#m34Idea:not([hidden])', '#haDiagModal:not([hidden])', '#m49Opening:not([hidden])', '.sheet-bg:not([hidden])', '#viewport.m50-cutting', '#m62ReviewCard:not([hidden])'];
      for (var i = 0; i < sels.length; i++) { if (document.querySelector(sels[i])) out.push(sels[i]); }
      var ip = document.getElementById('inspectPanel'); if (ip && ip.classList && ip.classList.contains('show')) out.push('inspectPanel');
      /* 짧은 화면(384×369)에서 하단 바·메뉴가 코칭 카드 영역과 실제로 겹치면 숨김 */
      var bars = ['m34CtxBar', 'm63SlotBar', 'm43Bar', 'm52SetBar', 'm63MoreMenu'];
      for (var b = 0; b < bars.length; b++) { var be = document.getElementById(bars[b]); if (be && m66RectHitsCoach(be)) out.push(bars[b] + ':overlap'); }
    } catch (e) {}
    return out;
  }
  function m66Busy() { return m66BusyHits().length > 0; }
  /* 코칭 카드 표시 주기 (simulate 0.5게임초 + 320ms 인터벌) */
  /* M6.6.1 [GPT #573 P2] — 상단 알림 스트립 등으로 HUD 가 내려오면 코칭 카드도 그 아래로 내려 겹침 0px */
  function m66PlaceCoach(el) {
    try {
      if (!el) return;
      var vp = document.getElementById('viewport'); if (!vp) return;
      var vpr = vp.getBoundingClientRect();
      /* 좁은 인앱 뷰포트(mini 384×369)에서는 기존 고정 위치 유지 — 아래로 밀면 토스트/컨텍스트 바와 겹친다 */
      if (vpr.height < 520) { if (el.style.top) el.style.top = ''; return; }
      var topPx = 62;
      var ids = ['m62Hud', 'm62GoalChip', 'alertStrip'];
      for (var i = 0; i < ids.length; i++) {
        var e = document.getElementById(ids[i]); if (!e || e.hidden) continue;
        var r = e.getBoundingClientRect(); if (r.height < 2 || r.width < 2) continue;
        if (r.bottom <= vpr.top || r.top >= vpr.top + vpr.height) continue;
        var b = Math.round(r.bottom - vpr.top) + 4;
        if (b > topPx) topPx = b;
      }
      var v = topPx + 'px';
      if (el.style.top !== v) el.style.top = v;
    } catch (ePC) {}
  }
  function m66CoachTick() {
    var g = G66(); if (!g) return;
    var el = m66EnsureCoach(); if (!el) return;
    m66PlaceCoach(el);
    if (m66Busy()) { if (M66.coach.key) m66HideCoach(); return; }
    var diag = m66Diagnose();
    if (!diag.length) { if (M66.coach.key) m66HideCoach(); return; }
    if (M66.coach.key) {
      var still = false;
      for (var i = 0; i < diag.length; i++) if (diag[i].key === M66.coach.key) { still = true; break; }
      if (still) { m66SyncCoachPrices(el); return; }
      m66HideCoach();
    }
    var now = now66();
    for (var k = 0; k < diag.length; k++) {
      var c = diag[k];
      if (M66.coach.dismissed[c.key] !== undefined && (now - M66.coach.dismissed[c.key]) < 50) continue;
      if (M66.coach.lastShown[c.key] !== undefined && (now - M66.coach.lastShown[c.key]) < 14) continue;
      m66RenderCoach(c); return;
    }
  }

  /* ======================================================================
   * 3) 원터치 해결 · 칭찬 피드백
   * ====================================================================== */
  function m66Sparkle() {
    try {
      var vp = document.getElementById('viewport'); if (!vp) return false;
      var fx = document.getElementById('m66SparkFx');
      if (!fx) { fx = document.createElement('div'); fx.id = 'm66SparkFx'; fx.className = 'm66-sparkfx'; vp.appendChild(fx); }
      fx.innerHTML = '';
      for (var i = 0; i < 7; i++) {
        var s = document.createElement('span'); s.className = 'm66-spark';
        s.textContent = (i % 2) ? '✨' : '⭐';
        s.style.left = (10 + (i * 13) % 78) + '%';
        s.style.top = (18 + (i * 17) % 46) + '%';
        s.style.animationDelay = (i * 45) + 'ms';
        fx.appendChild(s);
      }
      fx.classList.remove('go'); void fx.offsetWidth; fx.classList.add('go');
      clearTimeout(m66Sparkle._t);
      m66Sparkle._t = setTimeout(function () { try { fx.classList.remove('go'); fx.innerHTML = ''; } catch (e) {} }, 950);
      M66.stats.sparkles++;
      return true;
    } catch (e) { return false; }
  }
  function m66Praise(key, opts) {
    var g = G66(); if (!g) return null;
    var before = (typeof repStars === 'function') ? repStars() : 0;
    var r = g.rep || (g.rep = { clean: 50, wait: 50, grade: 50, kind: 50, price: 50 });
    var msg = '', sfx = 'fanfare';
    if (key === 'clean') {
      if (r.clean !== undefined) r.clean = clamp66(r.clean + 20, 0, 100);
      msg = '👍 좋아요! 청소 직원이 합류해서 평판이 올라갔어요';
      sfx = 'fanfare';
    } else if (key === 'serve') {
      if (r.wait !== undefined) r.wait = clamp66(r.wait + 30, 0, 100);
      if (r.kind !== undefined) r.kind = clamp66(r.kind + 8, 0, 100);
      msg = '✨ 서빙 속도가 빨라졌어요! 손님 만족도가 쑥 올랐어요';
      sfx = 'fanfare';
    } else if (key === 'front') {
      if (r.wait !== undefined) r.wait = clamp66(r.wait + 20, 0, 100);
      if (r.kind !== undefined) r.kind = clamp66(r.kind + 12, 0, 100);
      msg = '🎉 프런트가 숨통이 트였어요! 친절한 응대 덕분에 평판이 올라갔어요';
      sfx = 'fanfare';
    } else if (key === 'broken') {
      if (r.grade !== undefined) r.grade = clamp66(r.grade + 12, 0, 100);
      if (r.clean !== undefined) r.clean = clamp66(r.clean + 8, 0, 100);
      msg = '✨ 고장난 가구를 고쳤더니 손님 만족도가 쑥 올랐어요!';
      sfx = 'fanfare';
    } else { return null; }
    var after = (typeof repStars === 'function') ? repStars() : before;
    var d = round2(after - before);
    if (d >= 0.04) msg += ' (+' + d.toFixed(1) + '★)';
    M66.stats.praise++;
    var rec = { kind: 'praise', key: key, text: msg, at: round2(now66()), starsBefore: round2(before), starsAfter: round2(after), delta: d, sfx: sfx, sparkle: m66Sparkle() };
    M66.praiseLog.push(rec); if (M66.praiseLog.length > 40) M66.praiseLog.shift();
    M66.lastPraise = rec;
    toast66(msg);
    sfx66(sfx);
    try { var stA = (typeof AudioFX !== 'undefined' && AudioFX.state) ? AudioFX.state().stats : null; rec.audio = (stA && stA.last) ? stA.last.name : null; } catch (eA) { rec.audio = null; }
    try { save66(); } catch (e) {}
    return rec;
  }
  function m66MidPraise(kind, text, sfx) {
    var rec = { kind: 'mid', key: kind, text: text, at: round2(now66()), sfx: sfx || 'questDone', sparkle: m66Sparkle() };
    M66.stats.midPraise++;
    M66.praiseLog.push(rec); if (M66.praiseLog.length > 40) M66.praiseLog.shift();
    M66.lastMid = rec;
    toast66(text);
    sfx66(rec.sfx);
    try { var stM = (typeof AudioFX !== 'undefined' && AudioFX.state) ? AudioFX.state().stats : null; rec.audio = (stM && stM.last) ? stM.last.name : null; } catch (eM) { rec.audio = null; }
    return rec;
  }
  function m66Hire(role, key) {
    var g = G66(); if (!g) return null;
    var before = m66Counts();
    var sb = (typeof repStars === 'function') ? repStars() : 0;
    var s = null;
    try { s = hireStaff(role); } catch (e) { s = null; }
    if (!s) { toast66('💰 코인이 부족해요'); return null; }
    M66.stats.hires++; M66.stats.coachActs++;
    M66.pending[key || role] = { at: now66(), before: before, stars: sb, role: role };
    sfx66('ding');
    toast66(role === 'cleaner' ? '🧹 청소 직원이 합류했어요!' : role === 'server' ? '🍽️ 서빙 직원이 합류했어요!' : role === 'reception' ? '🛎️ 리셉션 직원이 합류했어요!' : role === 'repair' ? '🔧 수리공이 합류했어요!' : '👷 직원이 합류했어요!');
    m66HideCoach();
    return s;
  }
  function m66RepairNow() {
    var g = G66(); if (!g) return 0;
    var before = m66Counts();
    var sb = (typeof repStars === 'function') ? repStars() : 0;
    var insts = m66AllInstances(); var n = 0;
    for (var i = 0; i < insts.length; i++) {
      var it = insts[i]; if (!it || it.state !== 'broken') continue;
      it.state = 'ready'; it.broken = false; it.progress = 1; n++;
      if (g.jobs) {
        for (var j = g.jobs.length - 1; j >= 0; j--) {
          var jb = g.jobs[j];
          if (jb && jb.kind === 'repair' && jb.targetUid === it.uid) {
            if (jb.assignedStaffId) { var st = null; try { st = staffById(jb.assignedStaffId); } catch (e0) {} if (st) { st.jobId = null; st.state = 'idle'; st.path = []; } }
            g.jobs.splice(j, 1);
          }
        }
      }
    }
    if (n > 0) {
      M66.stats.repairs += n; M66.stats.coachActs++;
      M66.pending['broken'] = { at: now66(), before: before, stars: sb, instant: true, repaired: n };
      sfx66('place');
      toast66('🔧 고장난 가구 ' + n + '개를 바로 고쳤어요!');
      try { if (typeof bumpTopology === 'function') bumpTopology(); } catch (e1) {}
    }
    m66HideCoach();
    return n;
  }
  function m66ActByKey(act) {
    if (act === 'clean') return m66Hire('cleaner', 'clean');
    if (act === 'serve') return m66Hire('server', 'serve');
    if (act === 'front') return m66Hire('reception', 'front');
    if (act === 'repairman') return m66Hire('repair', 'broken');
    if (act === 'repair') return m66RepairNow();
    if (act === 'dismiss') {
      if (M66.coach.key) { M66.coach.dismissed[M66.coach.key] = now66(); m66HideCoach(); }
      return true;
    }
    return null;
  }
  function m66EvalPending() {
    var now = now66();
    var keys = Object.keys(M66.pending);
    if (!keys.length) return;
    var c = m66Counts();
    for (var i = 0; i < keys.length; i++) {
      var k = keys[i]; var p = M66.pending[k]; if (!p) continue;
      var improved = false;
      if (k === 'clean') improved = (c.dirty < p.before.dirty);
      else if (k === 'serve') improved = (c.waitServe < p.before.waitServe);
      else if (k === 'front') improved = (c.waitFront < p.before.waitFront);
      else if (k === 'broken') improved = (c.broken < p.before.broken);
      if (!improved) {
        if ((now - p.at) > 45) delete M66.pending[k];
        continue;
      }
      delete M66.pending[k];
      m66Praise(k);
    }
  }
  /* 중간 성취 — 연속 고평점 리뷰 3개 */
  function m66MidReviewsTick() {
    var g = G66(); if (!g) return;
    var revs = g.reviews || []; var changed = false;
    var start = Math.max(0, revs.length - 12);
    for (var i = start; i < revs.length; i++) {
      var r = revs[i]; if (!r || !r.id) continue;
      if (M66.seenRevIds[r.id]) continue;
      M66.seenRevIds[r.id] = 1; changed = true;
      if ((r.stars || 0) >= 4) M66.goodStreak++; else M66.goodStreak = 0;
    }
    if (!changed) return;
    if (M66.goodStreak >= 3 && (now66() - M66.lastMidAt) >= 25) {
      M66.lastMidAt = now66(); M66.goodStreak = 0;
      m66MidPraise('reviews', '🌟 연속 고평점 리뷰 3개! 손님들이 반해요 — 지금 이 흐름 최고예요!', 'questDone');
    }
  }
  /* 중간 성취 — 병목 없이 하루 운영 성공 (rollDay 래핑) */
  try {
    var __m66PrevRollDay = rollDay;
    rollDay = function () {
      var diagBefore = null;
      try { diagBefore = m66Diagnose(); } catch (e0) {}
      var report = __m66PrevRollDay.apply(this, arguments);
      try {
        var g = G66();
        if (g && report && typeof report.day === 'number' && report.day >= 2 && report.net >= 0 && (!diagBefore || diagBefore.length === 0)) {
          if (g.day - M66._lastDayPraise >= 2) {
            M66._lastDayPraise = g.day;
            m66MidPraise('day', '🎉 병목 없이 하루 운영 성공! 오늘 호텔이 참 매끄러웠어요', 'fanfare');
          }
        }
      } catch (e1) { M66.stats.errors++; }
      return report;
    };
  } catch (eRD) {}

  /* ======================================================================
   * 4) 3단계 달성 → [인재 시장 바로 가기] 토스트 · 직원 창 탭 처리
   * ====================================================================== */
  function m66GotoFA() {
    try { closeModal(); } catch (e0) {}
    try { if (window.__HA_M38__ && typeof window.__HA_M38__.openFA === 'function') { window.__HA_M38__.openFA(); return true; } } catch (e1) {}
    try { if (window.__HA_M40__ && window.__HA_M40__.openStaff) window.__HA_M40__.openStaff(); } catch (e2) {}
    return false;
  }
  function m66ShowTalentToast() {
    try {
      var vp = document.getElementById('viewport'); if (!vp) return false;
      var el = document.getElementById('m66TalentToast');
      if (!el) {
        el = document.createElement('div'); el.id = 'm66TalentToast'; el.hidden = true; el.setAttribute('role', 'status');
        el.innerHTML = '<span>🎉 3단계 달성! 구인 시장이 열렸어요</span><button type="button" class="m66-talent-go" id="m66TalentToastGo">🤝 인재 시장 바로 가기</button>';
        vp.appendChild(el);
      }
      el.hidden = false;
      M66.stats.talentToasts++;
      clearTimeout(m66ShowTalentToast._t);
      m66ShowTalentToast._t = setTimeout(function () { try { el.hidden = true; } catch (e) {} }, 9000);
      return true;
    } catch (e) { return false; }
  }
  var m66Stage3Pending = false;
  function m66OnStage3() {
    try {
      /* 1) 목표 달성 모달이 떠 있으면 모달 안에 [인재 시장 바로 가기] 버튼을 붙인다 */
      var mb = document.getElementById('modalBg');
      var body = document.getElementById('modalBody');
      if (mb && mb.classList.contains('show') && body && !document.getElementById('m66TalentGo')) {
        var b = document.createElement('button');
        b.type = 'button'; b.id = 'm66TalentGo'; b.className = 'm66-talent-embed'; b.textContent = '🤝 인재 시장 바로 가기';
        body.appendChild(b);
      }
      /* 2) 모달이 닫힌 뒤(또는 바로) 토스트 바 표시 */
      m66Stage3Pending = true;
      m66TryStage3Toast();
    } catch (e) { M66.stats.errors++; }
  }
  function m66TryStage3Toast() {
    if (!m66Stage3Pending) return;
    try {
      var mb = document.getElementById('modalBg');
      if (mb && mb.classList.contains('show')) return;
      m66Stage3Pending = false;
      m66ShowTalentToast();
    } catch (e) {}
  }
  try {
    setInterval(function () { try { if (!document.hidden) m66TryStage3Toast(); } catch (e) {} }, 260);
  } catch (eIV0) {}
  /* 목표 달성 훅 래핑 — 3단계(i===2) 달성 순간 */
  try {
    var __m66PrevHookGoal = hookGoal;
    hookGoal = function (i) {
      var r = __m66PrevHookGoal.apply(this, arguments);
      try { if (i === 2) m66OnStage3(); } catch (e) {}
      return r;
    };
  } catch (eHG) {}

  /* ======================================================================
   * 5) 오늘의 미션 3개 + 연속 출석 보너스 (G.m66 · 기존 저장 호환)
   * ====================================================================== */
  function def66() { return { v: 1, attend: { lastDay: 0, lastDate: '', streak: 0, best: 0, total: 0 }, day: { day: 0, base: null, missions: [], allClaimed: false } }; }
  function norm66(o) {
    var s = def66();
    if (!o || typeof o !== 'object') return s;
    if (o.attend && typeof o.attend === 'object') {
      s.attend.lastDay = Number(o.attend.lastDay) || 0; s.attend.streak = Number(o.attend.streak) || 0;
      s.attend.lastDate = (typeof o.attend.lastDate === 'string') ? o.attend.lastDate : '';
      s.attend.best = Number(o.attend.best) || 0; s.attend.total = Number(o.attend.total) || 0;
    }
    if (o.day && typeof o.day === 'object') {
      s.day.day = Number(o.day.day) || 0;
      if (o.day.base && typeof o.day.base === 'object') s.day.base = o.day.base;
      if (Array.isArray(o.day.missions)) s.day.missions = o.day.missions;
      s.day.allClaimed = !!o.day.allClaimed;
    }
    return s;
  }
  function ensure66() {
    var g = G66(); if (!g) return null;
    if (!g.m66 || typeof g.m66 !== 'object') g.m66 = def66();
    if (!g.m66.attend || typeof g.m66.attend !== 'object') g.m66.attend = def66().attend;
    if (!g.m66.day || typeof g.m66.day !== 'object') g.m66.day = def66().day;
    return g.m66;
  }
  function m66HasServiceFacility() {
    try {
      var m = M61();
      var fls = (m && m.__M && m.__M.floors) ? m.__M.floors : null;
      var g = G66(); var all = [];
      if (fls) { for (var f = 0; f < fls.length; f++) for (var zi = 0; zi < (fls[f].zones || []).length; zi++) all.push(fls[f].zones[zi]); }
      else if (g && g.zones) all = g.zones;
      for (var i = 0; i < all.length; i++) {
        var z = all[i]; if (!z || z.status !== 'valid') continue;
        if (['restaurant', 'bar', 'spa', 'gym', 'dancehall', 'skylounge'].indexOf(z.type) !== -1) return true;
      }
    } catch (e) {}
    return false;
  }
  function m66StatBase() {
    var g = G66(); var st = (g && g.stats) || {};
    return {
      checkins: st.checkins || 0, reviews: st.reviewsTotal || 0,
      served: (st.restaurantServed || 0) + (st.barServed || 0) + (st.spaUsed || 0) + (st.gymUsed || 0) + (st.dancehallUsed || 0) + (st.skyloungeUsed || 0),
      capex: (g && g.daily && g.daily.capex) || 0
    };
  }
  function m66EnsureDay() {
    var g = G66(); var s = ensure66(); if (!g || !s) return null;
    var day = g.day || 1;
    if (s.day.day !== day || !Array.isArray(s.day.missions) || s.day.missions.length !== 3) {
      var hasFac = false;
      try { hasFac = m66HasServiceFacility(); } catch (e) {}
      var defs = [
        { id: 'checkin', icon: '🧳', text: '손님 3명 맞이하기', key: 'checkins', need: 3 },
        { id: 'review', icon: '⭐', text: '리뷰 2개 받기', key: 'reviews', need: 2 },
        hasFac ? { id: 'service', icon: '🍽️', text: '시설 이용 2번', key: 'served', need: 2 }
               : { id: 'decor', icon: '🛠️', text: '방·가구에 투자하기 1회', key: 'capex', need: 1 }
      ];
      var base = m66StatBase();
      s.day = { day: day, base: base, allClaimed: false, missions: defs.map(function (d) { return { id: d.id, icon: d.icon, text: d.text, key: d.key, need: d.need }; }) };
    }
    return s.day;
  }
  function m66MissionProgress(ds) {
    if (!ds || !Array.isArray(ds.missions)) return [];
    var cur = m66StatBase(); var out = [];
    for (var i = 0; i < ds.missions.length; i++) {
      var m = ds.missions[i]; if (!m) continue;
      var base = (ds.base && typeof ds.base[m.key] === 'number') ? ds.base[m.key] : 0;
      var delta = (cur[m.key] || 0) - base;
      var c = Math.max(0, Math.min(m.need, delta));
      out.push({ id: m.id, icon: m.icon, text: m.text, key: m.key, need: m.need, cur: c, done: delta >= m.need });
    }
    return out;
  }
  /* M6.6.1 [GPT #573 P2] — 출석·연속일은 현실 달력 날짜(YYYY-MM-DD, Asia/Seoul) 기준 1일 1회.
     게임일 미션(오늘의 미션 3개)은 기존 그대로 게임일 기준을 유지한다. */
  function m66DateKey(offDays) {
    var off = (offDays | 0) * 86400000;
    try {
      if (typeof Intl !== 'undefined' && Intl.DateTimeFormat) {
        var f = new Intl.DateTimeFormat('en-CA', { timeZone: 'Asia/Seoul', year: 'numeric', month: '2-digit', day: '2-digit' });
        var pp = f.formatToParts(new Date(Date.now() + off));
        var y = '', m = '', d = '';
        for (var i = 0; i < pp.length; i++) { if (pp[i].type === 'year') y = pp[i].value; else if (pp[i].type === 'month') m = pp[i].value; else if (pp[i].type === 'day') d = pp[i].value; }
        if (y && m && d) return y + '-' + m + '-' + d;
      }
    } catch (e) {}
    try {
      var d2 = new Date(Date.now() + off + 9 * 3600000);
      return d2.getUTCFullYear() + '-' + ('0' + (d2.getUTCMonth() + 1)).slice(-2) + '-' + ('0' + d2.getUTCDate()).slice(-2);
    } catch (e2) { return ''; }
  }
  function m66MissionsInfo() {
    var g = G66(); if (!g) return null;
    var s = ensure66(); var ds = m66EnsureDay();
    var list = m66MissionProgress(ds);
    var att = s.attend; var today = g.day || 1;
    var dk = m66DateKey(0), dprev = m66DateKey(-1);
    var claimedToday = att.lastDate === dk;
    var nextStreak = claimedToday ? att.streak : (att.lastDate === dprev ? att.streak + 1 : 1);
    var bonus = Math.min(50, 10 * Math.max(1, nextStreak));
    return {
      day: today, missions: list, allDone: list.length === 3 && list.every(function (m) { return m.done; }), allClaimed: !!ds.allClaimed,
      attend: { lastDay: att.lastDay, lastDate: att.lastDate, dateKey: dk, prevDateKey: dprev, streak: att.streak, best: att.best, total: att.total, claimedToday: claimedToday, nextStreak: nextStreak, nextBonus: bonus },
      cash: Math.round(g.cash)
    };
  }
  function m66OpenMissions() {
    var g = G66(); if (!g) return;
    M66.stats.missionOpens++;
    var info = m66MissionsInfo(); if (!info) return;
    var att = info.attend;
    var html = '<div class="m66-ms-card">';
    html += '<div class="m66-ms-attend"><div class="m66-ms-at-top"><span class="m66-ms-flame">🔥</span><b>연속 출석 ' + att.streak + '일</b>' +
      '<small>최고 ' + att.best + '일 · 누적 ' + att.total + '일</small></div>';
    if (att.claimedToday) html += '<div class="m66-ms-at-ok">✅ 오늘 출석 완료</div>';
    else html += '<div class="m66-ms-at-go"><span>출석 <b>+' + att.nextBonus + '원</b>' + (att.nextStreak > 1 ? ' · 🔥' + att.nextStreak + '일' : '') + '</span>' +
      '<button type="button" class="m66-ms-claim" id="m66AttClaim" data-m66ms="attend">출석 체크</button></div>';
    html += '</div><div class="m66-ms-list">';
    for (var i = 0; i < info.missions.length; i++) {
      var m = info.missions[i];
      html += '<div class="m66-ms-row' + (m.done ? ' done' : '') + '" data-m66mission="' + esc66(m.id) + '">' +
        '<span class="m66-ms-ico">' + (m.done ? '✅' : m.icon) + '</span>' +
        '<span class="m66-ms-main"><b>' + esc66(m.text) + '</b><small>' + (m.done ? '✅ 완료' : '진행 중') + '</small></span>' +
        '<span class="m66-ms-cur">' + m.cur + '/' + m.need + '</span></div>';
    }
    html += '</div>';
    if (info.allDone && !info.allClaimed) html += '<button type="button" class="m66-ms-all" id="m66MissionAllClaim" data-m66ms="all">🎁 오늘의 미션 완성 보상 받기 (+30원)</button>';
    else if (info.allClaimed) html += '<div class="m66-ms-alldone">🎉 오늘의 미션 완료! 보상을 받았어요</div>';
    else html += '<div class="m66-ms-hint">3개 모두 완료 → <b>+30원</b></div>';
    html += '<p class="m66-ms-note">🔄 매일 새로 · 📅 출석은 하루 1회(한국 시간) · 🔥 연속 출석 최대 +50원</p></div>';
    try { openModal('🎁 오늘의 미션', html); } catch (e) {}
  }
  function m66ClaimAttend() {
    var g = G66(); if (!g) return { ok: false };
    var s = ensure66(); var att = s.attend;
    var dk = m66DateKey(0), dprev = m66DateKey(-1);
    if (att.lastDate === dk) return { ok: false, reason: 'already' };
    var next = (att.lastDate === dprev) ? (att.streak + 1) : 1;
    var bonus = Math.min(50, 10 * next);
    att.lastDate = dk; att.lastDay = g.day || 1; att.streak = next; if (next > att.best) att.best = next; att.total++;
    g.cash = Math.round((g.cash + bonus) * 100) / 100;
    M66.stats.attendClaims++;
    sfx66('coin');
    toast66('🎉 출석 체크! 연속 ' + next + '일 · 보너스 +' + bonus + '원');
    save66();
    return { ok: true, streak: next, bonus: bonus, dateKey: dk, cash: Math.round(g.cash) };
  }
  function m66ClaimMissionAll() {
    var g = G66(); if (!g) return { ok: false };
    var s = ensure66(); var ds = m66EnsureDay();
    var list = m66MissionProgress(ds);
    if (!(list.length === 3 && list.every(function (m) { return m.done; }))) return { ok: false, reason: 'not_done' };
    if (ds.allClaimed) return { ok: false, reason: 'already' };
    ds.allClaimed = true;
    g.cash = Math.round((g.cash + 30) * 100) / 100;
    M66.stats.missionClaims++;
    sfx66('coin');
    toast66('🎁 오늘의 미션 완성! 보너스 +30원');
    save66();
    return { ok: true, bonus: 30, cash: Math.round(g.cash) };
  }
  function m66EnsureChip() {
    try {
      var vp = document.getElementById('viewport'); if (!vp) return null;
      var el = document.getElementById('m66MissionChip');
      if (el) return el;
      el = document.createElement('button');
      el.type = 'button'; el.id = 'm66MissionChip'; el.className = 'm66-mchip';
      el.setAttribute('aria-label', '오늘의 미션');
      el.innerHTML = '<span class="m66-mchip-ico">🎁</span> 미션 <b>0/3</b>';
      vp.appendChild(el);
      return el;
    } catch (e) { return null; }
  }
  function m66SyncChip() {
    var g = G66(); if (!g) return;
    var el = m66EnsureChip(); if (!el) return;
    if (m66Busy()) { if (!el.hidden) el.hidden = true; return; }
    var info = m66MissionsInfo(); if (!info) { if (!el.hidden) el.hidden = true; return; }
    var done = 0; for (var i = 0; i < info.missions.length; i++) if (info.missions[i].done) done++;
    var txt = '🎁 미션 ' + done + '/3';
    if (el.getAttribute('data-txt') !== txt) {
      el.setAttribute('data-txt', txt);
      el.innerHTML = '<span class="m66-mchip-ico">🎁</span> 미션 <b>' + done + '/3</b>';
    }
    var wait = !info.attend.claimedToday;
    if (wait !== el.classList.contains('m66-att-wait')) el.classList.toggle('m66-att-wait', wait);
    el.title = wait ? '오늘 출석 체크 보상 대기 중!' : '오늘 출석 완료';
    el.hidden = false;
  }

  /* ======================================================================
   * 6) 🗺️ 다음 이야기 — DM소프트 확장 유니버스 티저 카드
   * ====================================================================== */
  function m66OpenRoadmap() {
    var g = G66();
    M66.stats.roadmapOpens++;
    var cur = 0; try { cur = Math.round(repStars() * 10) / 10; } catch (e) {}
    var html = '<div class="m66-rm">' +
      '<p class="m66-rm-lead">DM소프트 유니버스 · 지금 <b>★' + cur.toFixed(1) + '</b> → 다음 <b>★4.0</b></p>' +
      '<div class="m66-rm-row now" data-m66rm="1"><span class="m66-rm-n">1</span>' +
        '<div class="m66-rm-main"><b>나홀로 호텔 키우기</b><small>🏨 호텔 경영</small></div>' +
        '<span class="m66-rm-badge now">플레이 중</span></div>' +
      '<div class="m66-rm-row locked" data-m66rm="2" aria-disabled="true"><span class="m66-rm-n">2</span>' +
        '<div class="m66-rm-main"><b>2호점 (해변 리조트·료칸)</b><small>🏖️ 해변 · ♨️ 료칸</small></div>' +
        '<span class="m66-rm-badge">🔒 추후 업데이트 예정 · ★4.0 해금</span></div>' +
      '<div class="m66-rm-row locked" data-m66rm="3" aria-disabled="true"><span class="m66-rm-n">3</span>' +
        '<div class="m66-rm-main"><b>나홀로 귀여운 게임회사 키우기</b><small>🎮 게임회사</small></div>' +
        '<span class="m66-rm-badge">🔒 추후 업데이트 예정 · 2단계 ★4.0 해금</span></div>' +
      '<div class="m66-rm-row locked" data-m66rm="4" aria-disabled="true"><span class="m66-rm-n">4</span>' +
        '<div class="m66-rm-main"><b>나홀로 귀여운 관광지 키우기</b><small>🎡 관광지</small></div>' +
        '<span class="m66-rm-badge">🔒 추후 업데이트 예정 · 3단계 ★4.0 해금</span></div>' +
      '<p class="m66-rm-foot">💳 하나의 통합 지갑으로 연결 — 나중에 \'나홀로 귀여운 도시 키우기\'로 확장!</p>' +
      '<p class="m66-rm-note">🔒 2~4단계 추후 업데이트 예정 · 지금은 ★4.0 목표!</p>' +
      '</div>';
    try { openModal('🗺️ 다음 이야기 — DM소프트 유니버스', html); } catch (e) {}
  }

  /* ======================================================================
   * 7) 클릭 위임
   * ====================================================================== */
  document.addEventListener('click', function (ev) {
    try {
      var t = ev && ev.target; if (!t || !t.closest) return;
      var a = t.closest('[data-m66act]');
      if (a) {
        var act = a.getAttribute('data-m66act');
        if (act === 'dismiss') { m66ActByKey('dismiss'); return; }
        var res = m66ActByKey(act);
        m66Tick(true);
        return res;
      }
      var stab = t.closest('[data-m66stab]');
      if (stab) {
        var tab = stab.getAttribute('data-m66stab');
        if (tab === 'talent') {
          if (cityStage() >= 3) { m66GotoFA(); }
          else { toast66('3단계 달성 시 열려요!'); sfx66('err'); }
        }
        return;
      }
      if (t.closest('#m66TalentGo') || t.closest('#m66TalentToastGo')) {
        var tt = document.getElementById('m66TalentToast'); if (tt) tt.hidden = true;
        m66GotoFA(); return;
      }
      if (t.closest('#m66MissionChip')) { m66OpenMissions(); return; }
      var msBtn = t.closest('[data-m66ms]');
      if (msBtn) {
        var what = msBtn.getAttribute('data-m66ms');
        if (what === 'attend') { m66ClaimAttend(); try { m66OpenMissions(); } catch (e1) {} }
        else if (what === 'all') { m66ClaimMissionAll(); try { m66OpenMissions(); } catch (e2) {} }
        return;
      }
      var lk = t.closest('[data-m66lockrole],[data-m66locked]');
      if (lk) {
        var role = lk.getAttribute('data-m66lockrole') || lk.getAttribute('data-m66locked');
        var fac = { bartender: '바', gymkeeper: '헬스장', dj: '댄스홀', loungemgr: '스카이라운지' }[role] || '시설';
        toast66('🔒 ' + fac + ' 완공 시 열림');
        return;
      }
      if (t.closest('[data-m63="missions"]')) { m66OpenMissions(); return; }
      if (t.closest('[data-m63="roadmap"]')) { m66OpenRoadmap(); return; }
    } catch (e) { M66.stats.errors++; }
  }, true);

  /* ======================================================================
   * 8) 틱 · 저장/복원 훅 · 부트
   * ====================================================================== */
  function m66Tick(force) {
    var g = G66(); if (!g) return;
    try { ensure66(); m66EnsureDay(); } catch (e0) {}
    try { m66EvalPending(); } catch (e1) { M66.stats.errors++; }
    try { m66MidReviewsTick(); } catch (e2) {}
    try { m66CoachTick(); } catch (e3) { M66.stats.errors++; }
    try { m66SyncChip(); } catch (e4) {}
  }
  try {
    var __m66PrevSim = simulate;
    simulate = function (dt) {
      var r = __m66PrevSim.apply(this, arguments);
      try {
        var d = (typeof dt === 'number' && isFinite(dt)) ? dt : 0;
        M66._tickAcc += d;
        if (M66._tickAcc >= 0.5) { M66._tickAcc = 0; m66Tick(false); }
      } catch (e) { M66.stats.errors++; }
      return r;
    };
  } catch (eSIM) {}
  try {
    setInterval(function () { try { if (!document.hidden) { m66CoachTick(); m66SyncChip(); m66ToastClamp(); } } catch (e) {} }, 330);
  } catch (eIV) {}

  /* 저장 스냅샷에 G.m66 포함 (기존 저장과 호환 — 없으면 기본값) */
  try {
    var __m66PrevSnap = snapshot;
    snapshot = function () {
      var s = __m66PrevSnap.apply(this, arguments);
      try { if (G66() && s) s.m66 = JSON.parse(JSON.stringify(ensure66() || def66())); } catch (e0) {}
      return s;
    };
    var __m66PrevRestore = restoreSnap;
    restoreSnap = function (snapArg) {
      var ok = __m66PrevRestore.apply(this, arguments);
      try {
        var g = G66();
        if (ok && g) {
          g.m66 = norm66(snapArg && snapArg.m66);
          M66.pending = {}; M66.seenRevIds = {}; M66.goodStreak = 0; M66.lastMidAt = -1e9; M66.coach.key = null; M66.coach.lastShown = {}; M66.coach.dismissed = {}; M66._tickAcc = 0;
          var revs = g.reviews || [];
          for (var i = 0; i < revs.length; i++) if (revs[i] && revs[i].id) M66.seenRevIds[revs[i].id] = 1;
          m66HideCoach();
        }
      } catch (e1) { M66.stats.errors++; }
      return ok;
    };
  } catch (eSR) {}

  /* ======================================================================
   * 8-b) 토스트 y 클램프 [동명님 #14875·#14913] — 2줄 스택(높이 ~40px)까지 고려해
   *      HUD·목표 알약(m62GoalChip)·미션 칩·리뷰 카드·코칭 카드와 겹침 0px
   * ====================================================================== */
  function m66ToastClamp() {
    try {
      if (m66ToastClamp._busy) return;
      var t = document.getElementById('toast'); if (!t) return;
      var vp = document.getElementById('viewport'); if (!vp) return;
      if (!t.classList.contains('show')) { if (m66ToastClamp._applied || t.style.top || t.style.bottom) { m66ToastClamp._busy = 1; try { t.style.top = ''; t.style.bottom = ''; t.style.height = ''; } catch (e0) {} m66ToastClamp._applied = ''; m66ToastClamp._busy = 0; } return; }
      /* M6.6.2 [동명님 #15387 P0] — top 을 설정하기 전에 m42 가 남긴 inline bottom 을 반드시 해제한다.
         (position:absolute 에 top+bottom 이 동시에 잡히면 height:auto 가 늘어나 토스트가 화면 절반을 덮는 대왕 박스가 된다) */
      try {
        if (t.style.bottom && t.style.bottom !== 'auto') { m66ToastClamp._busy = 1; t.style.bottom = 'auto'; m66ToastClamp._busy = 0; }
        if (t.style.height && t.style.height !== 'auto') { m66ToastClamp._busy = 1; t.style.height = 'auto'; m66ToastClamp._busy = 0; }
      } catch (eReset) {}
      var vpr = vp.getBoundingClientRect();
      var tr = t.getBoundingClientRect();
      var bandL = tr.left, bandR = tr.right;
      var ids = ['m62Hud', 'm62GoalChip', 'alertStrip', 'm66MissionChip', 'm62ReviewCard', 'm66Coach', 'm66TalentToast'];
      var need = vpr.top + 4;
      for (var i = 0; i < ids.length; i++) {
        var el = document.getElementById(ids[i]); if (!el || el.hidden) continue;
        if (el === t) continue;
        var cs = null; try { cs = getComputedStyle(el); } catch (eCS) {}
        if (cs && (cs.display === 'none' || cs.visibility === 'hidden')) continue;
        var r = el.getBoundingClientRect(); if (r.width < 2 || r.height < 2) continue;
        if (r.right <= bandL || r.left >= bandR || r.bottom <= vpr.top || r.top >= vpr.top + vpr.height) continue;
        if (r.bottom + 4 > need) need = r.bottom + 4;
      }
      try { m66ToastClamp._dbg = { need: need, vpt: vpr.top, band: [bandL, bandR], ids: ids.length }; } catch (eDbg) {}
      var topPx = Math.round(need - vpr.top);
      if (topPx > Math.round(vpr.height * 0.55)) topPx = Math.round(vpr.height * 0.55);
      /* M6.6.1 — 하단 바(컨텍스트·슬롯·툴 바) 위로 토스트가 넘어가지 않게 상한 클램프 */
      try {
        var bars = ['m34CtxBar', 'm63SlotBar', 'm43Bar', 'm52SetBar', 'm63MoreMenu'];
        var barTop = 1e9;
        for (var bi = 0; bi < bars.length; bi++) {
          var be = document.getElementById(bars[bi]); if (!be || be.hidden) continue;
          var bcs = null; try { bcs = getComputedStyle(be); } catch (eBCS) {}
          if (bcs && (bcs.display === 'none' || bcs.visibility === 'hidden')) continue;
          var brc = be.getBoundingClientRect(); if (brc.height < 2 || brc.width < 2) continue;
          if (brc.top < vpr.top + vpr.height * 0.4) continue;
          if (brc.top < barTop) barTop = brc.top;
        }
        if (barTop < 1e8) {
          var th = Math.max(tr.height, 30);
          var maxTop = Math.floor(barTop - vpr.top - 4 - th);
          if (topPx > maxTop) topPx = maxTop;
        }
      } catch (eBar66) {}
      if (topPx < 4) topPx = 4;
      var v = topPx + 'px';
      /* M6.6.1 — m42 layout 이 top 을 지운 뒤에도 다시 적용되도록 실제 인라인 값과 비교한다
         M6.6.2 — top 을 적용할 때 bottom/height 도 항상 auto 로 고정(대왕 토스트 박스 차단) */
      if (t.style.top !== v || m66ToastClamp._applied !== v || t.style.bottom !== 'auto' || t.style.height !== 'auto') {
        m66ToastClamp._busy = 1;
        t.style.top = v; t.style.bottom = 'auto'; t.style.height = 'auto';
        m66ToastClamp._applied = v; m66ToastClamp._busy = 0;
      }
    } catch (e) {}
  }
  try {
    var _tEl66 = document.getElementById('toast');
    if (_tEl66 && typeof MutationObserver !== 'undefined') {
      var _mo66 = new MutationObserver(function () {
        try { m66ToastClamp(); } catch (e) {}
        /* m42 layout 이 rAF 로 top 을 덮어쓴 뒤 같은 프레임에 다시 클램프 */
        try { if (typeof requestAnimationFrame === 'function') requestAnimationFrame(function () { try { m66ToastClamp(); } catch (e2) {} }); } catch (eR) {}
      });
      _mo66.observe(_tEl66, { attributes: true, attributeFilter: ['class', 'style'], childList: true, subtree: true, characterData: true });
      /* M6.6.1 [뮤즈 #572] — 목표 pill·미션 칩·리뷰 카드·코칭 카드가 뜨거나 사라지는 순간에도 바로 재클램프 */
      ['m62ReviewCard', 'm66Coach', 'm66MissionChip', 'm62Hud'].forEach(function (id) {
        try {
          var oe = document.getElementById(id); if (!oe) return;
          var mo = new MutationObserver(function () {
            try { m66ToastClamp(); } catch (e3) {}
            try { if (typeof requestAnimationFrame === 'function') requestAnimationFrame(function () { try { m66ToastClamp(); } catch (e4) {} }); } catch (e5) {}
          });
          mo.observe(oe, { attributes: true, attributeFilter: ['class', 'style', 'hidden'], childList: true, subtree: true, characterData: true });
        } catch (e6) {}
      });
    }
  } catch (eMO66) {}

  function boot66() {
    try { injectStyle66(); } catch (e0) {}
    try { m66EnsureCoach(); m66EnsureChip(); } catch (e1) {}
    try { m66Tick(true); } catch (e2) {}
  }
  try { setTimeout(boot66, 220); } catch (eB) {}
  try { var H66 = window.__HA_M34_H__; if (H66 && typeof H66.bootAfter === 'function') { var __m66PrevBoot = H66.bootAfter; H66.bootAfter = function () { try { __m66PrevBoot(); } catch (e) {} try { boot66(); } catch (e2) {} }; } } catch (eBH) {}

  /* ======================================================================
   * 9) 공개 API
   * ====================================================================== */
  window.__HA_M66__ = {
    build: B,
    stats: function () { return JSON.parse(JSON.stringify(M66.stats)); },
    resetStats: function () { M66.stats = { coachShows: 0, coachActs: 0, hires: 0, repairs: 0, praise: 0, midPraise: 0, missionOpens: 0, missionClaims: 0, attendClaims: 0, roadmapOpens: 0, talentToasts: 0, sparkles: 0, errors: 0 }; return true; },
    counts: m66Counts,
    diagnose: m66Diagnose,
    coachState: function () {
      var el = document.getElementById('m66Coach');
      return { key: M66.coach.key, shown: !!(el && !el.hidden && el.classList.contains('show')), text: el ? ((el.innerText || '').replace(/\n+/g, ' | ')) : '', cause: el ? el.getAttribute('data-cause') : null, lastShown: JSON.parse(JSON.stringify(M66.coach.lastShown)), dismissed: JSON.parse(JSON.stringify(M66.coach.dismissed)) };
    },
    tick: function () { m66Tick(true); return true; },
    toastClamp: m66ToastClamp,
    act: m66ActByKey,
    hire: m66Hire,
    repairNow: m66RepairNow,
    praiseLog: function () { return JSON.parse(JSON.stringify(M66.praiseLog)); },
    lastPraise: function () { return M66.lastPraise ? JSON.parse(JSON.stringify(M66.lastPraise)) : null; },
    lastMid: function () { return M66.lastMid ? JSON.parse(JSON.stringify(M66.lastMid)) : null; },
    pending: function () { return JSON.parse(JSON.stringify(M66.pending)); },
    resetRun: function () { M66.coach.lastShown = {}; M66.coach.dismissed = {}; M66.lastMidAt = -1e9; M66._lastDayPraise = -99; M66.pending = {}; m66HideCoach(); return true; },
    busy: m66Busy,
    busyHits: m66BusyHits,
    closeModal: function () { try { closeModal(); return true; } catch (e) { try { var mb = document.getElementById('modalBg'); if (mb) mb.classList.remove('show'); } catch (e2) {} return false; } },
    openMissions: m66OpenMissions,
    missionsInfo: m66MissionsInfo,
    claimAttend: m66ClaimAttend,
    dateKey: m66DateKey,
    hirePrice: m66HirePrice,
    hireRoleOfAct: m66HireRoleOfAct,
    claimMissionAll: m66ClaimMissionAll,
    openRoadmap: m66OpenRoadmap,
    showTalentToast: m66ShowTalentToast,
    gotoTalent: m66GotoFA,
    quoteInfo: function (key, rect) {
      try {
        var p = (typeof M43_PRESET_BY_KEY !== 'undefined' && M43_PRESET_BY_KEY) ? M43_PRESET_BY_KEY[key] : null;
        if (!p) return { err: 'no preset' };
        var q = m43PresetQuote(p, rect);
        return JSON.parse(JSON.stringify({ ok: q.ok, reason: q.reason || '', items: (q.items || []).map(function (i) { return i.id + '@' + i.x + ',' + i.y + ':r' + i.rot; }), corrDoor: q.corrDoor || null, door: q.door || null, hasDoor: !!q.hasDoor }));
      } catch (e) { return { err: String(e) }; }
    },
    layoutDebug: function (key, rect, opts) {
      try {
        var p = (typeof M43_PRESET_BY_KEY !== 'undefined' && M43_PRESET_BY_KEY) ? M43_PRESET_BY_KEY[key] : null;
        if (!p) return { err: 'no preset' };
        var l = m43PresetLayout(p, rect, opts || {});
        return JSON.parse(JSON.stringify({ ok: !!(l && l.ok), reason: (l && l.reason) || '', fixed: !!(l && l.fixed), items: (l && l.items || []).map(function (i) { return i.id + '@' + i.x + ',' + i.y + ':r' + i.rot; }) }));
      } catch (e) { return { err: String(e) }; }
    },
    __M: M66
  };
})();
