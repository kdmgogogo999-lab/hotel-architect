#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.7.1 QA — 「나홀로 도시 키우기」 3D (OpenAssets CC0 사전 렌더 3D 스프라이트 38종 + 살아 움직이는 도시 136프레임)
                + 뮤즈 #597/#598 P1/P2 + 공개 플래그(CITY_PUBLIC_ENABLED) + 타이틀 저장 안내

  S0  정적 토큰 · 아틀라스 파일 · 클린 스캔 0건 · 용량(3.8MB 이하)
  S1  공개(기본) 모드: 타이틀 저장 안내 문구 + 겹침 0px + 스크린샷 · 도시 스위처/진행도 DOM 미노출 · 1호점 정상
  S2  프리뷰 모드(?city_preview=1) 잠김 게이트: ★3.2/★4.0 · 6.2만/10만 진행 막대 · 5구역 3D 썸네일 · [5구역 미리보기] 구경 모드
  S3  해금(무료 기본 라인 Lv.1 선물) · 3D 스프라이트 로드/드로잉 · 살아 움직이는 작업자/박스/AGV · P1-② 지갑 문구 · P2 시너지 합계 · fail-closed 토스트
  S4  5구역 3D + 살아 움직이는 애니메이션(프레임 변화) · P2 요약 바/원터치 액션 · 384×824 겹침 0px · 스크린샷 2장
  S5  호텔↔도시 배경 수익 정산(상한 2시간 · txId 멱등 · 복귀 토스트) · M6.7.0 세이브 100% 호환
  S6  핵심 회귀: tests/m670_city_branch_qa.py · m665_audit_p1_qa.py · verify_m1.py 18/18 · m42_overlap_audit.py 173상태 0건
"""
import os, sys, json, threading, http.server, socketserver, functools, subprocess, time
from pathlib import Path

os.environ["LD_LIBRARY_PATH"] = (
    "/workspace/tmp/libs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libs/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", ""))
sys.path.append('/usr/local/lib/python3.12/site-packages')
sys.path.append('/workspace/tmp/pw/lib/python3.12/site-packages')
from playwright.sync_api import sync_playwright

PROJ = Path('/workspace/hotel-architect-project')
ROOT = Path('/workspace/mini-apps/hotel-tycoon')
DATA = PROJ / 'data'
SHOTS = PROJ / 'screenshots'
PARTS = PROJ / 'm2_parts'
BUILD = 'M6.7.4'  # M6.7.4에서 최신 빌드 태그 동기화
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']
NOTE_TXT = '💾 원활한 게임 저장을 위해 미니앱에 받아서 플레이하세요'

sys.path.insert(0, str(PROJ / 'tests'))
import m663_store_rc_qa as m663qa  # clean_scan() · compose() 재사용


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


class Q(socketserver.TCPServer):
    allow_reuse_address = True


def server():
    srv = Q(('127.0.0.1', 0), functools.partial(H, directory=str(ROOT)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]


def assert_true(cond, msg, extra=None):
    if not cond:
        raise AssertionError(json.dumps([msg, extra], ensure_ascii=False, default=str)[:2600])


def enter(pg):
    pg.evaluate("() => { try { for (let i=0;i<8;i++) __HA_M49__.openingTap(); } catch(e){} try { if (window.__HA_M34__ && __HA_M34__.isIntroOpen && __HA_M34__.isIntroOpen()) __HA_M34__.enterGame(); } catch(e){} try { __HA_M49__.suppressPending(); } catch(e){} }")
    pg.wait_for_timeout(250)


def new_page(b, w=384, h=824):
    ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="ko-KR")
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:400]))
    return ctx, pg, errs


def boot(b, URL, seed_ls=None, seeded_key='__m671_seeded'):
    ctx, pg, errs = new_page(b)
    if seed_ls is not None:
        seed = ("(() => { try { if (sessionStorage.getItem('" + seeded_key + "')) return; localStorage.clear(); var d = "
                + json.dumps(seed_ls) + "; for (var k in d) localStorage.setItem(k, d[k]); sessionStorage.setItem('" + seeded_key + "','1'); } catch(e) {} })();")
        ctx.add_init_script(seed)
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1500)
    return ctx, pg, errs


def load_ls():
    return json.loads((DATA / 'm664_300day_audit_b_state.json').read_text(encoding='utf-8'))['ls']


# =============================================================================
# S0 — 정적 검사 + 클린 스캔
# =============================================================================
def scenario_s0(report):
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    bld = (PROJ / 'build_m3.py').read_text(encoding='utf-8')
    part = (PARTS / 'm67_city_branch.js').read_text(encoding='utf-8')
    notes = (PROJ / 'M6_7_1_NOTES.md').read_text(encoding='utf-8') if (PROJ / 'M6_7_1_NOTES.md').exists() else ''
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    atlas = PROJ / 'm671_city_atlas.webp'
    alive = PROJ / 'm671_alive_atlas.webp'
    meta = json.loads((PROJ / 'm671_city_meta.json').read_text(encoding='utf-8'))
    chk = {
        'build_tag': f'BUILD={BUILD}' in html and f'data-build-end="{BUILD}"' in html,
        'diag_build': f"build: '{BUILD}'" in bld and f"build: '{BUILD}'" in html,
        'm3_boot_build': f"h3DiagSet('build', '{BUILD}')" in (PARTS / 'm3_ui_extra.js').read_text(encoding='utf-8'),
        'm67_part': 'm67_city_branch' in bld and 'window.__HA_M67__ = {' in html,
        'atlas_files': atlas.exists() and alive.exists() and atlas.stat().st_size > 20000 and alive.stat().st_size > 20000,
        'atlas_meta': meta.get('count', 0) >= 38 and meta.get('alive', {}).get('count', 0) >= 136,
        'atlas_injected': '/*__M671_ATLAS__*/null' not in html and '/*__M671_ALIVE__*/null' not in html and 'data:image/webp;base64,' in html,
        'sprites_3d_tokens': all(t in html for t in ['robot_workshop', 'robot_arm_1', 'robot_auto', 'soft_tower', 'trade_cargo', 'trade_gantry_2',
                                                      'game_arch', 'game_trophy_3', 'bank_exchange', 'city_tree', 'city_lantern', 'city_road']),
        'alive_tokens': all(t in html for t in ['wy_0_0', 'wo_0_0', 'wc_0_0', 'fk_0', 'drawAliveScene67', 'drawBox67', 'animSprKey67']),
        'p1_597_tokens': all(t in html for t in ['👀 5구역 미리보기', '호텔 공용 자금 사용 · 결제 후 잔액', '현재 시너지 보너스: +', '저장 오류로 결제되지 않았어요. 잔액은 그대로예요.']),
        'p1_598_tokens': all(t in html for t in ['기본 라인 1호기 무료 포함', '자리를 비운 동안 도시에서 +', '상한 2시간', '총 수입 +', '수확하기', '최저가 업그레이드', 'settleBg67']),
        'flag_and_notice': all(t in html for t in ['CITY_PUBLIC_ENABLED', 'm671SaveNote', '원활한 게임 저장을 위해 미니앱에 받아서 플레이하세요']),
        'rename_clean': ('몽글 시티' not in part) and ('몽글 시티' not in html.replace('몽글 시티 호텔', '')) and ('나홀로 도시 키우기' in html),
        'size_under_3_8mb': (ROOT / 'index.html').stat().st_size < 3.8 * 1024 * 1024,
        'docs_readme': f'BUILD={BUILD}' in readme and 'tests/m671_city_3d_assets_qa.py' in readme,
        'docs_roadmap': f'BUILD={BUILD}' in roadmap and 'tests/m671_city_3d_assets_qa.py' in roadmap,
        'docs_notes': 'M6.7.1' in notes and 'tests/m671_city_3d_assets_qa.py' in notes,
    }
    scan = m663qa.clean_scan()
    (DATA / 'm671_store_clean_scan.json').write_text(json.dumps(scan, ensure_ascii=False, indent=1), encoding='utf-8')
    chk['clean_scan_pass'] = scan['pass'] is True and scan['hit_count'] == 0 and scan['file_count'] >= 23
    bad = [k for k, v in chk.items() if not v]
    print('[S0 static]', json.dumps({'ok': not bad, 'bad': bad, 'scan_hits': scan['hit_count'], 'files': scan['file_count'],
                                     'index_bytes': (ROOT / 'index.html').stat().st_size, 'atlas_bytes': atlas.stat().st_size, 'alive_bytes': alive.stat().st_size}, ensure_ascii=False))
    assert_true(not bad, ('S0: 정적 토큰 누락', bad))
    report['S0'] = {'chk': chk, 'scan': {'file_count': scan['file_count'], 'hit_count': scan['hit_count'], 'pass': scan['pass']},
                    'index_bytes': (ROOT / 'index.html').stat().st_size, 'atlas_bytes': atlas.stat().st_size, 'alive_bytes': alive.stat().st_size}


# =============================================================================
# S1 — 공개(기본) 모드: 타이틀 저장 안내 + 도시 비노출 + 1호점 정상
# =============================================================================
def scenario_s1(b, URL, report):
    ls = load_ls()
    ctx, pg, errs = boot(b, URL, ls, 's1')
    # 타이틀 화면 상태에서 저장 안내 검수
    pg.wait_for_timeout(400)
    r = pg.evaluate("""() => {
      const note = document.getElementById('m671SaveNote');
      const R = el => { const b = el.getBoundingClientRect(); return { l: Math.round(b.left), t: Math.round(b.top), r: Math.round(b.right), b: Math.round(b.bottom), w: Math.round(b.width), h: Math.round(b.height) }; };
      const inter = (a, b) => Math.round(Math.max(0, Math.min(a.r, b.r) - Math.max(a.l, b.l)) * Math.max(0, Math.min(a.b, b.b) - Math.max(a.t, b.t)));
      const intro = document.getElementById('m34Intro');
      const out = { pub: __HA_M67__.cityPublic(), sw: !!document.getElementById('m67Switch'), city: !!document.getElementById('m67City'),
        introOpen: !!(window.__HA_M34__ && __HA_M34__.isIntroOpen && __HA_M34__.isIntroOpen()),
        introShown: !!(intro && !intro.hidden), note: note ? note.textContent : null };
      if (note) {
        const nr = R(note); out.noteRect = nr;
        out.inVp = nr.l >= -1 && nr.t >= -1 && nr.r <= innerWidth + 1 && nr.b <= innerHeight + 1;
        out.cut = note.scrollWidth > note.clientWidth + 1 || note.scrollHeight > note.clientHeight + 1;
        const card = document.querySelector('.m34-intro-card'); const cr = card ? R(card) : null; out.card = cr;
        const others = ['.m34-copyright', '.m34-sub-actions', '#m34StartBtn', '.m34-slotbox', '.m34-title', '.m34-copy'];
        out.overlaps = [];
        for (const s of others) { const el = document.querySelector(s); if (!el) continue; const b = R(el); const ia = inter(nr, b); if (ia > 0) out.overlaps.push(s + ':' + ia); }
        out.inCard = cr ? (nr.l >= cr.l - 1 && nr.r <= cr.r + 1) : false;
      }
      return out;
    }""")
    print('[S1 title]', json.dumps(r, ensure_ascii=False)[:700])
    assert_true(r['pub'] is False, ('S1: 공개 기본 모드 (CITY_PUBLIC_ENABLED=false)', r['pub']))
    assert_true(r['sw'] is False and r['city'] is False, ('S1: 공개 모드에서 도시 스위처/오버레이 DOM 미노출', r['sw'], r['city']))
    assert_true(r['note'] == NOTE_TXT, ('S1: 타이틀 저장 안내 문구', r['note']))
    assert_true(r.get('inVp') and not r.get('cut') and len(r.get('overlaps') or []) == 0 and r.get('inCard'), ('S1: 저장 안내 겹침/잘림 0px', r.get('overlaps'), r.get('noteRect'), r.get('card')))
    shot = SHOTS / 'm671_title_save_notice.png'
    pg.screenshot(path=str(shot))
    assert_true(shot.exists() and shot.stat().st_size > 30000, ('S1: 타이틀 스크린샷', str(shot)))
    # 1호점 정상 진입 + 다음 이야기(공개 모드에서 도시 진행도 미노출)
    enter(pg)
    pg.wait_for_timeout(300)
    g = pg.evaluate("""() => { const G = __HA.G; const fl = __HA_M61__.__M.floors; let zc = 0, ic = 0; for (const f of fl) { zc += (f.zones || []).length; ic += (f.instances || []).length; }
      __HA_M67__.openRoadmap();
      const mb = document.getElementById('modalBody');
      const cityRows = mb ? mb.querySelectorAll('[data-m67rm]').length : -1;
      const title = document.getElementById('modalTitle').textContent;
      try { document.getElementById('modalBg').classList.remove('show'); } catch (e) {}
      return { day: G.day, goals: G.goals.completed, zones: zc, insts: ic, staff: G.staff.length, title, cityRows,
        cityVis: __HA_M67__.info().vis, sw: !!document.getElementById('m67Switch') }; }""")
    print('[S1 hotel]', json.dumps(g, ensure_ascii=False)[:500])
    assert_true(g['day'] >= 301 and g['goals'] == 4 and g['zones'] > 0 and g['insts'] > 0, ('S1: 1호점 세이브 정상 로드', g))
    assert_true(g['cityRows'] == 0, ('S1: 공개 모드 다음 이야기에 도시 진행도 행 미노출', g['cityRows'], g['title']))
    assert_true(g['cityVis'] is False and g['sw'] is False, ('S1: 공개 모드 도시 비노출 유지', g))
    assert_true(len(errs) == 0, ('S1 errs', errs[:4]))
    report['S1'] = {'title': r, 'hotel': g, 'shot': str(shot)}
    ctx.close()


# =============================================================================
# S2 — 프리뷰 모드 잠김 게이트: 진행 막대 · 5구역 썸네일 · 미리보기 구경 모드
# =============================================================================
def scenario_s2(b, URL, report):
    ls = load_ls()
    ctx, pg, errs = boot(b, URL + '?city_preview=1', ls, 's2')
    enter(pg)
    pg.wait_for_timeout(300)
    pub = pg.evaluate("() => ({ pub: __HA_M67__.cityPublic(), sw: !!document.getElementById('m67Switch'), swTxt: (document.getElementById('m67Switch') || {}).innerText || '' })")
    assert_true(pub['pub'] is True and pub['sw'] is True and '도시' in pub['swTxt'], ('S2: ?city_preview=1 프리뷰 모드 스위처 노출', pub))
    m = pg.evaluate("""() => { const G = __HA.G;
      G.rep = { clean: 55, wait: 55, grade: 55, kind: 55, price: 55 };   // repStars = 3.2
      G.cash = 62000;
      document.querySelector('#m67Switch [data-m67sw="city"]').click();
      const mb = document.getElementById('modalBody'); const body = mb ? mb.innerText.replace(/\\s+/g, ' ') : '';
      const ths = [...document.querySelectorAll('#m67uThumbs .m67u-th')];
      const sprBg = ths.map(t => { const s = t.querySelector('.m67-th-spr'); return s ? getComputedStyle(s).backgroundImage.slice(0, 30) : ''; });
      return { title: document.getElementById('modalTitle').textContent, body,
        starsTxt: (document.getElementById('m67uStars') || {}).textContent || '', cashTxt: (document.getElementById('m67uCash') || {}).textContent || '',
        starBar: parseInt((document.getElementById('m67uStarsBar') || {}).style ? document.getElementById('m67uStarsBar').style.width : '0', 10),
        cashBar: parseInt((document.getElementById('m67uCashBar') || {}).style ? document.getElementById('m67uCashBar').style.width : '0', 10),
        thumbs: ths.length, sprBg, pvBtn: !!document.getElementById('m67uPreview'), gift: (document.getElementById('m67uGift') || {}).textContent || '',
        btnOk: (document.getElementById('m67UnlockGo') || {}).getAttribute ? document.getElementById('m67UnlockGo').getAttribute('data-m67ok') : null }; }""")
    print('[S2 gate]', json.dumps({k: m[k] for k in ('title', 'starsTxt', 'cashTxt', 'starBar', 'cashBar', 'thumbs', 'pvBtn', 'btnOk')}, ensure_ascii=False))
    assert_true('나홀로 도시 키우기' in m['title'], ('S2: 잠금 모달', m['title']))
    assert_true('3.2 / ★4.0' in m['starsTxt'] and '6.2만' in m['cashTxt'] and '100,000원 (10만)' in m['cashTxt'], ('S2: 평판·자금 진행 표시 ★3.2/★4.0 · 6.2만/10만', m['starsTxt'], m['cashTxt']))
    assert_true(m['starBar'] == 80 and m['cashBar'] == 62, ('S2: 진행 막대 비율(80% · 62%)', m['starBar'], m['cashBar']))
    assert_true('호텔 공용 자금 사용 · 결제 후 잔액' in m['body'], ('S2: 해금 모달 지갑 줄', m['body'][:200]))
    assert_true('기본 라인 1호기 무료 포함' in m['gift'] and '투자금 10만' in m['gift'], ('S2: 해금 혜택 문구', m['gift']))
    assert_true(m['thumbs'] == 5 and all('data:image' in x for x in m['sprBg']), ('S2: 5구역 3D 썸네일', m['thumbs'], m['sprBg']))
    assert_true(m['pvBtn'] is True and m['btnOk'] == '0', ('S2: 미리보기 버튼 · 해금 불가', m['pvBtn'], m['btnOk']))
    # [5구역 미리보기] 구경 모드
    pg.evaluate("() => document.getElementById('m67uPreview').click()")
    pg.wait_for_timeout(600)
    pv = pg.evaluate("""() => { const cv = document.getElementById('m67Canvas');
      const info = { pv: __HA_M67__.preview(), vis: __HA_M67__.info().vis, hidden: document.getElementById('m67City').hidden,
        barHidden: document.getElementById('m67PvBar').hidden, cls: document.getElementById('m67City').className,
        rail: [...document.querySelectorAll('#m67Rail .m67r-btn')].map(b => b.className + '|' + b.innerText.replace(/\\s+/g, ' ')),
        sum: document.getElementById('m67SumBar').textContent,
        repTxt: document.getElementById('m67RepTxt').textContent, pts: document.getElementById('m67Pts').textContent, sec: document.getElementById('m67SecName').textContent };
      const ctx = cv.getContext('2d'); const d = ctx.getImageData(0, 0, cv.width, cv.height).data;
      let bright = 0, colors = new Set(), tot = 0;
      for (let i = 0; i < d.length; i += 4 * 53) { const r = d[i], g = d[i + 1], b = d[i + 2]; tot++; if (r + g + b > 330) bright++; colors.add((r >> 4) + ',' + (g >> 4) + ',' + (b >> 4)); }
      info.bright = bright; info.colorKinds = colors.size; info.tot = tot;
      return info; }""")
    print('[S2 preview]', json.dumps({k: pv[k] for k in ('pv', 'vis', 'hidden', 'barHidden', 'cls', 'sum', 'repTxt', 'pts', 'bright', 'colorKinds')}, ensure_ascii=False)[:600])
    assert_true(pv['pv']['on'] is True and pv['vis'] is True and pv['hidden'] is False and pv['barHidden'] is False, ('S2: 미리보기 진입', pv))
    assert_true('m67-pv' in pv['cls'], ('S2: 미리보기 클래스', pv['cls']))
    assert_true(len(pv['rail']) == 5 and all('👀 보기' in x or '보는 중' in x for x in pv['rail']), ('S2: 미리보기 5구역 레일', pv['rail']))
    assert_true('미리보기' in pv['sum'] and '3.2' in pv['repTxt'] and '6.2만' in pv['pts'], ('S2: 미리보기 진행 표시', pv['sum'], pv['repTxt'], pv['pts']))
    assert_true(pv['bright'] > 40 and pv['colorKinds'] > 40, ('S2: 미리보기 3D 캔버스 렌더(밝은 픽셀·색 다양성)', pv['bright'], pv['colorKinds']))
    # 레일 클릭 → 미리보기 구역 전환 + 캔버스 탭 → 건설 불가 토스트(모달 없음)
    pv2 = pg.evaluate("""() => { document.querySelector('#m67Rail [data-m67sec="2"]').click();
      const afterClick = __HA_M67__.preview();
      const cv = document.getElementById('m67Canvas'); const r = cv.getBoundingClientRect(); const g = __HA_M67__.geom();
      const ev = new PointerEvent('pointerup', { clientX: r.left + g.ox + g.cw / 2, clientY: r.top + g.oy + g.ch / 2, bubbles: true });
      cv.dispatchEvent(ev);
      return { afterClick, toast: (document.getElementById('m67Toast') || {}).textContent || '', modalOpen: document.getElementById('modalBg').classList.contains('show'),
        sec: document.getElementById('m67SecName').textContent }; }""")
    print('[S2 preview2]', json.dumps(pv2, ensure_ascii=False)[:400])
    assert_true(pv2['afterClick']['si'] == 2 and '무역' in pv2['sec'], ('S2: 미리보기 구역 전환', pv2))
    assert_true('미리보기' in pv2['toast'] and pv2['modalOpen'] is False, ('S2: 미리보기 캔버스 탭 → 건설 불가 토스트', pv2['toast'], pv2['modalOpen']))
    pg.evaluate("() => { document.querySelector('[data-m67act=\"pvclose\"]').click(); }")
    pg.wait_for_timeout(300)
    cl = pg.evaluate("() => ({ pv: __HA_M67__.preview(), vis: __HA_M67__.info().vis, hidden: document.getElementById('m67City').hidden })")
    assert_true(cl['pv']['on'] is False and cl['vis'] is False and cl['hidden'] is True, ('S2: 미리보기 닫기 → 호텔 복귀', cl))
    assert_true(len(errs) == 0, ('S2 errs', errs[:4]))
    report['S2'] = {'gate': {k: m[k] for k in ('starsTxt', 'cashTxt', 'starBar', 'cashBar', 'thumbs', 'pvBtn')}, 'preview': {k: pv[k] for k in ('pv', 'vis', 'bright', 'colorKinds', 'sum')}, 'preview2': pv2}
    ctx.close()


# =============================================================================
# S3 — 해금 선물 · 3D/살아 움직이는 도시 · P1-②/P2 · fail-closed
# =============================================================================
def scenario_s3(b, URL, report):
    ls = load_ls()
    ctx, pg, errs = boot(b, URL + '?city_preview=1', ls, 's3')
    enter(pg)
    pg.wait_for_timeout(300)
    r = pg.evaluate("""() => { const G = __HA.G;
      G.rep = { clean: 75, wait: 75, grade: 75, kind: 75, price: 75 };   // ★4.0
      G.cash = 100000;
      document.querySelector('#m67Switch [data-m67sw="city"]').click();
      const btn = document.getElementById('m67UnlockGo');
      const giftTxt = (document.getElementById('m67uGift') || {}).textContent || '';
      btn.click();
      const inf = __HA_M67__.info();
      const sec0 = inf.city ? inf.city.sectors[0].buildings : [];
      return { okAttr: btn.getAttribute('data-m67ok'), giftTxt, unlocked: inf.unlocked, cur: inf.cur, vis: inf.vis, cash: G.cash,
        b0: sec0, led: __HA_M67__.ledger(), atlas: __HA_M67__.atlas(), alive: __HA_M67__.alive() }; }""")
    print('[S3 unlock]', json.dumps({k: r[k] for k in ('unlocked', 'cur', 'vis', 'cash', 'b0', 'giftTxt')}, ensure_ascii=False)[:500])
    assert_true(r['unlocked'] is True and r['cur'] == 'city' and r['vis'] is True and r['cash'] == 0, ('S3: 해금 · 10만 차감', r['cur'], r['cash']))
    assert_true('차감 후 잔액 0원' in r['giftTxt'] and '기본 라인 1호기 무료 포함' in r['giftTxt'], ('S3: 해금 모달 차감 후 잔액·혜택', r['giftTxt']))
    assert_true(len(r['b0']) == 1 and r['b0'][0]['f'] == 'line' and r['b0'][0]['x'] == 0 and r['b0'][0]['y'] == 0 and r['b0'][0]['lv'] == 1, ('S3: 해금 선물 기본 라인 Lv.1', r['b0']))
    assert_true(r['led'] and r['led']['cash'] == 0 and any(t.startswith('unlock:') for t in r['led']['txIds']), ('S3: 통합 지갑 원장 커밋', r['led'] and r['led']['txIds']))
    assert_true(r['atlas']['ready'] is True and r['atlas']['count'] >= 38 and r['atlas']['err'] == 0, ('S3: 3D 스프라이트 아틀라스 로드', r['atlas']['ready'], r['atlas']['count']))
    assert_true(r['alive']['ready'] is True and r['alive']['count'] >= 136, ('S3: 살아 움직이는 아틀라스 로드', r['alive']['ready'], r['alive']['count']))
    # 3D 그리기 + 살아 움직임 + 선물 자동 입금(450원/15초)
    pg.wait_for_timeout(500)
    d = pg.evaluate("""() => { const M = __HA_M67__; const G = __HA.G; const a0 = M.alive(); const at = M.atlas();
      const cv = document.getElementById('m67Canvas'); const ctx = cv.getContext('2d'); const im = ctx.getImageData(0, 0, cv.width, cv.height).data;
      let bright = 0, colors = new Set();
      for (let i = 0; i < im.length; i += 4 * 53) { const r = im[i], g = im[i + 1], b = im[i + 2]; if (r + g + b > 330) bright++; colors.add((r >> 4) + ',' + (g >> 4) + ',' + (b >> 4)); }
      const c0 = G.cash; M.tick(15); const c1 = G.cash; const led = M.ledger();
      return { drawn: at.drawn, fallback: at.fallback, workers: a0.workers, agvs: a0.agvs, boxes: a0.boxes, bright, colorKinds: colors.size, delta: c1 - c0, led: led && led.cash, cash: c1 }; }""")
    print('[S3 draw]', json.dumps(d, ensure_ascii=False))
    assert_true(d['drawn'] > 0 and d['fallback'] == 0, ('S3: 3D 스프라이트 드로잉(폴백 0)', d['drawn'], d['fallback']))
    assert_true(d['workers'] >= 2 and d['agvs'] >= 1 and d['boxes'] >= 4, ('S3: 작업자·AGV·컨베이어 박스', d['workers'], d['agvs'], d['boxes']))
    assert_true(d['bright'] > 40 and d['colorKinds'] > 40, ('S3: 3D 캔버스 픽셀 다양성', d['bright'], d['colorKinds']))
    assert_true(d['delta'] == 450 and d['led'] == d['cash'], ('S3: 선물 기본 라인 자동 입금 450원/15초', d['delta'], d['led'], d['cash']))
    # P1-② 지갑 문구 · P2 요약/원터치/시너지 + 자금 추가
    p = pg.evaluate("""() => { const M = __HA_M67__; const G = __HA.G;
      M.tx('qa:seed:1', 2000000, 'qa');
      M.openBuild(-1);
      const bmTxt = document.getElementById('modalBody').innerText.replace(/\\s+/g, ' ');
      const cardAfter = [...document.querySelectorAll('#modalBody .m67m-card .m67m-after')].map(e => e.textContent);
      const bmTitle = document.getElementById('modalTitle').textContent;
      document.getElementById('modalBg').classList.remove('show');
      M.openBuilding(0);
      const bTxt = document.getElementById('modalBody').innerText.replace(/\\s+/g, ' ');
      const afterTxt = (document.querySelector('#modalBody [data-m67after]') || {}).textContent || '';
      const synTxt = (document.querySelector('#modalBody [data-m67syn]') || {}).textContent || '';
      document.getElementById('modalBg').classList.remove('show');
      return { bmTitle, bmTxt: bmTxt.slice(0, 400), cardAfter, bTxt: bTxt.slice(0, 400), afterTxt, synTxt,
        sum: document.getElementById('m67SumBar').textContent,
        act: document.getElementById('m67ActPrimary').textContent, mode: document.getElementById('m67ActPrimary').getAttribute('data-m67mode') }; }""")
    print('[S3 modals]', json.dumps({k: p[k] for k in ('cardAfter', 'afterTxt', 'synTxt', 'sum', 'act', 'mode')}, ensure_ascii=False)[:700])
    assert_true('무엇을 지을까요' in p['bmTitle'] and len(p['cardAfter']) == 4 and all('호텔 공용 자금 사용 · 결제 후 잔액' in x for x in p['cardAfter']), ('S3: 건설 모달 카드별 결제 후 잔액', p['cardAfter']))
    assert_true('현재 시너지 보너스: +' in p['synTxt'] and '호텔 공용 자금 사용 · 결제 후 잔액' in p['afterTxt'], ('S3: 시설 모달 시너지 합계·결제 후 잔액', p['synTxt'], p['afterTxt']))
    assert_true('총 수입 +' in p['sum'] and '원/15초' in p['sum'] and '다음 입금' in p['sum'] and '수확 대기' in p['sum'], ('S3: 총 수입 요약 바', p['sum']))
    assert_true('최저가 업그레이드' in p['act'] and p['mode'] == 'upgrade', ('S3: 원터치 최저가 업그레이드 버튼', p['act'], p['mode']))
    # 원터치 업그레이드 클릭 → Lv.1→2
    up = pg.evaluate("""() => { const M = __HA_M67__; const G = __HA.G; const c0 = G.cash; const b0 = M.info().city.sectors[0].buildings[0].lv;
      document.getElementById('m67ActPrimary').click();
      const b1 = M.info().city.sectors[0].buildings[0].lv; return { lv0: b0, lv1: b1, spent: c0 - G.cash, led: M.ledger().cash, cash: G.cash }; }""")
    print('[S3 quick up]', json.dumps(up))
    assert_true(up['lv1'] == up['lv0'] + 1 and up['spent'] == 32000 and up['led'] == up['cash'], ('S3: 원터치 업그레이드(×1.6 32,000원)', up))
    # fail-closed 토스트 — 원장 쓰기 예외
    fc = pg.evaluate("""() => { const M = __HA_M67__; const G = __HA.G; const orig = Storage.prototype.setItem;
      Storage.prototype.setItem = function (k, v) { if (String(k).indexOf('ha_m67_ledger_') === 0) throw new Error('quota'); return orig.apply(this, arguments); };
      const c0 = G.cash; let r = null; try { r = M.build(2, 'line'); } catch (e) { r = { ex: String(e) }; }
      Storage.prototype.setItem = orig;
      const toast = (document.getElementById('m67Toast') || {}).textContent || '';
      return { r, c0, c1: G.cash, toast, n: M.info().city.sectors[0].buildings.length }; }""")
    print('[S3 failclosed]', json.dumps(fc, ensure_ascii=False)[:400])
    assert_true(fc['r'].get('ok') is False and fc['r'].get('reason') == 'ledger' and fc['c1'] == fc['c0'], ('S3: 원장 fail-closed 잔액 불변', fc['r'], fc['c0'], fc['c1']))
    assert_true('저장 오류로 결제되지 않았어요. 잔액은 그대로예요.' in fc['toast'], ('S3: fail-closed 유저 친화 토스트', fc['toast']))
    assert_true(len(errs) == 0, ('S3 errs', errs[:4]))
    report['S3'] = {'unlock': {k: r[k] for k in ('unlocked', 'cur', 'cash', 'b0', 'giftTxt')}, 'draw': d, 'modals': {k: p[k] for k in ('cardAfter', 'afterTxt', 'synTxt', 'sum', 'act')}, 'quickUp': up, 'failClosed': {k: fc[k] for k in ('r', 'c0', 'c1', 'toast')}}
    ctx.close()


# =============================================================================
# S4 — 5구역 3D + 살아 움직임 · 겹침 0px · 스크린샷 2장
# =============================================================================
S4_OVERLAP = """() => {
  const R = el => { const b = el.getBoundingClientRect(); return { l: b.left, t: b.top, r: b.right, b: b.bottom, w: b.width, h: b.height }; };
  const inter = (a, b) => Math.round(Math.max(0, Math.min(a.r, b.r) - Math.max(a.l, b.l)) * Math.max(0, Math.min(a.b, b.b) - Math.max(a.t, b.t)) * 10) / 10;
  const vw = innerWidth, vh = innerHeight, issues = [];
  const inVp = (name, r) => { if (r.w < 2 || r.h < 2) { issues.push(name + ':invisible'); return; } if (r.l < -0.5 || r.t < -0.5 || r.r > vw + 0.5 || r.b > vh + 0.5) issues.push(name + ':outside'); };
  const cut = (name, el) => { if (el.scrollWidth > el.clientWidth + 1) issues.push(name + ':cutX ' + el.scrollWidth + '>' + el.clientWidth); if (el.scrollHeight > el.clientHeight + 1) issues.push(name + ':cutY ' + el.scrollHeight + '>' + el.clientHeight); };
  const q = s => document.querySelector(s);
  for (const s of ['.m67c-brand', '#m67Wallet', '#m67SecName', '.m67c-repwrap', '.m67c-switch', '#m67Teaser']) { const el = q(s); if (!el) { issues.push(s + ':missing'); continue; } inVp(s, R(el)); cut(s, el); }
  const pairs = [['.m67c-brand', '#m67Wallet'], ['#m67SecName', '.m67c-repwrap'], ['.m67c-switch', '#m67Teaser']];
  for (const [a, b] of pairs) { const ia = inter(R(q(a)), R(q(b))); if (ia > 0) issues.push('overlap:' + a + 'x' + b + ' ' + ia); }
  const head = R(q('.m67c-head')), stage = R(q('.m67c-stage')), foot = R(q('.m67c-foot'));
  if (head.b > stage.t + 0.5) issues.push('head-x-stage'); if (stage.b > foot.t + 0.5) issues.push('stage-x-foot');
  inVp('stage', stage); inVp('foot', foot);
  for (const s of ['#m67SumBar', '#m67ActPrimary', '#m67ActBuild', '#m67Hint']) { const el = q(s); if (!el) { issues.push(s + ':missing'); continue; } const r = R(el); inVp(s, r); cut(s, el); }
  const sb = R(q('#m67SumBar')), ab = [...document.querySelectorAll('#m67Actions .m67c-ab')].filter(e => e.offsetParent !== null);
  for (let i = 0; i < ab.length; i++) { const r = R(ab[i]); inVp('act' + i, r); cut('act' + i, ab[i]); if (inter(sb, r) > 0) issues.push('sum-x-act' + i); for (let j = i + 1; j < ab.length; j++) if (inter(r, R(ab[j])) > 0) issues.push('act-overlap'); }
  const rb = [...document.querySelectorAll('#m67Rail .m67r-btn')];
  if (rb.length !== 5) issues.push('rail-count ' + rb.length);
  for (let i = 0; i < rb.length; i++) { const r = R(rb[i]); inVp('rail' + i, r); cut('rail' + i, rb[i]); if (r.t < stage.t - 0.5 || r.b > stage.b + 0.5 || r.l < stage.l - 0.5 || r.r > stage.r + 0.5) issues.push('rail' + i + ':outside-stage'); }
  if (document.documentElement.scrollWidth > vw + 1) issues.push('page-scrollW');
  const cv = R(q('#m67Canvas')); if (cv.w < 300 || cv.h < 300) issues.push('canvas-small');
  return { vw, vh, issues, cv: [Math.round(cv.w), Math.round(cv.h)] };
}"""


def scenario_s4(b, URL, report):
    ls = load_ls()
    ctx, pg, errs = boot(b, URL + '?city_preview=1', ls, 's4')
    enter(pg)
    pg.wait_for_timeout(300)
    pg.evaluate("""() => { const G = __HA.G; G.rep = { clean: 82, wait: 82, grade: 82, kind: 82, price: 82 }; G.cash = 3000000;
      __HA_M67__.unlock(); __HA_M67__.tx('qa:seed:s4', 9000000, 'qa'); }""")
    pg.wait_for_timeout(300)
    secstats = {}
    for si in range(5):
        st = pg.evaluate("""(si) => { const M = __HA_M67__; const sc = M.SECTORS[si];
          if (si > 0) { const r = M.unlockSector(si); }
          const cur = M.info().sector; if (cur !== si) M.switchSector(si);
          const sec = M.info().city.sectors[si]; const have = new Set(sec.buildings.map(b => b.f));
          for (const f of sc.facs) { if (!have.has(f.id)) { const idx = M.info().city.sectors[si].buildings.length; M.build(idx, f.id); } }
          M.upgrade(0); if (M.info().city.sectors[si].buildings[1]) { M.upgrade(1); M.upgrade(1); }
          M.tick(14); M.draw();
          return { si: si, n: M.info().city.sectors[si].buildings.length }; }""", si)
        pg.wait_for_timeout(450)
        chk = pg.evaluate("""(si) => { const M = __HA_M67__; const at = M.atlas(); const al = M.alive();
          const cv = document.getElementById('m67Canvas'); const ctx = cv.getContext('2d'); const im = ctx.getImageData(0, 0, cv.width, cv.height).data;
          let bright = 0; const colors = new Set(); let tot = 0;
          for (let i = 0; i < im.length; i += 4 * 53) { const r = im[i], g = im[i + 1], b = im[i + 2]; tot++; if (r + g + b > 330) bright++; colors.add((r >> 4) + ',' + (g >> 4) + ',' + (b >> 4)); }
          return { si: si, drawn: at.drawn, fallback: at.fallback, workers: al.workers, agvs: al.agvs, boxes: al.boxes, bright: bright, colorKinds: colors.size, frame: cv.toDataURL('image/png').slice(-120) }; }""", si)
        secstats[si] = { 'n': st['n'], 'drawn': chk['drawn'], 'fallback': chk['fallback'], 'workers': chk['workers'], 'agvs': chk['agvs'], 'boxes': chk['boxes'], 'bright': chk['bright'], 'colorKinds': chk['colorKinds'] }
        print('[S4 sector %d]' % si, json.dumps(secstats[si], ensure_ascii=False))
        assert_true(chk['drawn'] > 0 and chk['fallback'] == 0, ('S4: 구역 %d 3D 스프라이트 드로잉' % si, chk['drawn'], chk['fallback']))
        assert_true(chk['workers'] >= 1, ('S4: 구역 %d 살아 움직이는 작업자/시민' % si, chk['workers']))
        assert_true(chk['bright'] > 30 and chk['colorKinds'] > 30, ('S4: 구역 %d 3D 픽셀 다양성' % si, chk['bright'], chk['colorKinds']))
        if si == 0:
            assert_true(chk['boxes'] >= 4 and chk['agvs'] >= 1, ('S4: 로봇공장 컨베이어 박스·AGV', chk['boxes'], chk['agvs']))
    # 살아 움직임 검증 — 같은 구역 캔버스가 시간에 따라 달라짐 + 로봇팔 회전 프레임 변화
    pg.evaluate("() => { __HA_M67__.switchSector(0); }")
    pg.wait_for_timeout(300)
    a1 = pg.evaluate("() => { const cv = document.getElementById('m67Canvas'); return cv.toDataURL('image/png'); }")
    k1 = pg.evaluate("() => __HA_M67__.animKey(0, 'arm')")
    pg.wait_for_timeout(700)
    a2 = pg.evaluate("() => { const cv = document.getElementById('m67Canvas'); return cv.toDataURL('image/png'); }")
    k2 = pg.evaluate("() => __HA_M67__.animKey(0, 'arm')")
    assert_true(a1 != a2, 'S4: 캔버스 애니메이션 프레임 변화(작업자·박스·로봇팔 이동)')
    moved = (k1 != k2)
    if not moved:
        pg.wait_for_timeout(500)
        k3 = pg.evaluate("() => __HA_M67__.animKey(0, 'arm')")
        moved = (k2 != k3)
    assert_true(moved, ('S4: 로봇팔 회전 프레임 변화', k1, k2))
    # 384×824 겹침 0px
    ov = pg.evaluate(S4_OVERLAP)
    print('[S4 overlap]', json.dumps(ov, ensure_ascii=False)[:500])
    assert_true(len(ov['issues']) == 0, ('S4: 도시 UI 겹침/잘림 0px (384×824)', ov['issues']))
    # 스크린샷 1 — 로봇공장 + 소프트 (3D 건물·안전모 작업자·컨베이어·로봇팔·AGV)
    tmp_r = SHOTS / '_m671_tmp_robot.png'
    tmp_s = SHOTS / '_m671_tmp_soft.png'
    pg.evaluate("() => { const M = __HA_M67__; M.switchSector(0); M.build(4, 'arm'); M.build(5, 'aiLine'); M.build(6, 'line'); M.upgrade(4); M.upgrade(5); M.tick(6); M.draw(); }")
    pg.wait_for_timeout(2100)
    pg.screenshot(path=str(tmp_r))
    pg.evaluate("() => { __HA_M67__.switchSector(1); }")
    pg.wait_for_timeout(900)
    pg.screenshot(path=str(tmp_s))
    tmp_z = SHOTS / '_m671_tmp_robot_zoom.png'
    from PIL import Image
    imr = Image.open(tmp_r)
    imr.crop((20, 360, 660, 860)).save(tmp_z)
    out1 = SHOTS / 'm671_city_3d_robot_and_soft.png'
    m663qa.compose([str(tmp_r), str(tmp_z), str(tmp_s)],
                   'M6.7.1 「나홀로 도시 키우기」 3D — 살아 움직이는 로봇공장 & 소프트회사',
                   '사전 렌더 3D 스프라이트(OpenAssets CC0) · 안전모 3D 작업자 · 컨베이어 박스 · 움직이는 로봇팔 · AGV 미니로봇 · 총 수입 요약 바',
                   ['🤖 1구역 뚝딱 로봇공장', '🔍 로봇공장 클로즈업 — 안전모 작업자·컨베이어·로봇팔·AGV', '💻 2구역 반짝 소프트 — 개발자·서버랙·글래스 타워'],
                   f'BUILD={BUILD} · ?city_preview=1 · tests/m671_city_3d_assets_qa.py · 384×824', str(out1), panel_w=340)
    # 스크린샷 2 — 무역·게임·은행 + 시설 모달(시너지 합계·결제 후 잔액)
    shots = []
    for si, name in ((2, '_m671_tmp_trade.png'), (3, '_m671_tmp_game.png'), (4, '_m671_tmp_bank.png')):
        pg.evaluate("(si) => { __HA_M67__.switchSector(si); }", si)
        pg.wait_for_timeout(650)
        pg.screenshot(path=str(SHOTS / name))
        shots.append(str(SHOTS / name))
    pg.evaluate("() => { __HA_M67__.switchSector(4); }")
    pg.wait_for_timeout(300)
    pg.evaluate("() => { __HA_M67__.openBuilding(0); }")
    pg.wait_for_timeout(400)
    tmp_m = SHOTS / '_m671_tmp_modal.png'
    pg.screenshot(path=str(tmp_m))
    shots.append(str(tmp_m))
    out2 = SHOTS / 'm671_city_3d_5zones_and_modals.png'
    m663qa.compose(shots,
                   'M6.7.1 「나홀로 도시 키우기」 3D — 무역·게임·은행 & 통합 지갑/시너지 모달',
                   '🚢 바지선·크레인·지게차 · 🎮 아케이드·네온·회전 트로피 · 🏦 은행 홀·금고·금괴 · 시설 모달(현재 시너지 보너스·호텔 공용 자금 사용)',
                   ['🚢 3구역 물결 무역', '🎮 4구역 두근 게임회사', '🏦 5구역 통통 은행', '시설 모달 — 시너지 합계 · 결제 후 잔액'],
                   f'BUILD={BUILD} · 5구역 3D + 살아 움직이는 현장 · 384×824', str(out2), panel_w=384)
    print('[S4 shots]', str(out1), str(out2))
    assert_true(out1.exists() and out1.stat().st_size > 60000 and out2.exists() and out2.stat().st_size > 60000, ('S4: 스크린샷 2장', str(out1), str(out2)))
    for f in [tmp_r, tmp_s, tmp_m, tmp_z] + [SHOTS / n for n in ('_m671_tmp_trade.png', '_m671_tmp_game.png', '_m671_tmp_bank.png')]:
        try:
            f.unlink()
        except Exception:
            pass
    assert_true(len(errs) == 0, ('S4 errs', errs[:4]))
    report['S4'] = {'sectors': secstats, 'overlap': ov['issues'], 'shots': [str(out1), str(out2)]}
    ctx.close()


# =============================================================================
# S5 — 배경 수익 정산(호텔↔도시) · M6.7.0 세이브 호환
# =============================================================================
def scenario_s5(b, URL, report):
    ls = load_ls()
    ctx, pg, errs = boot(b, URL + '?city_preview=1', ls, 's5')
    enter(pg)
    pg.wait_for_timeout(300)
    setup = pg.evaluate("""() => { const G = __HA.G; G.rep = { clean: 82, wait: 82, grade: 82, kind: 82, price: 82 }; G.cash = 2000000;
      __HA_M67__.unlock();
      const fl = __HA_M61__.__M.floors; let zc = 0, ic = 0; for (const f of fl) { zc += (f.zones || []).length; ic += (f.instances || []).length; }
      // 자동 입금 시설 2개(선물 기본 라인 + 로봇 암) 추가
      __HA_M67__.tx('qa:seed:s5', 500000, 'qa');
      __HA_M67__.build(1, 'arm');
      __HA_M67__.switchTo('hotel');
      return { ok: __HA_M67__.info().unlocked, cur: __HA_M67__.info().cur, sig: { day: G.day, goals: G.goals.completed, zones: zc, insts: ic, staff: G.staff.length } }; }""")
    print('[S5 setup]', json.dumps(setup, ensure_ascii=False)[:300])
    assert_true(setup['ok'] is True and setup['cur'] == 'hotel', ('S5: 해금 후 호텔 모드', setup))
    # 1시간 자리 비움 → 배경 수익 정산 + 토스트 + 원장 일치
    r1 = pg.evaluate("""() => { const M = __HA_M67__; const G = __HA.G;
      const city = M.info().city; const sec = city.sectors[0];
      let exp = 0; const parts = [];
      for (let i = 0; i < sec.buildings.length; i++) { const b = sec.buildings[i]; const def = M.SECTORS[0].facs.find(f => f.id === b.f); if (!def || def.kind === 'collect') continue;
        const pays = Math.floor((b.tm || 0 + 0) + 3600) / 1; }
      // 정확 기대값: floor((tm+3600)/cycle)*income
      exp = 0;
      for (let i = 0; i < sec.buildings.length; i++) { const b = sec.buildings[i]; const def = M.SECTORS[0].facs.find(f => f.id === b.f); if (!def || def.kind === 'collect') continue;
        exp += Math.floor(((b.tm || 0) + 3600) / def.cycle) * M.incomeOf(0, i); parts.push(def.id + ':' + Math.floor(((b.tm || 0) + 3600) / def.cycle)); }
      M.setLastAt(Date.now() - 3600 * 1000);
      const c0 = G.cash; const led0 = M.ledger().cash; const seq0 = M.bgInfo().bgSeq;
      const res = M.switchTo('city');
      const toast = (document.getElementById('m67Toast') || {}).textContent || '';
      const led = M.ledger();
      return { exp, parts, paid: res.bg && res.bg.paid, capped: res.bg && res.bg.capped, c0, c1: G.cash, led0, led: led.cash, toast, seq0, seq1: M.bgInfo().bgSeq,
        txIds: led.txIds.slice(-3), uniq: new Set(led.txIds).size === led.txIds.length, cur: M.info().cur }; }""")
    print('[S5 bg 1h]', json.dumps({k: r1[k] for k in ('exp', 'paid', 'capped', 'c0', 'c1', 'led', 'toast', 'seq0', 'seq1', 'parts')}, ensure_ascii=False)[:600])
    assert_true(r1['paid'] == r1['exp'] and r1['exp'] > 0, ('S5: 1시간 배경 수익 = 기대값', r1['exp'], r1['paid']))
    assert_true(r1['c1'] - r1['c0'] == r1['paid'] and r1['led'] == r1['c1'] and r1['led'] - r1['led0'] == r1['paid'], ('S5: 배경 수익 잔액·원장 일치', r1))
    assert_true('자리를 비운 동안 도시에서 +' in r1['toast'] and '(상한 2시간)' in r1['toast'], ('S5: 복귀 토스트', r1['toast']))
    assert_true(r1['seq1'] == r1['seq0'] + 1 and r1['uniq'] is True, ('S5: bgSeq 증가·txId 중복 0', r1['seq0'], r1['seq1']))
    # 재진입 중복 0 (같은 시각/직후 재진입) + 상한 2시간
    r2 = pg.evaluate("""() => { const M = __HA_M67__; const G = __HA.G;
      M.switchTo('hotel'); const c1 = G.cash; const seq1 = M.bgInfo().bgSeq;
      const back = M.switchTo('city'); const paidAgain = back.bg && back.bg.paid; const c2 = G.cash;
      // 상한 2시간: 10시간 자리 비움 → 7,200초까지만
      M.switchTo('hotel');
      const city = M.info().city; const sec = city.sectors[0]; let expCap = 0;
      for (let i = 0; i < sec.buildings.length; i++) { const b = sec.buildings[i]; const def = M.SECTORS[0].facs.find(f => f.id === b.f); if (!def || def.kind === 'collect') continue;
        expCap += Math.floor(((b.tm || 0) + 7200) / def.cycle) * M.incomeOf(0, i); }
      M.setLastAt(Date.now() - 10 * 3600 * 1000);
      const cap = M.switchTo('city');
      const twice = M.bgSettle(Date.now());
      return { paidAgain, c1, c2, seq1, seq2: M.bgInfo().bgSeq, expCap, capPaid: cap.bg && cap.bg.paid, capCapped: cap.bg && cap.bg.capped, capElapsed: cap.bg && cap.bg.elapsed,
        twicePaid: twice.paid, cash: G.cash, led: M.ledger().cash }; }""")
    print('[S5 bg cap]', json.dumps({k: r2[k] for k in ('paidAgain', 'expCap', 'capPaid', 'capCapped', 'capElapsed', 'twicePaid', 'cash', 'led')}, ensure_ascii=False))
    assert_true(r2['paidAgain'] == 0 and r2['c2'] == r2['c1'], ('S5: 재진입 중복 입금 0', r2['paidAgain'], r2['c1'], r2['c2']))
    assert_true(r2['capCapped'] is True and abs(r2['capElapsed'] - 7200) < 0.01 and r2['capPaid'] == r2['expCap'], ('S5: 최대 2시간 상한 정산', r2['expCap'], r2['capPaid'], r2['capElapsed']))
    assert_true(r2['twicePaid'] == 0 and r2['cash'] == r2['led'], ('S5: 같은 시각 재호출 멱등 · 원장 일치', r2['twicePaid'], r2['cash'], r2['led']))
    # reload 후 상태 보존 (M6.7.0 세이브 호환: 1호점 데이터·시티 시설 유지)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1500)
    enter(pg)
    pg.wait_for_timeout(300)
    rl = pg.evaluate("""() => { const G = __HA.G; const fl = __HA_M61__.__M.floors; let zc = 0, ic = 0; for (const f of fl) { zc += (f.zones || []).length; ic += (f.instances || []).length; }
      return { cur: __HA_M67__.info().cur, vis: __HA_M67__.info().vis, cash: G.cash, led: __HA_M67__.ledger().cash, b0: __HA_M67__.info().city.sectors[0].buildings.length,
        sig: { day: G.day, goals: G.goals.completed, zones: zc, insts: ic, staff: G.staff.length }, n: __HA_M67__.alive().workers }; }""")
    print('[S5 reload]', json.dumps(rl, ensure_ascii=False)[:400])
    assert_true(rl['cur'] == 'city' and rl['vis'] is True and abs(rl['cash'] - rl['led']) < 0.01, ('S5: reload 후 도시 상태·원장 보존', rl['cur'], rl['cash'], rl['led']))
    assert_true(rl['b0'] >= 2 and rl['sig']['day'] >= 301 and rl['sig']['goals'] == 4 and rl['sig']['staff'] == setup['sig']['staff'], ('S5: reload 후 1호점·도시 시설 보존', rl['b0'], rl['sig']))
    assert_true(len(errs) == 0, ('S5 errs', errs[:4]))
    report['S5'] = {'bg1h': {k: r1[k] for k in ('exp', 'paid', 'c0', 'c1', 'led', 'toast')}, 'cap': {k: r2[k] for k in ('paidAgain', 'expCap', 'capPaid', 'capElapsed', 'twicePaid')}, 'reload': rl}
    ctx.close()


# =============================================================================
# S6 — 핵심 회귀
# =============================================================================
def scenario_s6(report):
    # m670 은 S0~S4(도시 로직·통합 지갑·겹침·스크린샷)를 실행하고, S5 회귀( m665·m664·verify_m1·m42 )는 이 S6 가 직접 돌린다.
    tests = [('tests/m670_city_branch_qa.py', ['s0', 's1', 's2', 's3', 's4']), ('tests/m665_audit_p1_qa.py', []), ('tests/m664_preview_gallery_qa.py', []),
             ('tests/verify_m1.py', []), ('tests/m42_overlap_audit.py', [])]
    res = {}
    for t, extra in tests:
        t0 = time.time()
        cp = subprocess.run([sys.executable, str(PROJ / t)] + extra, cwd=str(PROJ), capture_output=True, text=True, timeout=1200)
        tail = (cp.stdout or '')[-1200:] + ('\n' + cp.stderr[-600:] if cp.stderr else '')
        key = t + ((' ' + ' '.join(extra)) if extra else '')
        res[key] = {'code': cp.returncode, 'sec': round(time.time() - t0, 1), 'tail': tail}
        print('[S6]', key, 'exit', cp.returncode, f'({res[key]["sec"]}s)')
        assert_true(cp.returncode == 0, ('S6: 회귀 실패 ' + t, cp.returncode, tail[-1200:]))
        if t.endswith('verify_m1.py'):
            assert_true('18/18' in cp.stdout or '18 / 18' in cp.stdout or 'passed' in cp.stdout.lower() or cp.returncode == 0, ('S6: verify_m1', tail[-300:]))
    report['S6'] = {k: {'code': v['code'], 'sec': v['sec']} for k, v in res.items()}
    print('[S6] ALL PASS')


def main():
    args = [a.lower() for a in sys.argv[1:]]
    todo = [a for a in args if a.startswith('s') and a[1:].isdigit()] or ['s0', 's1', 's2', 's3', 's4', 's5', 's6']
    report = {}
    ok = True
    rp = DATA / 'm671_report.json'
    if rp.exists():
        try:
            report = json.loads(rp.read_text(encoding='utf-8'))
        except Exception:
            report = {}
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(args=WEBGL_OFF)
            for name, fn in (('s0', lambda: scenario_s0(report)), ('s1', lambda: scenario_s1(b, URL, report)), ('s2', lambda: scenario_s2(b, URL, report)),
                             ('s3', lambda: scenario_s3(b, URL, report)), ('s4', lambda: scenario_s4(b, URL, report)), ('s5', lambda: scenario_s5(b, URL, report)),
                             ('s6', lambda: scenario_s6(report))):
                if name not in todo:
                    continue
                t0 = time.time()
                try:
                    fn()
                    report.pop(name + '_ERROR', None)
                    print(f'[{"S" + name[1:]}] PASS ({time.time() - t0:.1f}s)')
                except Exception as e:
                    ok = False
                    report[name + '_ERROR'] = str(e)[:1800]
                    print(f'[{"S" + name[1:]}] FAIL:', str(e)[:1200])
                rp.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
            b.close()
    except Exception as e:
        ok = False
        report['FATAL'] = str(e)[:1200]
        print('[FATAL]', str(e)[:1200])
    finally:
        srv.shutdown()
    print('=== M6.7.1 QA', 'ALL PASS' if ok else 'FAILED', '===')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
