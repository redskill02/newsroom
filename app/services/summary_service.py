"""
Gemini를 사용해 뉴스 목록에 AI 요약 필드를 추가하는 서비스입니다.
교육용으로 읽기 쉽게 구성했습니다.
"""

import json
import re
from typing import List, Optional, Tuple

import google.generativeai as genai
from app.config import settings

# API 키로 Gemini 설정 (config에서 환경변수 읽음)
genai.configure(api_key=settings.GEMINI_API_KEY)

# 기본값은 config에서 로드 (gemini-2.5-flash). .env의 GEMINI_MODEL로 변경 가능
model = genai.GenerativeModel(settings.GEMINI_MODEL)

# 요약 실패 시 넣을 기본값 (파싱 오류·API 오류 시 사용)
FALLBACK_AI_SUMMARY = "요약을 생성하지 못했습니다."
FALLBACK_WHY_IT_MATTERS = "분석을 생성하지 못했습니다."
FALLBACK_KEYWORDS: List[str] = []


def _extract_json_array(text: str) -> Optional[List[dict]]:
    """
    응답 문자열에서 JSON 배열만 추출합니다.
    ```json ... ``` 블록이 있으면 그 안의 내용만 파싱합니다.
    """
    if not text or not text.strip():
        return None
    text = text.strip()
    # 마크다운 코드 블록 제거
    match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text)
    if match:
        text = match.group(1).strip()
    try:
        data = json.loads(text)
        return data if isinstance(data, list) else None
    except json.JSONDecodeError:
        return None


def _build_prompt(news_items: List[dict]) -> str:
    """Gemini에 넘길 프롬프트를 만듭니다. 구조를 고정해 파싱을 안정적으로 합니다."""
    lines = [
        "아래는 IT 뉴스 목록입니다. 각 뉴스에 대해 다음 세 가지를 JSON 배열로만 답해주세요.",
        "- ai_summary: 해당 기사를 한국어 1~2문장으로 요약",
        "- why_it_matters: 이 뉴스가 중요한 이유를 한 문장으로",
        "- keywords: 기사 핵심 키워드 3~5개 (문자열 배열)",
        "",
        "규칙: 반드시 뉴스 개수와 동일한 길이의 JSON 배열만 출력하세요. 다른 설명은 하지 마세요.",
        "형식: [{\"ai_summary\":\"...\", \"why_it_matters\":\"...\", \"keywords\":[\"a\",\"b\"]}, ...]",
        "",
        "--- 뉴스 목록 ---",
    ]
    for i, item in enumerate(news_items, 1):
        title = item.get("title", "")
        description = item.get("description", item.get("summary", ""))
        content = (description or title or "").strip()[:2000]  # 과도한 길이 제한
        lines.append(f"[{i}] 제목: {title}")
        lines.append(f"    내용: {content}")
        lines.append("")
    return "\n".join(lines)


def _enrich_item(item: dict, ai_summary: str, why_it_matters: str, keywords: List) -> dict:
    """원본 뉴스 dict에 AI 필드를 넣은 새 dict를 만듭니다. 원본은 수정하지 않습니다."""
    return {
        **item,
        "ai_summary": ai_summary,
        "why_it_matters": why_it_matters,
        "keywords": keywords if isinstance(keywords, list) else list(keywords),
    }


def summarize_news_items(news_items: List[dict]) -> Tuple[List[dict], Optional[str]]:
    """
    뉴스 목록 각 항목에 ai_summary, why_it_matters, keywords를 추가해 반환합니다.

    - 입력: 뉴스 dict 목록 (각 항목에 title, description 또는 summary 등 포함)
    - 출력: (같은 순서의 목록, 실패 시 원인 메시지 또는 None)
    - API/파싱 실패 시 해당 필드에는 fallback 메시지가 들어가고, 원인 메시지를 함께 반환합니다.
    """
    if not news_items:
        return [], None

    fallback_row = {
        "ai_summary": FALLBACK_AI_SUMMARY,
        "why_it_matters": FALLBACK_WHY_IT_MATTERS,
        "keywords": FALLBACK_KEYWORDS.copy(),
    }

    # API 키 없으면 모든 항목에 fallback 적용
    if not settings.GEMINI_API_KEY or not settings.GEMINI_API_KEY.strip():
        return [_enrich_item(item, **fallback_row) for item in news_items], (
            "GEMINI_API_KEY가 .env에 설정되지 않았거나 비어 있습니다. "
            "https://aistudio.google.com/apikey 에서 발급 후 .env에 넣어 주세요."
        )

    try:
        prompt = _build_prompt(news_items)
        response = model.generate_content(prompt)

        if not response or not response.text:
            return [_enrich_item(item, **fallback_row) for item in news_items], (
                "Gemini API가 빈 응답을 반환했습니다. 모델 또는 요청을 확인해 보세요."
            )

        parsed = _extract_json_array(response.text)
        if not parsed or len(parsed) != len(news_items):
            return [_enrich_item(item, **fallback_row) for item in news_items], (
                "Gemini 응답을 JSON 배열로 파싱하지 못했거나, 기사 개수와 맞지 않습니다. "
                "응답 형식이 예상과 다를 수 있습니다."
            )

        result = []
        for i, item in enumerate(news_items):
            row = parsed[i] if i < len(parsed) else {}
            result.append(
                _enrich_item(
                    item,
                    ai_summary=row.get("ai_summary") or FALLBACK_AI_SUMMARY,
                    why_it_matters=row.get("why_it_matters") or FALLBACK_WHY_IT_MATTERS,
                    keywords=row.get("keywords") if isinstance(row.get("keywords"), list) else FALLBACK_KEYWORDS,
                )
            )
        return result, None

    except Exception as e:
        return [_enrich_item(item, **fallback_row) for item in news_items], (
            f"AI 요약 중 오류가 발생했습니다: {type(e).__name__} — {e}"
        )
