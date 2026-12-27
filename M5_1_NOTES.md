# M5.1 — 튜토리얼 감상 타임(설치 임팩트) · 빈 테이블 실시간 서빙 루프 · 54종 요리 메뉴판 · 주방 대시보드 & 자동 식자재 예산 · 등급별 고용 임팩트 (2026-12-27)

빌드: `BUILD=M5.1` · 미니앱 `e087ab6f-3c6d-45a4-9a25-108b85a9c105` · 소스 `mini-apps/hotel-tycoon/index.html`
(1,265,412 bytes · md5 `90ba03921db4b8293e77bbe6c1d2b8d0`)

배포: `mini-app update e087ab6f-3c6d-45a4-9a25-108b85a9c105 --file mini-apps/hotel-tycoon/index.html --seen p4IerbzxtRaSaJRCLhanBBTO47pOIFU_4sHY5IWg7rhI`
→ `ok: updated` · 폴더 파일 8개 동봉 유지(`hotel_lobby_bgm_loop.mp3`, `m3_atlas_0~5.webp`, `m3_atlas_shadow.webp`) · 새 `seen` `p4IerbzxtRaSaJRCLhanBBRwEDI-yy07Bq8EMcF69eQg`
배포 확인: `mini-app pull` md5 `90ba03921db4b8293e77bbe6c1d2b8d0` = 로컬 index.html 일치 · CLI "89 saved values are kept" 메시지 확인
(참고: update 경고 `clipboard_blocked` 는 페이지의 기존 `navigator.clipboard` 사용에 대한 일반 경고로 이번 변경과 무관)

## 저장값 보존 (최우선)

- **작업 시작 백업(11:48)**: `backup/m5_1_state_before_raw.txt`(md5 `472011aeaca29b001d486223de8ab1c0`) · `m5_1_state_before_full.txt` — **80키** · sorted values md5 `61acd3781a3fec5538e97fa268f05477`(388,389자) · seen `v4IerbzxtRaSaJRCLhanBBQEAAAAAAAAFFg`
- 그 뒤 사용자가 M5.0을 더 플레이해 배포 직전(14:17) 상태가 **89키**로 늘어남 → **배포 직전 최신 스냅샷**을 다시 백업: `backup/m5_1_state_predeploy_raw.txt`(md5 `2905d9f264f704b12957e725cf3f5b05`) · `m5_1_state_predeploy_full.txt`(md5 `40297719ba1889dda81a34394977a99c`, sha256 `54f9a12c…`) — **89키** · sorted values md5 `6f98ed067e2dc1b5d9794927da66845c`(501,251자) · seen `v4IerbzxtRaSaJRCLhanBBQEAAAAAAAAG3w`
  - 80→89키로 늘며 새로 생긴 키는 전부 호텔 세이브 슬롯/가시성 키(`ha_v4_slot_*`, `ha_m40_off_*`, `ha_m48_vis_*`, `ha_m2_mute`)이고, 값이 변한 키는 `ha_m50_cut/dex`, `ha_v4_*` — 사용자 플레이 분.
- **배포 후**: `backup/m5_1_state_after_raw.txt`(md5 `98a72f3a62280f75656c18fe9f92efb7`) · `m5_1_state_after_full.txt`(md5 `40297719ba1889dda81a34394977a99c`, sha256 `54f9a12c…`) — **89키** · sorted values md5 `6f98ed067e2dc1b5d9794927da66845c`
- **배포 시점 저장값 89키 100% 바이트 동일 보존** — before=after, **diff keys 0** · **신규 `ha_m51_*` 키 0개**(사용자가 아직 M5.1을 열지 않아 키 자체가 생기지 않음)
- 해시 기록: `backup/m5_1_state_before_hashes.txt`
- M5.1 신규 저장 데이터는 전부 별도 키로만: `ha_m51_week`(주간 판매/매출 통계) · `ha_m51_budget`(식자재 예산·재고) · `ha_m51_state`(호텔 명성 0~100) — 호텔 스냅샷(`ha_v4_*`, `ha_m3d_*`) 구조·키 무변경(오염 0). `m51_qa.py` B8에서 실제로 새로 생긴 키가 이 3개뿐임을 검증.

---

## 1) 튜토리얼 `✅ 바로 설치` 감상 타임 + 설치 임팩트 (`m51_extras.js`, `m46_extras.js`, `m3_view.js`, `m3_style_extra.css`)

- **감상 타임 (`m51ShowcaseAfterAuto(kind, zone)`)** — `✅ 바로 설치`로 객실 세트(2/5)·복도 확장(3/5)·레스토랑 세트(4/5)·업그레이드(5/5)가 성공한 직후:
  - **몽실 관리인 말풍선(`#m46Guide`)을 즉시 닫고(숨김)**, `m49Reaction` 반응 카드도 가린다. 감상 타임 동안 `m46ApplyGuideDom`은 아무것도 그리지 않는다(`__HA_M51__.isShowcasing()` 가드). 단계 모델(step/key/mode)은 그대로 갱신되어 감상이 끝나면 다음 단계 말풍선이 뜬다.
  - **카메라 부드럽게 줌 인**: `view3d.focusTile(zone)` + `ppuT ≥ 70`(M4.6 focusTile의 빨간 링은 `view3d.clearFocusFx()`로 지워 골드 연출만 보이게).
  - **골드 하이라이트/반짝이 오버레이(`#m51Show`)**: 은은한 골드 방사형 글로우 + 반짝이 스파클(`#m51Show` 안 `.m51-show-spark`) + 탄성 팝 배지(`✨ 객실 완성!` / `🚪 복도 확장!` / `🍽️ 레스토랑 OPEN!` / `⬆️ 업그레이드 완성!`), 배지 위치·글로우는 매 프레임 `project()`로 구역 위에 추적.
  - **Canvas 임팩트(`__HA_M51_DRAW__.overlay` → `m51DrawFx`)**: 바닥 골드 글로우 플래시(1.5초) + **황금 충격파 링 확산**(메인 0.75초 + 0.12초 지연 여운 1.5초, 2겹) + **반짝이 별·파스텔 콘페티 14개**(2.4초), Web Audio **"착! 딩~" 차임**(`AudioFX.isMuted()` 연동).
  - **약 3.0초(3000ms) 지속** 후 자동 종료 → 관리인 말풍선이 다음 단계로 다시 뜸(같은 틱에 다음 안내로 넘어갈 수 있게).
  - **우하단 작은 `다음 안내 ›` 버튼(`#m51NextBtn`)** — 감상 중 원하면 즉시 스킵해 다음 단계 말풍선으로.
- **세트/방 설치 공통 임팩트**: `m43ApplyPreset` 래핑 — 수동 세트 설치에도 같은 골드 임팩트+차임(라벨 `(이모지) (세트명) 완성!`, 같은 구역 0.9초 내 중복은 감상 타임 라벨로 대체).
- **E2E 호환**: `m46GuideState()`가 감상 타임 중 호출되면 `다음 안내 ›`를 누른 것과 같이 즉시 스킵(기존 `m46`~`m50` 테스트가 3초를 기다리지 않음). `m50_qa.py` D 튜토리얼·`m46_room_sets_qa.py` 전부 통과.

## 2) 레스토랑 실시간 서빙 루프 (`m51_extras.js`)

- **빈 테이블 원칙**: RES01(2인)·RES02(4인) 식탁 위에 Canvas 오버레이로 **깨끗한 크림 식탁보(빈 세팅)**를 덮어 기존 아틀라스의 접시 그림을 가림(밤에도 은은하게 보이도록 야간 톤 적용). `__HA_M51__.drawDebug().tables`에 `{uid, base, cloth:true, dishes:[...]}` 기록 — 기본은 `dishes: []`.
  - 요리 배달 시에만 접시 아이콘(인라인 SVG)이 올라오고 식사 완료 시 사라짐(식탁 슬롯 2인/4인 배치, 여러 접시는 나란히).
- **실제 흐름**: 손님 입장(손님 `m51` 상태) → 식탁 착석(테이블 capacity: RES01 2석 / RES02 4석) → 주문 → **요리사 주방 조리**(`RES03/04/05` 조리대, 기준 6초 · 스탯 ≥60 → 4초 · 스탯 <30 → 8초) → 완성 접시를 패스에 표시 → **서빙 직원이 접시 들고 식탁으로 배달**(3~5초, 거리 보간, 운반 접시가 손에 그려짐) → **식사**(보통 5초 / 맛있음 3초 / 진짜 맛있음 1초, 머리 위 진행바+말풍선) → 빈 접시 정리(식탁 다시 빈 세팅).
  - 품질 = 요리사 cook 스탯 vs 요리 최소 스탯: `+20 이상 → 진짜 맛있음(super)`, `+8 이상 → 맛있음(tasty)`, 그 외 보통(normal). super면 명성 +1.
  - **요리사 1 : 서빙 1 권장**(server 직군 직원이 조리·배달 모두 수행) · **만능 멀티 포지션**: 다른 직군도 효율 차등으로 서빙 가능(server 1.0 / reception 0.7 / cleaner 0.55 / 그 외 0.5 — `m51MultiAssign`, server 직원이 놀고 있으면 기본 배정 우선).
  - 주방 상태 표시: 조리 중 링 진행바 + 요리 아이콘, 완성 접시가 패스에 대기.
- **대기 타이머(게임 내 초, 1x/2x/3x 동일 규칙 — 시뮬레이션 틱 기준)**:
  - `0~20초` 정상 기대(작은 진행 링) · `20~25초` 조바심 ⏳ 아이콘 + 머리 위 뮤즈 `#370` 멘트(쿨다운 7게임초, 동시 최대 1개): "배꼽시계가 먼저 울려요…" / "조금만요, 거의 다 됐어요!" · `25초` 만족도 **−5**(1회) · `30초 초과` **주문 취소 · 퇴장 · 만족도 −15 & 호텔 명성 −1**(0~100 클램프) + 뮤즈 실망 멘트 "아쉬워요, 다음에 올게요…".
- **추가 주문**: 최대 **총 2회**(최초 1 + 추가 1) — 즉시 재방문 확률 보통 15% / 맛있음 30% / 진짜 맛있음 50%, **주방 대기 ≥ 20초면 절반**. 추가 주문 멘트 "어? 벌써 다 먹었어요!"(super) / "이 맛, 한 번 더요!".
- **주방 대시보드 감지**: 레스토랑 구역 또는 주방 설비를 **실제로 탭**했을 때만 미니 리포트 카드를 연다(설치/자동 선택 중에는 안 뜸 — 기존 E2E·m42 감사 보호).

## 3) 54종 요리 메뉴판 & 요리사 스탯 해금 (`m51_extras.js`, `BUILD=M5.1`)

- **6카테고리 × 9종 = 54종 오리지널 요리**: 조식/브런치 · 한식/덮밥 · 파스타/양식 · 그릴/스테이크 · 샐러드/수프 · 디저트/음료 (예: 토스트·오믈렛·미니팬케이크… / 김치볶음밥·떡국·돌솥비빔밥… / 부야베스·라자냐·봉골레파스타… / 에그베네딕트는 조식, 애프터눈티 3단세트 등).
- **요리사 스탯 연동 해금**: `1★(1~29)` 12종 · `2★(30~49)` 12종 · `3★(50~69)` 12종 · `4★(70~84)` 9종 · `5★(85+)` 9종 — `__HA_M51__.unlocks()`(chefStat/chefStar/count/total). 요리사(server) 최고 cook 스탯 기준, 해금 0~54.
- 각 요리는 **경량 인라인 SVG 미니 접시+음식 아이콘**(8가지 폼: plate/steak/bowl/salad/bread/cake/glass/tower + 토핑/김/장식) — 외부 에셋 0, 메뉴판·대시보드 Top3·식탁 위·운반 접시·조리대에 재사용(`dishSvg(id,size)`).
- 메뉴판 모달: 카테고리별 3×3 그리드 · 해금(컬러+접시 SVG+★+가격) / 잠금(회색 실루엣+🔒 `요리 N★ (스탯 M+)`) · 상단 `‹ 주방 대시보드`로 돌아가기 · 제목 `📜 요리 메뉴판 (X / 54 해금)`.

## 4) 주방(레스토랑) 미니 대시보드 & 자동 식자재 예산 (`m51_extras.js`)

- 레스토랑 구역/주방 설비 탭 → `#modalBg` 시트 `🍽️ 주방 대시보드` (`#m51Dash`, `m51FacilityDashboard(kind)` 공용 구조 — bar/spa/gym 확장 대비 `key/label/title` 플래그만 바꾸면 됨):
  - 헤더: `🍽️ 레스토랑 주방 리포트` · `⭐ 호텔 명성 N / 100` · `이번 주(N주차) 판매 N접시 · 매출 N원`
  - `🏆 이번 주 인기 메뉴 Top 3 (판매 수량)` — 메달·접시 SVG·요리명·`N접시`
  - `💰 이번 주 매출 효자 Top 3 (매출 합계)` — 메달·접시 SVG·요리명·`N원`
  - `📜 메뉴판 보기 (X / 54 해금)` 버튼 → 메뉴판 모달
  - `🥬 식자재 자동 구매 예산` — 3단계 버튼 **절약 20원/일(재충원 +6, 상한 24) · 기본 40원/일(+12, 상한 36) · 프리미엄 70원/일(+20, 상한 60)** · `매일 자동 차감 N원 · 오늘 아직 · 재고 N / cap` · 품절 시 `⚠ 품절 — 저등급 대체 메뉴로 나가요` · 하단 `요리사 요리 스탯 N (N★) · 해금 N / 54`.
  - **매일 자동 차감·재충원**(`rollDay` 래핑 → `m51OnNewDay`): 날짜가 바뀌면 예산만큼 코인 자동 차감(부족하면 가진 만큼만)·재고 충원(상한 클램프) — 반복 클릭 0. 하루 1회(lastDay 가드).
  - **품절 시 대체 메뉴**: 재고 0이면 기존 메뉴 대신 해금된 1★ 요리를 보통 품질로 냄(`substitute:true`, 대시보드 ⚠ 경고).
- 주간 통계(`ha_m51_week`): `{week, served, rev, byDish:{dishId:{n, rev}}}` — 주(7일)가 바뀌면 초기화. `__HA_M51__.weekStats()`가 `topCount`/`topRev`(내림차순 최대 3) 제공.

## 5) 등급별 고용/황금 벨 임팩트 (`m50_extras.js` 8-b `M50_RF`, `m51_extras.js` `m51WorldBurst`)

- `__HA_M50__.rarityTiers()` 등급표:

| 등급 | 돔/등급 | 반짝이 | 빛줄기 | 기타 | 차임 음수 |
|---|---|---|---|---|---|
| 1~2★ | 은빛 (`tier-silver`) | 6 | 0 | 단음 벨 | 1 |
| 3★ | 골드 (`tier-gold`) | 14 | 3 | 2화음 | 2 |
| 4★ | 로즈골드 (`tier-rosegold`) | 24 | 0 | 후보 카드(★) 골드 테두리 **쉬머**(`.m50-shimmer`) · 3화음 | 3 |
| 5★ | 파스텔 무지개 오라 (`tier-legendary`, `.m50-rf-aura`) | 40(별·꽃잎) | 6(회전) | `✨ LEGENDARY!` 배지 · 0.5초 팡파르 5음 | 5 |

- `__HA_M50__.rarityFx(star, opt)` — DOM `#m50RarFx`(fixed, `data-tier`, `star-N`) 2.4초 후 자동 숨김. 황금 벨 `finishReveal` 직후 `m50RarityFx(star)` 자동 호출(차임 포함).
- **실제 고용 완료 시 호텔 화면 월드 버스트**(`__HA_M51__.worldBurst(x, y, star)` — `m51LastBurst()`): 등급별 링(1~3겹)·반짝이(1★ 6 / 2★ 10 / 3★ 14 / 4★ 24 / 5★ 36) 1회. 황금 벨 영입(`m50HireCandidate`)·일반 채용(`hireStaff`) 모두 발동.

## 6) 검증 결과 (WebGL 완전 차단 헤드리스 Chromium)

| 테스트 | 결과 |
|---|---|
| `tests/m51_qa.py` (**신규**) | **ALL PASS** — report `data/m51_qa_report.json` — A 정적(BUILD=M5.1·API·ha_m51_* 키·54종·등급·외부 에셋 0) / B(384×824) API 규칙·튜토리얼 감상 타임(숨김·줌인·임팩트 14·차임·다음 안내 스킵·3.0초 자연 종료·2/3/4/5단계)·서빙 루프(빈 식탁보→walk/cook/ready/deliver/eat→추가 주문 orders=2 최대 2회)·대기 20초 멘트/25초 −5/30초 취소 −15·명성 −1·쿨다운 7초·해금 12/24/36/45/54·예산 3단계 자동 차감·품절 대체·대시보드/메뉴판 UI·등급 임팩트(6/6/14/24/40·빛줄기 3/6·오라·배지·쉬머·차임 음수)·5★ 실제 영입 버스트(36·링3)·저장 유지·신규 키 ha_m51_* 뿐 / C 미니 384×369(다음 안내 뷰포트 내·터치 OK·대시보드/메뉴판 가로 넘침 0) |
| `tests/verify_m1.py` | 18/18 PASS |
| `tests/ui_smoke.py` | PASS |
| `tests/m37_stress.py` | ALL PASS |
| `tests/m42_overlap_audit.py` | 173 states · **0 issues** · errors 0 |
| `tests/m46_room_sets_qa.py` | ALL PASS |
| `tests/m47_qa.py` | ALL PASS |
| `tests/m48_qa.py` | ALL PASS (버전 단언 M5.1 갱신) |
| `tests/m49_story_qa.py` | ALL PASS (버전 단언 M5.1 갱신) |
| `tests/m50_qa.py` | ALL PASS (버전 단언 M5.1 갱신 · 감상 타임 중 guideState 스킵으로 호환) |

스크린샷(모두 `screenshots/`):
- `m51_tutorial_showcase.png` — `✅ 바로 설치`(객실 세트) 직후: 대화창 숨김 + 방 줌인 + 골드 글로우/링/파티클 + `✨ 객실 완성!` 배지 + 우하단 `다음 안내 ›`
- `m51_restaurant_loop.png` — 빈 크림 식탁보 테이블 여럿 + 식탁 위 접시(부야베스) + 접시 들고 배달하는 서빙 직원 + `😋 맛있어요!` 식사 중 손님
- `m51_menu_54.png` — 54종 메뉴판(스탯 55 → 36 해금 / 18 잠금 혼합, 6카테고리)
- `m51_kitchen_dashboard.png` — 주간 인기 Top3·매출 효자 Top3·`📜 메뉴판 보기 (36 / 54 해금)`·식자재 자동 구매 예산 3단계(품절 경고 포함)
- `m51_rarity_fx.png` — 황금 벨 5★(꿈결고래) 확정 순간: 무지개 오라·빛줄기·별/꽃잎·`✨ LEGENDARY!` 배지 + 후보 카드 골드 쉬머
- (보조) `m51_restaurant_empty.png` — 빈 식탁보만 있는 깨끗한 레스토랑 · `m51_mini_showcase_384x369.png` · `m51_mini_dashboard_384x369.png`

## 7) 변경 파일

- 신규: `m2_parts/m51_extras.js` · `tests/m51_qa.py` · `backup/m5_1_state_before_hashes.txt` · `backup/m5_1_state_predeploy_*` · `backup/m5_1_state_after_*` · `screenshots/m51_*.png`
- 수정: `m2_parts/m3_view.js`(item/char/overlay 드로우 훅 `__HA_M51_DRAW__`, `clearFocusFx()`, build M5.1) · `m2_parts/m46_extras.js`(감상 타임 중 가이드 숨김·감상 타임 시작 훅·guideState 스킵 호환, build M5.1) · `m2_parts/m50_extras.js`(등급표·`m50RarityFx`·차임·쉬머·영입 월드 버스트) · `m2_parts/m3_style_extra.css`(M5.1 감상 타임·대시보드·메뉴판·등급 임팩트 CSS 블록) · `m2_parts/m48_extras.js`·`m49_extras.js`·`m3_ui_extra.js`(버전 M5.1) · `build_m3.py`(m51 주입·BUILD=M5.1) · `tests/m48_qa.py`·`m49_story_qa.py`·`m50_qa.py`(버전 단언 M5.1)

## 8) 미확인 / 한계

- 실기기(Android WebView)에서의 체감(감상 타임 카메라 이징·차임 소리·탭 반응)은 헤드리스 384×824·384×369로만 검증 — 실제 소리 출력은 실기기 확인 필요.
- 헤드리스 Chromium에는 컬러 이모지 폰트가 없어 스크린샷의 🍽️/✨/🥬 등이 흑백 글리프로 보이지만, 실기기에서는 컬러 이모지로 표시됨.
- 앱 위젯 툴바 상단 인트로가 열린 화면에서의 첫 감상 타임은 검증 시나리오(튜토리얼 2/5 단계) 기준으로 캡처.
- 대시보드의 `바/스파/헬스장` 탭은 공용 구조(`m51FacilityDashboard`)만 준비됨(실제 시설별 통계원은 아직 레스토랑만 구현, M5.2+에서 `key`만 추가하면 됨).
- `m51_restaurant_loop.png`의 카메라 줌(100pu)은 헤드리스의 느린 프레임 때문에 줌 이징이 캡처 시점까지 다 반영되지 않아 기본 레스토랑 시점으로 담김(내용 조건은 그대로 충족).
