from pydantic import BaseModel


class NewsroomRequest(BaseModel):
    feed_url: str
    limit: int = 5


class NewsItem(BaseModel):
    title: str
    link: str
    published: str | None = None
    summary: str | None = None
    ai_summary: str | None = None
    why_it_matters: str | None = None
    keywords: list[str] | None = None


class NewsroomResponse(BaseModel):
    items: list[NewsItem]
