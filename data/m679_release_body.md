M6.7.9 — 📱 **타이틀 하단 잘림 수정** (짧은 인앱 화면에서도 출석 도장 5~7일차·저장 안내까지 100% 보이게)

동명님 `#18935` *"밑에가 좀짤렸어"* — 실기기(약 384×613 인앱 뷰포트)에서 타이틀 카드의 `🎁 주간 출석 도장` 5·6일차 `+1,000`·7일차 `직원 뽑기`·`💾 저장 안내`가 카드 아래로 잘리던 문제를 고쳤습니다.

- **원인 ①**: 호텔 1개 기준 타이틀 카드 내용이 약 **729px** → 카드 `max-height:94vh`(약 **576px**) 밖으로 잘림
- **원인 ②**: M3.3 터치 가드(`m3_33_toolbar.js`)의 document `touchmove`가 허용 목록 밖 세로 스크롤을 `preventDefault` → 카드 안에서 손가락 스크롤조차 되지 않았음
- **타이틀 압축** (`m2_parts/m3_style_extra.css`): 카드 padding 14/14/10→10/12/8 · gap 8→5 · 제목 29→24px · 환영 문구 12.5→11.5px · DM소프트 10.5→9.5px · 이름 입력/저장 40→32px · 호텔 슬롯 46→40px · `+ 새 호텔 시작하기` 50→42px · 삭제된 호텔 36→28px · ⓒ 9.5→9px · 👆 더블탭 힌트는 `max-height:700px` 이하에서 숨김
- **EVENT 배너** (`m2_parts/m674_attendance.js`): 73→**56px** (padding 5/6 · main 12.5px · sub 10px · 터치 44px+ 유지 · 문구 3종 그대로)
- **🎁 주간 출석 도장 인라인**: padding 8→5/6 · gap 5→3 · 그리드 gap 4 · **칸 50~53→45px**(터치 44px+ 유지 · 도장 21px · 아이콘 15px) — 모달 출석판은 기존 크기 그대로
- **🏆 랭킹/인증 · 🆕 업데이트 소식 칩**: 24→22px · top 14→9px
- **💾 저장 안내**: 25→**19.9px**
- **안전 스크롤** (`m2_parts/m3_33_toolbar.js`): 터치 가드 허용 목록에 `.m34-intro-card, .m34-slot-list, .m34-monthly-body, .m673-list, .m674a-body, .m674-body` 추가 · `.m34-intro` `touch-action: manipulation`(카드 `pan-y`) → 호텔이 여러 개거나 384×369 초소형 화면에서도 잘림 없이 부드럽게 세로 스크롤
- **실측(호텔 1개 · 15일차 · 11,078원 · 출석 1일차)** — 카드 높이 / 스크롤 / 7일차 칸 아래 여백 / 저장 안내 아래 여백:
  - **384×640**: 541.8px · **0** · 72.1px · 25.2px
  - **360×640**: 541.8px · **0** · 72.1px · 25.2px
  - **384×720**: 565.4px · **0** · 95.7px · 25.2px
  - **384×824**: 565.4px · **0** · 95.7px · 25.2px
  - 384×613(실기기 추정): 541.8px · **0** · 72.1px · 25.2px
  - 384×369(초소형): 카드 내부 터치 스와이프 스크롤(scrollTop 0→164=max) → 7일차 칸·저장 안내·ⓒ 100% 가시
- **출석 칸 탭 확인 모달**: 1일차 칸 → `1일차 출석 도장`/`DAY 1` → [적용하기] +1,000원 · 도장 · reload 유지 · 2일차 → [취소] 변화 0 · 7일차(완주) → `7일차 완주 출석 도장`/`완주 · DAY 7`/[취소] 변화 0
- 인게임 `🆕 업데이트 소식` 최신 **v6.7.9** 추가(📱/✨ · `v6.7.8` 은 `latest:false` · 도시 스포일러 0)
- 유지: `CITY_PUBLIC_ENABLED=false` · M6.7.7 `#m664PreviewBtn` 숨김 캡처 버튼 · 홍보 화면 JSON(`data/m677_store_promo_screens.json`) 무변경 · **저장값 171/171키 보존** · **새 저장 키 0**
- 검증: `tests/qa_m679.py` **S0~S3 ALL PASS** — 스크린샷 `screenshots/m679_title_384x640.png` · `screenshots/m679_title_384x824.png` · 회귀 `tests/verify_m1.py` 18/18 · `tests/m678_review_prompt_qa.py` ALL PASS · `tests/m677_promo_capture_qa.py` ALL PASS · `tests/m676_day_badge_sync_qa.py` ALL PASS · `tests/m675_attendance_fix_qa.py` ALL PASS · `tests/m674_ranking_attendance_qa.py` ALL PASS · `tests/m673_patch_notes_qa.py` ALL PASS · 클린 스캔 23파일 0건
- 배포: 미니앱 `e087ab6f-3c6d-45a4-9a25-108b85a9c105` `mini-app update` → `pull` md5 `f48fc0131fad8ac79eeb2c586ecf77e1` 일치 · 저장값 171/171 보존 · `BUILD=M6.7.9`
- 노트: `M6_7_9_NOTES.md` · `hotel-architect-m679-runnable.zip` (23파일)
