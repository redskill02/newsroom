# Product Context

## 비즈니스 로직

1. 사용자가 RSS URL(및 선택적 limit) 제공
2. 해당 피드에서 최신 N건 항목 추출
3. 항목 목록을 Gemini API로 요약
4. 제목·링크·요약을 포함한 JSON 반환

## MVP 엔드포인트

- `GET /health`: 서버 상태 확인
- `POST /summarize`: Body에 `feed_url`, `limit` — RSS 수집 후 AI 요약 반환

## 실습용 RSS 피드 예시

**국내 뉴스**

- 네이버 IT/과학: https://news.naver.com/main/rss/section.naver?sid=105
- 조선일보 IT/과학: https://www.chosun.com/arc/outboundfeeds/rss/category/science-it/
- 중앙일보 IT/과학: https://rss.joins.com/sonagi/joins_sonagi_list.xml

**해외 뉴스**

- TechCrunch: https://feeds.feedburner.com/TechCrunch/
- BBC Technology: https://feeds.bbci.co.uk/news/technology/rss.xml
