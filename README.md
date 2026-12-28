# 몽글몽글 호텔 아키텍트

피클 미니앱으로 만든 2.5D 아이소메트릭 호텔 경영 게임입니다.
사전 렌더링한 3D 스프라이트 아틀라스를 Canvas 2D로 그려 WebGL 없이 동작합니다.

- **현재 빌드: `BUILD=M5.7`** (페이지 끝 `data-build-end="M5.7"`)
- 미니앱 id: `e087ab6f-3c6d-45a4-9a25-108b85a9c105`
- 브랜드: `© 2026 DM소프트 · K.D.M`

## 조작법

- **1손가락 드래그/탭**: 화면 이동(손 도구) 또는 설치 고스트 이동
- **2손가락 드래그/핀치**: 카메라 이동·확대/축소 (설치 중에도 카메라만 움직임)
- **단발 확정형 설치**: 도구(벽·문·바닥·철거·가구·구역·프리셋)를 고르면 고스트 1개만 표시되고,
  하단의 **`✅ 확정`** 을 눌러야 설치됩니다. **`✕ 취소`** 는 차감 없이 고스트만 닫습니다.
  - 기본은 한 번 설치하면 자동으로 손 도구(`pan`)로 돌아갑니다.
  - **`🔁 연속`** 을 직접 켠 경우에만 확정 후 도구가 유지됩니다(도구·탭 변경 시 OFF).
- **`↩ 되돌리기`**: 확정 직후 5초 동안 화면 하단 토스트의 버튼으로 직전 변경 1스텝을 되돌립니다.
- **화면 가장자리 자동 팬**: 고스트를 가장자리 40px 안으로 끌면 최대 200px/s 로 화면이 따라 움직입니다.
- **우측 툴바**: 확대/축소/호텔(중앙)/템플릿/타이틀/확장/점검/라벨(이름표 ON·OFF, 기본 OFF)
- **상단**: 건설·구역·가구·직원·운영 탭, 배속(1x·2x·3x), 목표 칩
- **첫 플레이**: 작은 고시원 스타터와 지배인 `몽실` 스토리 튜토리얼(1/5~5/5)로 시작합니다.
  운영 탭에서 빈 부지·새 게임을 고를 수 있습니다.

## 디렉터리 구조

```text
.
├─ README.md                현재 상태 · 조작법 · 구조 · 테스트
├─ build_m3.py              페이지 빌드 스크립트 (부품 → 단일 index.html)
├─ m15_style.css / m15_part*.js   시뮬레이션 코어 · 기본 UI
├─ m2_parts/                빌드에 주입되는 기능 부품
│  ├─ m3_view.js            2.5D 아이소메트릭 렌더러(캔버스·라벨·말풍선)
│  ├─ m3_ui_extra.js        부트 · 진단 · 가이드
│  ├─ m3_style_extra.css    전체 확장 CSS
│  ├─ m15~m56_extras.js     마일스톤별 기능 패치(M3.4 ~ M5.6, 마지막에 m56)
│  └─ m3_33_toolbar.js      도크 툴바
├─ tests/                   Playwright 헤드리스 QA (WebGL 차단 · 384×824)
│  ├─ m57_team_fixes_qa.py  이번 M5.7 검증 (P0·P1·UX · 스크린샷)
│  ├─ m56_single_confirm_qa.py · m55_corridor_connect_qa.py  회귀
│  ├─ verify_m1.py          시뮬레이션 코어 계약 (18항목)
│  └─ m42_overlap_audit.py  전 화면 UI 겹침·잘림 감사 (173상태)
├─ data/                    QA 리포트(JSON) · 팀 검수 자료
├─ screenshots/             QA · 팀 검증 스크린샷
├─ m3_meta.json             스프라이트 아틀라스 메타데이터
├─ assets/ · vendor/        정적 자산
└─ M*_NOTES.md              마일스톤별 작업 노트 (최신: M5_7_NOTES.md)
```

## 빌드

```bash
python3 build_m3.py
```

빌드 결과는 `../mini-apps/hotel-tycoon/index.html` 로 쓰이며, 같은 폴더의 아틀라스(`m3_atlas_*.webp`)와
BGM(`hotel_lobby_bgm_loop.mp3`)을 함께 사용합니다. 빌드 스크립트는 작업 환경에 맞춰진 입력 경로를
사용하므로 저장소만 clone 한 곳에서는 페이지 빌드 대신 아래 테스트를 실행 중인 빌드에 대해 돌려 확인합니다.

## 테스트

준비: Python 3 + Playwright(Chromium). 테스트는 헤드리스 Chromium을 WebGL 차단 상태로 띄워
`384×824`(및 일부 `384×369`)에서 실행하며, 빌드된 페이지가 `../mini-apps/hotel-tycoon/`에 있어야 합니다.

```bash
# M5.7 팀 검수 반영 (P0 2건 · P1 2건 · UX 스크린샷)
python3 tests/m57_team_fixes_qa.py

# 회귀
python3 tests/m56_single_confirm_qa.py
python3 tests/m55_corridor_connect_qa.py
python3 tests/verify_m1.py
python3 tests/m42_overlap_audit.py
```

각 스크립트는 `data/` 에 JSON 리포트를 남기고 마지막 줄에 `[ALL PASS]` 를 출력합니다.
스크린샷은 `screenshots/` 에 저장됩니다.
