from sqlalchemy.ext.asyncio import AsyncSession
from .repository import ChatThreadRepository
from .models import ChatThread


class ChatThreadService:

    def __init__(self, session: AsyncSession):
        self.session = session
        self.repository = ChatThreadRepository(session)

    async def add(self, user_id: int, title: str):
        #事务开启
        async with self.session.begin():
            #创建对象
            chat_thread = ChatThread(user_id=user_id, title=title)
            #插入数据
            await  self.repository.add(chat_thread)

            return chat_thread
