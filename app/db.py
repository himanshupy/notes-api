# app/db.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# SQLite file in the project root
SQLALCHEMY_DATABASE_URL = "sqlite:///./notes.db"

# check_same_thread=False is needed for SQLite when used in web apps
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
