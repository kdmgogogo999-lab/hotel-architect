# OpenAssets (CC0 1.0) 에셋 선별 보고서 — 「나홀로 호텔 키우기」 M6.7 몽글 시티 (5구역)

- 작성: 2026-12-31 18:20 KST
- 조사 대상: OpenAssets 라이브 카탈로그 `https://openvfx.ai/assets/index.json` — **revision `75d99774c515`** · `count 207,879` · `cards 153,707` · `catalogDigest f52ce8a60262e1541592606e2112fc126eb840150676ea6deadc22814362812a` (2026-12-30 캐릭터 보고서 때의 `aaf0bac02523`에서 갱신됨)
- 범위: **M6.7 몽글 시티 5구역(🤖 로봇공장 · 💻 소프트회사 · 🚢 무역회사 · 🎮 게임회사 · 🏦 은행) + 도심 배경/공통 소품 + 시티 BGM 1곡**의 **탐색·선별·검증·프리뷰 저장·보고서 작성까지만**. 미니앱 소스·빌드·배포·기존 에셋은 한 글자도 건드리지 않았다(새 폴더 `assets/openassets_city_candidates/`와 이 보고서만 추가).
- 방식: M6.5 `openassets_m65_picks.md` · 캐릭터 `openassets_characters_picks.md`와 같은 **라이브 인덱스·라이브 팩 매니페스트 기준**. 저장소 카탈로그는 쓰지 않았다(404 팩 제외 목적).
  - 라이브 3D 모델 팩 **177개 전부의 매니페스트를 내려받아 5,911개 GLB 항목을 전수 검색**(이름·태그·설명·스타일·삼각형·용량). 177/177 라이브 HTTP 200 확인.
  - 후보 44종은 GLB·프리뷰를 실제로 내려받아 **HTTP 200 + 매니페스트 `bytes`·`sha256` 일치 + GLB 2.0 헤더/JSON 파싱**까지 확인했다(전부 일치). 미리보기 webp 41장을 직접 열어 **육안 확인**(3종은 매니페스트에 preview 없음).
  - BGM 2곡(추천 1 + 대안 1)은 MP3 다운로드 + `sha256` 일치 + `ffprobe`/`ffmpeg` 디코드 OK.

---

## 0. 한눈에 보는 결과

| 구역 | 1순위 추천 (3종) | 합계 용량 | 합계 트라이앵글 | 판단 |
|---|---|---:|---:|---|
| 🤖 로봇공장 | `casual-models/robot` · `factory-articulated-robot-arm` · `robot-domestic-butler-bot` | 716,780 B (700 KiB) | 13,060 | **가져다 쓰기 유리** (파스텔 로봇+저폴리 설비 완비) |
| 💻 소프트회사 | `city-glass-skyscraper-tower` · `furn-monitor-pc-setup` · `station-server-rack` | 96,004 B (94 KiB) | 676 | **가져다 쓰기 유리** (단, 사옥 외관은 변형/추가) |
| 🚢 무역회사 | `veh-container-river-barge` · `factory-cargo-shipping-container` · `harbor-cargo-crane` | 66,804 B (65 KiB) | 444 | **가져다 쓰기 유리** (대형 컨테이너선은 부재 → 바지선 대체) |
| 🎮 게임회사 | `coinop-classic-upright-cabinet` · `coinop-neon-arcade-marquee-arch` · `coinop-glowing-trophy-case` | 102,384 B (100 KiB) | 640 | **가져다 쓰기 유리** (전용 팩 40종×2) |
| 🏦 은행 | `city-downtown-bank-hall` · `dustspur-bank-iron-safe-vault` · `loot-gold-bullion-stack` | 156,404 B (153 KiB) | 1,104 | **가져다 쓰기 유리** (금고실 내부는 조합) |
| 🏙 도심 공통 | `road-asphalt-crossroad` · `brass-lantern-post` · `tree-cherry-blossom` | 244,828 B (239 KiB) | 4,598 | **가져다 쓰기 유리** |
| **1순위 18종 합계** | | **1,383,204 B (1.32 MiB)** | **20,522** | 전부 CC0 1.0 · 전부 검증 완료 |
| 🎵 시티 BGM | `hc-bgm-pastel-sprint-loop` | 1,512,422 B (1.44 MiB) | – | 128 BPM, 62.7초 루프 MP3 |

> 1순위 18종 중 `casual-models` 2종(robot · brass-lantern-post, painted·tex 2)을 뺀 16종은 **텍스처 0(버텍스 컬러 저폴리)** 로, 각각 9~116KB·72~820 트라이앵글이다. 호텔 3D 아틀라스(8방향 WebP 베이크)에 바로 프레임을 추가할 수 있는 용량·복잡도다.

저장 위치: `hotel-architect-project/assets/openassets_city_candidates/`
- `00_city_primary_picks_contact_sheet.webp` — 1순위 18종을 구역별 3×6으로 묶은 합성 시트(우리가 합성, 138,950 B, 각 타일은 매니페스트 sha256 검증된 preview webp)
- `01_로봇공장_robot_preview.webp` (12,608 B) · `02_무역회사_container-river-barge_preview.webp` (16,284 B) · `03_게임회사_arcade-upright-cabinet_preview.webp` (13,864 B) · `04_은행_downtown-bank-hall_preview.webp` (13,116 B)
- `openassets_city_candidates.json` (50,958 B) — 후보 44종 + BGM 2곡의 ID·URL·sha256·bytes·정점 수·검증 결과·추천 사유 기계 판독용

---

## 1. 구역별 1순위 후보 (전부 CC0 1.0 · 200 OK · sha256 일치 · GLB v2 파싱 OK · 미리보기 육안 확인)

공통 표기: 라이선스는 전부 **CC0 1.0 Universal** (`licenseId: "cc0-1.0"`, 상업 이용·수정·재배포 가능, 크레딧 의무 없음). 형식은 전부 **glTF 2.0 binary `.glb`**, 애니메이션 0(정적), 텍스처 0(버텍스 컬러) 또는 2~3(webp, `EXT_texture_webp`, Draco 아님). 미리보기 URL은 `https://openvfx.ai/assets/...` 경로로, 아래 표에는 파일명만 적었다.

### 🤖 1. 로봇공장

| # | 에셋명 / ID | 역할 | 라이선스 | 형식 · 용량 · 트라이앵글 | 미리보기 | 추천 |
|---:|---|---|---|---|---|---|
| R1 | **Robot** · `casual-models/robot` | 미니 로봇(마스코트·견학 손님) | CC0 1.0 | GLB · **579,832 B** · 12,144 tri · cartoon/painted · tex 2 · 노드 3 | `previews/casual-models/robot.webp` | **그대로 사용 (+색 변형 추천)** |
| R2 | **Articulated Robot Arm** · `wave18-3d-industrial-factory-machinery/factory-articulated-robot-arm` | 로봇팔(생산 설비) | CC0 1.0 | GLB · **35,440 B** · 240 tri · low-poly · tex 0 | 동일 경로 `files/<pack>/<id>.webp` | **그대로 사용** |
| R3 | **Robot Domestic Butler Bot** · `wave16-3d-mechs-robots/robot-domestic-butler-bot` | 미니 로봇 직원(쟁반 든 버틀러) | CC0 1.0 | GLB · **101,508 B** · 676 tri · low-poly · tex 0 · 노드 4 | 동일 | **그대로 사용** |

- **R1 선정 이유**: 라이브 프리뷰에서 확인한 결과 **파스텔 장난감(painted) 질감의 둥근 미니 로봇**(돔 머리·화면 눈·안테나·바퀴발)이다. 카탈로그 전체에서 우리 호텔 파스텔 톤과 가장 잘 맞는 로봇이며, 12,144 tri는 `casual-models` 정적 동물(15,000 tri)보다 가볍다. **색조 변형(민트/분홍/노랑)으로 로봇 여러 대를 돌려쓰는 것이 현실적**이다. `EXT_texture_webp`만 사용(Draco 아님).
- **R2 선정 이유**: 오렌지·노랑 저폴리 다관절 로봇팔(240 tri·35KB). 8방향 베이크 시 프레임당 8~15KB 예상이라 공장 라인에 2~3대 배치해도 부담이 없다.
- **R3 선정 이유**: 흰색·민트 체임버에 쟁반을 든 버틀러 로봇. "로봇공장에서 일하는 귀여운 미니 로봇" 캐릭터로 R1(견학 손님·마스코트)과 역할이 겹치지 않는다.
- **같은 구역 추가 후보(대안)**: `wave10-3d-factory-lab/factory-conveyor-straight` (컨베이어 벨트, 332 tri·39,864 B, `factory-conveyor-corner` 84 tri와 모듈 조합 가능) · `wave16-3d-mechs-robots/robot-factory-welding-arm` (용접 로봇팔, 272 tri·42,844 B) · `casual-models/workshop` (파스텔 작업장/공장 **건물**, 12,000 tri·598,732 B, cartoon) · `wave16-3d-modern-city-buildings/city-industrial-warehouse` (저폴리 창고 건물, 124 tri·20,364 B) · `wave10-3d-factory-lab/factory-blast-furnace` (용광로, 140 tri·18,800 B) · `wave18-.../factory-cargo-shipping-container` (출하 상자, 무역회사와 공용).

### 💻 2. 소프트회사

| # | 에셋명 / ID | 역할 | 라이선스 | 형식 · 용량 · 트라이앵글 | 추천 |
|---:|---|---|---|---|---|
| S1 | **City glass skyscraper tower** · `wave16-3d-modern-city-buildings/city-glass-skyscraper-tower` | 소프트회사 사옥(유리 타워) | CC0 1.0 | GLB · **44,592 B** · 292 tri · low-poly · tex 0 | **그대로 사용 (+색 변형)** |
| S2 | **Furn monitor pc setup** · `wave9-3d-home-office-furniture/furn-monitor-pc-setup` | 데스크 PC 세트(모니터+본체+키보드) | CC0 1.0 | GLB · **16,096 B** · 108 tri · low-poly · tex 0 | **그대로 사용** |
| S3 | **Station server rack** · `wave10-3d-scifi-corridors/station-server-rack` | 서버랙 | CC0 1.0 | GLB · **35,316 B** · 276 tri · low-poly · tex 0 | **그대로 사용 (+색 변형)** |

- **S1**: 흰색·하늘색 유리 타워(점등 창문). 파스텔 톤에 이질감이 없고, **유리 색조를 파랑/민트/핑크로 바꿔 다른 구역 기업 건물에도 재사용**할 수 있다. 꼭대기의 안테나·옥탑이 있어 "테크 기업" 느낌이 난다.
- **S2**: 하늘색 모니터+분홍 본체 타워의 저폴리 데스크 세트. **108 tri·16KB로 가장 가벼워** 사무실 바닥에 4~6세트 반복 배치에 적합하다.
- **S3**: 짙은 회색 랙에 초록·노랑 LED. 저폴리 스타일이라 방 색과 어울리고, **서버실 방에 3~4대 나란히** 두면 바로 "소프트회사"가 읽힌다. 랙 LED 부분 색 변형(파랑/초록)으로 포인트를 줄 수 있다.
- **판단**: 내부 소품(책상·PC·서버)은 그대로 쓰기 유리. 다만 **사옥 외관 전용 모델은 이 타워 1종뿐**이라 여러 소프트회사 건물이 필요하면 **색 변형 또는 직접 제작**이 유리하다.
- **같은 구역 추가 후보(대안)**: `wave9-3d-home-office-furniture/furn-office-desk` (84 tri·11,536 B) · `furn-ergonomic-chair` (136 tri·17,504 B) · `wave20-3d-school-library-props/campus-computer-lab-station` (96 tri·17,588 B) · `h8-3d-cyber-neon-pachinko-arcade/glb3d-h8-arc-esports-streamer-arena-desk` (듀얼모니터 데스크, 60 tri·11,628 B, **매니페스트에 preview 없음**) · `wave16-3d-modern-city-buildings/city-art-deco-highrise` (164 tri·25,928 B).

### 🚢 3. 무역회사

| # | 에셋명 / ID | 역할 | 라이선스 | 형식 · 용량 · 트라이앵글 | 추천 |
|---:|---|---|---|---|---|
| T1 | **Container river barge** · `wave18-3d-vehicles-aircraft-boats/veh-container-river-barge` | 컨테이너선(바지선) | CC0 1.0 | GLB · **19,812 B** · 120 tri · low-poly · tex 0 | **그대로 사용** (1순위 대표) |
| T2 | **Cargo shipping container** · `wave18-3d-industrial-factory-machinery/factory-cargo-shipping-container` | 컨테이너 박스 | CC0 1.0 | GLB · **35,436 B** · 240 tri · low-poly · tex 0 | **그대로 사용 (+색 변형)** |
| T3 | **Harbor cargo crane** · `wave10-3d-pirate-harbor/harbor-cargo-crane` | 항구 화물 크레인 | CC0 1.0 | GLB · **11,556 B** · 84 tri · low-poly · tex 0 | **그대로 사용** |

- **T1**: 알록달록한 컬러 컨테이너(주황·노랑·민트·파랑·빨강)를 가득 실은 바지선. **120 tri·19.8KB로 부두의 주인공**이 되기에 용량이 거의 공짜다. 화물선(컨테이너선) 계열에서 이보다 잘 맞는 모델은 카탈로그에 없다.
- **T2**: 빨간 골판 컨테이너(240 tri). **머티리얼 색만 바꿔 파랑·초록·노랑 변형**을 만들어 부두에 쌓으면 무역항 분위기가 완성된다.
- **T3**: 나무 기중기+상자(84 tri·11.6KB). 파스텔 저폴리 톤에 맞고 `wave15-3d-harbor-nautical/harbor-gantry-crane`(144 tri·22,140 B)와 함께 쓰면 부두에 크레인 2종이 된다.
- **판단**: **대형 컨테이너선(수천 TEU급)이나 현대식 항구 크레인은 카탈로그에 없다** → 바지선+컨테이너+크레인 조합이 정답. 화물 트럭은 대안 참고.
- **같은 구역 추가 후보(대안)**: `wave15-3d-harbor-nautical/harbor-gantry-crane` (144 tri·22,140 B) · `harbor-timber-wharf-pier` (부두, 312 tri·44,368 B) · `harbor-cargo-pallet-stack` (396 tri·56,956 B, 매니페스트 확인) · `wave18-3d-vehicles-aircraft-boats/veh-box-cargo-delivery-van` (주황·흰 밴, 424 tri·63,808 B) · `wave16-3d-vehicles-cars-trucks/vehicle-cargo-box-truck` (박스트럭, 1,292 tri·181,600 B — 조금 무거움).

### 🎮 4. 게임회사

| # | 에셋명 / ID | 역할 | 라이선스 | 형식 · 용량 · 트라이앵글 | 추천 |
|---:|---|---|---|---|---|
| G1 | **Classic Upright Cabinet** · `wave22-3d-arcade-cabinets-pinball/coinop-classic-upright-cabinet` | 아케이드 캐비닛 | CC0 1.0 | GLB · **46,652 B** · 292 tri · low-poly · tex 0 | **그대로 사용** |
| G2 | **Neon Arcade Marquee Arch** · `wave22-3d-arcade-cabinets-pinball/coinop-neon-arcade-marquee-arch` | 네온 아케이드 아치 사인 | CC0 1.0 | GLB · **13,320 B** · 72 tri · low-poly · tex 0 | **그대로 사용** |
| G3 | **Glowing Trophy Case** · `wave22-3d-arcade-cabinets-pinball/coinop-glowing-trophy-case` | 트로피 진열장 | CC0 1.0 | GLB · **42,412 B** · 276 tri · low-poly · tex 0 | **그대로 사용 (+내부 트로피 조합)** |

- **G1**: 파랑·보라·분홍·노랑 파스텔 네온 캐비닛. `wave22-3d-arcade-cabinets-pinball` 팩 40종(캐비닛·핀볼·리듬게임·인형뽑기·게임기)은 전부 **72~816 tri·13~117KB**로, 게임회사 구역 전용으로 설계된 듯 정확히 맞는다.
- **G2**: 입구에 세우는 보라·분홍 네온 아치(72 tri). **간판 1개로 "게임회사" 입구가 완성**된다.
- **G3**: 반투명 진열장 — 안에 `wave10-3d-sports-arcade-music/sport-trophy-championship`(368 tri·43,972 B)이나 M6.5에서 이미 선별한 `wave15-3d-sports-arena/arena-trophy-pedestal`(348 tri·50,320 B)을 조합하면 "수상 이력" 연출이 된다.
- **같은 구역 추가 후보(대안)**: `coinop-neon-wall-scoreboard` (72 tri·14,344 B) · `coinop-claw-crane-cabinet` (348 tri·52,360 B) · `coinop-retro-pinball-machine` (216 tri·36,260 B) · `wave10-3d-sports-arcade-music/arcade-pinball-machine` (240 tri·32,016 B) · `h8-3d-cyber-neon-pachinko-arcade/glb3d-h8-arc-esports-streamer-arena-desk` (60 tri·11,628 B, preview 없음) · `props-retro-pixel-arcade-hall/prop-arc-space-invader-trophy-spire` (456 tri·66,328 B, 레트로 네온 톤).

### 🏦 5. 은행

| # | 에셋명 / ID | 역할 | 라이선스 | 형식 · 용량 · 트라이앵글 | 추천 |
|---:|---|---|---|---|---|
| B1 | **City downtown bank hall** · `wave16-3d-modern-city-buildings/city-downtown-bank-hall` | 은행 건물(클래식 열주+금색 돔) | CC0 1.0 | GLB · **115,460 B** · 820 tri · low-poly · tex 0 | **그대로 사용** |
| B2 | **Dustspur Bank Iron Safe Vault** · `wave24-3d-western-frontier-saloon-rail/dustspur-bank-iron-safe-vault` | 금고(철제 세이프) | CC0 1.0 | GLB · **31,568 B** · 212 tri · low-poly · tex 0 | **그대로 사용** |
| B3 | **Gold bullion stack** · `wave10-3d-loot-alchemy-food/loot-gold-bullion-stack` | 금괴 더미 | CC0 1.0 | GLB · **9,376 B** · 72 tri · low-poly · tex 0 | **그대로 사용** |

- **B1**: 흰 대리석 열주에 **금색 돔**을 얹은 고전 은행 건물. 현대 도시 세트(`wave16-3d-modern-city-buildings`)에 들어 있어 건물끼리 톤이 통일된다.
- **B2**: 회색 철제 금고(금색 다이얼 손잡이·금괴 1개). 팩 이름은 서부극이지만 **프리뷰상 서부풍 장식은 사실상 보이지 않아 현대 은행 금고로 그대로 써도 무리 없다**. 금고실에 2~3개 배치.
- **B3**: 72 tri·9.4KB로 가장 가벼운 금괴 더미. 금고 옆·카운터 위에 반복 배치.
- **판단**: 은행 **건물+금고+금괴+화폐**가 모두 확보된다. 다만 **금고실 내부 소품(원형 금고문, 금고 선반 등)은 얇다** → B2·B3 조합으로 채우거나, 대형 원형 금고문이 필요하면 직접 제작이 유리하다.
- **같은 구역 추가 후보(대안)**: `wave9-3d-chests-pickups-traps/pick-coin-stack-gold` (금화 더미, 520 tri·60,444 B) · `casual-models/gold-star-coin` (파스텔 금색 코인, 4,000 tri·112,948 B, painted) · `casual-models/brass-balance-scale` (파스텔 황동 저울, 8,044 tri·561,068 B — 은행 상징 소품, 베이크 무거움) · `h4-3d-noir-detective-office/noir41-combination-floor-safe` (다이얼 금고, 548 tri·78,956 B, retro, **preview 없음**) · `wave24-3d-ancient-egypt-temple-relics/karnakrel-treasury-gold-ingot-stack` (120 tri·18,860 B, 매니페스트 확인).

### 🏙 6. 도심 배경 / 공통 소품

| # | 에셋명 / ID | 역할 | 라이선스 | 형식 · 용량 · 트라이앵글 | 추천 |
|---:|---|---|---|---|---|
| C1 | **Road asphalt crossroad** · `wave10-3d-modular-roads/road-asphalt-crossroad` | 도로 모듈(교차로) | CC0 1.0 | GLB · **19,740 B** · 156 tri · low-poly · tex 0 | **그대로 사용 (+모듈 조합)** |
| C2 | **Brass lantern post** · `casual-models/brass-lantern-post` | 가로등(파스텔 랜턴) | CC0 1.0 | GLB · **172,684 B** · 4,000 tri · painted · tex 2 | **그대로 사용** |
| C3 | **Tree cherry blossom** · `wave9-3d-trees-foliage/tree-cherry-blossom` | 벚꽃 가로수 | CC0 1.0 | GLB · **52,404 B** · 442 tri · low-poly · tex 0 | **그대로 사용** |

- **C1**: 아스팔트 4-way 교차로. 같은 팩의 `road-asphalt-straight-4m`(72 tri·10,164 B)·`road-pedestrian-crosswalk`(96 tri·12,928 B)·`road-asphalt-corner-90`(96 tri)와 **모듈 타일로 시티 도로망**을 짤 수 있다. 전부 10~20KB라 8방향 베이크 부담이 거의 없다.
- **C2**: 동화풍 황동 랜턴 가로등(painted). `common-3d-architecture-props/street-lamp`(480 tri·26,448 B, 저폴리 현대식, preview 없음)보다 **우리 호텔 파스텔 톤에 맞는다**. 4,000 tri라 가로등이 많으면 비용이 커지므로 **저폴리 street-lamp와 2:1 혼용**을 권한다.
- **C3**: 분홍 파스텔 벚꽃 나무(442 tri). 도심 가로수로 반복 배치. 같은 팩 `tree-oak-tall`(548 tri)·`bush-hedge-trimmed`(144 tri) 등과 조합.
- **같은 구역 추가 후보(대안)**: `casual-models/green-frame-park-bench` (민트 프레임+나무 벤치, 3,092 tri·175,912 B, painted) · `wave16-3d-modern-city-buildings/city-traffic-signal-gantry` (신호등 갠트리, 600 tri·88,260 B) · `city-park-fountain-plaza` (공원 분수 광장, 512 tri·74,012 B) · `city-art-deco-highrise` (164 tri·25,928 B) · `common-3d-architecture-props/street-lamp` (480 tri·26,448 B, preview 없음) · `casual-models/clock-tower` (파스텔 시계탑 랜드마크, 11,912 tri·673,484 B, cartoon — 한 곳만 배치 권장) · `wave10-3d-modular-roads/road-asphalt-straight-4m`·`road-pedestrian-crosswalk`.

### 🎵 7. 시티용 경쾌한 BGM (추천 1곡 + 대안 1곡)

| # | 에셋명 / ID | 길이·BPM·키 | 포맷 · 용량 | 라이선스 | 추천 |
|---:|---|---|---|---|---|
| M1 | **Bgm Pastel Sprint Loop** · `wave11-music-cozy-tactics-arcade/hc-bgm-pastel-sprint-loop` | 62.69 s · **128 BPM** · – | MP3 192 kbps · 44.1 kHz stereo · **1,512,422 B** · `loop=true` | CC0 1.0 | **그대로 사용 (1순위)** |
| M2 | **Spring Blossom Festival** · `music-cozy-casual/spring-blossom-festival` | 62.09 s · 116 BPM · – | MP3 · 44.1 kHz stereo · **1,498,002 B** · `loop=true` | CC0 1.0 | 대안 |

- **M1**: 설명 "Bouncy 128 BPM marimba and synth-bass runner loop" — **마림바+신스베이스의 통통 튀는 파스텔 톤**으로, 시티 5구역(특히 🎮 게임회사·🤖 로봇공장)의 경쾌한 분위기와 이름값이 맞는다. 62.7초 루프, 기존 호텔 BGM(75초·451KB)과 길이가 비슷해 `#haBgm` 교체로 A/B 비교가 쉽다.
- **M2**: "Joyful spring town festival tune" — 봄 도시 축제 톤. M1이 너무 빠르면 차분한 대안.
- 검증: 두 곡 모두 다운로드 `sha256` 일치 + `ffprobe`(MP3 44.1k stereo) + `ffmpeg -f null -` 디코드 OK. **청취 테스트는 하지 않았다**(이 환경에 오디오 출력 없음) — 성격은 이름·설명·BPM 근거이며, 반영 전 실기기 1회 청취 권장. 적용 시 `STORE_LISTING`·QA의 BGM 권리에 "OpenVFX Assets(CC0 1.0 Universal)" 한 줄 추가.

---

## 2. M6.7 적용 메모 (이번 범위 밖 — 다음 단계용)

1. **베이크 방식은 M6.5/캐릭터 보고서와 동일**: 앱 WebView가 WebGL을 차단하므로 런타임 GLB 로딩이 아니라 `bake_m3.py`류 하네스에서 GLB를 8방향(az45° 등각, el42°)으로 렌더해 기존 아틀라스에 프레임 추가. 15종은 텍스처 0(버텍스 컬러)이라 GLTFLoader만 있으면 되고, `casual-models` 4종(robot·brass-lantern-post·green-frame-park-bench·clock-tower)은 `EXT_texture_webp` 사용 — 캐릭터 보고서의 `red-panda-explorer` 때와 같은 `GLTFLoader` 벤치가 그대로 필요하다.
2. **용량 예상**: 1순위 18종 원본 GLB 합계 **1.32 MiB**(그중 `casual-models/robot` 580KB·`brass-lantern-post` 173KB·`tree-cherry-blossom` 52KB). 아틀라스 프레임은 8방향×1프레임 소품 1종당 대략 8~15KB(WebP) → 18종 **약 150~300KB** 추가 예상.
3. **구역별 배치 우선순위 제안**:
   - 🤖 로봇공장: `workshop` 또는 `city-industrial-warehouse`(외관) + `factory-articulated-robot-arm`×2 + `factory-conveyor-straight` 라인 + `robot`(마스코트) + `robot-domestic-butler-bot`·`robot-factory-welding-arm`.
   - 💻 소프트회사: `city-glass-skyscraper-tower`(외관) + `furn-monitor-pc-setup`×4 + `furn-office-desk`/`furn-ergonomic-chair` + `station-server-rack`×3.
   - 🚢 무역회사: `harbor-timber-wharf-pier` + `veh-container-river-barge` + `harbor-cargo-crane`/`harbor-gantry-crane` + `factory-cargo-shipping-container`(색 변형 3~4종).
   - 🎮 게임회사: `coinop-neon-arcade-marquee-arch`(입구) + `coinop-classic-upright-cabinet`×3 + `coinop-glowing-trophy-case`(트로피 포함) + `coinop-neon-wall-scoreboard`.
   - 🏦 은행: `city-downtown-bank-hall`(외관) + `dustspur-bank-iron-safe-vault`×2 + `loot-gold-bullion-stack`×3 + `pick-coin-stack-gold`.
   - 도심: `road-asphalt-*` 모듈 + `brass-lantern-post`/`street-lamp` + `tree-cherry-blossom`×4 + `green-frame-park-bench` + `city-traffic-signal-gantry` + `city-park-fountain-plaza` + `clock-tower`(1곳).
4. **중복 방지**: `wave15-3d-sports-arena/arena-trophy-pedestal`은 M6.5 보고서에서 이미 선별된 에셋이므로 게임회사 트로피로 재사용(재다운로드 불필요). M6.5의 가구·카페·댄스홀 소품은 이번 시티 선별에서 제외했다.
5. **변형 권장**: 색조 변경(머티리얼 색상 교체)이 가장 값싼 변형 — `factory-cargo-shipping-container`(빨강→파랑/초록/노랑), `city-glass-skyscraper-tower`(유리색), `casual-models/robot`(파스텔 색조), `station-server-rack`(LED색). 지오메트리 수정은 필요 없다.

---

## 3. 냉정한 결론 — `가져다 쓰기/변형` vs `직접 제작`

| 구역 | OpenAssets로 충분한가 | 부족한 점(직접 제작이 유리한 부분) |
|---|---|---|
| 🤖 로봇공장 | **충분** — 파스텔 미니로봇·로봇팔·버틀러봇·컨베이어·상자·작업장 건물까지 있음 | 없음(대형 용광로·자동차 공장 라인 같은 대형 설비는 없으나 소품 조합으로 해결) |
| 💻 소프트회사 | 내부 소품은 **충분**, 외관은 1종 | 전용 소프트회사 사옥 다양성 부족 → 타워 색 변형 또는 1종 직접 제작 |
| 🚢 무역회사 | **충분**(바지선·컨테이너·크레인·부두) | 수천 TEU급 대형 컨테이너선·현대식 갠트리 크레인은 없음 → 바지선 대체 |
| 🎮 게임회사 | **매우 충분**(아케이드 전용 팩 2개, 80종) | 없음 |
| 🏦 은행 | **충분**(클래식 은행 건물·금고·금괴·금화) | 원형 대형 금고문·금고실 내부 설비는 얇음 → 필요 시 직접 제작 |
| 🏙 도심 공통 | **충분**(도로 모듈·가로등·벤치·나무·신호등·분수·시계탑) | 파스텔 가로등·벤치는 tri가 커서(3,000~4,000) 다수 배치 시 저폴리 `street-lamp`와 혼용 |

**한 줄 결론**: 시티 5구역은 캐릭터 때와 달리 **"가져다 변형해 쓰기"가 압도적으로 유리**하다. 1순위 18종 합계가 1.32 MiB·2만 트라이앵글에 불과하고, 특히 `casual-models/robot`·`workshop`·`brass-lantern-post`·`green-frame-park-bench`·`clock-tower`(painted/cartoon)는 호텔의 파스텔 톤과 이질감이 거의 없어 **직접 모델링할 이유가 없다**. 도심 규모를 키울 때만 외관 건물 색 변형·소량 추가 제작을 권한다.

---

## 4. 검증 원문·재현 수단

- 라이브 인덱스: `https://openvfx.ai/assets/index.json` → HTTP 200, 4,707,350 B, `revision 75d99774c515`, `count 207,879`, `cards 153,707`, `collections 3,246`. `type=model` **177개 팩 매니페스트 전부 HTTP 200**(0 실패) → **5,911개 GLB 항목 전수 스캔**.
- 후보 44종: 전부 HTTP 200 다운로드, 다운로드 바이트 = 매니페스트 `bytes`, `sha256` = 매니페스트 `sha256` **전부 일치**, GLB 매직/버전 2/JSON 청크 파싱 OK. 애니메이션 0(정적), `EXT_texture_webp`는 `casual-models` 7종(robot·workshop·gold-star-coin·brass-balance-scale·green-frame-park-bench·clock-tower·brass-lantern-post)만 사용, Draco 압축 없음.
- 라이선스: 사용한 모든 팩 `licenseIds: ["cc0-1.0"]`, 에셋별 `licenseId: "cc0-1.0"` / `licenseName: "CC0 1.0 Universal"` / `license: "https://creativecommons.org/publicdomain/zero/1.0/"` 확인. CC0는 상업 이용·수정·재배포 허용, 출처 표기 의무 없음(Ant Games의 게임·로고·상표는 범위 밖).
- 미리보기: 후보 중 41종의 preview webp(480×360 ~ 640×480급) 다운로드 후 **육안 확인**. preview가 매니페스트에 없는 3종: `glb3d-h8-arc-esports-streamer-arena-desk`, `noir41-combination-floor-safe`, `common-3d-architecture-props/street-lamp`(전부 GLB 검증은 완료 — 대안 표시).
- BGM: `hc-bgm-pastel-sprint-loop` 1,512,422 B · `sha256 3e6d876ab39a7cce0253df9afed5c0df98966b09398383ee1b15b1516022bf70` · ffprobe mp3/44100 Hz/2ch/192kbps/62.69s · 디코드 종료코드 0. 대안 `spring-blossom-festival` 1,498,002 B · `sha256 cd4dc0cee5814e3ef5e33c8f48fe416b4126843ba97a2056238d175204b88256` · 62.09s · 디코드 OK.
- 다운로드한 GLB·MP3 원본은 작업용 임시 폴더에서만 쓰고 프로젝트에는 넣지 않았다(필요 시 `openassets_city_candidates.json`의 `url`로 다시 받으면 된다).

## 5. 산출물

- `hotel-architect-project/data/openassets_city_picks.md` — 본 보고서
- `hotel-architect-project/assets/openassets_city_candidates/`
  - `00_city_primary_picks_contact_sheet.webp` (138,950 B — 1순위 18종 합성 시트)
  - `01_로봇공장_robot_preview.webp` (12,608 B)
  - `02_무역회사_container-river-barge_preview.webp` (16,284 B)
  - `03_게임회사_arcade-upright-cabinet_preview.webp` (13,864 B)
  - `04_은행_downtown-bank-hall_preview.webp` (13,116 B)
  - `openassets_city_candidates.json` (50,958 B — 후보 44종 + BGM 2곡 메타데이터)

## 6. 한계·주의

- **Three.js 렌더·아틀라스 베이크는 하지 않았다**(원칙: 미니앱·소스 미수정). 판단은 GLB 구조 파싱 + 매니페스트 프리뷰 육안 확인까지다.
- **청취 테스트 없음**(오디오 출력 없음). BGM 성격은 이름·설명·BPM 근거다.
- 라이브 카탈로그는 수시로 바뀐다(이번 조사에서 revision이 `aaf0bac02523`→`75d99774c515`). 반영 직전 다시 다운로드할 때는 URL 200 + sha256을 먼저 재확인할 것.
- 대안 표 중 "매니페스트 확인"으로 표기한 4종(`harbor-cargo-pallet-stack`, `sport-trophy-championship`, `karnakrel-treasury-gold-ingot-stack`, `arcade-pinball-machine`)은 라이브 매니페스트에 존재·CC0·수치는 확인했지만 개별 GLB 다운로드 검증은 하지 않았다(1순위 18종과 대안 대부분은 검증 완료).
