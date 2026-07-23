from fastapi import APIRouter

from app.api.routes import admin, health, intake, offers, public

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(intake.router, tags=["intake"])
api_router.include_router(offers.router, tags=["offers"])
api_router.include_router(public.router, tags=["public"])
api_router.include_router(admin.router, tags=["coordinator"])
