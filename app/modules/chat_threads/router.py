from typing import Annotated
from fastapi import APIRouter, Depends, Header, status, Response, Request
from sqlalchemy.ext.asyncio import AsyncSession
from app.infra.database import get_session
from .schemas import *
from .service import ChatThreadService
from app.core.logging import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/v1/chat-threads", tags=["会话管理的接口"])


async def get_service(
        request: Request,
        session: AsyncSession = Depends(get_session),
) -> ChatThreadService:
    return ChatThreadService(
        session=session,
        agent=request.app.state.agent,
    )


@router.post("", response_model=ChatThreadResponse, summary="创建会话")
async def create_chat_thread(
        request: ChatThreadCreate,
        user_id: Annotated[int, Header(alias="x-user-id")],
        service: ChatThreadService = Depends(get_service),
):
    """创建会话"""
    logger.info(
        "收到创建会话请求",
        user_id=user_id,
        body=request.model_dump(),
    )
    return await service.add(user_id, request.title)


@router.get("", response_model=list[ChatThreadResponse], summary="查询用户会话列表")
async def list_chat_threads(
        user_id: Annotated[int, Header(alias="x-user-id")],
        service: ChatThreadService = Depends(get_service),
):
    """查询用户会话列表"""
    logger.info(
        "收到会话查询请求",
        user_id=user_id,
    )
    return await service.list_by_user(user_id)


@router.patch("/{thread_id}", response_model=ChatThreadResponse, summary="会话重命名")
async def rename(
        thread_id: UUID,
        request: ChatThreadCreate,
        user_id: Annotated[int, Header(alias="x-user-id")],
        service: ChatThreadService = Depends(get_service),
):
    """重命名会话"""
    logger.info(
        "收到会话重命名请求",
        user_id=user_id,
    )
    return await service.rename(thread_id, user_id, request.title)


@router.delete("/{thread_id}", status_code=status.HTTP_204_NO_CONTENT, summary="删除指定会话")
async def delete_thread(
        thread_id: UUID,
        user_id: Annotated[int, Header(alias="x-user-id")],
        service: ChatThreadService = Depends(get_service),
):
    """删除指定会话"""
    logger.info(
        "收到会话删除请求",
        user_id=user_id,
        thread_id=thread_id,
    )
    await service.delete_Thread(thread_id, user_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{thread_id}/messages", response_model=ChatHistoryResponse, summary="查询指定历史会话")
async def get_chat_history(
        thread_id: UUID,
        user_id: Annotated[int, Header(alias="x-user-id")],
        service: ChatThreadService = Depends(get_service),
):
    """查询指定会话的历史消息"""
    return await service.get_history(thread_id, user_id)
