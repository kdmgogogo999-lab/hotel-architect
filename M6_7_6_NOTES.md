# M6.7.6 — 「나홀로 호텔 키우기」 ✨ 1호점 '1일차' 배지 교체 + 💰 출석 보상 즉시 잔액 동기화

- 요청:
  - 동명님 `#18348` — *"1호점 달력으로 하지 말고 1일차로 하는 거 아니야?"* (Android/Chrome 노토 이모지 `📅` 에 **`July 17`** 이 크게 그려져 날짜로 오해)
  - 셋톡 P2 `#621 [뮤즈]` · `#622 [GPT]` — 출석 보상 `+1,000원` 직후 타이틀 **호텔 슬롯 카드 잔액**이 reload 전까지 옛 금액(예: `75,593원`)으로 남아 HUD(`76,593원`)와 어긋남
  - 동명님 추가 확인 `#18366` — *"7일차 되면 다시 1일차로 다시 리셋"*
- 대상: 1호점 호텔(스토어 배포판). `city_v2/`·비공개 테스트 미니앱 `ef786345-…`·`data/expert_90_rubric.md` 무접촉.
- 유지: `CITY_PUBLIC_ENABLED = false` · 타이틀 저장 안내 `💾 원활한 게임 저장을 위해 미니앱에 받아서 플레이하세요` · `🎉 EVENT` 배너(`#m674EventBanner`) · `🏆 랭킹/인증`(`#m674TitleBtn`) · `🆕 업데이트 소식`(최신 `v6.7.6` 추가 · `v6.7.5` 는 `latest:false`) · 저장 키 `ha_*` 170/170 불변(새 키 0) · `BUILD=M6.7.6`.

## 원인 규명
1. **달력 이모지** — `m2_parts/m674_attendance.js` 의 출석판 헤더(`📅 주간 출석 도장`) · 8번째 요약 칸(`1주차 📅 매일 +1,000`) · 확인 모달 상단 아이콘(`📅`) · 모달 헤더(`📅 출석 도장`) · 버튼(`📅 오늘 N일차 도장 찍기`) · 토스트가 `📅` 이모지를 썼다. Android/Chrome 노토 컬러 이모지에서 이 글리프가 **"July 17"** 달력 그림으로 크게 렌더돼 날짜처럼 보였다.
2. **슬롯 카드 잔액 지연** — `applyStamp()` 는 `G.cash` 를 올리고 `saveState(true)` 로 슬롯 `summary = { day, cash }` 를 저장한 뒤 `updateHud()` 만 호출했다. 타이틀 호텔 슬롯 카드(`#m34SlotList`)는 `m34RenderIntro()` 가 그리는데, 이 함수를 다시 부르지 않아 DOM 이 reload 전까지 옛 금액(또는 `새 호텔`) 그대로 남았다. `finishDraw()`(7일 완주 후 주차/일차 변경)도 같은 이유로 카드가 옛 표시로 남았다.

## 수정 ① — `m2_parts/m674_attendance.js` · 달력 이모지 제거 + `1일차` 커스텀 배지
| 위치 | 내용 |
|---|---|
| 출석판 헤더 | `📅 주간 출석 도장` → **`🎁 주간 출석 도장`** (모달 헤더 `📅 출석 도장` → `🎁 출석 도장`) |
| 8번째 요약 칸 | 이모지 span 제거 → 크림/코랄 그라데이션 둥근 배지 `.m674a-wkbadge` — **`1주차` / `7일 완주`** (7일 완주 상태면 `7일 완주` / `뽑기 열림`) · 텍스트만 |
| 확인 모달 상단 | `📅` 이모지 → **`1일차` ~ `7일차` + `DAY 1` ~ `DAY 7`** 커스텀 둥근 배지(`#m674AttConfirmEmoji.m674a-cf-badge`) + **도장(체크) SVG 아이콘**(`STAMP_SVG` · 원 + 체크, OS 이모지 글리프 편차 0) · 7일차는 `완주 · DAY 7` · `confirmBadgeHtml(day)` |
| 버튼·토스트 | `📅 오늘 N일차 도장 찍기` → `🎁 오늘 N일차 도장 찍기` · `📅 N일차 출석 도장! +1,000원` → `🎁 N일차 출석 도장! +1,000원` |
| 결과 | `m2_parts/m674_attendance.js` 내 `📅` **0건** (주석 포함) · 배지 스타일 `.m674a-cf-badge`(18px 라운드 · 크림/코랄 그라데이션 · 점선 도장 원) · `.m674a-wkbadge`(10px 라운드) |

## 수정 ② — `m674_attendance.js` + `m34_extras.js` · HUD ↔ 호텔 슬롯 카드 잔액 즉시 동기화
| 항목 | 내용 |
|---|---|
| 공용 함수 | `refreshBalanceUi()` **한 함수**가 `updateHud()`(HUD `#moneyPill`) 와 `__HA_M34__.refreshIntro()`(타이틀 호텔 슬롯 카드 `#m34SlotList` · `m34RenderIntro`)를 같은 시점에 호출 |
| 호출 지점 | `applyStamp()` 저장 직후 · `finishDraw()` 저장 직후 (7일 완주 후 주차/일차 표시도 즉시 갱신) |
| m34 공개 | `window.__HA_M34__.refreshIntro` — 클로저의 `m34RenderIntro` 를 **동적으로** 호출(다른 파트가 감싼 래퍼 유지) · 타이틀을 열지 않고 슬롯 카드만 다시 그림 · 기존 위임 클릭(`#m34Intro`) 무영향 |
| 결과 | `[적용하기]` 탭 직후 **reload 없이** HUD `💰 76,593` = 슬롯 카드 `N일차 · 76,593원` = `G.cash` 동시 일치 · 새 저장 키 0 |

## 수정 ③ — `#18366` "7일차 되면 다시 1일차로 다시 리셋" 검증 (수정 불요 · 누락 0)
`finishDraw()` 는 뽑기 종료 시 `week+1 · day 0 · dates [] · drawReady false`(· `lastStampDate` 는 완주한 날 유지 → 같은 날 중복 차단)로 저장하고 `refreshBalanceUi()` 로 카드까지 즉시 갱신한다. QA **S3** 로 확인한 동작:
- 7일차 도장(`applyStamp(7)`) → `drawReady=true` · 모달 `🎰 랜덤 직원 뽑기` · 요약 배지 `7일 완주` / `뽑기 열림` → 뽑기 → 종료 → **`week=2 · day=0 · dates=[] · drawReady=false`** · 직원 +1명 · `totals {stamps:7, weeks:1, draws:1}` · `lastDraw` 보존
- 리셋 직후 UI: 주차 라벨 **`2주차 · 0/7일`**(모달·인라인) · 8번째 요약 칸 **`2주차` / `7일 완주`** · 1일차 칸 완료 해제(`🎁 +1,000`, 도장 없음) · 7일차 완료 해제 · 버튼 `🎉 완주 완료! 내일부터 새 주차 도장`(비활성) · 문구 `🎉 이번 주 완주! 새 주차 도장은 내일부터 찍을 수 있어요` · 배너 `오늘 완료 · 내일 또 와요!`
- 멈춤 없음: 리셋 후 `draw()` → `{ok:false, reason:'notReady'}` · 완주한 날 `applyStamp(1)` → `{ok:false, reason:'already'}`(1일 1회 규칙)
- `reload`(같은 날) → `week=2 · day=0 · drawReady=false · lastStampDate` 유지 · `lastDraw`·직원 +1 유지 · 인라인 `2주차 · 0/7일` · 요약 배지 `2주차` · 1일차 아직 잠김 · 배너 `오늘 완료`
- 다음 날(`2027-01-08`) → 1일차 칸 **버튼(`1일 · 오늘 👆 +1,000`)** · 배너 `오늘 가능` → 확인 모달 배지 **`1일차` / `DAY 1`** · `현금 +1,000원` → `[적용하기]` → **`week=2 · day=1`** · `+1,000원` · HUD = 슬롯 카드 동시 일치 · 인라인 `2주차 · 1/7일` · `reload` 후에도 `2주차 1일차` 유지

## 소식·버전
- `m2_parts/m673_patch_notes.js`: 최신 `v6.7.6` 추가 — `✨ 달력 대신 깔끔한 '1일차' 배지로 변경했어요` · `💰 출석 보상 적용 즉시 호텔 목록 잔액도 바로 갱신됩니다` · `🎟️ 7일 완주하면 다음 주 1일차부터 다시 시작!` (📅 미사용 · v6.7.5·v6.7.4 항목의 📅 도 ✨ 로 정리)
- `build_m3.py`·`m2_parts/m3_ui_extra.js`·`m2_parts/m3_view.js`·`m674_ranking.js`·`m674_attendance.js`·`m673_patch_notes.js` → `M6.7.6`.
- `README.md`·`ROADMAP.md` 최신 빌드 갱신.

## QA — `tests/m676_day_badge_sync_qa.py` S0~S3 ALL PASS
- **S0 정적**: `BUILD=M6.7.6`·`data-build-end="M6.7.6"` · 파트 `var B = 'M6.7.6'` · **`m674_attendance.js` 내 `📅` 0건** · 배지 토큰(`m674a-cf-badge`·`m674a-cf-ico`·`m674a-cf-day`·`m674a-cf-en`·`confirmBadgeHtml`·`STAMP_SVG`·`m674a-wkbadge`·`7일 완주`·`뽑기 열림`) · 옛 `m674a-cf-emoji` 0 · `refreshBalanceUi()` 정의 + 호출 3곳 · `__HA_M34__.refreshIntro` · v6.7.6 소식(최신) + `v6.7.5 latest:false` + v6.7.6 항목 📅 0 · `alert/confirm/prompt` 0 · 개인정보 0 · 스포일러 0 · 클린 스캔 **23파일 0건**(`data/m676_store_clean_scan.json`) · `CITY_PUBLIC_ENABLED=false` · `index.html` 3.8MB 이하 · 문서 3종.
- **S1 타이틀 384×824**: 헤더 `🎁 주간 출석 도장` · 인라인 전체 `📅` 0건 · `July` 0건 · 8번째 칸 = `1주차` / `7일 완주`(텍스트만, 이모지 span 0, 그라데이션 둥근 배지 44×29px, 잘림 0) · 7개 도장 칸 터치 ≥44px·잘림 0·서로 겹침 0px · 출석판 ↔ 제목/슬롯/시작버튼/배너/저장안내/저작권/칩 겹침 0px · EVENT 배너 바로 위 유지(`오늘 가능`) · 카드 스크롤 0 · 화면 안 · 스크린샷 `screenshots/m676_title_no_july17.png`.
- **S2 확인 모달·동기화**: 1일차 칸 실제 포인터 탭 → 모달 `1일차` / `DAY 1`(배지 108×45px · 18px 라운드 · 그라데이션 · 도장 SVG 1개) · 모달 전체 `📅` 0건 · 문구 `지금 선택한 호텔('나의 첫 호텔')에 적용할까요?` · `현금 +1,000원` · **3초 유지** · 스크린샷 `screenshots/m676_confirm_day1_badge.png` → `[적용하기]` **직후 60ms 안에** `💰 4,000` HUD = `1일차 · 4,000원` 슬롯 카드 = `G.cash 4,000` (3,000 → 4,000) · 1일차 도장·배너 `오늘 완료` 즉시 · reload 후 4,000/4,000 유지 → 다음 날 `2일차` / `DAY 2` 배지 → 적용 직후 HUD `💰 5,000` = 카드 `1일차 · 5,000원` = `G.cash 5,000`(진행 중 호텔에서도 카드가 옛 4,000원으로 남지 않음).
- **S3 7일 리셋(#18366)**: 위 「수정 ③」 항목 전부 검증(1~6일차 각 +1,000원 · 7일차 `7일차` / `완주 · DAY 7` 배지 · 뽑기 종료 리셋 · UI·요약 칸·1일차 수령 가능 상태·reload 유지·2주차 1일차 보상 후 HUD=카드 동기화).
- 회귀: `tests/verify_m1.py` **18/18** · `tests/m674_ranking_attendance_qa.py` **ALL PASS**(S1~S5 · 7일 완주·다음 주 리셋·reload) · `tests/m675_attendance_fix_qa.py` **ALL PASS**(S1~S3) · `tests/m673_patch_notes_qa.py` **ALL PASS**(S0~S4 · 최신 `v6.7.6` 소식) · 클린 스캔 23파일 0건.

## 스크린샷
| 파일 | 내용 |
|---|---|
| `screenshots/m676_title_no_july17.png` | 타이틀 384×824 — `📅 July 17` 없이 `🎁 주간 출석 도장` 헤더 · 8번째 요약 칸 `1주차` / `7일 완주` 커스텀 배지 · `🎉 EVENT` 배너(오늘 가능) · 저장 안내 유지(겹침 0px·잘림 0px) |
| `screenshots/m676_confirm_day1_badge.png` | 확인 모달 — 크림/코랄 둥근 배지 `1일차` / `DAY 1` + 도장(체크) 아이콘 · `지금 선택한 호텔('나의 첫 호텔')에 적용할까요?` · `보상 현금 +1,000원` · `[취소]/[적용하기]` |

## 배포·Release
- 미니앱 `e087ab6f-3c6d-45a4-9a25-108b85a9c105` `mini-app update` → `ok: updated`(page + 22 files · **170 saved values kept**) · 새 page seen `p4IerbzxtRaSaJRCLhanBBVx0M0vYh0zYiS7jkEvtjpA` → `mini-app pull` md5 **4e7e8427107d2f39e38d58882c30d178** 로컬과 일치 · 배포 페이지 `data-build-end="M6.7.6"` · `index.html` 3,642,045B · 출석 파트 `📅` 0건.
- 저장값 **170/170키** 이름·크기 전부 동일 보존(`data/m676_state_before_keys.json` ↔ `data/m676_state_after_keys.json` · missing 0 · new 0 · changed 0 · 3,031KB 동일) — 새 저장 키 0개.
- 배포 결과 안내: 열려 있던 스토어 초안은 이 변경을 담지 않아 제출이 거부된 상태 → 메인 에이전트가 스크린샷 검수 후 `mini-app store-draft start e087ab6f-…` 로 최신 초안을 열어야 함(`store-draft start` 는 이번 작업에서 실행하지 않음).
- GitHub `main` 커밋 **164f56a** 푸시(M6.7.6 관련만 스테이징 — `city_v2/`·`assets/openassets_factory_m684/` 등 다른 작업분 제외) · tag **v6.7.6** → 커밋 164f56a.
- Release **v6.7.6** https://github.com/kdmgogogo999-lab/hotel-architect/releases/tag/v6.7.6 (id 506056390) — asset `hotel-architect-m676-runnable.zip` 4,403,552B · 23파일 · sha256 `0c0cfd75be20b47bb19967e35a808f6f0262a2aaae542dd9e210b1bf5005fbab`(asset id 981426545, digest 일치) · 재다운로드 **HTTP 200**·sha256 일치·zip 무결·zip 내 `data-build-end="M6.7.6"`.
- (배포 절차 메모) `gh release create` 가 기존 릴리스 조회 단계에서 HTTP 403 을 내 `gh api -X POST …/releases` 로 생성 → `gh release edit --notes-file` · `gh release upload` 로 본문·asset 채움. `gh release upload` 는 출력 없이 성공(위 `gh release view` 로 확인).
- QA 보고서 `data/m676_report.json` · 클린 스캔 `data/m676_store_clean_scan.json`(23파일 0건).
- `mini-app store-draft start` 미실행(메인 에이전트 스크린샷 검수 후 오픈).
