# 나홀로 도시 키우기 (`city-v2`) — 개발 안내

피클 미니앱 **「나홀로 도시 키우기」**(호텔 키우기 2단계 · 5개 산업 구역 도시 경영)의 별도 개발 브랜치입니다.
**현재 빌드: `BUILD=M6.9.16`** — `hotel-architect-project/city_v2/dist/index.html` (2,231,398B · md5 `afc55fc521d34ac549b90f932082a117` · sha256 `177ef54fafa46a5c975e397522c5a863f82044c93f33481fb2c519f62c8c6167` · 단일 HTML · 사전 렌더 3D 아틀라스 data URI 내장 · 실시간 WebGL 0)

> ⚠️ **1호점(`main`)과 완전히 분리된 orphan 브랜치입니다.**
> 이 브랜치의 커밋·파일은 1호점 「나홀로 호텔 키우기」 `main` 브랜치와 히스토리·파일을 공유하지 않습니다.
> 1호점 `main` 브랜치, 1호점 릴리스(`v6.7.x` 등), 1호점 소스·아틀라스·저장값은 **절대 건드리지 않습니다.**

## 바로 실행

- **단일 파일**: `hotel-architect-project/city_v2/dist/index.html` — 브라우저에서 열면 그대로 실행됩니다 (1× 일반 빌드 · 검수용 배속 버튼 없음).
- **릴리스 ZIP**: GitHub Release [`city-v2-m6916`](https://github.com/kdmgogogo999-lab/hotel-architect/releases/tag/city-v2-m6916) → `city-v2-m6916-runnable.zip`
  (압축을 풀고 `index.html`을 열면 실행 · `README.md` 동봉 · 크기·sha256은 릴리스 노트에 기록)
- 이전 릴리스: [`city-v2-m6915`](https://github.com/kdmgogogo999-lab/hotel-architect/releases/tag/city-v2-m6915) (M6.9.15) · [`city-v2-m690`](https://github.com/kdmgogogo999-lab/hotel-architect/releases/tag/city-v2-m690) (M6.9.0)

## 이 브랜치에 담긴 것

| 경로 | 내용 |
|---|---|
| `hotel-architect-project/city_v2/src/` | 소스 — `city_m680.js` · `city_m680.css` · 아틀라스 WebP + 메타 JSON (m682·m684·m686·m688·m691·m695 재질·m698/m6915 작업자·m6916 실내 8셀 rooms) |
| `hotel-architect-project/city_v2/dist/index.html` | 배포 빌드 단일 파일 (`BUILD=M6.9.16`) |
| `hotel-architect-project/city_v2/build_city.py` | 결정적 빌드 스크립트 (아틀라스·재질·작업자 data URI 내장, sha256 재현 확인) |
| `hotel-architect-project/city_v2/bake/` · `bake_m68*_city.py` · `bake_m691_city.py` · `bake_m695_materials.py` · `bake_m698_workers.py` · `bake/bake_m6915_workers.py` · `bake_m6916_rooms.py` · `city_m*_sources.json` | 3D 아틀라스·재질·작업자 모션 베이크 하네스·스크립트·CC0 출처 목록 |
| `hotel-architect-project/city_v2/qa_m680.py` ~ `qa_m690.py` · `qa_m6916.py` · `qa_m6916_quick.py` · `qa_300_round1/` · `qa/*.json` | QA 스위트와 리포트. M6.9.16 검수 스크립트는 `qa_m6916.py` · `qa_m6916_quick.py`. M6.9.1~M6.9.15 검수 스크립트는 `qa_300_round1/` (`qa_m6915_business.py` · `qa_m6915_ux_server.py` · `qa_m6915_atomic.py` · `qa_m6915_network.py` · `qa_m6915_mobile.py` · `qa_m6915_legacy*.py` · `qa_speed_m6915.py` · `build_qa10_m6915.py` 등) |
| `hotel-architect-project/city_v2/README.md` · `M686~M690_NOTES.md` · `M699_NOTES.md` · `M6910_NOTES.md` · `M6915_NOTES.md` · `M6916_NOTES.md` · `CITY_REALISM_PLAN.md` | 버전별 개발 노트 (최신 M6.9.16은 `M6916_NOTES.md`, M6.9.1~9는 `M699_NOTES.md`) |
| `hotel-architect-project/city_v2/screenshots/` | M6.9.15 검수 스크린샷 (`m6915_overview.png` · `m6915_zones_active.png` · `m6915_server_game_bank.png` · `m6915_verify.json`) + M6.9.16 (`m6916_overview_chip_fixed.png` · `m6916_soft_realistic_meeting.png` · `m6916_game_realistic_meeting.png` · `m6916_bank_layout.png` · `m6916_verify.json`) |
| `hotel-architect-project/m671_city_meta.json` · `m671_city_atlas.webp` · `m671_alive_atlas.webp` | `build_city.py`가 읽는 1호점 M6.7.1 아틀라스 3종 — 빌드 재현용 읽기 전용 입력 (`main`과 동일한 바이트) |
| `hotel-architect-project/assets/openassets_zones345/00_zones345_picks_sheet.webp` | 3~5구역 구현 참고 시트 1장 (CC0 OpenAssets 선별) |

## 빌드 · QA

```bash
python3 hotel-architect-project/city_v2/build_city.py   # → city_v2/dist/index.html (결정적 빌드 · sha256 177ef54f… 재현 확인)
# M6.9.16 검수 (Chromium=Playwright, WebGL 비활성 · 로컬 HTTP 서버)
python3 hotel-architect-project/city_v2/qa_m6916_quick.py   # 부팅·평면 렌더·회의 상태머신·은행 규칙·구세이브 회귀
python3 hotel-architect-project/city_v2/qa_m6916.py        # 손그림 평면·회의 왕복·P2 3건·은행 대출 규칙·구세이브 호환 상세
# M6.9.15 검수
python3 hotel-architect-project/city_v2/qa_300_round1/qa_m6915_business.py   # 5구역 수익·게임 신작·은행·공장→무역·저장 롤백
python3 hotel-architect-project/city_v2/qa_300_round1/qa_m6915_ux_server.py  # 서버실 +10칸·판매 상한·수납 합계·작업자 496프레임
python3 hotel-architect-project/city_v2/qa_300_round1/run_resumable.py --out <report> --n 100 && python3 .../score_round.py <report>   # 300회 모의플레이
```

- `build_city.py`는 `city_v2/src/`와 `hotel-architect-project/m671_*`만 읽습니다 (`../m671_*` 상대 경로). 1호점 소스·저장값은 읽지 않습니다.
- QA 스위트는 `--disable-webgl` Chromium(Playwright)으로 실행하며, 실행 환경에 따라 브라우저·스크린샷 경로가 필요합니다.
- `build_qa10_m6915.py`는 일반 빌드(M6.9.15 · sha256 `734ab534…`)에 검수 전용 **10×/1× 배속 버튼**을 덧붙이는 개인 테스트 전용 스크립트입니다. 배포 일반 빌드에는 배속 버튼·치트 UI가 없습니다.

## M6.9.16 요약 (2호점 「나홀로 도시 키우기」 — 현실 오피스 · 회의실 왕복 · P2 3건)

- **복도 제거·오픈 오피스**: 소프트·게임 구역을 3×3 오픈 오피스(좌상 사무실·중우 탕비실·좌하 휴게실 + 확장 6칸) + 하단 가로 긴 유리 회의실 평면으로 재구성. 파란 `+` 복도 연장 슬롯은 사무·은행 구역에서 숨김(복도 강제 없음).
- **현실 톤(뮤즈 #687)**: 네온·사이버펑크 톤 제거 — 웜화이트/연회색 벽, 그레이 카펫(소프트)·밝은 오크(게임)·밝은 석재(은행), 중성 베이스 70/포인트 20/강조 10.
- **실내 아틀라스 8셀 신규**: `src/city_m6916_rooms_atlas.webp` (1,536×320, 192×320 셀 8종, 앵커 96×256) — `rm_office_soft`·`rm_pantry`·`rm_lounge`·`rm_meeting`·`rm_bank_counter`·`rm_bank_vip`·`rm_bank_deposit`·`rm_bank_loan`. 베이크 스크립트 `bake_m6916_rooms.py`.
- **회의실 왕복 상태머신**: 착석 직원 2~3명이 18~28초 주기로 회의실(또는 탕비실·휴게실, 35%)로 걸어가 회의(3~6초, 말풍선 "일정 체크"·"기획 OK!"·"버그 회의"·"밸런스 논의" 등, 완료 시 30초 개발 속도 +6%) 후 자기 책상으로 복귀. 회의 중 처리량 이중 계산 0, 저장 스키마 불변(reload 시 자리에서 재개). 게임회사(4구역)도 일반 직원 대상 동일 왕복.
- **P2 3건**: ① 청결도 칩 canvas y 118 (구역 레일 아래 68px — 가림 해소) ② 건설 시트에서 연속 건설 시 슬롯 즉시 갱신(시트 유지) ③ 캔버스 말풍선 `대기 N건` ↔ 하단 칩 `병목 N건 · 보기` 용어 분리.
- **은행**: 왼쪽 세로 긴 창구 + 오른쪽 VIP·예금상담·대출/카드 상담 평면, `"✅ 가진 돈만큼 대출 가능 N원"` 배지, 예금 원금을 넘는 대출 비중 선택 불가(원자적 보존).
- **QA(2027-01-02, 384×824 Chromium · WebGL 비활성)**: 부팅 콘솔/페이지 오류 0 · `diag.errors` 0 · rooms 아틀라스 8키 ready · 회의 sit 진입(소프트 10.25s·게임 16.0s) 후 복귀 seated 완료 · P2 3건 PASS · 은행 규칙 문구/대출 시트 확인 · 구 세이브 호환. 상세 `screenshots/m6916_verify.json` · `M6916_NOTES.md`.
- **비공개 테스트 미니앱** `ef786345-a6e2-45ce-86ff-b2cca39eed54` 배포(테스트 제목 유지, 2,231,410B · md5 `c178045eea6808f988cea5b8f7a4f632`).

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
