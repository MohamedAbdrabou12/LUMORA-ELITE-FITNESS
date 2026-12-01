from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.packages.models import Package


class PackageRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_active(self) -> Sequence[Package]:
        result = await self.session.scalars(
            select(Package).where(Package.is_active.is_(True)).order_by(Package.display_order)
        )
        return result.all()

    async def get_active_by_code(self, code: str) -> Package | None:
        return await self.session.scalar(
            select(Package).where(Package.code == code, Package.is_active.is_(True))
        )
