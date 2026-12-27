# 몽글몽글 호텔 아키텍트 — M4.4 · 선택 즉시 삭제·취소 · 100% 환급 · 5초 되돌리기 (2026-12-26)

**미니앱**: `e087ab6f-3c6d-45a4-9a25-108b85a9c105` (몽글몽글 호텔 아키텍트)
**배포 파일**: `mini-apps/hotel-tycoon/index.html` (888,265 bytes · md5 `921ae8a80ec8cebdcc67785dcc5fef09`) + 아틀라스 7장(변경 없음)
**배포**: `mini-app update e087ab6f-… --file mini-apps/hotel-tycoon/index.html --seen p4IerbzxtRaSaJRCLhanBBXr78Pg97kZWhgVdWrLBFDY` → `ok: updated` · 폴더 파일 7개 동봉 · **"Its 42 saved values are kept"** · 최종 seen `p4IerbzxtRaSaJRCLhanBBSicTVfiiEMKhf7_-8-5Wqk` · `mini-app pull` md5 `921ae8a8…` 로컬과 일치 · `data-build-end="M4.4"` 확인
- `clipboard_blocked` 경고 1건은 이전부터 있던 진단 모달 복사 버튼 건(이번 변경과 무관).
- **저장값 보존 확인**: 배포 전 백업(`tmp/m44_pre_values.json` ← `data/m44_user_saved_values.json`, 21:37·22:26 시점 동일) → 배포 후 `mini-app state get` **42개 전 키 바이트 동일**(missing 0 · new 0 · diff 0 · total_chars 143,910 동일). 활성 슬롯 `ha_v4_slot_31981d0f-3733-113a_A/B` · `ha_m40_mode=easy` 포함.
**빌드**: `python3 hotel-architect-project/build_m3.py` (M1 백업 + M3 parts + m34/m38/m39/m40/m41/m42/**m44_extras.js 신규** + m3_meta 인라인)
**백업**: `backup/m4_4_index_before.html` (M4.3 배포본 md5 `876c6d0e…`) · `m4_4_build_m3.py` · `m4_4_m3_style_extra.css` · `m4_4_m3_view.js` · `m4_4_m3_ui_extra.js` · `m4_4_m42_extras.js` · `m4_4_m43_install_ux_qa.py`
**빌드 버전 표기**: `BUILD=M4.4` · `M4.4 · 3D ISO` · `M4.4 진단 정보` · `data-build-end="M4.4"` · `window.__HA_DIAG__.build` `M4.4` · view `debug().build` `M4.4`

---

## 1. 동명님 지시 → M4.4

동명님 말씀(2026-12-26, 스크린샷 `attachments/2026-12-26/1000062553-…jpg`): **"이거잘못만든거 엑스 만들어서 누르면 바로 취소가되던지 클릭하면 취소하기뜨게해줘"**
- 쉬운 모드에서 `로비 1` 안의 `대형화분`을 탭 → 노란 선택 박스 + `⬆️ 업그레이드 → 4★ 향기 디퓨저 컬렉션 차액 100원` 버튼만 뜨고 **삭제/취소할 ✕·🗑️가 없었음**.

## 2. 구현 (`m2_parts/m44_extras.js` 신규 + CSS + `m3_view.js` 소폭 + `m42_extras.js` 토스트 배치 1곳)

### ① 가구 선택 → 업그레이드 옆 `🗑️ 삭제 +N원` + 바운딩 박스 우상단 빨간 `✕`
- 컨텍스트 바(`#m34CtxBar`)에 기존 `업그레이드` 옆 **`🗑️ 삭제 +180원`**(유료분 100% 환급액) / 스타터·선물(무료)은 **`🗑️ 삭제`** 버튼 추가. 업그레이드가 없는 가구도 삭제 버튼만으로 바가 뜬다.
- 선택한 가구 바운딩 박스(3D 8꼭짓점 투영) **우상단에 빨간 원형 `✕`** DOM 버튼(`#m44SelX`, 32×32 / 미니 28×28)을 매 프레임 추적 배치. `#alertStrip`·`#m34CtxBar`·`#guidePill`·`#hireHint`·`#inspectPanel`·`#toast`·`.side-tools` 버튼과 겹치면 후보 위치(박스 안쪽 → 좌상단 → … → 좌/우 여백 띠)로 자동 회피, 뷰포트 밖으로 나가지 않게 클램프.
- ✕ 1탭 → 즉시 삭제: 기존 `demolishInstance` 재사용(**`paidCost` 기준 100% 환급** · 스타터/선물 0원 · 허공 증식 0 · 작업(job)·인부 연결 정리). 시공 중(`pending_build`/`building`) 가구도 동일하게 취소 + 전액 환급.
- 토스트 `🗑️ 대형화분 삭제 · +180원 환급`(무료면 `· 환급 0원`) + **`↩ 되돌리기` 버튼 5초**. 되돌리기 → 가구·작업 복구 + 환급 되돌림(원상복구 0원 오차).

### ② 벽·문·구역도 탭해서 바로 철거 / 취소
- pan(선택) 모드에서 **벽·문·바닥 타일을 탭하면 `selected={kind:'tile'}`** 로 선택(캔버스에 노란 타일 강조). 액션 바 **`🗑️ 철거 +20원`**(벽) / **`🗑️ 철거 +35원`**(문) / `🗑️ 철거 +N원`(바닥) + **`↩ 취소`**.
- 구역 선택 바에는 기존 자동완성/슬롯 버튼 옆에 **`🗑️ 철거`**(구역 삭제) + **`↩ 취소`**(선택 해제) 추가. 쉬운 모드(기본 `tool='pan'`)·직접 꾸미기 모두 동작.

### ③ `↩ 되돌리기`·`↩ 실행 취소` 5초 토스트
- `tryPlaceItem` · `paintTile` · `demolishTile` · `paintZone` · `eraseZone` · `demolishInstance`를 얇게 감싸 **변경 전/후 미니 스냅샷 diff**(타일·구역·인스턴스·작업·현금/capex/refunds)를 만든다. 같은 틱의 연속 호출(M4.3 드래그 스트로크 여러 칸, 원샷 프리셋)은 한 묶음으로 합쳐 한 번에 되돌린다.
- 방금 놓은 **가구/벽/문/바닥/구역** → 토스트에 `↩ 되돌리기`(5초, `M44_UNDO_MS=5000`). 5초 뒤 버튼 제거·토스트 숨김. 새 토스트가 뜨면 이전 되돌리기는 취소. 되돌리기 시점에 구조(타일·구역·인스턴스)가 바뀌었으면 `상황이 바뀌어 되돌릴 수 없어요`로 안전 거부.
- 되돌리기는 금액을 **차액(decimal delta) 역적용**하므로 그 사이 손님 수입 등과 섞이지 않는다.

### ④ 레이아웃·기존 흐름
- `m42_extras.js` 토스트 배치 1곳: **점검 패널이 열려 있으면 토스트를 패널 왼쪽 띠로 비켜 배치**(M4.4의 5초 토스트가 패널과 겹치지 않게; 173상태 감사 0건 유지).
- `m3_view.js`: 선택한 `tile` 강조 다이아몬드 6줄.
- **LS 키·저장 형식 무변경**.

## 3. 검증 결과 (WebGL 완전 차단 헤드리스 Chromium)

| 검증 | 결과 |
|---|---|
| `tests/m44_quick_cancel_qa.py` (**신규**) | **ALL PASS** — A1~A10 + B(12상태) + C(실제 저장값 42키) |
| `tests/verify_m1.py` (무수정) | **18/18 passed** |
| `tests/ui_smoke.py` (무수정) | **예외 0** |
| `tests/m37_stress.py` (무수정) | **ALL PASS** (무수입 1,000회 diff 0 · capexDelta 100,000 == refundDelta 100,000) |
| `tests/m42_overlap_audit.py` (무수정) | **173상태 · 겹침 0 · 잘림 0 · 터치 미스 0 · 오류 0** |
| `tests/m43_install_ux_qa.py` (버전 단언만 유연화 · 백업 `m4_4_m43_install_ux_qa.py`) | **ALL PASS** (B 12상태 0건 · C 39키 보존) |
| (참고) `m39_corridor_qa.py` · `m40_easy_qa.py` · `m41_autodoor_qa.py` (무수정) | **ALL PASS** |

### `m44_quick_cancel_qa.py` 핵심 수치 (`data/m44_quick_cancel_report.json`)
- **A1**: `mode=3d-iso` · `build=M4.4` · `diagErrors=0` · `__HA_M44__` 노출 · `data-build-end="M4.4"`.
- **A2 쉬운 모드 유료 대형화분 선택**: 컨텍스트 바 `⬆️ 업그레이드 → 4★ 향기 디퓨저 컬렉션 차액 100원 🗑️ 삭제 +180원` · ✕ 32×32, 투영 박스 우상단과 거리 dx 3px·dy 0px · **겹침 0**(✕·업그레이드·삭제·다음 목표·점검 패널·우측 툴바).
- **A3 ✕ 1탭 삭제**: 즉시 제거(인스턴스 7→6, 해당 job 0) · cash +180 · refunds +180 == `paidCost` 180 · toast `🗑️ 대형화분 삭제 · +180원 환급` + `↩ 되돌리기` · 되돌리기 → 같은 uid/좌표/paidCost로 복구, cash·capex·refunds 원복(오차 0).
- **A4 액션 바 삭제 버튼**: 동일 삭제·환급+되돌리기 토스트 · **5.3초 뒤 되돌리기 버튼 제거·토스트 숨김·undoState null**.
- **A5 스타터(무료) 대형화분**: 버튼 `🗑️ 삭제`(+N원 없음) · refund 0 · 삭제 시 잔액 불변 `· 환급 0원` 토스트 · 되돌리기 복구.
- **A6 시공 중(pending_build)**: 선택 바 `🗑️ 삭제 +180원` → 삭제 시 job 0 · cash 3000 · refunds 180 · 되돌리기 → `pending_build` + job `queued` 복구.
- **A7 벽/문/구역**: 벽 탭 `🗑️ 철거 +20원` + `↩ 취소`(선택 해제 확인) · 철거 cash +20·refunds +20·`🗑️ 벽 철거 · +20원 환급` · 되돌리기 벽 복원(pw) · 문 `🗑️ 철거 +35원`·+35·되돌리기 복원 · 구역 바 `🧱 벽+문 자동 완성 335원 🛋️ 방 가구 슬롯 🗑️ 철거 ↩ 취소` → 철거 → `🗑️ 객실 1 구역 삭제` · 되돌리기 rect 복원.
- **A8 M4.3 흐름 되돌리기**: 벽 1손가락 드래그 3칸(60원) → `🧱 벽 3칸 세움 · 60원` + `↩ 되돌리기` → 1탭 취소(벽 0·잔액 원복) / 가구 배치 → `🪴 대형화분 주문! · 180원` + 되돌리기 → 제거·+180 원복.
- **B 레이아웃(384×824 · 384×369, 12상태)**: 쉬운/자유 가구 선택(패널 닫힘·열림) · 삭제 직후 되돌리기 토스트 · 벽 선택 바 · 구역 선택 바 · 자유 모드 가구 선택 — **겹침·잘림·터치 미스·가로 넘침 0**, 콘솔 오류 0.
- **C 실제 저장값**: `data/m44_user_saved_values.json`(42키 · 143,910자) 그대로 주입 → 41키 바이트 동일 + 1키(`ha_m40_off_31981d0f…`) 앱 정상 재저장 · changed 0 · 42/42 · 활성 슬롯 `31981d0f-3733-113a` · 구역 5 · 인스턴스 10 · 직원 3 · 타일 인코딩 동일 · easy 모드 → 실제 화면에서 유료 대형화분 `i_41` 탭 선택 → `업그레이드 … 차액 100원` + `🗑️ 삭제 +180원` + ✕ · **겹침 0** → 스크린샷 저장.

## 4. 스크린샷 (직접 눈 확인 완료)
- `screenshots/m44_selected_cancel.png` — 384×824, **동명님 실제 저장값**(2일차 21:23 · 2,456원 · 3.4(12)) 쉬운 모드: 대형화분 선택 박스 + 우상단 빨간 ✕ + 하단 `⬆️ 업그레이드 → 4★ 향기 디퓨저 컬렉션 차액 100원` / `🗑️ 삭제 +180원` + `🎯 다음 목표` 카드(겹침 없음).
- `screenshots/m44_fresh_selected.png` — 새 고시원 로비에서 유료 대형화분 선택 상태(테스트 A2).

## 5. 파일 변경
- **신규**: `m2_parts/m44_extras.js`, `tests/m44_quick_cancel_qa.py`, `data/m44_quick_cancel_report.json`, `data/m44_user_saved_values.json`, `screenshots/m44_selected_cancel.png`, `screenshots/m44_fresh_selected.png`, `M4_4_NOTES.md`
- **수정**: `m2_parts/m3_style_extra.css`(M4.4 블록), `m2_parts/m3_view.js`(선택 타일 강조 6줄), `m2_parts/m3_ui_extra.js`(버전 문자열), `m2_parts/m42_extras.js`(토스트 ↔ 점검 패널 회피), `build_m3.py`(m44 주입·#m44SelX 마크업·버전 M4.4), `tests/m43_install_ux_qa.py`(버전 단언만 유연화)
- **백업**: `backup/m4_4_*`

## 6. 정직하게 남기는 확인 범위
- **확인함**: 헤드리스(WebGL 차단) 384×824·384×369 에서 실제 마우스 탭/클릭(가구 선택·✕ 1탭·컨텍스트 바·되돌리기 버튼·벽/문/구역 탭)과 M4.3 벽 드래그, 위 모든 수치. 기존 감사 173상태·m43 12상태 0건. 배포 후 저장값 42키 바이트 동일.
- **실기기 재확인 필요**: ① 안드로이드 터치에서 ✕(32px, 미니 28px) 버튼이 손가락으로 정확히 눌리는지(선택 박스가 움직일 때 따라오는 체감), ② 토스트 안 `↩ 되돌리기` 버튼(높이 28/24px) 실제 터치, ③ ✕·삭제 버튼과 `직접 꾸미기` 도구 전환 시 캔버스 탭 충돌 여부.
- **알려진 단순화**: ① 선택한 가구를 탭하면 기존처럼 점검 패널이 함께 열린다(✕는 패널/툴바와 겹치면 자동 회피; 스크린샷은 동명님처럼 패널을 닫은 상태). ② 구역 철거는 기존 `구역 지우기`와 동일하게 구역만 제거(안의 가구·바닥·벽은 그대로, 0원). ③ 되돌리기는 마지막 1스텝·5초 한정(그 사이 구조가 바뀌면 거부). ④ m40 쉬운 모드의 `방 붙이기`(paintZone 경유)는 되돌리기 대상이지만 `복도 확장`·`객실 업그레이드`는 대상이 아니다. ⑤ `m42_extras.js` 토스트 배치·`m3_view.js` 타일 강조를 소폭 수정했다(백업 있음). ⑥ `m31~m36` 구 테스트는 이번에도 갱신하지 않았다. `memory/topics/hotel-architect/TOPIC.md` 는 읽기 전용이라 갱신하지 않았다.
