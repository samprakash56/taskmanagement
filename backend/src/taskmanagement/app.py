from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from taskmanagement.routers import auth_router, user_router, group_router, task_router
from taskmanagement.core.config import CORS_ORIGINS
from taskmanagement.core.exception_handlers import global_exception_handler
from sqlalchemy import text
from taskmanagement.database.database import engine
import logging, os

from taskmanagement.core.logging_config import setup_logging

setup_logging()

logger = logging.getLogger(__name__)

ENVIRONMENT = os.getenv("ENVIRONMENT", "development")

is_production = ENVIRONMENT.lower() == "production"

app = FastAPI(
    title="Task Management API",
    description="Role-based task management system",
    version="1.0.0",
    docs_url=None if is_production else "/docs",
    redoc_url=None if is_production else "/redoc",
    openapi_url=None if is_production else "/openapi.json"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)
app.add_exception_handler(
    Exception,
    global_exception_handler
)
app.include_router(auth_router.router)
app.include_router(user_router.router)
app.include_router(group_router.router)
app.include_router(task_router.router)


@app.get("/")
def home():
    return {"message": "Task Management API is running!"}

logger.info("Task Management API initialized")

@app.get("/health")
def health_check():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "database": "connected"
        }

    except Exception:
        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "database": "disconnected"
            }
        )

