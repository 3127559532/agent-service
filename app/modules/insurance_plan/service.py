from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.insurance_plan.repository import InsurancePlanRepository
from app.modules.insurance_plan.schemas import InsurancePlanCreate
from app.core.logging import get_logger

logger = get_logger(__name__)


class InsurancePlanService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repository = InsurancePlanRepository(session)

    # 保存保险计划
    async def create_plan(
            self,
            user_id: int,
            data: InsurancePlanCreate,
    ) -> UUID:
        try:
            # 1.用户计划保存
            plan = await  self.repository.create(
                user_id=user_id,
                data=data,
            )

            # 2.提交到数据库
            await  self.session.commit()
            logger.info(
                "保险方案保存成功",
                plan_id=str(plan.id),
                plan_name=plan.plan_name,
            )

            # 3.返回主键id
            return plan.id
        except Exception:
            await  self.session.rollback()
            raise
