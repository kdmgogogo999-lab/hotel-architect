# M6.5.1 — 「나홀로 호텔 키우기」 P0 오염 저장 층별 소속 보존 마이그레이션 · 평점 우상향 · 직원 순찰 모션

- **BUILD**: `M6.5.1` (`data-build-end="M6.5.1"`)
- **신규/수정 파트**: `m2_parts/m651_fixes.js`(신규) · `m2_parts/m61_floors.js`(P0 소속 보존) · `m2_parts/m62_simplify_dopamine.js`(단골 미세 팁 문구) · `m2_parts/m63_simple_ux.js`(평점 토스트 게이트) · `m2_parts/m64_quests_and_topfloors.js`(방4 팝업 보상 중복 제거) · `build_m3.py`(m651 주입·BUILD=M6.5.1)
- **검증**: `tests/m651_floor_migration_qa.py` (S0~S6) ALL PASS + 회귀(`m65`·`m64`·`m633`·`m632`·`m631`·`m63`·`verify_m1`·`m42_overlap_audit`) ALL PASS
- **스크린샷**: `screenshots/m651_floor_migration_ok.png` · `screenshots/m651_rating_and_staff_motion.png`

## 1. [P0 · GPT #548] 오염 저장 층별 소속 보존 마이그레이션 (최우선)
- 기존 `m61DedupeFloors` 는 중복 UID 제거 시 `m61InstInZone` 첫 일치 층에서 break → 좌표가 겹치는 여러 층에서 첫 층에 임의 귀속하는 결함.
- 수정: `m61ScoreOwner` 후보별 점수 — ① 신뢰 소속 힌트(`hintFloor` ← 원본 저장본 floorId/floor/floorIdx, `hintZoneId` ← zoneId/roomId) ② `allowedZones` 구역 유효성 ③ `ZONE_TYPES.requiredTags` 필수 가구 결손(+50)/중복(−42) — 객실 침대·프런트·테이블+조리 ④ 비핵심 가구 구역 내 동일 itemId 중복/공유 태그/유일 ⑤ 오염으로 비대해진 층 감점. margin<8 또는 강한 근거 없으면 `ambiguous`로 분류.
- 중복 사본은 소속 판정 층의 원본만 유지하고 다른 층 사본만 제거 · `floorId` 불변식 강제 · 저장 시 인스턴스별 `floorId` 기록(다음 세이브의 신뢰 소속 힌트).
- 애매/오염 항목은 원본 스냅샷을 `localStorage['ha_m651_corrupt_backup']`(+`_meta`) 에 안전 보존하고 `__HA_M61__.migrationInfo()`·`__HA_M651__.lastMigrationNotice()`·토스트(`🛠️ 저장된 가구를 정리했어요 …`)·진단 텍스트(`__HA_DIAG_TEXT__`)로 안내.
- 검증(`tests/m651_floor_migration_qa.py`): S1 좌표 겹침 1F↔5F 오염(소속 힌트) 0 이관·0 유령/결손 객실·dup 0 · S2 1F~5F 다층 오염(소속 필드 누락) 정확 복구 · S3 애매 항목 원본 백업 키+안내 토스트 · S4 마이그레이션 후 정상 영업(체크인·청소·결제·퇴실·자정 저장→재로드 불변).

## 2. [뮤즈 #547 P2 · GPT #548 추가] 평점 성장 · UI 마감 · 직원 행동 모션
- **평점**: 시설 보너스(식당·바·헬스·댄스·라운지)를 청결·친절·대기 리뷰 점수에 지속 반영(lift) + 시설 보유 시 평판 하한으로 완만한 상향 드리프트(0.02/0.5게임초) — 자연 변동 유지.
- **평점 토스트 게이트**: 전 시설(5종) 완공 후 `새 시설을 열면 별점이 쑥 올라가요!` 토스트 숨김(미완공 시설 있을 때만).
- **방4 팝업**: 보상 문구 중복 제거(rewardTxt 에 이미 있는 항목은 목록에서 제외).
- **미세 팁**: 5원 미만 `팁 +N원` 플로팅은 5원 단위로 합산해 표시 · 단골 팁 <5원은 인사 문구로.
- **HUD**: ✨ 몽글 · 📸 앨범 · 👑 단골 N명 라벨/단위 보완.
- **직원 실제 행동**: 헬스장 관리·DJ 호스트·라운지 매니저·바텐더가 idle 시 시설 구역 안을 주기적으로 순찰/작업 이동(0.9칸/s, 1.6~3.0게임초 대기).


## 3. 검증 실측 (`tests/m651_floor_migration_qa.py`, S0~S5 ALL PASS)
- **S0 정적**: `BUILD=M6.5.1` · `data-build-end="M6.5.1"` · m651/m61/m64/m63/m62 토큰 · README/ROADMAP/`M6_5_1_NOTES.md` 문서 확인.
- **S1 (소속 힌트 · 좌표 겹침 1F↔5F 대칭 오염)**: 층별 가구 수 `[26,1,1,1,7]` 원복 · 다른 층 이관 **0건** · 중복 UID **0** · floorId 불변식 위반 **0** · 객실 5실 전부 `valid`·침대 1개 유지 · `crossRemoved 33` · `ambiguous 0` · 원본 `ha_m651_corrupt_backup` 저장 · 안내 토스트 `🛠️ 저장된 가구를 정리했어요 — 원본은 자동 백업했어요` · 진단 텍스트 기록.
- **S2 (1F~5F 다층 오염 · 소속 필드 누락/힌트 제거)**: 오염 전 `[26,7,7,7,7]` · 5F 54개 주입 → `crossRemoved 47` · 층별 수 `[26,7,7,7,7]` 정확 복구 · 이관 0 · 객실 8실 `valid`·침대 유지 · dup 0 · ambiguous 6건은 비대화 층 감점으로 원 소속 유지 + 전부 원본 백업·안내.
- **S3 (애매 항목 · 소속 필드 누락)**: 동일 좌표 자판기 UID `amb651_z1` 1F·5F 중복 → `ambiguous 1`(점수 37 vs 34.8, margin 2.2) · `ha_m651_corrupt_backup` 원본 스냅샷(dup 1 포함) 보존 · `backup.summary.ambiguous` 기록 · 안내 토스트 `… 애매한 1개는 원본을 백업해 두었어요` · dup 0·floorId 정상.
- **S4 (마이그레이션 후 정상 영업 + 자정 불변)**: 체크인 5건 · 체크아웃 리뷰 1건 · 매출 750원 · dirty→clean→ready 복귀 · dup 0. 자정 경계 저장→재로드 후 층별 가구 수 `[26,1,1,1,7]` 불변·dup 0·불필요 마이그레이션 미발생(0).
- **S5 (평점·토스트·팝업·팁·HUD·직원 순찰)**:
  - 평점 리뷰 16회: `3.08 → 4.55` (최종 4.55, 큰 하락 0) · 장기 120게임초 후 `4.58` (beforeLong 4.55) · `ratingLift 16` · `ratingDrift 163`.
  - 전 시설 5종 완공 시 `새 시설을 열면…` 토스트 **숨김** · 시설 1종 invalid(facCount 4)로 되돌리면 토스트 **정상 노출**.
  - 방4 레스토랑 퀘스트 팝업: `요리사 1명` 1회·`서빙 직원 1명` 1회(중복 0).
  - 미세 팁: `팁 +1원` 1회는 표시 보류· 누적 5원에서 `팁 +5원` 표기(`tipMerged 5`).
  - HUD: `✨ 몽글 0/5` · `📸 앨범 1/6` · `👑 단골 0명`.
  - 직원 순찰: 추가 대기 없이 8게임초에 `patrolMoves 56 · patrolStops 6` · 바텐더 2.52칸·DJ 2.29칸·라운지 3.2칸 이동 · 시설 구역 이탈 0 (`idle` 상태 유지).
- 스크린샷: `screenshots/m651_floor_migration_ok.png` · `screenshots/m651_rating_and_staff_motion.png`.

## 4. 회귀 전수 실행 (실측)
- `tests/m651_floor_migration_qa.py` ALL PASS (신규)
- `tests/m65_integrity_qa.py` ALL PASS (S0~S7 — 자정 30회·오염 복구·m51·SFX·결론형·평점 4.78)
- `tests/m64_topfloors_and_quests_qa.py` ALL PASS (93.5s)
- `tests/m633_idle_guest_qa.py` ALL PASS (94.5s)
- `tests/m632_inactive_floor_save_qa.py` ALL PASS (119.1s)
- `tests/m631_corridor_first_qa.py` ALL PASS (213.6s)
- `tests/m63_simple_ux_qa.py` ALL PASS (157.2s)
- `tests/verify_m1.py` **18/18 passed**
- `tests/m42_overlap_audit.py` **states 173 · issues 0 · errors 0**
- 추가 확인: `tests/m62_simplify_dopamine_qa.py` ALL PASS
- 기본 팝업 동작 보완: `m64` 퀘스트 팝업을 모달이 닫힌 즉시 표시(최대 40ms 재시도) — 방4 완공 직후·퀘스트 팝업 유지 요구사항과 m631 S8 회귀 모두 충족.

## 5. 배포 · 저장값 · 릴리스 (실측)
- 로컬 `index.html` 2,679,897 bytes · md5 `61fdceebd0699a8c0df3c9cd9d1f3956` (`backup/m651_local_md5.txt`).
- `mini-app update e087ab6f-3c6d-45a4-9a25-108b85a9c105 --file /workspace/mini-apps/hotel-tycoon/index.html --seen p4IerbzxtRaSaJRCLhanBBRJORPFn7EYRhCruJOsGFyk` → `ok:true, code:updated` (19 files · 표시명 `나홀로 호텔 키우기` · 새 seen `p4IerbzxtRaSaJRCLhanBBe8DTG9gZ0EwuAhqAi0MLlY`).
- `mini-app pull` → `backup/m651_pulled.html` md5 **`61fdceebd0699a8c0df3c9cd9d1f3956` = 로컬 md5** (일치).
- 저장값: 배포 전 162키 → 후 162키 · **누락 0 · 삭제 0 · 신규 0 · 크기 변화 0** (`backup/m651_state_compare.json`). 값 차이 31건은 전부 라이브 자동저장 슬롯(`ha_v4_slot_*` 30 + `ha_v1_map` 1)의 실시간 저장분으로, 키·크기는 동일.
- GitHub `kdmgogogo999-lab/hotel-architect` `main` 푸시 · Release **v6.5.1** (`hotel-architect-m651-runnable.zip`, **3,782,104 bytes**, HTTP 200, sha256 `58cca9a762c31f4405a5387e4c9d32d37b58bbd04938f761e19c9487f0222e75` **64자**, 개인정보 0건 — `@gmail`·전화번호·`user_saved_values` 미포함).

## 6. 커밋 · 릴리스 검증 (실측)
- feat 커밋: `8d72387095ba497f4c301b7281bb72a868d50ffa` (`main` push `08cd1cd..8d72387`).
- GitHub Release **v6.5.1**: https://github.com/kdmgogogo999-lab/hotel-architect/releases/tag/v6.5.1 (release id `502968626` · target `8d72387095ba497f4c301b7281bb72a868d50ffa`).
- 에셋 `hotel-architect-m651-runnable.zip` (asset id `967253077`, state `uploaded`): 재다운로드 **HTTP 200** · **3,782,104 bytes** · sha256 `58cca9a762c31f4405a5387e4c9d32d37b58bbd04938f761e19c9487f0222e75` (64자 · 로컬 ZIP과 일치).

> M6.5.2 회귀 유지: BUILD=M6.5.2 에서도 `tests/m651_floor_migration_qa.py` ALL PASS (유일 UID 독립 감사·장기 평점 보강 후 기존 마이그레이션·백업·안내 유지 확인).

> M6.5.3 회귀 유지: BUILD=M6.5.3 에서도 `tests/m651_floor_migration_qa.py` ALL PASS (복원 후보 활성 슬롯 한정·checksum 검증 후 기존 마이그레이션·백업·안내 유지 확인).

> M6.5.4 회귀 유지: BUILD=M6.5.4 에서도 `tests/m651_floor_migration_qa.py` ALL PASS (핀 고정·자동저장 보호 이후에도 오염 저장 층별 소속 보존 마이그레이션·백업·안내 유지 확인).

> M6.5.5 회귀 유지: BUILD=M6.5.5 에서도 `tests/m651_floor_migration_qa.py` ALL PASS (복원 커밋 read-back 보강 후에도 층별 소속 보존 마이그레이션 유지 확인).

> M6.5.6 기록: BUILD=M6.5.6 — 타이틀 UX 변경 라운드에서는 이 QA를 재실행하지 않았고, 이전 QA 스크립트의 빌드 토큰만 M6.5.6으로 동기화했다 (M6.5.6에서 재실행한 회귀: `tests/m654_restore_pin_qa.py`·`tests/m655_commit_failclosed_qa.py`·`tests/ui_smoke.py`·`tests/verify_m1.py`·`tests/m42_overlap_audit.py`).
