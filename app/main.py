# app/main.py
from fastapi import FastAPI
from sqlalchemy.orm import Session

from app.db import engine
from app.models import Base
from app.routers import notes

app = FastAPI(title="Notes API", version="1.0.0")

@app.on_event("startup")
def startup():
    # create tables if not present
    Base.metadata.create_all(bind=engine)

@app.get("/health")
def health():
    return {"status": "ok"}

app.include_router(notes.router)
