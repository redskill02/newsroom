import google.generativeai as genai
from app.config import settings

genai.configure(api_key=settings.GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-1.5-flash")


async def summarize_news(title: str, content: str) -> str:
    """뉴스 제목과 내용을 받아 한국어 1문장 요약을 반환합니다."""
    prompt = (
        f"다음 IT 뉴스를 한국어 1문장으로 핵심만 요약해줘.\n"
        f"제목: {title}\n내용: {content}"
    )
    # SDK가 동기이므로 호출 시 이벤트 루프가 블로킹될 수 있음 (MVP 수준)
    response = model.generate_content(prompt)
    return response.text.strip() if response.text else ""
