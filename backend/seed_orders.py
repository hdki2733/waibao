import asyncio
import random
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import AsyncSessionLocal
from app.models.order import Order, OrderTypeEnum, DifficultyEnum, OrderStatusEnum

async def seed_data():
    async with AsyncSessionLocal() as session:
        types = [OrderTypeEnum.homework, OrderTypeEnum.thesis, OrderTypeEnum.commercial, OrderTypeEnum.hardware, OrderTypeEnum.non_cs]
        difficulties = [DifficultyEnum.easy, DifficultyEnum.medium, DifficultyEnum.hard, DifficultyEnum.expert]
        statuses = [OrderStatusEnum.pending, OrderStatusEnum.assigned, OrderStatusEnum.completed]

        titles = ["前端Vue重构", "Java Spring Boot 后端开发", "Python 数据分析脚本", "C++ 性能优化", "微信小程序开发", "深度学习模型训练", "硬件PCB设计", "高并发架构设计", "数据库表结构优化", "React Native 跨平台开发"]

        orders_to_add = []
        for i in range(200):
            t = random.choice(titles)
            o = Order(
                title=f"{t} - 测试单号 {i}",
                description="这是一个系统自动生成的测试订单，用于前端分页、筛选和并发功能测试。要求代码结构清晰，按时交付。",
                type=random.choice(types),
                difficulty=random.choice(difficulties),
                status=random.choice(statuses),
                budget=random.randint(100, 5000),
                version=1
            )
            orders_to_add.append(o)

        session.add_all(orders_to_add)
        await session.commit()
        print(f"Successfully inserted {len(orders_to_add)} orders.")

if __name__ == "__main__":
    asyncio.run(seed_data())
