from fastapi import APIRouter

from app.routers.locations import router as locations_router
from app.routers.authorities import router as authorities_router
from app.routers.tickets import router as tickets_router
from app.routers.auth import router as auth_router
from app.routers import verification

api_router = APIRouter()

api_router.include_router(locations_router)
api_router.include_router(authorities_router)
api_router.include_router(tickets_router)
api_router.include_router(auth_router)
api_router.include_router(verification.router)