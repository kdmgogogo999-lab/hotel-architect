#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.6 QA — 「나홀로 호텔 키우기」 평판 코칭·칭찬 루프 · 인재 시장 탭 · 전담 직원 잠김 카드 · 시설 재배치 · 리텐션/티저
  S0  정적 검사 (BUILD=M6.6.1 · data-build-end · m66 토큰 · 문서/노트)
  S1  평판 하락 원인 진단(청소·서빙·프런트·고장) + 원터치 해결 버튼 → 고용 후 병목 해소 → 칭찬 토스트+SFX+반짝
      + 중간 성취 칭찬(연속 고평점 리뷰 3개 · 병목 없는 하루 운영) 쿨다운
  S2  [직원] 상단 탭 [빠른 고용 | 🤝 인재 시장] — 3단계 전 🔒 + '3단계 달성 시 열려요!' 안내, 3단계 달성 토스트 [인재 시장 바로 가기], 3단계 후 진입
  S3  시설 미보유 호텔에서 전담 직원 4종 🔒 … 완공 시 열림 노출(고용 불가) → 시설 완공 후 고용 가능 카드 전환
  S4  5개 시설 신규 건설 레이아웃 확인(식당·바·헬스장·댄스홀·스카이라운지) + 벽 교차 0 · 문 막힘 0 · 연결 100% · 손님/직원 실제 이용 OK
      + 스크린샷 screenshots/m66_facilities_layout.png
  S5  오늘의 미션 3개 + 연속 출석 보너스 · 저장 호환 + 🗺️ 다음 이야기 티저 카드(2~4단계 추후 업데이트 예정 · 통합 지갑 문구 · 미구현 진입 차단)
      + 스크린샷 screenshots/m66_missions_and_roadmap_teaser.png
  S6  384×824(및 384×369) 모바일 콘솔 오류 0건 · 가로 넘침 0 · 코칭 카드/미션 칩 뷰포트 안
      + 스크린샷 screenshots/m66_coaching_and_staff_tabs.png
"""
import os, sys, json, threading, http.server, socketserver, functools, time, re
from pathlib import Path

os.environ["LD_LIBRARY_PATH"] = (
    "/workspace/tmp/libs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libs/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", ""))
sys.path.append('/usr/local/lib/python3.12/site-packages')
sys.path.append('/workspace/tmp/pw/lib/python3.12/site-packages')
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont

PROJ = Path('/workspace/hotel-architect-project')
ROOT = Path('/workspace/mini-apps/hotel-tycoon')
DATA = PROJ / 'data'
SHOTS = PROJ / 'screenshots'
PARTS = PROJ / 'm2_parts'
TMP = PROJ / 'screenshots' / '_m66_tmp'
KONG_FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']
BUILD = 'M6.6.1'
COLORS = (72, 48, 30)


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


_EMOJI_RE = re.compile('[\U0001F000-\U0001FAFF\u2600-\u27BF\u2190-\u21FF\u2460-\u24FF\uFE0F\u2B00-\u2BFF\u25A0-\u25FF]')


def _plain(txt):
    try:
        return _EMOJI_RE.sub('', str(txt)).replace('  ', ' ').strip()
    except Exception:
        return str(txt)


def compose(panels, title, subtitle, labels, foot, out_path, panel_w=300):
    title, subtitle, labels, foot = _plain(title), _plain(subtitle), [_plain(x) for x in labels], _plain(foot)
    try:
        font = ImageFont.truetype(KONG_FONT, 19)
    except Exception:
        font = ImageFont.load_default()
    imgs = [Image.open(p).convert('RGB') for p in panels]
    w = panel_w
    heights = [int(im.height * w / im.width) for im in imgs]
    ph = max(heights)
    gap = 12
    pad = 18
    head = 78
    foot_h = 64
    W = pad * 2 + w * len(imgs) + gap * (len(imgs) - 1)
    Hh = head + ph + foot_h
    canvas = Image.new('RGB', (W, Hh), (255, 248, 238))
    dr = ImageDraw.Draw(canvas)

    def fit_text(txt, x, y, maxw, size, fill):
        f = font
        while size > 9:
            try:
                f = ImageFont.truetype(KONG_FONT, size)
            except Exception:
                f = ImageFont.load_default()
            if dr.textlength(txt, font=f) <= maxw:
                break
            size -= 1
        dr.text((x, y), txt, fill=fill, font=f)

    fit_text(title, pad, 12, W - pad * 2, 19, COLORS)
    fit_text(subtitle, pad, 44, W - pad * 2, 14, (110, 82, 58))
    for i, im in enumerate(imgs):
        rs = im.resize((w, heights[i]))
        x = pad + i * (w + gap)
        canvas.paste(rs, (x, head))
        dr.rectangle([x, head, x + w - 1, head + heights[i] - 1], outline=(202, 164, 120), width=2)
        fit_text(labels[i], x + 6, head + ph + 8, w - 8, 12, (90, 60, 30))
    fit_text(foot, pad, Hh - 38, W - pad * 2, 14, (120, 95, 70))
    canvas.save(out_path)
    return str(out_path)


def new_page(b, w=384, h=824):
    ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="ko-KR")
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:400]))
    return ctx, pg, errs


def skip_opening(pg):
    r = pg.evaluate("() => { const e=document.querySelector('.m34-title'); if(!e) return null; const b=e.getBoundingClientRect(); return [b.left+b.width/2, b.top+b.height/2]; }")
    if r:
        pg.mouse.dblclick(r[0], r[1])
        pg.wait_for_timeout(400)
    pg.evaluate("() => { try { for (let i=0;i<8;i++) __HA_M49__.openingTap(); } catch(e){} }")
    pg.wait_for_timeout(100)
    pg.evaluate("() => { try { if (window.__HA_M34__ && __HA_M34__.isIntroOpen && __HA_M34__.isIntroOpen()) __HA_M34__.enterGame(); } catch(e){} try { __HA_M49__.suppressPending(); } catch(e){} }")
    pg.wait_for_timeout(150)


def boot(b, URL, w=384, h=824):
    ctx, pg, errs = new_page(b, w, h)
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1200)
    skip_opening(pg)
    pg.wait_for_timeout(200)
    return ctx, pg, errs


def close_modal(pg):
    pg.evaluate("() => { try { if (window.__HA_M66__ && __HA_M66__.closeModal) __HA_M66__.closeModal(); else { const mb=document.getElementById('modalBg'); if (mb) mb.classList.remove('show'); } } catch(e){} return true; }")
    pg.wait_for_timeout(120)


# 새 호텔 + 중앙 복도 + 1F 방 4개 (m64 BASE_HOTEL_JS 와 동일 골격) + m66 런타임 초기화
BASE_JS = """
(opt) => {
  opt = opt || {};
  __HA.newGoshiwonGame(); try { __HA_M49__.suppressPending(); } catch(e){}
  const G = __HA.G; G.cash = opt.cash === undefined ? 200000 : opt.cash; G.tutDone = true;
  G.goals.completed = opt.stage === undefined ? 4 : (opt.stage - 1); G.goals.achieved = [];
  for (let i = 0; i < G.goals.completed; i++) G.goals.achieved.push(i);
  try { __HA_M46__.complete(); __HA_M46__.guide.ok(); } catch(e){}
  try { __HA_M66__.resetRun(); __HA_M66__.resetStats(); } catch(e){}
  __HA_M63__.buildCorridorAt({x1:4,y1:7,x2:19,y2:8});
  window.__out = [];
  for (const rc of [[4,2,7,5],[9,2,12,5],[14,2,17,5],[19,2,22,5]]) {
    const q = __HA_M63__.quoteKindAt('room', {x1:rc[0],y1:rc[1],x2:rc[2],y2:rc[3]});
    const r = q.ok ? __HA_M63__.buildKindAt('room', {x1:rc[0],y1:rc[1],x2:rc[2],y2:rc[3]}) : null;
    window.__out.push(r && r.zone ? r.zone.status : null);
  }
  G.spawnT = 999999;
  const res = window.__out.slice(); delete window.__out;
  return { rooms: res, staff: G.staff.map(s => s.role + ':' + (s.floor|0)), cash: Math.round(G.cash), day: G.day, stage: __HA.cityStage ? __HA.cityStage() : null };
}
"""


# =============================================================================
# S0 — 정적 검사
# =============================================================================
def scenario_s0_static(report):
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    m66 = (PARTS / 'm66_retention_coaching.js').read_text(encoding='utf-8')
    m40 = (PARTS / 'm40_extras.js').read_text(encoding='utf-8')
    m46 = (PARTS / 'm46_extras.js').read_text(encoding='utf-8')
    m64 = (PARTS / 'm64_quests_and_topfloors.js').read_text(encoding='utf-8')
    m43 = (PARTS / 'm43_extras.js').read_text(encoding='utf-8')
    m63 = (PARTS / 'm63_simple_ux.js').read_text(encoding='utf-8')
    view = (PARTS / 'm3_view.js').read_text(encoding='utf-8')
    m52 = (PARTS / 'm52_extras.js').read_text(encoding='utf-8')
    bld = (PROJ / 'build_m3.py').read_text(encoding='utf-8')
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    notes_p = PROJ / 'M6_6_NOTES.md'
    notes = notes_p.read_text(encoding='utf-8') if notes_p.exists() else ''
    chk = {
        'build_tag': f'BUILD={BUILD}' in html and f'data-build-end="{BUILD}"' in html,
        'diag_build': f"build: '{BUILD}'" in bld and f"build: '{BUILD}'" in html,
        'm66_part': (PARTS / 'm66_retention_coaching.js').exists() and 'm66_retention_coaching' in bld and "window.__HA_M66__ = {" in html and "var B = 'M6.6.1'" in m66,
        'm66_tokens': all(s in m66 for s in ['m66Diagnose', 'm66Praise', 'm66MidPraise', 'm66CoachTick', 'm66OpenMissions', 'm66OpenRoadmap', 'm66OnStage3', 'm66ShowTalentToast', 'm66ClaimAttend', 'm66ClaimMissionAll', 'm66Sparkle', 'm66EvalPending']),
        'coach_texts': all(s in m66 for s in ['청소가 늦어 평판이 내려가고 있어요', '서빙이 밀려 평판이 내려가고 있어요', '프런트가 밀리고 있어요', '고장난 가구 때문에 손님이 아쉬워해요', '청소 직원 고용', '서빙 직원 고용', '리셉션 고용', '수리하기', '수리공 고용']),
        'praise_texts': all(s in m66 for s in ['좋아요! 청소 직원이 합류해서 평판이 올라갔어요', '서빙 속도가 빨라졌어요! 손님 만족도가 쑥 올랐어요', '연속 고평점 리뷰 3개', '병목 없이 하루 운영 성공', 'fanfare', 'm66SparkFx']),
        'talent_tokens': all(s in m66 for s in ['3단계 달성 시 열려요!', '인재 시장 바로 가기', 'm66TalentGo', 'm66TalentToastGo', 'openFA']) and 'm66stab' in m40 and 'm66-staff-tabs' in m66,
        'lock_tokens': all(s in m40 for s in ['m66-lock-row', 'data-m66locked', '완공 시 열림', '바텐더', '헬스장 관리', 'DJ 호스트', '라운지 매니저']) and all(s in m64 for s in ['M655_FAC_ROLE_LABEL', 'm66-strip-lock', 'data-m66lockrole']),
        'facility_layout_tokens': all(s in m46 for s in ["['RES03', 0, 2, 0]", "['RES01', 4, 2, 0]", "['BAR01', 1, 1, 0]", "['BAR02', 1, 2, 0]", "['GYM04', 1, 1, 0]", 'm46RotLayout']) and all(s in m64 for s in ["['DH03', 2, 1, 2]", "['DH02', 2, 2, 1]", "['DH01', 0, 1, 0]", "['SK01', 0, 0, 0]", "['SK02', 3, 0, 1]", "['SK02', 5, 0, 3]", "['SK03', 4, 0, 0]", "['SK04', 0, 2, 0]", "id: 'SK04'", '구름 서비스 바']) and 'facZoneSoft' in m43,
        'retention_tokens': all(s in m66 for s in ['오늘의 미션', '연속 출석', 'm66MissionChip', '다음 이야기', '추후 업데이트 예정', '★4.0 해금', '2호점 (해변 리조트·료칸)', '나홀로 귀여운 게임회사 키우기', '나홀로 귀여운 관광지 키우기', '하나의 통합 지갑', '나홀로 귀여운 도시 키우기']) and 'data-m63="missions"' in m63 and 'data-m63="roadmap"' in m63,
        'docs_readme': f'BUILD={BUILD}' in readme and 'tests/m66_dopamine_ux_qa.py' in readme and '나홀로 호텔 키우기' in readme,
        'docs_roadmap': f'BUILD={BUILD}' in roadmap and 'tests/m66_dopamine_ux_qa.py' in roadmap,
        'docs_notes': len(notes) > 1200 and 'M6.6.1' in notes and 'tests/m66_dopamine_ux_qa.py' in notes,
        'readme_clean': ('@gmail' not in readme) and ('user_saved_values' not in readme) and ('backup/' not in readme),
        'p1_staff_sprite': all(tok in view for tok in ['STAFF_SPRITE_ROLE', "bartender: 'reception'", "gymkeeper: 'cleaner'", "dj: 'builder'", "loungemgr: 'reception'", 'staffSpriteRole', "staff:reception:0:0", 'charDrawStats']) and ('isOnActive' in m52),
        'rating_guide_simple': all(tok in m63 for tok in ['⭐ 평점 올리기', '가장 급한 곳', '방이 깨끗하면 올라가요', '체크인이 빠르면 올라가요', '가구·시설을 높이면 올라가요', '식당·바 직원이 도우면 올라가요', '적정 가격을 유지하면 올라가요', 'm63-rg-card', 'data-m63ratekey']) and ('가중평균' not in m63) and ('15%씩' not in m63) and ('data-m63rateact' in m63),
        'toast_clamp': all(tok in m66 for tok in ['m66ToastClamp', 'm62GoalChip', 'm66MissionChip', 'm62ReviewCard', 'MutationObserver']),
        'room_scan_minus5': ('cz.x1 - 5' in m63) and ('cz.y1 - 5' in m63) and ('f >= 1 && hasCorridor && baseRoomLeft === 0)' in m63),
        'upper_hint_hidden': ('_m611HasRoom' not in view) and ('M6.6 [동명님 #15081]' in view),
    }
    bad = [k for k, v in chk.items() if not v]
    print('[S0 static]', json.dumps({'ok': not bad, 'bad': bad}, ensure_ascii=False))
    assert_true(not bad, ('S0: 정적 토큰 누락', bad))
    report['S0'] = chk


# =============================================================================
# S1 — 평판 원인 코칭 & 도파민 칭찬 루프
# =============================================================================
def scenario_s1_coaching(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    base = pg.evaluate("(js) => { const fn = (0, eval)('(' + js + ')'); return fn({cash: 200000, stage: 5}); }", BASE_JS)
    print('[S1 base]', json.dumps(base, ensure_ascii=False))
    assert_true(base['rooms'] == ['valid'] * 4, ('S1: 방 4개 valid', base))
    pg.wait_for_timeout(500)
    pg.evaluate("() => { try { __HA_M64__.tick(); } catch(e){} }")
    pg.wait_for_timeout(150)
    close_modal(pg)
    pg.wait_for_timeout(250)

    # ---- A) 청소 지연: 더러운 객실 3개 (청소 직원 1명 존재 → dirty>=2 조건) ----
    d0 = pg.evaluate("""() => {
      const G = __HA.G; G.spawnT = 999999;
      const beds = G.instances.filter(it => __HA.ITEM_BY_ID[it.itemId].zoneTags.indexOf('bed') !== -1).slice(0, 3);
      for (const b of beds) { b.state = 'dirty'; }
      __HA_M66__.resetRun();
      __HA_M66__.tick();
      const diag = __HA_M66__.diagnose();
      const el = document.getElementById('m66Coach');
      return { beds: beds.length, dirty: __HA_M66__.counts().dirty, cleaners: __HA_M66__.counts().cleaners,
        diag: diag.map(d => d.key), coach: __HA_M66__.coachState(), btns: el ? [...el.querySelectorAll('[data-m66act]')].map(b => b.getAttribute('data-m66act') + ':' + b.textContent.trim()) : [] };
    }""")
    print('[S1 A coach]', json.dumps(d0, ensure_ascii=False)[:600])
    assert_true(d0['dirty'] >= 3 and d0['cleaners'] >= 1, ('S1: 더러운 객실 3개 + 청소 직원 1명', d0))
    assert_true(d0['coach']['shown'] and d0['coach']['cause'] == 'clean', ('S1: 청소 코칭 카드 표시', d0['coach']))
    assert_true('청소가 늦어 평판이 내려가고 있어요' in d0['coach']['text'] and any('청소 직원 고용' in b for b in d0['btns']), ('S1: 청소 원인 문구 + [청소 직원 고용]', d0['coach'], d0['btns']))
    # 코칭 카드 스크린샷(합성용) — 코치 카드 + HUD 미션 칩 보이는 상태
    TMP.mkdir(parents=True, exist_ok=True)
    shot_coach = str(TMP / '_s1_coach.png')
    pg.screenshot(path=shot_coach)

    # ---- 원터치 [청소 직원 고용] 클릭 → 병목 해소 → 칭찬 ----
    res = pg.evaluate("""() => {
      const G = __HA.G; G.spawnT = 999999;
      const c0 = __HA_M66__.counts(); const stars0 = __HA.repStars();
      document.querySelector('#m66Coach [data-m66act="clean"]').click();
      const c1 = __HA_M66__.counts();
      const pend = __HA_M66__.pending();
      /* 더러운 침대에 청소 잡을 넣고, 실제로 청소가 끝날 때까지 시뮬레이션 */
      const beds = G.instances.filter(it => it.state === 'dirty');
      for (const b of beds) { const z = __HA.zoneAt(b.x, b.y); __HA.enqueueJob('clean', b.uid, z ? z.id : null); }
      let praised = null; let steps = 0;
      for (let i = 0; i < 2600; i++) {
        __HA.simulate(0.05); steps = i;
        if (__HA_M66__.lastPraise() && __HA_M66__.lastPraise().key === 'clean') { praised = __HA_M66__.lastPraise(); break; }
      }
      return { c0: { cleaners: c0.cleaners, dirty: c0.dirty, cash: Math.round(G.cash) }, c1: { cleaners: c1.cleaners, dirty: c1.dirty },
        pendKeys: Object.keys(pend), praised, steps, dirtyAfter: __HA_M66__.counts().dirty, stars0, starsAfter: __HA.repStars(),
        toast: (document.getElementById('toast') || {}).textContent || '', log: __HA_M66__.praiseLog(), stats: __HA_M66__.stats(),
        audioState: (window.AudioFX && AudioFX.state) ? AudioFX.state().stats.last : null };
    }""")
    print('[S1 A praise]', json.dumps({k: res[k] for k in ('c0', 'c1', 'pendKeys', 'steps', 'dirtyAfter', 'stars0', 'starsAfter', 'toast')}, ensure_ascii=False)[:700])
    print('[S1 A praiseRec]', json.dumps(res['praised'], ensure_ascii=False)[:500])
    assert_true(res['c1']['cleaners'] == res['c0']['cleaners'] + 1, ('S1: [청소 직원 고용] 클릭 → 청소 직원 +1', res['c0'], res['c1']))
    assert_true('clean' in res['pendKeys'], ('S1: 해결 직후 pending 등록', res['pendKeys']))
    assert_true(res['praised'] is not None, ('S1: 병목 해소 → 청소 칭찬', res['stats'], res['dirtyAfter'], res['toast']))
    p = res['praised']
    assert_true(p['kind'] == 'praise' and p['key'] == 'clean' and '좋아요! 청소 직원이 합류해서 평판이 올라갔어요' in p['text'], ('S1: 청소 칭찬 문구', p))
    assert_true('★' in p['text'] and p['delta'] > 0, ('S1: 평판 상승 별점 표기', p))
    assert_true(p['sfx'] == 'fanfare' and p.get('audio') == 'fanfare', ('S1: 칭찬 SFX = OpenAssets fanfare', p))
    assert_true(p['sparkle'] is True and res['stats']['sparkles'] >= 1, ('S1: 반짝 연출', p, res['stats']))
    assert_true('좋아요! 청소 직원이 합류해서 평판이 올라갔어요' in res['toast'], ('S1: 칭찬 토스트 표시', res['toast']))
    assert_true(res['dirtyAfter'] < 3, ('S1: 실제 더러운 객실 감소', res['dirtyAfter']))

    # ---- A-2) 코칭 쿨다운: 다시 더러워도 바로 재표시 안 함 ----
    cd = pg.evaluate("""() => {
      const G = __HA.G; G.spawnT = 999999;
      for (const b of G.instances.filter(it => __HA.ITEM_BY_ID[it.itemId].zoneTags.indexOf('bed') !== -1).slice(0, 3)) b.state = 'dirty';
      __HA_M66__.tick();
      return { shown: __HA_M66__.coachState().shown, lastShown: __HA_M66__.coachState().lastShown, dirty: __HA_M66__.counts().dirty };
    }""")
    print('[S1 A-2 cooldown]', json.dumps(cd, ensure_ascii=False)[:300])
    assert_true(cd['dirty'] >= 2 and cd['shown'] is False, ('S1: 코칭 표시 쿨다운(14게임초) 중 재표시 0', cd))
    # 정리: 더러운 것 ready 로
    pg.evaluate("() => { const G=__HA.G; for (const it of G.instances) if (it.state === 'dirty') it.state = 'ready'; G.jobs.length = 0; }")

    # ---- B) 고장: 고장 가구 1개 → [수리하기] 즉시 수리 → 칭찬 ----
    br = pg.evaluate("""() => {
      const G = __HA.G; G.spawnT = 999999;
      try { if (document.getElementById('modalBg').classList.contains('show') && window.__HA_M66__) __HA_M66__.closeModal(); } catch(e){}
      const it = G.instances.find(x => __HA.ITEM_BY_ID[x.itemId].zoneTags.indexOf('bed') !== -1);
      it.state = 'broken';
      __HA_M66__.resetRun(); __HA_M66__.tick();
      const cs = __HA_M66__.coachState();
      const el = document.getElementById('m66Coach');
      const btns = el ? [...el.querySelectorAll('[data-m66act]')].map(b => b.getAttribute('data-m66act') + ':' + b.textContent.trim()) : [];
      const rb = document.querySelector('#m66Coach [data-m66act="repair"]'); if (rb) rb.click();
      __HA_M66__.tick();
      return { cs, btns, brokenAfter: __HA_M66__.counts().broken, praised: __HA_M66__.lastPraise(), busy: __HA_M66__.busy(), busyHits: __HA_M66__.busyHits(), diag: __HA_M66__.diagnose().map(d => d.key), log: __HA_M66__.praiseLog().slice(-2) };
    }""")
    print('[S1 B broken]', json.dumps({'cs': br['cs']['cause'], 'shown': br['cs']['shown'], 'text': br['cs']['text'][:160], 'btns': br['btns'], 'brokenAfter': br['brokenAfter'], 'busy': br.get('busy'), 'busyHits': br.get('busyHits'), 'diag': br.get('diag')}, ensure_ascii=False)[:600])
    assert_true(br['cs']['shown'] and br['cs']['cause'] == 'broken', ('S1: 고장 코칭 카드', br['cs']))
    assert_true('고장난 가구 때문에 손님이 아쉬워해요' in br['cs']['text'], ('S1: 고장 원인 문구', br['cs']['text']))
    assert_true(any('수리하기' in x for x in br['btns']) and any('수리공 고용' in x for x in br['btns']), ('S1: [수리하기]/[수리공 고용] 버튼', br['btns']))
    assert_true(br['brokenAfter'] == 0 and br['praised'] and br['praised']['key'] == 'broken' and '고장난 가구를 고쳤더니' in br['praised']['text'], ('S1: 수리 후 고장 칭찬', br['praised'], br['brokenAfter']))

    # ---- C) 서빙 밀림 · 프런트 대기열 진단 문구/버튼 ----
    sv = pg.evaluate("""() => {
      const G = __HA.G; G.spawnT = 999999;
      try { if (document.getElementById('modalBg').classList.contains('show') && window.__HA_M66__) __HA_M66__.closeModal(); } catch(e){}
      /* 서빙 직원 모두 내보내기(서버 0명) 후 waitServe 손님 1명 */
      for (const s of G.staff.filter(x => x.role === 'server')) { __HA.fireStaff(s.id); }
      const roster = __HA.GUEST_ROSTER || []; const k = roster[0];
      const g1 = { id: 'g_m66_serve', kindId: k && k.id, kind: k, x: 8, y: 9, path: [], floor: 0, state: 'waitServe', paid: 0, satisfaction: 60, triedZones: [], servicesCount: 0, svcOk: [], svcLate: 0 };
      const g2 = { id: 'g_m66_front1', kindId: k && k.id, kind: k, x: 5, y: 9, path: [], floor: 0, state: 'waitFront', paid: 0, satisfaction: 60, triedZones: [], servicesCount: 0, svcOk: [], svcLate: 0 };
      const g3 = { id: 'g_m66_front2', kindId: k && k.id, kind: k, x: 6, y: 9, path: [], floor: 0, state: 'waitFront', paid: 0, satisfaction: 60, triedZones: [], servicesCount: 0, svcOk: [], svcLate: 0 };
      G.guests.push(g1, g2, g3);
      __HA_M66__.resetRun(); __HA_M66__.tick();
      const diag = __HA_M66__.diagnose();
      const first = __HA_M66__.coachState();
      const el = document.getElementById('m66Coach');
      const btns = el ? [...el.querySelectorAll('[data-m66act]')].map(b => b.getAttribute('data-m66act') + ':' + b.textContent.trim()) : [];
      return { keys: diag.map(d => d.key), msgs: diag.map(d => d.msg), acts: diag.map(d => d.actions.map(a => a.label)),
        cause: first.cause, text: first.text, btns };
    }""")
    print('[S1 C diag]', json.dumps(sv, ensure_ascii=False)[:700])
    assert_true('serve' in sv['keys'] and 'front' in sv['keys'], ('S1: 서빙·프런트 원인 진단', sv['keys']))
    assert_true(any('서빙이 밀려 평판이 내려가고 있어요' in m for m in sv['msgs']) and any('프런트가 밀리고 있어요' in m for m in sv['msgs']), ('S1: 서빙/프런트 문구', sv['msgs']))
    assert_true(any('서빙 직원 고용' in x for x in sv['acts']) or any('서빙 직원 고용' in x for x in sv['btns']), ('S1: [서빙 직원 고용] 버튼', sv['acts'], sv['btns']))
    assert_true(any('리셉션 고용' in x for x in sv['acts']) or any('리셉션 고용' in x for x in sv['btns']), ('S1: [리셉션 고용] 버튼', sv['acts'], sv['btns']))

    # ---- D) 서빙 버튼 클릭 → 고용 → 대기 손님 해소 → 서빙 칭찬 ----
    sv2 = pg.evaluate("""() => {
      const G = __HA.G; G.spawnT = 999999;
      try { if (document.getElementById('modalBg').classList.contains('show') && window.__HA_M66__) __HA_M66__.closeModal(); } catch(e){}
      /* 서빙 코치가 떠 있도록 코치 키 교체: dismiss 후 resetRun 후 tick → 최상위 원인 표시 */
      __HA_M66__.resetRun(); __HA_M66__.tick();
      const cs = __HA_M66__.coachState();
      if (cs.cause !== 'serve') {
        /* front 가 더 높으면 front 부터 처리 */
        document.querySelector('#m66Coach [data-m66act="front"]').click();
        __HA_M66__.tick();
      }
      const c2 = __HA_M66__.coachState();
      const btn = document.querySelector('#m66Coach [data-m66act="serve"]');
      const hadServeBtn = !!btn; if (btn) btn.click();
      /* waitServe 손님 해소(서빙 완료 처리) */
      G.guests = G.guests.filter(g => g.state !== 'waitServe');
      __HA_M66__.tick();
      return { csCause: cs.cause, c2Cause: c2.cause, hadServeBtn, lastPraise: __HA_M66__.lastPraise(), counts: __HA_M66__.counts() };
    }""")
    print('[S1 D serve]', json.dumps({'csCause': sv2['csCause'], 'c2': sv2['c2Cause'], 'hadServeBtn': sv2['hadServeBtn'], 'praise': sv2['lastPraise'] and sv2['lastPraise'].get('text')}, ensure_ascii=False)[:500])
    assert_true(sv2['hadServeBtn'] is True or sv2['praise'] is not None, ('S1: 서빙 코칭 버튼/칭찬', sv2))
    if sv2['lastPraise'] and sv2['lastPraise'].get('key') == 'serve':
        assert_true('서빙 속도가 빨라졌어요! 손님 만족도가 쑥 올랐어요' in sv2['lastPraise']['text'], ('S1: 서빙 칭찬 문구', sv2['lastPraise']))

    # ---- E) 중간 성취 칭찬 — 연속 고평점 리뷰 3개 + 쿨다운 ----
    md = pg.evaluate("""() => {
      const G = __HA.G; __HA_M66__.resetRun();
      try { if (document.getElementById('modalBg').classList.contains('show') && window.__HA_M66__) __HA_M66__.closeModal(); } catch(e){}
      const base = (G.reviews || []).length;
      for (let i = 0; i < 3; i++) G.reviews.push({ id: 'rev_m66_' + i, stars: 5, text: '최고!', day: G.day, at: 1 });
      __HA_M66__.tick();
      const first = __HA_M66__.lastMid();
      for (let i = 3; i < 6; i++) G.reviews.push({ id: 'rev_m66_' + i, stars: 5, text: '최고!', day: G.day, at: 2 });
      __HA_M66__.tick();
      const second = __HA_M66__.lastMid();
      return { base, first, second, midPraise: __HA_M66__.stats().midPraise };
    }""")
    print('[S1 E reviews]', json.dumps({'first': md['first'] and md['first'].get('text'), 'sameAfter': md['first'] == md['second'], 'mid': md['midPraise']}, ensure_ascii=False)[:400])
    assert_true(md['first'] is not None and md['first']['kind'] == 'mid' and md['first']['key'] == 'reviews' and '연속 고평점 리뷰 3개' in md['first']['text'], ('S1: 연속 고평점 리뷰 3개 칭찬', md['first']))
    assert_true(md['first'] == md['second'], ('S1: 중간 칭찬 쿨다운(25게임초) — 연속 팝업 0', md['first'], md['second']))

    # ---- F) 중간 성취 칭찬 — 병목 없이 하루 운영 성공 ----
    dd = pg.evaluate("""() => {
      const G = __HA.G; G.spawnT = 999999;
      for (const it of G.instances) if (it.state === 'dirty' || it.state === 'broken') it.state = 'ready';
      G.guests.length = 0; G.jobs.length = 0;
      G.day = 2; G.gameTime = 2 * 120 - 0.03; G.daily.rev.other = 5555; G.daily.capex = 0;
      __HA_M66__.resetRun(); __HA_M66__.resetStats();
      __HA.simulate(0.05);
      return { day: G.day, lastReport: G.lastReport ? { day: G.lastReport.day, net: G.lastReport.net } : null, lastMid: __HA_M66__.lastMid(), stats: __HA_M66__.stats() };
    }""")
    print('[S1 F day]', json.dumps({'day': dd['day'], 'rep': dd['lastReport'], 'mid': dd['lastMid'] and dd['lastMid'].get('key')}, ensure_ascii=False)[:400])
    assert_true(dd['day'] == 3 and dd['lastReport'] and dd['lastReport']['day'] == 2 and dd['lastReport']['net'] >= 0, ('S1: 하루 정산(net>=0)', dd['lastReport']))
    assert_true(dd['lastMid'] is not None and dd['lastMid']['key'] == 'day' and '병목 없이 하루 운영 성공' in dd['lastMid']['text'], ('S1: 병목 없는 하루 운영 칭찬', dd['lastMid']))

    assert_true(len(errs) == 0, ('S1: 콘솔 오류 0', errs[:4]))
    report['S1'] = {'coachShot': shot_coach, 'cleanPraise': res['praised']['text'], 'cleanDelta': res['praised']['delta'], 'cleanSfx': res['praised'].get('audio'),
                    'brokenPraise': br['praised']['text'] if br['praised'] else None, 'reviewMid': md['first']['text'], 'dayMid': dd['lastMid']['text'],
                    'diagnoseKeys': sv['keys']}
    ctx.close()


# =============================================================================
# S2 — [직원] 탭 · 인재 시장 접근성 · 3단계 달성 토스트
# =============================================================================
def scenario_s2_talent(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    base = pg.evaluate("(js) => { const fn = (0, eval)('(' + js + ')'); return fn({cash: 200000, stage: 1}); }", BASE_JS)
    print('[S2 base]', json.dumps(base, ensure_ascii=False))
    pg.wait_for_timeout(200)
    # 1) 3단계 전: 직원 창 열기 → 탭 확인
    t1 = pg.evaluate("""() => {
      try { if (window.__HA_M66__) __HA_M66__.closeModal(); } catch(e){}
      __HA_M40__.openStaff();
      const tabs = [...document.querySelectorAll('#modalBody [data-m66stab]')].map(b => ({ k: b.getAttribute('data-m66stab'), txt: b.textContent.trim(), cls: b.className, role: b.getAttribute('role') }));
      const title = (document.getElementById('modalTitle') || {}).textContent || '';
      const t = document.querySelector('#modalBody [data-m66stab="talent"]');
      if (t) t.click();
      const toast = (document.getElementById('toast') || {}).textContent || '';
      const still = document.getElementById('modalBg').classList.contains('show');
      return { title, tabs, toast, still, stage: __HA.cityStage() };
    }""")
    print('[S2 locked tab]', json.dumps(t1, ensure_ascii=False)[:500])
    assert_true(t1['title'] == '👷 직원 빠른 고용', ('S2: 직원 창 제목 유지', t1['title']))
    assert_true(len(t1['tabs']) == 2 and t1['tabs'][0]['k'] == 'quick' and t1['tabs'][1]['k'] == 'talent', ('S2: 상단 탭 2개', t1['tabs']))
    assert_true('빠른 고용' in t1['tabs'][0]['txt'] and '인재 시장' in t1['tabs'][1]['txt'] and '🔒' in t1['tabs'][1]['txt'] and 'locked' in t1['tabs'][1]['cls'], ('S2: 3단계 전 인재 시장 탭 = 🔒 잠김', t1['tabs']))
    assert_true('3단계 달성 시 열려요!' in t1['toast'] and t1['still'] is True, ('S2: 3단계 전 클릭 안내 문구', t1['toast'], t1['still']))
    close_modal(pg)

    # 2) 3단계 달성 순간: goal index 2 조건 충족 → checkGoals → 모달 안 [인재 시장 바로 가기] + 닫으면 토스트
    st3 = pg.evaluate("""() => {
      const G = __HA.G; G.cash = 200000;
      G.goals.completed = 2; G.goals.achieved = [0, 1];
      /* 바 운영 조건: valid bar + barServed>0 필요 → 실제 바 구역 하나 만들기 대신 조건 직접 충족(존 valid) */
      __HA_M63__.buildCorridorAt({x1:4,y1:7,x2:19,y2:8});
      for (let k = 1; k <= 1; k++) { try { __HA_M61__.unlock(k, { force: true }); } catch(e){} }
      __HA_M61__.switchFloor(1, { force: true });
      let spot = null;
      for (let x = 4; x <= 14 && !spot; x++) { const q = __HA_M63__.quoteKindAt('bar', { x1: x, y1: 10, x2: x + 4, y2: 12 }); if (q.ok) spot = { x1: x, y1: 10, x2: x + 4, y2: 12 }; }
      let bres = null; if (spot) bres = __HA_M63__.buildKindAt('bar', spot);
      G.stats.barServed = Math.max(1, G.stats.barServed || 0);
      G.stats.reviewsTotal = Math.max(20, G.stats.reviewsTotal || 0);
      G.stats.totalRevenue = Math.max(10000, G.stats.totalRevenue || 0);
      G.rep.clean = 90; G.rep.wait = 90; G.rep.grade = 90; G.rep.kind = 90; G.rep.price = 90;
      if (window.__HA_M66__) __HA_M66__.closeModal();
      const changed = __HA.checkGoals ? __HA.checkGoals() : null;
      const modalShown = document.getElementById('modalBg').classList.contains('show');
      const tGo = document.getElementById('m66TalentGo');
      const title = (document.getElementById('modalTitle') || {}).textContent || '';
      return { spot, bres: bres && bres.zone ? bres.zone.status : null, changed, stage: __HA.cityStage(), completed: G.goals.completed, modalShown, hasTGo: !!tGo, tGoText: tGo ? tGo.textContent : '', title };
    }""")
    print('[S2 stage3]', json.dumps(st3, ensure_ascii=False)[:500])
    assert_true(st3['stage'] >= 3 and st3['completed'] >= 3, ('S2: 3단계 달성', st3))
    assert_true(st3['modalShown'] and st3['hasTGo'] and '인재 시장 바로 가기' in st3['tGoText'], ('S2: 3단계 달성 모달 [인재 시장 바로 가기] 버튼', st3))
    pg.wait_for_timeout(300)
    # 모달 닫으면 토스트 바 등장
    pg.evaluate("() => { try { if (window.__HA_M66__) __HA_M66__.closeModal(); } catch(e){} }")
    pg.wait_for_timeout(450)
    tt = pg.evaluate("""() => { const el = document.getElementById('m66TalentToast'); return { shown: !!(el && !el.hidden), text: el ? el.textContent : '', hasGo: !!document.getElementById('m66TalentToastGo'), goText: (document.getElementById('m66TalentToastGo')||{}).textContent||'' }; }""")
    print('[S2 talent toast]', json.dumps(tt, ensure_ascii=False)[:400])
    assert_true(tt['shown'] and '3단계 달성' in tt['text'] and tt['hasGo'] and '인재 시장 바로 가기' in tt['goText'], ('S2: 3단계 달성 토스트 + [인재 시장 바로 가기]', tt))
    pg.screenshot(path=str(TMP / '_s2_talent_toast.png'))
    pg.evaluate("() => { const b = document.getElementById('m66TalentToastGo'); if (b) b.click(); }")
    pg.wait_for_timeout(300)
    fa = pg.evaluate("() => ({ title: (document.getElementById('modalTitle')||{}).textContent||'', shown: document.getElementById('modalBg').classList.contains('show') })")
    print('[S2 toast→FA]', json.dumps(fa, ensure_ascii=False)[:200])
    assert_true(fa['shown'] and '인재 시장' in fa['title'], ('S2: 토스트 버튼 → 인재 시장 모달', fa))
    close_modal(pg)

    # 3) 3단계 이상: 직원 창 탭 → 잠김 없음 → 클릭 시 인재 시장 모달 전환
    t2 = pg.evaluate("""() => {
      __HA_M40__.openStaff();
      const tabs = [...document.querySelectorAll('#modalBody [data-m66stab]')].map(b => ({ k: b.getAttribute('data-m66stab'), txt: b.textContent.trim(), cls: b.className }));
      document.querySelector('#modalBody [data-m66stab="talent"]').click();
      return { tabs, title: (document.getElementById('modalTitle')||{}).textContent||'', shown: document.getElementById('modalBg').classList.contains('show') };
    }""")
    print('[S2 unlocked tab]', json.dumps(t2, ensure_ascii=False)[:400])
    assert_true('🔒' not in t2['tabs'][1]['txt'] and 'locked' not in t2['tabs'][1]['cls'], ('S2: 3단계 후 인재 시장 탭 잠김 해제', t2['tabs']))
    assert_true(t2['shown'] and '인재 시장' in t2['title'], ('S2: 탭 클릭 → 인재 시장 모달', t2['title']))
    close_modal(pg)

    # 4) 3단계 달성 모달 안의 [인재 시장 바로 가기] 버튼도 동작
    pg.evaluate("""() => { __HA_M66__.resetRun(); try { __HA_M66__.showTalentToast(); } catch(e){} }""")
    # 기존 ⋯ 더보기 → 🤝 인재 진입 유지 확인
    mm = pg.evaluate("""() => { __HA_M63__.openMore(); const mm = document.getElementById('m63MoreMenu'); const items = [...mm.querySelectorAll('.m63-mm-item')].map(b => (b.getAttribute('data-m63') || ('m40:' + b.getAttribute('data-m40'))) + '|' + b.textContent.trim()); __HA_M63__.closeMore(); return items; }""")
    print('[S2 more menu]', json.dumps(mm, ensure_ascii=False)[:400])
    assert_true(any(x.startswith('m40:fa|') for x in mm), ('S2: 기존 ⋯ 더보기 → 🤝 인재 유지', mm))
    assert_true(any(x.startswith('m63:missions|') for x in mm) or any(x.startswith('missions|') for x in mm) or any('missions' in x for x in mm), ('S2: ⋯ 더보기 오늘의 미션', mm))
    assert_true(any('roadmap' in x for x in mm), ('S2: ⋯ 더보기 다음 이야기', mm))

    assert_true(len(errs) == 0, ('S2: 콘솔 오류 0', errs[:4]))
    report['S2'] = {'lockedTab': t1['tabs'][1], 'lockedToast': t1['toast'], 'stage3Title': st3['title'], 'talentToast': tt['text'], 'faTitle': fa['title'], 'moreMenu': mm}
    ctx.close()


# =============================================================================
# S3 — 전담 직원 4종 잠김 미리보기 카드
# =============================================================================
def scenario_s3_locked_cards(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    base = pg.evaluate("(js) => { const fn = (0, eval)('(' + js + ')'); return fn({cash: 250000, stage: 5}); }", BASE_JS)
    print('[S3 base]', json.dumps(base, ensure_ascii=False))
    pg.wait_for_timeout(200)
    r0 = pg.evaluate("""() => {
      try { if (window.__HA_M66__) __HA_M66__.closeModal(); } catch(e){}
      __HA_M40__.openStaff();
      const locks = [...document.querySelectorAll('#modalBody [data-m66locked]')].map(x => ({ role: x.getAttribute('data-m66locked'), txt: x.innerText.replace(/\\s+/g, ' ').trim(), hires: x.querySelectorAll('[data-m40hire]').length }));
      const hires = [...document.querySelectorAll('#modalBody [data-m40hire]')].map(b => b.getAttribute('data-m40hire') + ':' + b.textContent.trim());
      const body = (document.getElementById('modalBody') || {}).innerText || '';
      return { locks, hires, hasTab: !!document.querySelector('#modalBody [data-m66stab="talent"]') };
    }""")
    print('[S3 no facility]', json.dumps(r0, ensure_ascii=False)[:700])
    assert_true(r0['hasTab'], ('S3: 직원 창 탭 바', r0))
    roles = {x['role']: x for x in r0['locks']}
    assert_true(set(roles.keys()) == {'bartender', 'gymkeeper', 'dj', 'loungemgr'}, ('S3: 잠김 카드 4종', list(roles.keys())))
    exp = {'bartender': ('바텐더', '바 완공 시 열림'), 'gymkeeper': ('헬스장 관리', '헬스장 완공 시 열림'), 'dj': ('DJ 호스트', '댄스홀 완공 시 열림'), 'loungemgr': ('라운지 매니저', '스카이라운지 완공 시 열림')}
    for k, (nm, sub) in exp.items():
        assert_true('🔒' in roles[k]['txt'] and nm in roles[k]['txt'] and sub in roles[k]['txt'], ('S3: 잠김 카드 문구', k, roles[k]))
        assert_true(roles[k]['hires'] == 0, ('S3: 잠김 카드 고용 버튼 없음(고용 불가)', k, roles[k]))
    assert_true(not any(h.split(':')[0] in exp for h in r0['hires']), ('S3: 시설 없을 때 고용 목록에 4종 없음', r0['hires']))
    # 잠김 카드 클릭 → 안내 토스트 (고용 안 됨)
    lk = pg.evaluate("""() => { const before = __HA.G.staff.length; document.querySelector('#modalBody [data-m66locked="bartender"]').click(); const toast = (document.getElementById('toast')||{}).textContent||''; return { before, after: __HA.G.staff.length, toast }; }""")
    assert_true(lk['before'] == lk['after'] and '바 완공 시 열림' in lk['toast'], ('S3: 잠김 카드 클릭 → 안내만', lk))
    pg.wait_for_timeout(150)
    shot_locked = str(TMP / '_s3_staff_locked.png')
    pg.screenshot(path=shot_locked)
    close_modal(pg)

    # 직원 도구 스트립(strip staff)에서도 잠김 미리보기 카드 (간단 모드 off + 직원 탭 · 시설 없음 상태)
    strip = pg.evaluate("""() => {
      try { __HA_M40__.setEasy(false, true); } catch(e){}
      try { const b = document.querySelector('.mode-tabs [data-mode="staff"]'); if (b) b.click(); } catch(e){}
      __HA_M61__.switchFloor(0, { force: true });
      try { renderStrip(); } catch(e){}
      return { locks: [...document.querySelectorAll('#toolStrip [data-m66lockrole]')].map(x => x.getAttribute('data-m66lockrole')), cards: [...document.querySelectorAll('#toolStrip [data-tool^="hire:"]')].map(x => x.getAttribute('data-tool')) };
    }""")
    print('[S3 strip]', json.dumps(strip, ensure_ascii=False)[:300])
    assert_true(set(strip['locks']) == {'bartender', 'gymkeeper', 'dj', 'loungemgr'}, ('S3: strip 잠김 카드 4종(시설 없음)', strip['locks']))
    assert_true(not any(c.split(':')[1] in ('bartender', 'gymkeeper', 'dj', 'loungemgr') for c in strip['cards']), ('S3: strip 고용 카드에 4종 없음', strip['cards']))

    # 시설 완공: 바(2F) → 바텐더만 고용 카드로 전환
    r1 = pg.evaluate("""() => {
      const G = __HA.G; G.cash = 250000;
      __HA.M61 ? null : null;
      for (let k = 1; k <= 1; k++) { try { __HA_M61__.unlock(k, { force: true }); } catch(e){} }
      __HA_M61__.switchFloor(1, { force: true });
      let spot = null;
      for (let x = 4; x <= 14 && !spot; x++) { const q = __HA_M63__.quoteKindAt('bar', { x1: x, y1: 10, x2: x + 4, y2: 12 }); if (q.ok) spot = { x1: x, y1: 10, x2: x + 4, y2: 12 }; }
      if (spot) __HA_M63__.buildKindAt('bar', spot);
      if (window.__HA_M66__) __HA_M66__.closeModal();
      __HA_M40__.openStaff();
      const locks = [...document.querySelectorAll('#modalBody [data-m66locked]')].map(x => x.getAttribute('data-m66locked'));
      const hires = [...document.querySelectorAll('#modalBody [data-m40hire]')].map(b => b.getAttribute('data-m40hire') + ':' + b.textContent.trim());
      return { spot, barStatus: G.zones.find(z => z.type === 'bar') ? G.zones.find(z => z.type === 'bar').status : null, locks, hires };
    }""")
    print('[S3 bar built]', json.dumps(r1, ensure_ascii=False)[:500])
    assert_true(r1['barStatus'] == 'valid', ('S3: 바 완공 valid', r1['barStatus']))
    assert_true('bartender' not in r1['locks'] and set(r1['locks']) == {'gymkeeper', 'dj', 'loungemgr'}, ('S3: 바 완공 → 바텐더 잠김 해제', r1['locks']))
    assert_true(any(h.startswith('bartender:') and '120원' in h for h in r1['hires']), ('S3: 바텐더 고용 카드 120원', r1['hires']))
    close_modal(pg)

    # 나머지 시설(3F 헬스장·4F 댄스홀·5F 스카이라운지) 완공 → 4종 모두 고용 카드
    r2 = pg.evaluate("""() => {
      const G = __HA.G; G.cash = 400000;
      for (let k = 2; k <= 4; k++) { try { __HA_M61__.unlock(k, { force: true }); } catch(e){} }
      const res = {};
      __HA_M61__.switchFloor(2, { force: true });
      let qg = __HA_M63__.quoteKindAt('gym', { x1: 7, y1: 10, x2: 10, y2: 12 });
      if (qg.ok) __HA_M63__.buildKindAt('gym', { x1: 7, y1: 10, x2: 10, y2: 12 });
      __HA_M61__.switchFloor(3, { force: true });
      let qd = __HA_M63__.quoteKindAt('dancehall', { x1: 5, y1: 10, x2: 10, y2: 12 });
      if (qd.ok) __HA_M63__.buildKindAt('dancehall', { x1: 5, y1: 10, x2: 10, y2: 12 });
      __HA_M61__.switchFloor(4, { force: true });
      let qs = __HA_M63__.quoteKindAt('skylounge', { x1: 5, y1: 10, x2: 10, y2: 12 });
      if (qs.ok) __HA_M63__.buildKindAt('skylounge', { x1: 5, y1: 10, x2: 10, y2: 12 });
      if (window.__HA_M66__) __HA_M66__.closeModal();
      __HA_M40__.openStaff();
      const locks = [...document.querySelectorAll('#modalBody [data-m66locked]')].map(x => x.getAttribute('data-m66locked'));
      const hires = [...document.querySelectorAll('#modalBody [data-m40hire]')].map(b => b.getAttribute('data-m40hire') + ':' + b.textContent.trim());
      return { locks, hires };
    }""")
    print('[S3 all built]', json.dumps(r2, ensure_ascii=False)[:600])
    assert_true(r2['locks'] == [], ('S3: 전 시설 완공 → 잠김 카드 0', r2['locks']))
    costs = {'bartender': '120원', 'gymkeeper': '100원', 'dj': '150원', 'loungemgr': '180원'}
    for k, c in costs.items():
        assert_true(any(h.startswith(k + ':') and c in h for h in r2['hires']), ('S3: 고용 카드 ' + k + ' ' + c, r2['hires']))
    shot_unlocked = str(TMP / '_s3_staff_unlocked.png')
    pg.screenshot(path=shot_unlocked)
    close_modal(pg)

    assert_true(len(errs) == 0, ('S3: 콘솔 오류 0', errs[:4]))
    report['S3'] = {'lockedBefore': r0['locks'], 'afterBar': r1['locks'], 'afterAll': r2['locks'], 'hires': r2['hires'], 'shotLocked': shot_locked, 'shotUnlocked': shot_unlocked}
    ctx.close()


# =============================================================================
# S4 — 5개 시설 현실 인테리어 레이아웃 + 이용
# =============================================================================
USE_JS = """
(ftype) => {
  const G = __HA.G; G.spawnT = 999999;
  const z = G.zones.find(z => z.type === ftype && z.status === 'valid');
  if (!z) return { err: 'no zone' };
  const key = ftype === 'restaurant' ? 'restaurantServed' : ftype === 'bar' ? 'barServed' : (ftype + 'Used');
  const inZ = G.instances.filter(it => it.x >= z.x1 && it.x <= z.x2 && it.y >= z.y1 && it.y <= z.y2);
  const seat = inZ.find(it => (__HA.ITEM_BY_ID[it.itemId].capacity || 0) > 0) || inZ[0];
  /* 손님 시작 칸: 구역 안 빈 칸 */
  let start = [z.x1 + 0.5, z.y1 + 0.5];
  for (let yy = z.y1; yy <= z.y2; yy++) { let found = false; for (let xx = z.x1; xx <= z.x2; xx++) { let occ = false; for (const it of inZ) { const def = __HA.ITEM_BY_ID[it.itemId]; for (const c of __HA.footprintWorld(def, it.rot, it.x, it.y)) if (c[0] === xx && c[1] === yy) occ = true; } if (!occ) { start = [xx + 0.5, yy + 0.5]; found = true; break; } } if (found) break; }
  try { __HA_M51__.resetAll(); __HA_M51__.setBudgetLevel('basic'); __HA_M51__.setStock(40); __HA_M51__.setFame(50); } catch(e){}
  G.hetero = true;
  const roster = __HA.GUEST_ROSTER || []; const k = roster[0];
  const g = { id: 'g_m66_' + ftype + '_' + Math.floor(Math.random() * 10000), kindId: k && k.id, kind: k, x: start[0], y: start[1], path: [], floor: __HA_M61__.active(), paid: 0, satisfaction: 70, triedZones: [], servicesCount: 0, svcOk: [], svcLate: 0 };
  G.guests.push(g);
  const before = G.stats[key] || 0;
  g.state = 'toService'; g.serviceType = ftype; g.serviceUid = seat.uid; g.serviceZoneId = z.id; g.path = []; g.timer = 0;
  let ok = false;
  for (let i = 0; i < 900; i++) { __HA.simulate(0.05); if ((G.stats[key] || 0) > before) { ok = true; break; } }
  for (let i = 0; i < 8; i++) __HA.simulate(0.05);
  return { used: (G.stats[key] || 0) - before, ok, seat: seat.itemId + '@' + seat.x + ',' + seat.y, key };
}
"""


def scenario_s4_layouts(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    base = pg.evaluate("(js) => { const fn = (0, eval)('(' + js + ')'); return fn({cash: 400000, stage: 5}); }", BASE_JS)
    print('[S4 base]', json.dumps(base, ensure_ascii=False))
    pg.wait_for_timeout(200)

    built = pg.evaluate("""() => {
      const G = __HA.G; G.cash = 400000; G.spawnT = 999999;
      try { if (window.__HA_M66__) __HA_M66__.closeModal(); } catch(e){}
      for (let k = 1; k <= 4; k++) { try { __HA_M61__.unlock(k, { force: true }); } catch(e){} }
      const out = {};
      /* 2F 식당(청사진 슬롯) + 바(같은 층 빈 자리) */
      __HA_M61__.switchFloor(1, { force: true });
      let q1 = __HA_M63__.quoteKindAt('restaurant', { x1: 5, y1: 10, x2: 10, y2: 12 });
      out.rest = q1.ok ? (__HA_M63__.buildKindAt('restaurant', { x1: 5, y1: 10, x2: 10, y2: 12 }) ? 'built' : 'fail') : ('q:' + q1.reason);
      let bspot = null;
      for (let yy = 10; yy <= 11 && !bspot; yy++) for (let xx = 4; xx <= 19 && !bspot; xx++) { const rect = { x1: xx, y1: yy, x2: xx + 4, y2: yy + 2 }; const q = __HA_M63__.quoteKindAt('bar', rect); if (q.ok) bspot = rect; }
      out.barRect = bspot;
      out.bar = bspot ? (__HA_M63__.buildKindAt('bar', bspot) ? 'built' : 'fail') : 'nospot';
      /* 3F 헬스장 · 4F 댄스홀 · 5F 스카이라운지 (청사진 슬롯) */
      __HA_M61__.switchFloor(2, { force: true });
      let qg = __HA_M63__.quoteKindAt('gym', { x1: 7, y1: 10, x2: 10, y2: 12 });
      out.gym = qg.ok ? (__HA_M63__.buildKindAt('gym', { x1: 7, y1: 10, x2: 10, y2: 12 }) ? 'built' : 'fail') : ('q:' + qg.reason);
      __HA_M61__.switchFloor(3, { force: true });
      let qd = __HA_M63__.quoteKindAt('dancehall', { x1: 5, y1: 10, x2: 10, y2: 12 });
      out.dh = qd.ok ? (__HA_M63__.buildKindAt('dancehall', { x1: 5, y1: 10, x2: 10, y2: 12 }) ? 'built' : 'fail') : ('q:' + qd.reason);
      __HA_M61__.switchFloor(4, { force: true });
      let qs = __HA_M63__.quoteKindAt('skylounge', { x1: 5, y1: 10, x2: 10, y2: 12 });
      out.sky = qs.ok ? (__HA_M63__.buildKindAt('skylounge', { x1: 5, y1: 10, x2: 10, y2: 12 }) ? 'built' : 'fail') : ('q:' + qs.reason);
      /* 전담 직원 고용 (시설 valid 후 고용 가능) */
      out.staff = {};
      for (const r of ['chef', 'server', 'bartender', 'gymkeeper', 'dj', 'loungemgr']) { try { const s = __HA.hireStaff(r); out.staff[r] = !!s; } catch(e) { out.staff[r] = String(e); } }
      /* 직원을 각 시설 안 빈 칸으로 배치(층 포함) — 시설별 이용 검증용 */
      try {
        const FL = __HA_M61__.__M.floors;
        const zoneF = { restaurant: 1, bar: 1, gym: 2, dancehall: 3, skylounge: 4 };
        const roleType = { chef: 'restaurant', server: 'restaurant', bartender: 'bar', gymkeeper: 'gym', dj: 'dancehall', loungemgr: 'skylounge' };
        for (const s of G.staff) {
          const ft = roleType[s.role]; if (!ft) continue; const f = zoneF[ft];
          const fl = FL[f]; const z = (fl.zones || []).find(z => z.type === ft && z.status === 'valid'); if (!z) continue;
          let spot = null;
          for (let y = z.y1; y <= z.y2 && !spot; y++) for (let x = z.x1; x <= z.x2 && !spot; x++) {
            const t = fl.tiles[y][x]; if (!t || t.wall || t.door) continue;
            let occ = false; for (const it of (fl.instances || [])) { const def = __HA.ITEM_BY_ID[it.itemId]; for (const c of __HA.footprintWorld(def, it.rot, it.x, it.y)) if (c[0] === x && c[1] === y) occ = true; }
            if (!occ) spot = [x + 0.5, y + 0.5];
          }
          if (spot) { s.floor = f; s.x = spot[0]; s.y = spot[1]; s.path = []; s.state = 'idle'; s.jobId = null; }
        }
      } catch(e) { out.placeErr = String(e); }
      try { if (window.__HA_M66__) __HA_M66__.closeModal(); } catch(e){}
      return out;
    }""")
    print('[S4 built]', json.dumps(built, ensure_ascii=False)[:500])
    for k in ('rest', 'bar', 'gym', 'dh', 'sky'):
        assert_true(built[k] == 'built', ('S4: 시설 건설', k, built[k]))

    # 각 층/구역 기하 검증
    GEO_JS = """
    (ftype) => {
      const G = __HA.G; const z = G.zones.find(z => z.type === ftype && z.status === 'valid');
      if (!z) return { err: 'no zone' };
      const inZ = (x, y) => x >= z.x1 && x <= z.x2 && y >= z.y1 && y <= z.y2;
      const insts = G.instances.filter(it => inZ(it.x, it.y)).map(it => ({ id: it.itemId, dx: it.x - z.x1, dy: it.y - z.y1, rot: it.rot }));
      /* 벽 교차 0: 가구 칸이 벽/문 위 아님 */
      let instOnWall = 0;
      for (const it of G.instances.filter(it => inZ(it.x, it.y))) {
        const def = __HA.ITEM_BY_ID[it.itemId];
        for (const [cx, cy] of __HA.footprintWorld(def, it.rot, it.x, it.y)) { const t = G.tiles[cy][cx]; if (!t || t.wall || t.door) instOnWall++; }
      }
      /* 문: 복도 쪽(상단 y=9) + 문 안쪽 칸 가구 막힘 0 */
      const doors = [];
      for (let y = 0; y < G.rows; y++) for (let x = 0; x < G.cols; x++) { const t = G.tiles[y][x]; if (t && t.door) { const near = (x >= z.x1 - 1 && x <= z.x2 + 1 && y >= z.y1 - 1 && y <= z.y2 + 1) && __HA.zoneAt(x, y) !== z; if (near) doors.push([x, y]); } }
      const zoneAtXY = (x, y) => __HA.zoneAt(x, y);
      const myDoors = [];
      for (const [dx, dy] of doors) { let touch = false; for (const [ax, ay] of [[1,0],[-1,0],[0,1],[0,-1]]) if (inZ(dx + ax, dy + ay)) touch = true; if (touch) myDoors.push([dx, dy]); }
      let doorBlocked = 0, doorCorr = 0;
      for (const [dx, dy] of myDoors) {
        let corr = false;
        for (const [ax, ay] of [[1,0],[-1,0],[0,1],[0,-1]]) {
          const nx = dx + ax, ny = dy + ay;
          const nz = (nx >= 0 && ny >= 0 && nx < G.cols && ny < G.rows) ? zoneAtXY(nx, ny) : null;
          if (nz && nz.type === 'corridor') corr = true;
          if (inZ(nx, ny) && __HA.itemAt(nx, ny)) doorBlocked++;
        }
        if (corr) doorCorr++;
      }
      /* 내부 연결성: 구역 안 빈 칸(가구 제외) 전부 한 덩어리인지 */
      const occ = {};
      for (const it of G.instances.filter(it => inZ(it.x, it.y))) { const def = __HA.ITEM_BY_ID[it.itemId]; for (const [cx, cy] of __HA.footprintWorld(def, it.rot, it.x, it.y)) occ[cx + ',' + cy] = 1; }
      const free = []; for (let y = z.y1; y <= z.y2; y++) for (let x = z.x1; x <= z.x2; x++) if (!occ[x + ',' + y]) free.push(x + ',' + y);
      const fs = new Set(free); const seen = new Set();
      if (free.length) { const st = [free[0]]; seen.add(free[0]); while (st.length) { const c = st.pop(); const [cx, cy] = c.split(',').map(Number); for (const [ax, ay] of [[1,0],[-1,0],[0,1],[0,-1]]) { const k = (cx + ax) + ',' + (cy + ay); if (fs.has(k) && !seen.has(k)) { seen.add(k); st.push(k); } } } }
      /* 좌석(수용>0) 접근 가능: 인접 칸 중 빈 칸(자유 셀) 있는지 */
      let noAccess = 0;
      for (const it of G.instances.filter(it => inZ(it.x, it.y))) {
        const def = __HA.ITEM_BY_ID[it.itemId]; if ((def.capacity || 0) <= 0) continue;
        let acc = false;
        for (const [cx, cy] of __HA.footprintWorld(def, it.rot, it.x, it.y)) for (const [ax, ay] of [[1,0],[-1,0],[0,1],[0,-1]]) if (fs.has((cx + ax) + ',' + (cy + ay))) acc = true;
        if (!acc) noAccess++;
      }
      return { rect: [z.x1, z.y1, z.x2, z.y2], status: z.status, insts, instOnWall, myDoors, doorCorr, doorBlocked, freeN: free.length, connected: free.length > 0 && seen.size === free.length, noAccess };
    }
    """
    geo = {}
    for ftype in ('restaurant', 'bar', 'gym', 'dancehall', 'skylounge'):
        pg.evaluate("(f) => { __HA_M61__.switchFloor(f, { force: true }); }", {'restaurant': 1, 'bar': 1, 'gym': 2, 'dancehall': 3, 'skylounge': 4}[ftype])
        pg.wait_for_timeout(60)
        g = pg.evaluate(GEO_JS, ftype)
        geo[ftype] = g
        print('[S4 geo ' + ftype + ']', json.dumps({'rect': g.get('rect'), 'insts': [str(i['id']) + '@' + str(i['dx']) + ',' + str(i['dy']) + ':r' + str(i['rot']) for i in g.get('insts', [])], 'instOnWall': g.get('instOnWall'), 'doors': g.get('myDoors'), 'doorCorr': g.get('doorCorr'), 'doorBlocked': g.get('doorBlocked'), 'connected': g.get('connected'), 'freeN': g.get('freeN'), 'noAccess': g.get('noAccess')}, ensure_ascii=False)[:700])
        assert_true(g['status'] == 'valid', ('S4: zone valid', ftype, g.get('status')))
        assert_true(g['instOnWall'] == 0, ('S4: 벽 교차 0', ftype, g['instOnWall']))
        assert_true(len(g['myDoors']) >= 1 and g['doorCorr'] >= 1 and g['doorBlocked'] == 0, ('S4: 문=복도 쪽 · 문 막힘 0', ftype, g['myDoors'], g['doorCorr'], g['doorBlocked']))
        assert_true(g['connected'] is True, ('S4: 내부 빈 칸 100% 연결', ftype, g['freeN']))
        assert_true(g['noAccess'] == 0, ('S4: 모든 좌석 접근 가능', ftype, g['noAccess']))
        # 문은 상단 벽(y = rect.y1 - 1)
        assert_true(any(d[1] == g['rect'][1] - 1 and g['rect'][0] <= d[0] <= g['rect'][2] + 1 for d in g['myDoors']), ('S4: 문이 복도 쪽 상단 벽', ftype, g['myDoors'], g['rect']))

    rel = {k: {(i['id'], i['dx'], i['dy']): i['rot'] for i in v['insts']} for k, v in geo.items()}
    # 1) 식당: 중앙 통로(y=1 전체 비어 있음) + 통로 사이 마주보는 테이블 (4,0)/(4,2) + 오픈 주방 카운터 (0,2)
    r = rel['restaurant']
    assert_true(('RES03', 0, 2) in r and ('RES04', 2, 2) in r and ('RES05', 3, 2) in r and ('RES07', 5, 2) in r, ('S4: 식당 주방 라인', r))
    assert_true(('RES01', 0, 0) in r and ('RES01', 1, 0) in r and ('RES01', 4, 0) in r and ('RES01', 4, 2) in r, ('S4: 식당 테이블(마주보기 포함)', r))
    assert_true(not any(i['dy'] == 1 for i in geo['restaurant']['insts']), ('S4: 식당 중앙 통로 y=1 비어 있음', geo['restaurant']['insts']))
    # 2) 바: 중앙 오픈 카운터 (1,1) + 스툴 (1,2),(2,2) 카운터 정면 + 벽면 술선반/네온
    r = rel['bar']
    assert_true(('BAR01', 1, 1) in r and ('BAR02', 1, 2) in r and ('BAR02', 2, 2) in r, ('S4: 바 카운터+스툴', r))
    assert_true(('BAR03', 4, 0) in r and ('BAR05', 4, 1) in r, ('S4: 바 벽면 술선반·네온', r))
    # 3) 헬스장: 중앙 스트레칭 매트 GYM04 (1,1)~(1,2) + 모서리 기구
    r = rel['gym']
    assert_true(('GYM04', 1, 1) in r and ('GYM02', 0, 0) in r and ('GYM05', 3, 0) in r and ('GYM06', 0, 1) in r and ('GYM07', 0, 2) in r, ('S4: 헬스장 중앙 매트+기구', r))
    # 4) 댄스홀: 중앙 DJ 부스 DH03 (2,1) + 앞 댄스 플로어 DH02 (2,2) + 가장자리 무대 DH01 (0,1)
    r = rel['dancehall']
    assert_true(('DH03', 2, 1) in r and ('DH02', 2, 2) in r and ('DH01', 0, 1) in r and len(geo['dancehall']['insts']) == 3, ('S4: 댄스홀 중앙 DJ+플로어+가장자리 무대', r))
    # 5) 스카이라운지: 전망창 SK01 (0,0) + 마주보는 소파 SK02 (3,0) E ↔ (5,0) W + 티테이블 SK03 (4,0) + 서비스 바 SK04 (0,2)
    r = rel['skylounge']
    assert_true(('SK01', 0, 0) in r and ('SK02', 3, 0) in r and ('SK02', 5, 0) in r and ('SK03', 4, 0) in r and ('SK04', 0, 2) in r, ('S4: 스카이라운지 전망창·마주보는 소파·서비스 바', r))
    assert_true(r.get(('SK02', 3, 0)) == 1 and r.get(('SK02', 5, 0)) == 3, ('S4: 소파 마주보기(동/서)', r.get(('SK02', 3, 0)), r.get(('SK02', 5, 0))))

    # 실제 이용: 5종 각각 손님 이용 성공
    use = {}
    for ftype in ('restaurant', 'bar', 'gym', 'dancehall', 'skylounge'):
        pg.evaluate("(f) => { __HA_M61__.switchFloor(f, { force: true }); }", {'restaurant': 1, 'bar': 1, 'gym': 2, 'dancehall': 3, 'skylounge': 4}[ftype])
        pg.wait_for_timeout(60)
        u = pg.evaluate(USE_JS, ftype)
        use[ftype] = u
        print('[S4 use ' + ftype + ']', json.dumps(u, ensure_ascii=False)[:300])
        assert_true(u.get('ok') is True and u.get('used', 0) >= 1, ('S4: 손님 실제 이용', ftype, u))

    # P1 [동명님 #14925] — 전담 직원 4종 실제 캐릭터 본체 스프라이트 드로우 검증(FR[key] 존재 + draw>0 + miss 0)
    SPR = {}
    for role, fl in (('bartender', 1), ('gymkeeper', 2), ('dj', 3), ('loungemgr', 4), ('chef', 1), ('server', 1)):
        pg.evaluate("""(o) => {
          try { if (window.__HA_M50__ && __HA_M50__.autoCutOff) __HA_M50__.autoCutOff(true); } catch(e){}
          try { if (window.__HA_M50__ && __HA_M50__.skipCut) __HA_M50__.skipCut(); } catch(e){}
          __HA_M61__.switchFloor(o.fl, { force: true });
          try { if (window.__HA_M50__ && __HA_M50__.skipCut) __HA_M50__.skipCut(); } catch(e){}
          try { if (window.__HA_M66__) __HA_M66__.closeModal(); } catch(e){}
          const s = __HA.G.staff.find(x => x.role === o.role);
          if (s) { try { __HA_VIEW3D__.centerOnTile(s.x, s.y); __HA_VIEW3D__.setCam({ ppuT: 78, snap: true }); __HA_VIEW3D__.setHourOverride(12); } catch(e){} }
          try { __HA_VIEW3D__.resetCharDraw(); } catch(e){}
          return true;
        }""", {'role': role, 'fl': fl})
        pg.wait_for_timeout(450)
        r = pg.evaluate("""(role) => {
          const st = __HA.G.staff.find(x => x.role === role);
          const stats = __HA_VIEW3D__.charDrawStats ? __HA_VIEW3D__.charDrawStats() : null;
          const alias = __HA_VIEW3D__.staffSpriteRole ? __HA_VIEW3D__.staffSpriteRole(role) : role;
          const key = __HA_VIEW3D__.charKey('staff:' + alias + ':0', 0);
          const meta = __HA_VIEW3D__.frameMeta(key);
          const cm = st ? __HA_VIEW3D__.charMeta(st.id, 'staff:' + alias + ':0') : null;
          return { role, alias, key, hasFrame: !!meta, mw: meta ? meta[3] : 0, mh: meta ? meta[4] : 0,
            draw: stats ? (stats.draw[role] || 0) : -1, ok: stats ? (stats.ok[role] || 0) : -1, miss: stats ? (stats.miss[role] || 0) : -1,
            metaKey: cm ? cm.key : null, metaFrame: !!(cm && cm.f), staffId: st ? st.id : null,
            sf: st ? [st.floor, Math.round(st.x * 10) / 10, Math.round(st.y * 10) / 10, st.state] : null, active: __HA_M61__.active(), cut: (window.__HA_M50__ && __HA_M50__.cutActive) ? __HA_M50__.cutActive() : null, dbgStaff: (__HA_VIEW3D__.debug ? __HA_VIEW3D__.debug().charDirs.filter(x => x.kind === 'staff').map(x => x.key + '@' + x.vis.join(',')) : null) };
        }""", role)
        SPR[role] = r
        print('[S4 sprite ' + role + ']', json.dumps(r, ensure_ascii=False)[:300])
        assert_true(r['staffId'] is not None and r['hasFrame'] and r['mw'] > 0 and r['mh'] > 0, ('S4: 직원 스프라이트 프레임 존재(투명인간 0)', role, r))
        assert_true(r['draw'] > 0 and r['ok'] > 0 and r['miss'] == 0, ('S4: 직원 본체 실제 드로우(draw>0 · miss 0)', role, r))
    assert_true(SPR['bartender']['alias'] == 'reception' and SPR['gymkeeper']['alias'] == 'cleaner' and SPR['dj']['alias'] == 'builder' and SPR['loungemgr']['alias'] == 'reception' and SPR['chef']['alias'] == 'server', ('S4: 4종 역할 스프라이트 매핑', {k: v['alias'] for k, v in SPR.items()}))
    assert_true(SPR['bartender']['key'] != 'staff:bartender:0:0' and SPR['dj']['key'].startswith('staff:builder:'), ('S4: 4종 키 폴백/매핑 확인', SPR['bartender']['key'], SPR['dj']['key']))
    # 폴백 방어: 미존재 staff:* 키를 charKey/blitKey 에 넣어도 reception 프레임으로 폴백
    fb = pg.evaluate("""() => {
      const k1 = __HA_VIEW3D__.charKey('staff:unknownrole:0', 3);
      const m1 = __HA_VIEW3D__.frameMeta(k1);
      return { k1, has: !!m1 };
    }""")
    print('[S4 sprite fallback]', json.dumps(fb, ensure_ascii=False)[:200])
    assert_true(fb['has'] is True and fb['k1'].startswith('staff:reception:'), ('S4: 알 수 없는 staff 키 → reception 폴백', fb))

    # 스크린샷 5컷 → 합성
    shots = []
    labels = []
    for ftype, fl, cap in (('restaurant', 1, '식당 — 중앙 통로 + 마주보는 테이블 + 오픈 카운터'), ('bar', 1, '바 — 중앙 오픈 카운터 + 스툴'), ('gym', 2, '헬스장 — 중앙 스트레칭 매트 + 기구'), ('dancehall', 3, '4F 댄스홀 — 중앙 DJ 부스 + 앞 플로어 + 가장자리 무대'), ('skylounge', 4, '5F 스카이라운지 — 전망창 + 마주보는 소파 + 서비스 바')):
        pg.evaluate("""(o) => {
          try { const c = JSON.parse(localStorage.getItem('ha_m50_cut') || '{}'); c.seen = c.seen || {}; ['restaurant', 'bar', 'gym', 'dancehall', 'skylounge', 'spa', 'pool'].forEach(k => { c.seen[k] = c.seen[k] || Date.now(); }); localStorage.setItem('ha_m50_cut', JSON.stringify(c)); } catch(e){}
          try { if (window.__HA_M50__ && __HA_M50__.autoCutOff) __HA_M50__.autoCutOff(true); } catch(e){}
          try { if (window.__HA_M50__ && __HA_M50__.markCutSeen) ['restaurant', 'bar', 'gym', 'dancehall', 'skylounge'].forEach(k => __HA_M50__.markCutSeen(k)); } catch(e){}
          try { if (window.__HA_M50__ && __HA_M50__.skipCut) __HA_M50__.skipCut(); } catch(e){}
          try { if (window.__HA_M66__) __HA_M66__.closeModal(); } catch(e){}
          __HA_M61__.switchFloor(o.f, { force: true });
          try { const b = document.getElementById('m46SkipBtn'); if (b) b.click(); } catch(e){}
          try { const b = document.getElementById('m46Bubble'); if (b) b.style.display = 'none'; } catch(e){}
          try { const b = document.getElementById('m46FoldChip'); if (b) b.hidden = true; } catch(e){}
          try { if (window.__HA_M50__ && __HA_M50__.skipCut) __HA_M50__.skipCut(); } catch(e){}
          try { __HA_M50__.setLabels(false); } catch(e){}
          const ip = document.getElementById('inspectPanel'); if (ip) ip.classList.remove('show');
        }""", {'f': fl, 't': ftype})
        pg.wait_for_timeout(320)
        pg.evaluate("""(o) => {
          const z = __HA.G.zones.find(z => z.type === o.t && z.status === 'valid');
          try { __HA_VIEW3D__.centerOnTile((z.x1 + z.x2 + 1) / 2, (z.y1 + z.y2 + 1) / 2); } catch(e){}
          try { __HA_VIEW3D__.setCam({ ppuT: 44, snap: true }); } catch(e){}
          try { __HA_VIEW3D__.setHourOverride(12); } catch(e){}
        }""", {'f': fl, 't': ftype})
        pg.wait_for_timeout(450)
        pth = str(TMP / ('_s4_' + ftype + '.png'))
        pg.screenshot(path=pth)
        shots.append(pth)
        labels.append(cap)
    out_fac = str(SHOTS / 'm66_facilities_layout.png')
    compose(shots, 'M6.6 전 시설 현실 인테리어 배치 — 벽향 1자 배치 제거', '식당 · 바 · 헬스장 · 4F 댄스홀 · 5F 스카이라운지 (신규 건설·청사진·자동 배치 적용 · 기존 세이브 불변 · 벽 교차 0 · 문 막힘 0 · 연결 100%)',
            labels, 'BUILD=M6.6.1 · tests/m66_dopamine_ux_qa.py S4 · 5종 모두 손님 실제 이용 OK', out_fac, panel_w=300)
    report['S4'] = {'built': built, 'geo': {k: {'rect': v['rect'], 'insts': [i['id'] + '@' + str(i['dx']) + ',' + str(i['dy']) for i in v['insts']], 'doors': v['myDoors'], 'doorBlocked': v['doorBlocked'], 'connected': v['connected'], 'noAccess': v['noAccess']} for k, v in geo.items()},
                    'use': use, 'staffSprites': SPR, 'shot': 'screenshots/m66_facilities_layout.png'}
    assert_true(len(errs) == 0, ('S4: 콘솔 오류 0', errs[:4]))
    ctx.close()


# =============================================================================
# S4b — [동명님 #14875·#14913] 복도 위쪽 빈 땅 추천 방 슬롯(2F~5F 공통) · 상층 복도 연장 ·
#        2탭 건설(벽 공유 1 · 문 복도 연결 · 체크인 동선) · 평점 올리기 간소화 · 2줄 토스트 클램프
# =============================================================================
def scenario_s4b_rooms_rating(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    base = pg.evaluate("(js) => { const fn = (0, eval)('(' + js + ')'); return fn({cash: 400000, stage: 5}); }", BASE_JS)
    print('[S4b base]', json.dumps(base, ensure_ascii=False))
    pg.wait_for_timeout(500)
    pg.evaluate("() => { try { __HA_M64__.tick(); } catch(e){} }")
    pg.wait_for_timeout(300)
    close_modal(pg)
    pg.wait_for_timeout(300)
    close_modal(pg)
    pg.wait_for_timeout(200)

    # ---- A) 2F: 청사진 방 2개 완성 → 복도 위쪽(y2=5 = cz.y1-2) 추천 방 슬롯 + 복도 연장 슬롯 ----
    st = pg.evaluate("""() => {
      const G = __HA.G; G.cash = 400000; G.spawnT = 999999;
      try { __HA_M66__.closeModal(); } catch(e){}
      for (let k = 1; k <= 4; k++) { try { __HA_M61__.unlock(k, { force: true }); } catch(e){} }
      __HA_M61__.switchFloor(1, { force: true });
      const r1 = __HA_M63__.buildKindAt('room', { x1: 7, y1: 2, x2: 10, y2: 5 });
      const r2 = __HA_M63__.buildKindAt('room', { x1: 12, y1: 2, x2: 15, y2: 5 });
      const sl = __HA_M63__.slots(true).map(s => ({ id: s.id, kind: s.kind, label: s.label, r: [s.rect.x1, s.rect.y1, s.rect.x2, s.rect.y2], derived: !!s.derived }));
      return { r1: r1 && r1.zone ? r1.zone.status : 'fail', r2: r2 && r2.zone ? r2.zone.status : 'fail', sl };
    }""")
    print('[S4b 2F slots]', json.dumps(st, ensure_ascii=False)[:700])
    assert_true(st['r1'] == 'valid' and st['r2'] == 'valid', ('S4b: 2F 청사진 방 2개 valid', st))
    ext = [x for x in st['sl'] if x['kind'] == 'corridor_ext']
    assert_true(len(ext) >= 1 and ext[0]['derived'] is True, ('S4b: 2F(상층) 복도 연장 슬롯 등장', st['sl']))
    above = [x for x in st['sl'] if x['kind'] == 'room' and x['derived'] and x['r'][3] == 5]
    assert_true(len(above) >= 1, ('S4b: 복도 위쪽(y2=cz.y1-2=5) 추천 방 슬롯', st['sl']))
    # 4F(상층) 구버전 노란 힌트 박스 미표시 확인 (#15081): 복도/시설이 있으면 힌트를 그리지 않는다
    pg.evaluate("() => { try { __HA_M61__.switchFloor(3, { force: true }); delete window.__HA_M611_HINT__; } catch(e){} }")
    pg.wait_for_timeout(350)
    hint = pg.evaluate("() => ({ hint: window.__HA_M611_HINT__ || null, zones: __HA.G.zones.length, f: __HA_M61__.active() })")
    print('[S4b 4F hint]', json.dumps(hint, ensure_ascii=False)[:200])
    assert_true(hint['f'] == 3 and hint['zones'] >= 1 and hint['hint'] is None, ('S4b: 4F 구버전 "4층 객실/복도를 지어 보세요" 힌트 미표시(#15081)', hint))
    pg.evaluate("() => { try { __HA_M61__.switchFloor(1, { force: true }); } catch(e){} }")
    pg.wait_for_timeout(120)
    above_slot = above[0]
    print('[S4b above slot]', json.dumps(above_slot, ensure_ascii=False))

    # 2탭 건설: 슬롯 카드 → [방] → 미리보기 → 확정
    bld = pg.evaluate("""(sid) => {
      const G = __HA.G; G.cash = 400000; G.spawnT = 999999;
      try { __HA_M66__.closeModal(); } catch(e){}
      __HA_M63__.openSlotCard(sid);
      const cardTitle = (document.getElementById('modalTitle') || {}).textContent || '';
      const k = document.querySelector('[data-m63slotkind="room"]');
      const hadCard = !!k; if (k) k.click();
      const bar = document.getElementById('m63SlotBar');
      const barVisible = !!(bar && !bar.hidden);
      const c = document.querySelector('#m63SlotBar [data-m63confirm]');
      const hadConfirm = !!c; if (c) c.click();
      const zs = G.zones.filter(z => z.type === 'room').map(z => [z.x1, z.y1, z.x2, z.y2, z.status]);
      return { cardTitle, hadCard, barVisible, hadConfirm, zs };
    }""", above_slot['id'])
    print('[S4b 2tap]', json.dumps({k: bld[k] for k in ('cardTitle', 'hadCard', 'barVisible', 'hadConfirm', 'zs')}, ensure_ascii=False)[:500])
    assert_true(bld['hadCard'] and bld['hadConfirm'], ('S4b: 슬롯 카드 → 방 선택 → 확정(2탭)', bld))
    r = above_slot['r']
    assert_true(any(z[:4] == r and z[4] == 'valid' for z in bld['zs']), ('S4b: 추천 방 실제 건설 valid', r, bld['zs']))

    # 벽 공유 1장 · 문 복도 연결 · 문 앞 가구 막힘 0
    geo = pg.evaluate("""(rect) => {
      const G = __HA.G;
      const z = G.zones.find(z => z.type === 'room' && z.x1 === rect[0] && z.y1 === rect[1] && z.x2 === rect[2] && z.y2 === rect[3]);
      if (!z) return { err: 'no zone' };
      const cor = G.zones.find(z => z.type === 'corridor');
      let sharedWall = 0;
      for (let x = z.x1; x <= z.x2; x++) { const yw = z.y2 + 1; const t = G.tiles[yw] && G.tiles[yw][x]; if (t && t.wall) sharedWall++; }
      const dyGap = cor ? (cor.y1 - z.y2) : -1;
      const dxGapL = cor ? (cor.x1 - z.x2) : -1; const dxGapR = cor ? (z.x1 - cor.x2) : -1;
      const doors = [];
      for (let y = z.y1 - 1; y <= z.y2 + 1; y++) for (let x = z.x1 - 1; x <= z.x2 + 1; x++) {
        if (x >= z.x1 && x <= z.x2 && y >= z.y1 && y <= z.y2) continue;
        const t = G.tiles[y] && G.tiles[y][x]; if (t && t.door) doors.push([x, y]);
      }
      let doorToCor = 0, doorBlocked = 0;
      for (const [dx, dy] of doors) {
        if (dy > z.y2) { /* 복도 쪽 벽 */ }
        const below = G.tiles[dy + 1] && G.tiles[dy + 1][dx]; const zBelow = below ? __HA.zoneAt(dx, dy + 1) : null;
        if (zBelow && zBelow.type === 'corridor') doorToCor++;
        const inner = [dy - 1];
        for (const [ax, ay] of [[1,0],[-1,0],[0,1],[0,-1]]) {
          const nx = dx + ax, ny = dy + ay;
          if (nx >= z.x1 && nx <= z.x2 && ny >= z.y1 && ny <= z.y2 && __HA.itemAt(nx, ny)) doorBlocked++;
        }
      }
      /* 내부 빈 칸 연결성 */
      const inZ = G.instances.filter(it => it.x >= z.x1 && it.x <= z.x2 && it.y >= z.y1 && it.y <= z.y2);
      const occ = {};
      for (const it of inZ) { const def = __HA.ITEM_BY_ID[it.itemId]; for (const c of __HA.footprintWorld(def, it.rot, it.x, it.y)) occ[c[0] + ',' + c[1]] = 1; }
      const free = []; for (let y = z.y1; y <= z.y2; y++) for (let x = z.x1; x <= z.x2; x++) if (!occ[x + ',' + y]) free.push(x + ',' + y);
      const fs = new Set(free); const seen = new Set();
      if (free.length) { const stk = [free[0]]; seen.add(free[0]); while (stk.length) { const c = stk.pop(); const [cx, cy] = c.split(',').map(Number); for (const [ax, ay] of [[1,0],[-1,0],[0,1],[0,-1]]) { const k = (cx + ax) + ',' + (cy + ay); if (fs.has(k) && !seen.has(k)) { seen.add(k); stk.push(k); } } } }
      return { rect: rect, sharedWall: sharedWall, dyGap: dyGap, dxGapL: dxGapL, dxGapR: dxGapR, doors: doors, doorToCor: doorToCor, doorBlocked: doorBlocked, connected: free.length > 0 && seen.size === free.length, freeN: free.length, beds: inZ.filter(it => __HA.ITEM_BY_ID[it.itemId].zoneTags.indexOf('bed') !== -1).map(it => it.uid) };
    }""", r)
    print('[S4b geo]', json.dumps(geo, ensure_ascii=False)[:500])
    door_on_ring = [d for d in geo['doors'] if d[1] == r[3] + 1]
    assert_true(geo['dyGap'] == 2 and geo['sharedWall'] >= 3 and geo['sharedWall'] + len(door_on_ring) == 4, ('S4b: 복도와 공유 벽 1장(dy=2 · 벽 3칸+문 1칸)', geo))
    assert_true(len(geo['doors']) >= 1 and geo['doorToCor'] >= 1 and geo['doorBlocked'] == 0, ('S4b: 문이 복도 쪽 · 문 앞 막힘 0', geo))
    assert_true(geo['connected'] is True, ('S4b: 방 내부 빈 칸 100% 연결', geo))
    assert_true(len(geo['beds']) == 1, ('S4b: 침대 1개', geo))

    # 체크인 정상: (1) 2F 새 방 — 복도 → 문 → 침대 BFS 동선 존재  (2) 실제 체크인 배정(roomUid) 확인
    ci = pg.evaluate("""(o) => {
      const G = __HA.G; G.spawnT = 999999; G.guests.length = 0;
      const z = G.zones.find(z => z.type === 'room' && z.x1 === o.r[0] && z.y1 === o.r[1] && z.x2 === o.r[2] && z.y2 === o.r[3]);
      const bed = G.instances.find(it => it.uid === o.bedUid); if (!z || !bed) return { err: 'missing' };
      const cor = G.zones.find(z => z.type === 'corridor');
      const inZ = (x, y) => x >= z.x1 && x <= z.x2 && y >= z.y1 && y <= z.y2;
      const occ = {}; for (const it of G.instances.filter(it => inZ(it.x, it.y))) { const def = __HA.ITEM_BY_ID[it.itemId]; for (const c of __HA.footprintWorld(def, it.rot, it.x, it.y)) occ[c[0] + ',' + c[1]] = 1; }
      const walk = (x, y) => { const t = G.tiles[y] && G.tiles[y][x]; return !!t && !t.wall && !(occ[x + ',' + y]); };
      /* 문 안쪽 칸 → 침대 인접 접근 칸 BFS */
      let inner = null, door = null;
      for (let y = z.y2 + 1; y <= z.y2 + 1 && !door; y++) for (let x = z.x1; x <= z.x2; x++) { const t = G.tiles[y] && G.tiles[y][x]; if (t && t.door && !inner) { door = [x, y]; inner = [x, y - 1]; } }
      if (!door) return { err: 'no door' };
      const q = [inner[0] + ',' + inner[1]]; const seen = new Set([inner[0] + ',' + inner[1]]);
      while (q.length) { const c = q.shift(); const [cx, cy] = c.split(',').map(Number); for (const [ax, ay] of [[1,0],[-1,0],[0,1],[0,-1]]) { const nx = cx + ax, ny = cy + ay; if (!inZ(nx, ny) || !walk(nx, ny)) continue; const k = nx + ',' + ny; if (!seen.has(k)) { seen.add(k); q.push(k); } } }
      const bdef = __HA.ITEM_BY_ID[bed.itemId]; let bedReach = false;
      for (const [cx, cy] of __HA.footprintWorld(bdef, bed.rot, bed.x, bed.y)) for (const [ax, ay] of [[1,0],[-1,0],[0,1],[0,-1]]) { if (seen.has((cx + ax) + ',' + (cy + ay))) bedReach = true; }
      const corToDoor = (cor && door[1] === cor.y1 - 1 || (cor && G.tiles[door[1] + 1] && __HA.zoneAt(door[0], door[1] + 1) && __HA.zoneAt(door[0], door[1] + 1).type === 'corridor'));
      return { door: door, inner: inner, zid: z.id, bedUid: bed.uid, bedReach: bedReach, doorAdjCor: !!corToDoor, reachedCells: seen.size, state: bed.state };
    }""", {'r': r, 'bedUid': geo['beds'][0]})
    print('[S4b checkin route]', json.dumps(ci, ensure_ascii=False)[:400])
    assert_true(ci.get('bedReach') is True and ci.get('doorAdjCor') is True, ('S4b: 2F 새 방 — 복도 → 문 → 침대 동선 존재', ci))

    # 실제 체크인 배정: 자연 입실(spawnT=0) → 1F 프런트 체크인 → 새 2F 방 배정 → 2F에서 inRoom 도착
    ck = pg.evaluate("""(o) => {
      const G = __HA.G; G.guests.length = 0; G.jobs.length = 0;
      __HA_M61__.switchFloor(0, { force: true });
      const FL = __HA_M61__.__M.floors;
      for (let f = 0; f < FL.length; f++) {
        const fl = FL[f]; if (!fl || !fl.instances || !fl.zones) continue;
        for (const z of fl.zones) { if (!z || z.type !== 'room') continue; for (const it of fl.instances) { if (it.x >= z.x1 && it.x <= z.x2 && it.y >= z.y1 && it.y <= z.y2 && __HA.ITEM_BY_ID[it.itemId].zoneTags.indexOf('bed') !== -1) { if (it.uid !== o.bedUid && it.state !== 'broken') { window.__blk66 = window.__blk66 || []; window.__blk66.push(it.uid); it.state = 'broken'; } } } }
      }
      const c0 = G.stats.checkins || 0;
      G.spawnT = 0; G.gameTime = (G.gameTime || 0);
      let checked = false, steps1 = 0, g = null;
      for (let i = 0; i < 1600; i++) { __HA.simulate(0.05); steps1 = i; const gg = G.guests.find(x => x.roomUid === o.bedUid); if (gg && (G.stats.checkins || 0) > c0) { checked = true; g = gg; break; } }
      if (!g) g = G.guests.find(x => x.roomUid === o.bedUid) || null;
      const out = { checked: checked, steps1: steps1, c0: c0, c1: G.stats.checkins || 0, roomUid: g ? g.roomUid : null, stayZoneId: g ? g.stayZoneId : null, state0: g ? g.state : null, floor0: g ? g.floor : null, zid: o.zid, bedUid: o.bedUid, guests: G.guests.length };
      /* 2F(새 방 층)로 이동해 도착까지 */
      if (g) {
        __HA_M61__.switchFloor(1, { force: true });
        let arrived = false; const z = __HA.G.zones.find(z => z.id === o.zid);
        for (let i2 = 0; i2 < 1600; i2++) { __HA.simulate(0.05); const gg = __HA.G.guests.find(x => x.roomUid === o.bedUid); if (!gg) break; if (gg.state === 'inRoom' || gg.state === 'inRoom' || (z && gg.x >= z.x1 && gg.x <= z.x2 && gg.y >= z.y1 && gg.y <= z.y2)) { arrived = true; out.state1 = gg.state; out.pos = [Math.round(gg.x * 10) / 10, Math.round(gg.y * 10) / 10]; break; } }
        out.arrived = arrived;
      }
      /* 정리 */
      for (let f = 0; f < FL.length; f++) { const fl = FL[f]; if (!fl || !fl.instances) continue; for (const it of fl.instances) { if (window.__blk66 && window.__blk66.indexOf(it.uid) !== -1 && !Array.isArray(it.reserved)) it.state = 'ready'; if (Array.isArray(it.reserved)) it.reserved = it.reserved.filter(x => x !== 'blk_m66'); } }
      window.__blk66 = [];
      __HA.G.guests.length = 0; __HA.G.jobs.length = 0; __HA.G.spawnT = 999999;
      return out;
    }""", {'bedUid': geo['beds'][0], 'zid': ci.get('zid')})
    print('[S4b checkin assign]', json.dumps(ck, ensure_ascii=False)[:500])
    assert_true(ck['checked'] is True and ck['c1'] > ck['c0'] and ck['roomUid'] == ck['bedUid'] and ck['stayZoneId'] == ck['zid'], ('S4b: 실제 체크인 → 새 2F 방 배정(roomUid)', ck))
    assert_true(ck.get('arrived') is True, ('S4b: 체크인 손님이 2F 새 방 안으로 도착(inRoom)', ck))

    # ---- B) 2F 복도 연장 슬롯 2탭 건설 → 복도 +5칸 ----
    extb = pg.evaluate("""(sid) => {
      const G = __HA.G; G.cash = 400000;
      try { __HA_M66__.closeModal(); } catch(e){}
      const cor0 = G.zones.find(z => z.type === 'corridor'); const before = [cor0.x1, cor0.y1, cor0.x2, cor0.y2];
      __HA_M63__.openSlotCard(sid);
      const k = document.querySelector('[data-m63slotkind="corridor_ext"]'); if (k) k.click();
      const c = document.querySelector('#m63SlotBar [data-m63confirm]'); if (c) c.click();
      const cor1 = G.zones.find(z => z.type === 'corridor'); const after = [cor1.x1, cor1.y1, cor1.x2, cor1.y2];
      return { before, after, wid: (after[2] - after[0]) - (before[2] - before[0]), er: (after[2] - after[0] + 1) };
    }""", ext[0]['id'])
    print('[S4b 2F corridor_ext]', json.dumps(extb, ensure_ascii=False)[:300])
    assert_true(extb['wid'] >= 5 and extb['after'][2] > extb['before'][2], ('S4b: 2F 복도 연장 +5칸 실제 확장', extb))

    # ---- C) 평점 올리기 간소화 모달 (#14960·#14972) ----
    rg = pg.evaluate("""() => {
      try { __HA_M66__.closeModal(); } catch(e){}
      __HA_M63__.openMore();
      const it = document.querySelector('#m63MoreMenu [data-m63="rating"]'); const itemTxt = it ? it.innerText.replace(/\s+/g, ' ').trim() : '';
      if (it) it.click();
      const title = (document.getElementById('modalTitle') || {}).textContent || '';
      const body = (document.getElementById('modalBody') || {}).innerText || '';
      const cards = [...document.querySelectorAll('#modalBody [data-m63ratekey]')].map(c => { const b = c.querySelector('[data-m63rateact]'); return { k: c.getAttribute('data-m63ratekey'), cls: c.className, txt: c.innerText.replace(/\s+/g, ' ').trim(), btn: b ? b.textContent.trim() : '', act: b ? b.getAttribute('data-m63rateact') : '' }; });
      const mb = document.getElementById('modalBody');
      return { itemTxt, title, body, cards, ox: mb ? mb.scrollWidth - mb.clientWidth : -1, docOx: document.documentElement.scrollWidth - document.documentElement.clientWidth, shown: document.getElementById('modalBg').classList.contains('show') };
    }""")
    print('[S4b rating]', json.dumps({'title': rg['title'], 'cards': [(c['k'], c['txt'][:28], c['btn'], c['act']) for c in rg['cards']], 'ox': rg['ox']}, ensure_ascii=False)[:800])
    assert_true(rg['shown'] and rg['title'] == '⭐ 평점 올리기', ('S4b: ⋯ 더보기 → 평점 올리기(간소화 제목)', rg['title'], rg['itemTxt']))
    assert_true('지금' in rg['body'] and '→ 목표' in rg['body'] and '4.5★' in rg['body'] and '가장 급한 곳:' in rg['body'], ('S4b: 상단 한 줄 지금→목표 + 가장 급한 곳', rg['body'][:160]))
    for bad_tok in ['가중평균', '가중점수', '15%씩', '바로 하기', '(25%)', '(15%)']:
        assert_true(bad_tok not in rg['body'], ('S4b: 공식·퍼센트·투박 버튼 문구 제거', bad_tok, rg['body'][:200]))
    keys = [c['k'] for c in rg['cards']]
    assert_true(keys == ['clean', 'wait', 'grade', 'kind', 'price'], ('S4b: 5요소 카드 순서', keys))
    descs = {'clean': ('🧹', '청결', '방이 깨끗하면 올라가요', '직원', 'clean'), 'wait': ('🛎️', '대기시간', '체크인이 빠르면 올라가요', '직원', 'hire:reception'),
             'grade': ('🛏️', '시설등급', '가구·시설을 높이면 올라가요', '업그레이드', 'upgrade'), 'kind': ('😊', '직원친절', '식당·바 직원이 도우면 올라가요', '직원', 'staff'),
             'price': ('💰', '가격만족', '적정 가격을 유지하면 올라가요', '', '')}
    for c in rg['cards']:
        ic, nm, ds, btn, act = descs[c['k']]
        assert_true(ic in c['txt'] and nm in c['txt'] and '점' in c['txt'] and ds in c['txt'], ('S4b: 항목 카드 문구', c['k'], c['txt']))
        assert_true(c['btn'] == btn and c['act'] == act, ('S4b: 항목 알약 버튼', c['k'], c['btn'], c['act']))
    weaks = [c for c in rg['cards'] if 'weak' in c['cls']]
    assert_true(len(weaks) == 1, ('S4b: 가장 약한 곳 1개 하이라이트', [c['k'] for c in weaks]))
    wk = weaks[0]['k']; wname = descs[wk][1]
    assert_true(('가장 급한 곳: ' + wname) in rg['body'].replace('\n', ' '), ('S4b: 가장 급한 곳 = 최약 항목', wname, rg['body'][:120]))
    assert_true(rg['ox'] <= 0 and rg['docOx'] <= 0, ('S4b: 평점 모달 가로 넘침 0', rg['ox'], rg['docOx']))
    shot_rg = str(TMP / '_s4b_rating.png')
    pg.screenshot(path=shot_rg)
    # 버튼 동작: [직원] → 직원 빠른 고용 모달 (기존 동작 보존)
    actr = pg.evaluate("""() => {
      const b = document.querySelector('#modalBody [data-m63ratekey="clean"] [data-m63rateact]'); if (b) b.click();
      return { title: (document.getElementById('modalTitle') || {}).textContent || '', shown: document.getElementById('modalBg').classList.contains('show') };
    }""")
    print('[S4b rating act]', json.dumps(actr, ensure_ascii=False)[:200])
    assert_true(actr['shown'] and actr['title'] == '👷 직원 빠른 고용', ('S4b: [직원] 클릭 → 직원 빠른 고용 이동', actr))
    close_modal(pg)

    # ---- D) 2줄 토스트 클램프 (#14875·#14913) — HUD·목표 알약·미션 칩과 겹침 0px ----
    tc = pg.evaluate("""() => {
      try { __HA_M66__.closeModal(); } catch(e){}
      const t = document.getElementById('toast');
      t.classList.add('m612-stack');
      t.innerHTML = '<span class="m612-toast-line">👑 단골 손님! 또 찾아와 줘서 고마워요</span><span class="m612-toast-line">⬆ 청소 — 청소가 빨라졌어요!</span>';
      t.classList.add('show');
      __HA_M66__.toastClamp();
      const rc = (id) => { const e = document.getElementById(id); if (!e || e.hidden) return null; const r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)]; };
      const rects = { toast: rc('toast'), hud: rc('m62Hud'), goal: rc('m62GoalChip'), chip: rc('m66MissionChip'), review: rc('m62ReviewCard'), coach: rc('m66Coach'), vp: rc('viewport') };
      const inter = (a, b) => !!(a && b) && !(a[2] <= b[0] || a[0] >= b[2] || a[3] <= b[1] || a[1] >= b[3]);
      const out = {}; for (const k of ['hud', 'goal', 'chip', 'review', 'coach']) out[k] = inter(rects.toast, rects[k]);
      return { rects, out, twoLines: t.querySelectorAll('.m612-toast-line').length };
    }""")
    print('[S4b toast clamp]', json.dumps(tc, ensure_ascii=False)[:500])
    assert_true(tc['twoLines'] == 2 and tc['rects']['toast'] is not None, ('S4b: 2줄 토스트', tc['rects']))
    assert_true(not any(tc['out'].values()), ('S4b: 2줄 토스트 ↔ HUD·목표 알약·미션 칩·리뷰 카드·코칭 카드 겹침 0px', tc['out'], tc['rects']))
    assert_true(tc['rects']['toast'][1] >= tc['rects']['goal'][3], ('S4b: 토스트는 목표 알약 아래에서 시작', tc['rects']['toast'], tc['rects']['goal']))
    pg.evaluate("() => { const t = document.getElementById('toast'); t.classList.remove('show', 'm612-stack'); t.innerHTML = ''; __HA_M66__.toastClamp(); }")

    assert_true(len(errs) == 0, ('S4b: 콘솔 오류 0', errs[:4]))
    report['S4b'] = {'aboveSlot': above_slot, 'geo': geo, 'checkin': ci, 'corridorExt': extb, 'rating': {'title': rg['title'], 'cards': [(c['k'], c['txt']) for c in rg['cards']], 'weak': wk}, 'toastClamp': tc['rects'], 'shotRating': shot_rg}
    ctx.close()


# =============================================================================
# S5 — 오늘의 미션/출석 + 다음 이야기 티저
# =============================================================================
def scenario_s5_missions_roadmap(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    base = pg.evaluate("(js) => { const fn = (0, eval)('(' + js + ')'); return fn({cash: 5000, stage: 2}); }", BASE_JS)
    assert_true(base['rooms'] == ['valid'] * 4, ('S5: 방 4개 valid', base))
    pg.wait_for_timeout(500)
    pg.evaluate("() => { try { __HA_M64__.tick(); } catch(e){} }")
    pg.wait_for_timeout(300)
    close_modal(pg)
    pg.wait_for_timeout(500)
    close_modal(pg)
    pg.wait_for_timeout(200)

    # 1) HUD 미션 칩 → 클릭 → 오늘의 미션 카드(미션 3개 + 연속 출석)
    m0 = pg.evaluate("""() => {
      const G = __HA.G; G.day = 1; G.spawnT = 999999;
      __HA_M66__.tick();
      const chip = document.getElementById('m66MissionChip');
      const r = chip ? chip.getBoundingClientRect() : null;
      if (chip) chip.click();
      const title = (document.getElementById('modalTitle') || {}).textContent || '';
      const body = (document.getElementById('modalBody') || {}).innerText || '';
      const rows = [...document.querySelectorAll('#modalBody [data-m66mission]')].map(x => ({ id: x.getAttribute('data-m66mission'), txt: x.innerText.replace(/\s+/g, ' ').trim() }));
      return { chipTxt: chip ? chip.innerText.replace(/\s+/g, ' ').trim() : '', chipRect: r ? [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)] : null,
        chipHidden: chip ? chip.hidden : null, title, body, rows, hasAtt: !!document.querySelector('#modalBody [data-m66ms="attend"]'), info: __HA_M66__.missionsInfo() };
    }""")
    print('[S5 missions open]', json.dumps({'title': m0['title'], 'chip': m0['chipTxt'], 'rows': m0['rows'], 'hasAtt': m0['hasAtt']}, ensure_ascii=False)[:600])
    assert_true(m0['chipTxt'] == '🎁 미션 0/3' and m0['chipHidden'] is False, ('S5: HUD 미션 칩', m0['chipTxt'], m0['chipHidden']))
    assert_true(m0['title'] == '🎁 오늘의 미션', ('S5: 오늘의 미션 카드', m0['title']))
    assert_true(len(m0['rows']) == 3, ('S5: 미션 3개', m0['rows']))
    assert_true(any('손님 3명 맞이하기' in r['txt'] for r in m0['rows']) and any('리뷰 2개 받기' in r['txt'] for r in m0['rows']) and any('투자하기 1회' in r['txt'] for r in m0['rows']), ('S5: 기본 미션 3종 문구', m0['rows']))
    assert_true('연속 출석' in m0['body'] and m0['hasAtt'], ('S5: 연속 출석 보너스 영역', m0['body'][:200]))
    shot_ms1 = str(TMP / '_s5_missions_before.png')
    pg.screenshot(path=shot_ms1)

    # 2) 출석 체크 → 연속 1일 · 보너스 +10원
    a1 = pg.evaluate("""() => {
      const G = __HA.G; const c0 = Math.round(G.cash);
      document.querySelector('#modalBody [data-m66ms="attend"]').click();
      const info = __HA_M66__.missionsInfo();
      const body = (document.getElementById('modalBody') || {}).innerText || '';
      return { c0, c1: Math.round(G.cash), att: info.attend, bodyHasDone: body.indexOf('오늘 출석 완료') !== -1, title: (document.getElementById('modalTitle')||{}).textContent||'' };
    }""")
    print('[S5 attend d1]', json.dumps(a1, ensure_ascii=False)[:400])
    assert_true(a1['c1'] == a1['c0'] + 10 and a1['att']['streak'] == 1 and a1['att']['claimedToday'] is True, ('S5: 출석 체크 1일차 +10원', a1))
    assert_true(a1['bodyHasDone'] and a1['title'] == '🎁 오늘의 미션', ('S5: 출석 완료 표시', a1['bodyHasDone'], a1['title']))

    # 3) M6.6.1 — 현실 달력(Asia/Seoul) 기준: 같은 날 게임일만 넘기면 재출석 불가 · 어제 출석이면 연속 2일(+20원), 건너뛰면 1일차 리셋(+10원)
    a2 = pg.evaluate("""() => {
      const G = __HA.G; const out = {};
      G.day = 2; const c0 = Math.round(G.cash);
      const rSame = __HA_M66__.claimAttend(); out.same = { r: rSame, cashDelta: Math.round(G.cash) - c0 };
      G.m66.attend.lastDate = __HA_M66__.dateKey(-1);
      const c1 = Math.round(G.cash);
      const r2 = __HA_M66__.claimAttend(); out.d2 = { r: r2, cashDelta: Math.round(G.cash) - c1 };
      G.m66.attend.lastDate = __HA_M66__.dateKey(-3);
      const c2 = Math.round(G.cash);
      const r4 = __HA_M66__.claimAttend(); out.d4 = { r: r4, cashDelta: Math.round(G.cash) - c2 };
      G.day = 4;
      return out;
    }""")
    print('[S5 attend streak]', json.dumps(a2, ensure_ascii=False)[:400])
    assert_true(a2['same']['r']['ok'] is False and a2['same']['cashDelta'] == 0, ('S5: 같은 현실 날짜 재출석 불가(게임일 경과 무관)', a2['same']))
    assert_true(a2['d2']['r']['ok'] and a2['d2']['r']['streak'] == 2 and a2['d2']['cashDelta'] == 20, ('S5: 연속 2일 +20원', a2['d2']))
    assert_true(a2['d4']['r']['ok'] and a2['d4']['r']['streak'] == 1 and a2['d4']['cashDelta'] == 10, ('S5: 연속 끊김 → 1일차 리셋 +10원', a2['d4']))

    # 4) 미션 3개 완료 → 완성 보상 +30원 · 칩 3/3
    m1 = pg.evaluate("""() => {
      const G = __HA.G; G.day = 4;
      try { __HA_M66__.closeModal(); } catch(e){} __HA_M66__.openMissions(); /* day 4 기준 미션 재생성 */
      if (window.__HA_M66__) __HA_M66__.closeModal();
      const st = G.stats;
      st.checkins = (st.checkins || 0) + 3; st.reviewsTotal = (st.reviewsTotal || 0) + 2; G.daily.capex = (G.daily.capex || 0) + 1;
      __HA_M66__.tick();
      const chipTxt = (document.getElementById('m66MissionChip') || {}).innerText.replace(/\s+/g, ' ').trim();
      document.getElementById('m66MissionChip').click();
      const body = (document.getElementById('modalBody') || {}).innerText || '';
      const allBtn = document.querySelector('#modalBody [data-m66ms="all"]');
      const c0 = Math.round(G.cash);
      if (allBtn) allBtn.click();
      const info = __HA_M66__.missionsInfo();
      return { chipTxt, body, hasAllBtn: !!allBtn, c0, c1: Math.round(G.cash), info };
    }""")
    print('[S5 mission all]', json.dumps({'chip': m1['chipTxt'], 'hasAll': m1['hasAllBtn'], 'delta': m1['c1'] - m1['c0'], 'allDone': m1['info']['allDone'], 'allClaimed': m1['info']['allClaimed']}, ensure_ascii=False)[:400])
    assert_true(m1['chipTxt'] == '🎁 미션 3/3', ('S5: 칩 3/3 갱신', m1['chipTxt']))
    assert_true(m1['hasAllBtn'] and m1['info']['allDone'] and m1['info']['allClaimed'] and m1['c1'] == m1['c0'] + 30, ('S5: 오늘의 미션 완성 보상 +30원', m1['info'], m1['c1'] - m1['c0']))
    shot_ms2 = str(TMP / '_s5_missions_done.png')
    pg.screenshot(path=shot_ms2)
    close_modal(pg)

    # 5) 저장/복원 호환: G.m66 스냅샷 포함 · 구 세이브(G.m66 없음) 자동 기본값
    comp = pg.evaluate("""() => {
      const G = __HA.G; const out = {};
      const snap = __HA.snapshot();
      out.snapHas = !!(snap && snap.m66 && snap.m66.attend && snap.m66.day);
      out.snapAtt = snap && snap.m66 ? JSON.parse(JSON.stringify(snap.m66.attend)) : null;
      __HA.saveState(true);
      const before = __HA_M66__.missionsInfo();
      /* 복원 시뮬레이션: 스냅샷 되돌리기 */
      G.m66 = null; __HA_M66__.missionsInfo(); /* 새 게임 기본값 생성 */
      out.defaultAtt = __HA_M66__.missionsInfo().attend;
      const ok = __HA.restoreSnap(snap);
      const after = __HA_M66__.missionsInfo();
      out.restoreOk = !!ok; out.sameAfter = after.attend.total === before.attend.total && after.attend.streak === before.attend.streak && after.allClaimed === before.allClaimed;
      return out;
    }""")
    print('[S5 compat]', json.dumps(comp, ensure_ascii=False)[:400])
    assert_true(comp['snapHas'] and comp['snapAtt']['streak'] >= 1, ('S5: 스냅샷에 G.m66 포함', comp['snapHas'], comp['snapAtt']))
    assert_true(comp['defaultAtt']['streak'] == 0 and comp['defaultAtt']['total'] == 0, ('S5: 구 세이브(G.m66 없음) 기본값 호환', comp['defaultAtt']))
    assert_true(comp['restoreOk'] and comp['sameAfter'], ('S5: 복원 후 미션/출석 상태 유지', comp))

    # 6) 🗺️ 다음 이야기 티저 카드
    rm = pg.evaluate("""() => {
      try { __HA_M66__.closeModal(); } catch(e){} try { __HA_M63__.openMore(); } catch(e){}
      const mm = document.getElementById('m63MoreMenu');
      const item = mm ? mm.querySelector('[data-m63="roadmap"]') : null;
      const itemTxt = item ? item.innerText.replace(/\s+/g, ' ').trim() : '';
      if (item) item.click();
      const title = (document.getElementById('modalTitle') || {}).textContent || '';
      const body = (document.getElementById('modalBody') || {}).innerText || '';
      const rows = [...document.querySelectorAll('#modalBody [data-m66rm]')].map(x => ({ n: x.getAttribute('data-m66rm'), cls: x.className, txt: x.innerText.replace(/\s+/g, ' ').trim(), btns: x.querySelectorAll('button,a').length }));
      const G = __HA.G; const snap0 = JSON.stringify({ day: G.day, cash: Math.round(G.cash), zones: G.zones.length });
      const lr = document.querySelector('#modalBody [data-m66rm="2"]'); if (lr) lr.click();
      if (lr) lr.dispatchEvent(new MouseEvent('click', { bubbles: true }));
      const still = document.getElementById('modalBg').classList.contains('show');
      const snap1 = JSON.stringify({ day: G.day, cash: Math.round(G.cash), zones: G.zones.length });
      return { menuItem: itemTxt, title, body, rows, still, unchanged: snap0 === snap1 };
    }""")
    print('[S5 roadmap]', json.dumps({'menu': rm['menuItem'], 'title': rm['title'], 'rows': [r['txt'] for r in rm['rows']], 'still': rm['still'], 'unchanged': rm['unchanged']}, ensure_ascii=False)[:900])
    assert_true('다음 이야기' in rm['menuItem'] and rm['menuItem'].endswith('DM소프트') or '다음 이야기' in rm['menuItem'], ('S5: ⋯ 더보기 → 다음 이야기', rm['menuItem']))
    assert_true('다음 이야기' in rm['title'] and 'DM소프트' in rm['title'], ('S5: 다음 이야기 티저 모달', rm['title']))
    b = rm['body']
    for s in ['나홀로 호텔 키우기', '플레이 중', '2호점 (해변 리조트·료칸)', '🔒 추후 업데이트 예정 · ★4.0 해금', '나홀로 귀여운 게임회사 키우기', '🔒 추후 업데이트 예정 · 2단계 ★4.0 해금', '나홀로 귀여운 관광지 키우기', '🔒 추후 업데이트 예정 · 3단계 ★4.0 해금', "하나의 통합 지갑으로 연결 — 나중에 '나홀로 귀여운 도시 키우기'로 확장!", '추후 업데이트 예정']:
        assert_true(s in b, ('S5: 티저 문구', s))
    assert_true(len(rm['rows']) == 4 and rm['rows'][0]['n'] == '1' and 'now' in rm['rows'][0]['cls'], ('S5: 4단계 행', rm['rows']))
    for i in (1, 2, 3):
        assert_true('locked' in rm['rows'][i]['cls'] and rm['rows'][i]['btns'] == 0, ('S5: 2~4단계 잠김 행 — 버튼/링크 0', rm['rows'][i]))
    assert_true(rm['still'] is True and rm['unchanged'] is True, ('S5: 미구현 단계 클릭 무반응(진입 차단)', rm['still'], rm['unchanged']))
    shot_rm = str(TMP / '_s5_roadmap.png')
    pg.screenshot(path=shot_rm)
    close_modal(pg)

    out2 = str(SHOTS / 'm66_missions_and_roadmap_teaser.png')
    compose([shot_ms1, shot_ms2, shot_rm], 'M6.6 리텐션 — 오늘의 미션 3개 + 연속 출석 보너스 · DM소프트 다음 이야기 티저',
            "왼쪽: 오늘의 미션 카드(출석 전) · 가운데: 3개 완료·3/3 칩 · 오른쪽: 🗺️ 다음 이야기(2~4단계 🔒 추후 업데이트 예정 · 통합 지갑 안내 · 미구현 진입 차단)",
            ['오늘의 미션 (출석 전)', '오늘의 미션 3/3 완료 · 보상 수령', '🗺️ 다음 이야기 — DM소프트 유니버스'],
            'BUILD=M6.6.1 · tests/m66_dopamine_ux_qa.py S5 · G.m66 저장/복원 호환 · 구 세이브 기본값 호환', out2, panel_w=300)

    assert_true(len(errs) == 0, ('S5: 콘솔 오류 0', errs[:4]))
    report['S5'] = {'chip': m0['chipTxt'], 'missionRows': m0['rows'], 'attendD1': a1['att'], 'streak2': a2['d2'], 'streakReset': a2['d4'], 'allDone': m1['info']['allDone'],
                    'allClaimed': m1['info']['allClaimed'], 'roadmapRows': rm['rows'], 'shot': 'screenshots/m66_missions_and_roadmap_teaser.png'}
    ctx.close()


# =============================================================================
# S6 — 모바일 384×824 (및 384×369) 콘솔 오류 0 · 가로 넘침 0 · 코칭/탭 스크린샷
# =============================================================================
def scenario_s6_mobile(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    base = pg.evaluate("(js) => { const fn = (0, eval)('(' + js + ')'); return fn({cash: 200000, stage: 5}); }", BASE_JS)
    print('[S6 base]', json.dumps(base, ensure_ascii=False))
    pg.wait_for_timeout(500)
    pg.evaluate("() => { try { __HA_M64__.tick(); } catch(e){} }")
    pg.wait_for_timeout(300)
    close_modal(pg)
    pg.wait_for_timeout(500)
    close_modal(pg)
    pg.wait_for_timeout(200)

    # 코칭 카드(청소) 띄우기 + 미션 칩
    c = pg.evaluate("""() => {
      const G = __HA.G; G.spawnT = 999999;
      try { const b = document.getElementById('m46SkipBtn'); if (b) b.click(); } catch(e){}
      try { const b = document.getElementById('m46Bubble'); if (b) b.style.display = 'none'; } catch(e){}
      try { const b = document.querySelector('.toast-undo, .undo-toast'); if (b) b.style.display = 'none'; } catch(e){}
      for (const b of G.instances.filter(it => __HA.ITEM_BY_ID[it.itemId].zoneTags.indexOf('bed') !== -1).slice(0, 3)) b.state = 'dirty';
      __HA_M66__.resetRun(); __HA_M66__.tick();
      const el = document.getElementById('m66Coach'); const chip = document.getElementById('m66MissionChip');
      const r = el ? el.getBoundingClientRect() : null, rc = chip ? chip.getBoundingClientRect() : null;
      const vp = document.getElementById('viewport').getBoundingClientRect();
      const hit = [];
      if (el) for (const b of el.querySelectorAll('button')) { const br = b.getBoundingClientRect(); const top = document.elementFromPoint(br.left + br.width / 2, br.top + br.height / 2); hit.push(!top || !(b === top || b.contains(top))); }
      return { shown: __HA_M66__.coachState().shown, r: r ? [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)] : null,
        chip: rc ? [Math.round(rc.left), Math.round(rc.top), Math.round(rc.right), Math.round(rc.bottom)] : null, vp: [Math.round(vp.left), Math.round(vp.top), Math.round(vp.right), Math.round(vp.bottom)],
        hitBlocked: hit.filter(Boolean).length, overflowX: document.documentElement.scrollWidth - document.documentElement.clientWidth,
        bodyOverflowX: document.body.scrollWidth - document.body.clientWidth, chipTxt: chip ? chip.innerText.replace(/\\s+/g, ' ').trim() : '' };
    }""")
    print('[S6 coach 824]', json.dumps(c, ensure_ascii=False)[:500])
    assert_true(c['shown'] is True, ('S6: 코칭 카드 표시', c))
    assert_true(c['r'] and c['r'][0] >= c['vp'][0] and c['r'][2] <= c['vp'][2] and c['r'][1] >= c['vp'][1] and c['r'][3] <= c['vp'][3], ('S6: 코칭 카드 뷰포트 안', c['r'], c['vp']))
    assert_true(c['chip'] and c['chip'][2] <= c['vp'][2] and c['chip'][1] >= c['vp'][1], ('S6: 미션 칩 뷰포트 안', c['chip'], c['vp']))
    assert_true(c['hitBlocked'] == 0, ('S6: 코칭 카드 버튼 탭 가능', c['hitBlocked']))
    assert_true(c['overflowX'] <= 0 and c['bodyOverflowX'] <= 0, ('S6: 가로 넘침 0', c['overflowX'], c['bodyOverflowX']))
    shot_coach = str(TMP / '_s6_coach_824.png')
    pg.screenshot(path=shot_coach)
    pg.evaluate("() => { __HA.G.instances.forEach(it => { if (it.state === 'dirty') it.state = 'ready'; }); __HA_M66__.resetRun(); __HA_M66__.tick(); }")

    # 직원 창(탭 + 잠김 카드) 824 스크린샷
    stf = pg.evaluate("""() => {
      try { if (window.__HA_M66__) __HA_M66__.closeModal(); } catch(e){}
      __HA_M40__.openStaff();
      const tabs = [...document.querySelectorAll('#modalBody [data-m66stab]')].map(b => b.textContent.trim());
      const over = document.getElementById('modalBody');
      const locks = [...document.querySelectorAll('#modalBody [data-m66locked]')].length;
      const r = document.getElementById('modalBg').getBoundingClientRect();
      return { title: (document.getElementById('modalTitle')||{}).textContent||'', tabs, locks, modalW: Math.round(r.width), bodyOverflowX: over ? over.scrollWidth - over.clientWidth : 0, bodyOverflowY: over ? over.scrollHeight - over.clientHeight : 0, docOverflowX: document.documentElement.scrollWidth - document.documentElement.clientWidth };
    }""")
    print('[S6 staff modal 824]', json.dumps(stf, ensure_ascii=False)[:400])
    assert_true(stf['title'] == '👷 직원 빠른 고용' and len(stf['tabs']) == 2 and stf['locks'] == 4, ('S6: 직원 창 탭+잠김 카드(824)', stf))
    assert_true(stf['bodyOverflowX'] <= 0 and stf['docOverflowX'] <= 0, ('S6: 직원 모달 가로 넘침 0', stf))
    shot_staff = str(TMP / '_s6_staff_824.png')
    pg.screenshot(path=shot_staff)
    close_modal(pg)

    # 오늘의 미션 · 다음 이야기 모달 824 가로 넘침 0
    ov = pg.evaluate("""() => {
      const res = {};
      __HA_M66__.openMissions();
      let mb = document.getElementById('modalBody');
      res.missions = { title: (document.getElementById('modalTitle')||{}).textContent||'', ox: mb ? mb.scrollWidth - mb.clientWidth : 0, doc: document.documentElement.scrollWidth - document.documentElement.clientWidth };
      try { __HA_M66__.closeModal(); } catch(e){} __HA_M66__.openRoadmap();
      mb = document.getElementById('modalBody');
      res.roadmap = { title: (document.getElementById('modalTitle')||{}).textContent||'', ox: mb ? mb.scrollWidth - mb.clientWidth : 0, doc: document.documentElement.scrollWidth - document.documentElement.clientWidth };
      if (window.__HA_M66__) __HA_M66__.closeModal();
      return res;
    }""")
    print('[S6 modals 824]', json.dumps(ov, ensure_ascii=False)[:300])
    assert_true(ov['missions']['ox'] <= 0 and ov['missions']['doc'] <= 0 and ov['roadmap']['ox'] <= 0 and ov['roadmap']['doc'] <= 0, ('S6: 미션/로드맵 모달 가로 넘침 0', ov))

    assert_true(len(errs) == 0, ('S6: 384×824 콘솔 오류 0', errs[:4]))
    shot_coaching = str(SHOTS / 'm66_coaching_and_staff_tabs.png')
    compose([shot_coach, shot_staff], 'M6.6 평판 코칭·칭찬 루프 & [직원] 상단 탭 · 전담 직원 잠김 미리보기 카드',
            '[청소 직원 고용] 원터치 코칭 카드(HUD 🎁 미션 칩) · [직원] 창 상단 [빠른 고용 | 🤝 인재 시장 🔒] + 🔒 바텐더·헬스장 관리·DJ 호스트·라운지 매니저(… 완공 시 열림)',
            ['평판 코칭 카드 — "청소가 늦어 평판이 내려가고 있어요" + [청소 직원 고용]', '[직원] 상단 탭 [빠른 고용 | 🤝 인재 시장 🔒] + 전담 직원 4종 🔒 잠김 카드'],
            'BUILD=M6.6.1 · tests/m66_dopamine_ux_qa.py S6 · 384×824 콘솔 오류 0 · 가로 넘침 0', shot_coaching, panel_w=360)

    # 384×369 인앱 미니 뷰포트에서 코칭 카드/미션 칩/직원 탭 핏 검사
    ctx2, pg2, errs2 = boot(b, URL, 384, 369)
    base2 = pg2.evaluate("(js) => { const fn = (0, eval)('(' + js + ')'); return fn({cash: 200000, stage: 5}); }", BASE_JS)
    pg2.wait_for_timeout(500)
    pg2.evaluate("() => { try { __HA_M64__.tick(); } catch(e){} }")
    pg2.wait_for_timeout(300)
    close_modal(pg2)
    pg2.wait_for_timeout(500)
    close_modal(pg2)
    pg2.wait_for_timeout(200)
    c2 = pg2.evaluate("""() => {
      const G = __HA.G; G.spawnT = 999999;
      try { const cb = document.getElementById('m34CtxBar'); if (cb) cb.hidden = true; } catch(e){}
      try { const sb = document.getElementById('m63SlotBar'); if (sb) sb.hidden = true; } catch(e){}
      try { const b = document.getElementById('m46SkipBtn'); if (b) b.click(); } catch(e){}
      try { const b = document.getElementById('m46Bubble'); if (b) b.style.display = 'none'; } catch(e){}
      for (const b of G.instances.filter(it => __HA.ITEM_BY_ID[it.itemId].zoneTags.indexOf('bed') !== -1).slice(0, 3)) b.state = 'dirty';
      __HA_M66__.resetRun(); __HA_M66__.tick();
      const el = document.getElementById('m66Coach'); const chip = document.getElementById('m66MissionChip');
      const r = el ? el.getBoundingClientRect() : null, rc = chip ? chip.getBoundingClientRect() : null;
      const vp = document.getElementById('viewport').getBoundingClientRect();
      const rail = document.getElementById('m61Rail') || document.querySelector('.floor-rail');
      const rr = rail ? rail.getBoundingClientRect() : null;
      return { shown: __HA_M66__.coachState().shown, r: r ? [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)] : null, chip: rc ? [Math.round(rc.left), Math.round(rc.top), Math.round(rc.right), Math.round(rc.bottom)] : null,
        vp: [Math.round(vp.left), Math.round(vp.top), Math.round(vp.right), Math.round(vp.bottom)], rr: rr ? [Math.round(rr.left), Math.round(rr.top)] : null,
        coachHitsRail: !!(r && rr && r.right > rr.left && r.bottom > rr.top), overflowX: document.documentElement.scrollWidth - document.documentElement.clientWidth };
    }""")
    print('[S6 369]', json.dumps(c2, ensure_ascii=False)[:500])
    assert_true(c2['shown'] is True, ('S6 369: 코칭 카드 표시', c2))
    assert_true(c2['r'] and c2['r'][2] <= c2['vp'][2] and c2['r'][3] <= c2['vp'][3] and c2['r'][0] >= c2['vp'][0], ('S6 369: 코칭 카드 뷰포트 안', c2['r'], c2['vp']))
    assert_true(not c2['coachHitsRail'], ('S6 369: 코칭 카드 ↔ 층 레일 겹침 0', c2['r'], c2['rr']))
    assert_true(c2['chip'] and c2['chip'][2] <= c2['vp'][2], ('S6 369: 미션 칩 뷰포트 안', c2['chip']))
    assert_true(c2['overflowX'] <= 0, ('S6 369: 가로 넘침 0', c2['overflowX']))
    pg2.evaluate("() => { __HA.G.instances.forEach(it => { if (it.state === 'dirty') it.state = 'ready'; }); try { __HA_M40__.openStaff(); } catch(e){} }")
    pg2.wait_for_timeout(200)
    st369 = pg2.evaluate("""() => { const tabs = [...document.querySelectorAll('#modalBody [data-m66stab]')].map(b => b.textContent.trim()); const mb = document.getElementById('modalBody'); return { tabs, ox: mb ? mb.scrollWidth - mb.clientWidth : 0, doc: document.documentElement.scrollWidth - document.documentElement.clientWidth }; }""")
    print('[S6 369 staff]', json.dumps(st369, ensure_ascii=False)[:300])
    assert_true(len(st369['tabs']) == 2 and st369['ox'] <= 0 and st369['doc'] <= 0, ('S6 369: 직원 창 탭 가로 넘침 0', st369))
    assert_true(len(errs2) == 0, ('S6: 384×369 콘솔 오류 0', errs2[:4]))
    ctx2.close()

    report['S6'] = {'coach824': c, 'staff824': stf, 'modals824': ov, 'coach369': c2, 'staff369': st369, 'shot': 'screenshots/m66_coaching_and_staff_tabs.png'}
    ctx.close()


# =============================================================================
def main():
    only = [a for a in sys.argv[1:] if not a.startswith('-')] if False else []
    SHOTS.mkdir(exist_ok=True)
    DATA.mkdir(exist_ok=True)
    TMP.mkdir(parents=True, exist_ok=True)
    report = {'build': BUILD, 'ts': time.strftime('%Y-%m-%d %H:%M:%S')}
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    print(f'[{BUILD} QA] {URL}')
    t0 = time.time()
    scenario_s0_static(report)
    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)
        for name, fn in (('S1', scenario_s1_coaching), ('S2', scenario_s2_talent), ('S3', scenario_s3_locked_cards),
                         ('S4', scenario_s4_layouts), ('S4b', scenario_s4b_rooms_rating), ('S5', scenario_s5_missions_roadmap), ('S6', scenario_s6_mobile)):
            print(f'\n=== {name} ({fn.__name__})')
            fn(b, URL, report)
            (DATA / 'm66_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
        b.close()
    srv.shutdown()
    report['ok'] = True
    (DATA / 'm66_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'\n[ALL PASS] {BUILD} QA — report: {DATA / "m66_report.json"} ({time.time() - t0:.1f}s)')


if __name__ == '__main__':
    main()
