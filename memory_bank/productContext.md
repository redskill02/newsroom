# Product Context

## 비즈니스 로직

1. 사용자가 RSS URL(및 선택적 limit) 제공
2. 해당 피드에서 최신 N건 항목 추출
3. 항목 목록을 Gemini API로 요약
4. 제목·링크·요약을 포함한 JSON 반환

## MVP 엔드포인트

- `GET /news?rss_url=...&limit=5` (또는 POST `/news/summarize` body에 rss_url, limit)
