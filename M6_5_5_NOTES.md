# M6.5.5 — 「나홀로 호텔 키우기」 복원 커밋 read-back·핀 유지 P0 + 모달 P2 마감

- **BUILD**: `M6.5.5` (`data-build-end="M6.5.5"`)
- **신규/수정 파트**: `m2_parts/m61_floors.js`(`m655VerifyCommittedSlot` read-back 전수 검증 · `restorePriorGood` 2단계 커밋/롤백) · `m2_parts/m34_extras.js`(`m34Save` 슬롯+인덱스 커밋·실패 롤백·`lastSaveFail` 진단) · `m2_parts/m651_fixes.js`(커밋 실패 안내 토스트·재시도 모달 유지 · 모달 제목/태그 정렬 · `자세히` 내부 키 숨김) · `build_m3.py`(BUILD=M6.5.5)
- **검증**: `tests/m655_commit_failclosed_qa.py` (S0~S5) ALL PASS + 회귀 전수 PASS
- **스크린샷**: `screenshots/m655_commit_failclosed_and_modal.png`

## 1. [P0 · GPT #560] 원인 — `restorePriorGood()`가 `saveState(true)` 반환값을 무시
- `restorePriorGood()`가 `restoreSnap(candSnap)` 성공 후 `saveState(true)`의 `false`를 무시하고 핀 키(`ha_m654_restore_candidate_<slotId>`)를 삭제한 뒤 `{ok:true}`를 반환했다.
- 복원 직후 슬롯 저장이 실패하면 화면에는 성공으로 뜨지만 리로드하면 오염 상태로 회귀했고, 두 버퍼(A/B)가 이미 오염돼 정상 후보가 핀에만 남은 조건에서는 **유일한 정상 후보까지 삭제**돼 재복원이 불가능했다.
- `ha_v4_index` 쓰기 실패 시에도 `m34Save`가 메모리 `slot.revision`만 올려둔 채 버퍼를 먼저 기록해, 재로드 후 인덱스 revision 보다 큰 버퍼가 `revision_future`로 검증 탈락할 수 있었다.

## 2. [P0] `restorePriorGood()` 2단계 커밋 (fail-closed) — `m61_floors.js`
- `pre_restore` 백업 쓰기/재읽기 검증(기존 유지) → `restoreSnap(candSnap)` → **`saveState(true) === true` 확인** → **`m655VerifyCommittedSlot(sid, revBefore+1)` read-back 전수 검증**:
  - `ha_v4_index` 파싱 → 슬롯 존재·미삭제·`revision >= revBefore+1`·`updatedAt > 0`·`buf ∈ {A,B}`
  - 실제 슬롯 버퍼(`ha_v4_slot_<sid>_<buf>`) read-back → `m653VerifyV4Record` 전수 검증(`slotId` 일치·`checksum === hashStr(state)`·`revision <= idx.revision`·`savedAt <= idx.updatedAt`·스키마/카탈로그/구조·`audit.corrupt === false`·중복 UID 0)
  - 위 조건을 **모두 통과한 경우에만** ① 핀 키 제거 ② 자동저장 보호 해제(`priorGood=null`) ③ `{ok:true, ..., commit:{buf, revision, checksum, verified:true}}` 반환·성공 토스트·`lastRestore` 기록.
- **커밋 실패 시 롤백/보호 유지** (`{ok:false, reason:'commit_save_failed'|'commit_index_failed'|'commit_readback_failed', pinPreserved:true}`):
  - `saveState(true)`가 `false`면 `ha_m34__.lastSaveFail().stage`로 `commit_index_failed`(`index_write`/`index_readback`)와 `commit_save_failed`를 구분, 저장은 됐지만 read-back 검증 실패면 `commit_readback_failed`.
  - 저장 시도 전 `ha_v4_index`·A/B 버퍼 raw 를 보관했다가 원상 복구하고, 메모리도 `pre_restore` 스냅샷으로 `restoreSnap` 롤백해 오염·복원 대기 상태와 자동저장 보호를 유지한다.
  - **핀 키(`ha_m654_restore_candidate_<slotId>`) 절대 삭제 금지** · `pre_restore` 백업 보존 · `M61.integrity.lastRestoreFail` 기록 · UI 는 `"⚠️ 복원 저장이 완료되지 않았어요 — 후보와 백업은 안전해요. 다시 시도해 주세요"` 토스트와 함께 **확인 모달·[복원 실행] 버튼 유지**(재시도 가능), 모킹 해제 후 재시도 → 성공·핀 제거·재로드 정상.

## 3. [P0] `m34Save` 슬롯+인덱스 커밋 · 인덱스 실패 롤백 — `m34_extras.js`
- 슬롯 버퍼 쓰기 → 재읽기·checksum 확인 → `ha_v4_index` 쓰기 → **인덱스 재읽기 확인**(`idx.slots[slotId].revision === slot.revision`, `buf === next`, `updatedAt === now`).
- 인덱스 쓰기(`setItem` 실패) 또는 재읽기 불일치 시: 메모리 슬롯 필드(`buf·revision·updatedAt·summary·activeId`)와 대상 버퍼를 **직전 raw 로 롤백**하고 `false` 반환(`lastSaveFail().stage = 'index_write' | 'index_readback'`). 버퍼 revision 이 인덱스보다 앞서 `revision_future`로 탈락하는 문제를 차단.
- `__HA_M34__.lastSaveFail()` 로 저장 단계 진단 노출(`ok`/`stage`/`slotId`/`forced`/`detail`).

## 4. [P2 · 뮤즈 #559] 모달 정리 · 내부 키 이름 숨김 — `m651_fixes.js`
- 확인 모달 제목 `↩ 이전 정상 저장본으로 복원 · 확인` → `↩ 이전 정상 저장본으로 복원` (외톨이 `확인` 줄바꿈 제거) + `#modalTitle { word-break: keep-all; text-wrap: balance }`.
- `③ 백업 시각` 행: 날짜·일차는 본문, `B버퍼 r42 · 후보 고정됨` 은 초록 태그 칩(`.m653-cf-tag`)으로 분리하고 행 값에 `word-break: keep-all` 적용.
- 점검 카드/모달의 내부 키 이름(`ha_m653_first_backup_…`, `ha_m653_pre_restore_…`, `ha_m654_restore_candidate_…`, `ha_m653_latest_diag_…`, `ha_m651_corrupt_backup`)을 접힌 `자세히`(`<details>`) 영역으로 이동. 일반 노출 문구는 `최초 원본은 안전한 백업에 보관해 두었어요`, `현재 상태는 별도 백업 후 복원됩니다 · 실패 시 복원 중단` 등 한글 설명으로 정리(JSON 내보내기 메타에는 키 이름 유지).

## 5. [동명님 #14492 · #14512 · #14523] 전담 직원 4종 일반 고용 — `m64_quests_and_topfloors.js` · `m40_extras.js`
- `ROLE_INFO` 4종 계약비 변경: 바텐더 `120원`(일당 24) · 헬스장 관리 `100원`(20) · DJ 호스트 `150원`(24) · 라운지 매니저 `180원`(26). 시설 퀘스트 첫 1명 무료 합류(`grantRewards64` → `createStaff` 직접 지급)는 계약비 `0원` 그대로(차감·recruit 0 확인).
- **노출 조건**: `m655FacilityRoleVisible(role)` — 해당 시설 구역이 호텔에 `valid` 로 1개 이상 있을 때만. 바 없으면 바텐더, 댄스홀 없으면 DJ 호스트 등 숨김.
  - `__HA_M64__.hireRoles()` → 기본 `STAFF_ROLES` + 시설 있는 전담 직원 4종. `m40OpenStaffQuick`([직원] 버튼 빠른 고용 모달)이 이 목록을 사용, `renderStrip()` mode='staff' 에도 시설 카드 추가.
- **고용 직후 배치**: `hireStaff` 래핑 — 전담 직원을 해당 시설 층·구역 중앙 통로 셀(`m655FacilityStandCell`, 층별 `canWalkAt` 기반)에 배치 → m651 순찰(`M651_PATROL_ROLES`)·m64 시설 보너스가 즉시 작동.
- **검증 S5 실측**: ① 시설 없는 새 호텔 → 빠른 고용 목록 `[reception, cleaner, builder, repair, server, chef]` (4종 미노출) ② 바(1F)·헬스장(3F)·댄스홀(4F)·스카이라운지(5F) 완성 → 고용 모달에 4종 카드 노출(`120원/100원/150원/180원`) · 퀘스트 무료 합류 4명(계약비 0원) 확인 후 제거 상태에서 ③ `[직원]` 모달에서 DJ 호스트 카드 클릭 → DJ 1명(+1)·총원 6→7·잔액 100,151→100,001원(150원 차감)·`daily.recruit` +150·`hireCounts.dj 1`·재고용 카드 240원(1.6배) · 직원은 4F 댄스홀 [5,10,10,12] 안(6.8,10.5)에 배치 ④ 순찰 simulate 120틱 → `patrol.moves 1→6`·위치 이동·층/구역 유지(이탈 0) ⑤ 댄스홀 이용 → `dancehallUsed 1`·보너스 +1(`lastBonus {type:'dancehall', role:'dj', bonus:16}`) ⑥ 저장·재로드 후 DJ 1명 유지·감사 clean · errs 0.

## 6. 검증 실측 (`tests/m655_commit_failclosed_qa.py`, S0~S5 ALL PASS)
- **S0 정적**: `BUILD=M6.5.5`·`data-build-end` · `m655VerifyCommittedSlot`/`commit_*`/`lastRestoreFail`/`lastSaveFail` · `m64` 고용 토큰 · 문서·노트.
- **S1 슬롯 버퍼 저장 실패 주입**: A/B 두 버퍼 오염 + 정상 후보가 핀(B r42 · counts `[26,1,1,1,7]`)에만 남은 상태(counts `[26,1,1,2,7]`) → `ha_v4_slot_<slotId>_*` `setItem` 실패 모킹 →
  - API `restorePriorGood()` → `{ok:false, reason:'commit_save_failed', saveStage:'slot_write', pinPreserved:true}` · `lastRestoreFail` 기록 · 핀 키 보존 · A/B/인덱스 바이트 동일 · `pre_restore`(41,922자) 보존 · `autosaveGuard block:true(corrupt_candidate_protected)`.
  - UI `[복원 실행]` → 토스트 `"⚠️ 복원 저장이 완료되지 않았어요 — 후보와 백업은 안전해요. 다시 시도해 주세요"` 1건 · 거짓 성공 토스트 0 · 확인 모달 유지.
  - 모킹 해제 후 같은 모달에서 재시도 → `↩ 이전 정상 저장본으로 복원했어요` · counts `[26,1,1,1,7]` 정확 복원 · 핀 제거 · `lastRestore.commit {buf:'B', revision:45, verified:true}` · A/B 재저장·재검증 통과 · reload 정상 · 체크인 0→32(6명 · 3일차 · 잔액 304,135원).
  - 스크린샷: `screenshots/m655_commit_failclosed_and_modal.png`(확인 모달 → 저장 실패 모달 유지·핀 보존 → 재시도 성공).
- **S2 인덱스 쓰기 실패 주입**:
  - (a) 클린 호텔 `m34Save` 직접: `ha_v4_index` `setItem` 실패 → `saveState(true)===false` · `lastSaveFail.stage:'index_write'` · A/B/인덱스 바이트 동일 롤백 · 양쪽 버퍼 검증 통과(`revision_future` 0) · 모킹 해제 후 저장 성공.
  - (b) 복원 커밋 중: `{ok:false, reason:'commit_index_failed', saveStage:'index_write', pinPreserved:true}` · 핀·버퍼·인덱스 바이트 동일 보존 · 재스캔/버퍼 검증에 `revision_future` 0 · 핀 상태 valid · 모킹 해제 후 재시도 성공(counts `[26,1,1,1,7]`·핀 제거·재로드 정상).
- **S3 정상 복원 경로**: 오염 로드 → 30초 대기(자동저장 차단 1→17 · A/B·인덱스·핀 바이트 불변) → reload → 확인 모달 → `[복원 실행]` 성공 → counts `[26,1,1,1,7]` · 핀 제거 · pre_restore 생성 · A/B 재저장 검증 통과 · 재로드 정상 · 체크인 0→32.
- **S4 UI P2 확인**: 제목 `↩ 이전 정상 저장본으로 복원` (w 219 · h 23 · 18px 한 줄) · `word-break: keep-all`(제목·행 값) · `B버퍼 r42 · 후보 고정됨` 태그 칩(110×18 · 모달 우측 313 정렬) · 모달/카드 `innerText` 내부 키 이름 0건 · `자세히` 접힌 details 존재(키 이름은 그 안에만) · 카드 `최초 원본은 안전한 백업에 보관해 두었어요`.
- **S5 전담 직원 4종 일반 고용**: 위 5절 실측 참조.
- **회귀 전수(실측 PASS)**: `tests/m654_restore_pin_qa.py`(S0+S1 / S2+S3 / S4+S5) · `m653_slot_isolation_qa.py` · `m652_unique_uid_audit_qa.py` · `m651_floor_migration_qa.py` · `m65_integrity_qa.py` · `m64_topfloors_and_quests_qa.py`(80.1s) · `m633_idle_guest_qa.py`(84.4s) · `m632_inactive_floor_save_qa.py`(100.5s) · `m631_corridor_first_qa.py`(157.0s) · `m63_simple_ux_qa.py`(122.1s) · `m62_simplify_dopamine_qa.py` · `verify_m1.py`(18/18) · `m42_overlap_audit.py`(173상태 0건).
  - `m653_slot_isolation_qa.py` S3: 복원 커밋이 실제 저장을 필요로 하므로 확인 모달 직전 `unlockV4Writes653()` 추가(잠금 상태는 저장 실패 모킹과 동일 — 이제 fail-closed 로 차단됨).

## 7. 배포 · 저장값 · 릴리스 (실측)
- 로컬 `index.html` **2,797,497 bytes** · md5 **`4a2cb4ce33b16de87c8b10581bb7851b`** (`backup/m655_local_md5.txt` · `backup/m655_local_index.html`).
- 배포 전 저장값 백업 162키(`backup/m655_state_predeploy_*.json`) → `mini-app update e087ab6f-3c6d-45a4-9a25-108b85a9c105 --file /workspace/mini-apps/hotel-tycoon/index.html --seen p4IerbzxtRaSaJRCLhanBBRHxjRLmUUrNqCFeD5IsVDw` → `ok:true, code:updated` (19 files · 표시명 `나홀로 호텔 키우기` · **162 saved values kept** · 새 seen `p4IerbzxtRaSaJRCLhanBBeJCbcTqEENJiiBlRj2xqaw`).
  - 앱 안내 경고 1건(`clipboard_blocked` — 기존 M6.5.4 export 안내 그대로 정확 처리).
- `mini-app pull` → `backup/m655_pulled.html` md5 **`4a2cb4ce33b16de87c8b10581bb7851b` = 로컬 md5** (일치).
- 저장값: 배포 전 162키 → 후 162키 · **누락 0 · 추가 0 · 삭제 0 · 크기 변화 0** (`backup/m655_state_compare.json`). 값 차이 31건은 전부 라이브 자동저장 슬롯(`ha_v4_slot_*` 30 + `ha_v1_map` 1)의 실시간 저장분(키·크기 동일).
- 릴리스 ZIP `hotel-architect-m655-runnable.zip` **3,812,675 bytes** · sha256 **`4991d86fa7803451b4fa15fd41be73326350ddcf6ade88f13e16201e6e673899`** · 20 files · 개인정보 0건(`@gmail`·전화번호·`user_saved_values`·이름 미포함).
- GitHub `kdmgogogo999-lab/hotel-architect` `main` 푸시 `115c77f..9658d28` · feat 커밋 **`9658d2826dca0f8e0b4e45919e6811ce61000b3a`**.
- Release **v6.5.5**: https://github.com/kdmgogogo999-lab/hotel-architect/releases/tag/v6.5.5 (release id `503348409` · target `9658d2826dca0f8e0b4e45919e6811ce61000b3a`).
- 에셋 `hotel-architect-m655-runnable.zip` (asset id `969015685`, state `uploaded`): 재다운로드 **HTTP 200** · **3,812,675 bytes** · sha256 **`4991d86fa7803451b4fa15fd41be73326350ddcf6ade88f13e16201e6e673899`** (64자 · 로컬 ZIP과 일치 · `backup/m655_asset.txt`).
- 셋톡 방 직접 발송은 하지 않았다(메인인 내가 검수 요청 발송).

> M6.5.6 회귀 유지: BUILD=M6.5.6 에서도 `tests/m655_commit_failclosed_qa.py` S0~S5 ALL PASS (타이틀 슬롯 버튼·새 호텔 시작 버튼 변경 후에도 복원 커밋 read-back·롤백·모달 P2·전담 직원 4종 고용 유지 확인).
