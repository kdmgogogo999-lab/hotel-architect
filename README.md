# 나홀로 도시 키우기 (`city-v2`) — 개발 안내

피클 미니앱 **「나홀로 도시 키우기」**(호텔 키우기 2단계 · 5개 산업 구역 도시 경영)의 별도 개발 브랜치입니다.
**현재 빌드: `BUILD=M6.9.15`** — `hotel-architect-project/city_v2/dist/index.html` (2,136,434B · md5 `298363b02953506ed6942d161f5fb556` · sha256 `734ab534351327f73aed3dc68ae2e52d714d6418626858e7e575e6cf41f31d95` · 단일 HTML · 사전 렌더 3D 아틀라스 data URI 내장 · 실시간 WebGL 0)

> ⚠️ **1호점(`main`)과 완전히 분리된 orphan 브랜치입니다.**
> 이 브랜치의 커밋·파일은 1호점 「나홀로 호텔 키우기」 `main` 브랜치와 히스토리·파일을 공유하지 않습니다.
> 1호점 `main` 브랜치, 1호점 릴리스(`v6.7.x` 등), 1호점 소스·아틀라스·저장값은 **절대 건드리지 않습니다.**

## 바로 실행

- **단일 파일**: `hotel-architect-project/city_v2/dist/index.html` — 브라우저에서 열면 그대로 실행됩니다 (1× 일반 빌드 · 검수용 배속 버튼 없음).
- **릴리스 ZIP**: GitHub Release [`city-v2-m6915`](https://github.com/kdmgogogo999-lab/hotel-architect/releases/tag/city-v2-m6915) → `city-v2-m6915-runnable.zip`
  (압축을 풀고 `index.html`을 열면 실행 · `README.md` 동봉 · 크기·sha256은 릴리스 노트에 기록)
- 이전 릴리스: [`city-v2-m690`](https://github.com/kdmgogogo999-lab/hotel-architect/releases/tag/city-v2-m690) (M6.9.0)

## 이 브랜치에 담긴 것

| 경로 | 내용 |
|---|---|
| `hotel-architect-project/city_v2/src/` | 소스 — `city_m680.js` · `city_m680.css` · 아틀라스 WebP + 메타 JSON (m682·m684·m686·m688·m691·m695 재질·m698/m6915 작업자) |
| `hotel-architect-project/city_v2/dist/index.html` | 배포 빌드 단일 파일 (`BUILD=M6.9.15`) |
| `hotel-architect-project/city_v2/build_city.py` | 결정적 빌드 스크립트 (아틀라스·재질·작업자 data URI 내장, sha256 재현 확인) |
| `hotel-architect-project/city_v2/bake/` · `bake_m68*_city.py` · `bake_m691_city.py` · `bake_m695_materials.py` · `bake_m698_workers.py` · `bake/bake_m6915_workers.py` · `city_m*_sources.json` | 3D 아틀라스·재질·작업자 모션 베이크 하네스·스크립트·CC0 출처 목록 |
| `hotel-architect-project/city_v2/qa_m680.py` ~ `qa_m690.py` · `qa_300_round1/` · `qa/*.json` | QA 스위트와 리포트. M6.9.1~M6.9.15 검수 스크립트는 `qa_300_round1/` (`qa_m6915_business.py` · `qa_m6915_ux_server.py` · `qa_m6915_atomic.py` · `qa_m6915_network.py` · `qa_m6915_mobile.py` · `qa_m6915_legacy*.py` · `qa_speed_m6915.py` · `build_qa10_m6915.py` 등) |
| `hotel-architect-project/city_v2/README.md` · `M686~M690_NOTES.md` · `M699_NOTES.md` · `M6910_NOTES.md` · `M6915_NOTES.md` · `CITY_REALISM_PLAN.md` | 버전별 개발 노트 (최신 M6.9.15는 `M6915_NOTES.md`, M6.9.1~9는 `M699_NOTES.md`) |
| `hotel-architect-project/city_v2/screenshots/` | M6.9.15 직접 실행 검수 스크린샷 (`m6915_overview.png` · `m6915_zones_active.png` · `m6915_server_game_bank.png` · `m6915_verify.json`) |
| `hotel-architect-project/m671_city_meta.json` · `m671_city_atlas.webp` · `m671_alive_atlas.webp` | `build_city.py`가 읽는 1호점 M6.7.1 아틀라스 3종 — 빌드 재현용 읽기 전용 입력 (`main`과 동일한 바이트) |
| `hotel-architect-project/assets/openassets_zones345/00_zones345_picks_sheet.webp` | 3~5구역 구현 참고 시트 1장 (CC0 OpenAssets 선별) |

## 빌드 · QA

```bash
python3 hotel-architect-project/city_v2/build_city.py   # → city_v2/dist/index.html (결정적 빌드 · sha256 734ab534… 재현 확인)
# M6.9.15 검수 (Chromium=Playwright, WebGL 비활성 · 로컬 HTTP 서버)
python3 hotel-architect-project/city_v2/qa_300_round1/qa_m6915_business.py   # 5구역 수익·게임 신작·은행·공장→무역·저장 롤백
python3 hotel-architect-project/city_v2/qa_300_round1/qa_m6915_ux_server.py  # 서버실 +10칸·판매 상한·수납 합계·작업자 496프레임
python3 hotel-architect-project/city_v2/qa_300_round1/run_resumable.py --out <report> --n 100 && python3 .../score_round.py <report>   # 300회 모의플레이
```

- `build_city.py`는 `city_v2/src/`와 `hotel-architect-project/m671_*`만 읽습니다 (`../m671_*` 상대 경로). 1호점 소스·저장값은 읽지 않습니다.
- QA 스위트는 `--disable-webgl` Chromium(Playwright)으로 실행하며, 실행 환경에 따라 브라우저·스크린샷 경로가 필요합니다.
- `build_qa10_m6915.py`는 일반 빌드(sha256 `734ab534…`)에 검수 전용 **10×/1× 배속 버튼**을 덧붙이는 개인 테스트 전용 스크립트입니다. 배포 일반 빌드에는 배속 버튼·치트 UI가 없습니다.

## M6.9.15 요약 (2호점 「나홀로 도시 키우기」)

- **M6.9.10 복구 기반**: 일반판 1배속과 검수판(1×/10×) 분리. 기존 `city.v1.state` 및 호텔 네임스페이스 보호.
- **시설·서버**: 시설 추가 버튼, 직접 서버 관리, 빈 자리 없음 → 추천 통로 확장(300원), 서버실 건설 +10칸(총 30칸)·레벨업 +4칸 실제 판매 상한(1,200→1,800원/틱).
- **게임 개발실**: 작업 → 신작 출시 → 이용 고객 일부가 디지털 구매. 캠페인 24명, 실구매 수익과 이용료 별도, 플랫폼비 15%.
- **은행**: 고객 예금 원금은 회사 잔액에 미포함. 창구→예금, 금고→보유 한도, 대출·투자 본부→가상 순이자. 대출 목표 30/50/70%, 준비금·충당금 수치 제공.
- **저장 안전**: 새 원장도 기존 상태에 통합. 저장 실패 시 정산과 회사 현금 동시 원복(16개 조작×4모드 = 64/64).
- **표시·연출**: 실제 양수 입금은 구역별 합산 표시, 중복 텍스트·잘못된 트럭 겹침 제거. 컨베이어는 공장만(M6.9.10). Quaternius CC0 동작 496프레임, MakeHuman CC0 머리 기반 작업자.
- **검수**: 내부 객관 QA **98/100 통과**(300회 모의플레이 story 97.81 · quality 100.00 · critic 97.04, 치명 오류 0). 사진 수준 실사·Android 실기기 FPS/발열/소리는 미확인.
- **이 브랜치에서의 직접 검수(2027-01-02)**: 빌드 재현 sha256 일치 · 384×824 Chromium 부팅 콘솔/페이지 오류 **0** · `qa_m6915_business.py`·`qa_m6915_ux_server.py` ALL PASS · 5구역 수익·게임 신작 디지털 판매·은행 순이자·공장→무역 정산 균형 확인. 상세는 `hotel-architect-project/city_v2/screenshots/m6915_verify.json`과 `M6915_NOTES.md`.

## 팀 협업 규칙 (GPT · 뮤즈 · 서브에이전트 공통)

1. **2호점 수정은 이 `city-v2` 브랜치에서 작업**하고, 공유가 필요하면 `city-v2`를 base로 한 PR을 올립니다.
2. **1호점 `main` 대상 PR·머지·직접 push 금지.** 1호점(`나홀로 호텔 키우기`)은 별도 `main` 작업 스트림에서만 다룹니다.
3. 빌드 산출물 `city_v2/dist/index.html`은 `build_city.py`로만 갱신하고, 해당 단계 QA 통과 후 커밋합니다.
4. 커밋·PR 전 클린 스캔: 토큰·이메일·전화번호 등 개인정보, 실제 저장값 스냅샷, `__pycache__`, 임시 QA 세션 출력(`qa_300_round1/sessions_*.json` 등)은 올리지 않습니다.
5. 릴리스 태그는 `city-v2-m<빌드>` 형식으로 `city-v2` 브랜치에만 붙이고, 1호점 릴리스의 **Latest** 를 덮어쓰지 않도록 `--latest=false`로 올립니다.
