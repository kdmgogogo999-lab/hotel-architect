#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.8.2 「나홀로 도시 키우기」 city_v2 빌드 — 호텔 엔진/아틀라스 재사용 · 완전 격리 빌드.

입력(읽기 전용):
  - city_v2/src/city_m680.css · city_v2/src/city_m680.js
  - ../m671_city_meta.json + ../m671_city_atlas.webp + ../m671_alive_atlas.webp (호텔 M6.7.1 3D 아틀라스 재사용)
  - city_v2/src/city_m682_meta.json + city_m682_atlas.webp (M6.8.2 로봇공장 산업용 설비 오버레이 · 4종×4프레임 · bake_m682_city.py 산출)
출력:
  - city_v2/dist/index.html  (단일 파일 · 아틀라스 3종 data URI 내장)
기존 호텔 산출물(mini-apps/hotel-tycoon/index.html · m2_parts/* · build_m3.py)은 일절 수정하지 않는다.
"""
import base64
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJ = HERE.parent                    # hotel-architect-project
SRC = HERE / 'src'
DIST = HERE / 'dist'
BUILD = 'M6.9.16'

HTML_TMPL = r'''<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover">
<meta name="theme-color" content="#0a0f1e">
<title>나홀로 도시 키우기</title>
<style>
/*__CSS__*/
</style>
</head>
<body data-build="__BUILD__">
<div class="app" id="app">
  <header class="hud" id="hud">
    <div class="hud-title">🏙️ <b>나홀로 도시 키우기</b><span class="hud-build">__BUILD__</span><button id="newsBtn" class="hud-news" type="button" aria-label="도시 일지">📰</button></div>
    <div class="hud-row">
      <div class="hud-cash" id="hudCash">💰 100,000원</div>
      <div class="hud-stat" id="hudStat">🚚 출고 0건</div>
    </div>
  </header>
  <main class="viewport" id="viewport" aria-label="도시 아이소메트릭 화면">
    <canvas id="cityCanvas"></canvas>
    <nav class="zone-rail" id="zoneRail" aria-label="구역 레일"></nav>
    <div class="cam-tools">
      <button class="cam-btn" id="zoomInBtn" type="button" aria-label="확대">＋</button>
      <button class="cam-btn" id="zoomOutBtn" type="button" aria-label="축소">－</button>
      <button class="cam-btn" id="centerBtn" type="button" aria-label="중앙으로">⌖</button><button class="cam-btn watch-btn" id="watchBtn" type="button" aria-label="작업 관찰 모드">관찰</button>
    </div>
    <div class="zone-lock" id="zoneLock" hidden></div>
    <div class="toast" id="toast" hidden></div>
    <button class="bn-chip" id="bnChip" type="button" hidden><span id="bnChipTxt">⚠️ 병목 0건 · 보기</span><span class="bn-chip-arrow">›</span></button>
  </main>
  <footer class="dock" id="dock">
    <div class="pj-bar" id="pjBar" hidden>
      <button class="pj-card" id="pjCard" type="button" aria-label="현재 프로젝트 정보">
        <span class="pj-card-top">
          <span class="pj-name" id="pjName">🚀 v1.0 미니 앱</span>
          <span class="pj-gauge"><i id="pjFill"></i></span>
          <span class="pj-pct" id="pjPct">0%</span>
        </span>
        <span class="pj-stats" id="pjStats">
          <span class="pj-chip code" id="pjChipCode">💻 <b>0</b></span>
          <span class="pj-chip design" id="pjChipDesign">🎨 <b>0</b></span>
          <span class="pj-chip sound" id="pjChipSound">🎵 <b>0</b></span>
          <span class="pj-chip idea" id="pjChipIdea">💡 <b>0</b></span>
        </span>
      </button>
      <button id="serverQuick" class="server-quick" type="button">🖥️ 서버 관리</button>
      <div class="pj-phase plan" id="pjPhase" role="status" aria-live="polite" aria-label="프로젝트 실시간 단계">
        <span class="pj-phase-ico" id="pjPhaseIco">📝</span>
        <div class="pj-phase-main">
          <div class="pj-phase-top"><span class="pj-phase-txt" id="pjPhaseTxt">기획 중</span><b class="pj-phase-amt" id="pjPhaseAmt"></b></div>
          <span class="pj-phase-track"><i id="pjPhaseBar"></i></span>
        </div>
        <canvas class="pj-graph" id="pjGraph" width="168" height="44" aria-hidden="true"></canvas>
      </div>
    </div>
    <div class="wh-bar" id="whBar">
      <button class="wh-info" id="whInfo" type="button" aria-label="출고 창고 정보">
        <span class="wh-ico">🏭</span><span class="wh-lbl" id="whLbl">출고 창고</span>
        <span class="wh-gauge"><i id="whFill"></i></span><span class="wh-n" id="whN">0/20</span>
      </button>
      <div class="wh-truck idle" id="whTruck" role="status" aria-live="polite" aria-label="자동 출고 트럭 상태">
        <span class="wh-truck-ico" id="whTruckIco">🚚</span>
        <div class="wh-truck-main">
          <div class="wh-truck-top"><span class="wh-truck-txt" id="whTruckTxt">다음 트럭 대기 중 · 창고 0/20</span><b class="wh-truck-amt" id="whTruckAmt"></b></div>
          <span class="wh-truck-track"><i id="whTruckBar"></i></span>
        </div>
      </div>
    </div>
    <div class="dock-hint" id="dockHint">🟦 ＋ 자리 = 복도 연장(300원) · 🟨 ＋ 자리 = 공정실 짓기</div>
    <div class="dock-btns">
      <button class="dock-btn" id="hireBtn" type="button"><span id="hireLbl">👷 직원 고용</span><small id="hireSub">작업자 1 · 로봇 1</small></button>
      <button class="dock-btn" id="buildBtn" type="button">🏗️ 시설 추가<small id="buildSub">노란 ＋와 동일</small></button>
    </div>
  </footer>
</div>
<div class="sheet-bg" id="sheetBg" hidden>
  <div class="sheet" id="sheet" role="dialog" aria-modal="true">
    <div class="sheet-head"><span id="sheetTitle"></span><button class="sheet-close" id="sheetClose" type="button" aria-label="닫기">✕</button></div>
    <div class="sheet-body" id="sheetBody"></div>
  </div>
</div>
<div class="bn-bg" id="bnBg" hidden>
  <div class="bn-card" id="bnCard" role="dialog" aria-modal="true" aria-label="병목 해결 가이드"></div>
</div>
<div id="cityDiag" aria-hidden="true"></div>
<span id="haBuildEnd" data-build-end="__BUILD__" hidden></span>
<script>
/*__JS__*/
</script>
</body>
</html>
'''


def main():
    css = (SRC / 'city_m680.css').read_text(encoding='utf-8')
    js = (SRC / 'city_m680.js').read_text(encoding='utf-8')

    meta = json.loads((PROJ / 'm671_city_meta.json').read_text(encoding='utf-8'))
    atlas_b64 = base64.b64encode((PROJ / 'm671_city_atlas.webp').read_bytes()).decode('ascii')
    meta['uri'] = 'data:image/webp;base64,' + atlas_b64
    if '/*__M671_ATLAS__*/null' not in js:
        raise SystemExit('[build_city] atlas placeholder missing')
    js = js.replace('/*__M671_ATLAS__*/null', json.dumps(meta, ensure_ascii=False, separators=(',', ':')))

    alive = dict(meta.get('alive') or {})
    alive_b64 = base64.b64encode((PROJ / 'm671_alive_atlas.webp').read_bytes()).decode('ascii')
    alive['uri'] = 'data:image/webp;base64,' + alive_b64
    if '/*__M671_ALIVE__*/null' not in js:
        raise SystemExit('[build_city] alive placeholder missing')
    js = js.replace('/*__M671_ALIVE__*/null', json.dumps(alive, ensure_ascii=False, separators=(',', ':')))

    # M6.8.2 — 로봇공장 산업용 설비 오버레이 아틀라스 (city_v2 전용 · 같은 스프라이트 키는 오버레이가 우선)
    ometa = json.loads((SRC / 'city_m682_meta.json').read_text(encoding='utf-8'))
    ob64 = base64.b64encode((SRC / 'city_m682_atlas.webp').read_bytes()).decode('ascii')
    ometa['uri'] = 'data:image/webp;base64,' + ob64
    if '/*__M682_ATLAS__*/null' not in js:
        raise SystemExit('[build_city] overlay atlas placeholder missing')
    js = js.replace('/*__M682_ATLAS__*/null', json.dumps(ometa, ensure_ascii=False, separators=(',', ':')))

    # M6.8.4 — 살아있는 공장(출고 박스트럭·도크 레벨러·상자 더미·공구함·대걸레 카트) 오버레이 아틀라스
    lmeta = json.loads((SRC / 'city_m684_meta.json').read_text(encoding='utf-8'))
    lb64 = base64.b64encode((SRC / 'city_m684_atlas.webp').read_bytes()).decode('ascii')
    lmeta['uri'] = 'data:image/webp;base64,' + lb64
    if '/*__M684_ATLAS__*/null' not in js:
        raise SystemExit('[build_city] live atlas placeholder missing')
    js = js.replace('/*__M684_ATLAS__*/null', json.dumps(lmeta, ensure_ascii=False, separators=(',', ':')))

    # M6.8.6 — 소프트회사 3D 오피스(개발자 타이핑·프로그래밍 화면) 오버레이 아틀라스 (12셀)
    smeta = json.loads((SRC / 'city_m686_meta.json').read_text(encoding='utf-8'))
    sb64 = base64.b64encode((SRC / 'city_m686_atlas.webp').read_bytes()).decode('ascii')
    smeta['uri'] = 'data:image/webp;base64,' + sb64
    if '/*__M686_ATLAS__*/null' not in js:
        raise SystemExit('[build_city] soft atlas placeholder missing')
    js = js.replace('/*__M686_ATLAS__*/null', json.dumps(smeta, ensure_ascii=False, separators=(',', ':')))

    # M6.8.8 — 소프트회사 3석 책상 아틀라스(베이스 3 · 빈자리 3 · 착석 4프레임×3 = 18셀)
    xmeta = json.loads((SRC / 'city_m688_meta.json').read_text(encoding='utf-8'))
    xb64 = base64.b64encode((SRC / 'city_m688_atlas.webp').read_bytes()).decode('ascii')
    xmeta['uri'] = 'data:image/webp;base64,' + xb64
    if '/*__M688_ATLAS__*/null' not in js:
        raise SystemExit('[build_city] soft8 atlas placeholder missing')
    js = js.replace('/*__M688_ATLAS__*/null', json.dumps(xmeta, ensure_ascii=False, separators=(',', ':')))

    imeta = json.loads((SRC/'city_m691_meta.json').read_text(encoding='utf-8'))
    imeta['uri'] = 'data:image/webp;base64,'+base64.b64encode((SRC/'city_m691_atlas.webp').read_bytes()).decode('ascii')
    js = js.replace('/*__M691_ATLAS__*/null',json.dumps(imeta,ensure_ascii=False,separators=(',',':')))
    materials = {'uri':'data:image/webp;base64,'+base64.b64encode((SRC/'city_m695_materials.webp').read_bytes()).decode('ascii')}
    js = js.replace('/*__M695_MATERIALS__*/null',json.dumps(materials,separators=(',',':')))
    humans=json.loads((SRC/'city_m6915_workers.json').read_text());humans['uri']='data:image/webp;base64,'+base64.b64encode((SRC/'city_m6915_workers.webp').read_bytes()).decode('ascii')
    js=js.replace('/*__M698_HUMANS__*/null',json.dumps(humans,separators=(',',':')))
    # M6.9.16 — 실내(사무실·회의실·탕비실·휴게실·은행) 셀 아틀라스
    rmeta=json.loads((SRC/'city_m6916_rooms_meta.json').read_text())
    rmeta['uri']='data:image/webp;base64,'+base64.b64encode((SRC/'city_m6916_rooms_atlas.webp').read_bytes()).decode('ascii')
    if '/*__M6916_ROOMS__*/null' not in js:
        raise SystemExit('[build_city] rooms placeholder missing')
    js=js.replace('/*__M6916_ROOMS__*/null',json.dumps(rmeta,ensure_ascii=False,separators=(',',':')))
    html = (HTML_TMPL.replace('/*__CSS__*/', css)
                      .replace('/*__JS__*/', js)
                      .replace('__BUILD__', BUILD))
    DIST.mkdir(parents=True, exist_ok=True)
    out = DIST / 'index.html'
    out.write_text(html, encoding='utf-8')
    print('[build_city] wrote', out, out.stat().st_size, 'bytes · BUILD=' + BUILD,
          '· atlas', len(atlas_b64), 'b64 · alive', len(alive_b64), 'b64 · overlay', len(ob64), 'b64 · soft', len(sb64), 'b64 · soft8', len(xb64), 'b64')


if __name__ == '__main__':
    main()
