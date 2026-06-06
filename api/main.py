from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import threading
from app.core.config import Settings
from app.core.database import Database
from app.core.data_loader import DataLoader
from app.services.embedding_service import EmbeddingService
from app.services.recommendation_service import RecommendationService
from app.routers import health, products, clients

app = FastAPI(title="ElectroAI API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost", "http://localhost:80"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(products.router)
app.include_router(clients.router)

@app.on_event("startup")
def startup():
    settings = Settings()
    db = Database(settings.DATABASE_URL)

    data_loader = DataLoader(db, settings)
    data_loader.load_if_empty()

    embedding_service = EmbeddingService(settings, db)
    recommendation_service = RecommendationService(db)

    app.state.embedding_service = embedding_service
    app.state.recommendation_service = recommendation_service

    thread = threading.Thread(target=embedding_service.load_embeddings)
    thread.daemon = True
    thread.start()