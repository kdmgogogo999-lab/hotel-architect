# 몽글몽글 호텔 아키텍트 — M5.5 복도 자동 연결 · 복도↔복도 경계 벽 자동 개방 패치 노트

> 빌드: `hotel-architect-project/build_m3.py` → `mini-apps/hotel-tycoon/index.html` (BUILD=M5.5 · data-build-end="M5.5")
> 미니앱 id: `e087ab6f-3c6d-45a4-9a25-108b85a9c105`
> 검증: `hotel-architect-project/tests/m55_corridor_connect_qa.py` → **ALL PASS** · `data/m55_corridor_connect_report.json`
> 스크린샷: `screenshots/m55_corridor_preview_open.png` · `screenshots/m55_corridor_connected.png`

동명님 셋톡 `#402`: **"이거 봐봐 복도를 설치하면 연결이 되게해야지 벽이 사라지면서"**
(기존 복도 끝 벽에 `복도 세트 5×2`를 이어 붙이면 `❌ 복도 세트 5×2 · 벽·문이 있는 자리예요`로 막히던 문제)

## 1) 무엇을 바꿨나

| # | 요구 | 구현 |
|---|------|------|
| ① | **복도 세트 배치 시 복도↔복도 경계 벽 자동 허용 & 자동 개방** | `m2_parts/m55_extras.js` 신규. `m43PresetQuote` 복도 전용 견적으로 교체 — ① 사각형 안의 벽·문은 **기존 복도 구역과 4방향으로 맞닿은 경계 벽 성분(코너 체인 포함)**만 자동 개방 대상으로 허용하고, 복도와 무관한 벽(객실벽·외벽·기둥벽)·문·가구·구역은 기존처럼 차단 ② 둘레(ring)의 다른 구역은 금지하되 **맞닿은(또는 연결된 경우 코너의) 복도 구역 칸**만 허용 + 그 칸은 둘레 벽을 세우지 않음 ③ 맞닿은 복도 구역이 하나라도 있으면 문을 따로 달지 않고(문 비용 0) 연결로 검증 ④ 확정 시 개방 벽은 `wall=false·door=false·pw=false`로 철거하고 **유료 벽(pw)은 `floor(WALL_COST × DEMOLISH_REFUND)` 환급**(플레이 100% = 20원/칸, 헤드리스 10원) — 견적 `total`에 환급을 반영해 **견적==차감 오차 0원·capex−refunds 불변식** 유지. ⑤ 방↔방 벽·건물 외벽·문은 절대 허용/철거하지 않음(복도↔방 경계는 M4.1 자동 문 규칙 그대로). |
| ② | **미리보기 (뮤즈 #405 반영)** | 복도를 갖다 댄 미리보기에서 자동으로 열릴 벽 구간(`openCells`)을 캔버스에 **반투명 골드 점선(`setLineDash([4,3])`) 하이라이트**로 먼저 표시(`m3_view.js`). 상태 힌트는 상단 안내 칩 + ghost `hint` + 바 문구 모두 **`✨ 맞닿은 복도 벽이 자동으로 열려요`**(바: `🚪 복도 · ✨ 벽 자동 열림`), ghost 라벨에 `· ✨ 벽 열림` 추가. 복도 세트 추천 자리(`m43PresetBestSpot` 래핑)는 **맞닿아 이어지는 자리(일자 정렬 우선)**를 우선 추천. |
| ③ | **문서/검증 연동** | 복도↔복도 **열린 경계를 연결로 인정**하도록 `validateZone` 래핑(복도만; 문 타일이 없어도 인접 복도 구역 경계가 열려 있고 도달 가능하면 valid). M5.3 동선 사전검증(`__HA_M53__.evalChange`)에 개방 칸 `unwall` + 맞닿은 복도 경계를 가상 문으로 넘겨 **길 끊김 오탐 0**. `m46_extras.js`의 프리셋 적용 스냅샷(pre) 안에서 `__HA_M55_HOOK__.beforeApply`로 개방·환급을 수행해 **M4.4 ↩ 되돌리기 1스텝에 개방 벽·환급까지 그대로 원복**되고, 완료 토스트 문구에 `· ✨ 복도 이어짐`을 붙임. 연결 성공 토스트는 `m55ConnectToast`로 **4초 쿨다운(1회만 표시)**. |
| ④ | **복도 철거/이동 시 안전한 벽 복원** | 자동 개방 링크(`{a: 기존 복도, b: 새 복도, cells: [[벽x,벽y,맞은편x,맞은편y]...]}`)를 `G.m55.links`에 기록하고 `snapshot/restoreSnap`에 영속. `eraseZone` 래핑 → 복도 구역이 지워지면 ⑴ 새 복도(b)가 사라진 경우: 남은 기존 복도 경계의 **열린 칸에 벽 복원**(pw=false, 무과금) ⑵ 기존 복도(a)가 사라진 경우: 남은 새 복도 쪽 경계(맞은편 칸)에 벽 복원. **복원 자리에 가구(`INST_AT`)나 사람(손님·직원 좌표)이 있으면 덮어쓰지 않고** 건너뛰며 `⚠️ 복원 자리에 가구·사람이 있어 N칸은 그대로 둬요 · 벽 M칸 복원` 토스트(+되돌리기 버튼 유지). 삭제 ↩ 되돌리기 시 개방 상태·링크 유지(재삭제 시 재복원). 복도 구역 '이동' 기능은 게임에 별도로 없어(구역은 칠하기/세트 배치·삭제만), 위치 변경은 ↩ 되돌리기(스냅샷 원복)로 처리된다. |
| ⑤ | **손님/직원 길찾기 확인** | 일자·ㄱ자 연결 후 `__HA_M55__.path`(=현재 `bfsPath`·m39 복도 우선 가중치)로 입구→새 복도 끝까지 손님/직원/역방향 모두 통과, 경로 전 칸 `canWalk` 확인(테스트 B·C·D·G). |

### 함께 바뀐 것
- 버전 라벨 M5.4.1 → **M5.5**: `build_m3.py`(진단 배지·BUILD=·data-build-end) · `m3_ui_extra.js` · `m3_view.js` · `m46/m48/m49/m51/m53/m54_extras.js`.
- `m55_extras.js` API: `window.__HA_M55__` (`quote/quoteAt/bestSpot/links/state/last/lastToast/resetToast/resetStats/path/canWalkAt/zoneAt/corridorZones`).
- 기존 저장값·경제(세트 가격·아이템·아틀라스·BGM·튜토리얼) 변경 0. 저장 형식은 `snapshot.m55` 필드만 추가(읽을 때 없으면 빈 링크).

## 2) 변경 파일
- 신규 `m2_parts/m55_extras.js` — 복도 견적·자동 개방·복원·검증·미리보기·토스트·영속·API
- 수정 `m2_parts/m3_view.js` — ghost `openCells` 반투명 점선 하이라이트
- 수정 `m2_parts/m46_extras.js` — `beforeApply` 훅(되돌리기 스냅샷 안에서 개방) · 완료 토스트 `✨ 복도 이어짐` · 버전
- 수정 `build_m3.py` — m55 주입 · 버전 M5.5
- 수정 `m2_parts/m3_ui_extra.js`·`m48/m49/m51/m53/m54_extras.js` — 버전 라벨만
- 신규 `tests/m55_corridor_connect_qa.py` · `data/m55_corridor_connect_report.json`
- 갱신 `data/m42_overlap_report.json` + `screenshots/m42_*.png`(회귀 재실행 산출물)
- 산출물 `screenshots/m55_corridor_preview_open.png` · `screenshots/m55_corridor_connected.png`

## 3) 검증 결과
- **`tests/m55_corridor_connect_qa.py` → ALL PASS** (WebGL 차단 헤드리스 Chromium 384×824)
  - A 정적: `BUILD=M5.5`·`data-build-end="M5.5"`·diag build · `__M55_ACTIVE__`/`__HA_M55__` · m46 훅 · 점선 하이라이트 코드 · 힌트 문구 · 외부 URL 0 · `.gitignore backup/`
  - B **일자 연장**: 카드 클릭 → 자동 추천 rect `[15,7]~[19,8]`(격자 5×2, `autoSpot`) → `ok=true`·견적 **490원**(카펫 10×25 + 둘레 새 벽 12×20) → ghost `openCells=[[15,7],[15,8]]`·`hint`·상단 칩·바 문구·라벨 `✨ 벽 열림` → 실버튼 클릭 확정 → 경계 벽 2칸 제거(floor carpet) · 두 복도 모두 `valid`/reasonCodes 0 · `quoteTotal 490 == -cashDelta` · 잔액 `60,000→59,510` · capex 490·refunds 0 · undo `dCash=-490` · 토스트 `🚪 복도 세트 완성! · 490원 · ✨ 복도 이어짐 ↩ 되돌리기` · ghost/바 정리 · 링크 `[[15,7,14,7],[15,8,14,8]]` · 손님·직원·역방향 BFS 통과
  - C **유료 벽 환급**: 첫 연장의 유료 끝벽(x=20, pw) 2칸에 2차 연장 → 견적 **450원**(바닥 250+벽 240−환급 40) · 확정 후 3복도 `valid` · `cashDelta=-450` · capex +490 / refunds +40 / `capex-refunds=450` · undo `dCash=-450,dCapex=490,dRefunds=40` · 연결 토스트 **1회만**(`toasts=1, toastSuppressed≥1`) · BFS 통과
  - D **ㄱ자 연결**: 기존 복도 아래 옆면에 수직 연장 rect `[11,9]~[15,10]` → `openCells=[[11,9]..[15,9]]` 5칸 점선 미리보기 → 확정 후 공유 벽 5칸 개방 · 두 복도 `valid` · 견적 430 == 차감 −430 · 손님/직원 BFS 통과 · **벽 차이 = 제거 5칸(공유 경계)뿐**, 객실벽(`6,3`·`10,4`·`15,3` 등)·외벽(`1,7`·`1,8`)·기존 문(`3,6`·`13,6`·`7,9`·`7,13`) 전부 보존 · 객실 2칸 `valid` 유지
  - E **경계 보호**: 복도와 무관한 객실벽·로비벽 배치는 `벽·문이 있는 자리예요`, 객실 내부는 `가구가 있는 자리예요`, 부지 밖·도로·로비 둘레 전부 차단 + 상태(현금·구역·벽) 불변
  - F **철거/되돌리기**: ↩ 되돌리기 → 벽 2칸 원복·현금 60,000 원복·구역 1개로 복귀 · 복도 삭제 → `🧱 복도 철거 · 노출된 경계에 벽 2칸 복원했어요`(+↩ 되돌리기 버튼) → 되돌리기 → 개방·연결 복원 → 재삭제 → 재복원 · **가구(COM04 자판기) 칸은 덮어쓰지 않고** 다른 칸만 복원(`⚠️ … 가구·사람이 있어 1칸은 그대로 둬요 · 벽 1칸 복원`) · **직원이 선 칸도 덮어쓰지 않고** 경고
  - G **저장/재접속**: 개방 상태로 저장 → 새로고침 → 2복도 `valid`·벽 없음·카펫·현금 동일·`links 1` 보존·BFS 통과
- **회귀**: `tests/verify_m1.py` **18/18 PASS** · `tests/m42_overlap_audit.py` **173 states, 0 issues, 0 errors**
- 실제 저장값(118키 백업 덤프)을 localStorage에 넣고 M5.5로 부팅·진입 확인: 오류 0 · 구역 전부 valid(기존 저장 호환).
- 참고(낡은 기존 테스트, 이번 변경과 무관): `m41_autodoor_qa.py`·`m43_install_ux_qa.py`·`m46_room_sets_qa.py`는 M5.2 이전 스타터 좌표/자금(6,000원) 기대값에서 이미 실패한다(M5.4.1 노트의 `m52_qa`·`m45_front_desk_qa`와 같은 이유). `m54_qa.py` 정적 검사는 빌드 라벨 `M5.4.1`을 고정 기대한다.

## 4) 스크린샷 육안 검수 (`read_file` 직접 확인)
- `screenshots/m55_corridor_preview_open.png` — 기존 복도 끝의 벽 2칸이 **골드 점선 하이라이트**로 덮이고, 그 자리부터 5×2 복도 고스트(반투명 파랑)가 이어짐. 상단 칩 `✨ 맞닿은 복도 벽이 자동으로 열려요`, ghost 라벨 `🚪 복도 세트 5×2 · 490원 · ✨ 벽 열림`, 하단 `✅ 여기에 짓기 (490원)` 확인. 차단 문구(`❌ 벽·문이 있는 자리예요`) 없음.
- `screenshots/m55_corridor_connected.png` — 확정 후 경계 벽이 사라지고 기존 복도 카펫이 새 `복도 2`까지 띄엄없이 이어져 뻥 뚫린 일자 복도. 상단 토스트 `🚪 복도 세트 완성! · 490원 · ✨ 복도 이어짐` + `↩ 되돌리기`, 새 구역 선택 점선과 `복도 2` 라벨 확인. 두 복도 사이 벽·문 없음.

## 5) 배포 · 저장값 보존
- 배포 전 `mini-app state get` 백업: `backup/m55_state_predeploy_fulldump.json` (122키 · 735,968자 · 정규화 JSON md5 `8dbb909a7055743da5b489aaea5b380d`) · `backup/m55_state_predeploy_perkey.json`
  - 작업 시작 시점(20:59) 118키 `backup/m55_state_before_fulldump.json` → 배포 직전 122키(동명님이 앱을 여는 동안 새 슬롯 `d5f9dcb4…` 추가됨).
- `mini-app update e087ab6f-3c6d-45a4-9a25-108b85a9c105 --file mini-apps/hotel-tycoon/index.html --seen p4Ierb…` → **"Its 122 saved values are kept"** · 새 seen `p4IerbzxtRaSaJRCLhanBBbpGrx0JfEFHsA9UHimfl5s`
- `mini-app pull` md5 `f27174095c15b1f7f59cbd557ecdc72d` = 로컬 빌드 index.html md5 (동일)
- 배포 직후 `state get`(122키): **118/122키 바이트 동일**, 나머지 4키(`ha_m40_off_d5f9…`·`ha_v4_index`·`ha_v4_slot_d5f9…_A/_B`)는 배포 직후 열려 있던 앱이 새 페이지로 자동 리로드되며 진행 중이던 `d5f9…` 슬롯을 오토세이브한 것(사용자 플레이 기록: lastSeenAt +13초·슬롯 길이 증가). 키 수 122 동일·키 소실 0, 업데이트 응답도 122 저장값 유지 확인. `backup/m55_state_after_perkey.json`.
- GitHub `origin main` 커밋·푸시 (`backup/` 제외).

## 6) 알려진 한계
- 복도 세트는 기존처럼 가로 5×2 고정(회전 없음) — ㄱ자/T자 연결은 세로 복도가 아니라 가로 5×2를 옆면에 붙이는 방식으로 만들어진다(예: 아래쪽 옆면에 붙여 ㄱ자).
- 연결 시 복도 구역은 합쳐지지 않고 별도 복도 구역(복도 2·3…)으로 이어진다(구역 rect 가정을 깨지 않기 위한 선택). 검증·길찾기·속도 버프·문 자동 연결은 두 구역이 열린 경계로 이어진 것으로 동작한다.
- 자동 개방으로 환급된 벽을 철거 복원할 때는 무과금·`pw=false`로 복원한다(이중 환급 방지).
- 복원 칸에 가구/사람이 있으면 그 칸은 비워 두고 경고만 한다(자가 치유 없음 — 사용자가 치운 뒤 복도 구역을 다시 지우거나 수동으로 벽을 세우면 됨).
- 실기기(SM-S918N WebView) 눈 확인은 못 했고 헤드리스 384×824로 검증했다.
