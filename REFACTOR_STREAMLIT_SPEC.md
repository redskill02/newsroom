# Streamlit 리팩토링 검토 명세서

## 현재 상태

- FastAPI 기반 뉴스룸 백엔드 MVP
- RSS 수집: `app/services/rss_service.py` (`fetch_rss_news`, `fetch_rss_items`)
- AI 요약: `app/services/summary_service.py` (`summarize_news_items`)
- API: `app/main.py`, `app/routers/news.py` (GET /health, POST /summarize)
- 스키마: `app/schemas/newsroom.py` (NewsroomRequest, NewsItem, NewsroomResponse)

---

## 1. 리팩토링 계획

| 단계 | 작업 | 비고 |
|------|------|------|
| 1 | `streamlit_app.py` 신규 작성 (루트) | RSS URL·개수 입력 → 버튼 → 결과 카드 표시 |
| 2 | 서비스 재사용 | `fetch_rss_items`, `summarize_news_items` 그대로 import |
| 3 | config 재사용 | `app.config.settings` (GEMINI_API_KEY, GEMINI_MODEL) |
| 4 | requirements.txt에 streamlit 추가 | |
| 5 | (선택) FastAPI 관련 파일 정리 | 라우터·main 축소 또는 삭제 |

**진행 순서**: 1 → 2 → 3 → 4 동시 적용 후, 5는 필요 시 진행.

---

## 2. 삭제 또는 축소 가능한 FastAPI 파일

| 파일 | 권장 | 설명 |
|------|------|------|
| `app/routers/news.py` | **삭제 가능** | Streamlit에서 직접 서비스 호출로 대체 |
| `app/routers/news_router.py` | **삭제 가능** | 구 명세용 라우터, 미사용 시 제거 |
| `app/routers/__init__.py` | **축소** | 라우터 제거 시 news, news_router import 제거 또는 파일 삭제 |
| `app/main.py` | **삭제 또는 유지** | API 서버를 더 이상 띄우지 않으면 삭제. 나중에 API도 함께 제공하려면 유지 |
| 루트 `main.py` | **삭제 또는 유지** | uvicorn 실행용. Streamlit만 쓸 경우 삭제 가능 |

**유지·재사용**

- `app/services/rss_service.py` — **그대로 재사용**
- `app/services/summary_service.py` — **그대로 재사용**
- `app/config.py` — **그대로 재사용**
- `app/schemas/newsroom.py` — **선택** (Streamlit에서는 dict만 써도 되므로 참고용으로만 유지 가능)

---

## 3. 새 Streamlit 구조 제안

```
it news/
├── streamlit_app.py          # 진입점: UI + 서비스 호출
├── app/
│   ├── config.py             # 그대로
│   ├── services/
│   │   ├── rss_service.py     # 그대로 (fetch_rss_items)
│   │   └── summary_service.py # 그대로 (summarize_news_items)
│   └── schemas/              # (선택) 참고용 유지
├── .env
├── .env.example
├── requirements.txt          # streamlit 추가
└── REFACTOR_STREAMLIT_SPEC.md
```

**실행**

```bash
# 프로젝트 루트에서
streamlit run streamlit_app.py
```

**streamlit_app.py 역할**

1. 사이드바 또는 상단: RSS URL 입력, 기사 개수(limit) 입력
2. 버튼: "뉴스 가져오기 & AI 요약"
3. 버튼 클릭 시: `fetch_rss_items(url, limit)` → `summarize_news_items(items)` 호출
4. 결과: 카드/섹션으로 제목, 링크, ai_summary, why_it_matters, keywords 표시
5. 에러: `st.error()` 등으로 초보자도 이해 가능한 문구 출력

---

## 4. streamlit_app.py 초안 작성

아래는 `streamlit_app.py` 초안이다. 프로젝트 루트에 두고 `streamlit run streamlit_app.py`로 실행한다.

- 서비스는 `from app.services.rss_service import fetch_rss_items`, `from app.services.summary_service import summarize_news_items` 로 재사용.
- 에러 메시지는 한글으로, 가능하면 원인과 조치를 짧게 안내.

초안 코드는 프로젝트 루트의 `streamlit_app.py`로 생성되어 있음.  
실행: `streamlit run streamlit_app.py` (프로젝트 루트에서).
