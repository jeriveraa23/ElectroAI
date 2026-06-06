from sqlalchemy import Column, String, Integer, Numeric, Text
from pydantic import BaseModel
from typing import Optional

from app.models.product import Base

class PedidoORM(Base):
      __tablename__ = "pedidos"

      id         = Column(Integer, primary_key=True, autoincrement=True)
      codemp     = Column(Integer)
      codvend    = Column(Integer)
      tipoped    = Column(String(20))
      numped     = Column(Integer)
      nitcli     = Column(String(50))
      succli     = Column(Integer)
      fecped     = Column(String(20))
      codpro     = Column(Integer)
      refer      = Column(String(50))
      descrip    = Column(String(255))
      cantped    = Column(Integer)
      vlrbruped  = Column(Numeric(15, 2))
      ivabruped  = Column(Numeric(15, 2))
      vlrnetoped = Column(Numeric(15, 2))
      estado     = Column(String(50))
      tipo       = Column(String(50))
      obsped     = Column(Text)


class ProductSuggestion(BaseModel):
    plu:          str
    descripcion:  str
    nompro:       Optional[str]
    client_count: int


class SuggestedSale(BaseModel):
    nit:             str
    similar_clients: int
    suggestions:     list[ProductSuggestion]