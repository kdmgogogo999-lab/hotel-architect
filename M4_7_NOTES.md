# M4.7 — 뮤즈 #352 3D 디테일 업그레이드 · 300인 QA P0/P1 수정 · 셋톡 교차검수 반영 (2026-12-27)

빌드: `BUILD=M4.7` · 미니앱 `e087ab6f-3c6d-45a4-9a25-108b85a9c105` · 소스 `mini-apps/hotel-tycoon/index.html` (977,619 bytes · md5 `6f7c702dcfe911d46a001de97ed60130`)
배포: `mini-app update … --seen p4IerbzxtRaSaJRCLhanBBS6UYUeePEFgvq3KqTxmiRc` → `ok: updated` · 폴더 파일 8개 동봉(`hotel_lobby_bgm_loop.mp3`, `m3_atlas_0~5.webp`, `m3_atlas_shadow.webp`) · 새 `seen` `p4IerbzxtRaSaJRCLhanBBdpFZn4TvUUUiuuQGg0aEgM`
저장값: **54키 그대로 보존** — 배포 전후 `mini-app state get` 해시 `047389ca6073c47effc3f2d39fd085ff` 동일(312,279자) · pull md5 로컬=원격 일치 · 백업 `backup/m4_7_state_before_raw.txt`·`m4_7_state_after_raw.txt`

---

## 1) 뮤즈 #352 3D 모델링·아틀라스 업그레이드 (bake-time override)

기존 `bake_m3.py`(Three.js r160 → 8방향 프레임 → WebP 아틀라스) 파이프라인을 그대로 두고, 하네스에 **`m47_3d_upgrade.js`**(`window.__HA_M47_BAKE__ = { staff, guest, item, version:'M4.7' }`)를 주입해 히어로 모델만 새로 만든다. 나머지 100종 가구는 기존 `B.h3GetModel` 그대로.

- **공통 규칙**: RoundedBox/Capsule/눌린 Sphere 강화 · 머리 45~50% 2.2등신 · 따뜻한 갈색 `#6B4A3A` 계열 밑단/외곽 톤 · `metalness: 0` · 천 roughness 0.85~0.95 / 목재 0.65 / 도자기 0.34 · **부드러운 타원 접지 그림자**(radial-gradient CanvasTexture `m47ShadowTex`, alpha 0.36→0) · 스프라이트 그림자 강도 0.42→0.26 · 신규 재질 28종(`B.H3_MAT.m47*`).
- **직원 4역할(5역할 중 builder는 얼굴·비율만 공통 적용)**:
  - **프런트**: 크림 유니폼 · 피치 캡모자(밴드) · 골드 별 배지 · 스카프 · 명찰
  - **하우스키핑**: 세이지 원피스 · A라인 앞치마 · 번(머리끈) · 헤어밴드 · 허리 수건롤 2 · 손에 스프레이/걸레
  - **요리사(server)**: 구름형 셰프모자 · 토마토 목수건 · 둥근 배 · 국자/접시
  - **손님**: 기존 12종족×10아키타입 모델을 후처리 — 머리 +6% · 손 피부톤 3종(id%3) · 캐리어/백팩 볼륨(코랄·머스터드) · 팔에 지도/폰 · 밀짚 여행모자(`hat==='none'`일 때) · 모자 위 선글라스
- **대표 가구**:
  - **LOB01 프런트데스크**: 곡면 카운터 · 민트 패널 · 골드 벨 · 꽃병 · 키카드 스탠드 · 벽시계(백보드) · 태블릿 · 화분 램프
  - **bed_001(1★)**: 낮은 원목 프레임 · 하늘색 이불 · 도톰 베개 · 러그
  - **bed_007(2★)**: 아치 헤드보드 · 베개 2 · 민트 쿠션 · 협탁 + 발광 램프(`m47Lamp`)
  - **bed_014(3★)**: 4기둥 캐노피(살짝 처진 크림 천) · 높은 헤드보드 + 라벤더 패널 · 골드 버튼 · 베개 2 + 쿠션 2 · 발치 벤치 · 램프 2 — **1★→2★→3★ 실루엣 차별화**
  - **RES01 식탁**: 둥근 원목 테이블 · 아치 등받이 의자(토마토 쿠션) · 접시/컵 · 꽃병 · 메뉴판
  - **RES03 주방 카운터**: 크림 카운터 + 홈 2줄 · 원목 상판 · 뚜껑 손잡이 냄비 · 팬 · 접시 스택 · 도마 토마토 · 메뉴 스탠드
  - **LOB06 대형화분**: 테라코타 사다리꼴 화분 + 림 · 흙 + 작은 돌 3 · 3톤 잎 11장 + 꼭대기 2장
  - **LOB03 소파**: 세이지 · 캡슐 팔걸이 · 부푼 방석 · 크림/피치 쿠션 2 · 접은 담요
- **용량**: 재베이킹 후 `frames=1665 items=108 atlases=7 total_webp=2473KB` (M4.6 2,400KB대 → **+74KB**, 3.2MB 한도 이내) · meta 73KB.
- 비교 시트: `screenshots/m47_3d_closeup.png` (전/후 12열) · 실제 인게임 `screenshots/m47_floor1_3d.png`.

## 2) 300인 QA P0/P1 실제 수정

| ID | 증상 | 수정 |
|---|---|---|
| P0-01 | **추천 객실 자리 선점 시 3/5 [복도 확장] 막힘** — (7,5)에 벽을 세우면 대체 추천 (14,7)-(16,9)이 복도 확장 띠(13..17, 8..9)를 덮어 확장 후보 0 → 튜토리얼 영구 정지 | `m43PresetBestSpot`: 객실 추천이 기존 복도 끝 5칸 확장 띠(부지 안쪽만)와 겹치면 **+150,000 감점** → (2,11)-(4,13)·497원 자동 추천 → 1~5단계 완주 (m47 D1) |
| P1-01 | 구역 탭 좌상단 `🟩 자유 구역 칠하기` 필(#m46ZoneToggle) ↔ 상단 안내 칩(alertStrip)·토스트 겹침 | `m42Layout`: 레이아웃 키·시그니처에 ztoggle 포함 · `alertStrip.paddingLeft = ztRight - alertLeft + 6` · 토스트 `top = max(칩 하단, 필 하단) + M42_GAP` → 384×824·384×369 겹침 0 · 필 중앙 elementFromPoint=자신 (m47 B) |
| P1-02 | m44 A4 5초 만료 검사가 고정 5.3초 대기(부하 시 flake) | `tests/m44_quick_cancel_qa.py`: 상태 기반 100ms 폴링(최대 9초) + 하한 ≥4.95초 → 실측 5.78초 PASS |
| P1-03 | 관리인 말풍선이 2~3문장(최대 95자) | `m46StepText`·`M46_REPLAY`·완성 문구 한 문장 다이어트 — 최대 **39자** (m47 C1). `안녕하세요`·`관리인` 문구는 유지(m46 A3) |
| P1-04 | 첫 매출 순간 축하 없음 | `addRevenue` 래핑 → 고시원 튜토리얼에서 **첫 매출 1회** `🎉 첫 매출! 손님이 호텔을 기억하기 시작했어요` + fanfare · `G.m46.firstSale` 저장 · 8초 쿨다운 → 새로고침 후 반복 0 (m47 C3) |
| P1-05 | 미리보기 바에 안심 문구 없음 (뮤즈 #355) | `m46PatchPresetBar`가 모든 프리셋에서 `#m43Bar`의 `.m43-bar-info` 뒤에 `↩ 실수해도 100% 환급`(`.m47-assure`, CSS 신규) 삽입 — 바 넘침 0 (m47 C2) |
| P1-06 | 직원 레벨업 토스트가 획일적 (뮤즈 #355) | `m34_extras.js`: `M47_LV_REMARK`(reception/cleaner/builder/repair/server 각 3종) + `m47StaffRemark(s, lv)`(id·레벨 해시 결정적) → 토스트 `⬆️ 프런트 Lv.4 달성! 스탯 ↑ · "오늘은 손님 이름을 더 많이 외웠어요!"` (`스탯 ↑` 유지 → m45 A5) (m47 C4) |
| P1-07 | 튜토리얼 돈 부족·회전·새로고침 조합 미검증 (GPT #354) | `m47_qa.py` D1~D4로 실측: 돈 부족 → 버튼 disabled `💰 코인 부족 (497원)` → 6,000원 회복 → 활성 · 식당 ↻ 3×6→6×3 · 새로고침 → 3/5 재개 → 완주 |
| P1-08 | 관리인 말풍선 ↔ `👇 여기!` 배지 간헐 1.4px 겹침 | `m46PlaceBubble`: 배지 장애물 추정 박스 60×24 → **74×28**, 가중치 4→9 → 수정 후 m46 PASS(2회) |
| 버전 | M4.6 → M4.7 | `build_m3.py`·`m3_ui_extra.js`·`m3_view.js`·`m46_extras.js`(build/copyVersion) · 진단 모달·빌드엔드 |

## 3) 검증 (전부 PASS)

| 테스트 | 결과 | 비고 |
|---|---|---|
| `verify_m1.py` | 18/18 | |
| `ui_smoke.py` | PASS | 예외 0 |
| `m37_stress.py` | ALL PASS | pairOverlaps 0 · obstacles 0 |
| `m42_overlap_audit.py` | PASS | states 173 · issues 0 · errors 0 |
| `m43_install_ux_qa.py` | ALL PASS | 저장값 39키 보존 |
| `m44_quick_cancel_qa.py` | ALL PASS | A4 실측 5.78초 |
| `m45_front_desk_qa.py` | ALL PASS | 레벨·스탯·BGM |
| `m46_room_sets_qa.py` | ALL PASS | 384×824·384×369 E2E 완주 |
| **`m47_qa.py` (신규)** | **ALL PASS** | A 부팅/아틀라스 · B 토글 겹침 · C1~C4 뮤즈 #355 · D1~D4 튜토리얼 엣지 · E1 1,000회 불변식 · E2 오프라인 8h 이중수령 · F 스크린샷 |

- **E1**: 객실1★ 세트 설치↔전체 철거 **1,000회** — 견적==차감 mismatch 0 · 잔액 원복 실패 0 · zoneFail 0 (21.84ms/회)
- **E2**: 20시간 방치 → 상한 8h(28,800,000ms) · pending 2,592원(시간당 324×8) · 1회차 입금 2,592원 → 2회차 0원 · 새로고침 후 pending 0·popup false · 새 슬롯 B 원장 0 (슬롯 A 2,592)
- **D**: D1 선점→(2,11)-(4,13) 추천 · D2 `💰 코인 부족 (497원)`→회복→활성 · D3 3×6→6×3(ok, 1,947원) · D4 새로고침 후 3/5 재개 → 완성(tutDone, checkins 2, lobby/room(3실)/rest 도달 true, desk (8,11), server 합류)
- 보고서: `QA_300_PERSONAS_REPORT.md` (300명 15그룹×20 · 초기 78.9 → 최종 90.3 · GPT 70 / 뮤즈 82 병기 · P0 2 / P1 8 / P2 12) · 원문 `data/m47_qa_report.json`

## 4) 변경 파일

- 신규: `m47_3d_upgrade.js`, `tests/m47_qa.py`, `QA_300_PERSONAS_REPORT.md`, `M4_7_NOTES.md`, `data/m47_qa_report.json`, `screenshots/m47_3d_closeup.png`, `screenshots/m47_floor1_3d.png`, `screenshots/m47_zone_toggle_fix.png`
- 수정: `bake_m3.py`, `bake_m3_runner.js`, `m2_parts/m42_extras.js`, `m2_parts/m43_extras.js`, `m2_parts/m46_extras.js`, `m2_parts/m34_extras.js`, `m2_parts/m3_style_extra.css`, `m2_parts/m3_ui_extra.js`, `m2_parts/m3_view.js`, `tests/m44_quick_cancel_qa.py`
- 재생성: `m3_meta.json`, `bake_out/*`, `mini-apps/hotel-tycoon/m3_atlas_0..5.webp` + `m3_atlas_shadow.webp`, `mini-apps/hotel-tycoon/index.html`
- 백업: `backup/m4_7_*` (state before/after, atlas before, m42/m43/m46/m34/m44 원본 등)

## 5) 남은 한계 / 미확인

- **실기기 미확인**: WebGL-off 헤드리스에서만 검증. 안드로이드 WebView 실기기에서 새 아틀라스(2.47MB) 체감 FPS·메모리·배터리·첫 로딩 시간 미실측.
- **팀 재채점 없음**: GPT #354(70)·뮤즈 #355(82)는 M4.6 잠정 점수. M4.7에 대한 두 팀의 재검증 회신은 아직 받지 못함.
- P2 12건(단골 손님 인사, 손님 탭 인사·표정, 엔드게임, 2층·창문, 접근성, 백업 코드, 국제화, 스토어 심사 공식 검증 등)은 남음.
- 성능·용량 영역은 86점(90 미만)으로 정직하게 기록.
