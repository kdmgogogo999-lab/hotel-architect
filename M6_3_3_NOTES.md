# M6.3.3 — 재접속 이동 손님 idle 정지 P1 + 다층 방치수익 전 층 집계 P2 + 뮤즈 P2 마감

- 빌드: `BUILD=M6.3.3` (페이지 끝 `data-build-end="M6.3.3"`, `diag build M6.3.3`)
- 미니앱 id: `e087ab6f-3c6d-45a4-9a25-108b85a9c105` (`몽글몽글 호텔 아키텍트`) · 출력 `/workspace/mini-apps/hotel-tycoon/index.html`
- QA: `tests/m633_idle_guest_qa.py` (S0 static + S1~S5 ALL PASS) · 스크린샷: `screenshots/m633_idle_recovery_and_offline.png`
- 기준 입력: GPT Round 14(`#528`, 89.7, **P1 1건**) · 뮤즈 Round 14(`#527`, 91.1, P2 2건 · 90→100 체크리스트)

## 1. [P1 핵심 — GPT #528] 재접속 직후 이동 중이던 유료 손님 `idle` 정지 해소 (`m2_parts/m633_fixes.js` 신규, `build_m3.py`에서 `m632` 뒤 최외곽 주입)

- **증상**: 저장 시점에 이동 중(`toRoom`/`toService`/`toFront`)이던 유료 손님이 재로드 직후 `idle` 로 멈춰 12게임일 동안 수용량을 점유(복제 테스트 재현). base restore 가 이동 상태를 `'resume'` 로 바꾸면 `resume` 분기가 좌석·객실 예약을 풀고 그냥 퇴장시켰고, 구 세이브의 `idle`/미지 상태 손님은 어떤 분기도 처리하지 않았다. 또 `isGuest`(손님 유형 플래그)가 스냅샷에 없어 복원된 손님이 일부 분기에서 직원으로 판정됐다.
- **수정 ①: 스냅샷 필드 완전 보존 (`snapshot` 최외곽 래퍼)** — `isGuest`(신규) · `floor` · `frontUid` · `timerMax` · `m34WaitZone` · `m61Wait` · `backPath` · `dest`(경로 마지막 목표 노드) 를 저장본에 실어 보낸다. base 화이트리스트에 이미 있던 `kindId/state/paid/roomUid/serviceUid/stayZoneId/zoneId/hadRoom/svcPaid` 등은 그대로.
- **수정 ②: 로드 직후 정상 재개 (`restoreSnap` 최외곽 래퍼 → `m633AfterRestore`)** — 저장본의 **원래 상태**를 근거로:
  - `toRoom` → 결제된 객실(침대 실존·사용 가능·구역 valid)이 살아 있으면 침대 예약 재확보 + `m61FindPathToInst` 로 경로 재계산(층간 이동 포함) → `state='toRoom'` → `inRoom` → `stayEnd` 체크아웃까지 정상 진행.
  - `toService` → 시설이 살아 있으면 좌석 예약 재확보 + 경로 재계산 → `toService`(식당은 m51AdoptGuests 편입). 불가하면 `finishServiceUse` + 안전 퇴장.
  - `toFront` → `guestGoFront` 재출발. `toExit` → base `resume` 분기가 정상 퇴장.
  - 이어갈 수 없으면(객실/시설 삭제·경로 차단) 유령 예약 0 · 중복 결제 0 으로 **안전 퇴장** + `⚠️ 이어갈 수 없던 손님 N명을 안전하게 정산하고 내보냈어요 (중복 결제 0)` 토스트.
- **수정 ③: 구 세이브 자동 복구** — 저장본에 이미 `idle`/`stuck`/`resume`/미지 상태로 망가진 손님도 로드 직후 같은 규칙으로 재개 또는 안전 퇴장. 유형 필드(`kind`/`isGuest`)가 유실된 구 세이브 손님은 **`m633GuestKind`** 로 유형을 복구하고 `isGuest=true` 를 되돌린다. (미지 `kindId` 유령 손님은 기존 M6.1.3–M6.1.2 규칙대로 복원에서 제외 — m613 S3 유지.)
- **수정 ④: 시뮬 주기(0.5게임초) `idle`/이동정지 감시 (`m633GuardTick`)** — 상태·좌표·경로·타이머·`m51.phase` 가 전혀 변하지 않으면:
  - `idle`/`stuck`/`resume`/미지 상태 → 0.8게임초, 이동 상태 정지(`toRoom` 등) → 3게임초, 엘리베이터·계단 대기 → 20게임초(수직 대기 45게임초), 그 밖의 정지도 최대 20게임초 안에 `m633RecoverGuest` (결제 객실 재개 → 서비스 재개 → 미결제 손님 프런트 재출발 → `m633SafeExit`).
  - `m633SafeExit`: `releaseSeat` 로 침대·시설 예약 반납(빈 설비는 `ready`) → `startExit`(경로 없으면 timer 0.2) → 정산 안내 토스트. `m633ReleaseHolds`. 타이머 `NaN` 고착은 기본값으로 교정.
  - `m632Keep`(침대/시설)도 `state==='resume'` + `roomUid`/`serviceUid` 를 유효 예약으로 인정해, 재로드 직후 m632 유령 정리가 정상 이동 예약을 지우지 않게 했다.
- **검증 (S1/S2/S3)**:
  - S1: `toRoom` 유료 손님 저장→재로드(1F/2F/5F 화면) 각각 — 로드 직후 `idle/stuck/resume` 0 · 같은 손님 `toRoom` 재개(경로 14칸) → `inRoom` → `toExit` → 퇴장, `paid` 변화 0 · `checkinsDelta 0` · `revRoomDelta 0` · 유령 0 · 손님 목록 비움(수용량 누수 0), `maxStale 0.05`. `toService`(1F 헬스장, 2F 화면 저장) — 재개 → `using` → 헬스장 요금 **1회만** 결제(`gymDelta 1`, `paidChanges 1`, +17원) → 퇴장.
  - S2: `idle` 주입 구 세이브 (a) 객실 유지 → toRoom 재개→inRoom→체크아웃 (b) `kindId` 불량 → 유형 복구(민지/토끼, kindId 0) 후 정상 재개 (c) 객실 삭제 → 로드 직후 안전 퇴장+토스트+예약 해제.
  - S3: (a) 목표 침대 삭제 저장본 → 로드 즉시 안전 퇴장 (b) 이동 중 4칸을 벽으로 차단 → 35틱(1.75게임초) 안에 `toExit→gone`, 정지 1.15게임초 최대, 중복 결제 0 · 유령 0 · 예약 반환.

## 2. [P2 — GPT #528] 다층 호텔 방치수익 **전 층(0..4) 합산** (`m2_parts/m40_extras.js` `m40OfflineRooms`)

- 기존: `G.zones`(현재 컨텍스트 = 보는 층)만 순회 → 5F 보는 중이면 5F 객실만 집계.
- 수정: `__HA_M61__.__M.floors` 의 **해금된 전 층(1F~5F)** valid 객실을 합산(층별 `roomRate` = 뷰 프리미엄 포함). M61 미준비 시 기존 `G.zones` fallback.
- 검증 (S4): 1F 4실 + 2F 2실 + 5F 1실 = 7실 → `offlineHourly()` 1F/2F/5F 화면 모두 **6,300원** 동일 · `offlineCalc(2h)` 12,600원/7실 동일 · 구 동작(1F 단독 3,600원/4실)보다 큼 · 8시간 캡(50,400원) 동일.

## 3. [P2 — 뮤즈 #527] 가벼운 마감

- **3F 우측 상단 노란 라벨 가림 해소**: `m3_view.js` `pill()` 이 `__HA_M633__.pillRightLimit(y, hh, W)` 로 세로 구간이 겹치는 우측 툴바(`.side-tools`)·층 레일(`#m61FloorRail`) 왼쪽 안전 여백(3px)까지 우측 한계를 당겨 클램프. S5: 3F `✨ 방 2 · 400원` raw0 345.6 → x0 262.3 / x1 333 (툴바 left 336, 겹침 0 · 모든 알약 겹침 0 · 잘림 0).
- **평점 정체 시설등급 안내 다음 행동**: `m63` `m63RatingInfo()` 시설등급 tip 을 `청결·가구·시설 추가 — 침대 업그레이드(★) · 넓은 객실(4×4) · 편의 가구` 로 보강 → 정체 토스트가 `⭐ 3.0★ 정체 — 약점 시설등급 20점 · 청결·가구·시설 추가` 로 표시. S5 검증.
- **테스트용 API**: `window.__HA_M633__` = `build, stats, resetStats, lastLoad, pause, guard, recoverGuest, resumeToRoom, resumeService, safeExit, roomAlive, pillRightLimit, idleReport`.

## 4. 검증 · 배포

- `python3 build_m3.py` → `BUILD=M6.3.3` (`data-build-end="M6.3.3"`).
- `python3 tests/m633_idle_guest_qa.py` → **S0 static + S1~S5 ALL PASS** (`data/m633_report.json`).
- 기존 회귀 전부 PASS 예정: `m632`·`m631`·`m63`·`m623`·`m622`·`m621`·`m62`·`m613`~`m59`·`verify_m1` 18/18 · `m42_overlap_audit` 173상태 0건 · `ui_smoke`.
- 미니앱 상태 보존 배포 + GitHub `main` push + Release `v6.3.3` (배포 기록은 아래 5절에).
- 4F 댄스·5F 스카이라운지는 `M6.4` 예정 라벨만 유지.

## 4-1. 부수 마감 — 관리인 안내 말풍선 화면 밖 배치 0 (`m46_extras.js` · `m40_extras.js`)
- `m42_overlap_audit` 높이 스윕(`sweep_easy_*`)에서 `#m46FoldBtn`/`#m46SkipBtn` 이 화면 밖으로 나오는 `hit_offscreen` 이 **M6.3.2 빌드에서도 동일 재현**(기존 플레이키)되어 근본 보완: 쉬운/자유 모드 전환 시 `__HA_M46__.refresh()` 즉시 호출 · 말풍선 내용 높이가 바뀌면 `ResizeObserver` 로 레이아웃 직후 재배치 · 표시 후 다음 rAF 1회 재배치 · 화면 밖이면 `setTimeout(0)` 1회 재배치.
- 결과: `m42_overlap_audit` **173상태 0건** 연속 2회 확인. 회귀 `m63`·`m632`·`m602`·`m601` 재실행 PASS.

## 5. 배포 기록 (2026-12-29)

- 커밋: `a8bb874` (feat: M6.3.3 … QA ALL PASS) · docs 커밋 별도 · `origin/main` 푸시 완료.
- 미니앱 배포: `mini-app update e087ab6f-3c6d-45a4-9a25-108b85a9c105 --file /workspace/mini-apps/hotel-tycoon/index.html --seen …` → `ok: updated` (9 files, 저장값 154개 유지) · `mini-app pull` md5 **fcfc2fc537e33546e36eebda9f6ac297** = 로컬 md5 일치 (`backup/m633_pulled_index.html`).
- 저장값 보존: 배포 전 154키 백업 → 배포 후 154키 · **누락 0 · 삭제 0 · 신규 0** (변경 27키는 사용자 플레이 중 자동저장 진화분만 — `backup/m633_state_compare.json`).
- GitHub Release **v6.3.3**: `hotel-architect-m633-runnable.zip` **3,671,740 bytes** (3.50 MiB / 3.67 MB) · HTTP 200 · sha256 **072ac2a024585f895066a906aa60163e7b50be30350ff31600eb193c24aa716f** (64자, 재다운로드 해시 일치 · digest 필드 일치) · 구성 10파일(index.html + bgm + 아틀라스 8장, 백업/개인정보 0).

---
> M6.4.0 회귀 유지: BUILD=M6.4.0 에서도 `tests/m633_idle_guest_qa.py` S0~S5 ALL PASS (toExit 3회 실패 강제 안전 제거 추가, recoveries≤4·잔존 0·중복 결제 0).

> M6.5.0 회귀 유지: BUILD=M6.5.0 에서도 `tests/m633_idle_guest_qa.py` S0~S5 ALL PASS (m51 walk stall guard 추가, 재로드 정지 0·결제 중복 0).

> M6.5.1 회귀 유지: BUILD=M6.5.1 에서도 `tests/m633_idle_guest_qa.py` ALL PASS (기능·표기·저장 호환 유지 확인).

> M6.5.2 회귀 유지: BUILD=M6.5.2 에서도 `tests/m633_idle_guest_qa.py` ALL PASS (기능·표기·저장 호환 유지 확인).

> M6.5.3 회귀 유지: BUILD=M6.5.3 에서도 `tests/m633_idle_guest_qa.py` ALL PASS (기능·표기·저장 호환 유지 확인).

> M6.5.4 회귀 유지: BUILD=M6.5.4 에서도 `tests/m633_idle_guest_qa.py` ALL PASS (자동저장 보호 이후에도 재접속 idle 정지·전 층 방치수익 유지 확인).

> M6.5.5 회귀 유지: BUILD=M6.5.5 에서도 `tests/m633_idle_guest_qa.py` ALL PASS (복원 커밋 read-back 보강 후에도 재접속 이동 손님·방치수익 집계 유지 확인).

> M6.5.6 기록: BUILD=M6.5.6 — 타이틀 UX 변경 라운드에서는 이 QA를 재실행하지 않았고, 이전 QA 스크립트의 빌드 토큰만 M6.5.6으로 동기화했다 (M6.5.6에서 재실행한 회귀: `tests/m654_restore_pin_qa.py`·`tests/m655_commit_failclosed_qa.py`·`tests/ui_smoke.py`·`tests/verify_m1.py`·`tests/m42_overlap_audit.py`).
