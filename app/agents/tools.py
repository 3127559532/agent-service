from decimal import Decimal
from langchain.tools import tool
from fastapi.encoders import jsonable_encoder
from langgraph.prebuilt import ToolRuntime

from app.infra.database import AsyncSessionFactory
from app.modules.insurance_plan.schemas import InsurancePlanCreate
from app.modules.insurance_plan.service import InsurancePlanService
from app.modules.product.models import Product
from app.modules.product.service import ProductService


@tool
async def query_candidate_products(
        categories: list[str],
        premium_min: Decimal | None = None,
        limit_per_category: int = 5
):
    """
    根据险种和保费条件查询可用于推荐的候选保险产品。当用户咨询具体保险产品或需要保险产品推荐时使用。

    Args:
        categories: 产品分类列表，可选值为 medical、critical_illness、life、accident
        premium_min: 最低保费上限，可选参数，只返回最低保费小于该值的产品
        limit_per_category: 每个险种最多返回的产品数量，可选参数，默认5
    """
    async with AsyncSessionFactory() as session:
        #1.Service 初始化
        service = ProductService(session)
        #2.调用Service
        products: list[Product] = await  service.list_candidates(
            categories,
            premium_min,
            limit_per_category
        )
        #3.返回数据 转成JSON后给ai,效果更好
        return jsonable_encoder(products)

@tool
async def save_insurance_plan(
        plan: InsurancePlanCreate,
        runtime: ToolRuntime[InsurancePlanCreate],
) -> dict[str, str]:
    """
    保存当前用户的保险推荐方案
    当你查询完候选产品后，根据用户画像，候选产品生成保险组合方案，保存到数据库
    """
    #开启事务
    async with AsyncSessionFactory() as session:
        #1.拿取到service
        service = InsurancePlanService(session)
        #2.调用方法保存
        plan_id = await  service.create_plan(
            #运行时上下文获取用户id
            user_id = runtime.context.user_id,
            data = plan,
        )
    #返回方案id
    return {
        "plan_id": str(plan_id),
        "message": "保险方案保存成功",
    }