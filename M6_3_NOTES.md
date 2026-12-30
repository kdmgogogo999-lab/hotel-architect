# M6.3 — 합친 C안(3버튼 도크 + 반짝이는 청사진 슬롯) · GPT #515 P1/P2 · 300게임일 데드락 안전망 · P0 벽 뚫기 수정

- 빌드: `BUILD=M6.3.0` (페이지 끝 `data-build-end="M6.3.0"`, `diag build M6.3.0`)
- 미니앱 id: `e087ab6f-3c6d-45a4-9a25-108b85a9c105` (`몽글몽글 호텔 아키텍트`) · 출력 `/workspace/mini-apps/hotel-tycoon/index.html`
- QA: `tests/m63_simple_ux_qa.py` (S1~S13 ALL PASS) · 스크린샷 3장:
  - `screenshots/m63_simple_3btn_and_slots.png`
  - `screenshots/m63_repair_modal_and_facility.png`
  - `screenshots/m63_advanced_menu_and_longrun.png`

## 1. 이번 빌드의 핵심

### A. 합친 C안 — 기본 화면은 3버튼뿐
- 신규 파트 `m2_parts/m63_simple_ux.js` (build_m3.py 가 `m62extras` 뒤에 주입)
- 기본 모드 `ha_ux_mode = 'simple'` (기존 `ha_m40_mode` 저장값은 부팅 시 무시 — 기본 OFF 원칙 유지, `ha_ux_mode='advanced'` 만 예외)
- 하단 도크(`#m40Easy .m63-dock`): **딱 3버튼 `[＋ 방] [시설] [직원]`**. 건설·구역·가구·직원·운영 5탭(`.mode-tabs`)과 도구 줄(toolStrip), 직접 꾸미기·복도·철거 도구는 기본 숨김.
- **`⋯ 더보기` 메뉴(`#m63MoreMenu`)** 로 분리: `🛠️ 고급 꾸미기 (건설·구역·가구)` · `⬆️ 방 업그레이드 (차액 확인)` · `⭐ 평점 가이드` · `🔍 점검` · `↩ 되돌리기` · `✨ 새 시설` · `🌿 새 분점`. 고급 꾸미기로 전환하면 5탭·도구 줄이 복귀하고 메뉴 항목이 `✨ 간단 모드로 돌아가기` 로 바뀜(어느 상태에서도 롤백 가능·새로고침 후에도 유지, `ha_ux_mode`).
  - m62의 `m62EnsureFirstRoomEasy`(첫 방 튜토리얼 중 강제 easy)는 사용자가 `advanced` 를 고르면 개입하지 않도록 가드 추가.
- **반짝이는 청사진 슬롯**: 캔버스에 점선+반짝이 사각형(`m63DrawOverlay` · `data-m63slot` 히트)으로 빈 자리를 표시. 슬롯 탭 → 카드 모달(방/식당/바/복도 4종, 잠금·가격·보유→후 잔액 표시) → **1탭 미리보기(초록 하이라이트) → 2탭 확정(`#m63SlotBar` 의 `✅ 여기에 짓기`)**, 취소/되돌리기 가능. 미리보기 단계에서는 차감·생성 0.
- 첫 방 **2탭**: `[＋ 방]` → 테마 3종 카드(내추럴/허니/클라우드, 카드에 `보유 N원 → 완성 후 M원` 표기) → 탭 한 번이면 청사진 방 자리에 바닥·벽·문·가구가 한 번에 완성.
- 성공 직후 **자동 접힘**(`m63AfterSuccess`): 모달·검사창·컨텍스트 바·미리보기 바·m43 바·m52 세트 바 정리 + 선택 해제.
- 시설 **[시설] 3탭 이하**: `[시설]` → 새 시설 4종(레스토랑·바·스파·헬스장) → 시설 행 → **설치 확인 모달**(대상·설치비·인력·총액·보유→후 잔액·부족액) → `짓기`. 식당 총액 **4,860원 = 설치 4,500 + 인력 360(요리사 190 + 콩이 170)** 단일 기준으로 `식당 바로 짓기` 안내 모달과 통일하고, 짓는 순간 필요한 조리사·콩이를 자동 합류시켜 차감액이 정확히 4,860원.
- **고용 행 전체 탭**: 직원 패널 `.m40-sq-row` 의 설명 영역(가운데)을 눌러도 고용 실행(기존엔 버튼만).
- **가구 슬롯 2열 정리**: 검사창 `.ip-sec .m34-slots` 2열 그리드 + 칩 줄바꿈/잘림 0.

### B. GPT #515 P1/P2 · 뮤즈 #518 Round 11
- **[P1] 고장 알림 → 수리 단일 모달**: 상단 알림(`.alert-badge` 또는 `#m50AlertPop [data-ax]` 의 `고장`)을 탭하면 `🔧 고장 수리 — 방법을 골라 주세요` 모달이 뜨고, `🔧 수리공 고용 (180원)` / `⚡ 원터치 수리` / 취소만 노출. **철거·파괴 버튼은 모달에도 기본 UI 어디에도 없음**(`body.m63-simple #m34CtxBar .m44-del-btn{display:none!important}`, 고급 꾸미기에서만 노출). 수리공이 이미 있으면 원터치 수리(무료·즉시)만.
- **[P1] 고장 가구 누적 → "문이 막혔어요" 오안내**: 고장 침대가 남아 `waitForCleaning` 이 영구 정지하던 문제를 ① 점검 패널이 정확한 원인(`🔧 고장 N개 · 수리공 없음 (180원)` + 원클릭 `수리공 고용`)을 보여주고 ② `m63BrokenGuard`(수리공이 없으면 8게임초 토스트 → 25게임초에 돈이 있으면 자동 수리공 고용) + 원터치 수리로 회복.
- **[P2] 토스트가 다음 목표 칩을 가림**: 상단 토스트가 `#m62GoalChip` 을 실제로 가릴 때 토스트를 칩 아래로 내림(`m63WatchToast`/`m63FixChipForToast`, `data-m63mt` margin-top) — 목표 칩은 절대 움직이지 않아(m623 S11 HUD 0px 불변) 줄바꿈으로 토스트가 커져도, 369px 짧은 화면에서도 겹침 0. 하단 스택 토스트·칩이 숨은 상태는 건드리지 않음.
- **[P2] 4,860 통일**: `m62FacilityGuideInfo`/안내 모달·패키지 카드·m63 확인 모달 모두 `설치비+인력=총액`, 부족액은 총액 기준.
- **식당 건설 직후 인력 0 → 2F 목표 금지**: `m62NextGoal` 이 식당이 있는데 조리사/콩이가 없으면 `👨‍🍳 레스토랑 인력 고용 — 요리사 190원 · 콩이 170원` 을 먼저 안내.
- **2F 해금 차단 AND 문구**: `1층 객실 1개 이상이고 해금 후 400원 이상 필요` (모달 `.m61-fm-need` 포함, `또는` 제거).
- **[#519] 복도에 붙지 않은 방 확정 차단**: 방 확정은 반드시 문이 복도/로비 등 유효한 접근지와 연결(`m43PresetQuote` + m53 문 앞 접근 검증)될 때만 허용. 상층에서 정상 복도 인접 방이 `🚫 문 앞 막힘` 으로 거부되던 m53 단층 reach 버그 수정(현재 층 수직 이동 접근칸을 BFS 시드로 추가) — 이제 2F~5F 청사진 방(복도에 붙은 방)이 정상 견적·건설된다.

### C. 300게임일 데드락 안전망 · 점검·복구
- **점검 패널(`m63EnhanceInspector`/`m63Diagnose`)**: 미완성 구역·문 없음·고장·청소 대기·작업 막힘·프런트/청소/수리/서버/요리사 부재·경로 단절·`block_event`(최근 90게임초 "문이 막혔어요" 기록)·체크인 정지·바 매출 0/1(전 층 기준)·잔액<0 을 현재 상태 그대로 판정하고 문제가 있으면 `모두 정상`(.ip-ok)을 절대 표시하지 않음. 각 원인마다 **원클릭 복구**(`data-m63fix`: 수리/수리공 고용/청소/문 자동/집중/구제/프런트·요리사·콩이 고용).
- **문 자동/청소/수리/고용 복구** `m63Recover(act)`.
- **바 영업 0/1**: `m63BarAudit`(전 층 바·좌석·서버·식당 집계) + 점검 패널 `🍸 바 매출 0 — 서버 N명 (식당·바 겸용 부족)` + `🐰 콩이 추가 고용` 원클릭. QA S8b: 서버 1명 → 바 매출 0 → 원클릭 고용 → 바 매출 >0 확인.
- **마이너스 잔액 긴급 구제**: 잔액<0 이 12게임초 지속되면 `💸 잔액 마이너스 — 호텔을 지킬 방법` 모달(🆘 긴급 지원금 +500원 / ⏸ 운영 잠시 멈추기 / 📊 운영 조정 / 닫기), 40초 쿨다운, 1회 기록.
- **평점 2.9 벽·4.5 경로 안내**: `m63RatingInfo`(청결 25%·대기 15%·시설등급 25%·직원친절 15%·가격 20% 가중, 4.5★=가중 87.5) + `⭐ 평점 올리기 — 4.5★ 경로` 모달(약점·부족 가중점수·항목별 바로 하기 버튼). QA S7: 2.42★ → 부족 52점 안내 / 5요소 87.5+ → 4.58★.

### D. [P0] 벽 뚫기 수정 (사람이 벽을 통과하던 문제)
- `m61_floors.js`
  - `m61WalkableNearF` 를 **안전 4방향 BFS**(깊이 ≤6, 벽을 넘지 않음)로 재작성 — 벽 건너편 타일로 점프하던 경로 시작점 문제 제거.
  - `m61GoalOk(f,x,y)`: 목표 타일 예외는 **벽 타일이 아닐 때만**. `m61DijkstraFloor`/`m61DijkstraMulti`(수평·수직 환승)에 적용 → 벽 타일을 목표로 하는 경로 자체가 없음(null).
  - `m61CanWalk`: 손님이 방 안에서 `zoneId=null` 이 된 뒤 자기 방에서 출구로 나오는 정상 이동을 자기 방 한정으로 허용(벽 통과 아님).
  - `chooseService`: 손님이 방 안에 있을 때 `zoneAt(g.x,g.y)` 로 자기 방 actor 를 잡아 경로 계산(방 안에서 출구 경로 실패 → 체크인 정지 소프트락 원인 중 하나 제거).
- `m39_extras.js`: `bfsPath` 의 목표 예외 제거(벽 타일 진입 금지).
- `m63_simple_ux.js` 이동 가드: `moveEntity` 래핑 — 다음 노드가 벽이거나 **이동 선분이 벽 타일을 스치면 진행하지 않고 현재 위치에서 같은 목적지로 재경로**(`m63SegWallCross` 0.08 간격 표본). 재경로 불가 시 제자리 대기(벽 뚫기 fallback 없음), 30틱 정체 시 손님은 `startExit`/직원은 작업 해제. `pathToEntry` 도 손님이 방 안(zoneId null)일 때 자기 방 actor 사용. `charState` 시각 보간도 벽 타일 스냅(`__HA_M63_VIS_BLOCK__`).
- 검증(QA S10): 1F 청사진(복도+방4)에서 45게임초·0.05초 틱 표본 2,516 선분 → **벽 교차 0**(손님 0·직원 0) · 경로 노드 중 벽 타일 0 · 벽 타일을 목표로 한 합성 경로도 차단(`wallBlocks≥1`, 벽 타일 진입 0) · 벽 타일 목표 경로 = null.

### E. 층별 고정 청사진 (기존 세이브 무변환)
| 층 | 슬롯 |
|---|---|
| 1F | 중앙 복도 [4..19, 7..8] · 방 1~4 [4..7/9..12/14..17/19..22, 2..5] |
| 2F | 방 1 [7..10,2..5] · 방 2 [12..15,2..5] · 레스토랑 [5..10,10..12] |
| 3F | 방 1 [7..10,2..5] · 방 2 [12..15,2..5] · 헬스장 [7..10,10..12] |
| 4F | 방 1 [7..10,2..5] · 방 2 [12..15,2..5] · 예정 자리(캔버스 라벨 `🏛️ 4F 연회·댄스 예정`) |
| 5F | 방 1 [7..10,2..5] · 예정 자리(캔버스 라벨 `🌇 5F 스카이라운지 예정`) |

- 예정 자리는 **캔버스 글자로만** 표시(DOM innerText/title/aria-label 미사용) — 미구현 시설 단어는 DOM 어디에도 노출되지 않음.
- 2~5F 는 해금 시 생기는 랜딩 복도(x10..14, y7..8 · 문 (12,9) · 계단 코어 (12,10))를 그대로 복도로 사용.
- 기존 세이브: 구역·가구·ID·좌표를 변경/변환하지 않음(QA S12: 5층 10객실 세이브 저장→로드 후 완전 동일, 파생 추천 슬롯만 표시). 이미 10객실이 있는 세이브에선 좌석 배치 등 여유 자리에 `derived_*` 추천 슬롯만 반짝임.

## 2. 의도적 회귀 테스트 적응 (구 동작 전제 → M6.3 의도 반영, 실제 버그 은폐 아님)
- `tests/m623_muse_live_fixes_qa.py`: 2F 해금 가드 문구 → AND 문구(`1층 객실 1개 이상이고 해금 후 400원 이상 필요`); `build_tag`/`diag_build` → M6.3.0; S9 업그레이드 버튼 선택자 → `#m63MoreMenu [data-m63="upgrade"]`(기존 도크 버튼은 고급 메뉴로 이동); S12 `easyForced` 검사 → 간단 모드 상태 기준.
- `tests/m622_gpt90_qa.py`: 정적 `m62_part_in_html` 를 `var M62_BUILD = 'M6.` 형태 허용; S2 `+ 방`/복도 버튼은 `__HA_M40__.corridorQuote()/expandCorridor()` 경유 폴백; S6 FA 버튼은 `#m63MoreMenu` 에서 탐색.
- `tests/m621_round8_fixes_qa.py`, `tests/m62_simplify_dopamine_qa.py`: 정적 m62 파트 검사를 M6.3 버전 문자열 허용으로 확장.
- `tests/m613_p1_sweep_qa.py`, `tests/m602_hotfix_qa.py`, `tests/m612_integrity_qa.py`, `tests/m611_crossfloor_qa.py`, `tests/m61_multifloor_qa.py`, `tests/m601_polish_qa.py`, `tests/m60_couples_qa.py`, `tests/m59_seasons_qa.py`: 고정 빌드 문자열 `M6.2.3` → `M6.3.0` (또는 or-chain 에 M6.3.0 추가).
- `tests/m611_crossfloor_qa.py` S3 FIFO 대기열 검사: 대기열에 정당하게 합류하는 직원(`t_fifo` 외 id)을 제외하고 손님 `t_fifo*` 만 비교.
- m601·m602·m611·m612·m613·m61·m59·m60 의 ROADMAP/README 정적 검사에서 현재 빌드 토큰을 `('BUILD=M6.3.0' ... or 'BUILD=M6.2.3' ...)` 로 허용(문서의 '현재 빌드' 표기가 버전마다 바뀌므로).
- `m62_simplify_dopamine.js` 내부 문자열 `var M62_BUILD = 'M6.2.3'` 는 유지(m623 정적 핀 보존), 그 외 빌드 문자열은 `M6.3.0`.
- m62 `m62EnsureFirstRoomEasy` (첫 방 튜토리얼 easy 강제)는 요구사항(언제든 고급 꾸미기 전환)을 위해 advanced 선택 시 개입 안 함.

## 3. 검증 결과
- 신규: `tests/m63_simple_ux_qa.py` S1~S13 ALL PASS (300게임일 헤드리스: 체크인 정지 0일 · 벽 교차 0 · 잔액 증가 · 구역 전부 valid)
- 회귀: m623 ALL PASS · m622 ALL PASS · m621 ALL PASS · m62 ALL PASS · m613 ALL PASS · m612 ALL PASS · m611 ALL PASS · m61 ALL PASS · m602 ALL PASS · m601 ALL PASS · m60 ALL PASS · m59 ALL PASS · verify_m1 18/18 PASS · m42_overlap_audit 173상태 0 issue PASS
- 스크린샷 3장 (위 목록) · 384×824 HUD 흔들림 0.00px · 겹침 0 (토스트↔목표칩 포함)

## 4. 배포 · 릴리스 기록
- 미니앱 배포: `mini-app update e087ab6f-3c6d-45a4-9a25-108b85a9c105 --file mini-apps/hotel-tycoon/index.html` → ok(updated, 138 saved values kept)
- 배포 전 백업: `backup/m63_state_predeploy_fulldump.json` · `backup/m63_state_predeploy_values.json` (138키) · `backup/m63_update_result.txt`
- 검증: `mini-app pull` 후 md5 `c6e6d14c7fa5ddb1b029afcb5e2c7cdc` 로컬과 일치 · 저장값 138/138 전체 내용 바이트 동일(포인터 파일 md5 비교) · 페이지 `BUILD=M6.3.0` / `data-build-end="M6.3.0"` / `window.__HA_M63__` 1개 확인
- GitHub: main 커밋 `c4020df` push · Release **v6.3.0** https://github.com/kdmgogogo999-lab/hotel-architect/releases/tag/v6.3.0
  - 자산 `hotel-architect-m63-runnable.zip` (3,648,964 bytes) · sha256 `9bb2f99410c62b330371e284b5dc6ab275b37bf8ec2d28c03f91eec2c308a68f` · 다운로드 HTTP 200·sha256 일치 확인
  - 개인정보·백업·저장값 파일은 커밋/자산에 포함하지 않음(noreply 이메일 사용)

> M6.5.1 회귀 유지: BUILD=M6.5.1 에서도 `tests/m63_simple_ux_qa.py` ALL PASS (기능·표기·저장 호환 유지 확인).

> M6.5.4 회귀 유지: BUILD=M6.5.4 에서도 `tests/m63_simple_ux_qa.py` ALL PASS (하단 3버튼·청사진 슬롯 UX 유지 확인).

> M6.5.5 회귀 유지: BUILD=M6.5.5 에서도 `tests/m63_simple_ux_qa.py` ALL PASS (복원 커밋 read-back 보강 후에도 하단 3버튼·반짝이는 슬롯·고급 꾸미기 유지 확인).

> M6.5.6 기록: BUILD=M6.5.6 — 타이틀 UX 변경 라운드에서는 이 QA를 재실행하지 않았고, 이전 QA 스크립트의 빌드 토큰만 M6.5.6으로 동기화했다 (M6.5.6에서 재실행한 회귀: `tests/m654_restore_pin_qa.py`·`tests/m655_commit_failclosed_qa.py`·`tests/ui_smoke.py`·`tests/verify_m1.py`·`tests/m42_overlap_audit.py`).
