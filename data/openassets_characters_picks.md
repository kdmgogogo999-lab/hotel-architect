# OpenAssets (CC0 1.0) 캐릭터 에셋 선별 보고서 — 「나홀로 호텔 키우기」

- 작성: 2026-12-30 KST
- 조사 대상: OpenAssets 라이브 카탈로그 `https://openvfx.ai/assets/index.json` (**revision `aaf0bac02523`**, `count 188,874` · `cards 139,067` · `collections 2,366` — 2026-12-29 M6.5 보고서 때의 `8da2130303f0`에서 갱신됨)
- 이번 작업 범위: **탐색 · 검증(HTTP 200 + 라이브 매니페스트 sha256/bytes 대조 + GLB/PNG 파싱) · 프리뷰 저장 · 보고서 작성만**. 미니앱 소스·빌드·기존 에셋 파일은 한 글자도 수정하지 않았다(새 폴더 `assets/openassets_char_candidates/`와 이 보고서만 추가).
- 지시 기준(M6.5 `openassets_m65_picks.md` 계승 + 동명님 추가 조건 `#15134`):
  1. 라이브 인덱스·라이브 매니페스트에 존재하는 **HTTP 200 OK** 파일 + **`licenseId: "cc0-1.0"` / `CC0 1.0 Universal`** 만 채택 (404 팩 제외)
  2. 화풍: 파스텔 · 동물의 숲 톤 · 아기 구름양 `몽실` · 토끼 서빙 `콩이`와 어울리는 **둥글고 귀여운 3D 치비/동물/캐주얼** — 픽셀아트·리얼리스틱·호러/전투풍 제외
  3. **(최우선 가산점) 스켈레탈 리깅(본) + 걷기/대기/인사/춤/작업 애니메이션 클립이 실제로 들어 있는지** — 정적 GLB는 "자연스러운 움직임 구현 난이도(리깅 추가 필요)"를 냉정하게 감점

---

## 0. 한눈에 보는 결과

| # | 후보 (에셋 ID) | 형식 | 리깅·애니메이션 | 크기(원본) | 아틀라스 베이크 | 추천 순위 |
|---:|---|---|---|---:|---|---|
| 1 | `casual-models/red-panda-explorer` | **3D GLB** | **리깅 O(6본) · 8클립(idle/talk/cheer/point/think/wave/fly/yawn) · 스킨드** | 1,883,416 B | **가능(조건부)** — GLTFLoader 추가 + 걷기 합성 필요 | **1순위** |
| 2 | `casual-models/cartoon-brown-rabbit` | 3D GLB | 없음(정적 1메시, 0클립) | 486,840 B | 정적 1포즈만 가능 | 2순위(정적) |
| 3 | `casual-models/cat` | 3D GLB | 없음(정적) | 526,604 B | 정적 1포즈만 가능 | 2순위(정적) |
| 4 | `casual-models/fox` | 3D GLB | 없음(정적) | 526,020 B | 정적 1포즈만 가능 | 2순위(정적) |
| 5 | `casual-models/penguin` | 3D GLB | 없음(정적) | 538,436 B | 정적 1포즈만 가능 | 2순위(정적) |
| 6 | `casual-models/polarbear` | 3D GLB | 없음(정적) | 669,980 B | 정적 1포즈만 가능 | 2순위(정적) |
| 7 | `wave32-2d-chibi-cozy-farmer-cycles/chibi-bakery-chef` | 2D PNG 16프레임 | **프레임 애니 O** (idle4·walk4·act4·hop2·surprised1·celebrate1) — **단일 시점(3/4 우측)** | 779,276 B(16장) | 불가(2D·1방향) → UI/카드용 | 3순위(2D) |
| 8 | `wave20-2d-8dir-villager-guard-cycles/tavern-keeper` | 2D PNG 16프레임 | **프레임 애니 O — 8방향 × 걷기 2스텝(A/B) 전 방향** | 595,748 B(16장) | 3D 베이크 아님, **8방향 2D 아틀라스로 직접 패킹 가능** | 3순위(2D) |
| 9 | `h5-2d-cozy-critters-16frame-cycles/lop-eared-bunny-hop-nibble-and-ear-twitch` | 2D PNG 16프레임 | **프레임 애니 O**(앉기·홉·서기·냠냠·그루밍·loaf) — 단일 시점 | 967,723 B(16장) | 불가(2D·1방향) → 스티커/UI | 3순위(2D) |
| 10 | `wave28-2d-cute-spirit-familiars/cloud-lamb` | 2D PNG 16프레임 | **프레임 애니 O**(float2·flap2·spin2·nuzzle·alert·charge·zap·buff·fetch·celebrate·sleep·startle·wink) — 단일 시점 | 706,454 B(16장) | 불가(2D·1방향) → `몽실` 테마 일러스트 | 3순위(2D) |

> **핵심 발견(냉정한 사실)**: 라이브 카탈로그의 GLB 모델 팩 **135개 전체**를 매니페스트 단위로 전수 스캔(`animations > 0` 또는 `skinned = true`)한 결과, **리깅·애니메이션이 있는 3D 캐릭터는 `casual-models/red-panda-explorer` 단 1종**이다. 3D 캐릭터 전용 팩 4개(`wave9-3d-animals-mounts` 20종 · `wave9-3d-heroes-creatures` 22종 · `wave10-3d-monsters-robots` 26종 · `wave16-3d-mechs-robots` 24종 = 92종)과 `casual-models`의 동물·캐릭터(GLBs)는 **전부 `animations: 0`, `skinned: false`** 의 정적 1포즈 모델이다.

저장 위치: `hotel-architect-project/assets/openassets_char_candidates/` (프리뷰 이미지 14장 + 기계 판독용 `openassets_char_candidates.json` 72,660 B, 합계 1,607,840 B)

---

## 1. 조사·검증 방법

1. **라이브 인덱스 기준**: `https://openvfx.ai/assets/index.json`을 다시 내려받아 `revision aaf0bac02523` / `count 188,874` / `collections 2,366`을 확인했다. 모든 후보는 **라이브 팩 매니페스트(`https://openvfx.ai/assets/<pack>/index.json`, HTTP 200)** 에서 항목을 뽑았고, 파일 URL도 전부 **HTTP 200**으로 내려받았다.
2. **전수 스캔**: `category=models`인 GLB 팩 135개의 라이브 매니페스트를 전부 받아 `animations`·`skinned`·`skins`를 검사했다. `animations>0 || skinned` 항목은 **1건**(`casual-models/red-panda-explorer`, 8클립·스킨드)뿐이었다.
3. **파일 검증**: 내려받은 원본 파일은 전부 라이브 매니페스트의 `bytes`·`sha256`과 바이트 단위로 대조했다(3D 6종 GLB + 2D 4세트×16프레임 = PNG 64장, **전부 일치**).
4. **GLB 구조 파싱**: GLB 2.0 헤더·JSON 청크를 직접 파싱해 노드/스킨(관절 수)/애니메이션 이름·길이·채널 수/메시 트라이앵글/머티리얼/텍스처/확장(`EXT_texture_webp`)을 확인했다. 삼각형 수는 `indices` accessor 카운트로 계산했다.
5. **2D 프레임 검증**: 각 후보 그룹 16프레임을 전부 내려받아 PNG IHDR(해상도·RGBA)과 sha256을 확인하고, **16프레임 전체를 한눈에 볼 수 있는 스트립/그리드 이미지**를 만들어 육안 확인했다(파일명에 `_strip`/`_grid` 표기 — 이 합성 이미지는 우리가 만든 것이고, 원본 개별 프레임은 manifest sha256 검증을 통과한 파일에서 나왔다).
6. **라이선스 확인**: 후보 전부 팩 `licenseIds: ["cc0-1.0"]`, 에셋별 `licenseId: "cc0-1.0"`, `licenseName: "CC0 1.0 Universal"`, `license: "https://creativecommons.org/publicdomain/zero/1.0/"` — 대조 완료. CC0는 상업 이용·수정·재배포 허용, 출처 표기 의무 없음(Ant Games의 게임·로고·상표는 범위 밖).
7. **3D 프리뷰**: 후보별 `preview` webp(640×480 또는 480×360)를 내려받아 `01_`~`06_` 파일로 저장하고 육안 확인했다.

---

## 2. 추천 후보 10종 상세

### ① 3D 리깅 + 애니메이션 캐릭터 (1종) — 유일무이, 1순위

#### 1. `casual-models/red-panda-explorer` — "Red panda explorer" (빨간 판다 탐험가)

| 항목 | 값 |
|---|---|
| 팩 | Casual 3D models (`casual-models`, 111 GLB) · 페이지 `https://openvfx.ai/assets/casual-3d-models/#red-panda-explorer` |
| 파일 | `https://openvfx.ai/assets/files/casual-models/red-panda-explorer.glb` · **1,883,416 B** · HTTP 200 |
| SHA-256 | `363560e91b2f48eb0fea609d3d4096e16998cf81eb08e8bc2a6178d6aa695a88` (매니페스트 일치) |
| 라이선스 | `cc0-1.0` · CC0 1.0 Universal |
| 형식 | glTF 2.0 binary **GLB** · 40,000 트라이앵글 · 1 메시/1 머티리얼 · 텍스처 2(webp: `paint_Albedo`, `Metallic-Roughness`) · `EXT_texture_webp`(Draco 아님) |
| **리깅** | **스킨 1개 `TiboRig` · 관절 6개** — `root → spine → (arm_L, arm_R, head, tail)` |
| **애니메이션 8클립** | `idle` 2.42s · `talk` 1.21s · `cheer` 1.42s · `point` 1.62s · `think` 2.04s · `wave` 1.62s · `fly` 2.04s · `yawn` 2.42s (클립마다 18채널 = 6관절 × T/R/S) |
| 프리뷰 | `01_3d-rigged-animated_red-panda-explorer_preview.webp` (640×480, 18,486 B) |
| 어울리는 역할 | **동물 손님(레드판다)** · 이벤트/튜토리얼 안내역 · 감정 반응(wave·cheer·talk·point·think·yawn)이 많은 리뷰/감정 연출 담당 |

- **장점**: 카탈로그 전체에서 **리깅+애니메이션을 갖춘 유일한 3D 캐릭터**. 통통한 치비 비율에 고글·청록 스카프, painted(손맛 나는 파스텔) 텍스처로 우리 톤(동물의 숲·몽실·콩이)과 가장 가깝다. 클립 8종이 모두 1.2~2.4초로 짧고 표정·손동작 위주라 "가만히 서 있지 않는" 연출(idle → wave/cheer/talk/yawn/think/point)에 바로 쓸 수 있다.
- **아쉬운 점(냉정하게)**:
  - **다리 본이 없다.** 관절은 root/spine/head/arm_L/arm_R/tail 6개뿐이고 하체·다리는 root에 붙은 스킨 메시다. 따라서 **걷기 클립이 없고, 다리를 교차하는 보행은 원리적으로 불가**하다. `fly`가 있지만 걷기·춤이 아니다.
  - 40,000 트라이앵글(정적 동물 15,000의 2.7배) · GLB 1.88MB(텍스처 2장 포함). **베이크 타임에만 쓰는 비용**이라 배포 용량과는 무관하지만, SwiftShader 베이크 속도는 실측이 필요하다.
  - 「탐험가」 고글·스카프 의상이 고정(색 바꿈으로 변형 정도만 가능).
  - 색 변형(오렌지→분홍/크림 등)으로 같은 리그 클립을 여러 손님에게 돌려쓰는 게 현실적이다.
- **우리 아틀라스 베이크 가능 여부**: **가능(조건부)** — Three.js r160 `AnimationMixer`로 클립을 시간 샘플링→8방향(az45° 등각, el42°, S=96) 렌더. 단 **현 bake 하네스(`backup/m2_2_index.html` 인라인 three.min.js r160)에는 GLTFLoader가 없어** `GLTFLoader` 벤더 추가(또는 최소 GLB 로더)가 선행돼야 하고, `EXT_texture_webp`는 r160 GLTFLoader가 지원한다. 걷기 프레임은 클립이 없으므로 베이크 시 root 바운스 + arm_L/arm_R 스윙 + tail 흔들기를 절차적으로 합성(waddle)해야 한다. 사이즈 보정(콩이 기준 96px/tile에서 몸통 약 69×103px)도 필요.

---

### ② 3D 정적 painted 동물 5종 — 화풍 최고, 움직임 0

공통: 팩 `casual-models` · **glTF 2.0 GLB** · **15,000 트라이앵글** · 1 메시/1 머티리얼 · 텍스처 2 webp(`EXT_texture_webp`) · **`animations: 0`, `skinned: false`, 노드 1개(정적 1포즈)** · 라이선스 `cc0-1.0` · 전부 HTTP 200 + sha256 일치 · 480×360 또는 640×480 프리뷰 webp.

| # | 에셋 ID | 이름 | 크기(B) | SHA-256 | 어울리는 역할 | 저장 프리뷰 |
|---:|---|---|---:|---|---|---|
| 2 | `casual-models/cartoon-brown-rabbit` | Cartoon brown rabbit | 486,840 | `3ffb31d3dc6c934efdba22587e8438eda0865023b9d378d6ce47fab127f1d90b` | **콩이(서빙 토끼) 교체/대체** · 토끼 손님 | `02_3d-static_cartoon-brown-rabbit_preview.webp` |
| 3 | `casual-models/cat` | Cat (주황 태비) | 526,604 | `d0a6b23adcc6e4de7c8d4e178b6d34cce6524a59c48f6a87a0a3720c9a7ee6a9` | 고양이 손님 | `03_3d-static_cat_preview.webp` |
| 4 | `casual-models/fox` | Fox | 526,020 | `c0c9afcb8cd6cee89acfcd53562472cea5851ace69f0553542cc7962de43174b` | 여우 손님 | `04_3d-static_fox_preview.webp` |
| 5 | `casual-models/penguin` | Penguin | 538,436 | `16d8067a0c27fbf1d6eff51b5400e105ed7f8f7e46f49af4cd1e6161971c80dc` | 펭귄 손님 | `05_3d-static_penguin_preview.webp` |
| 6 | `casual-models/polarbear` | Polar bear | 669,980 | `bd18d266cf4dc87a59ae907eeb3af876b575f29c5f2f59cdb54de17b4e1bc57b` | 큰 곰 손님 · 겨울/북극 이벤트 | `06_3d-static_polarbear_preview.webp` |

- **장점**: 진짜 「동물의 숲」급 퀄리티 — 큰 눈, 둥근 비율, 부드러운 painted 텍스처(크림·오렌지·화이트 파스텔). 현재 절차적 저폴리 손님(단색 구+박스)보다 질감·귀여움이 확실히 위다. `cartoon-brown-rabbit`은 **콩이와 같은 토끼**라 인연이 있다. 같은 `casual-models` 팩에 동물·캐릭터가 더 있다(`deer`, `fennec`, `squirrel`, `dog`, `octopus`, `seal`, `frog`, `cartoon-brown-monkey`, `cartoon-green-lizard`, `toucan`, `zebra`, `elephant`, `lion`, `eagle` 등) — 필요하면 같은 결로 더 뽑을 수 있다.
- **아쉬운 점(냉정하게 — 감점 핵심)**:
  - **리깅(본)·애니메이션 0.** 노드 1개, 스킨 0, 클립 0. **"자연스럽게 움직이게" 하려면 스켈레톤 리깅을 새로 붙여야 한다** — 사족보행 동물 리깅은 자동 리깅으로도 까다롭고, 귀·꼬리·다리 4개의 보행 IK까지 손봐야 한다.
  - 리깅 없이 베이크하면 8방향 × root 상하 바운스/기울임 정도의 "통통 튀는" 프레임만 가능 → **현재보다 움직임이 정체**된다. 걷기 4포즈를 넣으려면 정점 변형(절차 웨이트)이라도 직접 만들어야 한다.
  - 15,000 트라이앵글(정적 1포즈치고 무거움).
- **아틀라스 베이크 가능 여부**: **정적 1포즈(방향별) 베이크는 매우 쉬움(GLTFLoader만 있으면 됨)**. **자연스러운 걷기·동작은 리깅 추가 전제 없이는 불가**.

---

### ③ 2D 프레임 애니메이션 4종 — 애니는 진짜, 그러나 단일 시점 일러스트

> 아래 4종은 3D 베이크 소스가 아니라 **이미 프레임 애니메이션을 가진 2D PNG 세트**다. 전부 `cc0-1.0`, 256×256 내외 RGBA, HTTP 200 + 전 프레임 sha256/bytes 일치.

#### 7. `wave32-2d-chibi-cozy-farmer-cycles/chibi-bakery-chef` — 치비 베이커리 셰프 (16프레임)

| 항목 | 값 |
|---|---|
| 팩 | `wave32-2d-chibi-cozy-farmer-cycles` — "16-frame chibi gardener, angler, chef, potter & beekeeper cycles" (144 PNG = **9직업 × 16프레임**: strawhat-gardener, pond-angler, **bakery-chef**, clay-potter, honey-beekeeper, forest-forager, **cafe-barista**, lumber-carpenter, flower-florist) |
| 프레임 | 16장 · 256~265px RGBA · 합계 **779,276 B**(평균 48.7KB) · 페이지 `https://openvfx.ai/assets/16-frame-chibi-gardener-angler-chef-potter/#w32-ccf-s03-chibi-bakery-chef-f01-idle-1` |
| **애니메이션** | `idle-1~4`, `walk-1~4`, `act-prep/use-1/use-2/done`, `hop-up/hop-land`, `surprised`, `celebrate` — **16프레임 = 1캐릭터의 동작 모음** |
| 시점 | **단일 시점(3/4 우측)** — 좌우 반전만 가능, 8방향 회전 불가 |
| 저장 파일 | `07_2d-animated_chibi-bakery-chef_f01-idle.png`(45,403 B, 원본 검증 프레임) · `07_2d-animated_chibi-bakery-chef_16frame-strip.png`(16프레임 스트립, 345,812 B) |
| 어울리는 역할 | **식당·카페 스태프(셰프/바리스타)** · 직원 도감·미션 카드 초상화 |

- **장점**: 진짜 애니메이션 — 걷기 4프레임(발·팔 교차), 작업 4프레임(반죽 → 완성 반짝), 점프 2, 놀람, 축하. 치비 비율·둥근 얼굴·파스텔(크림·분홍·연노랑)로 「동물의 숲」 톤의 일러스트 버전. 같은 팩에 `cafe-barista`(라떼 든 바리스타), `flower-florist`(튤립 다발), `strawhat-gardener` 등 호텔 직군과 맞는 직업이 여럿.
- **아쉬운 점**: **단일 시점**이라 우리 8방향 아틀라스 규칙에 못 들어간다. **애니 일러스트 화풍(라인+부드러운 셰이딩)**이라 3D 베이크 아틀라스(플랫 폴리)와 섞으면 이질감이 난다. 256px.
- **아틀라스 베이크**: **불가(2D·1방향)** → UI 카드·초상화·스티커·튜토리얼 삽화 레이어로만 추천.

#### 8. `wave20-2d-8dir-villager-guard-cycles/tavern-keeper` — 8방향 걷기 바텐더 (16프레임)

| 항목 | 값 |
|---|---|
| 팩 | `wave20-2d-8dir-villager-guard-cycles` — "8-directional town guard, merchant, smith & bard 4×4 sheets" (144 PNG = 8그룹: blacksmith, court-bard, herbalist, noble-envoy, sage-scholar, **tavern-keeper**, town-watchman(32프레임), traveling-merchant) |
| 프레임 | 16장 · 256×256 RGBA · 합계 **595,748 B** · 페이지 `https://openvfx.ai/assets/8-directional-town-guard-merchant-smith-and-bard/#w20-8vg-tavern-keeper-walk-e-step-a` |
| **애니메이션** | **8방향(N, NE, E, SE, S, SW, W, NW) × 걷기 2스텝(A/B)** — 맥주잔 쟁반을 든 채의 보행 |
| 시점 | **8방향** (우리 아틀라스 방향 체계와 동일) |
| 저장 파일 | `08_2d-8dir-walk_tavern-keeper_east-step-a.png`(37,793 B, 원본 검증 프레임) · `08_2d-8dir-walk_tavern-keeper_8dir-x2step-grid.png`(8방향×2스텝 그리드, 285,089 B) |
| 어울리는 역할 | **3F 몽글 바 — 바텐더(쟁반 서빙)** |

- **장점**: 카탈로그에서 **우리 8방향 그리드에 그대로 들어가는 유일한 걷기 세트**(3D 베이크 없이 2D 아틀라스로 직접 패킹 가능). 맥주잔 쟁반·앞치마 콘셉트가 호텔 바 직원과 정확히 맞는다.
- **아쉬운 점(냉정하게)**: **중세 성인 남성 반사실적 회화풍** — 파스텔 치비인 우리 게임(콩이·몽실·현재 직원)과 화풍이 확 다르다. 방향별 **2프레임뿐**이라 보폭이 작고, **idle 프레임이 없다**(정지 시 step A 고정). 256px.
- **아틀라스 베이크**: 3D 베이크 불가. **2D 8방향 아틀라스 직접 패킹은 가능**(현재 걷기 2~4포즈 예산과도 맞음) — 단 화풍 교체를 감수할 때만.

#### 9. `h5-2d-cozy-critters-16frame-cycles/lop-eared-bunny-hop-nibble-and-ear-twitch` — 수채화 롭이어 토끼 (16프레임)

| 항목 | 값 |
|---|---|
| 팩 | `h5-2d-cozy-critters-16frame-cycles` — "Cozy Companion Pets & Woodland Critter Cycles" (144 PNG = 9그룹: ginger-tabby-cat, pembroke-corgi-pup, woodland-red-fox, **lop-eared-bunny**, red-panda, river-otter, fluffy-barn-owl, baby-ember-dragonet, woodland-hedgehog) |
| 프레임 | 16장 · 256×256 RGBA · 합계 **967,723 B** · 페이지 `https://openvfx.ai/assets/cozy-companion-pets-and-woodland-critter/#h5-ccy-s04-lop-eared-bunny-16frame-anim-c01` |
| **애니메이션** | 16프레임 연속 사이클 — 앉기 → 홉(도약·착지) → 뒷다리로 서기 → 냠냠 → 그루밍 → bunny-loaf → 귀 씰룩 |
| 시점 | 단일 시점(우측 3/4) |
| 저장 파일 | `09_2d-animated_lop-eared-bunny_f01.png`(61,388 B) · `09_2d-animated_lop-eared-bunny_16frame-strip.png`(330,755 B) |
| 어울리는 역할 | **콩이/토끼 손님 스티커·이모트** · 리뷰 카드 일러스트 |

- **장점**: 수채화 스토리북 톤(크림·화이트·소프트 브라운)으로 우리 파스텔 톤과 잘 맞는다. 16프레임이 실제 동물 행동(홉·냠냠·그루밍)이라 귀여움이 최상.
- **아쉬운 점**: 단일 시점·2D 일러스트 → 8방향 아틀라스 불가. 다른 8종(코기·고양이·레드판다·부엉이 등)도 같은 포맷.
- **아틀라스 베이크**: **불가(2D)** → UI·스티커용.

#### 10. `wave28-2d-cute-spirit-familiars/cloud-lamb` — 구름양 (16프레임)

| 항목 | 값 |
|---|---|
| 팩 | `wave28-2d-cute-spirit-familiars` — "16-frame cute hovering familiar & pet cycles" (144 PNG = 9그룹: clockwork-finch, **cloud-lamb**, coral-sprite, crystal-owl, ember-pup, lantern-cat, mini-wyrm, moon-bunny, star-fox) |
| 프레임 | 16장 · 256×256 RGBA · 합계 **706,454 B** · 페이지 `https://openvfx.ai/assets/16-frame-cute-hovering-familiar-and-pet-cycles/#w28-csf-cloud-lamb-f01-float-1` |
| **애니메이션** | `float-1/2`, `flap-1/2`, `spin-1/2`, `nuzzle`, `alert`, `charge`, `zap`, `buff`, `fetch`, `celebrate`, `sleep-1`, `startle`, `wink` — 16프레임 |
| 시점 | 단일 시점(정면-우측) |
| 저장 파일 | `10_2d-animated_cloud-lamb_f01-float1.png`(42,319 B) · `10_2d-animated_cloud-lamb_16frame-strip.png`(305,737 B) |
| 어울리는 역할 | **`몽실`(아기 구름양) 테마 — 스카이라운지(구름 위)·이벤트 삽화·스티커** |

- **장점**: 캐릭터 콘셉트가 우리 `몽실`(아기 구름양)과 거의 1:1 — 구름 몸통·양뿔·후광·날개. 16프레임 전부 다른 동작으로 귀여움 최상. 같은 팩의 `moon-bunny`(달토끼)도 토끼 라인에 참고 가능.
- **아쉬운 점**: 단일 시점·2D, 천사 날개·후광 등 판타지 요소가 우리 톤보다 한 겹 더하다.
- **아틀라스 베이크**: **불가(2D)** → 스카이라운지 이벤트/스티커/UI용.

---

## 3. 냉정한 결론 — `가져다 변형해 쓰기` vs `우리 3D 모델 직접 베이크`

| 판단 항목 | OpenAssets 가져다 쓰기 | 우리 3D 모델 직접 베이크 (현행 유지·확장) |
|---|---|---|
| 3D 자연스러운 움직임(리깅+클립) | **`red-panda-explorer` 1종만 O** — 나머지 3D 캐릭터 92종+는 정적 | 절차적 3D 캐릭터에 우리가 원하는 8방향 동작·보행 포즈를 못 박아 베이크 가능(현재 체계 그대로) |
| 8방향 등각 일관성 | 3D 1종은 가능, 2D 세트는 1방향(08만 8방향·2스텝) | 완전 일관(az45°/el42°, S=96, 동일 조명) |
| 화풍(동물의 숲 톤) | casual-models 동물 5종·red-panda는 최상급; 2D 일러스트는 별개 화풍 | 현재 캐릭터는 절차적 저폴리로 질감이 약함(팀이 지적한 "너무 허접" 포인트) |
| 움직임 품질 | 정적 동물은 리깅 추가 전까지 **현재보다 후퇴**; 2D 8방향은 방향당 2프레임 | 걷기 2~4포즈·동작 포즈를 프레임 예산에 맞춰 설계 가능 |
| 추가 개발 비용 | `red-panda-explorer`: GLTFLoader 벤더 추가+클립 샘플링만 하면 됨(완료까지 짧음) | 베이크 스크립트 확장(리깅·클립 합성), 캐릭터별 제작 공수 큼 |

**권고(우선순위 순)**

1. **`casual-models/red-panda-explorer`는 가져다 변형해 쓰기 추천 (1순위).** 카탈로그 유일의 리깅+8클립 3D 캐릭터이고 화풍도 우리와 맞다. 베이크 하네스에 GLTFLoader(r160)만 붙이면 `idle`/`wave`/`cheer`/`talk`/`point`/`think`/`yawn`을 8방향×프레임으로 바로 구울 수 있다. **걷기 클립은 없고 다리 본도 없으므로**, 걷기는 `root` 바운스 + 양팔 스윙 + `tail` 흔들기로 베이크 시 합성(waddle 4포즈)하고, `fly`는 점프/환대 모션으로만 쓰는 걸 전제해야 한다. 색조 변경(오렌지→핑크/민트/크림)으로 손님 여럿에게 돌려쓰는 것이 현실적.
2. **`casual-models` 정적 동물 5종(토끼·고양이·여우·펭귄·북극곰)은 "질감·귀여움" 업그레이드 카드로 보류.** 이대로 베이크하면 움직임이 0이라 `#15134`("자연스럽게 움직이게") 조건에 어긋난다. **`cartoon-brown-rabbit`은 콩이 교체 1순위**이지만, 리깅(스켈레톤)을 붙이는 공수를 들일지부터 정해야 한다. 리깅 없이 쓴다면 정적 초상화(도감·로비·리뷰 카드) 또는 idle 1포즈용으로만.
3. **4종 전담 직원(바텐더·헬스장·DJ·라운지 매니저) 전용 3D 리깅+애니 캐릭터는 카탈로그에 없다.** 바텐더만 08 `tavern-keeper`(2D 8방향 걷기, 중세 화풍)로 대체 가능하고, 헬스장·DJ·라운지 매니저는 **우리 3D 직접 베이크 유지**가 맞다. 단, 화풍 통일을 위해선 08도 쓰지 않는 편이 낫다.
4. **2D 프레임 애니 세트(07·09·10)는 아틀라스에 굽지 말고 UI 레이어에만.** 07 `chibi-bakery-chef`(직원 도감·미션 카드), 09 `lop-eared-bunny`(콩이 스티커), 10 `cloud-lamb`(몽실·스카이라운지 이벤트) — 단일 시점이 허용되는 화면(초상화·카드·스티커·삽화)에서만 쓴다.
5. **결론 한 줄**: 자연스러운 움직임까지 요구하면 **"OpenAssets 3D 1종(red-panda-explorer) + 우리 3D 베이크"** 조합이 정답이고, 순수하게 지금 화풍·8방향 일관성을 지키려면 **우리 3D 직강 베이크가 유리**하다. OpenAssets는 "움직이는 캐릭터"보다 "정적 캐릭터의 질감·귀여움"과 "2D 일러스트 프레임"에서 강하다.

---

## 4. 탈락·참고 후보 (냉정한 제외 사유)

| 후보 | 형식 | 왜 후보에서 뺐나 |
|---|---|---|
| `wave9-3d-animals-mounts` 20종 (ani-sheep-fluffy, ani-rabbit-cottontail, ani-cat-tabby, ani-dog-shepherd, ani-owl-horned, ani-penguin-emperor, ani-fox-red 등) | 3D GLB, 148~464 tri, 18~54KB, 정적 | 라이브 200·CC0 확인했으나 **블록형 저폴리(다리=막대, 눈=점)** 로 현재 절차적 캐릭터보다도 조악. `몽실`용 양 3D 모델이 유일하게 있는 팩이지만 품질 미달 → 제외 |
| `wave9-3d-heroes-creatures` (char-npc-villager/merchant/blacksmith, char-hero-*) | 3D GLB, 108~560 tri, 정적 | 마인크래프트풍 각진 인형. 파스텔·귀여움 0 → 제외 |
| `wave10-3d-monsters-robots` 26종 · `wave16-3d-mechs-robots` 24종 | 3D GLB, 정적 | 몬스터·로봇·메크 — 호텔 캐릭터 아님 → 제외 |
| `wave28-2d-chibi-jrpg-party-cycles` 9×16 (knight/mage/samurai 등) | 2D 16프레임, idle/walk/attack/cast/block/hurt/death | 치비 애니는 좋으나 **판타지 전투 클래스(검·창·방패)** — 호텔 직원·손님 역할 아님. 사이드뷰(전투용) → 제외 |
| `wave22-2d-tycoon-customers-staff` 144종 (Head Chef, Pastry Baker, Barista/Server, Bellhop 소품, Tourists 등) | 2D **정적 1포즈** 256×256, 36~62KB | **직업·복장이 호텔과 정확히 일치**(벨보이·쟁반 서버·바리스타·관광객). 그러나 **프레임 1장(애니 0)** → 아틀라스 불가. **UI 초상화·리뷰 카드·손님 도감용 대안**으로만 보류 |
| `wave14-2d-companions-pets` 9×16 (cozy-red-panda, corgi-adventurer 등) | 2D 16프레임, 사이드뷰 attack/recover | 전투용 사이드뷰 → 제외 |
| `wave19-2d-creatures-cozy-pets` (shiba, corgi, calico kitten, red panda 등) | 2D 포즈별 낱장(달리기 3프레임·앉기·점프·낮잠) | 완전한 사이클이 아닌 부분 포즈(대부분 1장) → 제외 |
| `wave16-2d-creatures-cozy-wildlife` (stand/hop/sleep/winter 4포즈 × 동물) | 2D 정적 포즈 낱장 | 정지 포즈 모음 → 제외 |
| `wave20-2d-8dir-villager-guard-cycles`의 다른 그룹(court-bard, traveling-merchant, noble-envoy, sage-scholar 등) | 2D 8방향 걷기 | 08 `tavern-keeper`와 같은 세트·화풍(중세 회화풍) — 바텐더 외 역할은 호텔과 거리 있음 |
| `wave32-2d-chibi-cozy-farmer-cycles`의 다른 직업(`chibi-cafe-barista`, `chibi-flower-florist`, `chibi-strawhat-gardener` 등) | 2D 16프레임 | 07 `chibi-bakery-chef`와 같은 세트·같은 한계(단일 시점) — 필요 시 같은 팩에서 추가 선택 |

---

## 5. 검증 원문·재현 수단

- 라이브 인덱스: `https://openvfx.ai/assets/index.json` → HTTP 200, 3,433,071 B, `revision aaf0bac02523`, `count 188,874`, `cards 139,067`, `collections 2,366`. `category=models` GLB 팩 135개 전수 스캔 → `animations>0 || skinned` **1건**(`casual-models/red-panda-explorer`: animations 8, skinned true).
- 3D GLB: 6종 모두 HTTP 200, 다운로드 바이트 = 매니페스트 `bytes`, `sha256sum` = 매니페스트 `sha256` 일치. `EXT_texture_webp`만 사용(Draco 압축 없음).
  - `red-panda-explorer.glb`: 1,883,416 B · glTF v2 · nodes 8 · meshes 1 · skins 1(`TiboRig`, joints 6) · animations 8(idle 2.42s / talk 1.21s / cheer 1.42s / point 1.62s / think 2.04s / wave 1.62s / fly 2.04s / yawn 2.42s) · triangles 40,000 · materials 1 · textures 2 · images 2(webp).
  - 정적 5종: 각 15,000 tri · nodes 1 · skins 0 · animations 0 · materials 1 · textures 2(webp) · `EXT_texture_webp`.
- 2D 4그룹 × 16프레임 = **PNG 64장 전부 HTTP 200 + `bytes`·`sha256` 일치**: `chibi-bakery-chef` 합 779,276 B · `tavern-keeper` 합 595,748 B · `lop-eared-bunny-...` 합 967,723 B · `cloud-lamb` 합 706,454 B. 전부 `licenseId cc0-1.0` / `CC0 1.0 Universal`.
- 프리뷰 webp 6장: HTTP 200, 480×360 ~ 640×480, 우리가 sha256 기록(아래 파일 목록).
- 전체 기계 판독 메타데이터: `assets/openassets_char_candidates/openassets_char_candidates.json` (후보별 URL·매니페스트 bytes/sha256·GLB 파싱 결과·2D 16프레임별 sha256·저장 파일명·저장 파일 sha256).

---

## 6. 산출물 파일 목록 (`hotel-architect-project/assets/openassets_char_candidates/`)

| 파일명 | 종류 | 크기(B) | SHA-256 |
|---|---|---:|---|
| `01_3d-rigged-animated_red-panda-explorer_preview.webp` | 3D 프리뷰 webp(에셋 preview) | 18,486 | `cd97b0b1fe5d227debd2b4083d4f42e6710a22af4532746dec1315001ecf552c` |
| `02_3d-static_cartoon-brown-rabbit_preview.webp` | 3D 프리뷰 webp | 14,262 | `b1758166db8c508396d8e1b16e642622bf65ecb64e3573ae7d2175872c1ce30c` |
| `03_3d-static_cat_preview.webp` | 3D 프리뷰 webp | 12,792 | `3e8bc917c98319a363e4df33b32c84cae89735d1d48c1ac0c2a15af6aad20872` |
| `04_3d-static_fox_preview.webp` | 3D 프리뷰 webp | 13,784 | `22de4e80bf9d3d14fb604d9e68eb6687ff8eef8da6845b940803521350d0dc8d` |
| `05_3d-static_penguin_preview.webp` | 3D 프리뷰 webp | 9,906 | `0dc92147a434ae2b97e2a85d80b62f74894c413bee76b9cd2da5837c53790069` |
| `06_3d-static_polarbear_preview.webp` | 3D 프리뷰 webp | 11,654 | `2e2bda284f689377eb22890931b1c974350f7aeaa8c375f3305ed9411c5df4a2` |
| `07_2d-animated_chibi-bakery-chef_f01-idle.png` | 2D 원본 프레임(manifest sha 검증, 263×263) | 45,403 | `e43d23c14e27ae978eda79c2b47f021ee9cf8eb9a58439fc977009c9ad5fc5a2` |
| `07_2d-animated_chibi-bakery-chef_16frame-strip.png` | 16프레임 스트립(합성, 8×2) | 345,812 | `00fd2a7dfd6a8d54e349d713c753a3872e841f0eb3ee96295149e5da41990b5f` |
| `08_2d-8dir-walk_tavern-keeper_east-step-a.png` | 2D 원본 프레임(검증, 256×256) | 37,793 | `5ec8fdf91582709afebf65842e6b5f840feed6a1f19e50c2855545924c5156d0` |
| `08_2d-8dir-walk_tavern-keeper_8dir-x2step-grid.png` | 8방향×2스텝 그리드(합성, 8×2) | 285,089 | `0b3c3a4c25689aa19e8f5213ac47dca2a3023d9fc56d8d7ebf9db0c59527bc80` |
| `09_2d-animated_lop-eared-bunny_f01.png` | 2D 원본 프레임(검증, 256×256) | 61,388 | `314b5f7f0b7cddcb862658e49b08b4a108db9b35f2ddca692ea26d2d6ed65764` |
| `09_2d-animated_lop-eared-bunny_16frame-strip.png` | 16프레임 스트립(합성, 8×2) | 330,755 | `826ed67da4728899d5edf25523ad0d8b6332e1efcd1603b7d5a3faf649d342f7` |
| `10_2d-animated_cloud-lamb_f01-float1.png` | 2D 원본 프레임(검증, 256×256) | 42,319 | `1bb6e0e4c2b32f392461fbe73ec6e28e043e8681e713931f01fbc5605c3f8bdd` |
| `10_2d-animated_cloud-lamb_16frame-strip.png` | 16프레임 스트립(합성, 8×2) | 305,737 | `fb1925e4df15f66434b799be242623335b12f2424c6e0c4803c84a8fa04e5664` |
| `openassets_char_candidates.json` | 메타데이터(후보 10종 전수) | 72,660 | — |

(합계 1,607,840 B)

---

## 7. 한계·주의

- 3D는 **GLB 구조 파싱 + 프리뷰 webp 육안 확인**까지이며, Three.js에서 실제 렌더/아틀라스 베이크는 하지 않았다(원칙: 미니앱·소스 미수정). `red-panda-explorer`의 8클립이 실제로 어떻게 움직이는지(예: `fly`가 어떤 자세인지)는 프리뷰 1장으로는 확인할 수 없으므로, 채택 시 베이크 하네스에서 클립별 프레임을 먼저 뽑아 육안 확인할 것.
- 현 bake 하네스(`backup/m2_2_index.html` 인라인 three.min.js r160)에는 **GLTFLoader가 없다**. GLB를 베이크하려면 `GLTFLoader`(+ 필요 시 `BufferGeometryUtils`)를 하네스에 벗어 두거나, 최소 GLB 파서를 직접 넣어야 한다. `EXT_texture_webp`는 r160 GLTFLoader가 지원.
- `red-panda-explorer`는 40,000 트라이앵글·1.88MB이라 SwiftShader(Playwright Chromium) 베이크 소요 시간은 미측정이다(8방향 × 클립 프레임 수만큼 렌더 → 프레임 수를 줄여 먼저 시험할 것).
- 2D 스트립/그리드 이미지는 우리가 합성한 것이고, 개별 원본 프레임의 sha256·bytes는 전부 라이브 매니페스트와 일치했다(원본 PNG 64장과 GLB 6종은 검증용 임시 폴더에서만 쓰고 삭제했으며 프로젝트에는 넣지 않았다 — 필요하면 후보 JSON의 URL로 다시 받으면 된다).
- 라이선스는 전 후보 `CC0 1.0 Universal`(상업 이용·수정·재배포 가능, 출처 표기 의무 없음). Ant Games의 게임·로고·상표는 라이선스 범위 밖이며, 파일은 "있는 그대로(as-is)" 제공된다.
- 라이브 카탈로그는 수시로 바뀐다(이번 조사에서 revision이 `8da2130303f0`→`aaf0bac02523`으로 변했다). 이후 자동 탐색을 만들 때도 반드시 라이브 매니페스트 존재 + HTTP 200 + sha256을 먼저 확인할 것.
