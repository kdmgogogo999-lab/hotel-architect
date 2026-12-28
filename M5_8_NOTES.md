# 몽글몽글 호텔 아키텍트 — M5.8 노트 (1방 스타터 · 요리사 조리대 안쪽 · 서빙 「콩이」 · GPT UI 버그 3건)

> 빌드: `hotel-architect-project/build_m3.py` → `mini-apps/hotel-tycoon/index.html` (BUILD=M5.8 · data-build-end="M5.8")
> 미니앱 id: `e087ab6f-3c6d-45a4-9a25-108b85a9c105`
> 검증: `hotel-architect-project/tests/m58_qa.py` → **ALL PASS** · `data/m58_report.json`
> 스크린샷: `screenshots/m58_starter_one_room.png` · `screenshots/m58_chef_inside_and_kongi.png`
> 근거 문서: `M5_8_STARTER_CHEF_SERVER_PLAN.md` · `data/m58_team_specs.md` (뮤즈 `#442`·`#444`, GPT `#445`)

## 1) 무엇을 바꿨나

| # | 항목 | 구현 |
|---|------|------|
| A1 | **[P1] 타이틀 화면 표시 중 sim pause** | 메인 루프(`build_m3.py` 패치)에서 `__HA_M58__.simPaused()`(타이틀/시작 화면 열림)이면 시간 진행·손님 스폰 정지. `시작`/`이어하기`(m34EnterGame)로만 재개, 오프라인 정산은 기존처럼 별도 1회 |
| A2 | **[P1] 쉬운 모드 복도 확장 단일 txn + 5초 ↩ 되돌리기** | `m40EasyExpandCorridor`(및 `m40EasyAddRoom`)를 `__HA_M44__.batch({kind:'corridorExt'})`로 감쌈 · `m44`에 기존 구역 기하 변경(`zonesChanged`) 되돌리기 추가 · 토스트 `↩ 되돌리기` 5초 · 잔액 오차 0원 |
| A3 | **[P2] 손님 HUD 표기 명확화** | `guestPill` = `🧳 입실/운영객실 ⏳대기` (대기 0이면 `🧳 1/1`) · 384px 상단바 예산에 맞춰 컴팩트, 전체 문구는 `title`·`data-m58` |
| B4 | **신규 호텔 1방 스타터** | `newGoshiwonGame`(신규 UUID 전용): 유효 객실 **딱 1개** + 로비/복도 + 접수·청소 직원 2명 · 기존 저장 슬롯·타일·벽/문은 그대로(빈 방 터만 남김, 기존 슬롯 무변경) · 튜토리얼 2/5(객실 세트 2채 400원씩) → 3/5 복도 확장(490) 흐름 그대로 진행 가능(잔액 부족 없음) |
| B5 | **요리사(`chef`) 조리대 안쪽 상주 + z-sort** | 새 직군 `chef`(흰 조리복·조리모 스프라이트) · 조리대(RES03/RES04) 4방향 회전 변환으로 **안쪽 작업 셀**(또는 벽 밀착 가상 슬롯 `-f*0.50`)과 **바깥 픽업 셀**(`+f`, BFS 도달 검증) 계산 · 요리사는 안쪽 상주·조리만(배달 X) · 깊이 `벽(17,2) → 요리사 → 조리대 상판` |
| B6 | **서빙 전담 「콩이」(server) 분리** | `server` = 크림 토끼 콩이(Canvas 2D: 긴 귀 한쪽 접힘·피치 귀/볼터치·민트 앞치마·피치 목수건·허리 리본·은색 트레이+돔, 픽업 시 김·서빙 순간 돔 열림) · `orderId` 상태기계 `ORDERED→COOKING→READY→CLAIMED→SERVED→PAID / CANCELLED` · 요리사는 READY까지만(픽업대 핸드오프) · 콩이만 주문 접수→픽업→서빙 · 원자적 claim/해제·취소/해고/철거/저장복원 재배정 · `orderId` 결제 1회·원재료 1회 · 서버 없으면 경고 배지+주문 유예(대기시간 동결·취소 없음) → 1탭 「콩이 부르기」 · 레스토랑 세트 설치(튜토리얼) 시 콩이+요리사 기본 합류 · 대사 5줄 고정 묶음(같은 줄 연속 출력 방지) |
| C7 | **대비 보정** | 카드 가격 금색 `#8a5a0a` · 목표 알약 `건너뛰기(.gp-x)` `#6b4e2c` · 상단 알약 가로 여백 미세 축소 |
| C8 | **버전·문서** | `BUILD=M5.8` 전 파일 · `ROADMAP.md` · `README.md` · 이 노트 |

### 구형 저장 호환 (기존 호텔)
- M5.8 이전 저장(`m58mig` 없음)에만 1회: 기존 `server` 직원 → `chef` 승계(이름·스탯 유지), 레스토랑이 있는데 서버가 없으면 「콩이」 1명 무상 합류. 새 호텔(`newGoshiwonGame`/`newEmptyGame`)은 `m58mig=1`로 생성되어 재실행 없음. 저장 스냅샷에 `m58mig` 1필드 추가(기존 값 불변).
- 요리사가 없는 호텔(신규·수동 식당 설치 등)은 `server`가 조리 폴백 + 상단 「🧑‍🍳 요리사 고용」 1탭 배지.

## 2) 변경 파일
- 신규 `m2_parts/m58_extras.js` — 타이틀 pause · HUD · 1탭 고용 배지 · 복도 확장 undo 래퍼 · 콩이 Canvas 2D · 구형 저장 승계 · `__HA_M58__/__HA_M58_DRAW__`
- 수정 `build_m3.py`(버전·1방 스타터·루프 pause 훅·m58 주입) · `m2_parts/m51_extras.js`(M5.8 상태기계·조리대 계획·요리사 틱·claim·대사·jobApproach) · `m2_parts/m3_view.js`(요리사 프레임·콩이 드로잉 훅·안쪽 슬롯 깊이·HUD/게이지) · `m2_parts/m44_extras.js`(`zonesChanged`·undo 메시지) · `m2_parts/m34_extras.js`(직군 라벨/스탯) · `m2_parts/m46_extras.js`(콩이+요리사 기본 합류) · `m2_parts/m3_style_extra.css`(대비·고용 배지) · 버전 `m3_ui_extra.js`·`m48`·`m49`·`m53`·`m54`·`m55`·`m56`
- 문서 `README.md` · `ROADMAP.md` · `M5_8_NOTES.md`
- 테스트 신규 `tests/m58_qa.py` · 라벨 갱신 `tests/m571_qa.py`·`tests/m57_team_fixes_qa.py`·`tests/m56_single_confirm_qa.py`·`tests/m55_corridor_connect_qa.py`(빌드 라벨 + m55 E `roomZoneInside` 렉트를 1방 스타터의 고시원 1 안으로)

## 3) 검증 결과
- **`tests/m58_qa.py` → ALL PASS**
  - A 정적 · B 타이틀 3.6초 경과 t=0·손님 0 → 시작 후 재개(+손님 등장) · C 신규 UUID 유효 객실 1·접수/청소·기존 슬롯 내용 무변경·HUD `🧳 1/1 ⏳1` · D 복도 확장 490원 → 5초 ↩ 되돌리기 잔액 오차 0원(타일·구역 원복) → 2차 확장은 5초 후 소멸 · E 조리대 4방향 회전(셀/벽 밀착 가상 슬롯) 픽업 방향·겹침 0 · F 요리사 안쪽 상주 + 콩이 완주(`states == ORDERED,COOKING,READY,CLAIMED,SERVED,PAID`, payments 1, stockDeduct 1, claim 분리, 대사 5줄·연속 중복 0, 깊이 `wall<chef<counter`, chef vis = 슬롯, 콩이 드로잉) · G 서버 없음 유예(8초 동결·취소 0) → 1탭 고용 → 재개
- **회귀**: `tests/m571_qa.py` ALL PASS · `tests/m57_team_fixes_qa.py` ALL PASS · `tests/m56_single_confirm_qa.py` ALL PASS · `tests/m55_corridor_connect_qa.py` ALL PASS · `tests/verify_m1.py` **18/18** · `tests/m42_overlap_audit.py` **173 states, 0 issues, 0 errors**

## 4) 스크린샷 육안 검수
- `screenshots/m58_starter_one_room.png` — 신규 호텔: 침대 있는 객실 1칸 + 빈 방 터(벽·문만) + 복도 + 로비(프런트), 접수·청소 2명, HUD `🧳 1/1 ⏳1`
- `screenshots/m58_chef_inside_and_kongi.png` — 조리대 뒤 요리사(모자·얼굴 위로 보임) + 은색 트레이·돔 든 콩이 배달(`🐰 뜨끈할 때 배달 중이에요~`) + 깊이 정렬 정상

## 5) 배포 · 저장값 보존
- 배포 전 `mini-app state get` 백업: `backup/m58_state_predeploy_fulldump.json` (**126키** · 정규화 JSON 1,046,768자 · md5 `c608b560ed80e1f36d23acbea06b8f6e` · seen `v4IerbzxtRaSaJRCLhanBBQEAAAAAAAALlQ`)
- `mini-app update e087ab6f-3c6d-45a4-9a25-108b85a9c105 --file mini-apps/hotel-tycoon/index.html --seen p4IerbzxtRaSaJRCLhanBBQDqc_Jmz06Sl5dVoAFrCSU` → **"Updated the page … and 8 files … Its 126 saved values are kept"** · 새 page seen `p4IerbzxtRaSaJRCLhanBBVqgZPRlF01GpLFJopXmfbk`
- `mini-app pull` md5 `523443a79b76201967aedbc2cbf151c2` = 로컬 빌드 index.html md5 (1,669,921 bytes)
- 배포 직후 `state get`: 126키 · **126/126키 바이트 동일**(정규화 JSON md5 `c608b560ed80e1f36d23acbea06b8f6e`, diff 0키·소실 0·추가 0) · `backup/m58_state_after_fulldump.json` · `backup/m58_state_compare.json`

## 6) GitHub · Release
- `origin main` 커밋: **`7301dfe2bc9132ac3c733a7f60a95b13b72a2570`** (M5.8 기능·검증·문서)
- GitHub Release: **`v5.8.0`** (Latest) — `hotel-architect-m580-runnable.zip` (3,424,434 bytes · sha256 `d123eb02ea54423914a72a25179ea8263876ea09eae869ebd36649649ed1acdb` · 실행용 `index.html` 1,669,921B + 아틀라스 `m3_atlas_{0..5,shadow}.webp` 7장 + `hotel_lobby_bgm_loop.mp3`). 개인정보·저장값·`backup/`·`data/*user_saved_values*.json` 미포함(정적 grep 0건) · 다운로드 HTTP 200 · digest sha256 일치
- Release URL: https://github.com/kdmgogogo999-lab/hotel-architect/releases/tag/v5.8.0

## 6) 알려진 한계
- 요리사 안쪽 상주는 M5.4 프런트 데스크와 같은 원리(가상 슬롯)라 벽 밀착 주방에서는 첫 배정 시 슬롯으로 시각 snapping(논리 이동 없음). 오픈 주방(뒤 칸 보행 가능)은 실제로 걸어가 상주한다.
- RES04(화구)는 옆 테이블에 막혀 자체 픽업 셀이 없어 주문 조리는 RES03(주방카운터) 우선.
- 실기기(SM-S918N WebView) 손맛·FPS는 헤드리스 384×824로 대체 검증.
