from fastapi import FastAPI ,Request
from copy import deepcopy
from uvicorn.config import LOGGING_CONFIG
from fastapi.responses import JSONResponse
from app.modules.chat_threads.exceptions import ChatThreadNotFoundError
from app.core.exceptions import  ApplicationError
from app.modules.product.router import router as product_router
from app.core.config import settings
from app.core.logging import configure_logging, get_logger
from contextlib import asynccontextmanager
import uvicorn
from app.modules.chat_threads.router import  router as chat_thread_router
from app.agents.insurance_advisor import  init_insurance_agent
from app.modules.chat.router import router as chat_router
# 初始化日志系统
configure_logging(settings.logging.level)
logger = get_logger(__name__)

import sys
from app.infra.checkpointer import (
    close_checkpointer,
    init_checkpointer,
)
# 生命周期管理（预留）
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"【{settings.app.name}】应用启动中...")
    from app.infra.database import check_database, close_database
    try:
        await check_database()
        checkpointer = await  init_checkpointer()
        app.state.agent = init_insurance_agent(checkpointer)
        yield
    finally:
        logger.info("应用关闭中... ")
        await close_checkpointer()
        await close_database()
app = FastAPI(
    title=settings.app.name,
    debug=settings.app.debug,
    lifespan=lifespan,
)

#统一处理异常信息
@app.exception_handler(ChatThreadNotFoundError)
async def handle_application_error(
        request: Request,
        exc:ApplicationError,
) -> JSONResponse:
    content = {
        "code": exc.code,
        "message": exc.message
    }
    logger.info(
        "返回业务异常响应",
        status_code = exc.status_code,
        response=content,
    )
    return  JSONResponse(
        status_code=exc.status_code,
        content=content,
    )
@app.get("/health", summary="健康检测接口")
async def health_check() -> dict[str, str]:
    logger.info("执行健康检查")
    return {"status": "ok"}

# 创建 app 后注册路由
app.include_router(product_router)
app.include_router(chat_thread_router)
app.include_router(chat_router)
if __name__ == "__main__":
    log_config = deepcopy(LOGGING_CONFIG)
    log_config["handlers"]["default"]["stream"] = "ext://sys.stdout"
    uvicorn.run(
        "app.main:app",
        host=settings.app.host,
        port=settings.app.port,
        reload=False,
        log_config=log_config,
        loop="asyncio:SelectorEventLoop" if sys.platform == "win32" else "auto",
    )