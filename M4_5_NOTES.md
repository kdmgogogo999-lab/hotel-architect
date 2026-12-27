# 몽글몽글 호텔 아키텍트 — M4.5 · 프런트 직원 데스크 자동 상주 · 레벨 99 확장/스탯 성장 · 로비 BGM (2026-12-26)

**미니앱**: `e087ab6f-3c6d-45a4-9a25-108b85a9c105` (몽글몽글 호텔 아키텍트)
**배포 파일**: `mini-apps/hotel-tycoon/index.html` (903,285 bytes · md5 `fa43bbdbeac7b6cd5e1f4a9b75ec621b`) + 아틀라스 7장(변경 없음) + **`hotel_lobby_bgm_loop.mp3` (신규 동봉, 451,532 bytes)**
**배포**: `mini-app update e087ab6f-… --file mini-apps/hotel-tycoon/index.html --seen p4IerbzxtRaSaJRCLhanBBSicTVfiiEMKhf7_-8-5Wqk` → `ok: updated` · **폴더 파일 8개 동봉** (`hotel_lobby_bgm_loop.mp3`, `m3_atlas_0~5`, `m3_atlas_shadow`) · **"Its 48 saved values are kept"** · 새 seen `p4IerbzxtRaSaJRCLhanBBbDA1EZDQUHhgTk4hnQS-t4` · `mini-app pull` md5 `fa43bbdb…` 로컬과 일치 · `data-build-end="M4.5"` 확인
- `clipboard_blocked` 경고 1건은 이전부터 있던 진단 모달 복사 버튼 건(이번 변경과 무관).
- **저장값 보존 확인**: 배포 직전 `mini-app state get` 백업(`tmp/m45_pre_values.json`, 48키 · total_chars 273,081 · seen `…EPA`) → 배포 직후 `mini-app state get` **48키 전부 바이트 동일**(same 48 · diff 0 · missing 0 · new 0 · total_chars 273,081 동일). 배포 시각 23:17, 사용자는 그 사이 활성 슬롯을 `f292290f…`(삭제) → **`8d43f987-329d-0f56`(2일차 2,320원)** 로 새로 시작한 상태.
**빌드**: `python3 hotel-architect-project/build_m3.py` (M1 백업 + M3 parts + … + m44_extras + **m45_extras.js 신규** + m3_meta 인라인 + BGM mp3 자동 복사)
**백업**: `backup/m4_4_index_before.html`(M4.4 배포본, 변경 없음) · `m4_5_build_m3.py` · `m4_5_m3_ui_extra.js` · `m4_5_m3_view.js` · `m4_5_m34_extras.js` · `m4_5_m38_extras.js` · `m4_5_m44_quick_cancel_qa.py`
**빌드 버전 표기**: `BUILD=M4.5` · `M4.5 · 3D ISO` · `M4.5 진단 정보` · `data-build-end="M4.5"` · `window.__HA_DIAG__.build` `M4.5` · view `debug().build` `M4.5`

---

## 1. 동명님 제보 3건 → M4.5

1. **"프런트직원이 왜 데스크에없고 문앞에있어"** — 스타터/저장값의 프런트 직원이 입구 앞(7,13)에 그대로 서 있었고, `findFrontDesk()`는 있으나 직원이 데스크로 가는 로직이 없었음.
2. **"레벨9에서 왜 경험치만먹고 랩업안되며 능력치는 왜안올라"** — `m34Level()`이 `clamp(…, 1, 9)`로 Lv.9 하드 상한, `m34AddXp()` 레벨업 시 `s.stats`를 올리는 코드가 없었음.
3. **"게임배경음악 하나 기깔라게 호텔 로비에서 나오는 음악 하나 깔아줘"** — 부티크 호텔 로비 보사노바/재즈 75초 루프(`assets/hotel_lobby_bgm_loop.mp3`, 48kbps 24kHz 모노 441KB)를 탑재.

## 2. 구현

### ① 프런트 직원 데스크 자동 상주 (`m2_parts/m45_extras.js` 신규)
- **데스크 방향 판정**: 베이크된 LOB01 스프라이트 4방향을 실측 확인 — 손님 쪽(모델 +z)은 rot 마다 -90°씩 회전: **rot0=+y(남) · rot1=-x(서) · rot2=-y(북) · rot3=+x(동)**. 직원석 = 손님 쪽의 반대편.
- **목표 좌표 우선순위**(`m45DeskCandidates` → `m45DeskPlan`): ① 데스크 바로 뒤(직원석) → ② 뒤가 벽/가구로 막혔을 때 손님 쪽 인접 칸(중앙 우선) → ③ 데스크 양 끝 칸. 로비 구역 안의 보행 가능 칸 우선(없으면 아무 보행 칸). `canWalk(null)` 통과 칸만.
- **자동 상주**(`updateJobsAndStaff` 래핑 → 매 틱 `m45UpdateReception`): 프런트(`role==='reception'`) 직원이 `jobId` 없이 idle 이면 목표 좌표로 `bfsPath` 길찾기 → `moveEntity` 로 2.7칸/s 이동, 도착하면 좌표 고정·`s.facing`(손님 방향) 설정. 체크인 응대 중에도 동일(프런트는 작업 큐가 없어 늘 idle).
- **시선**: `m3_view.js` `charState(id,x,y,dt,facing)` — 서 있는 동안(`sp ≤ 0.12`) 지정 `facing` 벡터를 화면 투영해 8방향 `dir`을 맞춤(걸을 땐 이동 방향). 데스크 앞(손님 방향)을 바라봄.
- **여러 프런트**: G.staff 순서대로 서로 다른 후보 칸 배정(첫 번째가 1순위). 다른 역할로 전직/해고되면 `m45Desk`/`facing` 자동 정리.
- **손님 체크인 칸**: `guestGoFront` 래핑 — 프런트가 서 있는 칸은 피해서 체크인 대기(피할 칸이 없으면 기존 그대로).
- **스타터 스폰**: `newGoshiwonGame` 의 프런트만 (8,12)(스타터 LOB01(8,11) 앞 인접 칸 — 뒤 (8,10),(9,10)은 벽)로 스폰. 청소·인부는 기존 (7,13) 그대로.
- **기존 저장값**: 활성 호텔을 불러오면 첫 틱부터 idle 프런트가 데스크로 걸어가 자리 잡음(별도 마이그레이션 없음).

### ② 레벨 상한 9 → 99 · 레벨업 스탯 성장 (`m2_parts/m34_extras.js`, `m38_extras.js`)
- `m34Level(s) = clamp(1 + floor(xp/40), 1, 99)` (`M34_MAX_LEVEL=99`, `M34_XP_PER_LEVEL=40` 유지 — 기존 저장값·FA 후보★ 밸런스 호환).
- **레벨 1 오를 때마다 주력 스탯(`M34_ROLE_PRIMARY[role]`) +2, 나머지 4개 스탯 +1** (1~100 clamp) — `m34ApplyLevelStats(s, fromLv, toLv)`.
- `s.appliedLv`(적용 완료 레벨)로 **1회 소급**: `m34EnsureStaff` → `m34SyncLevelStats`. old 저장값(appliedLv 없음)은 기준 1로 보고 `curLv - 1` 레벨분만 1회 상승 후 `appliedLv = curLv`. 이후 재로드 시 중복 증가 0.
- `m34AddXp`: xp 가산 → `m34SyncLevelStats` → 토스트 `⬆️ {직원} Lv.N 달성! 스탯 ↑ · 작업 속도가 빨라졌어요` (99레벨은 `Lv.99 MAX`).
- **FA 스카우트 후보**(별★ 스탯에 이미 반영된 xp)는 `s.appliedLv = m34Level(s)` 로 기록해 이중 가산 방지. **지점 이적 clone**에 `appliedLv` 포함. `snapshot()/restoreSnap()` staff에 `appliedLv` 저장(없으면 0=미적용 → 다음 ensure에서 소급).
- 직원 카드: 만렙(99)만 `· 경험치 MAX`, 그 외 `Lv.N · 경험치 xpIn/40`. FA 가치식 `(lv-1)*70` 은 lv 99까지 유한(폭주·NaN 없음, Lv.99 만렙 직원 대략 1만원 미만).
- `__HA_M34__` 에 `maxLevel / xpPerLevel / syncLevelStats / applyLevelStats / addXp` 노출.

### ③ 호텔 로비 BGM (`m45_extras.js` + body 마크업 + mp3 동봉)
- `<audio id="haBgm" src="hotel_lobby_bgm_loop.mp3" loop preload="auto"></audio>` (컨트롤 없음, 화면에 안 보임). 볼륨 **0.32**, `loop=true`. `mini-app update` 가 폴더 파일로 동봉(상대경로 — 아틀라스 webp와 동일 방식).
- **첫 사용자 제스처**(`pointerdown`/`touchstart`/`click`, once)에 `play().catch(()=>{})`. 이미 음소거면 재생 안 함.
- **소리 버튼 연동**: `#muteBtn` 클릭(AudioFX.toggle) 뒤 `syncMute` → 음소거 ON = BGM pause, OFF = 재생. `visibilitychange` hidden = pause, visible = 음소거 아니면 재개.
- `__HA_M45__.bgm()` 로 `{exists, loop, paused, volume, muted, started, src, readyState}` 조회.

## 3. 검증 결과 (WebGL 완전 차단 헤드리스 Chromium)

| 검증 | 결과 |
|---|---|
| `tests/m45_front_desk_qa.py` (**신규**) | **ALL PASS** — A1~A6 + B(실제 저장값 45키) |
| `tests/verify_m1.py` (무수정) | **18/18 passed** |
| `tests/ui_smoke.py` (무수정) | **예외 0** |
| `tests/m37_stress.py` (무수정) | **ALL PASS** (무수입 1,000회 diff 0 · capexDelta 100,000 == refundDelta 100,000) |
| `tests/m42_overlap_audit.py` (무수정) | **173상태 · 이슈 0 · 오류 0** |
| `tests/m43_install_ux_qa.py` (무수정) | **ALL PASS** (B 12상태 0건 · C 39키 보존) |
| `tests/m44_quick_cancel_qa.py` (버전 단언만 M4.4 이상 유연화 · 백업 `m4_5_m44_quick_cancel_qa.py`) | **ALL PASS** |

### `m45_front_desk_qa.py` 핵심 수치 (`data/m45_front_desk_report.json`)
- **A1**: `mode=3d-iso` · `build=M4.5` · `diagErrors=0` · `data-build-end="M4.5"` · `haBgm` 존재·`loop` attr+prop·controls 없음·vol 0.32.
- **A2 새 고시원 스타터**: LOB01(8,11) rot0 → 후보 `[[8,12],[9,12],[7,11]]`(뒤 (8,10),(9,10)은 벽) · 프런트 `s_11` 이 **(8,12)** 에 스폰/상주(`atDesk=true`) · 입구 앞 (7,13)/(7,14) 아님 · 청소·인부는 (7,13) 그대로.
- **A3 이동**: 프런트를 (7,13)으로 옮겨도 420ms 뒤 (8,13)→(8,12) 이동 중(dir 3) → 도착 후 **(8,12) · facing [0,1] · 보기 dir 0(손님 방향)**.
- **A4 데스크 뒤가 열린 배치**:
  - rot0 데스크 (8,12) → 후보 `[[8,11],[9,11],[8,13],[7,12]]` → 프런트 **뒤 칸 (8,11)** 도착 · facing [0,1] · dir 0 → `screenshots/m45_front_desk_behind.png`.
  - rot1 데스크 (6,11) → 손님 쪽 [-1,0](서)의 반대(동) → 후보 `[[7,11],[7,12],[6,13]]` → 프런트 **(7,11)** 도착 · facing [-1,0].
- **A5 레벨**: `maxLevel 99` · xp320→Lv.9, **xp360→Lv.10** · Lv.1 기준 1회 소급(9레벨: 주력 50→68(+18), 나머지 20→29(+9)) · 재호출 gain 0(중복 0) · Lv.10→11 `addXp(40)`: 주력 50→52, 나머지 30→31 · 토스트 `⬆️ 프런트 Lv.11 달성! 스탯 ↑ …` · xp 3960 → Lv.99 상한.
- **A6 BGM**: 터치 후 `paused=false` · 음소거 클릭 → `muted=true, paused=true` · 해제 → `paused=false` · hidden → pause · visible → 재생. 콘솔·페이지 오류 0.
- **B 동명님 실제 저장값**(45키 스냅샷, 활성 `f292290f…` 4일차 — 프런트 2명): 부팅 만에 `s_11` **Lv.9→Lv.20**, kind 57→**95**(+2×19), cook 22→41·clean 27→46·repair 16→35·manage 37→56(+19) · `s_12` Lv.8 clean 65→79·나머지 +7 · `appliedLv` 기록 · 두 프런트 **`s_11`(8,12) · `s_115`(9,12)** 모두 데스크 상주·facing [0,1]·dir 0 · 저장값 44/45 바이트 동일 + `ha_m40_off_f292290f…` 앱 정상 재저장(`changed 0`, 45키) · **재로드 후 스탯 중복 증가 0** · `screenshots/m45_front_desk.png`.
- **현재 활성 슬롯(`8d43f987…`, 2일차) 추가 확인**(프로브): 프런트 `s_11` (7,13)→**(8,12)** 상주·facing [0,1], 세 직원 모두 Lv.1(xp 12/18/0)이라 소급 변화 없음, BGM 재생, 오류 0.

## 4. 스크린샷 (직접 눈 확인 완료)
- `screenshots/m45_front_desk.png` — 384×824, **동명님 실제 저장값**(4일차 · 로비 1) : 프런트 직원 2명이 데스크 앞 인접 칸 (8,12)/(9,12)에 서서 손님 방향(+y)을 보고 있음.
- `screenshots/m45_front_desk_behind.png` — 새 고시원 로비에서 데스크를 가운데로 옮긴 배치: 프런트가 **데스크 뒤 칸 (8,11)** 에 서서 카운터 너머로 손님 방향을 응대(카운터가 하반신을 가림).

## 5. 파일 변경
- **신규**: `m2_parts/m45_extras.js`, `assets/hotel_lobby_bgm.mp3`·`hotel_lobby_bgm_loop.mp3`(제공분), `mini-apps/hotel-tycoon/hotel_lobby_bgm_loop.mp3`(빌드가 복사), `tests/m45_front_desk_qa.py`, `data/m45_user_saved_values.json`(45키 스냅샷), `data/m45_front_desk_report.json`, `screenshots/m45_front_desk.png`, `screenshots/m45_front_desk_behind.png`, `M4_5_NOTES.md`
- **수정**: `m2_parts/m34_extras.js`(레벨 99·스탯 성장·appliedLv·카드 UI·API 노출), `m2_parts/m38_extras.js`(스카우트 appliedLv·이적 clone), `m2_parts/m3_view.js`(facing 시선·build M4.5), `m2_parts/m3_ui_extra.js`(build M4.5), `build_m3.py`(버전 M4.5·m45 주입·`<audio id="haBgm">`·snapshot/restore `appliedLv`·newGoshiwonGame 프런트 스폰 (8,12)·BGM mp3 복사), `tests/m44_quick_cancel_qa.py`(버전 단언만 유연화)
- **백업**: `backup/m4_5_*`

## 6. 정직하게 남기는 확인 범위
- **확인함**: 헤드리스(WebGL 차단) 384×824 에서 새 스타터·이동·rot0/rot1 뒤 칸·실제 저장값 45키·BGM 제스처/음소거/백그라운드, 레벨/스탯 단위 검증, 기존 감사 173상태·m43/m44 전 항목, 배포 후 48키 바이트 동일.
- **실기기 재확인 필요**: ① 안드로이드 WebView 에서 `hotel_lobby_bgm_loop.mp3`(폴더 동봉 상대경로)가 실제로 들리는지·첫 터치에 소리가 나는지(아틀라스 webp 와 같은 방식이지만 오디오는 실기기 미확인), ② 실기기 스피커에서 볼륨 0.32 체감, ③ 두 손가락 확대/드래그와 무관하게 데스크 상주가 유지되는지.
- **알려진 단순화**:
  - 스타터·동명님 로비 레이아웃은 데스크 뒤(북쪽 y=10)가 **벽**이라 진짜 '데스크 뒤' 칸이 없음 → fallback 대로 **손님 쪽 중앙 인접 칸 (8,12)/(9,12)** 에 섬(문 앞 (7,13) 아님). 뒤가 열린 배치에서는 뒤 칸(rot0 (8,11) / rot1 (7,11))에 정확히 섬 — A4·`m45_front_desk_behind.png`.
  - 2명 이상 프런트는 G.staff 순서대로 후보 칸을 하나씩 차지(후보 칸이 모자라면 남는 프런트는 자리 없음).
  - 로비 구역이 invalid 면 `findFrontDesk()` 가 null → 상주 안 함(기존 게임 규칙 그대로).
  - `m34` 레벨·스탯은 UI 블록(`!HEADLESS`) 안이라 headless `verify_m1` 에는 영향 없음. `buildStarter`(sample newGame) 직원 스폰 좌표는 바꾸지 않았다.
  - `m31~m36` 구 테스트는 이번에도 갱신하지 않았다. `memory/topics/hotel-architect/TOPIC.md` 는 읽기 전용이라 갱신하지 않았다.
