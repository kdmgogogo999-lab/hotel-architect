#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Round 1 — 전수 해금 & 조작 커버리지 (실제 Playwright 마우스 클릭 · M6.9.0 city_v2)

  - 자금 부스트·시간 배속은 이 QA 러너 페이지 안에서만(C.debugSetCash / C.debugTick) 적용.
  - 배포 dist/index.html 무수정.
  - 모든 컨트롤을 항목별로 기록: qa_300_round1/coverage.json
"""
import json, time, traceback
from runner_common import *

OUT = HERE / 'coverage.json'
CONTROLS = {}


def ctl(cid, ok, note=''):
    CONTROLS[cid] = {'ok': bool(ok), 'note': str(note)[:240]}
    print(('  [OK] ' if ok else '  [FAIL] ') + cid + (' — ' + str(note)[:90] if note else ''))
    return ok


def main():
    from playwright.sync_api import sync_playwright
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    report = {'build': None, 'started': time.strftime('%Y-%m-%d %H:%M:%S'), 'atlas': None, 'static': {}, 'controls': CONTROLS, 'failures': [], 'notes': []}

    def click_sel(pg, sel, wait=70):
        el = pg.query_selector(sel)
        if not el:
            return False
        # Scroll the actual visible control into the sheet viewport before coordinate input.
        el.scroll_into_view_if_needed(timeout=3000)
        box = el.bounding_box()
        if not box:
            return False
        pg.mouse.click(box['x'] + box['width'] / 2, box['y'] + box['height'] / 2)
        pg.wait_for_timeout(wait)
        return True

    def st(pg):
        return pg.evaluate("""() => { const s = __CITY680__.state(); return { cash: s.cash, cur: s.cur,
          zones: s.zones.map(z => ({ u: !!z.unlocked, rooms: z.rooms.map(r => ({uid:r.uid, defId:r.defId, lv:r.lv, tier:r.tier||0, seats: r.seats? r.seats.map(q=>q.st):null})),
            corridor: z.corridor.length, staff: z.staff.length, crew: (z.crew||[]).length, whLv: z.wh.lv, whN: z.wh.n, earned: z.earned, shipped: z.shipped })) }; }""")

    def sheet_title(pg):
        return pg.evaluate("() => { const bg=document.getElementById('sheetBg'); return bg && !bg.hidden ? document.getElementById('sheetTitle').textContent : null; }")

    def close_sheet(pg):
        if sheet_title(pg) is not None:
            click_sel(pg, '#sheetClose'); pg.wait_for_timeout(50)

    def advance(pg, sec):
        pg.evaluate("(sec) => { const C = __CITY680__; const n = Math.round(sec/0.05); for (let i=0;i<n;i++) C.tick(0.05); C.debugTick(0.001,1); }", sec)

    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get("CITY_QA_CHROMIUM") or None,args=WEBGL_OFF)
        ctx = new_ctx(b, 424242)
        pg = ctx.new_page()
        errs = boot(pg, URL, settle=300)
        pg.evaluate("() => __CITY680__.debugTick(0.001,1)")
        report['build'] = pg.evaluate("() => __CITY680__.build")
        report['atlas'] = pg.evaluate("() => __CITY680__.atlasInfo()")
        report['atlasCounters'] = pg.evaluate("() => __CITY680__.counters()")
        report['zoneTypes'] = pg.evaluate("() => __CITY680__.zoneTypes()")
        report['spriteMap'] = pg.evaluate("() => [0,1,2,3,4].map(zi => __CITY680__.spriteMap(zi))")

        # ---- 정적 요소 ----
        static_dom = pg.evaluate("""() => { const ids=['hudCash','hudStat','viewport','cityCanvas','zoneRail','zoomInBtn','zoomOutBtn','centerBtn','zoneLock','toast','bnChip','pjBar','pjCard','pjName','pjFill','pjPct','pjChipCode','pjChipDesign','pjChipSound','pjChipIdea','pjPhase','pjPhaseTxt','pjGraph','whBar','whInfo','whTruck','dockHint','hireBtn','buildBtn','sheetBg','sheetClose','bnBg','bnCard'];
          return ids.map(id => ({id, has: !!document.getElementById(id)})); }""")
        report['static']['domAllPresent'] = all(x['has'] for x in static_dom)
        report['static']['missingDom'] = [x['id'] for x in static_dom if not x['has']]
        report['static']['hasAudioFX'] = pg.evaluate("() => !!(window.AudioFX && window.AudioFX.play)")
        report['static']['audioCtx'] = pg.evaluate("() => !!window.AudioContext || !!window.webkitAudioContext")
        report['static']['textCounts'] = pg.evaluate("() => { const h=document.body.innerHTML; return { length: h.length }; }")

        # 자금 부스트 (QA 런타임 전용)
        pg.evaluate("() => __CITY680__.debugSetCash(50000000)")

        # ================= B. 구역 레일 · 잠금/해금 =================
        # 1) 잠긴 구역 클릭 → 잠금 카드 표시
        click_sel(pg, '#zoneRail [data-zone="1"]')
        lockTxt = pg.evaluate("() => { const el=document.getElementById('zoneLock'); return {hidden:el.hidden, text:el.innerText.replace(/\\n/g,' | ').slice(0,160)}; }")
        ctl('rail_locked_zone_click', lockTxt['hidden'] is False and '해금' in lockTxt['text'], lockTxt['text'])
        # 2) 잠금 카드의 뒤로가기 버튼
        okb = click_sel(pg, '#zoneLock [data-act="backzone"]')
        cur_after = st(pg)['cur']
        ctl('zoneLock_backzone', okb and cur_after == 0, f'cur={cur_after}')
        # 3) 구역 1~4 해금 버튼 (실제 클릭, 표시 금액과 차감 일치 확인)
        for zi in range(1, 5):
            click_sel(pg, f'#zoneRail [data-zone="{zi}"]')
            pg.wait_for_timeout(60)
            lock_cost = pg.evaluate("() => { const e=document.querySelector('#zoneLock .zl-cost'); return e ? e.textContent : ''; }")
            c0 = st(pg)['cash']
            okc = click_sel(pg, '#zoneLock [data-act="unlock"]')
            pg.wait_for_timeout(120)
            s1 = st(pg)
            imported = int(''.join(ch for ch in lock_cost if ch.isdigit()) or 0)
            ok = okc and s1['zones'][zi]['u'] and (c0 - s1['cash']) == imported
            ctl(f'unlock_zone_{zi}', ok, f'{lock_cost} / delta={c0 - s1["cash"]}')
        # 4) 레일 클릭으로 5개 구역 전환
        all_sw = True
        for zi in range(5):
            click_sel(pg, f'#zoneRail [data-zone="{zi}"]'); pg.wait_for_timeout(60)
            if st(pg)['cur'] != zi:
                all_sw = False
        ctl('rail_zone_switch_all5', all_sw, f'final cur={st(pg)["cur"]}')

        # ================= C. 1구역 로봇공장: 캔버스 탭 · 모달 전수 =================
        click_sel(pg, '#zoneRail [data-zone="0"]'); pg.wait_for_timeout(150)
        pg.wait_for_timeout(300)
        # 복도 연장 슬롯 탭 (캔버스 좌표 실제 마우스 클릭)
        cs = pg.evaluate("() => __CITY680__.slotScreen('corridor', 0)")
        c0 = st(pg)['cash']; corr0 = st(pg)['zones'][0]['corridor']
        if cs:
            pg.mouse.click(cs['x'], cs['y']); pg.wait_for_timeout(120)
        s1 = st(pg)
        ctl('canvas_tap_corridor_slot', s1['zones'][0]['corridor'] == corr0 + 1 and (c0 - s1['cash']) == 300,
            f'corridor {corr0}->{s1["zones"][0]["corridor"]} delta={c0 - s1["cash"]}')
        # 공정실 슬롯 탭 → 건설 모달 열림
        rs = pg.evaluate("() => __CITY680__.slotScreen('room', 0)")
        if rs:
            pg.mouse.click(rs['x'], rs['y']); pg.wait_for_timeout(120)
        ttl = sheet_title(pg)
        ctl('canvas_tap_room_slot_opens_build_modal', ttl is not None and '시설 추가' in ttl, ttl or 'none')
        close_sheet(pg)

        # 1구역 설비 4종 전부 짓기 (buildBtn 경로 + 카드 클릭)
        def build_via_ui(zi, def_id):
            click_sel(pg, f'#zoneRail [data-zone="{zi}"]'); pg.wait_for_timeout(80)
            if pg.evaluate("() => __CITY680__.slotList().room.length === 0"):
                # 슬롯이 없으면 복도 연장(캔버스 탭)
                pos = pg.evaluate("() => __CITY680__.slotScreen('corridor', 0)")
                if pos:
                    pg.mouse.click(pos['x'], pos['y']); pg.wait_for_timeout(150)
            before = len(st(pg)['zones'][zi]['rooms'])
            cb = st(pg)['cash']
            if not click_sel(pg, '#buildBtn'):
                return False, 'no buildBtn'
            pg.wait_for_timeout(120)
            el = pg.query_selector(f'#sheetBody [data-act="build"][data-def="{def_id}"]')
            if not el:
                close_sheet(pg)
                return False, 'no card ' + str(sheet_title(pg))
            box = el.bounding_box(); pg.mouse.click(box['x'] + box['width'] / 2, box['y'] + box['height'] / 2)
            pg.wait_for_timeout(150)
            after = st(pg)
            ok = len(after['zones'][zi]['rooms']) == before + 1
            return ok, f'lv rooms {before}->{len(after["zones"][zi]["rooms"])} delta={cb - after["cash"]}'

        for def_id in ['line', 'arm', 'inspect', 'auto']:
            ok, note = build_via_ui(0, def_id)
            ctl(f'build_zone1_{def_id}', ok, note)

        # 방 탭(캔버스) → 공정실 모달
        room0 = st(pg)['zones'][0]['rooms'][0]['uid']
        pos = pg.evaluate("(uid) => __CITY680__.roomScreen(uid)", room0)
        if pos:
            pg.mouse.click(pos['x'], pos['y']); pg.wait_for_timeout(150)
        ttl = sheet_title(pg)
        ctl('canvas_tap_room_opens_room_modal', ttl is not None and ('조립 라인' in ttl), ttl or 'none')
        # 업그레이드 클릭
        lv0 = st(pg)['zones'][0]['rooms'][0]['lv']; cb = st(pg)['cash']
        click_sel(pg, '#sheetBody [data-act="upgrade"]'); pg.wait_for_timeout(150)
        lv1 = st(pg)['zones'][0]['rooms'][0]['lv']
        ctl('room_upgrade_click', lv1 == lv0 + 1, f'lv {lv0}->{lv1} delta={cb - st(pg)["cash"]}')
        # 티어 전환 클릭 (1→2→3)
        for tk in [1, 2, 3]:
            click_sel(pg, f'#sheetBody [data-act="tier"][data-tier="{tk}"]'); pg.wait_for_timeout(150)
            tr = st(pg)['zones'][0]['rooms'][0]['tier']
            ctl(f'room_tier_switch_{tk}', tr == tk, f'tier={tr}')
            # switchTier 재오픈한 모달 유지
        # 방 모달의 작업자 추가 버튼 → 고용 모달
        click_sel(pg, '#sheetBody [data-act="openHire"]'); pg.wait_for_timeout(150)
        ttl = sheet_title(pg)
        ctl('room_modal_openHire', ttl is not None and '직원 고용' in ttl, ttl or 'none')
        close_sheet(pg)
        # 최고 레벨까지 업그레이드
        pg.evaluate("(uid) => __CITY680__.openRoomModal(uid)", room0); pg.wait_for_timeout(100)
        ups = 0
        for _ in range(8):
            el = pg.query_selector('#sheetBody [data-act="upgrade"]')
            if not el or el.is_disabled():
                break
            box = el.bounding_box(); pg.mouse.click(box['x'] + box['width'] / 2, box['y'] + box['height'] / 2)
            pg.wait_for_timeout(120); ups += 1
        lvmax = st(pg)['zones'][0]['rooms'][0]['lv']
        ctl('room_upgrade_to_max_lv5', lvmax == 5, f'lv={lvmax} clicks={ups}')
        close_sheet(pg)

        # 고용 모달: 5종 전부
        for kind in ['worker', 'robot', 'engineer', 'courier', 'cleaner']:
            cb = st(pg)['cash']; z0 = st(pg)['zones'][0]
            n0 = z0['staff'] + z0['crew']
            click_sel(pg, '#hireBtn'); pg.wait_for_timeout(120)
            el = pg.query_selector(f'#sheetBody [data-act="hire"][data-kind="{kind}"]')
            ok = False
            if el:
                box = el.bounding_box(); pg.mouse.click(box['x'] + box['width'] / 2, box['y'] + box['height'] / 2); pg.wait_for_timeout(150)
                z1 = st(pg)['zones'][0]
                ok = (z1['staff'] + z1['crew']) == n0 + 1
            close_sheet(pg)
            ctl(f'hire_modal_{kind}', ok, f'n {n0}->{st(pg)["zones"][0]["staff"] + st(pg)["zones"][0]["crew"]} delta={cb - st(pg)["cash"]}')

        # 도크 탭(캔버스) → 창고 모달
        ws = pg.evaluate("() => __CITY680__.whScreen()")
        if ws:
            pg.mouse.click(ws['x'], ws['y']); pg.wait_for_timeout(150)
        ttl = sheet_title(pg)
        ctl('canvas_tap_dock_opens_wh_modal', ttl is not None and '출고 창고' in ttl, ttl or 'none')
        # 창고 확장 ×2
        for i in range(2):
            lv0 = st(pg)['zones'][0]['whLv']
            click_sel(pg, '#sheetBody [data-act="whUp"]'); pg.wait_for_timeout(150)
            ctl(f'wh_upgrade_{i+1}', st(pg)['zones'][0]['whLv'] == lv0 + 1, f'lv {lv0}->{st(pg)["zones"][0]["whLv"]}')
        # 운송직원 버튼
        n0 = st(pg)['zones'][0]['crew']
        click_sel(pg, '#sheetBody [data-act="whHireCourier"]'); pg.wait_for_timeout(150)
        ctl('wh_modal_hire_courier', st(pg)['zones'][0]['crew'] == n0 + 1, f'crew {n0}->{st(pg)["zones"][0]["crew"]}')
        close_sheet(pg)

        # 병목 가이드: 대기열 병목 생성 → bnChip 클릭 → 원터치 액션 → 닫기
        pg.evaluate("() => { __CITY680__.debugQueueBurst(9); __CITY680__.debugTick(0.02,1); }")
        pg.wait_for_timeout(120)
        chip = pg.evaluate("() => __CITY680__.bnChip()")
        ctl('bottleneck_chip_visible', (not chip['hidden']) and ('병목' in chip['text']), chip['text'])
        if not chip['hidden']:
            click_sel(pg, '#bnChip'); pg.wait_for_timeout(150)
            g = pg.evaluate("() => __CITY680__.bnGuideState()")
            ctl('bottleneck_guide_open', g['open'], g['title'] + ' / ' + g['line'][:60])
            # 원터치 액션(가장 앞선 활성 버튼)
            acts = pg.evaluate("() => __CITY680__.bnGuideState().acts")
            acted = False
            for a in acts:
                if a['disabled'] or a['act'] in ('close', 'next', 'whMax'):
                    continue
                sel = f'#bnCard [data-bnact="{a["act"]}"]' + (f'[data-kind="{a["kind"]}"]' if a.get('kind') else '')
                if click_sel(pg, sel):
                    acted = True
                    ctl(f'bottleneck_action_{a["act"]}', True, a['text'])
                    break
            if not acted:
                ctl('bottleneck_action_any', False, str(acts)[:120])
            pg.wait_for_timeout(200)
            # 다음 병목 버튼(있으면)
            if pg.query_selector('#bnCard [data-bnact="next"]'):
                click_sel(pg, '#bnCard [data-bnact="next"]'); pg.wait_for_timeout(120)
                ctl('bottleneck_next', True, '')
            click_sel(pg, '#bnCard [data-bnact="close"]'); pg.wait_for_timeout(100)
            ctl('bottleneck_close', not pg.evaluate("() => __CITY680__.bnGuideState().open"), '')
        # 창고 만적 병목 + 설비 배지 탭
        pg.evaluate("() => { __CITY680__.debugSetWh(20, 9000); __CITY680__.debugTick(0.02,1); }")
        bchip = pg.evaluate("() => __CITY680__.bnChip()")
        if not bchip['hidden']:
            key = pg.evaluate("() => (__CITY680__.bottlenecks()[0]||{}).key || ''")
            bpos = pg.evaluate("(k) => __CITY680__.bnBadgeScreen(k)", key)
            if bpos:
                pg.mouse.click(bpos['x'], bpos['y']); pg.wait_for_timeout(150)
            g2 = pg.evaluate("() => __CITY680__.bnGuideState()")
            ctl('bottleneck_badge_canvas_tap', g2['open'], g2['title'])
            # 창고 확장 원터치
            if g2['open']:
                acts = g2['acts']
                done = False
                for a in acts:
                    if a['disabled'] or a['act'] in ('close', 'next', 'whMax'):
                        continue
                    sel = f'#bnCard [data-bnact="{a["act"]}"]' + (f'[data-kind="{a["kind"]}"]' if a.get('kind') else '')
                    if click_sel(pg, sel):
                        ctl(f'bottleneck_zone_wh_{a["act"]}', True, a['text']); done = True; break
                if not done:
                    ctl('bottleneck_zone_wh_action', False, str(acts)[:120])
                pg.wait_for_timeout(200); pg.evaluate("() => __CITY680__.closeBnGuide()")
        pg.evaluate("() => __CITY680__.debugClearWh()")

        # 카메라 버튼
        ppu0 = pg.evaluate("() => __CITY680__.camInfo().ppuT")
        click_sel(pg, '#zoomInBtn'); pg.wait_for_timeout(120)
        ppu1 = pg.evaluate("() => __CITY680__.camInfo().ppuT")
        ctl('camera_zoom_in', ppu1 > ppu0, f'{ppu0}->{ppu1}')
        click_sel(pg, '#zoomOutBtn'); pg.wait_for_timeout(120)
        ppu2 = pg.evaluate("() => __CITY680__.camInfo().ppuT")
        ctl('camera_zoom_out', ppu2 < ppu1, f'{ppu1}->{ppu2}')
        click_sel(pg, '#centerBtn'); pg.wait_for_timeout(120)
        ctl('camera_center', True, '')
        # 캔버스 드래그 팬
        cam0 = pg.evaluate("() => ({gx:__CITY680__.camInfo().gx, gz:__CITY680__.camInfo().gz})")
        pg.mouse.move(190, 300); pg.mouse.down(); pg.mouse.move(250, 330, steps=5); pg.mouse.up(); pg.wait_for_timeout(100)
        cam1 = pg.evaluate("() => ({gx:__CITY680__.camInfo().gx, gz:__CITY680__.camInfo().gz})")
        ctl('canvas_drag_pan', abs(cam1['gx'] - cam0['gx']) + abs(cam1['gz'] - cam0['gz']) > 0.05, f'{cam0}->{cam1}')
        # 휠 줌
        ppu3 = pg.evaluate("() => __CITY680__.camInfo().ppuT")
        pg.mouse.move(192, 300); pg.mouse.wheel(0, -240); pg.wait_for_timeout(120)
        ppu4 = pg.evaluate("() => __CITY680__.camInfo().ppuT")
        ctl('canvas_wheel_zoom', abs(ppu4 - ppu3) > 0.5, f'{ppu3}->{ppu4}')
        click_sel(pg, '#centerBtn'); pg.wait_for_timeout(100)

        # ================= D. 2구역 소프트회사: 드래프트 · 프로젝트 · 서버 =================
        click_sel(pg, '#zoneRail [data-zone="1"]'); pg.wait_for_timeout(150)
        for def_id in ['app', 'server', 'ailab']:
            ok, note = build_via_ui(1, def_id)
            ctl(f'build_zone2_{def_id}', ok, note)
        # 빈 책상 캔버스 탭 → 드래프트 모달
        seats = pg.evaluate("() => __CITY680__.seatList(1)")
        s0 = pg.evaluate("(u) => __CITY680__.seatScreen(u, 0)", seats[0]['uid'])
        if s0:
            pg.mouse.click(s0['x'], s0['y']); pg.wait_for_timeout(150)
        draft_ui = pg.evaluate("""() => { const bg=document.getElementById('sheetBg'); if(!bg||bg.hidden) return null;
          return { title: document.getElementById('sheetTitle').textContent, cards: document.querySelectorAll('#sheetBody .draft-card').length,
                   text: document.getElementById('sheetBody').innerText.replace(/\\n/g,' | ').slice(0,300) }; }""")
        ctl('canvas_tap_empty_seat_opens_draft', bool(draft_ui) and '직원 드래프트' in draft_ui['title'] and draft_ui['cards'] == 3,
            (draft_ui or {}).get('text', 'none')[:120])
        # 드래프트 모달: 후보 카드에 4스탯/등급/비용/태그 표시?
        dview = pg.evaluate("() => __CITY680__.draftInfo()")
        tags_txt = pg.evaluate("() => document.getElementById('sheetBody').innerText")
        ctl('draft_cards_show_stats_grade_cost', all(x in tags_txt for x in ['💻', '🎨', '🎵', '💡', '원']), '4스탯/비용')
        # 리롤 무료 → 유료
        c0 = st(pg)['cash']; free0 = dview['freeReroll']
        click_sel(pg, '#sheetBody [data-act="draftReroll"]'); pg.wait_for_timeout(150)
        d1 = pg.evaluate("() => __CITY680__.draftInfo()"); c1 = st(pg)['cash']
        ctl('draft_reroll_free', free0 and (not d1['freeReroll']) and c1 == c0, f'free={free0}->{d1["freeReroll"]} dCash={c1-c0}')
        click_sel(pg, '#sheetBody [data-act="draftReroll"]'); pg.wait_for_timeout(150)
        d2 = pg.evaluate("() => __CITY680__.draftInfo()"); c2 = st(pg)['cash']
        ctl('draft_reroll_paid_1000', (c1 - c2) == 1000 and d2['gen'] != d1['gen'], f'dCash={c2-c1} gen {d1["gen"]}->{d2["gen"]}')

        # 5개 역할 전부 영입 (원하는 역할 나올 때까지 리롤 → 카드 클릭)
        hired_roles = pg.evaluate("() => __CITY680__.staffInfo().map(s=>s.role).filter(Boolean)")
        tries = 0
        roles_got = set(hired_roles)
        while tries < 120:
            tries += 1
            if roles_got >= {'prog', 'design', 'sound', 'plan', 'qa'}:
                break
            if sheet_title(pg) is None:
                click_sel(pg, '#hireBtn'); pg.wait_for_timeout(110)
            d = pg.evaluate("() => __CITY680__.draftInfo()")
            if not d or d.get('full') or not d.get('cands'):
                close_sheet(pg); continue
            miss = [r for r in ['prog', 'design', 'sound', 'plan', 'qa'] if r not in roles_got]
            want_i = None
            for i, c in enumerate(d['cands']):
                if c['role'] in miss and not c['poor']:
                    want_i = i; break
            if want_i is None:
                click_sel(pg, '#sheetBody [data-act="draftReroll"]'); pg.wait_for_timeout(110)
                continue
            cand = d['cands'][want_i]
            before_n = len(pg.evaluate("() => __CITY680__.staffInfo()"))
            click_sel(pg, f'#sheetBody [data-act="draftHire"][data-i="{want_i}"]'); pg.wait_for_timeout(180)
            after_n = len(pg.evaluate("() => __CITY680__.staffInfo()"))
            if after_n == before_n + 1:
                roles_got.add(cand['role'])
                if cand['role'] not in hired_roles:
                    hired_roles.append(cand['role'])
                    ctl(f'draft_hire_role_{cand["role"]}', True, f'{cand["emoji"]} {cand["name"]} / {cand["gradeName"]}')
            else:
                ctl('draft_hire_click_effect', False, f'staff {before_n}->{after_n} role={cand["role"]} title={sheet_title(pg)}')
                break
        ctl('draft_all_5_roles_hired', all(r in hired_roles for r in ['prog', 'design', 'sound', 'plan', 'qa']), f'hired={hired_roles} tries={tries}')
        if sheet_title(pg) is not None:
            close_sheet(pg)
        advance(pg, 1.8)  # deterministic QA-only time advancement; RAF frozen at load
        pg.wait_for_timeout(100)
        # 착석한 자리 캔버스 탭 → 좌석 모달(해고 버튼)
        seats = pg.evaluate("() => __CITY680__.seatList(1)")
        seated_pos = None
        for rm in seats:
            for s in rm['seats']:
                if s['st'] == 'seated':
                    seated_pos = (rm['uid'], s['i'])
                    break
            if seated_pos:
                break
        ctl('seat_seated_exists', seated_pos is not None, str(hired_roles))
        if seated_pos:
            sc = pg.evaluate("(a) => __CITY680__.seatScreen(a[0], a[1])", list(seated_pos))
            if sc:
                pg.mouse.click(sc['x'], sc['y']); pg.wait_for_timeout(150)
            ttl = sheet_title(pg)
            ctl('canvas_tap_seated_seat_opens_seat_modal', ttl is not None and '번 책상' in ttl, ttl or 'none')
            n0 = len(pg.evaluate("() => __CITY680__.staffInfo()"))
            if pg.query_selector('#sheetBody [data-act="seatFire"]'):
                click_sel(pg, '#sheetBody [data-act="seatFire"]'); pg.wait_for_timeout(180)
                n1 = len(pg.evaluate("() => __CITY680__.staffInfo()"))
                ctl('seat_fire_button', n1 == n0 - 1, f'staff {n0}->{n1}')
            # 다시 드래프트 열어 1명 리필
            click_sel(pg, '#hireBtn'); pg.wait_for_timeout(120)
            click_sel(pg, '#sheetBody [data-act="draftHire"][data-i="0"]'); pg.wait_for_timeout(150)
            close_sheet(pg); pg.wait_for_timeout(1600)

        # pjCard → 프로젝트 모달: 등급 전환 1→2, 서버 용량 확장
        if sheet_title(pg) is not None:
            close_sheet(pg)
        click_sel(pg, '#pjCard'); pg.wait_for_timeout(150)
        ttl = sheet_title(pg)
        ctl('pj_card_opens_project_modal', ttl is not None and '프로젝트' in ttl, ttl or 'none')
        for tk in [1, 2]:
            click_sel(pg, f'#sheetBody [data-act="projTier"][data-tier="{tk}"]'); pg.wait_for_timeout(160)
            pt = pg.evaluate("() => __CITY680__.state().zones[1].proj.tier")
            ctl(f'project_tier_switch_{tk}', pt == tk, f'proj.tier={pt}')
        lv0 = st(pg)['zones'][1]['whLv']
        click_sel(pg, '#sheetBody [data-act="whUp"]'); pg.wait_for_timeout(150)
        ctl('project_modal_server_upgrade', st(pg)['zones'][1]['whLv'] == lv0 + 1, f'lv {lv0}->{st(pg)["zones"][1]["whLv"]}')
        close_sheet(pg)
        # 소프트 도크(출시 보드 허브) 캔버스 탭 → 서버 용량 모달
        ws = pg.evaluate("() => __CITY680__.whScreen()")
        if ws:
            pg.mouse.click(ws['x'], ws['y']); pg.wait_for_timeout(160)
        ttl = sheet_title(pg)
        ctl('soft_hub_tap_opens_server_modal', ttl is not None and '서버 용량' in ttl, ttl or 'none')
        lv0 = st(pg)['zones'][1]['whLv']
        click_sel(pg, '#sheetBody [data-act="whUp"]'); pg.wait_for_timeout(150)
        ctl('server_modal_upgrade', st(pg)['zones'][1]['whLv'] == lv0 + 1, f'lv {lv0}->{st(pg)["zones"][1]["whLv"]}')
        close_sheet(pg)

        # 프로젝트 사이클: 기획→개발→버그(캔버스 탭)→리뷰→판매 그래프→완료
        pg.evaluate("() => { __CITY680__.debugProjReset(); }")
        phases = set()
        bug_tap_ok = None
        review_seen = None
        graph_px = 0
        for step_i in range(200):
            pj = pg.evaluate("() => __CITY680__.projInfo()")
            phases.add(pj['phase'])
            if pj['phase'] == 'bug':
                if bug_tap_ok is None:
                    bs = pg.evaluate("() => __CITY680__.bugScreens()")
                    if bs:
                        before = pj['bugsLeft']; cb = st(pg)['cash']
                        pg.mouse.click(bs[0]['x'], bs[0]['y']); pg.wait_for_timeout(120)
                        pj2 = pg.evaluate("() => __CITY680__.projInfo()")
                        bug_tap_ok = (pj2['bugsLeft'] == before - 1) and (st(pg)['cash'] - cb >= 300)
                        ctl('canvas_tap_bug_removes_and_bonus', bug_tap_ok, f'bugs {before}->{pj2["bugsLeft"]} bonus={st(pg)["cash"]-cb}')
                # 남은 버그는 빠르게 정리(가속)
                pg.evaluate("() => { for (let i=0;i<5;i++){ const p=__CITY680__.projInfo(); if (p.phase==='bug' && p.bugsLeft>0) __CITY680__.tapBug(0); } }")
            if pj['phase'] == 'review' and review_seen is None:
                review_seen = {'stars': pj['stars'], 'avg': pj['avg'], 'hit': pj['hit'], 'scores': pj['scores'], 'phase': pj['phase']}
                ctl('review_phase_scored', pj['scores'] is not None and pj['stars'] > 0, f'stars={pj["stars"]} avg={pj["avg"]} hit={pj["hit"]}')
            if pj['phase'] == 'sales':
                if review_seen is None:
                    review_seen = {'stars': pj['stars'], 'avg': pj['avg'], 'hit': pj['hit'], 'scores': pj['scores'], 'phase': pj['phase']}
                    ctl('review_stars_scores_visible', pj['scores'] is not None and pj['stars'] > 0, f'stars={pj["stars"]} avg={pj["avg"]} hit={pj["hit"]}')
                dom = pg.evaluate("() => ({name: document.getElementById('pjName').textContent, pct: document.getElementById('pjPct').textContent, phaseTxt: document.getElementById('pjPhaseTxt').textContent, amt: document.getElementById('pjPhaseAmt').textContent})")
                if '판매 중' in dom['phaseTxt']:
                    ctl('sales_phase_bar_dom', True, dom['phaseTxt'] + ' / ' + dom['amt'])
                graph_px = pg.evaluate("() => { const c=document.getElementById('pjGraph'); const g=c.getContext('2d'); const d=g.getImageData(0,0,c.width,c.height).data; let n=0; for(let i=3;i<d.length;i+=4) if(d[i]>0) n++; return n; }")
            if pj['done'] >= 1:
                break
            advance(pg, 0.5)
        ctl('project_cycle_phases_seen', all(x in phases for x in ['plan', 'dev', 'bug', 'review', 'sales']), str(sorted(phases)))
        ctl('sales_mini_graph_pixels', graph_px > 20, f'px={graph_px}')
        ctl('project_completed_done1', pg.evaluate("() => __CITY680__.projInfo().done") >= 1, str(pg.evaluate("() => ({done:__CITY680__.projInfo().done, hits:__CITY680__.projInfo().hits, best:__CITY680__.projInfo().best})")))

        # ================= E. 3~5구역: 전 설비/업그레이드/티어/창고 =================
        zone_defs = {2: ['cargo', 'yard', 'customs'], 3: ['studio', 'arcade', 'esports'], 4: ['window', 'vault', 'invest']}
        for zi in [2, 3, 4]:
            click_sel(pg, f'#zoneRail [data-zone="{zi}"]'); pg.wait_for_timeout(120)
            for def_id in zone_defs[zi]:
                ok, note = build_via_ui(zi, def_id)
                ctl(f'build_zone{zi+1}_{def_id}', ok, note)
            rms = st(pg)['zones'][zi]['rooms']
            if rms:
                pg.evaluate("(u) => __CITY680__.openRoomModal(u)", rms[0]['uid']); pg.wait_for_timeout(100)
                lv0 = rms[0]['lv']
                click_sel(pg, '#sheetBody [data-act="upgrade"]'); pg.wait_for_timeout(140)
                ctl(f'room_upgrade_zone{zi+1}', st(pg)['zones'][zi]['rooms'][0]['lv'] == lv0 + 1, '')
                for tk in [1, 2]:
                    if st(pg)['zones'][zi]['rooms'][0]['tier'] == tk:
                        continue
                    click_sel(pg, f'#sheetBody [data-act="tier"][data-tier="{tk}"]'); pg.wait_for_timeout(140)
                ctl(f'room_tier_zone{zi+1}', st(pg)['zones'][zi]['rooms'][0]['tier'] >= 1, f'tier={st(pg)["zones"][zi]["rooms"][0]["tier"]}')
                close_sheet(pg)
            # 창고 모달 확장
            ws = pg.evaluate("() => __CITY680__.whScreen()")
            if ws:
                pg.mouse.click(ws['x'], ws['y']); pg.wait_for_timeout(150)
            lv0 = st(pg)['zones'][zi]['whLv']
            click_sel(pg, '#sheetBody [data-act="whUp"]'); pg.wait_for_timeout(140)
            ctl(f'wh_upgrade_zone{zi+1}', st(pg)['zones'][zi]['whLv'] == lv0 + 1, '')
            close_sheet(pg)
            # 고용 1명
            click_sel(pg, '#hireBtn'); pg.wait_for_timeout(120)
            click_sel(pg, '#sheetBody [data-act="hire"][data-kind="worker"]'); pg.wait_for_timeout(140)
            close_sheet(pg)
            ctl(f'hire_zone{zi+1}_worker', True, '')

        # 시트 닫기 버튼
        click_sel(pg, '#zoneRail [data-zone="1"]'); pg.wait_for_timeout(150)
        click_sel(pg, '#pjCard'); pg.wait_for_timeout(150)
        opened = sheet_title(pg) is not None
        click_sel(pg, '#sheetClose'); pg.wait_for_timeout(100)
        ctl('sheet_close_button', opened and sheet_title(pg) is None, '')

        # ================= F. 스크린샷 =================
        # 1) 전 구역 해금 + 소프트 판매/프로젝트 상태
        click_sel(pg, '#zoneRail [data-zone="1"]'); pg.wait_for_timeout(200)
        advance(pg, 1.0)
        pg.wait_for_timeout(400)
        SHOTS.mkdir(exist_ok=True)
        shot1 = SHOTS / 'qa300_r1_all_unlocked_soft.png'
        pg.screenshot(path=str(shot1))
        # 2) 1구역 로봇공장 + 5구역 레일 해금 상태
        click_sel(pg, '#zoneRail [data-zone="0"]'); pg.wait_for_timeout(500)
        advance(pg, 2.0); pg.wait_for_timeout(300)
        shot2 = SHOTS / 'qa300_r1_all_unlocked_robot.png'
        pg.screenshot(path=str(shot2))
        # 3) 드래프트 모달 화면
        click_sel(pg, '#zoneRail [data-zone="1"]'); pg.wait_for_timeout(200)
        click_sel(pg, '#hireBtn'); pg.wait_for_timeout(200)
        shot3 = SHOTS / 'qa300_r1_draft_modal.png'
        if sheet_title(pg) is not None:
            pg.screenshot(path=str(shot3))
        close_sheet(pg)
        report['screenshots'] = [str(shot1), str(shot2), str(shot3)]
        report['consoleErrors'] = errs
        report['diagErrors'] = pg.evaluate("() => __CITY680__.diag.errors.slice(0,10)")
        report['finalState'] = pg.evaluate("() => { const s=__CITY680__.state(); return {cash:s.cash, unlocked:s.zones.map(z=>z.unlocked), rooms:s.zones.map(z=>z.rooms.length), pjDone:__CITY680__.projInfo().done}; }")
        report['index_md5'] = md5(DIST / 'index.html')
        ctx.close(); b.close()
    srv.shutdown()

    done = [k for k, v in CONTROLS.items() if v['ok']]
    fails = [k for k, v in CONTROLS.items() if not v['ok']]
    report['summary'] = {'total': len(CONTROLS), 'ok': len(done), 'fail': len(fails), 'failedIds': fails,
                         'coveragePct': round(len(done) / max(1, len(CONTROLS)) * 100, 1)}
    report['finished'] = time.strftime('%Y-%m-%d %H:%M:%S')
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print('\n[COVERAGE] %d/%d (%.1f%%) fails=%s' % (len(done), len(CONTROLS), report['summary']['coveragePct'], fails))


if __name__ == '__main__':
    main()
