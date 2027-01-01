M6.7.7 — 🖼️ **스토어 홍보 사진 3장 원래대로 복구** (캡처 전용 숨김 `#m664PreviewBtn`)

동명님 `#18399`·`#18411`·`#18474` — *"스토리(스토어) 올리는 사진은 전으로 바꿔 놔 / 업데이트 내용으로 하지 말고 / 사진 똑같잖아 사진 전으로 바꿔"*

- **원인**: M6.7.4(`#18037`)에서 타이틀 `[👀 게임 미리보기]` 버튼(`#m664PreviewBtn`)을 없애자, 스토어 `promo_screens` 2·3번의 `show.tap` 셀렉터(`#m664PreviewBtn`·`#m664TabSky`)가 아무것도 못 찾고 조용히 스킵되어 **1·2·3번이 전부 똑같은 타이틀 화면**으로 찍혔다.
- **수정** `m2_parts/m664_preview_gallery.js`: `M664_TITLE_BTN_ENABLED = false` → **`M664_CAPTURE_BTN_ENABLED = true`** — `#m664PreviewBtn` 을 **캡처 전용 숨김 버튼**(`class="m664-capture-btn"` · `position:fixed;left:-9999px;width:1px;height:1px;opacity:0;pointer-events:none;font-size:0` · `tabindex="-1"` · `aria-hidden="true"` · 부모 `#m34Intro .m34-intro-card`)으로 DOM 에 렌더 → 화면·레이아웃 **0px**.
- **캡처 흐름**: `document.querySelector('#m664PreviewBtn').click()` → 순수 click 즉시 `#m664PreviewModal` 전체 화면(z-index 10000)이 타이틀(z-index 60) 위로 열림 → `#m664TabSky` → `preview/p2_sky.jpg`.
- **홍보 화면 3장**(문구는 원래 그대로 · 업데이트 내용 아님) — `data/m677_store_promo_screens.json`
  1. `작은 방 1개에서 시작` · **빈 땅이 5층 호텔이 되는 맛!** → 타이틀 화면 (`screenshots/m677_promo_1.png`)
  2. `1배속 힐링 · 실시간 알림` · **돈 모이면 띵동! 바로 확장** → `#m664PreviewBtn` = 1x & 확장 알림 `preview/p1_play.jpg` (`screenshots/m677_promo_2.png`)
  3. `최종 목표 · 5F 루프탑` · **구름 위 스카이라운지 야경!** → `#m664PreviewBtn` → `#m664TabSky` = 5F 스카이라운지 `preview/p2_sky.jpg` (`screenshots/m677_promo_3.png`)
- **타이틀 비주얼 1px도 변경 없음**: `🎉 EVENT` 배너 · 인라인 7일 출석판(`1주차 · 0/7일` / `1주차 7일 완주`) · `💾 원활한 게임 저장을 위해…` · `🏆 랭킹/인증` · `🆕 업데이트 소식` 그대로 · 화면에 보이는 `게임 미리보기` 버튼 0개 · `CITY_PUBLIC_ENABLED=false` · 새 저장 키 0 · 인게임 `🆕 업데이트 소식` 최신은 `v6.7.6` 그대로(게임 안 변화 없음).
- **검증** `tests/m677_promo_capture_qa.py` S0~S3 ALL PASS (Playwright `--disable-webgl` · 384×824 · 새 복사본) — 스토어 캡처 방식 그대로 3장 실캡처: **md5 3장 모두 다름 + 픽셀 차이 3쌍 모두 ≥60%(실측 90.1 / 92.1 / 90.1%)** · 2·3번 모달이 화면 전체(0,0,384,824) 덮음 · `.click()` 즉시 열림(1ms) · 탭 전환·닫기·Escape·배경 닫힘·자동 닫힘·저장값 무변화.
- **회귀**: `tests/verify_m1.py` 18/18 · `tests/m676_day_badge_sync_qa.py` ALL PASS · `tests/m675_attendance_fix_qa.py` ALL PASS · `tests/m673_patch_notes_qa.py` ALL PASS · 클린 스캔 23파일 0건.
- **배포**: 미니앱 `e087ab6f-3c6d-45a4-9a25-108b85a9c105` `mini-app update` (page + 22 files · 171 saved values kept) → `pull` md5 `10cff3b9008855110909374b5f720fcc` 일치 · 저장값 171/171 보존 · `BUILD=M6.7.7`.
- **적용용 스토어 초안 파일**: `hotel-architect-project/data/m677_store_promo_screens.json` (`mini-app store-draft update e087ab6f-… --promo-screens-file hotel-architect-project/data/m677_store_promo_screens.json`).
- 노트: `M6_7_7_NOTES.md`
