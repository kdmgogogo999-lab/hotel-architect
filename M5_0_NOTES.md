# M5.0 — 클린 뷰(라벨 제로) · 창작 동물 도감 · 황금 벨 돔 스카우트 · 그랜드 오픈 컷신 (+ M5.1 몽실 WebP 초상화 · 말풍선 버튼 개편) (2026-12-27)

빌드: `BUILD=M5.0` · 미니앱 `e087ab6f-3c6d-45a4-9a25-108b85a9c105` · 소스 `mini-apps/hotel-tycoon/index.html`
(1,164,125 bytes · md5 `3e706af2f9754c0492971d881dea0674`)

배포: `mini-app update e087ab6f-3c6d-45a4-9a25-108b85a9c105 --file mini-apps/hotel-tycoon/index.html --seen p4IerbzxtRaSaJRCLhanBBdKzQr68k0AFjQz7ax933Zc`
→ `ok: updated` · 폴더 파일 8개 동봉 유지(`hotel_lobby_bgm_loop.mp3`, `m3_atlas_0~5.webp`, `m3_atlas_shadow.webp`) · 새 `seen` `p4IerbzxtRaSaJRCLhanBBTO47pOIFU_4sHY5IWg7rhI`
배포 확인: `mini-app pull` md5 `3e706af2f9754c0492971d881dea0674` = 로컬 index.html 일치

## 저장값 보존 (최우선)

- 배포 직전(09:27) 백업: `backup/m5_0_state_before_raw.txt`(raw md5 `b80adb42…`) · `m5_0_state_before_full.txt` — 69키 · sorted values md5 `d2a8241647ded6f829fa744054c87a19` (338,171자). 이후 사용자가 플레이해 배포 직전 시점엔 **74키**.
- **배포 직전 최신 스냅샷**: `backup/m5_0_state_predeploy_raw.txt` (raw md5 `1e1ee77010646e0316cda09758f80d66`) · `m5_0_state_predeploy_full.txt` (md5 `8b7b2147d66dde78343c4dfa61afd689`, sha256 `2b73e118…`) — 74키 · 455,628자 · sorted values md5 `68440fd7ed8fd1594f8d3ac500eed00c`
- **배포 후**: `backup/m5_0_state_after_raw.txt` (raw md5 `3f30170a7ef13500280282af515cbaa1`) · `m5_0_state_after_full.txt` — 74키 · 455,628자 · sorted values md5 `68440fd7ed8fd1594f8d3ac500eed00c`
- **배포 시점 저장값 74키 100% 바이트 동일 보존** — before=after, diff keys 0, **신규 `ha_m50_*` 키 0개**(M5.0 데이터는 별도 localStorage 키 `ha_m50_dex`/`ha_m50_bell`/`ha_m50_cut`/`ha_m50_labels`, 호텔 스냅샷 오염 0 · 아직 사용자가 버튼을 누르기 전이라 키 자체가 생기지 않음).

---

## 1) 클린 뷰(라벨 제로) · 바닥재 오버레이 (`m2_parts/m3_view.js`, `m50_extras.js`, `m3_style_extra.css`)

- **구역 이름표·입구 표지·직원 역할 이름표 기본 OFF** — 우측 툴바 맨 아래 작은 **`🏷️` 토글**(`#m50LabelBtn`, `data-on="0|1"`, localStorage `ha_m50_labels`)로 ON/OFF. OFF 상태에서도 **탭한 구역/직원만** 이름표 표시.
- **경고 압축**: 상단 빨간 경고 2줄 줄 → **`⚠ N` 배지 1개**(`#m50AlertPill`, `.alert-strip` 안). 탭 → `#m50AlertPop` 상세 목록(항목 탭 시 해당 위치로 카메라 점프). 청소/수리 중 출입표지는 클린 뷰에선 아이콘만(`🧹`/`🔧`).
- **말풍선 압축**: 손님 생각 말풍선 동시 **최대 1개**(기존 2), 손님 말풍선 최대 1개(OFF)/2개(ON). M4.3 힌트칩은 `<!--m43h-->` 이후 보존.
- **하단 구역 카드 글씨 반토막**: `sub = 3×3` / `6×3↔` / `5×2` / `4×3` (아이콘+제목+크기만; 소품 설명 제거, M4.6 `m46PresetCardHtml`).
- **바닥재·러그 Canvas 2D 오버레이(아틀라스 무수정·0KB)**: 복도 톤다운 로즈/베이지 스트라이프 러너(`#d9b6a6`), 객실 등급 러그 1★ `#CFE8F5` · 2★ `#FBD8C7` · 3★ `#E2D4F4`, 레스토랑 체크 타일 모자이크, 로비 크림 웰컴 러그+골드 라인. `__HA_DEBUG__().floorDecor`에 목록 기록.

## 2) 오리지널 창작 동물 직원 도감 14종 (`m2_parts/m50_extras.js`, `data/muse_m50_animal_dex.md` 시안)

- 6직군 대표 2종×6 + 5★ 희귀 2종 = **14종** · **인라인 SVG 파스텔 동물 초상화**(외부 에셋 0): 딸랑토끼2★·포켓수달4★(프런트) / 솜털양1★·뽀송개구리3★(청소) / 주걱곰3★·딸기여우2★(요리) / 나사두더지1★·전구부엉이3★(수리) / 거품고양이2★·레몬너구리4★(바) / 장부판다4★·열쇠사슴2★(경영) / 별솜기린5★·꿈결고래5★(희귀).
- **`직원` 탭 맨 앞 `📖 동물 도감` 카드**(`data-tool="staff:dex"`, `수집 X / 14`), 상단 진행 게이지 + 직군 필터 칩 7개(전체/프런트/청소/요리/수리/바/경영).
- 미보유: 베이지 실루엣(`#cbb8a2`, `data-sil="1"`) + `???` + 힌트 1줄. 보유: 컬러 초상화 + 이름 + ★ + 시그니처 대사. 카드 탭 → 상세 카드(보유: 만능 멀티 포지션·추천 역할 배지, 미보유: 힌트).
- **마일스톤 1회 보상**(`ha_m50_dex.miles`): 3종=+300코인·명성+8 / 7종=+700·명성+12 / 14종=+1500·명성+20.
- `createStaff` 래핑으로 신규 직원 자동 등록(종족 배정), `m50SyncDexFromStaff`로 기존 직원 동기화.

## 3) 황금 벨 돔 스카우트 (`m50_extras.js`, `m34_extras.js`, `m51_team_specs` 확률·천장 규칙)

- `직원` 탭 `🔔 황금 벨 스카우트` 카드 + 구인광고 모달 상단 `#m37AdBellBtn` 진입.
- **현금 결제 0 · 인게임 코인 전용 · 패스 무료**, 조회 전 **확률표 1~5★ = 40/30/18/9/3%** + **천장: 10회 연속 4★ 미만 → 다음 4★ 이상 / 30회 5★ 미등장 → 다음 5★ 보장** 명시(`#m50OddsRow`·`#m50CeilText`), 남은 천장 카운트 실시간 표시.
- 프론트 벨 **딩!**(Web Audio 벨, `AudioFX.isMuted()` 연동) → 룸서비스 돔이 반짝 열리고(≈1.15초, 탭/돔으로 스킵) 후보 등장: `"저, 여기서 일하고 싶어요!"` + 5대 스탯(요리/친절/청소/수리/경영) + 추천 역할 배지 + `✨ 만능 멀티 포지션` + 확정 고용가. `영입하기`(코인 차감 · 실제 직원 배치 · 도감 등록 · NEW! 해금 연출) / `다음에 만나기`(무료 패스).
- 미보유 도감 우선(같은 ★ 풀에서 미보유 종 우선). `ha_m50_bell`(pulls/since4/since5/total5) 별도 키 — 호텔 전환/재접속 시 초기화 안 됨.

## 4) 실시간 그랜드 오픈 컷신 (`m50_extras.js`, `m3_view.js`)

- 레스토랑 · 바 · 스파 · 헬스장 · 수영장 · 댄스 스테이지 **최초 완공 시 자동 발동** (`ha_m50_cut.seen`). 운영 탭 `🎬 그랜드 오픈 컷신`(`ops:m50cut`, `#m50CutList`)에서 6시설 재시청(▶).
- ① 상/하 시네마틱 레터박스 + `🎉 [시설명] 그랜드 오픈!` 배너 ② 카메라 5초 줌 인(0.16 구간) + 시설 좌표 슬로우 패닝 ③ 직원/시설 주변 축하 이모지 `👏`/`🎉` + 콘페티 26조각 ④ 우하단 `건너뛰기▸`(탭도 스킵) → 종료/스킵 시 원래 카메라 복귀(`setCam`).
- 컷신 중에는 뷰포트의 잡 UI(컨텍스트 바·다음 목표 필·점검 패널)와 구역 선택 점선을 숨김(`.m50-cutting`). 튜토리얼/오프닝/인트로 중에는 seen만 기록하고 생략(M4.6/M4.9 흐름 보호).

## 5) M5.1 — 몽실 아기 구름양 초상화 · 관리인 말풍선 버튼 개편 (동명님 확정 2026-12-27)

- **몽실 초상화 교체**: `assets/mongsil_welcome.webp` · `mongsil_surprised.webp` · `mongsil_celebrate.webp`(256×256, 각 ~7KB)를 **base64 `data:` URI로 `m49_extras.js`에 인라인**(`M49_PORTRAIT`, 동봉 파일 수 증가 0). `m49PortraitSvg(mood)` → `<img class="m49-img" data-mood="…">` (오프닝 카드·말풍선 미니 아바타·완료 반응 스트립 전부 교체, CSS 원형 크롭).
- **말풍선 버튼 개편** (`m46_extras.js`):
  - **`✅ 바로 설치`** `#m46AutoBtn` — 현재 단계 대상 자동 설치/진행 + 설치 구역으로 **카메라 부드럽게 줌 인**(`view3d.focusTile`): 1/5 2x 속도 · 2/5 객실 세트 · 3/5 복도 확장 · 4/5 레스토랑 세트 · 5/5 업그레이드. 자금 부족 시 `💰 코인이 부족해요 · N원 더 필요해요` 토스트(변경 없음).
  - **`🖐️ 직접 해볼래요`** `#m46FoldBtn` — 말풍선이 작은 카드(`.m46-folded`, 216px·2줄 말줄임·팁 숨김)로 비켜 주고 **빛나는 추천 자리 링 + `👇 여기!` 하이라이트는 그대로** 유지. 버튼 문구가 `🛎️ 다시 펼치기`로 토글.
  - **튜토리얼 전체 끄기**: 우상단 작은 **`✕`** (`#m46SkipBtn`, `aria-label="안내 끄기"`) · 운영 탭 `📖 관리인 튜토리얼 다시 보기`로 재개. (기존 `data-act`·`#m46ActBtn`(🎉 확인/다음▶/폴백)·E2E 대상 하이라이트 흐름은 그대로)
- 스크린샷 `screenshots/m50_mongsil_new.png` (새 구름양 지배인 오프닝 카드).

## 6) 레이아웃 보호 (M4.2 겹침 감사 173상태 0건 유지)

- 미니(384×369) 운영 탭 카드가 13장(컷신 카드 추가)이 되며 도크가 1줄 늘어나던 문제 → `@media (max-height:430px) .tool-strip[data-cols="4"] { grid-template-columns: repeat(7, …) }` 로 2줄 유지(+`.tool-cost` 줄바꿈).
- 아주 짧은 화면에서 우측 툴바 7버튼(라벨 토글 추가)이 뷰포트를 넘던 문제 → `@media (max-height:430px) #roomTplBtn { display:none }` (구형 방 템플릿 버튼 숨김, 완성형 세트·튜토리얼과 무관).

## 7) 검증 결과 (WebGL 완전 차단 헤드리스 Chromium)

| 테스트 | 결과 |
|---|---|
| `tests/m50_qa.py` (**신규**) | **ALL PASS** — A 정적 / B 클린뷰·컷신·황금 벨·도감·새로고침 유지(384×824) / C 미니 384×369 겹침 0 / D 튜토리얼(몽실 WebP·버튼 개편·바로 설치·자금 부족 토스트) · report `data/m50_qa_report.json` |
| `tests/verify_m1.py` | 18/18 PASS |
| `tests/ui_smoke.py` | PASS |
| `tests/m37_stress.py` | ALL PASS |
| `tests/m42_overlap_audit.py` | 173 states · **0 issues** |
| `tests/m46_room_sets_qa.py` | ALL PASS (A3 접기 항목 → 🖐️ 직접 해볼래요 미니 말풍선+하이라이트 유지로 갱신) |
| `tests/m47_qa.py` | ALL PASS |
| `tests/m48_qa.py` | ALL PASS (버전 단언 M5.0) |
| `tests/m49_story_qa.py` | ALL PASS (초상화 img 셀렉터·data URI 정적 검사 갱신) |

스크린샷: `screenshots/m50_clean_view.png` · `m50_animal_dex.png` · `m50_bell_scout.png` · `m50_grand_open_cutscene.png` · `m50_mongsil_new.png` (모두 384×824).

## 8) 변경 파일

- 신규: `m2_parts/m50_extras.js`, `tests/m50_qa.py`
- 수정: `m2_parts/m3_view.js`(라벨 OFF·바닥 오버레이·생각 1개·컷신 중 선택 점선 숨김·ignorePointerTarget) · `m2_parts/m3_style_extra.css`(M5.0/M5.1 CSS 블록·미니 레이아웃 보호) · `m2_parts/m46_extras.js`(카드 sub 크기만, 말풍선 버튼 개편·`m46GuideAuto`) · `m2_parts/m49_extras.js`(몽실 WebP data URI) · `m2_parts/m34_extras.js`(구인광고 모달 황금 벨 버튼) · `m2_parts/m48_extras.js`·`m49_extras.js`·`m3_ui_extra.js`(버전 M5.0) · `build_m3.py`(m50 주입·ops:m50cut·`__HA_M50_ALERTS__`) · `tests/m46_room_sets_qa.py`·`tests/m48_qa.py`·`tests/m49_story_qa.py`

## 9) 미확인 / 한계

- 실기기(Android WebView)에서의 체감 확인은 아직 — 헤드리스 384×824·384×369에서만 검증.
- 황금 벨 벨소리(Web Audio)는 헤드리스에서 `lastDingAt` 기록만 확인(실제 소리 출력은 실기기 확인 필요).
- `m50_mongsil_new.png`의 오프닝은 완료(3줄) 상태(celebrate 표정) 캡처.
