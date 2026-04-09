from fastapi import FastAPI, Depends
from app.database import engine, Base
from app.routers import users, todos
from app.utils.rate_limit import setup_rate_limit
from app.config import settings
from app.auth import docs_basic_auth

app = FastAPI(
    title="Control Work #3",
    version="1.0.0",
    docs_url=None,
    redoc_url=None,
    openapi_url=None
)

if settings.MODE == "DEV":
    @app.get("/docs", include_in_schema=False)
    async def custom_swagger_ui_html(username: str = Depends(docs_basic_auth)):
        from fastapi.openapi.docs import get_swagger_ui_html
        return get_swagger_ui_html(
            openapi_url="/openapi.json",
            title=app.title,
            swagger_favicon_url="https://fastapi.tiangolo.com/img/favicon.png"
        )

    @app.get("/openapi.json", include_in_schema=False)
    async def custom_openapi_json(username: str = Depends(docs_basic_auth)):
        from fastapi.openapi.utils import get_openapi
        return get_openapi(
            title=app.title,
            version=app.version,
            routes=app.routes
        )

setup_rate_limit(app)
app.include_router(users.router)
app.include_router(todos.router)

@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

@app.get("/")
async def root():
    return {"status": "ok", "mode": settings.MODE}