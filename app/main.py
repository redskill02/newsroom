"""
FastAPI 앱 진입점입니다.
여기서 앱 인스턴스를 만들고, 라우터를 등록합니다.
"""

from fastapi import FastAPI

from app.routers import news

# --- 1. FastAPI 앱 생성 ---
# title: Swagger UI 상단에 보이는 API 이름
# description: API 문서에 표시되는 설명 (선택)
app = FastAPI(
    title="My Newsroom API",
    description="RSS 뉴스를 가져와 AI로 요약하는 교육용 API입니다.",
)

# --- 2. 라우터 등록 ---
# include_router()로 각 라우터의 경로(엔드포인트)를 앱에 붙입니다.
# news.router에는 GET /health, POST /summarize 가 들어 있습니다.
app.include_router(news.router)


# --- 3. 루트 경로 (선택) ---
# 브라우저에서 / 로 접속했을 때 보여줄 응답입니다.
@app.get("/")
def read_root():
    return {"message": "My Newsroom API is running!", "docs": "/docs"}
