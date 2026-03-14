from fastapi import APIRouter, HTTPException
from app.schemas.news import RSSRequest, SummaryResponse, NewsSummary
from app.services.rss_service import fetch_rss_news
from app.services.gemini_service import summarize_news

router = APIRouter(prefix="/news", tags=["News"])


@router.post("/summarize", response_model=SummaryResponse)
async def get_summarized_news(request: RSSRequest):
    try:
        # 1. RSS 뉴스 가져오기
        source_name, items = fetch_rss_news(request.rss_url, request.count)

        # 2. 각 뉴스 요약하기
        results = []
        for item in items:
            summary_text = await summarize_news(item["title"], item["description"])
            results.append(
                NewsSummary(
                    title=item["title"],
                    link=item["link"],
                    summary=summary_text,
                )
            )

        return SummaryResponse(source=source_name, results=results)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
