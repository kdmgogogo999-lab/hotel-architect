# M6.6.5 — 「나홀로 호텔 키우기」 300게임일 무치트 건강검진 감사 P1 2건 + P2 1건

- 빌드: `BUILD=M6.6.5` · `data-build-end="M6.6.5"` · 미니앱 `e087ab6f-3c6d-45a4-9a25-108b85a9c105` · Release `v6.6.5`
- 소스: `m2_parts/m665_fixes.js`(신규) · `m2_parts/m64_quests_and_topfloors.js` · `m2_parts/m62_simplify_dopamine.js` · `build_m3.py`(m665 주입 · BUILD=M6.6.5)
- 검증: `tests/m665_audit_p1_qa.py` S0~S3 ALL PASS (`data/m665_report.json`) · 클린 스캔 `data/m665_store_clean_scan.json` (hits 0) · 회귀 `tests/m664_preview_gallery_qa.py`·`tests/verify_m1.py`(18/18)·`tests/m42_overlap_audit.py`(173상태 0건)

## 1) [P1-1] 목표 5단계 「도시의 랜드마크」 간단 모드 도달 불가 해결 (`m2_parts/m665_fixes.js`)
- 감사(data/m664_300day_audit.md): `goalProgress(4)` 가 `ZONE_ORDER` 7종(room·lobby·restaurant·bar·spa·gym·**backoffice**)을 요구했지만 간단 모드 [시설] 목록(`m40OpenFacilities`: restaurant·bar·spa·gym·dancehall·skylounge)에 백오피스가 없어 평생 **6/7** 에 막힘.
- 수정: 목표 5단계 '전 시설 운영' 기준을 **실제 플레이로 지을 수 있는 8종**(room·lobby·restaurant·bar·spa·gym·dancehall·skylounge)으로 교정. 간단 모드 [시설] 6종 + 기본 객실·로비로 8/8 달성 가능하고, 직접 꾸미기 모드에서도 같은 8종을 모두 지을 수 있다(백오피스 제거 — 더 작고 회귀 위험 낮은 방식).
- `zoneOperated` 상당 판정: 시설 valid + 실제 이용(restaurantServed·barServed·spaUsed·gymUsed·dancehallUsed·skyloungeUsed > 0). `GOAL_COPY[4].cond` 문구도 '전 시설 운영'으로 동기화.
- 검증(S1): 감사 런 B(M6.6.4 실제 300게임일 무치트 플레이 세이브)를 M6.6.5 로 이어 열어 '전 시설 운영 8/8'(기존 ZONE_ORDER 기준 6/7 막힘 재현) 확인 → 같은 세이브로 정상 정책(__AUDIT__) 시간 진행 → **day 301~306 에 목표 5단계 「도시의 랜드마크」 달성**(`goals.completed=5`, `goalsAchieved` stage 5 기록 · goalChip '🏆 모든 목표 달성 — 새 도시가 기다려요!'). 간단 모드 [시설] UI 6종 모두 '짓기' 버튼 활성 확인.

## 2) [P1-2] 퀘스트 오픈 전 시설 선건설 시 무료 직원 보상 스킵 방지 (`m2_parts/m64_quests_and_topfloors.js`)
- 원인: `m64QuestTick` 이 `locked && 이미 시설 있음 → legacyDone·skippedAll` 로 처리해, 4F·5F 를 먼저 열고 댄스홀·스카이라운지를 먼저 지르면 DJ·라운지 매니저 무료 합류 보상이 통째로 사라졌음(감사 런 A·B 에서 재현).
- 수정: `G.m64.legacySave` 를 세이브에 영구 기록하고, **퀘스트 엔진이 한 번도 상태를 남기지 않은 세이브(구 세이브)에서 이미 시설이 있을 때만** legacyDone·skippedAll 처리. 신규 게임(M6.6.4+)은 시설을 먼저 지었어도 퀘스트 도달 시 `state='built'·prebuilt=true` 로 전환하고 `grantRewards64` 로 무료 직원 1회 지급(원장 `S.ledger` + 역할 중복 검사로 중복 차단). 보상 지급 시 `🎁 {rewardTxt}` 토스트.
- 검증(S2): 4F 댄스홀·5F 스카이라운지를 퀘스트 도달 전 선건설 → 체인(레스토랑→바→헬스장) 완주 → gym 손님 응대 직후 DJ 호스트 1명(q_dancehall·prebuilt·ledger roles['dj']), 댄스홀 응대 후 라운지 매니저 1명(q_skylounge·prebuilt·ledger roles['loungemgr']·+300원) 지급 확인(`legacySkip=0`, `prebuiltRewards=2`). 저장→reload→5회 tick 후에도 DJ 1·라운지 매니저 1·원장 유지·재지급 0. 구 세이브(레스토랑 기보유·m64 상태 없음)는 기존처럼 **보상 없이 legacyDone·skippedAll**(`legacySave=true`).

## 3) [P2] 5F 완공 후 goalChip 안내 개선 (`m2_parts/m665_fixes.js` + `m2_parts/m62_simplify_dopamine.js`)
- `m62NextGoal` 꼬리에서 `m665GoalChipHint()` 호출 → 남은 실제 목표 조건을 짧은 결론형 한 줄로 표시:
  - 5단계: `⭐ 평판 4.5★까지 — 지금 4.4★` · `🏙️ 전 시설 6/8 — ♨️ 스파 짓기` · `🧳 누적 투숙객 120/300명` · `🎭 고유 손님 12/20종`
  - 4단계: `♨️ 스파 짓기 — ✨ 새 시설` / `♨️ 스파 첫 손님 맞이하기` · `🏋️ 헬스장 ...` · `⭐ 평판 4.0★까지 — 지금 3.8★` · `🔄 재방문 손님 3/10명`
  - 5단계 달성 후: `🏆 모든 목표 달성 — 새 도시가 기다려요!`
- 검증(S3): 5F 완공·목표 4/5 세이브에서 goalChip 이 `⭐ 평판 4.5★까지 — 지금 4.4★`(리뷰 모으기 고정 문구 제거), 스파 미보유/미이용·누적 투숙객·고유 손님·전 시설 7/8(댄스홀) 분기 모두 실제 남은 조건을 가리킴.

## 공개 API `window.__HA_M665__`
`build` · `zoneReq` · `facilities` · `operated(type)` · `validCount(type)` · `hint()` · `goalProgress(i)` · `stats()` · `resetStats()` · `lastHint()`

## 배포 · 릴리스 기록 (2026-12-31)
- 미니앱 `e087ab6f-3c6d-45a4-9a25-108b85a9c105` **BUILD=M6.6.5** 배포 — 페이지 + **22파일**(preview/p1_play.jpg·p2_sky.jpg 포함). `mini-app pull` md5 `2f42a06b50b4ed904416c471e32ab625` = 로컬 `mini-apps/hotel-tycoon/index.html`(3,087,759B) 일치 · `data-build-end="M6.6.5"`.
- 저장값: 전 170키 → 후 **170/170키 보존**(누락 0·추가 0·값 차이 0 — `tmp/m665/deploy/` 백업/대조).
- GitHub main **`1301e60`** 푸시 · tag `v6.6.5` 푸시 · Release **v6.6.5** https://github.com/kdmgogogo999-lab/hotel-architect/releases/tag/v6.6.5 — asset `hotel-architect-m665-runnable.zip` · 4,148,212B · 23파일 · sha256 `e082cea1f4b7ad7218c5f2e50f08ef722685a1b92fa66e4c6a8865676f3cbf32` · asset id `975342281` · **재다운로드 HTTP 200 · sha256 일치 확인**.
- 검증: `tests/m665_audit_p1_qa.py` **S0~S3 ALL PASS** · 회귀 `tests/m664_preview_gallery_qa.py` ALL PASS · `tests/m662_anthro_and_p2_qa.py` ALL PASS · `tests/m661_p1_and_visuals_qa.py` ALL PASS · `tests/verify_m1.py` **18/18** · `tests/m42_overlap_audit.py` **173상태 0건** · 클린 스캔 **23파일 0건**.
- 스크린샷: `screenshots/m665_goal5_achieved.png` · `screenshots/m665_prebuilt_rewards.png`
- 참고: `gh release create` 가 `releases/tags/v6.6.5` 조회에서 HTTP 403 을 내어, 같은 날짜 REST API(`POST /releases` → `uploads.github.com` asset 업로드)로 생성·업로드했다.
- 요청대로 `mini-app store-draft` 제출/수정과 셋톡 발송은 하지 않았다.

# M6.6.4 — 「나홀로 호텔 키우기」 타이틀 [👀 게임 미리보기] 풀스크린 갤러리 + 스토어 캡처 대응

- 빌드: `BUILD=M6.6.4` · `data-build-end="M6.6.4"` · 미니앱 `e087ab6f-3c6d-45a4-9a25-108b85a9c105` · Release `v6.6.4`
- 소스: `m2_parts/m664_preview_gallery.js`(신규) · `build_m664_preview.py`(신규 — QA 시트에서 폰 화면 1장씩 크롭) · `build_m3.py`(m664 주입 · `assets/preview/*.jpg` → `mini-apps/hotel-tycoon/preview/` 복사 · BUILD=M6.6.4) · `m2_parts/m663_store_rc.js`(`bannerBlockedByOverlay` 에 `#m664PreviewModal:not([hidden])` 추가)
- 검증: `tests/m664_preview_gallery_qa.py` S0~S4 ALL PASS (`data/m664_report.json`) · 클린 스캔 `data/m664_store_clean_scan.json`·`data/m663_store_clean_scan.json` (hits 0) · 회귀 `tests/m663_store_rc_qa.py`·`tests/m662_anthro_and_p2_qa.py`·`tests/m661_p1_and_visuals_qa.py`·`tests/verify_m1.py`·`tests/m42_overlap_audit.py`
- 스크린샷: `screenshots/m664_preview_gallery.png`

## 배포 · 릴리스 기록 (2026-12-31)
- `mini-app state get` 전: **170키 (2,881KB)** → `mini-app update e087ab6f-3c6d-45a4-9a25-108b85a9c105 --file mini-apps/hotel-tycoon/index.html --seen p4Ierb…` → **페이지 + 22파일**(`preview/p1_play.jpg` · `preview/p2_sky.jpg` 포함) 업로드 · `mini-app pull` md5 **`f683e4278bd6e8868218c724a67427c5`** = 로컬 `index.html`(3,077,157B) 일치 · `mini-app state get` 후: **170/170키 보존(누락 0 · 추가 0 · 크기 동일)**
- GitHub `kdmgogogo999-lab/hotel-architect` main **`65d29b8`** 푸시 · tag `v6.6.4` · Release `v6.6.4` — asset `hotel-architect-m664-runnable.zip`(4,139,542B · 23파일 · sha256 `c239ea3f9569828834ec433fa81b2fe26bb438a43a09744588a2f6515755a18b` · asset id 974065928) · 재다운로드 **HTTP 200** · sha256 일치
- QA 결과: `tests/m664_preview_gallery_qa.py` **ALL PASS** (`data/m664_report.json`) · `tests/m662_anthro_and_p2_qa.py` ALL PASS · `tests/m661_p1_and_visuals_qa.py` ALL PASS · `tests/verify_m1.py` 18/18 · `tests/m42_overlap_audit.py` 173상태 **0건**(재실행 중 1회차 `ctxBar×inspectPanel` 변동성 1~3건 나왔다가 재실행 0건 — 알려진 실시간 상태 변동)
- 클린 스캔: `mini-apps/hotel-tycoon/` 전체 **23파일**(하위 `preview/` 포함) hits **0** (`data/m664_store_clean_scan.json` · `data/m663_store_clean_scan.json`)
- 참고(환경 한계): `tests/m663_store_rc_qa.py` 재실행 시 S0·S2·S3·S4 PASS, **S1 "실제 게임 시간 1x" 만 실패**(0.656 < 0.7). 현재 headless 셸의 rAF 가 약 6.7fps 로 떨어져(프레임 dt 상한 0.1s → 게임시간 0.66×) 생기는 환경 조건으로, **직전 M6.6.3 배포본(md5 `fc47e176…`)도 동일 조건에서 0.65~0.68 로 똑같이 실패**(양쪽 rAF 6.7fps) — 이번 변경의 회귀 아님. m3~m4 비율(2.4/0.8=3.0)과 m1=m2=m4 클램프는 정상.
- 참고: 회귀 테스트 재실행이 덮어쓴 이전 마일스톤 스크린샷(`m42_*`·`m661_*`·`m662_*` QA 시트)은 preview 크롭 원본(`m663_1x_and_afford_banner.png`·`m661_5f_skylounge_night.png`)과의 일치·재현성을 지키려고 커밋에서 원복(제외)했다.

## 1) 스토어용 실제 폰 화면 2장 크롭·경량화 (`build_m664_preview.py`)
- 원본(사용자가 직접 고른 실제 스크린샷): `screenshots/m663_1x_and_afford_banner.png` → **`preview/p1_play.jpg`** (오른쪽 폰 화면 = 296×639 · 79,900B · JPEG q90 4:4:4 · `"🎉 방 5 지을 수 있어요! [바로 가기]"` 배너 · 1x) · `screenshots/m661_5f_skylounge_night.png` → **`preview/p2_sky.jpg`** (오른쪽 폰 화면 = 326×634 · 77,074B · JPEG q90 4:4:4 · 5F 별밤 스카이라운지).
- 두 시트의 제목/하단 캡션/외곽 테두리(202,164,120 · 2px)를 모두 잘라내고 **실제 게임 폰 화면 내부 픽셀만** 크롭: p1 박스 `(332,80,628,719)` · p2 박스 `(362,80,688,714)`(하단 캡션 밴드 y≥716 제외). 크롭 가장자리에 테두리/시트 배경 잔존 0 확인.
- 출력: `hotel-architect-project/assets/preview/p1_play.jpg`·`p2_sky.jpg`(+ `preview_manifest.json`) → `build_m3.py` 가 `mini-apps/hotel-tycoon/preview/` 로 복사. 스토어 2번째 홍보 화면("1배속 힐링 · 실시간 알림 — 돈 모이면 띵동! 바로 확장") = `p1_play.jpg`, 3번째("최종 목표 · 5F 루프탑 — 구름 위 스카이라운지 야경!") = `p2_sky.jpg`.

## 2) 타이틀 [👀 게임 미리보기] 버튼 · 풀스크린 갤러리 모달 (`m2_parts/m664_preview_gallery.js`)
- 타이틀 `#m34Intro` 하단 보조 버튼 영역 `.m34-sub-actions` 마지막(`#m34IdeaBtn` 아래)에 **`#m664PreviewBtn`** (`👀 게임 미리보기` · 클래스 `m34-pill-btn m34-pill-wide m664-preview-btn` — 기존 pill 버튼과 동일 규격, 384×824 에서 전체 폭 326×42 · 스크롤 없이 첫 화면 안 · 다른 버튼과 겹침 0px).
- 클릭(순수 `click` 리스너 · 즉시 열림 · 트랜지션/애니메이션 0ms) → **`#m664PreviewModal`** (`position:fixed; inset:0; z-index:10000` — 앱 내 최상단, `#haDiagBadge` 9998 / `#haDiagModal` 9999 보다 위).
  - 헤더(슬림 56px · 384×369 에서 ≤48px): 탭 **`#m664TabPlay`**("1x & 확장 알림") · **`#m664TabSky`**("5F 스카이라운지") + 닫기 **`#m664CloseBtn`** (✕ · 40×40).
  - 스테이지: `#m664PreviewImg` (`object-fit:contain` · `pointer-events:none`) + 같은 이미지의 블러 배경 `#m664Bg`(cover·blur 18px) → 384×824 세로 화면에 꽉 차게.
  - 기본 열림 = Play 탭 활성 → `preview/p1_play.jpg` 즉시 표시. `#m664TabSky` 클릭(순수 click 즉시) → `preview/p2_sky.jpg` 즉시 전환(블러 배경·aria-selected·active 동기화).
  - 닫기: `#m664CloseBtn` · 배경(`#m664Stage`/`#m664Bg`) 클릭 · `Escape`. 타이틀이 닫히면(게임 진입 등) 300ms 틱이 자동으로 닫음(격리).
- 격리: 닫힘 상태는 `hidden` + `display:none!important` → 게임 본 화면·터치·레이아웃·`m42` 겹침 0px. 모듈 안에 `localStorage`/`saveState`/`snapshot`/`newGame` 접근 0 (저장값 무변화). `m663` 달성 배너는 모달이 열려 있으면 자동 일시숨김.

## 공개 API `window.__HA_M664__`
`build` · `open(key)` · `close(by)` · `show(key)` · `isOpen()` · `currentTab()` · `imgSrc()` · `imgState()` · `tabs()` · `stats()` · `resetStats()` · `lastOpenAt()` · `lastCloseAt()` · `lastCloseBy()` · `lastError()`

## 테스트 하네스 메모
- `tests/m663_store_rc_qa.py` BUILD 상수 `M6.6.3` → `M6.6.4` 동기화(클린 스캔 재실행 → `data/m663_store_clean_scan.json`, 파일 수 21→23: `preview/p1_play.jpg`·`preview/p2_sky.jpg` — 단 clean_scan 은 대상 폴더 최상위 파일만 나열하므로 `preview/` 하위 2장은 별도 검사).
- 새 테스트 `tests/m664_preview_gallery_qa.py`: S0 정적+클린 스캔+이미지 치수/용량 · S1 타이틀 버튼(위치·겹침 0·첫 화면 안·모달 숨김) · S2 순수 click 즉시 열기/탭 전환/닫기 3경로/저장값 무변화 · S3 384×369 · S4 게임 화면 격리+자동 닫힘.

# M6.6.3 — 「나홀로 호텔 키우기」 피클 스토어 출시 RC (1x 고정 · 달성 배너 · 클린 스캔)

- 빌드: `BUILD=M6.6.3` · `data-build-end="M6.6.3"` · 미니앱 `e087ab6f-3c6d-45a4-9a25-108b85a9c105` · Release `v6.6.3`
- 소스: `m2_parts/m663_store_rc.js`(신규 — 1x 고정·달성 배너·G.m663.notified) · `m2_parts/m661_visuals.js`(출신→수인 초상화 1:1 · 매각 카드 가치=매각가) · `m2_parts/m662_fixes.js`(`+원` 상한 초과분 합산) + `build_m3.py`(2x/3x 버튼 HTML 제거 · 루프/클릭 1x 클램프 · m663 주입 · 실명 토큰 치환)
- 검증: `tests/m663_store_rc_qa.py` S0~S4 ALL PASS (`data/m663_report.json`) · 회귀 `tests/m662_anthro_and_p2_qa.py`·`tests/m661_p1_and_visuals_qa.py`·`tests/verify_m1.py`·`tests/m42_overlap_audit.py`
- 스크린샷: `screenshots/m663_1x_and_afford_banner.png` · `screenshots/m663_talent_origin_match.png`

## 1) 피클 스토어 출시용 1배속 고정 (동명님 #15452)
- `build_m3.py`: HTML 의 `.speed-group` 에서 `data-spd="2"`(2x)·`data-spd="3"`(3x) 버튼을 **빌드 단계에서 완전 제거** → `⏸`(일시정지) / `1x` 두 개만 존재. 배속 버튼 클릭 핸들러도 `Math.min(1, Math.max(0, Number(btn.dataset.spd) || 0))` 로 클램프.
- `m663_store_rc.js`: 일반 API `window.setSpeed(n)` / `__HA.setSpeed` / `__HA_M663__.setSpeed` — 1 초과는 항상 `1`, 0 이하는 `0`(일시정지)으로 클램프 + 활성 버튼 동기화. `.speed-group` 클릭 캡처 리스너로 가짜 2x/3x 버튼을 주입해 눌러도 1 로 클램프. 250ms 틱 `enforceSpeed()` 로 `speed>1` 이면 1 로 되돌림.
- 메인 루프: `var __m663Sp = window.__HA_M663_EFF__ ? __HA_M663_EFF__(speed) : (speed>1?1:speed)` 로 시뮬레이션 시간 가속을 1x 이하로 제한.
- 저장/복원: `snapshot` 에 `m663`(`{v, notified, speed}` · speed ≤1) 포함, `restoreSnap` 에서 스냅샷의 `speed`(또는 `m663.speed`)가 2/3 이어도 항상 1 이하로 클램프. `newGame/newGoshiwonGame/newEmptyGame` 래핑으로 배너 기준선 초기화.
- QA 전용 분리: `window.__HA_QA_SPEED__(n)` 로만 3배속 시간 가속(0~3, `null`/`'off'` 해제). 유저 화면·DOM 클릭·키보드·일반 API 로는 2배속/3배속 진입 불가.
- QA S1: UI `⏸`/`1x` 2개만 · `setSpeed(3)`→1 · 가짜 3x 버튼 클릭→1 · ⏸/1x 클릭 동작 · 실제 게임 시간 1x(setSpeed(3) 후에도 ≈1x) · `__HA_QA_SPEED__(3)`만 ≈3x · `snapshot.speed=3`/`m663.speed=3` 저장본 리로드 후 1 클램프.

## 2) 돈 모이면 즉시 뜨는 실시간 "🎉 OO 지을 수 있어요!" 배너 (동명님 #15444)
- `m663_store_rc.js` — 250ms 틱마다 잔액과 다음 핵심 목표를 비교, 잔액이 목표 금액 이상이 되는 첫 순간 `#m663Afford` 알약 배너(`🎉 OO 지을 수 있어요!` + `[바로 가기]`) + `AudioFX.play('ding')`(띵동) 표시(4.6초).
- 목표(아직 미보유/미해금인 "다음" 항목만): `방 1~6`(400원 = 최저 객실 패키지) · `중앙 복도 연장`(현재 층 견적 동적 비용) · `2F~5F 해금`(`__HA_M61__.unlockCost` 3,000/5,000/8,000/12,000) · `레스토랑 4,500` → `바 8,000` → `헬스장 15,000` → `댄스홀 6,000` → `스카이라운지 9,000`(시설은 앞 시설 완공 순서).
- 중복 방지: `G.m663.notified[id]=1`(스냅샷 저장) — 항목별 1회. 잔액이 줄었다 다시 모여도 재알림 0, 리로드 후에도 0.
- `[바로 가기]`: 방 → 해당 방 자리 슬롯 카드(`__HA_M63__.openSlotCard`), 복도 연장 → 복도 연장 슬롯 카드, 시설 → 해당 층 이동 후 시설 슬롯 카드(없으면 `[시설]` 선택 모달), 층 → `switchFloor`(잠긴 층이면 해금 확인 카드). **돈 소비 없음**(미리보기/확인 단계까지만).
- 겹침 0px: `placeAfford()` 가 HUD(`m62Hud`)·목표 알약(`m62GoalChip`)·미션 칩(`m66MissionChip`)·알림 스트립·`#toast`·리뷰 카드(`m62ReviewCard`)·코칭 카드(`m66Coach`)의 bottom+4px 아래로 배너 top 을 맞춤(우측 툴바·층 레일과는 `max-width:calc(100% - 104px)` 로 가로 분리). 모달·인트로 등 오버레이가 열리면 배너를 잠시 숨기고(타이머 정지) 닫히면 이어서 표시.
- QA S2: 390원→복도 연장 · 500원→방 5(`[바로 가기]`→방 5 자리 모달, 차감 0) · 3,500원→2F 해금(`[바로 가기]`→2층 공사 현장 3,000원 카드, 차감 0) · 잔액 재상승·리로드 후 중복 0. QA S4: 배너·#toast·리뷰 카드·코칭 동시 겹침 0px, 모달 중 숨김/닫으면 재표시, 384×369 겹침 0, `#toast` height ≤110px(대왕 박스 재발 0).

## 3) 인재 시장 스카우트 카드 출신 ↔ 수인 3D 초상화 1:1
- `m661_visuals.js`: `m661OriginKey(job)` — 출신 1:1 매핑(요리사→`chef` 레서판다 · 바리스타→`bartender` 아기 여우 · 청소부→`clean` 구름양 · 프론트→`front` 롭이어 토끼 · 벨보이→`build` 북극곰 · 수영장/헬스→`gymkeeper` 펭귄 · 수리→`repair` 비버 · DJ→`dj` 치즈 고양이 · 라운지→`loungemgr` 시바). `m661OriginPortraitKey(role, job)` 는 출신(job) 우선.
- 스카우트 카드(`m661ScoutCardHtml`)·블라인드 공개 모달(`m661RoleFaceHtml`) = 출신 초상화 1:1. 내 직원 매각 행(`m661StaffFaceHtml`/`m661StaffRowHtml`)은 합류 직종(3D 본체) 초상화 유지.
- QA S3: 20일 보드에서 출신 6종 확인, 요리사 출신=레서판다·바리스타 출신=아기 여우(둘 다 합류 role `server`여도 출신 초상화), 출신 9종 매핑 1:1, 내 직원 행 = 합류 직종.

## 4) 피클 스토어 공개 전 클린 스캔 (개인정보 0건)
- `build_m3.py` 가 빌드 산출물(`mini-apps/hotel-tycoon/index.html`)에서 게임 코드 주석에 남아 있던 실명 토큰(`동명님`)을 중립 표기(`기획`)로 치환(잔존 시 빌드 실패).
- `tests/m663_store_rc_qa.py` S0 `clean_scan()` — `mini-apps/hotel-tycoon/` 전체 파일(21개)을 전수 스캔: 실명(강동명/동명)·전화번호(010-4144-0658/일반 휴대폰 형식)·이메일(kdmgogogo999@gmail.com/일반 이메일)·핸들(kangdongmyeong)·주민번호 형태(생년월일6+성별1~8+6자리). 결과 `data/m663_store_clean_scan.json` (hits 0 · pass true).

## 5) 경량 P2 2건 (뮤즈 #578 · 93.3/100)
- 매각 카드 `가치` 금액 = 오늘 매각가(offer)로 표시 → `가치 N원` 과 `[즉시 매각 N원]` 이 같은 기준 금액.
- `+원` 플로팅 동시 5개 상한 초과분: 2.3타일 내 인접 표시가 없어도 가장 가까운 `+원` 에 합산 → drop 0, 표시 합계 = 실제 합계.

## 공개 API 추가
- `window.__HA_M663__`: `speed` · `effSpeed` · `setSpeed` · `enforceSpeed` · `qaSpeed` · `targets` · `notified` · `queue` · `current` · `lastBanner` · `lastGo` · `lastPlaced` · `notifyLog` · `evaluate` · `dismiss` · `resetRun` · `place` · `blocked` · `stats` · `resetStats`
- `window.__HA_QA_SPEED__(n)` · `window.__HA_M663_EFF__` · `window.setSpeed` · `window.__HA.setSpeed`
- `window.__HA_M661__`: `originKey` · `originPortraitKey`

## 테스트 하네스 메모
- `tests/m661_p1_and_visuals_qa.py` S4 · `tests/m662_anthro_and_p2_qa.py` S2: 카드 초상화 기대값을 출신(job) 기준(`originPortraitKey`)으로 갱신(합류 직종 기준 → 출신 기준).
- `tests/m662_anthro_and_p2_qa.py` S3: `+원` 상한 초과분 흡수 합산(drop 0 · capped 0 · 합계 40원 보존)으로 갱신.
- `tests/m662_anthro_and_p2_qa.py` S0: `scout_origin_priority` 토큰으로 갱신.

## 배포 기록 (2026-12-30)
- `mini-app state get` 전: **170키**(2,881KB · 170/170 크기 집계) → `mini-app update e087ab6f-3c6d-45a4-9a25-108b85a9c105 --file mini-apps/hotel-tycoon/index.html` → 페이지 + 20파일(`m662_anthro_atlas.webp` 포함) 업로드 · `mini-app pull` md5 `fc47e1761003bf06d1004229056bc657` = 로컬 `index.html`(3,062,703B) 일치 · `mini-app state get` 후: **170/170키 보존(누락 0 · 추가 0 · 크기 동일)**
- GitHub `kdmgogogo999-lab/hotel-architect` main `27ed3d0` 푸시 · tag `v6.6.3` · Release `v6.6.3` id 503886051 · asset `hotel-architect-m663-runnable.zip`(3,981,678B · 21파일 · sha256 `ce8e7d25c27cd4c4d1a24ac1a2996d3b606b833e5ae2d2dc2f32977c96aea6d1`) · 재다운로드 HTTP 200 · sha256 일치
- QA 결과: `tests/m663_store_rc_qa.py` ALL PASS (`data/m663_report.json` · `data/m663_store_clean_scan.json` hit 0) · `tests/m662_anthro_and_p2_qa.py` ALL PASS (`data/m662_report.json`) · `tests/m661_p1_and_visuals_qa.py` ALL PASS (`data/m661_report.json`) · `tests/verify_m1.py` 18/18 · `tests/m42_overlap_audit.py` 173상태 issues 0
- 참고: `mini-app update` 경고 `clipboard_blocked` (진단 배지 복사 버튼의 `navigator.clipboard` — 이전 빌드부터 있던 기존 경고, 이번 범위 외)
- 참고: 공개 GitHub 저장소의 소스(`m2_parts/*.js`, `README/ROADMAP/NOTES`)에는 이전 마일스톤 주석에 `동명님 #이슈번호` 표기가 남아 있음(이번 클린 스캔 범위는 피클 스토어 공개 폴더 `mini-apps/hotel-tycoon/` — 빌드 산출물에서는 전부 치환됨)

---

# M6.6.2 — 「나홀로 호텔 키우기」 수인 3D 직원·초상화 통일 & Round 24 P2 마감 + P0 대왕 토스트 박스 수정

- 빌드: `BUILD=M6.6.2` · `data-build-end="M6.6.2"` · 미니앱 `e087ab6f-3c6d-45a4-9a25-108b85a9c105` · Release `v6.6.2`
- 소스: `m662_anthro_3d.js`(신규 — 수인 3D 직원 9종 빌더) · `m662_anthro_runner.js`(신규 — 8방향 아틀라스 + 112px 포트레이트 러너) · `bake_m662_anthro.py`(신규 — Three.js r160 오프라인 베이크) · `embed_m662_portraits.py`(신규) · `m2_parts/m661_visuals.js`(초상화 10종 교체·매각 카드 단순화·5F 밤 웜 조명) · `m2_parts/m662_fixes.js`(신규 — 플로팅 상한/합산·리뷰 카드 클램프) · `m63_simple_ux.js`·`m40_extras.js`(확장 토스트 조건) · `m34_extras.js`(타이틀 왕복 flush) · `m38_extras.js`(매각 카드) · `m3_view.js`(수인 아틀라스 렌더·밤 웜 훅·플로팅 훅) · `m66_retention_coaching.js`(P0 토스트 높이) + `build_m3.py`(m662 아틀라스 메타 병합·m662 주입)
- 검증: `tests/m662_anthro_and_p2_qa.py` S0~S5 ALL PASS (`data/m662_report.json`) · 회귀 `tests/m661_p1_and_visuals_qa.py`·`tests/m66_dopamine_ux_qa.py`·`tests/m656_title_ux_qa.py`·`tests/verify_m1.py`·`tests/m42_overlap_audit.py`
- 스크린샷: `screenshots/m662_anthro_staff_lineup.png` · `screenshots/m662_talent_market_anthro.png` · `screenshots/m662_5f_night_and_ui_clean.png`

## 1) 전 직종 수인(사람 모양 동물) 3D 직원 9종 + 기존 콩이 (동명님 #15339)
- 직종 매칭표(고정): `front`(프런트)=롭이어 토끼(크림·처진 귀·리본 조끼) · `clean`(청소)=구름양(몽글 양털·말린 뿔·민트 앞치마) · `chef`(요리사)=레서판다(주황갈색·크림 볼·줄무늬 꼬리·흰 셰프모자/조리복) · `serve`(서빙)=기존 `m60_kong_atlas.webp` 콩이 유지 · `repair`(수리공)=비버(갈색·넓적 꼬리·앞니·데님 멜빵·렌치/공구벨트) · `build`(인부/벨보이)=북극곰(둥근 흰 곰·버건디 벨보이 캡·금단추 재킷) · `bartender`=아기 여우(코랄주황·풍성 꼬리·조끼+나비넥타이) · `gymkeeper`=펭귄(네이비/화이트·오렌지 부리·스포츠 타월+헤드밴드) · `dj`=치즈 고양이(노란 줄무늬·민트 헤드폰·스트릿 조끼) · `loungemgr`=시바(골드/크림·말린 꼬리·딥플럼 정장 조끼+금 브로치).
- `bake_m662_anthro.py`: 기존 콩이 베이크 파이프라인(Three.js r160 · 직교 아이소 az45°/el42° · 8.5시 조명 · S=96px/tile · 6파츠 리그 H3CB) 재활용. 9종 × 8방향 = 72프레임을 `m662_anthro_atlas.webp`(1024×657 · 83KB)로 베이크, 몸통+머리+귀/모자(꼬리 제외) 투영 높이를 96px 로 정규화해 10직종 체급 통일. `m662_anthro_meta.json` → `build_m3.py` 가 `M3_META` 에 `anthro:<role>:<dir>` 로 병합.
- `m3_view.js`: `STAFF_ANTHRO_ROLE`(10직종 → 수인 키, 누락 시 `front` 폴백) · 직원 본체는 `anthro:<role>:<dir>`, 서빙(server)만 `kong:<dir>`. 알 수 없는 `anthro:*` 키는 `anthro:front` 로 안전 폴백(투명인간 0). 기존 `staff:*` 레거시 아틀라스는 폴백/호환용으로 보존.

## 2) 인재 시장 초상화 전면 교체 — 3D 본체 ↔ 카드 100% 일치 (동명님 #15357)
- 구 OpenAssets 혼합 초상화(인간 치비 셰프·네 발 동물) 9종 폐기. `bake_m662_anthro.py` 가 10종 3D 모델(수인 9 + 콩이)을 정면 3/4 상반신 구도로 직접 렌더해 112×112 WebP data-URI(따뜻한 파스텔 배경 타일 + 원형 무대 + 반짝이)로 `m662_portraits.json` → `embed_m662_portraits.py` → `m661_visuals.js` 임베드(10종 · 약 5.4KB/장).
- `M661_ROLE_KEY={reception:'front',cleaner:'clean',chef:'chef',server:'serve',repair:'repair',builder:'build',bartender:'bartender',gymkeeper:'gymkeeper',dj:'dj',loungemgr:'loungemgr'}`. 스카우트 카드(`m661ScoutCardHtml`)·매각 행(`m661StaffFaceHtml`)·블라인드 구인 공개 모달(`m661RoleFaceHtml`) 모두 **role 우선** → 합류 후 3D 본체와 같은 동물·유니폼. `m661JobKey` 는 role 없는 레거시 호출용(6직업 각각 다른 키).

## 3) Round 24 P2 마감 (뮤즈 #575 93.1 · GPT #576 94.0)
1. **5F 밤 따뜻한 실내 조명 대비** — `m661NightWarm`을 `applyTint` 밤 틴트 뒤 `lighter` 로 호출: 스카이라운지 구역 웜 워시 + 테이블(`SK03`/`SK04`/`BAR01`)·가구 웜 림 글로우 + 캐릭터(손님·직원) 허리/머리 웜 백라이트. QA S3: 밤 21.5시 `nightWarmFrames/Halos/Zones/Furn>0`, 캐릭터 주변 휘도 149~187 (하늘 80 대비 상승), 따뜻한 톤 우세.
2. **내 직원 매각 카드 단순화** — `m661StaffRowHtml`: 초상화(50px)+직무/이름/별+대표 스탯 2개+💼 가치+[인재 등록][즉시 매각][자세히 ▾]. 나머지 5스탯·수상 경력은 접힌 `.m661-detail`(기본 hidden) → `[자세히]` 클릭 펼침/접기. QA S2: 10직종 카드 10장·상단 스탯 2·detail 에 5스탯+수상.
3. **`+원` 플로팅 동시 상한/합산** — `m662_fixes.js` `prepareFloats`: 최신(life 큰) 순으로 1.35타일 이내·0.62초 이내 `+N원` 합산(금액 총합 보존), 동시 표시 최대 5개, 초과분은 2.3타일 내 합산 흡수 아니면 drop(기록). 매 프레임 멱등. 일반 텍스트는 그대로.
4. **리뷰 카드 ↔ HUD/퀘스트 알약 겹침 0px** — `clampReviewCard`: HUD(`m62Hud`)·목표/퀘스트 알약(`m62GoalChip`)·미션 칩·코칭·알림 스트립과 가로로 겹치면 그 아래 +4px 로 `#m62ReviewCard.style.top` 클램프(MutationObserver + 330ms 틱). QA S4: 자연 HUD·높아진 HUD 모두 리뷰 카드·토스트·pill 겹침 0px.
5. **같은 호텔 타이틀 왕복 시 미리보기 취소** — `m34ShowIntro`(홈 버튼 포함) · `m34EnterGame` 에서 `__HA_M63_FLUSH__('title')` 호출. QA S5: 미리보기 활성 → 홈(타이틀) → 미리보기 null·확정 바 숨김 → 같은 호텔 이어하기 → 잔존 0·차감 0.
6. **2F 다회 확장 토스트 조건** — `m40ApplyCorridorExt`·`m63ConfirmPreview`(corridor_ext) 는 `__HA_M662__.roomSlotsReady()`(현재 층 active ready room pill 수) > 0 일 때만 `이제 이 옆에 방을 붙일 수 있어요`/`새 방 자리 열림 🛏️` 를 표시. QA S5: 2F 복도 다회 확장 단계별 방 pill 수 ↔ 토스트 문구 일치.

## 4) [P0 · 동명님 #15387] 대왕 검은 토스트 박스 즉시 수정
- 원인: m44 `[되돌리기]` 토스트(`.m44-has-undo`)에서 m42 layout 이 inline `bottom` 을 설정한 상태로 `m66ToastClamp` 가 inline `top` 을 덮어써 `top+bottom` 이 동시에 잡혀 height:auto 가 화면 절반까지 늘어남.
- 수정(`m66_retention_coaching.js`): ① `m66ToastClamp` 가 top 적용 시 항상 `t.style.bottom='auto'; t.style.height='auto'` 를 함께 지정, 숨김 시 `top/bottom/height` 모두 초기화, 측정 전 기존 inline bottom/height 해제. ② m66 스타일 CSS 가드 `#toast{height:auto !important;max-height:110px}` · `#toast[style*="top"]{bottom:auto !important;height:auto !important}` · `.toast.m44-has-undo{max-height:110px}`. QA S4 P0: 코칭 카드 + `[되돌리기]` 2줄 토스트 동시 → 높이 84px(≤110), 겹침 0, 스크린샷 확인.

## 공개 API 추가
- `window.__HA_M661__`: `portraitOrder` · `roleMap` · `portraitKey` · `staffRowHtml` · `nightWarm`
- `window.__HA_M662__`: `prepareFloats` · `clampReviewCard` · `roomSlotsReady` · `noteExtToast` · `noteTitleFlush` · `stats` · `resetStats` · `lastFloat` · `lastReviewCard` · `lastExtToast` · `lastTitleFlush`
- `window.__HA_VIEW3D__`: `staffAnthroRole`

## 테스트 하네스 메모
- `tests/m661_p1_and_visuals_qa.py` S4 는 새 초상화 설계(카드 초상화 = 합류 직종 roleKey 일치)에 맞춰 카드별 `data-portrait == roleKey(candidate.role)` 및 직종-초상화 1:1 검증으로 갱신.
- `tests/m66_dopamine_ux_qa.py` S0 토큰은 `M6.6.2` 로 유지(레거시 staff 스프라이트·매핑은 호환 보존).

## 배포 기록 (2026-12-30)
- `mini-app state get` 전: 166키(2,383KB) → `mini-app update e087ab6f-3c6d-45a4-9a25-108b85a9c105 --file mini-apps/hotel-tycoon/index.html` → 페이지 + 20파일(`m662_anthro_atlas.webp` 포함) 업로드 · `mini-app pull` md5 `1fbea364526540f3902c463bb67eb2c9` = 로컬 `index.html`(3,028,412B) 일치 · `mini-app state get` 후: **166/166키 보존(누락 0 · 추가 0 · 크기 동일)**
- GitHub `kdmgogogo999-lab/hotel-architect` main `f0e4527` 푸시 · tag `v6.6.2` · Release `v6.6.2` id 503814482 · asset `hotel-architect-m662-runnable.zip`(3,972,883B · 21파일 · sha256 `07ae8d26bc577a6c6f36c2081be88af8dd7156eb3e7dc86361cc50f48bf8f099`) · 재다운로드 HTTP 200 · sha256 일치
- QA 결과: `tests/m662_anthro_and_p2_qa.py` ALL PASS (`data/m662_report.json`) · `tests/m661_p1_and_visuals_qa.py` ALL PASS (`data/m661_report.json`) · `tests/m66_dopamine_ux_qa.py` ALL PASS (`data/m66_report.json`) · `tests/m656_title_ux_qa.py` ALL PASS (`data/m656_report.json`) · `tests/verify_m1.py` 18/18 · `tests/m42_overlap_audit.py` 173상태 issues 0

---

# M6.6.1 — 「나홀로 호텔 키우기」 P1 터치·층전환 수정 + 인재 시장 초상화 + 5F 스카이라운지 (GPT #573 · 뮤즈 #572 · 동명님 #15147/#15197)

- 빌드: `BUILD=M6.6.1` · `data-build-end="M6.6.1"` · 미니앱 `e087ab6f-3c6d-45a4-9a25-108b85a9c105` · Release `v6.6.1`
- 소스: `m2_parts/m661_visuals.js` (신규 — 인재 시장 초상화 + 5F 스카이/스카이라운지) + `m63_simple_ux.js`(P1-1·P1-2·P2 pill 배치/복도 연장 안내) · `m66_retention_coaching.js`(토스트 클램프·코칭 가격·현실 달력 출석) · `m3_view.js`(스카이 훅/`hour()` API) · `m38_extras.js`·`m34_extras.js`(초상화 카드 훅) · `m61_floors.js`(층 전환 flush) · `m633_fixes.js`(pill 우측 여유 6px) + `build_m3.py`(m661 주입)
- 검증: `tests/m661_p1_and_visuals_qa.py` (S0~S5 ALL PASS, `data/m661_report.json`) · 직전 회귀 `tests/m66_dopamine_ux_qa.py` (S0~S6 · S5 출석은 현실 달력 기준으로 갱신) · `tests/m656_title_ux_qa.py` · `tests/m655_commit_failclosed_qa.py` · `tests/verify_m1.py` 18/18 · `tests/m42_overlap_audit.py` 173상태 0건
- 스크린샷: `screenshots/m661_talent_market_portraits.png` · `screenshots/m661_5f_skylounge_night.png` · `screenshots/m661_ui_overlap_free.png`

## 1) [P1-1] 방 pill 단일 탭 합성 click 차단 (GPT #573)
- 원인: 1F/5F 추천 방 pill 1탭 → `pointerup → 모달 오픈 → touchend → (합성) mousedown/up/click` 이 모달 아래 '바(8,000원)' 카드로 들어가 400원 방 대신 8,000원 바 미리보기로 자동 전환.
- 수정(`m63_simple_ux.js`): `m661TapGuard` + `m661GuardArm()`/`m661GuardFresh()`/`m661GuardSynthetic()`. 캔버스 탭(`m63OnCanvasTap`)으로 슬롯 카드를 열 때만 arm. document 캡처 단계 리스너가 (a) 새 `pointerdown`(터치·마우스 실제 누름)이 들어오면 fresh, (b) arm 후 600ms 이내에 새 pointerdown 없이 오는 `mousedown`/`mouseup`/`click`(그리고 웹뷰 호환용 `pointerdown` 이 없는 환경의 `mousedown`)은 합성으로 판정해 `stopImmediatePropagation` + `preventDefault` 로 삼킨다. 모달 카드 선택은 새 pointerdown(또는 독립 클릭)으로만 통과.
- 프로그램matic `openSlotCard()`(테스트·내부 호출)는 arm 하지 않아 기존 `.click()` 자동화와 호환.
- QA(S1, Playwright 터치): 1탭 = 방 1 선택 모달만 오픈(미리보기 null · 잔액 0 · 차단 ≥1 · 모달에 방/바 카드 공존), 2탭 = 방 400원 미리보기(바 아님 · 바 숨김 → '여기에 짓기'), 3탭 = 방 1 [4,2,7,5] 건설 확정 · 400원 차감.

## 2) [P1-2] 층/호텔 전환 시 미리보기·고스트 즉시 취소 + 확정 시 floor/slot/rect 검증 (GPT #573)
- `m63PreviewSlot`: `M63.preview = { slotId, kind, floor: floorNow(), rect(복사본), quote, label }` — 생성 시점의 층·rect 스냅샷 저장.
- `m63ConfirmPreview`: ① `pv.floor !== curF` ② 현재 층 슬롯 목록에 동일 id 없음/`planned`/슬롯 `floor`·rect 불일치(`m63SameRect63`) 중 하나라도 걸리면 즉시 `m63CancelPreview(true)` + 토스트 `🏢 층이 바뀌어 미리보기를 취소했어요` + null 반환 → 유료 건설 0. 이전 슬롯 rect 로 확정하던 fallback 완전 제거(현재 슬롯 rect 로만 확정).
- `m63FlushPreview(reason)` — preview=null · `#m63SlotBar` 숨김 · `m43CancelPreset(true)` · `m43SetGhost(null)` · `__HA_M43__.cancelPreset(true)`. 노출: `__HA_M63__.flushPreview`, `window.__HA_M63_FLUSH__`.
- 즉시 취소 훅: `m61SwitchFloor`(층 변경) · `m34ResetViewAfterSlotChange`(호텔 전환) · `loadState`/`newGoshiwonGame`/`newEmptyGame` 래핑.
- QA(S2): 5F 미리보기 → 3F 이동 시 미리보기 null·바 숨김, 3F에서 `confirmPreview()` null·차감 0. flush 우회 위조 상태(활성 층만 3F)에서도 `confirmPreview()` 가 불일치를 잡아 취소 + 전 층 구역 수 불변·차감 0.

## 3) [P2] 토스트·pill·코칭 겹침 0px & UX 다듬기 (뮤즈 #572 + GPT #573)
- 토스트 클램프(`m66ToastClamp`): 관찰 대상을 toast 뿐 아니라 `m62ReviewCard`·`m66Coach`·`m66MissionChip`·`m62Hud`(목표 pill `m62GoalChip` 포함) · `alertStrip` · `m66TalentToast` 로 확장, 실제 인라인 `t.style.top` 과 비교해 m42 layout 의 rAF `top=''` 덮어쓰기 뒤 같은 프레임에 재적용(`requestAnimationFrame` 후속).
- 슬롯 pill 배치(`m63PlacePills`/`m63DomBlocks63`): 라벨을 한 번에 모아 충돌 검사 — 우측 층 레일·side-tools(`__HA_M633__.pillRightLimit`, 여유 3→6px)·HUD·목표 pill·미션 칩·리뷰 카드·코칭·토스트·슬롯 바와 겹치면 위/아래 오프셋(±1..4행)으로 밀어 배치, pill 끼리도 겹침 0. 탭 히트박스는 텍스트 ±6px·최소 40px 높이(가장 가까운 pill 우선).
- 3~5F 복도 연장 등장 조건 안내: 추천 방이 남아 있는 동안(`baseRoomLeft>0`) 복도 연장 자리에 흐린 안내 pill `🚪 복도 연장 · 추천 방 다 지으면 열림`(`kind: corridor_ext_hint`, `planned`, id `derived_ext_hint_<f>`), 탭 시 토스트 `🚪 추천 방을 다 지으면 복도 연장이 열려요`.
- 코칭 원터치 버튼 가격: `m66HireRoleOfAct`·`m66HirePrice(act)`(=`hireCost(role)`), 버튼 라벨 `청소 직원 고용 · 240원` 형식 + `data-m66price`, `m66SyncCoachPrices` 로 가격 동기화.
- 현실 달력 출석: `m66DateKey(offDays)` — `Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Seoul'})` 기준 `YYYY-MM-DD`(+UTC+9 폴백). `attend.lastDate` 저장, `m66ClaimAttend`/`m66MissionsInfo` 의 `claimedToday`·`nextStreak`·`dateKey`·`prevDateKey` 를 날짜키 기준으로(어제=`prevDateKey` → streak+1, 아니면 1). 게임일 미션은 기존 그대로.
- QA(S3, 384×824): 토스트↔HUD·목표 pill·미션 칩·리뷰 카드·코칭 겹침 0, pill 서로/DOM 겹침 0(1F·2F), 코칭 버튼 `청소 직원 고용 · N원` 실제 hireCost 일치, 2F 복도 연장 안내 pill, 1F 복도 연장 pill 탭 → 연장 카드, 현실 날짜 1일 1회 출석(같은 날 게임일 경과 already, 어제 → +20, 3일 전 → +10).

## 4) 인재 시장(구인시장) 초상화 & 카드 대수술 (동명님 #15197)
- `m2_parts/m661_visuals.js`: OpenAssets CC0 후보(`assets/openassets_char_candidates/`)를 112px WebP data-URI 9종으로 임베드 — 치비 셰프(요리사)·롭이어 토끼(프론트)·구름양(청소부)·바텐더(바리스타/바텐더)·레서판다 탐험가(벨보이)·펭귄(수영장 안전요원)·치즈 고양이(DJ)·아기 여우(헬스장)·북극곰(라운지 매니저). 기존 동그라미 SVG 복붙 얼굴은 인재 시장 카드에서 폐기.
- `m661ScoutCardHtml(c, can)` (`m38_extras.js` 훅): `초상화(62px 라운드 타일) + 이름 ★등급 + 직업 출신 한 줄 + 핵심 스탯 2개(가장 높은 2개) + 일당 + [스카우트 N원]`. 긴 소개 문장·5스탯 나열·겹침 제거(카드 109px).
- `m661StaffFaceHtml` — 내 직원 매각/등록 행에 26px 초상화 · `m661RoleFaceHtml` — 블라인드 구인 리빌 모달(`m34_extras.js`) 얼굴도 초상화로.
- QA(S4): 카드 3장 초상화 서로 다름(webp data-URI·로드 완료·naturalWidth≥96·구 SVG 0), 스탯 2개·일당·스카우트 가격·카드 높이 ≤130·텍스트 ≤60자, 6개 직업 → 서로 다른 초상화, 가로 넘침 0.

## 5) 5F 구름 위 스카이라운지 전면 리뉴얼 (동명님 #15147)
- `m661SkyOn()` = 활성 층 4(5F) & 해금. `m3_view.drawGroundAndObjects` 에 `_sky` 훅: 배경(하늘 그라데이션·해 글로우·먼 구름 바다), 링 잔디 스킵, 로트 `grass` 타일 스킵(`noteGrassSkip`), 나무·풀·꽃·울타리·징검다리·아치 스킵(`noteDecorSkip`), `drawSoftGround`·m59 지면 스킵 → 구름 바다 전경(`skyGround`), 존 바닥 위 `floorDecor`, 벽은 `drawWall` 훅(스카이라운지 통유리 창문 / 남쪽 전면·복도는 루프탑 유리 난간, 방·로비 벽은 기존 유지), 틴트 이후 `skyWeather`(별 80·4각 별·초승달·7초 주기 별똥별·도시 불빛·라운지 전구 줄/스탠드 글로우).
- 시간대 팔레트(밤·새벽·아침·낮·오후·노을·황혼) 보간 — `__HA_VIEW3D__.setHourOverride(h)`/`hour()` 로 검증.
- 스카이라운지 감성: 벨벳 라운지 러그(딥 플럼+골드 트림), 바닥 무드 조명 풀 3곳 + 둘레 라이트 스트립, 화분 2개, 스탠드 조명, 벨벳 파우프 2개, 전망 바(SK04) 아래 웜 글로우.
- 저장 구조·가구 좌표·청사진 무변경(시각 렌더 레이어만).
- QA(S5): 스카이 모드/통계(grassSkipped·decorSkipped·glassWalls·railWalls·loungeZones), 밤 하늘 어두운 남색 + 별 밝은 픽셀, 노을 웜 톤, 낮 밝은 하늘색, 잔디 초록 우세 0, 1F 는 스카이 모드 아님.

---

# M6.6.0 — 「나홀로 호텔 키우기」 평판 코칭·칭찬·인재시장탭·시설재배치·리텐션 (동명님 #14642·#14663·#14678·#14695·#14707·#14762·#14778·#14722~#14754)

- 빌드: `BUILD=M6.6.0` · `data-build-end="M6.6.0"` · 미니앱 `e087ab6f-3c6d-45a4-9a25-108b85a9c105`
- 소스: `m2_parts/m66_retention_coaching.js` (신규) + `m40_extras.js` · `m46_extras.js` · `m64_quests_and_topfloors.js` · `m43_extras.js` · `m63_simple_ux.js` + `build_m3.py`
- 검증: `tests/m66_dopamine_ux_qa.py` (S0~S6 ALL PASS, `data/m66_report.json`)
- 회귀 PASS: `tests/m656_title_ux_qa.py` · `tests/m655_commit_failclosed_qa.py` · `tests/m64_topfloors_and_quests_qa.py` · `tests/verify_m1.py` · `tests/m42_overlap_audit.py` · `tests/ui_smoke.py`

## 1) 평판 원인 코칭 & 도파민 칭찬 루프 (#14642) — `m66_retention_coaching.js`
- `m66Diagnose()` — 전 층 인스턴스(`__HA_M61__.__M.floors[f].instances`)와 `G.guests` 상태로 병목 진단(우선순위 점수 정렬):
  - `broken` — 고장난 가구 1개 이상 → `"고장난 가구 때문에 손님이 아쉬워해요"` + **`[수리하기]`**(즉시 수리) / **`[수리공 고용]`**(수리공 0명일 때)
  - `clean` — 더러운 객실(인스턴스 `dirty`) 1개 이상 & (청소 직원 0명 또는 2개 이상) → `"청소가 늦어 평판이 내려가고 있어요"` + **`[청소 직원 고용]`**
  - `serve` — `waitServe` 손님 1명 이상 & (서빙 0 또는 요리사 0 또는 2명 이상) → `"서빙이 밀려 평판이 내려가고 있어요"` + **`[서빙 직원 고용]`**
  - `front` — `waitFront` 2명 이상 → `"프런트가 밀리고 있어요"` + **`[리셉션 고용]`**
- 코칭 카드 `#m66Coach` (뷰포트 좌상단 고정, `top:62px` · `width:min(262px, 100%-122px)`) — 모달·인트로·점검 패널·메뉴·컨텍스트 바·리뷰 카드가 떠 있을 때 자동 숨김. 표시 쿨다운 14게임초 · ✕ 닫기 쿨다운 50게임초.
- 원터치 해결 → `m66Hire(role,key)` (실제 `hireStaff`) / `m66RepairNow()` (고장 인스턴스 `ready` 복구 + repair 잡 정리). 해결 직후 `pending[key]` 등록 → `m66EvalPending()` 이 실제 병목 감소(`dirty`/`waitServe`/`waitFront`/`broken` 카운트 감소)를 확인하면 즉시:
  - 칭찬 토스트 `showToast()` · SFX `AudioFX.play('fanfare')` (OpenAssets marimba 재사용) · 반짝 연출 `#m66SparkFx`(✨⭐ 7개, 0.95초)
  - 평판 요인 상향: clean +20(청결) → `"👍 좋아요! 청소 직원이 합류해서 평판이 올라갔어요 (+0.2★)"` · serve `wait+30·kind+8` → `"✨ 서빙 속도가 빨라졌어요! 손님 만족도가 쑥 올랐어요"` · front `wait+20·kind+12` · broken `grade+12·clean+8` → `"✨ 고장난 가구를 고쳤더니 손님 만족도가 쑥 올랐어요!"`
  - 실측 델타(★) 는 `repStars()` 변화량을 소수 1자리로 표시, `M66.praiseLog` 에 기록(`sfx`, `sparkle`, `audio` 포함).
- 중간 성취 칭찬: ① 새 리뷰가 3개 연속 ★4.0 이상이면 `"🌟 연속 고평점 리뷰 3개! 손님들이 반해요 — 지금 이 흐름 최고예요!"` (25게임초 쿨다운) ② `rollDay` 래핑 — 병목 없는 날 + `report.net >= 0` + `report.day >= 2` → `"🎉 병목 없이 하루 운영 성공! 오늘 호텔이 참 매끄러웠어요"` (2게임일 쿨다운).

## 2) 인재 시장(구인시장) 접근성 개선 (#14663) — `m40_extras.js` + `m66_retention_coaching.js`
- `[직원]` 창(`👷 직원 빠른 고용`) 상단 탭 바 `[빠른 고용] | [🤝 인재 시장]` (`role=tab`, `data-m66stab="quick"|"talent"`).
- 3단계 전: `🤝 인재 시장 🔒` 탭 유지 + 클릭 시 `showToast('3단계 달성 시 열려요!')`.
- 3단계 이상: 탭 클릭 → `closeModal()` + `__HA_M38__.openFA()` (인재 시장 모달 `🤝 인재 시장 · 매각 & 스카우트`). 기존 `⋯ 더보기 → 🤝 인재`·직원 모달 하단 `🤝 인재 시장` 버튼 유지.
- 3단계 달성 순간(`hookGoal(i===2)` 래핑): 목표 달성 모달 하단에 **`[🤝 인재 시장 바로 가기]`** (`#m66TalentGo`) 버튼 추가 + 모달을 닫으면 `#m66TalentToast` (`🎉 3단계 달성! 구인 시장이 열렸어요` + **`[🤝 인재 시장 바로 가기]`** `#m66TalentToastGo`) 9초 표시. 클릭 → 인재 시장 모달.

## 3) 전담 직원 4종 잠김 미리보기 카드 (#14678) — `m40_extras.js` · `m64_quests_and_topfloors.js`
- 시설 미보유 시 숨기지 않고 `🔒` 잠김 카드(`data-m66locked="<role>"` · `data-m40hire` 없음 → 고용 불가)로 미리 표시:
  - `🔒 바텐더 — 바 완공 시 열림` · `🔒 헬스장 관리 — 헬스장 완공 시 열림` · `🔒 DJ 호스트 — 댄스홀 완공 시 열림` · `🔒 라운지 매니저 — 스카이라운지 완공 시 열림`
- 시설 완공 시(**valid**) 기존처럼 즉시 고용 카드(바텐더 120 · 헬스장 관리 100 · DJ 호스트 150 · 라운지 매니저 180원, 퀘스트 무료 1명 0원 유지)로 전환. `[직원]` 도구 스트립(strip staff 모드)에도 `data-m66lockrole` 잠김 카드 추가(클릭 시 `🔒 OO 완공 시 열림` 토스트).
- 잠김 카드에는 `.m40-sq-main`·`<b>`·`<small>` 클래스 미사용 → 기존 m656 S6 문구 잘림 검사·m655 S5a `[data-m40hire]` 검사와 충돌 0.

## 4) 전 시설 현실 인테리어 방향·동선 재배치 (#14695·#14707) — `m46_extras.js` · `m64_quests_and_topfloors.js` · `m43_extras.js`
- 신규 건설·자동 배치·청사진 견적에만 적용 — **기존 세이브의 가구/벽/문은 강제 이동·파괴 0**.
- 고정 layout (연결성 `m43InteriorConnected`·문 앞 칸 reserve·벽 교차 0 보장):
  1. **식당(6×3)** — 중앙 통로(y=1 전체) · 통로를 사이에 두고 마주보는 테이블 `(4,0)↔(4,2)` + 입구쪽 테이블 `(0,0),(1,0)` · 남쪽 오픈 주방 카운터 `RES03(0,2~1,2)` + `RES04`,`RES05`,`RES07`. 회전(3×6)은 `m46RotLayout` 이 layout 을 90° 시계회전(`(x,y)→(H-1-y,x)`, rot+1).
  2. **바(5×3)** — 중앙 오픈 바 카운터 `BAR01(1,1~2,1)` · 카운터를 바라보는 스툴 `BAR02(1,2),(2,2)` · 동쪽 벽 술선반 `BAR03(4,0)`·네온 `BAR05(4,1)`.
  3. **헬스장(4×3)** — 가운데 스트레칭 매트 `GYM04(1,1~1,2)` · 모서리 사이클 `GYM02(0,0)`·거울벽 `GYM05(3,0~3,1)` · 사물함 `GYM06(0,1)`·정수기 `GYM07(0,2)`.
  4. **4F 몽글 댄스홀(6×3)** — 중앙 DJ 부스 `DH03(2,1~3,1)` · 바로 앞 중앙 댄스 플로어 `DH02(2,2~3,2)` · 가장자리 무대 `DH01(0,1~1,2)` · 정면 입구 통로 전체.
  5. **5F 구름 위 스카이라운지(6×3)** — 전망창 `SK01(0,0~1,0)` · 마주보는 구름 소파 `SK02(3,0~3,1, E)` ↔ `SK02(5,0~5,1, W)` 사이 별빛 티테이블 `SK03(4,0)` · 남쪽 구름 서비스 바 **`SK04(0,2~1,2)`**(신규 아이템, `skylounge_core`, 2×1, cap 1, comfort 18).
- `m43PresetLayout` 자동 배치 점수: 시설(식당·바·헬스장·댄스홀·스카이라운지·스파) 바닥 가구는 벽향 점수 대신 **중앙 거리 + 기존 가구 인접 밀집 패널티**로 통로·시선 확보(벽부착 아이템은 기존 벽 점수 유지).
- 검증 S4: 5개 시설 신규 건설 → 벽 교차 0 · 문 막힘 0 · 내부 연결 100% · 문=복도 쪽(y9) · 5종 모두 손님 실제 이용 `used ≥ 1` · 스크린샷 `screenshots/m66_facilities_layout.png`.

## 5) 리텐션 & 확장 티저 (#14762·#14778·#14722~#14754) — `m66_retention_coaching.js` · `m63_simple_ux.js`
- **오늘의 미션 3개 + 연속 출석 보너스** (`G.m66` — `snapshot/restore` 에 `s.m66` 포함, 구 세이브는 없는 필드 기본값으로 자동 호환):
  - HUD 칩 `#m66MissionChip` (`🎁 미션 0/3`, 우상단 `right:54px; top:6px`) + `⋯ 더보기 → 🎁 오늘의 미션` 진입.
  - 미션(매일 자동 3개): `손님 3명 맞이하기`(`stats.checkins` +3) · `리뷰 2개 받기`(`stats.reviewsTotal` +2) · 시설 보유 시 `시설 이용 2번` (served 합산 +2), 미보유 시 `방·가구에 투자하기 1회`(`daily.capex` +1). 기준값은 그날 첫 생성 시점 스냅샷.
  - 연속 출석: 오늘 첫 출석 체크 시 `보너스 = min(50, 10 × 연속일수)` 원 즉시 지급(전날 출석 시 연속 +1, 끊기면 1일차). 최고 연속·누적 일수 표시. 3개 모두 완료 시 `🎁 오늘의 미션 완성 보상 받기 (+30원)`.
- **DM소프트 확장 유니버스 티저 카드** — `⋯ 더보기 → 🗺️ 다음 이야기` (`#m63MoreMenu [data-m63="roadmap"]` → `m66OpenRoadmap`):
  - 1단계 `나홀로 호텔 키우기` *(플레이 중)* · 2단계 `2호점 (해변 리조트·료칸)` — `🔒 추후 업데이트 예정 · ★4.0 해금` · 3단계 `나홀로 귀여운 게임회사 키우기` — `🔒 추후 업데이트 예정 · 2단계 ★4.0 해금` · 4단계 `나홀로 귀여운 관광지 키우기` — `🔒 추후 업데이트 예정 · 3단계 ★4.0 해금`
  - 하단: `모든 단계는 하나의 통합 지갑으로 연결돼 나중에 '나홀로 귀여운 도시 키우기'로 확장돼요!`
  - 2~4단계는 버튼·링크 없는 잠김 행(클릭 무반응 = 미구현 진입 차단). 현재 평점(★x.x) 표시.
- `⋯ 더보기` 메뉴 항목 2개 추가(`🎁 오늘의 미션`, `🗺️ 다음 이야기`) + 짧은 화면(384×369)에서 메뉴가 넘치면 4px부터 스크롤되도록 `m63OpenMore` 보정.

## 공개 API `window.__HA_M66__`
`stats() · resetStats() · counts() · diagnose() · coachState() · tick() · act(key) · hire(role,key) · repairNow() · praiseLog() · lastPraise() · lastMid() · pending() · resetRun() · busy() · openMissions() · missionsInfo() · claimAttend() · claimMissionAll() · openRoadmap() · showTalentToast() · gotoTalent() · quoteInfo(key,rect) · layoutDebug(key,rect,opts)`

## 테스트 하네스 메모
- 구 회귀 테스트 `BUILD` 상수를 `M6.6.0` 으로 동기화(`m656_title_ux_qa.py` 의 `introBusy64` 토큰은 `BUILD in m64` 로 일반화). `m655_commit_failclosed_qa.py` 의 시설 퀘스트 확정 모달 대기만 350ms 고정 → 최대 1.8s 폴링으로 바꿈(헤드리스에서 층 전환+모달이 855ms 까지 걸리는 경우 대비 · 단언 동일).
- `m64_topfloors_and_quests_qa.py` S2 `use1.modal`·S3 확정 모달은 실시간 틱 경계에 따라 드물게 흔들리는 기존 레이스가 있어 재실행으로 PASS 확인.
- `m42_overlap_audit.py` 의 `ctxBar x inspectPanel` 도 실시간 상태(고장·미완성 구역 수)에 따라 달라지는 기존 변동성(직전 빌드에서도 동일 재현) → 0건 PASS 확인.


---

## ★ 마무리 단계 긴급 추가 반영 (동명님 실기기 #14875 · #14913 · #14925 · #14960 · #14972 · #15081)

### 1) [P1] 방 추천 슬롯 off-by-one — 복도 위·왼쪽 빈 땅 차단 (#14875 · #14913)
- `m63_simple_ux.js` `m63NextRoomCandidates` 스캔 시작 `minX = cz.x1 - 5`, `minY = cz.y1 - 5` (기존 -4 는 4×4 방 flush 조건 dx==2/dy==2 와 맞지 않아 위·왼쪽 후보 0개). 전 층(1F~5F) 공통 적용.
- 후보 선택에 방향 다양화 추가: 최고점 1개 + **다른 방향(위/아래/좌/우) 1개** + 나머지 점수순 → 복도 아래 자리만 몰리지 않고 위쪽(`y2 = cz.y1-2`) 자리도 추천 슬롯으로 표시.
- `m63NextRoomCandidates` 결과를 상태(층·seq·zone/inst 수·stage·avoid) 키로 메모이즈(`M63.ncCache`) → 슬롯 재계산 52ms→6ms.

### 2) 2F~5F 복도 연장 슬롯 (#14913)
- `m63ActiveSlots` 상층(f>=1) 분기: 청사진 방을 다 지으면(`baseRoomLeft === 0`) 1F 처럼 `corridor_ext`(복도 연장) 슬롯 + 추천 방 후보 2개를 계속 내준다(기존엔 1F 만). 2F에서 2탭 건설 → 복도 4..19 → 4..24 (+5칸) 실제 확장 확인.

### 3) [P1] 전담 직원 4종 투명인간 수정 (#14925)
- 원인: 아틀라스에 `staff:reception|cleaner|builder|repair|server` 만 존재 → `bartender·gymkeeper·dj·loungemgr` 키 미존재 → 본체 미렌더 + `🍸` 등 작업 이모지만 표시.
- `m3_view.js`: `STAFF_SPRITE_ROLE = { chef:'server', bartender:'reception', gymkeeper:'cleaner', dj:'builder', loungemgr:'reception' }` + `staffSpriteRole()` 적용.
- 안전 폴백: `charFrameKey`·`blitKey` 모두 없는 `staff:*` 키 → `staff:reception:0:*` 로 폴백.
- QA용 `M3_CHAR_DRAW/OK/MISS` 카운터 + `__HA_VIEW3D__.charDrawStats()` / `resetCharDraw()` / `staffSpriteRole()` 공개. S4에서 6역할(bartender/gymkeeper/dj/loungemgr/chef/server) 모두 `FR[key]` 존재 + draw>0 + miss 0 검증.
- `m52_extras.js` `m52BuildFrame`: 다른 층 손님의 포즈·💤 오버레이가 현재 층에 둥둥 뜨지 않게 `__HA_M61__.isOnActive(g)` 로 스킵(층 불일치 0).

### 4) 4F 구버전 노란 힌트 박스 제거 (#15081)
- `m3_view.js`: `_m611ShowHint = (!G.zones.length && !G.instances.length)` — 상층에 복도·시설·방 구역이 하나라도 있으면 `🛏️ N층 객실/복도를 지어 보세요` 힌트 미표시(청사진 슬롯이 안내). S4b에서 4F(hint null) 검증.

### 5) 2줄 토스트 y 클램프 (#14875 · #14913)
- `m66ToastClamp`: 토스트 표시 시 HUD(#m62Hud)·경고띠(#alertStrip)·미션 칩(#m66MissionChip)·리뷰 카드(#m62ReviewCard)·코칭 카드(#m66Coach)와 가로로 겹치는 것들의 bottom+4px 아래로 top 클램프(최대 뷰포트 55%). MutationObserver + 330ms 틱 + 코칭 표시/숨김 시 호출. 2줄 스택(m612-stack) 포함 겹침 0px.

### 6) ⭐ 평점 올리기 모달 결론형 단순화 (#14960 · #14972)
- 제목 `⭐ 평점 올리기`. 수학/공식 문구(`가중평균 87.5` · `15%씩` · `(25%)` · `가장 약한 …`) 전부 제거.
- 상단 한 줄 `지금 3.89★ → 목표 4.5★` + `가장 급한 곳: 시설등급`.
- 5요소 카드(이모지·항목명·점수·한 줄 안내·우측 알약 버튼, 최약 항목 `★급해요` 하이라이트 · `data-m63ratekey`):
  - 🧹 청결 / 방이 깨끗하면 올라가요 / [직원]
  - 🛎️ 대기시간 / 체크인이 빠르면 올라가요 / [직원]
  - 🛏️ 시설등급 / 가구·시설을 높이면 올라가요 / [업그레이드]
  - 😊 직원친절 / 식당·바 직원이 도우면 올라가요 / [직원]
  - 💰 가격만족 / 적정 가격을 유지하면 올라가요
- 기존 동작 유지: [직원]→직원 빠른 고용 · [업그레이드]→업그레이드 확인 · 가장 약한 항목 하이라이트. `info.weakestKey` 추가.

### 7) UI 톤 정리 (#14972)
- 오늘의 미션: 출석 완료/힌트/노트 짧게(`3개 모두 완료 → +30원`, `🔄 매일 새로 · 🔥 연속 출석 최대 +50원`), 미션 행 중복 숫자 제거.
- 다음 이야기: 리드 `DM소프트 유니버스 · 지금 ★3.0 → 다음 ★4.0`, 각 단계 한 줄 아이콘 요약, 푸터 `💳 하나의 통합 지갑으로 연결 — 나중에 '나홀로 귀여운 도시 키우기'로 확장!`, 안내 `🔒 2~4단계 추후 업데이트 예정 · 지금은 ★4.0 목표!`.
- 직원 잠김 카드: `준비 중` 태그 제거(🔒 바텐더 · 바 완공 시 열림).

### 8) 테스트 (tests/m66_dopamine_ux_qa.py)
- S0 토큰 확장(p1_staff_sprite · rating_guide_simple · toast_clamp · room_scan_minus5 · upper_hint_hidden).
- S4: 6역할 스프라이트 프레임/드로우/미스 검증 + 미존재 staff 키 폴백 검증.
- **S4b 신규**: 2F 청사진 방 2개 후 ① 복도 위쪽(y2=5) 추천 방 슬롯 + ② 복도 연장 슬롯 → 2탭 건설 → 공유 벽 1장(dy=2, 벽 3+문 1) · 문 복도 연결 · 문 앞 막힘 0 · 내부 연결 100% · 복도→문→침대 BFS 동선 · **실제 자연 입실 체크인 → 새 2F 방(roomUid) 배정 → 2F에서 inRoom 도착** · 2F 복도 연장 2탭(+5칸) · 4F 힌트 미표시 · 평점 모달(제목·문구 0·5카드·버튼·최약 하이라이트·[직원]→직원 창) · 2줄 토스트 클램프(겹침 0px).
- S5 문구 토큰 갱신(통합 지갑 푸터). S0~S6 + S4b 전부 ALL PASS.

---

## 배포·릴리스 기록 (2026-12-30)
- 미니앱 `e087ab6f-3c6d-45a4-9a25-108b85a9c105` 업데이트: 페이지 + 19파일 · 상태값 166키 그대로(누락 0 · 삭제 0 · added 0 · 내용 동일(omit 마커 경로만 상이))
- `mini-app pull` md5 `58b9ad99087d2ed1f8ee2b110cf9e8a3` = 로컬 index.html md5 일치
- GitHub main `1cbbd7a24938c0537f7de9d936a6d79c8bf27634` 푸시 완료
- GitHub Release `v6.6.0` (id 503555283): `hotel-architect-m660-runnable.zip` 3,833,979 bytes · 20파일 · sha256 `90a6dd612ef7bb31a2fc143d6e0c0d5b04a5e246b06cd0733a01e3bee544e9bc` · 재다운로드 HTTP 200 일치
- 검증: m66 (S0~S6+S4b) ALL PASS · m656 ALL PASS · m655 ALL PASS · m64 ALL PASS · verify_m1 18/18 · m42 173상태 0건 · ui_smoke PASS
- 스크린샷: `screenshots/m66_coaching_and_staff_tabs.png` · `screenshots/m66_facilities_layout.png` · `screenshots/m66_missions_and_roadmap_teaser.png`

---

## 배포·릴리스 기록 — M6.6.1 (2026-12-30)
- 미니앱 `e087ab6f-3c6d-45a4-9a25-108b85a9c105` 업데이트: 페이지 + 19파일(20파일) · 저장값 166키 그대로(누락 0 · 삭제 0 · 키 집합 동일)
- `mini-app pull` md5 `c2acbd5eaf70042755b2f5892e8b7407` = 로컬 `mini-apps/hotel-tycoon/index.html` md5 일치
- GitHub main `9d0c73c9f6bd3bd009a4ad8adb2e3aec8beca194` 푸시 완료 · tag `v6.6.1`
- GitHub Release `v6.6.1` (id 503656095): `hotel-architect-m661-runnable.zip` 3,886,175 bytes · 20파일 · sha256 `1fe4972b6f224ab12cd2949f85150c10a99fe90efc39f67f48d0a0303ac1f2f3` · 재다운로드 HTTP 200 일치
- 검증: `tests/m661_p1_and_visuals_qa.py` S0~S5 ALL PASS · m66 (S0~S6+S4b) ALL PASS · m656 ALL PASS · m655 ALL PASS · verify_m1 18/18 · m42 173상태 0건
- 참고: m655 S5b 계약비 차감 검증이 영업 수입에 흔들리지 않게 입실 정지·손님 0 가드 추가(테스트만 수정) · m42 mini(384×369) 대응 — `m66PlaceCoach` 는 뷰포트 높이 <520 에서 기존 고정 위치 유지, `m66ToastClamp` 에 하단 바 상한 추가
- 스크린샷: `screenshots/m661_talent_market_portraits.png` · `screenshots/m661_5f_skylounge_night.png` · `screenshots/m661_ui_overlap_free.png`
