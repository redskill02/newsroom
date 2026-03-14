import feedparser


def fetch_rss_news(rss_url: str, count: int):
    """
    RSS URL에서 최신 뉴스 항목을 가져옵니다.
    반환: (피드 제목, 항목 리스트)
    """
    feed = feedparser.parse(rss_url)

    if feed.bozo and feed.bozo_exception:
        # 파싱 경고가 있어도 entries는 있을 수 있음
        pass

    news_items = []
    for entry in feed.entries[:count]:
        # summary 없으면 description, 없으면 제목 사용
        description = entry.get("summary") or entry.get("description") or entry.get("title", "")
        news_items.append({
            "title": entry.get("title", "제목 없음"),
            "link": entry.get("link", "#"),
            "description": description,
        })

    source_name = feed.feed.get("title", "Unknown Source")
    return source_name, news_items


def fetch_rss_items(feed_url: str, limit: int = 5) -> list[dict]:
    """
    RSS 피드 URL에서 최신 기사를 limit개까지 가져와 리스트로 반환합니다.
    반환 dict: title, link, published, summary, description (요약 로직 호환용)
    """
    feed = feedparser.parse(feed_url)

    if feed.bozo and feed.bozo_exception:
        pass

    items = []
    for entry in feed.entries[:limit]:
        summary = entry.get("summary") or entry.get("description") or entry.get("title", "") or ""
        items.append({
            "title": entry.get("title", "제목 없음"),
            "link": entry.get("link", "#"),
            "published": entry.get("published"),
            "summary": summary,
            "description": summary,
        })
    return items
