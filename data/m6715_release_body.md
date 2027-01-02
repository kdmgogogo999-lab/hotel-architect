M6.7.15 — ♨️ **귀여운 3D 스파 테라피스트(크림 카피바라) · 스파 문 자동 복구 · `?` 버튼 겹침 수정**

동명님 `#20808` *"근데 스파는 직원없어?"* · `#20824` *"응 넣어줘 귀여운애로3d로 모션자연스러운애로 해줘"* · 기획 `#20836` *"스파 입구 문 누락 확인 · 새 스파는 항상 복도 쪽 문 자동 · ? 버튼과 알림 카드 겹침 수정"*

## ♨️ 스파 전담 3D 동물 수인 「스파 테라피스트」 (`m2_parts/m6715_spa_therapist.js` 신규)
- **크림색 아기 카피바라**: 머리에 접은 흰 수건(세이지 줄무늬) · 세이지/민트 스파 가운+앞치마(흰 깃·허리띠·금색 명찰) · 왼손 작은 나무 대야(물+수건) · 오른손 아로마 병 · 분홍 볼터치 — 기존 M6.6.2 수인 9종과 같은 H3CB 7파츠 리그 · 2등신 치비
- Three.js r160 + 오프스크린 베이크(`bake_m6715_spa_therapist.py` · `m6715_spa_therapist_3d.js` · `m6715_spa_therapist_runner.js`) → **외부 아틀라스 `m6715_spa_therapist.webp` 1024×682 · 86KB · 72프레임** (index.html base64 인라인 0)
  - 8방향 × (서기 1 + **걷기 2프레임** w0/w1(다리·팔 교차 스윙+머리 바운스) + **스파 케어 6프레임** c0~c5(수건·대야 들어 건네기·고개 끄덕임))
  - `m3_view.js` `staffBaseKey` → `'spt'` · 블릿 직전 `__HA_M6715_FRAME__` 훅으로 걷기/케어/대기 프레임 재생
  - 112px 3/4 상반신 포트레이트를 11번째 초상화로 임베드(`embed_m6715_portrait.py` → `m661_visuals.js`)
- **역할·고용**: `M655_FAC_ROLE_ZONE.spatherapist='spa'` · 순서 `bartender · gymkeeper · spatherapist · dj · loungemgr` · 라벨 `스파 테라피스트` · 시설명 `스파` · 고용 140원/일당 22원 · 스파 완공 시 [직원] 목록 자동 노출(없으면 잠김 카드 `스파 완료 시 열림`) · 4F 스파 안 `canWalkAt` 빈 칸 배치
- **케어 동작 + 보너스**: 스파 이용 완료 훅(`__HA_M64__.onServiceUse` 래핑) — 같은 층 근무 테라피스트가 있으면
  - **스파 이용 수익 +20%**(최소 1원 · `addRevenue('spa')` · 손님 paid 가산) · **손님 만족도 +4** · 스파 청결 +2
  - 가장 가까운 테라피스트가 손님 옆 빈 칸으로 걸어가 **2.4초 케어 모션(6프레임)** + 은은한 스팀/하트 이펙트(`drawSpaFx`) → 제자리 복귀
  - 미고용 · 다른 층 · 스파 미보유 호텔 영향 0 · 새 저장 키 0

## 🚪 문 없는 구역 자동 복구 (기존 세이브)
- `m41_extras.js` `m41BootInit`: 문 없는 닫힌 구역을 '처리됨'으로 잠그지 않게 수정(문 0개면 자동 복구 대상)
- `repairDoorlessAll()`: 5개 층 순회 → `refreshZones` → m41 자동문 스캔 → 복도 인접 문 없는 구역은 m39 자동문 · 부팅(0.9초) · 층 전환 시 실행 · `stats.repairs`/`lastRepair`
- `m63_simple_ux.js` `[🚪 문 자동 달기]` 원클릭에 모든 층 폴백 추가 · `m61_floors.js` 랜딩 링이 기존 문 타일을 덮지 않게
- 새로 짓는 스파/바 프리셋은 항상 복도 쪽 출입문 자동 생성 + `valid`

## ❓ `?` 버튼 vs 코칭/알림 카드 겹침 수정 (`m2_parts/m6713_help_guide.js`)
- `layoutHelpBtn()` 이 `#m66Coach`(pad 8) · `.m66-coach` · `#m62ReviewCard` · `#m6710InfoCard` · `#m66TalentToast` 실하단 반영(등장 애니메이션 중 opacity 스킵 제거)
- `MutationObserver(#viewport subtree · class/style/hidden/childList)` + `rAF` + 250ms → 카드가 뜨거나 닫히거나 깜빡여도 **즉시 아래로 재배치**
- 360×640 · 384×640 · 384×824 코칭 카드 표시 중 / 숨김→표시 60ms **겹침 0건**

## 🆕 업데이트 소식
- `m673_patch_notes.js` 최신 **v6.7.15** (v6.7.14 `latest:false`) · 스파 테라피스트 · 케어 모션 · 수익 +20% · 문 자동 · `?` 수정 4줄

## 검증
- `tests/qa_m6715.py` **S0~S8 ALL PASS** (`data/m6715_report.json`)
  - S0 정적(BUILD · 아틀라스 72프레임/픽셀 변화 · 클린 스캔 0 · 문서) · S1 새 스파/바 프리셋 복도 쪽 문 자동 · S2 잠김 카드→노출→고용(140원)→스파 내부 배치→3D 로드/블릿 miss 0 · S3 +20%(100→20·최소 1원)·만족도 +4·케어 6프레임·걷기 w0/w1·이펙트·복귀 · S4 미고용/다른 층 보너스 0 · S5 reload 유지 · S6 ⚠ 경고+원클릭 [🚪 문 자동 달기]+재부팅 자동 복구 · S7 ? 버튼 겹침 0 · S8 산출물
- 회귀: `verify_m1.py` 18/18 · `qa_m6714` (S0~S9) · `qa_m6713` · `qa_m6712` · `qa_m6710` · `m673_patch_notes` ALL PASS
- 스크린샷 `screenshots/m6715_spa_therapist_in_spa.png` · `screenshots/m6715_staff_hire_spa.png`
- 유지: `city_v2` 무접촉 · `CITY_PUBLIC_ENABLED=false` · `#m664PreviewBtn`/`#m664TabSky` 유지 · 홍보 JSON 무변경 · **저장값 170/170키 보존**(배포 전/후 동일) · **새 저장 키 0** · index **3,555,724B** (< 3,800,000B)
- SHA256 `hotel-architect-m6715-runnable.zip` : `7270bf472187534f7db2a5143631882c0b9152852a7b9bf0cc4311edb5ea67b7`
