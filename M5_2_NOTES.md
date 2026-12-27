# 몽글몽글 호텔 아키텍트 — M5.2 작업 노트

> 빌드: `hotel-architect-project/build_m3.py` → `mini-apps/hotel-tycoon/index.html` (BUILD=M5.2)
> 미니앱 id: `e087ab6f-3c6d-45a4-9a25-108b85a9c105`
> 검증: `hotel-architect-project/tests/m52_qa.py` → PASS (67.7s) · `data/m52_qa_report.json`

## 1) 무엇을 바꿨나 (요청 5종 + 기본방 확대 스티어링)

| # | 요청 | 구현 |
|---|------|------|
| ① | 봇(손님)들이 즐기는 모습 — 6종 착좌/와상 액션 모션 | `m2_parts/m52_extras.js` 신규 (~1,300줄, top-level). 침대 와상(이불·베개·💤) / 식탁 의자 착좌(숟가락·😋) / 소파 라운지(머그) / 바 스툴(칵테일) / 헬스(사이클·요가·런닝·역도) / 스파·수영장(물통에 하체 클립·물결·😌) + 댄스 스테이지(스포트라이트·🕺). 프레임 캐시 `m52BuildFrame(t)` 위에 `window.__HA_M51_DRAW__` 래핑. 좌석 스펙은 `m52SpecBed/Table/Service(m52PoseSpec)`. 말풍선 대사 `M52_QUOTES`(포즈별 1~3개), 20~30초 쿨다운. |
| ② | 반투명 원탭 스탬프 | 프리셋 미리보기 ghost 안을 **한 번 탭** → 견적 ok·자금 충분이면 즉시 설치(`m52PresetBuildNow`). 미리보기 바는 "여기에 짓기 (가격)" 원탭 버튼. 기존 '탭해서 옮기기'는 미리보기 밖 탭에서 그대로 동작. |
| ③ | 세트 구역 2갈래 바 | 구역을 탭하면 `#m52SetBar`: **🏠 구역 통째로** → ↔️ 자리 옮기기 / 🗑️ 전체 삭제 +(환급) / ‹ · **🪑 가구 하나씩** → 가구 탭 → ↔️ 옮기기 · ↻ 회전 · 🗑️ +(몫)환급 · ✓ 완료. 전체 삭제는 세트가 지은 타일(floorCells/ringCells)만 철거하고 이웃 구역과 공유하는 벽/문(`m52RingShared`)은 보존. `m44Batch`(단일 undo 스텝)로 묶어 ↩ 되돌리기 1번에 복원. |
| ④ | 경제 리밸런싱 (새 호텔만) | `G.m52econ=true` 새 호텔에서만: 시작 자금 3,000 / 세트 고정가 room1 400 · room2 1,200 · room3 3,500 · restaurant 4,500 · bar 8,000 · spa 12,000 · gym 15,000 · pool 25,000 · dance 35,000 / 숙박료 150·300·650 / 1→2★ 차액 800 · 2→3★ 2,300. 기존 저장값(m52econ 없음)은 옛 가격·옛 숙박료(26 등)·옛 견적(예: room1 782) 그대로. |
| ⑤ | 플로팅 팁 Y 스태거 · 5★ LEGENDARY 배지 겹침 수정 | `m3_view.js` floats 루프: 겹치면 위로 20px씩 최대 8회 스태거(기록 `window.__HA_M52_FLOATS__`). `m52FixLegendaryBadge`(180ms): 배지를 확률표 박스 아래·돔 위로 동적 배치(`badgePos`), 384×824 / 384×369 둘 다 비겹침. |
| ＋ | "기본방이 너무작아서 티비못놓고 다양한거 못놔져" | 새 호텔 스타터를 26×16 부지로 넓히고(건물 x1..15, 위로 1칸 올려 복도 아래 남쪽 띠 확보 — 4×4 객실이 복도 확장 자리를 막지 않게), 고시원 방 2칸을 4×3(12칸)으로 확대. 객실 세트 확대: 1★ 4×4(6종) · 2★ 4×4(7종) · 3★ 5×4(8종). `m46StepText` "3×3"→"4×4", 레스토랑 자금 부족 안내. **기존 사용자 저장값의 이미 지어진 방·코인·경제는 불변**. |

## 2) 손대지 않은 것
- 아틀라스(`m3_atlas_*.webp`)·BGM(`hotel_lobby_bgm_loop.mp3`) 변경 없음 (M5.2 청크 외부 에셋 참조 0).
- 기존 저장값 108키 바이트 동일 (배포 전후 `mini-app state get` 값 JSON md5 동일, 아래 5절).
- m46_room_sets_qa(옛 357원 단언)는 새 가격표와 충돌하므로 미실행 (M5.2부터 m52_qa가 대체).

## 3) 변경 파일
- `m2_parts/m52_extras.js` (신규) — 포즈/스펙/오버레이/경제/스탬프/2갈래 바/이동·회전/자리 옮기기/배지/스태거 API `window.__HA_M52__`
- `m2_parts/m3_view.js` — char 스킵(`__HA_M52__.charSkip`), floats Y 스태거 + `__HA_M52_FLOATS__`, 게스트 앵커 `__HA_M52__.anchor`, view API `frame(key)`, `charKey`, `projectToScreen`, debug build M5.2
- `m2_parts/m44_extras.js` — `m44Batch`(단일 undo), delZone undo 메시지에 환급액, `batch` export
- `m2_parts/m43_extras.js` — `m52AfterApplyPreset` 훅(cashDelta 계산 전), `blockPen` 새 경제에서 420,000(복도 확장 자리 보호 + 4×4 자리 남쪽 우선)
- `build_m3.py` — m52 주입·버전 문자열 M5.2·새 고시원 스타터 템플릿(26×16, 건물 y2..13, 고시원 4×3, `m52econ:true, m52sets:{}`)
- `m2_parts/m3_style_extra.css` — `.m50-rf-badge` 위치 보정 + `.m52-setbar` 스타일(미니 미디어쿼리 포함)
- 버전 라벨: m3_ui_extra / m46 / m48 / m49 / m51 'M5.2'
- `tests/m52_qa.py` (신규), `data/m52_qa_report.json`, `screenshots/m52_*.png` 5종

## 4) 검증 결과
- **m52_qa.py PASS (67.7s)** — A 정적 / B 384×824 경제·스탬프·2갈래 바·업그레이드·자리 옮기기·스태거·배지 / C 포즈 씬(6종+댄스 좌표·시선·앵커·대사·charSkip·진입 단계, 자연 시뮬레이션에서 침대·수영장·식탁 포즈 발생) / D 스탬프+바 스크린샷 / E 미니 384×369(바 뷰포트 내·터치 hit-test·겹침 0·가로 넘침 0·배지 비겹침) / F 튜토리얼 1/5→5/5 E2E(3,000 시작 → 1★ 400 → 복도 확장 → 레스토랑 자금부족 "2,239원 남았어요 · 3x" → 4,500 설치 → 업그레이드 800 → 완료 celebrate).
- 회귀: `verify_m1.py` 18/18 PASS · `m37_stress.py` ALL PASS · `m42_overlap_audit.py` 173 states, 0 issues (M5.1 기준선도 재확인 0 issues).
- 세트 환급 검증: 세트 설치 차감=고정가, 전체 삭제 환급=고정가, 가구 1개 삭제 몫+나머지 전체 삭제 = 고정가(중복 환급 0), ↩ 되돌리기 복원.
- 스크린샷: `screenshots/m52_poses_bed_table.png` · `m52_poses_lounge_bar_gym_pool.png` · `m52_poses_spa_dance.png`(보너스) · `m52_stamp_and_split_bar.png` · `m52_rarity_badge_fix.png`

## 5) 저장값 보존
- 배포 전 `mini-app state get` 값 108키 md5 `df710c082d1e579f35d2f7ee30a35241` (13,266 chars).
- 배포 후 동일 md5 확인(아래 최종 보고). 사용자의 현재 호텔은 M5.1 저장(m52econ 없음)이라 새 경제·26×16 미적용, 옛 가격·옛 숙박료 그대로. 새로 시작하는 호텔에만 M5.2 경제 적용. (객실 세트 1★4×4·2★4×4·3★5×4 정의는 전 호텔 공통 — 이미 지어진 방/코인은 불변.)

## 6) 알려진 한계
- 튜토리얼 중 청소로 방이 잠깐 missing_furniture 가 되는 경우 단계가 2/5로 되돌아가지 않도록 m46StepInfo 래핑으로 막았지만, 방 상태 자체(유효성 표시)는 기존 규칙 그대로.
- 자리 옮기기로 2★·3★ 업그레이드된 방을 옮기면 원래 세트(1★ 등) 가격으로 재건축된다(업그레이드분은 정가 환급 후 회수).
- m42 스크린샷 4장(m42_*.png)은 이번 실행에서 재생성됨.
