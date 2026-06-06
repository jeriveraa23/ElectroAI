from fastapi import APIRouter, Request, HTTPException

from app.models.client import SuggestedSale

router = APIRouter(prefix="/clients")


@router.get("", response_model=list[str])
def get_clients(request: Request):
    recommendation_service = request.app.state.recommendation_service
    nits = recommendation_service.get_all_nits()
    return nits


@router.get("/{nit}/suggested-sale", response_model=SuggestedSale)
def get_suggested_sale(nit: str, request: Request):
    recommendation_service = request.app.state.recommendation_service

    if not recommendation_service.nit_exists(nit):
        raise HTTPException(status_code=404, detail=f"Cliente '{nit}' no encontrado.")

    result = recommendation_service.get_suggested_sale(nit)
    return result