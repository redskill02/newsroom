# System Patterns

## 아키텍처

- **routers**: HTTP 요청/응답, 쿼리 검증
- **services**: RSS 파싱, Gemini 호출 등 비즈니스 로직
- **schemas**: Pydantic 요청/응답 모델
- **config**: 환경변수 로드

## 의존성 방향

routers → services → config. services는 config만 주입받는다.
