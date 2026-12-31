# M6.7.1 — 「나홀로 도시 키우기」 3D (OpenAssets CC0 사전 렌더 3D 스프라이트 38종 + 살아 움직이는 도시 136프레임)

- 빌드: `BUILD=M6.7.1` · `data-build-end="M6.7.1"` · 미니앱 `e087ab6f-3c6d-45a4-9a25-108b85a9c105`
- 핵심: 1호점 호텔과 **100% 같은 파이프라인** — 서버 Three.js r160 오프스크린 베이크(2:1 아이소메트릭) → 투명 WebP 아틀라스 → 앱에서는 WebGL 없이 Canvas 2D 아이소메트릭으로 렌더(피클 Android WebView는 WebGL 차단 → 실시간 WebGL 불가, M3부터 동일 방식).
- 소스: `m2_parts/m67_city_branch.js` · `build_m3.py`(아틀라스 data URI 주입 · BUILD=M6.7.1) · `bake_m671_city.py`(재현용 베이크 스크립트)
- 산출물: `m671_city_atlas.webp`(1152×2240, 38셀 192×320 · 앵커 96,256 · 69,614B) · `m671_alive_atlas.webp`(576×1632, 136셀 72×96 · 앵커 36,80 · 102,840B) · `m671_city_meta.json` · `data/m671_city_atlas_sources.json`(CC0 출처·sha256)
- 검증: `tests/m671_city_3d_assets_qa.py` (S0~S6) · `data/m671_report.json` · `data/m671_store_clean_scan.json`
- 스크린샷: `screenshots/m671_city_3d_robot_and_soft.png` · `screenshots/m671_city_3d_5zones_and_modals.png` · `screenshots/m671_title_save_notice.png`

## 1) OpenAssets CC0 3D 에셋 → 2:1 아이소메트릭 스프라이트 (38종)
- 1순위 18종: `casual-models/robot`, `factory-articulated-robot-arm`, `robot-domestic-butler-bot` · `city-glass-skyscraper-tower`, `furn-monitor-pc-setup`, `station-server-rack` · `veh-container-river-barge`, `factory-cargo-shipping-container`, `harbor-cargo-crane` · `coinop-classic-upright-cabinet`, `coinop-neon-arcade-marquee-arch`, `coinop-glowing-trophy-case` · `city-downtown-bank-hall`, `dustspur-bank-iron-safe-vault`, `loot-gold-bullion-stack` · `road-asphalt-crossroad`, `brass-lantern-post`, `tree-cherry-blossom`
- 대안 4종: `casual-models/workshop`, `factory-conveyor-straight`, `harbor-gantry-crane`, `city-art-deco-highrise` (+ 합성 4종: 로봇 라인·풀오토·화물 터미널·증권 거래소, + 컨테이너 색 변형 3종, + 회전 프레임 9종: `robot_arm_1..3`, `trade_gantry_1..3`, `game_trophy_1..3`)
- 전 GLB HTTP 200·`bytes`·`sha256` 일치 검증 후 베이크(원본 GLB는 저장소 미포함).
- 시설 ↔ 스프라이트: 로봇 `line→robot_workshop · arm→robot_arm(회전) · aiLine→robot_line · autoFac→robot_auto` / 소프트 `app→soft_pc · cloud→soft_rack · ailab→soft_tower` / 무역 `cargo→trade_cargo · ship→trade_barge(출렁) · port→trade_gantry(회전)` / 게임 `studio→game_cabinet · hit→game_arch · esports→game_trophy(회전)` / 은행 `branch→bank_hall · vault→bank_vault · exchange→bank_exchange`
- 도심 데코: 도로(교차로) · 가로등(황동 랜턴) · 벚꽃나무 + 구역별 포인트 데코(컨베이어·로봇·서버랙·PC·컨테이너·크레인·아케이드·트로피·금괴·금고) · 원경 아트데코 타워 2개
- 렌더: 밤하늘 구역 테마 그라데이션 · 별·달 · 스카이라인 · 구역색 아스팔트 광장 워시 · 바닥 그림자 · Lv3+ 글로우(Lv5 골드 펄스) · Lv 배지 · 이름 칩 · 진행 바 · 수확 배지 · 설비 이펙트(서버 LED 깜빡임·모니터 글로우·네온 펄스·금괴 스파클·금고 보안등 회전)
- 로드 실패 시 기존 2D 이모지 카드(`drawBld2D67`)로 안전 폴백.

## 2) 살아 움직이는 도시 (동명님 #17185 "공장 인부들 일하고 로봇들도 막 움직이고 실제 공장처럼")
- 자체 제작 3D 치비 캐릭터를 동일 Three.js 하네스로 베이크: 작업자 4종(노랑 안전모 `wy`, 주황 안전모 `wo`, 시민 `wc`, `wk`) × 8방향 × 4보행 프레임 = 128프레임 + 미니 지게차 `fk` 8방향 = 136프레임.
- 🤖 로봇공장: 안전모 작업자 2~6명 통로 보행 + 설비 앞 작업(상자 들기·용접 스파크) · 컨베이어 위 색상 부품 박스 3~9개 흐름 · 로봇팔 회전 프레임 스윙(1.4+Lv×0.45배속) · AGV 미니로봇 1~3대(박스 적재·점멸등) — 건물 수·레벨(Lv 합)에 비례해 밀도 증가.
- 💻 소프트: 개발자 작업·통로 보행 · 커피 배달 로봇 · 서버랙 LED 점멸 · 모니터 글로우 · 타워 창문 반짝.
- 🚢 무역: 항만 작업자 · 미니 지게차 1~2대 · 컨테이너 바지선 출렁임(사인 요동·회전) · 갠트리 크레인 회전.
- 🎮 게임: 기획자·테스터 보행 · 네온 아치 펄스 · 아케이드 화면 발광 · 트로피 회전.
- 🏦 은행: 은행 본점 앞 줄 선 고객 · 금괴/거래소 스파클 · 금고 보안등 회전.

## 3) 뮤즈 #597 P1/P2
- P1-① 잠금 게이트: `⭐ 1호점 평판 X.X / ★4.0` 막대 + `💰 오픈 투자금` 막대(6.2만/10만 = 62%) + 5구역 3D 썸네일 + `[👀 5구역 미리보기]` 구경 모드(건설 불가·레일로 5구역 시연 3D 구경·복귀 버튼).
- P1-② 통합 지갑 투명성: 건설 모달 카드별·업그레이드·구역 해금·해금 모달에 `호텔 공용 자금 사용 · 결제 후 잔액 OO원` · 원장 fail-closed 시 `저장 오류로 결제되지 않았어요. 잔액은 그대로예요.`
- P2 시너지 합계: 시설 모달 `현재 시너지 보너스: +OO% (🤖 로봇 +X%, 🏦 은행 +Y%)` (income67 곱셈 배율과 동일).

## 4) 뮤즈 #598 P1/P2
- P1-1 해금 즉시 `🤖 기본 라인 Lv.1` 무료 완공 선물(모달 `투자금 10만 · 차감 후 잔액 OO원 · 혜택: 🤖 기본 라인 1호기 무료 포함!`) → 450원/15초 자동 입금 즉시 가동.
- P1-2 호텔↔도시 배경 수익 정산: 호텔 모드 경과 초(최대 2시간 = 7,200초 상한)만큼 자동 입금 계열 누적 → 복귀 시 `settleBg67` 원자적 원장 정산(`bg:<slot>:<seq>` txId 멱등) + 토스트 `🏙️ 자리를 비운 동안 도시에서 +OO원 벌었어요! (상한 2시간)`.
- P2-1/2/3: 타일 셀 확대(ch 92→112 · 패딩 축소 · 스프라이트 1.18배) + 하단 요약 바 `총 수입 +OO원/15초 · 다음 입금 N초 · 수확 대기 N건` + 원터치 `[🧺 수확하기 N건]`/`[⬆️ 최저가 업그레이드 OO원]` + `[🏗️ 시설 건설]`.

## 5) 공개 플래그 & 타이틀 저장 안내 (동명님 #17225)
- `CITY_PUBLIC_ENABLED`: 기본 `false` → 스토어 배포판에서 도시 스위처(`#m67Switch`)·도시 오버레이(`#m67City`)·`다음 이야기` 도시 진행도 행 비노출. `?city_preview=1` 또는 `window.__M67_PREVIEW__ === true` 로만 도시 3D 미리보기/검증 모드 활성화. 1호점 플레이·170/170 저장값 100% 보존.
- 타이틀 화면 `.m34-intro-card`에 `💾 원활한 게임 저장을 위해 미니앱에 받아서 플레이하세요` 안내 한 줄 추가(두 모드 모두 표시 · 384×824 겹침 0px).

## 6) QA — `tests/m671_city_3d_assets_qa.py` (S0~S6)
- S0 정적·아틀라스·클린 스캔 0건·`index.html` 3.8MB 이하.
- S1 공개 기본 모드: 타이틀 저장 안내 표시·겹침 0px·스크린샷, 도시 DOM 미노출, 1호점 정상, 다음 이야기 도시 행 0.
- S2 `?city_preview=1` 잠금 게이트: ★3.2/★4.0·6.2만/10만·막대 80%/62%·5구역 3D 썸네일·미리보기 구경 모드(레일 전환·탭 차단·복귀).
- S3 해금 선물 Lv.1·3D/살아 움직임 로드·450원/15초 자동 입금·결제 후 잔액 문구·시너지 합계·요약 바·원터치 업그레이드(32,000원)·fail-closed 토스트.
- S4 5구역 3D 드로잉(폴백 0)·구역별 작업자/AGV/박스·캔버스 프레임 변화(애니메이션)·로봇팔 회전 프레임·384×824 겹침 0px·스크린샷 2장.
- S5 배경 수익 정산(1시간 기대값 정확·원장 일치·복귀 토스트·재진입 중복 0·2시간 상한 7,200초· reload 보존).
- S6 회귀: `m670_city_branch_qa.py` · `m665_audit_p1_qa.py` · `verify_m1.py` 18/18 · `m42_overlap_audit.py` 173상태 0건.
- m670 회귀 테스트 동기화: BUILD 상수 M6.7.1, 해금 선물·하단 요약 바/원터치 버튼·시너지 수치(+36%) 반영.

## 7) 용량
- `index.html` 3,181,034B(M6.7.0) → 3,284,523B(M6.7.1) · 증가 약 +103KB (아틀라스 2종 data URI 포함) · 3.8MB 이하.
