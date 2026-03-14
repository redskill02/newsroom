from pydantic import BaseModel
from typing import List


# 사용자 요청 모델
class RSSRequest(BaseModel):
    rss_url: str
    count: int = 3  # 기본값 3개


# 개별 뉴스 응답 모델
class NewsSummary(BaseModel):
    title: str
    link: str
    summary: str


# 최종 결과 모델
class SummaryResponse(BaseModel):
    source: str
    results: List[NewsSummary]
