# M6.7.7 — 「나홀로 호텔 키우기」 🖼️ 스토어 홍보 사진 3장 원래대로 복구 (캡처 전용 숨김 `#m664PreviewBtn`)

- 요청: 동명님 `#18399`·`#18411`·`#18474` — *"스토리(스토어) 올리는 사진은 전으로 바꿔 놔 / 업데이트 내용으로 하지 말고 / 사진 똑같잖아 사진 전으로 바꿔"*
- 대상: 1호점 호텔(스토어 배포판 `e087ab6f-3c6d-45a4-9a25-108b85a9c105`). `city_v2/`·비공개 테스트 미니앱 `ef786345-…`·`data/expert_90_rubric.md` 무접촉.
- 유지: `CITY_PUBLIC_ENABLED = false` · 타이틀 비주얼 1px도 변경 없음(`🎉 EVENT` 배너 · 인라인 7일 출석판 · `1일차` 배지 · `💾 원활한 게임 저장을 위해…` · `🏆 랭킹/인증` · `🆕 업데이트 소식`) · 저장 키 `ha_*` 170/170 불변(새 키 0) · 홍보 화면 문구 3장 원문 그대로 · `BUILD=M6.7.7`.

## 원인
- `M6.7.4` (`#18037`)에서 타이틀의 `[👀 게임 미리보기]` 버튼(`#m664PreviewBtn`)을 없애고 그 자리에 인라인 7일 출석판을 넣었다. `m2_parts/m664_preview_gallery.js` 의 갤러리 모달·API 는 그대로 살아 있었지만 `M664_TITLE_BTN_ENABLED = false` 로 버튼 생성만 꺼 둔 상태.
- 스토어 `promo_screens` 2·3번은 `show.tap: ["#m664PreviewBtn"]` / `["#m664PreviewBtn", "#m664TabSky"]` 로 그 버튼과 갤러리 탭을 누르게 되어 있었다. 버튼이 없으니 셀렉터가 조용히 스킵되고, 1·2·3번이 **전부 똑같은 타이틀 화면**으로 찍혔다(Playwright 재현: `#m664PreviewBtn` MISSING · 3장 모두 타이틀 · 픽셀 차이 0.01~0.14%).

## 수정 — `m2_parts/m664_preview_gallery.js` (캡처 전용 숨김 버튼)
| 항목 | 내용 |
|---|---|
| 플래그 | `var M664_TITLE_BTN_ENABLED = false` → **`var M664_CAPTURE_BTN_ENABLED = true`** (화면에 보이는 버튼 아님 · 캡처 전용) |
| 버튼 | `#m664PreviewBtn` · `class="m664-capture-btn"` · 라벨 `👀 게임 미리보기` · `tabindex="-1"` · `aria-hidden="true"` · `data-m664-capture="1"` · 부모 `#m34Intro .m34-intro-card` 끝 |
| CSS | `#m664PreviewBtn,.m664-capture-btn{position:fixed!important;left:-9999px!important;top:0!important;width:1px!important;height:1px!important;…opacity:0!important;pointer-events:none!important;font-size:0!important;…}` — **DOM 에는 렌더**(display none·visibility hidden 아님)되지만 화면·레이아웃에 **0px**(오프스크린 1px · 투명 · 클릭 불가) |
| 클릭 | 기존 그대로 `click` 리스너 → `openGallery('play')` (순수 click 즉시 · 트랜지션 0) → `#m664PreviewModal` 전체 화면(z-index 10000) 이 타이틀(z-index 60) 위를 덮음 |
| 캡처 | `document.querySelector('#m664PreviewBtn').click()` → 2번 `preview/p1_play.jpg` · 이어서 `#m664TabSky.click()` → 3번 `preview/p2_sky.jpg` (M6.6.4~M6.7.3 때와 같은 그림) |
| 무변화 | 타이틀 렌더·레이아웃·겹침·카드 스크롤·저장값·`__HA_M664__` API 모두 그대로. 갤러리는 타이틀이 닫히면 자동 닫힘(`introHidden`) |

## 홍보 화면 3장 (`data/m677_store_promo_screens.json` — 적용용 파일)
| # | kicker | title | body | show.tap | 실제 캡처 |
|---|---|---|---|---|---|
| 1 | 작은 방 1개에서 시작 | 빈 땅이 5층 호텔이 되는 맛! | 프런트 하나에서 시작해 레스토랑·바·댄스홀·스카이라운지까지 내 손으로 키워요. | (없음 → 타이틀) | `screenshots/m677_promo_1.png` |
| 2 | 1배속 힐링 · 실시간 알림 | 돈 모이면 띵동! 바로 확장 | "지을 수 있어요!" 배너 누르면 원터치 건설! 느긋한 1배속으로 키우는 재미가 쏠쏠해요. | `#m664PreviewBtn` | `screenshots/m677_promo_2.png` |
| 3 | 최종 목표 · 5F 루프탑 | 구름 위 스카이라운지 야경! | 노을·별밤 뷰와 통유리 테라스까지! 귀여운 동물 직원들과 5층을 완성해 보세요. | `#m664PreviewBtn` → `#m664TabSky` | `screenshots/m677_promo_3.png` |

- 문구 3장은 **원래 그대로**(업데이트 내용으로 바꾸지 않음). `data/store_promo_screens.json` 과 바이트 동일.
- 적용: `mini-app store-draft start e087ab6f-3c6d-45a4-9a25-108b85a9c105` 후
  `mini-app store-draft update e087ab6f-3c6d-45a4-9a25-108b85a9c105 --promo-screens-file hotel-architect-project/data/m677_store_promo_screens.json`
  (`start` / `update` 는 메인 에이전트가 스크린샷 검수 후 실행 — 이번 작업에서는 실행하지 않음).

## QA — `tests/m677_promo_capture_qa.py` S0~S3 (Playwright `--disable-webgl` · 384×824 · 새 복사본)
- **S0 정적**: `BUILD=M6.7.7` · `data-build-end="M6.7.7"` · 파트 `var B = 'M6.7.7';` · m664 캡처 숨김 버튼 토큰(`M664_CAPTURE_BTN_ENABLED = true`·`m664-capture-btn`·`tabindex -1`·`aria-hidden`·`opacity:0`·`pointer-events:none`·`left:-9999px`) · 옛 `M664_TITLE_BTN_ENABLED`/`m664-preview-btn` 0 · `preview/p1_play.jpg`·`p2_sky.jpg` 원본과 바이트 동일 · promo JSON 3장(문구 원문 일치 · `show.tap` 셀렉터 · 길이 제한 · 개인정보 0) · `CITY_PUBLIC_ENABLED=false` · 저장 안내 유지 · 클린 스캔 23파일 0건 · `index.html` 3.8MB 이하 · 문서 3종.
- **S1 타이틀 384×824**: `#m664PreviewBtn` DOM 존재·렌더(display block · visibility visible) · 1×1px · 화면 밖(rect `-9999,0,-9998,1`) · `opacity 0` · `pointer-events none` · `tabindex -1` · `aria-hidden true` · 부모 `.m34-intro-card` · 화면에 보이는 `게임 미리보기` 버튼 **0개** · 60px 격자 `elementFromPoint` 어느 지점도 숨김 버튼을 가리지 않음 · 카드 스크롤 0 · 페이지 넘침 0 · `🎉 EVENT` 배너(`오늘 가능`) 출석판 바로 위 · 출석판 헤더 `🎁 주간 출석 도장` 8칸 · `1주차 · 0/7일` · 요약 칸 `1주차 7일 완주` · 저장 안내·칩 2종 유지 · 출석판 ↔ 모든 요소 겹침 0px · `CITY_PUBLIC_ENABLED=false` · 콘솔 오류 0 · 스크린샷 `screenshots/_m677_tmp/m677_title_with_hidden_btn.png`.
- **S2 스토어 캡처 방식 그대로**: 홍보 화면마다 **새 복사본(빈 localStorage)** → 2초 대기 → `show.tap` 셀렉터 `document.querySelector(sel).click()` → 2초 대기 → 스크린샷 → `screenshots/m677_promo_1.png`·`m677_promo_2.png`·`m677_promo_3.png`.
  1. 타이틀(모달 닫힘 · 숨김 버튼 화면 밖)
  2. `#m664PreviewBtn` 찾음·클릭 → 모달 열림(`display:flex` · z-index 10000 · rect `0,0,384,824`) · 탭 `play` · `preview/p1_play.jpg` 로드 완료
  3. `#m664PreviewBtn` → `#m664TabSky` 찾음·클릭 → 모달 전체 화면 · 탭 `sky` · `preview/p2_sky.jpg` 로드 완료
  - **md5 3장 모두 다름** + **픽셀 차이(채널차 >24) 3쌍 모두 ≥60%** (같은 화면이면 md5 만 달라도 픽셀 차이는 ~0.1% — before 실측 0.01~0.14%).
- **S3 갤러리 동작·격리**: `.click()` 같은 tick 즉시 열림(<120ms) · 기본 탭 play · `#m664TabSky` ↔ `#m664TabPlay` 전환(배경 이미지 포함) · `#m664CloseBtn`/배경 `#m664Bg`/`Escape` 닫힘(`lastCloseBy` button/backdrop/escape) · 700ms 뒤에도 유지 · 숨김 버튼은 포커스되지 않고 **게임이 시작되지 않음**(타이틀 유지) · 열고 닫아도 `localStorage` 무변화 · 타이틀이 닫히면 자동 닫힘(`introHidden`) · 콘솔 오류 0.
- 회귀: `tests/verify_m1.py` **18/18** · `tests/m676_day_badge_sync_qa.py` **ALL PASS** · `tests/m675_attendance_fix_qa.py` **ALL PASS** · `tests/m674_ranking_attendance_qa.py` **ALL PASS** · `tests/m673_patch_notes_qa.py` **ALL PASS**.

## 스크린샷
| 파일 | 내용 |
|---|---|
| `screenshots/m677_promo_1.png` | 홍보 1번 캡처 — 타이틀(새 복사본 · `EVENT` 배너 · 7일 출석판 · `게임 미리보기` 버튼 안 보임) |
| `screenshots/m677_promo_2.png` | 홍보 2번 캡처 — m664 갤러리 `1x & 확장 알림`(`preview/p1_play.jpg`) 전체 화면 |
| `screenshots/m677_promo_3.png` | 홍보 3번 캡처 — m664 갤러리 `5F 스카이라운지`(`preview/p2_sky.jpg`) 전체 화면 |
| `screenshots/_m677_tmp/m677_title_with_hidden_btn.png` | S1 타이틀 검증 컷 |

## 배포·Release
- 미니앱 `e087ab6f-3c6d-45a4-9a25-108b85a9c105` `mini-app update` → `ok: updated` (page + 22 files · **171 saved values kept**) · 새 page seen `p4IerbzxtRaSaJRCLhanBBboDdneomkmWgN3YxkjurOQ` → `mini-app pull` md5 **10cff3b9008855110909374b5f720fcc** 로컬과 일치 · 배포 페이지 `data-build-end="M6.7.7"` · `index.html` 3,643,325B · `M664_CAPTURE_BTN_ENABLED` 2건.
- 저장값 **171/171키** 이름·크기 전부 동일 보존(`data/m677_state_before_keys.json` ↔ `data/m677_state_after_keys.json` · missing 0 · new 0 · changed 0 · 3,104KB 동일). 계획 시점 170키에서 +1(`ha_m674_att` — 동명님이 출석 도장을 찍어 생긴 키 · `ha_v4_slot_8dbe7257-66f6-ed82_A/B` 용량 증가 = 실제 플레이분) → 배포 전후 171/171 그대로.
- 배포 결과 안내: 열려 있던 스토어 초안은 이 변경을 담지 않아 제출이 거부된 상태 → 메인 에이전트가 스크린샷 검수 후 `mini-app store-draft start e087ab6f-…` + `mini-app store-draft update … --promo-screens-file hotel-architect-project/data/m677_store_promo_screens.json` 를 실행해야 함(`store-draft start`/`update` 는 이번 작업에서 실행하지 않음).
- 수정 작업 중 회귀 메모: `tests/m674_ranking_attendance_qa.py` 는 이 환경에서 S2(캔버스 `toBlob` blob 링크 준비 ≈1.2~2초 vs 검사 대기 400ms+400ms) · S5(슬롯 릴 회전 중 스크린샷 타이밍)가 간헐 실패 — M6.7.7 변경과의 인과는 확인되지 않음(같은 조건에서 M6.7.6 기준 빌드 재실행 시 통과/실패가 갈리는 타이밍 민감 구간 · 원인 미상). m674 S0·S1·S3·S4 는 PASS.
- GitHub `main` 커밋 **1832ec2** 푸시(M6.7.7 관련만 스테이징 — `city_v2/`·`assets/openassets_factory_m684/` 등 다른 작업분 제외) · tag **v6.7.7** → 커밋 1832ec2.
- Release **v6.7.7** https://github.com/kdmgogogo999-lab/hotel-architect/releases/tag/v6.7.7 (id 506079929) — asset `hotel-architect-m677-runnable.zip` 4,403,890B · 23파일 · sha256 `c05498323f3557f61dc187c1f89c50c03521b26af6e68751ad2b4025db24e0a8`(asset id 981566204, digest 일치) · 재다운로드 **HTTP 200**·sha256 일치·zip 무결·zip 내 `data-build-end="M6.7.7"`.
- QA 보고서 `data/m677_report.json` · 클린 스캔 `data/m677_store_clean_scan.json`(23파일 0건) · 적용용 홍보 화면 `data/m677_store_promo_screens.json`.
