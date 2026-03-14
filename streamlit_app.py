"""
나만의 뉴스룸 — RSS로 뉴스를 가져와 AI 요약을 보여주는 Streamlit 앱입니다.

- FastAPI를 쓰지 않고, rss_service / summary_service 를 직접 import 해서 사용합니다.
- 구조: [로직] RSS 수집·요약 실행 → [UI] 결과·에러 표시
- API 키: 로컬은 .env, 배포는 .streamlit/secrets.toml 또는 배포 플랫폼 시크릿 (config에서 st.secrets 우선 사용)
- 교육용으로 주석을 넣었습니다.
"""

import streamlit as st
from app.config import settings
from app.services.rss_service import fetch_rss_items
from app.services.summary_service import summarize_news_items
from app.services.sheets_service import save_results_to_sheet

# ---------------------------------------------------------------------------
# 1. 상수 (에러 메시지 등 — 수정 시 한 곳만 바꾸면 됨)
# ---------------------------------------------------------------------------

MSG_EMPTY_URL = "RSS 주소를 입력해 주세요."
MSG_RSS_FAIL = "RSS를 가져오지 못했어요. 주소가 맞는지, 인터넷 연결을 확인해 주세요."
MSG_NO_ITEMS = "가져온 기사가 없어요. RSS 주소와 사이트를 확인해 보세요."
MSG_AI_FAIL = "AI 요약 중 문제가 생겼어요. .env의 GEMINI_API_KEY를 확인해 주세요."
SPINNER_RSS = "RSS를 읽고 있어요…"
SPINNER_AI = "AI가 요약하고 있어요…"

# ---------------------------------------------------------------------------
# 2. 로직 (서비스 호출·데이터만 다룸. UI 위젯은 아래에서만 사용)
# ---------------------------------------------------------------------------


def fetch_and_summarize(rss_url: str, limit: int) -> tuple[list | None, str | None]:
    """
    RSS 수집 후 AI 요약까지 한 번에 실행합니다.

    Returns:
        (요약된 기사 목록, 에러 메시지)
        - 성공: (list, None)
        - 실패: (None 또는 list, str). list가 있으면 일부 fallback 상태일 수 있음.
    """
    url_stripped = (rss_url or "").strip()
    if not url_stripped:
        return None, MSG_EMPTY_URL

    with st.spinner(SPINNER_RSS):
        try:
            raw_items = fetch_rss_items(url_stripped, limit)
        except Exception as e:
            return None, f"{MSG_RSS_FAIL} (오류: {e})"

    if not raw_items:
        return [], MSG_NO_ITEMS

    with st.spinner(SPINNER_AI):
        try:
            result_items, fail_reason = summarize_news_items(raw_items)
            return result_items, fail_reason
        except Exception as e:
            return None, f"{MSG_AI_FAIL} (오류: {e})"


# ---------------------------------------------------------------------------
# 3. UI (화면에 그리기만 담당)
# ---------------------------------------------------------------------------


def _render_keyword_tags(keywords: list[str]) -> None:
    """키워드 리스트를 작은 태그처럼 한 줄로 표시합니다."""
    if not keywords:
        return
    tags_md = " ".join(f":gray[{k}]" for k in keywords[:10])
    st.markdown(tags_md)


def _render_one_article(article: dict, index: int) -> None:
    """기사 한 건을 카드 형태로 그립니다. 제목·링크·요약·키워드."""
    title = article.get("title", "(제목 없음)")
    link = article.get("link") or "#"

    with st.container():
        st.markdown("---")
        st.subheader(f"{index}. {title}")
        st.link_button("🔗 원문 보기", url=link, type="secondary")
        st.markdown("**📌 AI 요약**")
        st.write(article.get("ai_summary") or "—")
        st.markdown("**💡 왜 중요한가요**")
        st.write(article.get("why_it_matters") or "—")
        keywords = article.get("keywords") or []
        if keywords:
            st.markdown("**🏷️ 키워드**")
            _render_keyword_tags(keywords)


def render_result_list(articles: list[dict]) -> None:
    """요약된 기사 목록을 기사별 카드로 표시하고, Google Sheet 저장 버튼을 둡니다."""
    st.success(f"총 {len(articles)}개 기사를 가져왔어요.")
    # 저장 버튼을 결과 맨 위에 배치 (스크롤 없이 보이도록)
    if st.button("📤 Google Sheet에 저장", type="secondary", key="btn_save_sheet"):
        ok, err = save_results_to_sheet(
            articles,
            spreadsheet_id=settings.GOOGLE_SHEET_ID or "",
            credentials_path=settings.CREDENTIALS_JSON_PATH,
        )
        if ok:
            st.success("Google Sheet에 저장되었습니다.")
        else:
            st.error(err or "저장에 실패했습니다.")
    st.markdown("---")
    for idx, article in enumerate(articles, 1):
        with st.container():
            _render_one_article(article, idx)


# ---------------------------------------------------------------------------
# 4. 메인 (진입점: 세션 초기화 → 입력 → 버튼 시 로직 실행 → UI 표시)
# ---------------------------------------------------------------------------

# 세션에 결과·에러를 보관 (한 번만 초기화)
if "result_items" not in st.session_state:
    st.session_state["result_items"] = None
if "error_message" not in st.session_state:
    st.session_state["error_message"] = None

st.set_page_config(page_title="나만의 뉴스룸", page_icon="📰", layout="wide")
st.title("나만의 뉴스룸")

# 입력 위젯
input_rss_url = st.text_input("RSS 주소", placeholder="https://news.naver.com/main/rss/section.naver?sid=105")
input_limit = st.slider("기사 개수", min_value=1, max_value=10, value=3)
button_clicked = st.button("뉴스 요약하기")

# 버튼을 눌렀을 때만: 로직 실행 후 세션에 반영
if button_clicked:
    st.session_state["error_message"] = None
    st.session_state["result_items"] = None
    items, err = fetch_and_summarize(input_rss_url or "", int(input_limit))
    st.session_state["result_items"] = items
    st.session_state["error_message"] = err

# 결과·에러는 세션 값을 기준으로 표시
if st.session_state["result_items"]:
    render_result_list(st.session_state["result_items"])
if st.session_state["error_message"]:
    st.error(st.session_state["error_message"])
