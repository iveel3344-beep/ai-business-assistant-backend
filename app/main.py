import os

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.database import Base, engine

# ============================================================
# LOAD ENVIRONMENT VARIABLES
# ============================================================

load_dotenv()


# ============================================================
# MODELS
# ============================================================

from app.models.user import User
from app.models.business import Business
from app.models.conversation import Conversation
from app.models.knowledge import KnowledgeItem
from app.models.document import Document
from app.models.product import Product
from app.models.lead import Lead
from app.models.appointment import Appointment


# ============================================================
# ROUTERS
# ============================================================

from app.routers.auth import router as auth_router
from app.routers.business import router as business_router
from app.routers.chat import router as chat_router
from app.routers.knowledge import router as knowledge_router
from app.routers.documents import router as documents_router
from app.routers.products import router as products_router
from app.routers.leads import router as leads_router
from app.routers.appointments import router as appointments_router
from app.routers.dashboard import router as dashboard_router
from app.routers.public_chat import router as public_chat_router


# ============================================================
# DATABASE TABLES
# ============================================================

Base.metadata.create_all(bind=engine)


# ============================================================
# FASTAPI APPLICATION
# ============================================================

app = FastAPI(
    title="AI Business Assistant",
    version="1.0.0",
)


# ============================================================
# CORS
# ============================================================

allowed_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "https://ai-business-assistant-frontend-iota.vercel.app",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================
# REGISTER ROUTERS
# ============================================================

app.include_router(auth_router)
app.include_router(business_router)
app.include_router(chat_router)
app.include_router(knowledge_router)
app.include_router(documents_router)
app.include_router(products_router)
app.include_router(leads_router)
app.include_router(appointments_router)
app.include_router(dashboard_router)
app.include_router(public_chat_router)


# ============================================================
# ROOT
# ============================================================

@app.get("/")
def root():
    return {
        "message": "Welcome to AI Business Assistant!"
    }


# ============================================================
# HEALTH CHECK
# ============================================================

@app.get("/health")
def health():
    return {
        "status": "running"
    }


# ============================================================
# DATABASE CHECK
# ============================================================

@app.get("/db")
def test_database():
    with engine.connect() as connection:
        connection.execute(
            text("SELECT 1")
        )

    return {
        "database": "Connected successfully!"
    }


# ============================================================
# VERSION CHECK
# ============================================================

@app.get("/version")
def version():
    return {
        "app": "AI Business Assistant",
        "deployment": "backend-sync-v2",
    }