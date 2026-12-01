from app.core.errors import NotFoundError
from app.modules.packages.repository import PackageRepository
from app.modules.packages.schemas import PackageOut


class PackageService:
    def __init__(self, repository: PackageRepository) -> None:
        self.repository = repository

    async def list_packages(self) -> list[PackageOut]:
        return [PackageOut.from_model(p) for p in await self.repository.list_active()]

    async def get_package(self, code: str) -> PackageOut:
        package = await self.repository.get_active_by_code(code)
        if package is None:
            raise NotFoundError("Package not found.")
        return PackageOut.from_model(package)
