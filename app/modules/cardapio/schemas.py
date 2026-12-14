from pydantic import BaseModel
from uuid import UUID
from decimal import Decimal
from typing import Optional

class CardapioItemCreate(BaseModel):
    produto_id: UUID
    preco_local: Decimal

class CardapioItemResponse(BaseModel):
    id: UUID
    unidade_id: UUID
    produto_id: UUID
    preco_local: Decimal
    disponivel: bool

    class Config:
        from_attributes = True