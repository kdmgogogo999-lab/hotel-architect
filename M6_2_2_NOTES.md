# M6.2.2 — GPT 90점 돌파 (2F 확장 · 교체 정산 · 수리 목표 · 뮤즈 #505 P2)

- **빌드**: `BUILD=M6.2.2` (페이지 끝 `data-build-end="M6.2.2"`, `__HA_M62__.build='M6.2.2'`, 진단 `build=M6.2.2`)
- **미니앱**: `e087ab6f-3c6d-45a4-9a25-108b85a9c105` (`몽글몽글 호텔 아키텍트`) · 소스 `mini-apps/hotel-tycoon/index.html`
- **Release**: `v6.2.2` · `hotel-architect-m622-runnable.zip` (공개 업로드·HTTP 200·sha256 확인)
- **중심 파일**: `m2_parts/m61_floors.js` · `m2_parts/m62_simplify_dopamine.js` · `m2_parts/m40_extras.js` · `m2_parts/m51_extras.js` · `m2_parts/m3_view.js`
- **목표**: GPT Round 9 `#506`(88.0) P1 3건 + P2 1건, 뮤즈 Round 9 `#505`(90.4) 잔여 P2 4건 마감.

## A. GPT #506 P1 3건 + P2

### A1. [P1] 빈 2F~5F 개방 후 패키지·복도 `'자리 없음'` 막힘 해소 — 상층 자동 랜딩
- 원인: 2F~5F 는 빈 부지로 열리는데 엘리베이터/계단 코어·연결 복도가 없어 `m43PresetBestSpot`(추천 슬롯)·`m40CorridorExtList`(복도 확장)가 모두 null → 충분한 코인이 있어도 `방을 지을 자리가 없어요` / 버튼 `자리 없음`.
- 수정(`m61_floors.js`):
  - 각 층에 `landed` 플래그(기본 1F만 true) 영속 — 상층 해금 시(및 구 세이브처럼 열려 있으나 구역이 없는 빈 층 감지 시) **1회 자동 랜딩**.
  - `m61AddLandingCorridor(f)`: 중앙에 **5×2 연결 복도**(`m62landing:true` · 카펫 · 외곽 벽 · 문 `(bx,by+2)`)와 바로 아래 **무료 계단 코어 `COM02`**(`source:'landing'` · `state:'ready'` · `paidCost 0` · `paidPrice` 정상)를 생성. 아래 층(또는 자기 층)에 ready 수직 코어가 없으면 `m61AddLandingTransitNearHub(f)`가 허브(복도→로비→객실→식당→바→스파→헬스장) 벽 하나를 문으로 바꾸고 바깥에 무료 계단 코어를 함께 둬 **1F↔상층 실제 연결**.
  - 모든 랜딩 타일은 `pf/pw/pd=false` → 돌려도 환급 0(악용 방지). `m61EnsureLanding(f)` 는 구역이 이미 있으면 아무 일도 하지 않음. `m61Unlock` 끝·`m61SwitchFloor` 안·`restoreSnap` 복원 직후 호출. `__HA_M61__.ensureLanding / landingInfo / landingLog` 노출.
  - `m62EnsureLandingHere()` → 패키지 모달 열기/개설 시 현재 상층에 랜딩 보장(구 세이브 방어). `m40EasyState()` 에서도 이지 모드 진입 시 보장.
  - `m3_view.js`: 상층에 자동 랜딩이 생겨도 객실이 없으면 기존 상층 안내(`N층 객실/복도를 지어 보세요`)를 계속 표시(`_m611HasRoom`).
- 실측: 신규 게임 → `2F` 해금(3,000원만 차감, 랜딩 무료) → 2F 복도(10..14,7..8) valid + 계단 `COM02` ready → `quoteRoom` 457원·`corridorQuote` 490원 유효 → UI `방 붙이기` → `포근 내추럴` 카드 → 2F 객실 valid(400원) → `복도 확장` 버튼 클릭 → 폭 5→10칸(+430원) + 토스트 `복도 +5칸 확장!`. 1F 입구→2F 객실 실제 경로 존재. 레거시 빈 상층(3F) 강제 진입 시에도 랜딩 자동 생성.

### A2. [P1] 다운그레이드→재업그레이드 환급·과금 정책 통일 & 결제 전 차액 명시
- 규칙(단순·투명): **다운그레이드 차액은 환급하지 않고 누적 지불 크레딧으로 보존** — 올릴 때 이미 낸 금액을 빼고 차액만 결제.
- `m62ZonePaidBasis(z, oldKey)`: `G.m52sets[z.id].total` 이 `pkg_*` 레코드면 그 누적 지불액, 없으면 기존 패키지 가격.
- `m62SwapQuote(z, newKey)` → `{ ok, same, curPaid, price, diff: max(0, price−curPaid), refund: 0, newBasis: max(curPaid, price), policy }`.
- `m62SwapPackage`: `totalBasis = max(curPaid, price)` 로 `G.m52sets[z.id].total`·가구 `paidCost`(카탈로그 비율 분배, 합 = totalBasis) 동기화. 스왑 카드·확인 모달·토스트에 `추가 결제 N원` / `추가 결제 0원 · 환급 없음`.
- `M62_SWAP_POLICY = '다운그레이드 차액은 환급 없이 재업그레이드에 그대로 써요 · 올릴 땐 이미 낸 금액을 빼고 차액만 결제'` — 교체 모달 하단·추가 가구 확인 모달에 한 줄 표기(`이미 낸 금액 1,400원은 그대로 인정돼요 — ...`). `__HA_M62__.swapQuote / paidBasis / policy` 노출.
- 실측: `클라우드(1,400) → 내추럴(400) → 클라우드(1,400)` = 추가 결제 0원·환급 0·총 지출 1,400원·`paidCost 합 1,400 == rec.total 1,400 == (지출−환급)` 오차 **0원**, 반복 교체에도 추가 차감 0. (natural→cloud 최초 업그레이드만 차액 1,000원.)

### A3. [P1] 고장 객실 → `'방 2개 만들기'` 목표 회귀 차단 + 레스토랑 목표 안내
- `m62NextGoal`: 전층 객실을 `roomsAll`(존재 전체·고장 포함)과 `roomsBroken`(`__HA_M602__.roomStatus(z)` 의 `brokenBed||status==='broken'`)으로 구분.
- 순서: … → `roomsAll<1` 방 만들기 → **`roomsBroken>0` → `🔧 고장난 객실 수리 — 수리공 고용·원터치 수리`** → `roomsAll<2` 방 2개 → 체크인 3 → 레스토랑 …
- 레스토랑 목표 문구: `🍽️ 레스토랑 — ✨ 새 시설 · 3객실·인력 비용`.
- 실측: 3객실 중 2객실 고장 → 목표 `🔧 고장난 객실 수리 — 수리공 고용·원터치 수리`(방 2개 회귀 0, 체크인 0이어도 수리 우선), 수리 후 `🍽️ 레스토랑 — ✨ 새 시설 · 3객실·인력 비용`. 칩 텍스트 잘림 0(실측 폭 191.7/209.5px < 244px 박스).

### A4. [P2] 방 패키지 완성 후 설치 패널 자동 닫기
- `m62CloseInstallPanel()` → `selected=null · inspectorOpen=false · #inspectPanel .show 제거 · stats.panelCloses++`. `m62BuildPackage` 성공 직후·`m62SwapPackage` 성공 직후 호출.
- 실측: 검사 패널 연 상태에서 `방 붙이기 → 내추럴` → 패널 `display:none`, 90초 후 첫 미션칩 중앙 `elementFromPoint` = 칩 내부(`m62MissionText`)·패널 겹침 0px·컨텍스트 바 숨김. 교체 직후에도 패널 자동 닫힘.

## B. 뮤즈 #505 잔여 P2 4건
1. **다운그레이드 확인 문구 정책 한 줄** — A2 `M62_SWAP_POLICY` 로 통합(모달·확인 모달·토스트).
2. **`svcOk` 시점 만족도 기록 정합성** — `m62SvcDone(g, src, sat)`: 완료 순간의 만족도(`sat` 인자)로 `>= M62_MEAL_MIN_SAT(60)` 판정 후 즉시 `m62NoteSatisfied('meal')`. `m51ServeNow`(식당)가 `g.satisfaction` 갱신 직후 `window.__m62SvcDone(g,'restaurant',g.satisfaction)` 호출, `serveDone`(바) 래퍼도 완료 직후 호출. `m62SvcSeen` 로 중복 0, 틱 스캔은 안전망(`stats.svcImmediate/svcScanned`). 로드 시 `m62SeedSvcSeen()`.
3. **하단 바 영문 약자 정리** — `🤝 FA` → `🤝 인재`(title `FA 시장 — 경력직 인재 영입`). 하단 바 텍스트 `FA` 0건.
4. **첫 90초 미션 타이머 프레임 드랍** — `M62_FRAME_GAP_MAX=1000` · `M62_FRAME_GAP_CLAMP=250` · `m62ApplyFrameGap(ms)`: ≤1,000ms 갭은 실제 경과로 반영, >1,000ms(백그라운드 등)만 250ms 클램프. 실측: 30,000ms 갭 → 250ms만 차감, 400ms 갭 → 400ms 차감, 400ms×225회 → 정확히 0ms에서 미션 등장.

## C. 검증 · 회귀
- **신규**: `tests/m622_gpt90_qa.py` (S1 정적 · S2 2F 랜딩/개설/복도 · S3 교체 정산/모달 · S4 수리 목표 · S5 패널 자동 닫힘/칩 · S6 P2 3건 · S7 스크린샷 2종) **ALL PASS**.
- **기존 회귀 전수 PASS**: `m621_round8_fixes_qa.py` · `m62_simplify_dopamine_qa.py` · `m613_p1_sweep_qa.py` · `m612_integrity_qa.py` · `m611_crossfloor_qa.py` · `m61_multifloor_qa.py` · `m602_hotfix_qa.py` · `m601_polish_qa.py` · `m60_couples_qa.py` · `m59_seasons_qa.py` · `verify_m1.py` 18/18 · `m42_overlap_audit.py` 173상태 0건.
- **테스트 의도적 적응(동작 변경 반영, 문서화)**:
  - `m61_multifloor_qa.py` S3: 1F 랜딩 계단이 입구 근처라 `toExit` 관측이 짧아짐 → 5F 체류 후 1F 복귀 관측(또는 청소 완료 후 퇴장)으로 판정. 랜딩 코어는 수동 코어 수(`manualTransits`)와 분리해 검증.
  - `m611_crossfloor_qa.py` S2: 고정 간격 스폰이 RNG 주기와 공명해 한 층만 serviceChance 롤을 계속 놓치는 현상 방지용 미세 스폰 지터 추가. S3: '미완공 엘리베이터뿐' 전제를 위해 자동 랜딩 계단 제거. S4: 상층 안내는 랜딩 후에도 객실이 없으면 표시.
  - `m621_round8_fixes_qa.py` S8 / `m61`: 2F 해금 시 자동 랜딩 복도 1개 존재·목표 문구 변경 반영.
- **스크린샷**: `screenshots/m622_2f_unlock_and_build_ok.png` · `screenshots/m622_repair_goal_and_swap_policy.png`.
- **배포**: 미니앱 배포 전 131키 스냅샷 백업(`backup/m622_state_predeploy_fulldump.json`) → 배포 → pull md5 `569e283d92d9498ffb49cff02ac0aef3` == 로컬 빌드 md5 → 저장값 **131/131 바이트 동일 보존**(525,309 bytes · agg md5 `9384aad8eabf9ff614f7dbc8aa908565`, `backup/m622_state_compare.json` identical true).
- **GitHub**: `kdmgogogo999-lab/hotel-architect` main 커밋 `aa663f7` 푸시(noreply 이메일, 개인정보/저장값 JSON 제외) + Release [`v6.2.2`](https://github.com/kdmgogogo999-lab/hotel-architect/releases/tag/v6.2.2) (`hotel-architect-m622-runnable.zip`, 3,609,709 bytes · sha256 `1d80dc7a7b0c7220fd1e4fdea8b31b3fbd52cf1daf71a01d9ebc63705b773bac`, HTTP 200·sha256 일치 확인).
- **구현 커밋**: `aa663f7` · **문서 커밋**: 이 노트 갱신 커밋.
