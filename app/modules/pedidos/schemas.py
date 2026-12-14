from pydantic import BaseModel
from uuid import UUID
from decimal import Decimal
from datetime import datetime
from app.modules.pedidos.models import Canal, StatusPedido

class ItemPedidoCreate(BaseModel):
    produto_id: UUID
    quantidade: int

class PedidoCreate(BaseModel):
    unidade_id: UUID
    canal: Canal
    itens: list[ItemPedidoCreate]

class ItemPedidoResponse(BaseModel):
    id: UUID
    produto_id: UUID
    quantidade: int
    preco_unitario: Decimal
    subtotal: Decimal

    class Config:
        from_attributes = True

class PedidoResponse(BaseModel):
    id: UUID
    cliente_id: UUID
    unidade_id: UUID
    canal: Canal
    status: StatusPedido
    total: Decimal
    criado_em: datetime
    itens: list[ItemPedidoResponse]

    class Config:
        from_attributes = True

class StatusUpdate(BaseModel):
    status: StatusPedido