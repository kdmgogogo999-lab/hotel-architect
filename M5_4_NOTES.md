# 몽글몽글 호텔 아키텍트 — M5.4 작업 노트 (퀄리티 집중 패치)

> 빌드: `hotel-architect-project/build_m3.py` → `mini-apps/hotel-tycoon/index.html` (BUILD=M5.4)
> 미니앱 id: `e087ab6f-3c6d-45a4-9a25-108b85a9c105`
> 검증: `hotel-architect-project/tests/m54_qa.py` → ALL PASS · `data/m54_qa_report.json`
> 실기기 스크린샷 2장(동명님 17:37): `attachments/2026-12-27/1000062570-6c50a1fd94154341a0d7dcd9a525bac4.jpg`(프런트 직원이 손님 쪽·배지 상주) · `1000062572-df0ab808d11f46ea924b88f9be32c0c4.jpg`(보라 점박이 2D 이불)

## 1) 무엇을 바꿨나 (M5.4 필수 4 + 지시 2 = 6종)

| # | 요청 | 구현 |
|---|------|------|
| ① | 침대 위 이불·베개 전문가급 리디자인 (실기기 사진 #2) | `m2_parts/m54_extras.js` 신규. `m52DrawPose('bed')`가 기존 2D 스티커(`m52DrawLying`의 캡슐 베개 + 둥근 사각형 이불) 대신 `m54DrawBedScene(a, sp, breathe)`를 호출(구 경로는 폴백으로만 남김). **아틀라스 재굽기 0** — 순수 Canvas 2D 아이소 드로잉. 침대 로컬 발자국(along=머리→발, across=폭) → `m52L2W` → `project` 로 4방향(`rot` 0/1/2/3) 모두 같은 아이소 평면에 평행사변형으로 투영. 레이어: 매트리스(베이크) → **드레이프**(카메라 쪽으로 보이는 옆/발끝 면만 매트리스 옆으로 0.09~0.30t 흘러내림 + 주름 2~3줄 + 헴 하이라이트) → **호텔 화이트 시트**(머리~가슴, 침대 스프라이트의 옛 베개·이불을 정갈하게 덮음) → **납작한 아이소 베개**(슈퍼타원, 바닥 접촉 그림자, 두께 옆면, 머리 아래 동심 타원 눌림 음영, 하이라이트) → **손님**(베개 위로 머리·어깨가 보이게 눕힌 스프라이트, 상반신 일부만 노출) → **이불 윗면**(둥근 모서리·물결 가장자리·대각선 주름 음영/하이라이트·안쪽 볼륨 음영) → **접힌 윗단 커프**(turn-down cuff, 흰 단 + 아래 그림자 + 윗단 하이라이트). **미세 볼륨 호흡**: `sin(t·2π/1.8 + id·0.37)`로 이불 윗면·커프·손님 스케일이 ±0.006t 숨쉬듯 움직임. 팔레트는 침대 등급(★) 톤: 1★ 포근 베이지 `#fdf0d8` · 2★ 소프트 블루 `#eef6ff` · 3★ 크림 골드 `#fff8dd` · 4★ 블러시 로즈 `#fff0f1` · 5★ 로열 아이보리 라벤더 `#f8f4ff`. 진한 보라 둥근 네모·점박이 패턴 전면 제거. 침대별 윗면 높이 테이블 `M54_BED_TOP`(bed_001 0.11 ~ bed_014 0.43 등 30종). |
| ② | 프런트 직원 무조건 데스크 '안쪽' & z-sort (실기기 사진 #1) | `m2_parts/m45_extras.js`: `m45DeskCandidates`에서 **손님 쪽(앞) 칸 후보 완전 삭제**(뒤 칸 + 양 끝 칸만). `m45DeskPlan`: 뒤 칸이 하나도 못 걸으면(벽 밀착) 양 끝 칸으로 도망치지 않고 **가상 안쪽 슬롯** `m45DeskSlot`(데스크 중심 − 앞벡터×0.42t, 폭 오프셋 0/±0.42/±0.78…, 데스크 폭 안으로 클램프)로 상주. 통로가 있는 호텔도 **시각 정지는 안쪽 슬롯(wx,wz)** 에서 — BFS 목표는 뒤 통로 칸. `m45UpdateReception`: 슬롯 모드에서 논리 좌표(`s.x/s.y`)는 **강제 이동 없음**(기존 저장값 보존), `s.m45Desk.inside=true, wx, wz`. `m2_parts/m3_view.js` 직원 렌더 루프: `s.m45Desk.inside && m45AtDesk` 이면 시각 위치를 슬롯으로 덮고 깊이 `d = 데스크 d − 0.03` → **벽 → 프런트 직원 → 프런트데스크 상판** 순으로 그려져 상반신만 내밀고 손님을 맞음. 스타터 레이아웃(`build_m3.py`): `LOB01` (8,10)→**(8,11)**, 화분 `LOB06` (9,12)→(6,10), 프런트 스폰 (8,11)→**(8,10)**(뒤 직원 통로 확보). 기존 저장값 레이아웃은 변경·이동 없음. |
| ③ | UI 옥에 티 3건 | (a) **토스트**: `m42Layout`이 `#itemSheetBg` 열림을 시그니처에 포함, 시트가 열려 있으면 점검 패널/우측 툴바 회피 압축을 끄고 **상단 전체 폭(≤ vw−24, 중앙)** 으로 → `🔒 객실 3★부터…` 토스트가 좁게 세로로 줄바꿈되던 문제 해결(폭 338px·2줄·시트 겹침 0). (b) **`🛠️ 설치하는 중…` 배지**: `m54ApplyBadge`가 매 프레임 `#m53CutBadge` 표시를 제어 — `install` 상태에서는 **실제 설치 중**(`m43Preset`/고스트/설치 바/쇼케이스)일 때만 표시, 일반 선택 모드에서는 숨김. enter/desire/mongsil/watch/use는 그대로 표시. (c) **플로팅 텍스트 겹침**: `m3_view` 플로팅 수익 글자 기준 높이 0.8→0.95t, 배치 장애물에 이미 그린 라벨·게이지(`placed`)를 시드로 넣어 충돌 시 위로 20px씩 스태거(최대 10회) → `프런트데스크` 이름표와 `팁 +1원`/`+150원` 겹침 0. |
| ④ | 검증·배포·GitHub 푸시 | `tests/m54_qa.py` 신규(A 정적 / B 384×824 / C 게이트·카메라 / D 스크린샷) → ALL PASS · `data/m54_qa_report.json` · `screenshots/m54_sleep_closeup.png`(×2 확대 2패널: 1★ bed_001 베이지 + 3★ bed_014 크림 골드) · `screenshots/m54_front_desk_inside.png`(새 스타터 통로 / 기존 저장형 벽 밀착 → 둘 다 직원이 안쪽). 회귀 `verify_m1.py` 18/18 · `m42_overlap_audit.py` 173 states 0 issues 0 errors. `mini-app update` 배포(113 저장값 유지 확인) · GitHub `origin main` 푸시(`backup/` 제외, `.gitignore`). |
| ⑤ | (지시) 식당 튜토리얼 자금 게이트 | `m54RestaurantCost()` = 현재 호텔 레스토랑 완성형 세트 실제 비용(`m46BestAny('restaurant').quote.total`; 새 호텔 m52econ = **4,500원**). `m46GuideModel` 래퍼: `key==='restaurant'`이고 `cash < cost`면 **null**(몽실 안내 카드·펄스 하이라이트·m49 대사 억제). `m53CutStepKey` 래퍼 + `__HA_M53__.cutStepKey` 교체: 같은 조건이면 **null**(배고픔 컷신·`배고파요…` 말풍선·몽실 제안·`설치하는 중` 전부 차단). `m46StepInfo` 자체는 그대로 두어(단계 'restaurant' 유지) 튜토리얼 완료 오판·단계 되돌림 0. `m54GateAbortCheck`(rAF): 게이트 중 강제로 시작된 레스토랑 컷신은 즉시 중단(`cutStop` + 임시 손님 `c53_` 정리, 미완료 처리), 레스토랑이 이미 지어졌으면(잔액 0 정상) 중단하지 않음. 자금이 cost 이상이 되는 순간 `m53CutTick`이 **1회만** 자연 시작(중복 트리거 0). |
| ⑥ | (지시) 튜토리얼 카메라 호흡 | `m3_view.fitTarget()`(카메라 상태를 바꾸지 않고 `centerCamera`의 전체 풀샷 목표만 계산) + `m54Cam` 디렉터: `m54CamTick`(rAF)이 컷신 상태 전이를 감시 — 시작(enter/desire/watch/use)·쇼케이스 시작 → **focus(줌 인)** 기록, 컷신 종료·쇼케이스 종료 → **`m54CamFull`(fitView 목표로 복귀, 부드러운 이징)**, 다음 단계 컷신이 열리면 다시 줌 인. `m50` 그랜드 오픈 컷신 중에는 양보. 사용자 조작 감시(viewport pointerdown 2점=핀치 / pointermove 누적 6px=드래그 / wheel): 전환이 진행 중이면 현재 보간값으로 목표를 고정(`setCam snap`)하고 `mode='manual'`로 **즉시 양보·취소**(`cam().cancels` 기록), 이후 자동 재개 없음. |

## 2) 손대지 않은 것
- 아틀라스(`m3_atlas_*.webp`)·BGM 변경 없음 — `m54_extras.js` 외부 URL 0, 아틀라스 재굽기 0.
- 기존 저장값 113키 **바이트 동일**(배포 전후 `mini-app state get` 값 JSON md5 `f29c6b968daaa9e125e44b83a86b7072` 동일, 아래 5절).
- 기존 저장 호텔 레이아웃 강제 이동 0 (직원 논리 좌표·가구 위치 그대로, 시각 위치만 안쪽 슬롯).
- 기존 M5.2/M5.3 기능·경제·세트 가격 변경 없음. 버전 라벨만 M5.4로 갱신(m52 모듈 export `'M5.2'`는 m52_qa 호환으로 유지).

## 3) 변경 파일
- `m2_parts/m54_extras.js` (신규) — ① 침대 와상 드로잉(`m54DrawBedScene/Drape/Sheet/Pillow/Guest/Blanket`, `M54_BED_TOP`, `M54_BLANKET_PAL`) ② `m54FrontInfo` ③ `m54ApplyBadge`/`m54ToastInfo` ④ 게이트 래퍼(`m46GuideModel`·`m53CutStepKey`)·`m54GateAbortCheck` ⑤ 카메라 디렉터(`m54Cam*`)·rAF 루프 · `window.__HA_M54__` API(`bedProbe/bedStat/bedGeo/front/gate/cam/toast/badge/floats/labels/…`)
- `m2_parts/m45_extras.js` — 앞 칸 후보 제거 · `m45DeskSlot` 안쪽 슬롯 · `m45DeskPlan` 게이트 없는 벽 밀착 → 가상 슬롯 · 통로 데스크도 시각 슬롯(wx,wz)
- `m2_parts/m3_view.js` — 직원 시각 위치·깊이 덮어쓰기(안쪽 슬롯, `d = 데스크 d − 0.03`) · 플로팅 텍스트 0.95t + 라벨 장애물 회피 · `fitTarget()` · `drawOrder()` · `allLabels()` · debug build M5.4
- `m2_parts/m42_extras.js` — 시트 열림 시그니처(`K1/K0`) + 시트 열림 중 토스트 전체 폭/회피 규칙 해제
- `m2_parts/m52_extras.js` — `m52DrawPose('bed')`에서 `m54DrawBedScene` 우선 호출(구 2D 스티커는 폴백)
- `build_m3.py` — m54 주입, 스타터 LOB01 (8,11)·LOB06 (6,10)·프런트 스폰 (8,10), BUILD/배지/진단 문자열 M5.4
- 버전 라벨: m3_ui_extra / m46 / m48 / m49 / m51 / m53 'M5.4'
- `tests/m54_qa.py` (신규), `data/m54_qa_report.json`, `screenshots/m54_sleep_closeup.png` · `m54_front_desk_inside.png`

## 4) 검증 결과 (`tests/m54_qa.py` ALL PASS)
- **A 정적**: BUILD=M5.4·`data-build-end="M5.4"`·`__HA_M54__`·m52 bed 분기에서 `m54DrawBedScene` 호출·m54 외부 URL 0·안쪽 슬롯/게이트/카메라 래퍼 존재·드로우 호출 순서(드레이프→시트→베개→손님→이불)·`.gitignore` backup 제외.
- **B1 침대 4방향 투영**(384×824, 7케이스: bed_007 rot 0·1·2·3, bed_001 rot 1, bed_014 rot 0·2): 이불 윗면 4모서리 **평행사변형**(오차 <0.8px·면적 4,225px²) · along 모서리가 머리→발 화면 방향과 평행(dot 1.000) · across 모서리가 아이소 가로축과 평행(dot 1.000) · 베개가 머리 쪽(머리까지 6.0px vs 발끝까지 162.5px) · 이불 가슴~발끝(`aH<a0<aF`, `b0<bLane<b1`, `pA1≤a0`) · 등급 팔레트(tier 1/2/3) · 호흡 값 시간 변화(±) · 그리기 호출 활성(`bedStat.scenes>0`, `byRot.bx1>0`, rot/tier 일치) · 에러 0 · 5단계 팔레트 모두 밝은 크림/파스텔(top 휘도 >0.85).
- **B2 프런트 안쪽**: 새 스타터 — `desk (8,11)`, 직원 atDesk, 시각 슬롯 `(9, 11.08)`, `vslot=false`, z순서 **벽(18,19) → 직원(20.47) → 데스크(20.50)** · 벽 밀착(기존 저장형) — `planInside=true`, 직원 논리 (8,11) **그대로**, 시각 슬롯 `(9, 10.08)`(데스크 행, 손님 쪽 아님), z순서 **벽(18,19) → 직원(19.47) → 데스크(19.50)** · `customerSideAvoided=true`.
- **B3 UI 옥에 티**: 시트 열고 1★ 방에서 잠긴 3★ 침대 카드 탭 → `🔒 객실 3★부터 놓을 수 있어요!…` 토스트 `w=338px(≥50% vw)·2줄·시트 겹침 0·뷰포트 내` · 컷신 없을 때 `설치하는 중` 배지 `visible=false` · 데스크 선택 후 `프런트데스크` 이름표와 `팁 +1원`/`+150원` 플로팅 텍스트 겹침 0(플로팅 텍스트가 위로 비켜남).
- **C 게이트 + 카메라 + 배지**:
  - 새 호텔(3,000원)에서 `room×3(→2,600)→corridor(→2,110)` 후 restaurant 단계 진입 → `gated=true`, `cost=4,500`, `need=2,390` · 몽실 카드 숨김 · `cutStepKey=null` · 펄스 0 · 본문에 `배고`·`레스토랑을 열어` 0 · 손님 말풍선에 `배고` 0 · 1.1초간 컷신 시작 0(`cutStarts` 불변, c53 0) · 강제 `cutStart('restaurant')` → 0.32초 내 자동 중단(cut off, c53 0)
  - `cash = 4,500` 도달 → **0.34~0.47초 만에 자연 시작**(restaurant/enter, `cutStarts +1` 정확히 1회) · 카메라 `mode=focus, ppuT 92 > 풀샷 22` · 배지 표시 · 스킵 → mongsil 카드에 `배고파요, 맛있는 거 먹고 싶어요…` + `레스토랑을 열어 대접할까요?` 원문 · `✅ 바로 설치` → 레스토랑 설치(잔액 0) 후에도 **컷신 계속**(게이트가 설치 직후 중단하지 않음) · watch 배지 `✨ 완성! 잠깐 감상해요` · 스킵으로 종료 → `seen[4]` 기록 · c53 0
  - 완료 후 1.2초: `mode=full, fullShot=true`, `ppu 22.0 = 풀샷 22` · 1초 더 대기해도 재트리거 0
  - `cutResetSeen()` → 다음 단계(upgrade) 컷신 자동 시작 + 카메라 **재줌 인**(focus, ppuT 92 > 22)
  - 배지(고착 install): `cutForceState('install')` + 설치 비활성 → 배지 `visible=false, shouldShow=false`(텍스트는 유지) · `__HA_M43_GHOST__.show=true` → `visible=true` · `watch` → `visible=true`
  - 사용자 드래그(합성 PointerEvent): 전환 중(`movingBefore=true`, ppu 132→목표 22) → `mode=manual, cancels=1`, 취소 시점 ppu 132 **650ms 뒤에도 132**(자동 재개 없음, 풀샷 22로 계속 가지 않음)
- **D 스크린샷**(직접 `read_file` 육안 확인): `m54_sleep_closeup.png`(×2 확대: 1★ bed_001 베이지 이불·드레이프·커프·흰 시트·베개 / 3★ bed_014 크림 골드 이불 + 손님이 베개에 머리를 대고 상반신만 노출) · `m54_front_desk_inside.png`(좌 새 스타터 통로형·우 기존 저장형 벽 밀착 모두 직원이 데스크 안쪽에서 머리·어깨만 내밀고 서 있음).
- **회귀**: `tests/verify_m1.py` **18/18 PASS** · `tests/m42_overlap_audit.py` **173 states, 0 issues, 0 errors**.

## 5) 저장값 보존
- 배포 전 `mini-app state get`: 113키, 값 JSON md5 `f29c6b968daaa9e125e44b83a86b7072` (백업 `backup/m54_state_before_full.txt`, git 제외)
- 배포 후: 113키, md5 `f29c6b968daaa9e125e44b83a86b7072` — **전체 diff 0(바이트 동일)** (`backup/m54_state_after_full.txt`)
- `mini-app update` 결과: "Its 113 saved values are kept" · `seen` 페이지 마커 `p4Ierb…ZwkI` → 새 마커 발급.

## 6) 알려진 한계
- `m54Cam`의 풀샷 목표는 기존 `centerCamera()`(전체 호텔 프레이밍) 값을 그대로 사용 — 확장 부지가 넓은 호텔에서는 풀샷 배율이 낮게(예: 22) 잡힌다. 컷신 중 카메라 전환은 기존 view 보간(지수 이징) + 목표 전환 방식이며, 사용자 조작이 들어오면 즉시 목표를 현재값으로 고정해 양보한다.
- 프런트 직원의 논리 좌표는 (기존 저장 호텔에서) 옛 자리(예: 8,11)에 그대로 남는다(강제 이동 금지). 시각·충돌(게스트 체크인 자리 회피)은 시각 슬롯이 아니라 논리 좌표 기준이므로, 기존 저장에서는 체크인 손님이 다른 인접 칸을 쓴다.
- `tests/m45_front_desk_qa.py`(M4.5 테스트)는 옛 손님 쪽 폴백((8,12)/(9,12))을 기대하므로 이번 변경 후에는 낡은 기대값이 된다(요청 회귀 아님: verify_m1·m42만 필수).
- m42 스크린샷 3장·m42 리포트 JSON은 회귀 재실행으로 갱신됨(173 states 0 issues 동일).
