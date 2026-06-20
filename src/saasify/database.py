"""Database setup and session management."""

from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, declarative_base
from loguru import logger

from .config import settings

# SQLite-specific optimizations
connect_args = {}
if "sqlite" in settings.database_url:
    connect_args = {"check_same_thread": False}

engine = create_engine(
    settings.database_url,
    echo=settings.debug,
    connect_args=connect_args,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def init_db():
    """Create all tables."""
    logger.info("Initializing database tables...")
    import saasify.models  # noqa: F401 — ensure models are loaded
    Base.metadata.create_all(bind=engine)
    logger.info("Database initialized.")


def get_db():
    """Dependency: get DB session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
