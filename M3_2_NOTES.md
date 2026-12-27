# 몽글몽글 호텔 아키텍트 — M3.2 · 🏠 작은 고시원 스타터 튜토리얼 (2026-12-26)

**미니앱**: `e087ab6f-3c6d-45a4-9a25-108b85a9c105` (몽글몽글 호텔 아키텍트)
**동명님 직접 피드백 (2026-12-26 07:45)**: `"처음에 너무 아무것도없어서 힘든거같아 튜트리얼로 작은 호텔이나 고시원같은거 하나로 시작하게 해줘"`
**배포 파일**: `mini-apps/hotel-tycoon/index.html` (341,833 bytes, 단일 페이지) + 아틀라스 5장(변경 없음)
**빌드**: `python3 hotel-architect-project/build_m3.py` (M1 백업 + M3 parts + `m3_meta.json` 인라인)
**백업**: `backup/m3_1_*`(M3.1 원본 5개: index·view·ui_extra·style·build), `backup/m3_2_index.html`·`backup/m3_2_m3_view.js`·`backup/m3_2_m3_ui_extra.js`·`backup/m3_2_m3_style_extra.css`·`backup/m3_2_build_m3.py`(이번 빌드)
**배포**: `mini-app update e087ab6f-…` → `ok: updated` · **"Its 26 saved values are kept"** · 배포 전후 키 목록 **26/26 동일** · `mini-app pull` 바이트 일치
**신규 산출물**: `tests/m32_qa.py`, `data/m32_qa_report.json`, `screenshots/m32_goshiwon_start.png`, `screenshots/m32_goshiwon_play.png`

---

## 1. 구현 내용

### ① 새 게임 기본 시작 = `🏠 작은 고시원` 스타터 (`newGoshiwonGame()`)
- 20×16 잔디 부지 + 맨 아래 석재 입구 길·아치·울타리(기존 `buildTiles()` 그대로) 위에 **아담한 1층 작은 고시원 1채**를 미리 세워 두고 시작.
- **평면(20×16, 입구 (7,15), 정문 (7,14))**:

| 구역 | 좌표 | 크기 | 바닥 | 필수·비품 가구 (전부 `ready`) |
|---|---|---|---|---|
| 🛎️ 로비 1 | x 6..9, y 11..13 | 4×3 (12칸) | 대리석 | `LOB01` 프런트데스크 (8,11) · `LOB06` 대형화분 (9,13) |
| 🛏️ 고시원 1 | x 2..4, y 11..13 | 3×3 (9칸) | 원목 마루 | `bed_001` 간이 매트 (2,11) · `room_009` 협탁 (4,13) |
| 🛏️ 고시원 2 | x 11..13, y 11..13 | 3×3 (9칸) | 원목 마루 | `bed_001` 간이 매트 (11,11) · `room_009` 협탁 (13,13) |

- 벽 37칸(앞 y=10 / 뒤 y=14 x=1..14 + 칸막이 x=1,5,10,14) · 문 3개: 정문 `(7,14)`(입구와 정렬), 고시원 1호 `(5,12)`, 고시원 2호 `(10,12)`.
- **시작 직원 3명**: 프런트 1 + 청소 1 + 인부 1 (`createStaff(role,{skill:3,silent:true})`, `hireCounts` 각 1 → 추가 고용비는 1.6배부터).
- **초기 자금 3,000원** (`START_CASH = 3000`).
- **바로 영업**: 시작 직후 세 구역 모두 `valid` (로비 2★·고시원 1★·고시원 2★), `spawnT = 2` → 첫 손님이 약 2초 뒤 입장 → 약 5.8초에 체크인 → **+23원** 수익 발생.
- 시작 인스턴스는 `paidTxId = 'tx_starter_g_…'` → 튜토리얼이 "시작 가구"와 "플레이어가 새로 놓은 가구"를 구분.
- `newGame()` 프리셋(샘플 호텔)은 기존 그대로: **헤드리스(`__HA_HEADLESS__`) / `?preset=1`** 에서만 사용 → `verify_m1.py` 18/18 무수정 PASS.
- **기존 M3.1 빈 부지 저장의 최초 1회 자동 이어하기**: `snapshot()/restoreSnap()` 에 `startMode`·`tutDone` 추가. 부팅 시 ① 저장 없음 → `newGoshiwonGame()` ② 저장이 M3.1- 형(`startMode === 'legacy'`)이고 **zones 0 · instances 0 · staff 0 · goals.completed 0** 이면 `newGoshiwonGame(); saveState(true)` 로 고시원 스타터에 이어 시작. 빈 부지로 새로 시작(`startMode='empty'`)한 뒤에는 다시 덮어쓰지 않음.
  - 동명님 현재 저장(`ha_m1_saveA/B`: 00:23 저장 · cash 7,062 · zones 0 · staff 0)은 다음에 앱을 열 때 자동으로 작은 고시원 스타터(3 구역·직원 3명·3,000원·튜토리얼 1/5)로 이어집니다 — 실제 저장값을 그대로 심어 부팅까지 재현 확인 완료.

### ② 고시원 튜토리얼 온보딩 카드 (1/5 ~ 5/5)
- 기존 `#guidePill`(하단 골드 알약: 단계 문구 + 행동 버튼 + `건너뛰기`)을 그대로 사용. 저장 키는 새로 `ha_m32_guide` (기존 `ha_m3_guide='0'` — 동명님이 예전 7단계 가이드를 숨겨 둔 값 — 과 분리해 **새 튜토리얼이 반드시 보이게** 함). 건너뛰면 유지, 운영 탭에서 고시원으로 새로 시작하면 다시 표시.
- 단계 판정(`window.__HA_M32__.tutorialStep()`):

| 단계 | 문구 | 버튼 → 동작 | 완료 조건 |
|---|---|---|---|
| **1/5** | `1/5 · 🧳 첫 손님 맞이 — 체크인을 지켜봐요` | `입구 보기` (입구로 카메라 이동) | `stats.checkins ≥ 1` |
| **2/5-a** | `2/5 · 🛏️ 빛나는 자리에 고시원 방 칠하기` | `방 자리 보기` → 구역 모드 `zone:room`, 추천 자리로 이동 | 추천 자리 `(6..8, 7..9)` 3×3 에 새 객실 구역 |
| **2/5-b** | `2/5 · 🧱 빛나는 자리에 벽 두르기` | `벽 세우기` → 벽 도구 | 둘레 16칸 중 빈 11칸(위 5·좌 3·우 3)에 벽 |
| **2/5-c** | `2/5 · 🚪 새 방에 문 달기 (빛나는 칸)` | `문 달기` → 문 도구 | 문 자리 `(7,10)` 탭 → `missing_furniture` 만 남음 |
| **3/5** | `3/5 · 🛌 원목 침대 이상 놓기` | `침대 고르기` → `item:bed_007` 원목 싱글침대(146원) | bed 티어 ≥ 2 배치 → 인부 시공 → 3번째 객실 valid → **목표 1 「소박한 시작」 달성** |
| **4/5** | `4/5 · 🪴 화분·협탁 같은 편의시설 놓기` | `화분 고르기` → `item:LOB06` | 시작 가구가 아닌 비-침대 가구 1개 |
| **5/5** | `5/5 · 👷 인부·수리공 한 명 더 고용` | `직원 보기` → 직원 탭 | 인부 ≥ 2명 또는 수리공 ≥ 1명 |
| 완료 | **`🎉 작은 고시원이 어엿한 미니 호텔로 컸어요!`** 토스트 + `G.tutDone=true` 저장 | — | — |

- **펄스 추천 표시**(`m3_view.js` + `window.__HA_M32_STATE__`): 2/5-a 추천 3×3 구역 골드 펄스 + `🟩 여기에 고시원 방을 그려요` / 2/5-b 벽이 필요한 11칸 각각 골드 펄스 + `🧱 빛나는 칸에 벽을 둘러요` / 2/5-c 문 달 자리 골드 펄스 + `🚪 여기에 문을 달아요`. 모두 `placeLabel` 로 safe-area clamp 대상에 포함.
- 단계 전환 토스트: `🧱 빛나는 칸을 따라 벽을 둘러요 (아래쪽 벽은 이미 있어요)` → `🚪 이제 빛나는 칸에 문을 달면 방 틀이 완성!`.
- 2/5 추천 자리는 기존 고시원 위쪽 벽(y=10)을 공유 → 벽 11칸(220원)+문(35원)만 들이고 안쪽 벽 `(7,10)` 을 문으로 바꾸는 동선. 프런트데스크를 `(8,11)` 로 옮겨 `(7,11)` 통로를 비워 둠.

### ③ 운영(📊) 탭 리셋 버튼 2종
- **`🏠 작은 고시원으로 새로 시작`** (`ops:reset`, wide 카드 · `추천 · 튜토리얼 5단계` · `시작 3,000원 · 바로 영업`): 확인 모달 `#goshiYes` → `newGoshiwonGame(); saveState(true)`, 튜토리얼 다시 표시, 카메라 리셋.
- **`🌱 완전 빈 부지로 새로 시작`** (`ops:empty`, wide 카드 · `정말 아무것도 없이` · `시작 7,062원 · 직접 배치`): 기존 `newEmptyGame()` 그대로(구역 0·가구 0·직원 0·손님 0·7,062원), 기존 7단계 빈 부지 가이드 유지.
- 두 카드는 `.tool-card.wide` 로 글자 잘림 없이 전체 라벨 표시.

### ④ M3.1 품질 그대로 유지
- 우하단 진단 알약 **`M3.2 · 3D ISO`**, 진단 모달 **`BUILD=M3.2`** · **`MODE=iso-baked`**, `data-build-end="M3.2"`, `__HA_DEBUG__().build='M3.2'`.
- safe-area 라벨 clamp(390·360px), 입구 아치 최상단 레이어, 접지 그림자 페더링, 노을/밤 색온도 틴트, 선택 가구 골드 글로우, `uid` 깊이정렬 tie-breaker, 뷰포트 컬링 — 코드/동작 변경 없음.
- **고시원 시작 카메라**(`centerCamera`, `startMode==='goshiwon'`): 구역+벽/문 경계로 건물 전체(정문·입구 아치까지)를 한 화면에 맞춤 → 390×844·DPR2 에서 **ppu 26.3** (건물 가로 ≈ 380px). 이후 확대는 기존 ＋/핀치 그대로.

---

## 2. 검증 결과 (전부 `--disable-webgl --disable-webgl2 --disable-3d-apis` · 390×844 DPR2)
| 검증 | 결과 |
|---|---|
| `python3 hotel-architect-project/tests/verify_m1.py` | **18/18 passed** (파일 무수정) |
| `python3 hotel-architect-project/tests/ui_smoke.py` | **예외 0** (`smoke finished without exceptions`) |
| `hotel-architect-project/tests/m32_qa.py` (신규) | **ALL PASS** — ①~④ 전부 |
| `hotel-architect-project/tests/m3_check.py` (M3.2 기대값·빈 부지 전환 추가) | **OK** |
| `hotel-architect-project/tests/m3_flow.py` (M3.2 기대값·리셋 2종 반영) | **OK** |

### `m32_qa.py` 상세
- **boot**: `mode 3d-iso` · `build M3.2` · `imgLoaded 5/5` · 배지 `M3.2 · 3D ISO` · `BUILD=M3.2 … MODE=iso-baked` · ppu 26.3 · fps **56~60** · 콘솔/페이지 에러 **0**.
- **① 시작 상태**: zones `로비 1(valid, 2★)` · `고시원 1(valid, 1★)` · `고시원 2(valid, 1★)` · staff `reception, cleaner, builder` · instances 6개 전부 `ready`(LOB01·LOB06·bed_001×2·room_009×2) · cash **3,000** · `startMode goshiwon` · `tutDone false` · day 1.
  - 첫 손님: **gameTime 6.1초에 체크인** · `totalRevenue +23` · cash 3,023 · 버블 `💳 고시원 1 1★` · 상태 `toRoom`.
  - 3일 방치 시뮬레이션(헤드리스): 20 체크인·리뷰 18개·현금 3,000→2,920 (일 매출 138~161 · 급여/유지비 180/일), 구역 3개 valid 유지(고장·막힘 0).
- **② 온보딩**: `1/5` 표시 · 라벨 4개(로비1·고시원1·고시원2·입구) safe-area 안 · 360px 폭에서도 전 라벨 안 (pulse 라벨 포함).
  - 2/5 펄스: `pulseRoom=true`, rec `(6..8,7..9)`, 라벨 `🟩 여기에 고시원 방을 그려요`.
  - 완주(실제 드래그/탭): 구역 3×3 → 벽 11칸(37→48) → 문 `(7,10)` → `bed_007` 배치(−146원) → 시공 → 3번째 객실 valid → **`🎉 목표 달성!` 모달** → `LOB06` 화분 → `hire:repair`(−180원) → **`🎉 작은 고시원이 어엿한 미니 호텔로 컸어요!`** · `tutDone=true` 저장 · 가이드 숨김.
- **③ 운영 리셋 2종**:
  - `🌱 완전 빈 부지로 새로 시작` → zones 0 · inst 0 · staff 0 · cash 7,062 · `startMode empty` · 7단계 가이드 `1/7` → **리로드 후에도 빈 부지 유지**(자동 마이그레이션 안 함).
  - `🏠 작은 고시원으로 새로 시작` → zones 3 · inst 6 · staff 3 · cash 3,000 · `startMode goshiwon` · `1/5` 복귀 → 리로드 후 유지.
  - `건너뛰기` → `ha_m32_guide='0'` 저장, 리로드 후에도 숨김 유지, 고시원 리셋 시 다시 표시.
  - **M3.1- 레거시 빈 부지 저장** → 리로드 시 1회 자동 이전(goshiwon · 3 zones · 3 staff · 3,000원 · 1/5).
- **④ 성능/에러**: fps 50(말미) · frameCount 433 · 콘솔 에러 0.

## 3. 스크린샷 (직접 눈 검수 완료)
- `screenshots/m32_goshiwon_start.png` — 시작 화면. 20×16 잔디 부지 위 작은 고시원(로비 대리석 + 고시원 방 2칸 원목 마루, 간이 매트·협탁·화분·프런트데스크, 직원 3명), 첫 손님이 `체크인할게요` 버블로 입구에 막 들어오는 순간, 하단 `1/5 · 🧳 첫 손님 맞이 — 체크인을 지켜봐요 [입구 보기]`, 우하단 `M3.2 · 3D ISO`, 상단 `💰 3,000`.
- `screenshots/m32_goshiwon_play.png` — 체크인 순간. `💳 고시원 1 1★` 버블 + `+23원` 플로팅, 사용 중인 매트 초록 테두리, `💰 3,023`, 가이드가 `2/5 · 🛏️ 빛나는 자리에 고시원 방 칠하기` 로 넘어가고 추천 3×3 펄스 표시.
- 보조(검수용, `tmp3d/`): `m32_pulse2.png`, `m32_pulse_wall.png`(빛나는 벽 11칸), `m32_pulse_door.png`, `m32_tutorial_done.png`, `m32_ops.png`(운영 탭 wide 카드 2종), `m32_ops_modal.png`, `m32_real_migrated.png`(동명님 실제 저장 → 자동 이전 후 화면).

## 4. 배포 확인
- `mini-app update e087ab6f-3c6d-45a4-9a25-108b85a9c105 --file mini-apps/hotel-tycoon/index.html --seen p4Ierbz…` → `ok: updated` · "Its **26** saved values are kept" · 파일 10개(아틀라스 5 + stage 5) 동봉.
- 배포 전후 `mini-app state get` — **26개 / 26개, 키 목록 완전 동일**. (M3.1 노트의 25개에서 1개 늘어난 것은 그 뒤 페이지가 `ha_m3_guide='0'` 을 저장했기 때문.)
- `mini-app pull` 로 받은 페이지 = 로컬 `mini-apps/hotel-tycoon/index.html` **바이트 일치**.
- 경고 `clipboard_blocked`(진단 모달 복사 버튼)는 기존과 동일한 플랫폼 한계 — 동작 영향 없음.

## 5. 남은 확인
- **실기기 확인**: 앱을 다시 열면 기존 빈 부지 저장이 자동으로 작은 고시원 스타터(3,000원·튜토리얼 1/5)로 이어지고, 2초 뒤 첫 손님이 들어와 체크인한다. 카메라 ppu 26.3 은 390px 폭 기준 건물 전체 맞춤 — 실기기에서 너무 작게 느껴지면 `centerCamera` 의 `fitW/fitH`(+14px 여유)만 조정하면 됨.
- `memory/topics/hotel-architect/TOPIC.md` 의 "지금 상태"가 아직 M3 기준이라 M3.2 내용으로 갱신이 필요(메모리는 읽기 전용이라 여기서는 미수정).
