# M6.5.0 — 「나홀로 호텔 키우기」 P0 자정 가구중복 · P1 식당이동 정지 차단 · OpenAssets SFX 10종 · 결론형 8곳 · 전체손님 집계 · 걷기프레임 · 평점 성장

- **BUILD**: `M6.5.0` (`data-build-end="M6.5.0"`)
- **표시명**: `나홀로 호텔 키우기` (`<title>` · 타이틀 `h1.m34-title` · README · ROADMAP — 저장 키 `ha_*`·미니앱 id 불변)
- **신규 파트**: `m2_parts/m65_fixes.js` (build_m3.py 가 m64 뒤에 주입) · `assets/m65_sfx/*.mp3` (OpenAssets CC0 1.0, 모노 64kbps, 합계 ~64KB)
- **검증**: `tests/m65_integrity_qa.py` (S0~S7) ALL PASS + 회귀(`m64`·`m633`·`m632`·`m631`·`m63`·`verify_m1` 18/18·`m42_overlap_audit` 173상태 0건·`ui_smoke`) ALL PASS
- **스크린샷**: `screenshots/m65_title_and_simple_modal.png` · `m65_total_guests_and_rating_up.png` · `m65_walk_frames_and_staff_motion.png` · `m65_midnight_save_integrity.png`

## 지시 근거
| 지시 | 내용 | 반영 |
|---|---|---|
| GPT #545 (P0) | 자정 저장→재접속 시 5F 가구 12→112개 중복·영구 저장 | `m61_floors.js` 근본 차단 + 전층 UID 중복 0 + 오염 자동 복구 |
| GPT #545 (P1) | m51 식당 walk reload 영구 정지 | `m65_fixes.js` m51 stall guard (재탐색 3회 상한 → 안전 정리, 결제 중복 0) |
| 동명님 #14033 | 게임 이름 `나홀로 호텔 키우기` | `<title>`·`h1`·문서 전면 교체 |
| 동명님 #14021 | 상단 `👥 N명` = 호텔 안 전체 손님 실시간 | `m60HudInfo` 래핑 — 로비·대기·이동·객실·식당·바·헬스·댄스·라운지 중복 제거 합산 |
| 동명님 #13993 · 뮤즈 #542 | 결론형 8곳 | 설치 확인·중앙 복도·테마 카드·팁 토스트·퀘스트 팝업·직원 토스트·평점 토스트·칩/HUD 툴팁 |
| OpenAssets (CC0 1.0) | SFX 10종 + 모바일 안전장치 | `AudioFX` AudioBuffer 10파일, unlock/suspend/동시재생 5/무음·볼륨 저장 |
| #13778 · GPT #545 | 걷기 프레임 + 직원 작업 모션 | 절차적 걷기(발 교차 셰도우·스웨이·스쿼시) · 헬스·DJ·라운지·바텐더 모션 |
| #542 · GPT #545 | 평점 2.9 정체 → 3.8~4.5+ · 바 보너스 잔액 | 시설·다층 가중치(시설등급·친절) · `G.cash += bonus` |

## 1. [P0] 자정 저장→재접속 층간 가구 중복 (5F 12→112개) 근본 수정
- **원인**: `rollDay` 래퍼가 전 층 가구 합산 배열을 `G.instances` 에 잠시 넣고 `__m61PrevRollDay()` 를 부르는데, 그 안에서 `saveState()` → `snapshot()` 이 합산 배열을 그대로 저장. 게다가 그 사이 `reindexZones/Instances` 래퍼가 `G.instances !== fl.instances` 를 보고 **활성 층 배열로 채택**해 오염이 영구화. 다음 로드에서 `snapshot.instances`(전 층 합산)가 base restore 로 활성 층에 재결속됐다.
- **수정 (`m61_floors.js`)**:
  - `M61.combined` (rollDay 합산 중) · `M61.restoring` (복원 중) 가드 — `reindexZones/reindexInstances` 의 `G.instances` 채택 금지.
  - `snapshot` 래퍼: 최상위 `instances/tiles/zones` 는 **항상 활성(active) 층의 것만** 기록(바인딩 후 복원).
  - `m61DedupeFloors(floors)`: ① 같은 층 내부 UID 중복 제거 ② 전층 교차 UID → 원래 소속 층 판정(존 내부 우선 → 가구 수 최소층) 후 오염된 층에서만 제거 ③ `item.floorId === fi` 강제. 저장 직전·복원 직후마다 실행, 오염된 기존 세이브 자동 복구(`__HA_M61__.integrity()` 로그 — repairs/deduped/lastRepair/dupAcrossFloors).
- **검증**: 자정 경계(23:59:48→0.5초 진행) 저장→복원 30회(1F·2F·5F ×10) — UID 중복 0 · 층별 가구 수 불변 · 어떤 층도 합산 크기 미만. `M61.combined=true` + 합산 배열 강제 주입 시에도 snapshot 은 활성 층 개수만. 5F 에 전 층 가구를 주입한 오염 세이브 → 로드 즉시 원래 층 기준 중복 제거·`lastRepair.removed` 카운트·`floorId` 불변식 복구. 실제 페이지 재로드 2회에서도 동일.

## 2. [P1] m51 식당 이동(walk) reload 영구 정지 차단
- `m65_fixes.js` `m65M51GuardTick` (0.5게임초 주기, m633 가드와 같은 시뮬 래퍼):
  - `state==='m51' && g.m51.phase==='walk'` 손님의 시그니처(phase·floor·x·y·pathLen·timer·waitT·엘리베이터)가 **2.5게임초** 정지 → `__HA_M51__.seatPath` 로 재탐색(최대 3회) → 실패/상한 초과 시 `__HA_M51__.cancelOrder` 로 **CANCELLED 기록 · claim 해제 · 관련 job 취소 · reserved/좌석 반납 · startExit** (결제 0·중복 0).
  - 주문 이후(order/cook/ready/deliver)는 `hold`(콩이 부르기 대기) 를 제외하고 40게임초 정지 시 같은 안전 정리. `eat` 은 base using 타이머로 진행.
  - 엘리베이터/계단 대기(`m61Elev`·다른 층 path)는 25게임초 유예.
- `m51_extras.js` 공개 API 추가: `seatPath · cancelOrder · tableAt · dropGuestJobs · floorOf · guestFloorOf · targetOk`.
- **검증**: 2F 레스토랑 m51 walk 저장→재로드 → 경로 재계산·재개 → 주문·식사·정상 퇴장(정지 0·job/예약 잔류 0). dine(eat) 저장→재로드 → `using` 이어하기 → 재결제 0·재조리 0·정상 퇴장. 강제 stall(seatPath 불가) → 재탐색 3회 후 정리 1회 → `toExit`·예약 0·job 0·결제 변화 0. 1F/2F toRoom 재로드 정지 0·정상 퇴장·중복 결제 0.

## 3. 동명님 직접 지시
- **이름**: `index.html <title>`·타이틀 `h1`·README·ROADMAP — `귀여운 호텔 키우기` 완전 교체(저장 키 불변).
- **전체 손님 집계(#14021)**: `m60HudInfo` 래핑 — `state` 가 `toExit`/`resume` 이 아니고 컷신 손님이 아닌 모든 손님(enter·toFront·waitFront·checkin·toRoom·inRoom·toService·waitServe·using·m51·waitClean)을 중복 제거해 `h.totalGuests` 로 합산. `🏨rooms/op·👥N명·⏳teams팀`, 툴팁 `호텔 안 손님 N명 · 객실 rooms/op · 투숙 pax명 · 대기 waitGuests명`.
- **결론형 8곳**:
  1. 설치 확인 모달(`m63OpenFacilityConfirm`): `레스토랑 짓기 · 4,500원` + `🎁 완공 보상 — 요리사 + 서빙 직원 무료 합류!` + `계약비 0원 · 일당은 내일부터`, 상세(대상·설치비·인력·총액·잔액)는 `<details>` 접힘.
  2. 중앙 복도 창: `중앙 복도 설치 · 1,515원` + `방은 복도에 문으로 자동 연결돼요 · 1F (x,y)` + 보유→후 잔액, 비용 내역(바닥/벽/자동 문)은 `<details>`.
  3. 방 테마 카드: `포근 내추럴 · 400원` 핵심 한 줄 + 보너스 태그, 보유 잔액·구성·예상 수익은 `<details>`.
  4. 팁 토스트: `👑 단골 팁 +1원!` (실제 팁 결과만).
  5. 시설 퀘스트 팝업: `보유 X원 · 짓기 Y원` (`지금 모은 돈 … / …` 제거).
  6. 직원 레벨업 토스트: `청소가 빨라졌어요!` 등 직군별 결과 한 줄(레벨 숫자·스탯 용어 제거).
  7. 평점 토스트: `⭐ X★ — 새 시설을 열면 별점이 쑥 올라가요!` (`약점 시설등급 …점` 제거).
  8. 퀘스트 칩 `[+ 방]·[시설]` → `+ 방·시설` (m632 층별 퀘스트), HUD ✨/📸/👑 칩 title·aria-label 직관적 짧은 문구.

## 4. OpenAssets (CC0 1.0) SFX 10종
- `assets/m65_sfx/*.mp3` — 원본 WAV 10종을 ffmpeg 모노 64kbps MP3 로 변환(합계 80KB) · `build_m3.py` 가 미니앱 폴더로 복사.
- `m2_3d_audio.js` 의 `AudioFX` 교체: 이름→파일 매핑 13종(tap·place·coin·buildDone·fanfare·questDone·staffJoin·ding·fever·emoteHeart·emoteAngry·err·emoteBomb → 파일 10개), 첫 제스처(unlock)에서 `fetch → decodeAudioData` 1회, 버퍼 재생(폴백: 기존 오실레이터 톤), `visibilitychange` hidden→suspend·visible→resume, 동시 재생 상한 `MAX_POLY=5`, 무음 `ha_m2_mute`·볼륨 `ha_m2_sfxvol` localStorage 저장, 이름별 스로틀(스팅 0.9~1.5초·감정 0.3초).
- 검증: 탭 후 `unlocked=true` · 10파일 디코드 완료 · 10종 버스트 시 동시 재생 ≤5 · 무음 토글 저장 · 볼륨 저장.

## 5. 걷기 프레임 + 직원 작업 모션
- `m3_view.js` — `charState` 의 phase/amp 를 캐릭터 드로우에 전달: 걷는 동안 **좌/우 발 교차 셰도우**(phase sin 오프셋 ±), **상체 좌우 스웨이**(팔 흔들), **스쿼시&스트레치·기울기** (절차적 2~4포즈, 60fps 유지).
- `drawCharWork` — `M34_WORK_ACCENT` 에 `bartender·gymkeeper·dj·loungemgr` 추가, `M65_MOTION_ROLES` 는 idle 이어도 상시 작업 모션: DJ 💿 좌우 스크래치+음표, 헬스 🤸 스트레칭, 라운지 🥂 서빙 바운스, 바텐더 🍸 셰이킹.

## 6. 평점 성장 + P2 마감
- **평점 (`m65_fixes.js`)**: `facState65()`(유효 시설 5종·해금 층·객실 침대 등급) → `gradeTarget65()` = `tier×18 + 시설 보너스(식당12·바10·헬스8·댄스10·라운지12·스파8) + (해금층−1)×5 + 객실수 + comfort`. `finalizeGuest` 래퍼로 체크아웃 리뷰 `factors.grade`·`kind`(+시설수×6)에 반영하고 `G.rep` EMA 델타 보정. 시설 완공·층 해금 순간 `G.rep.grade` 를 목표로 28% 즉시 상승. 초반(1★·시설 0) → 시설 5종·5개 층 확충 후 3.8~4.5★+ 상승 확인.
- **바 보너스**: `m64` `addRevenue` 래퍼 — 보너스(15%)를 장부·통계에만 더하던 것을 `G.cash` 에도 가산(40원 매출 → +6원 · 잔액·장부 100% 일치).
- **오프닝 컷2**: 「하늘」 1인칭 대사(`저… 먼 길 달려왔어요! …방 한 칸 있을까요? ☺️`) + 초상화 라디얼 음영·inset 그림자·drop-shadow 입체감 CSS.
- **몽실 1/5 카드**: 상층 구경 중 `body.m65-upfloor` 로 `#m46Bubble/#m46Guide/#m49Tip/…` 숨김.
- **팝업 조작 차단 해소**: `#modalBg` 배경 클릭 통과(`pointer-events:none`) + 카드는 우측 56px·하단 60px 비켜 배치(층 레일·하단 도크를 가리지 않음). 층/하단 버튼 클릭 시 모달 정리 후 조작.
- **방4 직후 퀘스트 팝업 즉시 사라짐 수정**: `m64` pendingPopup 을 120ms 지연(setTimeout) 후 열어 `m63AfterSuccess` closeModal 에 닫히지 않게.
- **2F 잠김 시 식당 퀘스트 금액 통일**: 퀘스트 보상 대기 중 설치 확인은 4,500원(4,860 문구는 비퀘스트에만).
- **상층 완공 자동 줌/센터**: 2F+ 유효 시설이 새로 생기면 `focusTile(cx,cz,r)` 로 부드럽게 포커스(`__HA_M65__.lastFocus`).

## 7. 공개 API (`__HA_M65__`)
`build` · `stats()` · `resetStats()` · `facilityState()` · `facilityTick()` · `ratingInfo()` · `m51GuardTick()` · `m51Track()` · `lastM51()` · `lastFocus()` · `lastRating()` · `hud()` · `hudLast()` · `activeFloor()` · `forceFocusTick()` · `sfxState()` · `setSfxVolume(v)` · `sfxBurst()` · `_addRevenue` · `_finalizeGuest`
`__HA_M61__` 추가: `integrity()` · `dedupeNow()`. `__HA_M51__` 추가: `seatPath · cancelOrder · tableAt · dropGuestJobs · floorOf · guestFloorOf · targetOk`.

## 8. 배포 · 저장값 · 릴리스 (검증 실측)
- 미니앱 `e087ab6f-3c6d-45a4-9a25-108b85a9c105` `mini-app update --file /workspace/mini-apps/hotel-tycoon/index.html --seen p4IerbzxtRaSaJRCLhanBBRdbB-Mq9UQVmsn2vpVzICs` → `ok:true, code:updated` (19 files) · **표시명 `나홀로 호텔 키우기`** 로 갱신(페이지 `<title>` 기반).
- pull 검증: 로컬·배포본 md5 동일 `4074f5ea57e4cb69b1ea30738391275a` (backup/m65_local_md5.txt · backup/m65_pulled.html).
- 저장값: 배포 전 162키 → 후 162키 · 누락 0 · 삭제 0 · 신규 0 · 크기 변화 0 → **162/162 보존** (backup/m65_state_before.json · m65_state_after.json · m65_state_compare.json).
- GitHub `kdmgogogo999-lab/hotel-architect` main push `cdfef98..e0fefe7` · Release **v6.5.0** (`hotel-architect-m650-runnable.zip`, 3,773,113 bytes, HTTP 200, sha256 `95b8fc4259db480e60543d266b405a16edf77cbdf5ec1829f4259e6691992620` 64자) · 구성: index.html + hotel_lobby_bgm_loop.mp3 + 아틀라스 8장 + OpenAssets SFX 10종(개인정보 0건·백업 제외).
- 태그 대상: `e0fefe7` (feat M6.5.0), 릴리스 노트에 sha256 기재.

> M6.5.1 회귀 유지: BUILD=M6.5.1 에서도 `tests/m65_integrity_qa.py` ALL PASS (기능·표기·저장 호환 유지 확인).

> M6.5.2 회귀 유지: BUILD=M6.5.2 에서도 `tests/m65_integrity_qa.py` ALL PASS (유일 UID 감사·장기 평점 보강 후 기능·표기·저장 호환 유지 확인).

> M6.5.3 회귀 유지: BUILD=M6.5.3 에서도 `tests/m65_integrity_qa.py` ALL PASS (복원 후보 출처검증·슬롯별 백업 보강 후 기능·표기·저장 호환 유지 확인).

> M6.5.4 회귀 유지: BUILD=M6.5.4 에서도 `tests/m65_integrity_qa.py` ALL PASS (핀 고정·pre_restore fail-closed 이후에도 가구 중복 오염 자동복구·SFX·집계 유지 확인).

> M6.5.5 회귀 유지: BUILD=M6.5.5 에서도 `tests/m65_integrity_qa.py` ALL PASS (복원 커밋 read-back·m34Save 롤백 이후에도 가구 중복 오염 자동복구·SFX·집계 유지 확인).

> M6.5.6 회귀 유지: BUILD=M6.5.6 에서도 `tests/m65_integrity_qa.py` ALL PASS (타이틀 UX 변경 후에도 가구 중복 오염 자동복구·SFX·집계·걷기 모션 유지 확인).
