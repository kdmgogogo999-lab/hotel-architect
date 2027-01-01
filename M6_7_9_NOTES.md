# M6.7.9 — 「나홀로 호텔 키우기」 📱 타이틀 하단 잘림 수정 (BUILD=M6.7.9)

- 요청: 동명님 `#18935` *"밑에가 좀짤렸어"* — 실기기 스크린샷(`attachments/2027-01-01/1000063248-2c7a6dbbda2f4f81bbd8c0186189052e.jpg`): 타이틀 카드에서 `🎁 주간 출석 도장` 5·6일차 `+1,000`, 7일차 `직원 뽑기`, `💾 저장 안내`·`ⓒ` 가 카드 하단 밖으로 잘림
- 대상: 1호점(스토어 배포판 `e087ab6f-3c6d-45a4-9a25-108b85a9c105`). `city_v2/` · 2호점 테스트 미니앱(`ef786345-…`) 무접촉 · 기존 저장값 **171/171키** 보존 · `CITY_PUBLIC_ENABLED = false` 유지 · M6.7.7 숨김 캡처 버튼(`#m664PreviewBtn` · 오프스크린 1px · opacity 0 · pointer-events none · tabindex -1 · aria-hidden) 유지 · 홍보 화면 JSON(`data/m677_store_promo_screens.json`) 무변경 · 새 저장 키 0.

## 원인 (2가지)
| # | 원인 | 실측 |
|---|---|---|
| ① | 타이틀 카드 내용이 실기기 인앱 뷰포트(약 **384×613** — 피클 상단 헤더·하단 탭 바 제외)보다 큼 | 호텔 1개 기준 내용 **약 729px**(세로 여백 8px·제목 29px·입력 40px·슬롯 46px·시작 버튼 50px·EVENT 배너 73px·출석판 167px·힌트 25px·저장 안내 25px …) vs 카드 `max-height:94vh` = **576px** → 153px 초과 → 5~7일차·저장 안내가 카드 아래로 잘림 |
| ② | `m3_33_toolbar.js` M3.3 터치 가드가 document `touchmove`에서 세로 스크롤을 `preventDefault` | 허용 목록이 `.sheet-grid, .modal-body, .inspect-panel, .ha-diag-card, #haDiagText` 뿐 → `.m34-intro-card`(타이틀 카드) 안에서 손가락으로 스와이프해도 스크롤이 전혀 되지 않아 잘린 부분을 볼 방법이 없었음 (CDP 터치 스와이프 실측: 수정 전 scrollTop 0 → 수정 후 164) |

## 수정 — ① 타이틀 압축 (한 화면에 다 들어오게)
| 영역 | 파일 | 전 → 후 |
|---|---|---|
| 카드 | `m2_parts/m3_style_extra.css` | padding 14/14/10→**10/12/8** · gap 8→**5** · border-radius 26→24 · `-webkit-overflow-scrolling:touch` · `scrollbar-width:none` |
| 인트로 래퍼 | 〃 | padding 12/14→**10/12** · `touch-action: none`→**`manipulation`**(카드 `pan-y` 유지) |
| DM소프트 | 〃 | 10.5px·padding 3/12 → **9.5px·2/10** (23→17.4px) |
| 제목 | 〃 | 29px/1.12 → **24px/1.08** (32.5→25.9px) |
| 환영 문구 | 〃 | 12.5px/1.55 → **11.5px/1.32** (38.7→30.3px) |
| 내 호텔 박스 | 〃 | padding 9/9/8→**6/8/6** · gap 6→**4** · radius 16→14 |
| 이름 입력·저장 | 〃 | 40→**32px** (font 14→13 / 12→11.5) |
| 호텔 슬롯 | 〃 | 46→**40px**(padding 4/4/4/8→2/3/2/7 · gap 5→4 · 이름 13→12px · 요약 10→9.5px) · 시작/이어하기 34→**30px** · 휴지통 34→**30px**(min-width 32→28) · `사용 중` 8.5→8px |
| 호텔 목록 | 〃 | max-height 132→**88px**(4개부터 목록 내부 스크롤 · 터치 가드 허용) |
| 삭제된 호텔 | 〃 | 36→**28px** (font 11.5→11) |
| + 새 호텔 시작하기 | 〃 | 50→**42px** (font 20→17 · radius 16→14 · 그림자 4px→3px) |
| ⓒ 저작권 | 〃 | 9.5px·padding-top 2 → **9px·0** |
| 🎉 EVENT 배너 | `m2_parts/m674_attendance.js` | padding 8/10/8→**5/10/6** · gap 3→**1** · radius 16→14 · chip 11→10px · status 10→9.5px · main 14.5→**12.5px** · sub 11.5→**10px** (**73→56.3px**, 터치 44px+ 유지 · 문구 3종 그대로) |
| 🎁 주간 출석 도장(인라인) | 〃 | padding 8/8/7→**5/6/5** · gap 5→**3** · radius 16→14 · 헤더 14→12.5px · 주차 약칭 9.5→9px(padding 2/7→1/6) · 메시지 9.5→9px · 그리드 gap 5→**4** · **칸 50~53→45px**(`#m674AttInline .m674a-cell` · 터치 44px+ 유지) · 도장 26→**21px** · 아이콘 17→15px · 요일 8.5→8px · 보상 8px 유지 · 8번째 배지 `1주차`/`7일 완주` 13/8→12/7.5px — **모달 출석판은 기존 크기 그대로**(50px·56px) |
| 🏆 랭킹/인증 · 🆕 업데이트 소식 칩 | `m2_parts/m674_ranking.js` · `m2_parts/m673_patch_notes.js` | 24→**22px**(font 10.5→10 · padding 0/9→0/8) · top/left(right) 14→**9/12px** · `@media (max-height:520px)` top 10→**6px**(제목과 겹침 0.6→1.4px 여유) |
| 💾 저장 안내 | `m2_parts/m67_city_branch.js` | margin 6/4→**1/0** · font 10→**9.5px** · padding 5/8→3/8 · line-height 1.3→1.25 · radius 12→10 (**25→19.9px**) |
| 👆 더블탭 힌트 | `m2_parts/m3_style_extra.css` | 25→20.6px · **`@media (max-height:700px)` 에서 숨김**(인앱 실기기 높이에서 한 화면에 들어오도록 · 824에선 그대로 보임) |

## 수정 — ② 안전 스크롤 (잘림 절대 0)
- `m2_parts/m3_33_toolbar.js` M3.3 터치 가드의 세로 스크롤 허용 목록에 **`.m34-intro-card, .m34-slot-list, .m34-monthly-body, .m673-list, .m674a-body, .m674-body`** 추가 (페이지·캔버스 기본 스크롤 차단·핀치 차단·가로 스와이프 차단은 그대로).
- `.m34-intro-card` `overflow-y:auto; touch-action:pan-y; -webkit-overflow-scrolling:touch; overscroll-behavior-y:contain` 유지 · `.m34-intro` `touch-action: manipulation`.

## 실측 — 4개 뷰포트 + 실기기 추정 (호텔 1개 · 15일차 · 11,078원 · 삭제된 호텔 35 · 출석 1일차 완료)
| 뷰포트 | 카드 높이 | 카드 스크롤 | 7일차 칸 아래 여백 | 저장 안내 아래 여백 | ⓒ 아래 여백 | 힌트 |
|---|---|---|---|---|---|---|
| **384×640** | 541.8px (94vh 601.6 안) | **0** (540/540) | 72.1px | 25.2px | 9.0px | 숨김 |
| **360×640** | 541.8px (94vh 601.6 안) | **0** (540/540) | 72.1px | 25.2px | 9.0px | 숨김 |
| **384×720** | 565.4px (94vh 676.8 안) | **0** (563/563) | 95.7px | 25.2px | 9.0px | 보임 |
| **384×824** | 565.4px (94vh 774.6 안) | **0** (563/563) | 95.7px | 25.2px | 9.0px | 보임 |
| 384×613 (실기기 추정) | 541.8px (94vh 576.2 안) | **0** (540/540) | 72.1px | 25.2px | 9.0px | 숨김 |

- 4개 뷰포트 공통: 카드 [12, …, 372, …] 화면 안 · 페이지 가로 넘침 0 · 8칸(1~7일차 + `1주차/7일 완주`) 모두 카드/화면 안 · 칸 **45px(터치 44px+)** · 칸 문구 잘림 0(sh≤ch · sw≤cw) · 배너 56.3px(44px+) · 배너 내부 잘림 0 · 5·6일차 `+1,000` · 7일차 `직원 뽑기` 문구 그대로 · `💾 원활한 게임 저장을 위해 미니앱에 받아서 플레이하세요` 잘림 0 · `ⓒ 2026 DM소프트 · K.D.M` 잘림 0 · 칩↔제목/DM소프트/나머지 겹침 0px · 출석판↔다른 요소 겹침 0px · 콘솔 오류 0
- 초소형 **384×369**(실측 최소): 카드 [12, 11.1, 372, 357.9] · 내용 509px vs 345px → 카드 내부 세로 스크롤 · **CDP 터치 스와이프 2회 모두 스크롤**(scrollTop 0→164 = max) · 맨 아래에서 7일차 칸·저장 안내·ⓒ 100% 가시
- 호텔 4개: 384×640에서도 카드 한 화면(588/588 · 목록만 172px→88px 내부 스크롤 · **터치 스와이프로 목록 scrollTop 49**) · 384×520에서는 카드 스크롤 필요(553 vs 487) → **터치 스와이프로 카드 scrollTop 66** → 맨 아래 7일차 칸·저장 안내·ⓒ 100% 가시

## 출석 칸 탭 → 확인 모달 (384×640)
- 1일차 칸(`#m674InCell1` BUTTON) 탭 → 확인 모달(`1일차 출석 도장` · `1일차` · `DAY 1` · `지금 선택한 호텔('나의 첫 호텔')에 적용할까요?` · `현금 +1,000원` · 카드 [36,210.4,348,429.6] 화면 안 · [취소]/[적용하기] 44px) → 0.7초 유지 → `[적용하기]` → `day 1` · 잔액 4,000원(+1,000) · 1일차 `출석 완료` · `1주차 · 1/7일` · 배너 `오늘 완료 · 내일 또 와요!` · reload 유지
- 다음 날 2일차 칸(BUTTON) 탭 → 확인 모달(`2일차` · `DAY 2`) → `[취소]` → day 1 · 잔액 4,000원 그대로
- 3~6일차 진행 후 7일차 칸(BUTTON) 탭 → 확인 모달(`7일차 완주 출석 도장` · `7일차` · `완주 · DAY 7` · `🎰 랜덤 직원 1명 뽑기`) → `[취소]` → day 6 · drawReady false 그대로 · EVENT 배너 탭 → 7일차 확인 모달 정상
- 콘솔 오류 0

## 인게임 `🆕 업데이트 소식` (`m2_parts/m673_patch_notes.js`)
- 최신 **`v6.7.9`**(`latest:true` · `v6.7.8` 은 `latest:false`):
  - `📱 작은 화면에서도 타이틀 아래 출석 도장 5~7일차와 저장 안내까지 잘리지 않고 다 보여요!`
  - `✨ 타이틀 카드 여백을 정리해 한 화면에 더 깔끔하게 담았어요`
- 도시 스포일러 0(`도시` 문구 0건)

## QA — `tests/qa_m679.py` S0~S3 (Playwright `--disable-webgl`)
- **S0 정적**: BUILD=M6.7.9(html `BUILD=`/`data-build-end`/`build: 'M6.7.9'` · build_m3 · m3_ui_extra · m3_view · 파트 5종 B) · 압축 CSS 토큰 전부 · 터치 가드 허용 목록(차단 로직 유지) · m673 v6.7.9 최신·v6.7.8 `latest:false`·순서·스포일러 0 · `#m664PreviewBtn` 숨김 캡처 버튼 유지 · 홍보 JSON 바이트 동일 · `CITY_PUBLIC_ENABLED = false` · 새 저장 키 0(`ha_m679` 0건) · 클린 스캔 23파일 0건 · `index.html` 3,677,282B < 3.8MB · 문서(README/ROADMAP/NOTES)
- **S1 4개 뷰포트(+384×613)** 실측 가시성(위 표) + 스크린샷 2장
- **S2 출석 칸 탭** (위 절)
- **S3 안전 스크롤** (위 절 · 384×369 · 호텔 4개 · 384×520 · CDP `Input.dispatchTouchEvent` 스와이프 실측)
- **스크린샷 2장**: `screenshots/m679_title_384x640.png` (md5 `24d363d5fa2255d21c572c6f0fc038e9`) · `screenshots/m679_title_384x824.png` (md5 `f78e08a4f5de3255e0b70055863c6f5e`) — 서로 다른 화면(실제 캡처)
- **회귀**: `tests/verify_m1.py` 18/18 · `tests/m678_review_prompt_qa.py` ALL PASS · `tests/m677_promo_capture_qa.py` ALL PASS · `tests/m676_day_badge_sync_qa.py` ALL PASS · `tests/m675_attendance_fix_qa.py` ALL PASS · `tests/m674_ranking_attendance_qa.py` ALL PASS(1차 S5 릴 타이밍 간헐 실패 → 재실행 ALL PASS · 기존 메모와 같은 구간) · `tests/m673_patch_notes_qa.py` ALL PASS · 클린 스캔 23파일 0건
- **기존 QA 동기화(빌드 태그·최신 소식)**: m673/m674/m675/m676/m677/m678 `BUILD='M6.7.9'` · m673 S2/S3 목록 `v6.7.9` 최신(+`v6.7.8`) · m674/m675 S3 최신 소식 `v6.7.9` · m676 `v6.7.9 latest:true` · m678 `v6.7.8 latest:false` + `v6.7.9 latest:true`

## 배포·Release
- 미니앱 `e087ab6f-3c6d-45a4-9a25-108b85a9c105` `mini-app update --file mini-apps/hotel-tycoon/index.html --seen p4IerbzxtRaSaJRCLhanBBX2pBGYX0UyfiYn6LffCUks` → `ok: updated` (page + 22 files · **171 saved values kept**) · 새 page seen `p4IerbzxtRaSaJRCLhanBBenigioknESGrNkaWGuOsig` → `mini-app pull` md5 **f48fc0131fad8ac79eeb2c586ecf77e1** = 로컬 `mini-apps/hotel-tycoon/index.html` · 배포 페이지 `data-build-end="M6.7.9"` · `index.html` **3,677,282B**.
- 저장값 **171/171키** 이름·크기 전부 동일 보존 (`data/m679_state_before_keys.json` ↔ `data/m679_state_after_keys.json` · missing 0 · new 0 · changed 0 · 3,143KB 동일).
- GitHub `main` 커밋 **6382261** 푸시(M6.7.9 관련만 스테이징 — `city_v2/`·`assets/openassets_factory_m684/` 등 다른 작업분 제외) · tag **v6.7.9** → 6382261.
- Release **v6.7.9** https://github.com/kdmgogogo999-lab/hotel-architect/releases/tag/v6.7.9 (id 506400185) — asset `hotel-architect-m679-runnable.zip` 4,412,510B · 23파일 · sha256 `712e11e5a8293990d68e11963915517018ba52c8fbb59a929c07e6981b3da3ce`(asset digest 일치) · 재다운로드 **HTTP 200**·sha256 일치·zip 무결 · zip 내 `data-build-end="M6.7.9"`.
  - 참고: `gh release create` 가 기존 릴리스 확인 단계에서 HTTP 403 을 반환해 → `gh api repos/…/releases -X POST --input` 으로 릴리스 생성 후 `gh release upload v6.7.9 hotel-architect-m679-runnable.zip` 로 자산 업로드.
- QA 보고서 `data/m679_report.json` · 클린 스캔 `data/m679_store_clean_scan.json`(23파일 0건) · 배포 결과 `data/m679_deploy_result.json` · pull 결과 `data/m679_pull_result.txt` · 배포 페이지 `data/m679_pull_index.html`.
