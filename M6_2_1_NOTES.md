# M6.2.1 — 90점 돌파 (Round 8 P1 4건 + GPT #503 추가 P1 3건 + P2 핵심)

- **빌드**: `BUILD=M6.2.1` (페이지 끝 `data-build-end="M6.2.1"`, `__HA_M62__.build='M6.2.1'`, 진단 `build=M6.2.1`)
- **미니앱**: `e087ab6f-3c6d-45a4-9a25-108b85a9c105` (`몽글몽글 호텔 아키텍트`) · 소스 `mini-apps/hotel-tycoon/index.html`
- **Release**: `v6.2.1` · `hotel-architect-m621-runnable.zip`
- **중심 파일**: `m2_parts/m62_simplify_dopamine.js`

## 1. 뮤즈 Round 8 (`#502`) P1 4건

### A. [P1-1] 허니 우드 "팁 +15%" 실제 구현
- 원인: `M62_PACKAGES.honey.tipMult = 1.15` 와 카드 문구만 있고 실제 팁 계산에 곱하는 코드가 없었음.
- 수정 (`m62_simplify_dopamine.js`): `M62_HONEY_TIP_MULT = 1.15` · `m62ZoneHoneyMult(zoneId)`(그 방의 `G.m62.pkg[zoneId] === 'honey'` → 1.15) · `m62GuestHoneyMult(g)` · `m62JobHoneyMult(worker, j)`(서빙 job → 손님의 객실, 청소/수리 job → job.zoneId) · 공용 `m62ApplyTipBonus`.
  - 적용 경로 **전부**: ① 체크인 접수 팁(1원 → 1.15) ② 커플 체크인 ×1.3 뒤에도 허니 곱 ③ 서빙 팁(바·레스토랑 serve 3원 → 3.45) ④ 청소·수리 팁(1원 → 1.15) ⑤ 단골 보너스 팁(실제 팁 기준과 곱) ⑥ 몽글타임 ×2.0 과 곱(`3.45×2 = 6.9`). `stats.honeyTips` 에 허니 추가분 누적.
- 실측(natural vs honey 동일 조건): 체크인 1 → **1.15** · 서빙 3 → **3.45** · 청소 1 → **1.15** · 피버 시 서빙 6 → **6.9** · 피버 시 청소 2 → **2.3** (= 정확히 ×1.15). 저장·재로드 후에도 `pkg` 영속으로 배수 유지.
- **팁 경로 정리(문서화)**: 이 게임의 팁은 ⓐ 체크인 접수 팁(1원×계절, 커플 ×1.3) ⓑ 직원 성공 팁(서빙·청소·수리: 3/1/1원×계절) ⓒ 바·레스토랑 서빙 팁(ⓑ의 serve) ⓓ 단골 보너스(실제 팁 ×25%) — 이 모두에 허니 ×1.15 · 몽글타임 ×2.0 이 곱으로 일관 적용된다(체크아웃 별도 "팁" 지급은 원래 없다).

### B. [P1-2] 구 세이브 같은 세션 로드 시 `G.m62` 전체 초기화
- `restoreSnap` 래퍼: `snap.m62` 가 없는 구 세이브면 `G.m62 = m62DefaultState()` 로 **통째 교체** + 일시 캐시(`m62SvcSeen`·`m62LastSimMs`) 초기화.
  - `counterStart=false` 뿐 아니라 `feverUntil=0` · `streak=0` · `maxStreak=0` · `regulars=[]` · `regularNow={}` · `regularTipPaid={}` · `polaroids=[]` · `polaroidDays={}` · `restUntil=0` · `restRemainingMs=0` · `missionShown/Done/RewardPaid=false` · `pkg={}` · `stats` 전부 0.
- 같은 세션에서 이전(정상 m62 포함) 스냅샷을 다시 로드하면 그대로 복원됨(대조군 검증).

### C. [P1-3] 패키지 교체 보안 — 사전 검증 · 같은 테마 차단 · paidCost · 추가 가구
- **같은 테마 차단**: `m62SwapPackage` 가 `oldKey === newKey` 면 즉시 중단(차액 0 무료 재생성 0). 교체 모달의 현재 테마 카드는 `disabled` + `data-m62cur` + 문구 `현재 적용 중`(✓ 적용 중).
- **paidCost 실제 지불 기준**: 새 테마 가구의 `paidCost` 는 카탈로그 원가(합 357원)를 덮어쓰지 않고 **누적 지불액**(`oldPrice + diff`, 예: natural→honey 800 · →cloud 1400 · 다운그레이드 cloud→natural 도 1400 유지·환급 없음)을 카탈로그 가격 비율로 분배(합 = 지불액, 마지막 가구가 잔액). `G.m52sets[z].total` 도 동일.
- **사전 검증**: `m62PrecheckSwap(z, layout)` — 방 안 통로 연결 + 문 위치 후보(기존 문 우선 → 벽 후보, 문을 열면 바깥 4방향 중 하나가 reach 가능) + 배치를 **결제·교체 실행 전**에 시뮬레이션. 실패 시 `❌ 문 위치·통로를 맞출 수 없어 교체를 멈췄어요 (차감 0원)` — 차감·인스턴스 변경·성공 토스트 0건. 사후 검증 실패 시에도 백업으로 전부 되돌림(차감 0).
- **추가 가구 보호**: 방 안의 패키지 외 사용자 추가 가구는 삭제 전에 확인 모달(`🪑 직접 추가한 가구 N개 — 환급 +X원 하고 새 테마로`) → 확인 시 `m44 refundOf`(플레이 100%)로 환급(현금 +, `daily.refunds` +) 후 교체. 취소 시 변경 0. 확인 전에는 차감 0.
- `__HA_M62__.precheckSwap(zoneId, key)` 노출.

### D. [P1-4] 몽글타임 "진짜 5연속" + 팁 ×2.0 범위
- **불만족 체크아웃(<4★) 즉시 리셋**: `reviewAfter` 래퍼에서 `stars < 4` 리뷰면 `m62BreakStreak()` → `streak = 0` (연속이 2 이상일 때만 토스트). 불만족은 단골 등록도 안 됨(기존).
- **식당·바 매출은 만족 이용만**: `addRevenue` 시점이 아니라 손님 `svcOk` 증가(유료 이용 완료) + `g.satisfaction >= M62_MEAL_MIN_SAT(60)` 인 경우만 `m62ScanGuestServices()`(틱)에서 손님당 1회 카운트. 불만족 이용·중복 호출은 카운트 0.
- **시간창**: 마지막 만족 이벤트에서 `M62_STREAK_WINDOW(240초 게임시간)` 이 지나면 연속 초기화(`noteSatisfied`/틱).
- **팁 ×2.0 범위**: 체크인 팁(커플 ×1.3 포함) · 직원 서빙/청소/수리 팁 · 바/레스토랑 서빙 팁 · 단골 보너스까지 모두 ×2.0 (허니 ×1.15 와 곱). `stats.feverTips` 누적.

## 2. GPT Round 8 실플레이 (`#503`, 87.3) 추가 P1 3건

### E. [GPT ①] 첫 미션 실제 활성 wall-clock 타이머 (배속 무관)
- 원인: `restUntil` 이 `G.gameTime` 기준이라 3x 배속에서 약 30초 만에 첫 미션이 등장.
- 수정: 상태 `restRemainingMs`(기본 90,000ms = 90초) 추가. `simulate` 래퍼의 `m62OnSimFrame()` 이 **틱 사이의 실제 경과(`performance.now`, ≤250ms 갭만 인정)** 만큼만 차감 → 배속(1x/2x/3x)과 무관하게 실제 60~120초(기본 90초). 시뮬레이션이 멈추면(일시정지·타이틀·오프닝·백그라운드) `simulate` 가 안 돌아 누적 0. `restRemainingMs`·`restPending`·`advanceActiveMs` 노출.
- 기존 **계절 사건 퀘스트(m601)** 는 `m62SeasonQuestHidden()`(카운터 시작 호텔에서 첫 방 완성 전 ~ 휴식 종료 전) 동안 `m601QuestTick` 래퍼가 스폰을 막고 `m62SyncUi` 가 `.m601-quest-chip` 배지를 제거 → 휴식 종료(첫 미션 등장) 후 재개.
- M6.2.0 세이브 호환: `restRemainingMs` 없는 진행 중 휴식은 남은 게임시간으로 1회 환산.

### F. [GPT ②] 단골 +25% 실제 팁 기준 + 미결제 대기자 차단
- 원인: 단골 보너스가 숙박료(`roomRate × 25%`) 기준이었고, `checkinDone` 훅에서 방 배정·결제 성공 여부와 무관하게 지급됨.
- 수정: `checkinDone` 래퍼에서 **실제로 체크인 팁이 지급된 거래**(`totalDelta > 0`)이고 `g.state === 'toRoom' && g.hadRoom && g.stayZoneId` 인 성공 체크인일 때만 `regBonus = round(실제 팁 × 25%, 0.01)`. 미결제/대기(`checkin`)·퇴장(`toExit`) 손님은 보너스 0·팁 0. `regularTipPaid[g.id]` 로 1회 가드.
  - 예: natural 체크인 팁 1원 → 보너스 **0.25원**(총 1.25) · 허니 1.15 → **0.29**(총 1.44) · 피버 시 ×2. `lastRegularTip = { actualTip, bonus, pct:0.25, honeyMult, feverMult … }`.

### G. [GPT ④] 목표 집계 전층(`floors[0..4]`) 기준
- `m62AllFloorZones()` — `M61.floors` 의 해금된 층 전체 zones 합집합(미준비 시 `G.zones` 폴백). `m62NextGoal()` 의 방 수·레스토랑 수·2층 해금 판정을 전부 전층 기준으로 계산 → 5F 호텔에서 2F(빈 층)를 보고 있어도 `'방 2개 만들기'` 로 되돌아가지 않음(층과 무관하게 같은 다음 목표).

## 3. P2 핵심
- **`m62ItemVisible` 전체 검사**: `allowedZones` **전체 배열**을 순회해 미검증 시설이 하나라도 있으면 숨김(`'*'` 제외). 아이템 id·이름·설명·zone·categoryId 에 `수영장|수영|파도풀|인피니티풀|풀장|댄스|미러볼|비트 플로어|DJ 몽글|pool|dance` 가 있으면 숨김. CATALOG 126종 → 노출 120종(숨김 정확히 POL01~03·DAN01~03), 가구 시트 0건.
- **폴라로이드 획득일**: `G.m62.polaroidDays[key] = {day, at}` 저장, 앨범은 조회 당일이 아닌 **실제 획득일** `📅 N일차 획득` 표시(재로드 유지, 기록 없는 구 세이브는 `이전에 획득`).
- **첫 계절 미션 보상 통일**: `M62_MISSION_REWARD = 150` (계절 사건 퀘스트 +150원과 통일) — 완료 토스트·`mission().reward` 모두 +150원.
- **새 시설 실화면 스크린샷**: `screenshots/m621_new_facilities_verified.png` — 패키지 모달을 **닫은 뒤** 연 진짜 `✨ 새 시설 — 단계별 해금` 모달(레스토랑·바·스파·헬스장 4종만, 수영장 0건).
- **테스트 경로**: 신규 QA 는 `Path(__file__).resolve().parents[1]` 기준 상대 경로(`HOTEL_TYCOON_DIR` 로 덮어쓰기 가능) — 저장소만 받아도 재실행 가능.
- 리뷰 롤백 시 현금 보상 없음 확인: `m37AddFacilityReview` 는 reviews/stats/rep 만 변경(현금 없음) — m62 래퍼의 리뷰 롤백이 전부 원복.

## 4. 검증 (384×824 · WebGL 차단)
- 신규 `tests/m621_round8_fixes_qa.py` ALL PASS (`data/m621_report.json`):
  - S1 정적(BUILD=M6.2.1 · m62 P1/P2 기능 상수·API · 노트/README/ROADMAP · 상대경로)
  - S2 허니 팁 실측 (체크인 1→1.15 · 서빙 3→3.45 · 청소 1→1.15 · 피버 6→6.9 · 단골 0.25/0.29 · 피버 (1+0.25)×2=2.5 / (1.15+0.29)×2=2.88 · 재로드 1.15 유지)
  - S3 구 세이브 같은 세션 로드 → G.m62 전체 초기화(전 필드 0) · UI 초기화 · 대조군 복원
  - S4 교체 보안 (문 사전 검증 실패 → 차감·변경·성공 토스트 0 · natural→honey 400원·paidCost 합 800 · 같은 테마 차단·모달 비활성 `현재 적용 중` · 추가 가구 확인+환급 20원 · cloud 1400 · 다운그레이드 차액 0·기준 1400 유지)
  - S5 진짜 연속 (4연속 → 불만족 2★ 리셋 0 · 만족 식사만 1회 · 불만족 식사 0 · 300초 경과 리셋 → 1부터 · 5연속 발동)
  - S6 P2 (126→120 노출 · 가짜 allowedZones/이름/설명 차단 · 시트 0건 · 획득일 1일차 유지·재로드 · 미션 +150원)
  - S7 스크린샷 `m621_new_facilities_verified.png` (모달 닫힘 확인 후 새 시설 4종 촬영)
  - S8 GPT #503 (①②④): 게임시간 300초 흘려도 restRemainingMs 유지(89934ms) · 휴식 중 계절 퀘스트 tick null·배지 0 · 실제 59초 미등장 → 91초 등장 · 휴식 후 계절 퀘스트 해제 · 미결제/대기 단골 0 · 성공 체크인 실제 팁 1원×25%=0.25(총 1.25) · 중복 0 · 2~5F 해금 후 2F(빈 층)에서도 전층 집계로 `방 2개 만들기` 회귀 0(레스토랑 목표 동일)
- 회귀: `m62_simplify_dopamine_qa` · `m613_p1_sweep_qa` · `m612_integrity_qa` · `m611_crossfloor_qa` · `m61_multifloor_qa` · `m602_hotfix_qa` · `m601_polish_qa` · `m60_couples_qa` · `m59_seasons_qa` ALL PASS · `verify_m1` 18/18 · `m42_overlap_audit` 173상태 0건.

## 5. 배포 · 릴리스
- **미니앱 배포**: `mini-app update e087ab6f-3c6d-45a4-9a25-108b85a9c105 --file mini-apps/hotel-tycoon/index.html --seen p4Ierb…` → `ok: updated` (페이지 + 9파일, 131 saved values kept). `mini-app pull` 로 내려받은 페이지 md5 `37b1be511b2e69debda1342567dd5a33` = 로컬 빌드와 바이트 동일(2,260,888 bytes).
- **저장값 보존 131/131**: 배포 전 `backup/m621_state_predeploy_fulldump.json` ↔ 배포 후 `backup/m621_state_after_fulldump.json` — 누락 0 · 추가 0 · 변경 0 · 실값 525,309 bytes 동일, agg md5 `755db49d8820c83e6d5008a08649fb29` 양쪽 동일 (`backup/m621_state_compare.json`, `identical: true`).
- **GitHub**: `kdmgogogo999-lab/hotel-architect` `origin main` 푸시 (noreply 작성자) — 커밋 `1c6567b` (기능·QA·문서) + 이 노트 커밋.
- **Release `v6.2.1`**: https://github.com/kdmgogogo999-lab/hotel-architect/releases/tag/v6.2.1 (release id 501540099) · `hotel-architect-m621-runnable.zip` 3,603,220 bytes · sha256 `d540b6fd486f62dfd140b6a27d9d4dffbbc882f62178497de238254508ad7692` · 다운로드 HTTP 200·같은 해시 확인 · 개인정보 스캔 0건.
