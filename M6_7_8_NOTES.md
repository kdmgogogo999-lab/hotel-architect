# M6.7.8 — 「나홀로 호텔 키우기」 💬 댓글·한줄평 유도 3종 세트 (BUILD=M6.7.8)

- 요청: 동명님 `#18739` *"1호점 댓글유도 어떻게할까?"* → `#18744` *"그럼 3가지 다해서 업데이트해줘"* → `#18756` *"근데 너무 방해되지 않게 해야돼"*
- 대상: 1호점 호텔(스토어 배포판 `e087ab6f-3c6d-45a4-9a25-108b85a9c105`). `city_v2/`·`assets/openassets_factory_m684/` 무접촉 · `CITY_PUBLIC_ENABLED = false` 유지 · `M6.7.7` 숨김 캡처 버튼(`M664_CAPTURE_BTN_ENABLED=true` · `#m664PreviewBtn` 오프스크린 1px · opacity 0 · pointer-events none · tabindex -1 · aria-hidden) 유지 · 홍보 화면 3장 JSON(`data/m677_store_promo_screens.json`) 무변경 · 타이틀 비주얼 무손상 · 새 저장 키 **`ha_m678_review` 1개만**.

## ① 기분 좋을 때 딱 1번 — 슬림 미니 카드 (`m2_parts/m678_review_prompt.js` 신규)
| 항목 | 내용 |
|---|---|
| 트리거 | **2층 해금**(`M61.floor(1).unlocked` false→true) 또는 **5층 완공**(`floor(4)` false→true) 전환을 게임 화면에서 감지(타이틀에서는 동작 0) |
| 표시 | **가운데 화면을 덮는 모달 아님** — 게임 화면 **하단 여백(독 바로 위)** `left:10px;right:10px;bottom:(독 top+6px)` · 384×824 실측 `[10, 644, 374, 736]` · 높이 **92px** · `z-index:46`(모달 80+ 보다 아래) · `role="status"` · **딤/블러 0**(백드롭 요소 없음 · `backdrop-filter`/`filter` none) · 중앙 캔버스(192,412) 가리지 않음 · 상단바·독·층 레일 겹침 **0px** |
| 문구 | `🎉 2층 오픈 축하해요!` / `🎉 5층 완공 축하해요!` + `재밌게 키우고 계시면 피클 스토어 댓글에 응원 한 줄만 남겨 주세요. 다음 업데이트에 큰 힘이 돼요!` — **별 5점 요구·보상 조건 문구 0건** |
| 닫기 | **자동 닫힘 7초**(실측 7.4초, `lastCloseBy:'auto'`) · 우측 작은 `✕` · `다시 안 보기`(누르면 `never:1` 영구 비표시) · `🗳️ 투표하기` 작은 링크(→ ③ 투표 모달) |
| 1회성 | 한 번 보거나 닫으면 `ha_m678_review.shown=1` → 5층 완공·reload·재진입에도 반복 노출 0. 2층/5층 중 먼저 오는 순간 딱 1회 |
| 다른 모달 | **다른 모달이 열려 있으면 그 위에 띄우지 않음**(`anyModalOpen()` — `m61FloorModal`(층 해금 축하) · `m674AttModal` · `m674RankModal` · `m673NotesModal` · `m664PreviewModal` · `modalBg` · `itemSheetBg` … ) → 모달이 닫힌 뒤에만 슬림 카드 · 3분 지나면 조용히 접음 |
| 저장 | `ha_m678_review` = `{v:1, shown, shownKind:'f1'|'f4', shownAt, never, vote, voteAt, voteCopiedAt}` — 기존 `ha_*` 171키 무접촉 |

## ② `🏆 랭킹/인증` 카드 댓글 자랑 안내 (`m2_parts/m674_ranking.js` 최소 수정)
- 인증 카드 `[📋 문구 복사]` 버튼 **바로 아래** 한 줄: **`💬 스토어 댓글에 그대로 붙여넣어 자랑해 보세요!`** (`#m674StoreCta` · 384×824 실측 `[43, 618, 341, 632.2]` = 버튼 `[43, 573, 341, 615]` 바로 아래 · 잘림 0)
- 복사 성공 문구: `📋 문구를 복사했어요! 친구에게 자랑해 보세요.` → **`복사 완료! 스토어 댓글에 붙여넣어 보세요`** (클립보드/execCommand 성공 3경로 모두)
- 복사 문구(`sentence()`)는 그대로: `🏆 [나홀로 호텔 키우기] '호텔명' OO 등급! 자산 N원 · 일 매출 N원 · ★X.X (N일차) #XXXX` — 한 줄 · 링크 0 · 개인정보 0 · 체크섬 `#XXXX` 유지
- 모달 하단에 `[🗳️ 다음 업데이트 투표하기]`(`#m674VoteBtn` · 384×824 실측 `[31, 673, 353, 711]` · 높이 38px) — 본문 아래·닫기 버튼 위. 탭 → 랭킹 모달 닫힘(`lastCloseBy:'voteOpen'`) + 투표 모달(`voteFrom:'rank'`)

## ③ 다음 업데이트 투표 (1/2/3) — 인게임 + 복사용 텍스트
- 여는 곳: **`🏆 랭킹/인증` 모달 하단** 과 **슬림 카드 `🗳️ 투표하기`** 뿐 — 타이틀·메인 화면에 새 버튼/배너 **0**(타이틀 보이는 버튼 중 '투표' 문구 0 · `[id^="m678"]` 화면 요소 0).
- `#m678VoteModal` (크림/우드 · `z-index:10130` · fixed inset 0 · 순수 click 즉시 · hidden 시 `display:none`):
  - 질문: **다음 업데이트, 어떤 걸 먼저 볼까요?**
  - 선택지: `1. 🧖 카피바라 온천` · `2. 🐧 펭귄 젤라또` · `3. 🐱 고양이 북카페`
  - 탭 → **클립보드 원터치 복사**(`1번 카피바라 온천` / `2번 펭귄 젤라또` / `3번 고양이 북카페` — `navigator.clipboard` → `execCommand` fallback) + 토스트 **`1번 카피바라 온천 투표! 피클 스토어 댓글에 '1'만 톡 남겨 주세요!`** (2·3번도 같은 형식) + 선택 상태 하이라이트(`.on` · `aria-pressed="true"` · ✓) · 모달 안 상태 줄에도 같은 문구
  - 닫기: `[닫기]` · 배경 탭 · `✕` · Escape · 다시 열면 선택 상태 유지(`ha_m678_review.vote`) · 토스트 2.6초 뒤 자동 숨김

## 인게임 `🆕 업데이트 소식` (`m2_parts/m673_patch_notes.js`)
- 최신 `v6.7.8` 추가(`latest:true` · `v6.7.6` 은 `latest:false`):
  - `💬 2층 오픈 · 5층 완공 순간, 응원 한 줄만 살짝 부탁드려요!`
  - `🗳️ 다음 업데이트 투표 — 카피바라 온천 · 펭귄 젤라또 · 고양이 북카페`
  - `🏆 랭킹/인증 문구를 스토어 댓글에 붙여넣어 자랑해 보세요!`

## QA — `tests/m678_review_prompt_qa.py` S0~S4 (Playwright `--disable-webgl` · 384×824 · 새 복사본)
- **S0 정적**: BUILD=M6.7.8(html/build_m3/파트 5종) · m678 주입·문구·단일 키(ha_m678_review)·alert/confirm 0·transition/animation 0·타이틀 진입 버튼 0 · m674 CTA·복사 완료·투표 버튼·문구 유지 · m673 v6.7.8 최신 · M6.7.7 숨김 캡처 버튼 토큰 유지 · 홍보 JSON 바이트 동일 · CITY_PUBLIC_ENABLED=false · 클린 스캔 23파일 0건 · 3.8MB 이하 · 문서(README/ROADMAP/NOTES)
- **S1 슬림 카드**: 타이틀에 투표/새 버튼 0 · 타이틀에서 2층 해금해도 카드 0 · 타이틀에서 미리 2층 열린 세이브로 진입하면 카드 0(반복 노출 0) · 새 복사본에서 2층 해금 → 카드 표시(`[10,644,374,736]` · 364×92 · z 46 · role=status · child 4 · dim 0 · centerHit false · 상단바/독/레일 겹침 0px · 독과 5.7px) · 별점·보상 강요 문구 0 · 자동 닫힘 7.4초(auto) · 한 번 본 뒤 5층 완공에도 재노출 0 · 다른 모달(랭킹) 열려 있으면 스킵 → 모달 닫힌 뒤 표시 · `✕` 닫기 · `다시 안 보기`(never=1) → reload 후에도 never=1·키는 `ha_m678_review` 1개뿐 · 재진입 후 3·4·5층 해금 전환에도 0 · 5층 완공 순간(f4) `🎉 5층 완공 축하해요!`
- **S2 투표(인게임)**: 슬림 카드 `🗳️ 투표하기` → 투표 모달(flex · z 10130 · `[0,0,384,824]` · 질문·선택지 3개 문구 일치 · 카드 화면 안) · 1번 탭 → 클립보드 `1번 카피바라 온천` · 상태/토스트 문구 일치 · `.on`·aria-pressed·lastVote · `ha_m678_review` 1개 키에 vote=1 · 3번·2번 탭 각각 클립보드/토스트/하이라이트 이동 · 토스트 2.6초 뒤 숨김 · 버튼/배경/Escape 닫기 · 다시 열면 2번 선택 유지 · 콘솔 오류 0
- **S3 랭킹/인증**: 타이틀 투표 버튼 0 → `#m674TitleBtn` → 인증 카드 CTA(`💬 스토어 댓글에 그대로 붙여넣어 자랑해 보세요!`)가 [문구 복사] 바로 아래·잘림 0 · 모달 하단 `#m674VoteBtn`(본문 아래·닫기 위·카드 안·높이 38px) · `[📋 문구 복사]` → `복사 완료! 스토어 댓글에 붙여넣어 보세요` · 클립보드 = `sentence()` · `#XXXX` 체크섬 · 링크 0 · 개인정보 0 · `#m674VoteBtn` 탭 → 랭킹 모달 닫힘(`voteOpen`) + 투표 모달(`voteFrom:'rank'`) → 1번 탭 → 복사·토스트 → 닫기 → 두 모달 모두 닫힘 · 새 키 1개뿐
- **S4 384×824/384×369**: 타이틀 무손상(카드 스크롤 0 · `🎉 EVENT` 배너 · 인라인 7일 출석판 8칸 `1주차 · 0/7일` · 저장 안내 · `🏆 랭킹/인증` · `🆕 업데이트 소식` · 겹침 0px · 페이지 넘침 0 · `#m664PreviewBtn` `[-9999,0,-9998,1]` 1×1 · opacity 0 · pointer-events none · tabindex -1 · aria-hidden · 보이는 게임 미리보기 버튼 0 · 투표/새 버튼 0) · 384×369 슬림 카드 `[10,197,374,289]`(상단바 0..63 · 독 294.7..369 겹침 0) · 384×369 투표 모달 `[21,31.4,363,337.6]` 화면 안 · 선택지 잘림 0
- **스크린샷 2장**: `screenshots/m678_review_and_vote_modal.png` (슬림 카드 + 투표 모달) · `screenshots/m678_ranking_comment_cta.png` (인증 카드 CTA·복사 완료 + 모달 하단에서 연 투표 모달)
- **회귀**: `tests/verify_m1.py` 18/18 · `tests/m677_promo_capture_qa.py` ALL PASS (홍보 3장 캡처 유지 · md5 3장 다름 · 픽셀차 90.1/92.1/90.1%) · `tests/m673_patch_notes_qa.py` ALL PASS · `tests/m674_ranking_attendance_qa.py` ALL PASS · `tests/m675_attendance_fix_qa.py` ALL PASS · `tests/m676_day_badge_sync_qa.py` ALL PASS · 클린 스캔 23파일 0건
- **기존 QA 동기화(빌드 태그·최신 소식)**: m673/m674/m675/m676/m677 `BUILD='M6.7.8'` · m674 S3·m675 S3 최신 소식 `v6.7.8`(`v6.7.6`/`v6.7.5` 유지) · m675 `part_build` f-string · m676 `notes_676` 은 `v6.7.6` 내용 유지 + `latest:false` · m674 는 1차 실행에서 S4·S5 가 타이밍으로 간헐 실패(기존 메모와 같은 구간) → 재실행 ALL PASS

## 배포·Release
- 미니앱 `e087ab6f-3c6d-45a4-9a25-108b85a9c105` `mini-app update --file mini-apps/hotel-tycoon/index.html` → `ok: updated` (page + 22 files · **171 saved values kept**) · 새 page seen `p4IerbzxtRaSaJRCLhanBBX2pBGYX0UyfiYn6LffCUks` → `mini-app pull` md5 **6120dab7ed3323d63e1f2bcfa9d84d7b** 로컬 `mini-apps/hotel-tycoon/index.html` 과 일치 · 배포 페이지 `data-build-end="M6.7.8"` · `index.html` **3,674,997B** · `__HA_M678__` 주입 확인.
- 저장값 **171/171키** 이름·크기 전부 동일 보존 (`data/m678_state_before_keys.json` ↔ `data/m678_state_after_keys.json` · missing 0 · new 0 · changed 0 · 3,141KB 동일 · `ha_m678_review` 는 사용자가 처음 카드/투표를 볼 때만 생성 · 배포 직후 key 0).
- 배포 경고 메모: `clipboard_blocked` — Android WebView 에는 `navigator.clipboard` 가 없어 복사 버튼은 `execCommand('copy')` fallback 으로 간다(m674 와 같은 패턴 · 실패해도 투표 토스트가 `피클 스토어 댓글에 '1'만 톡 남겨 주세요!` 로 숫자만 직접 적게 안내 · 상태 줄은 선택 가능한 텍스트).
- GitHub `main` 커밋 **6e44225** 푸시(M6.7.8 관련만 스테이징 — `city_v2/`·`assets/openassets_factory_m684/` 등 다른 작업분 제외) · tag **v6.7.8** → 커밋 6e44225.
- Release **v6.7.8** https://github.com/kdmgogogo999-lab/hotel-architect/releases/tag/v6.7.8 (id 506260783) — asset `hotel-architect-m678-runnable.zip` 4,411,817B · 23파일 · sha256 `564051640756995c7717a6a1a4742c5d3ecf6f236638da1b11977f998c551bd0`(asset digest 일치) · 재다운로드 **HTTP 200**·sha256 일치·zip 무결·zip 내 `data-build-end="M6.7.8"`.
- QA 보고서 `data/m678_report.json` · 클린 스캔 `data/m678_store_clean_scan.json`(23파일 0건) · 배포 결과 `data/m678_deploy_result.json` · pull 결과 `data/m678_pull_result.txt`.
