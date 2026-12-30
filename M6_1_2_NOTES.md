# M6.1.2 — 재결제·리뷰복사 P0 2건 + 팁합산·바 최적화

- **빌드**: `BUILD=M6.1.2` (페이지 끝 `data-build-end="M6.1.2"`, `__HA_M612__.build='M6.1.2'`, 진단 `build=M6.1.2`)
- **미니앱**: `e087ab6f-3c6d-45a4-9a25-108b85a9c105` (`몽글몽글 호텔 아키텍트`) · 소스 `mini-apps/hotel-tycoon/index.html`
- **Release**: `v6.1.2` · `hotel-architect-m612-runnable.zip`

## 1. 원인과 수정

### A. [P0 ① · GPT #487] 결제 완료 식사 중 저장→재로드 시 동일 주문 재조리·재결제
- 원인: `snapshot()` 이 손님의 `g.m51` 주문 상태를 저장하지 않고 `m51OrderLog`/결제 마커도 메모리에만 있었다. 재로드 후 `g.state==='using'` + `serviceType==='restaurant'` 손님이 `m51AdoptGuests()` 에서 **새 주문(`M51_PHASE.ORDER`)** 으로 편입되어 요리 재시작·재결제가 발생.
- 수정 (`m51_extras.js` · `m612_fixes.js`):
  - `g.m51` 주문 상태(`orderId`, `phase`, `orders`, `dishId`, `eatT`, `paid`, `paidOrderId`, `inventoryDeducted`, `tableUid`, `zoneId`, `claim`, job id 등 37필드)를 `snapshot()` 에서 **완전 영속화**(`snap.guests[i].m51`)하고, m51 작업 모드(`job.m51` = take/cook/pickup/deliver)도 함께 저장·복원.
  - `G.m51 = { paidOrderIds, deductedOrderIds, rewardedZones }` 영속 저장소 도입 — `m51ServeNow` 결제는 `o.paid || m51PaidMarked(orderId)` 가 아니고 `rec.payments<1` 일 때만 1회(`m51MarkPaid`), 조리 단계 식자재 차감도 `!m51DeductMarked(orderId)` 일 때만 1회(`m51MarkDeducted`).
  - `m51ResumeAfterLoad()`: 로드 후 ① 이미 `PAID`/`SERVED` 또는 `paid===true`/`svcPaid` 인 손님은 어떤 단계로 저장됐든 `phase=EAT` 로 복원해 **재조리·재결제·재고 차감 없이 남은 식사 시간만 소비 → 정상 퇴실**, ② `WALK` 손님은 `seatPath` 로 경로 1회 재계산(층·테이블 검증), ③ 테이블/구역/층이 안 맞는 유령 상태는 좌석 반납·퇴장(결제 0).
  - 레거시(M6.1.1) `using` 저장은 `m51AdoptGuests()` 가 새 주문으로 편입하지 않고 base `using` 분기가 잔여 시간만 소비하고 정상 종료(이미 `svcPaid` 면 재결제 0). `state==='m51'` 인데 주문 상태(`g.m51`)가 없는 유령은 `resume`→퇴장 정리.

### B. [P0 ② · GPT #487] 층 왕복 시 식당·바 완공 칭찬 리뷰·명성 무한 반복 생성
- 원인: 다층에서 `G.zones` 는 **표시층(ctx) 배열만** 가리켜 `m37FacBuilt()` 가 층을 바꿀 때마다 완공 여부가 뒤집혔고, `m37FacilityTick()` 이 `m37FacPrev[key]` 전환을 감지할 때마다 `m37OnFacilityBuilt()` (칭찬 리뷰 +2 · `rep.grade`·factor 상승)를 반복 호출.
- 수정 (`m34_extras.js`):
  - `m37FacBuiltZones(key)`/`m37FacBuilt(key)` 를 **호텔 전체 `M61.floors[0..4]` 시설 상태** 기준으로 변경(표시층 무관).
  - `G.m51.rewardedZones['fac:'+facilityKey]` **영구 1회 마커** — 최초 완공 시에만 보상(마커가 있으면 철거 후 재건에도 무보상). 로드 시 이미 완공된 시설은 `baseline:true` 기준선만 기록(업그레이드 직후 재보상 0).

### C. [P1 ③ · GPT #487] 층간 바 이동 경로 재계산 최적화 + 바 정상 유료 서비스
- `m611ValidateServiceStates` 의 층간 `toService` 분기가 매 틱 `m61FindPathToInst`(멀티층 Dijkstra)를 다시 돌리던 것을, `g.m612PathSig = serviceUid|serviceZoneId|floor|repRev` 서명이 같고 경로가 남아 있으면 **재사용**(`pathReused`)하도록 변경 — 목표 변경·토폴로지 변화(블록)·층 이동 완료 시에만 재계산(`pathRecomputed`).
- 층간 바 유료 서비스: 2F 객실 손님이 1F 바로 이동 → `serveDone` 결제 1회(`barServed +1`, `daily.rev.bar` 1회), 퇴실까지 추가 결제 0.

### D. [P1 · 뮤즈 #486] 팁 플로팅 합산·상한 + 토스트 최대 2줄
- `addFloat` 래퍼(`m612_fixes.js`)가 `'팁 +N원'` 플로팅을 **같은 구역(2타일 버킷)+1.2초 윈도우**에서 합산해 `"팁 +12원"` 하나로 표시. 화면 동시 표시 상한 **3개**(초과 시 가장 가까운 기존 팁에 합산 — 금액 유실 0).
- `showToast` 래퍼 + `.toast.m612-stack` CSS: 토스트를 **최대 2줄 스택**으로 표시(각 줄 1줄 고정·말줄임, 3번째가 오면 오래된 줄 즉시 제거, 중복 문구 병합, 2초 후 자동 숨김). 내부 `toast()` 훅(`hookToast`)도 스택을 통과하도록 재연결.

## 2. 검증 (384×824 · WebGL 차단 · 384×369 레일)

- **신규 `tests/m612_integrity_qa.py` ALL PASS** (`data/m612_report.json`)
  - S2(P0①): 식사 중(PAID) 저장 → **완전 재로드 10회** 모두 `phase=eat · paid · svcPaid` 유지, 재주문·재조리 job 0, 식당 매출·서빙 카운트·재고·잔액 변화 0·이어하기 후 잔여 식사만 소비하고 정상 퇴실(리뷰 +1). 레거시(m51 없는 `using`)도 새 주문 0·재결제 0로 정상 퇴실.
  - S3(P0②): 유령 m51 4종(층 불일치·테이블 없음·구역 불일치·주문 상태 없는 m51) 강제 주입 → 로드 정리 `ghostCleaned=3` + adopt 정리 1 → **잔존 유령 0 · 결제/매출/재고/리뷰 변화 0**.
  - S4(P0②): 일시정지 `1F↔5F` 20회 왕복(40전환) → **신규 리뷰 0 · 명성(rep) 변화 0.00 · 보상 중복 0원 · 마커 변화 0**. 신규 수영장 완공은 최초 1회만 보상(+2리뷰), 이후 왕복 20회·철거 후 재건에도 재보상 0.
  - S5(P1③): 2F→1F 바 이동 `pathReused=77 · pathRecomputed=0`(측정 시작 전 이미 1회 계산·이후 전부 재사용; 별도 추적에선 최초 1회 재계산 확인), 바 유료 서비스 결제 1회(`barServed +1`, 누적 바 매출 유지, `svcOk=['bar']`, 도착층 0=1F).
  - S6: 384×369 컴팩트 레일 `c3` 1버튼 46×44 실제 탭 → 층 목록 팝오버(5행) 열림 → 2F 행 탭 전환 성공 · `"2층 여는 비용"` 12.5px(구 문구 0).
  - S7(뮤즈): 같은 구역 4×`팁 +3원` → `"팁 +12원"` 1개(합산 3회) · 먼 6곳 팁 추가 시 동시 `<=3`(max 3) · 금액 합계 유실 0 · 토스트 3연속 → 2줄만(오래된 줄 즉시 제거 1, `nowrap` 1줄 고정) · 중복 병합 · 2초 후 자동 숨김.
- **회귀 ALL PASS** (M6.1.2 빌드 기준 재실행):
  - `m611_crossfloor_qa` ALL PASS (층간 식당 서빙 12회 · 유령 0 · `pathReused 0/Recomputed 0` · 배지·배너 겹침 0 · `2층 여는 비용` 12.5px)
  - `m61_multifloor_qa` ALL PASS (5F 사이클 · 뷰 프리미엄 0/3/6/9/12% · 레일 46×44 · HUD 잘림 0 · 오프닝 정지 · 교체 Undo)
  - `m602_hotfix_qa` ALL PASS (청결<70 100회 스트레스 0정지 · 겨울 커플 전용 · 3★ 교체 바 · 오프닝 3컷)
  - `m601_polish_qa` ALL PASS (원자 저장/체크아웃 재로드 · 롤백 · zone lock · HUD 3명 잘림 0)
  - `m60_couples_qa` ALL PASS · `m59_seasons_qa` ALL PASS
  - `verify_m1` **18/18 passed**
  - `m42_overlap_audit` **173상태 issue 0건** (`by_type {}`) — `.m612-toast-line` 말줄임 제거(자연 줄바꿈·문구 잘림 0) + 좁은 띠에서 스택 높이 56px 초과 시 오래된 줄 덜어내기로 해소
- **스크린샷**: `screenshots/m612_tip_grouped_and_clean.png` · `screenshots/m612_floor_unlock_cost_and_list.png`.

## 3. 파일
- 신규: `m2_parts/m612_fixes.js` · `tests/m612_integrity_qa.py` · `M6_1_2_NOTES.md` · 스크린샷 2장
- 수정: `m2_parts/m51_extras.js` · `m34_extras.js` · `m611_fixes.js` · `m3_style_extra.css` · (버전 표기) 각 파트/테스트 · `build_m3.py` · `README.md` · `ROADMAP.md`

## 4. 배포 · 보존 · 릴리스
- **배포**: `mini-app update e087ab6f-3c6d-45a4-9a25-108b85a9c105 --file mini-apps/hotel-tycoon/index.html --seen p4IerbzxtRaSaJRCLhanBBftZLYU1Q0qElul-f5fkA10` → `code: updated` (index + 9 files, 131 saved values kept). `mini-app pull` md5 `8b320b409c7aa09d4bdd4cf153ca54f8` = 로컬 `index.html`(2,128,856 B) 바이트 동일.
- **상태 보존**: 배포 직전 `mini-app state get` → `backup/m612_state_predeploy_fulldump.json`(+`m612_state_predeploy_values.json`, 131키) · 배포 후 `m612_state_after_fulldump.json`(+`_after_values.json`) → **131/131 키 내용 바이트 동일**(missing 0 · extra 0 · diff 0 · agg md5 `d03fc71a94a4d6cc4c8ff3b2dc380cea` 양쪽 동일 · `backup/m612_state_compare.json` identical true; 큰 값 13키는 tool-results 스필 파일 본문까지 비교).
- **GitHub**: `kdmgogogo999-lab/hotel-architect` `main` — 커밋 `16e5849` (feat: M6.1.2 …) · `5fff41b..16e5849` 푸시 완료(작성자 `kdmgogogo999-lab <373689811+kdmgogogo999-lab@users.noreply.github.com>`).
- **Release**: `v6.1.2` (https://github.com/kdmgogogo999-lab/hotel-architect/releases/tag/v6.1.2, id 500790408) · asset `hotel-architect-m612-runnable.zip` 3,566,892 bytes = 3.40 MiB = 3.57 MB · sha256 `6524ee0270d2920ee6e3c6529293556ddb51ba60bf860e276c533e57abeaf6e2` · HTTP 200 · 다운로드 md5 `0392f4439b473294a4f65eaf0f20575b` = 로컬 zip 동일 · zip 안 `index.html` md5 `8b320b409c7aa09d4bdd4cf153ca54f8` = 배포 페이지 동일 · 10개 파일(HTML + 아틀라스 7 + BGM) testzip OK · 개인정보(이메일·전화번호) 0건.

> M6.5.4 회귀 유지: BUILD=M6.5.4 에서도 `tests/m612_integrity_qa.py` ALL PASS (감사 결과 슬롯 종속 이후에도 무결성 가드 유지 확인).
