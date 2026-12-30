# M6.5.2 — 「나홀로 호텔 키우기」 P0 유일 UID 오염 검출·원본 보존·복구 안내 · 장기 평점 4.0+ 유지 · 직원 순찰 개선

- **BUILD**: `M6.5.2` (`data-build-end="M6.5.2"`)
- **신규/수정 파트**: `m2_parts/m61_floors.js`(독립 무결성 감사 `m61AuditFloorHealth` · `m61AuditRecord` · `m61ScanPriorGoodSnapshots` · `m61WriteCorruptBackup` reason) · `m2_parts/m651_fixes.js`(감사 안내 토스트/점검 카드/칩/모달 · 장기 평점 하한+드리프트 · 순찰 BFS 통과 셀+서비스 아이콘) · `build_m3.py`(BUILD=M6.5.2)
- **검증**: `tests/m652_unique_uid_audit_qa.py` (S0~S5) ALL PASS + 회귀(`m651`·`m65`·`m64`·`m633`·`m632`·`m631`·`m63`·`m62`·`verify_m1`·`m42_overlap_audit`) ALL PASS
- **스크린샷**: `screenshots/m652_unique_uid_warning_and_backup.png` · `screenshots/m652_longterm_rating_and_patrol.png`

## 1. [P0 · GPT #551] 중복 없는(유일 UID) 기-오염 저장 상태 검출 · 원본 보존 · 복구 안내 — `m61_floors.js`
- **빈틈**: 기존 `m61DedupeFloors` 는 같은 UID가 2개 이상일 때만 작동 → v6.5.0에서 잘못 중복 제거된 뒤 **UID가 1개씩 남았지만 소속이 뒤틀린 상태**(예: 5F 침대가 1F에 귀속·5F 객실 침대 결손·구역은 valid 표시)를 놓쳤다.
- **독립 감사 `m61AuditFloorHealth(floors, opts)` — 중복 UID 0건이어도 전 층 검사**:
  1. **층별 가구 소속 불일치**: 원본 `floorId`/`floor`/`f`/`floorIdx` 힌트(`hintFloor`, dedupe `hintMismatch`)와 실제 배열 층 인덱스 비교
  2. **완성 구역 필수 구성 결손**: `ZONE_TYPES.requiredTags`(객실 `bed`·프런트 `front`·식당 `table,cook`·바 `barcounter`·헬스 `gym_equip`·댄스 `dancehall_core`·라운지 `skylounge_core`)가 빈 구역을 검출 — 같은 가구의 **여분/구역 밖/타 유형 구역 배치 증거**가 있거나 저장상 valid인 경우에만(오탐 0, 정상 건설 중·사용자 철거는 침묵)
  3. **유령/영업 불능 구역**: 저장상 `valid`/`built` 인데 필수 가구 결손 또는 도달 불가
  4. **allowedZones 위반 · 소속 힌트 없는 떠돌이 가구**: 허용 구역 밖 배치(`orphanNoHint`)
- **억지 추정 복구 금지**: 감사는 가구를 이동·삭제·수정하지 않는다. 오염 시 원본 스냅샷을 `localStorage['ha_m651_corrupt_backup']`(+`_meta`, `reason:'unique_uid_corruption'`, `audit.summary`, `guidance`)에 안전 보존.
- **복구 안내**: 로드 후 토스트 `⚠️ 저장된 가구 점검이 필요해요 — … · 원본은 자동 백업했어요` · 상시 칩 `#m652AuditChip` · 점검 패널(`#inspectBody`) 내 경고/복구 안내 카드 `#m652AuditCard` · 복구 안내 모달 · `__HA_DIAG_TEXT__` `--- M6.5.2 유일 UID 무결성 감사 ---` · `__HA_M61__` API(`audit`·`auditNow`·`lastAuditInfo`·`corruptionInfo`·`restorePriorGood`).
- **이전 정상 스냅샷 검증 제안**: v4 슬롯 A/B·레거시 저장 중 감사를 통과한(오염 0) 스냅샷만 후보로 제안(`priorGood`) → 모달의 `↩ 이전 정상 저장본으로 복원` 버튼으로만 적용. 없으면 자동 복원 없음(임의 이동 0).
- **뮤즈 #550 재현**: `floorId` 없는 애매 항목 4F 주입 시 백업 키와 안내 토스트가 실제로 남음(S3) — 마이그레이션 경로·감사 경로 모두 백업/안내 누락 없음.

## 2. [뮤즈 #550 · GPT #551 P2] 장기 평점 4.0+ 유지 · 직원 순찰 — `m651_fixes.js`
- **장기 평점**: 시설 수·해금 층에 연동한 **청결·가격 만족도 하한**(`cleanFloor = 56 + facCount×5 + (unlocked−1)×1.6` · `priceFloor = 50 + facCount×6 + (unlocked−1)×1.8`)을 체크아웃 리뷰에 적용하고, 평판 상향 드리프트에도 가격·시설등급 하한(`priceFloorV`·`gradeFloorV`) 추가. 시설 0(방만)일 때는 작동하지 않아 기존 2점대 → 시설 확장마다 우상향 체감 유지.
- **직원 순찰**: 시설 전담 직원(바텐더·헬스·DJ·라운지) 순찰을 **통과 가능 셀(`m61CanWalk` — 벽·가구 충돌 금지)만 4방향 BFS 경로(`m652BfsPath`)** 로 이동하도록 강제. 도착 시 `🍸 칵테일`·`🤸 스트레칭`·`💿 선곡`·`🥂 서빙` 서비스 아이콘 버블 표시(기본 줌 가시성).
- 바텐더/헬스/DJ/라운지 30게임초 샘플링 600회 벽/가구 충돌 0건 · 4역할 아이콘 모두 표시.

## 3. 검증 실측 (`tests/m652_unique_uid_audit_qa.py`, S0~S5) — 실행 후 기재
(아래 결과는 QA 실행 결과로 갱신)

## 3. 검증 실측 (`tests/m652_unique_uid_audit_qa.py`, S0~S5 ALL PASS)
- **S0 정적**: `BUILD=M6.5.2` · `data-build-end="M6.5.2"` · 감사/UI/평점/순찰 토큰 · README/ROADMAP/노트 확인.
- **S1 유일 UID 기-오염(스냅샷 없음)**: `v6.5.0` 형태(인스턴스 floorId 없음)에서 5F 침대를 1F로 잘못 귀속(층별 수 `[27,1,1,1,6]`) · UID 중복 **0** · floorId 불변식 위반 **0**.
  - 중복 0건임에도 `audit.corrupt=true` · `summary {missingRequired:1, ghostZone:1, surplusRequired:1}` · 이슈 `5F 객실 1에 필수 가구(침대)가 없어요 — 1F에 같은 가구가 여분으로 있어요`.
  - **억지 추정 이동 0건**: 층별 수 `[27,1,1,1,6]` 불변 · 5F 침대 `i_52` 그대로 1F · 5F 객실 침대 0·비-valid 유지.
  - 원본 백업 `ha_m651_corrupt_backup` (`reason: unique_uid_corruption`, `hasSnapshot:true`, snapshot 보존) · `priorGood:null`(자동 복원 제안 없음).
  - 안내: 토스트 `⚠️ 저장된 가구 점검이 필요해요 — 필수 가구가 빈 구역 1곳 · 영업 불가 구역 1개 · 원본은 자동 백업했어요` · 칩 `⚠️ 가구 점검 필요 · … · 원본 백업됨` · 점검 패널 카드(`ha_m651_corrupt_backup`·복구 안내·"자동으로 가구를 옮기거나 지우지 않았어요") · 복구 안내 모달 · `__HA_DIAG_TEXT__` `M6.5.2 유일 UID 무결성 감사`.
- **S2 `floorId` 불일치 유일 UID**: 1F 배열에 있는 침대 `i_7`의 원본 `floorId=4` → `summary.floorMismatch:1` · 이슈 `floor_mismatch(floor:0, hintFloor:4)` · 이동 0(여전히 1F, 층별 수 `[26,1,1,1,7]` 불변) · 백업 `unique_uid_corruption` · 안내 `소속이 어긋난 가구 1개 … 원본은 자동 백업했어요` · 칩.
- **S3a 애매 항목 (#550 재현 · floorId 없는 사본 4F 주입)**: 중복 0 복귀 `[26,1,1,1,7]` · `ha_m651_corrupt_backup` snapshot 보존 · 안내 토스트 `🛠️ 저장된 가구를 정리했어요 — 원본은 자동 백업했어요` 실제 노출.
- **S3b floorId 없는 떠돌이 항목 4F 주입(유일 UID)**: `summary {zoneViolation:1, orphanNoHint:1}` · 이동 0 `[26,1,1,2,7]` · 백업 `unique_uid_corruption` · 토스트 `⚠️ 저장된 가구 점검이 필요해요 — 허용 구역 밖 가구 1개 · 원본은 자동 백업했어요` · `priorGood`(검증 통과 v4 버퍼 counts `[26,1,1,1,7]`) 발견 → 모달 `↩ 이전 정상 저장본으로 복원` 버튼 → 적용 시 `audit.corrupt=false`·counts `[26,1,1,1,7]`·칩 제거.
- **S4 정상 신/구 세이브 오탐 0**: 1~5F 전 시설 완공 정상 저장 `[26,9,11,4,6]` 재로드 → `corrupt:false`·이슈 0·백업 0·안내 0·칩 0. `floorId` 없는 구형식(v6.5.0) 재로드도 동일(오탐 0·백업 0).
- **S5 장기 평점 4.0+ & 순찰**:
  - 객실 4실 + 전 시설 5종 + 5층 완공 후 **160게임일**(19200게임초) 운영: 일별 평점 **최저 4.21★ · 최고 4.71★ · 161일차 4.46★** (rep clean 84·wait 82·grade 88·kind 100·price 81, 리뷰 1,483건).
  - 순찰 1,500샘플(75게임초): **벽/가구 충돌 0건** · 이동 820·정지 54·아이콘 54회 · `🍸 칵테일`·`🤸 스트레칭`·`💿 선곡`·`🥂 서빙` 4역할 모두 실제 렌더 말풍선 확인(`__HA_VIEW3D__.debug().bubbles`).
- 스크린샷: `screenshots/m652_unique_uid_warning_and_backup.png` · `screenshots/m652_longterm_rating_and_patrol.png`.

## 4. 회귀 전수 실행 (실측)
- `tests/m652_unique_uid_audit_qa.py` ALL PASS (신규, S0~S5)
- `tests/m651_floor_migration_qa.py` ALL PASS (S1~S5 — 기존 마이그레이션·백업·애매 항목·영업·평점/순찰 유지)
- `tests/m65_integrity_qa.py` ALL PASS (S0~S7 — 자정 30회·오염 복구·m51·SFX·결론형·평점 4.75)
- `tests/m64_topfloors_and_quests_qa.py` ALL PASS (93.0s)
- `tests/m633_idle_guest_qa.py` ALL PASS (92.9s)
- `tests/m632_inactive_floor_save_qa.py` ALL PASS (115.7s)
- `tests/m631_corridor_first_qa.py` ALL PASS (207.1s)
- `tests/m63_simple_ux_qa.py` ALL PASS (155.1s)
- `tests/m62_simplify_dopamine_qa.py` ALL PASS
- `tests/verify_m1.py` **18/18 passed**
- `tests/m42_overlap_audit.py` **states 173 · issues 0 · errors 0**

## 5. 배포 · 저장값 · 릴리스 (실측)
- 로컬 `index.html` **2,718,056 bytes** · md5 **`9ce46a39c3119ccfcc0552a33dbcb9c9`** (`backup/m652_local_md5.txt`).
- `mini-app update e087ab6f-3c6d-45a4-9a25-108b85a9c105 --file /workspace/mini-apps/hotel-tycoon/index.html --seen p4IerbzxtRaSaJRCLhanBBe8DTG9gZ0EwuAhqAi0MLlY` → `ok:true, code:updated` (19 files · 표시명 `나홀로 호텔 키우기` · 162 saved values kept · 새 seen `p4IerbzxtRaSaJRCLhanBBXpGnDDWuUQflpCYrhsQmM4`).
- `mini-app pull` → `backup/m652_pulled.html` md5 **`9ce46a39c3119ccfcc0552a33dbcb9c9` = 로컬 md5** (일치).
- 저장값: 배포 전 162키 → 후 162키 · **누락 0 · 추가 0 · 삭제 0 · 크기 변화 0** (`backup/m652_state_compare.json`). 값 차이 31건은 전부 라이브 자동저장 슬롯(`ha_v4_slot_*` 30 + `ha_v1_map` 1)의 실시간 저장분으로, 키·크기는 동일.
- GitHub `kdmgogogo999-lab/hotel-architect` `main` 푸시 `52a4d92..bb59795` · feat 커밋 **`bb59795ba381fbd28763d5f7c000607be843ca13`**.
- Release **v6.5.2**: https://github.com/kdmgogogo999-lab/hotel-architect/releases/tag/v6.5.2 (release id `503065035` · target `bb59795ba381fbd28763d5f7c000607be843ca13`).
- 에셋 `hotel-architect-m652-runnable.zip` (asset id `967646990`, state `uploaded`): 재다운로드 **HTTP 200** · **3,792,473 bytes** · sha256 **`be1f0f7da071d71095a8e342ea98204159cf017aa54862be480c31fce93f4eaa`** (64자 · 로컬 ZIP과 일치) · 개인정보 0건(`@gmail`·전화번호·`user_saved_values` 미포함).

> M6.5.3 회귀 유지: BUILD=M6.5.3 에서도 `tests/m652_unique_uid_audit_qa.py` ALL PASS (슬롯별 immutable 최초 백업·최신 진단 분리·한글 가구명·겹침 0px 이후에도 유일 UID 감사·장기 평점·순찰 유지 확인).

> M6.5.4 회귀 유지: BUILD=M6.5.4 에서도 `tests/m652_unique_uid_audit_qa.py` ALL PASS (자동저장 보호·핀 고정 이후에도 유일 UID 감사·원본 보존·복구 안내·장기 평점·순찰 유지 확인).

> M6.5.5 회귀 유지: BUILD=M6.5.5 에서도 `tests/m652_unique_uid_audit_qa.py` ALL PASS (복원 커밋 read-back 보강 후에도 유일 UID 감사·원본 보존·복구 안내 유지 확인).

> M6.5.6 기록: BUILD=M6.5.6 — 타이틀 UX 변경 라운드에서는 이 QA를 재실행하지 않았고, 이전 QA 스크립트의 빌드 토큰만 M6.5.6으로 동기화했다 (M6.5.6에서 재실행한 회귀: `tests/m654_restore_pin_qa.py`·`tests/m655_commit_failclosed_qa.py`·`tests/ui_smoke.py`·`tests/verify_m1.py`·`tests/m42_overlap_audit.py`).
