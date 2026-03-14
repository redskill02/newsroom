# Project Brief

## 목적

RSS 기반 IT 뉴스룸 백엔드. 사용자가 RSS URL을 주면 최신 뉴스를 가져와 Gemini로 요약한 뒤 JSON으로 반환한다.

## 성공 기준

- RSS URL 입력 → 최신 N건 수집 → Gemini 요약 → FastAPI로 JSON 응답
- routers / services 계층 분리, 환경변수(GEMINI_API_KEY) 기반 설정
- 초보자 교육용으로 구조 단순 유지
