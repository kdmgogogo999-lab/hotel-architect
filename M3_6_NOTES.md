# 몽글몽글 호텔 아키텍트 — M3.6 · 가로등 불빛 완화 · 토스트 정리 (2026-12-26)

**미니앱**: `e087ab6f-3c6d-45a4-9a25-108b85a9c105` (몽글몽글 호텔 아키텍트)
**배포 파일**: `mini-apps/hotel-tycoon/index.html` (528,913 bytes · md5 `2ba1f6b300462ef4ce31311dbf6c52f2`) + 아틀라스 7장(m3_atlas_0..5.webp + m3_atlas_shadow.webp, 변경 없음)
**빌드**: `python3 hotel-architect-project/build_m3.py` (결정적, 504,064 chars)
**백업**: `backup/m3_6_index_before.html` · `m3_6_m3_view.js` · `m3_6_m3_style_extra.css` · `m3_6_m3_ui_extra.js` · `m3_6_build_m3.py`
**배포**: `mini-app update e087ab6f-… --file mini-apps/hotel-tycoon/index.html --seen p4IerbzxtRaSaJRCLhanBBUzcvTpIg0MMs3V0JEygxaw` → `ok: updated` · 파일 7개 동봉 · **“Its 29 saved values are kept”** · 새 seen `p4IerbzxtRaSaJRCLhanBBb9s6ThcukiBgPyhWpiVJ2g` · 배포 전/후 `mini-app state get` **29키 값 완전 동일**(긴 값 5개=ha_m1_saveA/B·ha_v1_map·ha_v4_slot_4cecd64c-eb3c-9398_A/B 포함 전부 대조) · `mini-app pull` 바이트 일치(md5 `2ba1f6b3…`)
- `mini-app update` 경고 `clipboard_blocked` 1건은 이전부터 있던 것으로 이번 변경과 무관.

---

## 1. 가로등 / 야간 불빛 완화 (동명님 2026-12-26 13:14 “가로등 불 때문에 잘안보여”)

### 원인
`m2_parts/m3_view.js` `applyTint()` 의 심야(`deep`) 연출:
- 아이템 조명(프런트 책상 스탠드 LOB01, 샹들리에 LOB07 등 `ITEM_META[..].lights`, 최대 22개)을 `globalCompositeOperation='lighter'` 로 **반경 `dist×ppu×0.85`(min 24px), 중심 알파 최대 0.92**(`0.80×deep`)** 로 그려 로비가 하얗게 날아갔다**.
- 창문 글로우: 반경 `1.8×ppu`(min 18px), 알파 `0.62×deep`.
- 입구 등불 2개: 반경 `3.0×ppu×0.72`(min 20px), 알파 `0.86×deep`.
- 밤 틴트: multiply `rgb(66,82,176)` @ 0.90 + overlay `rgb(44,58,150)` @ 0.30 → 장면이 지나치게 어두워 불빛만 도드라졌다.

### 수정 (전부 `m3_view.js` — 그릴 때 쓰는 알파·반경·틴트만 조정, 로직/구조 변경 없음)

| 대상 | 이전 (M3.5) | 이후 (M3.6) |
|---|---|---|
| 아이템 램프 | 반경 `max(24, d·ppu·0.85)` | 반경 `max(14, d·ppu·0.42)` (약 45%) |
|  | 중심 알파 `min(0.92, 0.80·deep·(0.85+0.15sin))` | 중심 알파 `min(0.14, 0.085·deep·li·(0.85+0.15sin))` — **0.08~0.14 이하의 은은한 톤**, `li=clamp(L.i/1.2, 0.55, 1.4)` 로 밝은 등(샹들리에 i=1.9)은 최대 0.14까지 |
|  | 중간 스톱 0.45: `a×0.4` | 0.5: `a×0.42` |
| 창문 글로우 | 반경 `max(18, 1.8·ppu)` · 알파 `0.62·deep` | 반경 `max(10, 0.85·ppu)` · 알파 `0.10·deep` (중간 0.042) |
| 입구 등불 | 반경 `max(20, 3.0·ppu·0.72)` · 알파 `0.86·deep` | 반경 `max(12, 3.0·ppu·0.30)` · 알파 `0.12·deep` (중간 0.05) |
| 밤 틴트 multiply | `mix(255,66/82/176)` @ `0.90·deep` | `mix(255,106/124/212)` @ `0.76·deep` — 덜 어둡고 은은한 달빛 남색 |
| 밤 틴트 overlay | `rgb(44,58,150)` @ `0.30·deep` | `rgb(56,74,170)` @ `0.16·deep` |
| 노을 multiply | `rgb(255,193,123)` @ `0.48·sunset` | `rgb(255,209,159)` @ `0.34·sunset` |
| 노을 overlay | `rgb(255,132,78)` @ `0.34·sunset` | 동일 색 @ `0.20·sunset` |
| 노을 lighter | `rgb(255,136,50)` @ `0.16·sunset` | 동일 색 @ `0.06·sunset` |

`im.lights` 메타(`m3_meta.json`)·아틀라스·베이킹은 건드리지 않았다.

## 2. 토스트 위치 이동 (`m2_parts/m3_style_extra.css`)

- 하단 `다음 목표` 카드(`.guide-pill`, bottom 기준)와 겹치던 `.toast` 를 **뷰포트 상단**(`.topbar` 바로 아래)으로 이동.
  ```css
  /* ===== M3.6 · 토스트를 상단 HUD 아래로 이동 — 하단 '다음 목표' 카드와 겹침 제거 ===== */
  .toast {
    top: 6px; bottom: auto;
    transform: translateX(-50%) translateY(-4px);
    padding: 5px 12px; font-size: 11.5px;
    box-shadow: 0 4px 12px rgba(30, 18, 8, 0.22);
  }
  .toast.show { transform: translateX(-50%) translateY(0); }
  ```
- 짧은 화면(`@media (max-height: 520px)`, 실기기 384×369)에서는 슬림하게:
  `.toast { top: 4px; bottom: auto; font-size: 9.5px; padding: 3px 9px; max-width: calc(100% - 76px); }` (기존 `bottom:4px / 10.5px / 5px 10px` 교체) → 높이 **19px**, 우측 사이드 툴(+/-/⌖…)과도 겹치지 않게 오른쪽 여백 확보.

### 실측 (WebGL 완전 차단 · 384×369 · dsf 2.8125)
- `toast` top **67** / bottom **86** / height **19** / left 106 · right 278 · 텍스트 `🏨 몽글몽글 호텔에 오신 걸 환영해요!`
- `.topbar` bottom 63 = `#viewport` top 63 → 토스트가 **상단 HUD 바로 아래 4px**
- `#guidePill` top **220** / bottom 250 → **겹침 없음**(`overlapGuide:false`), 최하단 `다음 목표` 카드 전체가 그대로 보임.
- 390×844: `.toast` top 87 (topbar bottom 81+6), height 26, guide top 606 → 겹침 없음(이 환경은 소프트웨어 Canvas ~1fps라 스크린샷은 생략, 좌표만 측정).

## 3. 버전 표기
- `build_m3.py`·`m3_ui_extra.js`·`m3_view.js`: `BUILD=M3.6` · `M3.6 · 3D ISO` · `M3.6 진단 정보` · `data-build-end="M3.6"` · `__HA_DIAG__.build='M3.6'`.

---

## 4. 검증 결과 (WebGL 완전 차단 `--disable-webgl --disable-webgl2 --disable-3d-apis`)

| 검증 | 결과 |
|---|---|
| `python3 hotel-architect-project/tests/verify_m1.py` (무수정) | **18/18 passed** (esprima OK · QuickJS eval OK) |
| `python3 hotel-architect-project/tests/ui_smoke.py` | **예외 0** (`[ui] smoke finished without exceptions`) |
| `/workspace/tmp/pw/bin/python hotel-architect-project/tests/m36_shots.py` (신규) | 측정·스크린샷 성공 · 콘솔/페이지 오류 **0** |

### 시간대 평균 밝기 (384×369, 캔버스 픽셀 표본, m36_shots 실측)
| 시간 | R | G | B | 비고 |
|---|---|---|---|---|
| 12:00 낮 | 159.9 | 172.1 | 115.4 | 기준 |
| 17:9 노을 | 184.9 | 171.8 | 103.6 | 낮보다 붉고 푸름 ↓ (r−b 81.3 > 44.5+10), r > 낮+15 ✓ |
| 21.5 밤 | 90.8 | 105.7 | 108.3 | 밤합/낮합 = **0.68** (<0.82) · B−R **17.5** (>8) ✓ — m31_qa 틴트 단언 조건 모두 충족 |

(밤 화면은 이전 M3.5 대비 장면 평균이 밝아지고(과도한 어둠·하얀 번짐 제거), 불빛은 은은한 웜톤만 남음.)

### 스크린샷 (직접 눈으로 확인 완료)
- `screenshots/m36_night_lamp.png` — 22:00 고시원 샘플(프런트 책상 램프·입구 등불·창문 포함, LOB01/LOB06/bed_001/room_009) · **하얀 번짐 없음 · 입구 아치·로비·객실·손님/직원·가구가 또렷하게 읽힘**.
- `screenshots/m36_play_384x369_toast.png` — 384×369 실기기 뷰포트, 시작 직후 환영 토스트가 **상단 HUD 아래**에 슬림하게 표시되고 하단 `🎯 다음 목표` 카드와 **겹치지 않음**.
- `screenshots/m36_night_lobby_lamp.png` (추가 증거) — 가장 밝은 조명인 LOB07 샹들리에(i=1.9, d=6.5)를 로비 `6,11`에 추가 배치한 22:00 화면 → 번짐 없이 선명.

## 5. 파일 변경
- 수정: `m2_parts/m3_view.js` (applyTint 글루우/틴트 조정, build 라벨 M3.6), `m2_parts/m3_style_extra.css` (M3.6 토스트 상단 이동 + 컴팩트 규칙), `m2_parts/m3_ui_extra.js` (진단 build 라벨 M3.6), `build_m3.py` (버전 라벨 M3.6).
- 신규: `tests/m36_shots.py`, `screenshots/m36_night_lamp.png`, `screenshots/m36_play_384x369_toast.png`, `screenshots/m36_night_lobby_lamp.png`, `M3_6_NOTES.md`.
- 백업: `backup/m3_6_*.{html,py,js,css}`.

## 6. 정직하게 남기는 확인 범위
- **확인함**: WebGL 차단 384×369 헤드리스에서 밤 22:00 화면(기본 고시원·샹들리에 추가 시나리오)의 번짐 제거와 가독성, 토스트 상단 이동 및 목표 카드 비겹침(좌표 실측), 시간대 평균 밝기, verify_m1 18/18, ui_smoke 예외 0, 배포 후 29개 저장값 동일.
- **실기기 재확인 필요**: ① 실제 안드로이드 WebView에서 밤 장면 밝기/불빛 농도가 눈에 맞는지(헤드리스와 톤이 미세하게 다를 수 있음), ② 상단 토스트가 좁은 화면에서 상단 라벨(객실 이름표)과 잠깐 겹치는 순간이 불편하지 않은지.
- 참고: `memory/topics/hotel-architect/TOPIC.md` 는 읽기 전용이라 갱신하지 않았다.
