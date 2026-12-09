
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder

from app.core.config import settings
from app.utils.exceptions import ApiError
from app.routers.api import api_router


# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME
)

# Connect the main API router
app.include_router(
    api_router,
    prefix=settings.API_PREFIX
)

# Handle custom API errors
@app.exception_handler(ApiError)
async def api_error_handler(request: Request, exc: ApiError):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "message": exc.message,
                "details": exc.details
            }
        }
    )


# Handle request validation errors
@app.exception_handler(RequestValidationError)
async def validation_error_handler(
    request: Request,
    exc: RequestValidationError
):
    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "message": "Request validation failed",
                "details": jsonable_encoder(exc.errors())
            }
        }
    )

@app.exception_handler(Exception)
async def unexpected_error_handler(
    request: Request,
    exc: Exception
):
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "message": "An unexpected server error occurred.",
                "details": None
            }
        }
    )

# Health check endpoint
@app.get(f"{settings.API_PREFIX}/health")
async def health_check():
    return {
        "data": {
            "status": "healthy",
            "application": settings.APP_NAME
        },
        "meta": {}
    }
