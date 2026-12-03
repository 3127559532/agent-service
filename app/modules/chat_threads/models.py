from uuid import UUID, uuid4

from sqlalchemy import BigInteger, String
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column
from app.common.models import Base, CreateAtMixin, UpdateAtMixin


class ChatThread(Base, CreateAtMixin, UpdateAtMixin):
    """客服会话"""

    # 表名
    __tablename__ = 'chat_threads'
    # 会话id
    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4(),
    )
    # 用户id
    user_id: Mapped[int] = mapped_column(BigInteger)

    # 聊天标题
    title: Mapped[str] = mapped_column(
        String(200),
        default="新会话",
        server_default="新对话",
    )
