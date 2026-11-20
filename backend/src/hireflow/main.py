from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.middleware.trustedhost import TrustedHostMiddleware

from hireflow.api.routes.ai import router as ai_router
from hireflow.api.routes.analytics import router as analytics_router
from hireflow.api.routes.applications import router as applications_router
from hireflow.api.routes.auth import router as auth_router
from hireflow.api.routes.candidates import router as candidates_router
from hireflow.api.routes.health import router as health_router
from hireflow.api.routes.interviewer_assignments import (
    router as interviewer_assignments_router,
)
from hireflow.api.routes.interviews import router as interviews_router
from hireflow.api.routes.jobs import router as jobs_router
from hireflow.api.routes.notifications import router as notifications_router
from hireflow.api.routes.organizations import router as organizations_router
from hireflow.api.routes.public import router as public_router
from hireflow.api.routes.team import router as team_router
from hireflow.api.routes.users import router as users_router
from hireflow.core.config import settings
from hireflow.core.database import get_db
from hireflow.core.exception_handlers import register_exception_handlers
from hireflow.core.logging_config import configure_logging
from hireflow.core.middleware import SecurityHeadersMiddleware

configure_logging()

app = FastAPI(
    title="HireFlow API",
    description="AI-powered recruitment and talent management platform.",
    version="0.2.0",
    debug=settings.DEBUG,
)

API_PREFIX = "/api/v1"

# API routes
app.include_router(auth_router, prefix=API_PREFIX)
app.include_router(users_router, prefix=API_PREFIX)
app.include_router(organizations_router, prefix=API_PREFIX)
app.include_router(team_router, prefix=API_PREFIX)
app.include_router(jobs_router, prefix=API_PREFIX)
app.include_router(candidates_router, prefix=API_PREFIX)
app.include_router(applications_router, prefix=API_PREFIX)
app.include_router(interviews_router, prefix=API_PREFIX)
app.include_router(public_router, prefix=API_PREFIX)

app.include_router(notifications_router, prefix="/api")
app.include_router(interviewer_assignments_router, prefix="/api")
app.include_router(ai_router, prefix="/api")
app.include_router(analytics_router, prefix="/api")

# Health routes
app.include_router(health_router)


# Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Accept"],
)

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=settings.TRUSTED_HOSTS,
)

app.add_middleware(SecurityHeadersMiddleware)

# Exception handlers
register_exception_handlers(app)


@app.get("/health/db", tags=["Health"])
async def database_health_check(
    db: AsyncSession = Depends(get_db),
):
    await db.execute(text("SELECT 1"))

    return {
        "status": "healthy",
        "database": "connected",
    }
