# 몽글몽글 호텔 아키텍트 — M5.3 작업 노트

> 빌드: `hotel-architect-project/build_m3.py` → `mini-apps/hotel-tycoon/index.html` (BUILD=M5.3)
> 미니앱 id: `e087ab6f-3c6d-45a4-9a25-108b85a9c105`
> 검증: `hotel-architect-project/tests/m53_qa.py` → PASS (63.2s) · `data/m53_qa_report.json`
> 설계 원문: `M5_3_PREVENT_PATH_BLOCK_PLAN.md` + `data/m53_team_specs.md` (뮤즈 #384·#392, GPT #385·#394)

## 1) 무엇을 바꿨나 (M5.3 4종)

| # | 요청 | 구현 |
|---|------|------|
| ① | 배치 전 동선 막힘 사전 차단 (GPT #385 + 뮤즈 #384) | `m2_parts/m53_extras.js` 신규. 배치/이동/회전/벽·문/원탭 스탬프(프리셋) **적용 전에** 임시 맵 복사본(`m53Ctx(change)`: wall/door 배열 + 점유 셋 + 인스턴스·구역을 바꾼 뒤)으로 BFS 도달성 검사. 3대 차단: ① 문 앞(문의 접근 셀 2칸 미달 — 새 문/기존 문 모두) ② 복도·구역 연결(구역 `ok` 악화 또는 도달 자유칸 0, 방 내부 고립 포함) ③ 핵심 가구 사용점(침대·프런트·식탁·주방·바·스파·헬스코어의 접근 셀 0 — 기존 가구 포함). 우선순위 door → path → use. **기존 막힘이 있던 구버전 호텔은 악화(문 접근 1→0, 구역 악화)만 차단, 무관·복구 배치는 허용.** |
| ①-UX | 빨간 고스트 + 🚫 + 짧은 라벨 + 토스트 1회 | 가구 미리보기(`m43UpdateItemGhost`)와 3D 고스트(m3_view)에 `🚫 문 앞 막힘` / `🚫 길 끊김` / `🚫 사용할 길 없음` 라벨. 클릭 거부 시 토스트 `"문 앞이 막혀 손님이 못 들어와요. 한 칸만 비워주세요!"` / `"여기 놓으면 길이 끊겨요. 복도는 살짝 열어둘게요!"` / `"이 가구를 쓰러 갈 길이 없어져요. 앞쪽 한 칸만 비워주세요!"`. 거부 시 **돈 0원 차감 · 저장 0회 · 원본 불변**. |
| ② | 객실 등급(★)별 가구 설치 제한 (동명님 16:18 제보) | `m53RoomGrade(z)` = 구역 등급(침대·면적·편의 최소값). 객실 내 가구는 **현재 등급 이하**만 신규 배치/업그레이드 허용(1★→1★ … 5★→1~5★). 기존 저장값에 이미 놓인 고등급 가구는 **강제 철거 없이 유지**. 가구 시트·인기 스트립 카드에 `🔒` + `객실 N★부터`, 시트 상단 안내(`#m53SheetHint`), 탭 시 `"🔒 객실 {N}★부터 놓을 수 있어요! 방을 먼저 업그레이드해 주세요"` + `⬆️ 방 업그레이드` 바로가기(시트 안 버튼 / 지도에서는 겹침 없는 자리 자동 배치 버튼). 바로가기는 그 방의 가장 낮은 침대를 다음 등급으로 업그레이드. **공용 구역은 기존 규칙 유지.** |
| ③ | 우측 사이드 툴바에 `땅 확장` 버튼 (동명님 16:20) | `.side-tools`에 `#m53ExpandBtn`(🗺️, title/aria `땅 확장`) 추가(점검 토글 앞). 탭 → 기존 부지 확장 시트(`openExpandModal`) 즉시 오픈(비용·+6칸·방향 선택). `384×824` & `384×369` 겹침 0(미니에서는 m42 컴팩트 사이즈 24px). |
| ④ | 첫 손님 컷신 → 욕구 말풍선 → 몽실 → 설치 → 실제 이용 튜토리얼 (뮤즈 #392 + GPT #394) | 단일 상태기계 `enter(1.5s) → desire(1.6s) → mongsil → install → watch(3s) → use(1.8s) → done`. ① 손님 입장 연출(용량 0KB, 실시간 카메라 이동 — 입구에서 프런트로) ② 욕구 말풍선(뮤즈 대본 그대로) ③ 몽실 카드 `✅ 바로 설치` / `🖐️ 직접 해볼래요` ④ 완료 감지 후 3초 감상 → **손님이 실제로 침대에 누워 `💤 쿨쿨…` 또는 레스토랑에서 `😋 냠냠` 하는 1컷** → 완료. 5단계 대본 `M53_SCRIPTS`(welcome/upgrade/corridor/restaurant/done) 줄바꿈 없이 원문 그대로. |

### GPT #394 3줄 안전 규칙
- **단일 상태기계**: `m53Cut.on/state/stepKey`. 중첩 시작 불가(`cutStart` 중복 호출 false), 본 컷신 없이 다음 컷신 시작 X. 스킵(`건너뛰기 ›`)은 연출(enter/desire/watch/use)만 끝내고 확인 단계(mongsil)·설치(install)는 건너뛰지 않는다.
- **컷신 시간 실제 초 고정**: `performance.now()` 기준 ms(enter 1500 / desire 1600 / watch 3000 / use 1800). 게임 배속(3x)과 무관 — 3x에서도 enter 1.4~2.0초 실측.
- **임시 손님 고정 ID · 원자적 거래**: `c53_<슬롯>_m53_<단계번호>` 하나만 유지(중복 0, 재시작·재접속 시 같은 ID 재사용). 임시 손님은 시뮬레이션 제외(`__HA_M34_H__.guestTick` → 'skip') — 컷신만 재생하면 체크인·지급 0회. 완료 시 정상 손님 `g_<seq>` 1회 전환(예약 ID 치환, 중복 지급 0). 연타는 1회만 처리(400ms 락 + 상태 가드).

## 2) 손대지 않은 것
- 아틀라스(`m3_atlas_*.webp`)·BGM(`hotel_lobby_bgm_loop.mp3`) 변경 없음 (M5.3 청크 외부 에셋 참조 0).
- 기존 저장값 108키 바이트 동일 (배포 전후 `mini-app state get` 값 JSON md5 동일, 아래 5절).
- 기존 M5.2 기능·경제·세트 가격 변경 없음. 버전 라벨만 M5.3으로 갱신.

## 3) 변경 파일
- `m2_parts/m53_extras.js` (신규, ~1,500줄) — 검증기(`m53Eval/m53Ctx/m53DoorStats/m53ZoneStats/m53AccessCount`) · 래퍼(`tryPlaceItem`, `paintTile`(wall), `m43PresetQuote`, `m43ApplyPreset`, `m43UpdateItemGhost`, `m34UpgradeInst`, `m52MoveValid`, `m52ItemRotate`, `m33RenderSheet`, `renderStrip`, `handleToolClick`, `saveState` 카운트) · 등급 잠금(`m53RoomGrade`, `m53GradeToast`, `m53RunRoomUpgrade`, `#m53GradeLock`, `#m53SheetHint`) · 땅 확장 버튼(`#m53ExpandBtn`) · 컷신(`M53_SCRIPTS`, `M53_CUT_DUR`, `m53Cut*`, `#m53Cut`) · `window.__HA_M53__` API
- `m2_parts/m3_view.js` — 구 고스트 경로에도 `ghostCheck` 라벨(🟥 + 🚫 pill) · debug build M5.3
- `m2_parts/m3_style_extra.css` — `.m53-*` 스타일(라벨/컷신 카드/등급 잠금/확장 버튼 여백, 미니 미디어쿼리, 컷신 중 하단·상단 위젯 숨김 `#viewport.m53-cut-on`, `body.m53-cut-hide-guide`)
- `build_m3.py` — m53 주입, BUILD/배지/진단 문자열 M5.3
- 버전 라벨: m3_ui_extra / m3_view / m46 / m48 / m49 / m51 'M5.3' (m52 모듈 export는 'M5.2' 유지 — m52_qa 호환)
- `tests/m53_qa.py` (신규), `data/m53_qa_report.json`, `screenshots/m53_path_block_ghost.png` · `m53_room_grade_lock.png` · `m53_expand_button_and_cutscene.png`

## 4) 검증 결과
- **m53_qa.py PASS (63.2s)** — 확인 8/8
  - A 정적: BUILD=M5.3 · `__HA_M53__` · 라벨/토스트 문구 원문 · 뮤즈 #392 대본 5줄 · 외부 에셋 0
  - B1~B3(384×824): 정상 배치 1회 차감(90원)·같은 칸 중복 탭 차감 0 · **문 앞 막힘**(복도쪽/방 안쪽 모두, 빨간 고스트 `🚫 문 앞 막힘`, 토스트 원문, 차감 0·저장 0·tx 0·인스턴스 불변) · **길 끊김**(가구·벽 모두, `🚫 길 끊김`) · **사용할 길 없음**(침대 접근칸 3칸 봉쇄 → 사용점 0, 새 핵심 가구 0접근) · 해제 후 같은 칸 재허용 · **구버전 호텔 호환**(이미 막힌 문 cnt 1: 무관 배치 허용, 악화(1→0)만 차단, 복구/이동 배치 허용, 철거 후 복도 valid 복귀)
  - B4 회전: restaurant 프리셋 6×3 ↔ 3×6 토글 quote ok · 짓기 valid · 4,500원 1회 차감 · 지은 rect가 선택한 방향과 일치
  - B5 등급 제한: 1★ 방 시트 안내·`🔒` 카드 48개 · 3★ 침대 탭 → 안내 문구 + `⬆️ 방 업그레이드` · 배치 차단(차감 0·저장 0·고스트 `🔒 객실 3★부터`) · 1★ 가구 허용 · 공용 구역 3★ 가구 기존 규칙 허용 · 기존 고등급 가구 보존(valid 유지) · 업그레이드 바로가기 1★→2★(800원, valid) 후 2★ 가구 허용·3★ 여전히 잠금
  - B6 땅 확장: 버튼 표시(384×824, 34px) · 탭 → `🗺️ 부지 확장` 시트(+6칸 = 500원, 동/서/북)
  - C 미니 384×369: 버튼 24px 표시 · center hit-test true · 겹침 0 · 사이드 버튼 전부 뷰포트 내 · 가로 넘침 0 · 확장 시트 열림
  - D 컷신 E2E: 자동 시작(welcome/1, `c53_<slot>_m53_1`) · 3x 배속에서도 enter 실측 1.4~2.0초(실시간 고정) · desire 말풍선 `푹 쉴 방이 필요해요… 🛏` + 배지 `손님의 바람` · 스킵 → mongsil(확인 단계 유지, 확인 단계에선 스킵 버튼 숨김) · `🖐️ 직접 해볼래요` 연타 5+1회 → taps 1회·install·가이드 접힘·지급 0·체크인 0 · 체크인 완료 → watch 3.2초 실측 → use `💤 쿨쿨…`(sleep) → done(seen[1] 기록, 임시손님 정상 `g_` 1회 전환, c53 0) · 같은 단계 재재생 안 함 · corridor 단계 `✅ 바로 설치` 연타 6회 → 1회만 처리·복도 13→18칸·비용 490원 1회 차감 · 스킵으로 연출만 종료 후 전환 · `cutStart` 중첩 불가·임시 손님 중복 0
  - E 스크린샷 3종 저장(아래)
- 회귀: `verify_m1.py` 18/18 PASS · `m37_stress.py` ALL PASS · `m42_overlap_audit.py` 173 states, 0 issues, 0 errors
- 스크린샷: `screenshots/m53_path_block_ghost.png`(토스트 + 빨간 고스트 + `🚫 문 앞 막힘 · 계단`) · `m53_room_grade_lock.png`(좌: 1★ 시트 `🔒` 카드 + 안내·⬆️ 버튼 / 우: 3★ 침대 고스트 `🔒 객실 3★부터` + ⬆️ 버튼) · `m53_expand_button_and_cutscene.png`(우측 🗺️ 버튼 + 첫 손님 욕구 말풍선 컷신 + 몽실 카드)

## 5) 저장값 보존
- 배포 전 `mini-app state get` 108키 값 JSON md5 `2b4fb720bb3112d1fe792d1560295f18` (13,168자 상당 / 108 values)
- 배포 후 동일 md5 `2b4fb720bb3112d1fe792d1560295f18` — 키 108개, 바뀐 키 0개(전체 diff 0). 백업: `backup/m53_state_before_full.txt` · `backup/m53_state_after_full.txt` (git 제외).
- 컷신 "본 적 있음" 기록은 기존(`tutDone`) 호텔에는 localStorage 새 키를 쓰지 않는다(메모리 시딩 `m53Seeded`만) — 저장값 키 수 변화 0.

## 6) 알려진 한계
- 동선 검사 래핑 범위: 가구 배치(`tryPlaceItem`), 벽(`paintTile` wall), 세트 프리셋(quote/apply — 1탭 스탬프 포함), 업그레이드(`m34UpgradeInst`), 가구 이동·회전(`m52MoveValid`/`m52ItemRotate`). 방 템플릿 즉시 설치(`m34InstallSlot`/`m34PlaceRoomTemplate`)는 m43 프리셋 경로로 대체되어 별도 래핑 생략.
- 새 구역 프리셋(세트)은 완성형 배치라 "새 핵심 가구 접근 0" 단건 규칙은 적용하지 않고 구역 연결성(②)으로 검증(기존 세트에 모서리 식탁이 접근칸 0인 경우가 있어 기존 게임 동작과 일치시킴). 기존 핵심 가구의 접근 상실은 세트 배치에서도 차단.
- `⬆️ 방 업그레이드` 바로가기는 그 방의 가장 낮은 등급 침대 1개를 다음 등급으로 올린다(자금 부족 시 기존 업그레이드 안내 토스트).
- 컷신은 `#m46Guide`(관리인 안내)를 install 단계에서만 보이고, 컷신 중 `guidePill`·컨텍스트 바·점검 패널 등은 잠시 숨긴다. 우측 툴바는 그대로 보인다(문구·버튼 겹침 0 유지).
- m42 스크린샷 4장·m37/m42 리포트 JSON은 회귀 재실행으로 갱신됨(수치 변화 없음: 173 states 0 issues).
