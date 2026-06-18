import logging
from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.api.pr import router as pr_router
from backend.api.reviews import router as reviews_router
from backend.api.tasks import router as tasks_router
from backend.api.team import router as team_router
from backend.config import settings
from backend.db.database import init_db
from backend.logging_config import setup_logging


def ensure_directories() -> None:
    settings.DATA_DIR.mkdir(parents=True, exist_ok=True)
    settings.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    settings.ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    settings.LOG_DIR.mkdir(parents=True, exist_ok=True)


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncIterator[None]:
    ensure_directories()
    setup_logging()
    init_db()
    logging.getLogger('app.lifecycle').info('应用启动完成，目录与数据库就绪')
    yield
    logging.getLogger('app.lifecycle').info('应用开始关闭')


app = FastAPI(title='代码审查大师', version='0.6.0', lifespan=lifespan)

# CORS 中间件，保障 Electron 桌面端可正常调用 API
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

app.include_router(tasks_router)
app.include_router(reviews_router)
app.include_router(pr_router)
app.include_router(team_router)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logging.getLogger('app.error').exception('未捕获异常: %s', exc)
    return JSONResponse(status_code=500, content={'detail': '服务内部错误'})


@app.get('/api')
def root() -> dict[str, str]:
    return {'message': '代码审查大师 API'}


@app.get('/api/health')
def health() -> dict[str, str]:
    return {'status': 'ok'}
