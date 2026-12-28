# 몽글몽글 호텔 아키텍트 — M5.7 팀 코드 검수 반영 패치 노트 (GPT #436 P0 2건·P1 1건 · 뮤즈 #435 P1 UX · README)

> 빌드: `hotel-architect-project/build_m3.py` → `mini-apps/hotel-tycoon/index.html` (BUILD=M5.7 · data-build-end="M5.7")
> 미니앱 id: `e087ab6f-3c6d-45a4-9a25-108b85a9c105`
> 검증: `hotel-architect-project/tests/m57_team_fixes_qa.py` → **ALL PASS** · `data/m57_team_fixes_report.json`
> 스크린샷: `screenshots/m57_compact_confirm_bar.png` · `screenshots/m57_undo_toast_and_labels.png`
> 근거: `data/m57_team_reviews.md` (뮤즈 `#435` · GPT `#436`)

동명님이 저장소를 공개 전환해 주신 뒤 뮤즈(`#435`)와 GPT(`#436`)가 실제 코드와 스크린샷을 직접 열람해
P0 2건·P1 4건을 잡아냈고, 이번 M5.7 패치에 모두 반영했다.

## 1) 무엇을 바꿨나

| # | 검수 항목 | 구현 |
|---|-----------|------|
| ① | **[GPT P0] 복도 철거 대피칸 BFS 검증** (`m55_extras.js` 600–625) | 옛 `m55NearestOutsideCell`(거리 + 구역 가중치만)을 폐기하고 **최종 배치(복원 벽 반영) 기준 BFS**로 대피칸을 고른다. ① `m55RestorePlan(zid)`가 `m55OnZoneRemoved`와 같은 규칙으로 복원 예정 벽(`blocked`)을 먼저 계산 ② `m55WalkFinal / m55ReachFinal / m55ReachForActor`로 손님의 **목적지(없으면 출구 `G.entry`)** 와 실제 연결된 칸의 도달 집합을 구한다 ③ `m55EvacCellFor`는 도달 집합 안의 칸만 후보로 남기고 거리 + 구역 우선(비구역 +1000)으로 고른다. **연결된 대피칸이 하나도 없으면 `eraseZone`을 사전 거부**하고 짧은 안내 토스트 `🚫 대피할 곳이 없어 복도는 철거할 수 없어요` · 통계 `eraseRejected/evacBlocked` (구역 유지 · 벽 복원 0). |
| ② | **[GPT P0] 벽 통과 경로 차단** (`m55_extras.js` 641–651) | ① 사전 검증 `m55PrecheckErase`에서 구역 밖 손님의 예정 경로가 복원 벽을 지나면 최종 배치 BFS(`m55BfsFinal`)로 재계획 가능 여부를 확인 → 실패 시 **철거 자체를 사전 거부** `🚫 손님이 지나갈 길이 막혀 복도는 철거할 수 없어요` · 통계 `rerouteBlocked`. ② 런타임 `m55RerouteCrossing`도 `np`가 null/복원 벽 포함이면 **기존 벽 통과 경로를 절대 유지하지 않는다** — `m55GuestSafeStop`으로 출구 재계획(`state='toExit'`) 또는 경로 클리어 + 안전 정지(`state='stuck'`, `🚧 길이 막혔어요`) 후 통계 `safeStops/rerouteBlocked`. `m55EvacuateFromZone`도 같은 BFS 대피칸 선택 + 안전 정지 규칙 사용. |
| ③ | **[GPT P1] 3×3 구역 고스트 → 2손가락 핀치 복원** (`m56_extras.js` 498–520) | 첫 `pointerdown` 전에 `m56PrePinchGhost`로 구역 고스트 전체 상태(`anchor/rect`)를 보존하고, 2번째 손가락 감지 시 `anchor/rect`를 **정확히 복원**한 뒤 `m56RenderGhost·m43UpdateBar` 갱신 · 통계 `pinchRestores` · `last.pinchRestore` 기록. 핀치 중·해제 후에도 3×3 고스트 유지(카메라만 확대/이동). |
| ④ | **[뮤즈 P1] 확정 액션 바 활성 중 하단 카드 줄 압축** | `m3_style_extra.css` — `.dock.m56-on` / `.dock.m43-preset-on`일 때 `#filterBar` 숨김 + 카드 줄을 한 줄형(높이 27px, 이모지+이름 인라인, 가격 숨김)으로 압축. 384×824 실측 **106.2px → 56px**로 월드 가시 영역 확대(모든 카드 클릭·도구 전환 그대로). |
| ⑤ | **[뮤즈 P1] 5초 `↩ 되돌리기` 토스트 크게·고대비·위치 개선** | `.toast.m44-has-undo` — 글자 14px, 버튼 높이 38px·13.5px, 짙은 배경 + 2px 골드 테두리 + 글로우, `z-index:40`. `m42_extras.js` 레이아웃이 되돌리기 토스트를 **하단 스택(다음 목표 카드 바로 위)** 에 배치해 건물 모서리와 덜 겹치게 함. 관리인 안내 말풍선(`m46Bubble`, z84)과 겹치면 기존 상단 위치로 자동 폴백(겹침 0). 실측 토스트 237×60px · 버튼 94×38px. |
| ⑥ | **[뮤즈 P1] 우측 무라벨 아이콘 라벨 + 말풍선 제한/최소 글자** | ① 우측 `.side-tools` 아이콘 8개(확대·축소·호텔·템플릿·타이틀·확장·점검·라벨)에 `::after` 짧은 라벨 배지(8.5px, 384px 잘림 없음; 라벨 버튼은 기존 빨간 점 `::after`와 충돌하지 않게 덮어씀; compact 상태에선 숨김). ② `m3_view.js` — 말풍선 동시 **최대 2개**(클린 뷰 1개) `M57_BUBBLE_CAP=2`, 최소 글자 크기 **11px**(-손님 12 · 직원 11.5 · 💭 11 · 구역 라벨 11.5 · 입구 11 · 직원 이름표 10.5 · 객실 배지 11 · 선택 가구 11 · 막힘 10.5). debug()에 `bubbleCap/bubbleMinPx`·말풍선별 `size` 노출. |
| ⑦ | **[뮤즈 P2] `README.md` 추가** | 저장소 루트에 현재 상태(`BUILD=M5.7`), 조작법, 디렉터리 구조, 테스트 방법을 짧게 정리. 개인정보·`backup/`·저장값 언급 없음(정적 검사로 확인). |
| ⑧ | **문서/검증 연동** | 버전 라벨 M5.6 → **M5.7**: `build_m3.py`(진단 배지·BUILD=·data-build-end) · `m3_ui_extra.js` · `m3_view.js` · `m46/m48/m49/m51/m53/m54/m55/m56_extras.js`. 기존 회귀 테스트 `tests/m55_corridor_connect_qa.py`·`tests/m56_single_confirm_qa.py`의 빌드 라벨 기대값만 M5.7로 갱신. 구역 지우기(`zoneerase`) 호출부(`m3_view.js`)는 철거 거부(`eraseZone === false`) 시 성공 토스트를 띄우지 않게 보정. |

### 함께 바뀐 것
- `m55_extras.js` API 추가: `precheckErase(zoneId)` · `rerouteCrossing(restSet)` · `reachFinal(tx,ty,asGuest,blocked)` · 통계 `eraseRejected/evacBlocked/rerouteBlocked/safeStops/evacStuck` · `last.precheck`.
- `m56_extras.js`: `state().anchor/prePinch` · 통계 `pinchRestores` · `last.pinchRestore`.
- `m3_view.js` debug: `bubbleCap:2 · bubbleMinPx:11 · m50.bubbleCap/bubbleMinPx` · `bubbles[].size`.
- 기존 저장 형식·경제(가격·환급률·아틀라스·BGM·튜토리얼)·저장 스키마 변경 0.

## 2) 변경 파일
- 수정 `m2_parts/m55_extras.js` — 최종 배치 BFS 대피칸·사전 거부·안전 정지 · API
- 수정 `m2_parts/m56_extras.js` — 핀치 전 고스트 전체 상태 보존/복원 · API
- 수정 `m2_parts/m3_view.js` — 말풍선 최소 글자/개수 · 라벨 최소 크기 · zoneerase 거부 토스트 가드 · 버전
- 수정 `m2_parts/m42_extras.js` — 되돌리기 토스트 하단 배치 + m46 말풍선 회피 폴백
- 수정 `m2_parts/m3_style_extra.css` — 카드 줄 압축 · 되돌리기 토스트 대형 스타일 · 우측 아이콘 라벨
- 수정 `build_m3.py` · `m2_parts/m3_ui_extra.js` · `m46/m48/m49/m51/m53/m54_extras.js` — 버전 라벨 M5.7
- 신규 `tests/m57_team_fixes_qa.py` · `data/m57_team_fixes_report.json` · `README.md` · `M5_7_NOTES.md`
- 갱신 `tests/m55_corridor_connect_qa.py` · `tests/m56_single_confirm_qa.py`(빌드 라벨만) · `data/m55_corridor_connect_report.json` · `data/m56_single_confirm_report.json` · `data/m42_overlap_report.json` + `screenshots/m42_*.png` · `screenshots/m55_*.png` · `screenshots/m56_*.png`(회귀 재실행 산출물)
- 산출물 `screenshots/m57_compact_confirm_bar.png` · `screenshots/m57_undo_toast_and_labels.png` · `data/m57_team_reviews.md`

## 3) 검증 결과
- **`tests/m57_team_fixes_qa.py` → ALL PASS** (WebGL 차단 헤드리스 Chromium 384×824 · 일부 384×369)
  - A 정적: `BUILD=M5.7`·`data-build-end="M5.7"`·diag build · P0 대피 BFS/사전 거부/안전 정지 코드 · 핀치 복원 코드 · UX CSS/라벨 · 말풍선 상수 · `README.md` 존재·정결 · `.gitignore` 저장값 차단 · 외부 URL 0
  - B **GPT P0-1 (대피칸 BFS)**: 모의 맵 `zNew(1,1~2,2) ↔ zOld(3,1~4,2)`(복원 예정 벽 `(2,1),(2,2)`, 고립 구역 칸 `(0,0)` 함정, 손님 (1,1)·목적지 (3,2))
    - B1: 사전 검증 `ok=true` · 대피칸 계획 `(3,1)`(고립 `(0,0)` 아님) → 철거 승인 → 손님 `(3.5,1.5)` 대피 · 새 경로 `[[3,2]]`(복원 벽 통과 0칸 · 목적지 도달) · 복원 벽 `(2,1),(2,2)` `wall=true·noRefund=true` · `evacuated=1`
    - B2: 출구 주변 전부 벽(연결 대피칸 0) → 사전 거부 `reject=no_evac` → `deleteZone=false` · 구역 유지 · 손님 (1.5,1.5) 그대로 · 벽 복원 0 · 토스트 `🚫 대피할 곳이 없어 복도는 철거할 수 없어요` · `eraseRejected=1·evacBlocked=1`
  - C **GPT P0-2 (벽 통과 경로 차단)**:
    - C1: 구역 밖 손님 `(1,0)`의 예정 경로 `[(1,1),(2,1),(3,1)]`(복원 벽 `(2,1)` 지남) → 재계획 BFS 불가 → 사전 거부 `reject=no_reroute` · `deleteZone=false` · 구역 유지 · 벽 복원 0 · **벽 통과 경로 0건** · 토스트 `🚫 손님이 지나갈 길이 막혀 복도는 철거할 수 없어요` · `rerouteBlocked=1`
    - C2: 런타임 `rerouteCrossing`에 벽 통과 경로를 직접 넣고 BFS 실패 유도 → 기존 경로 제거(`after=[]`) · 벽 통과 0건 · `state='stuck'` 안전 정지 · `safeStops=1·rerouteBlocked=1`
  - D **GPT P1 (3×3 고스트 핀치 복원)**: 자유 구역 도구 → 고스트 `(8,8)~(10,10)` 3×3(anchor 8,8) · 첫 touch `pointerdown`(타일 4,4) → 1×1 `(4,4)` 로 축소(버그 출발 상태 재현) · 2번째 손가락 → **rect `(8,8)~(10,10)`·anchor `(8,8)` 정확히 복원**(`pinchRestores=1`, `last.pinchRestore`) · 핀치 ppu 30→50.66 · 핀치 중·해제 후 고스트 3×3 유지
  - E **뮤즈 #435 P1 UX**:
    - 확정 바 활성 중: `dock.m56-on` · 카드 줄 **106.2px→56px** · 카드 높이 **51.1→27px** · `flex-direction:row` · 가격 `display:none` → `screenshots/m57_compact_confirm_bar.png`
    - 되돌리기 토스트: `m44-has-undo` · 문구 `🧱 벽 세움 · 20원 ↩ 되돌리기` · **237×60px** · 글자 14px · 버튼 **94×38px**·13.5px · 골드 테두리 `rgb(255,209,92)` · 뷰포트 하단(상단 516 > 뷰포트 583의 45%) · 다음 목표 카드(top 586) 위 · 8개 우측 버튼 라벨(확대/축소/호텔/템플릿/타이틀/확장/점검/라벨) 8.5px·뷰포트 안 → `screenshots/m57_undo_toast_and_labels.png`
    - 말풍선: 손님 4 + 직원 1 버블 동시 → `bubbles` **2개**(`bubbleCap=2`) · 모두 **size 12 ≥ 11** · 라벨 겹침 **0** (384×824 및 384×369 모두)
- **회귀**: `tests/m56_single_confirm_qa.py` **ALL PASS** · `tests/m55_corridor_connect_qa.py` **ALL PASS** · `tests/verify_m1.py` **18/18 PASS** · `tests/m42_overlap_audit.py` **173 states, 0 issues, 0 errors**
  - m42 감사 실행 메모: 이 환경에서 `PYTHONPATH=/workspace/tmp/pw/lib/python3.12/site-packages python3 tests/m42_overlap_audit.py`
  - 첫 감사에서 미니 뷰포트 `tut3_free_zone`의 되돌리기 버튼이 관리인 말풍선 `🖐️ 직접 해볼래요`(z84)와 겹쳐 `hit_blocked 1` → `m42_extras.js`에 **m46 말풍선 겹침 시 상단 폴백**을 추가해 0건으로 해소.
- 참고(낡은 기존 테스트, 이번 변경과 무관): `m41_autodoor_qa.py`·`m43_install_ux_qa.py`·`m46_room_sets_qa.py`·`m54_qa.py`(정적 라벨 M5.4.1 고정)는 M5.2 이전 기대값이라 그대로 실패한다(이전 노트와 동일).

## 4) 스크린샷 육안 검수 (`read_file` 직접 확인)
- `screenshots/m57_compact_confirm_bar.png` — 벽 고스트 확정 바 활성: 하단 카드 줄이 한 줄형 27px(이모지+이름 인라인, 가격 숨김)로 압축돼 월드 영역이 넓어짐. `[연속 OFF][✅ 확정 (20원)][✕ 취소]` 바와 우측 짧은 라벨(확대·축소·호텔·템플릿·타이틀·확장·점검·라벨) 확인, 잘림 없음.
- `screenshots/m57_undo_toast_and_labels.png` — 확정 직후 하단(다음 목표 카드 위)에 **큰 짙은 카드 + 골드 테두리** `🧱 벽 세움 · 20원 [↩ 되돌리기]`(글자 14px·버튼 38px), 건물 모서리가 아닌 초원 위에 표시. 라벨 ON으로 구역 이름표(중앙 복도·로비 1·고시원 2★·프런트)가 11.5px로 커지고 우측 8개 버튼 라벨 배지(라벨 버튼은 골드 활성 상태에서 '라벨' 배지)가 보임.

## 5) 배포 · 저장값 보존
- 배포 전 `mini-app state get` 백업: `backup/m57_state_predeploy_fulldump.json` (**126키** · 정규화 JSON 1,045,650자 · md5 `e0a8cceef34e63c23e88185ffc3c9b03`) · `backup/m57_state_predeploy_perkey.json` · `backup/m57_state_predeploy_raw.txt`
- `mini-app update e087ab6f-3c6d-45a4-9a25-108b85a9c105 --file mini-apps/hotel-tycoon/index.html --seen p4IerbzxtRaSaJRCLhanBBVvCRQGZ2EB0rEl0uqbagXg` → **"Its 126 saved values are kept"** · 새 seen `p4IerbzxtRaSaJRCLhanBBU6DzFC38U-gkaUNBKmdu7A`
- `mini-app pull` md5 `d7e55b73a11ac23d2b300994e2e01bf2` = 로컬 빌드 index.html md5 (동일, 1,601,290 bytes · 1564 KB)
- 배포 직후 `state get`: 126키 · **126/126키 바이트 동일**(정규화 JSON md5 `e0a8cceef34e63c23e88185ffc3c9b03`, diff 0·소실 0·추가 0) · `backup/m57_state_after_*.json`
- GitHub `origin main` 커밋 `52858c18a9329a164ef93e21ec703f70c6c56a9f` · 푸시 완료 (`backup/`·개인 저장값 파일 제외, 이메일 noreply 유지).

## 6) 알려진 한계
- 실기기(SM-S918N WebView) 확인은 못 했고 헤드리스 384×824 / 384×369 + 합성 터치 포인터 이벤트로 검증했다.
- 복도 철거 사전 거부는 손님·직원이 구역 안에 있거나 구역 밖 손님의 예정 경로가 복원 벽을 지나 재계획이 불가능한 경우에만 작동한다(평소처럼 사람·경로가 없으면 기존 M5.5 철거 흐름 그대로).
- 대피 후 목적지까지의 재계획이 예상 밖으로 실패하면 손님은 출구로 돌려보내거나(`toExit`) 제자리에 안전 정지(`stuck`)한다 — 벽 통과 경로를 유지하지 않는 쪽을 우선했다.
- 우측 아이콘 라벨은 8.5px(미니 뷰포트 8px) 작은 배지이며, 세로가 매우 낮아 `.m42-compact`/`.m42-tight`로 자동 축소될 때는 숨겨진다(tooltip `title` 유지).
- 말풍선 최소 크기 상향으로 아주 좁은 화면에서 긴 말풍선·구역 라벨은 겹치는 대신 일부 생략(optional drop)될 수 있다(겹침 0 우선).
