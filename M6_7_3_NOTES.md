# M6.7.3 — 「나홀로 호텔 키우기」 인게임 `🆕 업데이트 소식` 공지 팝업 (스토어 1호점 전용)

- 요청: 동명님 `#17627`·`#17632` ("응 넣어줘") — 피클 미니앱 스토어에 별도 업데이트 노트 칸이 없어, 게임 안에서 바뀐 점을 바로 볼 수 있는 `🆕 업데이트 소식` 팝업을 추가.
- 대상: 1호점 호텔(스토어 배포판). `city_v2/`·`data/expert_90_rubric.md` 는 건드리지 않음.
- 유지: `CITY_PUBLIC_ENABLED = false` · 타이틀 저장 안내 `💾 원활한 게임 저장을 위해 미니앱에 받아서 플레이하세요` · 저장 키 `ha_*` 불변 · `BUILD=M6.7.3`.

## 변경 — `m2_parts/m673_patch_notes.js` (신규, `build_m3.py` 마지막에 주입)
| 항목 | 내용 |
|---|---|
| 타이틀 칩 버튼 | `#m673NotesBtn` — `.m34-intro-card` 우측 상단 모서리(absolute · flex 흐름 밖 → 기존 배치 무변화) · `🆕 업데이트 소식` · 크림/우드 칩(`font-size:10.5px`, 높이 24px) · `DM소프트` 옆(간격 22px) · 타이틀/`👀 게임 미리보기`/`💾 저장 안내`/`© 2026 DM소프트` 등과 **겹침 0px** |
| 공지 팝업 | `#m673NotesModal` — 크림/우드 톤 카드(340px · 라운드 24px · 세이지/우드 테두리) · 순수 click 즉시(트랜지션 0ms) · `position:fixed; inset:0; z-index:10100` · 최신 버전부터 · 목록만 내부 스크롤 |
| 소식 | **v6.7.3**(최신 배지) `🆕 업데이트 소식 창 추가` · **v6.7.2** `🧳 투숙객 북적북적 2.39배! (5F 스카이라운지 9배!)` · `🧾 소모품·시설 유지비 균형 반영` · `📊 댄스홀·스카이라운지 정산 복구` · **v6.7.1** `💾 원활한 저장을 위한 앱 다운로드 안내 추가` · **v6.6.5** `🎯 5단계 목표 조건 개선` · `🎁 무료 직원 지급 오류 수정` |
| 닫기 | `[닫기]` 버튼(44px) · 배경(딤) 탭 · `✕` · Escape · 타이틀이 닫히면 자동 닫힘 |
| 격리 | hidden 일 때 `display:none` · localStorage/sessionStorage 접촉 0 · 시작/이어하기·더블탭 시작·`👀 게임 미리보기` 무간섭 · 미공개(숨김) 모드 이름은 어떤 형태로도 미노출(팝업 문구에 해당 단어 0) |
| 공개 API | `window.__HA_M673__` (open·close·isOpen·notes·versions·stats·lastCloseBy …) |

- `build_m3.py`: `m673_patch_notes.js` 주입 · `BUILD=M6.7.3`(진단 배지·data-build-end·`__HA_DIAG__.build`) · `m3_ui_extra.js`·`m3_view.js` BUILD 태그 동기화.
- 문구 참고: 계획서의 "5F 루프탑"은 게임 내 정식 명칭에 맞춰 **`5F 스카이라운지`** 로 적었습니다(같은 줄의 `스카이라운지 정산 복구`와 통일).

## QA — `tests/m673_patch_notes_qa.py` S0~S4 ALL PASS
- **S0 정적**: `BUILD=M6.7.3`·`data-build-end="M6.7.3"` · 파트 주입 · 버전 순서(v6.7.3→v6.7.2→v6.7.1→v6.6.5) · 저장 API 무접촉 · 트랜지션/애니메이션 0 · 스포일러 0 · `CITY_PUBLIC_ENABLED = false` · 타이틀 저장 안내 유지 · 클린 스캔 **23파일 0건**(`data/m673_store_clean_scan.json`) · `index.html` **3,517,217B**(<3.8MB) · 문서 3종.
- **S1 타이틀 384×824**: 칩 `[257.6, 116.4, 355, 140.4]` · `DM소프트` `[148.9, 116.4, 235.1, 139.4]`(간격 22px) · 타이틀 top 147.4(겹침 0) · 문구 잘림 0(95/95) · 카드 스크롤 없음(619/619) · 모달 닫힘 `display:none` · `cityPublic()===false` · 콘솔 오류 0.
- **S2 모달**: 클릭 즉시 `display:flex` · `fixed [0,0,384,824]` · `z-index 10100` · 카드 `[22,169,362,655]` · 4개 버전 전부 스크롤 없이 표시 · v6.7.2 `투숙객 북적북적 2.39배`·`소모품·시설 유지비 균형 반영`·`댄스홀·스카이라운지 정산 복구` 표시 · 스포일러 0 · 닫기 4경로(`[닫기]`/배경 탭/`✕`/Escape) 모두 즉시 닫힘 · 저장값 무변화 · 콘솔 오류 0.
- **S3 384×369 인앱 뷰포트**: 칩 `[272.9, 22.1, 361, 44.1]`(스크롤 없이 보임) · 모달 카드 `[22,26,362,343]` 화면 안 · `닫기` `[33,293,351,333]` 항상 보임 · 첫 화면에 v6.7.3·v6.7.2 보임 · 목록 스크롤(342/191)로 v6.6.5 확인.
- **S4 무간섭**: 칩 연타(열기·닫기·열기)로 게임 시작 안 됨 · 모달 연 채 타이틀 닫힘 → 자동 닫힘(`autoCloses 1`) · 게임 화면에서 모달/버튼 비표시 · 도시 스위처 비노출 · 기존 `👀 게임 미리보기` 정상 열림/닫힘 · 저장값 무변화 · 콘솔 오류 0.
- 회귀: `tests/verify_m1.py` **18/18** · `tests/m671_city_3d_assets_qa.py s0 s1` **PASS**.
- 스크린샷: `screenshots/m673_patch_notes_modal.png`(타이틀 칩 + 열린 팝업 2분할) · `screenshots/_m673_tmp/`(title_btn · modal_open · 369 뷰포트 포함).

## 배포·Release
- 미니앱 `e087ab6f-3c6d-45a4-9a25-108b85a9c105` update 완료 → `mini-app pull` md5 **1e77b7b06fe5c36cfd0c02eed53acd3c** 일치.
- 저장값 **170/170키** 이름·크기 전부 동일 보존(`data/m673_state_before_keys.json` 대조).
- GitHub `main` 커밋 **d68b67b** 푸시(M6.7.3 관련만 스테이징 — 원래 있던 미커밋 data/screenshot/city_v2 변경은 제외) · tag **v6.7.3** → 커밋 d68b67b.
- Release **v6.7.3** https://github.com/kdmgogogo999-lab/hotel-architect/releases/tag/v6.7.3 (id 505402669) — asset `hotel-architect-m673-runnable.zip` 4,373,664B · 23파일 · sha256 `a44573366d52b32b0aef051279b3e476df656e8ddf48ac40c28925a47ef48b91`(asset id 978243546, digest 일치) · 재다운로드 **HTTP 200**·sha256 일치·zip 무결. (`gh release create` 사전 체크가 403을 내서 REST API로 생성·업로드했습니다.)
