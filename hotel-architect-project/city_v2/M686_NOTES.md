# M6.8.6 「나홀로 도시 키우기」 city_v2 — 소프트회사 3D 오피스 설비 · 프로그래밍 연출 · 개발자 타이핑 모션

동명님 지시(`#18848` "소프트회사는 컴퓨터 두드리는장면과 여러가지 프로그램하는 장면이나와야지") 대응 — **BUILD=M6.8.6**.
1호점 스토어 앱(`e087ab6f-…` · `mini-apps/hotel-tycoon/`)과 그 저장값·소스, `m671`/`m682`/`m684` 아틀라스는 **한 글자도 건드리지 않았다**. 실시간 WebGL 0 유지(사전 렌더 3D 스프라이트 + Canvas 2D).

## 빌드 · QA

```
/workspace/tmp/pw/bin/python hotel-architect-project/city_v2/bake_m686_city.py   # M6.8.6 소프트회사 3D 오피스 아틀라스 베이크 (12셀)
python3 hotel-architect-project/city_v2/build_city.py     # → city_v2/dist/index.html (단일 파일 · 아틀라스 5종 data URI)
python3 hotel-architect-project/city_v2/qa_m686.py         # M6.8.6 S0~S3 QA + 스크린샷 2장 + qa_m685 회귀
```

- 산출물: `city_v2/dist/index.html` **710,888B** · md5 `346ddbcf08d4e0c8fc575df7d2cba99e` (아틀라스 5종 data URI 내장: m671 + alive + m682 + m684 + **M6.8.6 59,566B**)
- 소스: `city_v2/src/city_m680.js`·`city_m680.css`·`src/city_m686_atlas.webp`(768×960 · 12셀 · 59,566B · md5 `e8deb9d83fc464478182aff75b820f02`)·`src/city_m686_meta.json`, `city_v2/bake_m686_city.py` + `bake/harness_m686.html`, `city_v2/city_m686_atlas_sources.json`
- QA: `qa_m686.py` → `city_v2/qa/m686_qa_report.json` (S0~S3 + qa_m685 회귀 ALL PASS)
- 스크린샷: `screenshots/m686_soft_company_typing.png` · `screenshots/m686_soft_and_city_overview.png` (768×1648)
- 배포: 비공개 테스트 미니앱 `ef786345-a6e2-45ce-86ff-b2cca39eed54` (`나홀로 도시 키우기 (테스트)`) → `mini-apps/city-v2-test/index.html` (710,900B · md5 `b70539508ec958add5ccb162b6538c01`)

## 1) 소프트회사 3D 오피스 설비 교체 (`city_m686_atlas.webp` · 3종 × 4프레임 = 12셀)

| 공정실 (오버레이 키) | 새 3D 설비 (전 → 후) | 프레임별 모션 |
|---|---|---|
| **앱 개발룸** `soft_pc` (+`_1.._3`) | 단순 책상+모니터 1대 → **듀얼 모니터(울트라와이드 0.375 + 세로 서브 0.152) 개발 데스크 · RGB 게이밍 PC 타워 · 인체공학 메쉬 의자 · 유리 아키텍처 보드 · 기계식 RGB 키보드/마우스/머그/화분/포스트잇 · 블루 후드+안경+헤드셋 개발자** | 양손 번갈아 들썩 타이핑 4프레임 + 고개 끄덕임(프레임 3) |
| **서버실** `soft_rack` (+`_1.._3`) | 검은 랙 1대 → **서버 랙 2대(총 18+ 서버 블레이드 · LED 수십 개) + CC0 GLB 랙 1대(`station-server-rack`) + 천장 케이블 트레이 + 냉각 유닛(팬 2기) + 운영 콘솔(모니터·키보드)에서 서서 타이핑하는 그린 운영 엔지니어 + 랙 상단 상태등 패널** | 랙 LED 점멸(프레임별 색·위치)·냉각팬 블레이드 회전·엔지니어 타이핑 4프레임·랙 상단 상태등 |
| **AI 연구실** `soft_tower` (+`_1.._3`) | 유리 빌딩(타워) → **GPU 컴퓨트 타워 3기(마젠타 발광 링 스택·액체 냉각 파이프) + 홀로그램 대형 디스플레이 + 홀로그램 프로젝터(광선 콘 + 회전 부유 칩) + 연구원 워크스테이션(모니터·키보드) + 흰 가운 연구원** | GPU 링 점멸·비컨·홀로그램 칩 회전·연구원 타이핑 4프레임 |

- **파이프라인 동일**: `bake_m686_city.py` → `bake/harness_m686.html` = m671/m682/m684 와 같은 Three.js r160 직교 2:1 아이소(AZ 45°·EL 30°) · 투명 배경 · 셀 192×320 · 앵커(96,256) · designW 144 · WebP q86 → SwiftShader 오프스크린 렌더. 이번에는 **실제 지오메트리 꼭짓점을 카메라 기저로 투영해 화면 경계를 정확히 계산**(회전 stage AABB 과대평가 제거, px≈137~145).
- **재료**: OpenAssets **CC0 1.0** GLB 1종(`wave10-3d-scifi-corridors/station-server-rack` — `city_m686_atlas_sources.json` 에 sha256·bytes 검증) + 자체 제작 절차적 3D 오피스 파츠 19종(바닥·데스크·모니터·보드·의자·캐릭터·키보드·마우스·머그·화분·PC타워·포스트잇·서버랙·트레이·쿨러·GPU팟·홀로그램·프로젝터).
- **앵커 투영**: 각 프레임의 화면 4모서리(`main`·`sub`, 앱 개발룸은 `board`), 키보드 중앙(`kbd`), 머리 꼭대기(`head`)를 카메라 투영으로 뽑아 `city_m686_meta.json` `anchors` 에 기록. 런타임 Canvas 2D 오버레이가 이 사각형에 정확히 아핀 변환해 그린다.

## 2) 살아 움직이는 프로그래밍 연출 (Canvas 2D 오버레이 · 실시간 WebGL 0)

`drawSoftRoom()` → `softScreenSetup()` 이 앵커 4점 → 유닛(0..100) 아핀 변환+클립 후 씬을 그린다. 씬은 **4.4초마다 순환**(공정실 위상별로 시점 어긋남)하고 서브 화면은 메인과 다른 씬을 보여준다.

| 공정실 | 메인 화면 (3종 순환) | 서브 화면 (3종 순환) | 보드/기타 |
|---|---|---|---|
| 앱 개발룸 | `code` 코드 에디터(흐르는 컬러 코드 라인·활성 줄·깜빡이는 커서·미니맵) → `ui` 앱 UI 와이어프레임(휴대폰 목업·리스트·토글·스피너) → `build` 빌드/테스트/배포 진행 바 + `✓ OK` 스탬프 | `term` 터미널 로그 → `build` → `net` 네트워크 토폴로지 | `board` 아키텍처 다이어그램(APP·API·DB·AI·CDN 박스 + 흐르는 데이터 패킷) |
| 서버실 | `term` 터미널 로그(`$ npm run build`·`✓`·`!` 스크롤·프롬프트 블록 커서) → `build` → `net` 네트워크 토폴로지(노드 7·링크 10·패킷) | `code` → `matrix` 데이터 매트릭스 → `term` | 랙 LED 프레임 점멸(베이크) |
| AI 연구실 | `train` AI 학습 그래프(LOSS 하강·ACC 상승 곡선·EPOCH 카운터) → `neural` 뉴럴네트워크(4-4-3-2 레이어·활성 펄스) → `matrix` 데이터 매트릭스 | `code` → `build` → `matrix` | GPU 링·홀로그램 칩 회전(베이크) |

- 키 입력 순간 화면 미세 플래시 + 스캔라인 오버레이, 모든 화면은 타이핑 중엔 빠르게 스크롤하고 멈추면 천천히 흐른다.

## 3) 개발자 컴퓨터 두드리는 모션 · 톡톡 이펙트 · 생각 말풍선

- **4프레임 타이핑**(`SOFT_ANIM`): 좌/우 손이 번갈아 들썩이는 4프레임(seq: pc `[0,1,0,2,1,0,2,3]` spd 7.8 · rack `[0,1,0,2,1,3,2,1]` 6.4 · tower `[0,1,2,1,0,3,2,1]` 7.0). 레벨에 따라 소폭 가속. `softPhase(r)`(uid·bx·by 해시)로 **공정실마다 위상이 다르다**.
- **가끔 멈춰 생각**: 3.6초 사이클 기준 5번 중 1번, 사이클의 46% 동안 손을 멈추고(프레임 0) 모니터를 응시 → 타이핑 시간 비율 실측 619/700 샘플.
- **톡톡 키 이펙트**: 타이핑 히트(`hit<0.45`)마다 키보드 앵커 위 좌/우 손 번갈아 타격 링·방사 틱·`톡` 글자. 히트 순간에만 그려짐(QA: 279/279).
- **생각 말풍선**(`SOFT_BUBBLES`): pc `</>`·`🐛→✅`·`🚀` · rack `CPU`·`✅ OK`·`⚡` · tower `🧠`·`📈`·`💡`.
  - **과밀 방지 규칙**: 구역 내 `order` 1~4번 공정실만, 주기 9.2초 중 슬롯당 1.7초(슬롯 간격 2.2초) → **어느 순간에도 구역 전체 최대 1개**. 말풍선 창 안에서는 아이콘 고정. (QA 501샘플 maxBubbles=1 · 창 내 아이콘 변경 0)
- **소프트 구역 벽 팔레트**: 공정실 벽을 네이비 슬레이트 + 시안 엣지로 변경(타 구역 불변).
- **QA/디버그 훅**: `softInfo()`, `softHistory()`, `resetSoftHistory()`, `renderAt(sec)`, `debugFreeze(v)`, `softCfg()`, `counters()` 확장(softReady/softErr/softDrawn/softFxScreens/softFxType/softFxBubble), `atlasInfo()` 확장(softCount/softModels/softKeys/softAnchors/softReady/softErr).
- 저장 스키마 불변(`city.v1.state`·`city.v1.rejected_raw` 그대로, 새 localStorage 키 0).

## QA 결과 (2027-01-01 · `--disable-webgl`)

- **S0 정적 PASS**: 710,888B(<1.2MB) · BUILD=M6.8.6 · soft 메타 12셀/768×960 · keys 12 · overrides 3 · CC0 GLB 1종 sha256·atlas sha256 일치 · 셀 알파 커버리지>0.08 · 프레임 픽셀 변화 soft_pc 921/849/1141 · soft_rack 1227/1030/1101 · soft_tower 1451/1005/1190 · 앵커(보드·메인·서브 4점 + kbd·head, mainArea pc 1064.8 / rack 418.7 / tower 1731.3 px²) · 빌드 격리(호텔/m671/m682/m684 md5 무변경)·dist 결정적·`localStorage.setItem` 2곳·실시간 WebGL 0.
- **S1 타이핑/오버레이 PASS**: 소프트 3종 건설(앱 개발룸·서버실·AI 연구실) · softReady/softErr 0 · `renderAt` t0=40.22 프레임 `soft_pc_2 → soft_pc_3` · **화면 사각형 내부 변화 픽셀 2,439px** · 스프라이트/이펙트 영역 31,405px · 4프레임 순환(315/155/155/75 샘플) · 스텝 211 · 타이핑 619·pause 81 · 톡톡 히트 279/279 · SOFT 프레임만 그려짐(base: 폴백 0) · 실시간 캔버스 애니메이션 유지 · 콘솔 에러 0.
- **S2 씬/위상/말풍선 PASS**: phase 3공정실 서로 다름 · 각 공정실 메인 3씬 전부 순환 · 서브 3씬 순환 · **501/501 샘플에서 공정실마다 다른 씬(100%)** · 4프레임 모두 관찰 · 공정실별 말풍선 관찰(app 92·server 95·ailab 92 샘플) · **maxBubbles=1** · 창 내 아이콘 변경 0 · `renderAt` 결정적.
- **S3 레이아웃/스크린샷 PASS**: 384×824 · HUD/레일/툴/도크/창고바 겹침 0 · 뷰포트 637px · 가로 스크롤 0 · 화면 사각형 7개(보드1+메인3+서브3) 캔버스 밖 잘림 0 · 레일/툴 겹침 0 · 스크린샷 2장(768×1648): `m686_soft_company_typing.png`(앱 개발룸 코드·서버실 터미널·AI 연구실 뉴럴넷 + 타이핑 프레임 `soft_pc_1` + `🚀` 말풍선) / `m686_soft_and_city_overview.png`(소프트회사 3종 + 출고 도크·전용 트럭 도로·트럭 상차 1/4·창고 3/20).
- **회귀 PASS**: `qa_m685.py` ALL PASS(S0~S3 + 내부 `qa_m684.py` S0~S4 ALL PASS). `qa_m685.py` 는 BUILD 상수만 `build_city.py` 를 따라가도록 1줄 수정(QA 스크립트만, 게임 로직 무점).

## 참고

- 도시 5구역은 레일로 전환하는 별도 화면이라 한 스크린샷에 소프트(2구역)와 로봇공장(1구역)을 동시에 담을 수 없다 → 개요 스크린샷은 2구역의 소프트회사 + 그 구역의 출고 도크·전용 트럭 도로(로봇공장과 동일한 M6.8.5 도로/트럭 시스템)를 담았고, 로봇공장·트럭 도로 회귀는 `qa_m685`/`qa_m684` 로 확인했다.
- 1호점 앱과 호텔 저장값·소스는 무접촉.
