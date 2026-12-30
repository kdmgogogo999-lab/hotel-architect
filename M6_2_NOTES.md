# M6.2 — 조작 단순화(패키지 3탭) · 미구현 시설 완전 숨김 · 도파민(몽글타임·단골·폴라로이드) · 카운터만 시작

빌드: `BUILD=M6.2.0` · 미니앱 `e087ab6f-3c6d-45a4-9a25-108b85a9c105` · 소스 `m2_parts/m62_simplify_dopamine.js` (+ `build_m3.py` 주입) · 검증 `tests/m62_simplify_dopamine_qa.py`

## A. #491 방 만들기 3탭 끝내기 — 테마 패키지 3종
- 빈 방 자리(`＋ 방 붙이기` = `#m40Easy [data-m40="room"]` 또는 구역 탭 `zone:room`)를 누르면 **테마 패키지 3종 카드** 모달이 열린다(1탭). 카드에는 이름·태그·가격·포함 구성(바닥+벽+문+필수 가구)·예상 1박 수익이 표시된다.
  1. `🌿 포근 내추럴` — 기본·가성비 · 추천 · **400원** · 원목 마루 + 6종 · 150원/박 · 팁 ×1.0
  2. `🍯 허니 우드` — 아늑함 · 팁 소폭 ↑ · **800원** · 원목+옷장·무드등 6종 · 150원/박 · 팁 +15% 표기(패키지 객실료 150, 테마 메타)
  3. `☁️ 클라우드 화이트` — 프리미엄 · 객실료 소폭 ↑ · **1,400원** · 대리석 + 화장대·미니냉장고 6종 · 190원/박
- 카드 1탭 선택(2탭)으로 바닥·벽·문·필수 가구가 일괄 `ready` 배치되고 **즉시 영업(valid·clean 100)** 이 시작된다. 개별 가구·바닥 조작 없이 입실·결제·청소가 정상 동작한다.
- 개별 가구 놓기/바닥 깔기는 영업 필수 조건에서 제거하고, 모달 하단 `🛠️ 직접 꾸미기`(선택형)로만 진입한다.
- 기존 방은 검사창 헤더의 `🔄 패키지 교체` 1탭 버튼(패널 높이 증가 0 — `.ip-head` 삽입)으로 테마를 교체한다: 차액만 결제(내린 테마는 환급 없음), 사용 중/예약 중인 방은 차단, 기존 가구·작업 정리 후 새 테마 배치.
- 정산: `__HA_M52_AFTER_APPLY__` 훅에서 고정 패키지가로 차액 보정, `paidCost` 분배, `G.m52sets[zoneId]`(pkg_키) 기록. `roomRate` 래퍼가 패키지 객실료를 반환.

## B. #494 미구현 시설 완전 숨김 — 단일 화이트리스트
- `M62_VERIFIED_FACILITIES = ['room','lobby','corridor','restaurant','bar','spa','gym','backoffice']`, `M62_HIDDEN_FACILITIES = ['pool','dance']`.
- 숨김 지점: 구역 탭 순서(`m37ZoneOrder`) · 완성형 세트 목록(`M43_PRESETS`/`M43_PRESET_BY_KEY`/`M46_PRESETS`/`M46_BY_KEY`) · 전체 가구 시트(`m33SheetCats`/`m33RenderSheet` — 칩·아이템 필터) · ✨ 새 시설 모달(`m40OpenFacilities` — 식당·바·스파·헬스장만) · ⭐ 리뷰 모달/카드/다음 목표(`m37ReviewsModalHtml`·`m37ReviewCardSub`·`m37NextReviewGoal` — `지은 시설 N/3`) · 시설 리뷰 생성 훅(`reviewAfter`에서 pool/dance 리뷰 롤백) · 구인광고(`M37_ADS`의 수영장 안전요원 제거 → 모집·FA 게시판 0건) · 4계절 패널(`panelHtml`/`openPanel` 문구 스크럽).
- 내부 로직(`ZONE_TYPES.pool`, `paintZone('pool')`, `CATALOG` 원본, `M37_FACS` pool 항목)은 회귀 테스트(m612 S4 등) 호환을 위해 유지 — **UI 노출만 0건**.

## C. #497 도파민
- **✨ 몽글타임**: 만족 체크아웃(4★+ `reviewAfter`) 또는 식사·바 결제(`addRevenue('restaurant'|'bar', >0)`)가 **5연속**이면 `G.gameTime + 20초` 발동. 상단 HUD 게이지(● 5칸 `n/5` ↔ `×2.0 · Ns`), 화면 가장자리 파스텔 골드·핑크 글로우 + 하트/음표 파티클, `콩이` 기쁨 펄스, 배너·토스트. **모든 팁 ×2.0**(`staffWorkReward`·`checkinDone` 훅에서 델타 ×(2.0−1) 추가 적립). 피버 중 연속 카운트 잠금(중복 발동 0), 종료 시 원복·글로우 숨김. `feverUntil`·`feverWasOn` 저장으로 재로드 안전(남은 시간 유지, `feverCount` 중복 0).
- **👑 단골 손님**: 4★+ 만족 체크아웃 손님 종류(kindId, 비평가 제외)를 최대 8명 단골 명단에 저장. 스폰 시 50% 확률로 단골 종류로 재방문(왕관/하트 이름표 `👑 단골 ♥` 오버레이) → 체크인 시 **단골 보너스 팁 = 객실료 × 25% (1회)** + 반가운 대사. `regularTipPaid[guestId]`로 중복 0.
- **📸 몽글 폴라로이드**: 6종 순간(첫 체크인·첫 커플·첫 바·첫 몽글타임·2층 해금·첫 단골 재방문) 자동 기록. HUD `📸 n/6` 버튼 → 미니 앨범 모달(6칸, 모은 사진/힌트). `G.m62.polaroids`로 저장·재로드 보존.
- **30초 첫 보상 루프**: 4★+ 체크아웃 시 칭찬 리뷰 카드(`#m62ReviewCard` 💬 ★★★★★ "…" — 손님, 3.8초) + HUD 다음 목표 딱 1개(`🎯`, 기존 다음 목표 알약과 중복 표시 0).

## D. 카운터만 시작 (신규 게임 전용 — 기존 저장 호텔 무변경)
- `newGoshiwonGame()` 래퍼가 신규 게임에만 `m62BuildCounterStart()` 실행: 26×16, 입구 (7,15), **대리석 로비(6..9,10..12) + 카운터(LOB01) 1개 + 기본 직원 접수·청소 2명**만. 위쪽 3공간·왼쪽 완성 공간·복도 없음. `G.m62.counterStart = true`, 잔고 3,000원.
- 첫 방 완성 전: `spawnGuest` 차단(손님 도착 0) · `rollDay`에서 인건비·유지비·전력 환급(`expTotal=0`, `m62Free`)으로 영업 손실 0.
- 튜토리얼: `m46StepInfo` → `{n:1, key:'m62room'}`(1단계), 타겟 `#m40Easy [data-m40="room"]`, 문구 `1/1 · [＋ 방 붙이기] → 테마를 고르면 첫 방이 뚝딱 완성돼요!`. 기존 7단계/빛나는 자리 튜토리얼은 카운터 시작 호텔에서 미사용.
- 첫 방 완성(`m62CompleteFirstRoom`) → `firstRoomDone=true`, `G.tutDone=true`, `restUntil = now + 90초`(M62_REST_MIN 60 · MAX 120 범위). 완성 직후 미션 미등장.
- **첫 계절 미션**: active 시간(일시정지·백그라운드 제외) `restUntil` 도달 후 `#m62Mission` 카드 등장 — `{계절 이모지} {계절} 미션 · 손님 3명 맞이하기 (0/3)`. 3명 체크인 달성 시 +50원 보너스·완료 토스트·카드 숨김. `__HA_M62__.mission()`으로 상태 조회.
- `snap.m62` 없는 기존 저장 호텔은 `counterStart=false`로 복원 → 카운터 시작·휴식·미션이 일절 적용되지 않는다.

## 호환/회귀 정리
- 구 회귀 테스트가 옛 1방 스타터(로비+복도+객실)를 전제로 `__HA.newGoshiwonGame()` 후 객실을 바로 사용하므로, 테스트 전용 `__HA_M62__.compatSeedRoom()`(무료 4×3 최소 객실: 2..5,3..5 · bed_001 · 문 (4,6), capex/refunds/tx 원복)을 추가하고 회귀 테스트의 새 게임 직후에 호출하도록 정리.
- m611 elevator S3: 손님 배열 직접 비우기 후 남은 프런트 예약(`in_use`) 정리 추가. m612 S5: 결정적 바 이용을 위해 테스트 손님 archetype 'music' 고정. m59 A2: 복도 구역 스텁(카운터 시작엔 복도 없음). m59 A3: 시드 후 `G.tutDone=false` 재설정. m61 S2: 1F 구역 수 2(로비+객실).
- 버전 문자열: 모든 파트 `build: 'M6.2.0'`·`copyVersion='M6.2.0'`·진단 `build: 'M6.2.0'`, `BUILD=M6.2.0`·`data-build-end="M6.2.0"`.
- 회귀 결과: m613 · m612 · m611 · m61 · m602 · m601 · m60 · m59 ALL PASS · verify_m1 18/18 · m42_overlap_audit 173상태 0건.

## 배포 · 릴리스
- 미니앱 `e087ab6f-3c6d-45a4-9a25-108b85a9c105` 업데이트 완료(M6.2.0) · 저장값 131개 **131/131 바이트 동일 보존** (`backup/m62_state_compare.json`, agg md5 `5d81f1a41e3e84142a9551fea6a1c41b`) · pull 페이지 md5 `70960b4e9f3bbb7be2e0188e08cf654b` 일치.
- GitHub `kdmgogogo999-lab/hotel-architect` main 푸시: 기능 커밋 `6c579fa` · Release **v6.2.0** (`hotel-architect-m620-runnable.zip`, 3,595,991 bytes, sha256 `512691af7442881bd6299fa168bb1d86b3559bd8c5dffdd3af4f464b44b11df4`, HTTP 200, 개인정보 0건).

> M6.5.4 회귀 유지: BUILD=M6.5.4 에서도 `tests/m62_simplify_dopamine_qa.py` ALL PASS (테마 패키지·몽글타임·단골 유지 확인).

> M6.5.5 회귀 유지: BUILD=M6.5.5 에서도 `tests/m62_simplify_dopamine_qa.py` ALL PASS (복원 커밋 read-back 보강 후에도 도파민 연출·HUD 유지 확인).

> M6.5.6 기록: BUILD=M6.5.6 — 타이틀 UX 변경 라운드에서는 이 QA를 재실행하지 않았고, 이전 QA 스크립트의 빌드 토큰만 M6.5.6으로 동기화했다 (M6.5.6에서 재실행한 회귀: `tests/m654_restore_pin_qa.py`·`tests/m655_commit_failclosed_qa.py`·`tests/ui_smoke.py`·`tests/verify_m1.py`·`tests/m42_overlap_audit.py`).
