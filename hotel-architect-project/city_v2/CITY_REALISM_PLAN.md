# 2호점 실사형 산업 경영 설계 (2027-01-02)
목표: 1호점보다 높은 상용 게임 품질. 정교한 산업 설비, 근로자·차량이 실제로 움직이며, 표시와 수익이 동일한 업무 흐름에서 나온다. 1호점 코드·저장·스토어는 분리 유지. 아래 레퍼런스는 조사만; 타 게임 이미지/소스/음원은 재사용하지 않는다.

## 현장·게임 참고 및 구현 원칙
| 구역 | 실무 흐름 | 게임 수익과 보는 맛 |
|---|---|---|
| 로봇공장 | 주문→부품 집하→조립·로봇 용접→품질 확인→포장→차량 상차·납품 | 검수 합격·납품 완료된 물량만 매출. 부품 운반, 컨베이어, 로봇 가동·정지 신호, 불량/병목 이유, 창고와 출고 차량을 시간/수량과 동기화. 현재 공장 퀄리티·QA 유지, 개선 후 회귀 필수 |
| 소프트회사 | 기획→코딩·디자인·테스트→빌드·배포→사용/판매 | 프로젝트 완성도, 3석 역할별 실제 성과, 서비스/라이선스 판매, 서버 용량. 버그 수정과 리뷰 점수는 성장/매출에 연결. 유료 리롤 후보 및 차감은 재접속에도 보존 |
| 무역 | 화물 집하→검수·통관→야적→크레인·항공/선박 적재→출항/이륙→운송료 정산 | 박스·컨테이너 이동, 좁은 야드 적체, 적재기·크레인·선박·화물기, 배/항공 처리의 차이. 물량/확정 배송 수수료만 입금; 배송별 원장 중복 금지. 해상(대량·느림), 항공(고가·빠름) 선택은 다음 밸런스 단계 |
| 게임회사 | 신작 제작/퍼블리싱, 아케이드 입장→플레이, 대회 참가→경기→시청/판매 | 소프트와 구분: 완성품 출시 후 유저 반응, 실제 고객의 플레이·게임 점수·티켓/관람/다운로드 수익이 화면에 나타남. 직원은 PC/장비, 관람객은 지정 동선. 상자·출고 트럭 아닌 디지털/서비스 매출 |
| 은행 | 시민/기업 고객 입장→창구 상담·입출금 업무→송금/보관/대출 정산 | 예금 원금은 수익이 아님. 서비스 수수료·대출이자와 조달이자의 차이만 게임 수익. ATM/창구/금고·현금 관리/업무 큐, 금고 수송차는 안전한 업무 연출. 금융 규율은 간단하고 명확하게; 실제 투자·도박 아님 |

## 출처 (실제 흐름)
- Toyota 생산방식 https://global.toyota/en/company/plant-tours/production-system/
- GitHub CI/CD https://docs.github.com/en/actions/get-started/understand-github-actions
- Maersk 화물·통관 용어 https://www.maersk.com/support/glossaries/shipping-terms
- Port of Rotterdam 선박·터미널 크레인 용량 조율 https://www.portofrotterdam.com/en/news-and-press-releases/nextlogic-wins-2026-dutch-logistics-award
- Steamworks 출시 절차 https://partner.steamgames.com/doc/store/releasing
- FDIC 은행 수익 구분(순이자/비이자 수익) https://www.fdic.gov/quarterly-banking-profile/quarterly-banking-profile-first-quarter-2026.pdf

## 게임 이미지 레퍼런스
- [Good Company](https://store.steampowered.com/app/911430/Good_Company/): 연속 물류, 기계 사이 시각적 연결, 과밀 방지.
- [City Game Studio](https://store.steampowered.com/app/726840/City_Game_Studio_Your_Game_Dev_Adventure_Begins/): 직원·책상·게임 프로젝트 정보, 오피스 구조.
- [Transporter](https://store.steampowered.com/app/2614550/Transporter/): 수평 컨테이너 야드, 정박 선박, 크레인·철도·차량 구분.
- [Bank Simulator](https://store.steampowered.com/app/3355800/Bank_Simulator/): 실제업무 같은 창구, 현금 계수, 보안 금고. UI·소스·이미지 복제 금지.
- [Game Dev Masters](https://store.steampowered.com/app/1478350/Game_Dev_Masters/): 업무 단계/직원 역할/리뷰/판매 추적; 기존 게임 모습은 참고만.

## QA
- 원본 M6.9.0 모의플레이 baseline 별도 보존. 기존 100 story·100 quality·100 critic 중 일부는 랜덤 경로/무치트 초기 관찰이라 전체 기능 커버리지와 동일하지 않음.
- 모든 5구역/시설/고용/업그레이드/병목/출고·출시를 직접 실행한 QA 별도 coverage; 300세션 모두 후반 전수 플레이로 넓혀야 함. 무치트 초반 체감·실기기 프레임은 별도.
- 점수는 합리적 고정 루브릭, 수치/로그에 근거; 실제 사람 300명 검수 아님. 시간 배속·QA 부스트 공개.
- 결제·입금·저장 재접속 시 중복/유실 0. 모든 시설/구역 보존. 에셋 라이선스 원본 checksum 기록. 저사양 캔버스 성능 및 360~384px 안전 영역 검증.
