"""
서버 실행용 스크립트입니다.
프로젝트 루트에서: python main.py
실제 FastAPI 앱은 app/main.py 에 정의되어 있습니다.
"""
import uvicorn

if __name__ == "__main__":
    # "app.main:app" = app 패키지의 main 모듈에 있는 app 객체
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
