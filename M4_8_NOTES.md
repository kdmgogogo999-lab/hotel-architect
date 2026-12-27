# M4.8 — 3★ 캐노피 천 곡면(뮤즈 #357 ①) · 단골 손님 재방문 인사(③) · GPT #358 저장/복구 실측 (2026-12-27)

빌드: `BUILD=M4.8` · 미니앱 `e087ab6f-3c6d-45a4-9a25-108b85a9c105` · 소스 `mini-apps/hotel-tycoon/index.html` (984,535 bytes · md5 `0b96620a7daefd14195724932b441b55`)
배포: `mini-app update e087ab6f-3c6d-45a4-9a25-108b85a9c105 --file mini-apps/hotel-tycoon/index.html --seen p4IerbzxtRaSaJRCLhanBBdpFZn4TvUUUiiuQGg0aEgM` → `ok: updated` · 폴더 파일 8개 동봉(`hotel_lobby_bgm_loop.mp3`, `m3_atlas_0~5.webp`, `m3_atlas_shadow.webp`) · 새 `seen` `p4IerbzxtRaSaJRCLhanBBWFZVbIp-kPDkkOvVQomI3E`
배포 확인: `mini-app pull` md5 `0b96620a7daefd14195724932b441b55` = 로컬 index.html 일치

## 저장값 보존 (최우선)

- 배포 전 백업: `backup/m4_8_state_before_raw.txt` (래퍼 md5 `1612bb0366ad327a5d207afb2b268e5f`) · `backup/m4_8_state_before_full.txt` (md5 `262215b0f7c9ffe8c5f8c0ad184399dd`, sha256 `7a38329944e2c8b1831141e3e34d1871b28184a637b3304335157f9376c04d47`)
- 배포 후: `backup/m4_8_state_after_raw.txt` (래퍼 md5 `ff8b9651e1feeb3740c700a5c9470dce`) · `backup/m4_8_state_after_full.txt` (md5 `262215b0f7c9ffe8c5f8c0ad184399dd` — before와 바이트 동일)
- **54키 242,462자 · 정렬 JSON md5 `047389ca6073c47effc3f2d39fd085ff` = 배포 전후 동일 (100% 보존, 0바이트 변경)** · M4.7 시점 해시와도 동일
- 실제 저장값(9개 호텔 슬롯·활성 `1ddfe506-ebbb-746f`, cash 3114 · day 1)을 브라우저 localStorage에 주입해 M4.8 부팅 확인 — `3d-iso`, 진단 오류 0, 입장 후 cash 3114 · zones 5 · inst 6 그대로 복원

---

## 1) 3★ 침대 bed_014 캐노피 천 곡면 (뮤즈 #357 ①)

`m47_3d_upgrade.js`의 `buildBed3`만 수정(다른 캐릭터·가구 퀄리티 무변경). M4.7의 눌린 Sphere 3장(납작 원판처럼 보이던 상단 천) 제거 →

- **메인 아치 드레이프**: 4기둥을 덮는 직사각 곡면(20×12 그리드, 양면 BufferGeometry `m48SheetGeo`) — x 방향 아치(`archY(u)=1.148+0.096·cos(πu/2)^0.86`, 중심 1.244) + z 방향 완만한 처짐(-0.02·sin) · 재질 `m47CreamS`
- **좌우 옆 프릴**: 7주름 + 물결 밑단(높이 0.074±0.016, 44×3 그리드)
- **앞뒤 발랑스**: 아치 단면을 따라 늘어진 주름 커튼(앞 0.112 · 뒤 0.082, 6주름, 30×3 그리드)
- **앞 밑단 라벤더 띠**: M4.7 라벤더 포인트 유지(30×1 리본)
- 기존 상단 원목 레일 2개·기둥·골드 피니얼 유지
- 비교 시트: `screenshots/m48_canopy_compare.png` (M4.7 BEFORE vs M4.8 AFTER · 0°/90°/180°/270° 4방향) — 생성 스크립트 `tests/m48_canopy_sheet.py`

재베이킹(`bake_m3.py`, 11초): `frames=1665 items=108 atlases=7 total_webp=2470KB meta=73KB` (M4.7 2,473KB → **-3KB**, 목표 2.6MB 이내)
bed_014 프레임: before `[1,621,0,196,219,94,155]` → after `[1,621,0,196,222,94,158]` (높이 +3px)

## 2) 단골 손님 재방문 인사 (뮤즈 #357 ③) — `m2_parts/m48_extras.js`

- **경량 방문 카운터**: 호텔(slot)별 별도 localStorage 키 `ha_m48_vis_<slotId>` (`{"v":1,"c":{"<kindId>":<횟수>},"total":..}`)
  → 호텔 저장(`ha_v4_slot_*`)·인덱스(`ha_v4_index`)·스냅샷을 전혀 건드리지 않음(오염 0, QA 실측) · 종류별 상위 24명만 유지 · 저장 실패(쿼터) 시 메모리 폴백
- **재방문 판정**: 실제 체크인 완료 훅(`__HA_M34_H__.checkinDone` 래핑)에서 같은 `kindId`가 2번째 체크인할 때만 인사 예약 · 손님당 1회
- **문구 3종**(1문장, 최대 20자 ≤ 22자): `💛 또 왔어요! 지난번 방 좋았어요` / `😊 단골이에요! 다시 만나 반가워요` / `🏨 여기 좋아서 또 오고 싶었어요` — `(kindId·7 + 방문회차·3) % 3` 결정적 선택
- **표시**: 체크인 객실 말풍선(2초) 뒤 이어서 손님 말풍선(`g.bubble`, 3.0초) · **전역 쿨다운 6,000ms**(초과 시 인사 생략, 카운트는 증가) · `__HA_M48__` API(문구·카운트·쿨다운·resetVisits 등) 노출
- 버전 문자열 M4.7→M4.8: `build_m3.py`(진단·배지·빈드), `m3_ui_extra.js`, `m3_view.js`, `m46_extras.js`(build/copyVersion), `m48_extras.js`. `build_m3.py`가 `m48_extras.js`를 m46 뒤에 주입.

## 3) GPT #358 검증 — `tests/m48_qa.py` (신규, ALL PASS)

| 항목 | 결과 |
|---|---|
| A 부팅 | `BUILD=M4.8` · `3d-iso` · 아틀라스 7장 · 프레임 1665 · WebP **2,470.5KB ≤ 2.6MB** · bed_014 프레임 변경 ✓ · 진단 오류 0 |
| F1 실제 첫 체크인 | 새 호텔 더블탭 → 1배속 → `stats.checkins=1` **5.83초** (guide 2/5 진입, cash 6028) |
| E 단골 인사 | 실제 게임 흐름: 같은 kindId 2번째 체크인 → 말풍선 `💛 또 왔어요! 지난번 방 좋았어요` 표시 · 첫 방문 인사 0 · 쿨다운(60초 설정) 1건 생략·카운트 3 · 쿨다운 해제 후 예약→틱→말풍선 ✓ · 결정적 문구 ✓ · 저장(스냅샷/슬롯/인덱스)에 `m48` 문자열 0 · 호텔 전환 시 카운터 격리(A {42:4,77:1,102:1} / 새 호텔 B {}) |
| B 3호텔 전환·강제 리로드 | A(cash 1091·day 11·방문 {}) / B(2202·22·{9:2}) / C(3313·33·{15:1}) — 왕복 5회 전환 + 리로드 후에도 잔액·일차·벽 수·방문 카운트 전부 일치(오염 **0건**) · 슬롯 버퍼 손상 0 · 방문 키 호텔별 분리 |
| C QuotaExceededError | `Storage.prototype.setItem` 이 `ha_v4_slot_*`/`ha_v4_index`에서 `DOMException('QuotaExceededError')` 던지게 모킹 → `save()` 예외 없이 `false` 반환 · 토스트 `⚠️ 저장 공간이 부족해 저장되지 않았습니다` 표시 · 메모리 상태(cash 777) 유지 · 방문 카운터 저장도 무크래시 · 강제 리로드 시 **직전 정상 저장(2202)으로 복구** · 모킹 해제 후 재저장 성공 → 리로드에도 888 유지 |
| D 오프라인 8시간 | 20시간 방치 → 상한 8h(28,800,000ms) · pending 2,592원 · 1회 입금 2,592원 → 2회차 0원 · 리로드 후 pending 0·popup false · 새 호텔 원장 격리(pending 0) |
| F2 384×369 | `screenshots/m48_play_384x369.png` (3★ 객실 세트 시공 후 384×369·ppu 33·캔버스 384×232) — 직원 3명·손님 1명·침대/캐노피·가구 라벨 가독 확인 · 오류 0 |
| 보고서 | `data/m48_qa_report.json` |

## 4) 회귀 테스트 (전부 PASS)

| 테스트 | 결과 | 비고 |
|---|---|---|
| `verify_m1.py` | **18/18** | esprima 문법 + QuickJS 헤드리스 |
| `ui_smoke.py` | PASS | 예외 0 |
| `m37_stress.py` | ALL PASS | pairOverlaps 0 · obstacleHits 0 |
| `m42_overlap_audit.py` | PASS | states **173** · issues **0** · errors 0 |
| `m46_room_sets_qa.py` | ALL PASS | 384×824·384×369 E2E |
| `m47_qa.py` | ALL PASS (68s) | 버전 단언만 M4.7 이상으로 유연화(M4.8 관례) · hero 12/12 변경 확인 · E1 1,000회 0 mismatch · E2 오프라인 2,592원 |
| `m48_qa.py` (신규) | ALL PASS | 위 3절 |

## 5) 변경 파일

- 신규: `m2_parts/m48_extras.js`, `tests/m48_qa.py`, `tests/m48_canopy_sheet.py`, `M4_8_NOTES.md`, `data/m48_qa_report.json`, `screenshots/m48_canopy_compare.png`, `screenshots/m48_play_384x369.png`
- 수정: `m47_3d_upgrade.js` (`buildBed3` 캐노피만 + `m48SheetGeo`/`m48CanopyGeos` 추가), `build_m3.py`(m48 주입 + 버전 M4.8), `m2_parts/m3_ui_extra.js`, `m2_parts/m3_view.js`, `m2_parts/m46_extras.js`(버전 문자열), `tests/m47_qa.py`(버전 단언 유연화)
- 재생성: `m3_meta.json`, `bake_out/*`, `bake_m3_harness.html`, `mini-apps/hotel-tycoon/index.html`, `mini-apps/hotel-tycoon/m3_atlas_0~5.webp` + `m3_atlas_shadow.webp`
- 백업: `backup/m4_8_state_before_raw.txt`·`_before_full.txt`·`_after_raw.txt`·`_after_full.txt`, `backup/m4_8_atlas_before/`, `backup/m4_8_m3_meta_before.json`, `backup/m4_8_bake_out_before/`

## 6) 남은 한계 / 미확인

- **실기기 미확인**: WebGL-off 헤드리스에서만 검증. 안드로이드 WebView 실기기에서 새 캐노피 스프라이트·단골 말풍선의 체감 가독성은 사용자 확인 필요(뮤즈 #357도 실기기 확인 후 90점 예정).
- 뮤즈 #357 우선순위 중 "실기기 FPS·작은 화면 캡처 공유"는 384×369 캡처(`m48_play_384x369.png`)까지 확보, 실기기 FPS는 미실측.
- 단골 인사는 손님 종류(kindId) 기준 — 같은 이름/ID가 재방문하면 뜬다. 호텔별 카운터는 기기 로컬(`ha_m48_vis_*`) 전용이라 서버 동기화 저장(드문드문 저장되는 미니앱 상태)으로는 올라가지 않는다(저장 오염 0 목표에 맞춘 선택).
- P2 잔여 항목(엔드게임, 2층·창문, 접근성, 백업 코드, 국제화, 스토어 심사 등)은 그대로 남음.
