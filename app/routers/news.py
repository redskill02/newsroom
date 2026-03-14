from fastapi import APIRouter, HTTPException

from app.schemas import NewsroomRequest, NewsroomResponse, NewsItem
from app.services.rss_service import fetch_rss_items
from app.services.summary_service import summarize_news_items

router = APIRouter(tags=["News"])


@router.get("/health")
def health():
    """서버 상태 확인용."""
    return {"status": "ok"}


@router.post("/summarize", response_model=NewsroomResponse)
def post_summarize(request: NewsroomRequest) -> NewsroomResponse:
    """
    RSS 피드 URL에서 뉴스를 가져온 뒤 AI 요약을 붙여 반환합니다.
    흐름: fetch_rss_items → summarize_news_items
    """
    try:
        items = fetch_rss_items(request.feed_url, request.limit)
        if not items:
            return NewsroomResponse(items=[])

        enriched, reason = summarize_news_items(items)
        if reason:
            raise HTTPException(status_code=503, detail=reason)

        return NewsroomResponse(
            items=[
                NewsItem(
                    title=e.get("title", ""),
                    link=e.get("link", ""),
                    published=e.get("published"),
                    summary=e.get("summary"),
                    ai_summary=e.get("ai_summary"),
                    why_it_matters=e.get("why_it_matters"),
                    keywords=e.get("keywords"),
                )
                for e in enriched
            ]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
