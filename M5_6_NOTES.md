# 몽글몽글 호텔 아키텍트 — M5.6 단발 확정형 설치 · 연속 토글 · 설치 중 화면 이동 · 무한 환급 차단 패치 노트

> 빌드: `hotel-architect-project/build_m3.py` → `mini-apps/hotel-tycoon/index.html` (BUILD=M5.6 · data-build-end="M5.6")
> 미니앱 id: `e087ab6f-3c6d-45a4-9a25-108b85a9c105`
> 검증: `hotel-architect-project/tests/m56_single_confirm_qa.py` → **ALL PASS** · `data/m56_single_confirm_report.json`
> 스크린샷: `screenshots/m56_single_confirm_ghost.png` · `screenshots/m56_after_confirm_unlocked.png`

동명님 셋톡 `#412`: **"벽이고 가구고 연속으로 계속 생겨서 컨트롤 안 돼 이거 하나 만들고 확정 이런 식으로 해. 그리고 설치할 때 화면 이동 불편 없이 하는 법 해봐"**
(GPT `#410` · 뮤즈 `#411` P0 무한 환급 루프 지적 · 제미나이 `#414` 단발 확정형 제안 · 뮤즈 `#417` 상세 동선 제안 반영)

## 1) 무엇을 바꿨나

| # | 요구 | 구현 |
|---|------|------|
| ① | **[P0] 복도 벽 무한 환급 루프 원천 차단** | ① M5.5 동작 확인: 복도 철거로 복원되는 벽은 이미 `pw=false`라 단순 `연장→철거→연장` 루프의 환급은 0원(실측 확인). ② 그래도 원천 차단을 위해 **영구 `noRefund` 마커**(`G.m55.restored['x,y']`, `snapshot.m55`에 자동 영속)를 함께 남기고, `m55CorridorQuote` 환급 계산과 `beforeApply` 개방 환급에서 `pw && !noRefund`만 허용. ③ 플레이어가 그 칸에 다시 유료 벽을 세우거나(`paintTile('wall')` 성공)·철거(`demolishTile`)하면 마커 해제, 프리셋 새 벽·개방 칸에서도 해제 → 정상 유료 벽 환급은 그대로. ④ API: `__HA_M55__.isNoRefund(x,y)` · `restoredCells()` · stats `restoredNoRefund/refundBlocked`. |
| ② | **손님이 복도를 걷는 중 철거해도 고립·오류 0건** (뮤즈 `#411`-3 · GPT `#410`) | 복도 구역이 사라질 때 그 안에 있던 손님·직원을 **가장 가까운 구역 안의 바깥 칸**(연결된 다른 복도 등)으로 대피(`m55EvacuateFromZone`)시키고 목적지까지 `bfsPath`로 경로 재설정. 복원된 벽을 지나는 다른 손님·직원의 예정 경로도 다시 찾음(`m55RerouteCrossing`, 직원은 작업 재큐잉). `last.restore.evacuated`·stats `evacuated/rerouted`. 복원 자리에 사람이 바로 서 있는 경우는 기존처럼 그 칸 복원을 건너뛰고 경고(M5.5 F4 계약 유지). |
| ③ | **기본값 '단발 확정형' 설치 + '연속' 토글(기본 OFF)** | 배치 도구(벽·문·바닥·철거·가구·자유 구역)를 선택하면 **반투명 고스트 1개만** 표시(확정 전 차감·저장 0원). 드래그/탭으로 고스트 이동(가능=파랑 / 불가=빨강). 하단 액션 바 **`[🔁 연속 OFF] [✅ 확정] [✕ 취소]`** — `✅ 확정`을 눌러야 설치(1칸/1개), 단발(기본)에서는 확정 후 **자동 선택 해제(tool='pan')**. `✕ 취소`·다른 도구 탭 시 고스트만 사라짐(차감 0). `🔁 연속`을 직접 켠 경우에만 확정 후 도구 유지, **도구 변경·탭 전환·새 게임(방 나가기) 시 OFF 복귀**. 확정 직후 M4.4 **5초 `↩ 되돌리기` 토스트** 그대로 유지(벽·문·바닥·가구·구역·프리셋 모두 1스텝 undo). 가구는 기존 자동 회전·스냅·`↻` 회전 버튼 유지. |
| ④ | **원샷 시설(프리셋)도 같은 확정 문구** | 프리셋 확인 버튼을 `✅ 확정 (N원)`·취소 `✕ 취소`로 통일(기존 `✅ 여기에 짓기` 문구 대체, `#m43BuildBtn` id 유지). 프리셋 확정 후에도 단발이면 pan 복귀 — M5.5 복도 자동 연결·`✨ 복도 이어짐` 토스트·되돌리기 그대로. |
| ⑤ | **설치 중 화면 이동 분리** | **1손가락 드래그/탭 = 고스트 이동 전용(카메라 0px)** · **2손가락 드래그/핀치 = 카메라 이동/확대·축소**(M4.3 핀치와 동일 감각). **가장자리 자동 팬**: 포인터가 화면 가장자리 **40px 안**이면 진행 방향으로 부드럽게 자동 팬(최대 **200px/s**, 깊이 비례, rAF 루프). **확정 순간 카메라 위치·줌 그대로 유지**. **손가락 가림 방지**: 터치 드래그 시 고스트를 손가락보다 **36px 위**로 띄워 화면→칸 변환. 상단 힌트 `👆 고스트 이동 · 두 손가락 화면 이동 · ✅ 확정`. |
| ⑥ | **문서/검증 연동** | `tests/m56_single_confirm_qa.py` 신규(A~I). m55 회귀 테스트의 빌드 라벨 기대값을 M5.6으로 갱신하고, 실시간 손님 수입이 잔액 단언을 흔들지 않도록 RESET에서 `spawnT=999999·guests=[]` 고정(결정성). |

### 함께 바뀐 것
- 버전 라벨 M5.5 → **M5.6**: `build_m3.py`(진단 배지·BUILD=·data-build-end) · `m3_ui_extra.js` · `m3_view.js` · `m46/m48/m49/m51/m53/m54/m55_extras.js` · `m46/m49` 튜토리얼 문구 `[✅ 확정]`.
- 신규 `m2_parts/m56_extras.js` (마지막 주입) — 단발 확정 세션·고스트 평가·바 렌더·포인터/핀치/자동 팬·클릭(캡처)·`__HA_M56__` API.
  - `window.__HA_M56__`: `state/continuous/setContinuous/toggleContinuous/confirm/cancel/ghost/setGhostTile/moveGhostTo/cam/stats/last/resetStats/reset`, 상수 `touchLift=36 · edgePx=40 · edgeMax=200`, `hint`.
- `m2_parts/m3_style_extra.css` — `.m56-contbtn(.on)` · `.dock.m56-on #m39Quick` 숨김 · 좁은 화면/낮은 높이 대응.
- 기존 저장값·경제(가격·환급률·아틀라스·BGM·튜토리얼)·저장 스키마 변경 0 (`snapshot.m55` 안에 `restored` 맵만 추가, 없으면 빈 값).

## 2) 변경 파일
- 신규 `m2_parts/m56_extras.js` — 단발 확정형 UX·연속 토글·1/2손가락 분리·가장자리 자동 팬·터치 오프셋·`__HA_M56__`
- 수정 `m2_parts/m55_extras.js` — P0 `noRefund` 마커(quote/beforeApply 가드·복원 시 마커·재구매/철거 시 해제), 손님·직원 대피/경로 재탐색, `isNoRefund/restoredCells` API
- 수정 `m2_parts/m3_style_extra.css` · `build_m3.py`(m56 주입·M5.6 라벨) · `m3_ui_extra.js`·`m3_view.js`·`m46/m48/m49/m51/m53/m54_extras.js`(버전 라벨·문구)
- 신규 `tests/m56_single_confirm_qa.py` · `data/m56_single_confirm_report.json`
- 갱신 `tests/m55_corridor_connect_qa.py`(M5.6 라벨·결정성) · `data/m55_corridor_connect_report.json` · `data/m42_overlap_report.json` + `screenshots/m42_*.png` · `screenshots/m55_*.png`(회귀 재실행 산출물)
- 산출물 `screenshots/m56_single_confirm_ghost.png` · `screenshots/m56_after_confirm_unlocked.png`

## 3) 검증 결과
- **`tests/m56_single_confirm_qa.py` → ALL PASS** (WebGL 차단 헤드리스 Chromium 384×824)
  - A 정적: `BUILD=M5.6`·`data-build-end="M5.6"`·diag build · `__M56_ACTIVE__`/`__HA_M56__` · 바 id(`m56ContBtn`/`m43BuildBtn`/`m43BarX`, `✅ 확정`/`✕ 취소`, `🔁 연속 ON/OFF`) · 상수(36/40/200) · 힌트 · P0 마커·`pw=false` 복원·대피 함수 · 외부 URL 0 · `.gitignore backup/`
  - B **벽 1개 단발 확정**: 벽 카드 선택 → 고스트 1개(파랑·`🧱 벽 1칸 · 20원`) → 바 `[🔁 연속 OFF][✅ 확정 (20원)][✕ 취소]`·힌트 칩 → 터치 1손가락 드래그로 고스트 이동(카메라 `camState` 완전 동일 = **0px**, 차감 0) → `✅ 확정` 클릭 → 칸 `wall=true·pw=true`, 잔액 60,000→59,980, **`tool='pan'` 자동 해제**, 고스트/바/힌트 정리, undo `paint · dCash −20`, `undoTimeoutMs=5000`·`#m44UndoBtn`, 토스트 `🧱 벽 세움 · 20원 ↩ 되돌리기` · 스크린샷 2장
  - C **가구 1개 단발 확정**: `item:bed_001` 고스트(방 안 자동 스냅 `(2,4)`) → 차감 0 → `✅ 확정 (67원)` → 인스턴스 +1·잔액 59,933·자동 해제·undo `place −67`·토스트 `🛏️ 간이 매트 주문! · 67원 ↩ 되돌리기`
  - D **✕ 취소**: 고스트만 사라짐 · `tool='pan'` · 바 숨김 · 차감 0 · 벽/문 수 불변 · `cancels=1`
  - E **🔁 연속 토글**: 기본 OFF `🔁 연속 OFF` → 켜면 `🔁 연속 ON`·초록 상태 → 연속 확정 2회(`(16,11)`·`(17,11)` 벽 2칸, 59,980→59,960) 내내 `tool='wall'`·세션 유지 → 도구 변경(문) **OFF 복귀** → 재토글 ON 후 탭 전환(item) **OFF** → 재토글 ON 후 새 게임(RESET) **OFF**
  - F **1손가락 vs 2손가락**: 1손가락 드래그 카메라 **0px**·`drags/touchDrags` 증가·설치 0 · **터치 오프셋**: `pointerdown(x, y+40)` 고스트 = `screenToTile(x, y+40-36)`(비보정 칸과 다름 확인), 상수 36/40/200 · 2손가락 핀치 ppu 40→90(>1.5×)·이동>0.05칸·설치 0 · 2손가락 평행 이동은 줌 불변·화면만 이동
  - G **가장자리 자동 팬**: 오른쪽 가장자리(6px)로 끌면 `edgeOn=true·edgeVx=170(≤200)` → 짧은 폴링(0.61초)에 28.2px 이동(속도 상한 `200×(경과+여유)` 이하) · 카메라 gx 15→15.8(오른쪽 방향)·줌 불변 · 확정 순간 카메라 목표(`gx/gz/ppuT/ppu`) 차이 **0**(이징 잔여 tx/tz 0.0001 이내)
  - H **P0 무한 환급 차단**:
    - H1 `연장→철거→연장` **10회**: 매 철거 후 복원 벽 `wall=true·pw=false·noRefund=true`, 매 재연장 견적 `total=0·openRefund=0`, 잔액 10회 내내 **59,060원 불변(증가 0원)**, 복원 벽 `demolishTile` 환급 **0원**
    - H2 `연장→undo→재연장` **10회**: 연장 59,510→59,060(환급 40) ↔ undo 59,060→59,510(환급 0·유료 벽 `pw=true` 원복) 교대, **최대값 59,510 불변**
    - H3 가운데 복도 철거 체인(ㄱ자 3복도): 양쪽 경계 복원 벽 2+5칸 전부 `pw=false·noRefund`, 재연장·재철거 5회 `total=0·openRefund=0`·잔액 불변(가운데 철거 순간 아래 복도 자동 문 15원 차감만 있고 증가 없음)
    - H4 손님이 복도 한가운데(22,7) 있을 때 철거: 경계 벽 2칸 복원(`pw=false`), 손님 `(22,7)→(19,7)` **대피**·경로 재설정(`pathLen 18`), 4초 시뮬 후 프런트로 정상 이동(`walk=true`, NaN 0, 오류 0), `evacuated=1`
  - I **프리셋 단발 확정**: 복도 프리셋 바 `✅ 확정 (490원)`·`✕ 취소`(연속 토글 없음) → 확정 → 59,510 · `tool='pan'` · `✨ 복도 이어짐`·`↩ 되돌리기` 토스트
- **회귀**: `tests/verify_m1.py` **18/18 PASS** · `tests/m42_overlap_audit.py` **173 states, 0 issues, 0 errors** · `tests/m55_corridor_connect_qa.py` **ALL PASS**(M5.6 라벨 갱신)
- 보조 확인(프로브): 문·바닥·철거(가구 포함) 단발 확정 각각 차감·undo·자동 해제 정상, 캔버스 탭 이동(터치 오프셋 36px) 정상.
- 참고(낡은 기존 테스트, 이번 변경과 무관): `m41_autodoor_qa.py`·`m43_install_ux_qa.py`·`m46_room_sets_qa.py`·`m54_qa.py`(정적 라벨 M5.4.1 고정)는 M5.2 이전 기대값이라 그대로 실패한다(M5.5 노트와 동일).

## 4) 스크린샷 육안 검수 (`read_file` 직접 확인)
- `screenshots/m56_single_confirm_ghost.png` — 초원 위 **반투명 파랑 고스트 1칸**과 라벨 `🧱 벽 1칸 · 20원`, 상단 칩 `👆 고스트 이동 · 두 손가락 화면 이동 · ✅ 확정`, 하단 바 **`🧱 벽 1칸 · 20원` + `🔁 연속 OFF` + `✅ 확정 (20원)` + `✕ 취소`**(384px에서 잘림·넘침 없음), 건설 탭 '벽 세우기' 카드 활성 표시. 잔액 60,000원(차감 전).
- `screenshots/m56_after_confirm_unlocked.png` — 확정 직후 `🧱 벽 세움 · 20원` + `↩ 되돌리기` 토스트(노란 버튼), 하단 액션 바 사라짐·'이동/선택'(pan) 활성으로 자동 복귀, 잔액 59,980원, 방금 세운 벽 1칸 표시.

## 5) 배포 · 저장값 보존
- 배포 전 `mini-app state get` 백업: `backup/m56_state_predeploy_fulldump.json` (**126키** · 정규화 JSON 1,018,647자 · md5 `2a5fc30e3e892f6239398b154da0497f`) · `backup/m56_state_predeploy_perkey.json` · `backup/m56_state_predeploy_raw.txt` (M5.5 배포 후 122키 → 시작 시점 126키, 동명님이 그 사이 앱을 여는 동안 새 키 추가).
- `mini-app update e087ab6f-3c6d-45a4-9a25-108b85a9c105 --file mini-apps/hotel-tycoon/index.html --seen p4IerbzxtRaSaJRCLhanBBbpGrx0JfEFHsA9UHimfl5s` → **"Its 126 saved values are kept"** · 새 seen `p4IerbzxtRaSaJRCLhanBBVvCRQGZ2EB0rEl0uqbagXg`
- `mini-app pull` md5 `8cc91abebf91fb25cd854012109f3cad` = 로컬 빌드 index.html md5 (동일, 1,545KB)
- 배포 직후 `state get`: 126키 총 1,020,048자 동일 · **126/126키 바이트 동일**(md5 `2a5fc30e3e892f6239398b154da0497f`, diff 0·소실 0) · `backup/m56_state_after_*.json`
- GitHub `origin main` 커밋 `(pre-rewrite)` 푸시 완료 (`(pre-rewrite)..(pre-rewrite)`, `backup/` 제외).

## 6) 알려진 한계
- `🔁 연속` 토글은 직접 배치 도구(벽·문·바닥·철거·가구·자유 구역)에만 적용 — 원샷 시설(프리셋)은 항상 단발 확정 후 pan 복귀(연속 토글 미표시).
- 자유 구역(`zone:*`)은 드래그로 사각형을 잡은 뒤 `✅ 확정` 1회로 그 구역 1개를 칠한다(연속 ON이면 도구 유지·새 사각형을 다시 그려 확정).
- 가장자리 자동 팬은 rAF 프레임 비례(최대 200px/s, dt 0.05s 상한)라 헤드리스/저FPS에서는 실이동량이 작다(실기기 60fps 기준 최대 속도).
- 복도 철거 순간 다른 복도가 문 없는 밀폐 구역이 되면 M4.1 자동 문이 붙어 15원(문 35−벽 환급 20) 차감될 수 있음(증가 없음, 기존 규칙).
- 복원 벽을 지나는 손님 경로 재탐색은 목적지가 여전히 갈 수 있을 때만 교체(불가하면 기존 경로 유지 — 목적지가 사라진 복도 안인 경우는 없음).
- 실기기(SM-S918N WebView) 손맛 확인은 못 했고 헤드리스 384×824 + 합성 터치 포인터 이벤트로 검증했다.
