from pydantic import BaseModel
from uuid import UUID
from datetime import date
from decimal import Decimal
from typing import Optional

class ProdutoCreate(BaseModel):
    nome: str
    descricao: str
    categoria: str
    preco_base: Decimal
    sazonal: bool = False
    periodo_inicio: Optional[date] = None
    periodo_fim: Optional[date] = None

class ProdutoResponse(BaseModel):
    id: UUID
    nome: str
    descricao: str
    categoria: str
    preco_base: Decimal
    sazonal: bool
    
    class Config:
        from_attributes = True