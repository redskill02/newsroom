"""
Google Sheets에 뉴스 요약 결과를 저장하는 서비스입니다.
- 로컬: credentials.json 파일 사용
- 배포(Streamlit Cloud): st.secrets["google_credentials"] 사용
"""

import json
import os
from typing import Any, List

import gspread
from oauth2client.service_account import ServiceAccountCredentials

# 시트 이름·컬럼 (요구사항)
SHEET_NAME = "newsroom_db"
COLUMNS = ["title", "summary"]
SCOPE = ["https://www.googleapis.com/auth/spreadsheets"]


def _credentials_from_secrets() -> ServiceAccountCredentials | None:
    """Streamlit Secrets에 인증 정보가 있으면 반환합니다. (배포용)"""
    try:
        import streamlit as st
        if not hasattr(st, "secrets"):
            return None
        # 방법 1: JSON 문자열 한 줄 (google_credentials_json)
        if "google_credentials_json" in st.secrets:
            s = st.secrets["google_credentials_json"]
            d = json.loads(s) if isinstance(s, str) else s
            return ServiceAccountCredentials.from_json_keyfile_dict(d, SCOPE)
        # 방법 2: TOML 섹션 [google_credentials]
        if "google_credentials" not in st.secrets:
            return None
        raw = st.secrets["google_credentials"]
        d = raw.to_dict() if hasattr(raw, "to_dict") else dict(raw)
        return ServiceAccountCredentials.from_json_keyfile_dict(d, SCOPE)
    except Exception:
        return None


def _credentials_from_file(credentials_path: str) -> ServiceAccountCredentials:
    """credentials.json 파일 경로로 인증 정보를 반환합니다. (로컬용)"""
    if not os.path.isfile(credentials_path):
        raise FileNotFoundError(f"인증 파일을 찾을 수 없습니다: {credentials_path}")
    return ServiceAccountCredentials.from_json_keyfile_name(credentials_path, SCOPE)


def _get_client(credentials_path: str = "credentials.json"):
    """Secrets 우선, 없으면 파일에서 gspread 클라이언트를 생성합니다."""
    creds = _credentials_from_secrets()
    if creds is None:
        creds = _credentials_from_file(credentials_path)
    return gspread.authorize(creds)


def save_results_to_sheet(
    articles: List[dict],
    spreadsheet_id: str,
    credentials_path: str = "credentials.json",
) -> tuple[bool, str | None]:
    """
    요약된 기사 목록을 Google Sheet 시트 'newsroom_db'에 저장합니다.
    컬럼: title, summary.
    로컬: credentials_path 파일 사용 / 배포: st.secrets["google_credentials"] 사용.

    Returns:
        (성공 여부, 실패 시 에러 메시지)
    """
    if not articles:
        return True, None
    if not spreadsheet_id or not spreadsheet_id.strip():
        return False, "Google Sheet ID가 설정되지 않았습니다. .env 또는 시크릿에 GOOGLE_SHEET_ID를 넣어 주세요."

    try:
        gc = _get_client(credentials_path)
        sh = gc.open_by_key(spreadsheet_id.strip())

        try:
            worksheet = sh.worksheet(SHEET_NAME)
        except gspread.WorksheetNotFound:
            worksheet = sh.add_worksheet(title=SHEET_NAME, rows=500, cols=len(COLUMNS))
            worksheet.append_row(COLUMNS)

        first_row = worksheet.row_values(1)
        if not first_row:
            worksheet.append_row(COLUMNS)

        for article in articles:
            title = (article.get("title") or "").strip()
            summary = (article.get("ai_summary") or "").strip()
            worksheet.append_row([title, summary])

        return True, None
    except FileNotFoundError as e:
        return False, str(e)
    except Exception as e:
        return False, f"Google Sheet 저장 중 오류: {e}"
