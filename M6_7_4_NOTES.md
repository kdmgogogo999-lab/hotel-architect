# M6.7.4 — 「나홀로 호텔 키우기」 🏆 명예의 전당(등급·TOP 10) & 📸 기록 인증 카드 + 📅 주간 출석 도장 & 7일 완주 🎰 랜덤 직원 뽑기

- 요청: `M6.7.4` 계획(🏆 랭킹·인증 카드) + 동명님 `#18013`(주간 출석 도장·7일차 랜덤 직원 뽑기) + `#18024`·`#18037`(타이틀 보조 버튼 4종 제거 → 그 자리에 인라인 7일 출석판, "지금 선택한 호텔('○○○')에 적용할까요?" 확인 모달).
- 대상: 1호점 호텔(스토어 배포판). `city_v2/`·비공개 테스트 미니앱 `ef786345-…`·`data/expert_90_rubric.md` 는 건드리지 않음.
- 유지: `CITY_PUBLIC_ENABLED = false` · 타이틀 저장 안내 `💾 원활한 게임 저장을 위해 미니앱에 받아서 플레이하세요` · `#m673NotesBtn`/`#m673NotesModal`(최신 `v6.7.4` 추가) · 저장 키 `ha_*` 170/170 불변(새 키는 `ha_m674_att` 1개만 추가) · `BUILD=M6.7.4`.

## 변경 ① — `m2_parts/m674_ranking.js` (신규) 🏆 명예의 전당 · 📸 인증 카드
| 항목 | 내용 |
|---|---|
| 진입 버튼 | 타이틀 좌측 상단 칩 `#m674TitleBtn`(`🏆 랭킹/인증` · `DM소프트` 왼쪽 · `#m673NotesBtn` 미러 · 겹침 0px) + 게임 안 상단 `#m674RankBtn`(`🏆` · `.toprow2` 우측 `margin-left:auto` · 타이틀에서는 `display:none`) |
| 모달 | `#m674RankModal` — 크림/우드 톤 · `position:fixed; inset:0; z-index:10120` · 순수 click 즉시 · hidden 시 `display:none` · 닫기 `[닫기]`/`✕`/배경/`Escape` · 타이틀 닫히면 자동 닫힘 |
| ① 내 호텔 등급 | **누적 최고 자산**(고수위 · 스냅샷 `s.m674.best` 저장 · 구 세이브는 `cash` 로 안전 초기화) 기준 **동 → 은 → 금 → 다이아 → 재벌** 5단계. 배지 + 현재/최고 자산 + 다음 등급까지 남은 금액 진행 막대 + 5단계 사다리 |
| ② 슬롯 TOP 10 | 저장된 모든 활성 슬롯(`m34SlotsAlive`) — 활성 슬롯은 live 값, 나머지는 슬롯 버퍼 스냅샷(`m34ReadSlotBuf`). 정렬 탭 `최고 자산 / 보유 자산 / 일 매출` · 1~3위 🥇🥈🥉 · `사용 중`/`새 호텔` 배지 · 1개뿐이면 `새 호텔을 만들어 기록을 겨뤄 보세요` 한 줄 · 시작 전(미플레이) 슬롯은 뒤로 정렬 |
| ③ 인증 카드 | **Canvas 2D 1080×1080** PNG(크림/골드/우드 프레임) — 상단 `나홀로 호텔 키우기 · DM소프트` · 호텔명(자동 축소) · 등급 배지(`★ 금 등급 ★`) · 보유 자산/최고 자산/오늘(최근) 일 매출/평점★·일차 · 날짜 · 체크섬 `인증 코드 #XXXX`(호텔명+최고 자산+일차 FNV/골든 해시 4자리 hex) · `피클 미니앱 스토어에서 무료 플레이` |
| 저장/복사 | `📸 이미지 저장` = `<a id="m674SaveLink" download="hotel-record.png">` (`canvas.toBlob` → `blob:` URL, 실패 시 `data:` URL) · `📋 문구 복사` = `navigator.clipboard.writeText` → 실패 시 `execCommand` → 실패 시 선택 가능한 `#m674CopyFallback` textarea(alert/confirm/prompt 0) |
| 문구 | `🏆 [나홀로 호텔 키우기] '호텔명' 금 등급! 자산 234,000원 · 일 매출 8,100원 · ★4.5 (12일차) #A7F2` (자산 = 등급 기준인 최고 자산) |
| 개인정보 | 호텔명·숫자·등급·날짜·체크섬만 — 실명/이메일/전화/계정ID 0 |
| 공개 API | `window.__HA_M674__` (open·close·isOpen·tiers·tierOf·checksumFor·slots·ranked·record·sentence·cardDataUrl·cardSize·saveHref·drawCard·copy·setSort·best·stats …) |

### 등급 임계값 근거 (300게임일 실측 감사 `data/m664_300day_audit.json`)
| 시점 | 보유 현금 | 등급(제안 기준) |
|---|---|---|
| 1일차 시작 `START_CASH` 3,000 / 1~2층(1~7일) 128~5,354 | ~3천 | 🥉 동 |
| 3~4층(8~22일) 1,360~12,427 · 50일 23,812 | 1만~2.4만 | 🥈 은 |
| 75일 62,872 · 100일 100,192 | 6만~10만 | 🥇 금 |
| 150일 202,436 · 200일 291,272 · 250일 382,862 · 300일 477,900 | 20만~48만 | 💎 다이아 |
| 300일 초과 장기 운영(누적 수입 60만↑) | 50만~ | 👑 재벌 |

계획서 예시(0/5만/20만/100만/500만)는 실측(300일 47.8만 원)보다 약 10배 큰 스케일이어서 **0 / 10,000 / 50,000 / 200,000 / 500,000원**으로 조정: 첫 주 동 → 2주차 은 → 2달 금 → 5개월 다이아 → 장기 재벌 곡선.

## 변경 ② — `m2_parts/m674_attendance.js` (신규) 📅 주간 출석 도장 & 7일 완주 🎰 랜덤 직원 뽑기
| 항목 | 내용 |
|---|---|
| 타이틀 정리 | `build_m3.py` `M34_DIALOGS_HTML` 에서 `.m34-sub-actions` 4버튼(`🎁 이달의 선물`·`✈️ 지점 이적`·`💌 아이디어 보내기` + `m664` 가 만들던 `👀 게임 미리보기`) **제거** · `m664_preview_gallery.js` `M664_TITLE_BTN_ENABLED=false`(갤러리 모달·API 유지) · 내부 함수(`m34OpenMonthly` 등)와 저장 키는 호환 위해 유지 |
| 인라인 출석판 | `#m674AttInline` — `#m34StartBtn` 바로 아래(4×2 그리드) · 1~6일 `+1,000원` · 7일 `🎰 직원 뽑기` · 8번째 타일 `N주차/매일 +1,000` · 셀 터치 44px+ · 카드 스크롤 없음(384×824) |
| 확인 모달 | 오늘 차례 칸(또는 `오늘 도장 찍기` 버튼) 탭 → `#m674AttConfirm` — **`지금 선택한 호텔('○○○')에 적용할까요?`** (활성 슬롯 호텔명) · 보상 `현금 +1,000원` 또는 `🎰 랜덤 직원 1명 뽑기` · `[취소]` `[적용하기]` · confirm()/alert() 0 |
| 1~6일차 적용 | `쾅!` 도장 탄성 애니메이션(`@keyframes m674Slam` · `m674a-bang`) + 반짝 파티클 8개(`m674Spark`) + **현금 +1,000원 즉시 지급**·`saveState(true)` 저장·HUD 갱신·토스트 |
| 7일차 완주 | `쾅!` 도장 → `drawReady` → `🎰 랜덤 직원 뽑기` 버튼 → **Canvas 2D 슬롯 릴 3열(직군 이모지·★등급·이름) 1.8~2.2초 회전** → `createStaff(role,{skill:star,silent:true})` + `m34EnsureStaff` 재사용(수인 3D 초상화 `__HA_M661__.staffFaceHtml` · `s_`+seq uid 중복 0) → 실제 직원 명단 +1명·저장 → 결과 카드(등급·이름·역할·5스탯·일당) → **다음 주(Day 1)로 리셋** |
| 중복/하루 1회 | KST 현실 날짜 기준 1일 1회(`lastStampDate`) · 같은 날 재탭/재호출 차단 · 회전 중 재클릭 차단(`drawBlocked`) · 완주한 날 새 주차 도장도 차단 |
| 자동 팝업 | 게임 진입(타이틀 닫힘) 시 오늘 아직 안 찍었으면 `#m674AttModal` 자동 표시(다른 모달·튜토리얼 없을 때까지 대기) · 이미 찍었으면 안 띄움 |
| 저장 | 별도 키 `ha_m674_att` `{v, week, day, dates[], lastStampDate, drawReady, totals{stamps,weeks,draws}, lastDraw, createdAt}` · 열기만으로는 키 생성 0 · 초기값/손상 안전 정규화 |
| QA 훅 | `window.__HA_M674_ATT__` (open·close·isOpen·isConfirmOpen·rolling·state·today·**setTodayForQA**·clearTodayForQA·resetStateForQA·requestStamp·applyStamp·confirmOk·confirmCancel·draw·finishNow·lastResult·stats) |

## QA — `tests/m674_ranking_attendance_qa.py` (진입점 `tests/qa_m674.py`) S0~S5
- **S0 정적**: `BUILD=M6.7.4`·파트 주입·타이틀 4버튼 제거·`v6.7.4` 소식·`alert/confirm/prompt` 0·개인정보 0·스포일러 0·클린 스캔 `data/m674_store_clean_scan.json` 0건·`index.html` 3.8MB 이하·문서 3종.
- **S1 타이틀 384×824 + 🏆 명예의 전당**: 4버튼 미표시 · 🏆 칩 ↔ DM소프트/소식 칩/제목/저장 안내 등 겹침 0px · 인라인 출석판 8칸(터치 ≥44px · 칸끼리 겹침 0 · 문구 잘림 0) · 카드 스크롤 없음 · 등급 배지(동)·진행 막대 30%·`은까지 7,000원` · TOP 10 1개 안내 · 다중 슬롯(은빛 별관 65,000원 금 등급 1위/🥈) 및 정렬 탭 전환 · `CITY_PUBLIC_ENABLED=false` · 콘솔 오류 0 · 스크린샷 `screenshots/m674_title_inline_attendance.png`.
- **S2 인증 카드**: Canvas 1080×1080 · dataURL PNG `naturalWidth=1080` · `<a download="hotel-record.png">` 실제 다운로드 → `screenshots/m674_record_card.png`(1080×1080 PNG) · 클립보드 문구 = `__HA_M674__.sentence()`(`🏆 [나홀로 호텔 키우기] '별빛 스위트' 다이아 등급! 자산 234,000원 · 일 매출 8,100원 … #XXXX`) · 체크섬 민감도 · 개인정보 0 · 스크린샷 `screenshots/m674_ranking_modal.png`.
- **S3 384×369 + 소식**: 짧은 화면에서도 🏆 칩/인라인 출석판 정상 · `🆕 업데이트 소식` 최신 `v6.7.4`(최신 배지 · 주간 출석 도장/랜덤 직원 뽑기/명예의 전당) · 369 모달 카드 화면 안·닫기 버튼 보임·내부 스크롤.
- **S4 첫 진입 자동 출석판**: 타이틀에서는 자동 팝업 0 → 게임 진입 시 자동 오픈(autoOpens 1) · 게임 상단 🏆 버튼 표시·겹침 0px → 1일차 칸 탭 → 확인 모달 `지금 선택한 호텔('나의 첫 호텔')에 적용할까요?`+`현금 +1,000원`+[취소]/[적용하기] · [취소] 시 지급 0 → [적용하기] 시 **현금 +1,000원**·`쾅!` 도장·파티클·`ha_m674_att` 저장 → 같은 날 재수령 차단(blocked) · 재진입 시 자동 팝업 없음 · 타이틀 인라인 보드 완료 표시 · 콘솔 오류 0.
- **S5 7일차 랜덤 직원 뽑기**: 날짜 훅으로 1~6일차(+1,000원×6) → 6일차 같은 날 중복 차단 → 7일차 확인 모달(`🎰 랜덤 직원 1명 뽑기`) → 쾅! 도장 · `🎰 랜덤 직원 뽑기` 활성 → 클릭 → 릴 1.8~2.2초 회전(회전 중 재클릭 차단) → **직원 명단 +1명**(uid 중복 0 · 역할·등급·5스탯·일당) · 결과 카드 · `week=2/day=0` 다음 주 리셋 · 저장 → **reload 후에도 직원 +1·상태 유지** → 완주한 날 같은 날 도장 차단 · 다음 날 새 주차 1일차 +1,000원 → 스크린샷 `screenshots/m674_attendance_slot.png`.
- 회귀: `tests/m673_patch_notes_qa.py` S0~S4 **ALL PASS**(v6.7.4 추가·타이틀 미리보기 버튼 제거 반영) · `tests/m671_city_3d_assets_qa.py s0 s1` **PASS** · `tests/verify_m1.py` **18/18** · 클린 스캔 0건.

## 배포·Release
- 미니앱 `e087ab6f-3c6d-45a4-9a25-108b85a9c105` update 완료(page + 22 files) → `mini-app pull` md5 **8b95b6cd25c71a37d6b519d1c2c76261** 일치 · 배포 페이지 `data-build-end="M6.7.4"` · `index.html` 3,627,954B.
- 저장값 **170/170키** 이름·크기 전부 동일 보존(`data/m674_state_before_keys.json` ↔ `data/m674_state_after_keys.json` 대조, 차이 0) — 새 키 `ha_m674_att` 는 페이지가 첫 도장 시점에만 생성.
- 배포 경고 1건(`clipboard_blocked`): 실기기(Android WebView·iPhone)에서 `navigator.clipboard` 미동작 → 문구 복사는 `execCommand` 재시도 후 실패 시 선택 가능한 fallback textarea(`#m674CopyFallback`)로 길게 눌러 복사하도록 이미 구현됨.
- GitHub `main` 커밋 **09b8e59** 푸시(M6.7.4 관련만 스테이징 — `city_v2/`·`assets/openassets_factory_m684/` 등 다른 작업분 제외) · tag **v6.7.4** → 커밋 09b8e59.
- Release **v6.7.4** https://github.com/kdmgogogo999-lab/hotel-architect/releases/tag/v6.7.4 (id 505996811) — asset `hotel-architect-m674-runnable.zip` 4,399,713B · 23파일 · sha256 `2349f4332cc6f6b6adf84288756e3659bbef5df68b0062f8fac3360449d16346`(asset id 981086780, digest 일치) · 재다운로드 **HTTP 200**·sha256 일치·zip 무결. (`gh release create` 사전 체크가 403 → `gh api -X POST` 로 생성·`gh api --method POST uploads.github.com` 으로 업로드.)
- QA 보고서 `data/m674_report.json` · 클린 스캔 `data/m674_store_clean_scan.json`(23파일 0건).

## 스크린샷
| 파일 | 내용 |
|---|---|
| `screenshots/m674_title_inline_attendance.png` | 타이틀 384×824 — 보조 버튼 4종 제거 · 좌상단 `🏆 랭킹/인증` · 우상단 `🆕 업데이트 소식` · 인라인 7일 출석 도장판(1일 · 오늘 👆 +1,000 / 7일차 🎰 직원 뽑기) · 저장 안내 유지 |
| `screenshots/m674_ranking_modal.png` | 🏆 명예의 전당 모달 2패널 — 등급 배지·진행 막대·TOP 10 정렬(상단) / 인증 카드·이미지 저장·문구 복사(하단) |
| `screenshots/m674_record_card.png` | 실제 생성·다운로드된 1080×1080 인증 카드 PNG(별빛 스위트 · 다이아 등급 · 234,000원 · 8,100원 · ★3.3 · 12일차 · 2027.01.01 · 인증 코드 #6CAE) |
| `screenshots/m674_attendance_slot.png` | 2패널 — 7일 완주 도장판 + 🎰 슬롯 릴 회전 중(좌) / 당첨 결과 카드 ★ 수리공 시온 · 명단 합류(우) |
| `screenshots/m674_attendance_popup.png` | 게임 진입 자동 출석판 + 1일차 도장 완료 상태 |
| `screenshots/_m674_tmp/m674_confirm.png` · `m674_confirm_day7.png` | 확인 모달 `지금 선택한 호텔('나의 첫 호텔')에 적용할까요?` — 1일차(현금 +1,000원) / 7일차(🎰 랜덤 직원 1명 뽑기) |
