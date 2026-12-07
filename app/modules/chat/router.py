from typing import Annotated
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import APIRouter, Depends, Request, Header
from app.infra.database import get_session
from .schemas import ChatRequest
from .service import ChatService
from app.core.logging import get_logger
from fastapi.sse import EventSourceResponse, ServerSentEvent

logger = get_logger(__name__)
router = APIRouter(prefix="/api/v1/chat", tags=["ai聊天接口"])


# 获取service层
def get_chat_service(
        request: Request,
        session: AsyncSession = Depends(get_session)
):
    agent = request.app.state.agent
    return ChatService(session, agent)


# 对话接口
@router.post("",response_class=EventSourceResponse)
async def chat(
        request: ChatRequest,  # 请求体参数
        user_id: Annotated[int, Header(alias="x-user-id")],  # 请求头获取用户id
        service: ChatService = Depends(get_chat_service),  # 获取service
):
    logger.info("收到对话请求",
                user_id=user_id,
                body=request.model_dump(), )
    # 调用service方法
    async for sse in service.chat_stream(user_id,request):
        yield  sse
    # response = await service.chat_stream(user_id, request)
    # return response
