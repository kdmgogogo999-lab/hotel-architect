# GPT M2.2 실기기 WebGL 진단 설계 v1 (원본: 셋톡 #299)

- 유력 원인 Top 5:
  1. 이전 버전/캐시/불완전 배포본 표시 → 정적 `BUILD=M2.2-DIAG` 시작 배지 + 끝 sentinel `END=M2.2-DIAG`.
  2. 스크립트 차단/CSP/inline 크기 제한 → 작은 독립 bootstrap(`S1 JS_OK`)과 `three-inline` 직후(`S2 THREE==160`) 분리.
  3. WebView WebGL 컨텍스트 생성 자체 실패 → 새 canvas 각각 `webgl2`/`webgl`/`experimental-webgl` 프로브 + `webglcontextcreationerror` `statusMessage` 기록.
  4. 컨텍스트 재사용·옵션 문제 → 2D fallback과 3D canvas 분리, `antialias:false, alpha:false, stencil:false, preserveDrawingBuffer:false, failIfMajorPerformanceCaveat:false`.
  5. Three 로드/GL 성공 후 init 예외·크기 0 → renderer 생성 → 첫 frame → scene attach 단계 분리 기록, 조용한 fallback 금지.
- 필수 진단 배지 포맷:
  `BUILD=M2.2-DIAG | S0 HTML | JS=... | THREE=... | GL=... | RENDER=... | MODE=...`
- 실제 기기 확인 전까지는 Desktop Chromium(SwiftShader) 성공을 Android 성공으로 단정하지 말 것.
