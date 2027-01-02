# M6.7.15 — ♨️ 귀여운 3D 스파 테라피스트 + 스파 문 자동 복구 + `?` 버튼 겹침 수정

- 빌드: `BUILD=M6.7.15` (`data-build-end="M6.7.15"`) · 미니앱 `e087ab6f-3c6d-45a4-9a25-108b85a9c105` · 1호점 「나홀로 호텔 키우기」 (`city_v2/` 무접촉)
- 사용자 원문: `#20808` "근데 스파는 직원없어?" · `#20824` "응 넣어줘 귀여운애로3d로 모션자연스러운애로 해줘"
- 기획(steering) 반영: `#20836` 스파 입구 문 누락 확인·새 스파는 항상 복도 쪽 문 자동 · `?` 버튼과 알림 카드 겹침 수정 · `qa_m6715.py` 겹침 0건 단언 · 174/174키 보존 · Release `v6.7.15`

## 1. 스파 전담 3D 동물 수인 「스파 테라피스트」
- 캐릭터: **크림색 아기 카피바라** — 머리에 접은 흰 수건(세이지 줄무늬) · 세이지/민트 스파 가운+앞치마(흰 깃·허리띠·금색 명찰) · 왼손 작은 나무 대야(물+접은 수건) · 오른손 아로마 병 · 분홍 볼터치 · 큰 초롱눈 (기존 M6.6.2 수인 9종과 같은 H3CB 버텍스컬러 7파츠 리그 · 2등신 치비)
- 베이크: `bake_m6715_spa_therapist.py` (Three.js r160 · 직교 아이소 az45°/el42° · 8.5시 조명 · S=96px/tile) → `m6715_spa_therapist.webp` **1024×682 · 86KB · 72프레임** (`spt:<d>` 서기 1 · `spt:<d>:w0/w1` 걷기 2 · `spt:<d>:c0..c5` 케어 6 × 8방향) + `m6715_spa_therapist_meta.json`
- 아틀라스는 **외부 .webp 파일**로만 참조 (index.html base64 인라인 0 — 3.8MB 한도 보호)
- 런타임: `m3_view.js` `staffBaseKey(role)` → `'spt'` · 블릿 직전 `__HA_M6715_FRAME__(o,t)` 훅 · `m2_parts/m6715_spa_therapist.js` `frameFor` (걷기 phase w0/w1 · 케어 t/dur → c0..c5 · 서기 spt:<dir>)
- 이펙트: `__HA_M51_DRAW__.char` 래핑 `drawSpaFx` — 케어 중 은은한 스팀 3줄 + 💗 (평소 옅은 스팀 1줄)
- 포트레이트: 112px 3/4 상반신 WebP data-URI 를 11번째 초상화로 임베드 (`embed_m6715_portrait.py` → `m661_visuals.js` `M661_PORTRAITS.spatherapist` · `M661_ROLE_KEY.spatherapist`)

## 2. 역할·고용·보너스
- `m64_quests_and_topfloors.js`: `M655_FAC_ROLE_ZONE.spatherapist='spa'` · `M655_FAC_ROLE_ORDER=['bartender','gymkeeper','spatherapist','dj','loungemgr']` · `M655_FAC_ROLE_LABEL` 스파 테라피스트 · `M655_FAC_ROLE_FACNAME` 스파 · `ROLE_INFO.spatherapist`(♨️ 140원 · 일당 22 · 수익 +20%·만족도 보너스) · `STAFF_TRAITS.spatherapist` · `UNIFORM_INFO` · `M33_STAFF_SHORT`
- `m40_extras.js`: 빠른 고용 잠김 카드 `스파 테라피스트 — 스파 완료 시 열림`
- 고용: 스파 구역 valid 일 때만 [직원] 목록 노출 · 4F 스파 안 `canWalkAt` 빈 칸 배치 · 스파 미보유 호텔 영향 0
- 스파 이용 완료 훅 (`__HA_M64__.onServiceUse` 래핑): 같은 층 근무 테라피스트가 있으면 **수익 +20%(최소 1원 · addRevenue('spa') · 손님 paid 가산) · 만족도 +4 · 스파 청결 +2** · `pickTherapist`(케어 중 아닌 가까운 직원 우선, 모두 바쁘면 가까운 직원이 보너스만)
- 케어 모션: 손님 옆 스파 내부 빈 칸(`findCareSpot`, 최대 6칸 경로)으로 이동 → 2.4초 케어(6프레임) → 제자리 복귀 (`M.care` 런타임 상태만 · 저장 안 함)

## 3. 문 없는 구역 자동 복구 (기존 세이브)
- `m41_extras.js` `m41BootInit`: `z._m41c = (info.closed && info.doors > 0) ? 1 : 0` — 문 없는 닫힌 구역이 영구 잠김 처리되던 결함 수정
- `m6715_spa_therapist.js` `repairDoorlessAll`: 5개 층 순회(useFloor), `refreshZones` → m41 자동문 스캔 → 복도 인접 문 없는 구역은 `__HA_M39__.doorQuote/autoDoors` · 부팅(0.9초) · 층 전환 시 실행 · `lastRepair`/`stats.repairs`
- `m63_simple_ux.js` `[🚪 문 자동 달기]`(m63Recover autodoor)에 `repairDoorlessAll` 폴백 추가
- `m61_floors.js` 랜딩 링 벽 생성 시 기존 문 타일 보존
- 새 스파/바 프리셋 건설 → 복도 쪽 문 자동 생성 + valid (S1 검증)

## 4. `?` 버튼 vs 코칭/알림 카드 겹침
- `m6713_help_guide.js` `layoutHelpBtn`: `#m66Coach`(pad 8) · `.m66-coach` · `#m62ReviewCard` · `#m6710InfoCard` · `#m66TalentToast` 실제 하단 반영 · 애니메이션 중 opacity 스킵 제거
- `_m6713Observe`: `MutationObserver(#viewport subtree · attributes class/style/hidden · childList)` + `document.body childList` + `resize` → 즉시 `layoutHelpBtn` + rAF 재계산 · 추적 인터벌 350→250ms · `M.lastLayout` 진단

## 5. 크기/호환
- `build_m3.py`: m6715 메타 병합 · 파트 주입 · 백틱 없는 파트의 줄 앞뒤 공백 제거(의미 동일, 약 -250KB)
- `index.html`: **3,553,964B** (< 3,800,000B) · 새 저장 키 0 · `CITY_PUBLIC_ENABLED=false` · `#m664PreviewBtn`/`#m664TabSky` 유지 · 홍보 JSON 무변경

## 6. 검증 (`tests/qa_m6715.py`)
- S0 정적(토큰·아틀라스 72프레임·프레임 픽셀 변화·클린 스캔 0·문서)
- S1 새 스파/바 프리셋 → 복도 쪽 문 자동 · valid
- S2 잠김 카드 → 스파 완공 노출 → 고용(140원) · 스파 내부 walkable · 3D 로드/블릿 miss 0 · `screenshots/m6715_staff_hire_spa.png`
- S3 +20% 수익(100→20 · 최소 1원) · 만족도 +4 · 케어 6프레임(c0..c5) · 걷기 w0/w1 · 스팀/하트 · 복귀 · `screenshots/m6715_spa_therapist_in_spa.png`
- S4 테라피스트 없음/다른 층 → 보너스 0 · 같은 층 → +20%
- S5 reload 유지 (테라피스트·문·valid·hireCounts·잔여 케어 0)
- S6 문 없는 세이브: ⚠ 경고 + 원클릭 [🚪 문 자동 달기] · 재부팅 자동 복구
- S7 `?` 버튼 vs 코칭 카드 겹침 0 (360×640·384×640·384×824 · 깜빡임 60ms 대응)
- S8 산출물(스크린샷 2장 · 아틀라스)
- 회귀: `tests/verify_m1.py` 18/18 · `tests/qa_m6714.py` ALL PASS

## 7. 검증 결과 (`tests/qa_m6715.py` S0~S8 ALL PASS · `data/m6715_report.json`)
- S0 정적: BUILD=M6.7.15 · m6715 토큰/역할/잠김 카드/뷰 훅 · 문 복구 토큰(m41/m63/m61) · m6713 동적 카드 토큰 · m673 v6.7.15(최신) · 아틀라스 72프레임·bounds·프레임 픽셀 변화(걷기 2 · 케어 6 모두 상이) · 초상화 11종 · 홍보 JSON 무변경 · 클린 스캔 24파일 0건 · index 3,555,724B · 문서
- S1 새 스파/바 프리셋 → 복도 쪽 출입문 자동 생성 · valid
- S2 스파 미보유 잠김 카드 → 완공 후 노출 → 고용 140원 차감 → 4F 스파 안 walkable 배치 → 3D 로드(1024×682) · 블릿 miss 0
- S3 +20%(100→20) · 최소 1원 · 만족도 +4 · 케어 c0..c5 6프레임 + 걷기 w0/w1 · 스팀/하트 이펙트 · 제자리 복귀
- S4 미고용/다른 층 보너스 0 · 같은 층 +20%
- S5 reload 후 테라피스트·문·valid·hireCounts 유지 · 잔여 케어 0 · 불필요 복구 0
- S6 문 제거 → ⚠ 경고 칩 · 경고 카드 `[🚪 문 자동 달기]` 원클릭 복구 · 다시 문 제거 후 reload → 부팅 자동 복구(added 1) · valid
- S7 `?` 버튼 vs 코칭 카드 360×640·384×640·384×824 겹침 0 (숨김→표시 60ms에도 0 · `lastLayout.blockers`에 m66Coach 반영)
- S8 스크린샷 2장(768×1648) · 아틀라스 88,346B / 메타 4,605B
- 회귀: `verify_m1.py` 18/18 · `qa_m6714`(S0~S9) · `qa_m6713` · `qa_m6712` · `qa_m6710` · `m673_patch_notes` ALL PASS

## 8. 배포 · GitHub Release
- **미니앱 배포**: `mini-app update e087ab6f-3c6d-45a4-9a25-108b85a9c105 --file mini-apps/hotel-tycoon/index.html --seen p4Ierbz…` 성공 — 페이지 + 폴더 23파일(`m6715_spa_therapist.webp` 포함) 업로드 · 로컬/원격 `index.html` md5 **`807c07d4f6e9632384170275dd50f9a9`** (SHA256 `42dea69e3df774c031e2da127d3be01e3515eb4c73046564f4a44c22aa640264`, 3,555,724B) · `mini-app pull` md5 일치
- **저장값**: 배포 전/후 `mini-app state get` **170/170키 100% 보존** (키 순서·kb 3,349KB 동일 · seen 마커 불변 = 쓰기 0) — 참고: M6.7.14 시점 스냅샷은 174키였으나 `ha_v4_slot_3366b31e…_A/B`·`ha_v4_slot_4cecd64c…_A/B` 4개 키가 이번 작업 전(외부에서) 이미 정리되어 배포 직전 기준 170키
- **GitHub**: `main` `1f575c2` 푸시 · 태그 `v6.7.15` → `1f575c2`
- **Release**: https://github.com/kdmgogogo999-lab/hotel-architect/releases/tag/v6.7.15 (release id 507432702)
  - 자산 `hotel-architect-m6715-runnable.zip` (24파일 · 4,520,480B · zip 내 `index.html` md5 `807c07d4…` 일치 · `m6715_spa_therapist.webp` 포함)
  - SHA256 `7270bf472187534f7db2a5143631882c0b9152852a7b9bf0cc4311edb5ea67b7` (`data/m6715_release_sha256.txt`) · 다운로드 HTTP **200** · sha256 재검증 일치
  - 릴리스 노트 `data/m6715_release_body.md`
- `mini-app store-draft start` 는 메인이 스크린샷 검수 후 직접 실행 (열린 드래프트는 새 업로드로 제출 거부 상태 → `mini-app store-draft start` 로 최신화 필요)
