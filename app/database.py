from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker


# 1. Database connection
DATABASE_URL = "sqlite:///tickets.db"

engine = create_engine(DATABASE_URL)


# 2. Session factory
SessionLocal = sessionmaker(bind=engine)


# 3. Base class for all database models
class Base(DeclarativeBase):
    pass

def get_session() -> Iterator[Session]:
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()