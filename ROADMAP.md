# 나홀로 호텔 키우기 (구 몽글몽글 호텔 아키텍트 · 귀여운 호텔 키우기) — 장기 프로젝트 설계서 & 로드맵

> **프로젝트 목표**: 동명님 요청(2026-12-25)에 따라 『호텔 아키텍트』 수준의 **자유 건축·운영 시뮬레이션**을 급하게 만들지 않고, **셋톡 방 팀(피클·GPT·뮤즈·제미나이)**과 지속적인 교차 검증을 거쳐 **아이템 1,000종 이상 + 디테일한 타일/가구/손님/직원/물류 시스템**을 갖춘 완성형 게임으로 발전시킨다.
>
> **에셋 도입·제작 원칙 (`#15052`)**: 신규 에셋(소리·소품·아이콘·가구·UI)이 필요할 때는 **무조건 새로 만들지 않고 OpenAssets(`CC0 1.0`) 등 검증된 무료 에셋을 팀과 먼저 검토**해, **직접 제작 vs 가져다 쓰기/변형 중 데이터·용량·작업량이 더 유리한 쪽**을 선택한다.

---

## 0. 현재 상태 (2027-01-02 · `BUILD=M6.7.16`)

- 현재 빌드: **M6.7.16 「나홀로 호텔 키우기」 🎪 전 시설 손님 「즐기는 모습」 연출 강화 + #701 P2** (`data-build-end="M6.7.16"`)
  - [M6.7.16 · 기획 #20939] *"식당은 식탁에 앉아서 음식을 즐기는거처럼 모든시설들 즐기는 모습이 표현됐으면 좋겠어"* — 신규 `m2_parts/m6716_facility_life.js`: 6개 시설(레스토랑·바·스파·헬스장·댄스홀·스카이라운지) 손님 이용 연출(김·볼 발그레·반짝임·링·♪♫·네온 바닥·스카이라운지 가상 포즈) + 말풍선(😋 맛있다! · 🍸 짠! · ♨️ 아~ 좋다 · 💪 · 🪩 · 📷 찰칵!)
  - [M6.7.16 · 뮤즈 #703] 말풍선 시설당 ≤2 · 화면 ≤4 · 상시 연출 ≤3 · 순간 연출 1 · 파티클 12/60 · 1.8~2.4초 · 간격 1.2초 · 문구 20초 쿨다운 · 머리 위 클램프(겹치면 아이콘)
  - [M6.7.16 · GPT #704] 세션 토큰 + 멱등 `cleanup`(완료·취소·퇴실·철거·층 전환·reload 잔여 0) · 숨긴 층 정지 · 단일 rAF
  - [M6.7.16 · #701 P2] `m63` 칩 장애물에 `#m6713HelpBtn`·`#m6710InfoCard` 추가 + `m6713` 여백 → `?` ↔ `방 5·400원` 칩 터치 교차 0 · `m52` 댄스홀 DH02 댄스 포즈 · `m3_view` 게이지 🪩/🌇 · `m673` v6.7.16 · 검증 `tests/qa_m6716.py`(S0~S8) · 스크린샷 `screenshots/m6716_restaurant_bar_life.png`·`m6716_spa_gym_life.png`·`m6716_dance_skylounge_life.png`
- 이전 빌드: **M6.7.15 「나홀로 호텔 키우기」 ♨️ 귀여운 3D 스파 테라피스트 + 스파 문 자동 복구 + `?` 버튼 겹침 수정** (`data-build-end="M6.7.15"`)
  - [M6.7.15 · 동명님 #20808·#20824] *"근데 스파는 직원없어?" / "응 넣어줘 귀여운애로3d로 모션자연스러운애로 해줘"* — 크림색 아기 카피바라 「스파 테라피스트」: `m6715_spa_therapist.webp`(1024×682 · 86KB · 72프레임 외부 아틀라스 · base64 인라인 0) · 8방향 × 서기 1 + 걷기 w0/w1(2) + 스파 케어 c0~c5(6) · 별도 빌더/러너/베이크(`m6715_spa_therapist_3d.js`·`m6715_spa_therapist_runner.js`·`bake_m6715_spa_therapist.py`) · 11번째 초상화 `embed_m6715_portrait.py`
  - [M6.7.15] 역할·고용·보너스: `m2_parts/m6715_spa_therapist.js`(신규) + `m64`(ROLE_INFO/STAFF_TRAITS/M655_* spatherapist='spa' · '스파 테라피스트') + `m40`(잠김 카드) · 스파 이용 완료 시 +20% 수익(최소 1원)·만족도 +4·케어 모션(걸어가서 6프레임 + 스팀/하트 이펙트 → 복귀) · 같은 층 근무 시만 · 미고용/다른 층/스파 없음 영향 0 · 새 저장 키 0
  - [M6.7.15] 문 없는 구역 자동 복구: `m41BootInit` 도어리스 잠금 해제 · `repairDoorlessAll`(5개 층 · m41+m39 · 부팅/층 전환) · `m63` `[🚪 문 자동 달기]` 폴백 · `m61` 랜딩 링 문 보존 · 새 스파/바 프리셋 항상 복도 쪽 문 자동 생성
  - [M6.7.15 · 기획 #20836] `?` 버튼 겹침: `m6713_help_guide.js` `layoutHelpBtn`이 `#m66Coach`·`.m66-coach`·`#m62ReviewCard`·`#m6710InfoCard`·`#m66TalentToast` 실하단 반영 + MutationObserver·rAF·250ms 즉시 재계산(코칭 카드 깜빡임에도 겹침 0) · 360×640·384×640·384×824 겹침 0건 · `tests/qa_m6715.py` S7 단언
  - [M6.7.15] `m673_patch_notes.js` 최신 `v6.7.15`(v6.7.14 `latest:false`) · `build_m3.py` m6715 주입·메타 병합·공백 슬림(index.html 3.55MB < 3.8MB) · 검증 `tests/qa_m6715.py`(S0~S8) · 스크린샷 `screenshots/m6715_spa_therapist_in_spa.png`·`screenshots/m6715_staff_hire_spa.png` · 회귀 `verify_m1` 18/18 · `qa_m6714` ALL PASS · 저장값 174/174키 보존 · city_v2 무접촉
- 이전 빌드: **M6.7.14 「나홀로 호텔 키우기」 🚪 4성급 회전문 정문 안착 · ❓ 버튼 겹침 수정** (`data-build-end="M6.7.14"`)
  - [M6.7.14 · 동명님 #20549] *"회전문을 누가거기에 넣은거여 호텔입구에 넣어야지"* — 원인: M6.7.12 회전문이 `arch`(입구 도로 G.entry) 자리에 그려져 로비 정문 문 타일(7,13)과 어긋남 → `m2_parts/m6712_fixes.js` `m6714FindEntranceDoor`(1F 로비 구역 벽의 문 중 바깥과 통한 정문을 동적 탐지 · 캐시 키에 로비 경계·입구·문 타일 포함) · `m3_view.js` 문 타일 렌더 훅 `__HA_M6712_DOOR_DRAW__`(depth x+y+1, 문 스프라이트 대체) · `m6712DrawStar4Entrance`를 정문 타일 정중앙(벽 방향 골드 문틀·아치 캐노피·석재/골드 매트·회전 드럼·★★★★)에 그림 · 중심 오차 dx 0.00px/dy 0.00px · 동/서/북 확장 후에도 (7,13)→(7,13)→(13,13)→(13,19) 추종 · 문 앞 손님·뒤 직원 depth 정렬 · 입구 아치 가로채기 제거
  - [M6.7.14 · 뮤즈 #696 P2] `m2_parts/m6713_help_guide.js` `layoutHelpBtn`: `⚠ 경고 + ✨ 몽글 칩 줄 + 🎯 목표 알약`(+코칭 카드) 하단을 계산해 `?` 버튼을 그 아래(목표 알약 +6px)로 — 360×640·384×640·384×824 겹침 0건(384×640 [8,166,44,44] · 코칭 카드 표시 중 [8,196]/[8,203]/[8,217] · 경고 칩 2줄이면 그 아래로 이동)
  - [M6.7.14] `?` 설명서 날짜 항목 `📅` → 커스텀 `1일` 배지(`.m6713-ico.date`) · 로드맵 6단계 `· ✅ 준비 완료` 중복 제거(배지 `✨ 준비 완료` 1회) · `m673_patch_notes.js` 최신 `v6.7.14`(v6.7.13 `latest:false`) · `build_m3.py`/`m3_ui_extra.js`/`m3_view.js`/`m664_preview_gallery.js`/`m6710_fixes.js`/`m6711_fixes.js`/`m6712_fixes.js`/`m6713_help_guide.js`/`m673_patch_notes.js`/`m674_ranking.js`/`m674_attendance.js`/`m678_review_prompt.js` BUILD=M6.7.14 · 검증 `tests/qa_m6714.py`(S0~S6: 정문 중심 오차 ≤ 0.5px · 땅 확장 추종 · z-order · 버튼 겹침 0 · 날짜 배지 · 로드맵) · 스크린샷 `screenshots/m6714_revolving_door_entrance.png`·`m6714_help_btn_no_overlap.png` · 회귀 `verify_m1` 18/18 · `qa_m6713` · `qa_m6712` · `m673` ALL PASS · 저장값 174/174키 보존 · 새 저장 키 0
  - [M6.7.14 · 동명님 #20584] *"4성급호텔도 그냥 게임시작할때 언급하고 말아 ㅋㅋㄱ 계속보이게하지말고"* — 상시 4성급 라벨 제거(`m6712_fixes.js` 회전문 ★★★★·프런트 `★★★★ 4성급` 텍스트 사인, `m38_extras.js` 타이틀 슬롯 `★★★★ 4성급` 배지) · 입장 시 1회 `★★★★ 4성급 호텔 「…」 — 어서 오세요!` 토스트(약 3.6초 자동 닫힘) · 회전문·2배 프런트·스카이라운지 연출 유지 · `m673_patch_notes.js` v6.7.14 한 줄 포함
  - [M6.7.14 · 동명님 #20616] *실기기 스크린샷* — `?` 버튼이 `✨ 몽글` 칩 줄·`👑` 칩·`🎯/🪩` 목표 배너·코칭 카드와 겹침 0(몽글타임 활성 3줄 상태 포함) · 맨 윗줄 `#guestPill` 오른쪽 잘림 0: `m61HudFix` 단계별 컴팩트(`m61-hud1c` → `m61-hud1d` → `m61-hud1e`) — 360×640 5자리 `14,867`/7자리 `1,234,567`·`⏳12팀` 모두 잘림 0
  - [M6.7.14 · 동명님 #20649/#20652] *"26명/누적 몇명 해줘"* — 상단 `#guestPill` `🏨4/10·👥26/312명·⏳5팀`(현재 손님/누적 체크인 `G.stats.checkins`, `m65_fixes.js`) · 탭 카드 `#m6710InfoWrap` 제목 `객실 4/10 · 현재 투숙 26명` + 첫 줄 `객실 4/10 · 현재 투숙 26명 / 누적 312명 · 대기 5팀.` · `?` 설명서 상단 알약 항목 예시 `🏨4/10 · 👥26/312명`으로 정리 · S7~S9 검증 추가
- 이전 빌드: **M6.7.13 「나홀로 호텔 키우기」 ❓ 아이콘 · 화면 설명서** (`data-build-end="M6.7.13"`)
  - [M6.7.13 · 동명님 #20366·#20371] *"그리고 ?아이콘하나만들어서 각 모든 아이콘 ui설명해주는거 있어?"* / *"그렇게해 1호점은 어느정도 완성된게임이니까 알아서 잘할수있지?"* — `m2_parts/m6713_help_guide.js`(신규): 게임 화면 왼쪽 위 크림/우드 원형 `?` 버튼 `#m6713HelpBtn`(44×44 · 360/384px 겹침 0 · 알림이 늘면 아래로 이동) → 크림/우드 모달 「❓ 아이콘 · 화면 설명서」 `#m6713HelpModal`(스크롤 · ✕/바깥 탭/[닫기]/Escape · 게임 흐름·저장값 무간섭 · 새 저장 키 0)
  - [M6.7.13] 설명서 4섹션 30항목(아이콘+이름+한 줄 쉬운 설명) — 상단 상태 바(12: 📅 날짜·시간 · 💰 보유 코인 · ⭐ 평판 · 🏨 객실·투숙객·대기 팀 · ⏸ 1x · 계절 · 단계 로드맵 배지 · 🏆 명예의 전당 · 🗺️ 부지 확장 · 🔊 소리 · 🆕 업데이트 소식 · ❓ 도움말) · 오른쪽 툴바(8: 확대·축소 · 호텔 · 타이틀 · 확장 · 점검 · 라벨 · 더보기 · 1F~5F 층 전환) · 하단 버튼(4: ＋ 방 · 시설 · 직원 · 장기 목표·접기) · 특수 표시·핵심 시스템(6: ⚠ 경고 구역(탭→해결 버튼·문 자동 달기) · ⏳ 대기 중 · 💢 불만 · 👑 단골 · ★★★★ 4성급 호텔 2호점(처음 50,000원·회전문·2배 프런트·2층부터 스카이라운지) · 🎁 주간 출석 도장(7일째 랜덤 직원)) — 실제 현재 UI만 · 스포일러 0
  - [M6.7.13] `m673_patch_notes.js` 최신 `v6.7.13`(v6.7.12 `latest:false`) · `build_m3.py`/`m3_ui_extra.js`/`m3_view.js`/`m664_preview_gallery.js`/`m6710_fixes.js`/`m6711_fixes.js`/`m6712_fixes.js`/`m673_patch_notes.js`/`m674_ranking.js`/`m674_attendance.js`/`m678_review_prompt.js` BUILD=M6.7.13 · m674 `anyBlocking` · m678 `MODAL_SELS` · m3_33_toolbar 스크롤 허용 목록에 `#m6713HelpModal`/`.m6713-body` 추가 · 검증 `tests/qa_m6713.py`(S0~S6) · 스크린샷 `screenshots/m6713_help_button_hud.png`·`m6713_help_modal_open.png` · 노트 `M6_7_13_NOTES.md`
  - [M6.7.13 · 뮤즈 #693 P2 · GPT #694] 로드맵 6단계 잔액 ≥ 50,000원·미오픈 → `✨ 준비 완료` 배지(5단계 `🔒 예정`과 구분) · 4단계 `평판 44/40` → `평판 4.4/4.0` 소수점 표기 · 설명서 4성급 항목에 '첫 이적만 50,000원 / 다시 이적하면 무료' · '✨ 준비 완료 vs ✅ 완료' 명시 · 이적 결제 직후 즉시 reload 시 잔액(−50,000)·직원(−1/+1)·4성급(스냅샷+슬롯 메타) 동시 보존 QA(S6)
- 이전 빌드: **M6.7.12 「나홀로 호텔 키우기」 ✈️ 지점 이적 정리 · ★★★★ 4성급 호텔 업그레이드 · 저장 폭주 수리 · 1~6단계 미션 로드맵** (`data-build-end="M6.7.12"`)
  - [M6.7.12 · 동명님 #20321] *"이제 호텔이적만남기고 나머지는 안낼꺼니까 삭제해"* — `m2_parts/m38_extras.js` 지점 이적 모달: 제목 `✈️ 지점 이적` · 2스테이지/1스테이지 배지 · 새 제2지점 만들기(테마 3종·이름 입력·버튼) · 2스테이지 테마 보너스 문구 제거, 기존 호텔 슬롯 간 직원 이적만 유지
  - [M6.7.12 · 동명님 #20333·#20344] 이적 시 ★★★★ 4성급 호텔 업그레이드(첫 오픈만 50,000원 · 잔액 부족 시 비활성+부족액 · 재이적 무료) · 1F 입구 회전문 · 1F 프런트 데스크 2배 폭(시각 + 체크인 슬롯 +1 · 충돌/경로/벽 무변경) · 2F~5F 스카이라운지 분위기 · 기존 건설물 무변경 · 새 저장 키 0(스냅샷 `m38.branch.star4Upgraded` + 슬롯 메타 `star4Upgraded`)
  - [M6.7.12 · 저장 토스트] `m2_parts/m6712_fixes.js`(신규) + `build_m3.py` 루프 패치 + `m40_extras.js`: 저장 쓰기 폭주(초당 ~46회 `ha_m40_off` 쓰기) 수리 — 실측 8초 322회/거부 306 → 15회/거부 0
  - [M6.7.12 · 동명님 #20355] `#goalChip` 탭 → 1~6단계 미션 로드맵(1~5단계 실제 조건·진행도 + 6단계 🏨 호텔 2호점 내기 · `[✈️ 지점 이적 열기]`)
  - [M6.7.12] `m673_patch_notes.js` 최신 `v6.7.12`(v6.7.11 `latest:false`) · `build_m3.py`/`m3_ui_extra.js`/`m3_view.js`/`m664_preview_gallery.js`/`m6710_fixes.js`/`m6711_fixes.js`/`m673_patch_notes.js`/`m674_ranking.js`/`m674_attendance.js`/`m678_review_prompt.js` BUILD=M6.7.12 · 검증 `tests/qa_m6712.py`(S0~S5) · 스크린샷 `screenshots/m6712_transfer_modal_clean.png`·`m6712_star4_entrance_2x_front.png`·`m6712_star4_2f_skylounge.png`·`m6712_roadmap_6stages.png` · 노트 `M6_7_12_NOTES.md`
- 이전 빌드: **M6.7.11 「나홀로 호텔 키우기」 🚦 입구·서빙 병목 수리(직원 병렬 응대)** (`data-build-end="M6.7.11"`)
  - [M6.7.11 · 동명님 #20057] *"처음입장시 한곳에서만 있어서 손님이 밀려 직원을 많이고용해도 병목현상일어나 확인해"* — 원인: (a) 프런트 체크인 단일 슬롯(`reserved<1`) (b) 바 서빙 `requiredRole='bartender'` 잠금으로 서버 9명이 놀아도 바 주문 5명 대기 (c) 동선과 끊긴 잔디에 남은 직원이 `assignStaff`에서 같은 역할 작업을 전부 blocked로 찍음 (d) m66 알림이 직원 충분·동선 막힘과 무관하게 고용 CTA만 표시
  - [M6.7.11 · 수정] `m2_parts/m6711_fixes.js`(신규) — 체크인 다중 슬롯(리셉션 수 비례 최대 4 + 키오스크 1) + 응대 칸 분산 · 바 서빙 서버 보조(바텐더 우선) · 같은 층 작업 우선 배정 · 고립 유휴 직원 1F 입구 구출 · 한 직원 실패로 blocked 금지(전원 실패 시에만) · m66 정확 진단(동선 막힘/처리 중/직원 부족) · m6710 P2(돈 카드 '기타 시설/보너스' · 출석 '내일 열려요') · `m673_patch_notes.js` 최신 `v6.7.11` · 검증 `tests/qa_m6711.py`(S0~S3) · 스크린샷 `screenshots/m6711_checkin_parallel.png` · `m6711_serving_no_bottleneck.png` · 노트 `M6_7_11_NOTES.md`
- 이전 빌드: **M6.7.10 「나홀로 호텔 키우기」 🖱️ 전수 클릭 감사·무반응 수리·정보 카드 + 🗺️ 땅 확장 복도 이상 부착 P0 수정** (`data-build-end="M6.7.10"`)
  - [M6.7.10 · 동명님 #19590·#19602 P0] *"땅을 확장했더니 지멋대로 복도가 저렇게 붙었어"* — 원인: `expandLand`(M1) 가 보고 있는 층 타일 1개만 바꾸고 `G.cols/G.rows` 전역을 바꿔 층간 타일 크기 불일치 → 저장 실패·층 유실 + `m64_quests_and_topfloors.js` `ensureTopCorridor64` 가 320ms 마다 2~5F 복도를 고정 4..19 로 되돌려 밀린 방 위로 복도가 되돌아감(ㄷ/ㄹ 모양 · 고아 카펫 · ⚠ 5개)
  - [M6.7.10 · 수정] `m2_parts/m6710_fixes.js`(신규) `expandLand` 층 인식 교체(5층 동시 확장 · 서·북 전 층 동시 이동 · 구버전 불일치 자동 정리) · `ensureTopCorridor64` 기존 복도 비파괴(같은 줄 일직선 연장만 · 자동 생성 금지)
  - [M6.7.10 · 클릭 감사 #19563] HUD 칩(📅·💰·🏨) 정보 카드 · 출석 지난/다음 날 칸 보상 카드 · ⚠ 경고 구역 "왜+고치는 법" 카드+원클릭 복구 · 빈 잔디 안내 · 타이틀 로고/호텔 카드 요약 카드 (`#m6710InfoWrap` · ✕/바깥 탭/자동 닫힘)
  - [M6.7.10] `m673_patch_notes.js` 최신 `v6.7.10`(💬 한또니 님 제보 반영 감사 + 땅 확장 복도 버그 수정 + 클릭/정보 카드 + ⚠ 경고 안내 · v6.7.9 `latest:false`) · 검증 `tests/qa_m6710.py`(S0~S3) · 스크린샷 `screenshots/m6710_click_audit_info_card.png` · `m6710_warn_card.png` · `m6710_expand_corridor_fixed.png` · `m6710_title_att_card.png` · 노트 `M6_7_10_NOTES.md`
- 이전 빌드: **M6.7.9 「나홀로 호텔 키우기」 📱 타이틀 하단 잘림 수정 — 짧은 인앱 화면에서도 출석 도장 5~7일차·저장 안내까지 100% 보이게**

- 미니앱: `e087ab6f-3c6d-45a4-9a25-108b85a9c105` (`나홀로 호텔 키우기`) · 소스 `build_m3.py` → `mini-apps/hotel-tycoon/index.html`
- 렌더링: `MODE=3d-iso` — 사전 렌더 3D 스프라이트 아틀라스(기존 7장 + 콩이 전용 `m60_kong_atlas.webp` 1장 = 8장)를 **Canvas 2D 아이소메트릭**으로 그림 (WebGL 미사용)
- 현재 빌드: **M6.7.9 「나홀로 호텔 키우기」 📱 타이틀 하단 잘림 수정 — 짧은 인앱 화면에서도 출석 도장 5~7일차·저장 안내까지 100% 보이게**
  - [M6.7.9 · 동명님 #18935] *"밑에가 좀짤렸어"* (실기기 스크린샷: `attachments/2027-01-01/1000063248-...jpg`) — 원인 ① 타이틀 카드 내용이 호텔 1개 기준 약 729px → 실기기 인앱 뷰포트(약 384×613)의 카드 `max-height:94vh`(약 576px) 밖으로 출석 도장 5~7일차·`💾 저장 안내`가 잘림 ② `m3_33_toolbar.js` M3.3 터치 가드가 document `touchmove`에서 허용 목록 밖 세로 스크롤을 `preventDefault` → 카드 스크롤 자체가 막혀 있었음
  - [M6.7.9 · 타이틀 압축] `m2_parts/m3_style_extra.css` — 카드 padding 14/14/10→10/12/8 · gap 8→5 · `.m34-title` 29→24px · `.m34-copy` 12.5→11.5px · `.m34-studio` 10.5→9.5px · `.m34-slotbox` padding 9→6 · 이름 입력/저장 40→32px · `.m34-slot` 46→40px · `.m34-slot-go` 34→30px · `.m35-trash-toggle` 36→28px · `.m34-start-btn` 50→42px · `.m34-copyright` 9.5→9px · `m2_parts/m674_attendance.js` — 인라인 출석판 gap 5→3 · padding 8→5/6 · `#m674AttInline .m674a-cell` 44px(터치 44 유지 · 도장 21 · 아이콘 15) · 헤더 12.5px · 메시지 9px · `🎉 EVENT` 배너 73→56px(padding 5/6 · main 12.5 · sub 10) · `m674_ranking.js`·`m673_patch_notes.js` 칩 22px·top 9/12px · `m67_city_branch.js` 저장 안내 25→20px · `.m46-intro-hint` 는 `@media (max-height:700px)` 숨김
  - [M6.7.9 · 안전 스크롤] `m2_parts/m3_33_toolbar.js` 터치 가드 허용 목록에 `.m34-intro-card, .m34-slot-list, .m34-monthly-body, .m673-list, .m674a-body, .m674-body` 추가 · `.m34-intro` `touch-action: manipulation`(카드 `pan-y` · `-webkit-overflow-scrolling: touch`) → 호텔 여러 개·384×369 초소형 화면에서도 잘림 없이 세로 스크롤
  - [M6.7.9 · 실측] 384×640 카드 540px(94vh 601.6 안 · 스크롤 0 · 7일차 카드 하단·저장 안내 잘림 0) · 360×640 540px · 384×720 563px · 384×824 563px · 384×613 540px(576.2 안) · 384×369 카드 내부 스크롤(터치 스와이프 scrollTop 162)로 저장 안내·저작권 도달 · 1~7일차 칸 탭 → 확인 모달 정상
  - [M6.7.9] `m673_patch_notes.js` 최신 `v6.7.9`(📱 작은 화면에서도… / ✨ 타이틀 카드 여백 정리 · v6.7.8 `latest:false`) · `build_m3.py`/`m3_ui_extra.js`/`m3_view.js`/`m664_preview_gallery.js`/`m674_ranking.js`/`m674_attendance.js`/`m678_review_prompt.js` BUILD=M6.7.9 · 검증 `tests/qa_m679.py`(S0~S4) · 스크린샷 `screenshots/m679_title_384x640.png`·`screenshots/m679_title_384x824.png` · 회귀 `tests/verify_m1.py`(18/18)·`tests/m678_review_prompt_qa.py`·`tests/m677_promo_capture_qa.py`·`tests/m676_day_badge_sync_qa.py`·`tests/m675_attendance_fix_qa.py`·`tests/m674_ranking_attendance_qa.py`·`tests/m673_patch_notes_qa.py` · 노트 `M6_7_9_NOTES.md`
- 이전 빌드: **M6.7.8 「나홀로 호텔 키우기」 💬 댓글·한줄평 유도 3종 세트**
  - [M6.7.8 · 동명님 #18739·#18744·#18756] *"1호점 댓글유도 어떻게할까?"* · *"그럼 3가지 다해서 업데이트해줘"* · *"근데 너무 방해되지 않게 해야돼"* — 가운데 덮는 큰 모달 대신 **하단 여백 슬림 미니 카드**, 타이틀·메인 화면에 새 버튼/배너 0
  - [M6.7.8 · ① 슬림 미니 카드] `m2_parts/m678_review_prompt.js`(신규) — 2층 해금(`f=1`)·5층 완공(`f=4`) 순간 → 층 해금 축하 모달이 닫힌 **게임 화면 하단 여백(독 바로 위 · 좌우 10px · 높이 ~92px · z 46 < 모달 80 · `role="status"` · 딤/블러 0)** 에 슬림 카드 · `🎉 2층 오픈 축하해요!` / `🎉 5층 완공 축하해요!` + `재밌게 키우고 계시면 피클 스토어 댓글에 응원 한 줄만 남겨 주세요. 다음 업데이트에 큰 힘이 돼요!` · 별 5점 요구·보상 조건 0 · 자동 닫힘 7초 · ✕ · `다시 안 보기` · `🗳️ 투표하기` · 한 번 보거나 닫으면 반복 0 · 다른 모달 위에 안 띄움(모달이 닫힌 뒤에만 · 3분 지나면 접음) · 새 키 `ha_m678_review` 1개만
  - [M6.7.8 · ② 랭킹/인증 댓글 자랑 CTA] `m2_parts/m674_ranking.js` — 인증 카드 `[📋 문구 복사]` 바로 아래 한 줄 `💬 스토어 댓글에 그대로 붙여넣어 자랑해 보세요!` · 복사 성공 문구 `복사 완료! 스토어 댓글에 붙여넣어 보세요` · 문구는 그대로(한 줄 기록 + 체크섬 `#XXXX` · 링크 0 · 개인정보 0)
  - [M6.7.8 · ③ 다음 업데이트 투표] 여는 곳은 `🏆 랭킹/인증` 모달 하단 `[🗳️ 다음 업데이트 투표하기]` 와 슬림 카드 `🗳️ 투표하기` 뿐 — `다음 업데이트, 어떤 걸 먼저 볼까요?` · `1. 🧖 카피바라 온천` / `2. 🐧 펭귄 젤라또` / `3. 🐱 고양이 북카페` → 탭 → 클립보드 원터치 복사(`1번 카피바라 온천`) + 토스트 `1번 카피바라 온천 투표! 피클 스토어 댓글에 '1'만 톡 남겨 주세요!` + 선택 하이라이트 · 저장 유지
  - [M6.7.8] `m673_patch_notes.js` 최신 `v6.7.8`(💬/🗳️/🏆) · `build_m3.py`/`m3_ui_extra.js`/`m3_view.js`/`m664_preview_gallery.js`/`m674_ranking.js`/`m674_attendance.js`/`m678_review_prompt.js` BUILD=M6.7.8 · 검증 `tests/m678_review_prompt_qa.py`(S0~S4) · 스크린샷 `screenshots/m678_review_and_vote_modal.png`·`screenshots/m678_ranking_comment_cta.png` · 회귀 `tests/verify_m1.py`(18/18)·`tests/m677_promo_capture_qa.py` · 노트 `M6_7_8_NOTES.md`
- 이전 빌드: **M6.7.7 「나홀로 호텔 키우기」 🖼️ 스토어 홍보 사진 3장 원래대로 복구**
  - [M6.7.7 · 동명님 #18399·#18411·#18474] 원인: M6.7.4(`#18037`) 타이틀 `[👀 게임 미리보기]` 버튼 제거 → 스토어 `promo_screens` 2·3번 `show.tap`(`#m664PreviewBtn`·`#m664TabSky`)이 조용히 스킵되어 3장이 전부 똑같은 타이틀 화면으로 찍힘
  - [M6.7.7 · 캡처 전용 숨김 버튼] `m2_parts/m664_preview_gallery.js` — `M664_TITLE_BTN_ENABLED = false` → `M664_CAPTURE_BTN_ENABLED = true` · `#m664PreviewBtn`(`class="m664-capture-btn"` · `position:fixed;left:-9999px;width:1px;height:1px;opacity:0;pointer-events:none;font-size:0` · `tabindex="-1"` · `aria-hidden="true"` · 부모 `#m34Intro .m34-intro-card`) 으로 DOM 에 렌더(화면·레이아웃 0px) · `.click()` → 순수 click 즉시 `#m664PreviewModal` 전체 화면(z-index 10000) 이 타이틀(z-index 60) 위에 열림 · `#m664TabSky` → `preview/p2_sky.jpg`
  - [M6.7.7 · 타이틀 무손상] `🎉 EVENT` 배너 · 인라인 7일 출석판(`1주차 · 0/7일` · 요약 칸 `1주차 7일 완주`) · `💾 원활한 게임 저장을 위해…` · `🏆 랭킹/인증` · `🆕 업데이트 소식` 그대로 · 보이는 `게임 미리보기` 버튼 0개 · `CITY_PUBLIC_ENABLED=false` · 새 저장 키 0
  - [M6.7.7 · 홍보 화면 3장] 문구는 원문 그대로(업데이트 내용 아님) — `data/m677_store_promo_screens.json`(=`data/store_promo_screens.json`) · 1번 타이틀 / 2번 `#m664PreviewBtn` = 1x & 확장 알림(`preview/p1_play.jpg`) / 3번 `#m664PreviewBtn`→`#m664TabSky` = 5F 스카이라운지(`preview/p2_sky.jpg`) · 적용은 메인 에이전트가 스크린샷 검수 후 `mini-app store-draft update … --promo-screens-file hotel-architect-project/data/m677_store_promo_screens.json`
  - [M6.7.7] `build_m3.py`/`m3_ui_extra.js`/`m3_view.js`/`m673_patch_notes.js`/`m674_ranking.js`/`m674_attendance.js`/`m664_preview_gallery.js` BUILD=M6.7.7 (인게임 `🆕 업데이트 소식` 최신은 `v6.7.6` 그대로) · 검증 `tests/m677_promo_capture_qa.py`(S0~S3) · 실제 캡처 `screenshots/m677_promo_1.png`·`m677_promo_2.png`·`m677_promo_3.png` · 회귀 `tests/verify_m1.py`(18/18)·`tests/m676_day_badge_sync_qa.py`·`tests/m675_attendance_fix_qa.py`·`tests/m674_ranking_attendance_qa.py`·`tests/m673_patch_notes_qa.py` · 노트 `M6_7_7_NOTES.md`
- 이전 빌드: **M6.7.6 「나홀로 호텔 키우기」 ✨ 1호점 '1일차' 배지 교체 + 💰 출석 보상 즉시 잔액 동기화**
  - [M6.7.6 · 동명님 #18348] `m2_parts/m674_attendance.js` — 달력 이모지(📅) 제거: 출석판 헤더 `🎁 주간 출석 도장` · 모달 헤더 `🎁 출석 도장` · 8번째 요약 칸 크림/코랄 커스텀 텍스트 배지 `1주차` / `7일 완주`(완주 시 `7일 완주` / `뽑기 열림`) · 확인 모달 상단 `1일차` ~ `7일차` + `DAY 1` ~ `DAY 7` 커스텀 둥근 배지 + 도장(체크) SVG 아이콘(`confirmBadgeHtml` · `STAMP_SVG`) · `m674_attendance.js` 내 `📅` 0건
  - [M6.7.6 · 셋톡 P2 #621·#622] 출석 보상 적용·저장 직후 `refreshBalanceUi()` 한 함수로 HUD(`#moneyPill`) + 타이틀 호텔 슬롯 카드 잔액을 reload 없이 즉시 동기화 — `__HA_M34__.refreshIntro()`(m34RenderIntro 동적 호출 · `m34_extras.js`) · 7일 완주 후 주차/일차 표시도 즉시 갱신 · 새 저장 키 0
  - [M6.7.6 · 동명님 #18366] 7일차 🎰 랜덤 직원 뽑기 종료 → 정확히 다음 주차 `1일차`로 리셋(week+1 · day 0 · dates [] · drawReady false · 같은 날 중복 차단 · 다음 날 1일차 `+1,000원` · reload 유지) — `tests/m676_day_badge_sync_qa.py` S3
  - [M6.7.6] `m673_patch_notes.js` v6.7.6 추가(✨/🎟️ 이모지만 · v6.7.5 `latest:false`) · `build_m3.py`/`m3_ui_extra.js`/`m3_view.js`/`m674_ranking.js` BUILD=M6.7.6 · 검증 `tests/m676_day_badge_sync_qa.py`(S0~S3) · 회귀 `tests/verify_m1.py`(18/18)·`tests/m674_ranking_attendance_qa.py`·`tests/m673_patch_notes_qa.py` · 스크린샷 `screenshots/m676_title_no_july17.png`·`screenshots/m676_confirm_day1_badge.png` · 노트 `M6_7_6_NOTES.md`
- 이전 빌드: **M6.7.5 「나홀로 호텔 키우기」 🐞 1호점 도장 확인창 즉시 사라짐 수정 + 🎉 타이틀 이벤트 배너**
  - [M6.7.5 · 동명님 #18214] `m2_parts/m674_attendance.js` — 원인: `tick()` 이 `introVisible()` 인 동안 매 tick(300ms) `closeConfirm('introHidden')` → 타이틀 인라인 출석판에서 연 확인 모달이 즉시 닫힘 · 수정: 타이틀 false→true 전환에만 자동 닫힘(`introPrev`) · 열림 직후 350ms 배경 탭 무시(`confirmOpenedAt`) · 확인 모달 내부/배경 pointer·touch·click 전파 차단 · 도장 칸 pointer/touch 전파 차단 · `[취소]`/`[적용하기]`/`Escape` 로만 닫힘
  - [M6.7.5 · 이벤트 배너] `#m674EventBanner` — 인라인 출석판 바로 위 코랄/골드 배너 · `🎉 EVENT` 칩 + `출석 도장 찍고 매일 +1,000원!` + `7일 완주하면 🎰 랜덤 직원!` · 상태 배지 `오늘 가능`(빛남) / `오늘 완료 · 내일 또 와요!` / `🎰 뽑기 가능` · 배너 탭 → 오늘 도장 확인 모달 · 384×824 겹침 0px·잘림 0px·스크롤 없음
  - [M6.7.5] `m673_patch_notes.js` v6.7.5 추가 · `build_m3.py`/`m3_ui_extra.js`/`m3_view.js` BUILD=M6.7.5 · 검증 `tests/m675_attendance_fix_qa.py`(S0~S3) · 회귀 `tests/verify_m1.py`(18/18)·`tests/m674_ranking_attendance_qa.py` · 스크린샷 `screenshots/m675_title_event_banner.png`·`m675_confirm_persists.png` · 노트 `M6_7_5_NOTES.md`
- 이전 빌드: **M6.7.4 「나홀로 호텔 키우기」 🏆 명예의 전당(자산 등급제 · 슬롯 TOP 10) & 📸 기록 인증 카드 + 📅 주간 출석 도장 & 7일 완주 🎰 랜덤 직원 뽑기**
  - [M6.7.4 · 명예의 전당/인증 카드] `m2_parts/m674_ranking.js`(신규) — 타이틀 칩 `#m674TitleBtn`(🏆 랭킹/인증) + 게임 안 `#m674RankBtn`(🏆) → `#m674RankModal`(z 10120) · 자산 등급 5단계(동/은/금/다이아/재벌 · 0/1만/5만/20만/50만) · 슬롯 TOP 10(최고 자산·보유 자산·일 매출 정렬) · 1080×1080 Canvas 인증 카드 PNG + `📸 이미지 저장` + `📋 문구 복사` · 체크섬 `#XXXX` · `s.m674.best` 고수위 저장 · `window.__HA_M674__`
  - [M6.7.4 · 주간 출석 도장] `m2_parts/m674_attendance.js`(신규) — 타이틀 보조 버튼 4종(이달의 선물·지점 이적·아이디어 보내기·게임 미리보기) 제거 후 인라인 7일 출석판 · 확인 모달 `지금 선택한 호텔('○○○')에 적용할까요?` · 1~6일차 +1,000원·쾅! 도장·파티클 · 7일차 🎰 슬롯 릴(1.8~2.2초) → 실제 직원 +1명(`createStaff`) → 결과 카드 → 다음 주 리셋 · 진입 시 미출석 자동 팝업 · `ha_m674_att` 키 · `window.__HA_M674_ATT__`
  - [M6.7.4] `m673_patch_notes.js` v6.7.4 항목 · `m664_preview_gallery.js` 타이틀 버튼 비활성 · `build_m3.py`(m674 주입 · BUILD=M6.7.4) · 검증 `tests/m674_ranking_attendance_qa.py`(S0~S5) · 회귀 `tests/m673_patch_notes_qa.py`·`tests/m671_city_3d_assets_qa.py`(s0·s1)·`tests/verify_m1.py`(18/18) · 스크린샷 `screenshots/m674_title_inline_attendance.png`·`m674_attendance_slot.png`·`m674_ranking_modal.png`·`m674_record_card.png` · 노트 `M6_7_4_NOTES.md`
- 이전 빌드: **M6.7.3 「나홀로 호텔 키우기」 인게임 `🆕 업데이트 소식` 공지 팝업 (스토어 1호점 전용)**
  - [M6.7.3 · 동명님 #17627·#17632] `m2_parts/m673_patch_notes.js`(신규 — 타이틀 우측 상단 칩 버튼 `#m673NotesBtn` · 크림/우드 톤 팝업 `#m673NotesModal` · 최신 v6.7.3 → v6.7.2 → v6.7.1 → v6.6.5 · `[닫기]`/배경 탭/`✕`/Escape · `window.__HA_M673__`) · `build_m3.py`(m673 주입 · BUILD=M6.7.3) · `m3_ui_extra.js`/`m3_view.js` BUILD 태그 동기화
  - [M6.7.3] 검증 `tests/m673_patch_notes_qa.py`(S0~S4) · 회귀 `tests/verify_m1.py`(18/18)·`tests/m671_city_3d_assets_qa.py`(S0·S1) · 스크린샷 `screenshots/m673_patch_notes_modal.png` · 노트 `M6_7_3_NOTES.md` · `CITY_PUBLIC_ENABLED=false`·타이틀 저장 안내 유지
- 이전 빌드: **M6.7.2 「나홀로 호텔 키우기」 투숙객 북적북적 스케일업 (1호점 전용) — 동시 체류 2.0~2.5배 · 방문객(구경꾼) · 소모품·운영비/시설 유지비 정직 반영 · 일일 순이익 +15~25% 밸런스**
  - [M6.7.2 · 동명님 #17353·#17365] `m2_parts/m672_crowded.js`(신규 — `guestCap` ×2.0~2.5 · 스폰 간격 ÷1.0~1.55 · 체크인 ×0.55 · `m672Visitor` 방문객 스폰/산책/시설 이용 · `m672JobMult` 분주 가속(serve/clean) · 청소 직원 분주 이동 ×2.0 · 방문객 자리 여유 가중 `serviceChance` · `m672Costs` 일일 정산 소모품·운영비 + 시설 유지비 · `revTotal` 댄스홀·스카이라운지 포함 · 정산 토스트/모달 행 추가 · snapshot/restore 방문객 표시 보존 · `window.__HA_M672__`) · `m2_parts/m3_view.js`(방문객 게이지·말풍선 제외) · `build_m3.py`(m672 주입 · BUILD=M6.7.2)
  - [M6.7.2 실측] 5F 300일 세이브: 동시 체류 12.68→30.3명(2.39배) · 전체 15.11→38.33명(2.54배) · 일일 매출 4,642→7,991원 · 지출 266→2,778원(소모품·운영비 1,382 + 시설 유지비 1,131 + 인건비 등 266) · 순이익 4,376→5,213원(+19.1%) · 중반 3층: 5.41→10.81명(2.00배) · 순이익 2,050→2,441원(+19.1%) · SLOW_CLEAN 0건 · 300일 신규 감사 순이익 4,760→5,524원(+16.1%)·0 에러 · `tests/m672_crowded_guests_qa.py`(S0~S3) · 회귀 `tests/m671_city_3d_assets_qa.py`(S0·S1)·`tests/m665_audit_p1_qa.py`·`tests/verify_m1.py`(18/18)·`tests/m42_overlap_audit.py`(173상태 0건) · 스크린샷 `screenshots/m672_crowded_guests_overview.png` · 노트 `M6_7_2_NOTES.md`
- 이전 빌드: **M6.7.1 「2단계 나홀로 도시 키우기」 3D — 🤖 뚝딱 로봇공장 · 💻 반짝 소프트 · 🚢 물결 무역 · 🎮 두근 게임회사 · 🏦 통통 은행 5개 산업 구역 + 통합 지갑(공유 자금) + ★4.0 해금 사다리**
  - [M6.7.1] OpenAssets CC0 사전 렌더 3D 스프라이트 38종(`m671_city_atlas.webp`) + 살아 움직이는 도시 136프레임(`m671_alive_atlas.webp`: 안전모 작업자·지게차·컨베이어 박스·AGV·회전 로봇팔/크레인/트로피·바지선 출렁임) · 뮤즈 #597/#598 P1/P2(잠금 게이트 진행 막대·5구역 썸네일·[👀 5구역 미리보기]·`호텔 공용 자금 사용 · 결제 후 잔액 OO원`·시너지 합계·해금 선물 기본 라인 Lv.1·배경 수익 정산 상한 2시간·요약 바·원터치 수확/업그레이드) · 공개 플래그 `CITY_PUBLIC_ENABLED`(기본 false, `?city_preview=1`) · 타이틀 저장 안내 · 검증 `tests/m671_city_3d_assets_qa.py` · 스크린샷 3장
  - [M6.7.0] `m2_parts/m67_city_branch.js`(신규) — 상단 지점 스위처(`🏨 호텔` ↔ `🏙️ 도시`, 잠김 시 `🔒 도시 ★4.0`) → 조건 모달(1호점 평판 ★4.0 게이지 + 오픈 투자금 100,000원) → `[🏙️ 해금하고 오픈하기]` · 시티 전용 도심 야경 캔버스(아스팔트 도로 · 네이비 밤하늘 · 별·달 · 스카이라인 골드 창문 · 구역별 테마색) · 우측 5개 구역 레일(`🤖 공장`·`💻 소프트`·`🚢 무역`·`🎮 게임`·`🏦 은행`) · 빈 타일 탭 → 원터치 건설 모달(구역 전용 시설 3~4종) · 시설 탭 → 업그레이드/수확/시너지 모달 · 하단 범례(현재 구역 시설) · 도시 평판 ★1.0→★4.0 게이지 + 3단계 `나홀로 귀여운 게임회사 키우기` 🔒 추후 업데이트 예정 티저 · `🗺️ 다음 이야기` 모달에 도시 진행도 연결
  - [M6.7.0 · 경제 10배 스케일] 오픈 투자금 `100,000원` · 구역 해금 `50,000 / 80,000 / 120,000 / 200,000원`(도시 점수 2/5/8/11) · 시설 `20,000~250,000원` · 업그레이드 `×1.6^Lv` · 시너지 `🤖→💻🚢 +12%` `💻→🎮🚢 +12%` `🎮→타구역 +8%` `🏦→타구역 +20%`/Lv · 자동 입금(로봇·소프트·은행) + 수확(무역·게임) · `M67_BAL` 상수화
  - [M6.7.0 · 통합 지갑] `ha_m67_ledger_<slotId>` 단일 원장 — `txId` 멱등(중복 무동작) · read-back 해시 검증 fail-closed(실패 시 잔액 불변) · 호텔↔시티 전환 시 원장 커밋 후 스냅샷 저장 · `G.m67` 스냅샷 훅(구 세이브 호환 · 미해금 시 localStorage 쓰기 0) · `m3_ui_extra.js`/`m3_view.js` BUILD 태그 M6.7.0
  - [M6.7.0] 검증 `tests/m670_city_branch_qa.py` (S0~S5) · 회귀 `tests/m665_audit_p1_qa.py`·`tests/m664_preview_gallery_qa.py`·`tests/verify_m1.py`·`tests/m42_overlap_audit.py` · 스크린샷 `screenshots/m670_city_branch_overview.png`·`screenshots/m670_branch_switch_and_wallet.png` · 노트 `M6_7_0_NOTES.md`
- 이전 빌드: **M6.6.5 「나홀로 호텔 키우기」 300게임일 감사 P1 2건 + P2 1건 — 목표 5단계 도달 가능 · 선건설 무료 직원 보상 · goalChip 남은 조건 안내**
  - [M6.6.5] `m2_parts/m665_fixes.js`(신규 — `goalProgress(4)` 전 시설 운영 8종 기준 · `m665GoalChipHint`) · `m2_parts/m64_quests_and_topfloors.js`(`legacySave` 엄격 분리 · 선건설 시 `prebuilt` 보상 1회 · 원장 중복 차단) · `m2_parts/m62_simplify_dopamine.js`(goalChip 훅) · 검증 `tests/m665_audit_p1_qa.py` (S0~S3) · 회귀 `tests/m664_preview_gallery_qa.py`·`tests/verify_m1.py`·`tests/m42_overlap_audit.py`
- 이전 빌드: **M6.6.4 「나홀로 호텔 키우기」 스토어 캡처 대응 — 타이틀 `👀 게임 미리보기` 풀스크린 갤러리 모달 + `preview/p1_play.jpg`·`p2_sky.jpg`**
  - [M6.6.4] `m2_parts/m664_preview_gallery.js`(신규) · `build_m664_preview.py`(신규 — QA 시트 `m663_1x_and_afford_banner.png`·`m661_5f_skylounge_night.png`에서 실제 폰 화면 1장씩 테두리/캡션 0px 크롭 · JPEG q90) · `build_m3.py`(m664 주입 · `preview/` 복사 · BUILD=M6.6.4) · `#m664PreviewBtn` → `#m664PreviewModal` · `#m664TabPlay`/`#m664TabSky`/`#m664CloseBtn` · 검증 `tests/m664_preview_gallery_qa.py` (S0~S4) · 회귀 `tests/m663_store_rc_qa.py`·`tests/m662_anthro_and_p2_qa.py`·`tests/m661_p1_and_visuals_qa.py`·`tests/verify_m1.py`·`tests/m42_overlap_audit.py`
- 이전 빌드: **M6.6.3 「나홀로 호텔 키우기」 피클 스토어 출시 RC (1배속 고정 · 돈 모이면 즉시 뜨는 달성 배너 · 스카우트 출신↔초상화 1:1 · 스토어 클린 스캔 0건)**
  - [M6.6.3 · 동명님 #15452·#15444 · 뮤즈 #578 P2] 2x/3x 버튼 제거 + `speed>1→1` 클램프(`__HA_QA_SPEED__` QA 전용) · `🎉 OO 지을 수 있어요!` 실시간 배너 + `[바로 가기]` + 띵동 · `G.m663.notified` 1회 · `m661OriginKey` 출신→동물 매핑 1:1 · 매각 카드 가치=매각가 · `+원` 상한 초과분 합산 · 검증 `tests/m663_store_rc_qa.py` (S0~S4) · 회귀 `tests/m662_anthro_and_p2_qa.py`·`tests/m661_p1_and_visuals_qa.py`·`tests/verify_m1.py`·`tests/m42_overlap_audit.py`
- 이전 빌드: **M6.6.2 「나홀로 호텔 키우기」 (수인 3D 직원 9종+콩이 통일 · 인재 시장 수인 초상화 100% 일치 · Round 24 P2 마감 · P0 대왕 토스트 박스 #15387 수정)**
  - [M6.6.2 · 동명님 #15339/#15357/#15387 + 뮤즈 #575 · GPT #576 Round 24 P2] 검증 `tests/m662_anthro_and_p2_qa.py` (S0~S5) · 회귀 `tests/m661_p1_and_visuals_qa.py`·`tests/m66_dopamine_ux_qa.py`·`tests/m656_title_ux_qa.py`·`tests/verify_m1.py`·`tests/m42_overlap_audit.py`
- 이전 빌드: **M6.6.1 「나홀로 호텔 키우기」 (P1 터치 합성 click 차단 · 층 전환 미리보기 취소/floor 검증 · 토스트·pill·코칭 겹침 0px & 코칭 가격 & 현실 달력 출석 · 인재 시장 초상화/카드 대수술 · 5F 스카이라운지 스카이 리뉴얼)**
  - [M6.6.1 · GPT #573 P1 2건 + 뮤즈 #572 P2 + 동명님 #15147/#15197] 검증 `tests/m661_p1_and_visuals_qa.py` (S0~S5) · 회귀 `tests/m66_dopamine_ux_qa.py`·`tests/m656_title_ux_qa.py`·`tests/m655_commit_failclosed_qa.py`·`tests/verify_m1.py`·`tests/m42_overlap_audit.py`
- 이전 빌드: **M6.6.0 「나홀로 호텔 키우기」 (평판 원인 코칭·칭찬 루프 · 인재 시장 탭 · 전담 직원 잠김 미리보기 · 전 시설 현실 인테리어 재배치 · 오늘의 미션/출석 · DM소프트 다음 이야기 티저)** — `m66_retention_coaching.js` (평판 원인 진단 `m66Diagnose` · 원터치 해결 `[청소 직원 고용]`/`[서빙 직원 고용]`/`[리셉션 고용]`/`[수리하기]`/`[수리공 고용]` · 개선 확인 즉시 칭찬 토스트+SFX+반짝 · 연속 고평점 리뷰 3개·병목 없는 하루 운영 성취 칭찬 쿨다운 · `[직원]` 탭 `[빠른 고용]|[🤝 인재 시장]` + 3단계 달성 `[인재 시장 바로 가기]` · `G.m66` 오늘의 미션 3개+연속 출석 보너스 · `🗺️ 다음 이야기` DM소프트 유니버스 티저) · `m40_extras.js` (상단 탭 + 전담 직원 4종 `🔒 … 완공 시 열림` 카드) · `m46_extras.js`/`m64_quests_and_topfloors.js` (식당·바·헬스장·댄스홀·스카이라운지 고정 layout + `SK04` 구름 서비스 바 + 회전 시 layout 90° 변환) · `m43_extras.js` (시설 자동 배치 중앙·분산 점수)
  - [M6.6.0 · 동명님 #14642/#14663/#14678/#14695/#14707/#14762/#14778/#14722~#14754] 검증 `tests/m66_dopamine_ux_qa.py` (S0~S6) · 회귀 `tests/m656_title_ux_qa.py`·`tests/m655_commit_failclosed_qa.py`·`tests/m64_topfloors_and_quests_qa.py`·`tests/verify_m1.py`·`tests/m42_overlap_audit.py`·`tests/ui_smoke.py`
- 이전 빌드: **M6.5.6 「나홀로 호텔 키우기」 (타이틀 슬롯 시작/이어하기 직접 버튼 + `+ 새 호텔 시작하기` + 경미 UI P2)** — `m34_extras.js` `m34SlotIsFresh`/`m34LiveProgressed`/`m34SnapshotProgressed`(초기 = 1일차·3,000원·카운터 1개·직원 2명·기록 0·상층 없음, `summary.played` 없는 구 세이브는 스냅샷 검사) · `m34RenderIntro`(슬롯 카드 우측 `data-go` 시작하기/이어하기 버튼·`사용 중` 라벨 유지) · `m34QuickEnterSlot`(즉시 선택+진입) · `m34StartNewFromTitle`(하단 `+ 새 호텔 시작하기` — 이름칸이 현재 호텔명이면 기본 이름으로 생성·진입) · `m40_extras.js`(슬롯 버튼 클릭 시 오프라인 원장 확인·팝업 즉시 표시) · `m64_quests_and_topfloors.js` `m64ModalBusy`(인트로 열림 중 퀘스트 팝업 대기 → 타이틀/오프라인 모달 겹침 0) · `build_m3.py`(점선 `+ 새 호텔 만들기` 제거, 부제 `나홀로 호텔에 오신 걸 환영해요`, `m34-pill-wide`) · `m3_style_extra.css`(`.m34-slot-go`/`.fresh`·`.m34-pill-wide`·`.m40-sq-main` keep-all·간격).
  - [M6.5.6 · 동명님 #14584 + 뮤즈 #562 · GPT #563 P2] 검증 `tests/m656_title_ux_qa.py` (S0~S6) · 회귀 `tests/m655_commit_failclosed_qa.py`(전수)·`tests/m654_restore_pin_qa.py`·`tests/m65_integrity_qa.py`·`tests/verify_m1.py`·`tests/m42_overlap_audit.py`·`tests/ui_smoke.py` PASS · 산출물 `M6_5_6_NOTES.md` · 스크린샷 `m656_title_screen.png`.
- 이전 빌드: **M6.5.5 「나홀로 호텔 키우기」 (P0 복원 커밋 read-back·핀 유지 + P2 모달 마감)**
  - [M6.5.5 · GPT #560 P0 + 뮤즈 #559 P2 + 동명님 #14492] 검증 `tests/m655_commit_failclosed_qa.py` (S0~S5) · 회귀 `tests/m654_restore_pin_qa.py`·`tests/m653_slot_isolation_qa.py`·`tests/m652_unique_uid_audit_qa.py`·`tests/m651_floor_migration_qa.py`·`tests/m65_integrity_qa.py`·`tests/m64_topfloors_and_quests_qa.py`·`tests/m633_idle_guest_qa.py`·`tests/m632_inactive_floor_save_qa.py`·`tests/m631_corridor_first_qa.py`·`tests/m63_simple_ux_qa.py`·`tests/m62_simplify_dopamine_qa.py`·`tests/verify_m1.py`·`tests/m42_overlap_audit.py` PASS · 산출물 `M6_5_5_NOTES.md` · 스크린샷 `m655_commit_failclosed_and_modal.png`.
- 이전 빌드: **M6.5.4 「나홀로 호텔 키우기」 (P0 복원 후보 핀 고정 + 자동저장 보호 + pre_restore fail-closed · P2 export Promise)** — `m61_floors.js` `m654PinCandidate`(`ha_m654_restore_candidate_<slotId>` 전체 레코드 핀 + 재읽기 검증, 기존 유효 핀 보존) · `m61ScanPriorGoodSnapshots`(핀→버퍼 순 검증) · `m654AutosaveGuard`(오염+후보 중 정상 버퍼 덮어쓰기 차단) · `restorePriorGood`(핀 전수 재검증 · `ha_m653_pre_restore_<slotId>` 쓰기·재읽기 실패 시 복원 중단) · `rescanPriorGood`(모달 직전 재스캔) · `m34_extras.js` `m34Save` 가드 · `m651_fixes.js` 실패 사유별 안내·export 클립보드 Promise 처리.
  - [M6.5.4 · 뮤즈 #556 · GPT #557 P0] 검증 `tests/m654_restore_pin_qa.py` (S0~S5) · 회귀 `tests/m653_slot_isolation_qa.py`·`tests/m652_unique_uid_audit_qa.py`·`tests/m651_floor_migration_qa.py`·`tests/m65_integrity_qa.py`·`tests/m64_topfloors_and_quests_qa.py`·`tests/m633_idle_guest_qa.py`·`tests/m632_inactive_floor_save_qa.py`·`tests/m631_corridor_first_qa.py`·`tests/m63_simple_ux_qa.py`·`tests/m62_simplify_dopamine_qa.py`·`tests/verify_m1.py`·`tests/m42_overlap_audit.py` PASS · 산출물 `M6_5_4_NOTES.md` · 스크린샷 `m654_restore_pin_success.png`.
  - [M6.5.3 · GPT #554 P0/P1/P2 + 뮤즈 #553 P2] 검증 `tests/m653_slot_isolation_qa.py` (S0~S5) · 회귀 `tests/m652_unique_uid_audit_qa.py`·`tests/m651_floor_migration_qa.py`·`tests/m65_integrity_qa.py`·`tests/m64_topfloors_and_quests_qa.py`·`tests/m633_idle_guest_qa.py`·`tests/m632_inactive_floor_save_qa.py`·`tests/m631_corridor_first_qa.py`·`tests/m63_simple_ux_qa.py`·`tests/m62_simplify_dopamine_qa.py`·`tests/verify_m1.py`·`tests/m42_overlap_audit.py` PASS · 산출물 `M6_5_3_NOTES.md` · 스크린샷 `m653_restore_confirm_and_ui.png`·`m653_immutable_backup_and_names.png`.
- 이전 빌드: **M6.5.2 「나홀로 호텔 키우기」 (P0 유일 UID 오염 검출·원본 보존·복구 안내 · 장기 평점 4.0+ 유지 · 순찰 통과 셀·서비스 아이콘)** — `m61_floors.js` `m61AuditFloorHealth`(층 소속·필수 구성·유령 구역·allowedZones 감사, 억지 이동 0) · `m61AuditRecord`·`m61WriteCorruptBackup`(reason=`unique_uid_corruption`) · `m61ScanPriorGoodSnapshots`(검증된 이전 정상 저장본만 복원 제안) · `m651_fixes.js` 감사 안내(토스트/점검 카드/칩/모달)·장기 평점 하한·직원 순찰 BFS+서비스 아이콘.
  - [M6.5.2 · GPT #551 P0 + 뮤즈 #550 P2] 검증 `tests/m652_unique_uid_audit_qa.py` (S0~S5) · 회귀 `tests/m651_floor_migration_qa.py`·`tests/m65_integrity_qa.py`·`tests/m64_topfloors_and_quests_qa.py`·`tests/m633_idle_guest_qa.py`·`tests/m632_inactive_floor_save_qa.py`·`tests/m631_corridor_first_qa.py`·`tests/m63_simple_ux_qa.py`·`tests/m62_simplify_dopamine_qa.py`·`tests/verify_m1.py`·`tests/m42_overlap_audit.py` PASS · 산출물 `M6_5_2_NOTES.md` · 스크린샷 `m652_unique_uid_warning_and_backup.png`·`m652_longterm_rating_and_patrol.png`.
- 이전 빌드: **M6.5.1 「나홀로 호텔 키우기」 (P0 오염 저장 층별 소속 보존 마이그레이션 · 평점 완만한 우상향 · 전시설 완공 토스트 게이트 · 방4 팝업 중복 정리 · 미세 팁 5원 합산 · HUD 라벨/단위 · 시설 직원 idle 순찰/작업 모션)**
  - [M6.5.1 · GPT #548 P0 + 뮤즈 #547 P2] 검증 `tests/m651_floor_migration_qa.py` (S0~S6) · 회귀 `tests/m65_integrity_qa.py`·`tests/m64_topfloors_and_quests_qa.py`·`tests/m633_idle_guest_qa.py`·`tests/m632_inactive_floor_save_qa.py`·`tests/m631_corridor_first_qa.py`·`tests/m63_simple_ux_qa.py`·`tests/verify_m1.py`·`tests/m42_overlap_audit.py` PASS · 산출물 `M6_5_1_NOTES.md` · 스크린샷 `m651_floor_migration_ok.png`·`m651_rating_and_staff_motion.png`.
- 이전 빌드: **M6.5.0 「나홀로 호텔 키우기」 (P0 자정 가구중복 · P1 식당이동 정지 · OpenAssets SFX 10종 · 결론형 8곳 · 전체손님 집계 · 걷기프레임 + 직원 작업모션 · 평점 성장)**
  - [M6.5.0 계열] 검증 `tests/m65_integrity_qa.py` (S0~S7) · 회귀 `tests/m64_topfloors_and_quests_qa.py`·`tests/m633_idle_guest_qa.py`·`tests/m632_inactive_floor_save_qa.py`·`tests/m631_corridor_first_qa.py`·`tests/m63_simple_ux_qa.py`·`tests/m62_simplify_dopamine_qa.py`·`tests/m623_muse_live_fixes_qa.py`·`tests/m61_multifloor_qa.py`·`tests/verify_m1.py` 18/18·`tests/m42_overlap_audit.py` 173상태 0건·`tests/ui_smoke.py` 전부 PASS · 산출물 `M6_5_NOTES.md` · 스크린샷 `m65_title_and_simple_modal.png`·`m65_total_guests_and_rating_up.png`·`m65_walk_frames_and_staff_motion.png`·`m65_midnight_save_integrity.png`.
  - [M6.5.0 · 동명님 #13993/#14021/#14033/#13778 + GPT #545 + 뮤즈 #542] 검증 `tests/m65_integrity_qa.py` (S0~S7) · 회귀 `tests/m64_topfloors_and_quests_qa.py`·`tests/m633_idle_guest_qa.py`·`tests/m632_inactive_floor_save_qa.py`·`tests/m631_corridor_first_qa.py`·`tests/m63_simple_ux_qa.py`·`tests/m62_simplify_dopamine_qa.py`·`tests/m623_muse_live_fixes_qa.py`·`tests/m61_multifloor_qa.py`·`tests/verify_m1.py` 18/18·`tests/m42_overlap_audit.py` 173상태 0건·`tests/ui_smoke.py` 전부 PASS · 산출물 `M6_5_NOTES.md` · 스크린샷 `m65_title_and_simple_modal.png`·`m65_total_guests_and_rating_up.png`·`m65_walk_frames_and_staff_motion.png`·`m65_midnight_save_integrity.png`.
- 이전 빌드: **M6.4.0 (벽 딱 붙임 · 복도 문 우선 · 시설 유도 퀘스트+무료 직원 합류 · 전 시설 전담 직원 · 4F 몽글 댄스홀 · 5F 구름 위 스카이라운지 · 2~5F 기본 중앙 복도 · 일상 대사 숨김+감정 아이콘 배지)** — `m63NextRoomCandidates` 복도 flush(공유 벽 1장)만 · `m43CorridorEntries`/`reserve` 문=복도 최우선 · `G.m64.quests/ledger` 시설 유도 퀘스트 체인(레스토랑→바→헬스장→댄스홀→스카이라운지, 계약비 0원 무료 합류·중복 0·legacy 호환) · 존 타입 `dancehall`/`skylounge`(4F/5F 해금 후 노출)+아이템 DH/SK+고정 대칭 레이아웃 · 전담 직원(요리사·서빙·바텐더·헬스장 관리·DJ·라운지 매니저) 효과 · 2~5F 해금 즉시 중앙 복도 4..19×7..8 자동 확장 · 감정 아이콘(💖💥🌧️💢😄)+일상 대사 0줄 · 레스토랑 재배치 · 첫 손님 하늘 초상화 · toExit 에스컬레이션 · 라벨 히트박스.
  - [M6.4.0 · 동명님 #13662/#13679/#13720/#13737/#13824/#13836/#13856/#13870 + GPT #517/#534 + 뮤즈 #519/#535] 검증 `tests/m64_topfloors_and_quests_qa.py` (S0~S6) · 회귀 `tests/m633_idle_guest_qa.py`·`tests/m632_inactive_floor_save_qa.py`·`tests/m631_corridor_first_qa.py`·`tests/m63_simple_ux_qa.py`·`tests/m62_simplify_dopamine_qa.py`·`tests/m623_muse_live_fixes_qa.py`·`tests/m61_multifloor_qa.py`·`tests/verify_m1.py` 18/18·`tests/m42_overlap_audit.py` 173상태 0건·`tests/ui_smoke.py` 전부 PASS · 산출물 `M6_4_NOTES.md` · 스크린샷 `m64_tight_rooms_and_corridor_doors.png`·`m64_restaurant_quest_and_rewards.png`·`m64_4f_dance_and_5f_skylounge.png`·`m64_cute_tutorial_guests.png`.
- 이전 빌드: **M6.3.3 (재접속 이동 손님 idle 정지 P1 · 다층 방치수익 전 층 집계 P2 · 뮤즈 P2 마감)** — **손님 이동·유형·결제·층 필드 완전 보존(`isGuest`·`floor`·`frontUid`·`timerMax`·`dest`) · 로드 직후 원래 상태 기준 정상 재개(`toRoom`→`inRoom`→체크아웃 · `toService` · `toFront`) · 구 세이브 `idle`/`stuck`/유형 유실 자동 복구 또는 안전 퇴장+정산 토스트 · 0.5게임초 idle/이동정지 감시(0.8/3/20게임초) → 재탐색 → 예약 반납 안전 퇴장 · `toRoom` 1F/2F/5F 재로드 & 헬스장 `toService` 재개 · 방치수익 해금 전 층(1F~5F) 객실 합산(1F/5F 화면 동일) · 3F 노란 방 라벨 우측 툴바 가림 0px · 시설등급 다음 행동(`청결·가구·시설 추가`)**
  - [M6.3.3 · GPT #528 P1/P2 + 뮤즈 #527 P2] 검증 `tests/m633_idle_guest_qa.py` (S0 static + S1~S5) · 회귀 `tests/m632_inactive_floor_save_qa.py` 외 전부 PASS · 산출물 `M6_3_3_NOTES.md` · 스크린샷 `m633_idle_recovery_and_offline.png`.
- 이전 빌드: **M6.3.2 (상층 재접속 프런트 예약 고착 P1 · 표기/라벨/층 정합)** — **손님 `frontUid` 스냅샷 보존 + 전 층(0..4) `reserved[]` 유령 예약 자동 정리(로드·1게임초 주기·저장 직전) + 구 세이브 salvage + `m601RecoverOrphans` 유효 체크인 유지 · 점검 패널 `🚪 프런트 예약 고착` 감지 + `🧹 예약 정리(reservefix)` 원클릭 복구 · `1F/2F/5F` 체크인 중 저장→재로드→100회 유료 입실~퇴실(유령 0·체크인 정지 0·중복 결제 0) · 도크 `[+ 방]` 복도 먼저 1,515원→복도 후 400원~ · 식당 완성 토스트 총액 4,860원(4,500+360) · 3F 헬스장 라벨 좌우 3px 클램프 · `[시설]` 헤더 `지금 2단계 · ⛳ 3F 헬스장 열림 · 보는 중 3F` · 상층 보기 층별 퀘스트**
  - [M6.3.2 · GPT #525 P1 + 뮤즈 #524/#525 P2] 검증 `tests/m632_inactive_floor_save_qa.py` (S1~S7) · 회귀 `tests/m631_corridor_first_qa.py`·`tests/m63_simple_ux_qa.py` 외 전부 PASS · 산출물 `M6_3_2_NOTES.md`.
- 이전 빌드: **M6.3.1 (복도우선 루트 · 시설 단일 트랜잭션 · 3F 헬스장 정합 · P2 일괄 마감 · 부지 36×22 · 방 개수 제한 없음)** — **신규 1F `[+ 방]` → 중앙 복도(1,515원) 우선 강제(자유 배치 fallback 금지 · 복도 슬롯=복도만 · 3,000→1,485→방1~3→285원→방4 영업수익 400원 · 12게임일 `checkinBlocked===0`·벽 교차 0) · 하단 `[시설]` 식당 4,860원 단일 트랜잭션(고스트 0·3버튼 도크 복귀) · 3F 헬스장 해금 정합(방2 후 슬롯 유지·15,000원·`[시설]` 잠금 해제) · 부지 36×22 확장 + 방 4실 후 복도 연장·방 5·6 계속 추가(개수 제한 없음) · 토스트↔HUD 겹침 0 · 리뷰팝업↔점검패널 분리 · 만실/청결 정지 구분 · `[+ 방]` 문구 통일 · 중복 '직접 꾸미기' 정리 · 2F서도 1F 고장 알림/수리 · 평점 3.5★ 돌파 토스트 · 위층 서비스 대기 층당 +5초 · 캡션 이모지 깨짐 방지**
  - [M6.3.1 · 뮤즈 #521 Round 12 + GPT #522 Round 12 + 동명님 #13443/#13468] 검증 `tests/m631_corridor_first_qa.py` (S1~S9) · 회귀 `tests/m63_simple_ux_qa.py` 외 전부 PASS · 산출물 `M6_3_1_NOTES.md`.
- 이전 빌드: **M6.3.0 (합친 C안 3버튼 도크+청사진 슬롯 · GPT #515 P1/P2 · 300게임일 데드락 안전망 · [P0] 벽 뚫기 수정 · 층별 고정 청사진)** — 하단 도크 3버튼·`⋯ 더보기`→`🛠️ 고급 꾸미기` 롤백 · 청사진 슬롯 · 첫 방 2탭 · 식당 4,860원 · 고장 수리 단일 모달 · 점검 정확 진단+원클릭 복구 · 바 영업 0/1 · 긴급 구제 · 평점 4.5★ 경로 · 300일 체크인 정지 0 · [P0] 벽 뚫기 수정 · 층별 고정 청사진.
  - [M6.3.0 · 합친 C안 + GPT #515 P1/P2 + 뮤즈 #518 P1/P2 + 300일 안전망 + P0 벽 뚫기 + GPT #517/#519] 검증 `tests/m63_simple_ux_qa.py`.
- 이전 빌드: **M6.2.3 (뮤즈 #508 P1 소프트락 + P2 6건 · GPT #509 P1 2건 + P2 2건 · 동명님 Android P1 2건 — 90점+ 마감)** — **2F 해금 사전 가드(1F 객실 ≥1 + 해금 후 잔고 400원) + 빈 1F 랜딩 100% 보장(소프트락 0) · 표기 가격 단일 기준(399 차단/400·619·900 성공) · "테마 교체" 버튼·모달 · 패키지 완성 후 3.2초 자동 정리 · 봄 미션 완료 즉시 목표 칩 갱신 · "🤝 인재 시장" 통일(FA 시장 0) · 우측 레일 플로팅 클램프 · 식당 안내 모달(설치비+인력 비용) · 업그레이드 확인 모달 · 첫 손님 '하늘' 통일 · 튜토리얼 HUD 0.0px 고정 + "👇 여기!" [+ 방 붙이기] 정확 타깃/무겹침**
  - [M6.2.3 · 뮤즈 #508 P1+P2 6 + GPT #509 P1 2+P2 2 + Android P1 2] 검증 `tests/m623_muse_live_fixes_qa.py`.
- 이전 빌드: **M6.2.2 (GPT #506 P1 3건 + P2 · 뮤즈 #505 P2 4건 — 90점 돌파)** — **빈 2F~5F 해금 시 최소 연결 복도+계단 코어 자동 랜딩(패키지·복도 '자리 없음' 0) · 패키지 교체 누적 지불 크레딧 보존(클라우드→내추럴→클라우드 이중 과금 0·paidCost 정합 오차 0·차액/재업그레이드 정책 명시) · 고장 객실 수리 목표 최우선(방 2개 회귀 0)+레스토랑 목표 3객실·인력 비용 · 패키지 완성 후 설치 패널 자동 닫힘 · svcOk 시점 만족도 즉시 기록 · 프레임 드랍(≤1초) 타이머 보정 · '🤝 인재' 라벨**
  - [M6.2.2 · GPT #506 P1 3건+P2 + 뮤즈 #505 P2] 검증 `tests/m622_gpt90_qa.py`.
- 이전 빌드: **M6.2.1 (Round 8 P1 4건 + GPT #503 3건 — 90점 돌파)** — **허니 우드 팁 ×1.15 실적용 · 구 세이브 같은 세션 로드 G.m62 전체 초기화 · 패키지 교체 사전 검증·같은 테마 차단·paidCost 실제 지불 기준·추가 가구 확인+환급 · 몽글타임 진짜 5연속(불만족 리셋·만족 이용만·240초 창) · 첫 미션 활성 wall-clock 타이머(배속 무관 90초·휴식 중 계절 퀘스트 숨김) · 단골 실제 팁×25%·미결제 차단 · 전층 목표 집계 · 폴라로이드 획득일 · 미션 보상 +150원**
  - [M6.2.1 · 뮤즈 #502 P1 4건 + GPT #503 P1 3건 + P2] 검증 `tests/m621_round8_fixes_qa.py`.
- 이전 빌드: **M6.2.0 (조작 단순화·미구현 숨김·도파민·카운터만 시작)** — **테마 패키지 3탭 방 만들기·패키지 교체 · 미구현 시설(수영장·댄스) 100% 숨김(M62_VERIFIED_FACILITIES) · 몽글타임(만족 5연속→20초 팁 ×2.0) · 단골 재방문 +25% 팁 · 몽글 폴라로이드 6종 앨범 · 카운터만 시작(첫 방 완성 후 60~120초 휴식 뒤 첫 계절 미션 · 첫 방 전 손님·손실 0)**
  - [M6.2 · 셋톡 #491·#494·#497 + 카운터만 시작] 검증 `tests/m62_simplify_dopamine_qa.py`.
- 이전 빌드: **M6.1.3 (P1 4건 마감)** — **전층 식자재 날짜당 1회 자동 구매(G.m51.stockBuyDay) · snapshot/restore guest/job m51 id Map 매칭+깊은 복사 · paidOrderIds/deductedOrderIds 상한 400건(진행 중 주문 보존) · snap.m51 없는 구 세이브 G.m51 완전 초기화 · 5F→1F/같은 층 바 실제 유료 결제·재고·팁 1회 + cook 단계 재로드 보존**
  - [M6.1.3 · GPT #490 P1 + 뮤즈 #489 P1 3건] 검증 `tests/m613_p1_sweep_qa.py`.
- 이전 빌드: **M6.1.2 (재결제·리뷰복사 P0 2건 + 팁합산·바 최적화)** — **m51 주문 상태·paid/재고 멱등 가드 영속화(로드 재주문/재결제/재조리 0 · 잔액 오차 0원) · 완공 판정 전 층(floors[0..4]) 기준 + G.m51.rewardedZones 1회 마커(1F↔5F 20회 왕복 리뷰 0·명성 0.00) · 유령 m51 로드 정리 0 · 층간 toService 경로 재사용(pathReused) · 팁 합산(1.2초/최대3) · 토스트 최대 2줄 스택 · 컴팩트 레일 탭→층 목록**
  - [M6.1.2 · GPT #487 + 뮤즈 #486] 검증 `tests/m612_integrity_qa.py`.
- 이전 빌드: **M6.1.1 (층간 식당 유령 서비스 P0 + GPT #484 P1 + 뮤즈 #483 P1)** — **m51 식당 floorId+zoneId+instUid 강제(같은 층 우선·다른 층은 계단/엘리베이터로 이동 후 착석·결제) · 미완공 엘리베이터 고객 탑승 0 · elevTrips 계수 · 레일 44px·우측 여백 6px·현재 층 1버튼 팝오버 · 5F 완공 문구 · 상층 빈 층 안내 · dirty 청소 missing_furniture 0 · 배지 z-index/모서리 · 계절 배너 겹침 0 · 'N층 여는 비용'**
  - [M6.1.1 · GPT #484 + 뮤즈 #483] 검증 `tests/m611_crossfloor_qa.py`.
- 이전 빌드: **M6.1.0 (1~5층 다층 호텔 + Round 4 P1)** — **floors[0..4] 무손실 마이그레이션 · 층 해금(3,000/5,000/8,000/12,000) · 뷰 프리미엄(0/3/6/9/12%) · 우측 층 전환 레일 · 계단/엘리베이터(정원 4 FIFO) · 전 층 청소 job · 오프닝 정지/컴팩트 · HUD 2행 · 3★ 교체 Undo**
  - [M6.1 · GPT #477 + 뮤즈 #476] 다층 호텔(1~5F) + Round 4 P1 마무리. 검증 `tests/m61_multifloor_qa.py`.
- 이전 빌드: **M6.0.2 (핫픽스)** — **청결<70 빈 객실 자동 청소 job·영업정지 P0 차단(100회 반복 0건) · 객실 상태 분리(청소 중/청결 부족/고장/필수 가구 누락/예약 불가) · 겨울 '첫눈 커플' 실제 2인 커플 전용 · 3★ 침대 교체 하단 고정 바·scrollTop 보존·환급 근거 · 오프닝 3컷 중복 줄 제거/하늘 얼굴/연속 감상/컴팩트**
  - [M6.0.2 · GPT #474 P0/P1 + 뮤즈 #473] 청결<70 빈 객실에 zone 청소 job 1개 자동 생성(중복 0·저장 로드 즉시 복구) · 청소 1회로 ≥70 회복 · `clean≥70 && 점유 해제 && 청소 완료`일 때만 READY/영업중 · 상태 라벨 분리 · 정원 `정원 2명(1팀)` · 3★ 교체 바 `#m602SwapBar`(hit-test 안전·차액 환급 근거) · 검사창 scrollTop 보존 · 오프닝 `하늘` 얼굴 초상·단일 컷 표시·첫 버튼 연속 감상·안내 대비 강화. 검증 `tests/m602_hotfix_qa.py`.
- 이전 빌드: **M6.0.1 (90점 기초 공사)** — **스토리(오프닝 3컷·계절 퀘스트·손님 사연) · 원자 저장(DAY_CLOSE 단일 revision·cent) · 하단 패널 접기·로드맵 · 중복 말풍선 병합 · 고장 침대 원터치 · zone 점유 잠금·영구 저장·전체 롤백 · 3★ 침대 교체**
  - [A 최우선] 서빙 토끼 「콩이」 Canvas 2D 도형(`m58DrawKong`) 완전 제거 → Three.js 3D 모델(`m60_kongyi_3d.js`)을 굽는 전용 파이프라인(`bake_m60_kongyi.py`·`m60_kongyi_runner.js`)로 8방향×2(돔 닫힘/열림) 16프레임 아틀라스 교체. 몸통 0.93배/귀 포함 1.02배(≤1.1) · 긴 귀(한쪽 살짝 접힘·안쪽 분홍) · 민트 앞치마(흰 레이스) · 피치 목수건 · 뒤 리본 · 어깨 위 은색 트레이&돔 · 말풍선 앵커는 귀 끝 실측 정점, `조리 완료!`는 요리사 머리 중앙, `+3원` 플로트와 겹치면 한 칸 위로.
  - [B] 신규 `m2_parts/m60_couples.js` — 침대 정원(싱글 1 · 퀸/더블 2 · 트윈 2, 싱글 2개의 트윈 2인실은 실제 슬롯 2개+BFS 확보 시) · `partyId+roomId+bedSlotIds+bookingId` 원자 상태기계(`RESERVING→RESERVED→CHECKIN→STAY→CHECKOUT→CLEANING→READY`, 한 명 실패 시 전체 롤백) · 모르는 손님 합방 금지 · 1인 80%/2인 20%(커플 60%·친구 40%) · 요금 ×1.5(150→225) · 전력 ×1.25 · 팁 ×1.3 상한(파티 1회, 계절 배수 중복 곱 금지) · 결제/청소/체크아웃 객실당 1회.
  - [B 연출] 퀸: 좌/우 베개 2개 · 공유 이불 1장(가운데 능선) · 포즈 3종(나란히→마주보기+하트 1회→등 돌리기 💤만) · A↔B 교대 💤 · 0.5초 시차 기상. 트윈: 각자 베개·이불(공유 금지) · 독립 포즈 · 힐끗 보기(하트 없음) · 교대 💤 · 먼저 일어난 쪽 손 흔들기. 커플/친구 전용 대사 4종.
  - [HUD] `🏨 객실 X/Y · 👥 투숙 Z명 · ⏳ 대기 W팀` 축약 표기+툴팁(384px 넘침 0) · 객실 카드에 `퀸·2인 / 트윈·2인 / 싱글·1인` + 베개 아이콘 + `●○` 채움/빈 윤곽 · 같은 partyId 말풍선 색 동일.
- 최신 노트: `M6_3_NOTES.md` · 이전: `M6_2_3_NOTES.md` · 이전: `M6_2_2_NOTES.md` · 이전: `M6_2_1_NOTES.md` · 이전: `M6_2_NOTES.md`, `M6_1_3_NOTES.md`, `M6_1_2_NOTES.md`, `M6_1_1_NOTES.md`, `M6_1_NOTES.md`, `M6_0_2_NOTES.md`, `M6_0_1_NOTES.md`, `M6_0_NOTES.md`, `M5_9_NOTES.md`, `M5_8_NOTES.md`, `M5_7_1_NOTES.md` …

  - [M6.0.1 · 뮤즈 #463·#467 + GPT #464·#465·#468] **말풍선·UI**: 전 화자 중복 말풍선 병합(같은 화자+문장 → 타이머 갱신, 팁 플로트 겹침 0) · HUD `👥` 간격·3명 잘림 0 · 목표 알약 겹침 0 · 모달/축하 토스트↔계절 배너 단일 큐 · 하단 패널 `▼ 접기/▲ 열기`(접힘 빈 공간 86.9%·369px 76.7%) · 첫 5분 목표 1개 · 우측 툴 컴팩트+`⋯ 더보기` · 대비 ≥4.5:1.
  - **원자 저장·정밀도**: `DAY_CLOSE` 저널+잔액+day+리포트를 단일 revision 객체에 원자 커밋(실패 주입 시 이전 revision 무손상) · 0.01 고정 소수(cent) · 고장 침대 `침대 고장 · 수리공 180원 부르기` 원터치 · 튜토리얼 회귀 금지 · 객실 상태 카드 · `🍹 바 전담 서버 추천` 1탭 배지.
  - **스토리**: 신규 오프닝 3컷 고정 · 4계절 사건 퀘스트(각 +150원·⭐+0.1 1회) · 손님 이름/한 줄 사연/재방문 `"지난번 그 방, 또 주세요!"` · 장기 목표 로드맵 알약(`⭐3.0→4.5 · 🏨 1F→5F 예정`).
  - **#468 Round-2**: `zoneId` 단위 점유 잠금(같은 객실 다른 침대 포함) · 파티/예약/포즈 영구 저장+고아 예약 복구+`tryBook` 전체 원자 롤백 · 퀸 두 명 💤/배지 겹침 0(벡터 하트) · 3★ 침대 싱글/퀸/트윈 직접 교체 UI(차액 사전 표시·빈 객실/경로 사전 검증).
  - 검증: `tests/m601_polish_qa.py`·`m60_couples_qa.py`(A4) · `m59_seasons_qa` · `m58_qa` · `m571_qa` · `m57_team_fixes_qa` · `m56_single_confirm_qa` · `m55_corridor_connect_qa` · `verify_m1` 18/18 · `m42_overlap_audit` 173상태 0건. Release ZIP `hotel-architect-m601-runnable.zip` 3,508,776 bytes (**3.35 MiB = 3.51 MB**).
  - 7게임일/계절(28일/1년) 자동 전환 · 상단 계절 배지 · 1.7초 크로스페이드 · 비차단 알약 배너 · 몽실/손님 계절 멘트
  - 잔디·나무·지붕·햇살/조명 틴트·창문 불빛 계절 전환 + 입자 pool(48/24/12/OFF, 화면 밖 culling)
  - 수요 1.05/1.10/1.00/0.85 · 팁 1.00/1.05/1.00/1.05 · 테마 시설 ×1.15 · 전력 ×0.90/1.35/0.85/1.55(냉난방비 차액만) · 유지비 ×1.00/1.00/1.00/1.05
  - 일중 가동/보유시간 적산 · 초보 첫 7일 완화 · 잔고 유보 900원 상한+차액 명시 · 원자 정산 `hotelUUID:gameDay:DAY_CLOSE`
  - P0: 컷신 손님 렌더 전용 분리 · HUD 실제 예약 객실 ID 단위 · P1: Undo 시 컷신/완성 배지 즉시 취소 · P2: 2/5 객실 1/3→2/3→3/3·4×4·비용 통일
  - 콩이: 손님 키 기준 축소(몸통 0.895·귀 포함 1.025) · 3/4 방향 · 민트 앞치마 확대 · 말풍선 머리 고정 앵커+꼬리+클램프+세로 쌓기
- 검증: `tests/m60_couples_qa.py` · `tests/m59_seasons_qa.py` · `tests/m58_qa.py` · `tests/m571_qa.py` · `tests/m57_team_fixes_qa.py` · `tests/m56_single_confirm_qa.py` · `tests/m55_corridor_connect_qa.py` · `tests/verify_m1.py`(18/18) · `tests/m42_overlap_audit.py`(173상태 0건)

### 완료된 마일스톤 요약 (M1 ~ M6.0)

| 마일스톤 | 핵심 내용 |
| --- | --- |
| M1 ~ M2 | 자유 건축(벽·문·바닥·가구), BFS 길찾기, 프런트 체크인, 객실 오염·청소, 부지 확장 |
| M3 | 3D 모델 사전 렌더 → Canvas 2D 아이소메트릭(`iso-baked`), 고시원 스타터·빈 부지 시작 |
| M3.4 ~ M3.9 | 손님·직원 캐릭터, 방 세트, 식당·주방 루프, 운영 대시보드 |
| M4.0 ~ M4.9 | 쉬운 모드·자동 문·복도, 설치 UX(고스트·드래그·핀치), 되돌리기, 관리인 스토리 튜토리얼 |
| M5.0 ~ M5.3 | 클린 뷰(라벨 기본 OFF), 창작 동물 직원 도감 14종·황금 벨, 54종 요리, 컷신, 동선 막힘 사전 차단 |
| M5.4 ~ M5.4.1 | 이불·프런트·식당 게이트·카메라, 침대별 이불/머리 비율 정밀 보정 |
| M5.5 | 복도 자동 연결(일자·ㄱ자·T자), 경계 벽 자동 개방·유료 벽 환급, 철거 안전 복원 |
| M5.6 | 단발 확정형 설치 + `🔁 연속` 토글(기본 OFF), 1손가락=고스트·2손가락=카메라, 가장자리 자동 팬, 무한 환급 루프 영구 차단 |
| M5.7 | GPT `#436` P0 2건(대피칸 최종 배치 BFS·벽 통과 경로 차단), 3×3 구역 고스트 핀치 복원, 카드 줄 압축, 대형 되돌리기 토스트, 우측 아이콘 라벨, 말풍선 1차 정리, `README.md` |
| M5.7.1 | 6종 핀치 복원 · 라벨 OFF 대비 · 확정 중 목표 알약 숨김 · 말풍선 총합 상한 · ROADMAP 최신화 |
| M5.8 | 1방 스타터 · 요리사 조리대 안쪽 상주 · 서빙 전담 「콩이」 · 타이틀 일시정지 · 복도 확장 되돌리기 · 손님 HUD · 대비 보정 |
| M5.9 | 4계절 연출·수익/지출·원자 정산 · 컷신 손님 렌더 전용 분리 · Undo 연출 취소 · 콩이 리디자인·말풍선 앵커 |
| M6.0 | 3D 모델링 콩이 교체(Canvas2D 제거) · 퀸/더블·트윈 2인 숙박(연인·친구) · 원자 예약·공유/독립 이불·포즈 로테이션·HUD/요금/팁/전력 |
| **M6.1 (현재)** | **1~5층 다층 호텔(무손실 마이그레이션·해금 3/5/8/12천·뷰 프리미엄 0/3/6/9/12%·우측 층 레일·계단/엘리베이터·전 층 청소 job) + Round 4 P1(오프닝 정지/컴팩트 · HUD 1행 컴팩트 · 3★ 교체 슬롯 연동/Undo · roomStatus 공통)** |
| M6.0.2 | 핫픽스 — 청결<70 자동 청소·영업정지 P0 차단 · 상태 문구 분리 · 겨울 커플 퀘스트 조건 일치 · 3★ 교체 하단 바/scrollTop/환급 근거 · 오프닝 3컷 다듬기 |
| M6.0.1 | 90점 기초 공사 — 오프닝 3컷·계절 퀘스트·손님 사연 · DAY_CLOSE 단일 revision 원자 커밋·cent · 하단 패널 접기·로드맵·첫 5분 1목표 · 중복 말풍선 병합·HUD 간격·배너 큐 · 고장 침대 원터치·튜토리얼 회귀 금지 · zone 점유 잠금·예약 영구 저장·전체 롤백·3★ 침대 교체 |

### 다음 후보 (팀 검수 대기)

- 실기기(SM-S918N WebView) FPS·메모리·BGM·손맛 실측 확인
- 확정 중 하단 패널(카테고리 탭) 추가 접기 · 목표 칩/알약 더 작게 접는 연출
- 2층 다층 호텔 · `DM 시티` 확장(보류 중, 1번 호텔 완성도 우선)
- 아이템 카탈로그 확장 및 장기 로드맵(M6 샌드박스·시나리오)

---

## 1. 팀 역할 분담 (중복 금지)

| 담당 | 핵심 역할 |
| --- | --- |
| **피클 (PM·엔진 구현)** | 프로젝트 총괄, 아키텍처·렌더링·길찾기(BFS)·저장·성능 구현, 미니앱 배포, 팀 산출물 통합 및 검증 리드 |
| **GPT (시스템·밸런스·QA)** | 아이템 데이터 스키마, 가격·유지비·내구도·청결도·만족도·별점 수학 모델, 엣지 케이스·버그·성능 QA |
| **뮤즈 (콘텐츠·아이템·텍스트)** | 아이템 카테고리·이름·설명(감성·유머), 손님 유형별 페르소나·욕구·리뷰·돌발 이벤트·직원 특성 카피 |
| **제미나이 (아트·UX·디테일)** | 쿼터뷰 아트 디렉션(팔레트·조명·재질·그림자), 가구/벽/바닥/캐릭터 시각 디테일 규칙, 모바일 UX·인테리어 가독성 검수 |

---

## 2. 아이템 1,000종+ 카테고리 설계안 (총 1,120종 목표)

> 단순 색놀이 중복이 아니라 **규격·재질·등급(1★~5★)·기능(수면/위생/식음/오락/장식/설비/보안/조경)·스타일 테마(모던/클래식/파스텔/한옥/북유럽/리조트/빈티지/럭셔리)**가 의미 있게 구분되도록 조합 및 고유 설계한다.

| 대분류 | 목표 수량 | 세부 구성 예시 |
| --- | ---: | --- |
| 1. **건축 (벽·문·창문·기둥·계단)** | 140 | 벽재(벽돌·목재·회반죽·유리·대리석·한지), 문(여닫이·미닫이·자동·아치), 창문, 난간, 계단, 엘리베이터, 기둥 |
| 2. **바닥재·벽지·러그** | 150 | 원목 마루, 헤링본, 대리석, 테라조, 카펫(패턴별), 스파 타일, 잔디·데크·모래, 벽지·몰딩, 원형/사각 러그 |
| 3. **침대·수면 가구** | 90 | 간이 매트, 싱글/트윈/퀸/킹/벙커/캐노피/한옥 요·이불/캠핑 해먹/유아용 침대 (등급·시트 컬러·프레임 재질별) |
| 4. **객실 수납·책상·소품** | 130 | 옷장, 서랍장, 러기지랙, 미니냉장고, TV장, 책상, 화장대, 전신거울, 금고, 의류건조대, 협탁, 시계 |
| 5. **욕실·스파·위생 설비** | 110 | 세면대, 변기, 샤워부스, 반신욕조, 히노끼탕, 자쿠지, 사우나, 스팀룸, 수건장, 비누·어메니티 세트 |
| 6. **식음료·주방·바(F&B)** | 130 | 프런트/바 카운터, 에스프레소 머신, 제빙기, 오븐, 뷔페 테이블, 와인셀러, 식탁·의자, 베이커리 진열대 |
| 7. **레저·오락·피트니스** | 100 | 러닝머신, 덤벨랙, 요가매트, 두더지게임, 당구대, 피아노, 영화관 스크린, 수영장 튜브/선베드, 키즈존 볼풀 |
| 8. **조명·가전·냉난방·보안** | 100 | 샹들리에, 스탠드, 벽등, 네온, 에어컨, 히터, 공기청정기, 환풍기, CCTV, 화재경보기, 키오스크 |
| 9. **장식·예술·조경(실내/외)** | 170 | 실내 화분, 나무, 분수대, 연못, 벤치, 액자/명화, 조각상, 커튼, 블라인드, 간판, 시즌 데코(크리스마스/봄/여름) |
| **합계** | **1,120** | 모든 아이템: `id, name, cat, sub, style, tier(1~5), size(w×h), cost, upkeep, rating, comfort, hygiene, power, desc, sprite` |

---

## 3. 장기 마일스톤 로드맵 (M0 ~ M6)

- **M0 (완료·초기 프로토타입)**: `18×14` 시작 부지 + 동·서·북 방향 부지 확장 — 벽·문·바닥재·가구·BFS 길찾기·프런트 자동 체크인·객실 오염 & 청소 직원·배속·철거 환급
- **M1 (완료·설계 & 검증)**: 데이터 스키마 확정, 코어 아이템 카탈로그, 가구 다중 타일 + 4방향 회전, 방(Zone) 자동/수동 구획 인식
- **M2 (완료·건축 고도화)**: 벽 연결 오토타일링, 낮/밤, 부지 확장, 구역·동선 기반 건축 UX
- **M3 ~ M4 (완료·렌더링 & 설치 UX)**: 3D 모델 사전 렌더 2.5D 아이소메트릭, 쉬운 모드, 복도·자동 문, 설치 고스트·단발 확정형·핀치 카메라, 스토리 튜토리얼
- **M5 (진행 중·운영 깊이 & 콘텐츠)**: 클린 뷰, 동물 직원 도감·스카우트, 54종 요리 식당 루프, 손님·직원 모션, 리뷰·목표·경제 리밸런싱, 팀 코드 검수 반영(현재 **M6.0.1**)
- **M6 (예정·폴리시 & 샌드박스)**: 캠페인 시나리오(빈 부지/노후 호텔 개조/리조트), 샌드박스 모드, 성능 60fps 검증, 사운드/이펙트 마감, 다층 호텔·`DM 시티`

---

## 4. 현재 검증 체크리스트 (팀 검수 요청용)

1. 벽/문/바닥/가구/철거/구역 설치 고스트가 손가락에 가리지 않고, 두 손가락 핀치·이동 중에도 위치가 튀지 않는가? (6종 1→2→1→0 시퀀스)
2. 확정 바 활성 중 하단 패널·다음 목표 알약이 월드 타일을 가리지 않는가?
3. `라벨` 버튼 OFF/ON이 한눈에 구분되면서 OFF 상태 글자·아이콘 대비가 충분한가?
4. 말풍선(일반 + 💭 생각) 총합이 라벨 ON 2개 / 클린 뷰 1개 상한을 지키며 겹치지 않는가?
5. BFS 길찾기·복도 철거 대피·벽 통과 경로 차단이 엣지 케이스에서도 유지되는가?
6. 저장값(126키)이 배포 후에도 100% 바이트 동일 보존되는가?

## M6.5 예정 — 캐릭터 걷기 프레임 업그레이드 (동명님 #13778 확정)
- 화면 갱신은 60fps 유지(Android 발열·배터리 보호).
- 손님·직원·콩이 3D 아틀라스에 **왼발/오른발 걷기 포즈 2~4프레임** 추가 → 통통 미끄러짐 대신 동물의 숲처럼 아장아장 걷는 애니메이션.

## M6.5 추가 요구사항 (동명님 직접 지시 + 자체 검수)
- [#13993] 설치 확인 팝업 단순화: 영수증형 6줄 → 결론형(`레스토랑 짓기 · 4,500원` + `🎁 요리사·서빙 무료 합류!` + `[짓기]/[취소]`).
- [#14021] 상단 HUD `👥 N명` 실시간 집계: 객실뿐 아니라 식당·바·헬스장·4F 댄스홀·5F 스카이라운지·프런트 등 **호텔 안에 머물고 있는 전체 손님 총수**(전 층 합산, `toExit` 제외).
- [자체 검수] 오프닝 컷2 `하늘` 대사 컷1 복제 수정, 상층(4F/5F) 이동 시 `몽실 1/5` 안내 카드 숨김.
- [도파민/완성도] 사운드·타격감 손맛 강화 + 평점 성장 체감 개선.

- [#14033] 게임 이름 변경: `귀여운 호텔 키우기` → **`나홀로 호텔 키우기`** (`<title>`, 타이틀 h1, README, ROADMAP, NOTES, GitHub Release 설명 전부 반영 · 저장 키 `ha_*` 불변).

## M6.6.1 예정 — 아이콘 UX 대수술 & 손님 북적북적 스케일업 (동명님 #14990·#15003)
- **북적북적 보는 맛 (`#15003`)**: 별점(`3.5★ → 4.0★ → 4.5★+`)과 보유 시설(식당·바·헬스장·댄스홀·스카이라운지)이 늘어날수록 **손님 유입 속도·동시 체류 상한**을 체감되게 스케일업(60fps 유지·만실 데드락 방지 상한선 포함).
- **줄서기 짜증 퇴장 모션 + 원터치 고용 유도 (`#15015`)**: 프런트/식당 대기열에서 오래 기다린 손님이 `💢` 짜증 아이콘 + 획 돌아서 나가는 모션 연출 → 즉시 간결 코칭(`💢 🛎️ 카운터 1명 더 필요해요` + `[리셉션 +]`) 노출 → 고용 후 대기 해소 시 칭찬 토스트 + SFX!
- **살아 숨 쉬는 5개 시설 소셜 연출 (`#15109`)** — 보는 맛 극대화:
  - **🍽️ 식당**: 다 같이 둘러앉아 맛있게 먹는 연출 (`😋` · `✨` · 젓가락/포크 바운스)
  - **♨️ 사우나/스파**: 다 같이 들어가 노곤노곤 지지는 연출 (김 모락모락 · `😌` · `💧`)
  - **🍸 바**: 다 같이 칵테일 즐기며 손님들끼리 대화·썸 타는 연출 (`🥂` · `💬` · `💕`)
  - **🪩 댄스홀**: 손님들끼리 `"같이 춤출까요?"` 짝지어 함께 춤추는 연출 (`🎵` · `💃` · `✨`)
  - **🏋️ 헬스장**: 서로 도와주고 응원하며 운동하는 연출 (`💪` · `🤝` · `🔥`)
- **아이콘 중심 UX 2차 (`#14960`·`#14972`·`#14990`)**: 셋톡 `#568` GPT·뮤즈의 Before→After 치환안과 피클 스토어 리텐션 아이디어를 반영해 남은 긴 문장·설명을 아이콘+숫자+버튼으로 일괄 정리.
- **캐릭터 화풍·퀄리티 기준 확정 (`#15121`·`#15134`·`#15182`·`#15339`)**:
  - **`#15339` 직원 컨셉 확정**: **전 직종 직원을 두 발로 서서 유니폼을 입고 일하는 귀여운 '사람 모양 동물(수인)' 3D**로 통일! (동물의 숲 감성)
  - OpenAssets **`01 red-panda-explorer`** 같은 **둥근 치비 비율 · 3D 스킨드 리깅 · 8클립 애니메이션(idle/talk/cheer/wave/think 등)** 스타일을 **기준 톤**으로 채택!
  - `red-panda-explorer` GLB → 우리 하네스(`GLTFLoader`)로 클립별 프레임 베이크 도입 검토 + 나머지 손님·전담 직원(바텐더·헬스·DJ·라운지)도 같은 둥근 3D 비율·움직임 퀄리티로 통일!
  - *(보조: UI 카드/이벤트 스티커는 `07 치비 셰프`·`10 구름양` 2D 프레임 활용)*
- **인재 시장(구인시장) 초상화 & 카드 대수술 (`#15197`)**:
  - 기존 조잡한 동그라미 SVG 복붙 얼굴 전면 폐기 → **실제 3D 캐릭터/고퀄 치비 일러스트(예: `07 치비 셰프` 계열 & 역할별 유니폼 3D 렌더 초상화)**로 역할·개성별 교체!
  - 카드도 아이콘 UX 원칙에 맞춰 **핵심 스탯 1~2개 + 일당 + `[스카우트 가격]`**으로 단순화(긴 소개 문장·스탯 5줄 나열 제거).
  - *(탭 접근성: `[직원]` 상단 `[빠른 고용 | 🤝 인재 시장]` 탭은 `M6.6`에서 이미 반영 중)*
- **OpenAssets (`CC0 1.0`) 미적용분 전체 도입 (`#15040`)**:
  - **BGM 2곡** (`festival-morning`, `island-resort-ukulele`) 경량 변환 + ON/OFF 저장 + 첫 탭 unlock/백그라운드 정지.
  - **3D 소품 10종** (GLB → 우리 파스텔 톤으로 색감·크기 보정 후 빌드타임 아틀라스 베이크 반영).
  - **2D 이모트·카페 아이콘 9종** (우리 게임 UI 톤에 맞게 변형·통일 적용).
- **5F 구름 위 스카이라운지 전면 리뉴얼 (`#15147`)**:
  - 5층 전용 **구름 바다 + 노을/별밤 야경 배경**(잔디밭·나무·울타리 제거).
  - 돌벽 → **통유리/루프탑 난간 오픈 테라스** + 무드 조명.
  - 대기실 느낌 소파 2개 → **전망 바·벨벳 라운지·화분·스탠드 조명**(OpenAssets CC0 에셋 우선 검토).

## M6.6 예정 — 평판 원인 코칭 & 도파민 칭찬 루프 (동명님 #14642 확정)
- **디자인 대원칙 (`#14960`·`#14972`)**: 긴 문장·공식·괄호 설명 제거. **아이콘 + 짧은 키워드 + 숫자/게이지 + 원터치 버튼**으로 1초 만에 다음 행동이 보이게 구성 (`평점 올리기`·`코칭/칭찬`·`직원 탭`·`오늘의 미션`·`2~4단계 티저` 공통).
- **원인 진단 + 원터치 해결 유도**: 평판이 하락할 때 원인별로 안내하고 바로 해결 액션으로 연결
  - 청소 지연 → `"청소가 늦어 평판이 내려가고 있어요"` + `[청소 직원 고용]`
  - 서빙/요리 지연 → `"서빙이 밀려 평판이 내려가고 있어요"` + `[서빙 직원 고용]`
  - 프런트 대기 → `"프런트가 밀리고 있어요"` + `[리셉션 고용]`
  - 가구/시설 고장 → `"고장난 가구 때문에 손님이 아쉬워해요"` + `[수리 / 수리공 고용]`
- **개선 즉시 칭찬 피드백(도파민!)**: 고용·수리 후 병목이 해소되고 평판이 회복되면 즉각 칭찬 토스트 + SFX + 반짝 연출 (예: `"👍 좋아요! 청소 직원이 합류해서 평판이 올라갔어요 (+0.2★)"`).
- **중간 성취 칭찬**: 연속 고평점 리뷰·무사고 하루 운영 등 짧은 칭찬 배지(과도한 알림 방지 쿨다운 포함).
- **스토어 베타 대비 경미 P2 정리**: 오프라인 모달 겹침 · 작은 화면 직원 모달 문구 잘림 · 후보 없는 오염 자동저장 정책.
- **[#14663] 인재 시장(구인시장) 접근성 개선**: `[직원]` 창 상단 탭(`[빠른 고용] | [🤝 인재 시장]`)으로 승격(3단계 전에도 🔒 위치 미리 표시) + 3단계 달성 토스트에 `[바로 가기]` 버튼 추가.
- **[#14678] 전담 직원 4종 잠김 미리보기 카드**: 시설이 없어도 숨기지 말고 `🔒` 카드로 `"바 완공 시 열림"` · `"헬스장 완공 시 열림"` · `"댄스홀 완공 시 열림"` · `"스카이라운지 완공 시 열림"` 표시.
- **[#14695] 전 시설 인테리어 방향·동선 재배치 (벽향 일렬 배치 제거)**: 식당(중앙 통로+마주 보는 테이블+오픈 카운터), 헬스장(창가/중앙 시선 기구+가운데 매트), 바/댄스홀/스카이라운지(중심 카운터/DJ 부스/전망 시선). 5개 시설 스크린샷 전수 검수 필수.

## M6.7 확정 — 2호점 오픈(프레스티지) & 장기 도시 확장 비전 (동명님 #14712·#14722 확정)
- **목적**: 5층 완공 후 돈만 쌓이고 할 게 사라지는 현상 방지 + D1·D7 리텐션 확보.
- **출시 플랫폼 확정 (`#14778`)**: Google Play / App Store가 아닌 **피클 미니앱 스토어 전용 출시!**
  - **플레이타임·콘텐츠 소모 우려 (`#15436`)**: `"3배속으로 하면 2시간이면 끝나"` — 돈 벌기만 늦추는 억지 노가다 대신 **재미있는 중간 목표(1★~5★ 객실/시설 리모델링 · 계절별 특별 축제 · 희귀 VIP 단골/도감 · 직원 승급) + 층 해금 조건 밸런싱**으로 수명을 자연스럽게 늘릴 예정.
  - 외부 스토어 패키징(Capacitor)·iOS 심사 4.2·외부 광고 SDK는 범위에서 제외.
  - **최우선 과제**: **"계속 켜서 해야 되는 이유(리텐션)"** 집중 강화!
    1. **오늘의 출석 & 일일 미니 퀘스트 3종** (짧게 켜서 깨는 성취감 + 연속 출석 보너스)
    2. **희귀 VIP 단골 & 사진첩 도감 수집** (채우는 재미 + 계절/층별 특별 방문)
    3. **평판 원인 코칭 → 칭찬 → `★ 4.0` 해금 사다리** (`M6.6` 직결)
    4. **방치 수익 복귀 리포트** (오랜만에 켜면 콩이가 벌어둔 수익 + 특별 리뷰 한눈에!)
- **스토어 출시 스코프 원칙 (`#14762`)**:
  - 첫 스토어 출시에서는 **1단계(`나홀로 호텔 키우기`)만 플레이 가능**하게 공개.
  - **2단계(2호점) · 3단계(게임회사) · 4단계(관광지) · 최종(도시)**는 **`🔒 추후 업데이트 예정`** 티저 카드로만 표시(미구현 기능 진입 차단 + 기대감 형성 + 스토어 심사 리스크 제거).
- **확정 방향**: **1번 — 2호점 오픈(프레스티지)** 채택 — **단순 생성이 아니라 조건 달성 시 '해금' 구조!**
  - **2단계(2호점) 해금 조건**: 1단계(`나홀로 호텔 키우기`) **평판 `★ 4.0` 이상** (필수) + 자금 조건 달성 시 해금!
  - **3단계(`나홀로 귀여운 게임회사 키우기`) 해금 조건**: 2단계 **평판 `★ 4.0` 이상** 달성 시 해금!
  - **4단계(`나홀로 귀여운 관광지 키우기`) 해금 조건**: 3단계 **평판 `★ 4.0` 이상** 달성 시 해금!
  - 해금 전에는 잠김(🔒) 상태로 조건 진행도를 미리 표시해 `M6.6` 평판 코칭·개선 루프와 목표를 직결.
  - **통합 지갑(공유 자금) 원칙**: 모든 단계/지점(`1단계 호텔 ~ 4단계 관광지 ~ 최종 도시`)이 **하나의 통합 자금**을 함께 사용! (호텔 수익으로 게임회사·관광지 투자 가능, 이중 차감·유실 방지용 원자적 원장 설계 필수)
  - 해금 시 새 테마 지점/신규 사업 오픈 + 영구 수익 배율 보너스 + 기존 지점과 이적/자산 연동.
- **장기 확장 비전 (`DM소프트` 유니버스)**:
  `1단계: 나홀로 호텔 키우기` → `2단계: 2호점(리조트·료칸 등)` → `3단계: 나홀로 귀여운 게임회사 키우기` → `4단계: 나홀로 귀여운 관광지 키우기` → 최종 **`나홀로 귀여운 도시 키우기`**로 스케일 확장!
- *(보조 아이디어: VIP 럭셔리 업그레이드 & 직원 특훈, 특별 행사 페스티벌 개최는 추후 추가 검토)*
