# M6.5.3 — 「나홀로 호텔 키우기」 P0 복원 후보 출처·무결성 검증 · P1 슬롯별 immutable 최초 백업 · P2 UI 마감

- **BUILD**: `M6.5.3` (`data-build-end="M6.5.3"`)
- **신규/수정 파트**: `m2_parts/m61_floors.js`(슬롯 한정 후보 검증 `m653VerifyV4SlotRecord` · `m61ScanPriorGoodSnapshots` 재작성 · `m61WriteCorruptBackup` 슬롯별 최초 백업/최신 진단 · `restorePriorGood` 재검증+복원 전 백업 · `exportBackupJson` · `verifySlotRecord` · 감사 이슈 한글 가구명 `m653ItemName`) · `m2_parts/m651_fixes.js`(명시 확인 모달 `m653OpenRestoreConfirm` · JSON 내보내기 · 안정 컨테이너 `#m653AuditCardHolder` · `m652SyncGeometry` 겹침 0px · `m651DriftGuard` 드리프트 차단 · `m653Humanize`) · `build_m3.py`(BUILD=M6.5.3)
- **검증**: `tests/m653_slot_isolation_qa.py` (S0~S5) ALL PASS + 회귀(`m652`·`m651`·`m65`·`m64`·`m633`·`m632`·`m631`·`m63`·`m62`·`verify_m1`·`m42_overlap_audit`) ALL PASS
- **스크린샷**: `screenshots/m653_restore_confirm_and_ui.png` · `screenshots/m653_immutable_backup_and_names.png`

## 1. [P0 · GPT #554] 복원 후보 출처·무결성 검증 — `m61_floors.js`
- **빈틈**: `m61ScanPriorGoodSnapshots` 가 활성 호텔이 아닌 모든 슬롯(`ha_v4_index.slots` 전체)을 검색하며 checksum 검증을 생략 → 다른 호텔의 정상본을 '이전 정상 저장본'으로 제안하고 `restorePriorGood` 이 활성 슬롯에 덮어쓸 수 있었고, 동일 슬롯의 checksum 실패 버퍼도 후보가 됐다.
- **`m653VerifyV4SlotRecord(slot, buf, opts)` 전수 검증 (하나라도 실패 → 즉시 탈락)**:
  1. **활성 slotId 만**: `m653ActiveSlot()` 의 `id` 로 `ha_v4_slot_<activeId>_A/B` 두 버퍼만 조회 (`ha_v4_index.slots` 의 타 슬롯 키는 조회조차 하지 않음 · 레거시 `ha_m1_saveA/B` 는 슬롯 귀속을 확인할 수 없어 후보에서 제외).
  2. **record.slotId 정확 일치**: `rec.slotId === activeSlot.id` 문자열 일치(불일치·부재 → `slot_mismatch`).
  3. **checksum 필수**: 프로젝트 v4 저장본 체크섬 함수 `hashStr(rec.state) === rec.checksum` (불일치·손상 → `checksum_fail`).
  4. **이전 revision/시각 검증**: `schema === 4` · `revision ≥ 1` 정수 · `revision ≤ slot.revision` (`revision_future`) · `savedAt > 0` (`saved_at_unknown`) · `savedAt ≤ now` (`saved_at_future`) · `savedAt ≤ slot.updatedAt` (`saved_at_after_index`).
  5. **스키마 버전·기본 구조**: `snap.schemaVersion === SCHEMA_VERSION` · `snap.catalogVersion === CATALOG_VERSION` · `tiles.w/day/cash` · `m61.version === 1` · 5개 층 각각 `instances[]·zones[]·tiles` 배열.
  6. **감사 통과(corrupt:false)**: `m61SnapshotAuditClean`(중복 UID 0 · `m61AuditFloorHealth` corrupt false · zones > 0) 통과분만 후보.
- **후보 메타**: `source·slotId·slotName·buf·revision·savedAt·checksum·day·cash·rooms·unlocked·unlockedFloors·counts` — `__HA_M61__.corruptionInfo().priorGood` 로 노출.
- **`restorePriorGood` 강제**: 실행 직전 `m653VerifyV4SlotRecord` 로 **재검증**(slotId 변경·revision/checksum 변조 → `reverify_*` 거부) 후, 현재 스냅샷을 `ha_m653_pre_restore_<slotId>` 에 **별도 백업**하고 복원. 다른 슬롯·검증 실패 버퍼는 어떤 경로로도 후보(`_priorGoodSnap`)가 될 수 없다.
- **명시적 확인 모달 (`m653OpenRestoreConfirm`)**: `#m652RestoreBtn` 클릭 → ① 대상 호텔명 ② 슬롯 ID ③ 백업 시각(YYYY-MM-DD HH:MM)·게임 일차·버퍼/r ④ 되돌아갈 진행(잔액·객실 수·해금 층·가구 수) ⑤ "현재 상태는 별도 백업 후 복원됩니다" + `[취소]`/`[복원 실행]`. `[취소]` 는 상태 무변화, `[복원 실행]` 에서만 복원.

## 2. [P1 · GPT #554] 슬롯별 immutable 최초 백업 + 별도 최신 진단/메타 — `m61_floors.js`
- **기존 단일 키 `ha_m651_corrupt_backup` 매번 덮어쓰기 제거**: 구 키는 **하위 호환 읽기 전용**(+ 아직 없을 때 최초 1회만 미러 기록, 있으면 절대 덮어쓰지 않음).
- **슬롯별 immutable 최초 백업 `ha_m653_first_backup_<slotId>`**: 이미 존재하면 절대 덮어쓰지 않음 — `firstBackupAt`·원본 스냅샷 내용 불변(재오염·타 슬롯 로드에도 보존).
- **슬롯별 최신 진단/메타 `ha_m653_latest_diag_<slotId>`**: 매 오염 로드마다 `diagCount` 증가·`at`·`audit`(요약·이슈 8건)·최초 백업 시각 갱신. 정상 로드 시에는 기존 진단이 있는 슬롯에 한해 `lastCleanAt` 만 갱신. 복원 시 `lastRestoreAt`·`lastRestoreFrom` 기록.
- **슬롯 완전 분리**: 키에 slotId 가 들어가 타 호텔의 최초 백업·진단을 건드리지 않는다. `readBackup()`/`backupMeta()`/`readDiag()`/`preRestore()` 는 활성 slotId 기준이며, 구 단일 키는 slotId 가 없거나 같은 슬롯일 때만 읽는다(타 슬롯 누출 0).
- **표시·내보내기**: 점검 패널/모달 카드에 `최초 원본 백업 시각: YYYY-MM-DD HH:MM · 진단 N건 기록 · 슬롯 id…` 표시, `📋 백업 JSON 복사·내보내기` 버튼(`__HA_M61__.exportBackupJson()` — slotId·firstBackupAt·최초 백업 스냅샷·최신 진단·pre-restore 시각).

## 3. [P2 · GPT #554 + 뮤즈 #553] 통합 마감 — `m651_fixes.js`
- **평점 자동 상향 드리프트 차단 (`m651DriftGuard`)**: `audit.corrupt` 또는 `ghostZone > 0` / `missingRequired > 0` / 유효 객실 0 이면 `m651RatingDriftTick` 즉시 정지(`ratingDriftBlocked` 누적 · `lastDriftBlocked` 기록) 및 리뷰 상향 lift 도 정지(`ratingLiftBlocked`). 정상(clean · 유효 객실 ≥1) 상태에서는 기존 드리프트 유지.
- **점검 카드 아이템 코드 → 한글 가구 이름**: 감사 이슈 텍스트가 `ITEM_BY_ID[itemId].name`(예: `bed_001` → `간이 매트`, `SK01` → `노을 전망창`, `SK02` → `구름 소파`)으로 표시되고 카드 렌더에도 `m653Humanize` 로 내부 코드(`SK01` 등) 치환(카탈로그에 없을 때만 코드 폴백). 감사 이슈에 `itemName` 필드 추가.
- **UI 겹침 0px (`m652SyncGeometry`)**:
  - 상시 칩 `#m652AuditChip` 은 `bottom = window.innerHeight - .dock.top + 6px` 로 하단 도크 바로 위에 위치 → 도크와 겹침 0px.
  - 점검 패널 `#inspectPanel` 은 열림 중 HUD(`#m62Hud`)와 제목(`.ip-head`)이 겹치면 **HUD 아래로 이동**(`top`/`maxHeight` 인라인) → 제목↔퀘스트 알약(`#m62GoalChip`) 포함 HUD 와 겹침 0px. 작은 화면에서도 겹치면 패널 열림 중에만 알약 숨김(`body.m653-ip-open`).
- **복원 버튼 detach 안정화**: 감사 카드를 `#inspectBody` 안이 아니라 `#inspectPanel` 직속 안정 컨테이너 `#m653AuditCardHolder`(ip-head 바로 뒤)에 두어 `updateInspector()` 재렌더에도 버튼 DOM 이 갈리지 않음 · `data-sig` 로 불필요 재렌더 방지 · 클릭은 document 캡처 위임(`#m652RestoreBtn` → 확인 모달, `#m653RestoreCancel`, `#m653RestoreConfirmBtn`, `#m653ExportBtn`).

## 4. 검증 실측 (`tests/m653_slot_isolation_qa.py`, S0~S5 ALL PASS · `data/m653_report.json`)
- **S0 정적**: `BUILD=M6.5.3` · `data-build-end="M6.5.3"` · P0 슬롯/체크섬/재검증 토큰 · P1 슬롯별 최초 백업/진단/내보내기 토큰 · P2 모달/겹침/드리프트/한글명 토큰 · README/ROADMAP/노트 확인.
- **S1 타 슬롯 차단(활성 A 오염 · B 정상 다른 호텔명)**: 슬롯 B 정상본은 `verifySlotRecord` 통과(clean · rev 1)이지만 활성 슬롯 A 스캔에서 **조회 자체를 하지 않아** `priorGood:null` · `lastScan {slotId:A, checked:0, rejected:[A:audit_corrupt, B:audit_corrupt]}` · 스캔 기록에 B id 부재 · 슬롯 B 버퍼 문자열 **전/후 완전 동일**(덮어쓰기 불가) · B 백업/진단 키 미생성 · `restorePriorGood()` → `{ok:false, reason:'no_prior_good'}` · A 최초 백업·진단 키만 생성.
- **S2 checksum/record.slotId 변조 차단**:
  - (a) 반대 버퍼 정상 상태 + checksum 변조 → 거절 사유 **`checksum_fail`** · `priorGood:null` · `verifySlotRecord` → `checksum_fail`.
  - (b) 반대 버퍼 정상 체크섬 + `record.slotId` 를 타 슬롯 B id 로 변조 → 거절 사유 **`slot_mismatch`** · `priorGood:null` · `verifySlotRecord` → `slot_mismatch` · 오염 2회 → `diagCount 2`.
- **S3 동일 슬롯 정상 이전본 복원(명시 확인 모달)**: 후보 `{source:'v4', slotId:A, slotName:'새벽 호텔 A', buf:'B', revision:42, counts:[26,1,1,1,7], zones:11, day:1, cash:299600, rooms:5, unlocked:5, unlockedFloors:['1F'..'5F']}`.
  - 확인 모달: 제목 `↩ 이전 정상 저장본으로 복원 · 확인` · ① 대상 호텔 `새벽 호텔 A` ② 슬롯 ID ③ `백업 시각 2026-12-30 08:36 · 1게임일차 · B버퍼 r42` ④ `잔액 299,600원 · 객실 5칸 · 해금 층 1F·2F·3F·4F·5F · 가구 26/1/1/1/7` ⑤ `현재 상태는 별도 백업 후 복원됩니다…` · `[취소]`/`[복원 실행]` 버튼(높이 38px) 노출.
  - `[취소]` → 모달 닫힘 · audit corrupt 유지 · 후보 유지. `[복원 실행]` → `audit.corrupt:false` · counts `[26,1,1,1,7]` 복귀 · 칩 제거 · `ha_m653_pre_restore_<A>` 에 현재 상태 보관(hasState·checksum) · 진단에 `lastRestoreAt` 기록 · 재로드 후에도 clean · **체크인 0 → 32회**(6명 · 3일차 · 잔액 304,135원 · 체류 5 · 리뷰 34).
  - 스크린샷: `screenshots/m653_restore_confirm_and_ui.png`.
- **S4 슬롯별 immutable 최초 백업 · 최신 진단 분리**:
  - A 1차 오염 → `ha_m653_first_backup_A`(42,564B · firstBackupAt T1) · `ha_m653_latest_diag_A` diagCount 1 · 구 `ha_m651_corrupt_backup` 미러 1회(slotId A).
  - A 2차 오염(다른 내용) → 최초 백업 **문자열 byte 동일 · firstBackupAt T1 동일** · `latest_diag_A` diagCount **2** · 구 키 길이 불변 · `backupMeta.firstBackupAt:T1 · diagCount:2`.
  - B 오염 1회 → `ha_m653_first_backup_B`(slotId B · firstBackupAt T2) · `latest_diag_B` diagCount 1 · **A 최초 백업·A 진단 원문 그대로** · `readBackup()` → B 최초 백업 · `backupMeta` B 기준 · B 최초 백업 제거 시 구 단일 키(slotId A)는 **B 에 읽히지 않음(누출 0)** · `exportBackupJson()` 28,359B(슬롯 B · firstBackupAt · 최초 백업 · 진단 1) · 카드 `최초 원본 백업 시각·진단 1건·백업 JSON` 표시.
  - 스크린샷: `screenshots/m653_immutable_backup_and_names.png`.
- **S5 P2 마감**:
  - **한글 가구명**: `bed_001 → 간이 매트` · `SK01 → 노을 전망창` — 감사 이슈 텍스트·점검 카드에 한글명만 노출, 내부 코드(`bed_001`·`SK01`) 0건.
  - **겹침 0px**: 상시 칩 bottom 735 vs 하단 도크 top 741.69 → 겹침 **0px**(간격 6.7px) · 점검 패널 제목 vs 퀘스트 알약 **0px**(수직 겹침 0 · 패널이 HUD 아래 `m653-ip-down` 로 이동, 알약 유지) · 스크린샷 시점도 동일.
  - **복원 버튼 안정**: `updateInspector()` 4회 재렌더 후에도 `#m652RestoreBtn` **동일 DOM 노드**(marker 유지 · `#inspectBody` 밖 `#inspectPanel` 직속 `#m653AuditCardHolder`) · 재렌더 후 클릭 → 확인 모달 정상 열림.
  - **드리프트 차단**: 감사 경고(`audit_corrupt`) 상태에서 `driftTick` 6회 → `ratingDrift 0` · `ratingDriftBlocked 6` · 평점 값(60/60/60/50/50) 변동 0. clean 복귀 후 같은 조건 → `ratingDrift 6` · 평점 상승(60→60.84 등). 유효 객실 0(clean) → `no_valid_room` 차단 · `ratingDrift 0`.
- **회귀 전수(실측 PASS)**: `tests/m652_unique_uid_audit_qa.py` · `tests/m651_floor_migration_qa.py` · `tests/m65_integrity_qa.py` · `tests/m64_topfloors_and_quests_qa.py`(80.6s) · `tests/m633_idle_guest_qa.py`(83.5s) · `tests/m632_inactive_floor_save_qa.py`(103.3s) · `tests/m631_corridor_first_qa.py`(163.4s) · `tests/m63_simple_ux_qa.py`(128.0s) · `tests/m62_simplify_dopamine_qa.py` · `tests/verify_m1.py` **18/18** · `tests/m42_overlap_audit.py` **173상태 0건**.
  - (참고) m652 S5 스크린샷 준비의 서비스 아이콘 말풍선 검사와 m65 S2 식사 재로드 상태 검사는 타이밍 경합이 있는 기존 테스트로, 1차 실행에서 간헐 실패 후 재실행 PASS 함(코드 변경과 무관 · 해당 시나리오 로직 불변).

## 5. 배포 · 저장값 · 릴리스 (실측)
- 로컬 `index.html` **2,751,913 bytes** · md5 **`5b1f0fb91b02799e1ca740b46249899b`** (`backup/m653_local_md5.txt`).
- `mini-app update e087ab6f-3c6d-45a4-9a25-108b85a9c105 --file /workspace/mini-apps/hotel-tycoon/index.html --seen p4IerbzxtRaSaJRCLhanBBXpGnDDWuUQflpCYrhsQmM4` → `ok:true, code:updated` (19 files · 표시명 `나홀로 호텔 키우기` · 162 saved values kept · 새 seen `p4IerbzxtRaSaJRCLhanBBdkFCasRM0wwkE94-UP-tl8`).
- `mini-app pull` → `backup/m653_pulled.html` md5 **`5b1f0fb91b02799e1ca740b46249899b` = 로컬 md5** (일치).
- 저장값: 배포 전 162키 → 후 162키 · **누락 0 · 추가 0 · 삭제 0 · 크기 변화 0** (`backup/m653_state_compare.json`). 값 차이 31건은 전부 라이브 자동저장 슬롯(`ha_v4_slot_*` 30 + `ha_v1_map` 1)의 실시간 저장분(키·크기 동일).
- GitHub `kdmgogogo999-lab/hotel-architect` `main` 푸시 `34882fc..77e16be` · feat 커밋 **`77e16be19fa729b1ceda4399ec50c9cb906651f3`**.
- Release **v6.5.3**: https://github.com/kdmgogogo999-lab/hotel-architect/releases/tag/v6.5.3 (release id `503183404` · target `77e16be19fa729b1ceda4399ec50c9cb906651f3`).
- 에셋 `hotel-architect-m653-runnable.zip` (asset id `968199783`, state `uploaded`): 재다운로드 **HTTP 200** · **3,797,046 bytes** · sha256 **`b68494eabcc404ebd70629ce5496e06dd4e042de36f37a367591fae313c3d78f`** (64자 · 로컬 ZIP과 일치) · 개인정보 0건(`@gmail`·전화번호·`user_saved_values`·이름 미포함).

> M6.5.4 회귀 유지: BUILD=M6.5.4 에서도 `tests/m653_slot_isolation_qa.py` ALL PASS (표시명·복원 후보 핀 고정으로 후보 사본 소멸 문제 해소 후에도 활성 슬롯 한정·checksum 검증·immutable 최초 백업 유지 확인).

> M6.5.5 회귀 유지: BUILD=M6.5.5 에서도 `tests/m653_slot_isolation_qa.py` ALL PASS (복원 커밋 read-back 보강 후에도 활성 슬롯 한정·checksum 검증·immutable 최초 백업 유지 확인).

> M6.5.6 기록: BUILD=M6.5.6 — 타이틀 UX 변경 라운드에서는 이 QA를 재실행하지 않았고, 이전 QA 스크립트의 빌드 토큰만 M6.5.6으로 동기화했다 (M6.5.6에서 재실행한 회귀: `tests/m654_restore_pin_qa.py`·`tests/m655_commit_failclosed_qa.py`·`tests/ui_smoke.py`·`tests/verify_m1.py`·`tests/m42_overlap_audit.py`).
