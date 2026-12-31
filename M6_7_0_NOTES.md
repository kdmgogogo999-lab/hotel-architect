# M6.7.0 — 「나홀로 도시 키우기」 2단계 (🤖 뚝딱 로봇공장 · 💻 반짝 소프트 · 🚢 물결 무역 · 🎮 두근 게임회사 · 🏦 통통 은행) + 통합 지갑 + ★4.0 해금 사다리

- 빌드: `BUILD=M6.7.0` · `data-build-end="M6.7.0"` · 미니앱 `e087ab6f-3c6d-45a4-9a25-108b85a9c105`
- 소스: `m2_parts/m67_city_branch.js` (신규) + `build_m3.py`(m67 주입 · BUILD=M6.7.0) · `m2_parts/m3_ui_extra.js`·`m2_parts/m3_view.js`(BUILD 태그 M6.7.0)
- 검증: `tests/m670_city_branch_qa.py` (S0~S5) · `data/m670_report.json` · `data/m670_store_clean_scan.json`
- 스크린샷: `screenshots/m670_city_branch_overview.png` · `screenshots/m670_branch_switch_and_wallet.png`

## 1) 해금 사다리 & 지점 스위처
- 1호점(나홀로 호텔 키우기) 상단 두 번째 줄 우측에 컴팩트 지점 스위처 `#m67Switch` — `🏨 호텔` ↔ `🔒 도시 ★4.0`(잠김) / `🏙️ 도시`(해금 후). 겹침 0px.
- 잠김 상태에서 `🔒 도시 ★4.0` 탭 → 조건 모달 `🏙️ 2단계 · 나홀로 도시 키우기`
  - `⭐ 1호점 평판 X.X / ★4.0` 진행 게이지 · `💰 오픈 투자금 100,000원 (10만)` · `[🏙️ 해금하고 오픈하기]`
  - 조건 미충족 시 버튼 `.off` + 토스트로 부족 조건 안내(차감 0).
  - 해금 조건: `1호점 평판 ★4.0 이상` (필수) + `100,000원` (10배 스케일 · `M67_BAL.unlockCost`).
  - 해금 축하: `🎉 호텔 평판 ★4.0 달성! 이제 호텔 너머, 나홀로 도시 키우기가 열렸어요!`

## 2) 도시 5개 산업 구역 (1호점 1F~5F 층 레일에 대응) — 우측 구역 레일 `#m67Rail`
| 구역 | 이름 | 해금 조건 | 전용 시설 (10배 스케일) |
|---|---|---|---|
| 1구역 | 🤖 뚝딱 로봇공장 | 도시 오픈 시 기본 | ⚙️ 기본 라인 20,000 · 🦾 자동화 로봇 암 45,000 · 🤖 스마트 AI 조립라인 90,000 · 🏭 무인 풀오토 팩토리 180,000 (자동 입금) |
| 2구역 | 💻 반짝 소프트 | 도시 점수 2 + 50,000원 | 📱 앱 스튜디오 30,000 · ☁️ 클라우드 센터 60,000 · 🧠 AI 연구소 120,000 (성장형 Lv^1.55 자동 입금) |
| 3구역 | 🚢 물결 무역 | 도시 점수 5 + 80,000원 | 📦 화물 터미널 35,000 · 🚢 수출선 70,000 · 🏗️ 항만 크레인 140,000 (주기 수확 정산) |
| 4구역 | 🎮 두근 게임회사 | 도시 점수 8 + 120,000원 | 🕹️ 게임 스튜디오 40,000 (자동) · 👾 히트작 스튜디오 80,000 · 🏆 e스포츠 아레나 160,000 (히트작 출시 수확) |
| 5구역 | 🏦 통통 은행 | 도시 점수 11 + 200,000원 | 🏦 시티 은행 본점 50,000 · 💎 금고 타워 110,000 · 📈 증권 거래소 250,000 (안정 배당 자동 + 도시 전체 수익 증폭) |
- 업그레이드: `기본가 × 1.6^Lv` (최고 Lv.5)
- 시너지 (`M67_BAL`): 🏦 은행 Lv당 타 구역 +20% · 🎮 게임 Lv당 타 구역 +8% · 🤖 로봇 Lv당 💻 소프트·🚢 무역 +12% · 💻 소프트 Lv당 🎮 게임·🚢 무역 +12%
- 자동 입금 3계열(로봇·소프트·은행) + 수확 정산 2계열(무역 수출·게임 히트작) — 수확 준비 시 캔버스에 골드 `!` 배지 + `fanfare`/`coin`
- 구역 해금: 잠긴 구역 레일에 `🔒 5만/8만/12만/20만` 표시 → 탭 → 조건 모달(도시 점수 게이지 + 해금비) → `[해금하고 열기]`

## 3) 시티 전용 화면 (`#m67City` — fixed inset 0 · z 30)
- 도심 야경 캔버스 `#m67Canvas`: 구역별 테마 하늘 그라데이션(네이비·인디고·틸·퍼플·네이비골드) · 별·달 · 원경 스카이라인 실루엣 골드 창문 · 아스팔트 도로 점선 · 빈 땅(점선 ＋) · 시설 빌딩(골드 창문·Lv 표시·진행 바·수확 배지)
- 상단 헤더: `🏙️ 나홀로 도시 키우기` · `💰 통합 지갑`(한국어 단위 `1.5만`·`147만`, 툴팁 정확값) · `1구역 · 뚝딱 로봇공장` · `⭐ 1.5 / ★4.0` 게이지 · `점수 2/12` · 스위처 `[🏨 호텔][🏙️ 도시]` · 3단계 티저
- 하단 범례: 현재 구역 전용 시설 버튼(가격 한국어 단위) → 첫 빈 땅 건설 모달
- 빈 타일 탭 → `🏗️ 무엇을 지을까요?` 원터치 건설 모달(아이콘 + 시설명 + 한 줄 키워드 + 정확 가격)
- 시설 탭 → 시설 모달: 수입/시너지/다음 입금(수확)·업그레이드(다음 Lv 수입 미리보기)·수확·닫기
- 도시 평판: 도시 점수(전 구역 시설 Lv 합) `12` = ★4.0. 달성 시 `🎉 시티 ★4.0 달성! 3단계 🔒 게임회사 키우기 준비 중`
- `🗺️ 다음 이야기` 모달(기존 m66 라우팅 위에 m67 이 교체): 2단계 `나홀로 도시 키우기` 실시간 진행도 게이지 행(해금 후 탭 → 도시 바로 진입 / 미해금 탭 → 조건 모달) · 3단계 `나홀로 귀여운 게임회사 키우기` `🔒 추후 업데이트 예정` 잠김 행(버튼 없음 · 클릭 무동작) · 4단계 관광지 🔒
- 시민 코멘트(건설 시): `로봇팔이 뚝딱뚝딱, 오늘도 열일 중!` · `소프트 신작 대박! 다운로드가 쭉쭉!` · `무역선 출항! 공장 물건이 돈으로 돌아옵니다!` · `은행 생기니까 도시가 부자 된 기분이에요!`

## 4) 통합 지갑(공유 자금) — 원자적 단일 원장
- localStorage 키 `ha_m67_ledger_<slotId>`: `{ v, sum, body:{ slot, rev, cash, cur, txIds[≤160], last:{id,delta,reason,at}, updatedAt } }` — body 해시(`hashStr`) read-back 검증
- `tx67(txId, delta, reason)`: ① `txId` 가 `txIds` 에 있으면 무동작(멱등) ② 지출 후 잔액 < 0 이면 거부 ③ 원장 먼저 쓰기 + read-back 검증 → 실패 시 `{ok:false, reason:'ledger_write'}` · `G.cash` 불변(fail-closed) ④ 성공 시에만 `G.cash` 반영
- 호텔↔시티 전환 `switch67`: 미리보기·고스트·모달 정리(`__HA_M63_FLUSH__`·`m43CancelPreset`·`closeModal`) → 원장에 `sw:<slot>:<seq>:<branch>` 커밋(read-back) → `G.m67.cur` 변경 → `saveState(true)` → 실패 시 원장·cur 롤백(전환 취소)
- `saveState` 래핑: 저장 성공 시 원장 `cash`·`cur` 를 스냅샷과 재정합(호텔 수입 변동분)
- `restoreSnap` 래핑: `G.m67` 복원(구 세이브는 없는 필드 → 기본값 · **미해금 시 localStorage 쓰기 0**) · 해금된 슬롯만 원장 재정합
- 도시 모드에서는 호텔 시뮬레이션 일시정지(`__HA_M58__.simPaused` 래핑 · 호텔 시간·수입 정지 → 통합 자금 오염 0) · 5초마다 자동 저장

## 5) 공개 API `window.__HA_M67__`
`BAL · SECTORS · state() · info() · unlockInfo() · unlock() · openUnlock() · switchTo(target) · switchSector(si) · sectorInfo(si) · unlockSector(si) · openSectorUnlock(si) · openBuild(idx) · openBuilding(bi) · build(idx,facId) · upgrade(bi) · collect(bi) · tick(dt) · tx(txId,delta,reason) · ledger() · ledgerKey() · slot() · income(si,lv,facId) · incomeOf(si,bi) · upgradeCost(si,bi) · points() · rep() · openRoadmap() · patchRoadmap() · toast(m) · mode() · draw() · geom() · resetStats()`

## 6) QA 결과 — `tests/m670_city_branch_qa.py` (ALL PASS · `data/m670_report.json`)
- **S0 정적 + 클린 스캔**: `BUILD=M6.7.0` · `data-build-end` · `__HA_M67__` 주입 · 5구역/시설/10배 상수 토큰 전부 OK · 클린 스캔 **23파일 0건**(`data/m670_store_clean_scan.json`)
- **S1 구 세이브 호환 + 잠김 게이트**: 실제 300게임일 무치트 세이브(런 B · day 301 · 평판 4.43 · 28구역 · 133가구 · 직원 10) 로드 → 1호점 데이터 그대로 · 시티 잠김 · **m67 localStorage 쓰기 0** · reload 후에도 데이터 유지·평판 유지
  - `★3.9`(예: rep 72.5×5) → 해금 불가(`reason:'stars'`) · 차감 0 · 원장 생성 0 · 모달 `data-m67ok="0"`
  - `★4.0` + `99,999원` → 해금 불가(`reason:'cash'`) · 차감 0 · 모달에 `지금 9.9만원`
  - `★4.0` + `100,000원` → `[🏙️ 해금하고 오픈하기]` → 해금 · 잔액 0 · `body.m67-city` · 원장 `unlock:<slot>:city` 커밋 · 축하 토스트 `🎉 호텔 평판 ★4.0 달성! 이제 호텔 너머, 나홀로 도시 키우기가 열렸어요!` · 재호출 멱등(이중 차감 0) · reload 후 도시 화면 유지
- **S2 해금 → 도시 건설 → 수익 → 시너지 → 통합 지갑**: 캔버스 도심 야경 픽셀 검증(어두운 네이비 59% · 골드 창문 56+) · 5구역 레일(1구역 보는 중 · 🔒 5만/8만/12만/20만) · 범례 → 건설 모달 `[기본 라인 20,000 · 로봇 암 45,000 · AI 라인 90,000 · 풀오토 180,000]` → 건설(20,000 차감 · 원장 일치) · 캔버스 빈 타일 탭 → 로봇 암(45,000) · `tick(48)` 자동 입금 **4,050원 정확**(450×3 + 900×3 · 횟수·합계·원장 일치) · 2구역 해금 50,000 → 앱 스튜디오 30,000 → **로봇 시너지 +24% = 806원** · 업그레이드 48,000(×1.6) → Lv.2 2,360원(Lv^1.55) · 클라우드 60,000(점수 5) → 3구역 해금 80,000 → 화물 터미널 35,000 → `tick(30)` 수확 준비 → 건물 탭 모달 → 수확 **+3,710원**(로봇 +24% · 소프트 +36%) · txId 중복 0 · ledgerFails 0 · 저장 후 원장=잔액
- **S3 10회 왕복 + reload**: 호텔↔도시 10왕복(스위치 20회) + 매 방문마다 건설/틱/업그레이드/구역 해금/건설/틱/업그레이드/틱/건설/틱 → **매 전환·매 도시 체류의 원장·잔액·기대값 오차 0.00원** · txId 36개 전부 고유 · dupTx 0 · ledgerFails 0 · reconciles 0(왕복 중 재정합 불필요 = 정확 동기) · 호텔 데이터(day/goals/zones/insts/staff/rep) 유실 0 · 도시 시설·레벨 보존
  - reload(호텔) → 잔액 1,666,316=원장=기대 · 호텔/도시 데이터 그대로 · reload(도시) → cur=city · 도시 화면 유지 · 잔액=원장
  - txId 멱등: 같은 `qa:dup:1` 2회 → 1회만 차감(1,000원) · 2회째 `dup:true` · fail-closed: `Storage.prototype.setItem` 원장 키 예외 → `{ok:false, reason:'ledger_write'}` · **G.cash 불변** · 원장 rev/cash 불변 · 복구 후 같은 txId 재시도 1회만 차감
- **S4 ★4.0 티저 + 겹침 0px (384×824)**: 도시 점수 12/12 → 평판 ★4.0 · 5개 구역 모두 해금 · 티저 `🎉 도시 ★4.0 달성! 3단계 🔒 게임회사 키우기 준비 중` · 지갑 `💰 330만`(한국어 단위)
  - `🗺️ 다음 이야기`: 2단계 `나홀로 도시 키우기 ⭐ 4.0 / ★4.0 · 12/12` 실시간 진행도 · 3단계 `나홀로 귀여운 게임회사 키우기 🔒 추후 업데이트 예정 · 도시 ★4.0 달성!` (`aria-disabled="true"` · 버튼 없음 · 클릭 무동작) · 해금 후 시티 행 클릭 → 도시 화면 바로 진입
  - 도시 UI 겹침/잘림/가로넘침 0건(헤더 3행 · 지갑 · 구역 레일 5버튼 · 범례 4버튼 · 힌트 · 캔버스) · 호텔 상단 스위처 겹침 0px(속도·계절·목표 칩·스탯·확장·음소거)
  - 목표 칩(goalChip) 표시 중에는 스위처가 컴팩트(`🏨` + `🔒 도시`)로 자동 전환(MutationObserver + updateGuidePill 래핑) → m42 173상태 0건
  - 스크린샷: `screenshots/m670_city_branch_overview.png` · `screenshots/m670_branch_switch_and_wallet.png`
- **S5 핵심 회귀**: `tests/m665_audit_p1_qa.py` PASS(24.3s) · `tests/m664_preview_gallery_qa.py` PASS(29.0s) · `tests/verify_m1.py` **18/18**(5.1s) · `tests/m42_overlap_audit.py` **173상태 0건**(149.4s)
- 회귀 테스트 BUILD 상수 동기화: `m661/m662/m663/m664/m665` `BUILD='M6.7.0'` · `m2_parts/m3_ui_extra.js`·`m3_view.js` BUILD 태그 M6.7.0

## 7) OpenAssets CC0 도시 에셋 (M6.7.1 후보 — 이번 릴리스 미적용)
- `data/openassets_city_picks.md` · `assets/openassets_city_candidates/`(합성 시트 `00_city_primary_picks_contact_sheet.webp` + `openassets_city_candidates.json`) 준비 완료 — 1순위 18종(1.32 MiB): 로봇팔/미니로봇 · 글래스 빌딩/서버랙/PC · 컨테이너 바지선/크레인/컨테이너 · 아케이드 캐비닛/네온 아치/트로피 · 은행 홀/철제 금고/금괴 · 도로 교차로/가로등/벚꽃
- 이번 M6.7.0 은 Canvas 2D 도형 + 이모지 메타포 빌딩으로 안정 릴리스 — 18종 아틀라스 베이크·3D 스프라이트 적용은 **M6.7.1** 후속 (구역별 시설 스프라이트 교체 후보: 🤖 로봇 라인 → 로봇팔/미니로봇 · 💻 소프트 → 서버랙/PC · 🚢 무역 → 컨테이너 바지선/크레인 · 🎮 게임 → 아케이드/네온 아치/트로피 · 🏦 은행 → 은행 홀/금고/금괴 · 도로/가로등/벚꽃 → 배경 데코)

## 8) 배포·릴리스 기록 (2026-12-31)
- 미니앱 `e087ab6f-3c6d-45a4-9a25-108b85a9c105` 업데이트: 페이지 + 22파일(23파일 · `preview/`·SFX·아틀라스 포함) · `index.html` 3,181,034B
- 저장값 보존: 배포 전 `mini-app state get` **170키** → 배포 후 **170키** (누락 0 · 추가 0 · 크기 변경 0) — 미해금 상태라 m67 키 신규 생성 0
- `mini-app pull` md5 **`e320bf894ad4a43f1a34fc771df2bb9f`** = 로컬 `mini-apps/hotel-tycoon/index.html` md5 일치
- GitHub `kdmgogogo999-lab/hotel-architect` main **`388ee4e0ff313b18c73bec72a87eacf0a4d08f53`** 푸시 · tag `v6.7.0` 푸시
- GitHub Release **v6.7.0** https://github.com/kdmgogogo999-lab/hotel-architect/releases/tag/v6.7.0 (id 505181113) — asset `hotel-architect-m670-runnable.zip` (4,171,084B · 23파일 · sha256 `dbe5de92465e144e75ae99306cd53d5e1261c815f71b31e1f98312c1ec2668e6` · asset id 977241068) · **재다운로드 HTTP 200 · sha256 일치 확인**
- QA: `tests/m670_city_branch_qa.py` S0~S5 **ALL PASS** · `tests/m665_audit_p1_qa.py` PASS · `tests/m664_preview_gallery_qa.py` PASS · `tests/verify_m1.py` 18/18 · `tests/m42_overlap_audit.py` 173상태 0건
