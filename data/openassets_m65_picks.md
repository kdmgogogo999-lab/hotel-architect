# OpenAssets (CC0 1.0) 에셋 선별 보고서 — 「나홀로 호텔 키우기」 M6.5

- 작성: 2026-12-29 21:55 KST
- 조사 대상: `https://github.com/open-era/OpenAssets` (Ant Games · OpenVFX Assets `https://openvfx.ai/assets/`, CC0 1.0 Universal)
- 조사 기준 커밋: 저장소 shallow clone `9a02765d2bf09521e81ab94f42fe2e5c14d30f20` (2026-12-29 21:46 +1100) · 라이브 인덱스 `https://openvfx.ai/assets/index.json` `revision 8da2130303f0` (188,803 cards / 2,363 collections)
- 이번 작업 범위: **선별 + 후보 파일 다운로드 + 검증 + 보고서 작성까지** (미니앱 빌드·소스는 한 글자도 수정하지 않음)

## 0. 한눈에 보는 결과

| 구분 | 추천 수 | 총 용량 | 다운로드·SHA-256 검증 | 저장 위치 |
|---|---:|---:|---|---|
| ① 효과음(SFX) — 최우선 | **10종** | **1,296,344 B (1.24 MiB)** | 전부 200 OK + 라이브 매니페스트 SHA-256 일치 + ffprobe/ffmpeg 디코드 OK | `hotel-architect-project/assets/openassets_candidates/` (WAV 10 + JSON 1) |
| ② 캐주얼 3D 소품 | **10종** (+대안 8종) | 666,012 B (650 KiB) | 전부 200 OK + SHA-256 일치 + glTF 2.0 GLB 구조 파싱 OK (+preview webp 육안 확인) | 보고서 기재 (파일은 저장하지 않음 — 용량 제한) |
| ② 보너스 2D 아이콘 | 이모트 5 + 카페 4 = 9종 샘플 | 992,139 B | 전부 200 OK + SHA-256 일치 + PNG IHDR 256/512px RGBA 확인 | 보고서 기재 |
| ③ 배경음악(BGM) | **2곡** (+대안 3곡) | 2,367,865 B (2.26 MiB) | 전부 200 OK + SHA-256 일치 + ffprobe/디코드 OK · `loop=True` | 보고서 기재 |

> ① SFX 10종 합계는 브리프의 **500KB~1.5MB 경량 예산(1,296,344 B)** 안에 들어온다. 파일별 전체 메타데이터·URL·SHA-256은 `hotel-architect-project/assets/openassets_candidates/openassets_m65_candidates.json`에 기계 판독용으로도 저장했다.

---

## 1. 조사·검증 방법과 주의점

1. 저장소를 그대로 신뢰하지 않고 **라이브 인덱스·팩 매니페스트(`https://openvfx.ai/assets/<pack>/index.json`)** 를 기준으로 삼았다.
   - 저장소 카탈로그는 3,690팩, 라이브 인덱스는 2,363팩으로 **서로 다르다**. 저장소에만 있고 라이브에서 404인 팩이 꽤 있다(예: `hexp43-3d-cozy-botanical-greenhouse`, `hexp43-3d-cozy-camping-cafe`, `hr4-3d-vintage-jazz-speakeasy-club`, `hexp43-sfx-footsteps-cozy-chimes`, `h4-sfx-noir-detective-foley`). 이런 팩은 "매력적이지만 지금은 받을 수 없는" 함정이라 **후보에서 전부 제외**했다.
   - 그래서 아래 모든 후보는 **라이브 매니페스트에 존재 + 실제 파일 URL 200 OK**를 확인한 것만 담았다.
2. 다운로드 파일은 전부 **라이브 매니페스트의 `bytes`·`sha256`과 바이트 단위 대조**했다(전부 일치).
3. 오디오는 `ffprobe`(코덱·샘플레이트·채널·길이) + `ffmpeg -f null -` 디코드(에러 0) + `volumedetect`(피크/평균)로 점검했다. **실제 사람이 들어 본 청취 테스트는 아니다** — 음색 성격은 에셋 이름·설명·태그·팩 설명에서 판단했고, 그 점을 아래 추천 이유에 명시했다.
4. 3D 소품은 GLB 매직/버전/JSON 청크 파싱 + 노드·머티리얼 수 확인, 그리고 제공된 **preview webp를 직접 열어 파스텔·저폴리 스타일을 육안 확인**했다(Three.js 렌더는 이번 범위 밖).
5. PNG 아이콘은 IHDR(256×256 / 512×512, color type 6 = RGBA) 확인 + 일부 파일 육안 확인.

### 라이선스 확인 (CC0 1.0 Universal)

- 모든 라이브 매니페스트의 팩 `licenseIds: ["cc0-1.0"]`, 에셋별 `licenseId: "cc0-1.0"`, `licenseName: "CC0 1.0 Universal"`, `license: "https://creativecommons.org/publicdomain/zero/1.0/"` 를 직접 확인했다.
- 저장소 `NOTICE.txt`: *"Every file in the Ant Games asset catalog is dedicated to the public domain under CC0 1.0 Universal … copy, modify, distribute and use the files for any purpose, including commercial projects, without asking permission. No credit is required."*
- 저장소 `LICENSE.txt` = CC0 1.0 Universal 전문. 크레딧 의무 없음(원하면 “Assets by Ant Games” 표기). **CC0는 에셋 파일에만 적용**되고 Ant Games의 게임·소스·이름·로고·상표는 별개라고 명시되어 있어, 우리 게임의 오리지널 이름/브랜드와 충돌 없음.
- 참고: `tools/assets.mjs`(MIT)는 이번에 쓰지 않았고(작업 환경에 Node.js 22+ 없음 — Python으로 `catalog/`·매니페스트 탐색), 결과물에 동봉하지 않는다.

---

## 2. ① 효과음(SFX) — 최우선 추천 10종 (전부 다운로드·검증 완료)

저장 위치: `hotel-architect-project/assets/openassets_candidates/`
- 포맷: **WAV / PCM 16-bit (`pcm_s16le`) / 44.1 kHz / 스테레오(2ch)**, 전부 리프(WAVE) 헤더 정상
- 음량: 전 파일 **max −1.0 dB**로 정규화되어 있음(평균 −12.8 ~ −19.1 dB)
- 합계: **10개 1,296,344 B = 1,266.0 KiB = 1.24 MiB** (JSON 목록 제외)
- 라이선스: 전부 **CC0 1.0 Universal** (`licenseId cc0-1.0`)

| # | 파일명 (candidates/) | 에셋 ID (팩/아이템) | 용도 · 게임 이벤트 | 길이 | 크기(B) | SHA-256 |
|---:|---|---|---|---:|---:|---|
| 1 | `sfx-uifx-click-soft-pluck.wav` | `wave15-sfx-ui-feedback/sfx-uifx-click-soft-pluck` | **버튼/탭 기본 클릭** — `AudioFX.play('tap')` 대체 | 0.28s | 49,436 | `a553da6f7326feab270e33953d31b0d0356d8dbc6e28c2a3d2db2f5bdf63c382` |
| 2 | `sfx-toon-bubble-pop-cute.wav` | `wave17-sfx-cartoon-casual/sfx-toon-bubble-pop-cute` | **팝/배치** — 가구 설치·드래그 확정 `place` 대체 | 0.24s | 42,380 | `781b6e7670fb6aaafcff88db2fbaddf893e91b3ef62eec2c1ce6a503d0334d58` |
| 3 | `sfx-caf-register-drawer-ding.wav` | `wave21-sfx-cozy-cafe-vinyl-lofi/sfx-caf-register-drawer-ding` | **코인/결제 `챠링!`** — 체크인 결제·팁·매출 `coin` 대체 | 0.85s | 149,348 | `cc1653893f3579e45408558df964e6223110d2019f3fab328eb39380c070917a` |
| 4 | `sfx-sting-level-up-marimba.wav` | `wave17-sfx-musical-stingers/sfx-sting-level-up-marimba` | **방/시설 완성 `팡파르!`** — `buildDone`/`fanfare` 대체 | 1.28s | 225,836 | `b4cf71183650c22de18a79ba41134c84744e05779d76d34356c8ba57441f3852` |
| 5 | `sfx-sting-quest-complete-harp.wav` | `wave17-sfx-musical-stingers/sfx-sting-quest-complete-harp` | **퀘스트 완료 · 직원 합류 축하** (`questDone`/`staffJoin` 신규) | 1.86s | 328,148 | `5b3e061ad944642ab3288724cd11b00a70eebba3dd2d7f8eaeb991b7ccafb7b6` |
| 6 | `h7-caf-counter-bell-tap.wav` | `h7-sfx-cozy-kitchen-cafe-foley/h7-caf-counter-bell-tap` | **문/체크인 종 `딩!`** — 프런트 체크인 `ding` 대체 | 0.92s | 162,332 | `87701a3d9d2d69b11bf33c617d2d3b4360a2b3e3ef8288ca8d80789fea4bcfe3` |
| 7 | `sfx-toon-powerup-spark-rise.wav` | `wave17-sfx-cartoon-casual/sfx-toon-powerup-spark-rise` | **몽글타임 Fever 시작 알림** (`fever` 신규) | 0.82s | 144,692 | `7fc2344f670090fb636ed5804cba937cb6e20f15c2ccb4cc728fc59c337e4bd9` |
| 8 | `sfx-pick-health-heart-blip.wav` | `wave15-sfx-loot-pickups/sfx-pick-health-heart-blip` | **감정 아이콘 💖 하트** (`emoteHeart` 신규) | 0.46s | 81,188 | `3ddad7e5f20416866be519b8e1fd77eb053f33b2bd924a53626f13937f990ad4` |
| 9 | `sfx-uifx-error-soft-bonk.wav` | `wave15-sfx-ui-feedback/sfx-uifx-error-soft-bonk` | **감정 아이콘 💢 짜증** · 불가 피드백 `err` 대체 | 0.32s | 56,492 | `fd361f4e1923077e36ce0de509a2a7698ed5341159d5711d3c3cd50a396e56be` |
| 10 | `sfx-toon-balloon-pop-snap.wav` | `wave17-sfx-cartoon-casual/sfx-toon-balloon-pop-snap` | **감정 아이콘 💥 폭탄/펑** (`emoteBomb` 신규) | 0.32s | 56,492 | `f04abc084dbc3a2387a01f717a571bbc6ccef9bd58128ec3d6428231073b1a86` |

### 추천 이유 (에셋 설명 기반 — 청취 판정 아님)

1. **`click-soft-pluck`** — “Click soft pluck”(부드러운 플럭 클릭). 게임 코드의 `AudioFX.play('tap')` 호출이 **44곳**이라 가장 피로도가 낮아야 하는 소리다. 0.28초·−19.1 dB(10종 중 가장 조용)로 연타해도 거슬리지 않는 톤. 44.1kHz 스테레오지만 49KB로 가볍다.
2. **`bubble-pop-cute`** — “Toon bubble pop cute”. 짧은 귀여운 버블팝(0.24초). `place`(22곳)의 뚝딱 설치 손맛을 살리는 데 적합하고, 42KB로 사실상 공짜.
3. **`register-drawer-ding`** — “Vintage Cafe Cash Register Ding”. 카페 금전등록기 딩-소리로, 설명상 **카페·에스프레소·도자기 머그·바이닐·로파이 로즈** 팩 출신. 호텔 카페/레스토랑 톤과 맞고, "챠링!" 느낌의 금전등록기 계열 중 0.85초·149KB로 가장 경량이다(대안 `sfx-rail41-cash-register-bell-till`은 라이브 404라 제외).
4. **`level-up-marimba`** — “Sting level up marimba”. **마림바** 상승 스팅(1.28초, 226KB). 오케스트라 브라스 팡파르(`victory-heroic-short` 279KB)보다 동물의 숲·파스텔 캐주얼 톤에 맞는다. 방/시설 완성(`buildDone` 1곳 + `fanfare` 22곳 중 완성 순간)에 대표로 넣고, 레벨업에도 재사용 가능.
5. **`quest-complete-harp`** — “Sting quest complete harp”. 하프 퀘스트 완료 스팅(1.86초, 328KB). M6.4의 **시설 유도 퀘스트 완료·직원 합류**(`grantRewards64`) 축하 순간에 가장 의미가 맞는 이름·설명. 비중 있는 순간이라 328KB를 감수했다.
6. **`h7-caf-counter-bell-tap`** — “Service Counter Desk Bell”. **카운터 서비스 데스크 벨**(0.92초, 162KB). 체크인 종(`ding` 10곳)으로 쓰기 딱 맞고, “ding-dong”식을 원하면 차선 후보 `sfx-ck23-cafe-door-chime`(Cozy Cafe Brass Door Bell, 1.18초, 208,196B — 실제 다운로드·SHA 검증 완료)로 문 출입에 교체/병행.
7. **`powerup-spark-rise`** — “Toon powerup spark rise”. 반짝 상승하는 파워업(0.82초, 145KB). 만족 5연속으로 **몽글타임(20초 팁 ×2.0)** 이 터지는 순간에 “좋은 일이 시작된다”는 신호로 어울린다(현재 M6.2 `m62Sound('fanfare')`로 재생되는 지점).
8. **`heart-blip`** — “Pick health heart blip”. 짧은 하트 블립(0.46초, 81KB). 머리 위 💖 감정 배지가 뜰 때 0.5초 미만의 가벼운 확인음.
9. **`error-soft-bonk`** — “Error soft bonk”. 부드러운 본크(0.32초, 56KB). 💢 짜증 배지·불가 동작(`err`)에. 강한 버저가 아니라 “통통”이라 파스텔 톤에 맞다.
10. **`balloon-pop-snap`** — “Toon balloon pop snap”. 귀여운 풍선 펑(0.32초, 56KB). 💥/💣 감정 배지 순간에. 8비트 폭발음(`h6-arc-retro-bomb-boom` 130KB)보다 톤이 부드럽고 절반 이하 용량.

### M6.5 적용 방안 (① SFX)

**(a) 현재 구조와의 접점**
- 지금 사운드는 `hotel-architect-project/m2_parts/m2_3d_audio.js`의 **절차형 Web Audio 오실레이터 7종**(`tap`, `coin`, `place`, `buildDone`, `ding`, `fanfare`, `err`)만 있고 외부 오디오 파일은 BGM(`hotel_lobby_bgm_loop.mp3`) 하나뿐이다. `AudioFX.play(name)` 호출은 `m2_parts/*.js` 전체 **100곳 내외**(`tap` 44, `place` 22, `fanfare` 22, `ding` 10, `buildDone` 1 + `m62Sound(kind)` 동적 호출)이다.
- BGM은 `build_m3.py`가 `PROJ/assets/hotel_lobby_bgm_loop.mp3`를 `mini-apps/hotel-tycoon/`(=`M3_ATLAS_DIR`)으로 복사하고, `index.html`에 `<audio id="haBgm" src="hotel_lobby_bgm_loop.mp3" loop preload="auto">` 상대경로로 박아 둔다. **SFX도 같은 방식**으로 `build_m3.py`에서 복사 + `mini-app update` 파일 목록에 포함하면 된다.
- 미니앱 앱 WebView 제약상 새 외부 라이브러리는 불필요하다. `fetch('sfx-....wav') → arrayBuffer → AudioContext.decodeAudioData` 로 **1회 디코드해 AudioBuffer 풀**로 재생하거나(권장), 간단히 `new Audio('...wav')` 풀을 돌려도 된다. `AudioFX.unlock()`(첫 제스처)에서 디코드를 시작하면 지연 0에 가깝다.

**(b) 이름 매핑(기존 호출 100여 곳을 고치지 않고 `m2_3d_audio.js` 내부만 교체)**

| 기존 `AudioFX.play(name)` | 새 파일 | 비고 |
|---|---|---|
| `tap` | `sfx-uifx-click-soft-pluck.wav` | gain ~0.35(가장 조용해야 함, 44곳) |
| `place` | `sfx-toon-bubble-pop-cute.wav` | gain ~0.45 |
| `coin` | `sfx-caf-register-drawer-ding.wav` | gain ~0.45 |
| `buildDone` | `sfx-sting-level-up-marimba.wav` | gain ~0.5 |
| `fanfare` | `sfx-sting-level-up-marimba.wav` (레벨업) / `sfx-sting-quest-complete-harp.wav` (퀘스트 완료 지점만) | 기존 `fanfare` 22곳 중 퀘스트 완료 호출을 `questDone`으로 분리 권장 |
| `ding` | `h7-caf-counter-bell-tap.wav` | 체크인 종, gain ~0.45 |
| `err` | `sfx-uifx-error-soft-bonk.wav` | gain ~0.4 |

**(c) 신규 트리거 제안 (M6.5 사운드·손맛 강화)**

| 신규 이름 | 파일 | 붙일 지점(코드 근거) |
|---|---|---|
| `fever` | `sfx-toon-powerup-spark-rise.wav` | `m62_simplify_dopamine.js` `m62StartFever()` — 현재 `fanfare` 재생 지점 대체 |
| `questDone` | `sfx-sting-quest-complete-harp.wav` | `m64_quests_and_topfloors.js` 퀘스트 완료/직원 합류(`grantRewards64`) |
| `staffJoin` | `sfx-sting-quest-complete-harp.wav` 또는 대안 `sfx-sting-npc-gift-jingle.wav` | 합류 인사 한 줄 뜨는 순간(필요하면 0.9배속/짧게 감쇠) |
| `emoteHeart` | `sfx-pick-health-heart-blip.wav` | 머리 위 💖 배지(감정 아이콘 오버레이) 표시 순간 |
| `emoteAngry` | `sfx-uifx-error-soft-bonk.wav` | 💢 배지 |
| `emoteBomb` | `sfx-toon-balloon-pop-snap.wav` | 💥 배지 |
| `emoteRain` | (선택) 기존 `err` 또는 `sfx-toon-combo` 대안 | 🌧️ 배지 — 후보 외 추가 검토 가능 |

- **중복 방지**: 기존 `AudioFX.play`의 70ms 스로틀(`lastPlay[name]`)을 유지하고, `fanfare`/`questDone` 같은 1.3~1.9초 스팅은 같은 이름이 1.5초 안에 겹치면 재생하지 않도록 홀드 시간만 늘린다. `emote*`는 손님 여러 명이 동시에 뜰 수 있으므로 300ms 스로틀 + 최대 2인스턴스 폴리포니 권장.
- **음소거/백그라운드 연동**: 기존 `ha_m2_mute`(음소거) · `visibilitychange`(hidden=정지) 로직을 그대로 타게 한다. `AudioFX.isMuted()`면 재생 스킵, BGM(`#haBgm`)과 같은 음소거 버튼(`#muteBtn`)으로 일괄 제어.
- **볼륨 기준**: BGM 볼륨 0.32(M4.5 확정값) 대비, SFX 피크가 −1 dB이므로 `gain 0.35~0.5`면 평균 −25 dB 안팎으로 BGM 아래에 깔린다. `tap` 0.35 / `place` 0.45 / `coin` 0.45 / `ding` 0.45 / `fanfare·questDone` 0.5 / 감정 0.4~0.45 권장.
- **용량 옵션**: 10종 WAV 원본 1.24 MiB는 현 실행 ZIP(약 3.5 MB)에 더해도 4.7 MB 수준이라 무리 없다. 더 줄이려면(선택) `for f in *.wav; do ffmpeg -i "$f" -ac 1 -ar 44100 -b:a 64k "${f%.wav}.mp3"; done` 로 모노 64kbps MP3 변환 시 합계 약 150~200KB로 줄지만, 손실 압축 왕복 비용이 있으니 **WAV 원본 유지(권장)** 를 우선 제안한다. WAV는 안드로이드 WebView·iOS Safari 모두 1회 디코드 후 무지연 재생이 확실하다.
- **빌드 반영 주의(다음 단계)**: `build_m3.py` 맨 끝 BGM 복사 블록 옆에 `assets/openassets_candidates/*.wav`를 `M3_ATLAS_DIR`로 복사하는 루프를 추가하고, `mini-app update` 업로드 파일 목록에 포함한다. 파일명은 `sfx-*.wav`/`h7-*.wav` 그대로(ASCII·하이픈) 두어 WebView 인코딩 이슈를 피한다. **이번 작업에서는 빌드/배포/미니앱 폴더를 건드리지 않았다.**

### ① 차선 후보 (전부 실제 다운로드 + SHA-256 검증 완료, candidates/에는 미저장)

| 에셋 ID | 용도 | 포맷 | 길이 | 크기(B) | SHA-256(앞 16) |
|---|---|---|---:|---:|---|
| `wave15-sfx-ui-feedback/sfx-uifx-confirm-chord-bright` | 짧은 컨펌(0.68s) — 시설 확정·저장 완료 | wav | 0.68s | 119,996 | `eb004b0c36075b67` |
| `wave17-sfx-musical-stingers/sfx-sting-item-craft-success` | 시설 완성 팡파르 대안(1.38s) | wav | 1.38s | 243,472 | `dabf1c0481a4e504` |
| `wave17-sfx-musical-stingers/sfx-sting-victory-heroic-short` | 브라스 승리 팡파르(1.58s) — 좀 더 화려하게 | wav | 1.58s | 278,756 | `a23f4f3b0913f27d` |
| `wave17-sfx-musical-stingers/sfx-sting-npc-gift-jingle` | 직원 합류 전용 지글(1.18s, 208KB) — `quest-complete-harp`보다 경량 | wav | 1.18s | 208,196 | `939c350a82e11b8b` |
| `wave23-sfx-cozy-cafe-kitchen-foley/sfx-ck23-cafe-door-chime` | 문 출입 `딩동` — Cozy Cafe Brass Door Bell | wav | 1.18s | 208,196 | `cadb203044456298` |
| `h7-sfx-cozy-kitchen-cafe-foley/h7-caf-cash-register-bell` | 금전등록기 딩 대안 | wav | 0.88s | 155,276 | `33dc0920553d4dc6` |
| `wave9-sfx-ui-progression/sfx-notif-alert-urgent` | Fever/긴급 알림 대안(0.54s) | wav | 0.54s | 95,300 | `19ad03897bf3f35b` |
| `procedural-game-sounds/sfx-ui-click-soft` | **초경량 클릭 6,284 B**(0.07s, 48kHz 모노) — 용량 극한 절약용 | wav | 0.07s | 6,284 | `9f80ae7a9b710bd7` |
| `wave15-sfx-ui-feedback/sfx-uifx-click-bubble-pop` | 클릭+팝 겸용 대안 | wav | 0.24s | 42,380 | `baa35cb90f3d2ae3` |
| `wave17-sfx-cartoon-casual/sfx-toon-ui-jelly-button` | 젤리 버튼(동물의 숲 손맛 클릭) | wav | 0.24s | 42,380 | `20102671ca189497` |

---

## 3. ② 캐주얼/귀여운 3D 소품 후보 10종 (라이브 다운로드·SHA-256·GLB 검증 완료)

공통: 포맷 **glTF 2.0 binary `.glb`**, 애니메이션 0(정적), 텍스처 0~2, 스타일 **low-poly/painted(파스텔)**, 라이선스 **CC0 1.0 Universal**. 전부 200 OK + 라이브 `bytes`·`sha256` 일치 + GLB 헤더/JSON 파싱 OK. **preview webp를 직접 열어** 파스텔 톤(분홍·민트·연노랑·크림)을 육안 확인했다. 10종 합계 **666,012 B (650 KiB)**.

| # | 에셋 ID | 위치·용도 | 트라이앵글 | 크기(B) | SHA-256 | 미리보기 |
|---:|---|---|---:|---:|---|---|
| 1 | `casual-models/brass-desk-service-bell` | **1F 프런트 체크인 벨** — 빨간 버튼 달린 황동 돔 벨(텍스처 2, painted) | 8,000 | 158,372 | `4a397bbb1f61d8f663bb409e3ae82324ece6380a773a8fef651070af3488ea3e` | https://openvfx.ai/assets/previews/casual-models/brass-desk-service-bell.webp |
| 2 | `wave22-3d-suburban-house-furniture/suburbhome-potted-monstera-plant` | **1F 로비·객실 화분** — 파스텔 몬스테라 화분 | 712 | 101,592 | `69bd7080141cff255e611ffb18007f139625578ad243243d59a23f1f061acde0` | https://openvfx.ai/assets/files/wave22-3d-suburban-house-furniture/suburbhome-potted-monstera-plant.webp |
| 3 | `wave24-3d-cozy-bakery-patisserie-props/patissier-strawberry-shortcake-platter` | **2F 레스토랑·카페 디저트** — 딸기 쇼트케이크 접시 | 672 | 96,088 | `698c0ee816df787956f5540a5eb95f8e31a11d5b1ce37243cf55810efe07aeaf` | https://openvfx.ai/assets/files/wave24-3d-cozy-bakery-patisserie-props/patissier-strawberry-shortcake-platter.webp |
| 4 | `wave10-3d-loot-alchemy-food/food-wine-decanter-glasses` | **3F 바 로비** — 와인 디켄터+잔 (붉은 와인·크림 톤) | 272 | 32,984 | `62e0562138d5d0088130d9db4d3a2ece2546f914b5b0e5f0ba25ce30a91a43f4` | https://openvfx.ai/assets/files/wave10-3d-loot-alchemy-food/food-wine-decanter-glasses.webp |
| 5 | `wave15-3d-sports-arena/arena-treadmill-deck` | **3F 헬스장 러닝머신** — 최저 트라이앵글(60) 초경량 | 60 | 12,580 | `50db50ed75bb762f6bb26dba0e86dadb8c6f059ca895a7c307e277b32cbcac7f` | https://openvfx.ai/assets/files/wave15-3d-sports-arena/arena-treadmill-deck.webp |
| 6 | `hr6-3d-retro-arcade-bowling-diner/arc38-disco-mirror-ball-rig` | **4F 몽글 댄스홀 미러볼** — 네온 조명 리그 포함(다크+핑크 네온) | 560 | 79,652 | `ca3f7e3dac0963d053f15a91a6fb5efc96d900630e5c519474a1282c2f4d12ce` | https://openvfx.ai/assets/files/hr6-3d-retro-arcade-bowling-diner/arc38-disco-mirror-ball-rig.webp |
| 7 | `wave15-3d-musical-instruments/inst-dj-turntable-booth` | **4F 댄스홀 DJ 부스**(콩이 DJ 자리) — 핑크 스크린 | 228 | 35,800 | `9e3cab82d91d81ae44d59c5a1e239f7dc5e36aa75fb2853fc2d9d9399993373a` | https://openvfx.ai/assets/files/wave15-3d-musical-instruments/inst-dj-turntable-booth.webp |
| 8 | `wave22-3d-suburban-house-furniture/suburbhome-floor-arc-lamp` | **5F 스카이라운지·로비 스탠드 램프** — 파스텔 아크 등 | 360 | 54,020 | `68c83e106598ce0455067fa9f45cd14ad7cfbff132639fec26818832170f3ac4` | https://openvfx.ai/assets/files/wave22-3d-suburban-house-furniture/suburbhome-floor-arc-lamp.webp |
| 9 | `wave15-3d-sports-arena/arena-trophy-pedestal` | **로비·스카이라운지 트로피** — 금 트로피+받침대 | 348 | 50,320 | `8f0052a1de740093c634e86e3df92d0c98a6fd5c9a37b8ea13afaeff6a74ae3d` | https://openvfx.ai/assets/files/wave15-3d-sports-arena/arena-trophy-pedestal.webp |
| 10 | `wave18-3d-cozy-cafe-bakery-props/cafe-vintage-jukebox-corner` | **카페·바·댄스홀 주크박스** — 연노랑/핑크 아치형 | 284 | 44,604 | `27cc725f68cc83937d5ed72c797ea8ddb265c941b4fdbebbaf72940e9f60ed70` | https://openvfx.ai/assets/files/wave18-3d-cozy-cafe-bakery-props/cafe-vintage-jukebox-corner.webp |

### 추천 이유

- 전부 **1,000트라이앵글 이하**(60~8,000, 대부분 200~700)라 8방향 사전 렌더에 부담이 없고, 파일도 12~158KB로 작다.
- **파스텔 저폴리 팩 계열**(`wave18/22/24/10` low-poly, `casual-models` painted)은 미리보기에서 크림·민트·분홍·연노랑이 그대로 나와, 현재 호텔의 파스텔 아틀라스 톤과 이질감이 거의 없다. `casual-models/brass-desk-service-bell`은 설명 자체가 “for hotel desk and shop counter scenes”인 황동 벨로 1F 프런트 아이덴티티에 딱 맞는다.
- 4F 댄스홀은 이미 `별빛 무대(DH01)·네온 플로어(DH02)·몽글 DJ 부스(DH03)`가 있으므로, `arc38-disco-mirror-ball-rig`(미러볼)와 `inst-dj-turntable-booth`(DJ 부스)는 **기존 3D 아틀라스 스프라이트를 대체/증설**할 때 바로 쓸 수 있는 정확한 소재다.
- `suburbhome-floor-arc-lamp`·`arena-trophy-pedestal`·`cafe-vintage-jukebox-corner`는 각각 5F 스카이라운지·로비 트로피·바 모서리에 배치할 “한 컷 포토 스폿”이 된다.

### ② 대안 3D 소품 8종 (다운로드·SHA-256·GLB 검증 완료)

| 에셋 ID | 용도 | 트라이앵글 | 크기(B) | SHA-256(앞 16) |
|---|---|---:|---:|---|
| `wave18-3d-cozy-cafe-bakery-props/cafe-potted-olive-planter` | 카페/로비 화분(둥근 나무) | 1,336 | 187,644 | `9c85afc2ebbcce70` |
| `wave18-3d-cozy-cafe-bakery-props/cafe-tiered-wedding-cake` | 식당 축하 케이크(2단) | 1,120 | 156,884 | `f581732f5e767c91` |
| `wave24-3d-cozy-bakery-patisserie-props/patissier-chocolate-fountain-tier` | 카페 초콜릿 분수 | 462 | 66,088 | `6f73d3af6c1eb6f4` |
| `hr7-3d-victorian-greenhouse-arboretum/grn38-iron-fern-stand` | 3단 화분 스탠드(파스텔) | 726 | 103,516 | `b40b5e399be5a1ed` |
| `wave18-3d-cozy-cafe-bakery-props/cafe-warm-teaset-tray` | 티팟·찻잔 트레이 | 684 | 96,672 | `395ff3c010a55c4f` |
| `wave20-3d-kitchen-restaurant-props/bistro-wine-rack-display` | 와인 병 랙(민트 병) | 596 | 84,540 | `12b316def26ada6c` |
| `hr6-3d-retro-arcade-bowling-diner/arc38-diner-cake-carousel` | 케이크 진열 돔 | 404 | 59,080 | `8a0d582b2f6a0430` |
| `wave15-3d-sports-arena/arena-weightlifting-rack` | 헬스장 바벨 랙 | 296 | 43,144 | `7573256ee0a753f0` |

### 보너스 — 2D 아이콘 후보 (다운로드·SHA-256·PNG 검증 완료)

| 에셋 ID | 용도 | 크기 | 해상도 | SHA-256(앞 16) |
|---|---|---:|---|---|
| `wave26-2d-ui-emotes-reactions/w26-uer-s06-mood-symbols-heart-flutter-amber` | 💖 하트 배지 대체(핑크 하트+스파클, 파스텔) | 44,296 | 256×256 RGBA | `4e6745a44eacb8a1` |
| `wave26-2d-ui-emotes-reactions/w26-uer-s01-hero-knight-emotes-angry-puff-amber` | 💢 짜증 배지(치비 기사 분노 — 캐릭터성 있음) | 78,865 | 256×256 RGBA | `d6a8ec07ca944253` |
| `wave26-2d-ui-emotes-reactions/w26-uer-s04-dragon-mascot-emotes-grumpy-snort-amber` | 😤 불만 표정 | 76,109 | 256×256 RGBA | `4b76f9e37ca3368c` |
| `wave26-2d-ui-emotes-reactions/w26-uer-s04-dragon-mascot-emotes-fire-hype-amber` | 🔥 흥분/피버 | 72,676 | 256×256 RGBA | `2355a82838ac5c49` |
| `wave26-2d-ui-emotes-reactions/w26-uer-s03-cat-mascot-emotes-celebrate-sparkle-amber` | ✨ 축하 반짝 | 73,260 | 256×256 RGBA | `cb93aba7476cc1a8` |
| `cozy-cafe-bakery-icons/caf-pastry-shortcake` | 카페/식당 아이템·보상 아이콘(수채화 파스텔) | 224,700 | 512×512 RGBA | `483c77850b9693a7` |
| `cozy-cafe-bakery-icons/caf-clay-cake` | 클레이풍 생일 케이크 아이콘 | 171,059 | 512×512 RGBA | `7e39be40fe4c306b` |
| `cozy-cafe-bakery-icons/caf-clay-boba` | 버블티 아이콘 | 111,764 | 512×512 RGBA | `b02c68288d581d55` |
| `cozy-cafe-bakery-icons/caf-hud-heart-cozy` | “Cozy Reputation Heart” — 평판 하트 HUD | 139,410 | 512×512 RGBA | `f43bf05ee0eacc11` |

- `wave26-2d-ui-emotes-reactions`는 144종(대부분 256×256 투명 PNG, 41~81KB)으로, 현재 머리 위 감정 배지(💖💥🌧️💢😄, 폰트 이모지 의존)를 **PNG 스티커로 교체**하면 기기별 이모지 폰트 차이를 없앨 수 있다. 캐릭터 중립 기호 세트는 `s06-mood-symbols-*`(heart-flutter, burst-exclamation, curious-swirl, music-notes)와 `s07-combat-ping-*`(danger 등).
- `cozy-cafe-bakery-icons`는 160종(512×512, 클레이/수채화 파스텔, 100~225KB)으로 식당 메뉴·카페 아이템·보상 팝업 아이콘에 바로 맞는 톤이다(미리보기로 단면 케이크 육안 확인).
- 참고(매니페스트만 확인, 개별 다운로드 검증 안 함): `hr6-world-cocktails-sommelier-cellar-icons`(225종, 205px대, 25~60KB) · `hr7-artisan-bakery-cakes-pies-cookies-icons`(225종, 205px대, 40~55KB) — 좀 더 실사풍 회화라 위 두 세트보다 톤 우선순위가 낮다.

### M6.5 적용 방안 (② 3D 소품)

- 이 미니앱은 **앱 WebView가 WebGL을 차단**해 GLB를 런타임에 읽지 않는다(현재 M3~M6.4는 Three.js r160으로 미리 구운 8방향 WebP 아틀라스 + Canvas 2D). 따라서 새 소품은 **런타임 로딩이 아니라 빌드타임 베이크**가 정공법이다: `bake_m3.py`(또는 M6.0 콩이처럼 별도 bake 스크립트)의 소품 목록에 GLB 경로를 추가 → 8방향 등각 투영으로 렌더 → 기존 `m3_atlas_*.webp` 프레임에 추가/교체 → `baseItemId` 매핑(예: `DH01`/`DH02`/`DH03`/`SK01`~`SK03` 대체, 로비·바·헬스장은 신규 장식 아이템 `LOB/DAN` 계열로).
- 소품 10종을 전부 넣어도 원본 GLB 합계 650KiB에 불과하지만, **아틀라스 프레임 추가 용량(방향×프레임 WebP)** 이 실제 비용이다. 8방향×1프레임 소품 1종당 대략 8~25KB(WebP) → 10종 80~250KB 수준으로 예상.
- 연출 매칭: `brass-desk-service-bell`은 체크인 순간 `ding` 사운드(①-6)와, `arc38-disco-mirror-ball-rig`는 댄스홀 저녁 조명·`fever` 사운드(①-7)와 세트로 묶으면 “보이는 것 + 들리는 것”이 맞아떨어진다.
- 우선순위 제안: ① 미러볼·DJ부스(4F) → ② 트로피·스탠드 램프(5F/로비) → ③ 화분·케이크·와인·러닝머신(1~3F) → ④ 프런트 벨·주크박스.

---

## 4. ③ 배경음악(BGM) 1~2곡 (2곡 추천 + 대안 3곡, 전부 다운로드·검증 완료)

공통: **MP3 / 스테레오 / `loop=True`**, 라이선스 **CC0 1.0 Universal**.

| # | 에셋 ID | 이름 | 길이 | 크기(B) | 비트레이트·샘플레이트 | BPM·키 | SHA-256 |
|---:|---|---|---:|---:|---|---|---|
| 1 | `casual-music/festival-morning` | Festival morning | 68.86s | 826,604 | 96 kbps · 48 kHz stereo | 112 · C major | `ef940e3c7dc067f9f83048d1023b60183b7c2cbf87e3ffd1431f6bfe5322ffa2` |
| 2 | `music-cozy-casual/island-resort-ukulele` | Island Resort Ukulele | 63.90s | 1,541,261 | 192 kbps · 44.1 kHz stereo | 110 · – | `1218b970d3918213b08aff793e8354cda71bd2ed70a26d14dfa329e5b5c8c175` |

- URL: `https://openvfx.ai/assets/files/casual-music/festival-morning.mp3` · `https://openvfx.ai/assets/files/music-cozy-casual/island-resort-ukulele.mp3`
- 페이지: `https://openvfx.ai/assets/casual-music/#festival-morning` · `https://openvfx.ai/assets/cozy-and-casual-music/#island-resort-ukulele`

### 기존 BGM과 비교

| 항목 | 기존 `hotel_lobby_bgm_loop.mp3` | ① `festival-morning` | ② `island-resort-ukulele` |
|---|---|---|---|
| 길이 | 75.17s | 68.86s | 63.90s |
| 크기 | 451,532 B | 826,604 B (×1.8) | 1,541,261 B (×3.4) |
| 포맷 | MP3 48 kbps · 24 kHz **모노** | MP3 96 kbps · 48 kHz **스테레오** | MP3 192 kbps · 44.1 kHz **스테레오** |
| 특징 | 자체 생성 75초 보사노브 루프(외부 음원 0) | “Casual music — Cheerful instrumental themes for cozy villages, matching puzzles and celebrations”, C major·112bpm·루프 | “Cozy & casual music — warm acoustic, lo-fi, and playful loops for farming sims, cafes…”, 110bpm·루프 |
| SHA-256 | `72b798ac5f9559a0790dc751c525a45c6f6adeeac69ceef67e362c070d4aa91e` | 위 표 | 위 표 |

### 추천 이유

1. **`casual-music/festival-morning` (아침 호텔 톤, 1순위)** — 69초·C major·112bpm의 “축제의 아침” 밝은 캐주얼 테마. 96kbps 스테레오라 기존 BGM(451KB)보다 1.8배(827KB)로만 늘고, 기존 75초 루프와 길이도 비슷해 `<audio loop>` 교체만으로 바로 비교 청취할 수 있다.
2. **`music-cozy-casual/island-resort-ukulele` (라운지/리조트 톤, 2순위)** — 우쿨렐레 중심의 리조트·호텔 로비 톤. 192kbps 스테레오로 음질 여유가 있고 63.9초 루프. 크기(1.54MB)가 부담되면 96~128kbps 모노로 재인코딩해 반으로 줄일 수 있다.

### ③ 대안 BGM (다운로드·SHA-256·ffprobe 검증 완료)

| 에셋 ID | 이름 | 길이 | 크기(B) | 비트레이트 | BPM | SHA-256(앞 16) |
|---|---|---:|---:|---|---:|---|
| `music-cozy-casual/cozy-cafe-lofi` | Cozy Cafe Lo-Fi | 65.75s | 1,585,774 | 192k 44.1k | 78 | `325524482caad7f3` |
| `wave14-music-cozy-tavern-craft/w14-morning-bakery-oven` | Morning Bakery Oven | 30.77s | 746,302 | 194k 44.1k | 106 | `f79cac89644d6a65` |
| `casual-music/sunshine-rhythm` | Sunshine rhythm | 70.25s | 843,308 | 96k 48k | 96 (D major) | `29696f6b0df1d500` |

### M6.5 적용 방안 (③ BGM)

- 기존 `<audio id="haBgm" src="hotel_lobby_bgm_loop.mp3" loop preload="auto">`(볼륨 0.32, hidden→pause·visible→재개, 음소거 연동) 구조를 그대로 두고 **파일명만 교체**해 A/B 비교하는 게 가장 안전하다. 후보 파일은 아직 `assets/openassets_candidates/`에 넣지 않았으니(브리프 예산은 SFX용), 채택 시 `hotel-architect-project/assets/`에 복사 → `build_m3.py`의 BGM 복사 경로를 바꾸면 된다.
- 응용 아이디어: `festival-morning`을 **아침·낮 BGM**, `cozy-cafe-lofi`(또는 `island-resort-ukulele`)를 **저녁/댄스홀 전 라운지 BGM**으로 시간대 크로스페이드하면 M6.5 “사운드·손맛 강화”와 4F 댄스홀 연출에 바로 붙는다. `w14-morning-bakery-oven`(31초)은 루프가 짧아 2F 식당/카페 전용 짧은 루프로도 좋다.
- 라이선스는 기존 BGM(자체 생성, 외부 음원 0)과 달리 “외부 CC0 음원”이 되므로, `STORE_LISTING_DRAFT`·`QA_300_PERSONAS_REPORT`의 “BGM 권리” 항목에 **OpenVFX Assets(CC0 1.0 Universal) 출처**를 한 줄 갱신해야 한다(크레딧 의무는 없음).

---

## 5. M6.5 반영 순서 제안 (이번 범위 밖 — 다음 단계용)

1. **SFX 연결(가장 작은 변경, 체감 큼)**: `m2_3d_audio.js`의 `AudioFX`를 “오실레이터 7종”에서 “사전 디코드 AudioBuffer + 기존 7개 이름 매핑 + 신규 5개 트리거”로 교체. `build_m3.py`에 SFX 복사 블록 추가. `m2_3d_audio.js`만 만지므로 저장 스키마·경제·아틀라스 영향 0.
2. **사운드 트리거 배선**: `m62StartFever → fever`, `grantRewards64 → questDone`, 감정 배지 표시 → `emoteHeart/Angry/Bomb`, 체크인 → `ding`.
3. **소품 베이크**: 4F 미러볼·DJ부스(2종)부터 8방향 아틀라스 프레임 추가 → 스크린샷·겹침 QA.
4. **BGM A/B**: `festival-morning` 먼저 교체해 실기기(SM-S918N WebView)에서 루프 이음·용량·발열 확인 후 최종 선택.
5. **검증**: 기존 `tests/m64_topfloors_and_quests_qa.py` 회귀 + 사운드 호출 스파이(재생 횟수) 확인, 저장값 131키 바이트 보존 확인.

---

## 6. 검증 원문·재현 수단

- 다운로드 SFX 검증: `sha256sum hotel-architect-project/assets/openassets_candidates/*.wav` 결과 전부 라이브 매니페스트 `sha256`과 일치. `ffprobe` 전 파일 `pcm_s16le, 44100 Hz, 2ch`. `ffmpeg -v error -i <f> -f null -` 종료코드 0.
- SFX 음량(`volumedetect`): mean/max — click-soft-pluck −19.1/−1.0 dB · bubble-pop-cute −12.8/−1.0 · register-drawer-ding −17.2/−1.0 · level-up-marimba −16.4/−1.0 · quest-complete-harp −15.0/−1.0 · counter-bell-tap −15.4/−1.0 · powerup-spark-rise −14.1/−1.0 · heart-blip −13.3/−1.0 · error-soft-bonk −12.9/−1.0 · balloon-pop-snap −18.0/−1.0.
- 3D 소품: 10종+대안 8종 전부 다운로드 후 `glTF` 매직 v2·JSON 청크 파싱·`sha256`·`bytes` 일치 확인. 애니메이션 0, 노드 1.
- BGM: `casual-music/festival-morning`(68.81s 실측·96kbps·48kHz stereo), `island-resort-ukulele`(63.90s·192kbps·44.1kHz stereo) + 대안 3곡 — 디코드 종료코드 0, SHA-256 일치.
- PNG: IHDR 256×256/512×512, color type 6(RGBA, 알파 있음), SHA-256 일치.
- 라이브 매니페스트 스냅샷·원본 메타데이터는 작업 중 임시 폴더에서만 사용했고 프로젝트에는 넣지 않았다.

## 7. 산출물

- `hotel-architect-project/assets/openassets_candidates/` — 추천 SFX 10종 WAV(합계 1,296,344 B) + `openassets_m65_candidates.json`(SFX·소품·아이콘·BGM·대안 전부의 ID·용도·URL·sha256·라이선스 메타데이터, 46,767 B)
- `hotel-architect-project/data/openassets_m65_picks.md` — 본 보고서

## 8. 한계·주의

- **청취 테스트는 하지 않았다**(이 환경에 오디오 출력 없음). 음색 성격은 에셋 이름·설명·태그와 측정값(길이·음량·디코드) 근거이며, M6.5 반영 전 실기기에서 10종을 한 번은 들어 보고 `gain`을 미세 조정할 것을 권한다.
- 3D 소품은 **GLB 구조 검증 + preview webp 육안 확인**까지이며 Three.js 렌더·아틀라스 베이크는 하지 않았다(미니앱 빌드 미수정 원칙).
- 저장소 카탈로그(3,690팩)에는 있으나 라이브에서 404인 팩이 있어, 이후 자동 탐색 스크립트를 만들 때는 반드시 **라이브 매니페스트(`https://openvfx.ai/assets/<pack>/index.json`) 존재 + 파일 URL 200**을 먼저 확인해야 한다.
- 라이선스는 CC0 1.0 Universal(상업 이용·수정·재배포 가능, 출처 표기 의무 없음)이며, Ant Games의 게임/로고/상표는 라이선스 범위 밖이다. 파일 자체는 “있는 그대로(as-is)” 제공된다.
