# app/db/database.py
from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker
import os
from dotenv import load_dotenv

load_dotenv()

# loading environment variables from .env file
DATABASE_URL = os.getenv("DATABASE_URL")

_engine = None
_session_factory = None


def _create_session_factory():
    global _engine, _session_factory

    if _session_factory is not None:
        return _session_factory

    if not DATABASE_URL:
        raise RuntimeError(
            "DATABASE_URL is not configured. Create `.env` from `.env.example` and set DATABASE_URL."
        )

    _engine = create_engine(DATABASE_URL)
    _session_factory = sessionmaker(autocommit=False, autoflush=False, bind=_engine)
    return _session_factory


def SessionLocal():
    session_factory = _create_session_factory()
    return session_factory()

# shared declarative base for all ORM models
Base = declarative_base()

# dependency for fast api
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# let's test the database connection by running this file directly
if __name__ == "__main__":
    print("Testing database connection...")

    try:
        db = SessionLocal()
        result = db.execute(text("SELECT 1"))
        print("Database connection successful.")
    except Exception as e:
        print("Database connection failed")
    finally:
        db.close()

# to create db 
# psql -U <username> -c "CREATE DATABASE question_bank_db;"