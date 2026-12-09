from uuid import UUID

from langchain_core import messages

from app.modules.chat_threads.exceptions import ChatThreadNotFoundError
from sqlalchemy.ext.asyncio import AsyncSession
from .repository import ChatThreadRepository
from .models import ChatThread
from langgraph.graph.state import CompiledStateGraph
from langchain_core.messages import AIMessage, HumanMessage
from app.modules.chat_threads.schemas import (ChatHistoryResponse, ChatMessageResponse)


class ChatThreadService:

    def __init__(
            self,
            session: AsyncSession,
            agent: CompiledStateGraph,
    ):
        self.session = session
        self.repository = ChatThreadRepository(session)
        self.agent = agent

    # 创建会话
    async def add(self, user_id: int, title: str):
        # 事务开启
        async with self.session.begin():
            # 创建对象
            chat_thread = ChatThread(user_id=user_id, title=title)
            # 插入数据
            await  self.repository.add(chat_thread)

            return chat_thread

    # 会话列表查询
    async def list_by_user(self, user_id: int) -> list[ChatThread]:
        return await self.repository.list_by_user(user_id)

    # 会话重命名
    async def rename(
            self,
            thread_id: UUID,
            user_id: int,
            title: str,
    ) -> ChatThread:
        # 事务开启
        async with self.session.begin():
            # 1.根据id查询指定会话
            thread = await self.repository.find_owned(thread_id, user_id)
            # 2.判断会话是否存在
            if thread is None:
                raise ChatThreadNotFoundError
            # 3.更换新标题
            thread.title = title
            # 4.刷新数据，获取最新值
            await  self.session.flush()
            await  self.session.refresh(thread)

        return thread

    # 删除会话
    async def delete_Thread(
            self,
            thread_id: UUID,
            user_id: int,
    ):
        async with self.session.begin():
            # 1.根据id查询指定会话
            thread = await self.repository.find_owned(thread_id, user_id)
            # 2.判断会话是否存在
            if thread is None:
                raise ChatThreadNotFoundError
            # 3.删除快照
            await self.agent.checkpointer.adelete_thread(str(thread_id))
            # 4.删除会话表的会话
            await self.repository.delete_thread(thread)

    # 获取历史对话
    async def get_history(
            self,
            thread_id: UUID,
            user_id: int,
    ) -> ChatHistoryResponse:
        # 1.根据id查询制定会话
        thread = await  self.repository.find_owned(thread_id, user_id)
        if thread is None:
            raise ChatThreadNotFoundError
        config = {"configurable": {"thread_id": str(thread_id)}}

        # 2.查找该id对应的快照
        snapshot = await  self.agent.aget_state(config)

        # 3.处理快照，只保留用户和ai消息
        messages = []
        for message in snapshot.values.get("messages", []):
            if isinstance(message, HumanMessage):
                role = "user"
            elif isinstance(message, AIMessage):
                role = "assistant"
            else:
                continue
            if message.text:
                messages.append(
                    ChatMessageResponse(
                        role=role,
                        content=message.text,
                    )
                )
        return ChatHistoryResponse(
            thread_id=thread_id,
            messages=messages,
        )
