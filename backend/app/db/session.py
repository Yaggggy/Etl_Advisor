from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session, scoped_session
from sqlalchemy.pool import QueuePool
from app.core.config import settings
from app.core.logger import logger


def _get_engine():
    connect_args = {}

    if settings.database_url.startswith("sqlite"):
        connect_args = {"check_same_thread": False}

    engine = create_engine(
        settings.database_url,
        echo=settings.sqlalchemy_echo,
        poolclass=QueuePool,
        pool_size=10,
        max_overflow=20,
        pool_pre_ping=True,
        pool_recycle=1800,
        connect_args=connect_args,
        future=True,
    )

    return engine


engine = _get_engine()

SessionLocal = scoped_session(
    sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )
)


def get_db() -> Session:
    db = SessionLocal()
    try:
        yield db
    except Exception as e:
        logger.error(f"DB session error: {str(e)}")
        db.rollback()
        raise
    finally:
        db.close()


def init_db():
    from app.db.base import Base
    import app.db.models

    Base.metadata.create_all(bind=engine)
    logger.info("Database initialized successfully")


def get_engine():
    return engine