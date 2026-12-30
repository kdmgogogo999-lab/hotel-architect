# M6.3.2 — 상층 재접속 프런트 예약 영구 고착 P1 + P2 표기/라벨/층 정합

- 빌드: `BUILD=M6.3.2` (페이지 끝 `data-build-end="M6.3.2"`, `diag build M6.3.2`)
- 미니앱 id: `e087ab6f-3c6d-45a4-9a25-108b85a9c105` (`몽글몽글 호텔 아키텍트`) · 출력 `/workspace/mini-apps/hotel-tycoon/index.html`
- QA: `tests/m632_inactive_floor_save_qa.py` (S1~S7 ALL PASS) · 스크린샷:
  - `screenshots/m632_inactive_save_ok.png`
  - `screenshots/m632_labels_and_toast_fixed.png`
- 기준 입력: GPT Round 13(`#525`, 86.7, **P1 1건**) · 뮤즈 Round 13(`#524`, 90.6, P2 4건)

## 1. [P1 핵심] 상층(`2F`/`5F`) 보는 중 체크인 자동저장 → 재로드 시 `1F` 카운터 예약 영구 고착 수정 (GPT `#525`)

- **재현 증상**: `2F`/`5F` 화면에서 손님이 체크인 중일 때 저장 → 재로드하면 손님의 `frontUid`(체크인 좌석 연결)가 사라지고, `1F` 카운터(`i_2`)의 `reserved=['g_325']`만 남아 체크인 영구 고착(`0/8` 입실 · 대기 6팀 · 잔액 `-776원`).
- **원인 3가지**
  1. `snapshot()` 의 손님 필드 화이트리스트에 `frontUid` 가 없어 저장 시 체크인 좌석 연결이 유실.
  2. 로드 시 예약 정리(`m601RecoverOrphans`)가 활성 층 `G.instances` 만 돌며, 그마저도 `checkin + frontUid` 로 유지되는 카운터 예약을 `keep` 로 인정하지 않아 지워 버림(1F 로드 때는 그 덕에 우연히 풀리고, 상층 로드 때는 1F 카운터가 순회 대상 밖이라 고착).
  3. 비활성 층(0..4) 전체를 대조하는 주기 점검·진단이 없었음.
- **수정 (새 파트 `m2_parts/m632_fixes.js` · `build_m3.py` 에서 `m63` 뒤 주입)**
  - **snapshot/restore 손님 `frontUid` 완전 보존**: 최외곽 `snapshot` 래퍼가 손님 `frontUid`(+`floor`·`timerMax`)를 저장본에 실어 보낸다. `restoreSnap` 은 기존 필드 복사로 그대로 복원.
  - **`m632Salvage()` (구 세이브 복구)**: 로드 시 `state==='checkin'` 인데 `frontUid` 가 없으면, 그 손님을 예약 중인 카운터를 찾아 `frontUid` 를 연결(또는 빈 카운터에 채워 넣음). 기존 고착 세이브도 재접속만으로 살아난다.
  - **`m632Reconcile()` (전 층 유령 예약 자동 정리)**: 모든 층(0..4) 인스턴스의 `reserved[]` 를 손님 상태·연결 필드와 대조 —
    - 카운터(front/LOB01): `state==='checkin' && frontUid===inst.uid` 인 손님만 유지
    - 침대(bed): `roomUid===inst.uid && state∈{toRoom,inRoom}` 인 손님만 유지 (2인 파티 포함)
    - 서비스 좌석: `serviceUid===inst.uid && state∈{toService,waitServe,using,m51}` 인 손님만 유지
    - 그 밖의 예약 ID 는 유령으로 제거하고, 비었는데 `in_use` 인 가구는 `ready` 로 되돌린다. **유효한 진행 중 예약은 절대 건드리지 않으며 결제·되돌리기 중복 0.**
  - **호출 시점**: ① 최외곽 `restoreSnap` 직후(로드) ② `simulate` 1게임초마다(주기) ③ `saveState` 직전(저장본에 유령이 남지 않게).
  - **`m601RecoverOrphans` 카운터 예약 유지**: `keep` 조건에 `state==='checkin' && frontUid===it.uid` 를 추가해 로드 중 유효 체크인 예약이 지워지지 않게 했다.
  - **점검 패널 진단 + 원클릭 복구**: `m63Diagnose()` 에 `front_stall` 항목 — `🚪 프런트 예약 고착 — 카운터 예약 N개가 체크인을 막고 있어요`(유령이 침대·시설이면 `유령 예약 N개 (층…)`) + 버튼 `🧹 예약 정리`(`act: reservefix`). `m63Recover('reservefix')` 는 salvage → reconcile 실행 후 `🧹 고착된 예약 N개를 정리했어요 — 체크인 재개` 토스트.
- **검증 (S2)**: `1F`/`2F`/`5F` 각 화면에서 체크인 중 저장 → 스냅샷 손님 `frontUid` 보존 확인 → 재로드 → 보던 층 유지 · 유령 0 · 카운터 예약 유지(front removed 0) · 같은 손님이 체크인을 이어서 완료(카운터 해제 → 다음 손님 재사용) → 재로드 직후 `5F` 화면에서 **100회 유료 입실~퇴실 사이클**(1,001~1,020게임초): `paidCheckins 101 · stayEnds 100` · 유령 `reserved` 0 · `checkinBlocked 0` · **방 매출 = 입실 전환 합계(revNo/revMis/revMiss 0)** · **손님 paid = 요금 1회(feeMis 0)**.
- **S6**: 카운터에 사라진 손님 `g_999999` 유령 예약을 주입 → `diagnose()` 에 `front_stall`+"프런트 예약 고착" · 패널 버튼 `🧹 예약 정리(data-m63fix=reservefix||)` 클릭 → 유령 0 · 카운터 `ready` · 토스트 · `recover('reservefix')` 직접 호출도 동일.

## 2. [P2 일괄 마감] (뮤즈 `#524` + GPT `#525`)

- **첫 `[+ 방]` 도크/문구 가격 통일**: `m63SyncDock` 의 `[+ 방]` 보조문구가 중앙 복도 미설치(`needsCorridorFirst`)면 **`복도 먼저 · 1,515원`**, 복도 설치 후 **`400원~ · 2탭`**. 목표 칩(`🚪 중앙 복도 먼저 놓기 — [+ 방] 1,515원` → `🛏️ 첫 방 만들기 — [+ 방] 400원~`)과 일치. (S3)
- **레스토랑 완성 토스트 총액 4,860원 통일**:
  - `m63OpenFacilityConfirm` 토스트: `✅ 레스토랑 완성! 4,860원 (설치 4,500 + 인력 360)`
  - `m43ApplyPreset` 지연 토스트 및 `m46` 되돌리기 토스트: `🍽️ 레스토랑 세트 완성! · 4,860원 (설치 4,500 + 인력 360)` — 합류 인력(요리사 190 + 콩이 170)을 합산한 총액. 구 `4,500원` 완성 토스트 0. (S4)
- **`3F` 헬스장 슬롯 라벨 좌측 잘림 수정**: `m3_view.js` `pill()` 이 좌·우 안전 여백 3px 안으로 `px` 를 클램프(`raw0 -43.9 → x0 3.0`, 우측 `381.0`)하고 클램프 후 중심으로 텍스트를 그린다. `window.__HA_PILL_LOG_ON__` 시 라벨 로그(`__HA_PILL_LOG__`/`__HA_PILL_STATS__`)로 QA 가 검증. (S5a — 3F 헬스장 라벨 `✨ 헬스장 · 15,000원` raw0<3 → x0=3 ≥ 3 · clipped 0)
- **시설 목록 헤더 ↔ 층별 퀘스트 정합**:
  - `m40OpenFacilities` 헤더에 `m632FacilityStageNote()` — 3F 조기 해금으로 헬스장이 열려 있으면 `· ⛳ 3F 헬스장 열림`, 상층을 보는 중이면 `· 보는 중 3F` 를 붙여 `지금 2단계 · ⛳ 3F 헬스장 열림 · 보는 중 3F` 로 표기(헬스장 행은 잠금 해제, 스파는 4단계 잠금 유지와 정합).
  - `m62NextGoal` 의 1F 전용 `방 4 만들기` 분기는 **1F 를 볼 때만**. 상층을 보면 `m632FloorQuest()` — `🏢 3F 헬스장·방 2 — [+ 방]·[시설]` / `🏢 2F 방 2 — [+ 방]` / 청사진 완료 시 `🏢 3F 방 더 짓기 — [+ 방] 400원~`. 1F 로 돌아오면 `방 4 만들기 — [+ 방] 400원` 유지. (S5b/c)
- **테스트용 API**: `window.__HA_M632__` = `build, stats, lastLoad, reconcile, salvage, pause, ghostReport, floorQuest, facilityStageNote, instKind, keep, reservations, guestLinks`.

## 3. 검증 · 배포

- `python3 build_m3.py` → `BUILD=M6.3.2` (`data-build-end="M6.3.2"`).
- `python3 tests/m632_inactive_floor_save_qa.py` → **S1~S7 ALL PASS** (`data/m632_report.json`).
- 기존 회귀 전부 PASS: `m631_corridor_first_qa.py` · `m63_simple_ux_qa.py` · `m623`·`m622`·`m621`·`m62`·`m613`~`m59` · `verify_m1` 18/18 · `m42_overlap_audit` 173상태 0건 · `ui_smoke`.
- 미니앱 상태 보존 배포 + GitHub `main` push + Release `v6.3.2` (배포 기록은 아래 4절에).
- 4F 댄스·5F 스카이라운지는 `M6.4` 예정 라벨만 유지.

## 4. 배포 기록 (2026-12-29)

- **커밋**: `f3145c6` (feat, `main` push `85fce3f..f3145c6`) · 후속 문서 커밋은 이 노트의 이 절만 갱신.
- **미니앱 배포**: `mini-app update e087ab6f-3c6d-45a4-9a25-108b85a9c105 --file /workspace/mini-apps/hotel-tycoon/index.html` → `ok: updated` (page + 9 files, 151 saved values kept, stored bytes verified).
  - `mini-app pull` md5 일치: `c5bc532d2d75d9ca9749fed0baf55d8f` (2,485,830 bytes · `BUILD=M6.3.2` ×2 · `data-build-end="M6.3.2"`).
  - 배포 전 값 백업: `backup/m632_state_predeploy_values.json` (151키 · full dump 는 `too_large` 1,274 KB 라 `backup/m632_state_predeploy_keys.json` 에 keys+seen 보존) → 배포 후 `backup/m632_state_after_values.json`.
  - **저장값 보존: 151 → 151키, 누락 0 · 삭제 0 · 신규 0.** 26키는 배포가 아니라 **페이지가 살아서 저장 중**(`ha3d_lastSaved`·`ha_m40_off_*.lastSeenAt`·`ha_v4_index activeId` 등 타임스탬프/진행 변경)이라 내용이 달라짐 — `backup/m632_state_compare.json`. 배포 명령은 state 를 쓰지 않음.
- **GitHub Release**: `v6.3.2` — https://github.com/kdmgogogo999-lab/hotel-architect/releases/tag/v6.3.2
  - 자산 `hotel-architect-m632-runnable.zip` · 3,664,407 bytes · sha256 `dfe7312361c5142294e17385a519ce173f254b5a2139fcd1584d46787095ac43` (GitHub digest 일치 · HTTP 200 · 재다운로드 해시 일치)
  - 구성 10파일: `index.html` · `hotel_lobby_bgm_loop.mp3` · `m3_atlas_0..5.webp` · `m3_atlas_shadow.webp` · `m60_kong_atlas.webp` (개인정보·백업 파일 0)
- 증빙: `backup/m632_update_result.txt`, `backup/m632_pull_result.txt`, `backup/m632_release_final.json`, `backup/m632_release_notes.md`, `data/m632_report.json`.


> M6.5.1 회귀 유지: BUILD=M6.5.1 에서도 `tests/m632_inactive_floor_save_qa.py` ALL PASS (기능·표기·저장 호환 유지 확인).

> M6.5.2 회귀 유지: BUILD=M6.5.2 에서도 `tests/m632_inactive_floor_save_qa.py` ALL PASS (기능·표기·저장 호환 유지 확인).

> M6.5.4 회귀 유지: BUILD=M6.5.4 에서도 `tests/m632_inactive_floor_save_qa.py` ALL PASS (감사 결과 슬롯 종속 처리 후에도 상층 재접속 프런트 예약 정합 유지 확인).

> M6.5.5 회귀 유지: BUILD=M6.5.5 에서도 `tests/m632_inactive_floor_save_qa.py` ALL PASS (복원 커밋 read-back 보강 후에도 상층 재접속 예약 정리·저장 유지 확인).

> M6.5.6 기록: BUILD=M6.5.6 — 타이틀 UX 변경 라운드에서는 이 QA를 재실행하지 않았고, 이전 QA 스크립트의 빌드 토큰만 M6.5.6으로 동기화했다 (M6.5.6에서 재실행한 회귀: `tests/m654_restore_pin_qa.py`·`tests/m655_commit_failclosed_qa.py`·`tests/ui_smoke.py`·`tests/verify_m1.py`·`tests/m42_overlap_audit.py`).
