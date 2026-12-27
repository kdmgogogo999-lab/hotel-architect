# M4.9 — 몽실 지배인 스토리 튜토리얼 (여성 타깃 · 아기자기 에피소드) (2026-12-27)

빌드: `BUILD=M4.9` · 미니앱 `e087ab6f-3c6d-45a4-9a25-108b85a9c105` · 소스 `mini-apps/hotel-tycoon/index.html`
(1,033,078 bytes · md5 `b0d04d07c0ff981606796676d3bded2f`)

배포: `mini-app update e087ab6f-3c6d-45a4-9a25-108b85a9c105 --file mini-apps/hotel-tycoon/index.html --seen p4IerbzxtRaSaJRCLhanBBWFZVbIp-kPDkkOvVQomI3E`
→ `ok: updated` · 폴더 파일 8개 동봉 유지(`hotel_lobby_bgm_loop.mp3`, `m3_atlas_0~5.webp`, `m3_atlas_shadow.webp`) · 새 `seen` `p4IerbzxtRaSaJRCLhanBBdKzQr68k0AFjQz7ax933Zc`
배포 확인: `mini-app pull` md5 `b0d04d07c0ff981606796676d3bded2f` = 로컬 index.html 일치

## 저장값 보존 (최우선)

- 배포 직전 백업: `backup/m4_9_state_before_raw.txt` (raw md5 `e3fb75ac12da37f769fe2f648f5e9b87`) · `backup/m4_9_state_before_full.txt` (md5 `edf0dc01f66c19572bafb3e360086491`, sha256 `3b37d5bfb794031882fc93329c090e0b8a88f0ed8838898219ef2332302f6f6d`) · 해시 기록 `backup/m4_9_state_hashes.txt`
- 배포 후: `backup/m4_9_state_after_raw.txt` (raw md5 `1a33b4ef7fe4f958f437f6a79533cfba`) · `backup/m4_9_state_after_full.txt` (md5 before와 동일)
- **배포 시점 저장값 69키(54키 → 사용자가 더 진행해 69키) 100% 바이트 동일 보존** — 정렬 JSON md5 `20ea517d4d4ce8b67110191694b305ed` before=after (435,631자, 0바이트 변경, diff keys 0)
- 실제 사용자 저장값(69키)을 브라우저 localStorage에 주입해 M4.9 부팅·이어하기 확인 — `3d-iso`, 진단 오류 0, **기존 저장 호텔 이어하기에서 오프닝 자동 팝업 0**, 경기·구역·일차 그대로 복원

---

## 1) 몽실 지배인 오프닝 스토리 카드 (`m2_parts/m49_extras.js`)

- **새 호텔 시작 시 최초 1회**: 인트로 더블탭(`m46QuickStart`)·`#m34StartBtn` 시작하기·인트로 `＋ 새 호텔 만들기` → 시작하기 모두 정상 진입 후 카드 표시.
  - `newGoshiwonGame` 래핑으로 "새 호텔 시작"을 감지(`m49PendingNew`) → 인트로가 닫히고 게임에 진입한 뒤 표시.
  - **기존 저장 호텔 불러오기(이어하기·새로고침·옛 저장 m49 없음)는 자동 팝업 0** — `newGoshiwonGame` 이 호출되지 않으므로 pending 이 서지 않는다.
  - 표시 여부/결과는 호텔 스냅샷 `G.m49 = { opened, openedAt, openedCount, lastResult, skippedOpen }` 에 저장(호텔 슬롯별).
- **디자인**: 파스텔 크림 `#FFF8F0` · 로즈피치 `#F4B8A8` · 세이지 `#CFE4D6` · 골드 리본(`🎀 몽실 지배인의 첫 인사`) · 모서리 20px · 반짝이(✦)/꽃잎 CSS 애니메이션. 384×824·384×369 모두 화면 안·겹침 0.
- **몽실 초상화**: `m49PortraitSvg(mood)` 인라인 SVG(2.2등신 치비 호텔 지배인 — 세이지 유니폼·골드 리본·금색 머리띠·볼터치), **표정 3종** `welcome`(환영)·`surprise`(깜짝)·`celebrate`(축하), `data-mood` 속성. 외부 에셋 0.
- **대사 3줄 순차 재생** (뮤즈 #363 대본 그대로):
  1. `안녕하세요, 여기 몽실 지배인이에요, 사장님!` (환영)
  2. `지금부터 이 작은 고시원은 사장님의 호텔이에요.` (깜짝)
  3. `포근하고 반짝이는 최고의 호텔로 만들어 볼까요?` (축하)
  - 카드 탭 → 다음 줄 / 타이핑 중 탭 → 그 줄 즉시 완료(벽시계 기준 16ms/글자, 부하로 타이머가 늦어도 ~0.4초 내 완성).
  - 하단 버튼 **`✨ 좋아요, 시작해요!`** / **`건너뛰기`** (둘 다 min-height 46px, 384×369에선 38px) → 닫힘 후 가이드 1/5 시작(건너뛰기는 오프닝만 건너뛰고 튜토리얼은 그대로).

## 2) 1/5 ~ 5/5 에피소드 스토리 튜토리얼 연동

기존 M4.6 설명충 관리인 UI(`#m46Bubble`·`#m46Ring`·`#m46Here` `👇 여기!`·접기/건너뛰기·실제 클릭 E2E 흐름)를 그대로 두고 말풍선만 파스텔 톤으로 입혔다.
`m46_extras.js`에 M4.9 훅 7곳(블로킹 오버레이·장애물·`decorateModel`·`applyBubble`·`afterApply`·`placeBubble`·`guideState` 확장)만 추가.

| 단계 | 시작 전 몽실 대사(2줄, 대본 그대로) | 표정 | 완료 순간 반응 1줄 + 몽실 축하 1줄 |
|---|---|---|---|
| 1/5 첫 손님 체크인 | 첫 단골손님이 오늘 밤 방을 꼭 예약하고 싶대요! / 객실 세트부터 차근차근 지어 손님을 맞이해요. | 환영 | 🛏️ 손님 "와, 침대가 구름처럼 포근하고 예뻐 보여요!" + "첫 객실 완성! 사장님의 다정한 손길이 빛나네요." |
| 2/5 객실 세트 | 손님이 조금 더 예쁘고 포근한 방을 원하신대요. / 파스텔 소품으로 방 분위기를 살짝 바꿔 볼까요? | 깜짝 | 📸 손님 "사진 찍고 싶을 만큼 아기자기하고 예뻐요!" + "업그레이드 성공! 방이 한층 더 사랑스러워졌어요." |
| 3/5 복도 확장 | 예약이 늘어나 로비가 북적북적해지고 있어요. / 복도를 넓혀 손님들이 편하게 오가게 해 주세요. | 환영 | 🧳 직원 "이제 짐을 들고 지나가기 훨씬 편해졌어요!" + "복도 확장 완료! 호텔다운 여유와 품격이 생겼어요." |
| 4/5 레스토랑 | 조식 냄새를 맡은 손님들이 배고파하고 있어요. / 레스토랑을 지어 달콤한 디저트도 준비해 볼까요? | 깜짝 | 🥐 요리사 "갓 구운 빵 냄새가 복도까지 솔솔 나요!" + "레스토랑 완성! 맛있고 달콤한 행복이 가득해요." |
| 5/5 1층 완성 | 첫날밤, 호텔 창마다 따뜻한 불빛이 반짝이고 있어요. / 사장님 덕분에 작은 고시원이 멋진 호텔이 됐어요. | 축하 | 피날레 카드(아래) |

- **말풍선**: `몽실 지배인` + 몽실 미니 초상화(표정 변화) + `1/5`~`5/5` 필 + 에피소드 2줄 + 액션 팁 1줄(`💡`/`👉`, 예: "[2x]를 누르면 손님이 더 빨리 와요!", "[＋ 방 붙이기]를 누르면 객실 3×3이 한 번에 지어져요.") + `접기`/`건너뛰기`.
- **단계 완료 순간**: 단계 전환을 감지해 상단 미니 말풍선 스트립(`#m49Reaction` — 손님/직원/요리사 반응 1줄 + 몽실 축하 1줄, 4.8초 자동 숨김)을 표시. 말풍선 자동 배치는 이 스트립을 장애물로 피한다.
- **5/5 피날레 축하 카드**: `mode='celebrate'`에서 `#m46Bubble`에 `.m49-finale` — 골드 테두리·크림/로즈/세이지 그라데이션·반짝이(`✦ ✧ ✦`)·콘페티 CSS 14조각(`#m49Confetti`)·몽실 축하 초상화·`🎉 1층 완성!` ·
  손님 반응 `"오늘 밤은 꿈속처럼 포근하게 잘 것 같아요!"` + 몽실 축하 `"1층 완성 축하해요! 최고의 시작이에요, 사장님."` + `🎉 확인` 버튼(기존 `#m46ActBtn` 그대로). 피날레에서는 링·`👇 여기!`·접기/건너뛰기를 숨겨 카드처럼 보이게 하고, 카드는 화면 중앙(도크·상단바 비겹침)에 배치.
- **운영 탭 `🌸 스토리 튜토리얼 다시 보기`**(`ops:m49replay` 카드, 기존 `ops:m46replay` 유지): 오프닝 카드를 다시 보여주고 → 시작하면 진행 중이면 튜토리얼 재개, 완료 호텔이면 `다시보기 1/5~5/5` 리플레이(각 단계 대본 첫 줄, 46자 이내 — M4.7 카피 다이어트 유지).

## 3) 검증 — `tests/m49_story_qa.py` (신규, ALL PASS)

| 항목 | 결과 |
|---|---|
| A 정적 | `BUILD=M4.9` 인라인 · `__HA_M49__` · `ops:m49replay` · M4.9 CSS · 외부 에셋 참조 0(인라인 SVG만) |
| B 오프닝 (384×824) | 인트로 더블탭 → 새 호텔 → 카드 표시 · 3줄 대본 일치 · 즉시 완료(타이핑 중 탭) · 실제 탭으로 2→3줄 · 3줄 완료 후 탭해도 유지 · 표정 3종 SVG · 카드 내부/화면 밖 겹침 0 · 두 버튼 hit · `✨ 좋아요, 시작해요!` 실제 클릭 → 닫힘·`opened` 저장 → 1/5 말풍선(대본 2줄+팁+환영 표정) · 스크린샷 `m49_opening_mongsil.png`·`m49_step_episode.png` |
| C 1/5~5/5 실제 클릭 E2E | 클릭 10회(`2x→3x→방 붙이기→여기에 짓기→복도 확장→새 시설→레스토랑→여기에 짓기→업그레이드→🎉 확인`) · 단계별 대본·표정(welcome/surprise/welcome/surprise/celebrate)·팁 검증 · 완료 순간 반응 4건 DOM 표시·기하 검증(상단바/도크/사이드툴/말풍선/👇여기! 비겹침) · 피날레 카드(클래스·콘페티 14·텍스트·버튼 hit·화면 안·도크/상단바 비겹침) → 확인 → `tutDone`·`celebrated`·가이드 숨김 · 스크린샷 `m49_finale_card.png` |
| D 다시 보기 | 운영 탭 카드 실제 클릭 → 오프닝(replay) 표시 → 3줄 → 시작 → `다시보기 1/5~5/5`(대본 첫 줄) → `✔ 완료` → 가이드 숨김 · 동기 즉시 완료 검증 |
| E 건너뛰기 | 오프닝 `건너뛰기` 실제 클릭 → 닫힘 · `lastResult=skip` · 가이드 1/5 시작(튜토리얼 유지) |
| F 기존 저장 비노출 | 새로고침→더블탭 이어하기: 오프닝 0 · 옛 저장(`G.m49` 없음) 시뮬레이션: 오프닝 0 · 인트로 `＋ 새 호텔 만들기`→`시작하기`: 오프닝 다시 표시 · 스냅샷에 `m49` 포함 |
| G 384×369 미니 | 오프닝 카드(336×257, 화면 안·겹침 0·버튼 hit) · 1/5 말풍선/👇여기!/링/도크 겹침 0 · 반응 스트립 비겹침 · 피날레 카드(320×133) 화면 안·도크/상단바 비겹침·확인 hit·콘페티 · 스크린샷 `m49_mini_reaction_384x369.png`·`m49_finale_384x369.png` |
| 오류 | 전 컨텍스트 콘솔/페이지 오류 0 · 보고서 `data/m49_qa_report.json` |

## 4) 회귀 테스트 (최종 빌드에서 전부 PASS)

| 테스트 | 결과 | 비고 |
|---|---|---|
| `verify_m1.py` | **18/18** | esprima 문법 + QuickJS 헤드리스 |
| `ui_smoke.py` | PASS | 예외 0 |
| `m37_stress.py` | ALL PASS | pairOverlaps 0 · obstacleHits 0 |
| `m42_overlap_audit.py` | PASS | states **173** · issues **0** · errors 0 |
| `m46_room_sets_qa.py` | ALL PASS | 384×824·384×369 E2E · 1층 완성 |
| `m47_qa.py` | ALL PASS | 68s+ · hero 12/12 · E1 1,000회 0 mismatch · E2 2,592원 |
| `m48_qa.py` | ALL PASS | 캐노피·단골 인사·저장/복구 실측 |
| `m49_story_qa.py` (신규) | ALL PASS | 위 3절 |

### 기존 테스트 수정 사유 (M4.9 오프닝/대본 반영 — 커버리지 그대로)

- `m46_room_sets_qa.py`: 새 호텔 시작 직후 `dismiss_opening()`(M4.9 오프닝 시작) 추가 · A3 첫 말풍선 문구 단언을 M4.9 대본(`첫 단골손님`/`객실 세트`)으로 변경 · 이어하기의 인트로 캐시 단언을 `4321 <= cash < 4400` 범위로 완화(3배속 수입 1원 변동 대비) · C/D의 `↩ 되돌리기` 토스트 검증을 고정 대기 → 폴링으로 바꿔 헤드리스 부하 시 5초 만료 플레이크 제거 · C/D 시작 시 ⏸(일시정지) 후 검증.
- `m47_qa.py`: `start_new_hotel()`에 오프닝 시작 닫기 추가 · E2 `createSlot` 뒤 `suppressPending()`.
- `m48_qa.py`: `start_new_hotel()` 오프닝 닫기 · `createSlot`(인사 B/C·호텔 B/C·오프라인 D) 뒤 `suppressPending()` · 버전 단언 M4.9.
- `m42_overlap_audit.py`: `FRESH_ENTER`·높이 스윕 진입·`TUT_SKIP_RESET` 뒤 `suppressPending()`(테스트가 API로 새 호텔을 만들 때 오프닝이 감사 화면을 덮지 않도록).
- `m37_stress.py`: `enter_play()`와 슬롯 섹션 `createSlot` 뒤 `suppressPending()`.

## 5) 변경 파일

- 신규: `m2_parts/m49_extras.js`, `tests/m49_story_qa.py`, `screenshots/m49_opening_mongsil.png`, `screenshots/m49_step_episode.png`, `screenshots/m49_finale_card.png`, `screenshots/m49_mini_reaction_384x369.png`, `screenshots/m49_finale_384x369.png`, `data/m49_qa_report.json`, `M4_9_NOTES.md`, `backup/m4_9_state_*` (before/after raw/full, hashes)
- 수정: `build_m3.py`(m49 주입 · `ops:m49replay` 카드 · 버전 M4.9), `m2_parts/m3_style_extra.css`(M4.9 CSS 블록 — 파스텔 말풍선 · 피날레 카드 · 반응 스트립 · 오프닝 카드), `m2_parts/m46_extras.js`(가이드 DOM id·팁 슬롯 + M4.9 훅 7곳 + guideState에 tip/mood/finale), `m2_parts/m3_ui_extra.js`·`m2_parts/m3_view.js`·`m2_parts/m48_extras.js`(버전 문자열 M4.9), `tests/m46_room_sets_qa.py`·`tests/m47_qa.py`·`tests/m48_qa.py`·`tests/m42_overlap_audit.py`·`tests/m37_stress.py`(위 사유)
- 재생성: `mini-apps/hotel-tycoon/index.html` 만 (아틀라스/WebP/BGM/3D 모델/`m3_meta.json`/`bake_out` 무수정)

## 6) 남은 한계 / 미확인

- **실기기 미확인**: WebGL-off 헤드리스 Chromium 384×824·384×369 에서만 검증. 안드로이드 WebView 실기기에서 오프닝 카드 타이핑 속도·파스텔 대비·피날레 콘페티의 체감은 사용자 확인 필요.
- 오프닝 카드 대사는 탭/클릭 진행이 기본이며 자동 넘김은 없다(요구사항 "탭 시 다음/즉시 완료"). 타이핑은 벽시계 16ms/글자 기준이라 느린 기기에서도 ~0.4초에 완성된다.
- `m49Poll`은 rAF 루프에서 `m49PendingNew` 플래그만 확인하므로 유휴 비용은 거의 0. 새 호텔 시작 감지는 `newGoshiwonGame` 래핑 기반이라, `__HA.newGoshiwonGame` 을 직접 부르는 외부 스크립트도 이제 래핑본을 부른다(테스트들은 `suppressPending()`으로 정리).
- `ops:m49replay` 리플레이는 각 단계 대본 **첫 줄**만 보여준다(M4.7 카피 다이어트 46자 제한 유지). 2줄 전체는 실제 1~5단계 진행 말풍선에서 보여준다.
- P2 잔여 항목(엔드게임, 2층·창문, 접근성, 백업 코드, 국제화, 스토어 심사 등)은 그대로 남음.
