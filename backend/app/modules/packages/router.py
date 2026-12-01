"""Public package catalogue: GET /api/v1/packages[/{code}]."""

from typing import Annotated

from fastapi import APIRouter, Depends, Path, Request, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.responses import Envelope, Meta
from app.db.session import get_session
from app.modules.packages.repository import PackageRepository
from app.modules.packages.schemas import PackageOut
from app.modules.packages.service import PackageService

router = APIRouter(prefix="/packages", tags=["packages"])

CACHE_HEADER = "public, max-age=300"


def get_package_service(session: Annotated[AsyncSession, Depends(get_session)]) -> PackageService:
    return PackageService(PackageRepository(session))


Service = Annotated[PackageService, Depends(get_package_service)]


def _meta(request: Request) -> Meta:
    return Meta(request_id=getattr(request.state, "request_id", None))


@router.get("")
async def list_packages(
    request: Request, response: Response, service: Service
) -> Envelope[list[PackageOut]]:
    response.headers["Cache-Control"] = CACHE_HEADER
    return Envelope(data=await service.list_packages(), meta=_meta(request))


@router.get("/{code}")
async def get_package(
    request: Request,
    response: Response,
    service: Service,
    code: Annotated[str, Path(pattern=r"^[a-z0-9-]{1,32}$")],
) -> Envelope[PackageOut]:
    response.headers["Cache-Control"] = CACHE_HEADER
    return Envelope(data=await service.get_package(code), meta=_meta(request))
