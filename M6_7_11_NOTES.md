# M6.7.11 — 「나홀로 호텔 키우기」 🚦 입구·서빙 병목 수리 (직원 병렬 응대) (BUILD=M6.7.11)

- 요청: 동명님 `#20057` *"처음입장시 한곳에서만 있어서 손님이 밀려 직원을 많이고용해도 병목현상일어나 확인해"* (실기기 스크린샷 `attachments/2027-01-02/1000063254-40ce5821f5e948309010db133001515c.jpg` · 20일차 12:15 · 직원 51명 · ★3.6(298) · 서빙 대기 5명 · 서빙 직원 9명 · `서빙 직원 고용 · 7,301원` 알림)
- 대상: 1호점(스토어 배포판 `e087ab6f-3c6d-45a4-9a25-108b85a9c105`, 이전 배포 `v6.7.10` / `main` `0b5a2e2`). `city_v2/` 무접촉 · `CITY_PUBLIC_ENABLED = false` 유지 · `#m664PreviewBtn` 숨김 캡처 버튼 유지 · 홍보 JSON 무변경 · **새 저장 키 0** · 저장값 171/171키 보존.

---

## 1) 근본 원인 (동명님 실제 20일차 세이브로 재현 · 실측)

실제 세이브: day 20 · 직원 51명(리셉션 9 · 청소 9 · 수리 5 · 요리사 4 · **서빙 9** · **바텐더 3** · 헬스 4 · 라운지 6 · 건설 2) · 1F 객실 10 · 2F 식당 8 · 3F 바 9(좌석 18) · 4F 헬스 3 · 5F 스카이라운지 4 · 손님 46명(서빙 대기 5 · 식당 14).

| # | 원인 | 파일 · 함수 | 실측 (v6.7.10) |
|---|---|---|---|
| ① | **바 서빙이 바텐더 역할에만 잠김** — 바텐더가 1명 이상 있으면 바 serve 작업 `requiredRole='bartender'` 로 바뀌어, 서빙(콩이) 9명이 놀아도 바 주문을 절대 집지 못함 | `m2_parts/m64_quests_and_topfloors.js` `enqueueJob` 래퍼 | 바 작업 5건 전부 `serve:bartender:blocked` · `busyBartender` 0~1 · 서버 유휴 다수 |
| ② | **동선이 끊긴 직원이 작업 큐를 막음** — 건물 동선과 끊긴 잔디·벽 밖 구역에 남은 직원(바텐더 2 · 서버 등)이 `assignStaff` 에서 경로 실패 → **같은 역할의 모든 대기 작업을 `blocked` 로 찍음**. `retryBlockedJobs`(1.5초)가 재큐잉해도 같은 직원이 곧바로 다시 막아, 식당 take 8건·바 5건이 blocked↔queued 반복 | `backup/m1_index.html` `assignStaff` | 60초간 식당 서빙 완료 **0** · 바 서빙 완료 **0** · 막힌 서빙 작업 평균 **5.6개**(최대 13) |
| ③ | **프런트 체크인 단일 슬롯** — `fd.reserved.length < 1` 로 동시 1팀만 체크인(리셉션 9명이어도) · 손님 모두 프런트 앞 같은 칸에 몰림 | `backup/m1_index.html` `updateGuests`(toFront/waitFront/checkin) · `guestGoFront` | 6팀 동시 입장 시 최대 동시 체크인 **1팀** · 대기 최대 **5명** |
| ④ | **평판 알림이 오답 가이드** — `waitServe>=2` 이면 직원 수·동선과 무관하게 `서빙이 밀려 평판이 내려가고 있어요 / 서빙 대기 5명 · 서빙 직원 9명 / [서빙 직원 고용 · 7,301원]` 표시. 프런트도 걸어오는 손님(toFront)을 대기로 세어 `체크인 대기 8명 · 리셉션 9명 / [리셉션 고용 · 12,370원]` | `m2_parts/m66_retention_coaching.js` `m66Diagnose` · `m66Counts` | 고용 CTA가 직원 충분 상태에서도 표시 |
| ⑤ | **P2 (뮤즈 #676)** — 돈 카드 오늘 매출 합계에 `skylounge`(510원)·`other`(4원) 누락(표시 합 171원 ≠ 합계 685원) · 출석 0/7 상태 2일차 칸 `"2일 뒤에 열려요"` off-by-one | `m2_parts/m6710_fixes.js` `chipMoney` · 출석 카드 | day 20 daily.rev `{room:150, gym:21, other:4, skylounge:596}` |

---

## 2) 수정 (`m2_parts/m6711_fixes.js` 신규 + m66 · m6710 · m673)

- **① 체크인 다중 응대** — `m6711CheckinCap()` = `min(4, max(1, 리셉션 수)) + (키오스크 있으면 1)` (최대 5). `m6711CheckinTick()` 이 매 틱 `waitFront`(및 도착한 `toFront`) 손님을 빈 슬롯만큼 `checkin` 으로 승격(타이머 기존 공식 유지). `guestGoFront` 래퍼 — `instAccess(front)` 여러 칸 중 직원석·다른 손님이 적은 칸을 골라 손님이 프런트 앞에 나란히 서도록 분산(응대 칸 겹침 완화).
- **② 서빙 병렬 처리** — `assignStaff` 교체: ㉠ 같은 층 작업 우선(이동 시간↓) 후 기존 우선순위/나이 순 ㉡ **노는 서빙(콩이) 직원이 bar serve(`requiredRole='bartender'`, queued·blocked 모두)를 함께 집음**(바텐더가 먼저 집고, 바쁘거나 막히면 서버가 보조) ㉢ 한 직원 경로 실패로 `blocked` 로 찍지 않고, **같은 역할 유휴 직원 전원이 실패할 때만** `blocked`(바 작업은 서버 유휴가 있으면 보류). `retryBlockedJobs` 교체 — 같은 역할 + 바 작업은 서버까지 경로 가능한 직원이 있으면 재큐잉.
- **③ 동선 고립 직원 구출** — `m6711RescueTick()`: 직원이 작업 경로 실패(`m6711Fail ≥ 2`) 후 1게임초 이상 유휴면 1F 입구(신규 고용과 같은 자리)로 복구 → 정상 동선으로 다시 들어옴.
- **④ 평판 알림 정확화(m66)** — `m66Counts` 에 `bartenders · idleServers · idleBartenders · blockedServe · checkinNow · frontCap · toFront` 추가, `waitFront` 는 실제로 프런트 앞에서 기다리는 손님만(걸어오는 toFront 제외). `m66Diagnose`:
  - 서빙: `서버 0 || 요리사 0 || 대기 > (서버+바텐더)` 일 때만 `서빙 직원 고용` CTA. 충분하면 CTA 없이 실제 원인 — 막힌 서빙 작업 2개↑ → `서빙 동선이 막혀 주문이 못 나가고 있어요` / 노는 직원 있음 → `서빙 주문이 잠시 몰렸어요` / 모두 일하는 중 → `서빙 직원이 주문을 처리하고 있어요`.
  - 프런트: `리셉션 0 || 대기 > 체크인 슬롯(frontCap)` 일 때만 `리셉션 고용` CTA. 충분하면 대기 3명↑일 때만 `체크인을 여러 팀이 함께 받고 있어요`(CTA 없음).
- **⑤ P2** — `chipMoney`: 표시 항목(객실·식당·바·스파·헬스) 반올림 합과 오늘 매출 합계의 차액을 `기타 시설/보너스 N원`으로 표기 → 합계가 딱 맞음. 출석 카드: `daysLeft = d - st.day - 1` → 0/7 상태 2일차 칸 `2일차 · 내일 열려요`.
- **⑥ 업데이트 소식** — `m673_patch_notes.js` 최신 `v6.7.11` 5줄(체크인 병목 수리 · 서빙 병렬 응대 · 동선 자동 복구 · 평판 알림 정확 · 돈 카드/출석 문구), `v6.7.10 latest:false`.
- **⑦ BUILD** — `M6.7.11` (build_m3.py · m3_ui_extra · m3_view · m664 · m673 · m674×2 · m678 · m6710).

---

## 3) 수정 전(v6.7.10) → 후(v6.7.11) 정량 비교 (`tests/qa_m6711.py` S1 · `data/m6711_fixture.json` · 60초 시뮬 · 384×640)

픽스처: 동명님 실제 20일차 세이브 복제(슬롯 id만 치환) — 직원 51명(리셉션 9·서빙 9·요리사 4·바텐더 3·청소 9·수리 5·헬스 4·라운지 6·건설 2) · 1F 객실 10 · 2F 식당 8 · 3F 바 9(좌석 18) · 4F 헬스 3 · 5F 스카이라운지 4 · 손님 46명(서빙 대기 5 · 식당 14). 같은 픽스처로 v6.7.10(`data/m6711_before_index.html`)과 v6.7.11을 각 60게임초 시뮬(0.5초 샘플 120회).

| 지표 | 수정 전 (v6.7.10) | 수정 후 (v6.7.11) |
|---|---|---|
| 막힌 서빙 작업 수 (평균) | **5.63** | **0.05** |
| 막힌 서빙 작업 수 (최대) | 13 | 3 |
| 서빙 대기 손님 (평균) | 3.68명 | **2.66명** |
| 서빙 대기 손님 (최대) | 6명 | 5명 |
| 서빙 직원(서버+바텐더) 동시 가동 최대 | 7명 (바텐더 0) | **11명** (바텐더 3) |
| 바텐더 최대 가동 | 0명 | **3명** |
| 60초 식당 서빙 완료 | 0 | 1~2 |
| 60초 바 서빙 완료 | **0** | **14** |
| 60초 매출 증가 | 1,555원 | **2,318원** |
| 프런트 대기 최대 | 1명 | 0명 |
| 서버(콩이)의 바 서빙 보조(assist) | — | 5회 |
| 고립 직원 구출(rescued) | — | 3명 (서버 s_258 외) |
| 콘솔 오류 | 0 | 0 |

- 6팀 동시 입장 폭주(S2): 최대 동시 체크인 **1팀 → 2팀**(캡처 순간 4팀) · 프런트 대기 최대 **6명 → 2명** · 응대 칸 분산 **0 → 3칸** · 체크인 슬롯 cap = 4(리셉션 9명 · `min(4,9)`).
- 60초간 서버·바텐더 병렬 가동 11명(최대 9 서버 전원 + 바텐더) · blocked↔queued 재차단 반복 소멸.

## 4) QA 결과

- **`tests/qa_m6711.py` S0~S3 ALL PASS** (`data/m6711_report.json`)
  - S0 정적: BUILD=M6.7.11 · m6711 파트 주입 · 저장소 호출 0 · 새 저장 키 0(`ha_m6711` 없음) · m673 `v6.7.11 latest:true` / `v6.7.10 latest:false` · 도시 스포일러 0 · `CITY_PUBLIC_ENABLED=false` · `#m664PreviewBtn` 숨김 캡처 버튼 유지 · 홍보 JSON bytes 동일 · 클린 스캔 23파일 0건 · index 3,732,181B(<3.8MB) · 문서(README/ROADMAP/NOTES) 갱신
  - S1 전/후 정량(위 표): `avgBlockedServeJobs ≥2 → ≤0.5` · 바 서빙 0→14 · 서빙 대기 감소 · assist≥1 · rescued≥1 · 오류 0
  - S2 체크인 폭주: before 동시 1팀 고정 → after 동시 ≥2팀 · 슬롯/응대 칸 분산 · 오류 0
  - S3: 평판 알림 — 픽스처(직원 충분)에서 고용 CTA 0 · 원인 문구 `서빙 동선이 막혀 주문이 못 나가고 있어요 / 막힌 서빙 작업 3개 · 서빙 대기 5명`(버튼 없음) · 서버 전원 해고 시 `서빙이 밀려 평판이 내려가고 있어요 / 서빙 대기 1명 · 서빙 직원 0명 / [서빙 직원 고용]` 유지 · 돈 카드 `오늘 매출 1,631원 (객실 750 · 식당 0 · 바 135 · 스파 0 · 헬스 21 · 기타 시설/보너스 725)` 합계 일치 · 출석 2일차 `2일차 · 내일 열려요 / 지금은 0/7일. 내일 열려요.` · 저장→reload `day 20 · staff 42 유지 · audit corrupt=false` · 타이틀 오류 0
  - 스크린샷: `screenshots/m6711_checkin_parallel.png` (1F 프런트 앞 4팀이 서로 다른 칸에서 동시 체크인 · 리셉션 응대) · `screenshots/m6711_serving_no_bottleneck.png` (3F 바 9존 운영 · 손님 착석·서빙 처리 중) · before 캡처 `screenshots/_m6711_tmp/before_checkin_burst.png`
- **회귀 PASS**: `verify_m1.py` 18/18 · `m673_patch_notes_qa.py` · `qa_m6710.py`(S0~S3 full) · `m672_crowded_guests_qa.py` · `m674_ranking_attendance_qa.py` · `m675_attendance_fix_qa.py` · `m676_day_badge_sync_qa.py` · `m677_promo_capture_qa.py` · `m678_review_prompt_qa.py` · `qa_m679.py` — 모두 M6.7.11 기대값으로 동기화 후 ALL PASS.
- `m66_retention_coaching.js` 는 기존 코치 문구 토큰(`서빙이 밀려 평판이 내려가고 있어요` · `프런트가 밀리고 있어요` · `서빙 직원 고용` · `리셉션 고용`)을 그대로 유지하며 조건만 정확화.

## 5) 배포 · GitHub Release

- 미니앱 `e087ab6f-3c6d-45a4-9a25-108b85a9c105` `mini-app update` 완료 (page + 22 files) · pull 재확인 **md5 `35acc289b2f90ea5a285470306d59b42`** (로컬 빌드와 동일, 3,732,181B)
- **저장값 171/171키 100% 보존** (`data/m6711_state_before_keys.json` = `data/m6711_state_after_keys.json`, 추가 0 · 삭제 0) · 새 저장 키 0
- GitHub `main` **`466ff31`** 커밋·푸시 · 태그 **`v6.7.11`** 푸시 · Release **`v6.7.11`** (id 507082663) — https://github.com/kdmgogogo999-lab/hotel-architect/releases/tag/v6.7.11
  - 자산 `hotel-architect-m6711-runnable.zip` (4,422,509B · 23파일 평면 zip · zip 내 index.html md5 `35acc289b2f90ea5a285470306d59b42`) — 다운로드 URL https://github.com/kdmgogogo999-lab/hotel-architect/releases/download/v6.7.11/hotel-architect-m6711-runnable.zip
  - **SHA256 `c00663c7f0a7be944aed97255a4b36f953da026bd7fc2ab211625f1f63a160a7`** (재다운로드 sha256 일치 · **HTTP 200** · Release 페이지 HTTP 200)
- `mini-app store-draft start` 는 메인이 스크린샷 검수 후 직접 실행(서브에이전트 미호출).
