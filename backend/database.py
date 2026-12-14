
import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker


# =========================================================
# ENVIRONMENT CONFIGURATION
# =========================================================

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise RuntimeError(
        "DATABASE_URL is missing from environment variables."
    )


# =========================================================
# DATABASE ENGINE
# =========================================================

engine = create_engine(
    DATABASE_URL,

    # Detect stale connections before using them
    pool_pre_ping=True,

    # Recycle connections periodically
    pool_recycle=1800,

    # Connection pool limits
    pool_size=5,
    max_overflow=5,
    pool_timeout=30,

    # Connection establishment timeout
    connect_args={
        "connect_timeout": 10
    },
)


# =========================================================
# SESSION CONFIGURATION
# =========================================================

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    expire_on_commit=False,
)


# =========================================================
# ORM BASE
# =========================================================

Base = declarative_base()


# =========================================================
# DATABASE DEPENDENCY
# =========================================================

def get_db():

    db = SessionLocal()

    try:
        yield db

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()
