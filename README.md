# 나홀로 도시 키우기 (`city-v2`) — 개발 안내

피클 미니앱 **「나홀로 도시 키우기」**(호텔 키우기 2단계 · 5개 산업 구역 도시 경영)의 별도 개발 브랜치입니다.
**현재 빌드: `BUILD=M6.9.0`** — `hotel-architect-project/city_v2/dist/index.html` (884,539B · md5 `1d795a2e560440cabe192aea25da286e` · 단일 HTML · 사전 렌더 3D 아틀라스 6종 내장 · 실시간 WebGL 0)

> ⚠️ **1호점(`main`)과 완전히 분리된 orphan 브랜치입니다.**
> 이 브랜치의 커밋·파일은 1호점 「나홀로 호텔 키우기」 `main` 브랜치와 히스토리·파일을 공유하지 않습니다.
> 1호점 `main` 브랜치, 1호점 릴리스(`v6.7.x` 등), 1호점 소스·아틀라스·저장값은 **절대 건드리지 않습니다.**

## 바로 실행

- **단일 파일**: `hotel-architect-project/city_v2/dist/index.html` — 브라우저에서 열면 그대로 실행됩니다.
- **릴리스 ZIP**: GitHub Release [`city-v2-m690`](https://github.com/kdmgogogo999-lab/hotel-architect/releases/tag/city-v2-m690) → `city-v2-m690-runnable.zip`
  (압축을 풀고 `index.html`을 열면 실행 · `README.md` 동봉 · 크기·sha256은 릴리스 노트에 기록)

## 이 브랜치에 담긴 것

| 경로 | 내용 |
|---|---|
| `hotel-architect-project/city_v2/src/` | 소스 — `city_m680.js`(369,375B) · `city_m680.css`(28,249B) · 아틀라스 4종 WebP + 메타 JSON(m682·m684·m686·m688) |
| `hotel-architect-project/city_v2/dist/index.html` | 배포 빌드 단일 파일 (`BUILD=M6.9.0`) |
| `hotel-architect-project/city_v2/build_city.py` | 결정적 빌드 스크립트 (아틀라스 6종 data URI 내장) |
| `hotel-architect-project/city_v2/bake/` · `bake_m68*_city.py` · `city_m68*_atlas_sources.json` | 3D 아틀라스 베이크 하네스·스크립트·소스 목록 |
| `hotel-architect-project/city_v2/qa_m680.py` ~ `qa_m690.py` · `qa/*.json` | M6.8.0~M6.9.0 QA 스위트와 최신 QA 리포트 |
| `hotel-architect-project/city_v2/qa_300_round1/` | 300게임일 시뮬레이션 라운드1 스크립트(`sim_agent.js`·`runner.py`·`runner_common.py`·`coverage.py`). 진행 중단 상태 — 세션 출력 JSON·캐시는 제외 |
| `hotel-architect-project/city_v2/README.md` · `M686~M690_NOTES.md` | 버전별 개발 노트 (최신 M6.9.0은 `M690_NOTES.md`) |
| `hotel-architect-project/m671_city_meta.json` · `m671_city_atlas.webp` · `m671_alive_atlas.webp` | `build_city.py`가 읽는 1호점 M6.7.1 아틀라스 3종 — 빌드 재현용 읽기 전용 입력 (`main`과 동일한 바이트) |
| `hotel-architect-project/assets/openassets_zones345/00_zones345_picks_sheet.webp` | 3~5구역 구현 참고 시트 1장 (CC0 OpenAssets 선별) |

## 빌드 · QA

```bash
python3 hotel-architect-project/city_v2/build_city.py   # → city_v2/dist/index.html (결정적 빌드 · md5 1d795a2e560440cabe192aea25da286e 재현 확인)
python3 hotel-architect-project/city_v2/qa_m690.py      # M6.9.0 S0~S3 + 스크린샷 3장 + 회귀 qa_m689
```

- `build_city.py`는 `city_v2/src/`와 `hotel-architect-project/m671_*`만 읽습니다 (`../m671_*` 상대 경로). 1호점 소스·저장값은 읽지 않습니다.
- QA 스위트는 `--disable-webgl` Chromium(Playwright)으로 실행하며, 실행 환경에 따라 브라우저·스크린샷 경로가 필요합니다.

## M6.9.0 요약 (2호점 「나홀로 도시 키우기」)

- **소프트회사 프로젝트 출시 루프**: `📝 기획 중 → 💻 개발 중(완성도 0→100%) → 🐛 버그 잡는 중 → ⭐ 출시 리뷰! → 📈 판매 중` 반복. 하단 2줄 프로젝트 상태 바(`#pjBar`)·미니 판매 그래프. 1구역 로봇공장은 기존 박스·자동 트럭 100% 유지.
- **직원 역할 5종**: 💻 프로그래머 · 🎨 디자이너 · 🎵 사운드 · 💡 기획자 · 🛡️ QA/마케팅. 4색 개발 구슬·버그 탭 보너스·출시 리뷰 4점수/별점/히트작.
- **직원 드래프트**: 빈 책상 탭 → 후보 3명(서로 다른 역할·등급 일반/숙련/에이스·4스탯·추천 태그) → 리롤(첫 1회 무료, 이후 1,000원) → 단일 저장 커밋 영입.
- `city.v1.*` 저장 스키마 불변(새 localStorage 키 0), 실시간 WebGL 0 유지. 상세는 `hotel-architect-project/city_v2/M690_NOTES.md`.

## 팀 협업 규칙 (GPT · 뮤즈 · 서브에이전트 공통)

1. **2호점 수정은 이 `city-v2` 브랜치에서 작업**하고, 공유가 필요하면 `city-v2`를 base로 한 PR을 올립니다.
2. **1호점 `main` 대상 PR·머지·직접 push 금지.** 1호점(`나홀로 호텔 키우기`)은 별도 `main` 작업 스트림에서만 다룹니다.
3. 빌드 산출물 `city_v2/dist/index.html`은 `build_city.py`로만 갱신하고, 해당 단계 QA 통과 후 커밋합니다.
4. 커밋·PR 전 클린 스캔: 토큰·이메일·전화번호 등 개인정보, 실제 저장값 스냅샷, `__pycache__`, 임시 QA 세션 출력(`qa_300_round1/sessions_*.json` 등)은 올리지 않습니다.
5. 릴리스 태그는 `city-v2-m<빌드>` 형식으로 `city-v2` 브랜치에만 붙이고, 1호점 릴리스의 **Latest** 를 덮어쓰지 않도록 `--latest=false`로 올립니다.
