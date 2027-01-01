# M6.7.5 — 「나홀로 호텔 키우기」 🐞 1호점 도장 확인창 즉시 사라짐 수정 + 🎉 타이틀 이벤트 배너

- 요청: 동명님 실기기 제보 `#18214` — "1호점은 도장 찍으니까 어디 지정할 거냐고 나오는 배너가 바로 사라져. 그리고 여기 이벤트를 하세요 하고 첫 화면에 배너로 알려줘 그래야 사람들이 이벤트 있는 줄 알지."
- 대상: 1호점 호텔(스토어 배포판). `city_v2/`·비공개 테스트 미니앱 `ef786345-…`·`data/expert_90_rubric.md` 무접촉.
- 유지: `CITY_PUBLIC_ENABLED = false` · 타이틀 저장 안내 `💾 원활한 게임 저장을 위해 미니앱에 받아서 플레이하세요` · `#m673NotesBtn`/`#m673NotesModal`(최신 `v6.7.5` 추가) · 저장 키 `ha_*` 170/170 불변 · `BUILD=M6.7.5`.

## 원인 규명 (전수 조사 결과)
`m2_parts/m674_attendance.js` 의 300ms 주기 `tick()` 안:

```js
if (A.isOpen && !A.rolling && introVisible()) closeAtt('introShown');
if (A.confirmOpen && !A.rolling && introVisible()) closeConfirm('introHidden');
```

- `introVisible()` 은 **타이틀(`#m34Intro`)이 열려 있는지**를 뜻한다. 타이틀 인라인 출석판에서 도장 칸을 탭하면 `openConfirm()` 이 확인 모달 `#m674AttConfirm` 을 띄우는데, 타이틀이 열려 있으므로 **다음 tick(≤300ms)에 `closeConfirm('introHidden')` 이 실행**돼 "지금 선택한 호텔('○○○')에 적용할까요?" 가 즉시 사라졌다.
- 실기기 재현(Playwright): `requestStamp(1)` 직후 `isConfirmOpen=true` → 약 100~300ms 뒤 `false` · `stats.confirms=1, cancels=0` (취소/배경 탭이 아니라 tick 의 `introHidden` 경로).
- 그동안 게임 안(타이틀 닫힘)에서 연 확인 모달은 `introVisible()=false` 라 정상 유지됐고, 기존 QA S4·S5 도 게임 안에서만 검증해 이 경로를 놓쳤다. 타이틀 인라인 출석판에서의 확인 모달·7일차 뽑기 열기(`openAtt('manual-draw')`)도 같은 이유로 즉시 닫혔다.
- 부차 원인 차단: 확인 모달 배경(딤)에는 `click` 즉시 `closeConfirm('backdrop')` 이 걸려 있어, 도장 칸 탭 직후 합성 클릭/후속 탭이 배경에 닿으면 즉시 닫힐 수 있었다. 모달 내부/배경 pointer·touch·click 전파도 타이틀 핸들러(m34 intro click·m46 더블탭)와 분리되지 않았다.

## 수정 ① — `m2_parts/m674_attendance.js`
| 항목 | 내용 |
|---|---|
| tick 자동 닫힘 | 타이틀이 **새로 나타나는 순간(false→true 전환)에만** 자동 닫힘 — `A.introPrev` 추적. 타이틀 위에서 연 확인 모달/출석판 모달은 유지되고, 게임→타이틀 복귀 시에만 `closeAtt`/`closeConfirm` 실행 |
| 350ms 가드 | `openConfirm()` 에서 `A.confirmOpenedAt = nowMs()` 기록 · 확인 모달 배경(딤) click 은 `nowMs() - A.confirmOpenedAt < 350` 이면 무시 — 열기를 유발한 같은 탭/합성 클릭 원천 차단 |
| 전파 차단 | 도장 칸(`#m674AttInline`)과 확인 모달 카드/오버레이에 `pointerdown/pointerup/touchstart/touchend` `stopPropagation` · 카드 `click` `stopPropagation` · 칸 핸들러의 `preventDefault+stopPropagation` 유지 |
| 닫힘 경로 | 사용자가 `[취소]` / `[적용하기]` / `✕`(배경 탭은 350ms 이후) / `Escape` 를 누를 때만 닫힘 · `A.openedFrom`(title/game) 기록 |
| 공개 API | `__HA_M674_ATT__.isBannerVisible/bannerText/bannerState/bannerTaps/confirmOpenedAt` 추가 |

## 수정 ② — 🎉 타이틀 이벤트 안내 배너 (`#m674EventBanner`)
| 항목 | 내용 |
|---|---|
| 위치 | `#m674AttInline` **바로 위**(`inline.parentNode.insertBefore(btn, inline)` · `#m34StartBtn` 아래) · 좌우 폭 = 출석판과 동일(326px, 384×824) |
| 디자인 | 코랄/골드 그라데이션(`linear-gradient(135deg,#e8674a,#d8563c 46%,#e8862a)`) · 16px 라운드 · `🎉 EVENT` 흰 칩 + 상태 배지 + `출석 도장 찍고 매일 +1,000원!` + `7일 완주하면 🎰 랜덤 직원!` · 전체가 `<button>` 터치 44px+ |
| 상태 배지 | 오늘 아직 안 찍음 → **`오늘 가능`**(배지 펄스 + 은은한 글로우 애니메이션 `m674eGlow`) · 이미 찍음 → **`오늘 완료 · 내일 또 와요!`**(부드러운 크림 톤 `done`) · 7일 완주 → `🎰 뽑기 가능` |
| 탭 동작 | `onCellClick(오늘 차례, 'banner')` → 바로 **`지금 선택한 호텔('○○○')에 적용할까요?`** 확인 모달 · 7일 완주 상태면 출석판 모달 · 이미 찍은 날은 차단+안내 문구 |
| 레이아웃 | 384×824 카드 높이 646.6→727.5px(화면 안, 스크롤 없음) · 기존 요소(제목·슬롯·시작버튼·출석판·힌트·저장 안내·저작권·칩)와 겹침 0px · 내부 문구 잘림 0px · 384×369 에서도 겹침/잘림 0 |

## 수정 ③ — 소식·버전
- `m2_parts/m673_patch_notes.js`: 최신 `v6.7.5` 항목 추가(`📅 타이틀 출석 도장 확인창이 바로 사라지던 문제를 고쳤어요` · `🎉 첫 화면에 출석 이벤트 배너 추가 — 매일 +1,000원 · 7일 완주하면 🎰 랜덤 직원!`), `v6.7.4` 는 `latest:false` 로 유지.
- `build_m3.py`·`m2_parts/m3_ui_extra.js`·`m2_parts/m3_view.js`·`m674_ranking.js`·`m674_attendance.js`·`m673_patch_notes.js` → `M6.7.5`.
- `README.md`·`ROADMAP.md` 최신 빌드 갱신.

## QA — `tests/m675_attendance_fix_qa.py` S0~S3
- **S0 정적**: `BUILD=M6.7.5`·`data-build-end="M6.7.5"`·파트 주입·배너 토큰·350ms 가드·전파 차단·tick 전환 전용 닫힘·`v6.7.5` 소식·`alert/confirm/prompt` 0·개인정보 0·스포일러 0·클린 스캔 23파일 0건·`index.html` 3.8MB 이하·문서 3종.
- **S1 타이틀 384×824**: 이벤트 배너 노출(🎉 EVENT + 문구 + `오늘 가능` + 그라데이션) · 출석판 바로 위 정렬 · 기존 요소/저장 안내 겹침 0px·잘림 0px·카드 스크롤 없음·카드 화면 안 · 스크린샷 `screenshots/m675_title_event_banner.png`.
- **S2 핵심 회귀**: 실제 포인터(pointerdown→pointerup→click)로 인라인 1일차 칸 탭 → 확인 모달 `지금 선택한 호텔('나의 첫 호텔')에 적용할까요?` · 열림 직후 350ms 내 배경 탭 무시 · **3초 대기 후에도 그대로 유지** · 스크린샷 `screenshots/m675_confirm_persists.png` · `[취소]` 지급 0 · 재탭 → `[적용하기]` → **+1,000원**·`쾅!` 도장·파티클·`ha_m674_att` 저장 · 배너 `오늘 완료 · 내일 또 와요!` 전환 · 완료 후 배너 탭 차단 · reload 유지.
- **S3 배너 탭·소식·짧은 화면**: 배너 자체 탭 → 확인 모달 · 3초 유지 · Escape 닫기 · 350ms 이후 배경 탭 닫기 · `🆕 업데이트 소식` 최신 `v6.7.5`(+`v6.7.4` 유지) · 384×369 배너/출석판 겹침 0·잘림 0.
- 회귀: `tests/verify_m1.py` **18/18** · `tests/m674_ranking_attendance_qa.py` **ALL PASS**(S1 랭킹·등급·TOP10 / S2 인증 카드 PNG·문구 복사 / S3 384×369·소식 / S4 자동 출석판·1일차 / S5 7일 완주 슬롯·직원 +1·reload) · `tests/m673_patch_notes_qa.py` **ALL PASS**(S0~S4 · v6.7.5 최신 소식) · 클린 스캔 23파일 0건.

## 스크린샷
| 파일 | 내용 |
|---|---|
| `screenshots/m675_title_event_banner.png` | 타이틀 384×824 — 인라인 출석판 바로 위 코랄/골드 `🎉 EVENT` 배너(오늘 가능 배지) + 7일 출석판 + 저장 안내(겹침 0px·잘림 0px) |
| `screenshots/m675_confirm_persists.png` | 도장 칸 탭 후 **3초 지나도 그대로 유지**되는 `지금 선택한 호텔('나의 첫 호텔')에 적용할까요?` 확인 모달(현금 +1,000원 · [취소]/[적용하기]) |
| `screenshots/_m675_tmp/m675_short_369.png` | 384×369 짧은 화면 배너·출석판 겹침 0 확인 |

## 배포·Release
- 미니앱 `e087ab6f-3c6d-45a4-9a25-108b85a9c105` update 완료(page + 22 files) → `mini-app pull` md5 **2f1083e98f9529cf3c8472df52d02612** 일치 · 배포 페이지 `data-build-end="M6.7.5"` · `index.html` 3,637,160B.
- 저장값 **170/170키** 이름·크기 전부 동일 보존(`data/m675_state_before_keys.json` ↔ `data/m675_state_after_keys.json` 대조, 차이 0) — 새 저장 키 0개(배너는 파생 표시만).
- 배포 경고 1건(`clipboard_blocked`): M6.7.4 와 동일한 기존 문구 복사 경로(실패 시 `#m674CopyFallback` textarea) 안내, 이번 변경과 무관.
- GitHub `main` 커밋 **35f33df** 푸시(M6.7.5 관련만 스테이징 — `city_v2/`·`assets/openassets_factory_m684/` 등 다른 작업분 제외) · tag **v6.7.5** → 커밋 35f33df.
- Release **v6.7.5** https://github.com/kdmgogogo999-lab/hotel-architect/releases/tag/v6.7.5 (id 506030856) — asset `hotel-architect-m675-runnable.zip` 4,396,515B · 23파일 · sha256 `9c910a3c451e7b2016a83001ee57c43ebb035fb5a48ce145a3ec9b0eca1ba471`(asset id 981275860, digest 일치) · 재다운로드 **HTTP 200**·sha256 일치·zip 무결.
- QA 보고서 `data/m675_report.json` · 클린 스캔 `data/m675_store_clean_scan.json`(23파일 0건).
- `mini-app store-draft start` 미실행(메인 에이전트 스크린샷 검수 후 오픈).
