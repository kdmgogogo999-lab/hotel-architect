# M3.4 GPT 제출 (`#319`) — 호텔별 독립 세이브 슬롯 & 월간 이벤트 원장 설계

## 1. 저장 구조 v4
- `ha_v4_index`: `{schema:4, activeId, slots:[{id,name,nameKey,createdAt,updatedAt,deletedAt}], migration:{done,sourceHash}, eventLedger:{maxSeenMonth,lastSeenTime,claimed:{'YYYY-MM':itemId}}}`
- `ha_v4_slot_<UUID>_A/B`: `{schema:4,slotId,revision,savedAt,state,checksum}` (이름이 아닌 UUID를 키로 사용)
- 비활성 A/B에 먼저 쓰고 checksum·JSON 검증 후 index 포인터 갱신. 쓰기 실패 시 이전 정상본 유지.
- 이름: trim + NFKC + 소문자 비교 중복 검사, 1~24자, textContent 표시, 최대 10개. 삭제 7일 휴지통.

## 2. 기존 `ha_*` 무손실 이관
- 기존 26개 저장값 키·원문을 스냅샷 → `'나의 첫 호텔'` 단일 슬롯 생성.
- 검증 전 legacy keys 절대 삭제 금지. 이중 이관 금지.

## 3. 월간 이벤트 원장
- `Asia/Seoul` 기준 `YYYY-MM`, `eventId=monthly:YYYY-MM`.
- 호텔 슬롯과 분리된 공통 원장(슬롯 삭제/복구/추가로 초기화 금지).
- 월간 선물은 공통 '한정 가구 해금권' 1회 수령(재판매 현금화/무한 수령 금지).
- `maxSeenMonth`, `lastSeenTime`으로 시간 역행/미래 점프 기본 방어.

## 4. 배포 전 통과조건
1. 기존 26/26 이관 전후 비교
2. A호텔 변경 → B 생성 → A 복귀 → 재실행 독립 확인
3. 한글/공백/중복 이름 · 삭제/복구
4. 동일 월 연타 · 다른 호텔 · 재시작 중복 수령 0
5. `verify_m1.py` 18/18 PASS
