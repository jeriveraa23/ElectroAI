from fastapi import APIRouter, Request, HTTPException
from app.models.product import SearchRequest, SearchResult

router = APIRouter(prefix="/products")


@router.post("/search", response_model=list[SearchResult])
def search_products(body: SearchRequest, request: Request):
      embedding_service = request.app.state.embedding_service

      if not embedding_service.ready:
          raise HTTPException(status_code=503, detail="El servicio de embeddings aún no está listo.")

      results = embedding_service.search(body.query)
      return results