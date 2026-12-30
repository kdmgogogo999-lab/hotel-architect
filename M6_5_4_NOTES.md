# M6.5.4 — 「나홀로 호텔 키우기」 P0 복원 후보 핀 고정 · 자동저장 보호 · pre_restore fail-closed · P2 export 안내

- **BUILD**: `M6.5.4` (`data-build-end="M6.5.4"`)
- **신규/수정 파트**: `m2_parts/m61_floors.js`(핀 고정 `m654PinCandidate` · 후보 재스캔 `rescanPriorGood` · 자동저장 가드 `m654AutosaveGuard` · 레코드 공통 검증 `m653VerifyV4Record` · 핀 기반 `restorePriorGood` + `pre_restore` fail-closed · 감사 결과 슬롯 종속 `m654HealthScoped`/`healthSlotId` · 새 게임 상태 초기화) · `m2_parts/m34_extras.js`(`m34Save` 진입부 자동저장 보호 — `m34EnterGame()`·강제 저장 포함) · `m2_parts/m651_fixes.js`(모달 직전 재스캔 `rescanPriorGood` · 핀 실패 안내 · 복원 실패 사유별 토스트 + 모달 재스캔 · `m653ExportBackup` 클립보드 Promise 정확 처리 · 점검 카드 '자동저장 잠시 멈춤' 안내 · 재오염 시 카드 재삽입 `data-sig` 초기화) · `build_m3.py`(BUILD=M6.5.4)
- **검증**: `tests/m654_restore_pin_qa.py` (S0~S5) ALL PASS + 회귀 전수 PASS
- **스크린샷**: `screenshots/m654_restore_pin_success.png`

## 1. [P0 · 뮤즈 #556 · GPT #557] 원인 — 자동저장이 `priorGood` 후보 버퍼를 즉시 덮어써 `[복원 실행]` 실패
- **원인 지목(GPT #557)**: `m34EnterGame` 이 `saveState(true)` 를 즉시 호출하고, 이후 자동저장(2.5s 쿨다운 + 4s 디바운스 루프)이 A/B 버퍼를 번갈아 기록 → `m61ScanPriorGoodSnapshots` 가 찾은 정상 A/B 원본이 확인 모달을 띄우기도 전에 사라짐. 직후 `[복원 실행]` 재검증은 메타(r565·checksum)와 라이브 버퍼를 대조해 실패 → `"복원할 수 없어요 — 후보 검증에 실패했어요"` 토스트만 뜨고 가구는 오염 그대로, `pre_restore` 미생성, 체크인 +0 영업 정지.
- **재현 실측(M6.5.3 이전 동작)**: 오염 최신 버퍼 + 정상 이전 버퍼 상태에서 이어하기 → `priorGood` 검출은 되지만 곧 정상 버퍼가 r567→r569→r571 로 덮여 후보 소멸.

## 2. [P0] 후보 레코드 핀 고정 — `ha_m654_restore_candidate_<slotId>` (`m61_floors.js`)
- **`m654PinCandidate(slot, buf, rec, progress)`**: 검증 통과(`m653VerifyV4Record` 전부 통과) 레코드의 **전체**(`schema·slotId·buf·revision·savedAt·checksum·state·pinnedAt·meta`)를 슬롯별 별도 키에 영속 저장.
  - 이미 **검증 통과한 같거나 더 높은** revision 핀이 있으면 보존(`pinPreserved`) — 오염본으로 절대 덮어쓰지 않음.
  - 저장 직후 **재읽기(read-back)** 로 `slotId·revision·savedAt·checksum·state` 전 필드 일치 확인 + `m653VerifyV4Record` 재검증이 통과해야만 `ok:true`. 실패는 `pin_write_fail` / `pin_readback_mismatch` / `pin_readback_<reason>` 로 **fail-closed**.
- **`m61ScanPriorGoodSnapshots` 재작성**: ① 핀 후보 먼저 검증(버퍼가 이미 덮어써졌어도 살아남음) → ② 활성 슬롯 A/B 버퍼만 조회·전수 검증(타 슬롯 키는 조회조차 하지 않음) → ③ 버퍼 후보가 핀보다 새로우면 새로 핀 고정(재읽기 검증 필수) → ④ 실패 시 `best=null`(복원 버튼 비활성) + `pinError` 기록. `lastScan` 에 `pin{key, ok, state: valid/valid_preserved/written_verified/invalid}` 노출.
- **`restorePriorGood`**: 핀 레코드 자체를 `m653VerifyV4Record` 로 **전수 재검증**(slotId 정확 일치·`hashStr(state)===checksum`·스키마·감사 corrupt:false) → 실패 시 `reverify_*` 거부. 성공 시에만 현재 오염 상태를 `ha_m653_pre_restore_<slotId>` 에 별도 백업하고 핀의 `state` 로 복원. **정상 복원 완료 후에만** 핀 키 정리(`pinCleared`) + 자동저장 재개(`fromPin:true` 기록).
- **`rescanPriorGood`(신규 공개 API)**: 모달을 열기 직전마다 재스캔/핀 확인 → 후보가 바뀌었으면 약속 문구 갱신, 후보가 없으면 확인 모달을 열지 않고 버튼을 숨긴다.

## 3. [P0] 오염 상태 + 후보 존재 중 자동저장 보호 (`m34_extras.js` · `m61_floors.js`)
- **`m654AutosaveGuard()`**: ① 유효 핀 후보 → 차단 ② 메모리 `priorGood`(같은 슬롯) → 차단 ③ 핀 저장 실패 시에도 검증 통과한 정상 A/B 버퍼가 있으면 차단(`corrupt_buffer_protected`) — 어떤 경우에도 정상 버퍼를 덮어쓰지 않는다. 진단 키(`ha_m653_latest_diag_*`) 갱신은 오염 로드 시 그대로 유지.
- **`m34Save` 진입부**에 가드 적용 → `m34EnterGame()` 의 즉시 저장, `saveState(true)` 강제 저장, 4s 디바운스 자동저장, 슬롯 저장 모두 같은 규칙. 차단 시 `integrity.autosaveBlocked`·`lastAutosaveBlocked`(사유·후보·pinKey) 기록, 사용자에게는 점검 카드에 "복원하기 전까지 자동저장을 잠시 멈춰 두었어요" 안내.
- **감사 결과 슬롯 종속(`healthSlotId` · `m654HealthScoped`)**: 새 호텔 시작·슬롯 전환 시 이전 슬롯의 오염 감사/핀 상태를 승계하지 않는다(새 호텔이 오탐으로 저장 정지되는 회귀 차단). `audit()`·`corruptionInfo().corrupt`·가드가 모두 현재 활성 슬롯 기준.

## 4. [P0] `pre_restore` 백업 fail-closed (`m61_floors.js`)- 기존 `try { localStorage.setItem(...) } catch (e) {}` 로 실패를 삼키던 경로 제거. 현재 스냅샷을 `ha_m653_pre_restore_<slotId>` 에 쓰고 **재읽기로 `state·checksum·slotId` 일치 검증**, 어느 하나라도 실패하면 **복원을 즉시 중단**하고 `{ok:false, reason:'pre_restore_failed', detail}` 반환. `integrity.lastPreRestoreFail` 기록, UI 는 `"⚠️ 현재 상태를 백업하지 못해 복원을 멈췄어요 — 저장 공간을 확인해 주세요"` 안내 후 재스캔·UI 갱신(기존 백업은 덮어쓰지 않음).

## 5. [P0] 회귀 중 발견·함께 고친 것 — 새 호텔 오탐·패널 겹침
- **감사 결과 슬롯 종속**: 오염 슬롯에서 새 호텔/다른 슬롯을 시작하면 이전 슬롯의 `health.corrupt` 가 승계되어 **새 호텔이 오탐으로 저장정지**되는 회귀가 자동저장 가드와 맞물려 생길 수 있었다. `m61AfterNewGame` 이 감사·후보·핀 상태를 초기화하고, `healthSlotId` 로 현재 슬롯의 감사 결과만 인정(`m654HealthScoped`)하도록 고쳤다.
- **점검 패널 높이 클램프(`m653ClampPanel`)**: 복원 버튼이 붙은 점검 카드 때문에 패널이 길어지면 하단 컨텍스트 바와 겹칠 수 있어(회귀 `m42_overlap_audit` 에서 `ctxBar × inspectPanel` 적발), 패널이 보이는 동안 아래 요소(도크·컨텍스트 바·알림) 위까지로 `max-height` 를 잡고 내부 스크롤로 넘겼다. 레이아웃 변화(컨텍스트 바/알림 늦은 등장)는 MutationObserver + rAF 디바운스로 다시 맞춘다. `m42_overlap_audit` **173상태 0건** 복귀.
- **카드 재삽입**: 정상 상태에서 카드가 제거된 뒤 **재오염**되면 `data-sig` 가 같아 카드가 다시 그려지지 않던 버그 수정(제거 시 서명 초기화 + 카드 부재 시 재렌더).

## 6. [P2 · GPT #557] `m653ExportBackup` 클립보드 Promise 정확 처리 (`m651_fixes.js`)
- `navigator.clipboard.writeText()` 반환 Promise 를 `.then/.catch` 로 처리 — 권한 거부(`reject`·`NotAllowedError`)·동기 예외(`throw`)·미응답(1.2s `timeout`)에서 **거짓 복사 성공 안내 금지**.
- 클립보드와 파일 다운로드의 **실제 결과를 각각** 기록(`M651.lastExport {clipboard, clipboardState, download, fileName}`)하고 안내를 분기: 둘 다 성공 / 복사만 / 파일만(`클립보드 복사 불가`) / 둘 다 실패(`⚠️ 백업을 복사·내보내지 못했어요`).

## 7. 검증 실측 (`tests/m654_restore_pin_qa.py`, S0~S5 ALL PASS — 배치 실행 S0+S1 / S2+S3 / S4+S5)
- **S0 정적**: `BUILD=M6.5.4`·`data-build-end` · 핀/가드/fail-closed/export 토큰 · README/ROADMAP/노트.
- **S1 핵심 재현(뮤즈 #556 직결)**: 오염 활성 버퍼(A) + 정상 이전본(B r42, counts `[26,1,1,1,7]`) → 이어하기(`m34EnterGame` 즉시 저장 포함) 직후 `autosaveBlocked 1`, 핀 키 `ha_m654_restore_candidate_<slotId>` 생성(state 41,638B · checksum·revision·savedAt 보존) →
  **30초 대기 + 자동저장 15회 이상 유도 → 차단 17회 · A/B 버퍼·인덱스·핀·최초 백업 바이트 동일** →
  **실제 reload** → 핀 후보 유지(`lastScan.pin.state: valid`, `pinned: preserved`) → 점검 패널 카드 → 확인 모달(①호텔명 ②슬롯ID ③백업 시각·일차·`B버퍼 r42 · 후보 고정됨` ④잔액 299,600원·객실 5칸·해금 1F~5F·가구 26/1/1/1/7 ⑤별도 백업+실패 시 복원 중단) → **[복원 실행]** →
  복원 성공 토스트 1건(에러 토스트 0) · `audit.corrupt:false` · counts `[26,1,1,1,7]` 정확 복원 · 칩 제거 · `ha_m653_pre_restore_<slotId>` 실생성(41,925B · checksum) · 핀 키 정리 · `lastRestore.fromPin:true` ·
  양쪽(A/B) 버퍼 재저장·재검증 통과 → 재로드 후에도 정상 → **체크인 0→32**(6명 · 3일차 · 잔액 304,135원 · 리뷰 33).
  - 스크린샷: `screenshots/m654_restore_pin_success.png`(확인 모달 → 점검 패널 → 복원 후 정상 영업).
- **S2 모달 표시 중 후보 변조/부재 · 핀 저장 실패**:
  - 핀 checksum 변조 후 `[복원 실행]` → `⚠️ 복원할 수 없어요 — 후보 검증에 실패했어요` · 오염 상태·counts 무변화 · `pre_restore` 미생성 · 모달 자동 닫힘 · API 재시도 `reverify_checksum_fail`.
  - 정상 버퍼까지 소진 후 재스캔 → `priorGood:null` · 핀 키 0 · 복원 버튼 없음 · `openRestoreConfirm()` 이 모달을 열지 않음 · 점검 모달 약속 문구 제거.
  - **핀 쓰기 차단(QuotaExceeded 모킹)**: `priorGood:null` · `pinError.reason:'pin_write_fail'` · 핀 키 0 · 카드 "복원 후보를 저장하지 못했어요 … 정상 저장본은 덮어쓰지 않고 보호 중" · 자동저장 반복에도 A/B·인덱스 바이트 동일 · `autosaveGuard.reason:'corrupt_buffer_protected'`.
- **S3 타 슬롯/변조 핀 차단**: 타 슬롯 정상본만 존재(활성 A 양 버퍼 오염) → `priorGood:null` · 핀 키 0 · 슬롯 B 버퍼 무변경 · 거절 사유 `audit_corrupt`; checksum 변조 `checksum_fail` · record.slotId 불일치 `slot_mismatch` · 미래 revision `revision_future` 모두 핀 키 미생성.
- **S4 immutable 최초 백업**: 오염 로드 → 자동저장 대기 → reload → 복원 전/후 `ha_m653_first_backup_<slotId>` 문자열·`firstBackupAt` 완전 불변.
- **S5 후속**: ① `[취소]` → 상태·후보 무변화, 재오픈 → 복원 성공 ② 재오염 → 새 핀 고정 → 다른 호텔 B 생성·저장·복귀 중에도 호텔 A 핀·버퍼 무변화, A 복귀 후 후보 유지 ③ `pre_restore` setItem throw 모킹 → `pre_restore_failed`·오염 유지·핀 보존·`lastPreRestoreFail`·기존 백업 불변 + UI 경로도 `"⚠️ 현재 상태를 백업하지 못해 복원을 멈췄어요"` · 모킹 해제 후 정상 복원·양쪽 버퍼 재검증·재로드 정상 ④ export: reject/throw/timeout 에서 거짓 성공 0(파일만 성공 안내), resolve → 복사+파일, 다운로드까지 실패 시 둘 다 실패 안내.
- **회귀 전수(실측 PASS)**: `tests/m653_slot_isolation_qa.py` · `m652_unique_uid_audit_qa.py` · `m651_floor_migration_qa.py` · `m65_integrity_qa.py` · `m64_topfloors_and_quests_qa.py` · `m633_idle_guest_qa.py` · `m632_inactive_floor_save_qa.py` · `m631_corridor_first_qa.py` · `m63_simple_ux_qa.py` · `m62_simplify_dopamine_qa.py` · `verify_m1.py`(18/18) · `m42_overlap_audit.py`(173상태 0건).

## 8. 배포 · 저장값 · 릴리스 (실측)
- 로컬 `index.html` **2,779,993 bytes** · md5 **`7115b9bd1295d4be596b33f89cbb84d1`** (`backup/m654_local_md5.txt` · `backup/m654_local_index.html`).
- 배포 전 저장값 백업 162키(`backup/m654pre_state_predeploy_*.json`) → `mini-app update e087ab6f-3c6d-45a4-9a25-108b85a9c105 --file /workspace/mini-apps/hotel-tycoon/index.html --seen p4IerbzxtRaSaJRCLhanBBdkFCasRM0wwkE94-UP-tl8` → `ok:true, code:updated` (19 files · 표시명 `나홀로 호텔 키우기` · **162 saved values kept** · 새 seen `p4IerbzxtRaSaJRCLhanBBRHxjRLmUUrNqCFeD5IsVDw`).
  - 앱 안내 경고 1건(`clipboard_blocked`: 앱 화면에는 `navigator.clipboard` 가 없어 복사 버튼이 동작하지 않음) → M6.5.4 export 는 이 경우 **거짓 성공 없이 파일 내보내기 결과와 '클립보드 복사 불가'를 정확히 안내**한다.
- `mini-app pull` → `backup/m654_pulled.html` md5 **`7115b9bd1295d4be596b33f89cbb84d1` = 로컬 md5** (일치).
- 저장값: 배포 전 162키 → 후 162키 · **누락 0 · 추가 0 · 삭제 0 · 크기 변화 0** (`backup/m654_state_compare.json`). 값 차이 31건은 전부 라이브 자동저장 슬롯(`ha_v4_slot_*` 30 + `ha_v1_map` 1)의 실시간 저장분(키·크기 동일).
- 릴리스 ZIP `hotel-architect-m654-runnable.zip` **3,808,187 bytes** · sha256 **`b922d639c157d739bd83c52093f291768a0ddf9dd316891ddf212ebb67f6751d`** · 20 files · 개인정보 0건(`@gmail`·전화번호·`user_saved_values`·이름 미포함).
- GitHub `kdmgogogo999-lab/hotel-architect` `main` 푸시 `a035143..5fed960` · feat 커밋 **`5fed960af19ac5d843b33cf8797705395acb6cad`**.
- Release **v6.5.4**: https://github.com/kdmgogogo999-lab/hotel-architect/releases/tag/v6.5.4 (release id `503275531` · target `5fed960af19ac5d843b33cf8797705395acb6cad`).
- 에셋 `hotel-architect-m654-runnable.zip` (asset id `968650418`, state `uploaded`): 재다운로드 **HTTP 200** · **3,808,187 bytes** · sha256 **`b922d639c157d739bd83c52093f291768a0ddf9dd316891ddf212ebb67f6751d`** (64자 · 로컬 ZIP과 일치 · `backup/m654_asset.txt`).
- 셋톡 방 직접 발송은 하지 않았다(메인인 내가 검수 요청 발송).

> M6.5.5 회귀 유지: BUILD=M6.5.5 에서도 `tests/m654_restore_pin_qa.py` ALL PASS (복원 커밋 read-back·롤백·모달 문구 정리 후에도 핀 고정·30초 자동저장 보호·복원 성공·체크인 재개 유지 확인).

> M6.5.6 회귀 유지: BUILD=M6.5.6 에서도 `tests/m654_restore_pin_qa.py` S0~S5 ALL PASS (타이틀 슬롯 버튼·새 호텔 시작 버튼 변경 후에도 핀 고정·자동저장 보호·복원 성공·체크인 재개 유지 확인).
