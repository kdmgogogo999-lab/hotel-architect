# M6.5.6 — 「나홀로 호텔 키우기」 타이틀 저장 슬롯 시작/이어하기 직접 버튼 + 새 호텔 시작 버튼 정리 + 경미 UI P2

- **BUILD**: `M6.5.6` (`data-build-end="M6.5.6"`)
- **신규/수정 파트**: `m2_parts/m34_extras.js`(슬롯별 `시작하기/이어하기` 판정 `m34SlotIsFresh`·`m34LiveProgressed`·`m34SnapshotProgressed` · 카드 우측 `data-go` 버튼 렌더 · `m34QuickEnterSlot` · `m34StartNewFromTitle` · `summary.played` 플래그 · 기본 이름 중복 회피) · `build_m3.py`(점선 `＋ 새 호텔 만들기` 제거, 하단 `+ 새 호텔 시작하기`, 부제 `나홀로 호텔에 오신 걸 환영해요`, `m34-pill-wide`) · `m2_parts/m3_style_extra.css`(`.m34-slot-go`/`.fresh`, `.m34-slot-now`/`.m34-slot-del` 간격, `.m34-pill-wide`, 직원 모달 `keep-all`·폭 보정) · `m2_parts/m40_extras.js`(슬롯 버튼/새 호텔 버튼 클릭 시 오프라인 원장 확인·팝업 즉시 표시) · `m2_parts/m64_quests_and_topfloors.js`(`m64ModalBusy` 인트로 열림 중 퀘스트 팝업 대기)
- **검증**: `tests/m656_title_ux_qa.py` (S0~S6) ALL PASS + 회귀 전수 PASS
- **스크린샷**: `screenshots/m656_title_screen.png`

## 1. [동명님 #14584] 타이틀 저장된 호텔 카드 우측 직접 버튼 — `m34_extras.js`
- 요청: "밑에 크게 이어하기말고 저장된곳옆에 이어하기 뜨게하면 더좋을거같은데 새로시작할때도 이어하기를 누르니까 다시하는기분이 아닌거같아"
- 각 저장된 호텔 슬롯 행 우측에 바로 누를 수 있는 **`시작하기` / `이어하기`** 버튼(`.m34-slot-go`, `data-go="<slotId>"`)을 배치. 클릭 시 `m34QuickEnterSlot(id)` → (다른 슬롯이면 `m34SwitchSlot`으로 저장·전환·로드 후) `m34EnterGame()` 즉시 진입.
- **초기 / 진행 판정** `m34SlotIsFresh(slot)`:
  - `summary.played` 플래그가 있으면 그대로 사용(신규 저장부터 기록: `m34LiveProgressed()`).
  - 플래그가 없는 **구 세이브**는 `summary.day > 1` 또는 `cash !== 3000`이면 진행으로 보고, `day=1·3,000원`이면 슬롯 버퍼 스냅샷을 읽어 `m34SnapshotProgressed()`로 판정 — 1일차·3,000원·로비 1개·카운터 1개(`LOB01`, starter)·직원 2명·기록 0·`m62.firstRoomDone=false`·상층 없음이면 **초기(시작하기)**, 하나라도 다르면 **진행(이어하기)**.
  - `buf`가 없는 새 슬롯은 초기(시작하기).
- `사용 중` 배지는 기존처럼 활성 카드에 작은 라벨(`.m34-slot-now`)로 유지. 384px 모바일 폭에서 행 높이 46px 한 줄 유지(2줄 깨짐 0, 말줄임 유지), `이어하기/시작하기` 버튼 61×34px, 휴지통(`.m34-slot-del`)과 7px 간격, 버튼·휴지통 모두 행 우측 정렬.
- `시작하기` 버튼은 초록 계열(`.m34-slot-go.fresh`), `이어하기`는 주황 계열.

## 2. [동명님 #14584] 하단 메인 버튼 정리 — `build_m3.py` · `m34_extras.js`
- 하단 큰 주황색 버튼 `#m34StartBtn`: 기존 `이어하기` 역할 제거 → **`+ 새 호텔 시작하기`** 고정. 클릭 시 `m34StartNewFromTitle()`:
  - 이름칸(`#m34HotelName`)에 새 이름을 적었으면 그 이름으로, **지금 호텔 이름 그대로면** 기본 이름(`새 호텔 N`, 중복 회피 루프)으로 `m34CreateSlot` → `saveState(true)` → `m34EnterGame()`.
  - 새 호텔은 `played:false`(초기)로 저장되어 슬롯에 `시작하기`로 표시됨. 튜토리얼/스토리 오프닝(`m49PendingNew`)은 기존처럼 새 호텔에서 표시.
- 기존 점선 **`＋ 새 호텔 만들기`(`#m34NewSlot`) 제거**(마크업·CSS·클릭 분기 정리) — 하단 버튼과 역할 통합.
- 하단 `화면 빈 곳을 더블탭(더블클릭)하면 바로 시작!` 힌트(`.m46-intro-hint`)는 그대로 유지 — 더블탭 시 현재 사용 중 슬롯 진입(`m46QuickStart`) 동작 보존.
- `이름 저장`(`#m34SaveName`)·`삭제된 호텔 (N)`(`#m35TrashToggle`)·휴지통 복구 기능 100% 보존(실탭 확인: 빈 휴지통 비활성, 삭제 2탭 확인 → `(1)` → 복구 버튼 노출).

## 3. 브랜드 문구 통일 · 하단 보조 버튼 정렬 — `build_m3.py` · `m3_style_extra.css`
- 부제 `몽글몽글 호텔에 오신 걸 환영해요` → **`나홀로 호텔에 오신 걸 환영해요`** (`m34EnterGame` 토스트도 동일하게 `🏨 나홀로 호텔에 오신 걸 환영해요!`).
- 하단 보조 버튼 3개: `💌 아이디어 보내기`에 `.m34-pill-wide { grid-column: 1 / -1; }` → 2열 전체 폭(326px, 1행 `🎁 이달의 선물`·`✈️ 지점 이적`과 좌우 정렬).

## 4. [뮤즈 #562 · GPT #563 P2] 경미 UI 마감
- **직원 빠른 고용 모달 문구 잘림/단어 중간 줄바꿈**: `.m40-sq-main b/small`·`.m40-fac-main b/small` 에 `word-break: keep-all` 적용 + `.m40-sq-ico` 폭 26→22px, `.m40-sq-hire` min-width 66→60px·padding 8→6px(nowrap)로 본문 폭을 넓혀 `조리·플레이팅 전담`이 `전/담`으로 잘리지 않게 정리. 384×824 스크롤 없음(본문 381/381), 384×369는 스크롤 유지(본문 315/244, 가로 넘침 0), 잘림 0·mid-word split 0.
- **오프라인 모달 겹침**: 진입 시 시설 퀘스트 팝업(`m64`)이 먼저 떠서 오프라인 수익 팝업(`m40OfflineAfterEnter` 600ms×5 재시도)이 뜨지 못하던 경합을 정리.
  - `m40_extras.js` 문서 클릭 위임: 슬롯 `data-go` 버튼/`#m34StartBtn` 클릭 시 `m40OfflineBootCheck()`+`m40OfflineAfterEnter()`를 **지연 없이 즉시** 실행(진입 직후 오프라인 팝업이 먼저 열림).
  - `m64_quests_and_topfloors.js` `m64ModalBusy()`: **타이틀(인트로) 열림 중**에도 대기 → 타이틀 위로 퀘스트 팝업이 겹쳐 뜨지 않음. 오프라인 모달을 닫으면(`나중에`) 대기 중 퀘스트 팝업이 기존 재시도 루프로 곧 표시.

## 5. 검증 실측 (`tests/m656_title_ux_qa.py`, S0~S6 ALL PASS)
- **S0 정적**: `BUILD=M6.5.6`·`data-build-end="M6.5.6"` · `+ 새 호텔 시작하기` · `나홀로 호텔에 오신 걸 환영해요` · 옛 부제 0 · `#m34NewSlot`/`＋ 새 호텔 만들기`/`.m34-new-btn` 0 · `.m34-slot-go`/`.fresh`·`data-go`·`m34SlotIsFresh`/`m34LiveProgressed`/`m34SnapshotProgressed`·`played: m34LiveProgressed()`·`m34QuickEnterSlot`·`m34StartNewFromTitle`·`.m34-pill-wide`·`word-break: keep-all`·`m64ModalBusy` 인트로 대기 · README/ROADMAP/노트.
- **S1 첫 부팅(새 사용자)**: 활성 1슬롯(`나의 첫 호텔`, `buf:null`, fresh) → 우측 버튼 **`시작하기`**(green .fresh), `사용 중` 배지 유지, 하단 **`+ 새 호텔 시작하기`**, 점선 새 호텔 만들기 없음, 부제 통일, `아이디어 보내기` 326px = 2열 전체 폭(full-width, 2행)·1행 버튼 160/160px 균등, 슬롯 행 46px 한 줄·자식 잘림 0, 더블탭 힌트 유지. `시작하기` 실탭 → 인트로 닫힘·1일차·3,000원·로비1·카운터1 진입, 저장 `played:false`.
- **S2 진행 슬롯 + 새 호텔 나란히(384×824)**: `SETUP`(방 4개+5F, `counts [26,1,1,1,7]`) → 이름 `전주 호텔` → `이어하기`(61×34). 하단 `+ 새 호텔 시작하기`에 `새 호텔 테스트` 입력 후 실탭 → 새 슬롯 생성·진입(1일차·3,000원·로비1·카운터1·`played:false`)·2슬롯. 타이틀: `전주 호텔` → **`이어하기`**, `새 호텔 테스트`(활성) → **`시작하기`**+`사용 중`. 두 행 46px 한 줄·잘림 0·휴지통 간격 7px·가로 넘침 0. `이어하기` 실탭 → `전주 호텔` 전환·진입(잔액 299,600·counts `[26,1,1,1,7]` 일치). `시작하기` 실탭 → 새 호텔 초기 상태 진입. 스크린샷 `screenshots/m656_title_screen.png`.
- **S3 보존 기능**: 이름칸이 현재 호텔명 그대로인 채 하단 버튼 실탭 → 중복 거절 없이 **`새 호텔 3`** 생성·진입(3슬롯). `이름 저장` 실탭 → 활성 이름 변경. 빈 휴지통 비활성 유지 → 슬롯 삭제 2탭 확인(`정말 삭제?`) → 휴지통 `(1)`·복구 버튼 1개 노출.
- **S4 구 세이브 호환**: `summary.played` 제거 후 reload — day1·3,000원으로 맞춘 **실제 진행본**(방 5개)은 스냅샷 검사로 **`이어하기`**, day1·3,000원 **초기본**은 **`시작하기`**.
- **S5 오프라인/퀘스트 팝업 겹침**: 오프라인 대기(2시간 9,000원) + 시설 퀘스트 대기(`q_restaurant`) + 타이틀 열기 → 900ms 동안 모달 0(타이틀 위 겹침 0) → 진행 호텔 `이어하기` 실탭 → **`🌙 오프라인 방치 수익`** 팝업 우선 표시 → `나중에 받기` → 250ms 뒤 **`🎯 시설 퀘스트 — 레스토랑`** 팝업 표시.
- **S6 384×369·직원 모달**: 384×369 타이틀 가로 넘침 0·슬롯 행 한 줄·우측 버튼 elementFromPoint 터치 가능. 직원 빠른 고용 모달 — 384×369 본문 스크롤 315/244·가로 넘침 0·모든 문구 잘림 0·mid-word split 0·b/small `word-break: keep-all` 12개 전부; 384×824 본문 381/381 스크롤 없음·mid-word split 0. 콘솔 오류 0.

## 6. 회귀 실측 (PASS)
- `tests/m655_commit_failclosed_qa.py` S0~S5 ALL PASS(전수) — S1 저장 실패 주입→`commit_save_failed`·핀/pre_restore 보존→재시도 성공·체크인 0→32 · S2 인덱스 실패 주입→`commit_index_failed`·`revision_future` 0·재시도 성공 · S3 정상 복원·재로드 · S4 UI P2 제목/태그/keep-all·내부 키 숨김 · S5 전담 직원 4종 고용·순찰·보너스·재로드 유지.
- `tests/m654_restore_pin_qa.py` S0~S5 ALL PASS — S1 30초 자동저장 보호→reload 복원→체크인 0→32 · S2 핀 변조/저장 실패 fail-closed·`corrupt_buffer_protected` · S3 `revision_future`/`audit_corrupt` 차단 · S4 immutable 최초 백업 불변 · S5 `pre_restore` 실패 중단·export 클립보드 Promise(성공/거부/예외/모두 실패 안내).
- `tests/m65_integrity_qa.py` ALL PASS (자정 경계 저장·재로드 가구 무결성·SFX·걷기/모션·평점 P2).
- `tests/verify_m1.py` **18/18 passed** · `tests/ui_smoke.py` smoke finished without exceptions · `tests/m42_overlap_audit.py` **173상태 issues 0건** (1차 실행에서 간헐 3건 — 재실행 0건 확인).
- 이전 QA 스크립트(`m58`·`m59`·`m60`·`m61`·`m601`·`m602`·`m611`·`m612`·`m613`·`m62`·`m63`·`m631`·`m632`·`m633`·`m64`·`m651`·`m652`·`m653`·`m623`)는 빌드 토큰만 M6.5.6으로 동기화했고 이번 라운드에서 재실행하지 않았다(이전 노트에 기록만 남김).

## 7. 배포 · 저장값 · 릴리스 (실측)
- 로컬 `index.html` **2,805,951 bytes** · md5 **`8f8ce26e976d5d39ee545037b955659b`** (`backup/m656_local_md5.txt` · `backup/m656_local_index.html`).
- 배포 전 저장값 백업 **166키**(`backup/m656_state_predeploy_keys.json` · `backup/m656_state_predeploy_values.json`) → `mini-app update e087ab6f-3c6d-45a4-9a25-108b85a9c105 --file /workspace/mini-apps/hotel-tycoon/index.html --seen p4IerbzxtRaSaJRCLhanBBeJCbcTqEENJiiBlRj2xqaw` → `ok:true, code:updated` (19 files · 표시명 `나홀로 호텔 키우기` · **166 saved values kept** · 새 seen `p4IerbzxtRaSaJRCLhanBBdr9kS-FA0rOuI_sCEUADC0`).
  - 앱 안내 경고 1건(`clipboard_blocked` — 기존 export 안내 그대로 정확 처리).
- `mini-app pull` → `backup/m656_pulled.html` md5 **`8f8ce26e976d5d39ee545037b955659b` = 로컬 md5** (일치).
- 저장값: 배포 전 166키 → 후 166키 · **누락 0 · 추가 0 · 크기 변화 0**(`backup/m656_state_compare.json`). 값 차이 33건은 전부 라이브 자동저장 슬롯(`ha_v4_slot_*` 32 + `ha_v1_map` 1)의 실시간 저장분(키·크기 동일).
- 릴리스 ZIP `hotel-architect-m656-runnable.zip` **3,814,895 bytes** · sha256 **`b59cf4124a64e71590a3df5ff2cad784007ab17adca63284c0e0da758a94bdfd`** · 20 files · 개인정보 0건(`@gmail`·전화번호·`user_saved_values`·이름 미포함).
- GitHub `kdmgogogo999-lab/hotel-architect` `main` 푸시 `0170e2f..9bf85ba` · feat 컴밋 **`9bf85ba3c9adf6ba0970359d626d52ffa91ee201`**.
- Release **v6.5.6**: https://github.com/kdmgogogo999-lab/hotel-architect/releases/tag/v6.5.6 (release id `503415739` · target `9bf85ba3c9adf6ba0970359d626d52ffa91ee201`).
- 에셋 `hotel-architect-m656-runnable.zip` (asset id `969350202`, state `uploaded`): 재다운로드 **HTTP 200** · **3,814,895 bytes** · sha256 **`b59cf4124a64e71590a3df5ff2cad784007ab17adca63284c0e0da758a94bdfd`** (64자 · 로컬 ZIP과 일치 · `backup/m656_asset.txt`).
- 셋톡 방 직접 발송은 하지 않았다(메인에서 보고 후 필요 시 요청).
