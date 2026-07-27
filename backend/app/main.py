from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.routers import complaints

# Creates the 'complaints' table if it doesn't exist yet.
# For a real production app you'd use Alembic migrations instead, but for
# this assignment a simple create_all() at startup is enough.
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AIVOA Complaint Management System",
    description="AI-powered Customer Complaint Management System for pharma QMS",
    version="0.1.0",
)

# Allows the React dev server (usually http://localhost:5173 for Vite) to
# call this API from the browser. Tighten this before real production use.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(complaints.router)


@app.get("/")
def health_check():
    return {"status": "ok", "service": "AIVOA Complaint Management System"}
