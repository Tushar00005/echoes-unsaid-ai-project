"""
Application entrypoint. Wires routers, CORS, and global exception handling.
"""
import logging

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import get_settings
from app.core.database import Base, engine
import app.models  # noqa: F401 - ensures all models are registered on Base.metadata
from app.api.routes import auth, conversations, messages, analysis, signals, hypotheses, dashboard, search
from app.services.parsing.base_parser import ParseError

settings = get_settings()
logger = logging.getLogger("echoes")

app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "Analyzes conversation exports to surface observable linguistic and emotional "
        "signals, and generates evidence-linked, confidence-scored HYPOTHESES about what "
        "may have been left unsaid. Never claims to know anyone's actual thoughts."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(ParseError)
async def parse_error_handler(request: Request, exc: ParseError):
    return JSONResponse(status_code=422, content={"detail": str(exc)})


@app.exception_handler(SQLAlchemyError)
async def db_error_handler(request: Request, exc: SQLAlchemyError):
    logger.exception("Database error")
    return JSONResponse(status_code=500, content={"detail": "A database error occurred. Please try again."})


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled error")
    return JSONResponse(status_code=500, content={"detail": "An unexpected error occurred."})


app.include_router(auth.router)
app.include_router(conversations.router)
app.include_router(messages.router)
app.include_router(analysis.router)
app.include_router(signals.router)
app.include_router(hypotheses.router)
app.include_router(dashboard.router)
app.include_router(search.router)


@app.on_event("startup")
def on_startup():
    # Convenience for local/dev setup: creates tables if they don't exist yet.
    # In production, prefer running db/init_db.sql or Alembic migrations explicitly.
    if settings.ENVIRONMENT == "development":
        Base.metadata.create_all(bind=engine)


@app.get("/", tags=["health"])
def health_check():
    return {"status": "ok", "app": settings.APP_NAME}
