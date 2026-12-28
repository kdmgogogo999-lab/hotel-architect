# 몽글몽글 호텔 아키텍트 — M5.7.1 팀 재검증 보완 패치 노트 (GPT #440 P1 · 뮤즈 #438 P1/P2)

> 빌드: `hotel-architect-project/build_m3.py` → `mini-apps/hotel-tycoon/index.html` (BUILD=M5.7.1 · data-build-end="M5.7.1")
> 미니앱 id: `e087ab6f-3c6d-45a4-9a25-108b85a9c105`
> 검증: `hotel-architect-project/tests/m571_qa.py` → **ALL PASS** · `data/m571_report.json`
> 스크린샷: `screenshots/m571_compact_and_label.png` · `screenshots/m571_bubbles_and_label.png`
> 근거: `data/m57_team_reviews.md` (뮤즈 `#438` · GPT `#440`)

공개 저장소의 `M5.7`(`454a654`)을 셋톡 팀이 직접 코드·스크린샷으로 재검증한 결과,
기존 P0 2건·P1 1건은 통과했고 아래 보완 항목이 나와 이번 M5.7.1 패치에 모두 반영했다.

## 1) 무엇을 바꿨나

| # | 검수 항목 | 구현 |
|---|-----------|------|
| ① | **[GPT #440 P1] 모든 설치 종류 핀치 복원** (`m2_parts/m56_extras.js`) | M5.7의 핀치 전 스냅샷/복원이 `zone` 전용이어서, 벽·문·바닥·가구·철거 5종은 고스트 `(8,8)` → 첫 터치 `(4,4)` → 둘째 손가락 `(6,6)` 핀치 시 `(4,4)`에 남던 버그. 첫 `pointerdown` 전에 **세션 상태 전체**(`kind`, `x`, `y`, `anchor`, `rect`, 가구 회전 `m43ItemOverride`, `moved`)를 `m56PrePinchGhost`에 스냅샷하고, 2번째 손가락 감지 시 **6종 모두**(벽·문·바닥·가구·철거·구역) 위치·크기·회전·anchor를 정확히 복원한다. 1→2→1→0 시퀀스에서 1개 해제 후엔 드래그가 고스트를 다시 옮기지 않고(핀치 종료), 마지막 해제 후에도 복원 위치가 유지된다. |
| ② | **[뮤즈 #438 P1] `라벨` 버튼 OFF 대비 개선** (`m2_parts/m3_style_extra.css`) | OFF 상태의 `opacity: 0.62` · `grayscale(0.4)`를 제거하고 불투명 크림 칩(`#fffdf8→#f1e6d2`) + 짙은 갈색 아이콘/라벨(`#3a2a1c`, 대비 **11.22:1**)로 변경. ON은 더 진한 골드 칩(`#ffe494→#ffc247`) + 짙은 글자(대비 **7.91:1**) + 우상단 빨간 점(`::before`)으로 ON/OFF 구분을 유지·강화했다. |
| ③ | **[뮤즈 #438 P1] 확정 중 하단 공간 정리 — 목표 알약 자동 숨김** (`m56_extras.js` · `m3_style_extra.css`) | 확정 바(`.dock.m56-on` / `.dock.m43-preset-on`) 활성 중 `#viewport.m571-confirm-on #guidePill { display: none }`으로 `다음 목표` 알약을 자동 숨김해 월드 타일을 가리지 않게 했다(확정·취소로 해제 시 원래 위치·크기 그대로 원복). `m571ConfirmChrome()`이 세션 생성·프리셋·해제 경로에서 함께 동기화된다. |
| ④ | **[뮤즈 #438 P2] 말풍선 총합 상한** (`m2_parts/m3_view.js`) | 일반 말풍선(손님·직원) + `💭` 생각 말풍선을 **총합 기준**으로 제한: 라벨 ON 최대 **2개**, 클린 뷰 최대 **1개**. 일반 말풍선이 슬롯을 먼저 쓰고 남은 슬롯만큼만 생각 말풍선을 그린다(`m571BubbleTotalCap` / `m571ThoughtCap`). `__HA_DEBUG__()`에 `bubbleTotalCap · bubbleTotal · m50.bubbleTotalCap` 노출. |
| ⑤ | **[뮤즈 #438 P2] `ROADMAP.md` 최신화** | `BUILD=M5.7.1` 현재 상태, 완료 마일스톤 요약(M1~M5.7.1), 다음 후보, 검증 체크리스트로 갱신(`M0 (현재)` 낡은 표기 제거). `README.md`도 M5.7.1 빌드·조작법(핀치 복원·말풍선 총합·목표 알약)·`tests/m571_qa.py`로 갱신. |
| ⑥ | **버전 라벨 `BUILD=M5.7.1`** | `build_m3.py`(진단 배지·BUILD=·data-build-end·진단 모달) · `m3_ui_extra.js` · `m3_view.js` · `m46/m48/m49/m51/m53/m54/m55/m56_extras.js` 갱신. 회귀 테스트(`m55`·`m56`·`m57`)의 빌드 라벨 기대값만 M5.7.1로 갱신. |

### 함께 바뀐 것
- `m56_extras.js`: `state().prePinch`가 `{kind, x, y, anchor, rect, itemOverride}` 포함 · `state().confirmChrome` 추가 · `last().pinchRestore`에 `kind`와 비구역은 `{x, y, itemOverride}` after 기록(구역 after는 기존 rect 형식 유지 — 기존 m57 검증 호환).
- 기존 저장 형식·경제(가격·환급률·아틀라스·BGM·튜토리얼)·저장 스키마 변경 0.

## 2) 변경 파일
- 수정 `m2_parts/m56_extras.js` — 6종 핀치 스냅샷/복원 · 확정 중 목표 알약 숨김 동기화 · 버전
- 수정 `m2_parts/m3_view.js` — 말풍선 총합 상한 · debug 노출 · 버전
- 수정 `m2_parts/m3_style_extra.css` — 라벨 버튼 OFF/ON 대비 · `#viewport.m571-confirm-on #guidePill` 숨김
- 수정 `build_m3.py` · `m2_parts/m3_ui_extra.js` · `m46/m48/m49/m51/m53/m54/m55_extras.js` — 버전 라벨 M5.7.1
- 수정 `README.md` · `ROADMAP.md`
- 신규 `tests/m571_qa.py` · `data/m571_report.json` · `M5_7_1_NOTES.md` · `screenshots/m571_compact_and_label.png` · `screenshots/m571_bubbles_and_label.png`
- 갱신 `tests/m55_corridor_connect_qa.py` · `tests/m56_single_confirm_qa.py` · `tests/m57_team_fixes_qa.py`(빌드 라벨만) · `data/m55_corridor_connect_report.json` · `data/m56_single_confirm_report.json` · `data/m57_team_fixes_report.json` · `data/m42_overlap_report.json` · 회귀 스크린샷(`m42_*` · `m55_*` · `m56_*` · `m57_*`)
- 갱신 `data/m57_team_reviews.md` — 뮤즈 `#438`·GPT `#440` 재검증 기록

## 3) 검증 결과
- **`tests/m571_qa.py` → ALL PASS** (WebGL 차단 헤드리스 Chromium 384×824 · `data/m571_report.json`)
  - A 정적: `BUILD=M5.7.1` · `data-build-end="M5.7.1"` · diag build · 6종 핀치 스냅샷/복원 코드 · 라벨 대비 CSS · `#viewport.m571-confirm-on #guidePill` · `m571ConfirmChrome` · `m571BubbleTotalCap/m571ThoughtCap` · ROADMAP/README 최신화 · README 정결 · 외부 URL 0
  - B **6종 핀치 1→2→1→0** (벽·문·바닥·가구·철거·구역): 각 도구에서 고스트 `(8,8)`(구역 3×3 `(8,8)~(10,10)`) 준비 → 첫 터치 `(4,4)` 이동 확인 → 2번째 손가락에서 `(8,8)`(구역 rect/anchor) 정확 복원 · `pinchRestore.kind` 기록 → 핀치 확대 ppu 30→50.66 → 손가락 1개 해제(pinching false) → 마지막 해제 후에도 `(8,8)` 유지 · 세션 active · `pinchRestores=1`, `pinches=1` · 가구는 `↻ 회전 2` override까지 복원
  - C **라벨 버튼 대비 · 목표 알약**: OFF `opacity:1`·`filter:none`·대비 **11.22:1**·빨간 점 없음 / ON 대비 **7.91:1**·빨간 점(`rgb(224,86,60)`) 표시 / OFF↔ON 배경 구분 유지 · 벽 도구 확정 바 활성 중(`dock.m56-on`, `viewport.m571-confirm-on`) `#guidePill display:none` → `#m43BarX` 취소 후 `display:flex`·원래 top 586/높이 36 그대로 원복
  - D **말풍선 총합 상한**: 라벨 ON에서 말풍선 4개+💭1개 → 일반 2개·💭0개 총합 2 · 일반 1개+💭2개 → 일반 1 + 💭 1 = 총합 2(겹침 0) · 클린 뷰 → 총합 1 · 최소 글자 12px
- **회귀**: `tests/m57_team_fixes_qa.py` ALL PASS · `tests/m56_single_confirm_qa.py` ALL PASS · `tests/m55_corridor_connect_qa.py` ALL PASS · `tests/verify_m1.py` **18/18** · `tests/m42_overlap_audit.py` **173 states, 0 issues, 0 errors**

## 4) 스크린샷 육안 검수 (`read_file` 직접 확인)
- `screenshots/m571_compact_and_label.png` — 벽 고스트 + 확정 바 활성: 하단 카드 줄 27px 압축, `다음 목표` 알약이 사라져 월드 타일이 넓게 보임. 우측 8개 라벨 배지 중 `라벨` 버튼이 불투명 크림 칩 + 짙은 글자로 또렷(OFF).
- `screenshots/m571_bubbles_and_label.png` — 라벨 ON(골드 `라벨` 버튼 + 빨간 점): `방이 정말 포근해요!`(손님 말풍선 1) + `💭 다음엔 욕조도 있으면…`(생각 말풍선 1) = 총합 2개, 서로 겹침 없음. 상단 구역 라벨(중앙 복도·로비 1·고시원 2★·프런트)과 하단 `다음 목표` 알약도 정상 표시.

## 5) 배포 · 저장값 보존
- 배포 전 `mini-app state get` 백업: `backup/m571_state_predeploy_fulldump.json` (**126키** · 정규화 JSON 1,046,701자 · md5 `679cb77b03b64ae53f885e8cdd34a088`) + `values`·`perkey`·`meta`
- `mini-app update e087ab6f-3c6d-45a4-9a25-108b85a9c105 --file mini-apps/hotel-tycoon/index.html --seen p4IerbzxtRaSaJRCLhanBBU6DzFC38U-gkaUNBKmdu7A` → **"Its 126 saved values are kept"** · 새 page seen `p4IerbzxtRaSaJRCLhanBBQDqc_Jmz06Sl5dVoAFrCSU`
- `mini-app pull` md5 `064f1ffc68f1fc497452885e6f98de5f` = 로컬 빌드 index.html md5 (1,605,405 bytes)
- 배포 직후 `state get`: 126키 · **126/126키 바이트 동일**(정규화 JSON md5 `679cb77b03b64ae53f885e8cdd34a088`, diff 0키·소실 0·추가 0) · `backup/m571_state_after_*`·`backup/m571_state_compare.json`

## 6) GitHub · Release
- `origin main` 커밋: **`75627bd6bff1cda099d17437c6e32907346c5193`** (M5.7.1 기능·검증·문서) → 이 노트 해시 기록 커밋(HEAD)
- GitHub Release: **`v5.7.1`** — `hotel-architect-m571-runnable.zip` (3,405,728 bytes · sha256 `07d129435350825b4aea098f74a035f204d3352665369429cd80923e6ab27534` · 실행용 `index.html` 1,605,405B + 아틀라스 `m3_atlas_{0..5,shadow}.webp` 7장 + `hotel_lobby_bgm_loop.mp3`). 개인정보·저장값·`backup/`·`data/*user_saved_values*.json` 미포함(정적 grep 검사: 이메일·전화·경로·seen 0건).
- Release URL: https://github.com/kdmgogogo999-lab/hotel-architect/releases/tag/v5.7.1

## 7) 알려진 한계
- 실기기(SM-S918N WebView) 손맛·FPS 확인은 못 했고 헤드리스 384×824 + 합성 터치 포인터 이벤트로 검증했다.
- 구역 도구는 첫 터치가 앵커를 옮기므로 핀치 복원 후 앵커가 핀치 전 값으로 돌아간다(1×1로 줄었던 고스트가 3×3 등 원래 크기로 복원). 핀치 종료 후 남은 손가락을 떼기 전까지는 고스트가 다시 옮겨지지 않는다(기존 M5.6 규칙).
- 목표 알약 숨김은 확정 바가 떠 있는 동안만이며 확정/취소 직후 원복된다(되돌리기 토스트는 기존처럼 알약 위에 배치).
- 말풍선 총합 상한으로 손님·직원 말풍선이 이미 2개(라벨 ON) 또는 1개(클린 뷰)면 `💭` 생각 말풍선은 그 프레임에 그려지지 않는다.
