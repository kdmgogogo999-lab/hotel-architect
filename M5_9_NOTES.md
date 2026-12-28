# M5.9 작업 노트 — 4계절 연출·수익/지출 · P0/P1/P2 수정 · 콩이 리디자인

- 빌드: `BUILD=M5.9` (`data-build-end="M5.9"`, 진단 `build: 'M5.9'`)
- 신규 모듈: `m2_parts/m59_seasons.js` (IIFE, 빌드 스크립트에서 `m58_extras.js` 뒤에 주입)
- 팀 설계 원문: `data/m59_team_specs.md` — 뮤즈 `#448` 4계절 시트·멘트, GPT `#450` v5.8.0 P0/P1/P2 + 4계절 공식, 뮤즈 `#451` 콩이 수용 기준
- 검증: `tests/m59_seasons_qa.py` (`data/m59_report.json`) + 회귀 `m58_qa` · `m571_qa` · `m57_team_fixes_qa` · `m56_single_confirm_qa` · `m55_corridor_connect_qa` · `verify_m1` 18/18 · `m42_overlap_audit` 173상태 0건

## 1) 뮤즈 #451 — 콩이 리디자인 · 말풍선 앵커
- `m58DrawKong` 전면 재작성: 몸통(귀 제외) **0.895배**, 귀 끝 포함 **1.045배** (손님 프레임 1.0·96px 기준), 항상 3/4 방향(뒤통수 없음, dir 5~7은 좌우 미러).
- 외곽선 1단계(`rgba(122,88,58,0.62)`) · 몸통 아래쪽 그라데이션 음영 · 발밑 그림자 · 민트 앞치마 면적 확대(가슴~배 + 흰 레이스 + 주머니) · 피치 목수건 · 짧은 아기 토끼 귀(한쪽 끝 접힘) · 작은 은색 트레이+돔 뚜껑(서빙 순간 열림).
- 귀 사이 흰 막대(구 앞치마 끈) 제거 — 머리 위로 튀어나오는 도형 없음.
- 측정 기록 `__HA_M58__.kongStat().last`: `bodyV 0.895`, `earsV 1.045`, `bodyPx`, `earsPx`, `view:'3/4'`, `footShadow:true`.
- 말풍선 `m51DrawQuote` 재작성: 화자 머리(귀 끝) 픽셀 고정 앵커 → 꼬리(tail)가 화자 머리를 지시, 안전 영역(좌 6 / 우 `W-56` / 상 38 / 하 `H-74`) 클램프, 동시 노출 시 세로 스태거(겹침 0).
  - 앵커는 iso 세로계수(CEL)와 무관하게 **스프라이트 픽셀 높이** 기준: 콩이 `1.045*ppu`, 요리사 `1.0*ppu + 0.58*CEL*ppu(조리대 슬롯)`, 손님 `0.92*ppu`.
  - `M58_LINES.chef.done = '조리 완료!'` 추가 → 「조리 완료!」가 손님 말풍선이 아니라 **요리사 머리 위** 말풍선으로 표시. `m51Say(who, kind, x, z, staffId)`로 화자 ID 전달, `m51Quotes[]`에 최대 5개 보관.
  - 테스트 API: `quoteState()`, `say()`, `resetSayCooldown()`, `clearCelebration()`.

## 2) GPT #450 v5.8.0 버그
- **P0 동시 입실/HUD**: `m53CutUseShot`이 더 이상 침대 `reserved`/`state='in_use'`, 식탁 `reserved`/`in_use`를 건드리지 않음(렌더 전용 `m53virt`). `m53CutConvert`는 연출 손님을 정상 손님으로 1회 전환하되 **항상 퇴장**(객실 입실·예약 잔존 0, 남아 있으면 해제). `m51Tick`은 `c53_/m53cut` 손님을 정산·주문 루프에서 제외.
  - `m58HudInfo()`: 입실 = **실제 침대 예약(`reserved`)에 잡힌 손님의 서로 다른 객실 ID 수**, 대기 = 식사(`m51`/`waitServe`/`using`/`toService`)·컷신(`m53cut`)·퇴장 제외. `inRoom ≤ op` 강제.
- **P1 Undo 연출 취소**: `m44Undo` 성공 시 `window.__HA_M59_UNDO_HOOK__` 호출 → `m53CutCancel('undo')`(오버레이·배지 숨김, seen 미기록, 5초 자동 재시작 쿨다운, 연출 손님은 퇴장 전환) + `__HA_M51__.clearCelebration()`(감상 타임·임팩트·대사 제거) + `#m49Reaction` 숨김.
- **P2 2/5 객실 표기 통일**: `m46StepText`·`m49.decorateModel`·`m46UpdatePulse`를 m59에서 래핑 → `객실 N/3 (1/3→2/3→3/3)`, 규격 `4×4`, 비용 `400원`을 스토리 대사·팁·추천 자리 배지(`🟩 여기에 객실 4×4 세트를 지어요`)에 통일. 감상 타임/컷신 중 추천 배지 숨김.

## 3) 4계절 시스템 (m59_seasons.js)
### 주기·마이그레이션
- `season = floor((day - 1) / 7) % 4` (0 봄, 1 여름, 2 가을, 3 겨울), 7게임일/계절·28일/1년. 신규 호텔 봄 1일차, 기존 저장은 현재 `G.day`에서 자동 계산(저장 126키 무변경 — 별도 localStorage 키 `ha_m59_season`, `ha_m59_close`, `ha_m59_particles`만 사용).
- 상단 HUD `.toprow2`의 `#goalChip` 앞에 컴팩트 배지 `#seasonPill`(`🌸 봄` 등) — 384px 상단바 넘침 0(`m42_overlap_audit` 173상태 0건). 탭하면 「🌸 4계절 운영」 패널.

### 비주얼·연출 (뮤즈 #448 Hex 그대로)
- `m3_view.js` 최소 훅 6개: `backdrop()`(하늘·잔디 배경), `ground()`(잔디 오버레이 + 봄 꽃 점 / 가을 낙엽 더미 / 겨울 발자국·도로 눈), `decor()`(나무·꽃·관목·돌·아치 캐시 틴트 + 겨울 눈 캡), `windowCol()`(창문 글로우 색·배율), `weather()`(앰비언트 틴트·크로스페이드·날씨 입자·여름 구름 그림자) — **오버레이(라벨·버튼)보다 먼저** 그려 UI는 틴트 제외.
- 4벌 아틀라스 없음: 기존 아틀라스 프레임을 오프스크린 캔버스에 `source-atop` 틴트해 캐시(`m59TintCache`, 9~13개).
- 입자 pool 48개 고정 할당, 활성 상한 **48 / 24(줄이기) / 12(최저) / 0(OFF)** — 설정 「입자 연출」 버튼(`data-m59part`). 저사양(2코어 이하·2GB 이하) 자동 12. 화면 밖 입자는 그리지 않음.
- 전환: 1.7초 크로스페이드(`m59State.transition`), 상단 중앙 비차단 알약 배너 `#m59SeasonBanner`(2.5초 자동 / 탭 즉시 닫기 / 첫 전환 `.big`·반복 `.small`, `#m46Bubble`·`#m53Cut`·`#m51Show`·`#m49Reaction` 등과 겹치면 아래로 회피), 몽실 멘트(`lastMongsil`) + 손님 반응 말풍선 1줄(`lastReaction`, 전환 첫날 1회·연속 반복 금지, 컷신 손님 제외).

### 수익·지출 (GPT #450)
| 항목 | 봄 | 여름 | 가을 | 겨울 |
| --- | --- | --- | --- | --- |
| 수요 배수(`spawnT ÷ 배수`, 2.2~16초 클램프) | 1.05 | 1.10 | 1.00 | 0.85 |
| 성공 팁(`m34StaffWorkReward`·`m34OnCheckinDone`) | 1.00 | 1.05 | 1.00 | 1.05 |
| 테마 시설 ×1.15(없는 시설 제외 후 정규화) | 레스토랑 | 수영장·바 | 레스토랑 | 스파·레스토랑 |
| 전력 `power` × | 0.90 | 1.35 | 0.85 | 1.55 |
| 유지비 `maint` × | 1.00 | 1.00 | 1.00 | 1.05 |
- 인건비·객실 요금 고정. 냉난방은 **기존 power에 차액만 반영**(`power = powerBase + hvacDiff`, 이중 청구 0) — `previewClose(day)`/리포트에 `powerBase`, `hvacDiff` 별도 필드.
- 일중 가동/보유시간 적산: `updateGuests(dt)`에서 `ready/in_use/dirty` 가구의 `maint`·`power*0.25`를 dt로 적산 → 정산 시 평균 레이트 사용(자정 철거 꼼수 방지; 적산 시간 <0.5초면 즉시값 폴백).
- 초보 보호: **첫 7일(`day ≤ 7`) 계절 요금 변동 폭을 25%만 반영**(예: 봄 전력 ×0.90 → ×0.975). 잔고 유보 900원: 추가비용이 `cash - (임금+기본비용) - 900`을 넘으면 상한 축소 + `seasonDeferred`(미청구 차액) 명시, 기본 인건비·전력은 유지. 건설 전 `tryPlaceItem`/`m43ApplyPreset` 래핑으로 잔고 900원 미만 예상 시 경고 토스트 + `lowWarn.last`.
- 원자 정산: `txn = hotelId:gameDay:DAY_CLOSE`. `rollDay` 래핑 → 이미 기록된 txn이면 저장된 리포트 반환·차감 0(동일 자정 10회 호출 → 차감 1회·`dupCloses` 9). 새 정산은 기존 `rollDay` 체인을 카탈로그 가격 임시 스케일로 한 번 돌린 뒤 리포트(`maint/power/expTotal/net/cash` + `season*` 필드)를 보정·`saveState(true)` 후 `ha_m59_close`에 기록. 시즌이 바뀌면 커밋 후 배너 1회.
- 운영 탭 「🌸 4계절 운영」 카드(`ops:m59season`): 이번 계절 배수·테마 시설 가중치·첫 7일/900원 안내·최근 일일 정산의 계절 수익·지출(냉난방비 차액 별도 행)·입자 연출 설정. 일일 정산 모달에도 계절 손익 절 추가.

## 4) 산출물
- 스크린샷: `screenshots/m59_spring.png`, `m59_summer.png`, `m59_autumn.png`, `m59_winter.png`, `m59_four_seasons_grid.png`(2×2), `m59_seasons_spring_winter.png`(봄|겨울), `m59_kongi_fixed.png`(콩이+요리사+말풍선 2개+계절 배지)
- 리포트: `data/m59_report.json`
- 테스트: `tests/m59_seasons_qa.py` (A 정적 / A1 P0 / A2 P1 / A3 P2 / A4 콩이·말풍선 / B1 4계절 주기·배너·입자 / B2 경제·원자 정산 / B3 비주얼)
- 빌드 스탬프: 부품 모듈의 `build`·`copyVersion`·진단 표기 모두 `M5.9`로 통일(회귀 테스트 하드코딩 빌드 라벨 M5.8→M5.9 갱신)

## 5) 배포 · GitHub · Release
- 미니앱 `e087ab6f-3c6d-45a4-9a25-108b85a9c105` `mini-app update` 완료 (`code: updated`, 126 saved values kept) · `mini-app pull` md5 `14ca67c3a482c1683bfdd8d609b58b44` = 로컬 `index.html` md5
- 상태 보존: 직전 저장 덤프 `backup/m59_state_predeploy_fulldump.json` (126키, md5 `521c40779afc1a0c87d1247f5da6a549`) ↔ 배포 후 `backup/m59_state_after_fulldump.json` (md5 `521c40779afc1a0c87d1247f5da6a549`) — **126/126 키 바이트 동일** (`backup/m59_state_compare.json`)
- GitHub 커밋: `c0529ce` (feat M5.9) → `origin main` 푸시 (개인정보·저장값·`backup/` 미포함, 정적 grep 0건)
- GitHub Release: **`v5.9.0`** — `hotel-architect-m590-runnable.zip` (3,445,489 bytes · sha256 `4606312c17458d37c0804f748dc7b153554861ec15d392a44fd6080ae3342f83` · `index.html` 1,753,833B + 아틀라스 7장 + BGM) · 개인정보 grep 0건 · 다운로드 HTTP 200 · digest 일치
- Release URL: https://github.com/kdmgogogo999-lab/hotel-architect/releases/tag/v5.9.0
