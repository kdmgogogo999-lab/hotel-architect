# M6.7.10 — 「나홀로 호텔 키우기」 🖱️ 전수 클릭 감사·무반응 수리·정보 카드 + 🗺️ 땅 확장 복도 이상 부착 P0 수정 (BUILD=M6.7.10)

- 요청: 동명님 `#19563` *"1호점 클릭안되는곳있다고한다 / 클릭안되는곳 다찾아서 확인하고 클릭했을때 정보안오는거 정보나오게 해줘"* · `#19577` (댓글 제보 감사 문구) · **`#19590` P0** *"땅을 확장했더니 지멋대로 복도가 저렇게 붙었어"* (실기기 스크린샷 `attachments/2027-01-01/1000063250-...jpg`) · `#19602` *"모든층 다같이 하는거지?"*
- 대상: 1호점(스토어 배포판 `e087ab6f-3c6d-45a4-9a25-108b85a9c105`). `city_v2/` · 2호점 테스트 미니앱(`ef786345-…`) 무접촉 · `CITY_PUBLIC_ENABLED = false` 유지 · `#m664PreviewBtn` 숨김 캡처 버튼 유지 · 홍보 JSON(`data/m677_store_promo_screens.json`) 무변경 · **새 저장 키 0** · 저장값 **171/171키** 보존.

---

## 1) P0 — 🗺️ 땅 확장 시 복도가 지멋대로 붙던 버그 (1F~5F 전 층)

### 정확한 원인 (파일·함수)
| # | 원인 | 파일 · 함수 | 실측 |
|---|---|---|---|
| ① | **땅 확장이 보고 있는 층 타일 1개만 바꾸고 `G.cols/G.rows` 전역을 바꿈** → 나머지 4개 층 타일 길이와 어긋남 (서·북 확장은 그 층 구역만 밀고 다른 층·전 층 손님·직원은 안 밀음) | `backup/m1_index.html` `expandLand(dir)` · `shiftWorld(dx,dy)` (M1 코드, 다층 M6.1 이후 그대로 남아 있었음) | 4F 에서 `west` 확장: 4F 방 좌표 +6 이동, 1~3F·5F 구역은 그대로 · 4F 타일만 42칸 폭, 나머지 층 36칸 → `saveState(true)` 뒤 reload 시 4F·5F 잠금·빈 층으로 되돌아감(저장 검증 실패 → 직전 정상본 복원). 실기기 스크린샷의 `저장되지 않았어요` 토스트와 일치 |
| ② | **320ms 주기 자동 복도 재고정** — 2~5F 복도를 언제나 고정 좌표 `4..19 × 7..8` 로 다시 씀 | `m2_parts/m64_quests_and_topfloors.js` `ensureTopCorridor64(f)` ← `m64EnsureAllCorridors()` ← `setInterval(…, 320)` | 서·북 확장으로 복도가 `10..25` 로 밀린 직후 320ms 안에 `corZ.x1 = nl(4) … corZ.x2 = nr(19)` 로 되돌아가 **밀린 방(13..21) 위/옆으로 복도가 ㄷ·ㄹ 모양으로 붙고**, 예전 복도 자리(20..25)에는 구역 밖 **고아 카펫**이 남음. 그 결과 방·복도 `status:invalid` → **⚠ 경고 5개** (`z.status !== 'valid'` 일 때 `m3_view.js` 가 빨간 ⚠ pill 그림) |

### 수정
- **`m2_parts/m6710_fixes.js`(신규) — `expandLand` 를 층 인식으로 교체** (`M.expand`):
  - 동/서/북 확장 시 **5개 층 타일판을 같은 크기로 함께** 넓힌다(동: 각 층 오른쪽 +6 · 서: 왼쪽 +6 · 북: 위 +6, 1F 마지막 줄만 도로 유지).
  - 서·북 확장은 **모든 층의 구역·가구 좌표 + 전 층 손님·직원(경로 포함) + 입구**를 같은 만큼 함께 민다(`m6710ShiftAll`).
  - **구버전 흔적 자동 정리**(`m6710NormalizeFloors`) — v6.7.9- 에서 위층만 확장해 층별 타일 크기가 어긋난 세이브는 부팅 후 0.9s·2.6s 에 가장 큰 크기에 맞춰 **빈 잔디로 패딩**(기존 타일·구역·가구 삭제 0) → 더 이상 저장 실패·층 유실 없음.
  - 확장 뒤 `reindexZones/Instances → bumpTopology → refreshAll → slots(true) → ensureTopCorridors → saveState(true)`.
- **`m2_parts/m64_quests_and_topfloors.js` `ensureTopCorridor64` — 기존 복도 비파괴**:
  - 기존 복도는 **옮기거나 줄이지 않는다**. 같은 줄(y=7..8) 안에서 **일직선 연장만**(왼쪽 4까지·오른쪽 19까지, 빈 칸일 때만).
  - 다른 줄에 있는(구 세이브) 복도는 건드리지 않음.
  - **복도가 없는 층에는 자동 생성 금지**(구역이 있는 층은 null) — 복도는 랜딩 복도 또는 사용자가 `[복도 연장]`을 직접 탭할 때만 생긴다.

### 수정 전/후 실측 (4F · 방 2개 지은 뒤 `서쪽(+6칸)` 확장, 384×640)
| | 수정 전 (v6.7.9) | 수정 후 (v6.7.10) |
|---|---|---|
| 4F 구역 | corridor 4..19 · room 13..21 (방만 밀림) | corridor **4..25**(같은 줄 일직선 연장) · room 13..16 / 18..21 |
| 타일판 | 4F 42칸 vs 나머지 4개 층 36칸 (**불일치**) | **5개 층 모두 42칸** |
| 저장→reload | 4F·5F **잠금·빈 층으로 유실** | 5개 층·zones [6,4,2,3,1] 그대로 · audit corrupt=false |
| 경고(무효) 구역 | 다수 (⚠ 5개) | **0** |
| 구역 밖 고아 카펫 | 다수 | **0** |
| 스크린샷 | `screenshots/_m6710_tmp/before_west_broken.png` | `screenshots/m6710_expand_corridor_fixed.png` |

---

## 2) 🖱️ 전수 클릭 감사 → 무반응 수리 → 정보 카드

### 수정 전 감사 로그 (`data/click_audit_before.json` · v6.7.9 · Playwright 384×640)
- 인게임 DOM 클릭 대상 31개 · 타이틀 13개 · 캔버스 객체(구역·가구·직원·손님·입구) 14종 실측.
- **무반응(반응 0)**:
  - `#dayPill` 📅 날짜 칩 · `#moneyPill` 💰 코인 칩 · `#guestPill` 🏨 투숙객 칩 → 핸들러 자체가 없었음 (별점 알약 `#starPill` 만 평점 가이드가 있었음)
  - 출석판 지난/다음 날 칸 — 오늘 칸만 `<button>` 이고 나머지는 `div[data-m674day]` (핸들러 0)
  - ⚠ 경고(무효) 구역 — 탭하면 점검 패널은 열리지만 **결론형 "왜 + 고치는 법" 안내 없음**
  - 빈 잔디(빈 땅) 탭 — 아무 안내 없음
  - 타이틀 `DM소프트` 로고 · 호텔 슬롯 카드 본문 — 반응 없음
- 정상 확인(무반응 아님 · 개별 재확인): 🔊 음소거 · ⏸/1x · ＋/－/⌖ 줌·이동 · 도크 접기(`▼ 접기`→`▲ 열기` 82→27px) · 로드맵 알약(문구 접힘) · 🏆 랭킹 · 🎬 타이틀 · 📋 점검 · 🏷️ 라벨 · 층 레일(층 선택 모달) · ✨ 몽글(토스트) · 📸 앨범(모달) · 👑 단골(토스트) · 🎁 미션(모달) · 도크 3버튼(방/시설/직원) · 🗺️ 확장(모달) · ⭐ 평점 가이드 · 캔버스 구역/가구/직원/손님/입구 아치(점검 패널 · 직원 카드 · 손님 정보) · 출석 오늘 칸(확인 모달) · 🎉 EVENT 배너 · 🏆 랭킹/인증 · 🆕 업데이트 소식 · 시작하기 · + 새 호텔 · 이름 저장.

### 수정 (정보 카드 `#m6710InfoWrap` · `m2_parts/m6710_fixes.js`)
- 크림/우드 톤 카드(z 9000, 하단 정렬 · `role=dialog`) · **탭했을 때만 열림** · `✕` · 바깥(딤) 탭 · **8초 자동 닫힘** · 카드 본문 탭은 유지.
- 결론형 한 줄/팩트:
  - **📅 날짜 칩** → `8일차 · 15:12` — 게임 시계 · 하루 120초(1배속 2분) · 다음 정산까지 N초 · 시간대(낮/저녁/밤).
  - **💰 코인 칩** → `보유 코인 1,063원` — 오늘 매출(객실·식당·바·스파·헬스 내역) · 오늘 공사·확장 지출/환급 · 어제 정산 순이익.
  - **🏨 투숙객 칩** → `이 층 객실 N개 중 M개 사용 중` — 투숙/이동/시설/프런트 대기 인원 · 누적 체크인·리뷰 · 빈 방 안내.
  - **출석판 지난/다음 날 칸** → `3일차 · 아직이에요` — 보상(+1,000원 / 7일차 🎰 직원 뽑기) · 열리는 시점(하루에 한 칸 · N일 뒤) · 완료/오늘/내일 구분. (오늘 칸은 기존 확인 모달 그대로 → 🤝 무변경)
  - **⚠ 경고 구역** → `「객실 1」 — 왜 경고가 떴나요?` — 사유(문 없음/문 막힘/필수 가구 없음/동선 끊김) + "고치면: [🚪 문 자동 달기]…" + 버튼 **[🚪 문 자동 달기]**(m63 `recover('autodoor')` 원클릭 복구) · [📋 점검 패널].
  - **빈 잔디** → `빈 잔디 (x, y)` — 다음 행동 안내 + [🛏️ ＋ 방] · [🍽️ 시설] 버튼.
  - **타이틀 로고** → `나홀로 호텔 키우기 · v6.7.10` (ⓒ 2026 DM소프트 · K.D.M · 게임 소개)
  - **타이틀 호텔 카드** → 호텔명 · `1일차 · 3,000원` · "카드를 탭하면 선택 · [시작하기]로 바로 들어가요".

---

## 3) 인게임 `🆕 업데이트 소식` (`m2_parts/m673_patch_notes.js`) — 최신 `v6.7.10`
- `💬 한또니 님 제보 반영 감사! "댓글로 클릭이 안 되는 곳을 알려 주신 분 덕분에 전체 화면을 꼼꼼히 점검해 고쳤습니다. 함께 게임을 만들어 주셔서 진심으로 감사합니다!"` (닉네임·개인정보 0 · 맨 위)
- `🗺️ 땅 확장 시 복도가 이상하게 붙던 버그 수정 — 1F~5F 모든 층에서 땅만 깔끔하게 넓어져요`
- `🖱️ 눌러도 반응이 없던 곳 수리 — 날짜·코인·투숙객 칩, 출석 지난/다음 날 칸을 누르면 지금 정보를 한 줄로 보여줘요`
- `⚠️ 경고 표시를 누르면 왜 경고인지와 고치는 방법을 바로 알려줘요`
- `v6.7.9` → `latest:false` · 도시 스포일러 0.

---

## 4) QA — `tests/qa_m6710.py` S0~S3 (Playwright `--disable-webgl`)
- **S0 정적**: BUILD=M6.7.10(html/build_m3/m3_ui_extra/m3_view/파트 5종) · `m6710_fixes.js` 주입(`__HA_M6710__` · `m6710InfoWrap`) · 파트 내 localStorage 0 · `expandLand` 교체 토큰 · m64 비파괴 토큰(`corZ.x1 = nl; corZ.x2 = nr;` · 옛 `corZ.y1 = 7; … y2 = 8;` 0) · m673 v6.7.10 최신(한또니 님 제보 반영 감사 · 땅 확장 시 복도 · 경고 표시) · v6.7.9 `latest:false` · `#m664PreviewBtn` 유지 · 홍보 JSON 바이트 동일 · `CITY_PUBLIC_ENABLED=false` · 새 저장 키 0 · 클린 스캔 23파일 0건 · `index.html` **3,709,599B** < 3.8MB · 문서(README/ROADMAP/NOTES)
- **S1 클릭 감사(수정 후)**: 📅/💰/🏨 칩 → 카드(열림·제목·2줄 이상·화면 안) · ✕ 닫기 · 바깥(딤) 탭 닫기 · 자동 닫힘 · 기존 반응 유지(⭐ 평점 가이드 · 도크 접기 · 🔊 토글 · 층 레일 모달) · ⚠ 경고 구역 탭 → 카드(이유+고치는 법+버튼) → `[🚪 문 자동 달기]` → `no_door` 해소(정상 구역 복귀) · 빈 잔디 → 카드([🛏️ ＋ 방]) · 정상 구역 → 점검 패널 유지 · 타이틀 출석 3일차 칸 → `3일차 · 아직이에요` 카드 · 오늘 칸 → 기존 확인 모달 · 로고 → v6.7.10 카드 · 호텔 카드 → 요약 카드 · **모바일 뷰포트 3종(384×640 · 360×640 · 384×824) 카드 화면 안** · 콘솔 오류 0
- **S2 1F~5F × 동/서/북 = 15케이스 땅 확장**: 복도 자동 생성 0(복도 수 증가 0) · 복도 y줄 유지(옮김 0) · 줄이지 않음 · 일직선 연장만 · 다른 구역은 정확히 같은 만큼 이동·상태 유지 · 경고 구역 0 · 고아 카펫 0 · 전 층 타일 크기 = G.cols×G.rows · 부지 증가분(+6/-) · 구역·가구 수 유지 · 콘솔 오류 0 — **15/15 PASS**
- **S2b 저장→reload**: 4F 서쪽 확장 후 저장 성공 · reload 뒤 `cols 42` 유지 · 5개 층 전부 해금 유지 · zones [6,4,2,3,1] 유실 0 · audit corrupt=false
- **S3 스크린샷 4장**(서로 다른 화면 · md5): `screenshots/m6710_click_audit_info_card.png`(a3f0cefd…) · `m6710_warn_card.png`(b65547af…) · `m6710_expand_corridor_fixed.png`(b89b6921…) · `m6710_title_att_card.png`(0d5eefc7…)
- **회귀**: `tests/verify_m1.py` 18/18 · `m673_patch_notes_qa.py` ALL PASS · `m674_ranking_attendance_qa.py` ALL PASS · `m675_attendance_fix_qa.py` ALL PASS · `m676_day_badge_sync_qa.py` ALL PASS · `m677_promo_capture_qa.py` ALL PASS · `m678_review_prompt_qa.py` ALL PASS · `qa_m679.py` ALL PASS · 클린 스캔 23파일 0건
- **기존 QA 동기화**: m673/m674/m675/m676/m677/m678/qa_m679 `BUILD='M6.7.10'` · 최신 소식 `v6.7.10` 으로 기대값 갱신(m673 S3 369 첫 화면은 최신 v6.7.10 노출 확인) · m674 S2 toBlob 대기 400→1500ms · m676 S2·qa_m679 S2 날짜 하드코딩('2027-01-02') → 실제 도장일 기준 다음 날 계산(자정 넘김 대응)

## 5) 배포·Release
- 미니앱 `e087ab6f-3c6d-45a4-9a25-108b85a9c105` `mini-app update --file mini-apps/hotel-tycoon/index.html --seen p4IerbzxtRaSaJRCLhanBBenigioknESGrNkaWGuOsig` → `ok: updated` (page + 22 files · **171 saved values kept**) · 새 page seen `p4IerbzxtRaSaJRCLhanBBaUDUD6fNE15rEZ6dPw7H8g`
- `mini-app pull ... --out data/m6710_pull_index.html` md5 **2befce7d90ce38d5e3c1b0399e0dce7d** = 로컬 `mini-apps/hotel-tycoon/index.html` · `index.html` **3,709,599B**
- 저장값 **171/171키** 이름·크기 전부 동일 보존 (`data/m6710_state_before_keys.json` ↔ `data/m6710_state_after_keys.json` · missing 0 · new 0 · changed 0)
- GitHub `main` 커밋 **63a4f75** 푸시(M6.7.10 관련만 스테이징 — `city_v2/`·`assets/openassets_*` 등 다른 작업분 제외) · tag **v6.7.10** → 63a4f75.
- Release **v6.7.10** https://github.com/kdmgogogo999-lab/hotel-architect/releases/tag/v6.7.10 (id 506608141) — asset `hotel-architect-m6710-runnable.zip` 4,421,685B · 23파일 · sha256 `b518022dbb6106c33663f5132f0821d38bc677f4aba766791d41dddeba834928`(asset digest 일치) · 재다운로드 HTTP 200·sha256 일치·zip 무결·zip 내 `data-build-end="M6.7.10"`.
  - 참고: `gh api repos/…/releases -X POST --input` (target_commitish 생략 — 태그가 이미 있으면 422) → `gh release upload v6.7.10 hotel-architect-m6710-runnable.zip`.
- 산출물: `data/m6710_report.json` · `data/m6710_store_clean_scan.json` · `data/m6710_deploy_result.json` · `data/m6710_pull_result.txt` · `data/m6710_pull_index.html` · `data/click_audit_before.json` · `data/m6710_release_body.md`

## 6) 후속 — `v6.7.10` 감사 문구에 제보자 명시 (2027-01-02)
- 동명님: `이번업데이트는 한또니 님의견이였으니까 명시해드려`
- `m2_parts/m673_patch_notes.js` v6.7.10 첫 항목: `💬 한또니 님 제보 반영 감사! "댓글로 클릭이 안 되는 곳을 알려 주신 한또니 님 덕분에 전체 화면을 꼼꼼히 점검해 고쳤습니다. 함께 게임을 만들어 주셔서 진심으로 감사합니다!"` (그 외 문구·코드 무변경 · 코드 diff 1줄 · `index.html` 3,709,599B → **3,709,616B**)
- 캡처: `screenshots/m6710_patch_notes_hanttoni.png` (384×824 · `tests/capture_m6710_hanttoni.py`) · 콘솔 오류 0
- QA: `tests/m673_patch_notes_qa.py` ALL PASS · `tests/qa_m6710.py` S0~S3 ALL PASS (테스트 기대 문구 4파일 `한또니 님 제보 반영 감사` 로 동기화)
- 배포: `mini-app update` → `pull` md5 `f6076649a25472f8e209c1b336e63686` 일치 · 저장값 **171/171키** 보존 (missing 0 · new 0 · changed 0)
- Release `v6.7.10` asset `hotel-architect-m6710-runnable.zip` `--clobber` 교체 · 23파일 · 4,416,299B · sha256 `a6afd4d5926031f8574e08e6ebe815dcb15e686afb4a9e1fa823fe4e13ab3a53`
