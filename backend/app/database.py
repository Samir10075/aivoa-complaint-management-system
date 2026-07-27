import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv

load_dotenv()

# Falls back to local SQLite file if no DATABASE_URL is set, so you can run
# the project instantly without installing Postgres first.
# For final submission, set DATABASE_URL in .env to your Postgres/MySQL connection
# string, since that's the mandatory stack requirement.
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./complaints.db")

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """FastAPI dependency: gives each request its own DB session, closes it after."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
