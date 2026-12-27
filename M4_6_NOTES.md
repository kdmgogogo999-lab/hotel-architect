# M4.6 — 완성형 방 세트 · 튜토리얼(기본 1층 완성) · 설명충 호텔관리인 · 인트로 더블탭 (2026-12-27)

빌드: `BUILD=M4.6` · 미니앱 `e087ab6f-3c6d-45a4-9a25-108b85a9c105` · 소스 `mini-apps/hotel-tycoon/index.html`

## 1) 완성형 방 세트 기본 배치 (M4.3 원샷 프리셋 확장·전면화)

`m2_parts/m46_extras.js`에서 `M43_PRESETS`/`M43_PRESET_BY_KEY`를 **12종**으로 교체.

| key | 구역 | 크기 | 바닥 | 가구 | 스타터 추천가 |
|---|---|---|---|---|---|
| room1 | 객실 1★ | 3×3 | wood | bed_001 · room_009 · room_011 · room_005 | 357원 |
| room2 | 객실 2★ | 3×3 | wood | bed_007 · room_009 · room_011 · room_010 · room_005 | 486원 |
| room3 | 객실 3★ | 3×3 | wood | bed_014 · room_009 · room_011 · room_015 · room_014 | 824원 |
| restaurant | 레스토랑 | **6×3 ↔ 3×6 (↻ 회전)** | marble | RES03·RES04·RES05·RES01×5·RES07·RES08 (10개·18칸) | 2,007원(3×6, 복도 확장 후) |
| bar | 바 | 4×3 | carpet | BAR01·BAR02×2·BAR03·BAR05 | 1,898원 |
| spa | 스파 | 4×3 | spa | SPA02·SPA04·SPA05·SPA06·SPA07 | 1,607원 |
| gym | 헬스장 | 4×3 | wood | GYM02·GYM04·GYM05·GYM06·GYM07 | 1,116원 |
| pool | 수영장 | 4×4 | spa | POL01·POL03·SPA06·SPA07 | 1,719원 |
| dance | 댄스 스테이지 | 4×4 | carpet | DAN01·DAN02·DAN03·COM04 | 1,789원 |
| lobby | 로비 | 4×3 | marble | LOB01·LOB03·LOB06·LOB05 | 1,389원 |
| backoffice | 백오피스 | 3×2 | wood | COM04 | 365원 |
| corridor | 복도 | 5×2 | carpet | (없음) | 505원 |

- **구역 탭 기본 = 완성형 세트 카드 12장**(`#toolStrip [data-m43preset]`), 기존 빈 구역 직접 칠하기는 좌상단 보조 버튼 **`🟩 자유 구역 칠하기`**(`#m46ZoneToggle`) → 누르면 기존 구역 툴카드 11개 표시, 다시 누르면 카드로 복귀. (토글은 도크 높이를 늘리지 않는 뷰포트 좌상단 필 버튼)
- **레스토랑 회전**: 자동 추천은 ① 문이 복도에 바로 닿는(tier 0) 방향 우선 → ② 없으면 합계 낮은 방향. `#m43Bar`에 `↻ 회전`(`#m46PresetRotBtn`) 버튼, 누를 때마다 6×3 ↔ 3×6 전환(현재 중심 유지 → 실패 시 자동 추천 이동, 총비용/미리보기 갱신).
- **쉬운 모드 연동**: `＋ 방 붙이기`(방 버튼) → 즉시 배치 대신 객실 1★ 세트 미리보기(빛나는 자리) → `✅ 여기에 짓기`. `✨ 새 시설` 모달의 `🛠️ 짓기` → 해당 구역 완성형 세트 미리보기. 프리셋 미리보기 중에는 쉬운 모드 바를 숨겨 도크를 넓게 사용.
- **M4.4 호환**: 프리셋 완성은 전체(자리·바닥·벽·문·가구·구역)가 **1스텝 `↩ 되돌리기`**로 되돌려진다(토스트 `🛏️ … 완성! · N원 ↩ 되돌리기`, 5초). 전체 철거 시 100% 환급(capex == refunds, 잔액 원복 오차 0).
- 견적 `quoteTotal == 실제 차감`(문 순비용 포함, 0원 오차).

## 2) 튜토리얼 = 기본 1층 호텔 완성 (1/5 ~ 5/5)

`g32TutorialStep`·`runGoshiwonStep`·`updateGoshiwonTutorial` 재정의(옛 가이드 필은 튜토리얼 중 숨김 → 관리인 말풍선이 대신 안내).

| 단계 | 목표 | 하이라이트 대상(실제 버튼) | 비용 |
|---|---|---|---|
| 1/5 | 첫 손님 체크인 (로비·프런트 상주는 스타터에 이미 있음) | `2x` → `3x` 속도 버튼 | 0 |
| 2/5 | 객실 3×3 풀세트 추가 (빛나는 자리 [6,4]~[8,6]) | `＋ 방 붙이기` → `✅ 여기에 짓기 (357원)` | 357원 |
| 3/5 | 복도 확장 (+5칸 → x=2..17) | `＋ 복도 확장` | 490원 |
| 4/5 | 식당 세트 (3×6, 복도 바로 앞 문 (15,7)) | `✨ 새 시설` → `🍽️ 레스토랑 🛠️ 짓기` → `✅ 여기에 짓기 (2,007원)` | 2,007원 |
| 5/5 | 첫 가구 업그레이드 (bed_001→bed_007) | `⬆ 객실 업그레이드 · 2★ · 차액 79원` | 79원 |
| 🎉 | 기본 1층 호텔 완성! (`#m46ActBtn` 확인) | 말풍선 안 `🎉 확인` | 0 |

- **설명충 호텔관리인**: `🛎️ 호텔 관리인` 말풍선(`#m46Bubble`) + 대상에 깜빡이는 골드 링(`#m46Ring`) + `👇 여기!` 배지(`#m46Here`).
  말풍선 안 `접기`(→ 좌하단 `🛎️ 관리인` 칩) / `건너뛰기`(숨김, 운영 탭에서 재개).
  말풍선은 대상·👇여기!·도크·토스트·상단바 등을 피해 자동 배치(384×824·384×369 모두 겹침 0), 모달 안 대상(식당 짓기 버튼)일 때만 모달 위에 표시.
- **보상/경제**: 스타터 자금 `3,000 → 6,000원`(총 튜토리얼 비용 ≈ 2,933원 + 서버 채용 170원 → 완료 후 잔액 ~2,980원). 4/5 식당 완성 시 서버 직원 1명 자동 합류(170원, 없을 때만).
- 튜토리얼 중 목표 달성 모달 대신 토스트(관리인 흐름 유지), `G.tutDone=true` + `G.m46.done` 저장 → 새로고침해도 유지. `G.m46`은 `snapshot/restoreSnap`에 포함.
- **운영 탭 `📖 관리인 튜토리얼 다시 보기`**(`ops:m46replay`): 튜토리얼 중 건너뛴 상태면 그 단계부터 재개, 완료 후에는 5단계 리플레이(다음 ▶ × 5).
- 완료 시 기본 1층: 로비·확장 복도(16×2)·객실 3(기존 2 + 새 3×3)·식당 3×6 전부 valid/문 연결 → 손님이 로비→복도→객실·식당 이용, 체크인·식사 매출 발생(검증 테스트에서 roomRev 180·restRev 26 확인).

## 3) 인트로 더블탭(더블클릭) 바로 시작

- `#m34Intro` 빈 배경/타이틀 더블탭(≤420ms·44px 이내 두 번째 클릭) → `m46QuickStart()`:
  활성 슬롯에 저장본이 있으면 **이어하기**, 없으면 입력한 이름(중복이면 기본값)으로 **새 호텔 즉시 시작**.
- `<input>`, `<button>`, `<a>`, 슬롯 카드(`[data-slot]`, `.m34-slotbox`) 위에서는 동작 안 함.
- 시작 버튼 아래 `👆 화면 빈 곳을 더블탭(더블클릭)하면 바로 시작!` 안내 1줄(`.m46-intro-hint`, JS 삽입).

## 변경 파일

- 신규: `m2_parts/m46_extras.js`, `tests/m46_room_sets_qa.py`, `M4_6_NOTES.md`
- 수정: `build_m3.py`(버전 M4.6·m46 주입·ops 카드·스타터 6,000원), `m2_parts/m3_view.js`(펄스 추천 라벨 `st32.label`), `m2_parts/m3_ui_extra.js`(버전·고시원 모달 시작 자금 문구), `m2_parts/m3_style_extra.css`(M4.6 CSS 블록), `tests/m43_install_ux_qa.py`, `tests/m45_front_desk_qa.py`
- 백업: `backup/m4_6_*` (m43/m45 테스트 원본, build_m3, m3_view, m3_ui_extra, m3_style_extra, 배포 전 index.html, 배포 전/후 state 스냅샷 2벌)

## 기존 테스트 수정 사유

- `tests/m43_install_ux_qa.py`: 구역 탭 기본 UX가 '툴카드 11개+⚡ 원샷 entry → 목록'에서 '완성형 세트 카드 12장(기본) → 자유 구역 칠하기(보조)'로 바뀌어 A3(토글 후 드래그)·A7(카드 직접 클릭·새 가격 357원·완성형 객실 4가구·↩ 되돌리기)·A9(12종)·B 감사 상태(프리셋 미리보기 + 자유 구역 툴카드)를 새 UX에 맞춤. 커버리지(벽·구역 드래그, 핀치, 취소, 가구 자동 회전·스냅·연속 배치, 프리셋 valid·견적==차감·100% 환급, 레이아웃 감사 12상태, 저장값 39키 보존)는 그대로 유지.
- `tests/m45_front_desk_qa.py`: `buildEnd == 'M4.5'` 하드 단언 → `startswith('M4.')` 유연화(1곳).

## 검증 결과 (WebGL-off 헤드리스 Chromium, 384×824 / 384×369)

- `tests/verify_m1.py` **18/18**
- `tests/ui_smoke.py` OK
- `tests/m37_stress.py` **ALL PASS**
- `tests/m42_overlap_audit.py` **states 173 · issues 0 · errors 0**
- `tests/m43_install_ux_qa.py` **ALL PASS** (B 감사 12상태 issues 0 · C 저장값 39키 보존)
- `tests/m44_quick_cancel_qa.py` **ALL PASS** (참고: A4 5초 만료 대기가 5.3초로 타이트해 부하 시 간헐 flake 가능 — 재실행 통과)
- `tests/m45_front_desk_qa.py` **ALL PASS**
- `tests/m46_room_sets_qa.py` **ALL PASS** — E2E '눈감고 완주'(384×824·384×369 둘 다, 실제 마우스 클릭 10번: 2x→3x→방 붙이기→여기에 짓기→복도 확장→새 시설→레스토랑 짓기→여기에 짓기→업그레이드→🎉 확인), 단계별 잔액≥비용, 하이라이트 대상 화면 안·적중·안 가림(말풍선/👇여기!/링/도크), 완료 후 1층 전 구역 valid·reasonCodes 0, 동선 도달(로비·복도·객실·식당), 손님 이용·체크인/식사 매출, 식당 6×3↔3×6 회전·견적==차감·100% 환급, 객실 세트 1탭+↩ 되돌리기+환급, 인트로 더블탭(빈 배경/타이틀 시작·입력 이름·이어하기·input/button 오작동 0)
- 스크린샷: `screenshots/m46_manager_guide.png`, `screenshots/m46_restaurant_set.png`, `screenshots/m46_floor1_complete.png`
- 리포트: `data/m46_room_sets_report.json`

## 배포

- `mini-app update e087ab6f-… --file mini-apps/hotel-tycoon/index.html --seen p4IerbzxtRaSaJRCLhanBBbDA1EZDQUHhgTk4hnQS-t4` → **updated** (새 seen `p4IerbzxtRaSaJRCLhanBBS6UYUeePEFgvq3KqTxmiRc`)
- 배포 전/후 `mini-app state get`: 저장값 **54키 전부 바이트 동일** (`backup/m4_6_state_before_full.txt` vs `m4_6_state_after_full.txt`)
- `mini-app pull` 페이지 md5 == 빌드본 md5 (`5b848921ea75b41b184bc1a8dbac5a23`)

## 미확인

- 실기기(SM-S918N WebView) 열어서 눈으로 확인은 하지 못함(헤드리스 384×824/384×369 로만 검증). 384×369 미니뷰포트에서 말풍선·👇여기!·링은 모두 화면 안·비겹침 확인.
