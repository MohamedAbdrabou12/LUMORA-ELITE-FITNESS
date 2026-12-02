"""Versioned API router: everything is mounted under /api/v1."""

from fastapi import APIRouter

from app.modules.admin.router import router as admin_router
from app.modules.auth.router import router as auth_router
from app.modules.bookings.router import router as bookings_router
from app.modules.contact.router import router as contact_router
from app.modules.customers.router import router as customers_router
from app.modules.health.router import router as health_router
from app.modules.packages.router import router as packages_router

API_V1_PREFIX = "/api/v1"

api_router = APIRouter(prefix=API_V1_PREFIX)
api_router.include_router(health_router)
api_router.include_router(packages_router)
api_router.include_router(bookings_router)
api_router.include_router(contact_router)
api_router.include_router(auth_router)
api_router.include_router(customers_router)
api_router.include_router(admin_router)
