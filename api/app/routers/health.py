from fastapi import APIRouter, Request

router = APIRouter()


@router.get("/health")
def health_check(request: Request):
    embedding_service = request.app.state.embedding_service
    return {
        "status": "ok",
        "embeddings_ready": embedding_service.ready
    }