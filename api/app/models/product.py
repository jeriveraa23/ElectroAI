from sqlalchemy import Column, String, Integer, Text
from sqlalchemy.orm import declarative_base
from pydantic import BaseModel
from typing import Optional

Base = declarative_base()

class ProductoORM(Base):
    __tablename__ = "productos"

    plu         = Column(String(50), primary_key=True)
    descripcion = Column(String(255))
    codigo      = Column(Integer)
    coduni1     = Column(String(20))
    nomuni1     = Column(String(50))
    codpro      = Column(Integer)
    nompro      = Column(String(100))
    coduni2     = Column(String(20))
    tipo_inv    = Column(String(50))
    embedding   = Column(Text, nullable=True)

class SearchRequest(BaseModel):
      query: str

class SearchResult(BaseModel):
      plu:         str
      descripcion: str
      nompro:      Optional[str]
      score:       float