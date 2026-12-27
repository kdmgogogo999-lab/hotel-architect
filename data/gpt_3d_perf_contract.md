# GPT 실제 Three.js 3D 전환 성능·품질 계약 v1 (원본: 셋톡 #295)

## 1. 렌더 구조
- M1 시뮬레이션과 3D Renderer 완전 분리 (그리드/고정 tick가 진실의 원천, 레이캐스트 → tile → 엔진 명령)
- 정적 반복 바닥·벽·기둥·나무·꽃은 `InstancedMesh` 또는 공유 재질/지오메트리 그룹, 가구 이용·문·직원은 UID 유지
- 목표: visible tris ≤ 250k (피크 400k), draw calls 평균 ≤ 100 / 피크 ≤ 150
- refCount=0 시 dispose, 동일 외형 변형은 재질 공유

## 2. 조명/그림자·텍스처
- `HemisphereLight` + `DirectionalLight` 1개 기본, `PCFSoftShadowMap 1024²`, shadow frustum 폭 24~32타일 + texel snapping
- 텍스처 아틀라스 최대 2048², baseColor sRGB / normal·roughness·metalness linear, 공용 반복 재질 사용
- 시작 GPU 텍스처 ≤ 64MiB, geometry/buffer ≤ 24MiB

## 3. 모바일 안정성
- `renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5))` (중급 기본 1.25, p95 > 20ms 연속 3초 시 1.0까지 하향)
- resize / orientation / `webglcontextlost`·`webglcontextrestored` 시 저장·시뮬 무손실 보존
- 오프라인 `three.min.js` r160 로컬 번들 확인 (CDN 강제 의존 금지)

## 4. 3D 회귀 합격 기준 6종
1. 실제 3D (90/180° 회전, 오빗·줌·층 전환, 가짜 스프라이트 금지)
2. 조작 분리 (한 손 칠하기 vs 두 손 팬·핀치·오빗, 터치 타일 오차 0)
3. 확장 (동·서·북 각 2회, 나무·길·광원·카메라 좌표 일치, 서쪽 시프트 보존)
4. 문·조명 (실제 회전축, 이동 간선 동기화, 4시간대 그림자 떨림/acne 없음)
5. 게임 회귀 (M1 18/18 + 30일 경제 + context lost 복구 무손실)
6. 실기기 스트레스 (Android WebView, 100×100 / 100명 / 3x / 저녁 조명 5분, fps≥58, p95≤20ms)
