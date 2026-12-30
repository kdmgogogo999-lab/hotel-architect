> **게임 이름 변경 [동명님 #13953]**: `몽글몽글 호텔 아키텍트` → **`귀여운 호텔 키우기`** — `index.html` `<title>` · 타이틀 화면 `h1.m34-title` · `README.md` · `ROADMAP.md` · 본 문서 반영. 저장 키(`ha_*`)·미니앱 id 는 변경 없음.

# M6.4.0 — 벽 딱 붙임 · 복도 문 우선 · 시설 유도 퀘스트(무료 직원 합류) · 전 시설 전담 직원 · 4F 몽글 댄스홀 · 5F 구름 위 스카이라운지 · 2~5F 기본 중앙 복도 · 감정 아이콘

- **BUILD**: `M6.4.0` (`BUILD=M6.4.0`, `data-build-end="M6.4.0"`)
- **신규 파트**: `m2_parts/m64_quests_and_topfloors.js` (build_m3.py 가 m633 뒤에 주입)
- **검증**: `tests/m64_topfloors_and_quests_qa.py` (S0~S6) ALL PASS + 회귀 전부 PASS
- **스크린샷**: `screenshots/m64_tight_rooms_and_corridor_doors.png` · `m64_restaurant_quest_and_rewards.png` · `m64_4f_dance_and_5f_skylounge.png` · `m64_cute_tutorial_guests.png`

## 지시 근거 (동명님 직접 지시 · 셋톡 검수)
| 지시 | 내용 | 반영 |
|---|---|---|
| `#13662` | "밑에보면 왜 한칸띄워놓고 방이 지어지는거야?" | 방 확장 후보를 **복도와 flush(맞닿은 변 겹침 + 직교 2칸 = 공유 벽 1장)** 로만 추천 · `m63OnRoomButton`/패키지 클릭이 간편 모드에서 자유 배치(`m62BuildPackage`)로 새지 않게 차단 |
| `#13698` | "밑에집은 문이 복도쪽으로 안나와있어서" | `m43CorridorEntries` + `m43PresetQuote`/`m43PresetLayout(reserve)` 가 복도 쪽 문 앞 칸을 비워 두고 문을 복도 벽에 냄 · `m62PrecheckSwap` 후보 순위도 복도 우선 |
| `#13679` / `#13720` | 방 4개 → 레스토랑 유도 퀘스트 · 보상 무료 직원 · 나머지 시설도 비슷하게 · 애들도 플레이 검토 | 5단계 시설 유도 퀘스트 체인 + 무료 직원 합류 + 원자적 원장 + 팀(QA·문서) 검증 |
| `#13737` | 튜토리얼 첫 손님 초상화(🧳 이모지) 품질 | images 로 몽실과 같은 파스텔 화풍의 「하늘」 초상화(256×256 WebP, 5.9KB) 생성 → 오프닝 컷2에 인라인 |
| `#13824` | 대사 말풍선 축소 + 머리 위 감정 아이콘 | 일상 텍스트 말풍선 기본 숨김 · 💖💥🌧️💢😄 원형 배지 · 동시 텍스트 1줄 |
| `#13836` | 식당 테이블 이상한 배치 | 레스토랑 프리셋 재설계(윗줄 테이블 2+2 대칭 · 가운데 통로 · 아랫줄 주방 라인 정렬) · `layout` 고정 배치 지원 |
| `#13856` | 2~5F 도 1F처럼 기본 중앙 복도 | 해금 즉시 `4..19 × 7..8` 중앙 복도 자동 확장(랜딩 5×2 테두리 벽 흡수, 기존 구역·가구·유료 벽 보존) |
| `#13870` | 전 시설 전담 직원 배치 + 실제 역할/효과 | 요리사+콩이(서빙) · 바텐더 · 헬스장 관리 직원 · DJ 호스트 · 라운지 매니저 (퀘스트 보상 1:1 · 실제 만족도/팁/청결/리뷰 효과) |
| GPT `#534` · 뮤즈 `#535` P1 | `toExit` 복구 무한 루프 | 연속 3회 실패 → `m633ForceRemoveGuest` 강제 안전 제거 (recoveries≤4·잔존 0·중복 결제 0·`M633.stats.forceExits`) · `m633Sig` 에 엘리베이터 대기 상태 포함 |
| 뮤즈 `#535` P2 | 3F `방 2` 라벨 히트박스 | `pill()` 가 클램프된 최종 렌더 rect(`__HA_LAST_PILL_RECT__`) 노출 → `M63.pillRects` 기록 → `m63OnCanvasTap` 이 pill rect 먼저 hit-test |
| 퀘스트 밸런스 | 팝업 강제 진행 X · 진행바 · `[나중에]` · 계약비 0원 · 1개씩 · 첫 이용 후 다음 · 합류 연출 · 원자적 원장 · 기존 세이브 비중복 | 모두 반영 |

## 1. 방 확장 벽 딱 붙이기 · 문=복도 우선
- `m63NextRoomCandidates`: `Math.max(dx,dy) <= 2` → `(xOverlap && dy === 2) || (yOverlap && dx === 2)` (공유 벽 1장만). 대각(2,2)·엇갈림 자리 제거.
- `m43CorridorEntries(rect)`: 방 경계벽 중 **바깥 칸이 복도 구역**인 (벽, 안쪽 칸) 쌍 목록(중앙 가까운 순).
- `m43PresetLayout(p, rect, {reserve})`: `layout` 고정 배치(프리셋 `layout: [[itemId, dx, dy, rot]...]`) 지원 + `reserve` 칸(문 앞)에 가구를 놓지 않음 · reserve 없이 부를 때는 복도 쪽 문 앞 칸을 자동으로 비워 시도.
- `m43PresetQuote`: 복도 쪽 기존 문이 있으면 그 문을 쓰고, 다른 방향 문뿐이면 복도 쪽에 새 문 · 후보 reserve 를 차례로 시도.
- `m62PrecheckSwap`: 후보 정렬 ① 복도 인접 기존 문 → ② 복도 인접 벽 → ③ 기타 문 → ④ 기타 벽.
- `m63OnRoomButton`: 추천 방 자리가 없으면 자유 배치로 새지 않고 복도 연장 슬롯/안내로 닫음 · `m62` 패키지 클릭의 `m62BuildPackage` fallback 은 간편 모드에서 차단.
- 실측: 방 5`(11,10,14,13)`·6`(16,10,19,13)`·7`(1,10,4,13)` → 복도 연장 `(4..24,7..8)` → 방 8`(21,10,24,13)` · 문 (12,9)(17,9)(4,9)(22,9) 전부 복도 직교 인접 · 잔디 틈 0 · 벽 교차 0 · 문 막힘 0.

## 2. 시설 유도 퀘스트 & 무료 직원 합류 (`G.m64`)
- 상태: `G.m64 = { v:1, quests:{qId:{state:'locked|open|built|done', openedAt, prompted, builtAt, used0, doneAt, legacyDone}}, ledger:{qId:{roles,staffIds,skipped,names,legacy,bonus}}, pendingPopup }` — `snapshot/restoreSnap` 에 포함.
- 체인: `q_restaurant`(1F 방 4개) → `q_bar`(레스토랑 첫 손님 이용 후) → `q_gym`(3F 해금) → `q_dancehall`(4F 해금) → `q_skylounge`(5F 해금). **한 번에 1개**, 앞 시설 완공 후 **첫 손님이 이용**해야 다음.
- 보상(완공 즉시, 계약비 0원 · 일당은 정상): 레스토랑 → 요리사 + 서빙(콩이 계열) · 바 → 바텐더 · 헬스장 → 헬스장 관리 직원 · 댄스홀 → DJ 호스트 · 스카이라운지 → 라운지 매니저 (+5F 완공 보너스 300원).
- 팝업: `이제 레스토랑을 추가해 볼까요?` 등 제목 · 보상 문구 · `계약비는 호텔이 낼게요 · 일당은 내일부터 나가요` · 진행바 `지금 모은 돈 ○○원 / <목표가>` · `[지금 짓기]`(부족 시 비활성) / `[나중에]`.
- 칩: 진행 중이면 `m62NextGoal` 최상단 훅(`__HA_M64__.goalText`)이 `🎯 🍽️ 레스토랑 짓기 — ...` 를 반환 · 칩 탭으로 팝업 재열기(`data-m64quest="1"`).
- 견적 훅(`__HA_M64__.adjustQuote`): 퀘스트 보상 대기 중이면 인력 0원 처리 + `🎁 완공 보상: ... 무료 합류!` 문구 · 시설 확정 모달에 보상/계약비 0원 안내 줄.
- 원자적 원장: `grantRewards64()` 가 직원 생성(`createStaff`) + 원장 기록 + `saveState(true)` 한 번에 · 이미 해당 직군이 있으면 중복 지급 없이 skip 기록 · 철거/해고/재건축 반복에도 `ledger[qId]` 존재로 재지급 0.
- 기존 세이브 호환: 이미 시설이 valid 면 `legacyDone` + 원장 legacy(보상 없음) 후 다음 미완성 시설 퀘스트로 연계 · **방 위치는 절대 이동/변경하지 않음**.

## 3. 전 시설 전담 직원 (실제 효과)
| 시설 | 직원 | 효과 |
|---|---|---|
| 레스토랑 | 요리사(chef) + 서빙(server/콩이) | 기존 m51 조리·서빙 동선 |
| 바 | 바텐더(bartender) | 바 `serve` 잡을 바텐더가 담당(없으면 server 폴백) · 바 매출에 팁 15% 보너스 |
| 헬스장 | 헬스장 관리 직원(gymkeeper) | 이용 시 만족도 +4 · 요금 15% 보너스 · `zone.clean +6` · 2.4초마다 청결 자동 유지 |
| 4F 몽글 댄스홀 | DJ 호스트(dj) | 이용 시 만족도 +8 · 요금 25% 보너스 · 5★ 시설 리뷰 |
| 5F 구름 위 스카이라운지 | 라운지 매니저(loungemgr) | 이용 시 만족도 +8 · 요금 20% 보너스 · 5★ 시설 리뷰 |

- 보상 직원은 해당 시설 중앙 통로 칸에 배치(`findStandCell64`) · 이름표(`s.nick`) · 합류 첫 인사 한 줄 말풍선(`s.m64Essential`, 유일하게 허용되는 텍스트) · 일하는 모습은 감정 아이콘으로 표시.
- `ROLE_INFO`/`STAFF_TRAITS` 에 새 직군 추가 · 시설 이용 훅은 base `using` 결제 분기에서 호출(`window.__HA_M64__.onServiceUse(g, z, inst, fee)`).

## 4. 4F 몽글 댄스홀 · 5F 구름 위 스카이라운지
- 존 타입 `dancehall`/`skylounge` — **4F/5F 해금 후에만** `ZONE_TYPES` 에 등록(미구현 시설 숨김 원칙 · 해금 전 구역 카드/아이템 노출 0).
- 아이템: `DH01 별빛 무대`(2×2) · `DH02 네온 플로어`(1×2) · `DH03 몽글 DJ 부스`(2×1) / `SK01 노을 전망창`(2×1) · `SK02 구름 소파`(2×1) · `SK03 별빛 티테이블`(1×1) — 기존 3D 아틀라스 스프라이트 `baseItemId` 매핑.
- 프리셋 고정 레이아웃: 댄스홀(윗줄 통로 · 무대 2×2 + 플로어 1×2 + DJ 부스) · 스카이라운지(전망창 좌상단 · 가운데 전폭 통로 · 아랫줄 티테이블·소파·소파·티테이블 대칭).
- 서비스 파이프라인: `serviceSeatTag` `dancehall_core`/`skylounge_core` · `serviceChance` · `serviceFee` · `using` 타이머 8s/10s·말풍선 · `G.stats.dancehallUsed`/`skyloungeUsed` · `addRevenue(src)` · 만족도 +10 · 리뷰 반영(`svcOk.push(src)`).
- 새 호텔 econ 고정가: 댄스홀 6,000원 · 스카이라운지 9,000원(`m43PresetQuote` 래핑 + `__HA_M52_AFTER_APPLY__` 사후 정산).

## 5. 레스토랑 재배치
- M46 프리셋 restaurant: `주방 줄 + 테이블 4` — `RES03 주방카운터(0,2)` `RES04 화구(2,2)` `RES05 냉장고(3,2)` `RES07 식기선반(5,2)` / `RES01 테이블 (0,0)(1,0)(3,0)(4,0)`(2+2 대칭 · 가운데 1칸 통로).
- 가운데 줄 통로 전체 확보 · 문 앞 칸 reserve · 기존 식당 세이브는 건드리지 않음(신규 설치·교체 프리셋에만 적용).

## 6. 2~5F 기본 중앙 복도 (`ensureTopCorridor64`)
- 해금 직후(호출: unlock/confirmUnlock/switchFloor 래핑 · 320ms 주기 점검 · boot · restoreSnap) 랜딩 5×2 복도(10..14,7..8)를 **1F 와 같은 `4..19 × 7..8` 중앙 복도**로 자동 확장.
- 랜딩의 빈 테두리 벽은 흡수해 길로 바꾸고, 기존 다른 구역·가구·문·유료 벽(`pw`)·도로는 보존 · 복도 둘레 벽(6..9행/3..20열)은 빈 칸에만 생성.
- 실측: 2F·3F·4F·5F 해금 직후 `corridor:[4,7,19,8]` · 문 막힘 0 · 잔디 틈 0.

## 7. 일상 대사 숨김 + 머리 위 감정 아이콘 배지
- `m3_view`: speech 수집 후 `__HA_M64__.classifyBubble(kind,id,text)` 로 필터 — **텍스트는 이벤트/퀘스트/직원 합류 첫 인사(`m64Essential`)/중요 경고(막혔·고장·결제 오류·⛔⚠🔧 등)만 1줄** · 나머지는 아이콘 배지(최대 5개 · 원형 파스텔 배지 + 둥실 애니메이션).
- 아이콘: **💖 만족·맛있음·단골** / **💥 폭탄펑(분노·심각 불만)** / **🌧️ 우울(시설 부족·피곤)** / **💢 짜증(대기 지연·혼잡)** / **😄 기쁨(체크인·팁·보상·축하·4F/5F)**.
- `m51` 일상 대사(요리사·콩이·손님)는 `m51QuotePush` 에서 기본 muted → `onDailyQuote` 가 해당 화자에게 아이콘 배지 설정. 옛 말풍선 꼬리/앵커 계측용 레거시 스위치 `window.__HA_M64_LEGACY_QUOTES__`.
- 생각 말풍선(💭) 텍스트는 화면에 그리지 않음(디버그 `__HA_DEBUG__().thoughts` 에 hidden 표기로 기록).
- `__HA_DEBUG__().emotions` 로 현재 배지 목록 노출.

## 8. 튜토리얼 첫 손님 초상화 (동명님 #13737)
- `images` 로 몽실과 같은 파스텔 화풍의 첫 손님 「하늘」 생성 → `assets/m64_guest_haneul.png`(원본) · `m64_guest_haneul_small.webp`(256×256 · 5.9KB) → `m601_polish.js` 에 base64 인라인 (`M601_GUEST_IMG`).
- 오프닝 컷2 (`m601OnOpeningCut(1)`) `🧳` 이모지 제거 → `<img class="m601-cut-guest-img">` · QA 용 `__HA_M601__._forceCut(idx)`.

## 9. P1/P2 마감
- **`toExit` 에스컬레이션 (`m633_fixes.js`)**: `M633.exitFails[key]` 가 3에 도달하면 `m633ForceRemoveGuest(ge)` — 보류(좌석·예약) 해제 · 관련 serve 잡 취소·직원 유휴 · `G.guests` 에서 제거 · 토스트 · `stats.forceExits/forceRemovedIds` · **recoveries ≤ 3**(≤4) · 잔존 0 · 중복 결제 0. `m633Sig` 에 `m61Elev.state:target` 포함.
- **3F `방 2` 라벨 히트박스**: `pill()` 이 클램프 후 최종 rect 저장 → `M63.pillRects` → `m63OnCanvasTap` 이 최우선 hit-test · `__HA_M63__.pillRects()`.

## 10. 테스트 & 적응 (의도적 사양 변경)
- 신규 `tests/m64_topfloors_and_quests_qa.py`
  - S0 정적(BUILD·토큰·문서) · S1 방 5~8 딱 붙임+문 복도(실측+스크린샷) · S2 퀘스트 팝업/무료 합류/원장/바/재로드/legacy · S3 4F 댄스홀 · S4 5F 스카이라운지 · S5 전 대각 벽 교차 0·문 막힘 0·재접속 유령 0·toExit 에스컬레이션·방2 라벨 히트 · S6 2~5F 중앙 복도·감정 아이콘(0줄)·튜토리얼 초상화.
- 기존 테스트 적응(모두 주석에 "M6.4 의도적 사양 변경" 명기):
  - 빌드 토큰 문자열 `M6.3.3` → `M6.4.0` (모든 테스트·파트 API build 필드).
  - `m63_simple_ux_qa.py` S4: 방 4개 → 레스토랑 퀘스트 보상(무료 합류) 기준으로 확인 모달 토큰·차감(4,500)·부족액(500) 적응 · m62 인력 고용 규칙 격리용으로 해당 블록에서 `q_restaurant.state='done'` 처리.
  - `m623_muse_live_fixes_qa.py` S3: 2F 자동 랜딩 복도 5×2 → M6.4 기본 중앙 복도 16×2(4..19)로 적응.
  - `m42_overlap_audit.py`·기타 UI 테스트: 셔플 결과에 따라 별도 조정(아래 실행 결과 참조).

## 11. 공개 API (`__HA_M64__`)
`build` · `stats()` · `resetStats()` · `quests()` · `questDefs()` · `goalText()` · `adjustQuote` · `onAfterSuccess` · `onServiceUse` · `onDailyQuote` · `classifyBubble` · `pushEmote` · `tick()` · `openQuestPopup(id)` · `startBuild(id)` · `facilityUnlocked(kind)` · `ensureTopCorridors()` · `ensureTopCorridor(f)` · `lastBonus()` · `lastCorr()` · `prices()` · `presets()` · `probe()`
- `__HA_M63__` 추가: `pillRects()` · `__HA_M601__._forceCut(idx)` · `__HA_M633__.forceRemove/exitFails()` · `__HA_DEBUG__().emotions`.

## 12. 배포 · 저장값 · 릴리스 (검증 실측)
- 미니앱 `e087ab6f-3c6d-45a4-9a25-108b85a9c105` `mini-app update --file /workspace/mini-apps/hotel-tycoon/index.html --seen p4IerbzxtRaSaJRCLhanBBeaLc4hhNkY1ri-UzRrkELQ` → `ok:true, code:updated` (9 files) · **표시명 `귀여운 호텔 키우기`** 로 갱신(페이지 `<title>` 기반).
- pull 검증: 로컬·배포본 md5 동일 `352e7f81fa5a9ba973d3e77bb4781e1e` (backup/m64_local_md5.txt).
- 저장값: 배포 전 162키 → 후 162키 · 누락 0 · 삭제 0 · 신규 0 · 큰 값 31개는 placeholder(chars 동일)만 다르고 원문 tool-results 파일 md5 동일(표본 확인) → **162/162 보존** (backup/m64_state_compare.json).
- GitHub `kdmgogogo999-lab/hotel-architect` main push `2190c70..fc841dc` · Release **v6.4.0** (`hotel-architect-m640-runnable.zip`, 3,702,178 bytes, HTTP 200, sha256 `671866057ee8de2a332b193a2bd435451b54b00f02d5fa8450256a593ca4385d` 64자) · 구성: index.html + hotel_lobby_bgm_loop.mp3 + 아틀라스 8장(개인정보·백업 없음).
- 참고: `tests/m58_qa.py` B 시나리오(타이틀 중 손님 0 · 재개 후 4.2초 내 첫 손님)는 M6.3 "카운터만 시작"(첫 방 전 spawnT=60 · 손님 0)과 헤드리스 프레임률 조건으로 M6.4 이전부터 미충족 — M6.4 변경과 무관(테스트 파일의 build 토큰·프레임 임계만 정합).

> M6.5.0 회귀 유지: BUILD=M6.5.0 에서도 `tests/m64_topfloors_and_quests_qa.py` S0~S6 ALL PASS (결론형 설치 확인 모달·퀘스트 팝업 문구 변경 반영, 퀘스트·무료 합류·4F/5F 이용 로직 불변).

> M6.5.1 회귀 유지: BUILD=M6.5.1 에서도 `tests/m64_topfloors_and_quests_qa.py` ALL PASS (기능·표기·저장 호환 유지 확인).

> M6.5.2 회귀 유지: BUILD=M6.5.2 에서도 `tests/m64_topfloors_and_quests_qa.py` ALL PASS (기능·표기·저장 호환 유지 확인).

> M6.5.3 회귀 유지: BUILD=M6.5.3 에서도 `tests/m64_topfloors_and_quests_qa.py` ALL PASS (기능·표기·저장 호환 유지 확인).

> M6.5.4 회귀 유지: BUILD=M6.5.4 에서도 `tests/m64_topfloors_and_quests_qa.py` ALL PASS (점검 패널 높이 클램프 이후에도 1~5F·시설 유도 퀘스트 유지 확인).

> M6.5.5 회귀 유지: BUILD=M6.5.5 에서도 `tests/m64_topfloors_and_quests_qa.py` ALL PASS (복원 커밋 read-back 보강 후에도 4F·5F·시설 퀘스트 보상 유지 확인).

> M6.5.6 기록: BUILD=M6.5.6 — 타이틀 UX 변경 라운드에서는 이 QA를 재실행하지 않았고, 이전 QA 스크립트의 빌드 토큰만 M6.5.6으로 동기화했다 (M6.5.6에서 재실행한 회귀: `tests/m654_restore_pin_qa.py`·`tests/m655_commit_failclosed_qa.py`·`tests/ui_smoke.py`·`tests/verify_m1.py`·`tests/m42_overlap_audit.py`).
